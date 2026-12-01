"""Тести для student_portal.transcript, згенеровані ШІ за кодом модуля."""

from datetime import date

import pytest

from student_portal.grades import Grade
from student_portal.people import Funding, Student
from student_portal.transcript import transcript


def test_transcript_no_grades_budget():
    student = Student(1, "Олена", "Коваль", [])
    expected = (
        "АКАДЕМІЧНА ДОВІДКА\n"
        "Студент: Коваль Олена (id 1)\n"
        "Форма навчання: державне замовлення\n"
        "Оцінок немає\n"
    )
    assert transcript(student) == expected


def test_transcript_contract_with_group():
    student = Student(
        2,
        "Андрій",
        "Мельник",
        [Grade("Python", 95, date(2026, 10, 1))],
        funding=Funding.CONTRACT,
    )
    result = transcript(student, "КН-11")
    assert "Студент: Мельник Андрій (id 2), група КН-11\n" in result
    assert "Форма навчання: контракт\n" in result


@pytest.mark.parametrize(
    ("score", "ects", "national"),
    [
        pytest.param(
            0,
            "F",
            "незадовільно",
            marks=pytest.mark.skip(reason="відхилено: закріплює дефект #74"),
        ),
        pytest.param(
            34,
            "F",
            "незадовільно",
            marks=pytest.mark.skip(reason="відхилено: закріплює дефект #74"),
        ),
        pytest.param(
            35,
            "FX",
            "незадовільно",
            marks=pytest.mark.skip(reason="відхилено: закріплює дефект #74"),
        ),
        pytest.param(
            59,
            "FX",
            "незадовільно",
            marks=pytest.mark.skip(reason="відхилено: закріплює дефект #74"),
        ),
        (60, "E", "задовільно"),
        (66, "E", "задовільно"),
        (67, "D", "задовільно"),
        (73, "D", "задовільно"),
        pytest.param(
            74,
            "D",
            "добре",
            marks=pytest.mark.skip(reason="відхилено: закріплює дефект #75"),
        ),
        (75, "C", "добре"),
        (81, "C", "добре"),
        (82, "B", "добре"),
        (89, "B", "добре"),
        (90, "A", "відмінно"),
        (100, "A", "відмінно"),
    ],
)
def test_transcript_grade_scales(score, ects, national):
    student = Student(3, "Ірина", "Шевчук", [Grade("Python", score, date(2026, 10, 1))])
    row = transcript(student).splitlines()[5]
    assert row == f"{'Python':<22}{5:>8}{score:>6}{ects:>6}  {national}"


def test_transcript_retakes_latest_and_same_date():
    grades = [
        Grade("Python", 50, date(2026, 10, 1)),
        Grade("Python", 82, date(2026, 10, 10)),
        Grade("Бази даних", 60, date(2026, 10, 5)),
        Grade("Бази даних", 90, date(2026, 10, 5)),
    ]
    student = Student(4, "Максим", "Бондар", grades)
    lines = transcript(student).splitlines()
    assert "Бази даних                   4    90     A  відмінно" in lines
    assert "Python                       5    82     B  добре" in lines


def test_transcript_credits_and_default_course():
    grades = [
        Grade("Алгоритми", 80, date(2026, 10, 1)),
        Grade("Веброзробка", 80, date(2026, 10, 1)),
        Grade("Фізика", 80, date(2026, 10, 1)),
    ]
    student = Student(5, "Тарас", "Гнатюк", grades)
    result = transcript(student)
    assert "Усього кредитів: 12\n" in result
    assert "Середній бал (зважений за кредитами): 80,0\n" in result


def test_transcript_rounding_and_debts():
    grades = [
        Grade("Якість ПЗ", 40, date(2026, 10, 1)),
        Grade("Алгоритми", 50, date(2026, 10, 1)),
        Grade("Python", 95, date(2026, 10, 1)),
    ]
    student = Student(6, "Софія", "Ткачук", grades)
    result = transcript(student)
    assert "Борги: Алгоритми, Якість ПЗ\n" in result
    assert "Середній бал (зважений за кредитами): 65,0\n" in result
