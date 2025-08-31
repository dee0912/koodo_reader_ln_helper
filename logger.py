"""
Logger module for Koodo Reader Link Tool.

Provides logging functionality with both file and console output.
"""

import logging
import os
from datetime import datetime
from pathlib import Path
from typing import Optional


class Logger:
    """Logger class for the Koodo Reader Link Tool."""
    
    def __init__(self, log_directory: Path, verbose: bool = False):
        """
        Initialize logger.
        
        Args:
            log_directory: Directory to store log files
            verbose: Enable verbose console output
        """
        self.log_directory = Path(log_directory)
        self.verbose = verbose
        self.logger = self._setup_logger()
    
    def _setup_logger(self) -> logging.Logger:
        """Set up logger with file and console handlers."""
        # Create logger
        logger = logging.getLogger('koodo_ln_tool')
        logger.setLevel(logging.DEBUG)
        
        # Clear any existing handlers
        logger.handlers.clear()
        
        # Create log directory if it doesn't exist
        self.log_directory.mkdir(parents=True, exist_ok=True)
        
        # Create file handler
        log_filename = f"{datetime.now().strftime('%Y-%m-%d')}.txt"
        log_filepath = self.log_directory / log_filename
        
        file_handler = logging.FileHandler(log_filepath, encoding='utf-8')
        file_handler.setLevel(logging.DEBUG)
        
        # Create console handler
        console_handler = logging.StreamHandler()
        console_handler.setLevel(logging.DEBUG if self.verbose else logging.INFO)
        
        # Create formatters
        file_formatter = logging.Formatter(
            '%(asctime)s - %(levelname)s - %(message)s',
            datefmt='%Y-%m-%d %H:%M:%S'
        )
        console_formatter = logging.Formatter('%(levelname)s: %(message)s')
        
        # Add formatters to handlers
        file_handler.setFormatter(file_formatter)
        console_handler.setFormatter(console_formatter)
        
        # Add handlers to logger
        logger.addHandler(file_handler)
        logger.addHandler(console_handler)
        
        return logger
    
    def debug(self, message: str):
        """Log debug message."""
        self.logger.debug(message)
    
    def info(self, message: str):
        """Log info message."""
        self.logger.info(message)
    
    def warning(self, message: str):
        """Log warning message."""
        self.logger.warning(message)
    
    def error(self, message: str):
        """Log error message."""
        self.logger.error(message)
    
    def critical(self, message: str):
        """Log critical message."""
        self.logger.critical(message)
    
    def log_operation(self, operation_type: str, source: str, target: str = None, 
                     success: bool = True, error_msg: str = None):
        """
        Log an operation with structured format.
        
        Args:
            operation_type: Type of operation (scan, link, etc.)
            source: Source file path
            target: Target file path (optional)
            success: Whether operation was successful
            error_msg: Error message if operation failed
        """
        status = "SUCCESS" if success else "FAILED"
        
        if target:
            message = f"[{operation_type}] {status}: {source} -> {target}"
        else:
            message = f"[{operation_type}] {status}: {source}"
        
        if error_msg:
            message += f" - Error: {error_msg}"
        
        if success:
            self.info(message)
        else:
            self.error(message)
    
    def log_stats(self, stats: dict):
        """
        Log statistics in a formatted way.
        
        Args:
            stats: Dictionary containing statistics
        """
        self.info("=== Operation Statistics ===")
        for key, value in stats.items():
            self.info(f"{key}: {value}")
        self.info("=" * 30)
