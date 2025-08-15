# -*- coding: utf-8 -*-

"""
This module contains the Tkinter-based GUI for the Edge Case application.
"""

import tkinter as tk
from tkinter import ttk, filedialog, messagebox
import os
import sys
import threading
from argparse import Namespace

# Import the core processing logic
from . import processing

class TextRedirector:
    """A helper class to redirect stdout/stderr to a Tkinter Text widget."""
    def __init__(self, widget):
        self.widget = widget

    def write(self, text):
        self.widget.configure(state=tk.NORMAL)
        self.widget.insert(tk.END, text)
        self.widget.see(tk.END)
        self.widget.configure(state=tk.DISABLED)

    def flush(self):
        pass

class EdgeCaseGUI(tk.Tk):
    def __init__(self):
        super().__init__()
        self.title("Edge Case - Image Processor")
        self.geometry("700x750")

        # --- Data Models ---
        self.input_files = []
        self.output_dir = tk.StringVar()
        self.output_format = tk.StringVar(value="jpeg")
        self.scale_factor = tk.DoubleVar(value=1.0)
        self.quality = tk.IntVar(value=95)
        self.strip_metadata = tk.BooleanVar(value=False)
        self.ai_upscale = tk.BooleanVar(value=False)
        self.watermark_text = tk.StringVar()
        self.watermark_position = tk.StringVar(value="bottom-right")
        self.watermark_opacity = tk.DoubleVar(value=0.5)

        # --- Main Frames ---
        self.input_frame = ttk.LabelFrame(self, text="Input", padding="10")
        self.input_frame.pack(fill=tk.X, padx=10, pady=5)

        self.options_frame = ttk.LabelFrame(self, text="Processing Options", padding="10")
        self.options_frame.pack(fill=tk.X, padx=10, pady=5)

        self.output_frame = ttk.LabelFrame(self, text="Output", padding="10")
        self.output_frame.pack(fill=tk.X, padx=10, pady=5)

        self.action_frame = ttk.Frame(self, padding="10")
        self.action_frame.pack(fill=tk.X)

        self.log_frame = ttk.LabelFrame(self, text="Log", padding="10")
        self.log_frame.pack(fill=tk.BOTH, expand=True, padx=10, pady=5)

        # --- Widgets ---
        self.create_input_widgets()
        self.create_options_widgets()
        self.create_output_widgets()
        self.create_action_widgets()
        self.create_log_widgets()

        # Redirect stdout/stderr to the log widget
        self.redirect_logging()

    def redirect_logging(self):
        redirector = TextRedirector(self.log_text)
        sys.stdout = redirector
        sys.stderr = redirector

    def create_input_widgets(self):
        self.btn_select_files = ttk.Button(self.input_frame, text="Select Files...", command=self.select_files)
        self.btn_select_files.pack(side=tk.LEFT, padx=5)
        self.btn_select_folder = ttk.Button(self.input_frame, text="Select Folder...", command=self.select_folder)
        self.btn_select_folder.pack(side=tk.LEFT, padx=5)
        self.lbl_file_count = ttk.Label(self.input_frame, text="0 files selected")
        self.lbl_file_count.pack(side=tk.LEFT, padx=10)

    def create_options_widgets(self):
        # Grid layout for options
        self.options_frame.columnconfigure(1, weight=1)

        # Output Format
        ttk.Label(self.options_frame, text="Output Format:").grid(row=0, column=0, sticky=tk.W, pady=2)
        formats = ["jpeg", "png", "webp", "tiff", "bmp", "gif", "ico"]
        ttk.Combobox(self.options_frame, textvariable=self.output_format, values=formats, state="readonly").grid(row=0, column=1, sticky=tk.EW, padx=5)

        # Quality
        ttk.Label(self.options_frame, text="Quality (JPEG/WebP):").grid(row=1, column=0, sticky=tk.W, pady=2)
        ttk.Scale(self.options_frame, from_=1, to=100, orient=tk.HORIZONTAL, variable=self.quality).grid(row=1, column=1, sticky=tk.EW, padx=5)
        ttk.Label(self.options_frame, textvariable=self.quality).grid(row=1, column=2, padx=5)

        # Scale
        ttk.Label(self.options_frame, text="Resize Scale:").grid(row=2, column=0, sticky=tk.W, pady=2)
        ttk.Scale(self.options_frame, from_=0.1, to=4.0, orient=tk.HORIZONTAL, variable=self.scale_factor).grid(row=2, column=1, sticky=tk.EW, padx=5)

        # Checkboxes
        ttk.Checkbutton(self.options_frame, text="Strip Metadata", variable=self.strip_metadata).grid(row=3, column=0, sticky=tk.W, pady=5)
        ttk.Checkbutton(self.options_frame, text="AI Upscale (x4)", variable=self.ai_upscale).grid(row=3, column=1, sticky=tk.W, pady=5)

    def create_output_widgets(self):
        self.btn_select_output = ttk.Button(self.output_frame, text="Choose Output Folder...", command=self.select_output_folder)
        self.btn_select_output.pack(side=tk.LEFT, padx=5)
        self.lbl_output_path = ttk.Label(self.output_frame, text="Output: (Same as original)")
        self.lbl_output_path.pack(side=tk.LEFT, padx=10)

    def create_action_widgets(self):
        self.btn_process = ttk.Button(self.action_frame, text="Process Images", command=self.start_processing_thread)
        self.btn_process.pack(pady=10)

    def create_log_widgets(self):
        self.log_text = tk.Text(self.log_frame, height=10, state=tk.DISABLED, wrap=tk.WORD)
        scrollbar = ttk.Scrollbar(self.log_frame, orient=tk.VERTICAL, command=self.log_text.yview)
        self.log_text['yscrollcommand'] = scrollbar.set
        scrollbar.pack(side=tk.RIGHT, fill=tk.Y)
        self.log_text.pack(fill=tk.BOTH, expand=True)

    def select_files(self):
        files = filedialog.askopenfilenames(title="Select Image Files")
        if files:
            self.input_files = list(files)
            self.lbl_file_count.config(text=f"{len(self.input_files)} files selected")

    def select_folder(self):
        folder = filedialog.askdirectory(title="Select Folder")
        if folder:
            self.input_files = list(processing.find_images_in_path(folder, recursive=True))
            self.lbl_file_count.config(text=f"{len(self.input_files)} files found")

    def select_output_folder(self):
        folder = filedialog.askdirectory(title="Select Output Folder")
        if folder:
            self.output_dir.set(folder)
            self.lbl_output_path.config(text=f"Output: {folder}")

    def start_processing_thread(self):
        if not self.input_files:
            messagebox.showerror("Error", "No input files selected.")
            return

        self.btn_process.config(state=tk.DISABLED, text="Processing...")

        # Run processing in a separate thread to avoid freezing the GUI
        thread = threading.Thread(target=self.process_images)
        thread.daemon = True
        thread.start()

    def process_images(self):
        """The core processing logic called by the thread."""
        try:
            # Construct an 'args' namespace object from GUI state
            args = Namespace(
                scale=self.scale_factor.get() if self.scale_factor.get() != 1.0 else None,
                quality=self.quality.get(),
                strip_metadata=self.strip_metadata.get(),
                ai_upscale=self.ai_upscale.get(),
                output_format=self.output_format.get(),
                output_dir=self.output_dir.get() or None,
                # Add defaults for other args the processor might expect
                width=None,
                height=None,
                compression=6,
            )

            print("Starting batch processing...")
            for input_path in self.input_files:
                filename = os.path.basename(input_path)
                name, ext = os.path.splitext(filename)

                output_format = args.output_format if args.output_format else ext[1:]
                new_filename = f"{name}.{output_format}"

                if args.output_dir:
                    output_path = os.path.join(args.output_dir, new_filename)
                else:
                    output_path = os.path.join(os.path.dirname(input_path), new_filename)

                processing.process_image(input_path, output_path, args)

            print("\nBatch processing complete.")
            messagebox.showinfo("Success", "All images have been processed.")

        except Exception as e:
            print(f"\nAn unexpected error occurred: {e}")
            messagebox.showerror("Error", f"An unexpected error occurred: {e}")
        finally:
            self.btn_process.config(state=tk.NORMAL, text="Process Images")


def launch_gui():
    """Creates and runs the GUI application."""
    app = EdgeCaseGUI()
    app.mainloop()
