"""REST API connector."""

import logging
import time

import pandas as pd
import requests

from dataweave.connectors.base import BaseConnector
from dataweave.core.exceptions import ConnectorError

logger = logging.getLogger(__name__)


class ApiConnector(BaseConnector):
    """Reads data from REST API endpoints."""

    def __init__(self, base_url, endpoint="", headers=None, params=None,
                 auth=None, timeout=30, max_retries=3, pagination=None):
        super().__init__(name=base_url, connector_type="api")
        self.base_url = base_url.rstrip("/")
        self.endpoint = endpoint.lstrip("/")
        self.headers = headers or {}
        self.params = params or {}
        self.auth = auth
        self.timeout = timeout
        self.max_retries = max_retries
        self.pagination = pagination
        self._session = requests.Session()
        if headers:
            self._session.headers.update(headers)
        if auth:
            self._session.auth = auth

    @property
    def url(self):
        if self.endpoint:
            return f"{self.base_url}/{self.endpoint}"
        return self.base_url

    def read(self, **kwargs):
        try:
            if self.pagination:
                return self._read_paginated(**kwargs)
            return self._read_single(**kwargs)
        except ConnectorError:
            raise
        except Exception as exc:
            raise ConnectorError(
                f"API request failed: {exc}", connector_type="api"
            ) from exc

    def _read_single(self, **kwargs):
        params = {**self.params, **kwargs}
        response = self._request_with_retry("GET", self.url, params=params)
        data = response.json()
        if isinstance(data, list):
            df = pd.DataFrame(data)
        elif isinstance(data, dict):
            records_key = self.pagination.get("records_key") if self.pagination else None
            if records_key and records_key in data:
                df = pd.DataFrame(data[records_key])
            else:
                df = pd.json_normalize(data)
        else:
            raise ConnectorError("Unexpected API response format", connector_type="api")
        self._metadata["row_count"] = len(df)
        logger.info("Read %d records from API %s", len(df), self.url)
        return df

    def _read_paginated(self, **kwargs):
        all_records = []
        page_param = self.pagination.get("page_param", "page")
        size_param = self.pagination.get("size_param", "per_page")
        records_key = self.pagination.get("records_key", "results")
        page_size = self.pagination.get("page_size", 100)
        max_pages = self.pagination.get("max_pages", 100)

        page = 1
        while page <= max_pages:
            params = {**self.params, page_param: page, size_param: page_size, **kwargs}
            response = self._request_with_retry("GET", self.url, params=params)
            data = response.json()

            if isinstance(data, list):
                records = data
            elif isinstance(data, dict) and records_key in data:
                records = data[records_key]
            else:
                break

            if not records:
                break

            all_records.extend(records)
            logger.debug("Fetched page %d: %d records", page, len(records))

            if len(records) < page_size:
                break
            page += 1

        df = pd.DataFrame(all_records)
        self._metadata["row_count"] = len(df)
        self._metadata["pages_fetched"] = page
        logger.info("Read %d total records from API (%d pages)", len(df), page)
        return df

    def _request_with_retry(self, method, url, **kwargs):
        last_exc = None
        for attempt in range(self.max_retries):
            try:
                response = self._session.request(
                    method, url, timeout=self.timeout, **kwargs
                )
                response.raise_for_status()
                return response
            except requests.RequestException as exc:
                last_exc = exc
                if attempt < self.max_retries - 1:
                    delay = 2 ** attempt
                    logger.warning("Request failed (attempt %d), retrying in %ds: %s",
                                   attempt + 1, delay, exc)
                    time.sleep(delay)
        raise ConnectorError(
            f"API request failed after {self.max_retries} attempts: {last_exc}",
            connector_type="api",
        )

    def write(self, data, **kwargs):
        raise ConnectorError(
            "ApiConnector does not support write operations",
            connector_type="api",
        )

    def close(self):
        self._session.close()
