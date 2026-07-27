import unittest
import asyncio
from typing import Any
from pydantic import BaseModel, Field
from mcp_server.server.base import BaseMCPTool
from mcp_server.server.registry import ToolRegistry
from mcp_server.server.engine import ToolExecutionEngine

class EchoInput(BaseModel):
    msg: str = Field(...)

class EchoTool(BaseMCPTool):
    name = "echo_tool"
    description = "Echo tool."
    args_schema = EchoInput

    async def execute(self, msg: str, **kwargs: Any) -> str:
        return f"echo:{msg}"

class TestToolExecutionEngine(unittest.IsolatedAsyncioTestCase):
    async def asyncSetUp(self) -> None:
        self.registry = ToolRegistry()
        self.registry.register_tool(EchoTool())
        self.engine = ToolExecutionEngine(registry=self.registry)

    async def test_successful_execution(self) -> None:
        response = await self.engine.execute_tool("echo_tool", {"msg": "hello"})
        self.assertTrue(response.ok)
        self.assertEqual(response.result, "echo:hello")

    async def test_validation_error(self) -> None:
        response = await self.engine.execute_tool("echo_tool", {})
        self.assertFalse(response.ok)
        self.assertIn("Invalid arguments", response.error or "")

    async def test_unregistered_tool(self) -> None:
        response = await self.engine.execute_tool("unknown_tool", {})
        self.assertFalse(response.ok)
        self.assertIn("not registered", response.error or "")

if __name__ == "__main__":
    unittest.main()
