import os
from functools import lru_cache
from pydantic import BaseModel, Field

class Settings(BaseModel):
    """
    Lightweight, cached server application configuration.
    """
    app_name: str = Field(default="Antigravity Custom MCP Server")
    environment: str = Field(default_factory=lambda: os.getenv("ENVIRONMENT", "production"))
    host: str = Field(default_factory=lambda: os.getenv("MCP_HOST", "0.0.0.0"))
    port: int = Field(default_factory=lambda: int(os.getenv("PORT", os.getenv("MCP_PORT", "8000"))))

    transport: str = Field(default_factory=lambda: os.getenv("MCP_TRANSPORT", "sse"))
    http_timeout: float = Field(default=10.0)
    max_connections: int = Field(default=100)
    max_keepalive_connections: int = Field(default=20)
    cache_ttl_seconds: int = Field(default=300)
    user_agent: str = Field(default="AntigravityMCPServer/1.0 (research@antigravity.ai)")

@lru_cache(maxsize=1)
def get_settings() -> Settings:
    """Returns a cached singleton configuration object."""
    return Settings()

