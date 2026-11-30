# Перевірка контрольних точок (ЛР 9)

Для перевірки надійності контрольних точок конвеєра було створено 5 тимчасових чернеток запитів на злиття (draft PR) від актуального `main`. Після фіксації результатів усі 5 PR закрито без злиття, а тимчасові гілки видалено.

## Результати сценаріїв порушень

| № | Що змінено | Червоне завдання | Через скільки хвилин | Що бачить автор | Злиття заблоковано | Запит на злиття |
|---|---|---|---:|---|---|---|
| 1 | Невикористаний імпорт `os` у `grades.py` (`gate/unused-import`) | `lint` (та `ci-ok`) | 0,3 хв (20 с) | Анотація `F401` у файлі змін; тестові завдання пропущені (`skipping`) | так | [#51](https://github.com/VladMishchuk/testing-course-mishchuk/pull/51) |
| 2 | `subprocess.run(f"cp {path} {path}.bak", shell=True)` у `grades.py` (`gate/sast-shell`) | `sast` і `lint` (та `ci-ok`) | 0,3 хв (19 с) | Помилка Semgrep (правило `shell-command-from-fstring` і `p/python`) та Ruff `S602`; тести пропущені | так | [#52](https://github.com/VladMishchuk/testing-course-mishchuk/pull/52) |
| 3 | Неправильне очікуване значення `assert report.graded == 999` у `test_course_report.py` (`gate/unit-fail`) | `unit (3.12)`, `unit (3.14)` (та `ci-ok`) | 1,9 хв (112 с) | Таблиця підсумку тестів з переліком відмов (`AssertionError`); `coverage` пропущено | так | [#55](https://github.com/VladMishchuk/testing-course-mishchuk/pull/55) |
| 6 | Помилка в назві позначки `@pytest.mark.intgration` у `test_course_report.py` (`gate/bad-marker`) | `unit (3.12)`, `unit (3.14)`, `integration`, `e2e` (та `ci-ok`) | 0,9 хв (51 с) | Помилка збирання в усіх тестових завданнях: `'intgration' not found in markers` (`--strict-markers`) | так | [#53](https://github.com/VladMishchuk/testing-course-mishchuk/pull/53) |
| 7 | Нова функція `report_summary_line` у `course_report.py` без тестів (`gate/uncovered-func`) | `coverage` (та `ci-ok`) | 2,4 хв (146 с) | Усі тести і лінтери зелені, загальний поріг 85 % пройдено, але `diff-cover` нижче 90 % | так | [#54](https://github.com/VladMishchuk/testing-course-mishchuk/pull/54) |

## Висновки

- Усі 5 перевірених сценаріїв успішно заблокували злиття через єдину обов’язкову перевірку `ci-ok` у ruleset `protect-main`.
- Сценарій 1 і 2 зупиняються за ~20 секунд без запуску важких рівнів тестів (економія хвилин ранерів).
- Сценарій 6 підтвердив доцільність `--strict-markers`: одруківка в маркері блокує злиття одразу на етапі колекції тестів, а не призводить до тихого пропуску тесту.
- Сценарій 7 підтвердив, що `diff-cover >= 90%` закриває «сліпу зону» загального порогу покриття, не пропускаючи непокритий новий код.
