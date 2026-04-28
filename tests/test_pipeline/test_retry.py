"""Tests for retry logic."""

import pytest
from unittest.mock import MagicMock, patch

from dataweave.pipeline.retry import RetryExecutor, RetryPolicy
from dataweave.pipeline.definition import PipelineDefinition
from dataweave.core.exceptions import PipelineError, RetryError


class TestRetryPolicy:

    def test_default_policy(self):
        policy = RetryPolicy()
        assert policy.max_retries == 3
        assert policy.delay_seconds == 5

    def test_should_retry(self):
        policy = RetryPolicy(max_retries=3)
        assert policy.should_retry(PipelineError("fail"), 0) is True
        assert policy.should_retry(PipelineError("fail"), 3) is False

    def test_backoff_delay(self):
        policy = RetryPolicy(delay_seconds=1, backoff_factor=2.0)
        assert policy.get_delay(0) == 1
        assert policy.get_delay(1) == 2
        assert policy.get_delay(2) == 4


class TestRetryExecutor:

    @patch("dataweave.pipeline.retry.time.sleep")
    def test_successful_first_try(self, mock_sleep):
        executor = MagicMock()
        executor.execute.return_value = ("data", MagicMock())

        pipeline = PipelineDefinition("test")
        retry = RetryExecutor(executor=executor)
        result = retry.execute_with_retry(pipeline)

        assert result is not None
        assert executor.execute.call_count == 1
        mock_sleep.assert_not_called()

    @patch("dataweave.pipeline.retry.time.sleep")
    def test_retry_then_success(self, mock_sleep):
        executor = MagicMock()
        executor.execute.side_effect = [
            PipelineError("fail 1"),
            PipelineError("fail 2"),
            ("data", MagicMock()),
        ]

        pipeline = PipelineDefinition("test")
        retry = RetryExecutor(
            executor=executor,
            policy=RetryPolicy(max_retries=3, delay_seconds=0),
        )
        result = retry.execute_with_retry(pipeline)
        assert result is not None
        assert executor.execute.call_count == 3

    @patch("dataweave.pipeline.retry.time.sleep")
    def test_all_retries_fail(self, mock_sleep):
        executor = MagicMock()
        executor.execute.side_effect = PipelineError("always fails")

        pipeline = PipelineDefinition("test")
        retry = RetryExecutor(
            executor=executor,
            policy=RetryPolicy(max_retries=2, delay_seconds=0),
        )
        with pytest.raises(RetryError):
            retry.execute_with_retry(pipeline)
