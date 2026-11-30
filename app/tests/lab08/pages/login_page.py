"""Page Object для сторінки входу (вимога Р-25)."""

from playwright.sync_api import Page


class LoginPage:
    """Форма автентифікації за токеном."""

    def __init__(self, page: Page, base_url: str = "") -> None:
        self.page = page
        self.base_url = base_url
        self.heading = page.get_by_role("heading", name="Вхід")
        self.token = page.get_by_label("Токен")
        self.submit = page.get_by_role("button", name="Увійти")
        self.error = page.get_by_role("alert")

    def open(self) -> "LoginPage":
        """Відкриває головну сторінку застосунку."""
        self.page.goto(self.base_url)
        return self

    def login(self, token: str) -> None:
        """Вводить токен і натискає «Увійти»."""
        self.token.fill(token)
        self.submit.click()
