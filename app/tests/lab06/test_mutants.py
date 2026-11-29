"""Тести, що вбивають живих мутантів базової лінії (ЛР 6, завдання 2)."""

from datetime import date

import pytest

from student_portal.corrections import correct_grade
from student_portal.exceptions import CorrectionPeriodError
from student_portal.grades import Grade


def test_late_correction_error_includes_formatted_deadline():
    grade = Grade("Python", 70, date(2026, 10, 1))

    with pytest.raises(CorrectionPeriodError) as exc_info:
        correct_grade(grade, 75, today=date(2026, 10, 20))

    assert "15.10.2026" in str(exc_info.value)
    assert "виправити оцінку можна до 15.10.2026 включно" in str(exc_info.value)
