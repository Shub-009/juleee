# -*- coding: utf-8 -*-

"""
This module provides utility functions for the Edge Case application,
such as logging configuration.
"""

import logging
import sys

def setup_logger():
    """
    Configures the root logger for the application.

    Logs will be sent to the console and to a file named 'edge_case.log'.
    """
    log_formatter = logging.Formatter(
        "%(asctime)s [%(levelname)-5.5s]  %(message)s"
    )
    root_logger = logging.getLogger()
    root_logger.setLevel(logging.INFO)

    # Prevent adding duplicate handlers if this function is called multiple times
    if root_logger.hasHandlers():
        root_logger.handlers.clear()

    # File handler
    file_handler = logging.FileHandler("edge_case.log")
    file_handler.setFormatter(log_formatter)
    root_logger.addHandler(file_handler)

    # Console handler
    console_handler = logging.StreamHandler(sys.stdout)
    console_handler.setFormatter(log_formatter)
    root_logger.addHandler(console_handler)

    return root_logger
