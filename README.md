# Edge Case - Offline Image Processing Suite

## Objective

**Edge Case** is a complete, standalone offline Python application that performs a variety of image processing tasks. It is designed to be cross-platform (Windows, Mac, Linux) and can be used via a powerful command-line interface (CLI) or a simple graphical user interface (GUI).

---

## Core Features

*   **Image Format Conversion**: Convert between JPEG, PNG, WEBP, TIFF, BMP, GIF, and ICO. HEIC/AVIF are supported if system libraries are present.
*   **File Size Adjustment**:
    *   Resize by a scale factor (e.g., `0.5` for 50%).
    *   Resize by exact dimensions (width or height, maintaining aspect ratio).
    *   Adjustable quality for JPEG/WebP and compression level for PNG.
*   **AI-Powered Image Quality Enhancement**:
    *   Integrates the **Real-ESRGAN** model for 4x upscaling.
    *   Uses GPU acceleration (CUDA) if available, otherwise falls back to CPU.
*   **Batch Processing**: Process single files, multiple files, or entire directories recursively.
*   **Watermarking**: Add a text-based watermark with configurable position and opacity.
*   **Metadata Control**: Preserve image metadata (EXIF/IPTC) by default, with an option to strip it for privacy.
*   **Dual Interface**: Usable as both a CLI for scripting and a `tkinter`-based GUI for ease of use.
*   **Logging**: All operations are logged to `edge_case.log` for debugging and history.

---

## Installation

This project requires **Python 3.9+**.

1.  **Clone the repository:**
    ```bash
    git clone <repository_url>
    cd <repository_directory>
    ```

2.  **Install Dependencies:**
    Due to the large size of the default PyTorch library, installation is a two-step process to save disk space by installing a CPU-only version.

    First, install PyTorch:
    ```bash
    pip install torch torchvision torchaudio --index-url https://download.pytorch.org/whl/cpu
    ```
    *Note: If you have a powerful NVIDIA GPU and sufficient disk space (>10 GB), you can install the full CUDA-enabled version by following the instructions on the [official PyTorch website](https://pytorch.org/get-started/locally/).*

    Next, install the remaining dependencies. The `--no-build-isolation` flag is important to ensure the installer uses the already-installed PyTorch package.
    ```bash
    pip install -r requirements.txt --no-build-isolation
    ```

---

## Usage

### Command-Line Interface (CLI)

The CLI is run via the `imagewizard.py` script.

**Examples:**

```bash
# Convert a PNG to JPEG with 85% quality
python imagewizard.py input.png --output-format jpeg --quality 85

# Batch upscale all images in a folder by 2x using AI and save to a new folder
python imagewizard.py ./images/ --ai-upscale --output-dir ./upscaled/

# Resize a photo to 1920px wide and strip its metadata
python imagewizard.py photo.jpg --width 1920 --strip-metadata

# Add a semi-transparent watermark to the bottom-left of an image
python imagewizard.py my_image.png --watermark-text "© My Work" --watermark-position bottom-left --watermark-opacity 0.3
```

### Graphical User Interface (GUI)

Launch the GUI with the `--gui` flag:
```bash
python imagewizard.py --gui
```
The GUI provides controls for all the major features:
1.  **Select Files / Select Folder**: Choose the images to process.
2.  **Processing Options**: Adjust the output format, quality, scale, and toggle metadata stripping or AI upscaling.
3.  **Watermark Options**: Add and configure a text watermark.
4.  **Output**: Choose a destination folder. If none is chosen, files are saved in their original location.
5.  **Process Images**: Start the batch processing. Progress is shown in the log window.

---

## Packaging

To create a standalone executable for your platform, you can use the provided `EdgeCase.spec` file with PyInstaller.

1.  Ensure PyInstaller is installed: `pip install pyinstaller`
2.  Run the build command from the project root:
    ```bash
    pyinstaller EdgeCase.spec
    ```
3.  The final executable will be located in the `dist/EdgeCase` directory.
