"""File handling utilities."""

import os
import shutil
import glob
import logging

logger = logging.getLogger(__name__)


def ensure_dir(path):
    """Create directory if it does not exist."""
    if path and not os.path.exists(path):
        os.makedirs(path, exist_ok=True)
    return path


def file_extension(path):
    """Get file extension without the dot."""
    _, ext = os.path.splitext(path)
    return ext.lstrip(".")


def file_size(path):
    """Get file size in bytes."""
    if os.path.exists(path):
        return os.path.getsize(path)
    return 0


def file_size_human(path):
    """Get human-readable file size."""
    size = file_size(path)
    for unit in ["B", "KB", "MB", "GB"]:
        if size < 1024:
            return f"{size:.1f} {unit}"
        size /= 1024
    return f"{size:.1f} TB"


def list_files(directory, pattern="*", recursive=False):
    """List files matching a pattern."""
    if recursive:
        search_pattern = os.path.join(directory, "**", pattern)
        return glob.glob(search_pattern, recursive=True)
    else:
        search_pattern = os.path.join(directory, pattern)
        return glob.glob(search_pattern)


def copy_file(src, dst):
    """Copy a file, creating destination directory if needed."""
    ensure_dir(os.path.dirname(dst))
    shutil.copy2(src, dst)
    return dst


def safe_delete(path):
    """Delete a file if it exists."""
    if os.path.exists(path):
        os.remove(path)
        return True
    return False


def read_text(path, encoding="utf-8"):
    """Read a text file and return its contents."""
    with open(path, "r", encoding=encoding) as f:
        return f.read()


def write_text(path, content, encoding="utf-8"):
    """Write text content to a file."""
    ensure_dir(os.path.dirname(path))
    with open(path, "w", encoding=encoding) as f:
        f.write(content)
    return path


def temp_path(prefix="dataweave_", suffix="", dir=None):
    """Generate a temporary file path."""
    import tempfile
    fd, path = tempfile.mkstemp(prefix=prefix, suffix=suffix, dir=dir)
    os.close(fd)
    return path
