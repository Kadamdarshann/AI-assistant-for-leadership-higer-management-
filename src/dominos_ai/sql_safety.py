"""SQL safety checks for generated statements."""

from __future__ import annotations


FORBIDDEN_SQL_TERMS = (
    "insert",
    "update",
    "delete",
    "drop",
    "alter",
    "truncate",
    "create",
    "replace",
    "pragma",
    "attach",
    "detach",
)


class UnsafeSqlError(ValueError):
    """Raised when a SQL statement fails safety checks."""


def validate_read_only_select(sql: str) -> None:
    """Validate that a SQL statement is a single read-only SELECT query."""

    normalized = " ".join(sql.lower().strip().split())

    if not (normalized.startswith("select") or normalized.startswith("with")):
        raise UnsafeSqlError("Only SELECT statements and read-only CTE queries are allowed.")

    statement_without_final_semicolon = normalized[:-1] if normalized.endswith(";") else normalized
    if ";" in statement_without_final_semicolon:
        raise UnsafeSqlError("Multiple SQL statements are not allowed.")

    for term in FORBIDDEN_SQL_TERMS:
        if f" {term} " in f" {normalized} ":
            raise UnsafeSqlError(f"Forbidden SQL term detected: {term}")
