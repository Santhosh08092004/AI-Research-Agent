import asyncio
from typing import List, Any
import httpx
try:
    from duckduckgo_search import DDGS
except ImportError:
    from duckduckgo_search import DDGS

from mcp_server.repositories.base import BaseRepository
from mcp_server.models.domain import SearchItem, SearchResult
from mcp_server.utils.http_client import get_http_client
from mcp_server.logging.logger import get_logger

logger = get_logger("SearchRepository")

class WikipediaRepository(BaseRepository):
    """
    Async repository accessing Wikipedia API with low-latency httpx pool connection reuse.
    """
    WIKI_API_URL = "https://en.wikipedia.org/w/api.php"

    async def fetch(self, query: str, limit: int = 3, **kwargs: Any) -> SearchResult:
        client = await get_http_client()
        search_params = {
            "action": "query",
            "list": "search",
            "srsearch": query,
            "format": "json",
            "srlimit": limit
        }
        
        resp = await client.get(self.WIKI_API_URL, params=search_params)
        resp.raise_for_status()
        data = resp.json()
        
        search_hits = data.get("query", {}).get("search", [])
        if not search_hits:
            return SearchResult(query=query, source="Wikipedia", items=[])

        # Fetch summaries in parallel for minimum total latency
        tasks = []
        for hit in search_hits[:limit]:
            title = hit["title"]
            tasks.append(self._fetch_summary(client, title))

        summaries = await asyncio.gather(*tasks, return_exceptions=True)
        items: List[SearchItem] = []
        
        for summary in summaries:
            if isinstance(summary, SearchItem):
                items.append(summary)

        return SearchResult(query=query, source="Wikipedia", items=items)

    async def _fetch_summary(self, client: httpx.AsyncClient, title: str) -> SearchItem:
        params = {
            "action": "query",
            "prop": "extracts",
            "exintro": "1",
            "explaintext": "1",
            "titles": title,
            "format": "json"
        }
        resp = await client.get(self.WIKI_API_URL, params=params)
        resp.raise_for_status()
        pages = resp.json().get("query", {}).get("pages", {})
        
        extract = ""
        for p in pages.values():
            extract = p.get("extract", "")
            if extract:
                break

        return SearchItem(
            title=title,
            snippet=extract[:400].strip() if extract else "No detailed extract available."
        )


class DuckDuckGoRepository(BaseRepository):
    """
    Async repository wrapping DuckDuckGo search in non-blocking threadpool context.
    """
    async def fetch(self, query: str, count: int = 5, **kwargs: Any) -> SearchResult:
        def _sync_ddg_search() -> List[dict]:
            with DDGS() as ddgs:
                return list(ddgs.text(query, max_results=count))

        try:
            results = await asyncio.to_thread(_sync_ddg_search)
        except Exception as e:
            logger.warning(f"DuckDuckGo search error for query '{query}': {e}")
            results = []

        items: List[SearchItem] = []
        for r in results[:count]:
            items.append(
                SearchItem(
                    title=r.get("title", "Untitled"),
                    snippet=r.get("body", ""),
                    url=r.get("href")
                )
            )

        return SearchResult(query=query, source="DuckDuckGo", items=items)
