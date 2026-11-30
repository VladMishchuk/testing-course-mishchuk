# Розбір відмови за трасуванням Playwright

Для аналізу використано тест `test_delete_student_confirm_cancel_does_not_send_request` (дефект [#43](https://github.com/VladMishchuk/testing-course-mishchuk/issues/43)), запущений без позначки `xfail` із трасуванням і знімком екрана:

```bash
uv run pytest tests/lab08/test_ui.py -k test_delete_student_confirm_cancel_does_not_send_request --runxfail --tracing retain-on-failure --screenshot only-on-failure
uv run playwright show-trace test-results/tests-lab08-test-ui-py-test-delete-student-confirm-cancel-does-not-send-request-chromium/trace.zip
```

## 1. Що зафіксовано в переглядачі трасування

1. **Дія, після якої стан сторінки розійшовся зі специфікацією:**
   - У стрічці дій (`Actions`) зафіксовано `Click locator("#students tr").filter(has_text="e2e1@students.example.edu").get_by_role("button", name="Видалити")` (тривалість 123 ms), після чого одразу виконано `Dismiss dialog` (11 ms — натиснуто «Скасувати» у діалозі `confirm`).
   - Одразу після цього наступна перевірка `Expect "to_be_visible"` для рядка `e2e1@students.example.edu` впала через 5.0 s, оскільки рядок зник із таблиці.
2. **Запит до API і його відповідь:**
   - У вкладці `Network` видно, що попри `Dismiss dialog`, браузер надіслав `DELETE /api/students/6` і отримав відповідь `204 No Content`.
3. **DOM-знімок до і після дії:**
   - **До дії (`Before`):** у таблиці присутні 6 студентів, включно зі `Збережений Тест` (`e2e1@students.example.edu`), лічильник показує `Усього: 6`.
   - **Після дії (`After`):** рядок `Збережений Тест` зник із DOM, у `<p id="message" role="status">` з'явився текст `Студента видалено`, а лічильник лишився `Усього: 6` (що також підтверджує дефект [#42](https://github.com/VladMishchuk/testing-course-mishchuk/issues/42)).

## 2. Знімки екрана

### Знімок стану сторінки в момент відмови (`test-failed-1.png`)

![Знімок екрана відмови](img/test-failed-1.png)

### Переглядач трасування: дія та DOM до/після

![Дія та DOM до і після в Trace Viewer](img/trace-before-after.png)

### Переглядач трасування: мережевий запит `DELETE` у вкладці Network

![Мережевий запит DELETE у Trace Viewer](img/trace-network.png)
