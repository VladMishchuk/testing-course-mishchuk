# Розбір знахідок SAST і власних правил

> **Примітка щодо середовища:** на Windows Semgrep не має нативної підтримки, тому локально для перевірки безпеки використано правила Ruff групи `S` (Bandit), а Semgrep (`--config p/python --config rules/`) запущено в завданні `sast` конвеєра GitHub Actions.

## Знахідки SAST

| № | Інструмент і правило | Місце | Статус | Обґрунтування і дії |
|---|---|---|---|---|
| 1 | `Ruff S105` | `report.py:19`, `SMTP_PASSWORD` | Справжня вразливість | Захардкоджений пароль у коді потрапляє в історію Git (CWE-798). Перенести у змінну середовища (`os.environ["SMTP_PASSWORD"]`), а скомпрометований пароль змінити. |
| 2 | `Ruff S602`, `Semgrep shell-command-from-fstring` | `report.py:79–80`, `export_pdf` | Справжня вразливість | Виклик `subprocess.run(f"soffice ... {path}", shell=True)` дозволяє ін'єкцію команд оболонки (CWE-78) через назву дисципліни. Передавати список аргументів без `shell=True`. |
| 3 | `Ruff S110` | `report.py:84–85`, `export_pdf` | Справжня вразливість | `except Exception: pass` мовчки приховує будь-які помилки генерації PDF (CWE-391). Перехоплювати конкретні винятки, логувати й повідомляти користувача. |
| 4 | `Ruff S311` | `api.py:102` (на `main`), `slow_network` | Хибне спрацювання | `random.uniform(0, delay)` використовується для штучної затримки відповідей у тестовому middleware, а не для криптографії. Придушено точково `# noqa: S311`. |
| 5 | `Ruff S101` | `tests/**` (на `main`, 58 місць) | Хибне спрацювання | `assert` у `pytest` є стандартним механізмом перевірок, а не кодом у продакшні. Придушено через `per-file-ignores` для `tests/**`. |

---

## Правило `input-to-shell` (аналіз забруднених даних)

- **Результат:** правило **не спрацювало** (хибнонегативний результат).
- **Шлях забруднених даних:**
  1. **Джерело (Source):** `course = input("Дисципліна: ").strip()` у `app/src/student_portal/cli.py:69`.
  2. **Поширення:** `course` передається в `export_csv(rows, f"{group.name}-{course}")` (`cli.py:71`), яка повертає `path = REPORTS_DIR / f"{name}.csv"` (`report.py:66`), а далі `path` передається в `export_pdf(path)` (`cli.py:74`).
  3. **Стік (Sink):** `subprocess.run(f"soffice --headless --convert-to pdf --outdir {REPORTS_DIR} {path}", shell=True, check=True)` у `app/src/student_portal/report.py:79–80`.
  4. **Санітизатор:** відсутній.
- **Пояснення:** базовий taint-аналіз Semgrep є **внутрішньопроцедурним** (intraprocedural) — він відстежує потік даних лише в межах однієї функції. Оскільки `input()` викликається в `cli.run()`, а `subprocess.run()` — у `report.export_pdf()` після проміжного виклику `export_csv()`, аналізатор не бачить зв'язку між джерелом і стоком.

---

## Власне правило `shell-command-from-fstring`

```yaml
rules:
  - id: shell-command-from-fstring
    mode: search
    languages: [python]
    severity: ERROR
    message: >-
      Виклик subprocess.$FUNC з shell=True та f-рядком створює ризик ін'єкції
      команд оболонки (CWE-78). Передавайте список аргументів без shell=True.
    patterns:
      - pattern-either:
          - pattern: subprocess.$FUNC(f"...", ..., shell=True, ...)
          - pattern: subprocess.$FUNC(..., args=f"...", ..., shell=True, ...)
```

- **На `main`:** 0 знахідок (у поточній версії на `main` модуль `subprocess` не використовується; завдання `sast` у CI зелене).
- **На `feature/group-report` (`review-preview`):** спрацьовує на `app/src/student_portal/report.py:79–80` у функції `export_pdf`, виявляючи небезпечний виклик `subprocess.run(f"...", shell=True)`.
