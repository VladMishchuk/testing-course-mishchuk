# Переходи станів (Р-18)

**Методи:** `student.change_status(event)` та `student.add_grade(grade)` (`student_portal.status`, `student_portal.people`).

## Діаграма переходів станів

```mermaid
stateDiagram-v2
    [*] --> Навчається
    Навчається --> Навчається: виставити оцінку
    Навчається --> Академвідпустка: надати академвідпустку
    Академвідпустка --> Навчається: повернути з академвідпустки
    Навчається --> Відрахований: відрахувати
    Академвідпустка --> Відрахований: відрахувати
    Відрахований --> Навчається: поновити
    Навчається --> Випускник: випустити [немає оцінок Fx]
    Випускник --> [*]
```

---

## Таблиця станів

Усі стани (4) × усі події (6, разом із виставленням оцінки) = **24 переходи**:
- **Допустимих переходів:** **7**
- **Недопустимих переходів:** **17** (позначені `-`)

| Стан \ подія | надати академвідпустку (`TAKE_LEAVE`) | повернути з академвідпустки (`RETURN`) | відрахувати (`EXPEL`) | поновити (`REINSTATE`) | випустити (`GRADUATE`) | виставити оцінку (`add_grade`) |
|---|---|---|---|---|---|---|
| **Навчається** (`ACTIVE`) | Академвідпустка | - | Відрахований | - | Випускник `[немає Fx]` | Навчається |
| **Академвідпустка** (`ON_LEAVE`) | - | Навчається | Відрахований | - | - | - |
| **Відрахований** (`EXPELLED`) | - | - | - | Навчається | - | - |
| **Випускник** (`GRADUATED`) | - | - | - | - | - | - |

---

## Тестові випадки

Для `ТВ-ST-01` та `ТВ-ST-02` передумова створюється в початковому стані `ACTIVE`; для `ТВ-ST-03`–`ТВ-ST-19` потрібний початковий стан задається безпосередньо в конструкторі `Student(..., [Grade('DB', 80)], status=...)`.

