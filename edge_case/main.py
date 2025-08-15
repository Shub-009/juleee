# -*- coding: utf-8 -*-

"""
This module contains the main logic for the Edge Case CLI.
"""

import argparse
import logging
import os
import sys
from . import processing, utils

def run():
    """
    Parses command-line arguments and executes the requested image processing tasks.
    """
    parser = argparse.ArgumentParser(
        description="Edge Case: Offline Image Processing Suite.",
        epilog="Example: python imagewizard.py input.png --output-format jpeg --quality 85"
    )

    parser.add_argument(
        "inputs",
        metavar="INPUT_PATH",
        nargs='+',
        help="One or more input files or directories."
    )

    # Output options
    parser.add_argument(
        "-o", "--output-dir",
        dest="output_dir",
        help="Directory to save processed files. Defaults to the original file's folder."
    )
    parser.add_argument(
        "--output-format",
        dest="output_format",
        type=str.lower,
        help="Output format (e.g., 'jpeg', 'png', 'webp')."
    )

    # Processing options
    proc_group = parser.add_argument_group("Processing Options")
    proc_group.add_argument(
        "--scale",
        type=float,
        help="Resize image by a scale factor (e.g., 0.5 for 50%%)."
    )
    proc_group.add_argument(
        "--width",
        type=int,
        help="Resize image to a specific width (maintains aspect ratio)."
    )
    proc_group.add_argument(
        "--height",
        type=int,
        help="Resize image to a specific height (maintains aspect ratio)."
    )
    proc_group.add_argument(
        "--quality",
        type=int,
        metavar="1-100",
        default=95,
        help="Quality for JPEG/WebP formats (1-100). Default: 95."
    )
    proc_group.add_argument(
        "--compression",
        type=int,
        metavar="0-9",
        default=6,
        help="Compression level for PNG format (0-9). Default: 6."
    )
    proc_group.add_argument(
        "--strip-metadata",
        action="store_true",
        help="Remove all EXIF/IPTC metadata from the image."
    )

    # AI options
    ai_group = parser.add_argument_group("AI Enhancement Options")
    ai_group.add_argument(
        "--ai-upscale",
        action="store_true",
        help="Enable AI-powered upscaling (e.g., Real-ESRGAN x4)."
    )

    # Batch processing options
    batch_group = parser.add_argument_group("Batch Options")
    batch_group.add_argument(
        "--no-recursive",
        action="store_false",
        dest="recursive",
        help="Disable recursive search for images in subdirectories."
    )

    # Watermark options
    wm_group = parser.add_argument_group("Watermark Options")
    wm_group.add_argument(
        "--watermark-text",
        type=str,
        help="Text to apply as a watermark."
    )
    wm_group.add_argument(
        "--watermark-position",
        type=str,
        default="bottom-right",
        choices=[
            'top-left', 'top-center', 'top-right',
            'middle-left', 'middle-center', 'middle-right',
            'bottom-left', 'bottom-center', 'bottom-right'
        ],
        help="Position of the watermark. Default: bottom-right."
    )
    wm_group.add_argument(
        "--watermark-opacity",
        type=float,
        default=0.5,
        help="Opacity of the watermark (0.0 to 1.0). Default: 0.5."
    )

    args = parser.parse_args()

    # Setup logger
    log = utils.setup_logger()
    log.info("Edge Case starting...")

    # Find all image files from the input paths
    all_image_paths = []
    for path in args.inputs:
        if not os.path.exists(path):
            log.error(f"Input path not found: {path}")
            continue

        found_images = list(processing.find_images_in_path(path, recursive=args.recursive))
        if not found_images:
            log.warning(f"No supported image files found in {path}")
        all_image_paths.extend(found_images)

    if not all_image_paths:
        log.error("No images to process. Exiting.")
        sys.exit(1)

    log.info(f"Found {len(all_image_paths)} image(s) to process.")

    # Process each image
    for input_path in all_image_paths:
        # Determine output path
        filename = os.path.basename(input_path)
        name, ext = os.path.splitext(filename)

        output_format = args.output_format if args.output_format else ext[1:]
        new_filename = f"{name}.{output_format}"

        if args.output_dir:
            output_path = os.path.join(args.output_dir, new_filename)
        else:
            # Save in the same directory as the original
            output_path = os.path.join(os.path.dirname(input_path), new_filename)

        # Call the processing function
        processing.process_image(input_path, output_path, args)

    log.info("Processing complete.")
