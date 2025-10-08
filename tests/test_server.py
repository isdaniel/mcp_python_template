"""
Tests for server functionality and tool registration.
"""

import pytest
from unittest.mock import Mock, patch
from mcp_template_server.server import (
    add_tool_handler,
    get_tool_handler,
    get_all_tool_handlers,
    tool_handlers,
)
from mcp_template_server.tools.toolhandler import ToolHandler


class MockToolHandler(ToolHandler):
    """Mock tool handler for testing."""
    
    def __init__(self, name="mock_tool"):
        super().__init__(name)
    
    def get_tool_description(self):
        from mcp.types import Tool
        return Tool(
            name=self.name,
            description="Mock tool for testing",
            inputSchema={
                "type": "object",
                "properties": {
                    "test_param": {"type": "string"}
                },
                "required": ["test_param"]
            }
        )
    
    async def run_tool(self, args):
        from mcp.types import TextContent
        return [TextContent(type="text", text=f"Mock result: {args.get('test_param', 'no param')}")]


class TestServerFunctions:
    """Test server utility functions."""
    
    def setup_method(self):
        """Clear tool handlers before each test."""
        global tool_handlers
        tool_handlers.clear()
    
    def test_add_tool_handler(self):
        """Test adding a tool handler."""
        handler = MockToolHandler("test_tool")
        add_tool_handler(handler)
        
        assert "test_tool" in tool_handlers
        assert tool_handlers["test_tool"] is handler
    
    def test_add_duplicate_tool_handler(self):
        """Test adding a duplicate tool handler raises error."""
        handler1 = MockToolHandler("test_tool")
        handler2 = MockToolHandler("test_tool")
        
        add_tool_handler(handler1)
        
        with pytest.raises(ValueError, match="already registered"):
            add_tool_handler(handler2)
    
    def test_get_tool_handler_exists(self):
        """Test getting an existing tool handler."""
        handler = MockToolHandler("test_tool")
        add_tool_handler(handler)
        
        retrieved = get_tool_handler("test_tool")
        assert retrieved is handler
    
    def test_get_tool_handler_not_exists(self):
        """Test getting a non-existent tool handler returns None."""
        retrieved = get_tool_handler("nonexistent_tool")
        assert retrieved is None
    
    def test_get_all_tool_handlers(self):
        """Test getting all tool handlers."""
        handler1 = MockToolHandler("tool1")
        handler2 = MockToolHandler("tool2")
        
        add_tool_handler(handler1)
        add_tool_handler(handler2)
        
        all_handlers = get_all_tool_handlers()
        assert len(all_handlers) == 2
        assert "tool1" in all_handlers
        assert "tool2" in all_handlers
        assert all_handlers["tool1"] is handler1
        assert all_handlers["tool2"] is handler2


class TestMCPServerIntegration:
    """Test MCP server integration."""
    
    def setup_method(self):
        """Clear tool handlers before each test."""
        global tool_handlers
        tool_handlers.clear()
    
    @pytest.mark.asyncio
    async def test_list_tools_empty(self):
        """Test listing tools when no tools are registered."""
        from mcp_template_server.server import list_tools
        
        tools = await list_tools()
        assert tools == []
    
    @pytest.mark.asyncio
    async def test_list_tools_with_handlers(self):
        """Test listing tools with registered handlers."""
        from mcp_template_server.server import list_tools
        
        handler = MockToolHandler("test_tool")
        add_tool_handler(handler)
        
        tools = await list_tools()
        assert len(tools) == 1
        assert tools[0].name == "test_tool"
    
    @pytest.mark.asyncio
    async def test_call_tool_success(self):
        """Test successful tool execution."""
        from mcp_template_server.server import call_tool
        from mcp.types import TextContent
        
        handler = MockToolHandler("test_tool")
        add_tool_handler(handler)
        
        result = await call_tool("test_tool", {"test_param": "hello"})
        
        assert len(result) == 1
        assert isinstance(result[0], TextContent)
        assert "Mock result: hello" in result[0].text
    
    @pytest.mark.asyncio
    async def test_call_tool_not_found(self):
        """Test calling a non-existent tool."""
        from mcp_template_server.server import call_tool
        from mcp.types import TextContent
        
        result = await call_tool("nonexistent_tool", {})
        
        assert len(result) == 1
        assert isinstance(result[0], TextContent)
        assert "Unknown tool" in result[0].text
    
    @pytest.mark.asyncio
    async def test_call_tool_invalid_arguments(self):
        """Test calling a tool with invalid arguments."""
        from mcp_template_server.server import call_tool
        from mcp.types import TextContent
        
        handler = MockToolHandler("test_tool")
        add_tool_handler(handler)
        
        # Pass non-dict arguments
        result = await call_tool("test_tool", "invalid")
        
        assert len(result) == 1
        assert isinstance(result[0], TextContent)
        assert "Arguments must be a dictionary" in result[0].text


@pytest.mark.asyncio
async def test_register_all_tools():
    """Test the register_all_tools function."""
    from mcp_template_server.server import register_all_tools
    
    # Clear existing handlers
    global tool_handlers
    tool_handlers.clear()
    
    register_all_tools()
    
    # Should have registered the example tools
    expected_tools = ["echo", "calculator", "current_time", "http_get"]
    for tool_name in expected_tools:
        assert tool_name in tool_handlers
    
    assert len(tool_handlers) == len(expected_tools)