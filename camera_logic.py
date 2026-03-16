#!/usr/bin/env python3
"""Camera logic module for adafruit-pi-cam.

This module contains the core business logic for the camera application,
extracted from cam.py to make it testable without hardware dependencies.
"""

import os
import json
import fnmatch
from datetime import datetime


# ============================================================================
# Image Filename Generation
# ============================================================================

def generate_image_filename(base_path, image_number):
    """Generate a full image filename from a base path and image number.
    
    Args:
        base_path: The directory path where images are stored.
        image_number: The integer image number (e.g., 42).
    
    Returns:
        A string filename in format: {base_path}/rpi_XXXX.jpg
    
    Example:
        >>> generate_image_filename('/home/pi/Photos', 42)
        '/home/pi/Photos/rpi_0042.jpg'
    """
    filename = 'rpi_{:04d}.jpg'.format(image_number)
    return os.path.join(base_path, filename)


def parse_image_number(filename):
    """Extract the image number from a filename.
    
    Args:
        filename: A string like 'rpi_0042.jpg'.
    
    Returns:
        An integer representing the image number, or None if the format is
        invalid.
    
    Example:
        >>> parse_image_number('rpi_0042.jpg')
        42
    """
    if not filename.endswith('.jpg'):
        return None
    
    basename = filename[:-4]  # Remove .jpg
    if not basename.startswith('rpi_'):
        return None
    
    number_str = basename[4:]  # Get everything after 'rpi_'
    if not number_str.isdigit():
        return None
    
    return int(number_str)


def validate_image_filename(filename):
    """Validate that a filename follows the expected pattern.
    
    Args:
        filename: A string filename to validate.
    
    Returns:
        True if the filename matches the pattern 'rpi_XXXX.jpg' where X is
        a digit, False otherwise.
    
    Example:
        >>> validate_image_filename('rpi_0042.jpg')
        True
        >>> validate_image_filename('photo_0042.jpg')
        False
    """
    if not filename.endswith('.jpg'):
        return False
    
    basename = filename[:-4]
    if not basename.startswith('rpi_'):
        return False
    
    number_part = basename[4:]
    if not number_part.isdigit():
        return False
    
    if len(number_part) != 4:
        return False
    
    return True


# ============================================================================
# Image Number Management
# ============================================================================

def read_image_numbers_list(directory_path):
    """Read existing image numbers from a directory.
    
    Scans the directory for files matching 'rpi_XXXX.jpg' pattern and
    returns a sorted list of the extracted numbers.
    
    Args:
        directory_path: Path to the directory containing images.
    
    Returns:
        A sorted list of integers representing image numbers.
    
    Example:
        # Given files: rpi_0001.jpg, rpi_0042.jpg, rpi_0099.jpg
        # Returns: [1, 42, 99]
    """
    image_numbers = []
    
    if not os.path.isdir(directory_path):
        return image_numbers
    
    try:
        for filename in os.listdir(directory_path):
            if fnmatch.fnmatch(filename, 'rpi_[0-9][0-9][0-9][0-9].jpg'):
                number = int(filename[4:8])
                image_numbers.append(number)
    except OSError:
        pass
    
    image_numbers.sort()
    return image_numbers


def find_next_image_number(existing_numbers):
    """Find the next available image number.
    
    Args:
        existing_numbers: A list of integers representing existing image
                         numbers.
    
    Returns:
        The next available image number, starting from 0 if the list is
        empty.
    
    Example:
        >>> find_next_image_number([1, 2, 5])
        6
    """
    if not existing_numbers:
        return 0
    
    max_number = max(existing_numbers)
    return max_number + 1


def wrap_image_number(current_number, max_value=10000):
    """Wrap an image number if it exceeds the maximum.
    
    This simulates the behavior of cycling through image numbers when
    reaching the maximum.
    
    Args:
        current_number: The current image number.
        max_value: The maximum number before wrapping (default 10000).
    
    Returns:
        The wrapped number if current_number >= max_value, otherwise
        current_number.
    
    Example:
        >>> wrap_image_number(5)
        5
        >>> wrap_image_number(10000)
        0
    """
    if current_number >= max_value:
        return 0
    return current_number


