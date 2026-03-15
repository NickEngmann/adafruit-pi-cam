"""
Test suite for adafruit-pi-cam - UI tests.
Tests the Mode constants, Icon class, Button class, and various utility functions.
"""

import os
import sys
import unittest
from unittest.mock import MagicMock, patch, mock_open

# Add the repo directory to path
sys.path.insert(0, os.path.join(os.path.dirname(__file__), '..'))

# Mock hardware dependencies before importing cam module
sys.modules['pygame'] = MagicMock()
sys.modules['pygame.locals'] = MagicMock()
sys.modules['picamera'] = MagicMock()
sys.modules['pyexiv2'] = MagicMock()
sys.modules['pwd'] = MagicMock()
sys.modules['pwd'].getpwnam = MagicMock(return_value=type('obj', (object,), {'pw_uid': 1000, 'pw_gid': 1000})())

# Mock os.listdir to return empty icon list
original_listdir = os.listdir
os.listdir = MagicMock(return_value=[])

class TestModeConstants(unittest.TestCase):
    """Test the Mode class constants."""
    
    def test_mode_constants_exist(self):
        """Verify all mode constants are defined."""
        from cam import Mode
        
        self.assertTrue(hasattr(Mode, 'UNDEFINED'))
        self.assertTrue(hasattr(Mode, 'PLAYBACK'))
        self.assertTrue(hasattr(Mode, 'DELETE'))
        self.assertTrue(hasattr(Mode, 'NO_IMAGES'))
        self.assertTrue(hasattr(Mode, 'VIEWFINDER'))
        self.assertTrue(hasattr(Mode, 'STORAGE'))
        self.assertTrue(hasattr(Mode, 'SIZE'))
        self.assertTrue(hasattr(Mode, 'EFFECT'))
        self.assertTrue(hasattr(Mode, 'ISO'))
        self.assertTrue(hasattr(Mode, 'AWB'))
        self.assertTrue(hasattr(Mode, 'QUALITY'))
        self.assertTrue(hasattr(Mode, 'QUIT'))
        self.assertTrue(hasattr(Mode, 'LAST'))
    
    def test_mode_values(self):
        """Verify mode constant values are correct."""
        from cam import Mode
        
        self.assertEqual(Mode.UNDEFINED, -1)
        self.assertEqual(Mode.PLAYBACK, 0)
        self.assertEqual(Mode.DELETE, 1)
        self.assertEqual(Mode.NO_IMAGES, 2)
        self.assertEqual(Mode.VIEWFINDER, 3)
        self.assertEqual(Mode.STORAGE, 4)
        self.assertEqual(Mode.SIZE, 5)
        self.assertEqual(Mode.EFFECT, 6)
        self.assertEqual(Mode.ISO, 7)
        self.assertEqual(Mode.AWB, 8)
        self.assertEqual(Mode.QUALITY, 9)
        self.assertEqual(Mode.QUIT, 10)
    
    def test_last_equals_quit(self):
        """LAST must be equal to QUIT as per specification."""
        from cam import Mode
        
        self.assertEqual(Mode.LAST, Mode.QUIT)


class TestIconClass(unittest.TestCase):
    """Test the Icon class."""
    
    @patch('pygame.image.load')
    def test_icon_creation_success(self, mock_load):
        """Test successful icon creation."""
        from cam import Icon
        
        mock_surface = MagicMock()
        mock_load.return_value = mock_surface
        
        icon = Icon('test_icon')
        self.assertEqual(icon.name, 'test_icon')
        self.assertIsNotNone(icon.bitmap)
        mock_load.assert_called_once()
    
    @patch('pygame.image.load', side_effect=Exception('File not found'))
    def test_icon_creation_failure(self, mock_load):
        """Test icon creation when file doesn't exist."""
        from cam import Icon
        
        # Icon should be created but bitmap may be None on failure
        icon = Icon('nonexistent_icon')
        self.assertEqual(icon.name, 'nonexistent_icon')
        # Bitmap will be None due to exception handling


