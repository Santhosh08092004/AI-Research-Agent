"""
Schemas package.
"""
from mcp_server.schemas.requests import (
    WikipediaSearchRequest,
    DuckDuckGoSearchRequest
)
from mcp_server.schemas.responses import CompactToolResponse, ToolItemPayload

__all__ = [
    "WikipediaSearchRequest",
    "DuckDuckGoSearchRequest",
    "CompactToolResponse",
    "ToolItemPayload",
]
