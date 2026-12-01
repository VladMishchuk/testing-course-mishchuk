# Оновлення залежностей

## 1. Усунення вразливості з ЛР 10

У ЛР 10 (`pip-audit`) було виявлено 5 вразливостей у пакеті `python-multipart==0.0.22` ([issue #62](https://github.com/VladMishchuk/testing-course-mishchuk/issues/62)), оскільки в `app/pyproject.toml` версія була жорстко закріплена (`==0.0.22`).

У гілці `deps/update` (PR [#73](https://github.com/VladMishchuk/testing-course-mishchuk/pull/73)):
1. Виконано `uv add "python-multipart>=0.0.31"` (знято жорстке закріплення, оновлено до `0.0.34`).
2. Виконано `uv lock --upgrade` для оновлення решти залежностей у межах `pyproject.toml`.
3. Перевірено `uvx pip-audit -r requirements.txt --no-deps --disable-pip` — **`No known vulnerabilities found`**.
4. Запущено регресійний набір `uv run pytest -W error::DeprecationWarning -m "not e2e and not integration"` — `230 passed, 40 xfailed`, попереджень про застаріння (`DeprecationWarning`) немає; повний конвеєр CI (`ci-ok`) у PR [#73](https://github.com/VladMishchuk/testing-course-mishchuk/pull/73) зелений.

---

## 2. Таблиця оновлень (`uv tree --outdated --depth 1`)

| Пакет | Група | Було | Стало | SemVer | Що перевірено | Запит на злиття |
|---|---|---:|---:|---|---|---|
| `python-multipart` | продакшн | `0.0.22` | `0.0.34` | PATCH | `pip-audit` (усунуто 5 CVE: `CVE-2026-40347`, `CVE-2026-42561`, `CVE-2026-53538`, `CVE-2026-53539`, `CVE-2026-53540`), тести імпорту CSV та API (`-W error::DeprecationWarning`) | [#73](https://github.com/VladMishchuk/testing-course-mishchuk/pull/73) |
| `fastapi` | продакшн | `0.162.0` | `0.165.0` | MINOR | Регресійні тести API, Schemathesis, Pact, `-W error::DeprecationWarning` | [#73](https://github.com/VladMishchuk/testing-course-mishchuk/pull/73) |
| `httpx` | продакшн | `0.28.1` | `0.29.0` | MINOR | API-тести (`TestClient`, `httpx.Client`), клієнт деканату, `-W error::DeprecationWarning` | [#73](https://github.com/VladMishchuk/testing-course-mishchuk/pull/73) |
| `psycopg[binary]` | продакшн | `3.3.6` | `3.3.9` | PATCH | Інтеграційні тести з Testcontainers (PostgreSQL 18) у CI | [#73](https://github.com/VladMishchuk/testing-course-mishchuk/pull/73) |
| `pydantic[email]` | продакшн | `2.14.3` | `2.14.4` | PATCH | Валідація моделей API та тести ЛР 7 (`-W error::DeprecationWarning`) | [#73](https://github.com/VladMishchuk/testing-course-mishchuk/pull/73) |
| `uvicorn` | продакшн | `0.54.0` | `0.55.0` | MINOR | Запуск тестового сервера у фікстурах ЛР 7 і ЛР 8 (E2E у CI) | [#73](https://github.com/VladMishchuk/testing-course-mishchuk/pull/73) |
| `httpx2` | dev | `2.16.0` | `2.17.0` | MINOR | Тести ЛР 7 (`test_students_api.py`, `test_grades_api.py`) | [#73](https://github.com/VladMishchuk/testing-course-mishchuk/pull/73) |
| `hypothesis` | dev | `6.170.12` | `6.170.27` | PATCH | Тести властивостей ЛР 6 (`test_properties.py`, `test_repository_properties.py`) | [#73](https://github.com/VladMishchuk/testing-course-mishchuk/pull/73) |
| `mutmut` | dev | `3.8.0` | `3.9.0` | MINOR | Робота `mutmut` у завданні 6 | [#73](https://github.com/VladMishchuk/testing-course-mishchuk/pull/73) |
| `pytest` | dev | `9.1.1` | `9.2.0` | MINOR | Повний запуск усіх тестових наборів з `-W error::DeprecationWarning` | [#73](https://github.com/VladMishchuk/testing-course-mishchuk/pull/73) |
| `ruff` | dev | `0.17.1` | `0.17.6` | PATCH | Перевірка стилю, складності `C901` та безпеки `S` | [#73](https://github.com/VladMishchuk/testing-course-mishchuk/pull/73) |
| `schemathesis` | dev | `4.33.1` | `4.34.4` | MINOR | Фазинг OpenAPI-схеми | [#73](https://github.com/VladMishchuk/testing-course-mishchuk/pull/73) |

---

## 3. Порівняння з PR від Dependabot (ЛР 9)

На момент виконання роботи Dependabot вже відкрив 4 PR:
- **PR #60:** `chore(deps): bump fastapi from 0.162.0 to 0.165.0 in /app`
- **PR #59:** `chore(deps): bump httpx from 0.28.1 to 0.29.0 in /app`
- **PR #58:** `chore(deps-dev): bump the dev-tools group in /app with 6 updates` (`httpx2`, `hypothesis`, `mutmut`, `pytest`, `ruff`, `schemathesis`)
- **PR #57:** `chore(deps): bump astral-sh/setup-uv from 10.3.3 to 10.4.0` (GitHub Actions)

**Відмінність від нашого PR #73:** Dependabot оновлює пакети лише в межах обмежень `pyproject.toml`, тому **пропустив** `python-multipart==0.0.22` (через жорстке закріплення `==`), тоді як наш PR #73 зняв це закріплення (`>=0.0.31` → `0.0.34`), усунув вразливості з ЛР 10 і водночас оновив усі Python-залежності одним узгодженим набором у `uv.lock`.
