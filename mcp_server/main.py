"""
Production-grade MCP Server main entry point for Antigravity Studio.
Transport: stdio (Standard Input / Output JSON-RPC)
"""
# 1. CRITICAL: Isolate stderr logging BEFORE any imports execute stdout operations
import sys
import builtins
import logging

_real_print = builtins.print
def _stderr_print(*args, **kwargs):
    kwargs["file"] = sys.stderr
    _real_print(*args, **kwargs)

builtins.print = _stderr_print
logging.basicConfig(level=logging.WARNING, stream=sys.stderr, force=True)

# 2. Application imports
from mcp.server.fastmcp import FastMCP
from mcp_server.logging.logger import setup_logging, get_logger
from mcp_server.config.settings import get_settings
from mcp_server.server.registry import get_tool_registry
from mcp_server.services.search_service import get_search_service
from mcp_server.tools.search_tools import WikipediaSearchTool, DuckDuckGoSearchTool

setup_logging(level=logging.WARNING)
logger = get_logger("Main")

def create_mcp_server() -> FastMCP:
    """
    Initialize settings, dependencies, tool registry, and FastMCP transport instance.
    """
    settings = get_settings()
    logger.info(f"Initializing {settings.app_name} [{settings.environment}]")

    # Dependency Injection & Tool Registration
    registry = get_tool_registry()
    search_service = get_search_service()
    registry.register_dependency(get_search_service.__class__, search_service)

    # Register MCP Tools
    registry.register_tool(WikipediaSearchTool(service=search_service))
    registry.register_tool(DuckDuckGoSearchTool(service=search_service))

    # Create FastMCP server instance
    mcp = FastMCP("antigravity-mcp-server")

    # Dynamic registration onto FastMCP instance
    for tool_name, tool_obj in registry.list_tools().items():
        # Closure helper to cleanly capture tool instance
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
    logger.info("Starting Antigravity MCP Server on stdio transport...")
    mcp_app.run(transport="stdio")
