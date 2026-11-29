# Звіт про автоматизоване тестування REST API (Р-23)

## 1. Покриття запитів Р-23

| Запит Р-23 | Що перевірено (класи, межі, ролі) | Тести | Результат |
|---|---|---|---|
| `GET /api/students` | Відповідь за схемою `STUDENT_SCHEMA` (`additionalProperties: false`); фільтр `group` (`КН-11` і невідома `КН-99` → `[]`); ролі `None`, `unknown`, `admin`, `teacher`, `student-1` | `test_students_api.py::test_list_students_matches_schema`, `test_list_students_filter_by_existing_group`, `test_list_students_filter_by_unknown_group_returns_empty`; `test_access.py::test_access_control` | пройдено (фільтр, ролі); дефект #30 (`rank` у схемі) |
| `POST /api/students` | `201`, `Location: /api/students/{id}`, кругова перевірка `GET`, `average: null`, ігнорування невідомих полів; довжина `first_name`/`last_name` (`0`, `1`, `50`, `51`), невалідний `email`, `null`, відсутнє поле; дублікат `email` без урахування регістру (`409`); ролі | `test_students_api.py::test_create_student_*`; `test_access.py::test_access_control` | пройдено (створення, межі, `409`, ролі); дефект #30 (`rank` у схемі) |
| `GET /api/students/{id}` | Схема `STUDENT_SCHEMA`; середній бал Коваль Олени (`92.5`); неіснуючий `id` (`404`); ролі включно з BOLA/IDOR (`student-1` → `1` (`200`), `2` (`403`), `999999` (`403`)) | `test_students_api.py::test_get_student_matches_schema`, `test_koval_olena_average_from_seed_data`, `test_get_nonexistent_student_404`; `test_access.py::test_access_control` | пройдено (дані, `404`, BOLA, порядок `403→404`); дефект #30 (`rank` у схемі) |
| `PUT /api/students/{id}` | Зміна даних і збереження в `GET`; збереження зі своїм `email` (`200`); дублікат чужого `email` у іншому регістрі (`409`); неіснуючий `id` (`404`); ролі | `test_students_api.py::test_update_student_*`, `test_update_nonexistent_student_404`; `test_access.py::test_access_control` | дефект #31 (не перевіряє дубль `email` → `200` замість `409`); дефект #34 (`teacher` має доступ → `200` замість `403`) |
| `DELETE /api/students/{id}` | `204` без тіла та подальший `GET` → `404`; неіснуючий `id` (`404`); ролі | `test_students_api.py::test_delete_student_returns_204_and_removes_resource`, `test_delete_nonexistent_student_404`; `test_access.py::test_access_control` | дефект #32 (повертає `204` замість `404` для неіснуючого `id`) |
| `POST /api/grades` | Межі `score` (`-1`, `0`, `1`, `100`, `101`) і пороги ECTS (`59/60`, `66/67`, `74/75`, `81/82`, `89/90`); схема `GRADE_SCHEMA`; `float`, `null`, порожній `course`, неіснуючий студент (`404`); оновлення `average`; ролі | `test_grades_api.py::test_add_grade_*`, `test_add_two_grades_updates_average_and_lists_in_order`; `test_access.py::test_access_control` | пройдено (межі `1..100`, ECTS, побічні дії, ролі); дефект #33 (`score=0` → `422` замість `201`) |
| `GET /api/students/{id}/grades` | Порядок виставлення, літери ECTS і схема `GRADE_SCHEMA`; ролі включно з BOLA/IDOR (`student-1` → `1` (`200`), `2` (`403`), `999999` (`403`)) | `test_grades_api.py::test_add_two_grades_updates_average_and_lists_in_order`; `test_access.py::test_access_control` | дефект #35 (`student-1` читає чужі оцінки `200` замість `403` та отримує `404` замість `403` для `999999`) |

## 2. Таблиця контролю доступу (`роль × запит → очікуваний код`)

| Запит | Без токена | Невідомий токен | `admin-token` | `teacher-token` | `student-1-token` (свої дані) | `student-1-token` (чужі / неіснує) |
|---|---:|---:|---:|---:|---:|---:|
| `GET /api/students` | `401` | `401` | `200` | `200` | `403` | — |
| `POST /api/students` | `401` | `401` | `201` | `403` | `403` | — |
| `GET /api/students/{id}` | `401` | `401` | `200` | `200` | `200` (`id=1`) | `403` (`id=2`), `403` (`id=999999`) |
| `PUT /api/students/{id}` | `401` | `401` | `200` | `403` (**дефект #34**: `200`) | `403` (`id=1`) | `403` (`id=2`) |
| `DELETE /api/students/{id}` | `401` | `401` | `204` | `403` | `403` (`id=1`) | `403` (`id=2`) |
| `POST /api/grades` | `401` | `401` | `403` | `201` | `403` (`id=1`) | `403` (`id=2`) |
| `GET /api/students/{id}/grades` | `401` | `401` | `200` | `200` | `200` (`id=1`) | `403` (**дефект #35**: `200` для `id=2`, `404` для `999999`) |

> Усі мутуючі запити матриці (`PUT`, `DELETE`, `POST /api/grades`) спрямовуються на щойно створеного студента (`{cid}`), тому навіть при спрацьовуванні дефекту #34 дані з `data/group.json` не псуються.
