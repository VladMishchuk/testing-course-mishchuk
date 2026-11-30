# Конвеєр CI: рівні тестів і звіти (ЛР 9)

## 1. Розподіл тестів за рівнями

У [`app/pyproject.toml`](../../app/pyproject.toml) зареєстровано позначки `integration` та `e2e` у `[tool.pytest.ini_options]`. Усі тестові запуски використовують `--strict-markers`, щоб одруківка в назві позначки одразу спричиняла помилку збирання.

| Рівень | Позначка | Тестові набори | Залежності середовища | Кількість тестів |
|---|---|---|---|---:|
| Швидкі (unit, property, API, contract) | без позначки (`not integration and not e2e`) | `lab05`, `lab06/test_mutants.py`, `lab06/test_properties.py`, `lab07`, `lab09`, тести застосунку | лише Python + `uv` | 221 (+ 13 з ЛР 9 = 234) |
| Інтеграційні | `integration` | `lab06/test_repository_pg.py`, `lab06/test_repository_properties.py`, `tests/test_repository.py` | Docker (`postgres:18-alpine`) | 22 (+ 8 з `test_repository.py`) |
| Наскрізні (E2E) | `e2e` | `lab08/test_ui.py`, `lab08/test_flaky.py` | браузер Playwright Chromium | 60 |

---

## 2. Структура конвеєра `.github/workflows/ci.yml`

Конвеєр замінив попередній `static-checks.yml` (PR [#46](https://github.com/VladMishchuk/testing-course-mishchuk/pull/46)). Усі сторонні дії закріплені за повним SHA коміту, а токен має мінімальні права `permissions: contents: read`.

```mermaid
flowchart LR
    lint --> unit312["unit (3.12)"]
    lint --> unit314["unit (3.14)"]
    lint --> integration
    lint --> e2e
    unit312 --> coverage
    unit314 --> coverage
    integration --> coverage
    e2e --> coverage
    lint --> ci_ok["ci-ok"]
    sast --> ci_ok
    unit312 --> ci_ok
    unit314 --> ci_ok
    integration --> ci_ok
    e2e --> ci_ok
    coverage --> ci_ok
```

### Характеристики завдань (запуск на `main` [#46520371544](https://github.com/VladMishchuk/testing-course-mishchuk/actions/runs/46520371544))

| Завдання | Що перевіряє | `needs` | Тривалість у запуску | Що потрапляє в підсумок і артефакти |
|---|---|---|---:|---|
| `lint` | `ruff check`, `ruff format --check`, `actionlint` | — | 9 с | анотації Ruff у вкладці змін |
| `sast` | `semgrep` (`p/python` + `rules/`) для `app/src` | — | 12 с | помилки SAST у журналі |
| `unit (3.12)` | швидкі тести на Python 3.12 (`--cov-fail-under=0`) | `lint` | 22 с | таблиця JUnit (`scripts/junit_summary.py`), артефакт `unit-3.12` |
| `unit (3.14)` | швидкі тести на Python 3.14 (`--cov-fail-under=0`) | `lint` | 18 с | таблиця JUnit (`scripts/junit_summary.py`), артефакт `unit-3.14` |
| `integration` | тести з PostgreSQL у Docker (`--cov-fail-under=0`) | `lint` | 31 с | таблиця JUnit, артефакт `integration` |
| `e2e` | тести Playwright Chromium (`--tracing retain-on-failure`) | `lint` | 100 с | таблиця JUnit, артефакт `e2e`, `playwright-traces` при падінні |
| `coverage` | `coverage combine`, загальний поріг 85 %, `retake.py` 100 %, `diff-cover` ≥ 90 % (на PR) | `unit`, `integration`, `e2e` | 11 с | таблиця покриття, звіт `diff-cover`, артефакт `coverage-html` |
| `ci-ok` | агрегує результати всіх обов’язкових завдань (`if: always()`) | `lint`, `sast`, `unit`, `integration`, `e2e`, `coverage` | 3 с | єдина обов’язкова перевірка у ruleset `main` |

---

## 3. Оновлення застосунку та тестування Р-26

У PR [#50](https://github.com/VladMishchuk/testing-course-mishchuk/pull/50) (`update/app-lab09`) додано модульні тести для `course_report.py` (`app/tests/lab09/test_course_report.py`), що покривають вимоги Р-26 (100 % інструкцій та розгалужень модуля). Під час тестування виявлено 3 дефекти, які зафіксовано у GitHub Issues і позначено `@pytest.mark.xfail(strict=True)`:

- **#47:** `final_grade` повертає першу оцінку замість останньої при однаковій даті `graded_on` ([issue #47](https://github.com/VladMishchuk/testing-course-mishchuk/issues/47)).
- **#48:** `course_report` не зараховує оцінку рівно 60 балів як складену (`score > 60` замість `>= 60`) ([issue #48](https://github.com/VladMishchuk/testing-course-mishchuk/issues/48)).
- **#49:** `course_report` ділить кількість склалих на `len(group)` замість `len(finals)` ([issue #49](https://github.com/VladMishchuk/testing-course-mishchuk/issues/49)).

> **Примітка для захисту:** граф завдань і сторінку підсумку запуску можна переглянути безпосередньо в GitHub Actions: [запуск #46520371544](https://github.com/VladMishchuk/testing-course-mishchuk/actions/runs/46520371544) (push у `main`) та [запуск #46518850581](https://github.com/VladMishchuk/testing-course-mishchuk/actions/runs/46518850581) (PR #50 із `diff-cover`).
