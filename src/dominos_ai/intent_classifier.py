"""Rule-based intent classification for supported assignment questions and memory context carry-over."""

from __future__ import annotations

import re
from typing import Any

from dominos_ai.models import Intent, IntentResult, ConversationTurn


MOBILE_PATTERN = re.compile(r"\b(?:\+?91[-\s]?)?([6-9]\d{9})\b")
CUSTOMER_ID_PATTERN = re.compile(r"\b(?:customer\s+)?id\s*[:#-]?\s*(\d+)\b", re.IGNORECASE)
INVOICE_PATTERN = re.compile(r"\b(?:inv(?:oice)?)(?:[-\s]+number)?\s*[:#-]?\s*(inv-\d{4}-\d{4})\b", re.IGNORECASE)


PRODUCT_ID_PATTERN = re.compile(r"\b((?:piz|drk|gbr|dst|cmb)-\d{3})\b", re.IGNORECASE)

KNOWN_PRODUCTS = [
    ("margherita", "Margherita Pizza"),
    ("farmhouse", "Farmhouse Pizza"),
    ("chicken dominator", "Chicken Dominator"),
    ("veggie paradise", "Veggie Paradise Pizza"),
    ("garlic bread", "Garlic Breadsticks"),
    ("stuffed garlic bread", "Stuffed Garlic Bread"),
    ("choco lava", "Choco Lava Cake"),
    ("butterscotch", "Butterscotch Mousse Cake"),
    ("pepsi", "Pepsi 500ml"),
    ("iced tea", "Iced Tea"),
    ("meal for two", "Meal for Two Combo"),
]


