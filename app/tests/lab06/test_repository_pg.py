"""Інтеграційні тести StudentRepository (вимога Р-22) на PostgreSQL 18."""

from datetime import date

import pytest

from student_portal.exceptions import DuplicateStudentError, StudentNotFoundError
from student_portal.grades import Grade
from student_portal.people import Funding, Student
from student_portal.status import Status

pytestmark = pytest.mark.integration


def test_create_schema_is_idempotent(repository):
    student = Student(1, "Олена", "Коваль")
    repository.add(student)

    repository.create_schema()

    assert repository.get(1) == student


def test_add_and_get_preserves_fields_and_sorts_grades_by_date(repository):
    late = Grade("Бази даних", 88, date(2026, 10, 15))
    early = Grade("Python", 95, date(2026, 10, 1))
    student = Student(
        1,
        "Олена",
        "Коваль",
        [late, early],
        "o.koval@example.edu",
        funding=Funding.CONTRACT,
        status=Status.ON_LEAVE,
    )

    repository.add(student)
    loaded = repository.get(1)

    assert loaded.id == 1
    assert loaded.first_name == "Олена"
    assert loaded.last_name == "Коваль"
    assert loaded.email == "o.koval@example.edu"
    assert loaded.funding is Funding.CONTRACT
    assert loaded.status is Status.ON_LEAVE
    assert loaded.grades == [early, late]


@pytest.mark.xfail(strict=True, reason="відомий дефект #25")
def test_add_duplicate_id_raises_and_keeps_repository_usable(repository):
    original = Student(1, "Олена", "Коваль")
    duplicate = Student(1, "Андрій", "Мельник")
    repository.add(original)

    with pytest.raises(DuplicateStudentError):
        repository.add(duplicate)

    assert repository.get(1) == original


def test_get_unknown_student_raises_not_found(repository):
    with pytest.raises(StudentNotFoundError):
        repository.get(999)


def test_add_grade_appends_to_existing_student(repository):
    repository.add(Student(1, "Андрій", "Мельник"))

    repository.add_grade(1, Grade("Python", 84, date(2026, 10, 2)))

    assert repository.get(1).grades == [Grade("Python", 84, date(2026, 10, 2))]


def test_add_grade_unknown_student_raises_and_keeps_usable(repository):
    repository.add(Student(1, "Андрій", "Мельник"))

    with pytest.raises(StudentNotFoundError):
        repository.add_grade(999, Grade("Python", 75, date(2026, 10, 2)))

    assert repository.get(1).last_name == "Мельник"


@pytest.mark.xfail(strict=True, reason="відомий дефект #26")
@pytest.mark.parametrize("query", ["коваль", "КОВАЛЬ", "КоВа"])
def test_find_ignores_case_of_cyrillic(repository, query):
    repository.add(Student(1, "Олена", "Коваль"))
    repository.add(Student(2, "Андрій", "Мельник"))

    assert [s.last_name for s in repository.find(query)] == ["Коваль"]


def test_find_trims_leading_and_trailing_spaces(repository):
    repository.add(Student(1, "Олена", "Коваль"))
    repository.add(Student(2, "Андрій", "Мельник"))

    assert [s.last_name for s in repository.find("  Кова  ")] == ["Коваль"]


@pytest.mark.xfail(strict=True, reason="відомий дефект #27")
@pytest.mark.parametrize("query", ["%", "_"])
def test_find_treats_like_wildcards_literally(repository, query):
    repository.add(Student(1, "Олена", "Коваль"))
    repository.add(Student(2, "Андрій", "Мельник"))

    assert repository.find(query) == []


@pytest.mark.parametrize("query", ["", "   "])
def test_find_empty_query_returns_all_students(repository, query):
    repository.add(Student(1, "Олена", "Коваль"))
    repository.add(Student(2, "Андрій", "Мельник"))

    assert len(repository.find(query)) == 2


def test_find_orders_identical_last_names_by_first_name(repository):
    repository.add(Student(1, "Юрій", "Коваль"))
    repository.add(Student(2, "Андрій", "Коваль"))
    repository.add(Student(3, "Олена", "Коваль"))

    assert [s.first_name for s in repository.find("Коваль")] == [
        "Андрій",
        "Олена",
        "Юрій",
    ]


@pytest.mark.xfail(strict=True, reason="відомий дефект #28")
def test_find_orders_by_ukrainian_alphabet(repository):
    last_names = [
        "Їжакевич",
        "Іваненко",
        "Євтушенко",
        "Ґудзь",
        "Гончар",
        "Еней",
    ]
    for idx, last_name in enumerate(last_names, start=1):
        repository.add(Student(idx, "Тест", last_name))

    assert [s.last_name for s in repository.find("")] == [
        "Гончар",
        "Ґудзь",
        "Еней",
        "Євтушенко",
        "Іваненко",
        "Їжакевич",
    ]
