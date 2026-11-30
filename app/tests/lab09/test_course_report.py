"""Модульні тести модуля course_report (вимога Р-26)."""

from datetime import date

import pytest

from student_portal.course_report import (
    CourseReport,
    course_report,
    final_grade,
    format_report,
)
from student_portal.grades import Grade
from student_portal.group import Group
from student_portal.people import Student


@pytest.mark.intgration
def test_final_grade_none_when_no_grades_for_course():
    student = Student(1, "Олена", "Коваль", [Grade("Алгебра", 90, date(2026, 10, 1))])

    assert final_grade(student, "Python") is None


def test_final_grade_picks_latest_date_regardless_of_order():
    latest = Grade("Python", 74, date(2026, 10, 20))
    earliest = Grade("Python", 95, date(2026, 10, 1))
    student = Student(1, "Олена", "Коваль", [latest, earliest])

    assert final_grade(student, "Python") == latest


@pytest.mark.xfail(strict=True, reason="відомий дефект #47")
def test_final_grade_same_date_picks_last_added():
    first = Grade("Python", 50, date(2026, 10, 15))
    second = Grade("Python", 85, date(2026, 10, 15))
    student = Student(1, "Олена", "Коваль", [first, second])

    assert final_grade(student, "Python") == second


def test_course_report_no_grades_for_course():
    group = Group("КН-11")
    group.add(Student(1, "Олена", "Коваль", [Grade("Алгебра", 88, date(2026, 10, 1))]))

    assert course_report(group, "Python") == CourseReport("Python")


@pytest.mark.parametrize(
    ("score", "expected_pass_rate"),
    [
        pytest.param(59, 0, id="below-pass-59"),
        pytest.param(
            60,
            100,
            id="exact-pass-60",
            marks=pytest.mark.xfail(strict=True, reason="відомий дефект #48"),
        ),
        pytest.param(61, 100, id="above-pass-61"),
    ],
)
def test_course_report_pass_score_boundary(score, expected_pass_rate):
    group = Group("КН-11")
    group.add(
        Student(1, "Олена", "Коваль", [Grade("Python", score, date(2026, 10, 1))])
    )

    report = course_report(group, "Python")

    assert report.pass_rate == expected_pass_rate


def test_course_report_pass_rate_truncates_integer_percentage():
    group = Group("КН-11")
    group.add(Student(1, "Олена", "Коваль", [Grade("Python", 90, date(2026, 10, 1))]))
    group.add(Student(2, "Андрій", "Мельник", [Grade("Python", 65, date(2026, 10, 1))]))
    group.add(Student(3, "Ірина", "Шевченко", [Grade("Python", 50, date(2026, 10, 1))]))

    report = course_report(group, "Python")

    assert report.graded == 3
    assert report.pass_rate == 66


@pytest.mark.xfail(strict=True, reason="відомий дефект #49")
def test_course_report_excludes_ungraded_students_from_pass_rate():
    group = Group("КН-11")
    group.add(Student(1, "Олена", "Коваль", [Grade("Python", 90, date(2026, 10, 1))]))
    group.add(Student(2, "Андрій", "Мельник", [Grade("Python", 75, date(2026, 10, 1))]))
    group.add(
        Student(3, "Ірина", "Шевченко", [Grade("Алгебра", 80, date(2026, 10, 1))])
    )

    report = course_report(group, "Python")

    assert report.graded == 2
    assert report.pass_rate == 100


def test_course_report_distribution_and_debtors_order():
    group = Group("КН-11")
    group.add(
        Student(10, "Богдан", "Яковенко", [Grade("Python", 40, date(2026, 10, 1))])
    )
    group.add(Student(2, "Андрій", "Мельник", [Grade("Python", 55, date(2026, 10, 1))]))
    group.add(Student(5, "Олена", "Коваль", [Grade("Python", 95, date(2026, 10, 1))]))
    group.add(Student(7, "Марія", "Ткач", [Grade("Python", 75, date(2026, 10, 1))]))

    report = course_report(group, "Python")

    assert list(report.distribution.items()) == [("A", 1), ("C", 1), ("Fx", 2)]
    assert report.debtors == ["Мельник Андрій", "Яковенко Богдан"]


def test_format_report_without_grades():
    text = format_report(CourseReport("Python"))

    assert text == "Дисципліна: Python\nОцінок немає"


def test_format_report_without_debtors():
    report = CourseReport(
        course="Python",
        graded=3,
        average=76.7,
        pass_rate=100,
        distribution={"A": 1, "C": 1, "E": 1},
        debtors=[],
    )

    assert format_report(report) == (
        "Дисципліна: Python\n"
        "Оцінок: 3, середній бал: 76,7, склали: 100 %\n"
        "A: 1, C: 1, E: 1\n"
        "Боржники: немає"
    )


def test_format_report_with_debtors():
    report = CourseReport(
        course="Python",
        graded=2,
        average=65.0,
        pass_rate=50,
        distribution={"C": 1, "Fx": 1},
        debtors=["Мельник Андрій", "Яковенко Богдан"],
    )

    assert format_report(report) == (
        "Дисципліна: Python\n"
        "Оцінок: 2, середній бал: 65,0, склали: 50 %\n"
        "C: 1, Fx: 1\n"
        "Боржники: Мельник Андрій, Яковенко Богдан"
    )
