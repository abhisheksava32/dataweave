"""Tests for CLI main entry point."""

import pytest
from click.testing import CliRunner

from dataweave.cli.main import cli


class TestCli:

    def test_version(self):
        runner = CliRunner()
        result = runner.invoke(cli, ["--version"])
        assert result.exit_code == 0
        assert "dataweave" in result.output.lower()

    def test_help(self):
        runner = CliRunner()
        result = runner.invoke(cli, ["--help"])
        assert result.exit_code == 0
        assert "pipeline" in result.output.lower() or "Usage" in result.output

    def test_run_missing_file(self):
        runner = CliRunner()
        result = runner.invoke(cli, ["run", "nonexistent.yaml"])
        assert result.exit_code != 0

    def test_inspect_missing_file(self):
        runner = CliRunner()
        result = runner.invoke(cli, ["inspect", "nonexistent.csv"])
        assert result.exit_code != 0

    def test_init_command(self, tmp_path):
        runner = CliRunner()
        with runner.isolated_filesystem(temp_dir=tmp_path):
            result = runner.invoke(cli, ["init", "my_pipeline"])
            assert result.exit_code == 0
            assert "Initialized" in result.output
