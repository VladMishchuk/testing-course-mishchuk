"""Спільні фікстури тестів ЛР 7: сервер API на вільному порту і клієнти ролей."""

import itertools
import shutil
import socket
import threading
import time
from pathlib import Path

import httpx
import pytest
import uvicorn

from student_portal.api import create_app
from student_portal.storage import load_group

DATA = Path(__file__).resolve().parents[2] / "data" / "group.json"
_counter = itertools.count(1)


def free_port() -> int:
    """Повертає вільний локальний TCP-порт."""
    with socket.socket() as s:
        s.bind(("127.0.0.1", 0))
        return s.getsockname()[1]


@pytest.fixture(scope="session")
def base_url(tmp_path_factory):
    """Запускає API на копії data/group.json; сервер спільний для всіх тестів."""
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


def client_for(base_url: str, token: str | None) -> httpx.Client:
    """Створює HTTPX-клієнт із токеном ролі або без нього."""
    headers = {"Authorization": f"Bearer {token}"} if token else {}
    return httpx.Client(base_url=base_url, headers=headers, timeout=5)


@pytest.fixture
def make_client(base_url):
    """Фабрика HTTPX-клієнтів для довільного токена в межах тесту."""
    clients = []

    def _factory(token: str | None) -> httpx.Client:
        client = client_for(base_url, token)
        clients.append(client)
        return client

    yield _factory
    for client in clients:
        client.close()


@pytest.fixture
def admin(base_url):
    """Клієнт з правами адміністратора (деканату)."""
    with client_for(base_url, "admin-token") as client:
        yield client


@pytest.fixture
def teacher(base_url):
    """Клієнт з правами викладача."""
    with client_for(base_url, "teacher-token") as client:
        yield client


@pytest.fixture
def anonymous(base_url):
    """Клієнт без токена автентифікації."""
    with client_for(base_url, None) as client:
        yield client


@pytest.fixture
def new_student():
    """Дані нового студента з унікальним email."""
    n = next(_counter)
    return {
        "first_name": "Тарас",
        "last_name": "Гнатюк",
        "email": f"t.hnatiuk{n}@students.example.edu",
    }


@pytest.fixture
def created(admin, new_student):
    """Створює нового студента запитом адміністратора і повертає (Location, тіло)."""
    response = admin.post("/api/students", json=new_student)
    assert response.status_code == 201
    return response.headers["Location"], response.json()
