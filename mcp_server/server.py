"""
Backward-compatible wrapper pointing to mcp_server/main.py.
"""
from mcp_server.main import mcp_app
from mcp_server.config.settings import get_settings

if __name__ == "__main__":
    settings = get_settings()
    mcp_app.run(transport=settings.transport)