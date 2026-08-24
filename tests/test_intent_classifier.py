import unittest

from dominos_ai.intent_classifier import IntentClassifier
from dominos_ai.models import Intent


class IntentClassifierTest(unittest.TestCase):
    def setUp(self) -> None:
        self.classifier = IntentClassifier()

    def test_customer_lookup_by_mobile(self) -> None:
        result = self.classifier.classify("Give me customer details for mobile number 9876543210")

        self.assertEqual(Intent.CUSTOMER_BY_MOBILE, result.intent)
        self.assertEqual("9876543210", result.entities["mobile_number"])

    def test_max_sales_last_quarter(self) -> None:
        result = self.classifier.classify("Which product had the maximum sales during the last quarter?")

        self.assertEqual(Intent.MAX_SALES_LAST_QUARTER, result.intent)

    def test_lowest_sales_last_customer(self) -> None:
        result = self.classifier.classify(
            "Which product has the lowest sales, and who was the last customer who bought it?"
        )

        self.assertEqual(Intent.LOWEST_SALES_LAST_CUSTOMER, result.intent)

    def test_customer_lookup_by_id_and_invoice(self) -> None:
        result = self.classifier.classify("Give me customer details for ID 2 and invoice number INV-2026-0002")

        self.assertEqual(Intent.CUSTOMER_LOOKUP, result.intent)
        self.assertEqual("2", result.entities["customer_id"])
        self.assertEqual("INV-2026-0002", result.entities["invoice_number"])

    def test_follow_up_context_carry_over(self) -> None:
        from dominos_ai.models import ConversationTurn
        from datetime import datetime

        # Last turn: customer lookup
        history = [
            ConversationTurn(
                user_message="customer details for mobile number 9876543210",
                assistant_message="Customer found: Aarav...",
                intent=Intent.CUSTOMER_BY_MOBILE,
                created_at=datetime.now(),
                entities={"mobile_number": "9876543210"}
            )
        ]

        # Follow-up: "what is their invoice number?"
        result = self.classifier.classify("what is their invoice number?", history=history)

        self.assertEqual(Intent.CUSTOMER_BY_MOBILE, result.intent)
        self.assertEqual("9876543210", result.entities["mobile_number"])


    def test_star_products_intent(self) -> None:
        result = self.classifier.classify("What are our star products?")
        self.assertEqual(Intent.STAR_PRODUCTS, result.intent)

    def test_product_feedback_intent(self) -> None:
        result = self.classifier.classify("What is the customer feedback on Farmhouse Pizza?")
        self.assertEqual(Intent.PRODUCT_FEEDBACK, result.intent)
        self.assertEqual("Farmhouse Pizza", result.entities.get("product_name"))

    def test_order_items_follow_up_intent(self) -> None:
        from dominos_ai.models import ConversationTurn
        from datetime import datetime

        history = [
            ConversationTurn(
                user_message="customer details for customer ID 5",
                assistant_message="Customer found: Vikram Rao...",
                intent=Intent.CUSTOMER_LOOKUP,
                created_at=datetime.now(),
                entities={"customer_id": "5"}
            )
        ]

        result = self.classifier.classify("What did he order?", history=history)
        self.assertEqual(Intent.CUSTOMER_ORDER_ITEMS, result.intent)
        self.assertEqual("5", result.entities.get("customer_id"))


if __name__ == "__main__":
    unittest.main()

