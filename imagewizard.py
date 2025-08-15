#!/usr/bin/env python3
# -*- coding: utf-8 -*-

"""
Edge Case - Offline Image Processing Suite
Main entry point for the application.
"""

import sys
from edge_case import main

if __name__ == '__main__':
    # A simple check for a GUI flag before handing off to the CLI parser.
    if '--gui' in sys.argv:
        try:
            from edge_case import gui
            gui.launch_gui()
        except ImportError as e:
            print("Could not load the GUI. Please ensure Tkinter is installed.", file=sys.stderr)
            print(f"Error: {e}", file=sys.stderr)
            sys.exit(1)
    else:
        main.run()
