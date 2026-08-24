"""Application configuration."""

from __future__ import annotations

import os
from dataclasses import dataclass
from pathlib import Path


PROJECT_ROOT = Path(__file__).resolve().parents[2]
DATA_DIR = PROJECT_ROOT / "data"
DEFAULT_DATABASE_PATH = DATA_DIR / "dominos_assistant.sqlite3"


@dataclass(frozen=True)
class Settings:
    """Runtime settings loaded from environment variables."""

    database_path: Path = DEFAULT_DATABASE_PATH
    gemini_api_key: str | None = None
    gemini_model: str = "gemini-1.5-flash"


def load_settings() -> Settings:
    """Load application settings from environment variables."""

    database_path = Path(os.getenv("DOMINOS_DB_PATH", str(DEFAULT_DATABASE_PATH)))
    gemini_api_key = os.getenv("GEMINI_API_KEY")
    gemini_model = os.getenv("GEMINI_MODEL", "gemini-1.5-flash")
    return Settings(
        database_path=database_path,
        gemini_api_key=gemini_api_key,
        gemini_model=gemini_model,
    )

