"""Наскрізні (E2E) тести вебінтерфейсу за специфікацією Р-25."""

import re

import pytest
from playwright.sync_api import expect

from .pages.login_page import LoginPage
from .pages.student_card import StudentCard
from .pages.students_page import StudentsPage

pytestmark = pytest.mark.e2e


def _total_count(students: StudentsPage) -> int:
    text = students.total.text_content() or ""
    match = re.search(r"\d+", text)
    assert match is not None
    return int(match.group())


def test_login_unknown_token_shows_error(page, base_url):
    login = LoginPage(page, base_url).open()
    login.login("unknown-token")

    expect(login.error).to_have_text("Невідомий токен")
    expect(login.heading).to_be_visible()
    expect(login.token).to_be_visible()


@pytest.mark.parametrize(
    ("token", "role_label"),
    [
        ("admin-token", "Адміністратор"),
        ("teacher-token", "Викладач"),
        ("student-1-token", "Студент"),
    ],
)
def test_login_shows_role_and_logout_returns_to_login(
    page, base_url, token, role_label
):
    login = LoginPage(page, base_url).open()
    login.login(token)

    role = page.locator("#role")
    expect(role).to_have_text(role_label)
    page.get_by_role("button", name="Вийти").click()

    expect(login.heading).to_be_visible()
    expect(login.token).to_be_visible()


def test_student_sees_only_own_card_without_back_button(as_student: StudentCard):
    expect(as_student.role).to_have_text("Студент")
    expect(as_student.name).to_have_text("Коваль Олена")
    expect(as_student.average).to_have_text("92,5")
    expect(as_student.back).to_be_hidden()
    expect(as_student.grade_heading).to_be_hidden()
    expect(as_student.page.get_by_role("heading", name="Студенти групи")).to_be_hidden()


def test_admin_sees_list_add_form_and_delete_buttons(as_admin: StudentsPage):
    expect(as_admin.heading).to_be_visible()
    expect(as_admin.total).to_have_text(re.compile(r"Усього: \d+"))
    expect(as_admin.add_heading).to_be_visible()
    expect(
        as_admin.row_for("Коваль Олена").get_by_role("button", name="Видалити")
    ).to_be_visible()


def test_teacher_sees_list_without_add_or_delete(as_teacher: StudentsPage):
    expect(as_teacher.heading).to_be_visible()
    expect(as_teacher.total).to_have_text(re.compile(r"Усього: \d+"))
    expect(as_teacher.add_heading).to_be_hidden()
    expect(
        as_teacher.row_for("Коваль Олена").get_by_role("button", name="Видалити")
    ).to_be_hidden()


def test_student_without_grades_has_dash(as_admin: StudentsPage):
    expect(as_admin.average_of("Ткачук Софія")).to_have_text("-")


@pytest.mark.xfail(strict=True, reason="відомий дефект #39")
def test_student_average_in_table_has_one_decimal_place(as_admin: StudentsPage):
    expect(as_admin.average_of("Коваль Олена")).to_have_text("92,5")
    expect(as_admin.average_of("Шевчук Ірина")).to_have_text("82,0")


def test_search_by_partial_last_name(as_admin: StudentsPage):
    as_admin.filter_by("Ков")

    expect(as_admin.row_for("Коваль Олена")).to_be_visible()
    expect(as_admin.row_for("Мельник Андрій")).to_be_hidden()
    expect(as_admin.empty).to_be_hidden()


@pytest.mark.xfail(strict=True, reason="відомий дефект #40")
def test_search_is_case_insensitive(as_teacher: StudentsPage):
    as_teacher.filter_by("коваль")

    expect(as_teacher.row_for("Коваль Олена")).to_be_visible()
    expect(as_teacher.empty).to_be_hidden()


def test_search_no_results_shows_empty_message(as_admin: StudentsPage):
    as_admin.filter_by("НеіснуючийСтудент")

    expect(as_admin.rows).to_have_count(0)
    expect(as_admin.empty).to_be_visible()
    expect(as_admin.empty).to_have_text("Нікого не знайдено")


def test_add_student_success(as_admin: StudentsPage, unique_email: str):
    before = _total_count(as_admin)

    as_admin.add_student("Савченко", "Олег", unique_email)

    expect(as_admin.message).to_have_text("Студента додано: Савченко Олег")
    expect(as_admin.row_for(unique_email)).to_be_visible()
    expect(as_admin.total).to_have_text(f"Усього: {before + 1}")
    expect(as_admin.last_name).to_have_value("")
    expect(as_admin.first_name).to_have_value("")
    expect(as_admin.email).to_have_value("")


