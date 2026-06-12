from contextlib import contextmanager
from typing import Generator

import pyodbc

from app.application.errors import ServiceUnavailableError
from app.config.settings import Settings


class SqlServerConnectionFactory:
    def __init__(self, settings: Settings) -> None:
        self._settings = settings

    def _build_connection_string(self) -> str:
        return (
            f"DRIVER={{{self._settings.sqlserver_driver}}};"
            f"SERVER={self._settings.sqlserver_host},{self._settings.sqlserver_port};"
            f"DATABASE={self._settings.sqlserver_database};"
            f"UID={self._settings.sqlserver_user};"
            f"PWD={self._settings.sqlserver_password};"
            f"Encrypt={self._settings.sqlserver_encrypt};"
            f"TrustServerCertificate={self._settings.sqlserver_trust_server_certificate};"
        )

    @contextmanager
    def get_connection(self) -> Generator[pyodbc.Connection, None, None]:
        configured_driver = self._settings.sqlserver_driver
        try:
            connection = pyodbc.connect(self._build_connection_string())
        except pyodbc.Error as exc:
            raise ServiceUnavailableError(
                "Database connection error.")
        try:
            yield connection
        finally:
            connection.close()
