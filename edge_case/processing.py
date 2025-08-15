# -*- coding: utf-8 -*-

"""
Core image processing functions for the Edge Case application.
This module uses Pillow to handle image manipulations.
"""

from PIL import Image, ImageDraw, ImageFont
import os
import logging

# Optional AI imports for graceful degradation
try:
    import cv2
    import numpy as np
    import torch
    from realesrgan import RealESRGANer
    AI_IMPORTS_AVAILABLE = True
except ImportError:
    AI_IMPORTS_AVAILABLE = False

log = logging.getLogger()

def enhance_with_realesrgan(img, args):
    """
    Upscales an image using Real-ESRGAN.
    """
    if not AI_IMPORTS_AVAILABLE:
        log.warning("AI dependencies are not installed. Skipping enhancement.")
        log.warning("Please run 'pip install -r requirements.txt' to install them.")
        return img

    log.info("Performing AI enhancement...")
    try:
        # Determine device
        device = torch.device('cuda' if torch.cuda.is_available() else 'cpu')
        log.info(f"Using device: {device}")

        # --- Model setup ---
        model_name = 'realesr-general-x4v3'
        model_scale = 4
        model_path = os.path.join('models', f'{model_name}.pth')

        if not os.path.exists(model_path):
            log.error(f"Model file not found at {model_path}")
            log.error("Please download it or run the setup script.")
            return img

        model = RealESRGANer(
            scale=model_scale,
            model_path=model_path,
            dni_weight=None,
            model=None,
            tile=0,
            tile_pad=10,
            pre_pad=0,
            half=True if device.type == 'cuda' else False,
            gpu_id=None
        )

        # Convert Pillow image to OpenCV format
        cv_img = cv2.cvtColor(np.array(img.convert('RGB')), cv2.COLOR_RGB2BGR)

        # --- Enhancement ---
        output, _ = model.enhance(cv_img, outscale=model_scale)

        # Convert back to Pillow image
        enhanced_img = Image.fromarray(cv2.cvtColor(output, cv2.COLOR_BGR2RGB))

        log.info(f"AI enhancement complete. New size: {enhanced_img.size}")
        return enhanced_img

    except Exception as e:
        log.error(f"An error occurred during AI enhancement: {e}", exc_info=True)
        return img


def apply_watermark(img, args):
    """
    Applies a text or image watermark to the image.
    """
    watermark_text = getattr(args, 'watermark_text', None)
    if not watermark_text:
        return img

    log.info(f"Applying text watermark: '{watermark_text}'")

    watermarked_img = img.copy()
    if watermarked_img.mode != 'RGBA':
        watermarked_img = watermarked_img.convert('RGBA')

    txt_layer = Image.new('RGBA', watermarked_img.size, (255, 255, 255, 0))
    draw = ImageDraw.Draw(txt_layer)

    # Font settings
    try:
        # Construct path to bundled font
        font_path = os.path.join(os.path.dirname(__file__), '..', 'assets', 'DejaVuSans.ttf')
        font_size = max(1, int(img.size[1] / 20))
        font = ImageFont.truetype(font_path, font_size)
    except IOError:
        log.warning("Default font file not found in assets/. Using Pillow's default.")
        font = ImageFont.load_default()

    # Text position
    position = getattr(args, 'watermark_position', 'bottom-right')
    opacity = int(255 * getattr(args, 'watermark_opacity', 0.5))
    margin = 10

    text_bbox = draw.textbbox((0, 0), watermark_text, font=font)
    text_width = text_bbox[2] - text_bbox[0]
    text_height = text_bbox[3] - text_bbox[1]

    x, y = 0, 0
    if 'right' in position:
        x = watermarked_img.width - text_width - margin
    elif 'center' in position:
        x = (watermarked_img.width - text_width) / 2
    else: # left
        x = margin

    if 'bottom' in position:
        y = watermarked_img.height - text_height - margin
    elif 'middle' in position:
        y = (watermarked_img.height - text_height) / 2
    else: # top
        y = margin

    # Draw text with specified opacity
    draw.text((x, y), watermark_text, font=font, fill=(255, 255, 255, opacity))

    return Image.alpha_composite(watermarked_img, txt_layer).convert(img.mode)