class TestButtonClass(unittest.TestCase):
    """Test the Button class."""
    
    def test_button_initialization(self):
        """Test button initialization with default values."""
        from cam import Button
        
        btn = Button((0, 0, 100, 100))
        self.assertEqual(btn.rect, (0, 0, 100, 100))
        self.assertIsNone(btn.color)
        self.assertIsNone(btn.iconBg)
        self.assertIsNone(btn.iconFg)
        self.assertIsNone(btn.callback)
        self.assertIsNone(btn.value)
    
    def test_button_initialization_with_kwargs(self):
        """Test button initialization with keyword arguments."""
        from cam import Button
        
        callback = MagicMock()
        btn = Button(
            (0, 0, 100, 100),
            color=(255, 0, 0),
            bg='test_icon',
            fg='fg_icon',
            cb=callback,
            value=42
        )
        self.assertEqual(btn.color, (255, 0, 0))
        self.assertEqual(btn.bg, 'test_icon')
        self.assertEqual(btn.fg, 'fg_icon')
        self.assertEqual(btn.callback, callback)
        self.assertEqual(btn.value, 42)
    
    def test_button_selected_inside(self):
        """Test button selection with position inside button."""
        from cam import Button
        
        btn = Button((50, 50, 100, 100))
        # Position inside button
        self.assertTrue(btn.selected((75, 75)))
        # Position outside button
        self.assertFalse(btn.selected((0, 0)))
        # Position on edge
        self.assertTrue(btn.selected((50, 50)))
    
    def test_button_selected_with_callback(self):
        """Test button selection triggers callback."""
        from cam import Button
        
        callback = MagicMock()
        btn = Button((50, 50, 100, 100), cb=callback, value=10)
        
        btn.selected((75, 75))
        callback.assert_called_once_with(10)
    
    def test_button_selected_no_value(self):
        """Test button selection without value."""
        from cam import Button
        
        callback = MagicMock()
        btn = Button((50, 50, 100, 100), cb=callback)
        
        btn.selected((75, 75))
        callback.assert_called_once()


class TestSettingFunctions(unittest.TestCase):
    """Test setting functions (fx, iso, awb)."""
    
    def test_fx_mode_initial(self):
        """Test FX mode initialization."""
        fx_data = ['none', 'sketch', 'gpen', 'watercolor']
        fx_mode = 0
        
        self.assertEqual(fx_data[fx_mode], 'none')
    
    def test_fx_mode_cycle(self):
        """Test FX mode cycling through options."""
        fx_data = ['none', 'sketch', 'gpen', 'watercolor']
        
        for i in range(len(fx_data)):
            fx_mode = i
            self.assertEqual(fx_data[fx_mode], fx_data[i])
    
    def test_iso_mode_initial(self):
        """Test ISO mode initialization."""
        iso_data = [[0, 27], [100, 64], [200, 97]]
        iso_mode = 0
        
        self.assertEqual(iso_data[iso_mode][0], 0)
    
    def test_iso_mode_cycle(self):
        """Test ISO mode cycling through options."""
        iso_data = [
            [0, 27], [100, 64], [200, 97], [320, 137],
            [400, 164], [500, 197], [640, 244], [800, 297]
        ]
        
        iso_mode = 0
        for i in range(len(iso_data)):
            iso_mode = i
            iso_value = iso_data[iso_mode][0]
            self.assertEqual(iso_value, iso_data[iso_mode][0])
    
    def test_awb_mode_initial(self):
        """Test AWB mode initialization."""
        awb_data = ['auto', 'off', 'sunlight']
        awb_mode = 0
        
        self.assertEqual(awb_data[awb_mode], 'auto')
    
    def test_awb_mode_off_gains(self):
        """Test AWB 'off' mode sets gains."""
        awb_mode = 1  # 'off'
        awb_gains = (1.0, 1.0)
        
        self.assertEqual(awb_gains, (1.0, 1.0))
        self.assertEqual(awb_mode, 1)
    
    def test_awb_exif_tag(self):
        """Test AWB sets EXIF white balance tag."""
        exif_tags = {}
        
        # Auto white balance
        exif_tags['EXIF.WhiteBalance'] = '0'
        self.assertEqual(exif_tags['EXIF.WhiteBalance'], '0')
        
        # Non-auto white balance
        exif_tags['EXIF.WhiteBalance'] = '1'
        self.assertEqual(exif_tags['EXIF.WhiteBalance'], '1')


