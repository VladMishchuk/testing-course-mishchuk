# Звіт про контрактне тестування (Pact, вимога Р-24)

## 1. Результати перевірки контракту

Файл контракту: [`app/tests/lab07/contract/pacts/dean-office-student-portal.json`](../../app/tests/lab07/contract/pacts/dean-office-student-portal.json) (містить обидві взаємодії у форматі Pact V4).

| Взаємодія | Тест споживача | Перевірка провайдера | Причина відмови | Хто змінює і що | Issue |
|---|---|---|---|---|---|
| Картка студента з оцінками (`id=1`) | пройдено | відмова (`xfail`) | У відповіді `GET /api/students/1` провайдера (`StudentOut`) відсутнє поле `funding`, яке очікує клієнт деканату за Р-24 | Потрібне узгодження Р-23 і Р-24: команда API додає `funding` до Р-23 та `StudentOut` (або команда деканату прибирає `funding` з Р-24 та `dean_client.py`) | [#37](https://github.com/VladMishchuk/testing-course-mishchuk/issues/37) |
| Картка студента без оцінок (`id=5`) | відмова (`xfail`) | відмова (`xfail`) | 1) На боці споживача: `fetch_student_card` у `dean_client.py` виконує `f"{data['average']:.1f}"` без перевірки `average is None`, що викликає `TypeError` замість повернення `"-"`. 2) На боці провайдера: відсутнє поле `funding` | 1) Команда деканату (споживач) виправляє `dean_client.py` (обробка `average is None → "-"` за Р-24). 2) Узгодження `funding` між Р-23 і Р-24 | [#36](https://github.com/VladMishchuk/testing-course-mishchuk/issues/36), [#37](https://github.com/VladMishchuk/testing-course-mishchuk/issues/37) |

## 2. Аналіз розбіжності між Р-23 і Р-24

- Специфікація **Р-24** (клієнт сервісу деканату `dean_client.py`) вимагає, щоб `GET /api/students/{id}` повертав поле `funding` («державне замовлення» або «контракт») для обчислення `StudentCard.budget`.
- Специфікація **Р-23** (REST API `student_portal.api`) визначає у `StudentOut` лише поля `id`, `first_name`, `last_name`, `email`, `group`, `average` і не згадує `funding`.
- Саме тому перевірка контракту Pact виявила несумісність між двома сервісами ще до інтеграційного розгортання без необхідності запускати їх разом у спільному середовищі.
