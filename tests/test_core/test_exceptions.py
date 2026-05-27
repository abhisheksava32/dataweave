"""Tests for custom exceptions."""

import pytest
from dataweave.core.exceptions import (
    DataWeaveError, PipelineError, ConnectorError,
    TransformError, ValidationError, RetryError,
    SchemaError, ConfigError, SchedulerError,
)


class TestExceptions:

    def test_base_error_message(self):
        err = DataWeaveError("test error")
        assert str(err) == "test error"
        assert err.message == "test error"

    def test_base_error_details(self):
        err = DataWeaveError("fail", details={"key": "val"})
        assert err.details == {"key": "val"}
        assert "key" in str(err)

    def test_pipeline_error_stage(self):
        err = PipelineError("broken", stage="extract_0")
        assert err.stage == "extract_0"
        assert isinstance(err, DataWeaveError)

    def test_connector_error_type(self):
        err = ConnectorError("timeout", connector_type="api")
        assert err.connector_type == "api"

    def test_transform_error_name(self):
        err = TransformError("bad col", transform_name="filter")
        assert err.transform_name == "filter"

    def test_validation_error_violations(self):
        err = ValidationError("invalid", violations=["a", "b"])
        assert len(err.violations) == 2

    def test_retry_error_fields(self):
        err = RetryError("exhausted", attempts=3, last_error=ValueError("x"))
        assert err.attempts == 3
        assert err.last_error is not None

    def test_schema_error(self):
        err = SchemaError("bad schema")
        assert isinstance(err, DataWeaveError)

    def test_config_error(self):
        err = ConfigError("missing key")
        assert isinstance(err, DataWeaveError)

    def test_scheduler_error(self):
        err = SchedulerError("schedule conflict")
        assert isinstance(err, DataWeaveError)
