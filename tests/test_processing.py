import unittest
import os
import shutil
from argparse import Namespace
from PIL import Image

# Add project root to path to allow importing edge_case
import sys
sys.path.insert(0, os.path.abspath(os.path.join(os.path.dirname(__file__), '..')))

from edge_case import processing
from unittest.mock import patch

class TestProcessing(unittest.TestCase):

    def setUp(self):
        """Set up a temporary directory and a dummy image for testing."""
        self.test_dir = "temp_test_dir"
        os.makedirs(self.test_dir, exist_ok=True)
        self.input_path = os.path.join(self.test_dir, "test_image.png")

        # Create a simple 100x100 red PNG image
        img = Image.new('RGB', (100, 100), color = 'red')
        img.save(self.input_path)

    def tearDown(self):
        """Remove the temporary directory after tests."""
        shutil.rmtree(self.test_dir)

    def test_format_conversion_to_jpeg(self):
        """Test converting a PNG image to JPEG format."""
        output_path = os.path.join(self.test_dir, "output.jpeg")
        args = Namespace(
            output_format='jpeg',
            # Set other args to defaults
            scale=None, width=None, height=None, quality=95, compression=6,
            strip_metadata=False, ai_upscale=False, watermark_text=None
        )

        processing.process_image(self.input_path, output_path, args)

        # 1. Check if the output file exists
        self.assertTrue(os.path.exists(output_path))

        # 2. Check if the output file is a valid JPEG
        try:
            with Image.open(output_path) as img:
                self.assertEqual(img.format, 'JPEG')
        except Exception as e:
            self.fail(f"Image.open failed on the output file: {e}")

    def test_resizing_by_scale(self):
        """Test resizing an image by a scale factor."""
        output_path = os.path.join(self.test_dir, "output_resized.png")
        args = Namespace(
            scale=2.0, # Double the size
            # Set other args to defaults
            output_format='png', width=None, height=None, quality=95, compression=6,
            strip_metadata=False, ai_upscale=False, watermark_text=None
        )

        processing.process_image(self.input_path, output_path, args)
        self.assertTrue(os.path.exists(output_path))
        with Image.open(output_path) as img:
            self.assertEqual(img.size, (200, 200))

    def test_watermarking(self):
        """Test applying a text watermark."""
        output_path = os.path.join(self.test_dir, "output_watermarked.png")
        args = Namespace(
            watermark_text="TEST",
            watermark_position="top-left",
            watermark_opacity=1.0, # Use full opacity for easy pixel check
            output_format='png',
            scale=None, width=None, height=None, quality=95, compression=6,
            strip_metadata=False, ai_upscale=False
        )

        # Get original image data
        with open(self.input_path, 'rb') as f:
            original_data = f.read()

        processing.process_image(self.input_path, output_path, args)
        self.assertTrue(os.path.exists(output_path))

        # Get watermarked image data
        with open(output_path, 'rb') as f:
            watermarked_data = f.read()

        # The watermarked image data should be different from the original
        self.assertNotEqual(original_data, watermarked_data)

    @patch('edge_case.processing.enhance_with_realesrgan')
    def test_ai_upscaling_mocked(self, mock_enhance):
        """Test that the AI enhancement function is called when the flag is set."""
        # The mock should return a valid Image object
        mock_enhance.return_value = Image.new('RGB', (40, 40), color='blue')

        output_path = os.path.join(self.test_dir, "output_ai.png")
        args = Namespace(
            ai_upscale=True,
            # Set other args to defaults
            scale=None, width=None, height=None, quality=95, compression=6,
            strip_metadata=False, watermark_text=None,
            watermark_position='bottom-right', watermark_opacity=0.5
        )
        processing.process_image(self.input_path, output_path, args)
        mock_enhance.assert_called_once()
        # Check that the output file has the size from the mock, not the original
        with Image.open(output_path) as img:
            self.assertEqual(img.size, (40, 40))

if __name__ == '__main__':
    unittest.main()
