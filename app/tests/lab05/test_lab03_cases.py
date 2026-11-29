"""Автоматизовані модульні тести за тестовими випадками ЛР 3 (Р-08, Р-17, Р-18)."""

from datetime import date, timedelta

import pytest

from student_portal.corrections import correct_grade
from student_portal.exceptions import (
    CorrectionPeriodError,
    InvalidGradeError,
    InvalidTransitionError,
)
from student_portal.grades import Grade
from student_portal.people import Funding, Student
from student_portal.scholarship import Scholarship, scholarship
from student_portal.status import Event, Status


def known_defect(issue: str):
    return pytest.mark.xfail(strict=True, reason=f"відомий дефект {issue}")


GRADED_ON = date(2026, 10, 1)


@pytest.mark.parametrize(
    ("days", "new_score", "expected"),
    [
        pytest.param(4, 75, 75, id="ТВ-EP-01"),
        pytest.param(4, -10, InvalidGradeError, id="ТВ-EP-02"),
        pytest.param(4, 120, InvalidGradeError, id="ТВ-EP-03"),
        pytest.param(
            4, 75.5, InvalidGradeError, id="ТВ-EP-04", marks=known_defect("#3")
        ),
        pytest.param(
            4, "75", InvalidGradeError, id="ТВ-EP-05", marks=known_defect("#3")
        ),
        pytest.param(
            4, True, InvalidGradeError, id="ТВ-EP-06", marks=known_defect("#3")
        ),
        pytest.param(
            -3, 75, CorrectionPeriodError, id="ТВ-EP-07", marks=known_defect("#4")
        ),
        pytest.param(20, 75, CorrectionPeriodError, id="ТВ-EP-08"),
        pytest.param(20, -10, CorrectionPeriodError, id="ТВ-EP-09"),
    ],
)
def test_correct_grade_equivalence_classes(days, new_score, expected):
    # Arrange
    grade = Grade("Python", 70, GRADED_ON)
    today = GRADED_ON + timedelta(days=days)

    # Act & Assert
    if isinstance(expected, type) and issubclass(expected, Exception):
        with pytest.raises(expected):
            correct_grade(grade, new_score, today=today)
    else:
        updated = correct_grade(grade, new_score, today=today)
        assert updated.score == expected
        assert updated.course == "Python"
        assert updated.graded_on == GRADED_ON


@pytest.mark.parametrize(
    ("days", "new_score", "expected"),
    [
        pytest.param(4, -1, InvalidGradeError, id="ТВ-BVA-01"),
        pytest.param(4, 0, 0, id="ТВ-BVA-02"),
        pytest.param(4, 100, 100, id="ТВ-BVA-03"),
        pytest.param(4, 101, InvalidGradeError, id="ТВ-BVA-04"),
        pytest.param(
            -1, 75, CorrectionPeriodError, id="ТВ-BVA-05", marks=known_defect("#4")
        ),
        pytest.param(0, 75, 75, id="ТВ-BVA-06"),
        pytest.param(13, 75, 75, id="ТВ-BVA-07"),
        pytest.param(14, 75, 75, id="ТВ-BVA-08", marks=known_defect("#5")),
        pytest.param(15, 75, CorrectionPeriodError, id="ТВ-BVA-09"),
    ],
)
def test_correct_grade_boundary_values(days, new_score, expected):
    # Arrange
    grade = Grade("Python", 70, GRADED_ON)
    today = GRADED_ON + timedelta(days=days)

    # Act & Assert
    if isinstance(expected, type) and issubclass(expected, Exception):
        with pytest.raises(expected):
            correct_grade(grade, new_score, today=today)
    else:
        updated = correct_grade(grade, new_score, today=today)
        assert updated.score == expected
        assert updated.course == "Python"
        assert updated.graded_on == GRADED_ON


