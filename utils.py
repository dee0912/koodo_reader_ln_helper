"""
Utility functions for Koodo Reader Link Tool.

Common utility functions used across different modules.
"""

import hashlib
import os
import shutil
from pathlib import Path
from typing import Optional, Tuple, List
import stat


def calculate_md5(file_path: Path, chunk_size: int = 8192) -> str:
    """
    Calculate MD5 hash of a file using chunked reading.
    
    Args:
        file_path: Path to the file
        chunk_size: Size of chunks to read (default 8192 bytes)
    
    Returns:
        MD5 hash as hexadecimal string
    
    Raises:
        IOError: If file cannot be read
    """
    md5_hash = hashlib.md5()
    
    try:
        with open(file_path, 'rb') as f:
            while chunk := f.read(chunk_size):
                md5_hash.update(chunk)
    except (IOError, OSError) as e:
        raise IOError(f"Cannot read file {file_path}: {e}")
    
    return md5_hash.hexdigest()


def get_file_info(file_path: Path) -> dict:
    """
    Get file information including size, modification time, and MD5.
    
    Args:
        file_path: Path to the file
    
    Returns:
        Dictionary containing file information
    
    Raises:
        OSError: If file cannot be accessed
    """
    try:
        stat_info = file_path.stat()
        
        return {
            'path': str(file_path.resolve()),
            'size': stat_info.st_size,
            'mtime': stat_info.st_mtime,
            'hash': calculate_md5(file_path)
        }
    except (OSError, IOError) as e:
        raise OSError(f"Cannot get file info for {file_path}: {e}")


def is_supported_format(file_path: Path, supported_formats: List[str]) -> bool:
    """
    Check if file has a supported format.
    
    Args:
        file_path: Path to the file
        supported_formats: List of supported file extensions
    
    Returns:
        True if file format is supported
    """
    if not file_path.is_file():
        return False
    
    file_extension = file_path.suffix.lower().lstrip('.')
    return file_extension in [fmt.lower() for fmt in supported_formats]


def scan_directory(directory: Path, supported_formats: List[str], 
                  exclude_dirs: Optional[List[Path]] = None) -> List[Path]:
    """
    Recursively scan directory for supported files.
    
    Args:
        directory: Directory to scan
        supported_formats: List of supported file extensions
        exclude_dirs: Optional list of directories to exclude
    
    Returns:
        List of supported file paths
    """
    files = []
    exclude_dirs = exclude_dirs or []
    
    try:
        for root, dirs, filenames in os.walk(directory):
            root_path = Path(root)
            
            # Skip excluded directories
            if any(root_path.is_relative_to(exclude_dir) for exclude_dir in exclude_dirs):
                continue
            
            for filename in filenames:
                file_path = root_path / filename
                if is_supported_format(file_path, supported_formats):
                    files.append(file_path)
    
    except (OSError, PermissionError) as e:
        raise OSError(f"Cannot scan directory {directory}: {e}")
    
    return files


def is_symlink(file_path: Path) -> bool:
    """
    Check if file is a symbolic link.
    
    Args:
        file_path: Path to check
    
    Returns:
        True if file is a symbolic link
    """
    return file_path.is_symlink()


def create_symlink(source: Path, target: Path) -> bool:
    """
    Create a symbolic link from target to source.
    
    Args:
        source: Source file (the original file)
        target: Target path (where the symlink will be created)
    
    Returns:
        True if symlink was created successfully
    
    Raises:
        OSError: If symlink creation fails
    """
    try:
        # Ensure source exists
        if not source.exists():
            raise OSError(f"Source file does not exist: {source}")
        
        # Remove target if it exists
        if target.exists():
            target.unlink()
        
        # Create symlink with absolute path
        target.symlink_to(source.resolve())
        return True
        
    except (OSError, IOError) as e:
        raise OSError(f"Cannot create symlink {target} -> {source}: {e}")


def has_write_permission(path: Path) -> bool:
    """
    Check if we have write permission for a path.
    
    Args:
        path: Path to check
    
    Returns:
        True if we have write permission
    """
    try:
        if path.is_file():
            return os.access(path, os.W_OK)
        elif path.is_dir():
            return os.access(path, os.W_OK)
        else:
            # Check parent directory if path doesn't exist
            return os.access(path.parent, os.W_OK)
    except (OSError, IOError):
        return False


def format_file_size(size_bytes: int) -> str:
    """
    Format file size in human readable format.
    
    Args:
        size_bytes: Size in bytes
    
    Returns:
        Formatted size string
    """
    if size_bytes == 0:
        return "0 B"
    
    size_names = ["B", "KB", "MB", "GB", "TB"]
    i = 0
    while size_bytes >= 1024 and i < len(size_names) - 1:
        size_bytes /= 1024.0
        i += 1
    
    return f"{size_bytes:.1f} {size_names[i]}"


def confirm_operation(message: str) -> bool:
    """
    Ask user for confirmation.
    
    Args:
        message: Message to display
    
    Returns:
        True if user confirms
    """
    try:
        response = input(f"{message} (y/N): ").strip().lower()
        return response in ['y', 'yes']
    except (KeyboardInterrupt, EOFError):
        return False


def get_disk_space(path: Path) -> Tuple[int, int]:
    """
    Get available disk space for a path.
    
    Args:
        path: Path to check
    
    Returns:
        Tuple of (total_space, free_space) in bytes
    """
    try:
        stat_info = shutil.disk_usage(path)
        return stat_info.total, stat_info.free
    except (OSError, IOError):
        return 0, 0
