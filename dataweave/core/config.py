"""Configuration management for DataWeave."""

import os
import yaml


_DEFAULTS = {
    "batch_size": 10000,
    "max_retries": 3,
    "retry_delay": 5,
    "log_level": "INFO",
    "log_file": None,
    "output_dir": "./output",
    "temp_dir": "./tmp",
    "date_format": "%Y-%m-%d",
    "datetime_format": "%Y-%m-%dT%H:%M:%S",
    "csv_delimiter": ",",
    "csv_quotechar": '"',
    "encoding": "utf-8",
    "null_values": ["", "NA", "N/A", "NaN", "None"],
    "parallel_workers": 1,
    "enable_lineage": True,
    "enable_profiling": False,
    "db_echo": False,
}


class PipelineConfig:
    """Manages pipeline configuration settings."""

    def __init__(self, config_dict=None, config_file=None):
        self._config = dict(_DEFAULTS)
        if config_file:
            self._load_file(config_file)
        if config_dict:
            self._config.update(config_dict)

    def _load_file(self, path):
        if not os.path.exists(path):
            raise FileNotFoundError(f"Config file not found: {path}")
        with open(path, "r") as f:
            data = yaml.safe_load(f)
        if isinstance(data, dict):
            self._config.update(data)

    def get(self, key, default=None):
        return self._config.get(key, default)

    def set(self, key, value):
        self._config[key] = value

    def update(self, mapping):
        self._config.update(mapping)

    def as_dict(self):
        return dict(self._config)

    def validate(self):
        errors = []
        if self._config["batch_size"] < 1:
            errors.append("batch_size must be >= 1")
        if self._config["max_retries"] < 0:
            errors.append("max_retries must be >= 0")
        if self._config["retry_delay"] < 0:
            errors.append("retry_delay must be >= 0")
        valid_levels = {"DEBUG", "INFO", "WARNING", "ERROR", "CRITICAL"}
        if self._config["log_level"] not in valid_levels:
            errors.append(f"log_level must be one of {valid_levels}")
        return errors

    def __getitem__(self, key):
        return self._config[key]

    def __setitem__(self, key, value):
        self._config[key] = value

    def __contains__(self, key):
        return key in self._config

    def __repr__(self):
        return f"PipelineConfig({self._config})"
