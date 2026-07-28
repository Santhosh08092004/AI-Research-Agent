from typing import Dict, Type, Any, Optional, Callable
from functools import lru_cache
from mcp_server.server.base import BaseMCPTool
from mcp_server.logging.logger import get_logger

logger = get_logger("ToolRegistry")

class ToolRegistry:
    """
    Dynamic Tool Registry and Dependency Injection container for MCP tools.
    Allows registering, discovering, and injecting services into tools.
    """
    def __init__(self) -> None:
        self._tools: Dict[str, BaseMCPTool] = {}
        self._dependencies: Dict[Type[Any], Any] = {}

    def register_dependency(self, interface: Type[Any], instance: Any) -> None:
        """Register a shared dependency instance in DI container."""
        self._dependencies[interface] = instance

    def get_dependency(self, interface: Type[Any]) -> Optional[Any]:
        """Resolve a dependency from DI container."""
        return self._dependencies.get(interface)

    def register_tool(self, tool: BaseMCPTool) -> None:
        """Register an initialized tool instance."""
        if tool.name in self._tools:
            logger.warning(f"Overwriting existing tool registration: {tool.name}")
        self._tools[tool.name] = tool
        logger.info(f"Registered MCP tool: '{tool.name}'")

    def get_tool(self, name: str) -> Optional[BaseMCPTool]:
        """Retrieve registered tool by unique name."""
        return self._tools.get(name)

    def list_tools(self) -> Dict[str, BaseMCPTool]:
        """Return dict of all registered tools."""
        return self._tools.copy()

    def mount_to_fastmcp(self, fastmcp_instance: Any) -> None:
        """
        Dynamically mount all registered BaseMCPTool instances onto a FastMCP server instance.
        """
        import inspect
        for name, tool in self._tools.items():
            # Bind loop variable cleanly via default parameter
            def _create_wrapper(t: BaseMCPTool) -> Callable[..., Any]:
                async def wrapper(**kwargs: Any) -> str:
                    res = await t.execute(**kwargs)
                    if hasattr(res, "model_dump_json"):
                        return res.model_dump_json()
                    return str(res)
                
                wrapper.__name__ = t.name
                wrapper.__doc__ = t.description
                if hasattr(t, "args_schema") and t.args_schema:
                    sig_params = []
                    for f_name, f_info in t.args_schema.model_fields.items():
                        default = inspect.Parameter.empty if f_info.is_required() else f_info.default
                        sig_params.append(
                            inspect.Parameter(
                                name=f_name,
                                kind=inspect.Parameter.POSITIONAL_OR_KEYWORD,
                                default=default,
                                annotation=f_info.annotation or str
                            )
                        )
                    wrapper.__signature__ = inspect.Signature(parameters=sig_params)
                return wrapper

            fn = _create_wrapper(tool)
            fastmcp_instance.tool(name=name, description=tool.description)(fn)

@lru_cache(maxsize=1)
def get_tool_registry() -> ToolRegistry:
    """Singleton ToolRegistry instance."""
    return ToolRegistry()
