"""Автоматизовані тести REST API ресурсу студентів (вимога Р-23)."""

import jsonschema
import pytest

STUDENT_SCHEMA = {
    "type": "object",
    "required": ["id", "first_name", "last_name", "email", "group", "average"],
    "properties": {
        "id": {"type": "integer", "minimum": 1},
        "first_name": {"type": "string", "minLength": 1, "maxLength": 50},
        "last_name": {"type": "string", "minLength": 1, "maxLength": 50},
        "email": {"type": "string", "format": "email"},
        "group": {"type": "string"},
        "average": {"type": ["number", "null"], "minimum": 0, "maximum": 100},
    },
    "additionalProperties": False,
}


# 1. Схема і дані


@pytest.mark.xfail(strict=True, reason="відомий дефект #30")
def test_list_students_matches_schema(teacher):
    response = teacher.get("/api/students")

    assert response.status_code == 200
    students = response.json()
    assert len(students) >= 5
    for student in students:
        jsonschema.validate(student, STUDENT_SCHEMA)


@pytest.mark.xfail(strict=True, reason="відомий дефект #30")
def test_get_student_matches_schema(teacher):
    response = teacher.get("/api/students/1")

    assert response.status_code == 200
    jsonschema.validate(response.json(), STUDENT_SCHEMA)


def test_koval_olena_average_from_seed_data(teacher):
    response = teacher.get("/api/students/1")

    assert response.status_code == 200
    data = response.json()
    assert data["last_name"] == "Коваль"
    assert data["first_name"] == "Олена"
    assert data["average"] == 92.5


def test_list_students_filter_by_existing_group(teacher):
    response = teacher.get("/api/students", params={"group": "КН-11"})

    assert response.status_code == 200
    students = response.json()
    assert len(students) >= 5
    assert all(s["group"] == "КН-11" for s in students)


def test_list_students_filter_by_unknown_group_returns_empty(teacher):
    response = teacher.get("/api/students", params={"group": "КН-99"})

    assert response.status_code == 200
    assert response.json() == []


# 2. Створення і кругова перевірка


def test_create_student_roundtrip_and_location(admin, new_student):
    response = admin.post("/api/students", json=new_student)

    assert response.status_code == 201
    location = response.headers.get("Location")
    body = response.json()
    assert location == f"/api/students/{body['id']}"
    assert body["first_name"] == new_student["first_name"]
    assert body["last_name"] == new_student["last_name"]
    assert body["email"] == new_student["email"]
    assert body["average"] is None

    fetched = admin.get(location)
    assert fetched.status_code == 200
    assert fetched.json() == body


@pytest.mark.xfail(strict=True, reason="відомий дефект #30")
def test_create_student_response_matches_schema(admin, new_student):
    response = admin.post("/api/students", json=new_student)

    assert response.status_code == 201
    jsonschema.validate(response.json(), STUDENT_SCHEMA)


def test_create_student_ignores_unknown_fields(admin, new_student):
    payload = new_student | {"unknown_field": "ignored", "rank": 999}

    response = admin.post("/api/students", json=payload)

    assert response.status_code == 201
    assert response.json()["first_name"] == new_student["first_name"]


# 3. Класи еквівалентності і граничні значення для полів тіла


@pytest.mark.parametrize("length", [1, 50], ids=["len-1", "len-50"])
def test_create_student_valid_name_lengths(admin, new_student, length):
    payload = new_student | {"first_name": "А" * length, "last_name": "Б" * length}

    response = admin.post("/api/students", json=payload)

    assert response.status_code == 201


def test_create_student_empty_first_name_422(admin, new_student):
    payload = new_student | {"first_name": ""}
    assert admin.post("/api/students", json=payload).status_code == 422


def test_create_student_too_long_first_name_422(admin, new_student):
    payload = new_student | {"first_name": "А" * 51}
    assert admin.post("/api/students", json=payload).status_code == 422


def test_create_student_empty_last_name_422(admin, new_student):
    payload = new_student | {"last_name": ""}
    assert admin.post("/api/students", json=payload).status_code == 422


def test_create_student_too_long_last_name_422(admin, new_student):
    payload = new_student | {"last_name": "Б" * 51}
    assert admin.post("/api/students", json=payload).status_code == 422


def test_create_student_invalid_email_422(admin, new_student):
    payload = new_student | {"email": "not-an-email"}
    assert admin.post("/api/students", json=payload).status_code == 422


def test_create_student_null_first_name_422(admin, new_student):
    payload = new_student | {"first_name": None}
    assert admin.post("/api/students", json=payload).status_code == 422


def test_create_student_missing_email_422(admin, new_student):
    payload = {k: v for k, v in new_student.items() if k != "email"}
    assert admin.post("/api/students", json=payload).status_code == 422


# 4. Унікальність email без урахування регістру


def test_create_student_duplicate_email_case_insensitive_409(admin, new_student):
    first = admin.post("/api/students", json=new_student)
    assert first.status_code == 201

    duplicate = new_student | {"email": new_student["email"].upper()}
    second = admin.post("/api/students", json=duplicate)
    assert second.status_code == 409


@pytest.mark.xfail(strict=True, reason="відомий дефект #31")
def test_update_student_duplicate_email_case_insensitive_409(
    admin, created, new_student
):
    location, _ = created
    other = admin.post("/api/students", json=new_student)
    assert other.status_code == 201

    payload = new_student | {"email": other.json()["email"].upper()}
    response = admin.put(location, json=payload)

    assert response.status_code == 409


def test_update_student_with_own_email_succeeds(admin, created):
    location, body = created
    payload = {
        "first_name": "Оновлений",
        "last_name": body["last_name"],
        "email": body["email"],
    }

    response = admin.put(location, json=payload)

    assert response.status_code == 200
    assert response.json()["first_name"] == "Оновлений"


# 5. Зміна і видалення


def test_update_student_persists_changes(admin, created):
    location, body = created
    updated_payload = {
        "first_name": "Іван",
        "last_name": "Петренко",
        "email": f"updated.{body['email']}",
    }

    put_response = admin.put(location, json=updated_payload)
    assert put_response.status_code == 200

    get_response = admin.get(location)
    assert get_response.status_code == 200
    data = get_response.json()
    assert data["first_name"] == "Іван"
    assert data["last_name"] == "Петренко"
    assert data["email"] == updated_payload["email"]


def test_delete_student_returns_204_and_removes_resource(admin, created):
    location, _ = created

    del_response = admin.delete(location)
    assert del_response.status_code == 204
    assert del_response.content == b""

    get_response = admin.get(location)
    assert get_response.status_code == 404


def test_get_nonexistent_student_404(admin):
    assert admin.get("/api/students/999999").status_code == 404


def test_update_nonexistent_student_404(admin, new_student):
    assert admin.put("/api/students/999999", json=new_student).status_code == 404


@pytest.mark.xfail(strict=True, reason="відомий дефект #32")
def test_delete_nonexistent_student_404(admin):
    assert admin.delete("/api/students/999999").status_code == 404
