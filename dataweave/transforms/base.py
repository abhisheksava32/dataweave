"""Base class for data transforms."""

from abc import ABC, abstractmethod
import logging

logger = logging.getLogger(__name__)


class BaseTransform(ABC):
    """Abstract base class for data transformations."""

    def __init__(self, name, description=""):
        self.name = name
        self.description = description
        self._input_columns = None
        self._output_columns = None

    @abstractmethod
    def execute(self, df):
        raise NotImplementedError

    def validate_input(self, df):
        if self._input_columns:
            missing = set(self._input_columns) - set(df.columns)
            if missing:
                raise ValueError(f"Missing required columns: {missing}")

    def get_info(self):
        return {
            "name": self.name,
            "type": self.__class__.__name__,
            "description": self.description,
        }

    def __repr__(self):
        return f"{self.__class__.__name__}(name={self.name})"
