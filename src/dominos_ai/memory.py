"""Conversation memory and session state."""

from __future__ import annotations

from collections import deque
from datetime import UTC, datetime
from uuid import uuid4

from dominos_ai.models import ConversationTurn, Intent


class ConversationMemory:
    """Store recent conversation turns for one chat session."""

    def __init__(self, max_turns: int = 10) -> None:
        self.session_id = str(uuid4())
        self._turns: deque[ConversationTurn] = deque(maxlen=max_turns)

    def add_turn(
        self,
        user_message: str,
        assistant_message: str,
        intent: Intent,
        entities: dict[str, str] | None = None,
        query_rows: list[dict[str, Any]] | None = None,
    ) -> None:
        """Append one conversation turn to memory."""

        self._turns.append(
            ConversationTurn(
                user_message=user_message,
                assistant_message=assistant_message,
                intent=intent,
                created_at=datetime.now(UTC),
                entities=entities or {},
                query_rows=query_rows or [],
            )
        )

    def recent_turns(self) -> list[ConversationTurn]:
        """Return recent turns in chronological order."""

        return list(self._turns)

    def clear(self) -> None:
        """Clear conversation memory."""

        self._turns.clear()
