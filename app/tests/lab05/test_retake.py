"""Модульні тести вимоги Р-21 (retake_date), розроблені через TDD."""

from datetime import date

import pytest

from student_portal.retake import NoRetakeDateError, retake_date  # noqa: F401


def test_weekday_exam_returns_date_in_seven_days():
    assert retake_date(date(2026, 11, 2), date(2026, 12, 20)) == date(2026, 11, 9)


def test_another_weekday_exam_triangulates_offset():
    assert retake_date(date(2026, 11, 4), date(2026, 12, 20)) == date(2026, 11, 11)


@pytest.mark.parametrize(
    "exam_date",
    [
        pytest.param(date(2026, 11, 7), id="saturday"),
        pytest.param(date(2026, 11, 8), id="sunday"),
    ],
)
def test_weekend_retake_shifts_to_monday(exam_date):
    assert retake_date(exam_date, date(2026, 12, 20)) == date(2026, 11, 16)


@pytest.mark.parametrize(
    ("exam_date", "holidays", "expected"),
    [
        pytest.param(
            date(2026, 11, 2),
            [date(2026, 11, 9)],
            date(2026, 11, 10),
            id="single-holiday",
        ),
        pytest.param(
            date(2026, 11, 6),
            [date(2026, 11, 13), date(2026, 11, 16)],
            date(2026, 11, 17),
            id="holiday-weekend-holiday",
        ),
    ],
)
def test_holidays_and_consecutive_holidays_skipped(exam_date, holidays, expected):
    assert retake_date(exam_date, date(2026, 12, 20), holidays=holidays) == expected


# def test_raises_when_retake_exceeds_semester_end():
#     with pytest.raises(NoRetakeDateError):
#         retake_date(date(2026, 11, 9), date(2026, 11, 15))


def test_retake_on_semester_end_is_allowed():
    assert retake_date(date(2026, 11, 9), date(2026, 11, 16)) == date(2026, 11, 16)


# def test_no_retake_error_message_includes_semester_end_and_weekend_push():
#     with pytest.raises(NoRetakeDateError) as exc_info:
#         retake_date(date(2026, 11, 7), date(2026, 11, 15))
#
#     assert "15.11.2026" in str(exc_info.value)
