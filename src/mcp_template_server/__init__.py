"""
MCP Template Server

A template for building custom Model Context Protocol (MCP) servers.
This template provides a modular, extensible architecture for creating
MCP servers with custom tools and functionality.

Features:
- Modular tool handler architecture
- Support for both stdio and SSE (Server-Sent Events) modes
- Async/await support for external API calls
- Comprehensive error handling and logging
- Type hints and documentation
- Testing framework setup
- GitHub Actions CI/CD

Usage:
    Basic usage (stdio mode):
        python -m mcp_template_server
    
    SSE mode for web applications:
        python -m mcp_template_server --mode sse --host 0.0.0.0 --port 8080
    
    With debug logging:
        python -m mcp_template_server --debug

Example MCP Client Configuration:
    Add this to your MCP client configuration (e.g., Claude Desktop):
    {
        "mcpServers": {
            "template": {
                "command": "python",
                "args": ["-m", "mcp_template_server"],
                "disabled": false,
                "autoApprove": []
            }
        }
    }
"""

__version__ = "0.1.0"
__author__ = "Your Name"
__email__ = "your.email@example.com"

# Import main entry point for script access
from .server import main

__all__ = [
    "__version__",
    "__author__", 
    "__email__",
    "main",
]