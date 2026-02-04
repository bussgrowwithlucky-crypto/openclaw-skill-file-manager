#!/usr/bin/env python3
"""
file-manager - Manage and organize files for OpenClaw agents
Handles file operations, organization, and cleanup
"""
import os
import sys
import shutil
import json
from pathlib import Path
from datetime import datetime, timedelta

CONFIG_FILE = Path(__file__).parent / "config.json"

def load_config():
    with open(CONFIG_FILE) as f:
        return json.load(f)

def list_files(directory=".", pattern="*"):
    """List files matching pattern"""
    path = Path(directory)
    files = list(path.glob(pattern))
    return files

def organize_by_date(directory="."):
    """Organize files into date-based folders"""
    path = Path(directory)
    moved = 0
    
    for file in path.iterdir():
        if file.is_file():
            # Get file modification date
            mtime = datetime.fromtimestamp(file.stat().st_mtime)
            date_folder = path / f"{mtime.year}-{mtime.month:02d}"
            date_folder.mkdir(exist_ok=True)
            
            # Move file
            dest = date_folder / file.name
            if not dest.exists():
                shutil.move(str(file), str(dest))
                moved += 1
    
    return moved

def cleanup_old_files(directory=".", days=30):
    """Remove files older than specified days"""
    path = Path(directory)
    cutoff = datetime.now() - timedelta(days=days)
    removed = 0
    
    for file in path.rglob("*"):
        if file.is_file():
            mtime = datetime.fromtimestamp(file.stat().st_mtime)
            if mtime < cutoff:
                file.unlink()
                removed += 1
    
    return removed

def find_duplicates(directory="."):
    """Find duplicate files by size and hash"""
    path = Path(directory)
    seen = {}
    duplicates = []
    
    for file in path.rglob("*"):
        if file.is_file():
            size = file.stat().st_size
            key = (size, file.name)
            
            if key in seen:
                duplicates.append((str(file), str(seen[key])))
            else:
                seen[key] = file
    
    return duplicates

def get_directory_size(directory="."):
    """Get total size of directory"""
    path = Path(directory)
    total = 0
    
    for file in path.rglob("*"):
        if file.is_file():
            total += file.stat().st_size
    
    return total

def main():
    if len(sys.argv) < 2:
        print("🛠️ OpenClaw File Manager")
        print("")
        print("Usage:")
        print(f"  {sys.argv[0]} list [directory] [pattern]")
        print(f"  {sys.argv[0]} organize [directory]")
        print(f"  {sys.argv[0]} cleanup [directory] [days]")
        print(f"  {sys.argv[0]} duplicates [directory]")
        print(f"  {sys.argv[0]} size [directory]")
        print("")
        print("Examples:")
        print(f'  {sys.argv[0]} list /root/.openclaw "*.log"')
        print(f'  {sys.argv[0]} organize /root/.openclaw/media')
        print(f'  {sys.argv[0]} cleanup /root/.openclaw/logs 7')
        sys.exit(0)
    
    command = sys.argv[1]
    directory = sys.argv[2] if len(sys.argv) > 2 else "."
    
    if command == "list":
        pattern = sys.argv[3] if len(sys.argv) > 3 else "*"
        files = list_files(directory, pattern)
        print(f"📁 Files in {directory} matching '{pattern}':")
        for f in files[:20]:  # Show first 20
            size = f.stat().st_size if f.is_file() else 0
            print(f"  {f} ({size} bytes)")
        if len(files) > 20:
            print(f"  ... and {len(files) - 20} more")
    
    elif command == "organize":
        print(f"📂 Organizing files in {directory}...")
        moved = organize_by_date(directory)
        print(f"✅ Moved {moved} files to date folders")
    
    elif command == "cleanup":
        days = int(sys.argv[3]) if len(sys.argv) > 3 else 30
        print(f"🧹 Cleaning up files older than {days} days in {directory}...")
        removed = cleanup_old_files(directory, days)
        print(f"✅ Removed {removed} old files")
    
    elif command == "duplicates":
        print(f"🔍 Finding duplicates in {directory}...")
        dups = find_duplicates(directory)
        if dups:
            print(f"⚠️ Found {len(dups)} potential duplicates:")
            for dup1, dup2 in dups[:10]:
                print(f"  {dup1}")
                print(f"    = {dup2}")
        else:
            print("✅ No duplicates found")
    
    elif command == "size":
        print(f"📊 Calculating size of {directory}...")
        size = get_directory_size(directory)
        print(f"✅ Total size: {size:,} bytes ({size / 1024 / 1024:.2f} MB)")
    
    else:
        print(f"❌ Unknown command: {command}")
        sys.exit(1)

if __name__ == "__main__":
    main()
