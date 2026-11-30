"""Page Object для картки студента (вимога Р-25)."""

from playwright.sync_api import Locator, Page, expect

from .login_page import LoginPage


class StudentCard:
    """Картка студента: інформація, таблиця оцінок і форма виставлення оцінки."""

    def __init__(self, page: Page) -> None:
        self.page = page
        self.role = page.locator("#role")
        self.logout_button = page.get_by_role("button", name="Вийти")
        self.name = page.locator("#card-name")
        self.average = page.locator("#card-average")
        self.grades = page.locator("#grades tr")
        self.grade_heading = page.get_by_role("heading", name="Нова оцінка")
        self.course = page.get_by_label("Дисципліна")
        self.score = page.get_by_label("Бали")
        self.submit_grade = page.get_by_role("button", name="Виставити")
        self.back = page.get_by_role("button", name="До списку")
        self.message = page.get_by_role("status")
        self.error = page.get_by_role("alert")

    def wait_loaded(self) -> "StudentCard":
        """Картку завантажено: заголовок з ім'ям не порожній."""
        expect(self.name).not_to_be_empty()
        return self

    def grade_row(self, course: str) -> Locator:
        """Повертає рядок таблиці оцінок для вказаної дисципліни."""
        return self.grades.filter(has_text=course)

    def add_grade(self, course: str, score: str | int) -> None:
        """Заповнює форму «Нова оцінка» і натискає «Виставити»."""
        self.course.fill(course)
        self.score.fill(str(score))
        self.submit_grade.click()

    def go_back(self):
        """Повертається до списку студентів кнопкою «До списку»."""
        from .students_page import StudentsPage

        self.back.click()
        return StudentsPage(self.page).wait_loaded()

    def logout(self) -> LoginPage:
        """Виходить із системи і повертає сторінку входу."""
        self.logout_button.click()
        return LoginPage(self.page)
