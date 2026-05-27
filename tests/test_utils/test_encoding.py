"""Tests for encoding utilities."""

import os
import pytest

from dataweave.utils.encoding import (
    detect_encoding, strip_bom, safe_decode,
)


class TestEncoding:

    def test_detect_utf8(self, temp_dir):
        path = os.path.join(temp_dir, "utf8.txt")
        with open(path, "w", encoding="utf-8") as f:
            f.write("hello world")
        assert detect_encoding(path) == "utf-8"

    def test_detect_bom(self, temp_dir):
        path = os.path.join(temp_dir, "bom.txt")
        with open(path, "wb") as f:
            f.write(b"\xef\xbb\xbfhello")
        enc = detect_encoding(path)
        assert enc == "utf-8-sig"

    def test_strip_bom_string(self):
        result = strip_bom("\ufeffhello")
        assert result == "hello"

    def test_strip_bom_no_bom(self):
        assert strip_bom("hello") == "hello"

    def test_safe_decode(self):
        raw = b"hello world"
        assert safe_decode(raw) == "hello world"

    def test_safe_decode_with_encoding(self):
        raw = "hello".encode("utf-8")
        assert safe_decode(raw, "utf-8") == "hello"
