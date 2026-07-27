import unittest
import asyncio
from unittest.mock import AsyncMock
from mcp_server.services.search_service import SearchService
from mcp_server.models.domain import SearchResult, SearchItem
from mcp_server.cache.manager import CacheManager

class TestSearchService(unittest.IsolatedAsyncioTestCase):
    async def asyncSetUp(self) -> None:
        self.mock_wiki_repo = AsyncMock()
        self.mock_ddg_repo = AsyncMock()
        self.cache = CacheManager(default_ttl=10.0)
        self.service = SearchService(
            wiki_repo=self.mock_wiki_repo,
            ddg_repo=self.mock_ddg_repo,
            cache_manager=self.cache
        )

    async def test_search_wikipedia_success(self) -> None:
        self.mock_wiki_repo.fetch.return_value = SearchResult(
            query="Python",
            source="Wikipedia",
            items=[SearchItem(title="Python", snippet="A programming language.")]
        )
        response = await self.service.search_wikipedia("Python", limit=1)
        self.assertTrue(response.ok)
        self.assertEqual(len(response.result), 1)
        self.assertEqual(response.result[0].title, "Python")

    async def test_search_wikipedia_caching(self) -> None:
        self.mock_wiki_repo.fetch.return_value = SearchResult(
            query="Python",
            source="Wikipedia",
            items=[SearchItem(title="Python", snippet="A programming language.")]
        )
        # Call first time
        await self.service.search_wikipedia("Python", limit=1)
        # Call second time (cached)
        cached_response = await self.service.search_wikipedia("Python", limit=1)
        
        self.assertTrue(cached_response.ok)
        # Ensure repository fetch was only called once due to cache
        self.mock_wiki_repo.fetch.assert_called_once()

if __name__ == "__main__":
    unittest.main()
