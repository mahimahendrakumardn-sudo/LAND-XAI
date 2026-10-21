#!/usr/bin/env python3
"""
LAND-XAI Project Packaging Script.
Creates a clean, portable ZIP archive of the entire LAND-XAI project,
excluding temporary caches (__pycache__, *.pyc) and heavy node_modules
to prevent Windows MAX_PATH extraction errors, while retaining all source code,
configuration, tests, documentation, research papers, scripts, and pre-built frontend distribution.
"""

import os
import sys
import zipfile
from pathlib import Path

# Paths
PROJECT_ROOT = Path("C:/Users/Admin/.gemini/antigravity/scratch/LAND-XAI").resolve()
OUTPUT_ZIP = Path("C:/Users/Admin/.gemini/antigravity/scratch/LAND-XAI.zip").resolve()
OUTPUT_ZIP_INTERNAL = PROJECT_ROOT / "LAND-XAI-Complete.zip"

EXCLUDE_DIRS = {
    "node_modules",
    "__pycache__",
    ".pytest_cache",
    ".git",
    ".idea",
    ".vscode"
}

EXCLUDE_EXTENSIONS = {
    ".pyc",
    ".pyo",
    ".pyd",
    ".log",
    ".tmp"
}

EXCLUDE_FILES = {
    "LAND-XAI.zip",
    "LAND-XAI-Complete.zip"
}

def create_project_zip():
    print(f"Packaging LAND-XAI from: {PROJECT_ROOT}")
    print(f"Target archive destination: {OUTPUT_ZIP}")
    
    total_files = 0
    total_uncompressed_bytes = 0

    with zipfile.ZipFile(OUTPUT_ZIP, "w", compression=zipfile.ZIP_DEFLATED, compresslevel=6) as zipf:
        for root, dirs, files in os.walk(PROJECT_ROOT):
            # Filter out excluded directories in-place
            dirs[:] = [d for d in dirs if d not in EXCLUDE_DIRS]
            
            rel_dir = os.path.relpath(root, PROJECT_ROOT)
            
            for file in files:
                if file in EXCLUDE_FILES:
                    continue
                ext = os.path.splitext(file)[1].lower()
                if ext in EXCLUDE_EXTENSIONS:
                    continue
                
                full_path = Path(root) / file
                arcname = os.path.join("LAND-XAI", rel_dir, file) if rel_dir != "." else os.path.join("LAND-XAI", file)
                # Normalize slashes for cross-platform compatibility
                arcname = arcname.replace("\\", "/")
                
                zipf.write(full_path, arcname)
                total_files += 1
                total_uncompressed_bytes += full_path.stat().st_size

    zip_size_mb = OUTPUT_ZIP.stat().st_size / (1024 * 1024)
    raw_size_mb = total_uncompressed_bytes / (1024 * 1024)
    
    print(f"Archive successfully created!")
    print(f" - Total files packaged: {total_files}")
    print(f" - Uncompressed size:    {raw_size_mb:.2f} MB")
    print(f" - Compressed ZIP size:   {zip_size_mb:.2f} MB")
    print(f" - Archive location:     {OUTPUT_ZIP}")
    
    # Also write copy inside project root for immediate visibility
    import shutil
    shutil.copy2(OUTPUT_ZIP, OUTPUT_ZIP_INTERNAL)
    print(f" - Internal copy:        {OUTPUT_ZIP_INTERNAL}")

if __name__ == "__main__":
    create_project_zip()
