# Тестування на основі властивостей (`Hypothesis`)

У файлі [`app/tests/lab06/test_properties.py`](../../app/tests/lab06/test_properties.py) сформульовано та перевірено **5 властивостей** чотирьох видів (еталон, метаморфічна, інваріант, монотонність) для вимог **Р-21 (`retake_date`)** та **Р-17 (`scholarship`)**.

## Таблиця властивостей

| Властивість | Вид | Стратегії | Результат | Знахідка |
|---|---|---|---|---|
| `test_retake_date_matches_reference_enumeration` | Еталон | `BOUNDED_DATES` (`2020..2030`), `BOUNDED_HOLIDAYS` (`max_size=20`) | Проходить, 100 прикладів | — |
| `test_retake_date_metamorphic_extend_and_shift` | Метаморфічна | `BOUNDED_DATES`, `offset_days` (`7..40`), `extra_days` (`1..30`), `BOUNDED_HOLIDAYS` | Проходить, 100 прикладів | — |
| `test_scholarship_contract_student_never_gets_scholarship` | Інваріант | `st.lists(0..100, min_size=0, max_size=10)` | Проходить, 100 прикладів | — |
| `test_scholarship_monotonic_when_worst_grade_improves` | Монотонність | `st.lists(0..100, min_size=1, max_size=10)`, `0..100` | Проходить, 100 прикладів | — |
| `test_scholarship_with_fx_never_granted` | Інваріант | `high_average_with_fx()` (клас `ТВ-DT-07`), `@example([55, 100, 100, 100, 100])` | `xfailed` (`strict=True`) | Дефект [#6](https://github.com/VladMishchuk/testing-course-mishchuk/issues/6) |

> **Примітка щодо обмежених стратегій:** для `retake_date` дати обмежено діапазоном `2020–2030`, щоб уникнути `OverflowError` при додаванні `timedelta(days=7)` або `extra_days` поблизу `date.max`.

## Експеримент зі стратегіями для відомого дефекту #6

Згідно з таблицею рішень ЛР 3 (правило `ТВ-DT-07`), студент з оцінкою `Fx` (`< 60`) не повинен отримувати стипендію навіть за середнього балу `>= 90`, але застосунок порушує це правило ([дефект #6](https://github.com/VladMishchuk/testing-course-mishchuk/issues/6)).

1. **Наївна стратегія** (одна оцінка `0..59` і довільний список `0..8` оцінок `0..100`): у **0 з 10** послідовних запусків по 100 прикладів дефект не було знайдено. Причина — за випадкової генерації оцінок `0..100` середній бал за наявності `Fx` майже ніколи не досягає `90`. Через це тест із `xfail(strict=True)` став би нестабільним у CI.
2. **Стратегія за класом еквівалентності `ТВ-DT-07`** (`high_average_with_fx`: одна оцінка `0..59` та `1..10` оцінок `90..100` з умовою `fmean(scores) >= 90`): дефект знаходиться стабільно в кожному запуску на перших прикладах. Без `@example` Hypothesis звузив відмову до найпростішого контрприкладу:
   `scores=[0, 100, 100, 100, 100, 100, 100, 100, 100, 100]` (`average = 90.0`, одна оцінка `Fx = 0` та дев'ять по `100`).
3. Для гарантованого відтворення в кожному запуску (зокрема під профілем `ci` з `derandomize=True`) до тесту додано `@example([55, 100, 100, 100, 100])` і маркер `@pytest.mark.xfail(strict=True, reason="відомий дефект #6")`.
