"""
File Manager Tools
Search, open, create, move files and folders.
"""

import os
import subprocess
import shutil
from pathlib import Path
from datetime import datetime


def search_files(directory: str, pattern: str, max_results: int = 20) -> dict:
    """Search for files in a directory by pattern.

    Args:
        directory: Directory to search in (e.g., 'C:\\Users\\Username\\Documents')
        pattern: Search pattern (glob format, e.g., '*.txt', '*.py', 'report*')
        max_results: Maximum number of results to return (default: 20)

    Returns:
        dict: List of matching files
    """
    try:
        # Expand user path and environment variables
        search_dir = Path(os.path.expandvars(os.path.expanduser(directory)))

        if not search_dir.exists():
            return {"result": f"Directory not found: {directory}"}

        # Search recursively
        matches = []
        for match in search_dir.rglob(pattern):
            if len(matches) >= max_results:
                break
            matches.append(str(match))

        if matches:
            return {"result": matches}
        else:
            return {"result": f"No files found matching '{pattern}' in {directory}"}

    except Exception as e:
        return {"result": f"Error searching files: {str(e)}"}


def open_file(path: str) -> dict:
    """Open a file with its default application.

    Args:
        path: Full path to the file

    Returns:
        dict: Result of the operation
    """
    try:
        # Expand user path and environment variables
        file_path = os.path.expandvars(os.path.expanduser(path))

        if not os.path.exists(file_path):
            return {"result": f"File not found: {path}"}

        # Use os.startfile on Windows (opens with default app)
        os.startfile(file_path)
        return {"result": f"Opened: {file_path}"}

    except Exception as e:
        return {"result": f"Error opening file: {str(e)}"}


def create_folder(path: str) -> dict:
    """Create a new folder/directory.

    Args:
        path: Full path of the folder to create

    Returns:
        dict: Result of the operation
    """
    try:
        # Expand user path and environment variables
        folder_path = Path(os.path.expandvars(os.path.expanduser(path)))

        if folder_path.exists():
            return {"result": f"Folder already exists: {path}"}

        folder_path.mkdir(parents=True, exist_ok=True)
        return {"result": f"Created folder: {folder_path}"}

    except Exception as e:
        return {"result": f"Error creating folder: {str(e)}"}


def move_file(source: str, destination: str) -> dict:
    """Move a file or folder to a new location.

    Args:
        source: Source file/folder path
        destination: Destination path

    Returns:
        dict: Result of the operation
    """
    try:
        # Expand paths
        src = Path(os.path.expandvars(os.path.expanduser(source)))
        dst = Path(os.path.expandvars(os.path.expanduser(destination)))

        if not src.exists():
            return {"result": f"Source not found: {source}"}

        # If destination is a directory, move into it
        if dst.is_dir():
            dst = dst / src.name

        shutil.move(str(src), str(dst))
        return {"result": f"Moved {src.name} to {dst}"}

    except Exception as e:
        return {"result": f"Error moving file: {str(e)}"}


def copy_file(source: str, destination: str) -> dict:
    """Copy a file or folder to a new location.

    Args:
        source: Source file/folder path
        destination: Destination path

    Returns:
        dict: Result of the operation
    """
    try:
        # Expand paths
        src = Path(os.path.expandvars(os.path.expanduser(source)))
        dst = Path(os.path.expandvars(os.path.expanduser(destination)))

        if not src.exists():
            return {"result": f"Source not found: {source}"}

        if src.is_dir():
            shutil.copytree(str(src), str(dst))
        else:
            # If destination is a directory, copy into it
            if dst.is_dir():
                dst = dst / src.name
            shutil.copy2(str(src), str(dst))

        return {"result": f"Copied {src.name} to {dst}"}

    except Exception as e:
        return {"result": f"Error copying file: {str(e)}"}


def delete_file(path: str, confirm: bool = False) -> dict:
    """Delete a file or folder.

    Args:
        path: Path to file/folder to delete
        confirm: Must be True to actually delete (safety measure)

    Returns:
        dict: Result of the operation
    """
    try:
        if not confirm:
            return {"result": "Safety check: Set confirm=True to actually delete the file/folder"}

        # Expand path
        target = Path(os.path.expandvars(os.path.expanduser(path)))

        if not target.exists():
            return {"result": f"File/folder not found: {path}"}

        if target.is_dir():
            shutil.rmtree(str(target))
            return {"result": f"Deleted folder: {target}"}
        else:
            target.unlink()
            return {"result": f"Deleted file: {target}"}

    except Exception as e:
        return {"result": f"Error deleting: {str(e)}"}


