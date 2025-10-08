# MCP Template Server

[![License](https://img.shields.io/badge/license-MIT-green.svg)](LICENSE)

A comprehensive template for building custom Model Context Protocol (MCP) servers in Python. This template provides a modular, extensible architecture with support for both stdio and SSE (Server-Sent Events) modes, making it easy to create powerful MCP servers for various use cases.

## Quick Start

### Installation

```bash
# Clone or download this template
git clone <your-repo-url>
cd mcp-template-server

# Install core dependencies
pip install -r requirements.txt

# For development (optional)
pip install -r requirements-dev.txt
```

### Basic Usage

```bash
source .venv/bin/activate

# Run in stdio mode (default) - for MCP clients like Claude Desktop
python -m mcp_template_server

# Run in SSE mode for web applications
python -m mcp_template_server --mode sse --port 8080

# Enable debug logging
python -m mcp_template_server --debug
```

### MCP Client Configuration

Add this configuration to your MCP client (e.g., Claude Desktop):

```json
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
```

## Template Example Tools

The template includes several example tools to demonstrate different patterns:

### 1. Echo Tool
Simple text echo functionality for testing.

```json
{
  "name": "echo",
  "description": "Echo back the provided text",
  "parameters": {
    "text": "Text to echo",
    "prefix": "Optional prefix"
  }
}
```

### 2. Calculator Tool
Basic arithmetic operations.

```json
{
  "name": "calculator",
  "description": "Perform arithmetic operations",
  "parameters": {
    "operation": "add|subtract|multiply|divide",
    "a": "First number",
    "b": "Second number"
  }
}
```

### 3. Current Time Tool
Get current time in different timezones.

```json
{
  "name": "current_time",
  "description": "Get current time in specified timezone",
  "parameters": {
    "timezone": "Timezone name (default: UTC)",
    "format": "iso|human|both"
  }
}
```

### 4. HTTP GET Tool
Make HTTP GET requests (demonstrates async operations).

```json
{
  "name": "http_get",
  "description": "Make HTTP GET requests",
  "parameters": {
    "url": "URL to request",
    "timeout": "Request timeout in seconds",
    "headers": "Optional HTTP headers"
  }
}
```

## Architecture

### Tool Handler Architecture

The template uses a modular tool handler system:

```python
from mcp_template_server.tools.toolhandler import ToolHandler
from mcp.types import Tool, TextContent

class MyCustomTool(ToolHandler):
    def __init__(self):
        super().__init__("my_tool")
    
    def get_tool_description(self) -> Tool:
        return Tool(
            name=self.name,
            description="Description of my tool",
            inputSchema={
                "type": "object",
                "properties": {
                    "param": {"type": "string", "description": "Parameter description"}
                },
                "required": ["param"]
            }
        )
    
    async def run_tool(self, args: dict) -> Sequence[TextContent]:
        # Validate arguments
        self.validate_required_args(args, ["param"])
        
        # Tool logic here
        result = f"Processed: {args['param']}"
        
        return [TextContent(type="text", text=result)]
```

## Development Guide

### Adding New Tools

1. **Create a new tool handler** in `src/mcp_template_server/tools/`:

```python
# my_new_tool.py
from .toolhandler import ToolHandler
from mcp.types import Tool, TextContent
from collections.abc import Sequence

class MyNewToolHandler(ToolHandler):
    def __init__(self):
        super().__init__("my_new_tool")
    
    def get_tool_description(self) -> Tool:
        # Define your tool schema
        pass
    
    async def run_tool(self, args: dict) -> Sequence[TextContent]:
        # Implement your tool logic
        pass
```

2. **Register the tool** in `server.py`:

```python
# In register_all_tools() function
from .tools.my_new_tool import MyNewToolHandler

def register_all_tools() -> None:
    add_tool_handler(MyNewToolHandler())
    # ... other tools
```

### Server Modes

#### Stdio Mode (Default)
For MCP clients like Claude Desktop:
```bash
python -m mcp_template_server
```

#### SSE Mode
For web applications:
```bash
python -m mcp_template_server --mode sse --host 0.0.0.0 --port 8080
```

SSE endpoints:
- `GET /sse` - SSE connection endpoint
- `POST /messages/` - Message endpoint for tool requests

## Configuration

### Environment Variables

You can use environment variables for configuration:

```bash
# Set log level
export MCP_LOG_LEVEL=DEBUG

# Set default server mode
export MCP_MODE=sse

# Set default port for SSE mode
export MCP_PORT=3000
```

### Logging Configuration

The server supports configurable logging:

```python
from mcp_template_server.utils import setup_logging

# Basic setup
setup_logging(level="INFO")

# Debug mode
setup_logging(level="DEBUG", debug=True)
```

## SSE Web Integration

For web applications, you can use the SSE mode:

## API Reference

### Tool Handler Base Class

All tools inherit from `ToolHandler`:

#### Methods

- `__init__(tool_name: str)`: Initialize with unique tool name
- `get_tool_description() -> Tool`: Return MCP tool schema (abstract)
- `run_tool(args: dict) -> Sequence[Content]`: Execute tool logic (abstract)
- `validate_required_args(args: dict, required: List[str])`: Validate required arguments
- `validate_string_arg(args: dict, field: str, min_length: int)`: Validate string argument

### Server Functions

- `add_tool_handler(handler: ToolHandler)`: Register a tool handler
- `get_tool_handler(name: str) -> ToolHandler`: Get tool handler by name
- `register_all_tools()`: Register all available tools
- `run_server(mode: str, host: str, port: int, debug: bool)`: Start the server

## Troubleshooting

### Common Issues

1. **Import errors**
   - Ensure all dependencies are installed: `pip install -r requirements.txt`
   - Check Python version: requires Python 3.9+

2. **SSE mode not working**
   - Check firewall settings for the specified port
   - Verify CORS settings if accessing from a different domain

3. **MCP client connection issues**
   - Verify Python path in MCP client configuration
   - Check that the server starts without errors
   - Ensure no other process is using the same port (SSE mode)

4. **Tool execution errors**
   - Check tool argument validation
   - Review server logs with `--debug` flag
   - Verify async/await usage in tool implementations

## Contributing

1. Fork the repository
2. Create a feature branch: `git checkout -b feature-name`
3. Make your changes
4. Add tests for new functionality
5. Run the test suite: `pytest`
6. Commit your changes: `git commit -am 'Add feature'`
7. Push to the branch: `git push origin feature-name`
8. Submit a pull request

### Development Setup

```bash
# Install development dependencies
pip install -r requirements-dev.txt

# Install pre-commit hooks (optional)
pre-commit install

# Run full test suite
pytest --cov=src/mcp_template_server

# Check code quality
black --check src/ tests/
flake8 src/ tests/
mypy src/
```

## License

This project is licensed under the MIT License - see the [LICENSE](LICENSE) file for details.

## Acknowledgments

- Inspired by the [MCP Weather Server](https://github.com/isdaniel/mcp_weather_server) architecture
- Built on the [Model Context Protocol](https://modelcontextprotocol.io/) specification
- Uses the [MCP Python SDK](https://github.com/modelcontextprotocol/python-sdk)
