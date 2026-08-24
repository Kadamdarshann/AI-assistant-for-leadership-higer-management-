"""Shared domain models for the assistant."""

from __future__ import annotations

from dataclasses import dataclass, field
from datetime import date, datetime
from enum import Enum
from typing import Any


class Intent(str, Enum):
    """Supported business intents."""

    CUSTOMER_BY_MOBILE = "customer_by_mobile"
    CUSTOMER_LOOKUP = "customer_lookup"
    CUSTOMER_ORDER_ITEMS = "customer_order_items"
    MAX_SALES_LAST_QUARTER = "max_sales_last_quarter"
    LOWEST_SALES_LAST_CUSTOMER = "lowest_sales_last_customer"
    LAST_CUSTOMER_FOR_PRODUCT = "last_customer_for_product"
    STAR_PRODUCTS = "star_products"
    PRODUCT_FEEDBACK = "product_feedback"
    UNSUPPORTED = "unsupported"


@dataclass(frozen=True)
class IntentResult:
    """Result of classifying a user message."""

    intent: Intent
    confidence: float
    entities: dict[str, str] = field(default_factory=dict)


@dataclass(frozen=True)
class QuarterRange:
    """Start and end dates for a completed calendar quarter."""

    label: str
    start_date: date
    end_date: date


@dataclass(frozen=True)
class SqlRequest:
    """A SQL statement plus metadata needed by the repository layer."""

    sql: str
    parameters: tuple[Any, ...]
    description: str


@dataclass(frozen=True)
class QueryResult:
    """Executed query output."""

    rows: list[dict[str, Any]]
    sql: str
    parameters: tuple[Any, ...]
    executed_at: datetime


@dataclass
class ConversationTurn:
    """One user and assistant exchange."""

    user_message: str
    assistant_message: str
    intent: Intent
    created_at: datetime
    entities: dict[str, str] = field(default_factory=dict)
    query_rows: list[dict[str, Any]] = field(default_factory=list)


