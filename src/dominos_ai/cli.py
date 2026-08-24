"""Command-line interface for the internal assistant."""

from __future__ import annotations

import logging
import sqlite3

from dominos_ai.config import load_settings
from dominos_ai.controller import ConversationController
from dominos_ai.database import connect
from dominos_ai.gemini_client import GeminiClient
from dominos_ai.intent_classifier import IntentClassifier
from dominos_ai.memory import ConversationMemory
from dominos_ai.repository import QueryRepository
from dominos_ai.response_generator import ResponseGenerator
from dominos_ai.sql_generator import SqlGenerator


def build_controller() -> ConversationController:
    """Build the assistant controller with concrete dependencies."""

    settings = load_settings()
    connection = connect(settings.database_path)
    gemini_client = (
        GeminiClient(api_key=settings.gemini_api_key, model=settings.gemini_model)
        if settings.gemini_api_key
        else None
    )

    return ConversationController(
        classifier=IntentClassifier(),
        sql_generator=SqlGenerator(),
        repository=QueryRepository(connection),
        response_generator=ResponseGenerator(gemini_client=gemini_client),
        memory=ConversationMemory(),
    )


def main() -> None:
    """Run the interactive CLI."""

    logging.basicConfig(level=logging.INFO, format="%(levelname)s %(name)s: %(message)s")

    try:
        controller = build_controller()
    except sqlite3.OperationalError:
        print("The database is not ready yet.")
        print("Run this first: python -m dominos_ai.scripts.init_db")
        return

    print("Domino's Internal AI Assistant")
    print("Type a question, or type 'exit' to stop.")
    print()

    while True:
        user_message = input("You: ").strip()
        if user_message.lower() in {"exit", "quit"}:
            print("Assistant: Goodbye.")
            break
        if not user_message:
            continue

        try:
            response = controller.handle_message(user_message)
        except Exception as exc:  # pragma: no cover - final CLI safety net
            logging.exception("Failed to handle message")
            response = f"Sorry, I could not process that request safely. Error: {exc}"

        print(f"Assistant: {response}")
        print()


if __name__ == "__main__":
    main()

