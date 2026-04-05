"""Encoding detection and conversion utilities."""

import os
import logging

logger = logging.getLogger(__name__)

BOM_MARKERS = {
    b"\xef\xbb\xbf": "utf-8-sig",
    b"\xff\xfe": "utf-16-le",
    b"\xfe\xff": "utf-16-be",
}


def detect_encoding(file_path, sample_size=8192):
    """Detect the encoding of a file by examining its contents."""
    with open(file_path, "rb") as f:
        raw = f.read(sample_size)

    for bom, encoding in BOM_MARKERS.items():
        if raw.startswith(bom):
            return encoding

    try:
        raw.decode("utf-8")
        return "utf-8"
    except UnicodeDecodeError:
        pass

    try:
        raw.decode("latin-1")
        return "latin-1"
    except UnicodeDecodeError:
        pass

    return "utf-8"


def convert_encoding(input_path, output_path, source_encoding, target_encoding="utf-8"):
    """Convert a file from one encoding to another."""
    with open(input_path, "r", encoding=source_encoding) as f:
        content = f.read()

    with open(output_path, "w", encoding=target_encoding) as f:
        f.write(content)

    logger.info("Converted %s from %s to %s",
                input_path, source_encoding, target_encoding)
    return output_path


def strip_bom(content):
    """Remove BOM from string content."""
    if isinstance(content, str):
        return content.lstrip("\ufeff")
    elif isinstance(content, bytes):
        for bom in BOM_MARKERS:
            if content.startswith(bom):
                return content[len(bom):]
    return content


def safe_decode(raw_bytes, encoding=None):
    """Safely decode bytes to string, trying multiple encodings."""
    if encoding:
        return raw_bytes.decode(encoding)

    encodings = ["utf-8", "utf-8-sig", "latin-1", "cp1252", "ascii"]
    for enc in encodings:
        try:
            return raw_bytes.decode(enc)
        except (UnicodeDecodeError, LookupError):
            continue

    return raw_bytes.decode("utf-8", errors="replace")
