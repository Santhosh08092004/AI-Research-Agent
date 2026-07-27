from abc import ABC, abstractmethod
from typing import Any, Type, Dict
from pydantic import BaseModel

class BaseMCPTool(ABC):
    """
    Abstract base class for all enterprise MCP tools.
    Encapsulates tool name, description, input schema, and async execution logic.
    """
    name: str
    description: str
    args_schema: Type[BaseModel]

    @abstractmethod
    async def execute(self, **kwargs: Any) -> Any:
        """Asynchronously execute tool business logic."""
        pass
