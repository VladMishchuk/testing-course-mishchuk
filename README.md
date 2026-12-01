# Тестування та супровід програмного забезпечення — Наскрізний проєкт

- **Студент:** Міщук Владислав Михайлович, група **КНІТ-63М**
- **Навчальний застосунок:** «Система управління студентами» ([cs-f3-testing-labs](https://github.com/vitalii-cs-vnu/cs-f3-testing-labs)) — вебінтерфейс і REST API для обліку студентів, груп, дисциплін, оцінок за шкалою ECTS, стипендій і статусів із базою даних PostgreSQL.
- **Стек технологій:** Python 3.14, `uv`, `pytest`, `Ruff`, `Semgrep`, `pre-commit`, `gitleaks`, `mutmut`, `Hypothesis`, `Testcontainers` (PostgreSQL 18), `httpx`, `jsonschema`, `Schemathesis`, `pact-python`, `Playwright`, `k6`, `OWASP ZAP`, `axe-core`, `syrupy`, GitHub Actions.

---

## Перелік лабораторних робіт

| ЛР | Назва | Звіт | Тег | Статус |
|---|---|---|---:|---|
| **ЛР 1** | Аналіз вимог і ризиків навчального вебзастосунку | [docs/lab01/](docs/lab01/) | `lab01` | [x] |
| **ЛР 2** | Статичне тестування коду і контрольні точки якості | [docs/lab02/](docs/lab02/) · [PR #1](https://github.com/VladMishchuk/testing-course-mishchuk/pull/1) | `lab02` | [x] |
| **ЛР 3** | Проєктування тестових випадків | [docs/lab03/](docs/lab03/) | `lab03` | [x] |
| **ЛР 4** | Тест-план на основі ризиків, дослідницьке тестування і звіти про дефекти | [docs/lab04/](docs/lab04/) · [Issues (`bug`)](https://github.com/VladMishchuk/testing-course-mishchuk/issues?q=is%3Aissue+label%3Abug) | `lab04` | [x] |
| **ЛР 5** | Модульне тестування, TDD і тестові дублери | [docs/lab05/](docs/lab05/) · [PR #21 (TDD)](https://github.com/VladMishchuk/testing-course-mishchuk/pull/21) · [CI (`tests`)](https://github.com/VladMishchuk/testing-course-mishchuk/actions/runs/46311585873) | `lab05` | [x] |
| **ЛР 6** | Мутаційне тестування, тестування на основі властивостей і Testcontainers | [docs/lab06/](docs/lab06/) · [PR #29](https://github.com/VladMishchuk/testing-course-mishchuk/pull/29) · [CI (`tests`)](https://github.com/VladMishchuk/testing-course-mishchuk/actions/runs/46313644780) | `lab06` | [x] |
| **ЛР 7** | Автоматизоване тестування REST API. Контрактне тестування | [docs/lab07/](docs/lab07/) · [PR #38](https://github.com/VladMishchuk/testing-course-mishchuk/pull/38) · [CI (`tests`)](https://github.com/VladMishchuk/testing-course-mishchuk/actions/runs/46315117881) | `lab07` | [x] |
| **ЛР 8** | E2E-тестування з Playwright: Page Object, трасування, нестабільність | [docs/lab08/](docs/lab08/) · [PR #45](https://github.com/VladMishchuk/testing-course-mishchuk/pull/45) · [CI (`tests`)](https://github.com/VladMishchuk/testing-course-mishchuk/actions/runs/46514061569) | `lab08` | [x] |
| **ЛР 9** | Конвеєр CI: рівні тестів, звіти і контрольні точки якості | [docs/lab09/](docs/lab09/) · [PR #50](https://github.com/VladMishchuk/testing-course-mishchuk/pull/50) · [CI (`ci`)](https://github.com/VladMishchuk/testing-course-mishchuk/actions/runs/46520371544) | `lab09` | [x] |
| **ЛР 10** | Тестування безпеки, продуктивності та доступності | [docs/lab10/](docs/lab10/) · [PR #70](https://github.com/VladMishchuk/testing-course-mishchuk/pull/70) · [CI (`ci`)](https://github.com/VladMishchuk/testing-course-mishchuk/actions/runs/46524655160) · [CI (`security`)](https://github.com/VladMishchuk/testing-course-mishchuk/actions/runs/46524676505) · [Issues (`source: lab10`)](https://github.com/VladMishchuk/testing-course-mishchuk/issues?q=is%3Aissue+label%3A%22source%3A+lab10%22) | `lab10` | [x] |
| **ЛР 11** | Супровід: рефакторинг успадкованого модуля, оновлення залежностей, тести від ШІ | [docs/lab11/](docs/lab11/) · [PR #72 (рефакторинг)](https://github.com/VladMishchuk/testing-course-mishchuk/pull/72) · [PR #73 (залежності)](https://github.com/VladMishchuk/testing-course-mishchuk/pull/73) · [PR #76 (виправлення)](https://github.com/VladMishchuk/testing-course-mishchuk/pull/76) · [Issues (`source: lab11`)](https://github.com/VladMishchuk/testing-course-mishchuk/issues?q=is%3Aissue+label%3A%22source%3A+lab11%22) | `lab11` | [x] |

---

## Використання ШІ

У роботі над проєктом використовувався Gemini як довідкова база знань і консультант — для перевірки формулювань вимог, структурування документації та допомоги з оформленням тестових артефактів (зокрема для генерації тестових CSV-файлів у `docs/lab04/test-data/`, перевірки повноти реєстру ризиків у ЛР 4, довідки щодо API `unittest.mock` / `pytest-mock` і налаштування `coverage.py` в ЛР 5, довідки щодо API `mutmut`, `Hypothesis` і `Testcontainers` / `psycopg` `force_rollback=True` та оформлення звітів у `docs/lab06/` в ЛР 6, а також довідки щодо API `httpx`, `jsonschema`, `pact-python` v4, команд `Schemathesis` і оформлення звітів у `docs/lab07/` в ЛР 7, та довідки щодо API `pytest-playwright` (`expect`, локатори, обробка діалогів, трасування) і оформлення звітів у `docs/lab08/` в ЛР 8, довідки щодо синтаксису GitHub Actions, `coverage combine`, `diff-cover` і `dependabot.yml` та оформлення звітів у `docs/lab09/` в ЛР 9, а також розбору описів CVE (`pip-audit`), правил OWASP ZAP, синтаксису `k6`, правил `axe-core` / WCAG 2.2 AA та оформлення звітів у `docs/lab10/` в ЛР 10; рішення про сортування знахідок безпеки, серйозність дефектів, тести Р-27 і висновок щодо випуску прийняті самостійно, а також у ЛР 11 — для генерування двох наборів тестів у завданні 6 (`Gemini 4 Hydrogen (Medium)`, 2026-12-01, промпти «за кодом» і «за специфікацією» без секретів і реальних даних, результати збережено у `app/tests/lab11/ai/` і повністю задокументовано в `docs/lab11/02-ai-tests.md` з аналізом покриття, `mutmut` і рецензуванням кожного тесту)).