| ID | Покриває | Передумова | Кроки | Очікуваний результат | Фактичний результат | Статус |
|---|---|---|---|---|---|---|
| ТВ-ST-01 | Усі 7 допустимих переходів (0-switch, 1 послідовність) і всі 4 стани | Новий студент `Student(1, "Олена", "Коваль")`, статус `ACTIVE` | 1. `add_grade(Grade('Python', 85))`<br>2. `change_status(Event.TAKE_LEAVE)`<br>3. `change_status(Event.RETURN)`<br>4. `change_status(Event.EXPEL)`<br>5. `change_status(Event.REINSTATE)`<br>6. `change_status(Event.TAKE_LEAVE)`<br>7. `change_status(Event.EXPEL)`<br>8. `change_status(Event.REINSTATE)`<br>9. `change_status(Event.GRADUATE)` | 1. `ACTIVE`<br>2. `ON_LEAVE`<br>3. `ACTIVE`<br>4. `EXPELLED`<br>5. `ACTIVE`<br>6. `ON_LEAVE`<br>7. `EXPELLED`<br>8. `ACTIVE`<br>9. `GRADUATED` | 1. `Status.ACTIVE`<br>2. `Status.ON_LEAVE`<br>3. `Status.ACTIVE`<br>4. `Status.EXPELLED`<br>5. `Status.ACTIVE`<br>6. `Status.ON_LEAVE`<br>7. `Status.EXPELLED`<br>8. `Status.ACTIVE`<br>9. `Status.GRADUATED` | Пройдено |
| ТВ-ST-02 | Умова переходу хибна (`Навчається` + `випустити` з оцінкою Fx) | `Student(2, "Андрій", "Мельник", [Grade('Python', 50)])`, статус `ACTIVE` | `change_status(Event.GRADUATE)`, потім `status` і `grades` | `InvalidTransitionError`; статус `ACTIVE`; оцінки не змінилися | `InvalidTransitionError: не можна випустити студента з оцінками Fx`; статус `Status.ACTIVE`; `grades` без змін | Пройдено |
| ТВ-ST-03 | Недопустимий перехід `ACTIVE` + `RETURN` | `Student(..., [Grade('DB', 80)], status=Status.ACTIVE)` | `change_status(Event.RETURN)`, потім `status` і `len(grades)` | `InvalidTransitionError`; статус `ACTIVE`; `len(grades) == 1` | `InvalidTransitionError: подія «повернути з академвідпустки» неможлива для статусу «навчається»`; статус `Status.ACTIVE`; `len(grades) == 1` | Пройдено |
| ТВ-ST-04 | Недопустимий перехід `ACTIVE` + `REINSTATE` | `Student(..., [Grade('DB', 80)], status=Status.ACTIVE)` | `change_status(Event.REINSTATE)`, потім `status` і `len(grades)` | `InvalidTransitionError`; статус `ACTIVE`; `len(grades) == 1` | `InvalidTransitionError: подія «поновити» неможлива для статусу «навчається»`; статус `Status.ACTIVE`; `len(grades) == 1` | Пройдено |
| ТВ-ST-05 | Недопустимий перехід `ON_LEAVE` + `TAKE_LEAVE` | `Student(..., [Grade('DB', 80)], status=Status.ON_LEAVE)` | `change_status(Event.TAKE_LEAVE)`, потім `status` і `len(grades)` | `InvalidTransitionError`; статус `ON_LEAVE`; `len(grades) == 1` | `InvalidTransitionError: подія «надати академвідпустку» неможлива для статусу «академвідпустка»`; статус `Status.ON_LEAVE`; `len(grades) == 1` | Пройдено |
| ТВ-ST-06 | Недопустимий перехід `ON_LEAVE` + `REINSTATE` | `Student(..., [Grade('DB', 80)], status=Status.ON_LEAVE)` | `change_status(Event.REINSTATE)`, потім `status` і `len(grades)` | `InvalidTransitionError`; статус `ON_LEAVE`; `len(grades) == 1` | `InvalidTransitionError: подія «поновити» неможлива для статусу «академвідпустка»`; статус `Status.ON_LEAVE`; `len(grades) == 1` | Пройдено |
| ТВ-ST-07 | Недопустимий перехід `ON_LEAVE` + `GRADUATE` | `Student(..., [Grade('DB', 80)], status=Status.ON_LEAVE)` | `change_status(Event.GRADUATE)`, потім `status` і `len(grades)` | `InvalidTransitionError`; статус `ON_LEAVE`; `len(grades) == 1` | `InvalidTransitionError: подія «випустити» неможлива для статусу «академвідпустка»`; статус `Status.ON_LEAVE`; `len(grades) == 1` | Пройдено |
| ТВ-ST-08 | Недопустимий перехід `ON_LEAVE` + `add_grade` | `Student(..., [Grade('DB', 80)], status=Status.ON_LEAVE)` | `add_grade(Grade('Python', 90))`, потім `status` і `len(grades)` | `InvalidTransitionError`; статус `ON_LEAVE`; `len(grades) == 1` | Повернуло `None` (виняток не згенеровано); статус `Status.ON_LEAVE`; `len(grades) == 2` | Не пройдено |
| ТВ-ST-09 | Недопустимий перехід `EXPELLED` + `TAKE_LEAVE` | `Student(..., [Grade('DB', 80)], status=Status.EXPELLED)` | `change_status(Event.TAKE_LEAVE)`, потім `status` і `len(grades)` | `InvalidTransitionError`; статус `EXPELLED`; `len(grades) == 1` | `InvalidTransitionError: подія «надати академвідпустку» неможлива для статусу «відрахований»`; статус `Status.EXPELLED`; `len(grades) == 1` | Пройдено |
| ТВ-ST-10 | Недопустимий перехід `EXPELLED` + `RETURN` | `Student(..., [Grade('DB', 80)], status=Status.EXPELLED)` | `change_status(Event.RETURN)`, потім `status` і `len(grades)` | `InvalidTransitionError`; статус `EXPELLED`; `len(grades) == 1` | `InvalidTransitionError: подія «повернути з академвідпустки» неможлива для статусу «відрахований»`; статус `Status.EXPELLED`; `len(grades) == 1` | Пройдено |
| ТВ-ST-11 | Недопустимий перехід `EXPELLED` + `EXPEL` | `Student(..., [Grade('DB', 80)], status=Status.EXPELLED)` | `change_status(Event.EXPEL)`, потім `status` і `len(grades)` | `InvalidTransitionError`; статус `EXPELLED`; `len(grades) == 1` | `InvalidTransitionError: подія «відрахувати» неможлива для статусу «відрахований»`; статус `Status.EXPELLED`; `len(grades) == 1` | Пройдено |
| ТВ-ST-12 | Недопустимий перехід `EXPELLED` + `GRADUATE` | `Student(..., [Grade('DB', 80)], status=Status.EXPELLED)` | `change_status(Event.GRADUATE)`, потім `status` і `len(grades)` | `InvalidTransitionError`; статус `EXPELLED`; `len(grades) == 1` | `InvalidTransitionError: подія «випустити» неможлива для статусу «відрахований»`; статус `Status.EXPELLED`; `len(grades) == 1` | Пройдено |
| ТВ-ST-13 | Недопустимий перехід `EXPELLED` + `add_grade` | `Student(..., [Grade('DB', 80)], status=Status.EXPELLED)` | `add_grade(Grade('Python', 90))`, потім `status` і `len(grades)` | `InvalidTransitionError`; статус `EXPELLED`; `len(grades) == 1` | `InvalidTransitionError: не можна виставити оцінку відрахованому студенту`; статус `Status.EXPELLED`; `len(grades) == 1` | Пройдено |
| ТВ-ST-14 | Недопустимий перехід `GRADUATED` + `TAKE_LEAVE` | `Student(..., [Grade('DB', 80)], status=Status.GRADUATED)` | `change_status(Event.TAKE_LEAVE)`, потім `status` і `len(grades)` | `InvalidTransitionError`; статус `GRADUATED`; `len(grades) == 1` | `InvalidTransitionError: подія «надати академвідпустку» неможлива для статусу «випускник»`; статус `Status.GRADUATED`; `len(grades) == 1` | Пройдено |
| ТВ-ST-15 | Недопустимий перехід `GRADUATED` + `RETURN` | `Student(..., [Grade('DB', 80)], status=Status.GRADUATED)` | `change_status(Event.RETURN)`, потім `status` і `len(grades)` | `InvalidTransitionError`; статус `GRADUATED`; `len(grades) == 1` | `InvalidTransitionError: подія «повернути з академвідпустки» неможлива для статусу «випускник»`; статус `Status.GRADUATED`; `len(grades) == 1` | Пройдено |
| ТВ-ST-16 | Недопустимий перехід `GRADUATED` + `EXPEL` | `Student(..., [Grade('DB', 80)], status=Status.GRADUATED)` | `change_status(Event.EXPEL)`, потім `status` і `len(grades)` | `InvalidTransitionError`; статус `GRADUATED`; `len(grades) == 1` | Повернуло `<Status.EXPELLED: 'відрахований'>`; статус змінився на `Status.EXPELLED`; `len(grades) == 1` | Не пройдено |
| ТВ-ST-17 | Недопустимий перехід `GRADUATED` + `REINSTATE` | `Student(..., [Grade('DB', 80)], status=Status.GRADUATED)` | `change_status(Event.REINSTATE)`, потім `status` і `len(grades)` | `InvalidTransitionError`; статус `GRADUATED`; `len(grades) == 1` | `InvalidTransitionError: подія «поновити» неможлива для статусу «випускник»`; статус `Status.GRADUATED`; `len(grades) == 1` | Пройдено |
| ТВ-ST-18 | Недопустимий перехід `GRADUATED` + `GRADUATE` | `Student(..., [Grade('DB', 80)], status=Status.GRADUATED)` | `change_status(Event.GRADUATE)`, потім `status` і `len(grades)` | `InvalidTransitionError`; статус `GRADUATED`; `len(grades) == 1` | `InvalidTransitionError: подія «випустити» неможлива для статусу «випускник»`; статус `Status.GRADUATED`; `len(grades) == 1` | Пройдено |
| ТВ-ST-19 | Недопустимий перехід `GRADUATED` + `add_grade` | `Student(..., [Grade('DB', 80)], status=Status.GRADUATED)` | `add_grade(Grade('Python', 90))`, потім `status` і `len(grades)` | `InvalidTransitionError`; статус `GRADUATED`; `len(grades) == 1` | Повернуло `None` (виняток не згенеровано); статус `Status.GRADUATED`; `len(grades) == 2` | Не пройдено |

**Покриття:** стани — 4 з 4 (100 %); допустимі переходи — 7 з 7 (100 %); усі переходи — 24 з 24 (100 %).
