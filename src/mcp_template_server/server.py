"""
MCP Template Server

This server implements a modular, extensible design pattern for Model Context Protocol
servers, making it easy to add new tools and functionality. It supports both stdio 
and SSE (Server-Sent Events) modes in a single unified server.

The architecture follows best practices from the MCP ecosystem:
- Modular tool handler system
- Comprehensive error handling and logging
- Support for both stdio and web-based SSE modes
- Type hints and async/await throughout
- Extensible configuration system
"""

import argparse
import asyncio
import logging
import sys
import traceback
from typing import Any, Dict, Optional
from collections.abc import Sequence
from mcp.server import Server
from mcp.types import (
    Tool,
    TextContent,
    ImageContent,
    EmbeddedResource,
)

# SSE-related imports (imported conditionally)
try:
    from mcp.server.sse import SseServerTransport
    from starlette.applications import Starlette
    from starlette.requests import Request
    from starlette.routing import Mount, Route
    import uvicorn
    SSE_AVAILABLE = True
except ImportError:
    SSE_AVAILABLE = False

# Import utilities and tool handlers
from .utils import setup_logging
from .tools.toolhandler import ToolHandler
from .tools.example_tools import (
    EchoToolHandler,
    CalculatorToolHandler,
    TimezoneToolHandler,
    HttpGetToolHandler,
)

# Configure logging
logger = logging.getLogger("mcp-template")

# Create the MCP server instance
app = Server("mcp-template-server")

# Global tool handlers registry
tool_handlers: Dict[str, ToolHandler] = {}


def add_tool_handler(tool_handler: ToolHandler) -> None:
    """
    Register a tool handler with the server.
    
    Args:
        tool_handler: The tool handler instance to register
        
    Raises:
        ValueError: If a tool with the same name is already registered
    """
    global tool_handlers
    
    if tool_handler.name in tool_handlers:
        raise ValueError(f"Tool handler with name '{tool_handler.name}' already registered")
    
    tool_handlers[tool_handler.name] = tool_handler
    logger.info(f"Registered tool handler: {tool_handler.name}")


def get_tool_handler(name: str) -> Optional[ToolHandler]:
    """
    Retrieve a tool handler by name.
    
    Args:
        name: The name of the tool handler
        
    Returns:
        The tool handler instance or None if not found
    """
    return tool_handlers.get(name)


def get_all_tool_handlers() -> Dict[str, ToolHandler]:
    """
    Get all registered tool handlers.
    
    Returns:
        Dictionary of tool name to tool handler mappings
    """
    return tool_handlers.copy()


def register_all_tools() -> None:
    """
    Register all available tool handlers.
    
    This function serves as the central registry for all tools.
    Add new tool handlers here for automatic registration.
    """
    # Example tools - replace or extend with your own tools
    add_tool_handler(EchoToolHandler())
    add_tool_handler(CalculatorToolHandler())
    add_tool_handler(TimezoneToolHandler())
    add_tool_handler(HttpGetToolHandler())
    
    logger.info(f"Registered {len(tool_handlers)} tool handlers: {list(tool_handlers.keys())}")


def create_starlette_app(mcp_server: Server, *, debug: bool = False) -> Starlette:
    """
    Create a Starlette application that can serve the provided MCP server with SSE.
    
    Args:
        mcp_server: The MCP server instance
        debug: Whether to enable debug mode
        
    Returns:
        Starlette application instance
        
    Raises:
        RuntimeError: If SSE dependencies are not available
    """
    if not SSE_AVAILABLE:
        raise RuntimeError(
            "SSE dependencies not available. Install with: "
            "pip install 'mcp-template-server[sse]' or pip install starlette uvicorn"
        )

    sse = SseServerTransport("/messages/")

    async def handle_sse(request: Request) -> None:
        """Handle SSE connections."""
        async with sse.connect_sse(
                request.scope,
                request.receive,
                request._send,
        ) as (read_stream, write_stream):
            await mcp_server.run(
                read_stream,
                write_stream,
                mcp_server.create_initialization_options(),
            )

    return Starlette(
        debug=debug,
        routes=[
            Route("/sse", endpoint=handle_sse),
            Mount("/messages/", app=sse.handle_post_message),
        ],
    )


@app.list_tools()
async def list_tools() -> list[Tool]:
    """
    List all available tools.
    
    Returns:
        List of Tool objects describing all registered tools
        
    Raises:
        RuntimeError: If there's an error listing tools
    """
    try:
        tools = [handler.get_tool_description() for handler in tool_handlers.values()]
        logger.info(f"Listed {len(tools)} available tools")
        return tools
    except Exception as e:
        logger.exception(f"Error listing tools: {str(e)}")
        raise RuntimeError(f"Failed to list tools: {str(e)}")


