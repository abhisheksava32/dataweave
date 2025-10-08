"""Base class for data connectors."""

from abc import ABC, abstractmethod
import logging

logger = logging.getLogger(__name__)


class BaseConnector(ABC):
    """Abstract base class for data source and sink connectors."""

    def __init__(self, name, connector_type="generic"):
        self.name = name
        self.connector_type = connector_type
        self._metadata = {}

    @abstractmethod
    def read(self, **kwargs):
        raise NotImplementedError

    @abstractmethod
    def write(self, data, **kwargs):
        raise NotImplementedError

    def validate_connection(self):
        return True

    def get_metadata(self):
        return dict(self._metadata)

    def set_metadata(self, key, value):
        self._metadata[key] = value

    def close(self):
        pass

    def __enter__(self):
        return self

    def __exit__(self, exc_type, exc_val, exc_tb):
        self.close()
        return False

    def __repr__(self):
        return f"{self.__class__.__name__}(name={self.name})"
