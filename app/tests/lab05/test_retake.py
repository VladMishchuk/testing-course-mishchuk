"""Модульні тести вимоги Р-21 (retake_date), розроблені через TDD."""

from datetime import date

from student_portal.retake import retake_date


def test_weekday_exam_returns_date_in_seven_days():
    assert retake_date(date(2026, 11, 2), date(2026, 12, 20)) == date(2026, 11, 9)


def test_another_weekday_exam_triangulates_offset():
    assert retake_date(date(2026, 11, 4), date(2026, 12, 20)) == date(2026, 11, 11)