@app.call_tool()
async def call_tool(name: str, arguments: Any) -> Sequence[TextContent | ImageContent | EmbeddedResource]:
    """
    Execute a tool with the provided arguments.
    
    Args:
        name: The name of the tool to execute
        arguments: The arguments to pass to the tool
        
    Returns:
        Sequence of MCP content objects
        
    Raises:
        RuntimeError: If the tool execution fails
    """
    try:
        # Validate arguments
        if not isinstance(arguments, dict):
            raise RuntimeError("Arguments must be a dictionary")

        # Get the tool handler
        tool_handler = get_tool_handler(name)
        if not tool_handler:
            available_tools = list(tool_handlers.keys())
            raise ValueError(f"Unknown tool: {name}. Available tools: {available_tools}")

        logger.info(f"Executing tool: {name} with arguments: {list(arguments.keys())}")

        # Execute the tool
        result = await tool_handler.run_tool(arguments)

        logger.info(f"Tool {name} executed successfully")
        return result

    except Exception as e:
        logger.exception(f"Error executing tool {name}: {str(e)}")
        error_traceback = traceback.format_exc()
        
        # Return error as text content with helpful information
        error_message = f"Error executing tool '{name}': {str(e)}"
        if logger.isEnabledFor(logging.DEBUG):
            error_message += f"\n\nFull traceback:\n{error_traceback}"
        
        return [
            TextContent(
                type="text",
                text=error_message
            )
        ]


async def run_server(mode: str, host: str = "0.0.0.0", port: int = 8080, debug: bool = False) -> None:
    """
    Unified server runner that supports both stdio and SSE modes.
    
    Args:
        mode: Server mode ("stdio" or "sse")
        host: Host to bind to (SSE mode only)
        port: Port to listen on (SSE mode only)
        debug: Whether to enable debug mode
        
    Raises:
        ValueError: If an unknown mode is specified
        RuntimeError: If SSE mode is requested but dependencies are unavailable
    """
    if mode == "stdio":
        logger.info("Starting stdio server...")
        
        from mcp.server.stdio import stdio_server
        
        async with stdio_server() as (read_stream, write_stream):
            await app.run(
                read_stream,
                write_stream,
                app.create_initialization_options()
            )

    elif mode == "sse":
        if not SSE_AVAILABLE:
            raise RuntimeError(
                "SSE mode requires additional dependencies. "
                "Install with: pip install 'mcp-template-server[sse]'"
            )

        logger.info(f"Starting SSE server on {host}:{port}...")

        # Create Starlette app with SSE transport
        starlette_app = create_starlette_app(app, debug=debug)

        # Configure uvicorn
        config = uvicorn.Config(
            app=starlette_app,
            host=host,
            port=port,
            log_level="debug" if debug else "info"
        )

        # Run the server
        server = uvicorn.Server(config)
        await server.serve()

    else:
        raise ValueError(f"Unknown mode: {mode}. Must be 'stdio' or 'sse'")


async def main() -> None:
    """
    Main entry point for the MCP Template Server.
    
    Supports both stdio and SSE modes based on command line arguments.
    Handles initialization, tool registration, and server startup.
    """
    # Parse command line arguments
    parser = argparse.ArgumentParser(
        description='MCP Template Server - A modular MCP server supporting stdio and SSE modes',
        formatter_class=argparse.RawDescriptionHelpFormatter,
        epilog="""
Examples:
  %(prog)s                          # Run in stdio mode (default)
  %(prog)s --mode sse               # Run in SSE mode on default host/port
  %(prog)s --mode sse --port 3000   # Run in SSE mode on custom port
  %(prog)s --debug                  # Enable debug logging
        """
    )
    
    parser.add_argument(
        '--mode', 
        choices=['stdio', 'sse'], 
        default='stdio',
        help='Server mode: stdio (default) for MCP clients, sse for web applications'
    )
    parser.add_argument(
        '--host', 
        default='0.0.0.0',
        help='Host to bind to (SSE mode only, default: 0.0.0.0)'
    )
    parser.add_argument(
        '--port', 
        type=int, 
        default=8080,
        help='Port to listen on (SSE mode only, default: 8080)'
    )
    parser.add_argument(
        '--debug', 
        action='store_true',
        help='Enable debug mode with verbose logging'
    )
    parser.add_argument(
        '--log-level',
        choices=['DEBUG', 'INFO', 'WARNING', 'ERROR'],
        default='INFO',
        help='Set logging level (default: INFO)'
    )

    args = parser.parse_args()

    try:
        # Setup logging
        setup_logging(level=args.log_level, debug=args.debug)
        
        # Register all tools
        register_all_tools()

        logger.info(f"Starting MCP Template Server v0.1.0 in {args.mode} mode...")
        logger.info(f"Python version: {sys.version}")
        logger.info(f"Registered tools: {list(tool_handlers.keys())}")
        
        if args.mode == "sse":
            logger.info(f"SSE mode will be available at http://{args.host}:{args.port}/sse")

        # Run the server in the specified mode
        await run_server(args.mode, args.host, args.port, args.debug)

    except KeyboardInterrupt:
        logger.info("Server shutdown requested by user")
    except Exception as e:
        logger.exception(f"Failed to start server: {str(e)}")
        sys.exit(1)


if __name__ == "__main__":
    asyncio.run(main())