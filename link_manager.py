"""
Link management for Koodo Reader Link Tool.

Handles creating symbolic links to replace duplicate files in Koodo library.
"""

import os
from pathlib import Path
from typing import Dict, List, Any, Tuple, Optional
import send2trash
from tqdm import tqdm

from config import Config
from logger import Logger
from md5_manager import MD5Manager
from utils import (
    get_file_info, scan_directory, is_symlink, create_symlink,
    format_file_size, confirm_operation, has_write_permission
)


class LinkManager:
    """Manages symbolic link creation for duplicate ebook files."""
    
    def __init__(self, config: Config, logger: Logger):
        """
        Initialize LinkManager.
        
        Args:
            config: Configuration object
            logger: Logger object
        """
        self.config = config
        self.logger = logger
        self.koodo_directory = config.get_koodo_library_directory()
        self.supported_formats = config.get_supported_formats()
        self.md5_manager = MD5Manager(config, logger)
    
    def create_symbolic_links(self, dry_run: bool = False):
        """
        Create symbolic links to replace duplicate files in Koodo library.
        
        Args:
            dry_run: If True, only show what would be done
        """
        self.logger.info("Starting symbolic link creation")
        
        # Load MD5 mapping
        try:
            mapping_data = self.md5_manager.load_mapping()
            mappings = mapping_data.get("mappings", {})
        except Exception as e:
            self.logger.error(f"Failed to load MD5 mapping: {e}")
            raise
        
        if not mappings:
            self.logger.warning("No MD5 mapping found. Please run --scan first.")
            return
        
        # Scan Koodo library for files
        self.logger.info(f"Scanning Koodo library: {self.koodo_directory}")
        try:
            koodo_files = scan_directory(self.koodo_directory, self.supported_formats)
        except OSError as e:
            self.logger.error(f"Failed to scan Koodo library: {e}")
            raise
        
        self.logger.info(f"Found {len(koodo_files)} files in Koodo library")
        
        if not koodo_files:
            self.logger.info("No files to process in Koodo library")
            return
        
        # Find candidates for linking
        link_candidates = self._find_link_candidates(koodo_files, mappings)
        
        if not link_candidates:
            self.logger.info("No duplicate files found to link")
            return
        
        # Show summary
        total_size_saved = sum(candidate["size"] for candidate in link_candidates)
        self.logger.info(f"Found {len(link_candidates)} files that can be linked")
        self.logger.info(f"Potential space savings: {format_file_size(total_size_saved)}")
        
        if dry_run:
            self._show_link_preview(link_candidates)
            return
        
        # Confirm operation
        if not confirm_operation(f"Create {len(link_candidates)} symbolic links?"):
            self.logger.info("Operation cancelled by user")
            return
        
        # Process link candidates
        self._process_link_candidates(link_candidates)
    
    def _find_link_candidates(self, koodo_files: List[Path], 
                             mappings: Dict[str, Dict[str, Any]]) -> List[Dict[str, Any]]:
        """
        Find files in Koodo library that can be replaced with symbolic links.
        
        Args:
            koodo_files: List of files in Koodo library
            mappings: MD5 mappings
        
        Returns:
            List of link candidate dictionaries
        """
        candidates = []
        
        for koodo_file in tqdm(koodo_files, desc="Analyzing files"):
            try:
                # Skip if already a symbolic link
                if is_symlink(koodo_file):
                    self.logger.debug(f"Already a symlink: {koodo_file}")
                    continue
                
                # Check write permission
                if not has_write_permission(koodo_file):
                    self.logger.warning(f"No write permission: {koodo_file}")
                    continue
                
                # Calculate MD5 of koodo file
                try:
                    koodo_info = get_file_info(koodo_file)
                except (OSError, IOError) as e:
                    self.logger.error(f"Cannot read {koodo_file}: {e}")
                    continue
                
                koodo_hash = koodo_info["hash"]
                
                # Look for matching file in mappings
                if koodo_hash in mappings:
                    original_info = mappings[koodo_hash]
                    original_path = Path(original_info["path"])
                    
                    # Verify original file still exists
                    if not original_path.exists():
                        self.logger.warning(f"Original file not found: {original_path}")
                        continue
                    
                    # Verify files are actually the same
                    if self._verify_files_match(koodo_file, original_path, koodo_info, original_info):
                        candidates.append({
                            "koodo_file": koodo_file,
                            "original_file": original_path,
                            "hash": koodo_hash,
                            "size": koodo_info["size"]
                        })
                        self.logger.debug(f"Found candidate: {koodo_file} -> {original_path}")
                
            except Exception as e:
                self.logger.error(f"Error processing {koodo_file}: {e}")
                continue
        
        return candidates
    
    def _verify_files_match(self, koodo_file: Path, original_file: Path,
                           koodo_info: Dict[str, Any], original_info: Dict[str, Any]) -> bool:
        """
        Verify that two files actually match.
        
        Args:
            koodo_file: Koodo library file
            original_file: Original file
            koodo_info: Koodo file information
            original_info: Original file information
        
        Returns:
            True if files match
        """
        # Check if they're the same file (hard link)
        if koodo_file.samefile(original_file):
            self.logger.debug(f"Files are the same: {koodo_file}")
            return False
        
        # Check size match
        if koodo_info["size"] != original_info["size"]:
            self.logger.warning(f"Size mismatch for {koodo_file}")
            return False
        
        # Check hash match (already done in calling function, but double-check)
        if koodo_info["hash"] != original_info["hash"]:
            self.logger.warning(f"Hash mismatch for {koodo_file}")
            return False
        
        return True
    
    def _show_link_preview(self, candidates: List[Dict[str, Any]]):
        """
        Show preview of what would be linked.
        
        Args:
            candidates: List of link candidates
        """
        self.logger.info("=== Link Preview ===")
        
        for i, candidate in enumerate(candidates, 1):
            koodo_file = candidate["koodo_file"]
            original_file = candidate["original_file"]
            size = candidate["size"]
            
            self.logger.info(f"{i}. {koodo_file}")
            self.logger.info(f"   -> {original_file}")
            self.logger.info(f"   Size: {format_file_size(size)}")
        
        total_size = sum(c["size"] for c in candidates)
        self.logger.info(f"\nTotal space that would be saved: {format_file_size(total_size)}")
        self.logger.info("=" * 50)
    
    def _process_link_candidates(self, candidates: List[Dict[str, Any]]):
        """
        Process link candidates and create symbolic links.
        
        Args:
            candidates: List of link candidates
        """
        stats = {
            "links_created": 0,
            "links_failed": 0,
            "space_saved": 0,
            "errors": 0
        }
        
        for candidate in tqdm(candidates, desc="Creating links"):
            koodo_file = candidate["koodo_file"]
            original_file = candidate["original_file"]
            file_size = candidate["size"]
            
            try:
                # Create symbolic link safely
                if self._create_link_safely(koodo_file, original_file):
                    stats["links_created"] += 1
                    stats["space_saved"] += file_size
                    self.logger.log_operation(
                        "LINK", str(koodo_file), str(original_file), True
                    )
                else:
                    stats["links_failed"] += 1
                    self.logger.log_operation(
                        "LINK", str(koodo_file), str(original_file), False
                    )
            
            except Exception as e:
                stats["errors"] += 1
                self.logger.log_operation(
                    "LINK", str(koodo_file), str(original_file), False, str(e)
                )
        
        # Update stats formatting
        stats["space_saved_formatted"] = format_file_size(stats["space_saved"])
        
        # Log final statistics
        self.logger.log_stats(stats)
        
        if stats["links_created"] > 0:
            self.logger.info(f"Successfully created {stats['links_created']} symbolic links")
            self.logger.info(f"Space saved: {stats['space_saved_formatted']}")
    
    def _create_link_safely(self, koodo_file: Path, original_file: Path) -> bool:
        """
        Safely create a symbolic link by first moving the original to trash.
        
        Args:
            koodo_file: File to replace with symlink
            original_file: Target file for symlink
        
        Returns:
            True if link was created successfully
        """
        try:
            # Verify original file still exists
            if not original_file.exists():
                self.logger.error(f"Original file not found: {original_file}")
                return False
            
            # Move koodo file to trash
            send2trash.send2trash(str(koodo_file))
            self.logger.debug(f"Moved to trash: {koodo_file}")
            
            # Create symbolic link
            create_symlink(original_file, koodo_file)
            self.logger.debug(f"Created symlink: {koodo_file} -> {original_file}")
            
            return True
            
        except Exception as e:
            self.logger.error(f"Failed to create link {koodo_file} -> {original_file}: {e}")
            
            # Try to recover if symlink creation failed
            if not koodo_file.exists():
                try:
                    # Note: send2trash doesn't provide easy recovery,
                    # so we log the issue for manual recovery
                    self.logger.critical(
                        f"File was moved to trash but symlink creation failed: {koodo_file}"
                    )
                    self.logger.critical(
                        f"Manual recovery may be needed. Target was: {original_file}"
                    )
                except Exception:
                    pass
            
            return False
    
    def validate_existing_links(self) -> Dict[str, Any]:
        """
        Validate existing symbolic links in Koodo library.
        
        Returns:
            Dictionary containing validation results
        """
        self.logger.info("Validating existing symbolic links")
        
        try:
            koodo_files = scan_directory(self.koodo_directory, self.supported_formats)
        except OSError as e:
            self.logger.error(f"Failed to scan Koodo library: {e}")
            return {}
        
        stats = {
            "total_files": len(koodo_files),
            "symlinks": 0,
            "valid_symlinks": 0,
            "broken_symlinks": 0,
            "regular_files": 0
        }
        
        broken_links = []
        
        for file_path in koodo_files:
            if is_symlink(file_path):
                stats["symlinks"] += 1
                
                # Check if symlink target exists
                try:
                    if file_path.resolve().exists():
                        stats["valid_symlinks"] += 1
                    else:
                        stats["broken_symlinks"] += 1
                        broken_links.append(file_path)
                except (OSError, RuntimeError):
                    stats["broken_symlinks"] += 1
                    broken_links.append(file_path)
            else:
                stats["regular_files"] += 1
        
        if broken_links:
            self.logger.warning(f"Found {len(broken_links)} broken symbolic links:")
            for link in broken_links:
                self.logger.warning(f"  {link}")
        
        self.logger.log_stats(stats)
        return {"stats": stats, "broken_links": broken_links}
