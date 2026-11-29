"""Додаткові модульні тести для непокритих розгалужень (storage, group)."""

from datetime import date

import pytest

from student_portal.exceptions import (
    ImportFormatError,
    InvalidGradeError,
    StorageError,
)
from student_portal.grades import Grade, ects_grade
from student_portal.group import Group
from student_portal.importer import import_students
from student_portal.people import Funding, Student, Teacher
from student_portal.status import Status
from student_portal.storage import load_group, save_group


def test_save_and_load_group_roundtrip(tmp_path):
    # Arrange
    group = Group("КН-63М")
    group.add(
        Student(
            1,
            "Олена",
            "Коваль",
            [Grade("Python", 92, date(2026, 10, 1))],
            email="o@example.edu",
            funding=Funding.BUDGET,
            status=Status.ACTIVE,
        )
    )
    path = tmp_path / "nested" / "group.json"

    # Act
    save_group(group, path)
    loaded = load_group(path)

    # Assert
    assert loaded.name == "КН-63М"
    assert len(loaded) == 1
    student = loaded.get(1)
    assert student.first_name == "Олена"
    assert student.grades[0].score == 92


def test_load_missing_file(tmp_path):
    # Arrange
    missing = tmp_path / "missing.json"

    # Act & Assert
    with pytest.raises(StorageError):
        load_group(missing)


def test_load_invalid_json_raises_storage_error(tmp_path):
    # Arrange
    bad_file = tmp_path / "bad.json"
    bad_file.write_text("{not valid json", encoding="utf-8")

    # Act & Assert
    with pytest.raises(StorageError):
        load_group(bad_file)


def test_group_remove_average_courses_and_ects():
    # Arrange
    group = Group("КН-63М")
    group.add(Student(1, "Олена", "Коваль", [Grade("Python", 95), Grade("ООП", 80)]))
    group.add(Student(2, "Максим", "Бондар", [Grade("Python", 50)]))

    # Act & Assert
    assert group.average() == pytest.approx(68.75)
    assert group.courses() == {"Python", "ООП"}
    assert group.ects_distribution() == {"A": 1, "C": 1, "Fx": 1}

    removed = group.remove(2)
    assert removed.id == 2
    assert len(group) == 1


def test_ects_grade_boundaries_and_out_of_range():
    assert ects_grade(60) == "E"
    with pytest.raises(InvalidGradeError):
        ects_grade(-1)
    with pytest.raises(InvalidGradeError):
        ects_grade(101)


def test_people_str_and_roles():
    student = Student(1, "Олена", "Коваль")
    teacher = Teacher(2, "Іван", "Мельник", courses=["Python"])

    assert str(student) == "Коваль Олена (студент)"
    assert str(teacher) == "Мельник Іван (викладач)"


def test_import_students_missing_file_raises_storage_error(tmp_path):
    with pytest.raises(StorageError):
        import_students(Group("КН-63М"), tmp_path / "absent.csv")


@pytest.mark.parametrize(
    "row",
    [
        pytest.param("Коваль;Олена;o@example.edu;бюджет", id="duplicate-email"),
        pytest.param(";Іван;i@example.edu;бюджет", id="missing-last-name"),
        pytest.param("Петренко;Іван;i@example.edu;грант", id="invalid-funding"),
    ],
)
def test_import_students_rejects_invalid_rows(tmp_path, row):
    group = Group("КН-63М")
    group.add(Student(1, "Олена", "Коваль", email="o@example.edu"))
    csv_path = tmp_path / "students.csv"
    csv_path.write_text(
        f"last_name;first_name;email;funding\n{row}\n", encoding="utf-8"
    )

    with pytest.raises(ImportFormatError):
        import_students(group, csv_path)
