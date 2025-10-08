"""
Tests for the tool handler base class and example tools.
"""

import pytest
from mcp.types import TextContent
from mcp_template_server.tools.toolhandler import ToolHandler
from mcp_template_server.tools.example_tools import (
    EchoToolHandler,
    CalculatorToolHandler,
    TimezoneToolHandler,
    HttpGetToolHandler,
)


class TestToolHandler:
    """Test the base ToolHandler class."""
    
    def test_init_valid_name(self):
        """Test initialization with valid tool name."""
        class TestTool(ToolHandler):
            def get_tool_description(self):
                pass
            async def run_tool(self, args):
                pass
        
        tool = TestTool("test_tool")
        assert tool.name == "test_tool"
    
    def test_init_empty_name(self):
        """Test initialization with empty tool name raises error."""
        class TestTool(ToolHandler):
            def get_tool_description(self):
                pass
            async def run_tool(self, args):
                pass
        
        with pytest.raises(ValueError, match="Tool name cannot be empty"):
            TestTool("")
    
    def test_validate_required_args_success(self):
        """Test successful validation of required arguments."""
        class TestTool(ToolHandler):
            def get_tool_description(self):
                pass
            async def run_tool(self, args):
                pass
        
        tool = TestTool("test")
        args = {"param1": "value1", "param2": "value2"}
        
        # Should not raise
        tool.validate_required_args(args, ["param1", "param2"])
    
    def test_validate_required_args_missing(self):
        """Test validation fails when required args are missing."""
        class TestTool(ToolHandler):
            def get_tool_description(self):
                pass
            async def run_tool(self, args):
                pass
        
        tool = TestTool("test")
        args = {"param1": "value1"}
        
        with pytest.raises(RuntimeError, match="Missing required arguments: param2"):
            tool.validate_required_args(args, ["param1", "param2"])
    
    def test_validate_string_arg_success(self):
        """Test successful string argument validation."""
        class TestTool(ToolHandler):
            def get_tool_description(self):
                pass
            async def run_tool(self, args):
                pass
        
        tool = TestTool("test")
        args = {"text": "hello world"}
        
        result = tool.validate_string_arg(args, "text", min_length=5)
        assert result == "hello world"
    
    def test_validate_string_arg_too_short(self):
        """Test string validation fails when string is too short."""
        class TestTool(ToolHandler):
            def get_tool_description(self):
                pass
            async def run_tool(self, args):
                pass
        
        tool = TestTool("test")
        args = {"text": "hi"}
        
        with pytest.raises(RuntimeError, match="must be at least 5 characters long"):
            tool.validate_string_arg(args, "text", min_length=5)


class TestEchoTool:
    """Test the Echo tool handler."""
    
    @pytest.fixture
    def echo_tool(self):
        """Create an EchoToolHandler instance."""
        return EchoToolHandler()
    
    def test_init(self, echo_tool):
        """Test Echo tool initialization."""
        assert echo_tool.name == "echo"
    
    def test_get_tool_description(self, echo_tool):
        """Test Echo tool description."""
        description = echo_tool.get_tool_description()
        assert description.name == "echo"
        assert "echo" in description.description.lower()
        assert "text" in description.inputSchema["properties"]
    
    @pytest.mark.asyncio
    async def test_run_tool_basic(self, echo_tool):
        """Test basic echo functionality."""
        args = {"text": "Hello, World!"}
        result = await echo_tool.run_tool(args)
        
        assert len(result) == 1
        assert isinstance(result[0], TextContent)
        assert result[0].text == "Hello, World!"
    
    @pytest.mark.asyncio
    async def test_run_tool_with_prefix(self, echo_tool):
        """Test echo with prefix."""
        args = {"text": "World!", "prefix": "Hello,"}
        result = await echo_tool.run_tool(args)
        
        assert len(result) == 1
        assert isinstance(result[0], TextContent)
        assert result[0].text == "Hello, World!"
    
    @pytest.mark.asyncio
    async def test_run_tool_missing_text(self, echo_tool):
        """Test echo fails with missing text argument."""
        args = {}
        result = await echo_tool.run_tool(args)
        
        assert len(result) == 1
        assert isinstance(result[0], TextContent)
        assert "Error" in result[0].text


