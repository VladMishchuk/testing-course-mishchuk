"""Тести академічної довідки за специфікацією Р-28."""

from datetime import date

import pytest

from student_portal.grades import Grade
from student_portal.people import Funding, Student
from student_portal.transcript import transcript

OCT_1 = date(2026, 10, 1)
OCT_5 = date(2026, 10, 5)
OCT_10 = date(2026, 10, 10)


def test_header_with_group_and_budget():
    student = Student(1, "Олена", "Коваль", [Grade("Python", 95, OCT_1)])

    result = transcript(student, "КН-11")

    assert result.endswith("\n")
    lines = result.splitlines()
    assert lines[0] == "АКАДЕМІЧНА ДОВІДКА"
    assert lines[1] == "Студент: Коваль Олена (id 1), група КН-11"
    assert lines[2] == "Форма навчання: державне замовлення"


def test_header_without_group_and_contract():
    student = Student(
        2,
        "Андрій",
        "Мельник",
        [Grade("Python", 80, OCT_1)],
        funding=Funding.CONTRACT,
    )

    lines = transcript(student).splitlines()
    assert lines[1] == "Студент: Мельник Андрій (id 2)"
    assert lines[2] == "Форма навчання: контракт"


def test_no_grades():
    student = Student(5, "Софія", "Ткачук")

    assert transcript(student).splitlines() == [
        "АКАДЕМІЧНА ДОВІДКА",
        "Студент: Ткачук Софія (id 5)",
        "Форма навчання: державне замовлення",
        "Оцінок немає",
    ]


def test_table_example_from_spec():
    grades = [
        Grade("Python", 95, OCT_1),
        Grade("Бази даних", 90, OCT_5),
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


@pytest.mark.parametrize(
    ("score", "expected_ects", "expected_national"),
    [
        pytest.param(
            0,
            "Fx",
            "незадовільно",
            marks=pytest.mark.xfail(strict=True, reason="відомий дефект #74"),
        ),
        pytest.param(
            34,
            "Fx",
            "незадовільно",
            marks=pytest.mark.xfail(strict=True, reason="відомий дефект #74"),
        ),
        pytest.param(
            35,
            "Fx",
            "незадовільно",
            marks=pytest.mark.xfail(strict=True, reason="відомий дефект #74"),
        ),
        pytest.param(
            59,
            "Fx",
            "незадовільно",
            marks=pytest.mark.xfail(strict=True, reason="відомий дефект #74"),
        ),
        (60, "E", "задовільно"),
        (66, "E", "задовільно"),
        (67, "D", "задовільно"),
        pytest.param(
            74,
            "D",
            "задовільно",
            marks=pytest.mark.xfail(strict=True, reason="відомий дефект #75"),
        ),
        (75, "C", "добре"),
        (81, "C", "добре"),
        (82, "B", "добре"),
        (89, "B", "добре"),
        (90, "A", "відмінно"),
        (100, "A", "відмінно"),
    ],
)
def test_scales_boundaries(score, expected_ects, expected_national):
    student = Student(1, "Олена", "Коваль", [Grade("Python", score, OCT_1)])

    row = transcript(student).splitlines()[5]
    assert (
        row == f"{'Python':<22}{5:>8}{score:>6}{expected_ects:>6}  {expected_national}"
    )


def test_final_grade_latest_date_and_later_added():
    grades = [
        Grade("Python", 85, OCT_10),
        Grade("Python", 50, OCT_1),
        Grade("Бази даних", 60, OCT_5),
        Grade("Бази даних", 88, OCT_5),
    ]
    student = Student(1, "Олена", "Коваль", grades)

    lines = transcript(student).splitlines()
    assert lines[5] == "Python                       5    85     B  добре"
    assert lines[6] == "Бази даних                   4    88     B  добре"


@pytest.mark.parametrize(
    ("course", "expected_credits"),
    [
        ("Python", 5),
        ("Алгоритми", 5),
        ("Бази даних", 4),
        ("Веброзробка", 4),
        ("Фізика", 3),
    ],
)
def test_course_credits(course, expected_credits):
    student = Student(1, "Олена", "Коваль", [Grade(course, 90, OCT_1)])

    lines = transcript(student).splitlines()
    assert f"Усього кредитів: {expected_credits}" in lines


def test_weighted_average_half_up_rounding():
    grades = [
        Grade("Python", 91, OCT_1),
        Grade("Алгоритми", 90, OCT_1),
        Grade("Бази даних", 90, OCT_1),
        Grade("Фізика", 90, OCT_1),
        Grade("Хімія", 90, OCT_1),
    ]
    student = Student(1, "Олена", "Коваль", grades)

    lines = transcript(student).splitlines()
    assert "Усього кредитів: 20" in lines
    assert "Середній бал (зважений за кредитами): 90,3" in lines


def test_courses_sorted_and_debts_in_table_order():
    grades = [
        Grade("Якість ПЗ", 55, OCT_1),
        Grade("Python", 80, OCT_1),
        Grade("Алгоритми", 40, OCT_1),
    ]
    student = Student(1, "Олена", "Коваль", grades)

    lines = transcript(student).splitlines()
    assert lines[5].startswith("Python")
    assert lines[6].startswith("Алгоритми")
    assert lines[7].startswith("Якість ПЗ")
    assert lines[-1] == "Борги: Алгоритми, Якість ПЗ"
