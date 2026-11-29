# Тестові дублери для Р-20

У файлі [`app/tests/lab05/test_reminders_doubles.py`](../../app/tests/lab05/test_reminders_doubles.py) протестовано функції `send_debt_reminders` та `SmtpMailer.send` (вимога **Р-20**) без надсилання реальних листів.

## Таблиця тестових дублерів

| Тест | Залежність | Вид дублера | Що перевіряє: стан чи поведінку | Чому саме цей вид |
|---|---|---|---|---|
| `test_debtor_gets_one_letter` | `Mailer` | Фейк (`FakeMailer`) | Стан: вміст `outbox` і `ReminderReport` | Читабельно, дозволяє зручно перевірити тему, текст і дату дедлайну без прив'язки до API моків |
| `test_debtor_with_multiple_fx_gets_one_sorted_letter` | `Mailer` | Фейк (`FakeMailer`) | Стан: кількість листів (`1`) та алфавітний перелік дисциплін у `outbox` | Проста перевірка агрегованого вмісту листа в пам'яті |
| `test_active_debtor_called_once_with_expected_args` | `Mailer` | Mock з автоспецифікацією (`create_autospec(Mailer, instance=True)`) | Поведінку: `assert_called_once()`, `call_args` | Автоматично звіряє сигнатуру `Mailer.send(to, subject, body)` і захищає тест від неіснуючих методів |
| `test_non_eligible_student_not_notified` | `Mailer` | Mock з автоспецифікацією (`create_autospec(Mailer, instance=True)`) | Поведінку: `assert_not_called()` | Наочно перевіряє відсутність взаємодії з поштовим сервером для невідповідних статусів/умов |
| `test_delivery_failure_continues_to_next_student` | `Mailer` | Mock + `side_effect` | Поведінку та стан звіту: 2 виклики `send` і `ReminderReport(sent, failed)` | `side_effect` дозволяє імітувати послідовність: `ConnectionError` на 1-му виклику та успіх на 2-му |
| `test_smtp_mailer_sends_with_starttls_and_login` | `student_portal.reminders.SMTP` | Підміна класу (`mocker.patch`) | Поведінку: аргументи `SMTP`, `starttls()`, `login()`, `send_message()` і заголовки | Ізолює `SmtpMailer` від мережевого з'єднання та перевіряє протокол SMTP |
| `test_smtp_mailer_without_username_skips_login` | `student_portal.reminders.SMTP` | Підміна класу (`mocker.patch`) | Поведінку: `starttls()`, `login.assert_not_called()`, `send_message()` | Перевіряє гілку без автентифікації |

## Чому `mocker.patch("smtplib.SMTP")` не працює для `reminders.py`

У модулі `student_portal/reminders.py` імпорт виконано так:

```python
from smtplib import SMTP
```

Під час завантаження модуля `reminders` ім'я `SMTP` зв'язується з об'єктом класу безпосередньо в просторі імен `student_portal.reminders`. Якщо викликати `mocker.patch("smtplib.SMTP")`, підміняється лише атрибут у модулі `smtplib`, але локальне посилання `student_portal.reminders.SMTP` залишається незмінним — тест намагається підключитися до справжнього сервера (і падає або зависає по таймауту).  
**Правило:** підміняють ім'я в модулі, де його шукає код, що тестується — `mocker.patch("student_portal.reminders.SMTP")`.

## Виявлені дефекти (Р-20)

| Issue | Опис дефекту | Тести з `xfail(strict=True)` |
|---|---|---|
| [#18](https://github.com/VladMishchuk/testing-course-mishchuk/issues/18) | `send_debt_reminders` надсилає окремий лист для кожної дисципліни `Fx` замість одного зведеного листа | `test_debtor_with_multiple_fx_gets_one_sorted_letter` |
| [#19](https://github.com/VladMishchuk/testing-course-mishchuk/issues/19) | Нагадування надсилаються студентам у статусах `ON_LEAVE` (академвідпустка) та `GRADUATED` (випускник) | `test_non_eligible_student_not_notified[on-leave]`, `[graduated]` |
| [#20](https://github.com/VladMishchuk/testing-course-mishchuk/issues/20) | При винятку з `mailer.send` розсилка аварійно переривається замість продовження і запису адреси в `report.failed` | `test_delivery_failure_continues_to_next_student` |
