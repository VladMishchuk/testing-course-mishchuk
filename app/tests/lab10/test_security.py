"""Тести безпеки Р-27 і НФ-безпеки."""

import csv
import io

import pytest
from fastapi.testclient import TestClient

from student_portal.api import create_app
from student_portal.grades import Grade
from student_portal.group import Group
from student_portal.people import Student

ADMIN = {"Authorization": "Bearer admin-token"}
TEACHER = {"Authorization": "Bearer teacher-token"}
STUDENT = {"Authorization": "Bearer student-1-token"}


@pytest.fixture
def client(monkeypatch):
    monkeypatch.delenv("PORTAL_DEBUG", raising=False)
    group = Group("КН-11")
    group.add(Student(1, "Олена", "Коваль", [Grade("Python", 95)], email="o@ex.edu"))
    # 500 - відповідь, а не виняток у тесті: так її побачить клієнт
    return TestClient(create_app(group), raise_server_exceptions=False)


def upload(client: TestClient, content: bytes, headers=ADMIN):
    files = {"file": ("students.csv", content, "text/csv")}
    return client.post("/api/students/import", files=files, headers=headers)


# --- Захист від формул (OWASP CSV Injection, Р-27) ---


@pytest.mark.parametrize(
    ("field", "payload"),
    [
        ("last_name", "=1+1"),
        ("last_name", "+1+1"),
        ("last_name", "-1+1"),
        ("last_name", "@SUM(1+1)"),
        ("last_name", "\t=1+1"),
        ("last_name", "\r=1+1"),
        ("first_name", "=CMD|'/C calc'!A0"),
        ("email", '=HYPERLINK("http://evil","click")@ex.edu'),
    ],
    ids=[
        "last_name-eq",
        "last_name-plus",
        "last_name-minus",
        "last_name-at",
        "last_name-tab",
        "last_name-cr",
        "first_name-eq",
        "email-eq",
    ],
)
@pytest.mark.xfail(strict=True, reason="відомий дефект #64")
def test_export_csv_escapes_formula_prefixes(monkeypatch, field: str, payload: str):
    monkeypatch.delenv("PORTAL_DEBUG", raising=False)
    kwargs = {
        "first_name": "Іван",
        "last_name": "Петренко",
        "email": "ivan@ex.edu",
    }
    kwargs[field] = payload
    group = Group("КН-11")
    group.add(Student(1, **kwargs))
    client = TestClient(create_app(group))

    response = client.get("/api/export/students.csv", headers=TEACHER)

    assert response.status_code == 200
    rows = list(
        csv.DictReader(io.StringIO(response.content.decode("utf-8-sig")), delimiter=";")
    )
    assert rows[0][field] == f"'{payload}"


def test_export_csv_keeps_safe_values_unchanged(client: TestClient):
    response = client.get("/api/export/students.csv", headers=TEACHER)

    assert response.status_code == 200
    rows = list(
        csv.DictReader(io.StringIO(response.content.decode("utf-8-sig")), delimiter=";")
    )
    assert rows[0]["last_name"] == "Коваль"
    assert rows[0]["first_name"] == "Олена"
    assert rows[0]["email"] == "o@ex.edu"


# --- Імпорт CSV та відсутність технічних подробиць у помилках (Р-27) ---


@pytest.mark.parametrize(
    "payload",
    [
        "last_name;first_name;email;funding\nСидоренко;Марія;m@ex.edu;бюджет\n".encode(
            "cp1251"
        ),
        b"\x89PNG\r\n\x1a\n\x00\x00",
    ],
    ids=["cp1251", "binary"],
)
@pytest.mark.xfail(strict=True, reason="відомий дефект #65")
def test_import_rejects_non_utf8_with_400(client: TestClient, payload: bytes):
    response = upload(client, payload)

    assert response.status_code == 400
    assert "detail" in response.json()
    assert "Traceback" not in response.text
    assert 'File "' not in response.text


@pytest.mark.parametrize(
    "payload",
    [
        b"",
        b"wrong;columns;here\n1;2;3\n",
    ],
    ids=["empty", "bad_headers"],
)
def test_import_rejects_invalid_csv_without_leaking_details(
    client: TestClient, payload: bytes
):
    response = upload(client, payload)

    assert response.status_code == 400
    assert "detail" in response.json()
    assert "Traceback" not in response.text
    assert 'File "' not in response.text
    assert ".py" not in response.text


# --- Режим налагодження за замовчуванням (НФ-безпека) ---


@pytest.mark.xfail(strict=True, reason="відомий дефект #67")
def test_portal_debug_disabled_by_default(monkeypatch):
    monkeypatch.delenv("PORTAL_DEBUG", raising=False)
    app = create_app(Group("КН-11"))
    assert app.debug is False

    client = TestClient(app, raise_server_exceptions=False)
    response = upload(client, b"\xff\xfe\xfd")
    assert "Traceback" not in response.text
    assert 'File "' not in response.text


# --- Матриця доступу для імпорту й експорту (Р-27) ---


@pytest.mark.parametrize(
    ("headers", "expected_status"),
    [
        (ADMIN, 201),
        (TEACHER, 403),
        (STUDENT, 403),
        ({}, 401),
    ],
    ids=["admin", "teacher", "student", "anonymous"],
)
def test_import_access_matrix(
    client: TestClient, headers: dict[str, str], expected_status: int
):
    csv_bytes = (
        "last_name;first_name;email;funding\nБондар;Ігор;b@ex.edu;бюджет\n".encode()
    )
    response = upload(client, csv_bytes, headers=headers)
    assert response.status_code == expected_status


@pytest.mark.parametrize(
    ("headers", "expected_status"),
    [
        (ADMIN, 200),
        (TEACHER, 200),
        (STUDENT, 403),
        ({}, 401),
    ],
    ids=["admin", "teacher", "student", "anonymous"],
)
def test_export_access_matrix(
    client: TestClient, headers: dict[str, str], expected_status: int
):
    response = client.get("/api/export/students.csv", headers=headers)
    assert response.status_code == expected_status
