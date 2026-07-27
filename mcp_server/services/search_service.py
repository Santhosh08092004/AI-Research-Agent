from typing import List, Optional
from functools import lru_cache

from mcp_server.repositories.search_repository import WikipediaRepository, DuckDuckGoRepository
from mcp_server.cache.manager import CacheManager, get_cache_manager
from mcp_server.schemas.responses import CompactToolResponse, ToolItemPayload
from mcp_server.logging.logger import get_logger

logger = get_logger("SearchService")

class SearchService:
    """
    Business logic layer for research searches with caching and payload optimization.
    """
    def __init__(
        self,
        wiki_repo: Optional[WikipediaRepository] = None,
        ddg_repo: Optional[DuckDuckGoRepository] = None,
        cache_manager: Optional[CacheManager] = None
    ) -> None:
        self._wiki_repo = wiki_repo or WikipediaRepository()
        self._ddg_repo = ddg_repo or DuckDuckGoRepository()
        self._cache = cache_manager or get_cache_manager()

    async def search_wikipedia(self, query: str, limit: int = 3) -> CompactToolResponse:
        cache_key = f"wiki:{query}:{limit}"
        cached = await self._cache.get(cache_key)
        if cached:
            return cached

        try:
            domain_result = await self._wiki_repo.fetch(query, limit=limit)
            if not domain_result.items:
                res = CompactToolResponse(ok=True, result=[])
            else:
                items = [
                    ToolItemPayload(
                        title=item.title,
                        snippet=item.snippet,
                        url=item.url
                    ) for item in domain_result.items
                ]
                res = CompactToolResponse(ok=True, result=items)

            await self._cache.set(cache_key, res)
            return res
        except Exception as e:
            logger.error(f"Wikipedia service error: {e}", exc_info=True)
            return CompactToolResponse(ok=False, error=f"Wikipedia search failed: {str(e)}")

    async def search_duckduckgo(self, query: str, count: int = 5) -> CompactToolResponse:
        cache_key = f"ddg:{query}:{count}"
        cached = await self._cache.get(cache_key)
        if cached:
            return cached

        try:
            domain_result = await self._ddg_repo.fetch(query, count=count)
            if not domain_result.items:
                res = CompactToolResponse(ok=True, result=[])
            else:
                items = [
                    ToolItemPayload(
                        title=item.title,
                        snippet=item.snippet,
                        url=item.url
                    ) for item in domain_result.items
                ]
                res = CompactToolResponse(ok=True, result=items)

            await self._cache.set(cache_key, res)
            return res
        except Exception as e:
            logger.error(f"DuckDuckGo service error: {e}", exc_info=True)
            return CompactToolResponse(ok=False, error=f"DuckDuckGo search failed: {str(e)}")

@lru_cache(maxsize=1)
def get_search_service() -> SearchService:
    """Dependency injection provider for SearchService."""
    return SearchService()