def get_recent_files(directory: str = None, count: int = 10, extensions: str = None) -> dict:
    """Get recently modified files in a directory.

    Args:
        directory: Directory to search (default: user's home directory)
        count: Number of files to return (default: 10)
        extensions: Comma-separated file extensions to filter (e.g., 'txt,pdf,docx')

    Returns:
        dict: List of recent files with modification times
    """
    try:
        # Default to common user directories
        if directory:
            search_dir = Path(os.path.expandvars(os.path.expanduser(directory)))
        else:
            search_dir = Path.home()

        if not search_dir.exists():
            return {"result": f"Directory not found: {directory}"}

        # Parse extensions filter
        ext_filter = None
        if extensions:
            ext_filter = [f".{e.strip().lower().lstrip('.')}" for e in extensions.split(",")]

        # Collect files with modification times
        files_with_times = []
        
        try:
            for item in search_dir.rglob("*"):
                if item.is_file():
                    # Skip hidden and system files
                    if item.name.startswith(".") or item.name.startswith("~"):
                        continue
                    
                    # Apply extension filter
                    if ext_filter and item.suffix.lower() not in ext_filter:
                        continue

                    try:
                        mtime = item.stat().st_mtime
                        files_with_times.append((item, mtime))
                    except (OSError, PermissionError):
                        continue

                # Limit search depth to avoid long waits
                if len(files_with_times) > 1000:
                    break
        except PermissionError:
            pass

        # Sort by modification time (newest first)
        files_with_times.sort(key=lambda x: x[1], reverse=True)

        # Format results
        results = []
        for file_path, mtime in files_with_times[:count]:
            mod_time = datetime.fromtimestamp(mtime).strftime("%Y-%m-%d %H:%M:%S")
            results.append({"file": str(file_path), "modified": mod_time})

        return {"result": results}

    except Exception as e:
        return {"result": f"Error getting recent files: {str(e)}"}


# Tool declarations for Gemini
FILE_TOOL_DECLARATIONS = [
    {
        "name": "search_files",
        "description": "Search for files in a directory using glob patterns. Examples: '*.txt' for all text files, 'report*' for files starting with 'report', '**/*.py' for Python files in subdirectories.",
        "parameters": {
            "type": "OBJECT",
            "properties": {
                "directory": {
                    "type": "STRING",
                    "description": "Directory to search in (e.g., 'C:\\Users\\Username\\Documents', '%USERPROFILE%\\Downloads')",
                },
                "pattern": {
                    "type": "STRING",
                    "description": "Search pattern in glob format (e.g., '*.txt', '*.pdf', 'report*')",
                },
                "max_results": {
                    "type": "INTEGER",
                    "description": "Maximum number of results to return (default: 20)",
                },
            },
            "required": ["directory", "pattern"],
        },
    },
    {
        "name": "open_file",
        "description": "Open a file with its default application (e.g., open a PDF with PDF reader, .docx with Word).",
        "parameters": {
            "type": "OBJECT",
            "properties": {
                "path": {
                    "type": "STRING",
                    "description": "Full path to the file to open",
                },
            },
            "required": ["path"],
        },
    },
    {
        "name": "create_folder",
        "description": "Create a new folder/directory at the specified path.",
        "parameters": {
            "type": "OBJECT",
            "properties": {
                "path": {
                    "type": "STRING",
                    "description": "Full path for the new folder",
                },
            },
            "required": ["path"],
        },
    },
    {
        "name": "move_file",
        "description": "Move a file or folder to a new location.",
        "parameters": {
            "type": "OBJECT",
            "properties": {
                "source": {
                    "type": "STRING",
                    "description": "Source file/folder path",
                },
                "destination": {
                    "type": "STRING",
                    "description": "Destination path",
                },
            },
            "required": ["source", "destination"],
        },
    },
    {
        "name": "get_recent_files",
        "description": "Get a list of recently modified files in a directory.",
        "parameters": {
            "type": "OBJECT",
            "properties": {
                "directory": {
                    "type": "STRING",
                    "description": "Directory to search (default: user's home directory)",
                },
                "count": {
                    "type": "INTEGER",
                    "description": "Number of files to return (default: 10)",
                },
                "extensions": {
                    "type": "STRING",
                    "description": "Comma-separated file extensions to filter (e.g., 'txt,pdf,docx')",
                },
            },
            "required": [],
        },
    },
]
