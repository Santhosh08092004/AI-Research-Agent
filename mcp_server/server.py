"""
Backward-compatible wrapper pointing to mcp_server/main.py.
"""
from mcp_server.main import mcp_app

if __name__ == "__main__":
    mcp_app.run(transport="stdio")