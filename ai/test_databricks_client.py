
from unittest.mock import patch, MagicMock

import pytest

from ai.databricks_client import execute_sql


def test_missing_credentials():
    with patch("ai.databricks_client.os.getenv", return_value=None):
        with pytest.raises(ValueError, match="Missing Databricks connection details"):
            execute_sql("SELECT 1")


def test_successful_execution():
    mock_connection = MagicMock()
    mock_cursor = MagicMock()

    mock_connection.cursor.return_value = mock_cursor
    mock_cursor.description = [
        ("name",),
        ("total_orders",)
    ]
    mock_cursor.fetchall.return_value = [
        ("Alice", 10),
        ("Bob", 8)
    ]

    with patch("ai.databricks_client.os.getenv") as mock_env:
        mock_env.side_effect = [
            "hostname",
            "http_path",
            "token"
        ]

        with patch(
            "ai.databricks_client.sql.connect",
            return_value=mock_connection
        ):
            columns, rows = execute_sql("SELECT * FROM customers")

    assert columns == ["name", "total_orders"]
    assert rows == [("Alice", 10), ("Bob", 8)]

    mock_cursor.close.assert_called_once()
    mock_connection.close.assert_called_once()


def test_execution_failure():
    mock_connection = MagicMock()
    mock_cursor = MagicMock()

    mock_connection.cursor.return_value = mock_cursor
    mock_cursor.execute.side_effect = Exception("SQL syntax error")

    with patch("ai.databricks_client.os.getenv") as mock_env:
        mock_env.side_effect = [
            "hostname",
            "http_path",
            "token"
        ]

        with patch(
            "ai.databricks_client.sql.connect",
            return_value=mock_connection
        ):
            with pytest.raises(
                RuntimeError,
                match="Databricks SQL execution failed"
            ):
                execute_sql("INVALID SQL")

    mock_cursor.close.assert_called_once()
    mock_connection.close.assert_called_once()
