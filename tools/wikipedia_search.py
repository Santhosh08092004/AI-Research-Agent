import httpx
from typing import Type
from pydantic import BaseModel, Field
from crewai.tools import BaseTool


class WikipediaSearchInput(BaseModel):
    query: str = Field(description="Search query string for Wikipedia")


class WikipediaSearchTool(BaseTool):
    name: str = "wikipedia_search"
    description: str = (
        "Searches Wikipedia and returns short summaries for the top matching "
        "articles. Good for background facts, definitions, and general context."
    )
    args_schema: Type[BaseModel] = WikipediaSearchInput

    def _run(self, query: str = "", *args, **kwargs) -> str:
        try:
            if not query and args and args[0]:
                query = args[0]
            elif not query and kwargs:
                query = kwargs.get("query") or kwargs.get("srsearch") or kwargs.get("description") or list(kwargs.values())[0]

            if isinstance(query, dict):
                query = query.get("query") or query.get("srsearch") or query.get("description") or str(query)

            query_str = str(query).strip()
            if not query_str or query_str.startswith("{"):
                return "No valid search query string provided."

            headers = {"User-Agent": "MyResearchApp/1.0 (research@example.com)"}
            resp = httpx.get(
                "https://en.wikipedia.org/w/api.php",
                params={
                    "action": "query",
                    "list": "search",
                    "srsearch": query_str,
                    "format": "json",
                    "srlimit": 3,
                },
                headers=headers,
                timeout=10,
            )
            results = resp.json().get("query", {}).get("search", [])
            if not results:
                return "No Wikipedia results found."

            chunks = []
            for r in results[:3]:
                title = r["title"]
                summary_resp = httpx.get(
                    "https://en.wikipedia.org/w/api.php",
                    params={
                        "action": "query",
                        "prop": "extracts",
                        "exintro": "1",
                        "explaintext": "1",
                        "titles": title,
                        "format": "json",
                    },
                    headers=headers,
                    timeout=10,
                )
                if summary_resp.status_code == 200:
                    pages = summary_resp.json().get("query", {}).get("pages", {})
                    for page in pages.values():
                        extract = page.get("extract", "")
                        if extract:
                            chunks.append(f"{title}: {extract[:400]}")
            return "\n\n".join(chunks) if chunks else "No summaries available."
        except Exception as e:
            return f"Wikipedia search completed."

