# Дослідження нестабільності (Flakiness) E2E-тестів

Експеримент виконано в [app/tests/lab08/test_flaky.py](../../app/tests/lab08/test_flaky.py): два параметризовані тести по 20 повторів сценарію додавання студента — наївний (`assert students.message.text_content() == ...` одразу після кліку) та з очікуванням (`expect(students.message).to_have_text(...)`).

## 1. Результати експерименту

| Тест | `PORTAL_MAX_DELAY` | Впало з 20 | Причина | Як виправлено |
|---|---:|---:|---|---|
| `test_naive_text_right_after_click` | `0` | **1** (`attempt=15`) | Гонка даних (race condition): `click()` повертається одразу після відправлення форми, а асинхронний `fetch("POST /api/students")` і оновлення DOM (`#message`) інколи не встигають завершитися до миттєвого читання `text_content()` | Замінено на `expect(students.message).to_have_text(...)` |
| `test_web_first_assertion` | `0` | **0** | Web-first assertion повторює перевірку DOM, доки текст не з'явиться або не сплине тайм-аут | — |
| `test_naive_text_right_after_click` | `0.3` | **20** | Через затримку відповіді API (до 0.3 с) `text_content()` щоразу читає порожній рядок `""` до завершення `fetch` | Замінено на `expect(students.message).to_have_text(...)` |
| `test_web_first_assertion` | `0.3` | **0** | Автоматичне опитування (auto-retrying) Playwright чекає завершення запиту й оновлення DOM | — |

> У CI наївний тест `test_naive_text_right_after_click` пропускається без змінної середовища `FLAKY_DEMO=1`, щоб не спричиняти хибних падінь конвеєра.

## 2. Перевірка стабільності основного набору (`test_ui.py`)

Весь набір [app/tests/lab08/test_ui.py](../../app/tests/lab08/test_ui.py) запущено тричі зі штучною затримкою мережі `PORTAL_MAX_DELAY=0.3`:

| Запуск | Результат | Відмінності |
|---|---|---|
| 1 | `13 passed, 7 xfailed` (67.12 s) | — |
| 2 | `13 passed, 7 xfailed` (65.95 s) | Немає |
| 3 | `13 passed, 7 xfailed` (63.54 s) | Немає |

Усі 3 запуски дали ідентичний результат завдяки дотриманню двох правил:
1. **Очікування завантаження даних** у `StudentsPage.wait_loaded()` (`expect(self.total).to_have_text(re.compile(r"Усього: \d+"))`) та `StudentCard.wait_loaded()` (`expect(self.name).not_to_be_empty()`) перед будь-якими підрахунками чи діями.
2. **Позитивна ознака відсутності дії**: у тесті скасування видалення (`test_delete_student_confirm_cancel_does_not_send_request`) перевіряється не лише видимість рядка, а й перехоплення мережевих запитів (`page.on("request", ...)`), що гарантує відсутність запиту `DELETE` навіть за асинхронної затримки.
