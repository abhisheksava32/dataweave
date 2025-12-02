"""Base class for data validators."""

from abc import ABC, abstractmethod
import logging

logger = logging.getLogger(__name__)


class ValidationResult:
    """Holds the result of a single validation check."""

    def __init__(self, is_valid, column=None, row_index=None,
                 value=None, message="", rule_name=""):
        self.is_valid = is_valid
        self.column = column
        self.row_index = row_index
        self.value = value
        self.message = message
        self.rule_name = rule_name

    def to_dict(self):
        return {
            "is_valid": self.is_valid,
            "column": self.column,
            "row_index": self.row_index,
            "value": self.value,
            "message": self.message,
            "rule_name": self.rule_name,
        }

    def __repr__(self):
        status = "PASS" if self.is_valid else "FAIL"
        return f"ValidationResult({status}, col={self.column}, row={self.row_index})"


class BaseValidator(ABC):
    """Abstract base class for data validators."""

    def __init__(self, name, description=""):
        self.name = name
        self.description = description

    @abstractmethod
    def validate(self, df):
        """Returns a list of ValidationResult objects."""
        raise NotImplementedError

    def get_violations(self, df):
        results = self.validate(df)
        return [r for r in results if not r.is_valid]

    def is_valid(self, df):
        violations = self.get_violations(df)
        return len(violations) == 0

    def get_info(self):
        return {
            "name": self.name,
            "type": self.__class__.__name__,
            "description": self.description,
        }

    def __repr__(self):
        return f"{self.__class__.__name__}(name={self.name})"
