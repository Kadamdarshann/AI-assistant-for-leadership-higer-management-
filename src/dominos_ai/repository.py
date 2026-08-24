"""Repository layer for executing read-only business queries."""

from __future__ import annotations

import sqlite3
from datetime import UTC, datetime

from dominos_ai.models import QueryResult, SqlRequest
from dominos_ai.sql_safety import validate_read_only_select


class QueryRepository:
    """Execute validated read-only SQL requests."""

    def __init__(self, connection: sqlite3.Connection) -> None:
        self._connection = connection

    def execute(self, request: SqlRequest) -> QueryResult:
        """Execute a SQL request after safety validation."""

        validate_read_only_select(request.sql)
        cursor = self._connection.execute(request.sql, request.parameters)
        rows = [dict(row) for row in cursor.fetchall()]
        return QueryResult(
            rows=rows,
            sql=request.sql,
            parameters=request.parameters,
            executed_at=datetime.now(UTC),
        )
