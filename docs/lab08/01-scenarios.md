# Звіт про E2E-тестування вебінтерфейсу (Р-25)

Усі наскрізні тести розміщено в [app/tests/lab08/test_ui.py](../../app/tests/lab08/test_ui.py) з використанням патерну Page Object ([app/tests/lab08/pages/](../../app/tests/lab08/pages/)).

## 1. Покриття сценаріїв Р-25

| Правило Р-25 | Роль | Тест | Результат |
|---|---|---|---|
| Вхід: невідомий токен (`alert` «Невідомий токен», форма лишається) | Анонім | `test_ui.py::test_login_unknown_token_shows_error` | пройдено |
| Вхід і вихід: відображення ролі («Адміністратор», «Викладач», «Студент») та повернення кнопкою «Вийти» | Усі ролі | `test_ui.py::test_login_shows_role_and_logout_returns_to_login` | пройдено |
| Студент бачить лише власну картку без кнопки «До списку» і без форми оцінок | Студент | `test_ui.py::test_student_sees_only_own_card_without_back_button` | пройдено |
| Список студентів: видимість форми додавання та кнопок «Видалити» | Адміністратор | `test_ui.py::test_admin_sees_list_add_form_and_delete_buttons` | пройдено |
| Список студентів: приховані форма додавання та кнопки «Видалити» | Викладач | `test_ui.py::test_teacher_sees_list_without_add_or_delete` | пройдено |
| Середній бал без оцінок (`-`) | Адміністратор | `test_ui.py::test_student_without_grades_has_dash` | пройдено |
| Середній бал у таблиці: одна цифра після коми (`92,5`, `82,0`) | Адміністратор | `test_ui.py::test_student_average_in_table_has_one_decimal_place` | дефект [#39](https://github.com/VladMishchuk/testing-course-mishchuk/issues/39) (`xfail`) |
| Пошук за частиною прізвища | Адміністратор | `test_ui.py::test_search_by_partial_last_name` | пройдено |
| Пошук без урахування регістру | Викладач | `test_ui.py::test_search_is_case_insensitive` | дефект [#40](https://github.com/VladMishchuk/testing-course-mishchuk/issues/40) (`xfail`) |
| Пошук: нікого не знайдено («Нікого не знайдено») | Адміністратор | `test_ui.py::test_search_no_results_shows_empty_message` | пройдено |
| Додавання студента: успіх, статус, очищення полів, «Усього» +1 | Адміністратор | `test_ui.py::test_add_student_success` | пройдено |
| Додавання: дублікат email (без урахування регістру) — поля лишаються | Адміністратор | `test_ui.py::test_add_student_duplicate_email_case_insensitive_preserves_inputs` | дефект [#41](https://github.com/VladMishchuk/testing-course-mishchuk/issues/41) (`xfail`) |
| Додавання: інші помилки даних — поля лишаються | Адміністратор | `test_ui.py::test_add_student_invalid_data_preserves_inputs` | дефект [#41](https://github.com/VladMishchuk/testing-course-mishchuk/issues/41) (`xfail`) |
| Видалення: підтвердження «OK» — рядок зникає, «Усього» -1 | Адміністратор | `test_ui.py::test_delete_student_confirm_ok_updates_list_and_total` | дефект [#42](https://github.com/VladMishchuk/testing-course-mishchuk/issues/42) (`xfail`) |
| Видалення: «Скасувати» — нічого не змінюється, `DELETE` не надсилається | Адміністратор | `test_ui.py::test_delete_student_confirm_cancel_does_not_send_request` | дефект [#43](https://github.com/VladMishchuk/testing-course-mishchuk/issues/43) (`xfail`) |
| Картка студента: ПІБ, середній бал, оцінки, повернення «До списку» | Адміністратор | `test_ui.py::test_open_student_card_and_back` | пройдено |
| Нова оцінка: валідна оцінка, ECTS, середній бал, бали поза 0–100 | Викладач | `test_ui.py::test_teacher_adds_grade_and_invalid_score` | пройдено |
| Актуальність списку після повернення з картки («До списку») | Викладач | `test_ui.py::test_list_updates_after_returning_from_card` | дефект [#44](https://github.com/VladMishchuk/testing-course-mishchuk/issues/44) (`xfail`) |

## 2. Час виконання E2E-набору з `xfail` у CI

7 тестів у `test_ui.py` позначені `@pytest.mark.xfail(strict=True, ...)` через відомі дефекти інтерфейсу. Кожен із цих тестів використовує `expect(...)` з тайм-аутом за замовчуванням 5 секунд (`5000 ms`), тому при перевірці очікуваного дефекту Playwright чекає повні 5 секунд перед тим, як зафіксувати падіння (~35 секунд додаткового очікування на 7 тестів).

**Як скоротити час виконання набору:**
- передавати менший `timeout` безпосередньо у `expect(...).to_have_text(..., timeout=1000)` для `xfail`-перевірок відомих дефектів, або
- задавати глобальний менший тайм-аут `expect` через фікстуру/конфігурацію для тестів із `xfail`, або
- винести E2E-тести в окреме паралельне завдання CI (`e2e`), щоб вони не затримували швидкі модульні й API-тести.
