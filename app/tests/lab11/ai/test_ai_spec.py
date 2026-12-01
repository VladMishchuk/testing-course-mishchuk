"""Тести для student_portal.transcript, згенеровані ШІ за специфікацією Р-28."""

from datetime import date

import pytest

from student_portal.grades import Grade
from student_portal.people import Funding, Student
from student_portal.transcript import transcript


def test_spec_example():
    grades = [
        Grade("Python", 95, date(2026, 10, 1)),
        Grade("Бази даних", 90, date(2026, 10, 8)),
    ]
    student = Student(1, "Олена", "Коваль", grades)
    assert transcript(student, "КН-11") == (
        "АКАДЕМІЧНА ДОВІДКА\n"
        "Студент: Коваль Олена (id 1), група КН-11\n"
        "Форма навчання: державне замовлення\n"
        "--------------------------------------------------\n"
        "Дисципліна             Кредити  Бали  ECTS  Оцінка\n"
        "Python                       5    95     A  відмінно\n"
        "Бази даних                   4    90     A  відмінно\n"
        "--------------------------------------------------\n"
        "Усього кредитів: 9\n"
        "Середній бал (зважений за кредитами): 92,8\n"
        "Боргів немає\n"
    )


def test_header_without_group_and_contract():
    student = Student(
        2,
        "Андрій",
        "Мельник",
        [],
        funding=Funding.CONTRACT,
    )
    assert transcript(student).splitlines() == [
        "АКАДЕМІЧНА ДОВІДКА",
        "Студент: Мельник Андрій (id 2)",
        "Форма навчання: контракт",
        "Оцінок немає",
    ]


@pytest.mark.skip(
    reason="відхилено: вигаданий API (group_name=None не передбачено Р-28)"
)
def test_header_none_group_treated_as_no_group():
    student = Student(2, "Андрій", "Мельник", [])
    lines = transcript(student, None).splitlines()
    assert lines[1] == "Студент: Мельник Андрій (id 2)"


@pytest.mark.parametrize(
    ("score", "ects", "national"),
    [
        (0, "Fx", "незадовільно"),
        (59, "Fx", "незадовільно"),
        (60, "E", "задовільно"),
        (66, "E", "задовільно"),
        (67, "D", "задовільно"),
        (74, "D", "задовільно"),
        (75, "C", "добре"),
        (81, "C", "добре"),
        (82, "B", "добре"),
        (89, "B", "добре"),
        (90, "A", "відмінно"),
        (100, "A", "відмінно"),
    ],
)
def test_ects_and_national_scales(score, ects, national):
    student = Student(3, "Ірина", "Шевчук", [Grade("Python", score, date(2026, 10, 1))])
    row = transcript(student).splitlines()[5]
    assert row == f"{'Python':<22}{5:>8}{score:>6}{ects:>6}  {national}"


@pytest.mark.skip(
    reason="відхилено: неправильне очікування сортування ('Python' < 'Алгоритми')"
)
def test_retake_latest_date_and_later_added():
    grades = [
        Grade("Python", 90, date(2026, 10, 10)),
        Grade("Python", 55, date(2026, 10, 1)),
        Grade("Алгоритми", 60, date(2026, 10, 5)),
        Grade("Алгоритми", 85, date(2026, 10, 5)),
    ]
    student = Student(4, "Максим", "Бондар", grades)
    lines = transcript(student).splitlines()
    assert lines[5] == "Алгоритми                    5    85     B  добре"
    assert lines[6] == "Python                       5    90     A  відмінно"


def test_credits_and_weighted_average_half_up():
    grades = [
        Grade("Python", 91, date(2026, 10, 1)),
        Grade("Алгоритми", 90, date(2026, 10, 1)),
        Grade("Бази даних", 90, date(2026, 10, 1)),
        Grade("Фізика", 90, date(2026, 10, 1)),
        Grade("Хімія", 90, date(2026, 10, 1)),
    ]
    student = Student(5, "Тарас", "Гнатюк", grades)
    result = transcript(student)
    assert "Усього кредитів: 20\n" in result
    assert "Середній бал (зважений за кредитами): 90,3\n" in result


def test_debts_in_sorted_table_order():
    grades = [
        Grade("Якість ПЗ", 45, date(2026, 10, 1)),
        Grade("Веброзробка", 50, date(2026, 10, 1)),
        Grade("Python", 85, date(2026, 10, 1)),
    ]
    student = Student(6, "Софія", "Ткачук", grades)
    assert transcript(student).splitlines()[-1] == "Борги: Веброзробка, Якість ПЗ"
