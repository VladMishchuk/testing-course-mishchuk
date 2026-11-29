"""Спільні фікстури Testcontainers PostgreSQL для інтеграційних тестів ЛР 6."""

import os

import psycopg
import pytest

from student_portal.repository import StudentRepository


@pytest.fixture(scope="session")
def database_url():
    """Запускає контейнер PostgreSQL 18 один раз на всю тестову сесію."""
    docker = pytest.importorskip("docker")
    from testcontainers.community.postgres import PostgresContainer

    try:
        container = PostgresContainer("postgres:18-alpine", driver=None).start()
    except docker.errors.DockerException as error:
        if os.environ.get("CI"):
            raise
        pytest.skip(f"Docker недоступний: {error}")
    yield container.get_connection_url()
    container.stop()


@pytest.fixture
def repository(database_url):
    """Створює схему в транзакції з примусовим відкатом після кожного тесту."""
    with (
        psycopg.connect(database_url) as connection,
        connection.transaction(force_rollback=True),
    ):
        repo = StudentRepository(connection)
        repo.create_schema()
        yield repo