# ============================================================================
# Camera Settings Management
# ============================================================================

class CameraSettings:
    """Container for camera settings with save/load functionality.
    
    This class manages camera configuration including:
    - Image effects
    - ISO settings
    - Auto white balance modes
    - Quality settings
    - Size settings
    - Storage location
    """
    
    # Image effects data
    EFFECTS = [
        'none', 'sketch', 'gpen', 'pastel', 'watercolor', 'oilpaint', 'hatch',
        'negative', 'colorswap', 'posterise', 'denoise', 'blur', 'film',
        'washedout', 'emboss', 'cartoon', 'solarize'
    ]
    
    # ISO settings: [ISO value, indicator X position]
    ISO_SETTINGS = [
        [0, 27], [100, 64], [200, 97], [320, 137],
        [400, 164], [500, 197], [640, 244], [800, 297]
    ]
    
    # Auto white balance modes
    AWB_MODES = [
        'auto', 'off', 'sunlight', 'cloudy', 'shade',
        'tungsten', 'fluorescent', 'incandescent', 'flash', 'horizon'
    ]
    
    # Quality options
    QUALITY_OPTIONS = ['jpg', 'jpg+raw']
    
    # Size options: [(full_resolution, viewfinder_resolution), ...]
    SIZE_OPTIONS = [
        [(2592, 1944), (320, 240)],  # Large
        [(1920, 1080), (320, 180)],  # Med
        [(1440, 1080), (320, 240)],  # Small
    ]
    
    # Storage paths
    STORAGE_PATHS = [
        '/home/pi/Photos',      # Photos folder
        '/boot/DCIM/CANON999',  # Boot partition
        '/home/pi/Photos',      # Dropbox (uses Photos folder)
    ]
    
    def __init__(self):
        """Initialize settings with default values."""
        self.fx_mode = 0
        self.iso_mode = 0
        self.awb_mode = 0
        self.quality_mode = 0
        self.size_mode = 0
        self.store_mode = 0
    
    def to_dict(self):
        """Convert settings to a dictionary for serialization.
        
        Returns:
            A dictionary containing all setting values.
        """
        return {
            'fx': self.fx_mode,
            'iso': self.iso_mode,
            'awb': self.awb_mode,
            'quality': self.quality_mode,
            'size': self.size_mode,
            'store': self.store_mode,
        }
    
    def from_dict(self, data):
        """Load settings from a dictionary.
        
        Args:
            data: A dictionary containing setting values. Only keys that
                  exist in the dictionary will be updated.
        """
        if 'fx' in data:
            self.fx_mode = data['fx']
        if 'iso' in data:
            self.iso_mode = data['iso']
        if 'awb' in data:
            self.awb_mode = data['awb']
        if 'quality' in data:
            self.quality_mode = data['quality']
        if 'size' in data:
            self.size_mode = data['size']
        if 'store' in data:
            self.store_mode = data['store']
    
    def get_effect_name(self):
        """Get the human-readable name of the current effect.
        
        Returns:
            A string containing the effect name.
        """
        return self.EFFECTS[self.fx_mode]
    
    def get_iso_value(self):
        """Get the ISO value for the current mode.
        
        Returns:
            An integer representing the ISO value.
        """
        return self.ISO_SETTINGS[self.iso_mode][0]
    
    def get_iso_bar_position(self):
        """Get the X position for the ISO bar indicator.
        
        Returns:
            An integer representing the X position.
        """
        return self.ISO_SETTINGS[self.iso_mode][1]
    
    def get_awb_name(self):
        """Get the human-readable name of the current AWB mode.
        
        Returns:
            A string containing the AWB mode name.
        """
        return self.AWB_MODES[self.awb_mode]
    
    def get_size_resolution(self, mode='full'):
        """Get the resolution for the current size setting.
        
        Args:
            mode: Either 'full' for full resolution or 'viewfinder' for
                  viewfinder resolution.
        
        Returns:
            A tuple (width, height) representing the resolution.
        """
        size_data = self.SIZE_OPTIONS[self.size_mode]
        if mode == 'full':
            return size_data[0]
        return size_data[1]
    
    def get_storage_path(self):
        """Get the storage path for the current store mode.
        
        Returns:
            A string path to the storage location.
        """
        return self.STORAGE_PATHS[self.store_mode]
    
    def cycle_effect(self, direction=1):
        """Cycle to the next or previous effect.
        
        Args:
            direction: 1 for next, -1 for previous.
        """
        self.fx_mode = (self.fx_mode + direction) % len(self.EFFECTS)
    
    def cycle_iso(self, direction=1):
        """Cycle to the next or previous ISO setting.
        
        Args:
            direction: 1 for next, -1 for previous.
        """
        self.iso_mode = (self.iso_mode + direction) % len(self.ISO_SETTINGS)
    
    def cycle_awb(self, direction=1):
        """Cycle to the next or previous AWB mode.
        
        Args:
            direction: 1 for next, -1 for previous.
        """
        self.awb_mode = (self.awb_mode + direction) % len(self.AWB_MODES)
    
    def cycle_size(self, direction=1):
        """Cycle to the next or previous size setting.
        
        Args:
            direction: 1 for next, -1 for previous.
        """
        self.size_mode = (self.size_mode + direction) % len(self.SIZE_OPTIONS)
    
    def cycle_quality(self, direction=1):
        """Cycle to the next or previous quality setting.
        
        Args:
            direction: 1 for next, -1 for previous.
        """
        self.quality_mode = (self.quality_mode + direction) % len(self.QUALITY_OPTIONS)
    
    def cycle_store(self, direction=1):
        """Cycle to the next or previous storage location.
        
        Args:
            direction: 1 for next, -1 for previous.
        """
        self.store_mode = (self.store_mode + direction) % len(self.STORAGE_PATHS)


