"""Tests for API connector."""

import pytest
from unittest.mock import patch, MagicMock

import pandas as pd

from dataweave.connectors.api_connector import ApiConnector
from dataweave.core.exceptions import ConnectorError


class TestApiConnector:

    def test_url_construction(self):
        connector = ApiConnector("https://api.example.com", endpoint="users")
        assert connector.url == "https://api.example.com/users"

    def test_url_without_endpoint(self):
        connector = ApiConnector("https://api.example.com/data")
        assert connector.url == "https://api.example.com/data"

    @patch("dataweave.connectors.api_connector.requests.Session")
    def test_read_list_response(self, mock_session_cls):
        mock_response = MagicMock()
        mock_response.json.return_value = [
            {"id": 1, "name": "Alice"},
            {"id": 2, "name": "Bob"},
        ]
        mock_response.status_code = 200
        mock_response.raise_for_status = MagicMock()

        mock_session = MagicMock()
        mock_session.request.return_value = mock_response
        mock_session_cls.return_value = mock_session

        connector = ApiConnector("https://api.example.com", endpoint="users")
        connector._session = mock_session
        df = connector.read()

        assert len(df) == 2
        assert "name" in df.columns

    def test_write_raises_error(self):
        connector = ApiConnector("https://api.example.com")
        with pytest.raises(ConnectorError):
            connector.write(pd.DataFrame())

    def test_headers_set(self):
        headers = {"Authorization": "Bearer token123"}
        connector = ApiConnector("https://api.example.com", headers=headers)
        assert connector.headers == headers
