"""Conversation controller that coordinates the assistant pipeline."""

from __future__ import annotations

import logging
from datetime import date

from dominos_ai.intent_classifier import IntentClassifier
from dominos_ai.memory import ConversationMemory
from dominos_ai.models import Intent
from dominos_ai.repository import QueryRepository
from dominos_ai.response_generator import ResponseGenerator
from dominos_ai.sql_generator import SqlGenerator


logger = logging.getLogger(__name__)


class ConversationController:
    """Coordinate classification, SQL generation, execution, response, and memory."""

    def __init__(
        self,
        classifier: IntentClassifier,
        sql_generator: SqlGenerator,
        repository: QueryRepository,
        response_generator: ResponseGenerator,
        memory: ConversationMemory,
        today: date | None = None,
    ) -> None:
        self._classifier = classifier
        self._sql_generator = sql_generator
        self._repository = repository
        self._response_generator = response_generator
        self._memory = memory
        self._today = today

    def handle_message(self, message: str) -> str:
        """Process one user message and return the assistant response."""

        history = self._memory.recent_turns()
        intent_result = self._classifier.classify(message, history=history)
        logger.info("Classified message as %s", intent_result.intent.value)

        if intent_result.intent == Intent.UNSUPPORTED:
            response = self._response_generator.unsupported_response()
            self._memory.add_turn(
                user_message=message,
                assistant_message=response,
                intent=intent_result.intent,
                entities=intent_result.entities,
            )
            return response

        sql_request = self._sql_generator.build(intent_result, today=self._today)
        query_result = self._repository.execute(sql_request)
        response = self._response_generator.generate(
            user_message=message,
            intent_result=intent_result,
            query_result=query_result,
            today=self._today,
        )
        self._memory.add_turn(
            user_message=message,
            assistant_message=response,
            intent=intent_result.intent,
            entities=intent_result.entities,
            query_rows=query_result.rows if query_result else None,
        )
        return response

