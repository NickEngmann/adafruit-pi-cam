"""
Tests for camera_logic.py module.

These tests verify the core camera logic functions without requiring
hardware dependencies (picamera, pygame, etc.).
"""

import pytest
import os
import tempfile
import shutil

from camera_logic import (
    generate_image_filename,
    parse_image_number,
    validate_image_filename,
    read_image_numbers_list,
    find_next_image_number,
    wrap_image_number,
    CameraSettings,
    get_cache_directory,
    get_cache_filename,
    get_cache_full_path,
    get_full_image_path,
    build_dropbox_upload_command,
    get_uploader_script_path,
)


# ============================================================================
# Image Filename Tests
# ============================================================================

class TestImageFilenameGeneration:
    """Tests for filename generation functions."""
    
    def test_generate_image_filename_basic(self):
        """Test basic filename generation."""
        result = generate_image_filename('/home/pi/Photos', 42)
        assert result == '/home/pi/Photos/rpi_0042.jpg'
    
    def test_generate_image_filename_zero(self):
        """Test filename generation with zero."""
        result = generate_image_filename('/home/pi/Photos', 0)
        assert result == '/home/pi/Photos/rpi_0000.jpg'
    
    def test_generate_image_filename_large(self):
        """Test filename generation with large number."""
        result = generate_image_filename('/home/pi/Photos', 9999)
        assert result == '/home/pi/Photos/rpi_9999.jpg'
    
    def test_generate_image_filename_custom_path(self):
        """Test filename generation with custom path."""
        result = generate_image_filename('/boot/DCIM/CANON999', 1234)
        assert result == '/boot/DCIM/CANON999/rpi_1234.jpg'
    
    def test_parse_image_number_basic(self):
        """Test parsing a valid image number."""
        result = parse_image_number('rpi_0042.jpg')
        assert result == 42
    
    def test_parse_image_number_zero(self):
        """Test parsing zero."""
        result = parse_image_number('rpi_0000.jpg')
        assert result == 0
    
    def test_parse_image_number_invalid_extension(self):
        """Test parsing with wrong extension."""
        result = parse_image_number('rpi_0042.png')
        assert result is None
    
    def test_parse_image_number_wrong_prefix(self):
        """Test parsing with wrong prefix."""
        result = parse_image_number('photo_0042.jpg')
        assert result is None
    
    def test_parse_image_number_non_numeric(self):
        """Test parsing with non-numeric number."""
        result = parse_image_number('rpi_abc.jpg')
        assert result is None
    
    def test_validate_image_filename_valid(self):
        """Test validation of a valid filename."""
        assert validate_image_filename('rpi_0042.jpg') is True
    
    def test_validate_image_filename_zero(self):
        """Test validation with zero."""
        assert validate_image_filename('rpi_0000.jpg') is True
    
    def test_validate_image_filename_invalid_extension(self):
        """Test validation with wrong extension."""
        assert validate_image_filename('rpi_0042.png') is False
    
    def test_validate_image_filename_wrong_prefix(self):
        """Test validation with wrong prefix."""
        assert validate_image_filename('photo_0042.jpg') is False
    
    def test_validate_image_filename_wrong_length(self):
        """Test validation with wrong number length."""
        assert validate_image_filename('rpi_42.jpg') is False
        assert validate_image_filename('rpi_12345.jpg') is False


# ============================================================================
# Image Number Management Tests
# ============================================================================

class TestImageNumberManagement:
    """Tests for image number management functions."""
    
    def test_find_next_image_number_empty(self):
        """Test finding next number with empty list."""
        result = find_next_image_number([])
        assert result == 0
    
    def test_find_next_image_number_not_empty(self):
        """Test finding next number with non-empty list."""
        result = find_next_image_number([1, 2, 5])
        assert result == 6
    
    def test_find_next_image_number_with_gaps(self):
        """Test finding next number when there are gaps."""
        result = find_next_image_number([1, 5, 10])
        assert result == 11
    
    def test_wrap_image_number_within_limit(self):
        """Test wrapping when within limit."""
        result = wrap_image_number(5)
        assert result == 5
    
    def test_wrap_image_number_at_limit(self):
        """Test wrapping when at limit."""
        result = wrap_image_number(10000)
        assert result == 0
    
    def test_wrap_image_number_above_limit(self):
        """Test wrapping when above limit."""
        result = wrap_image_number(10001)
        assert result == 0


