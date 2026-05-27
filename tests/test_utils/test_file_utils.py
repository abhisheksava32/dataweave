"""Tests for file utilities."""

import os
import pytest

from dataweave.utils.file_utils import (
    ensure_dir, file_extension, file_size, list_files,
    copy_file, safe_delete, read_text, write_text, temp_path,
)


class TestFileUtils:

    def test_ensure_dir(self, temp_dir):
        new_dir = os.path.join(temp_dir, "sub", "nested")
        ensure_dir(new_dir)
        assert os.path.isdir(new_dir)

    def test_file_extension(self):
        assert file_extension("test.csv") == "csv"
        assert file_extension("data.tar.gz") == "gz"
        assert file_extension("noext") == ""

    def test_file_size(self, csv_file):
        size = file_size(csv_file)
        assert size > 0

    def test_file_size_missing(self):
        assert file_size("/nonexistent/file.txt") == 0

    def test_list_files(self, temp_dir):
        for name in ["a.txt", "b.txt", "c.csv"]:
            open(os.path.join(temp_dir, name), "w").close()
        txt_files = list_files(temp_dir, "*.txt")
        assert len(txt_files) == 2

    def test_copy_file(self, temp_dir, csv_file):
        dst = os.path.join(temp_dir, "copy.csv")
        copy_file(csv_file, dst)
        assert os.path.exists(dst)

    def test_safe_delete(self, temp_dir):
        path = os.path.join(temp_dir, "deleteme.txt")
        open(path, "w").close()
        assert safe_delete(path) is True
        assert safe_delete(path) is False

    def test_read_write_text(self, temp_dir):
        path = os.path.join(temp_dir, "text.txt")
        write_text(path, "hello world")
        assert read_text(path) == "hello world"

    def test_temp_path(self):
        path = temp_path(prefix="test_")
        assert os.path.exists(path)
        os.remove(path)
