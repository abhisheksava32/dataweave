"""Base class for output formatters."""

from abc import ABC, abstractmethod
import logging

logger = logging.getLogger(__name__)


class BaseFormatter(ABC):
    """Abstract base class for data output formatters."""

    def __init__(self, name, output_path=None):
        self.name = name
        self.output_path = output_path
        self._metadata = {}

    @abstractmethod
    def format(self, data, **kwargs):
        raise NotImplementedError

    def write(self, data, path=None, **kwargs):
        output_path = path or self.output_path
        if not output_path:
            raise ValueError("No output path specified")
        formatted = self.format(data, **kwargs)
        self._write_output(formatted, output_path)
        self._metadata["output_path"] = output_path
        logger.info("Wrote output to %s using %s formatter", output_path, self.name)
        return output_path

    def _write_output(self, content, path):
        import os
        output_dir = os.path.dirname(path)
        if output_dir and not os.path.exists(output_dir):
            os.makedirs(output_dir, exist_ok=True)
        mode = "w" if isinstance(content, str) else "wb"
        with open(path, mode) as f:
            f.write(content)

    def get_metadata(self):
        return dict(self._metadata)

    def __repr__(self):
        return f"{self.__class__.__name__}(name={self.name})"
