"""
Example tool implementations for the MCP Template Server.

This module contains sample tools that demonstrate different patterns:
- Simple text processing (EchoTool)
- Mathematical operations (CalculatorTool)
- External data access (TimezoneTool)

These serve as examples for creating new tools.
"""

import asyncio
import logging
import json
from datetime import datetime, timezone
from typing import Any, Dict
from collections.abc import Sequence
from mcp.types import Tool, TextContent, ImageContent, EmbeddedResource
from .toolhandler import ToolHandler

logger = logging.getLogger("mcp-template")


class EchoToolHandler(ToolHandler):
    """
    A simple echo tool that returns the input text.
    
    This demonstrates the basic structure of a tool handler
    and can be used for testing MCP client integration.
    """
    
    def __init__(self):
        super().__init__("echo")
    
    def get_tool_description(self) -> Tool:
        """Return the tool description for the echo tool."""
        return Tool(
            name=self.name,
            description="""Echo back the provided text. This is a simple tool for testing 
            MCP client integration and demonstrating basic tool functionality.""",
            inputSchema={
                "type": "object",
                "properties": {
                    "text": {
                        "type": "string",
                        "description": "The text to echo back"
                    },
                    "prefix": {
                        "type": "string",
                        "description": "Optional prefix to add before the echoed text",
                        "default": ""
                    }
                },
                "required": ["text"]
            }
        )
    
    async def run_tool(self, args: Dict[str, Any]) -> Sequence[TextContent | ImageContent | EmbeddedResource]:
        """Execute the echo tool."""
        try:
            text = self.validate_string_arg(args, "text")
            prefix = args.get("prefix", "").strip()
            
            logger.info(f"Echoing text: {text[:50]}...")
            
            # Simple text processing
            result = f"{prefix} {text}".strip() if prefix else text
            
            return [
                TextContent(
                    type="text",
                    text=result
                )
            ]
            
        except RuntimeError as e:
            logger.error(f"Echo tool error: {str(e)}")
            return [
                TextContent(
                    type="text",
                    text=f"Error: {str(e)}"
                )
            ]
        except Exception as e:
            logger.exception(f"Unexpected error in echo tool: {str(e)}")
            return [
                TextContent(
                    type="text",
                    text=f"Unexpected error occurred: {str(e)}"
                )
            ]


class CalculatorToolHandler(ToolHandler):
    """
    A basic calculator tool for arithmetic operations.
    
    Demonstrates parameter validation, mathematical operations,
    and structured error handling.
    """
    
    def __init__(self):
        super().__init__("calculator")
    
    def get_tool_description(self) -> Tool:
        """Return the tool description for the calculator tool."""
        return Tool(
            name=self.name,
            description="""Perform basic arithmetic operations (addition, subtraction, 
            multiplication, division) on two numbers.""",
            inputSchema={
                "type": "object",
                "properties": {
                    "operation": {
                        "type": "string",
                        "enum": ["add", "subtract", "multiply", "divide"],
                        "description": "The arithmetic operation to perform"
                    },
                    "a": {
                        "type": "number",
                        "description": "The first number"
                    },
                    "b": {
                        "type": "number",
                        "description": "The second number"
                    }
                },
                "required": ["operation", "a", "b"]
            }
        )
    
    async def run_tool(self, args: Dict[str, Any]) -> Sequence[TextContent | ImageContent | EmbeddedResource]:
        """Execute the calculator tool."""
        try:
            self.validate_required_args(args, ["operation", "a", "b"])
            
            operation = args["operation"]
            a = float(args["a"])
            b = float(args["b"])
            
            logger.info(f"Calculating: {a} {operation} {b}")
            
            # Perform the calculation
            if operation == "add":
                result = a + b
            elif operation == "subtract":
                result = a - b
            elif operation == "multiply":
                result = a * b
            elif operation == "divide":
                if b == 0:
                    raise ValueError("Cannot divide by zero")
                result = a / b
            else:
                raise ValueError(f"Unknown operation: {operation}")
            
            # Format result
            response = {
                "operation": operation,
                "operand_a": a,
                "operand_b": b,
                "result": result,
                "formatted": f"{a} {operation} {b} = {result}"
            }
            
            return [
                TextContent(
                    type="text",
                    text=json.dumps(response, indent=2)
                )
            ]
            
        except ValueError as e:
            logger.error(f"Calculator validation error: {str(e)}")
            return [
                TextContent(
                    type="text",
                    text=f"Error: {str(e)}"
                )
            ]
        except Exception as e:
            logger.exception(f"Unexpected error in calculator: {str(e)}")
            return [
                TextContent(
                    type="text",
                    text=f"Unexpected error occurred: {str(e)}"
                )
            ]


