import unittest
from typing import Any
from pydantic import BaseModel, Field
from mcp_server.server.base import BaseMCPTool
from mcp_server.server.registry import ToolRegistry

class DummyInput(BaseModel):
    query: str = Field(...)

class DummyTool(BaseMCPTool):
    name = "dummy_tool"
    description = "A dummy tool for unit testing."
    args_schema = DummyInput

    async def execute(self, query: str, **kwargs: Any) -> str:
        return f"result:{query}"

class TestToolRegistry(unittest.TestCase):
    def setUp(self) -> None:
        self.registry = ToolRegistry()

    def test_register_and_retrieve_tool(self) -> None:
        tool = DummyTool()
        self.registry.register_tool(tool)
        retrieved = self.registry.get_tool("dummy_tool")
        self.assertIsNotNone(retrieved)
        self.assertEqual(retrieved.name, "dummy_tool")

    def test_dependency_injection(self) -> None:
        self.registry.register_dependency(str, "test_dependency")
        val = self.registry.get_dependency(str)
        self.assertEqual(val, "test_dependency")

if __name__ == "__main__":
    unittest.main()
