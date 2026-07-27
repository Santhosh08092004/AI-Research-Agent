from typing import Any, Dict, Optional
from pydantic import ValidationError
from mcp_server.server.registry import ToolRegistry, get_tool_registry
from mcp_server.schemas.responses import CompactToolResponse
from mcp_server.logging.logger import get_logger

logger = get_logger("ToolExecutionEngine")

class ToolExecutionEngine:
    """
    Execution engine responsible for validating tool inputs, executing business logic asynchronously,
    and returning formatted compact responses to the transport layer.
    """
    def __init__(self, registry: Optional[ToolRegistry] = None) -> None:
        self._registry = registry or get_tool_registry()

    async def execute_tool(self, tool_name: str, arguments: Dict[str, Any]) -> CompactToolResponse:
        """
        Execute tool by name with given raw arguments dictionary.
        Handles input validation, async invocation, and error handling.
        """
        tool = self._registry.get_tool(tool_name)
        if not tool:
            logger.error(f"Tool not found: {tool_name}")
            return CompactToolResponse(ok=False, error=f"Tool '{tool_name}' is not registered.")

        try:
            # Validate input using tool args_schema
            validated_args = tool.args_schema(**arguments)
            # Invoke async tool execution
            result = await tool.execute(**validated_args.model_dump())
            if isinstance(result, CompactToolResponse):
                return result
            return CompactToolResponse(ok=True, result=result)
        except ValidationError as ve:
            logger.warning(f"Validation error for tool '{tool_name}': {ve}")
            return CompactToolResponse(ok=False, error=f"Invalid arguments: {ve.errors()}")
        except Exception as e:
            logger.error(f"Execution error in tool '{tool_name}': {e}", exc_info=True)
            return CompactToolResponse(ok=False, error=f"Tool execution failed: {str(e)}")
