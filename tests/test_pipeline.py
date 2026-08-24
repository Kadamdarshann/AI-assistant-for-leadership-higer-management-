from datetime import date
import tempfile
import unittest
from pathlib import Path

from dominos_ai.config import DATA_DIR
from dominos_ai.controller import ConversationController
from dominos_ai.database import connect, execute_sql_file
from dominos_ai.intent_classifier import IntentClassifier
from dominos_ai.memory import ConversationMemory
from dominos_ai.repository import QueryRepository
from dominos_ai.response_generator import ResponseGenerator
from dominos_ai.sql_generator import SqlGenerator


class PipelineTest(unittest.TestCase):
    def setUp(self) -> None:
        self.temp_dir = tempfile.TemporaryDirectory()
        db_path = Path(self.temp_dir.name) / "test.sqlite3"
        self.connection = connect(db_path)
        execute_sql_file(self.connection, DATA_DIR / "schema.sql")
        execute_sql_file(self.connection, DATA_DIR / "seed.sql")
        self.controller = ConversationController(
            classifier=IntentClassifier(),
            sql_generator=SqlGenerator(),
            repository=QueryRepository(self.connection),
            response_generator=ResponseGenerator(),
            memory=ConversationMemory(),
            today=date(2026, 6, 27),
        )

    def tearDown(self) -> None:
        self.connection.close()
        self.temp_dir.cleanup()

    def test_customer_lookup(self) -> None:
        response = self.controller.handle_message("Give me customer details for mobile number 9876543210.")

        self.assertIn("Aarav Mehta", response)
        self.assertIn("9876543210", response)

    def test_max_sales_last_quarter(self) -> None:
        response = self.controller.handle_message("Which product had the maximum sales during the last quarter?")

        self.assertIn("Q1 2026", response)
        self.assertIn("Chicken Dominator", response)

    def test_lowest_sales_last_customer(self) -> None:
        response = self.controller.handle_message(
            "Which product has the lowest sales, and who was the last customer who bought it?"
        )

        self.assertIn("Butterscotch Mousse Cake", response)
        self.assertIn("Meera Nair", response)


    def test_customer_lookup_by_id_and_invoice(self) -> None:
        response = self.controller.handle_message("Give me customer details for ID 2 and invoice INV-2026-0002")

        self.assertIn("Priya Sharma", response)
        self.assertIn("INV-2026-0002", response)

    def test_pipeline_follow_up_context(self) -> None:
        # First turn: lookup customer
        response1 = self.controller.handle_message("customer details for mobile number 9876543210")
        self.assertIn("Aarav Mehta", response1)

        # Follow-up turn: carry-over mobile number
        response2 = self.controller.handle_message("what is their email?")
        self.assertIn("aarav.mehta@example.com", response2)

    def test_pipeline_follow_up_purchaser_context(self) -> None:
        # First turn: query max sales
        response1 = self.controller.handle_message("Which product had the maximum sales during the last quarter?")
        self.assertIn("Chicken Dominator", response1)

        # Follow-up turn: who was the last customer who bought it?
        response2 = self.controller.handle_message("who was the last customer who bought it?")
        self.assertIn("Karan Malhotra", response2)
        self.assertIn("2026-05-28", response2)


    def test_pipeline_order_items_follow_up(self) -> None:
        # First turn: lookup customer ID 5
        response1 = self.controller.handle_message("Look up customer details for customer ID 5.")
        self.assertIn("Vikram Rao", response1)

        # Follow-up turn: what did he order?
        response2 = self.controller.handle_message("What did he order?")
        self.assertIn("Vikram Rao ordered", response2)
        self.assertIn("Farmhouse Pizza", response2)
        self.assertIn("Choco Lava Cake", response2)

    def test_pipeline_star_products(self) -> None:
        response = self.controller.handle_message("What are our star products?")
        self.assertIn("Top Star Products", response)
        self.assertIn("Meal for Two Combo", response)

    def test_pipeline_product_feedback(self) -> None:
        response = self.controller.handle_message("What is the customer feedback on Farmhouse Pizza?")
        self.assertIn("Farmhouse Pizza", response)
        self.assertIn("Rating 5.0/5.0", response)
        self.assertIn("Fresh toppings", response)


if __name__ == "__main__":
    unittest.main()

