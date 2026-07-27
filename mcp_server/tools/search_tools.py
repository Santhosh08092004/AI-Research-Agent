from typing import Any, Optional
from mcp_server.server.base import BaseMCPTool
from mcp_server.schemas.requests import WikipediaSearchRequest, DuckDuckGoSearchRequest
from mcp_server.schemas.responses import CompactToolResponse
from mcp_server.services.search_service import SearchService, get_search_service

class WikipediaSearchTool(BaseMCPTool):
    """
    Wikipedia Search tool for retrieving article summaries.
    """
    name = "wikipedia_search"
    description = "Searches Wikipedia and returns top article summaries."
    args_schema = WikipediaSearchRequest

    def __init__(self, service: Optional[SearchService] = None) -> None:
        self._service = service or get_search_service()

    async def execute(self, query: str, limit: int = 3, **kwargs: Any) -> CompactToolResponse:
        return await self._service.search_wikipedia(query=query, limit=limit)


class DuckDuckGoSearchTool(BaseMCPTool):
    """
    DuckDuckGo Search tool for live web search queries.
    """
    name = "duckduckgo_search"
    description = "Searches live web via DuckDuckGo returning titles, snippets, and URLs."
    args_schema = DuckDuckGoSearchRequest

    def __init__(self, service: Optional[SearchService] = None) -> None:
        self._service = service or get_search_service()

    async def execute(self, query: str, count: int = 5, **kwargs: Any) -> CompactToolResponse:
        return await self._service.search_duckduckgo(query=query, count=count)