def process_image(input_path, output_path, args):
    """
    Applies a series of processing steps to a single image.

    :param input_path: Path to the input image.
    :param output_path: Path to save the processed image.
    :param args: A namespace object from argparse containing processing options.
    """
    try:
        with Image.open(input_path) as img:
            log.info(f"Processing '{os.path.basename(input_path)}'...")

            # Preserve original metadata unless stripped
            exif_data = img.info.get('exif', b'')
            icc_profile = img.info.get('icc_profile')

            # --- AI Enhancement (if requested) ---
            if hasattr(args, 'ai_upscale') and args.ai_upscale:
                alpha = None
                if 'A' in img.getbands():
                    alpha = img.getchannel('A')

                img = enhance_with_realesrgan(img, args)

                if alpha:
                    alpha = alpha.resize(img.size, Image.Resampling.LANCZOS)
                    img.putalpha(alpha)

            # --- Resizing ---
            original_size = img.size
            new_size = original_size
            if hasattr(args, 'scale') and args.scale:
                new_size = (int(original_size[0] * args.scale), int(original_size[1] * args.scale))
            elif hasattr(args, 'width') and args.width and hasattr(args, 'height') and args.height:
                new_size = (args.width, args.height)
            elif hasattr(args, 'width') and args.width:
                aspect_ratio = original_size[1] / original_size[0]
                new_size = (args.width, int(args.width * aspect_ratio))
            elif hasattr(args, 'height') and args.height:
                aspect_ratio = original_size[0] / original_size[1]
                new_size = (int(args.height * aspect_ratio), args.height)

            if new_size != original_size:
                log.info(f"Resizing from {original_size} to {new_size}")
                img = img.resize(new_size, Image.Resampling.LANCZOS)

            # --- Watermarking ---
            img = apply_watermark(img, args)

            # --- Prepare Save Options ---
            save_options = {}
            output_format = os.path.splitext(output_path)[1].lower()

            if img.mode in ('RGBA', 'LA') and output_format in ('.jpg', '.jpeg'):
                log.info("Converting from RGBA to RGB for JPEG format.")
                img = img.convert('RGB')

            if hasattr(args, 'strip_metadata') and not args.strip_metadata:
                if exif_data:
                    save_options['exif'] = exif_data
                if icc_profile:
                    save_options['icc_profile'] = icc_profile
                log.info("Preserving metadata.")
            else:
                log.info("Stripping metadata.")

            if output_format in ('.jpg', '.jpeg', '.webp'):
                quality = getattr(args, 'quality', 95)
                save_options['quality'] = quality
                log.info(f"Setting quality to {quality}")
            elif output_format == '.png':
                compress_level = getattr(args, 'compression', 6)
                save_options['compress_level'] = compress_level
                log.info(f"Setting PNG compression to {compress_level}")

            output_dir = os.path.dirname(output_path)
            if not os.path.exists(output_dir):
                os.makedirs(output_dir)

            img.save(output_path, **save_options)
            log.info(f"Successfully saved to '{output_path}'")

    except Exception as e:
        log.error(f"Error processing {input_path}: {e}", exc_info=True)

def find_images_in_path(path, recursive=True):
    """
    Finds all image files in a given path (file or directory).

    :param path: The path to search.
    :param recursive: Whether to search directories recursively.
    :return: A generator yielding paths to image files.
    """
    supported_formats = (
        '.png', '.jpg', '.jpeg', '.gif', '.bmp', '.tiff', '.webp',
        '.ico', '.heic', '.avif'
    )
    if os.path.isfile(path):
        if path.lower().endswith(supported_formats):
            yield path
    elif os.path.isdir(path):
        for root, _, files in os.walk(path):
            for file in files:
                if file.lower().endswith(supported_formats):
                    yield os.path.join(root, file)
