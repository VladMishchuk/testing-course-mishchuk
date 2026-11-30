"""Спільні фікстури E2E-тестів ЛР 8: сервер API на вільному порту та вхід за ролями."""

import itertools
import shutil
import socket
import threading
import time
from pathlib import Path

import pytest
import uvicorn

from student_portal.api import create_app
from student_portal.storage import load_group

from .pages.login_page import LoginPage
from .pages.student_card import StudentCard
from .pages.students_page import StudentsPage

DATA = Path(__file__).resolve().parents[2] / "data" / "group.json"
_counter = itertools.count(1)


def free_port() -> int:
    """Повертає вільний локальний TCP-порт."""
    with socket.socket() as s:
        s.bind(("127.0.0.1", 0))
        return s.getsockname()[1]


@pytest.fixture(scope="session")
def base_url(tmp_path_factory):
    """Запускає застосунок на копії data/group.json; сервер спільний для сесії."""
    data = tmp_path_factory.mktemp("data") / "group.json"
    shutil.copy(DATA, data)
    port = free_port()
    server = uvicorn.Server(
        uvicorn.Config(create_app(load_group(data)), port=port, log_level="warning")
    )
    thread = threading.Thread(target=server.run, daemon=True)
    thread.start()
    while not server.started:
        time.sleep(0.05)
    yield f"http://127.0.0.1:{port}"
    server.should_exit = True
    thread.join()


@pytest.fixture
def unique_email() -> str:
    """Генерує унікальну електронну адресу для ізоляції тестів."""
    return f"e2e{next(_counter)}@students.example.edu"


@pytest.fixture
def as_admin(page, base_url) -> StudentsPage:
    """Виконує вхід із токеном адміністратора та очікує завантаження списку."""
    LoginPage(page, base_url).open().login("admin-token")
    return StudentsPage(page).wait_loaded()


@pytest.fixture
def as_teacher(page, base_url) -> StudentsPage:
    """Виконує вхід із токеном викладача та очікує завантаження списку."""
    LoginPage(page, base_url).open().login("teacher-token")
    return StudentsPage(page).wait_loaded()


@pytest.fixture
def as_student(page, base_url) -> StudentCard:
    """Виконує вхід із токеном студента (id=1) та очікує завантаження картки."""
    LoginPage(page, base_url).open().login("student-1-token")
    return StudentCard(page).wait_loaded()
