"""Tests for configuration management."""

import os
import pytest
import yaml

from dataweave.core.config import PipelineConfig


class TestPipelineConfig:

    def test_default_values(self):
        config = PipelineConfig()
        assert config.get("batch_size") == 10000
        assert config.get("max_retries") == 3
        assert config.get("log_level") == "INFO"

    def test_custom_values(self):
        config = PipelineConfig({"batch_size": 500, "custom_key": "val"})
        assert config["batch_size"] == 500
        assert config["custom_key"] == "val"

    def test_get_default(self):
        config = PipelineConfig()
        assert config.get("nonexistent", "fallback") == "fallback"

    def test_set_value(self):
        config = PipelineConfig()
        config.set("new_key", 42)
        assert config["new_key"] == 42

    def test_update(self):
        config = PipelineConfig()
        config.update({"a": 1, "b": 2})
        assert config["a"] == 1
        assert config["b"] == 2

    def test_as_dict(self):
        config = PipelineConfig({"extra": True})
        d = config.as_dict()
        assert isinstance(d, dict)
        assert "batch_size" in d
        assert d["extra"] is True

    def test_validate_valid(self):
        config = PipelineConfig()
        errors = config.validate()
        assert len(errors) == 0

    def test_validate_invalid_batch(self):
        config = PipelineConfig({"batch_size": -1})
        errors = config.validate()
        assert any("batch_size" in e for e in errors)

    def test_validate_invalid_log_level(self):
        config = PipelineConfig({"log_level": "INVALID"})
        errors = config.validate()
        assert any("log_level" in e for e in errors)

    def test_contains(self):
        config = PipelineConfig()
        assert "batch_size" in config
        assert "nonexistent" not in config

    def test_load_from_file(self, temp_dir):
        cfg_path = os.path.join(temp_dir, "config.yaml")
        with open(cfg_path, "w") as f:
            yaml.dump({"batch_size": 999, "custom": "hello"}, f)
        config = PipelineConfig(config_file=cfg_path)
        assert config["batch_size"] == 999
        assert config["custom"] == "hello"

    def test_load_missing_file(self):
        with pytest.raises(FileNotFoundError):
            PipelineConfig(config_file="/nonexistent/config.yaml")
