"""
MD5 mapping management for Koodo Reader Link Tool.

Handles scanning files, calculating MD5 hashes, and maintaining the mapping file.
"""

import json
import os
from datetime import datetime
from pathlib import Path
from typing import Dict, List, Any, Optional
from tqdm import tqdm

from config import Config
from logger import Logger
from utils import (
    get_file_info, scan_directory, format_file_size, 
    confirm_operation, has_write_permission
)


class MD5Manager:
    """Manages MD5 hash mapping for ebook files."""
    
    def __init__(self, config: Config, logger: Logger):
        """
        Initialize MD5Manager.
        
        Args:
            config: Configuration object
            logger: Logger object
        """
        self.config = config
        self.logger = logger
        self.mapping_file = config.get_md5_mapping_file()
        self.book_directory = config.get_book_directory()
        self.koodo_directory = config.get_koodo_library_directory()
        self.supported_formats = config.get_supported_formats()
    
    def load_mapping(self) -> Dict[str, Any]:
        """
        Load existing MD5 mapping from file.
        
        Returns:
            Dictionary containing mapping data
        """
        if not self.mapping_file.exists():
            self.logger.info(f"Mapping file not found, creating new one: {self.mapping_file}")
            return {
                "last_scan": None,
                "mappings": {}
            }
        
        try:
            with open(self.mapping_file, 'r', encoding='utf-8') as f:
                mapping_data = json.load(f)
                self.logger.debug(f"Loaded mapping with {len(mapping_data.get('mappings', {}))} entries")
                return mapping_data
        except (json.JSONDecodeError, IOError) as e:
            self.logger.error(f"Failed to load mapping file: {e}")
            raise Exception(f"Cannot load mapping file {self.mapping_file}: {e}")
    
    def save_mapping(self, mapping_data: Dict[str, Any]):
        """
        Save MD5 mapping to file.
        
        Args:
            mapping_data: Dictionary containing mapping data
        """
        try:
            # Ensure directory exists
            self.mapping_file.parent.mkdir(parents=True, exist_ok=True)
            
            # Write to temporary file first
            temp_file = self.mapping_file.with_suffix('.tmp')
            with open(temp_file, 'w', encoding='utf-8') as f:
                json.dump(mapping_data, f, indent=2, ensure_ascii=False)
            
            # Replace original file
            temp_file.replace(self.mapping_file)
            self.logger.debug(f"Saved mapping with {len(mapping_data.get('mappings', {}))} entries")
            
        except (IOError, OSError) as e:
            self.logger.error(f"Failed to save mapping file: {e}")
            raise Exception(f"Cannot save mapping file {self.mapping_file}: {e}")
    
    def scan_and_update_mapping(self, dry_run: bool = False):
        """
        Scan book directory and update MD5 mapping.
        
        Args:
            dry_run: If True, only show what would be done
        """
        self.logger.info("Starting MD5 mapping scan")
        
        # Load existing mapping
        mapping_data = self.load_mapping()
        
        # Get list of directories to exclude (Koodo library if it's inside book directory)
        exclude_dirs = []
        if self.config.is_koodo_library_in_book_directory():
            exclude_dirs.append(self.koodo_directory)
            self.logger.info(f"Excluding Koodo library directory: {self.koodo_directory}")
        
        # Scan for files
        self.logger.info(f"Scanning directory: {self.book_directory}")
        try:
            files = scan_directory(
                self.book_directory, 
                self.supported_formats, 
                exclude_dirs
            )
        except OSError as e:
            self.logger.error(f"Failed to scan directory: {e}")
            raise
        
        self.logger.info(f"Found {len(files)} supported files")
        
        if not files:
            self.logger.info("No files to process")
            return
        
        # Process files
        stats = {
            "files_scanned": 0,
            "files_updated": 0,
            "files_added": 0,
            "files_skipped": 0,
            "errors": 0
        }
        
        updated_mappings = mapping_data["mappings"].copy()
        last_scan_time = mapping_data.get("last_scan")
        
        # Check for moved/deleted files
        self._check_for_moved_files(updated_mappings, dry_run)
        
        # Process each file
        for file_path in tqdm(files, desc="Processing files"):
            try:
                stats["files_scanned"] += 1
                
                # Get file info
                file_info = get_file_info(file_path)
                file_hash = file_info["hash"]
                
                # Check if file needs updating
                if self._should_update_file(file_info, updated_mappings, last_scan_time):
                    if dry_run:
                        self.logger.info(f"Would update: {file_path}")
                    else:
                        updated_mappings[file_hash] = file_info
                        self.logger.debug(f"Updated mapping for: {file_path}")
                    
                    if file_hash in mapping_data["mappings"]:
                        stats["files_updated"] += 1
                    else:
                        stats["files_added"] += 1
                else:
                    stats["files_skipped"] += 1
                    self.logger.debug(f"Skipped (no changes): {file_path}")
            
            except (OSError, IOError, PermissionError) as e:
                stats["errors"] += 1
                self.logger.error(f"Error processing {file_path}: {e}")
                continue
        
        # Save updated mapping
        if not dry_run and (stats["files_updated"] > 0 or stats["files_added"] > 0):
            mapping_data["mappings"] = updated_mappings
            mapping_data["last_scan"] = datetime.now().isoformat()
            self.save_mapping(mapping_data)
            self.logger.info("Mapping file updated successfully")
        
        # Log statistics
        self.logger.log_stats(stats)
        
        # Calculate space information
        total_size = sum(info.get("size", 0) for info in updated_mappings.values())
        self.logger.info(f"Total tracked files size: {format_file_size(total_size)}")
    
    def _should_update_file(self, file_info: Dict[str, Any], 
                           existing_mappings: Dict[str, Dict[str, Any]], 
                           last_scan_time: Optional[str]) -> bool:
        """
        Check if a file should be updated in the mapping.
        
        Args:
            file_info: Current file information
            existing_mappings: Existing mappings
            last_scan_time: Last scan timestamp
        
        Returns:
            True if file should be updated
        """
        file_hash = file_info["hash"]
        
        # If file is not in mapping, add it
        if file_hash not in existing_mappings:
            return True
        
        # If file path changed, update it
        existing_info = existing_mappings[file_hash]
        if existing_info["path"] != file_info["path"]:
            return True
        
        # If file was modified since last scan, update it
        if (existing_info.get("mtime") != file_info["mtime"] or
            existing_info.get("size") != file_info["size"]):
            return True
        
        return False
    
    def _check_for_moved_files(self, mappings: Dict[str, Dict[str, Any]], dry_run: bool):
        """
        Check for files that have been moved or deleted.
        
        Args:
            mappings: Current mappings dictionary
            dry_run: If True, only show what would be done
        """
        moved_files = []
        deleted_files = []
        
        for file_hash, file_info in mappings.items():
            file_path = Path(file_info["path"])
            
            if not file_path.exists():
                deleted_files.append((file_hash, file_info))
            elif not file_path.is_relative_to(self.book_directory):
                moved_files.append((file_hash, file_info))
        
        if moved_files or deleted_files:
            self.logger.warning(f"Found {len(moved_files)} moved files and {len(deleted_files)} deleted files")
            
            if moved_files:
                self.logger.info("Moved files:")
                for file_hash, file_info in moved_files:
                    self.logger.info(f"  {file_info['path']}")
            
            if deleted_files:
                self.logger.info("Deleted files:")
                for file_hash, file_info in deleted_files:
                    self.logger.info(f"  {file_info['path']}")
            
            if not dry_run:
                if confirm_operation("Do you want to remove these files from the mapping?"):
                    for file_hash, _ in moved_files + deleted_files:
                        del mappings[file_hash]
                    self.logger.info(f"Removed {len(moved_files + deleted_files)} files from mapping")
                else:
                    self.logger.info("Keeping outdated entries in mapping")
    
    def get_mapping_stats(self) -> Dict[str, Any]:
        """
        Get statistics about the current mapping.
        
        Returns:
            Dictionary containing mapping statistics
        """
        try:
            mapping_data = self.load_mapping()
            mappings = mapping_data.get("mappings", {})
            
            total_files = len(mappings)
            total_size = sum(info.get("size", 0) for info in mappings.values())
            
            format_counts = {}
            for info in mappings.values():
                file_path = Path(info["path"])
                ext = file_path.suffix.lower().lstrip('.')
                format_counts[ext] = format_counts.get(ext, 0) + 1
            
            return {
                "total_files": total_files,
                "total_size": total_size,
                "total_size_formatted": format_file_size(total_size),
                "format_counts": format_counts,
                "last_scan": mapping_data.get("last_scan")
            }
        except Exception as e:
            self.logger.error(f"Failed to get mapping stats: {e}")
            return {}
