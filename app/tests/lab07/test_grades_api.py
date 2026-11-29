"""Автоматизовані тести REST API оцінок (вимога Р-23, Р-04, Р-05)."""

import jsonschema
import pytest

GRADE_SCHEMA = {
    "type": "object",
    "required": ["course", "score", "ects", "graded_on"],
    "properties": {
        "course": {"type": "string", "minLength": 1, "maxLength": 100},
        "score": {"type": "integer", "minimum": 0, "maximum": 100},
        "ects": {"type": "string", "enum": ["A", "B", "C", "D", "E", "Fx"]},
        "graded_on": {"type": "string", "pattern": r"^\d{4}-\d{2}-\d{2}$"},
    },
    "additionalProperties": False,
}


# 1. Граничні значення score (Р-04) і межі літер ECTS (Р-05)


@pytest.mark.parametrize(
    ("score", "expected_ects"),
    [
        pytest.param(
            0,
            "Fx",
            marks=pytest.mark.xfail(strict=True, reason="відомий дефект #33"),
            id="score-0-Fx",
        ),
        (1, "Fx"),
        (59, "Fx"),
        (60, "E"),
        (66, "E"),
        (67, "D"),
        (74, "D"),
        (75, "C"),
        (81, "C"),
        (82, "B"),
        (89, "B"),
        (90, "A"),
        (100, "A"),
    ],
)
def test_add_grade_valid_boundaries(teacher, created, score, expected_ects):
    _, student = created
    payload = {"student_id": student["id"], "course": "Python", "score": score}

    response = teacher.post("/api/grades", json=payload)

    assert response.status_code == 201
    body = response.json()
    jsonschema.validate(body, GRADE_SCHEMA)
    assert body["score"] == score
    assert body["ects"] == expected_ects


@pytest.mark.parametrize("score", [-1, 101], ids=["score--1", "score-101"])
def test_add_grade_out_of_range_422(teacher, created, score):
    _, student = created
    payload = {"student_id": student["id"], "course": "Python", "score": score}

    response = teacher.post("/api/grades", json=payload)

    assert response.status_code == 422


# 2. Недопустимі класи


def test_add_grade_float_score_422(teacher, created):
    _, student = created
    payload = {"student_id": student["id"], "course": "Python", "score": 85.5}
    assert teacher.post("/api/grades", json=payload).status_code == 422


def test_add_grade_null_score_422(teacher, created):
    _, student = created
    payload = {"student_id": student["id"], "course": "Python", "score": None}
    assert teacher.post("/api/grades", json=payload).status_code == 422


def test_add_grade_empty_course_422(teacher, created):
    _, student = created
    payload = {"student_id": student["id"], "course": "", "score": 85}
    assert teacher.post("/api/grades", json=payload).status_code == 422


def test_add_grade_nonexistent_student_404(teacher):
    payload = {"student_id": 999999, "course": "Python", "score": 85}
    assert teacher.post("/api/grades", json=payload).status_code == 404


# 3. Побічні дії


def test_add_two_grades_updates_average_and_lists_in_order(teacher, created):
    location, student = created
    sid = student["id"]

    r1 = teacher.post(
        "/api/grades", json={"student_id": sid, "course": "Python", "score": 95}
    )
    r2 = teacher.post(
        "/api/grades", json={"student_id": sid, "course": "Алгебра", "score": 80}
    )
    assert r1.status_code == 201
    assert r2.status_code == 201

    student_resp = teacher.get(location)
    assert student_resp.status_code == 200
    assert student_resp.json()["average"] == 87.5

    grades_resp = teacher.get(f"/api/students/{sid}/grades")
    assert grades_resp.status_code == 200
    grades = grades_resp.json()
    assert len(grades) == 2
    for g in grades:
        jsonschema.validate(g, GRADE_SCHEMA)
    assert [(g["course"], g["score"], g["ects"]) for g in grades] == [
        ("Python", 95, "A"),
        ("Алгебра", 80, "C"),
    ]
