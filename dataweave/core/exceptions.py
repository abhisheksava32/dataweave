"""Custom exception classes for DataWeave."""


class DataWeaveError(Exception):
    """Base exception for all DataWeave errors."""

    def __init__(self, message, details=None):
        super().__init__(message)
        self.message = message
        self.details = details or {}

    def __str__(self):
        base = self.message
        if self.details:
            base += f" | details: {self.details}"
        return base


class PipelineError(DataWeaveError):
    """Raised when a pipeline execution fails."""

    def __init__(self, message, stage=None, **kwargs):
        super().__init__(message, **kwargs)
        self.stage = stage


class ConnectorError(DataWeaveError):
    """Raised when a data connector operation fails."""

    def __init__(self, message, connector_type=None, **kwargs):
        super().__init__(message, **kwargs)
        self.connector_type = connector_type


class TransformError(DataWeaveError):
    """Raised when a data transformation fails."""

    def __init__(self, message, transform_name=None, **kwargs):
        super().__init__(message, **kwargs)
        self.transform_name = transform_name


class ValidationError(DataWeaveError):
    """Raised when data validation fails."""

    def __init__(self, message, violations=None, **kwargs):
        super().__init__(message, **kwargs)
        self.violations = violations or []


class SchemaError(DataWeaveError):
    """Raised when schema operations fail."""
    pass


class ConfigError(DataWeaveError):
    """Raised when configuration is invalid."""
    pass


class RetryError(DataWeaveError):
    """Raised when all retry attempts are exhausted."""

    def __init__(self, message, attempts=0, last_error=None, **kwargs):
        super().__init__(message, **kwargs)
        self.attempts = attempts
        self.last_error = last_error


class SchedulerError(DataWeaveError):
    """Raised when pipeline scheduling fails."""
    pass


class LineageError(DataWeaveError):
    """Raised when lineage tracking fails."""
    pass