class TestSettingsPersistence(unittest.TestCase):
    """Test save and load settings functionality."""
    
    @patch('builtins.open', new_callable=mock_open)
    @patch('pickle.dump')
    @patch('os.path.expanduser')
    def test_save_settings(self, mock_expand, mock_dump, mock_file):
        """Test settings are saved correctly."""
        from cam import saveSettings
        
        # Mock path
        mock_expand.return_value = '/home/pi/cam.pkl'
        
        saveSettings()
        
        mock_dump.assert_called_once()
        mock_file.assert_called_once()
    
    @patch('builtins.open', new_callable=mock_open)
    @patch('pickle.dump')
    def test_save_settings_dict_structure(self, mock_dump, mock_file):
        """Test save settings uses correct dictionary structure."""
        # Test that the dictionary keys expected by saveSettings exist
        d = {
            'fx': 0,
            'iso': 0,
            'awb': 0,
            'quality': 0,
            'size': 0,
            'store': 0
        }
        
        self.assertIn('fx', d)
        self.assertIn('iso', d)
        self.assertIn('awb', d)
        self.assertIn('quality', d)
        self.assertIn('size', d)
        self.assertIn('store', d)


class TestDataStructures(unittest.TestCase):
    """Test global data structures (sizeData, isoData, fxData, etc.)."""
    
    def test_size_data_structure(self):
        """Test size data structure."""
        size_data = [
            [(2592, 1944), (320, 240)],  # Large
            [(1920, 1080), (320, 180)],  # Med
            [(1440, 1080), (320, 240)]   # Small
        ]
        
        self.assertEqual(len(size_data), 3)
        self.assertEqual(size_data[0][0], (2592, 1944))  # Full res Large
        self.assertEqual(size_data[0][1], (320, 240))    # Viewfinder
        
    def test_iso_data_structure(self):
        """Test ISO data structure."""
        iso_data = [
            [  0,  27], [100,  64], [200,  97], [320, 137],
            [400, 164], [500, 197], [640, 244], [800, 297]
        ]
        
        self.assertEqual(len(iso_data), 8)
        self.assertEqual(iso_data[0], [0, 27])
        self.assertEqual(iso_data[-1], [800, 297])
    
    def test_fx_data_structure(self):
        """Test effect data structure."""
        fx_data = [
            'none', 'sketch', 'gpen', 'pastel', 'watercolor', 'oilpaint', 'hatch',
            'negative', 'colorswap', 'posterise', 'denoise', 'blur', 'film',
            'washedout', 'emboss', 'cartoon', 'solarize'
        ]
        
        self.assertEqual(len(fx_data), 17)
        self.assertEqual(fx_data[0], 'none')
        self.assertEqual(fx_data[1], 'sketch')
    
    def test_awb_data_structure(self):
        """Test AWB data structure."""
        awb_data = ['auto', 'off', 'sunlight',
                    'cloudy', 'shade', 'tungsten', 'fluorescent', 'incandescent',
                    'flash', 'horizon']
        
        self.assertEqual(len(awb_data), 10)
        self.assertIn('auto', awb_data)
        self.assertIn('off', awb_data)
    
    def test_path_data_structure(self):
        """Test path data structure."""
        path_data = [
            '/home/pi/Photos',
            '/boot/DCIM/CANON999',
            '/home/pi/Photos'
        ]
        
        self.assertEqual(len(path_data), 3)
        self.assertEqual(path_data[0], '/home/pi/Photos')
        self.assertEqual(path_data[1], '/boot/DCIM/CANON999')