@pytest.mark.parametrize(
    ("funding", "scores", "expected"),
    [
        pytest.param(Funding.BUDGET, [], Scholarship.NONE, id="ТВ-DT-01"),
        pytest.param(Funding.BUDGET, [70, 72], Scholarship.NONE, id="ТВ-DT-02"),
        pytest.param(Funding.BUDGET, [80, 84], Scholarship.REGULAR, id="ТВ-DT-03"),
        pytest.param(Funding.BUDGET, [95, 91], Scholarship.INCREASED, id="ТВ-DT-04"),
        pytest.param(Funding.BUDGET, [50, 70], Scholarship.NONE, id="ТВ-DT-05"),
        pytest.param(Funding.BUDGET, [50, 95, 95], Scholarship.NONE, id="ТВ-DT-06"),
        pytest.param(
            Funding.BUDGET,
            [55, 100, 100, 100, 100],
            Scholarship.NONE,
            id="ТВ-DT-07",
            marks=known_defect("#6"),
        ),
        pytest.param(Funding.CONTRACT, [], Scholarship.NONE, id="ТВ-DT-08"),
        pytest.param(Funding.CONTRACT, [70, 72], Scholarship.NONE, id="ТВ-DT-09"),
        pytest.param(Funding.CONTRACT, [80, 84], Scholarship.NONE, id="ТВ-DT-10"),
        pytest.param(Funding.CONTRACT, [95, 91], Scholarship.NONE, id="ТВ-DT-11"),
        pytest.param(Funding.CONTRACT, [50, 70], Scholarship.NONE, id="ТВ-DT-12"),
        pytest.param(Funding.CONTRACT, [50, 95, 95], Scholarship.NONE, id="ТВ-DT-13"),
        pytest.param(
            Funding.CONTRACT, [55, 100, 100, 100, 100], Scholarship.NONE, id="ТВ-DT-14"
        ),
        pytest.param(Funding.BUDGET, [75, 74], Scholarship.NONE, id="ТВ-DT-15"),
        pytest.param(Funding.BUDGET, [75, 75], Scholarship.REGULAR, id="ТВ-DT-16"),
        pytest.param(Funding.BUDGET, [90, 89], Scholarship.REGULAR, id="ТВ-DT-17"),
        pytest.param(Funding.BUDGET, [90, 90], Scholarship.INCREASED, id="ТВ-DT-18"),
    ],
)
def test_scholarship_decision_table(funding, scores, expected):
    # Arrange
    grades = [Grade(f"Course{i}", score) for i, score in enumerate(scores, start=1)]
    student = Student(1, "Олена", "Коваль", grades, funding=funding)

    # Act
    result = scholarship(student)

    # Assert
    assert result is expected


def test_student_valid_transitions_sequence():
    # Arrange
    student = Student(1, "Олена", "Коваль")
    assert student.status is Status.ACTIVE

    # Act & Assert (ТВ-ST-01: усі 7 допустимих переходів)
    student.add_grade(Grade("Python", 85))
    assert student.status is Status.ACTIVE

    assert student.change_status(Event.TAKE_LEAVE) is Status.ON_LEAVE
    assert student.change_status(Event.RETURN) is Status.ACTIVE
    assert student.change_status(Event.EXPEL) is Status.EXPELLED
    assert student.change_status(Event.REINSTATE) is Status.ACTIVE
    assert student.change_status(Event.TAKE_LEAVE) is Status.ON_LEAVE
    assert student.change_status(Event.EXPEL) is Status.EXPELLED
    assert student.change_status(Event.REINSTATE) is Status.ACTIVE
    assert student.change_status(Event.GRADUATE) is Status.GRADUATED


def test_student_graduate_with_fx_rejected():
    # Arrange (ТВ-ST-02)
    student = Student(2, "Андрій", "Мельник", [Grade("Python", 50)])

    # Act & Assert
    with pytest.raises(InvalidTransitionError):
        student.change_status(Event.GRADUATE)
    assert student.status is Status.ACTIVE
    assert len(student.grades) == 1


@pytest.mark.parametrize(
    ("initial_status", "action"),
    [
        pytest.param(Status.ACTIVE, Event.RETURN, id="ТВ-ST-03"),
        pytest.param(Status.ACTIVE, Event.REINSTATE, id="ТВ-ST-04"),
        pytest.param(Status.ON_LEAVE, Event.TAKE_LEAVE, id="ТВ-ST-05"),
        pytest.param(Status.ON_LEAVE, Event.REINSTATE, id="ТВ-ST-06"),
        pytest.param(Status.ON_LEAVE, Event.GRADUATE, id="ТВ-ST-07"),
        pytest.param(
            Status.ON_LEAVE, "add_grade", id="ТВ-ST-08", marks=known_defect("#7")
        ),
        pytest.param(Status.EXPELLED, Event.TAKE_LEAVE, id="ТВ-ST-09"),
        pytest.param(Status.EXPELLED, Event.RETURN, id="ТВ-ST-10"),
        pytest.param(Status.EXPELLED, Event.EXPEL, id="ТВ-ST-11"),
        pytest.param(Status.EXPELLED, Event.GRADUATE, id="ТВ-ST-12"),
        pytest.param(Status.EXPELLED, "add_grade", id="ТВ-ST-13"),
        pytest.param(Status.GRADUATED, Event.TAKE_LEAVE, id="ТВ-ST-14"),
        pytest.param(Status.GRADUATED, Event.RETURN, id="ТВ-ST-15"),
        pytest.param(
            Status.GRADUATED, Event.EXPEL, id="ТВ-ST-16", marks=known_defect("#8")
        ),
        pytest.param(Status.GRADUATED, Event.REINSTATE, id="ТВ-ST-17"),
        pytest.param(Status.GRADUATED, Event.GRADUATE, id="ТВ-ST-18"),
        pytest.param(
            Status.GRADUATED, "add_grade", id="ТВ-ST-19", marks=known_defect("#7")
        ),
    ],
)
def test_student_invalid_transitions(initial_status, action):
    # Arrange
    student = Student(1, "Олена", "Коваль", [Grade("DB", 80)], status=initial_status)

    # Act & Assert
    with pytest.raises(InvalidTransitionError):
        if action == "add_grade":
            student.add_grade(Grade("Python", 90))
        else:
            student.change_status(action)

    assert student.status is initial_status
    assert len(student.grades) == 1
