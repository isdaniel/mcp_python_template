"""
Tests for utility functions.
"""

import pytest
import logging
from mcp_template_server.utils import setup_logging


class TestUtilityFunctions:
    """Test utility functions."""
    
    def test_setup_logging_default(self):
        """Test setup_logging with default parameters."""
        setup_logging()
        logger = logging.getLogger("mcp-template")
        assert logger.level == logging.INFO
    
    def test_setup_logging_debug_mode(self):
        """Test setup_logging with debug mode enabled."""
        setup_logging(debug=True)
        logger = logging.getLogger("mcp-template")
        assert logger.level == logging.DEBUG
    
    def test_setup_logging_custom_level(self):
        """Test setup_logging with custom log level."""
        setup_logging(level="WARNING")
        logger = logging.getLogger("mcp-template")
        assert logger.level == logging.WARNING
    
    def test_setup_logging_invalid_level(self):
        """Test setup_logging with invalid log level defaults to INFO."""
        setup_logging(level="INVALID")
        logger = logging.getLogger("mcp-template")
        assert logger.level == logging.INFO