class TestReadImageNumbersList:
    """Tests for reading image numbers from directory."""
    
    def test_read_image_numbers_nonexistent_directory(self):
        """Test reading from non-existent directory."""
        result = read_image_numbers_list('/nonexistent/path')
        assert result == []
    
    def test_read_image_numbers_empty_directory(self, tmp_path):
        """Test reading from empty directory."""
        result = read_image_numbers_list(str(tmp_path))
        assert result == []
    
    def test_read_image_numbers_with_files(self, tmp_path):
        """Test reading from directory with files."""
        # Create some image files
        (tmp_path / 'rpi_0042.jpg').touch()
        (tmp_path / 'rpi_0001.jpg').touch()
        (tmp_path / 'rpi_9999.jpg').touch()
        
        result = read_image_numbers_list(str(tmp_path))
        assert result == [1, 42, 9999]
    
    def test_read_image_numbers_only_jpg(self, tmp_path):
        """Test that only .jpg files are read."""
        (tmp_path / 'rpi_0042.jpg').touch()
        (tmp_path / 'rpi_0042.png').touch()
        (tmp_path / 'photo_0042.jpg').touch()
        
        result = read_image_numbers_list(str(tmp_path))
        assert result == [42]
        assert len(result) == 1


# ============================================================================
# CameraSettings Tests
# ============================================================================

class TestCameraSettings:
    """Tests for CameraSettings class."""
    
    def test_settings_initialization(self):
        """Test default settings initialization."""
        settings = CameraSettings()
        assert settings.fx_mode == 0
        assert settings.iso_mode == 0
        assert settings.awb_mode == 0
        assert settings.quality_mode == 0
        assert settings.size_mode == 0
        assert settings.store_mode == 0
    
    def test_to_dict(self):
        """Test converting settings to dictionary."""
        settings = CameraSettings()
        settings.fx_mode = 2
        settings.iso_mode = 3
        settings.awb_mode = 1
        
        d = settings.to_dict()
        assert d['fx'] == 2
        assert d['iso'] == 3
        assert d['awb'] == 1
        assert d['quality'] == 0
        assert d['size'] == 0
        assert d['store'] == 0
    
    def test_from_dict_partial(self):
        """Test loading settings from partial dictionary."""
        settings = CameraSettings()
        settings.fx_mode = 0  # Default
        settings.iso_mode = 0
        
        d = {'fx': 5, 'iso': 7}
        settings.from_dict(d)
        
        assert settings.fx_mode == 5
        assert settings.iso_mode == 7
    
    def test_effect_modes_count(self):
        """Test that effect modes count is correct."""
        assert len(CameraSettings.EFFECTS) == 17
    
    def test_iso_settings_count(self):
        """Test that ISO settings count is correct."""
        assert len(CameraSettings.ISO_SETTINGS) == 8
    
    def test_awb_modes_count(self):
        """Test that AWB modes count is correct."""
        assert len(CameraSettings.AWB_MODES) == 10
    
    def test_size_options_count(self):
        """Test that size options count is correct."""
        assert len(CameraSettings.SIZE_OPTIONS) == 3
    
    def test_quality_options_count(self):
        """Test that quality options count is correct."""
        assert len(CameraSettings.QUALITY_OPTIONS) == 2
    
    def test_effect_names(self):
        """Test that effect names are strings."""
        assert CameraSettings.EFFECTS[0] == 'none'
        assert CameraSettings.EFFECTS[1] == 'sketch'
        assert CameraSettings.EFFECTS[-1] == 'solarize'
    
    def test_iso_values(self):
        """Test that ISO values are correct."""
        iso_values = [s[0] for s in CameraSettings.ISO_SETTINGS]
        assert 0 in iso_values
        assert 100 in iso_values
        assert 800 in iso_values
    
    def test_get_effect_name(self):
        """Test getting effect name."""
        settings = CameraSettings()
        settings.fx_mode = 2
        assert settings.get_effect_name() == 'gpen'
    
    def test_get_iso_value(self):
        """Test getting ISO value."""
        settings = CameraSettings()
        settings.iso_mode = 1
        assert settings.get_iso_value() == 100
        settings.iso_mode = 7
        assert settings.get_iso_value() == 800
    
    def test_get_iso_bar_position(self):
        """Test getting ISO bar position."""
        settings = CameraSettings()
        settings.iso_mode = 0
        assert settings.get_iso_bar_position() == 27
        settings.iso_mode = 1
        assert settings.get_iso_bar_position() == 64
    
    def test_get_awb_name(self):
        """Test getting AWB name."""
        settings = CameraSettings()
        settings.awb_mode = 0
        assert settings.get_awb_name() == 'auto'
        settings.awb_mode = 2
        assert settings.get_awb_name() == 'sunlight'
    
    def test_get_size_resolution_full(self):
        """Test getting full resolution."""
        settings = CameraSettings()
        settings.size_mode = 0
        assert settings.get_size_resolution('full') == (2592, 1944)
        settings.size_mode = 1
        assert settings.get_size_resolution('full') == (1920, 1080)
    
    def test_get_size_resolution_viewfinder(self):
        """Test getting viewfinder resolution."""
        settings = CameraSettings()
        settings.size_mode = 0
        assert settings.get_size_resolution('viewfinder') == (320, 240)
    
    def test_get_storage_path(self):
        """Test getting storage path."""
        settings = CameraSettings()
        assert settings.get_storage_path() == '/home/pi/Photos'
        settings.store_mode = 1
        assert settings.get_storage_path() == '/boot/DCIM/CANON999'
    
    def test_cycle_effect(self):
        """Test cycling effects."""
        settings = CameraSettings()
        settings.cycle_effect(1)
        assert settings.fx_mode == 1
        settings.cycle_effect(-1)
        assert settings.fx_mode == 0
    
    def test_cycle_effect_wrap_around(self):
        """Test effect cycling with wrap around."""
        settings = CameraSettings()
        settings.fx_mode = 16  # Last effect
        settings.cycle_effect(1)
        assert settings.fx_mode == 0  # Should wrap to first
    
    def test_cycle_iso(self):
        """Test cycling ISO."""
        settings = CameraSettings()
        settings.cycle_iso(1)
        assert settings.iso_mode == 1
    
    def test_cycle_iso_wrap_around(self):
        """Test ISO cycling with wrap around."""
        settings = CameraSettings()
        settings.iso_mode = 7  # Last ISO
        settings.cycle_iso(1)
        assert settings.iso_mode == 0
    
    def test_cycle_awb(self):
        """Test cycling AWB."""
        settings = CameraSettings()
        settings.cycle_awb(1)
        assert settings.awb_mode == 1
    
    def test_cycle_size(self):
        """Test cycling size."""
        settings = CameraSettings()
        settings.cycle_size(1)
        assert settings.size_mode == 1
    
    def test_cycle_quality(self):
        """Test cycling quality."""
        settings = CameraSettings()
        settings.cycle_quality(1)
        assert settings.quality_mode == 1
    
    def test_cycle_store(self):
        """Test cycling storage."""
        settings = CameraSettings()
        settings.cycle_store(1)
        assert settings.store_mode == 1


