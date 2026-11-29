# Інтеграційні тести PostgreSQL (`Testcontainers`) — вимога Р-22

## Архітектура фікстур (`app/tests/lab06/conftest.py`)

- **`database_url` (`scope="session"`):** запускає контейнер `postgres:18-alpine` **один раз на всю тестову сесію**. Це уникає накладних витрат на повторний старт PostgreSQL для кожного тесту (який триває секунди), зберігаючи чисте середовище.
- **`repository` (область дії за замовчуванням — `function`):** відкриває з'єднання `psycopg.connect(database_url)`, створює транзакцію з `connection.transaction(force_rollback=True)`, викликає `create_schema()` і передає репозиторій у тест. Після завершення тесту транзакція гарантовано відкочується, тому тести повністю ізольовані один від одного. Блоки `with self.connection.transaction():` усередині методів репозиторію працюють як точки збереження (savepoints) цієї транзакції.

## Інтеграційні тести за специфікацією (`test_repository_pg.py`)

| Пункт Р-22 | Тест | Результат | Issue | Чи знайшов би тест на фейку бази даних і чому |
|---|---|---|---|---|
| `create_schema()` ідемпотентний | `test_create_schema_is_idempotent` | passed | — | Ні: фейк у пам'яті не виконує DDL-запитів `CREATE TABLE IF NOT EXISTS` і не перевіряє реальну схему PostgreSQL |
| `add` + `get`: збереження полів і сортування оцінок за датою | `test_add_and_get_preserves_fields_and_sorts_grades_by_date` | passed | — | Частково: фейк перевірив би рівність полів, але не серіалізацію `Enum`/`DATE` та `ORDER BY graded_on, id` у SQL |
| `add` при дублі `id`: `DuplicateStudentError` і збереження працездатності | `test_add_duplicate_id_raises_and_keeps_repository_usable` | xfailed | [#25](https://github.com/VladMishchuk/testing-course-mishchuk/issues/25) | Частково / **ні для стану транзакції**: фейк міг би перевірити тип винятку, але не виявив би перехід PostgreSQL-транзакції у стан `InFailedSqlTransaction` через відсутність savepoint |
| `get` для неіснуючого студента | `test_get_unknown_student_raises_not_found` | passed | — | Так, якщо фейк реалізує той самий контракт `StudentNotFoundError` |
| `add_grade` додає оцінку існуючому студенту | `test_add_grade_appends_to_existing_student` | passed | — | Так, але не перевіряє зовнішній ключ `REFERENCES student(id)` |
| `add_grade` для неіснуючого студента | `test_add_grade_unknown_student_raises_and_keeps_usable` | passed | — | Частково: фейк не перевіряє перехоплення `ForeignKeyViolation` і роботу savepoint |
| `find`: пошук без урахування регістру (зокрема кирилиця) | `test_find_ignores_case_of_cyrillic` | xfailed | [#26](https://github.com/VladMishchuk/testing-course-mishchuk/issues/26) | **Ні**: фейк на Python із `.lower()` або SQLite (який у `LIKE` не підтримує Unicode-регістр для кирилиці так само, як PostgreSQL `ILIKE`) не виявив би використання чутливого до регістру `LIKE` |
| `find`: ігнорування пробілів на початку та в кінці | `test_find_trims_leading_and_trailing_spaces` | passed | — | Так, якщо фейк викликає `.strip()` |
| `find`: буквальний пошук `%` і `_` | `test_find_treats_like_wildcards_literally` | xfailed | [#27](https://github.com/VladMishchuk/testing-course-mishchuk/issues/27) | **Ні**: у Python оператор `in` не трактує `%` та `_` як wildcards, тому тест на фейку не виявив би відсутність екранування у SQL `LIKE` |
| `find`: порожній запит повертає всіх | `test_find_empty_query_returns_all_students` | passed | — | Так, але не перевіряє SQL-формування `%%` |
| `find`: сортування однакових прізвищ за ім'ям | `test_find_orders_identical_last_names_by_first_name` | passed | — | Так, але не перевіряє `ORDER BY` у SQL |
| `find`: сортування за українською абеткою (`Ґ`, `Є`, `І`, `Ї`) | `test_find_orders_by_ukrainian_alphabet` | xfailed | [#28](https://github.com/VladMishchuk/testing-course-mishchuk/issues/28) | **Ні**: сортування у Python чи SQLite не залежить від локалі/колації контейнера PostgreSQL (`postgres:18-alpine`) |

## Властивість на справжній БД (`test_repository_properties.py`)

У тесті `test_student_survives_round_trip` перевірено зворотне перетворення (`get(student.id) == student` для довільних студентів із попередньо відсортованими за датою оцінками):

- Кожен приклад Hypothesis обгорнуто у `with repository.connection.transaction(force_rollback=True):`, тому стан бази даних відкочується після кожного згенерованого студента; лише після цього для тесту вимкнено `HealthCheck.function_scoped_fixture` та `deadline=None`.
- **Обмеження стратегії (`PG_TEXT` та діапазон `id`):** стандартні стратегії `st.text()` і `st.integers()` генерують рядки з NUL-байтом `\x00` (який PostgreSQL відхиляє у типі `TEXT`) та цілі числа поза межами 32-бітного `INTEGER` (`-2^31..2^31-1`). Специфікація Р-22 не регламентує NUL-байти в іменах і межі `id`, тому це **обмеження стратегії / домену даних**, яке зафіксовано в `PG_TEXT` (без `\x00` та сурогатів) та `id` у межах `1..2_000_000_000`.