# ============================================================================
# File Path Management
# ============================================================================

def get_cache_directory():
    """Get the cache directory path for thumbnails.
    
    Returns:
        A string path to the cache directory.
    """
    return '/home/pi/.cache/picam'


def get_cache_filename(image_number):
    """Generate the cache filename for an image number.
    
    Args:
        image_number: The integer image number.
    
    Returns:
        A string path to the cache file without extension.
    """
    cache_dir = get_cache_directory()
    return os.path.join(cache_dir, 'rpi_{:04d}'.format(image_number))


def get_full_image_path(image_number, store_mode=0):
    """Get the full path to an image file.
    
    Args:
        image_number: The integer image number.
        store_mode: The storage mode (0=Photos, 1=Boot, 2=Dropbox).
    
    Returns:
        A string path to the image file.
    """
    storage_paths = [
        '/home/pi/Photos',      # Photos folder
        '/boot/DCIM/CANON999',  # Boot partition
        '/home/pi/Photos',      # Dropbox (uses Photos folder)
    ]
    base_path = storage_paths[store_mode]
    return generate_image_filename(base_path, image_number)


def get_cache_full_path(image_number):
    """Get the full path to a cached image (with .jpg extension).
    
    Args:
        image_number: The integer image number.
    
    Returns:
        A string path to the cache file with .jpg extension.
    """
    cache_path = get_cache_filename(image_number)
    return cache_path + '.jpg'


# ============================================================================
# Dropbox Integration
# ============================================================================

def get_uploader_script_path():
    """Get the path to the Dropbox uploader script.
    
    Returns:
        A string path to the uploader script.
    """
    return '/home/pi/Dropbox-Uploader/dropbox_uploader.sh'


def get_uploader_config_path():
    """Get the path to the Dropbox uploader config file.
    
    Returns:
        A string path to the config file, or None if not available.
    """
    return '/home/pi/.dropbox_uploader'


def build_dropbox_upload_command(uploader_path, config_path, image_path):
    """Build the command for uploading to Dropbox.
    
    Args:
        uploader_path: Path to the uploader script.
        config_path: Path to the config file, or None.
        image_path: Path to the image file to upload.
    
    Returns:
        A string containing the upload command.
    """
    filename = os.path.basename(image_path)
    
    if config_path:
        return '{} -f {} upload {} Photos/{}'.format(
            uploader_path, config_path, image_path, filename)
    else:
        return '{} upload {} Photos/{}'.format(
            uploader_path, image_path, filename)