@pytest.mark.xfail(strict=True, reason="відомий дефект #41")
def test_add_student_duplicate_email_case_insensitive_preserves_inputs(
    as_admin: StudentsPage,
):
    as_admin.add_student("Дублікат", "Тест", "O.KOVAL@students.example.edu")

    expect(as_admin.error).to_have_text("Помилка: email уже використовується")
    expect(as_admin.last_name).to_have_value("Дублікат")
    expect(as_admin.first_name).to_have_value("Тест")
    expect(as_admin.email).to_have_value("O.KOVAL@students.example.edu")


@pytest.mark.xfail(strict=True, reason="відомий дефект #41")
def test_add_student_invalid_data_preserves_inputs(
    as_admin: StudentsPage, unique_email: str
):
    too_long = "А" * 51
    as_admin.add_student(too_long, "Іван", unique_email)

    expect(as_admin.error).to_have_text("Помилка: перевірте поля форми")
    expect(as_admin.last_name).to_have_value(too_long)
    expect(as_admin.first_name).to_have_value("Іван")
    expect(as_admin.email).to_have_value(unique_email)


@pytest.mark.xfail(strict=True, reason="відомий дефект #42")
def test_delete_student_confirm_ok_updates_list_and_total(
    as_admin: StudentsPage, unique_email: str
):
    as_admin.add_student("Видалення", "Тест", unique_email)
    expect(as_admin.row_for(unique_email)).to_be_visible()
    before = _total_count(as_admin)
    dialogs: list[str] = []

    as_admin.delete(unique_email, accept=True, on_dialog=dialogs.append)

    assert dialogs == ["Видалити студента Видалення Тест?"]
    expect(as_admin.message).to_have_text("Студента видалено")
    expect(as_admin.row_for(unique_email)).to_be_hidden()
    expect(as_admin.total).to_have_text(f"Усього: {before - 1}")


@pytest.mark.xfail(strict=True, reason="відомий дефект #43")
def test_delete_student_confirm_cancel_does_not_send_request(
    as_admin: StudentsPage, unique_email: str
):
    as_admin.add_student("Збережений", "Тест", unique_email)
    expect(as_admin.row_for(unique_email)).to_be_visible()
    sent: list[tuple[str, str]] = []
    as_admin.page.on("request", lambda r: sent.append((r.method, r.url)))

    as_admin.delete(unique_email, accept=False)

    expect(as_admin.row_for(unique_email)).to_be_visible()
    assert not any(method == "DELETE" for method, _ in sent)


def test_open_student_card_and_back(as_admin: StudentsPage):
    card = as_admin.open_card("Коваль Олена")

    expect(card.name).to_have_text("Коваль Олена")
    expect(card.average).to_have_text("92,5")
    expect(card.grade_row("Python")).to_contain_text("95")
    expect(card.grade_row("Python")).to_contain_text("A")
    expect(card.grade_heading).to_be_hidden()

    back_list = card.go_back()
    expect(back_list.heading).to_be_visible()


def test_teacher_adds_grade_and_invalid_score(
    as_admin: StudentsPage, unique_email: str
):
    as_admin.add_student("Оцінка", "Новий", unique_email)
    expect(as_admin.row_for(unique_email)).to_be_visible()
    login = as_admin.logout()
    login.login("teacher-token")
    students = StudentsPage(as_admin.page).wait_loaded()

    card = students.open_card(unique_email)
    expect(card.grade_heading).to_be_visible()

    card.add_grade("Тестування", 101)
    expect(card.error).to_have_text("Помилка: бали від 0 до 100")

    card.add_grade("Тестування", 85)
    expect(card.message).to_have_text("Оцінку виставлено")
    expect(card.grade_row("Тестування")).to_contain_text("85")
    expect(card.grade_row("Тестування")).to_contain_text("B")
    expect(card.average).to_have_text("85,0")


@pytest.mark.xfail(strict=True, reason="відомий дефект #44")
def test_list_updates_after_returning_from_card(
    as_admin: StudentsPage, unique_email: str
):
    as_admin.add_student("Оновлення", "Список", unique_email)
    expect(as_admin.row_for(unique_email)).to_be_visible()
    login = as_admin.logout()
    login.login("teacher-token")
    students = StudentsPage(as_admin.page).wait_loaded()

    card = students.open_card(unique_email)
    card.add_grade("Тестування", 85)
    expect(card.message).to_have_text("Оцінку виставлено")

    updated_list = card.go_back()
    expect(updated_list.average_of(unique_email)).to_have_text("85,0")
