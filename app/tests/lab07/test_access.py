"""Матриця контролю доступу REST API (вимога Р-23, OWASP API Security Top 10)."""

import pytest

# Маркер "{cid}" у шляху або student_id підміняється на id щойно створеного студента,
# щоб мутуючі запити (PUT, DELETE, POST /api/grades) не псували дані інших тестів.
MATRIX = [
    # GET /api/students (Адміністратор, викладач)
    (None, "GET", "/api/students", None, 401),
    ("unknown-token", "GET", "/api/students", None, 401),
    ("admin-token", "GET", "/api/students", None, 200),
    ("teacher-token", "GET", "/api/students", None, 200),
    ("student-1-token", "GET", "/api/students", None, 403),
    # POST /api/students (Адміністратор)
    (None, "POST", "/api/students", "NEW_STUDENT", 401),
    ("unknown-token", "POST", "/api/students", "NEW_STUDENT", 401),
    ("admin-token", "POST", "/api/students", "NEW_STUDENT", 201),
    ("teacher-token", "POST", "/api/students", "NEW_STUDENT", 403),
    ("student-1-token", "POST", "/api/students", "NEW_STUDENT", 403),
    # GET /api/students/{id} (Адміністратор, викладач, сам студент)
    (None, "GET", "/api/students/1", None, 401),
    ("unknown-token", "GET", "/api/students/1", None, 401),
    ("admin-token", "GET", "/api/students/1", None, 200),
    ("teacher-token", "GET", "/api/students/1", None, 200),
    ("student-1-token", "GET", "/api/students/1", None, 200),
    ("student-1-token", "GET", "/api/students/2", None, 403),
    ("student-1-token", "GET", "/api/students/999999", None, 403),
    # PUT /api/students/{id} (Адміністратор)
    (None, "PUT", "/api/students/{cid}", "NEW_STUDENT", 401),
    ("unknown-token", "PUT", "/api/students/{cid}", "NEW_STUDENT", 401),
    ("admin-token", "PUT", "/api/students/{cid}", "NEW_STUDENT", 200),
    pytest.param(
        "teacher-token",
        "PUT",
        "/api/students/{cid}",
        "NEW_STUDENT",
        403,
        marks=pytest.mark.xfail(strict=True, reason="відомий дефект #34"),
        id="teacher-PUT-student-403",
    ),
    ("student-1-token", "PUT", "/api/students/1", "NEW_STUDENT", 403),
    ("student-1-token", "PUT", "/api/students/2", "NEW_STUDENT", 403),
    # DELETE /api/students/{id} (Адміністратор)
    (None, "DELETE", "/api/students/{cid}", None, 401),
    ("unknown-token", "DELETE", "/api/students/{cid}", None, 401),
    ("admin-token", "DELETE", "/api/students/{cid}", None, 204),
    ("teacher-token", "DELETE", "/api/students/{cid}", None, 403),
    ("student-1-token", "DELETE", "/api/students/1", None, 403),
    ("student-1-token", "DELETE", "/api/students/2", None, 403),
    # POST /api/grades (Викладач)
    (None, "POST", "/api/grades", "NEW_GRADE", 401),
    ("unknown-token", "POST", "/api/grades", "NEW_GRADE", 401),
    ("admin-token", "POST", "/api/grades", "NEW_GRADE", 403),
    ("teacher-token", "POST", "/api/grades", "NEW_GRADE", 201),
    ("student-1-token", "POST", "/api/grades", "GRADE_SELF", 403),
    ("student-1-token", "POST", "/api/grades", "GRADE_OTHER", 403),
    # GET /api/students/{id}/grades (Адміністратор, викладач, сам студент)
    (None, "GET", "/api/students/1/grades", None, 401),
    ("unknown-token", "GET", "/api/students/1/grades", None, 401),
    ("admin-token", "GET", "/api/students/1/grades", None, 200),
    ("teacher-token", "GET", "/api/students/1/grades", None, 200),
    ("student-1-token", "GET", "/api/students/1/grades", None, 200),
    pytest.param(
        "student-1-token",
        "GET",
        "/api/students/2/grades",
        None,
        403,
        marks=pytest.mark.xfail(strict=True, reason="відомий дефект #35"),
        id="student1-GET-student2-grades-403",
    ),
    pytest.param(
        "student-1-token",
        "GET",
        "/api/students/999999/grades",
        None,
        403,
        marks=pytest.mark.xfail(strict=True, reason="відомий дефект #35"),
        id="student1-GET-nonexistent-grades-403",
    ),
]


def _resolve_payload(body_kind, new_student, cid: int):
    if body_kind is None:
        return None
    if body_kind == "NEW_STUDENT":
        return new_student
    if body_kind == "NEW_GRADE":
        return {"student_id": cid, "course": "Python", "score": 85}
    if body_kind == "GRADE_SELF":
        return {"student_id": 1, "course": "Python", "score": 85}
    if body_kind == "GRADE_OTHER":
        return {"student_id": 2, "course": "Python", "score": 85}
    return body_kind


@pytest.mark.parametrize(("token", "method", "path", "body", "expected"), MATRIX)
def test_access_control(
    make_client, admin, new_student, token, method, path, body, expected
):
    cid = 0
    if "{cid}" in path or body == "NEW_GRADE":
        resp = admin.post(
            "/api/students",
            json={
                "first_name": "Тимчасовий",
                "last_name": "Студент",
                "email": f"temp.{new_student['email']}",
            },
        )
        assert resp.status_code == 201
        cid = resp.json()["id"]

    resolved_path = path.replace("{cid}", str(cid))
    resolved_body = _resolve_payload(body, new_student, cid)

    client = make_client(token)
    response = client.request(method, resolved_path, json=resolved_body)

    assert response.status_code == expected