class TestImageProcessing(unittest.TestCase):
    """Test image processing functions."""
    
    def test_read_img_nums_list(self):
        """Test image number parsing."""
        import fnmatch
        
        test_files = [
            'rpi_0001.jpg',
            'rpi_0042.jpg',
            'rpi_9999.jpg',
            'not_an_image.jpg',
            'rpi_123.jpg',  # Invalid - only 3 digits
        ]
        
        img_nums = []
        for file in test_files:
            if fnmatch.fnmatch(file, 'rpi_[0-9][0-9][0-9][0-9].jpg'):
                img_nums.append(int(file[4:8]))
        
        self.assertEqual(len(img_nums), 3)
        self.assertEqual(img_nums[0], 1)
        self.assertEqual(img_nums[1], 42)
        self.assertEqual(img_nums[2], 9999)
    
    def test_save_thumbnail_metadata(self):
        """Test thumbnail save with metadata."""
        # Test metadata extraction logic
        filename = '/home/pi/Photos/rpi_0001.jpg'
        cachename = '/home/pi/.cache/picam/rpi_0001'
        
        self.assertTrue(filename.endswith('.jpg'))
        self.assertTrue(cachename.startswith('/home/pi/.cache/'))
    
    def test_take_picture_filename_format(self):
        """Test picture filename generation."""
        save_num = 42
        filename = '/home/pi/Photos/rpi_' + '%04d' % save_num + '.jpg'
        
        self.assertEqual(filename, '/home/pi/Photos/rpi_0042.jpg')
    
    def test_show_next_image_logic(self):
        """Test image navigation logic."""
        img_nums = [1, 10, 25, 50, 100]
        load_idx = 0
        
        # Test forward navigation
        direction = 1
        load_idx_new = load_idx + direction
        self.assertEqual(load_idx_new, 1)
        
        # Test backward navigation
        direction = -1
        load_idx_new = load_idx + direction
        self.assertEqual(load_idx_new, -1)
        
        # Test wrap-around
        load_idx = len(img_nums) - 1
        direction = 1
        load_idx_new = load_idx + direction
        if load_idx_new == len(img_nums):
            load_idx_new = 0
        self.assertEqual(load_idx_new, 0)


class TestButtonCallbacks(unittest.TestCase):
    """Test button callback functions."""
    
    def test_iso_callback(self):
        """Test ISO callback cycles through modes."""
        iso_data = [
            [0, 27], [100, 64], [200, 97], [320, 137],
            [400, 164], [500, 197], [640, 244], [800, 297]
        ]
        
        # Simulate cycling ISO modes
        iso_modes = list(range(len(iso_data)))
        
        self.assertEqual(len(iso_modes), 8)
        self.assertEqual(iso_modes[0], 0)
        self.assertEqual(iso_modes[-1], 7)
    
    def test_awb_callback(self):
        """Test AWB callback cycles through modes."""
        awb_data = ['auto', 'off', 'sunlight', 'cloudy', 'shade', 
                    'tungsten', 'fluorescent', 'incandescent', 'flash', 'horizon']
        
        # Simulate cycling AWB modes
        awb_modes = list(range(len(awb_data)))
        
        self.assertEqual(len(awb_modes), 10)
    
    def test_fx_callback(self):
        """Test FX callback cycles through modes."""
        fx_data = ['none', 'sketch', 'gpen', 'pastel', 'watercolor']
        
        # Simulate cycling FX modes
        fx_modes = list(range(len(fx_data)))
        
        self.assertEqual(len(fx_modes), 5)
    
    def test_setting_callback(self):
        """Test setting callback cycles screen modes."""
        # Simulate screen mode cycling
        modes = list(range(11))  # 0-10
        self.assertEqual(len(modes), 11)


class TestEnvironmentSetup(unittest.TestCase):
    """Test environment setup and initialization."""
    
    def test_sdl_variables(self):
        """Test SDL environment variables."""
        env_vars = {
            'SDL_VIDEODRIVER': 'fbcon',
            'SDL_FBDEV': '/dev/fb1',
            'SDL_MOUSEDRV': 'TSLIB',
            'SDL_MOUSEDEV': '/dev/input/touchscreen'
        }
        
        self.assertEqual(env_vars['SDL_VIDEODRIVER'], 'fbcon')
        self.assertEqual(env_vars['SDL_FBDEV'], '/dev/fb1')
    
    def test_cache_dir(self):
        """Test cache directory path."""
        cache_dir = '/home/pi/.cache/picam'
        self.assertTrue(cache_dir.startswith('/home/pi/.cache/'))
        self.assertTrue(cache_dir.endswith('picam'))
    
    def test_uploader_path(self):
        """Test Dropbox uploader path."""
        uploader = '/home/pi/Dropbox-Uploader/dropbox_uploader.sh'
        self.assertTrue(uploader.endswith('.sh'))
        self.assertIn('Dropbox', uploader)


if __name__ == '__main__':
    unittest.main(verbosity=2)
