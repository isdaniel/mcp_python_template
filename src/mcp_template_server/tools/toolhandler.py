"""
Base ToolHandler class for extensible MCP tool management.

This module provides the abstract base class for all MCP tool handlers,
ensuring a consistent interface for tool registration, description, and execution.
This architecture follows the pattern from mcp-gsuite for easy extension.
"""

from abc import ABC, abstractmethod
from collections.abc import Sequence
from typing import Any, Dict, List
from mcp.types import (
    Tool,
    TextContent,
    ImageContent,
    EmbeddedResource,
)


class ToolHandler(ABC):
    """
    Abstract base class for all MCP tool handlers.
    
    This provides a consistent interface for tool registration,
    description, and execution across the MCP server. All tool
    handlers should inherit from this class and implement the
    required abstract methods.
    
    Attributes:
        name (str): Unique identifier for this tool
    """
    
    def __init__(self, tool_name: str):
        """
        Initialize a tool handler with a unique name.
        
        Args:
            tool_name: Unique identifier for this tool
            
        Raises:
            ValueError: If tool_name is empty or None
        """
        if not tool_name or not tool_name.strip():
            raise ValueError("Tool name cannot be empty")
        self.name = tool_name.strip()
    
    @abstractmethod
    def get_tool_description(self) -> Tool:
        """
        Return the MCP Tool description for this handler.
        
        This method must be implemented by each tool handler to define
        the tool's schema, parameters, and documentation. The returned
        Tool object will be used by MCP clients to understand how to
        call this tool.
        
        Returns:
            Tool: MCP Tool object with schema and metadata
            
        Example:
            return Tool(
                name=self.name,
                description="Description of what this tool does",
                inputSchema={
                    "type": "object",
                    "properties": {
                        "param1": {
                            "type": "string",
                            "description": "Description of param1"
                        }
                    },
                    "required": ["param1"]
                }
            )
        """
        raise NotImplementedError("Each tool handler must implement get_tool_description")
    
    @abstractmethod
    async def run_tool(self, args: Dict[str, Any]) -> Sequence[TextContent | ImageContent | EmbeddedResource]:
        """
        Execute the tool with provided arguments.
        
        This method contains the actual logic for the tool's functionality.
        It should be async to support external API calls and other async operations.
        
        Args:
            args: Dictionary of arguments passed to the tool
            
        Returns:
            Sequence of MCP content objects (text, image, or embedded resources)
            
        Raises:
            RuntimeError: For missing required arguments or execution errors
            ValueError: For invalid argument values
            
        Example:
            async def run_tool(self, args: dict) -> Sequence[TextContent]:
                self.validate_required_args(args, ["param1"])
                result = await some_async_operation(args["param1"])
                return [TextContent(type="text", text=str(result))]
        """
        raise NotImplementedError("Each tool handler must implement run_tool")
    
    def validate_required_args(self, args: Dict[str, Any], required_fields: List[str]) -> None:
        """
        Validate that all required arguments are present and not None.
        
        Args:
            args: Dictionary of provided arguments
            required_fields: List of required field names
            
        Raises:
            RuntimeError: If any required field is missing or None
        """
        missing_fields = []
        for field in required_fields:
            if field not in args or args[field] is None:
                missing_fields.append(field)
        
        if missing_fields:
            raise RuntimeError(f"Missing required arguments: {', '.join(missing_fields)}")
    
    def validate_string_arg(self, args: Dict[str, Any], field_name: str, min_length: int = 1) -> str:
        """
        Validate that a string argument is present and meets requirements.
        
        Args:
            args: Dictionary of provided arguments
            field_name: Name of the field to validate
            min_length: Minimum required length for the string
            
        Returns:
            str: The validated string value
            
        Raises:
            RuntimeError: If field is missing, not a string, or too short
        """
        if field_name not in args:
            raise RuntimeError(f"Missing required argument: {field_name}")
        
        value = args[field_name]
        if not isinstance(value, str):
            raise RuntimeError(f"Argument '{field_name}' must be a string, got {type(value).__name__}")
        
        if len(value.strip()) < min_length:
            raise RuntimeError(f"Argument '{field_name}' must be at least {min_length} characters long")
        
        return value.strip()
    
    def __str__(self) -> str:
        """String representation of the tool handler."""
        return f"{self.__class__.__name__}(name='{self.name}')"
    
    def __repr__(self) -> str:
        """Developer representation of the tool handler."""
        return f"{self.__class__.__name__}(tool_name='{self.name}')"