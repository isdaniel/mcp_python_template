"""
Tools package for MCP Template Server.

This package contains all tool implementations and the base ToolHandler class.
New tools should be added to this package and registered in the main server.

Available tools:
- EchoTool: Simple text echo functionality
- CalculatorTool: Basic arithmetic operations
- TimezoneTool: Current time in different timezones
"""

from .toolhandler import ToolHandler

__all__ = ["ToolHandler"]
