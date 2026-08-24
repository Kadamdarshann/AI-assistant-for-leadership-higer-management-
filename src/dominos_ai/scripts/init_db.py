"""Initialize the local SQLite database with schema and seed data."""

from __future__ import annotations

from dominos_ai.config import DATA_DIR, load_settings
from dominos_ai.database import connect, execute_sql_file


def main() -> None:
    """Create and seed the SQLite database."""

    settings = load_settings()
    settings.database_path.parent.mkdir(parents=True, exist_ok=True)

    with connect(settings.database_path) as connection:
        execute_sql_file(connection, DATA_DIR / "schema.sql")
        execute_sql_file(connection, DATA_DIR / "seed.sql")

    print(f"Database initialized at: {settings.database_path}")


if __name__ == "__main__":
    main()

