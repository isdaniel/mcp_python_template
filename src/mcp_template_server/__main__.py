"""
Entry point for running the MCP Template Server as a module.

This allows the server to be run using: python -m mcp_template_server
"""

import asyncio
from .server import main

if __name__ == "__main__":
    asyncio.run(main())
