"""
Koodo Reader Link Tool

A tool to solve Koodo Reader's reference mode import issue by creating symbolic links
to avoid duplicate ebook files and save storage space.

Author: AI Assistant
Date: 2025-08-31
"""

import argparse
import sys
import os
from pathlib import Path

from config import Config
from md5_manager import MD5Manager
from link_manager import LinkManager
from logger import Logger


def main():
    """Main entry point for the Koodo Reader Link Tool."""
    parser = argparse.ArgumentParser(
        description="Koodo Reader Link Tool - Manage ebook duplicates with symbolic links"
    )
    parser.add_argument(
        "--scan",
        action="store_true",
        help="Scan and update MD5 mapping for ebook files"
    )
    parser.add_argument(
        "--link",
        action="store_true",
        help="Create symbolic links to replace duplicate files"
    )
    parser.add_argument(
        "--config",
        type=str,
        help="Path to configuration file (optional)"
    )
    parser.add_argument(
        "--dry-run",
        action="store_true",
        help="Show what would be done without actually doing it"
    )
    parser.add_argument(
        "--verbose", "-v",
        action="store_true",
        help="Enable verbose output"
    )

    args = parser.parse_args()

    # Validate arguments
    if not args.scan and not args.link:
        parser.print_help()
        print("\nError: You must specify either --scan or --link")
        sys.exit(1)

    if args.scan and args.link:
        parser.print_help()
        print("\nError: You cannot specify both --scan and --link at the same time")
        sys.exit(1)

    try:
        # Initialize configuration
        config = Config(args.config)
        
        # Initialize logger
        logger = Logger(config.get_log_directory(), verbose=args.verbose)
        logger.info(f"Starting Koodo Reader Link Tool")
        logger.info(f"Arguments: {vars(args)}")

        if args.scan:
            # Execute MD5 mapping scan
            logger.info("Starting MD5 mapping scan")
            md5_manager = MD5Manager(config, logger)
            md5_manager.scan_and_update_mapping(dry_run=args.dry_run)
            logger.info("MD5 mapping scan completed")

        elif args.link:
            # Execute symbolic link creation
            logger.info("Starting symbolic link creation")
            link_manager = LinkManager(config, logger)
            link_manager.create_symbolic_links(dry_run=args.dry_run)
            logger.info("Symbolic link creation completed")

    except KeyboardInterrupt:
        print("\nOperation cancelled by user")
        sys.exit(1)
    except Exception as e:
        print(f"Error: {e}")
        if args.verbose:
            import traceback
            traceback.print_exc()
        sys.exit(1)


if __name__ == "__main__":
    main()
