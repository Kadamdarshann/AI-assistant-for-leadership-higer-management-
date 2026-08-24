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


if __name__ == "__main__":
    unittest.main()
