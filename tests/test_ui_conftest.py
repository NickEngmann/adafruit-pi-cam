"""
Pytest configuration for adafruit-pi-cam tests.
"""

import pytest
import sys
import os

# Add the parent directory to path
sys.path.insert(0, os.path.join(os.path.dirname(__file__), '..'))

# Mock hardware dependencies for tests
@pytest.fixture(autouse=True)
def mock_hardware():
    """Auto-mock hardware dependencies for all tests."""
    from unittest.mock import MagicMock
    
    # Create mocks if not already created
    if 'pygame' not in sys.modules:
        sys.modules['pygame'] = MagicMock()
    
    if 'picamera' not in sys.modules:
        sys.modules['picamera'] = MagicMock()
    
    if 'pyexiv2' not in sys.modules:
        sys.modules['pyexiv2'] = MagicMock()
    
    # Mock SDL environment
    os.environ['SDL_VIDEODRIVER'] = 'fbcon'
    os.environ['SDL_FBDEV'] = '/dev/fb1'
    os.environ['SDL_MOUSEDRV'] = 'TSLIB'
    os.environ['SDL_MOUSEDEV'] = '/dev/input/touchscreen'
    
    yield
