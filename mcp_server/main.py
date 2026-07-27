"""
Production-grade MCP Server main entry point for Antigravity Studio.
Transport: HTTP / SSE (FastMCP Server)
"""
import sys
import logging

from mcp.server.fastmcp import FastMCP
from mcp_server.logging.logger import setup_logging, get_logger
from mcp_server.config.settings import get_settings
from mcp_server.server.registry import get_tool_registry
from mcp_server.services.search_service import get_search_service
from mcp_server.tools.search_tools import WikipediaSearchTool, DuckDuckGoSearchTool

setup_logging(level=logging.INFO)
logger = get_logger("Main")

def create_mcp_server() -> FastMCP:
    """
    Initialize settings, dependencies, tool registry, and FastMCP transport instance.
    """
    settings = get_settings()
    logger.info(f"Initializing {settings.app_name} [{settings.environment}] on {settings.host}:{settings.port}")

    # Dependency Injection & Tool Registration
    registry = get_tool_registry()
    search_service = get_search_service()
    registry.register_dependency(get_search_service.__class__, search_service)

    # Register MCP Tools
    registry.register_tool(WikipediaSearchTool(service=search_service))
    registry.register_tool(DuckDuckGoSearchTool(service=search_service))

    # Create FastMCP server instance configured for HTTP/SSE host and port
    mcp = FastMCP(
        "antigravity-mcp-server",
        host=settings.host,
        port=settings.port,
    )

    # Dynamic registration onto FastMCP instance
    for tool_name, tool_obj in registry.list_tools().items():
        def _bind_tool(t_obj):
            async def _handler(**kwargs):
                res = await t_obj.execute(**kwargs)
                return res.model_dump_json() if hasattr(res, "model_dump_json") else str(res)
            return _handler

        handler = _bind_tool(tool_obj)
        handler.__name__ = tool_name
        handler.__doc__ = tool_obj.description
        
        # Register tool schema with FastMCP
        mcp.tool(name=tool_name, description=tool_obj.description)(handler)

    return mcp

mcp_app = create_mcp_server()

if __name__ == "__main__":
    settings = get_settings()
    logger.info(f"Starting Antigravity MCP Server on HTTP ({settings.transport}) transport on port {settings.port}...")
    mcp_app.run(transport=settings.transport)