class IntentClassifier:
    """Classify a user message into one of the supported intents."""

    def classify(self, message: str, history: list[ConversationTurn] | None = None) -> IntentResult:
        """Classify a natural-language message, utilizing conversational history if present."""

        normalized = message.lower().strip()

        # 1. Try to extract entities directly
        mobile_match = MOBILE_PATTERN.search(normalized)
        customer_id_match = CUSTOMER_ID_PATTERN.search(normalized)
        invoice_match = INVOICE_PATTERN.search(normalized)
        product_id_match = PRODUCT_ID_PATTERN.search(normalized)

        entities: dict[str, str] = {}
        if mobile_match:
            entities["mobile_number"] = mobile_match.group(1)
        if customer_id_match:
            entities["customer_id"] = customer_id_match.group(1)
        if invoice_match:
            entities["invoice_number"] = invoice_match.group(1).upper()
        if product_id_match:
            entities["product_id"] = product_id_match.group(1).upper()

        for term, full_name in KNOWN_PRODUCTS:
            if term in normalized:
                entities["product_name"] = full_name
                break

        # 2. Check for Star Products Intent
        star_terms = ("star product", "star products", "most bought", "most popular", "top selling", "top product", "best selling", "best seller", "highest selling product overall")
        if any(term in normalized for term in star_terms):
            return IntentResult(intent=Intent.STAR_PRODUCTS, confidence=0.95)

        # 3. Check for Product Feedback Intent
        feedback_terms = ("feedback", "review", "reviews", "rating", "ratings", "customer thought", "customer say", "customer opinion", "csat")
        if any(term in normalized for term in feedback_terms):
            # Check if product is in current message
            if "product_id" in entities or "product_name" in entities:
                return IntentResult(intent=Intent.PRODUCT_FEEDBACK, confidence=0.92, entities=entities)
            # Or carried from memory
            if history and history[-1].query_rows:
                last_row = history[-1].query_rows[0]
                carried_prod = {}
                if "product_id" in last_row:
                    carried_prod["product_id"] = str(last_row["product_id"])
                if "product_name" in last_row:
                    carried_prod["product_name"] = str(last_row["product_name"])
                if carried_prod:
                    return IntentResult(intent=Intent.PRODUCT_FEEDBACK, confidence=0.88, entities=carried_prod)
            # General feedback
            return IntentResult(intent=Intent.PRODUCT_FEEDBACK, confidence=0.85, entities=entities)

        # 4. Check for Customer Order Items Intent ("what did he order?", "what items did customer 5 buy?")
        order_items_terms = ("what did he order", "what did she order", "what did they order", "what he ordered", "what she ordered", "what they ordered", "what did customer", "what items", "what products", "items ordered", "items in order", "what did he buy", "what did she buy", "what did they buy", "what was ordered", "show his order", "show their order", "order details")
        asking_for_order_items = any(term in normalized for term in order_items_terms)

        if asking_for_order_items:
            # Check if customer identifier exists in current turn
            if "customer_id" in entities or "mobile_number" in entities or "invoice_number" in entities:
                return IntentResult(intent=Intent.CUSTOMER_ORDER_ITEMS, confidence=0.95, entities=entities)
            # Check if customer identifier exists in memory
            if history:
                last_turn = history[-1]
                carried_cust = {}
                if last_turn.entities:
                    for k in ("customer_id", "mobile_number", "invoice_number"):
                        if k in last_turn.entities:
                            carried_cust[k] = last_turn.entities[k]
                if not carried_cust and last_turn.query_rows:
                    r = last_turn.query_rows[0]
                    for k in ("customer_id", "mobile_number", "invoice_number"):
                        if k in r:
                            carried_cust[k] = str(r[k])
                if carried_cust:
                    return IntentResult(intent=Intent.CUSTOMER_ORDER_ITEMS, confidence=0.9, entities=carried_cust)

        # 5. Check for direct Customer Lookup Intent
        customer_terms = ("customer", "mobile", "phone", "invoice", "id", "details", "contact", "name", "email")
        has_customer_term = any(term in normalized for term in customer_terms)

        if (entities.get("mobile_number") or entities.get("customer_id") or entities.get("invoice_number")) and has_customer_term:
            if "mobile_number" in entities and "customer_id" not in entities and "invoice_number" not in entities:
                intent = Intent.CUSTOMER_BY_MOBILE
            else:
                intent = Intent.CUSTOMER_LOOKUP
            return IntentResult(
                intent=intent,
                confidence=0.95,
                entities=entities,
            )

        # 6. Check for Max Sales Last Quarter Intent
        if "last quarter" in normalized and any(term in normalized for term in ("maximum", "max", "highest")):
            if any(term in normalized for term in ("sale", "revenue", "sold")):
                return IntentResult(intent=Intent.MAX_SALES_LAST_QUARTER, confidence=0.92)

        # 7. Check for Lowest Sales Last Customer Intent
        lowest_terms = ("lowest", "least", "minimum")
        customer_terms_lowest = ("last customer", "who bought", "customer who bought")
        if any(term in normalized for term in lowest_terms) and any(term in normalized for term in customer_terms_lowest):
            if "sale" in normalized or "revenue" in normalized:
                return IntentResult(intent=Intent.LOWEST_SALES_LAST_CUSTOMER, confidence=0.9)

        # 8. Check for follow-up questions using memory context
        if history:
            last_turn = history[-1]

            # Scenario A: Follow-up customer lookup via pronouns (e.g. "what was their invoice?", "who was that customer?", "their email")
            asking_for_cust_attr = any(term in normalized for term in ("mobile", "phone", "email", "invoice", "order", "date", "who", "name", "id", "details"))
            has_pronoun = any(p in normalized for p in ("their", "his", "her", "that", "them", "who is", "who was"))

            if asking_for_cust_attr or has_pronoun:
                carried_entities: dict[str, str] = {}

                if last_turn.entities:
                    for key in ("mobile_number", "customer_id", "invoice_number"):
                        if key in last_turn.entities:
                            carried_entities[key] = last_turn.entities[key]

                if not carried_entities and last_turn.query_rows:
                    row = last_turn.query_rows[0]
                    if "mobile_number" in row:
                        carried_entities["mobile_number"] = str(row["mobile_number"])
                    if "customer_id" in row:
                        carried_entities["customer_id"] = str(row["customer_id"])
                    if "invoice_number" in row:
                        carried_entities["invoice_number"] = str(row["invoice_number"])

                if carried_entities:
                    intent = Intent.CUSTOMER_BY_MOBILE if "mobile_number" in carried_entities and "customer_id" not in carried_entities and "invoice_number" not in carried_entities else Intent.CUSTOMER_LOOKUP
                    return IntentResult(
                        intent=intent,
                        confidence=0.85,
                        entities=carried_entities,
                    )

            # Scenario B: "who was the last customer who bought it?" (after max/lowest product queries)
            asking_for_purchaser = any(term in normalized for term in ("last customer", "who bought", "bought it", "customer who"))
            if asking_for_purchaser and "product" not in normalized:
                if last_turn.query_rows:
                    row = last_turn.query_rows[0]
                    carried_product: dict[str, str] = {}
                    if "product_id" in row:
                        carried_product["product_id"] = str(row["product_id"])
                    if "product_name" in row:
                        carried_product["product_name"] = str(row["product_name"])

                    if carried_product:
                        return IntentResult(
                            intent=Intent.LAST_CUSTOMER_FOR_PRODUCT,
                            confidence=0.85,
                            entities=carried_product,
                        )

        return IntentResult(intent=Intent.UNSUPPORTED, confidence=0.0)

