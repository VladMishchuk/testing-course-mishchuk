"""Доступність вебінтерфейсу: axe-core (WCAG 2.2 AA) і клавіатурна навігація."""

from pathlib import Path

import pytest
from playwright.sync_api import Page, expect

pytestmark = pytest.mark.e2e

AXE_JS = Path(__file__).with_name("axe.min.js")
WCAG_AA = ["wcag2a", "wcag2aa", "wcag21a", "wcag21aa", "wcag22aa"]


def log_in(page: Page, base_url: str, token: str) -> None:
    page.goto(base_url)
    page.get_by_label("Токен").fill(token)
    page.get_by_role("button", name="Увійти").click()


def axe_violations(page: Page) -> list[dict]:
    page.add_script_tag(content=AXE_JS.read_text(encoding="utf-8"))
    result = page.evaluate("(tags) => axe.run({runOnly: tags})", WCAG_AA)
    return [
        {"id": v["id"], "impact": v["impact"], "nodes": len(v["nodes"])}
        for v in result["violations"]
    ]


def test_login_view_has_no_violations(page: Page, base_url: str) -> None:
    page.goto(base_url)
    expect(page.get_by_role("heading", name="Вхід")).to_be_visible()

    assert axe_violations(page) == []


@pytest.mark.xfail(strict=True, reason="відомий дефект #68")
def test_admin_list_has_no_violations(page: Page, base_url: str) -> None:
    log_in(page, base_url, "admin-token")
    expect(page.get_by_role("heading", name="Студенти групи")).to_be_visible()

    assert axe_violations(page) == []


def test_teacher_list_has_no_violations(page: Page, base_url: str) -> None:
    log_in(page, base_url, "teacher-token")
    expect(page.get_by_role("heading", name="Студенти групи")).to_be_visible()

    assert axe_violations(page) == []


@pytest.mark.parametrize(
    "token",
    ["admin-token", "teacher-token", "student-1-token"],
    ids=["admin", "teacher", "student"],
)
def test_student_card_has_no_violations(page: Page, base_url: str, token: str) -> None:
    log_in(page, base_url, token)
    if not token.startswith("student"):
        expect(page.get_by_role("heading", name="Студенти групи")).to_be_visible()
        page.locator("table tbody tr a").first.click()
    expect(page.locator("#card-view")).to_be_visible()

    assert axe_violations(page) == []


@pytest.mark.xfail(strict=True, reason="відомий дефект #69")
def test_sort_average_is_keyboard_focusable(page: Page, base_url: str) -> None:
    log_in(page, base_url, "teacher-token")
    expect(page.get_by_role("heading", name="Студенти групи")).to_be_visible()

    focused_ids: list[str] = []
    for _ in range(12):
        page.keyboard.press("Tab")
        active_id = page.evaluate("() => document.activeElement?.id || ''")
        focused_ids.append(active_id)

    assert "sort-average" in focused_ids
