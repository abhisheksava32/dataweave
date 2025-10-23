"""Connector registration and factory."""

from dataweave.core.registry import connector_registry
from dataweave.connectors.csv_connector import CsvConnector
from dataweave.connectors.json_connector import JsonConnector
from dataweave.connectors.sqlite_connector import SqliteConnector
from dataweave.connectors.api_connector import ApiConnector


def register_default_connectors():
    connector_registry.register("csv", CsvConnector)
    connector_registry.register("json", JsonConnector)
    connector_registry.register("sqlite", SqliteConnector)
    connector_registry.register("api", ApiConnector)


def get_connector(connector_type, **kwargs):
    return connector_registry.create(connector_type, **kwargs)


register_default_connectors()
