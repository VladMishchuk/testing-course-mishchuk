"""Дата перескладання (вимога Р-21)."""

from collections.abc import Iterable
from datetime import date, timedelta

MIN_RETAKE_DAYS = 7
WEEKEND_START = 5  # субота


def retake_date(
    exam_date: date,
    semester_end: date,
    holidays: Iterable[date] = (),
) -> date:
    """Обчислює дату перескладання за правилами Р-21."""
    holiday_set = set(holidays)
    candidate = exam_date + timedelta(days=MIN_RETAKE_DAYS)
    while candidate.weekday() >= WEEKEND_START or candidate in holiday_set:
        candidate += timedelta(days=1)
    return candidate
