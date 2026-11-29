# Мутаційний аналіз (`mutmut`)

**Підсумок:** базова лінія — вбито **31 з 33 (93.9 %)**, після роботи — вбито **33 з 33 (100.0 %)**, еквівалентних — **0**.

Аналіз виконано за допомогою `mutmut 3.8` на Linux-ранері GitHub Actions (`ubuntu-latest`) для модулів `corrections.py` (Р-08), `scholarship.py` (Р-17) та `retake.py` (Р-21) з набором тестів `tests/lab05` (базова лінія) та `tests/lab05` + `tests/lab06/test_mutants.py` (повторний запуск).

## Живі мутанти базової лінії

| Мутант | Зміна | Чому вижив | Рішення |
|---|---|---|---|
| `student_portal.corrections.x_correct_grade__mutmut_7` | `deadline = grade.graded_on + timedelta(days=CORRECTION_DAYS)` → `grade.graded_on - timedelta(days=CORRECTION_DAYS)` | Тести `tests/lab05` перевіряли лише тип винятку `CorrectionPeriodError`, не перевіряючи дату дедлайну в тексті повідомлення | Додано тест `test_late_correction_error_includes_formatted_deadline` у [`app/tests/lab06/test_mutants.py`](../../app/tests/lab06/test_mutants.py), який перевіряє наявність `"15.10.2026"` у повідомленні |
| `student_portal.corrections.x_correct_grade__mutmut_9` | `raise CorrectionPeriodError(f"виправити оцінку можна до {deadline:%d.%m.%Y} включно")` → `raise CorrectionPeriodError(None)` | Тести `tests/lab05` не перевіряли текст повідомлення винятку | У тесті `test_late_correction_error_includes_formatted_deadline` додано перевірку повного тексту `"виправити оцінку можна до 15.10.2026 включно"` |

Усі мутанти модулів `scholarship.py` (6/6) та `retake.py` (14/14) були вбиті ще тестами ЛР 5. Після додавання `tests/lab06/test_mutants.py` до `pytest_add_cli_args_test_selection` у `app/pyproject.toml` повторний запуск показав **33 з 33 (100.0 %)** убитих мутантів.

## Спостереження щодо мутанта умови `elapsed >= CORRECTION_DAYS` (завдання 2.5)

Мутант `student_portal.corrections.x_correct_grade__mutmut_5` замінює умову `if elapsed >= CORRECTION_DAYS:` на `if elapsed > CORRECTION_DAYS:`, що фактично збігається з виправленням відомого дефекту [#5](https://github.com/VladMishchuk/testing-course-mishchuk/issues/5) (виправлення оцінки на 14-й день має бути дозволеним).

- **Хто його вбив і чому:** мутанта вбив тест `test_correct_grade_boundary_values[ТВ-BVA-08]` у [`app/tests/lab05/test_lab03_cases.py`](../../app/tests/lab05/test_lab03_cases.py), який перевіряє `days=14` з очікуваним результатом `75` і позначений `@pytest.mark.xfail(strict=True, reason="відомий дефект #5")`. На мутованому коді `correct_grade` приймає 14-й день і тест несподівано проходить (`XPASS`). Через `strict=True` pytest трактує `XPASS` як відмову тесту, і `mutmut` зараховує мутанта як убитого.
- **Що сталося б без `strict=True`:** якби тест було позначено `xfail` без `strict=True`, `XPASS` вважався б успішним проходженням тесту, і мутант `mutmut_5` **вижив би**.
