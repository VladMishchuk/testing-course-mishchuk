# Звіт про тестування за схемою OpenAPI (Schemathesis)

## 1. Команди запуску

```bash
uv run student-portal-api
uv run schemathesis run http://127.0.0.1:8000/openapi.json -H "Authorization: Bearer admin-token" --max-examples 50
uv run schemathesis run http://127.0.0.1:8000/openapi.json -H "Authorization: Bearer teacher-token" --max-examples 50
```

- Прогін з `admin-token`: **742** тестові випадки, **8** унікальних відмов (`ST103`, `ST202`, `ST204`, `ST205`), **1** попередження (`POST /api/grades` — `403 Forbidden` для адміністратора).
- Прогін з `teacher-token`: **1086** тестових випадків, **7** унікальних відмов (`ST103`, `ST202`, `ST204`, `ST205`), **2** попередження (`POST /api/students`, `DELETE /api/students/{student_id}`, `POST /api/students/import` — `403 Forbidden`; 4 операції з `{student_id}` — `404 Not Found` через неможливість створити студента з роллю викладача).

## 2. Класифікація знахідок Schemathesis

| Код перевірки | Запит | Що сталося | Класифікація | Дія |
|---|---|---|---|---|
| `ST205` | `OPTIONS /api/students`, `OPTIONS /api/students/{student_id}` | Заголовок `Allow: GET` не містить інших документованих методів (`POST`, `PUT`, `DELETE`) | особливість фреймворку | Starlette/FastAPI без увімкненого `CORSMiddleware` не формує повний `Allow` для `OPTIONS`; дефектом Р-23 не є |
| `ST103` | `POST /api/students`, `POST /api/grades`, `PUT /api/students/{student_id}` | Отримано `400 Bad Request` (`There was an error parsing the body`) при передачі невалідних байтів замість JSON; код `400` не описано у відповідях операцій | особливість фреймворку | Starlette повертає `400` на синтаксично некоректний JSON ще до валідації Pydantic (`422`), не додаючи `400` до OpenAPI |
| `ST204` | `PUT /api/students/import` | Запит до незадекларованого методу `PUT` на `/api/students/import` повернув `422` замість `405 Method Not Allowed` | особливість фреймворку / маршрутизації | Маршрут `/api/students/{student_id}` (який має `PUT`) перехоплює сегмент `"import"` як `student_id: int` і падає на парсингу `int` з `422` |
| `ST202` | `POST /api/students/import` | Порожній або випадково згенерований `multipart/form-data` файл повернув `400` (`заголовок має бути: ...`) | особливість генератора даних | Schemathesis генерує довільний вміст файлу без знання формату CSV за Р-19; відповідь `400` очікувана за специфікацією |
| `ST202` | `POST /api/students`, `PUT /api/students/{student_id}` | Email виду `wfp@pmrg.test` (домен `.test`) відхилено з `422` (`special-use or reserved name`) | невідповідність схеми OpenAPI | OpenAPI містить `format: email` без обмеження на зарезервовані TLD (`.test`), тоді як `pydantic[email]` (`email-validator`) їх відхиляє |
| Попередження `403` | `POST /api/grades` (`admin`), `POST/DELETE /api/students` (`teacher`) | Операція повертала лише `403 Forbidden` | наслідок налаштування запуску | Очікувана поведінка рольової моделі Р-23: у токена ролі немає прав на ці ендпоїнти |

## 3. Порівняння `/openapi.json` зі специфікацією Р-23

1. **Зайве поле `rank` у `StudentOut`**: у `/openapi.json` схема `StudentOut` містить властивість `rank`, якої немає в Р-23 (дефект #30).
2. **Мінімальний бал `GradeIn.score`**: у `/openapi.json` для `score` вказано `minimum: 1` замість `minimum: 0` за Р-23/Р-04 (дефект #33).
3. **Недосяжний статус `409` у `PUT /api/students/{student_id}`**: у `/openapi.json` задекларовано `409`, хоча код `update_student` не перевіряє унікальність email (дефект #31).

## 4. Чому Schemathesis не виявляє розбіжностей між кодом і Р-23

FastAPI генерує `/openapi.json` автоматично з того самого Python-коду (`StudentOut`, `GradeIn`, декоратори маршрутів). Тому будь-яка помилка в коді (`rank` у `StudentOut`, `ge=1` у `GradeIn`, дозвіл для `teacher` у `PUT`) дзеркально потрапляє у схему OpenAPI, і Schemathesis вважає таку поведінку «відповідною специфікації». Щоб знаходити розбіжності зі специфікацією Р-23, потрібна незалежна еталонна схема або ручні/параметризовані тести за Р-23.
