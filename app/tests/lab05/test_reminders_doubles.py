"""Тести вимоги Р-20 (send_debt_reminders і SmtpMailer) з тестовими дублерами."""

from datetime import date
from unittest.mock import create_autospec

import pytest

from student_portal.grades import Grade
from student_portal.group import Group
from student_portal.people import Student
from student_portal.reminders import (
    SUBJECT,
    Mailer,
    ReminderReport,
    SmtpMailer,
    send_debt_reminders,
)
from student_portal.status import Status


class FakeMailer:
    """Фейковий поштовий сервер, що зберігає надіслані листи в пам'яті."""

    def __init__(self) -> None:
        self.outbox: list[tuple[str, str, str]] = []

    def send(self, to: str, subject: str, body: str) -> None:
        self.outbox.append((to, subject, body))


def test_debtor_gets_one_letter():
    # Arrange
    group = Group("КН-63М")
    group.add(
        Student(1, "Максим", "Бондар", [Grade("Python", 45)], email="m@example.edu")
    )
    mailer = FakeMailer()

    # Act
    report = send_debt_reminders(group, mailer, today=date(2026, 11, 2))

    # Assert
    assert report == ReminderReport(sent=["m@example.edu"], failed=[])
    assert len(mailer.outbox) == 1
    to, subject, body = mailer.outbox[0]
    assert to == "m@example.edu"
    assert subject == SUBJECT
    assert "Python" in body
    assert "02.12.2026" in body


@pytest.mark.xfail(strict=True, reason="відомий дефект #18")
def test_debtor_with_multiple_fx_gets_one_sorted_letter():
    # Arrange
    group = Group("КН-63М")
    group.add(
        Student(
            1,
            "Іван",
            "Петренко",
            [Grade("Фізика", 40), Grade("Алгебра", 50)],
            email="ivan@example.edu",
        )
    )
    mailer = FakeMailer()

    # Act
    report = send_debt_reminders(group, mailer, today=date(2026, 11, 2))

    # Assert
    assert report == ReminderReport(sent=["ivan@example.edu"], failed=[])
    assert len(mailer.outbox) == 1
    _, subject, body = mailer.outbox[0]
    assert subject == SUBJECT
    assert "Алгебра, Фізика" in body
    assert "02.12.2026" in body


def test_active_debtor_called_once_with_expected_args():
    # Arrange
    group = Group("КН-63М")
    group.add(
        Student(1, "Олена", "Коваль", [Grade("Бази даних", 55)], email="o@example.edu")
    )
    mailer = create_autospec(Mailer, instance=True)

    # Act
    report = send_debt_reminders(group, mailer, today=date(2026, 11, 2))

    # Assert
    assert report == ReminderReport(sent=["o@example.edu"], failed=[])
    mailer.send.assert_called_once()
    to, subject, body = mailer.send.call_args.args
    assert to == "o@example.edu"
    assert subject == SUBJECT
    assert "Бази даних" in body
    assert "02.12.2026" in body


@pytest.mark.parametrize(
    ("status", "email", "scores"),
    [
        pytest.param(
            Status.ON_LEAVE,
            "leave@example.edu",
            [45],
            id="on-leave",
            marks=pytest.mark.xfail(strict=True, reason="відомий дефект #19"),
        ),
        pytest.param(Status.EXPELLED, "expelled@example.edu", [45], id="expelled"),
        pytest.param(
            Status.GRADUATED,
            "grad@example.edu",
            [45],
            id="graduated",
            marks=pytest.mark.xfail(strict=True, reason="відомий дефект #19"),
        ),
        pytest.param(Status.ACTIVE, None, [45], id="no-email-none"),
        pytest.param(Status.ACTIVE, "", [45], id="no-email-empty"),
        pytest.param(Status.ACTIVE, "good@example.edu", [85], id="no-fx"),
    ],
)
def test_non_eligible_student_not_notified(status, email, scores):
    # Arrange
    group = Group("КН-63М")
    grades = [Grade(f"Course{i}", s) for i, s in enumerate(scores, start=1)]
    group.add(Student(1, "Тест", "Студент", grades, email=email, status=status))
    mailer = create_autospec(Mailer, instance=True)

    # Act
    report = send_debt_reminders(group, mailer, today=date(2026, 11, 2))

    # Assert
    mailer.send.assert_not_called()
    assert report == ReminderReport(sent=[], failed=[])


@pytest.mark.xfail(strict=True, reason="відомий дефект #20")
def test_delivery_failure_continues_to_next_student():
    # Arrange
    group = Group("КН-63М")
    group.add(Student(1, "Перший", "Боржник", [Grade("ООП", 40)], "a@example.edu"))
    group.add(Student(2, "Другий", "Боржник", [Grade("ООП", 45)], "b@example.edu"))
    mailer = create_autospec(Mailer, instance=True)
    mailer.send.side_effect = [ConnectionError("SMTP down"), None]

    # Act
    report = send_debt_reminders(group, mailer, today=date(2026, 11, 2))

    # Assert
    assert mailer.send.call_count == 2
    assert report == ReminderReport(
        sent=["b@example.edu"],
        failed=["a@example.edu"],
    )


def test_smtp_mailer_sends_with_starttls_and_login(mocker):
    # Arrange
    smtp_cls = mocker.patch("student_portal.reminders.SMTP")
    smtp_conn = smtp_cls.return_value.__enter__.return_value
    mailer = SmtpMailer(
        host="mail.vnu.edu",
        port=587,
        sender="dekanat@vnu.edu",
        username="dean",
        password="secret",  # noqa: S106
    )

    # Act
    mailer.send("student@vnu.edu", SUBJECT, "Текст листа")

    # Assert
    smtp_cls.assert_called_once_with("mail.vnu.edu", 587, timeout=10)
    smtp_conn.starttls.assert_called_once_with()
    smtp_conn.login.assert_called_once_with("dean", "secret")
    smtp_conn.send_message.assert_called_once()
    message = smtp_conn.send_message.call_args.args[0]
    assert message["From"] == "dekanat@vnu.edu"
    assert message["To"] == "student@vnu.edu"
    assert message["Subject"] == SUBJECT


def test_smtp_mailer_without_username_skips_login(mocker):
    # Arrange
    smtp_cls = mocker.patch("student_portal.reminders.SMTP")
    smtp_conn = smtp_cls.return_value.__enter__.return_value
    mailer = SmtpMailer(host="localhost", port=2525, sender="dekanat@vnu.edu")

    # Act
    mailer.send("student@vnu.edu", SUBJECT, "Текст листа")

    # Assert
    smtp_cls.assert_called_once_with("localhost", 2525, timeout=10)
    smtp_conn.starttls.assert_called_once_with()
    smtp_conn.login.assert_not_called()
    smtp_conn.send_message.assert_called_once()