class TestCalculatorTool:
    """Test the Calculator tool handler."""
    
    @pytest.fixture
    def calc_tool(self):
        """Create a CalculatorToolHandler instance."""
        return CalculatorToolHandler()
    
    def test_init(self, calc_tool):
        """Test Calculator tool initialization."""
        assert calc_tool.name == "calculator"
    
    def test_get_tool_description(self, calc_tool):
        """Test Calculator tool description."""
        description = calc_tool.get_tool_description()
        assert description.name == "calculator"
        assert "arithmetic" in description.description.lower()
        assert all(prop in description.inputSchema["properties"] 
                  for prop in ["operation", "a", "b"])
    
    @pytest.mark.asyncio
    async def test_addition(self, calc_tool):
        """Test addition operation."""
        args = {"operation": "add", "a": 5, "b": 3}
        result = await calc_tool.run_tool(args)
        
        assert len(result) == 1
        assert isinstance(result[0], TextContent)
        assert "8" in result[0].text
    
    @pytest.mark.asyncio
    async def test_division(self, calc_tool):
        """Test division operation."""
        args = {"operation": "divide", "a": 10, "b": 2}
        result = await calc_tool.run_tool(args)
        
        assert len(result) == 1
        assert isinstance(result[0], TextContent)
        assert "5" in result[0].text
    
    @pytest.mark.asyncio
    async def test_division_by_zero(self, calc_tool):
        """Test division by zero error handling."""
        args = {"operation": "divide", "a": 10, "b": 0}
        result = await calc_tool.run_tool(args)
        
        assert len(result) == 1
        assert isinstance(result[0], TextContent)
        assert "divide by zero" in result[0].text.lower()
    
    @pytest.mark.asyncio
    async def test_invalid_operation(self, calc_tool):
        """Test invalid operation error handling."""
        args = {"operation": "invalid", "a": 1, "b": 2}
        result = await calc_tool.run_tool(args)
        
        assert len(result) == 1
        assert isinstance(result[0], TextContent)
        assert "Error" in result[0].text


class TestTimezoneTool:
    """Test the Timezone tool handler."""
    
    @pytest.fixture
    def timezone_tool(self):
        """Create a TimezoneToolHandler instance."""
        return TimezoneToolHandler()
    
    def test_init(self, timezone_tool):
        """Test Timezone tool initialization."""
        assert timezone_tool.name == "current_time"
    
    def test_get_tool_description(self, timezone_tool):
        """Test Timezone tool description."""
        description = timezone_tool.get_tool_description()
        assert description.name == "current_time"
        assert "time" in description.description.lower()
    
    @pytest.mark.asyncio
    async def test_default_utc(self, timezone_tool):
        """Test default UTC time."""
        args = {}
        result = await timezone_tool.run_tool(args)
        
        assert len(result) == 1
        assert isinstance(result[0], TextContent)
        assert "UTC" in result[0].text
    
    @pytest.mark.asyncio
    async def test_iso_format(self, timezone_tool):
        """Test ISO format output."""
        args = {"format": "iso"}
        result = await timezone_tool.run_tool(args)
        
        assert len(result) == 1
        assert isinstance(result[0], TextContent)
        # Should contain ISO format timestamp
        assert "T" in result[0].text


class TestHttpGetTool:
    """Test the HTTP GET tool handler."""
    
    @pytest.fixture
    def http_tool(self):
        """Create an HttpGetToolHandler instance."""
        return HttpGetToolHandler()
    
    def test_init(self, http_tool):
        """Test HTTP GET tool initialization."""
        assert http_tool.name == "http_get"
    
    def test_get_tool_description(self, http_tool):
        """Test HTTP GET tool description."""
        description = http_tool.get_tool_description()
        assert description.name == "http_get"
        assert "http" in description.description.lower()
        assert "url" in description.inputSchema["properties"]
    
    @pytest.mark.asyncio
    async def test_valid_url(self, http_tool):
        """Test with valid URL (simulated response)."""
        args = {"url": "https://api.example.com/data"}
        result = await http_tool.run_tool(args)
        
        assert len(result) == 1
        assert isinstance(result[0], TextContent)
        assert "status_code" in result[0].text
        assert "200" in result[0].text
    
    @pytest.mark.asyncio
    async def test_invalid_url(self, http_tool):
        """Test with invalid URL."""
        args = {"url": "not-a-url"}
        result = await http_tool.run_tool(args)
        
        assert len(result) == 1
        assert isinstance(result[0], TextContent)
        assert "Error" in result[0].text
    
    @pytest.mark.asyncio
    async def test_missing_url(self, http_tool):
        """Test with missing URL argument."""
        args = {}
        result = await http_tool.run_tool(args)
        
        assert len(result) == 1
        assert isinstance(result[0], TextContent)
        assert "Error" in result[0].text