# Автоматизація тестових випадків ЛР 3

Усі 55 ручних тестових випадків з ЛР 3 ([Р-08](../lab03/01-ep-bva.md), [Р-17](../lab03/02-decision-table.md), [Р-18](../lab03/03-state-transitions.md)) перетворено на автоматизовані модульні тести у файлі [`app/tests/lab05/test_lab03_cases.py`](../../app/tests/lab05/test_lab03_cases.py) за принципом «одна техніка — один параметризований тест» та структурою **Arrange–Act–Assert**.

- **Усього тестів:** 55 (`45 passed`, `10 xfailed`)
- **Відомі дефекти:** позначені `@pytest.mark.xfail(strict=True, reason="відомий дефект #N")` — тест очікувано падає і не робить CI червоним, а після виправлення дефекту дасть помилку `XPASS`.

## Відповідність тестів ЛР 3

### Р-08: Класи еквівалентності та граничні значення (`correct_grade`)

| Тестовий випадок ЛР 3 | Тест pytest | Результат | Issue |
|---|---|---|---|
| ТВ-EP-01 | `test_correct_grade_equivalence_classes[ТВ-EP-01]` | passed | - |
| ТВ-EP-02 | `test_correct_grade_equivalence_classes[ТВ-EP-02]` | passed | - |
| ТВ-EP-03 | `test_correct_grade_equivalence_classes[ТВ-EP-03]` | passed | - |
| ТВ-EP-04 | `test_correct_grade_equivalence_classes[ТВ-EP-04]` | xfailed | [#3](https://github.com/VladMishchuk/testing-course-mishchuk/issues/3) |
| ТВ-EP-05 | `test_correct_grade_equivalence_classes[ТВ-EP-05]` | xfailed | [#3](https://github.com/VladMishchuk/testing-course-mishchuk/issues/3) |
| ТВ-EP-06 | `test_correct_grade_equivalence_classes[ТВ-EP-06]` | xfailed | [#3](https://github.com/VladMishchuk/testing-course-mishchuk/issues/3) |
| ТВ-EP-07 | `test_correct_grade_equivalence_classes[ТВ-EP-07]` | xfailed | [#4](https://github.com/VladMishchuk/testing-course-mishchuk/issues/4) |
| ТВ-EP-08 | `test_correct_grade_equivalence_classes[ТВ-EP-08]` | passed | - |
| ТВ-EP-09 | `test_correct_grade_equivalence_classes[ТВ-EP-09]` | passed | - |
| ТВ-BVA-01 | `test_correct_grade_boundary_values[ТВ-BVA-01]` | passed | - |
| ТВ-BVA-02 | `test_correct_grade_boundary_values[ТВ-BVA-02]` | passed | - |
| ТВ-BVA-03 | `test_correct_grade_boundary_values[ТВ-BVA-03]` | passed | - |
| ТВ-BVA-04 | `test_correct_grade_boundary_values[ТВ-BVA-04]` | passed | - |
| ТВ-BVA-05 | `test_correct_grade_boundary_values[ТВ-BVA-05]` | xfailed | [#4](https://github.com/VladMishchuk/testing-course-mishchuk/issues/4) |
| ТВ-BVA-06 | `test_correct_grade_boundary_values[ТВ-BVA-06]` | passed | - |
| ТВ-BVA-07 | `test_correct_grade_boundary_values[ТВ-BVA-07]` | passed | - |
| ТВ-BVA-08 | `test_correct_grade_boundary_values[ТВ-BVA-08]` | xfailed | [#5](https://github.com/VladMishchuk/testing-course-mishchuk/issues/5) |
| ТВ-BVA-09 | `test_correct_grade_boundary_values[ТВ-BVA-09]` | passed | - |

### Р-17: Таблиця рішень (`scholarship`)

| Тестовий випадок ЛР 3 | Тест pytest | Результат | Issue |
|---|---|---|---|
| ТВ-DT-01 | `test_scholarship_decision_table[ТВ-DT-01]` | passed | - |
| ТВ-DT-02 | `test_scholarship_decision_table[ТВ-DT-02]` | passed | - |
| ТВ-DT-03 | `test_scholarship_decision_table[ТВ-DT-03]` | passed | - |
| ТВ-DT-04 | `test_scholarship_decision_table[ТВ-DT-04]` | passed | - |
| ТВ-DT-05 | `test_scholarship_decision_table[ТВ-DT-05]` | passed | - |
| ТВ-DT-06 | `test_scholarship_decision_table[ТВ-DT-06]` | passed | - |
| ТВ-DT-07 | `test_scholarship_decision_table[ТВ-DT-07]` | xfailed | [#6](https://github.com/VladMishchuk/testing-course-mishchuk/issues/6) |
| ТВ-DT-08 | `test_scholarship_decision_table[ТВ-DT-08]` | passed | - |
| ТВ-DT-09 | `test_scholarship_decision_table[ТВ-DT-09]` | passed | - |
| ТВ-DT-10 | `test_scholarship_decision_table[ТВ-DT-10]` | passed | - |
| ТВ-DT-11 | `test_scholarship_decision_table[ТВ-DT-11]` | passed | - |
| ТВ-DT-12 | `test_scholarship_decision_table[ТВ-DT-12]` | passed | - |
| ТВ-DT-13 | `test_scholarship_decision_table[ТВ-DT-13]` | passed | - |
| ТВ-DT-14 | `test_scholarship_decision_table[ТВ-DT-14]` | passed | - |
| ТВ-DT-15 | `test_scholarship_decision_table[ТВ-DT-15]` | passed | - |
| ТВ-DT-16 | `test_scholarship_decision_table[ТВ-DT-16]` | passed | - |
| ТВ-DT-17 | `test_scholarship_decision_table[ТВ-DT-17]` | passed | - |
| ТВ-DT-18 | `test_scholarship_decision_table[ТВ-DT-18]` | passed | - |

### Р-18: Переходи станів (`Student.change_status`, `Student.add_grade`)

| Тестовий випадок ЛР 3 | Тест pytest | Результат | Issue |
|---|---|---|---|
| ТВ-ST-01 | `test_student_valid_transitions_sequence` | passed | - |
| ТВ-ST-02 | `test_student_graduate_with_fx_rejected` | passed | - |
| ТВ-ST-03 | `test_student_invalid_transitions[ТВ-ST-03]` | passed | - |
| ТВ-ST-04 | `test_student_invalid_transitions[ТВ-ST-04]` | passed | - |
| ТВ-ST-05 | `test_student_invalid_transitions[ТВ-ST-05]` | passed | - |
| ТВ-ST-06 | `test_student_invalid_transitions[ТВ-ST-06]` | passed | - |
| ТВ-ST-07 | `test_student_invalid_transitions[ТВ-ST-07]` | passed | - |
| ТВ-ST-08 | `test_student_invalid_transitions[ТВ-ST-08]` | xfailed | [#7](https://github.com/VladMishchuk/testing-course-mishchuk/issues/7) |
| ТВ-ST-09 | `test_student_invalid_transitions[ТВ-ST-09]` | passed | - |
| ТВ-ST-10 | `test_student_invalid_transitions[ТВ-ST-10]` | passed | - |
| ТВ-ST-11 | `test_student_invalid_transitions[ТВ-ST-11]` | passed | - |
| ТВ-ST-12 | `test_student_invalid_transitions[ТВ-ST-12]` | passed | - |
| ТВ-ST-13 | `test_student_invalid_transitions[ТВ-ST-13]` | passed | - |
| ТВ-ST-14 | `test_student_invalid_transitions[ТВ-ST-14]` | passed | - |
| ТВ-ST-15 | `test_student_invalid_transitions[ТВ-ST-15]` | passed | - |
| ТВ-ST-16 | `test_student_invalid_transitions[ТВ-ST-16]` | xfailed | [#8](https://github.com/VladMishchuk/testing-course-mishchuk/issues/8) |
| ТВ-ST-17 | `test_student_invalid_transitions[ТВ-ST-17]` | passed | - |
| ТВ-ST-18 | `test_student_invalid_transitions[ТВ-ST-18]` | passed | - |
| ТВ-ST-19 | `test_student_invalid_transitions[ТВ-ST-19]` | xfailed | [#7](https://github.com/VladMishchuk/testing-course-mishchuk/issues/7) |
