"""Generate safe SQL for supported business intents."""

from __future__ import annotations

from datetime import date

from dominos_ai.date_utils import most_recent_completed_calendar_quarter
from dominos_ai.models import Intent, IntentResult, SqlRequest


class SqlGenerator:
    """Map supported intents to parameterized SQL statements."""

    def build(self, intent_result: IntentResult, today: date | None = None) -> SqlRequest:
        """Build a SQL request for a classified intent."""

        if intent_result.intent in (Intent.CUSTOMER_BY_MOBILE, Intent.CUSTOMER_LOOKUP):
            entities = intent_result.entities
            where_clauses = []
            parameters = []

            if "mobile_number" in entities:
                where_clauses.append("mobile_number = ?")
                parameters.append(entities["mobile_number"])
            if "customer_id" in entities:
                where_clauses.append("customer_id = ?")
                parameters.append(int(entities["customer_id"]))
            if "invoice_number" in entities:
                where_clauses.append("invoice_number = ?")
                parameters.append(entities["invoice_number"])

            if not where_clauses:
                raise ValueError("No customer lookup identifiers found in entities.")

            sql = (
                "SELECT customer_id, customer_name, mobile_number, email, "
                "invoice_number, order_id, order_date "
                "FROM customer "
                f"WHERE {' AND '.join(where_clauses)}"
            )

            desc = "Customer details by " + " and ".join(entities.keys()).replace("_", " ")
            return SqlRequest(
                sql=sql,
                parameters=tuple(parameters),
                description=desc,
            )

        if intent_result.intent == Intent.LAST_CUSTOMER_FOR_PRODUCT:
            entities = intent_result.entities
            where_clauses = []
            parameters = []

            if "product_id" in entities:
                where_clauses.append("s.product_id = ?")
                parameters.append(entities["product_id"])
            if "product_name" in entities:
                where_clauses.append("s.product_name = ?")
                parameters.append(entities["product_name"])

            if not where_clauses:
                raise ValueError("No product identifiers found for last customer query.")

            sql = (
                "SELECT c.customer_id, c.customer_name, c.mobile_number, c.email, "
                "c.invoice_number, c.order_id, c.order_date, "
                "s.product_id, s.product_name, s.sale_date AS last_purchase_date "
                "FROM sales s "
                "JOIN customer c ON c.customer_id = s.customer_id "
                f"WHERE {' OR '.join(where_clauses)} "
                "ORDER BY s.sale_date DESC, s.sale_id DESC "
                "LIMIT 1"
            )

            product_label = entities.get("product_name") or entities.get("product_id")
            return SqlRequest(
                sql=sql,
                parameters=tuple(parameters),
                description=f"Last customer who bought product '{product_label}'",
            )

        if intent_result.intent == Intent.MAX_SALES_LAST_QUARTER:
            quarter = most_recent_completed_calendar_quarter(today)
            return SqlRequest(
                sql=(
                    "SELECT product_id, product_name, product_category, "
                    "SUM(quantity) AS total_units, "
                    "SUM(total_price) AS total_revenue "
                    "FROM sales "
                    "WHERE sale_date BETWEEN ? AND ? "
                    "GROUP BY product_id, product_name, product_category "
                    "ORDER BY total_revenue DESC, total_units DESC, product_name ASC "
                    "LIMIT 1"
                ),
                parameters=(quarter.start_date.isoformat(), quarter.end_date.isoformat()),
                description=f"Maximum sales revenue during {quarter.label}",
            )

        if intent_result.intent == Intent.LOWEST_SALES_LAST_CUSTOMER:
            return SqlRequest(
                sql=(
                    "WITH product_revenue AS ("
                    "    SELECT product_id, product_name, product_category, "
                    "           SUM(total_price) AS total_revenue, "
                    "           SUM(quantity) AS total_units "
                    "    FROM sales "
                    "    GROUP BY product_id, product_name, product_category "
                    "    HAVING SUM(quantity) > 0"
                    "), lowest_product AS ("
                    "    SELECT product_id, product_name, product_category, total_revenue, total_units "
                    "    FROM product_revenue "
                    "    ORDER BY total_revenue ASC, total_units ASC, product_name ASC "
                    "    LIMIT 1"
                    ") "
                    "SELECT lp.product_id, lp.product_name, lp.product_category, "
                    "       lp.total_revenue, lp.total_units, "
                    "       c.customer_id, c.customer_name, c.mobile_number, c.email, "
                    "       c.invoice_number, c.order_id, c.order_date, "
                    "       s.sale_date AS last_purchase_date "
                    "FROM lowest_product lp "
                    "JOIN sales s ON s.product_id = lp.product_id "
                    "JOIN customer c ON c.customer_id = s.customer_id "
                    "ORDER BY s.sale_date DESC, s.sale_id DESC "
                    "LIMIT 1"
                ),
                parameters=(),
                description="Lowest revenue product and the last customer who bought it",
            )

        if intent_result.intent == Intent.CUSTOMER_ORDER_ITEMS:
            entities = intent_result.entities
            where_clauses = []
            parameters = []

            if "customer_id" in entities:
                where_clauses.append("c.customer_id = ?")
                parameters.append(int(entities["customer_id"]))
            if "mobile_number" in entities:
                where_clauses.append("c.mobile_number = ?")
                parameters.append(entities["mobile_number"])
            if "invoice_number" in entities:
                where_clauses.append("c.invoice_number = ?")
                parameters.append(entities["invoice_number"])

            if not where_clauses:
                raise ValueError("No customer identifiers found to fetch order items.")

            sql = (
                "SELECT c.customer_id, c.customer_name, c.mobile_number, c.order_id, c.order_date, "
                "s.product_id, s.product_name, s.product_category, s.quantity, s.unit_price, s.total_price, s.sale_date "
                "FROM sales s "
                "JOIN customer c ON c.customer_id = s.customer_id "
                f"WHERE {' AND '.join(where_clauses)} "
                "ORDER BY s.sale_date DESC, s.sale_id ASC"
            )

            return SqlRequest(
                sql=sql,
                parameters=tuple(parameters),
                description="Line-item products ordered by customer",
            )

        if intent_result.intent == Intent.STAR_PRODUCTS:
            return SqlRequest(
                sql=(
                    "SELECT product_id, product_name, product_category, "
                    "       SUM(quantity) AS total_units, "
                    "       SUM(total_price) AS total_revenue, "
                    "       COUNT(DISTINCT customer_id) AS unique_buyers "
                    "FROM sales "
                    "GROUP BY product_id, product_name, product_category "
                    "ORDER BY total_revenue DESC, total_units DESC "
                    "LIMIT 5"
                ),
                parameters=(),
                description="Top star products ranked by revenue and volume",
            )

        if intent_result.intent == Intent.PRODUCT_FEEDBACK:
            entities = intent_result.entities
            where_clauses = []
            parameters = []

            if "product_id" in entities:
                where_clauses.append("f.product_id = ?")
                parameters.append(entities["product_id"])
            if "product_name" in entities:
                where_clauses.append("s.product_name LIKE ?")
                parameters.append(f"%{entities['product_name']}%")

            where_str = f"WHERE {' OR '.join(where_clauses)}" if where_clauses else ""

            sql = (
                "SELECT f.product_id, COALESCE(s.product_name, f.product_id) AS product_name, "
                "       ROUND(AVG(f.rating), 1) AS avg_rating, "
                "       COUNT(f.feedback_id) AS review_count, "
                "       GROUP_CONCAT(f.comment, ' || ') AS comments "
                "FROM feedback f "
                "LEFT JOIN (SELECT DISTINCT product_id, product_name FROM sales) s ON s.product_id = f.product_id "
                f"{where_str} "
                "GROUP BY f.product_id, product_name "
                "ORDER BY avg_rating DESC"
            )

            product_label = entities.get("product_name") or entities.get("product_id") or "All Products"
            return SqlRequest(
                sql=sql,
                parameters=tuple(parameters),
                description=f"Customer feedback and ratings for '{product_label}'",
            )

        raise ValueError(f"Unsupported intent cannot be converted to SQL: {intent_result.intent}")


