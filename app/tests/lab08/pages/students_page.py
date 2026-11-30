"""Page Object для списку студентів (вимога Р-25)."""

import re
from collections.abc import Callable

from playwright.sync_api import Dialog, Locator, Page, expect

from .login_page import LoginPage
from .student_card import StudentCard


class StudentsPage:
    """Список студентів: таблиця, пошук, додавання і видалення."""

    def __init__(self, page: Page) -> None:
        self.page = page
        self.role = page.locator("#role")
        self.logout_button = page.get_by_role("button", name="Вийти")
        self.heading = page.get_by_role("heading", name="Студенти групи")
        self.search = page.get_by_label("Пошук за прізвищем")
        self.rows = page.locator("#students tr")
        self.empty = page.get_by_text("Нікого не знайдено")
        self.total = page.locator("#total")
        self.add_heading = page.get_by_role("heading", name="Новий студент")
        self.last_name = page.get_by_label("Прізвище", exact=True)
        self.first_name = page.get_by_label("Ім’я")
        self.email = page.get_by_label("Email")
        self.add = page.get_by_role("button", name="Додати студента")
        self.message = page.get_by_role("status")
        self.error = page.get_by_role("alert")

    def wait_loaded(self) -> "StudentsPage":
        """Список завантажено: лічильник показує число."""
        expect(self.total).to_have_text(re.compile(r"Усього: \d+"))
        return self

    def row_for(self, text: str) -> Locator:
        """Повертає рядок таблиці, що містить вказаний текст."""
        return self.rows.filter(has_text=text)

    def average_of(self, text: str) -> Locator:
        """Повертає комірку середнього балу для рядка студента."""
        return self.row_for(text).locator("td").nth(2)

    def filter_by(self, query: str) -> None:
        """Вводить запит у поле «Пошук за прізвищем»."""
        self.search.fill(query)

    def add_student(self, last_name: str, first_name: str, email: str) -> None:
        """Заповнює форму «Новий студент» і натискає «Додати студента»."""
        self.last_name.fill(last_name)
        self.first_name.fill(first_name)
        self.email.fill(email)
        self.add.click()

    def delete(
        self,
        text: str,
        *,
        accept: bool,
        on_dialog: Callable[[str], None] | None = None,
    ) -> None:
        """Натискає «Видалити» у рядку студента та обробляє діалог confirm."""

        def _handle(dialog: Dialog) -> None:
            if on_dialog is not None:
                on_dialog(dialog.message)
            if accept:
                dialog.accept()
            else:
                dialog.dismiss()

        self.page.once("dialog", _handle)
        self.row_for(text).get_by_role("button", name="Видалити").click()

    def open_card(self, text: str) -> StudentCard:
        """Переходить до картки студента за посиланням у ПІБ."""
        self.row_for(text).get_by_role("link").click()
        return StudentCard(self.page).wait_loaded()

    def logout(self) -> LoginPage:
        """Виходить із системи і повертає сторінку входу."""
        self.logout_button.click()
        return LoginPage(self.page)