# ============================================================================
# Cache Management Tests
# ============================================================================

class TestCacheManagement:
    """Tests for cache-related functions."""
    
    def test_get_cache_directory(self):
        """Test cache directory path."""
        assert get_cache_directory() == '/home/pi/.cache/picam'
    
    def test_get_cache_filename(self):
        """Test cache filename generation."""
        result = get_cache_filename(42)
        assert result == '/home/pi/.cache/picam/rpi_0042'
    
    def test_get_cache_full_path(self):
        """Test full cache path with extension."""
        result = get_cache_full_path(42)
        assert result == '/home/pi/.cache/picam/rpi_0042.jpg'
    
    def test_get_cache_full_path_zero(self):
        """Test cache path with zero."""
        result = get_cache_full_path(0)
        assert result == '/home/pi/.cache/picam/rpi_0000.jpg'


# ============================================================================
# Dropbox Integration Tests
# ============================================================================

class TestDropboxIntegration:
    """Tests for Dropbox integration functions."""
    
    def test_get_uploader_script_path(self):
        """Test uploader script path."""
        assert get_uploader_script_path() == '/home/pi/Dropbox-Uploader/dropbox_uploader.sh'
    
    def test_build_dropbox_upload_command_with_config(self):
        """Test upload command with config file."""
        uploader = get_uploader_script_path()
        config = '/home/pi/.dropbox_uploader'
        image = '/home/pi/Photos/rpi_0042.jpg'
        
        result = build_dropbox_upload_command(uploader, config, image)
        expected = ('/home/pi/Dropbox-Uploader/dropbox_uploader.sh -f '
                   '/home/pi/.dropbox_uploader upload '
                   '/home/pi/Photos/rpi_0042.jpg Photos/rpi_0042.jpg')
        assert result == expected
    
    def test_build_dropbox_upload_command_without_config(self):
        """Test upload command without config file."""
        uploader = get_uploader_script_path()
        image = '/home/pi/Photos/rpi_0042.jpg'
        
        result = build_dropbox_upload_command(uploader, None, image)
        expected = ('/home/pi/Dropbox-Uploader/dropbox_uploader.sh upload '
                   '/home/pi/Photos/rpi_0042.jpg Photos/rpi_0042.jpg')
        assert result == expected


# ============================================================================
# Storage Path Tests
# ============================================================================

class TestStoragePath:
    """Tests for storage path functions."""
    
    def test_get_full_image_path(self):
        """Test full image path generation."""
        result = get_full_image_path(42, store_mode=0)
        assert result == '/home/pi/Photos/rpi_0042.jpg'
    
    def test_get_full_image_path_boot(self):
        """Test full image path with boot storage."""
        result = get_full_image_path(42, store_mode=1)
        assert result == '/boot/DCIM/CANON999/rpi_0042.jpg'
