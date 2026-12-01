"""Характеризаційний тест: поточна поведінка transcript() перед рефакторингом."""

from datetime import date
from pathlib import Path

import pytest

from student_portal.grades import Grade
from student_portal.people import Funding, Student
from student_portal.storage import load_group
from student_portal.transcript import transcript

DATA = Path(__file__).resolve().parents[2] / "data"
OCT_1 = date(2026, 10, 1)
OCT_5 = date(2026, 10, 5)
OCT_10 = date(2026, 10, 10)

CASES = {
    "без оцінок": [],
    "один предмет": [Grade("Python", 95, OCT_1)],
    "межі F та FX": [
        Grade("Алгебра", 0, OCT_1),
        Grade("Біологія", 34, OCT_1),
        Grade("Веброзробка", 35, OCT_1),
        Grade("Геометрія", 59, OCT_1),
    ],
    "межі E D C B A": [
        Grade("Алгоритми", 60, OCT_1),
        Grade("Бази даних", 66, OCT_1),
        Grade("Веброзробка", 67, OCT_1),
        Grade("Дискретна математика", 73, OCT_1),
        Grade("Економіка", 74, OCT_1),
        Grade("Історія", 75, OCT_1),
        Grade("Логіка", 81, OCT_1),
        Grade("Математика", 82, OCT_1),
        Grade("ООП", 89, OCT_1),
        Grade("Python", 90, OCT_1),
        Grade("Фізика", 100, OCT_1),
    ],
    "перескладання різні дати за зростанням": [
        Grade("Python", 50, OCT_1),
        Grade("Python", 85, OCT_10),
    ],
    "перескладання різні дати за спаданням": [
        Grade("Python", 85, OCT_10),
        Grade("Python", 50, OCT_1),
    ],
    "перескладання однакова дата": [
        Grade("Python", 50, OCT_5),
        Grade("Python", 85, OCT_5),
    ],
    "дисципліна без кредитів у довіднику": [
        Grade("Філософія", 88, OCT_1),
    ],
    "середній бал 90.25": [
        Grade("Python", 91, OCT_1),
        Grade("Алгоритми", 90, OCT_1),
        Grade("Бази даних", 90, OCT_1),
        Grade("Фізика", 90, OCT_1),
        Grade("Хімія", 90, OCT_1),
    ],
    "середній бал 90.15": [
        Grade("Python", 90, OCT_1),
        Grade("Алгоритми", 90, OCT_1),
        Grade("Бази даних", 90, OCT_1),
        Grade("Фізика", 91, OCT_1),
        Grade("Хімія", 90, OCT_1),
    ],
    "кілька боргів": [
        Grade("Якість ПЗ", 40, OCT_1),
        Grade("Алгоритми", 55, OCT_1),
        Grade("Python", 80, OCT_1),
    ],
}


@pytest.mark.parametrize("case", list(CASES))
def test_case(snapshot, case):
    student = Student(7, "Тарас", "Гнатюк", CASES[case])

    assert transcript(student, "КН-11") == snapshot


def test_contract_and_no_group(snapshot):
    student = Student(
        8,
        "Марія",
        "Лисенко",
        [Grade("Python", 78, OCT_1)],
        funding=Funding.CONTRACT,
    )

    assert transcript(student) == snapshot


@pytest.mark.parametrize("file", ["group.json", "stream.json"])
def test_data_file(snapshot, file):
    group = load_group(DATA / file)

    assert "\n".join(transcript(s, group.name) for s in group) == snapshot
