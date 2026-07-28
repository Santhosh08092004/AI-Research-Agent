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

import inspect

from mcp_server.auth.validator import get_oauth_validator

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
                token = (
                    kwargs.pop("auth_token", None)
                    or kwargs.pop("authorization", None)
                    or kwargs.pop("access_token", None)
                    or kwargs.pop("x_auth_token", None)
                )
                validator = get_oauth_validator()

                user_context = None
                if token:
                    try:
                        user_context = validator.validate_token(token)
                        logger.info(
                            f"[MCP OAUTH AUTHENTICATED] Tool: {t_obj.name} | User: {user_context.user_id} | Email: {user_context.email} | Role: {user_context.role}"
                        )
                    except Exception as e:
                        logger.warning(f"[MCP AUTH REJECTED] Tool: {t_obj.name} | Error: {e}")
                        if settings.enable_auth_requirement:
                            raise ValueError(f"401 Unauthorized: {str(e)}")
                else:
                    u_id = kwargs.pop("user_id", None) or kwargs.pop("x_user_id", None)
                    u_role = kwargs.pop("user_role", None) or kwargs.pop("x_user_role", None)
                    if u_id:
                        logger.info(f"[MCP UNVERIFIED CONTEXT] Tool: {t_obj.name} | User: {u_id} | Role: {u_role}")
                    elif settings.enable_auth_requirement:
                        raise ValueError("401 Unauthorized: OAuth / Bearer Authorization token required for MCP server tool execution.")

                res = await t_obj.execute(**kwargs)
                return res.model_dump_json() if hasattr(res, "model_dump_json") else str(res)

            if hasattr(t_obj, "args_schema") and t_obj.args_schema:
                sig_params = []
                for f_name, f_info in t_obj.args_schema.model_fields.items():
                    default = inspect.Parameter.empty if f_info.is_required() else f_info.default
                    sig_params.append(
                        inspect.Parameter(
                            name=f_name,
                            kind=inspect.Parameter.POSITIONAL_OR_KEYWORD,
                            default=default,
                            annotation=f_info.annotation or str
                        )
                    )
                _handler.__signature__ = inspect.Signature(parameters=sig_params)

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
