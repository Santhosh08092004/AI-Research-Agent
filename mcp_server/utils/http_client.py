import httpx
import asyncio
from typing import Optional
from mcp_server.config.settings import get_settings

class HTTPClientPool:
    """
    Reusable AsyncClient connection pool for high-throughput HTTP standard requests.
    Prevents connection setup latency by recycling open sockets.
    """
    _client: Optional[httpx.AsyncClient] = None
    _lock: asyncio.Lock = asyncio.Lock()

    @classmethod
    async def get_client(cls) -> httpx.AsyncClient:
        """Lazy load or return shared httpx.AsyncClient."""
        if cls._client is None or cls._client.is_closed:
            async with cls._lock:
                if cls._client is None or cls._client.is_closed:
                    settings = get_settings()
                    limits = httpx.Limits(
                        max_connections=settings.max_connections,
                        max_keepalive_connections=settings.max_keepalive_connections
                    )
                    cls._client = httpx.AsyncClient(
                        timeout=httpx.Timeout(settings.http_timeout),
                        limits=limits,
                        headers={"User-Agent": settings.user_agent}
                    )
        return cls._client

    @classmethod
    async def close(cls) -> None:
        """Close connection pool gracefully on shutdown."""
        if cls._client and not cls._client.is_closed:
            async with cls._lock:
                if cls._client and not cls._client.is_closed:
                    await cls._client.aclose()
                    cls._client = None

async def get_http_client() -> httpx.AsyncClient:
    """Dependency helper to fetch active httpx.AsyncClient."""
    return await HTTPClientPool.get_client()
