"""
Repositories package.
"""
from mcp_server.repositories.base import BaseRepository
from mcp_server.repositories.search_repository import WikipediaRepository, DuckDuckGoRepository

__all__ = ["BaseRepository", "WikipediaRepository", "DuckDuckGoRepository"]
