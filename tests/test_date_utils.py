from datetime import date
import unittest

from dominos_ai.date_utils import most_recent_completed_calendar_quarter


class DateUtilsTest(unittest.TestCase):
    def test_most_recent_completed_calendar_quarter_from_q2(self) -> None:
        quarter = most_recent_completed_calendar_quarter(date(2026, 6, 27))

        self.assertEqual("Q1 2026", quarter.label)
        self.assertEqual(date(2026, 1, 1), quarter.start_date)
        self.assertEqual(date(2026, 3, 31), quarter.end_date)

    def test_most_recent_completed_calendar_quarter_from_q1(self) -> None:
        quarter = most_recent_completed_calendar_quarter(date(2026, 1, 10))

        self.assertEqual("Q4 2025", quarter.label)
        self.assertEqual(date(2025, 10, 1), quarter.start_date)
        self.assertEqual(date(2025, 12, 31), quarter.end_date)


if __name__ == "__main__":
    unittest.main()

