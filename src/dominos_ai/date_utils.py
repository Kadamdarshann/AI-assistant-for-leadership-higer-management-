"""Date utilities for business reporting periods."""

from __future__ import annotations

from datetime import date

from dominos_ai.models import QuarterRange


def most_recent_completed_calendar_quarter(today: date | None = None) -> QuarterRange:
    """Return the most recently completed calendar quarter.

    Calendar quarters are Q1 Jan-Mar, Q2 Apr-Jun, Q3 Jul-Sep, and Q4 Oct-Dec.
    """

    current = today or date.today()
    current_quarter = ((current.month - 1) // 3) + 1

    if current_quarter == 1:
        year = current.year - 1
        quarter = 4
    else:
        year = current.year
        quarter = current_quarter - 1

    start_month = ((quarter - 1) * 3) + 1
    end_month = start_month + 2
    start_date = date(year, start_month, 1)

    if end_month == 12:
        end_date = date(year, 12, 31)
    else:
        next_month = date(year, end_month + 1, 1)
        end_date = date.fromordinal(next_month.toordinal() - 1)

    return QuarterRange(
        label=f"Q{quarter} {year}",
        start_date=start_date,
        end_date=end_date,
    )

