"""Generate user-facing responses from query results."""

from __future__ import annotations

from datetime import date
from typing import Any

from dominos_ai.date_utils import most_recent_completed_calendar_quarter
from dominos_ai.gemini_client import GeminiClient
from dominos_ai.models import Intent, IntentResult, QueryResult


class ResponseGenerator:
    """Turn structured query results into natural-language answers."""

    def __init__(self, gemini_client: GeminiClient | None = None) -> None:
        self._gemini_client = gemini_client

    def generate(
        self,
        user_message: str,
        intent_result: IntentResult,
        query_result: QueryResult | None,
        today: date | None = None,
    ) -> str:
        """Generate the final assistant response."""

        base_response = self._deterministic_response(intent_result, query_result, today)
        if not self._gemini_client or query_result is None:
            return base_response

        polished = self._polish_with_gemini(user_message, base_response, query_result.rows)
        return polished or base_response

    def unsupported_response(self) -> str:
        """Response for unsupported questions."""

        return (
            "I can help with customer lookup, order items purchased, star products, "
            "quarterly sales analytics, lowest revenue products, and customer feedback/ratings. "
            "Please try asking one of those questions."
        )

    def _deterministic_response(
        self,
        intent_result: IntentResult,
        query_result: QueryResult | None,
        today: date | None,
    ) -> str:
        if query_result is None:
            return self.unsupported_response()

        if intent_result.intent in (Intent.CUSTOMER_BY_MOBILE, Intent.CUSTOMER_LOOKUP):
            return self._customer_response(query_result.rows)

        if intent_result.intent == Intent.CUSTOMER_ORDER_ITEMS:
            return self._customer_order_items_response(query_result.rows)

        if intent_result.intent == Intent.STAR_PRODUCTS:
            return self._star_products_response(query_result.rows)

        if intent_result.intent == Intent.PRODUCT_FEEDBACK:
            return self._product_feedback_response(query_result.rows)

        if intent_result.intent == Intent.LAST_CUSTOMER_FOR_PRODUCT:
            return self._last_customer_for_product_response(query_result.rows)

        if intent_result.intent == Intent.MAX_SALES_LAST_QUARTER:
            quarter = most_recent_completed_calendar_quarter(today)
            return self._max_sales_response(query_result.rows, quarter.label)

        if intent_result.intent == Intent.LOWEST_SALES_LAST_CUSTOMER:
            return self._lowest_sales_response(query_result.rows)

        return self.unsupported_response()

    def _customer_response(self, rows: list[dict[str, Any]]) -> str:
        if not rows:
            return "I could not find a customer matching the specified lookup details."

        row = rows[0]
        return (
            f"Customer found: {row['customer_name']} (ID {row['customer_id']}). "
            f"Mobile: {row['mobile_number']}. Email: {row['email']}. "
            f"Latest sample order: {row['order_id']} with invoice {row['invoice_number']} "
            f"on {row['order_date']}."
        )

    def _customer_order_items_response(self, rows: list[dict[str, Any]]) -> str:
        if not rows:
            return "I could not find any order items for that customer."

        customer_name = rows[0].get("customer_name", "Customer")
        order_date = rows[0].get("order_date", "recent date")
        order_id = rows[0].get("order_id", "N/A")

        items_summary = []
        total_spent = 0.0
        for r in rows:
            qty = r["quantity"]
            p_name = r["product_name"]
            total_price = float(r["total_price"])
            total_spent += total_price
            items_summary.append(f"{qty}x {p_name} ({self._format_currency(total_price)})")

        items_str = ", ".join(items_summary)
        return (
            f"{customer_name} ordered {items_str} on {order_date} "
            f"(Order {order_id}). Total: {self._format_currency(total_spent)}."
        )

    def _star_products_response(self, rows: list[dict[str, Any]]) -> str:
        if not rows:
            return "No product sales records were found."

        star_lines = []
        for rank, r in enumerate(rows, start=1):
            p_name = r["product_name"]
            category = r["product_category"]
            revenue = self._format_currency(r["total_revenue"])
            units = self._format_units(r["total_units"])
            buyers = r.get("unique_buyers", 1)
            star_lines.append(f"{rank}. {p_name} ({category}): {revenue} across {units} ({buyers} unique buyers)")

        return "Top Star Products (Highest Sales & Volume):\n" + "\n".join(star_lines)

    def _product_feedback_response(self, rows: list[dict[str, Any]]) -> str:
        if not rows:
            return "I could not find any customer feedback or reviews for the specified item."

        feedback_summaries = []
        for r in rows:
            p_name = r["product_name"]
            avg_rating = r["avg_rating"]
            count = r["review_count"]
            comments = r.get("comments") or "No written reviews."
            clean_comments = " | ".join(f'"{c.strip()}"' for c in comments.split("||"))
            feedback_summaries.append(
                f"- {p_name}: Rating {avg_rating}/5.0 ({count} reviews)\n  Recent Feedback: {clean_comments}"
            )

        return "Customer Feedback & Ratings Summary:\n" + "\n".join(feedback_summaries)

    def _max_sales_response(self, rows: list[dict[str, Any]], quarter_label: str) -> str:
        if not rows:
            return f"I found no sales records for {quarter_label}."

        row = rows[0]
        return (
            f"During {quarter_label}, the highest-revenue product was {row['product_name']} "
            f"from {row['product_category']}. It generated revenue of "
            f"{self._format_currency(row['total_revenue'])} across "
            f"{self._format_units(row['total_units'])}."
        )

    def _lowest_sales_response(self, rows: list[dict[str, Any]]) -> str:
        if not rows:
            return "There are no purchases on record, so I cannot identify a last customer."

        row = rows[0]
        return (
            f"The lowest-revenue purchased product is {row['product_name']} "
            f"from {row['product_category']}, with total revenue of "
            f"{self._format_currency(row['total_revenue'])} across "
            f"{self._format_units(row['total_units'])}. "
            f"The last customer who bought it was {row['customer_name']} "
            f"on {row['last_purchase_date']}. Customer mobile: {row['mobile_number']}; "
            f"email: {row['email']}."
        )

    def _last_customer_for_product_response(self, rows: list[dict[str, Any]]) -> str:
        if not rows:
            return "I could not find any sales records for that product."

        row = rows[0]
        return (
            f"The last customer who bought {row['product_name']} was {row['customer_name']} "
            f"on {row['last_purchase_date']}. Customer ID: {row['customer_id']}. "
            f"Mobile: {row['mobile_number']}. Email: {row['email']}."
        )

    def _polish_with_gemini(
        self,
        user_message: str,
        base_response: str,
        rows: list[dict[str, Any]],
    ) -> str | None:
        prompt = (
            "Rewrite the answer below for an internal management user. "
            "Do not add facts, numbers, names, or dates that are not present. "
            "Keep the answer concise and businesslike.\n\n"
            f"User question: {user_message}\n"
            f"Verified database rows: {rows}\n"
            f"Draft answer: {base_response}"
        )
        return self._gemini_client.generate_text(prompt) if self._gemini_client else None

    def _format_currency(self, value: Any) -> str:
        return f"INR {float(value):,.2f}"

    def _format_units(self, value: Any) -> str:
        units = int(value)
        noun = "unit" if units == 1 else "units"
        return f"{units} {noun}"

