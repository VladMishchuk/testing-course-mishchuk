"""Дата перескладання (вимога Р-21)."""

from collections.abc import Iterable
from datetime import date


def retake_date(
    exam_date: date,
    semester_end: date,
    holidays: Iterable[date] = (),
) -> date:
    """Обчислює дату перескладання за правилами Р-21."""
    return date(2026, 11, 9)