class TimezoneToolHandler(ToolHandler):
    """
    A tool for getting current time in different timezones.
    
    Demonstrates async operations, external library usage,
    and structured data output.
    """
    
    def __init__(self):
        super().__init__("current_time")
    
    def get_tool_description(self) -> Tool:
        """Return the tool description for the timezone tool."""
        return Tool(
            name=self.name,
            description="""Get the current date and time in a specified timezone or UTC. 
            Supports standard timezone names like 'UTC', 'US/Eastern', 'Europe/London', etc.""",
            inputSchema={
                "type": "object",
                "properties": {
                    "timezone": {
                        "type": "string",
                        "description": "Timezone name (default: UTC). Examples: UTC, US/Eastern, Europe/London, Asia/Tokyo",
                        "default": "UTC"
                    },
                    "format": {
                        "type": "string",
                        "enum": ["iso", "human", "both"],
                        "description": "Output format: 'iso' for ISO 8601, 'human' for readable format, 'both' for JSON with both",
                        "default": "both"
                    }
                },
                "required": []
            }
        )
    
    async def run_tool(self, args: Dict[str, Any]) -> Sequence[TextContent | ImageContent | EmbeddedResource]:
        """Execute the timezone tool."""
        try:
            timezone_name = args.get("timezone", "UTC").strip()
            output_format = args.get("format", "both")
            
            logger.info(f"Getting current time for timezone: {timezone_name}")
            
            # Get current time in UTC
            now_utc = datetime.now(timezone.utc)
            
            # Simple timezone handling (you might want to use pytz for more robust timezone support)
            if timezone_name.upper() == "UTC":
                current_time = now_utc
            else:
                # For this example, we'll just show UTC time with a note
                # In a real implementation, you'd use a proper timezone library
                current_time = now_utc
                timezone_name = "UTC (simplified)"
            
            # Simulate async operation
            await asyncio.sleep(0.1)
            
            # Format the response based on requested format
            iso_format = current_time.isoformat()
            human_format = current_time.strftime("%Y-%m-%d %H:%M:%S %Z")
            
            if output_format == "iso":
                result = iso_format
            elif output_format == "human":
                result = f"{human_format} ({timezone_name})"
            else:  # both
                result = json.dumps({
                    "timezone": timezone_name,
                    "iso_format": iso_format,
                    "human_format": human_format,
                    "unix_timestamp": int(current_time.timestamp()),
                    "utc_offset": str(current_time.utcoffset() or "+00:00")
                }, indent=2)
            
            return [
                TextContent(
                    type="text",
                    text=result
                )
            ]
            
        except Exception as e:
            logger.exception(f"Unexpected error in timezone tool: {str(e)}")
            return [
                TextContent(
                    type="text",
                    text=f"Error getting current time: {str(e)}"
                )
            ]


class HttpGetToolHandler(ToolHandler):
    """
    A tool for making HTTP GET requests.
    
    Demonstrates async HTTP operations, external API integration,
    and comprehensive error handling.
    """
    
    def __init__(self):
        super().__init__("http_get")
    
    def get_tool_description(self) -> Tool:
        """Return the tool description for the HTTP GET tool."""
        return Tool(
            name=self.name,
            description="""Make an HTTP GET request to a specified URL and return the response. 
            Useful for fetching data from APIs or web pages.""",
            inputSchema={
                "type": "object",
                "properties": {
                    "url": {
                        "type": "string",
                        "description": "The URL to make a GET request to"
                    },
                    "timeout": {
                        "type": "number",
                        "description": "Request timeout in seconds (default: 10)",
                        "default": 10,
                        "minimum": 1,
                        "maximum": 60
                    },
                    "headers": {
                        "type": "object",
                        "description": "Optional HTTP headers to include",
                        "additionalProperties": {"type": "string"}
                    }
                },
                "required": ["url"]
            }
        )
    
    async def run_tool(self, args: Dict[str, Any]) -> Sequence[TextContent | ImageContent | EmbeddedResource]:
        """Execute the HTTP GET tool."""
        try:
            # For this template, we'll simulate an HTTP request
            # In a real implementation, you'd use httpx or aiohttp
            url = self.validate_string_arg(args, "url")
            timeout = args.get("timeout", 10)
            headers = args.get("headers", {})
            
            logger.info(f"Making HTTP GET request to: {url}")
            
            # Validate URL format (basic check)
            if not url.startswith(("http://", "https://")):
                raise ValueError("URL must start with http:// or https://")
            
            # Simulate async HTTP request
            await asyncio.sleep(0.5)  # Simulate network delay
            
            # Simulated response
            response_data = {
                "url": url,
                "status_code": 200,
                "headers": {
                    "content-type": "application/json",
                    "server": "nginx/1.18.0"
                },
                "body": {
                    "message": f"Simulated response from {url}",
                    "timestamp": datetime.now(timezone.utc).isoformat(),
                    "request_headers": headers
                },
                "note": "This is a simulated response. In a real implementation, replace with actual HTTP client."
            }
            
            return [
                TextContent(
                    type="text",
                    text=json.dumps(response_data, indent=2)
                )
            ]
            
        except ValueError as e:
            logger.error(f"HTTP GET validation error: {str(e)}")
            return [
                TextContent(
                    type="text",
                    text=f"Error: {str(e)}"
                )
            ]
        except Exception as e:
            logger.exception(f"Unexpected error in HTTP GET tool: {str(e)}")
            return [
                TextContent(
                    type="text",
                    text=f"Error making HTTP request: {str(e)}"
                )
            ]