# Тестування безпеки (SCA, SBOM, DAST, тести Р-27)

## 1. Аналіз складу ПЗ (SCA) і SBOM

Експорт виробничих залежностей (без `dev`) та перевірка `uvx pip-audit -r requirements.txt --no-deps --disable-pip --desc`:
- Знайдено **10 рядків** у звіті для 1 пакета (`python-multipart==0.0.22`), які відповідають **5 різним вразливостям** (кожен ідентифікатор `PYSEC` дублювався двічі у фіді PyPI):
  1. `PYSEC-2026-3038` / `CVE-2026-40347` / `GHSA-mj87-hwqh-73pj` (виправлено в `0.0.26`): DoS під час парсингу `multipart/form-data` з великим preamble/epilogue. **Досяжна** через `POST /api/students/import`.
  2. `PYSEC-2026-3039` / `CVE-2026-42561` / `GHSA-pp6c-gr5w-3c5g` (виправлено в `0.0.27`): DoS у `MultipartParser` через необмежену кількість/розмір заголовків частин. **Досяжна** через `POST /api/students/import`.
  3. `PYSEC-2026-3036` / `CVE-2026-53539` / `GHSA-5rvq-cxj2-64vf` (виправлено в `0.0.30`): DoS у `QuerystringParser` для `application/x-www-form-urlencoded` із `;`. У застосунку форми надсилають JSON/multipart, пряма досяжність низька.
  4. `PYSEC-2026-3037` / `CVE-2026-53538` / `GHSA-6jv3-5f52-599m` (виправлено в `0.0.30`): розбіжність парсера `QuerystringParser` (трактує `;` як розділювач). Пряма досяжність у поточних JSON/multipart-ендпоінтах обмежена.
  5. `PYSEC-2026-3040` / `CVE-2026-53540` / `GHSA-v9pg-7xvm-68hf` (виправлено в `0.0.31`): `parse_form()` із від'ємним `Content-Length`. **Недосяжна** у FastAPI/Starlette, оскільки ASGI-сервер викликає `MultipartParser` напряму, а не `parse_form()`.
- **Чому версія закріплена:** в `app/pyproject.toml:15` задано точне обмеження `"python-multipart==0.0.22"`. Оновлення залежності заплановано в ЛР 11.
- **SBOM (`docs/lab10/sbom.cdx.json`):** містить **23 компоненти**; вразливий компонент має `purl: "pkg:pypi/python-multipart@0.0.22"`. Якби організація підтримувала 20 продуктів, централізований каталог SBOM (CycloneDX) дозволив би за один пошук по `purl` миттєво визначити всі продукти та їхні версії з `python-multipart@0.0.22`, не клонуючи й не перебудовуючи кожен репозиторій окремо.

---

## 2. DAST із OWASP ZAP та сортування знахідок

Запущено обидва сканування проти локального стенда (`ghcr.io/zaproxy/zaproxy:2.17.0`):
- **Пасивне (`zap-baseline.py` на `http://127.0.0.1:8000/`):** 8 попереджень (`WARN-NEW: 8`, `FAIL-NEW: 0`).
- **Активне API (`zap-api-scan.py` на `openapi.json` з `Bearer admin-token`):** 3 попередження (`WARN-NEW: 3`, `PASS: 117`).
- **Аналіз журналу сервера під час активного сканування:**
  - `POST /api/students/import` отримував `422 Unprocessable Content`, бо ZAP не сформував валідний `multipart/form-data` CSV-файл.
  - `POST /api/grades` отримував `403 Forbidden`, бо `admin-token` не має права виставляти оцінки (лише `teacher-token`).
  - `GET /api/students/10`, `PUT /api/students/10` отримували `404 Not Found` (фіктивний ID відсутній у `group.json`).
  - `GET /api/export/students.csv` повернув `200 OK`, але ZAP не перевіряє доменну специфіку CSV Injection.

### Зведення та сортування знахідок безпеки

| № | Джерело | Знахідка | Де | Рішення | Обґрунтування | Issue |
|---|---|---|---|---|---|---|
| 1 | `pip-audit` | `python-multipart` `0.0.22`: `CVE-2026-40347`, `CVE-2026-42561`, `CVE-2026-53538`, `CVE-2026-53539`, `CVE-2026-53540` (виправлено в `0.0.26`–`0.0.31`) | `POST /api/students/import` | справжня | Досяжність: `CVE-2026-40347` і `CVE-2026-42561` досяжні через `multipart/form-data` у `import_csv`; оновлення заплановано в ЛР 11 | [#62](https://github.com/VladMishchuk/testing-course-mishchuk/issues/62) |
| 2 | ZAP `10038` | Content Security Policy (CSP) Header Not Set (Medium) | `/` | справжня | Відсутній заголовок CSP — підвищує ризик XSS; у `.zap/rules.tsv` встановлено `FAIL` | [#63](https://github.com/VladMishchuk/testing-course-mishchuk/issues/63) |
| 3 | ZAP `10020` | Missing Anti-clickjacking Header (Medium) | `/` | справжня | Відсутній `X-Frame-Options` або `frame-ancestors` у CSP; у `.zap/rules.tsv` встановлено `FAIL` | [#63](https://github.com/VladMishchuk/testing-course-mishchuk/issues/63) |
| 4 | ZAP `10021` | X-Content-Type-Options Header Missing (Low) | `/`, `/api/*` | прийнятий ризик | Низький рівень (`WARN`); варто додати `nosniff` до релізу `1.0`, особливо для `export_csv` | — |
| 5 | ZAP `90004` | Insufficient Site Isolation Against Spectre (COEP/COOP/CORP Missing, Low) | `/`, `/api/*` | прийнятий ризик | Навчальний локальний стенд без сторонніх ненадійних скриптів у спільній вкладці (`WARN`, до продакшну) | — |
| 6 | ZAP `10063` | Permissions Policy Header Not Set (Low) | `/` | прийнятий ризик | Застосунок не використовує камеру, мікрофон чи геолокацію (`WARN`, додати в релізі `1.0`) | — |
| 7 | ZAP `10024` | Information Disclosure - Sensitive Information in URL (Info) | `/?email=zaproxy%40example.com...` | хибне | Павук ZAP сам відправив HTML-форму з фіктивним `zaproxy@example.com` методом GET і поскаржився на власний URL (`IGNORE`) | — |
| 8 | ZAP `10049` | Storable and Cacheable Content (Info) | `/` | хибне | Головна сторінка `index.html` не містить персональних даних (`IGNORE`) | — |
| 9 | ZAP `10109` | Modern Web Application (Info) | `/` | хибне | Інформаційне виявлення JS-застосунку, не вразливість (`IGNORE`) | — |
| 10 | ZAP `100001` | Unexpected Content-Type was returned (Low, API scan) | `/api/export/students.csv`, `/` | хибне | Для CSV-ендпоінта `text/csv; charset=utf-8` є очікуваним типом за Р-27 (`IGNORE`) | — |
| 11 | тест безпеки | Відсутній захист від формул (`=`, `+`, `-`, `@`, `\t`, `\r`) при експорті CSV | `GET /api/export/students.csv` | справжня | `export_csv` не додає апостроф `'` перед небезпечними префіксами в `last_name`, `first_name`, `email` | [#64](https://github.com/VladMishchuk/testing-course-mishchuk/issues/64) |
| 12 | тест безпеки | Імпорт CSV у кодуванні `cp1251` або бінарного файлу повертає `500` замість `400` | `POST /api/students/import` | справжня | `import_csv` не перехоплює `UnicodeDecodeError` | [#65](https://github.com/VladMishchuk/testing-course-mishchuk/issues/65) |
| 13 | тест безпеки | `PORTAL_DEBUG` за замовчуванням увімкнений (`"1"`) | `api.py:93` | справжня | При `500` клієнт отримує повний `Traceback`, шляхи до файлів і фрагменти коду | [#67](https://github.com/VladMishchuk/testing-course-mishchuk/issues/67) |

Конфігурація контрольної точки збережена у [`.zap/rules.tsv`](../../.zap/rules.tsv).

### Що сканер ZAP не знайшов (хибно негативні результати) і чому
1. **CSV Injection (Р-27):** ZAP перевіряє HTTP-заголовки та типові веб-ін'єкції (XSS, SQLi), але не знає семантики табличних процесорів і специфікації Р-27 про екранування `=`, `+`, `-`, `@`, `\t`, `\r` у CSV. Виявлено тестами `app/tests/lab10/test_security.py`.
2. **Обробка кодування `cp1251` у `POST /api/students/import` та витік стеку через `PORTAL_DEBUG=1`:** під час активного сканування ZAP надсилав запити без валідного `multipart`-файлу, отримував `422` і не дійшов до парсера CSV, тому не спровокував `500` і не побачив трасування стеку. Виявлено тестами `test_security.py`.

---

## 3. Нічні перевірки безпеки (`.github/workflows/security.yml`)

Додано робочий процес [`.github/workflows/security.yml`](../../.github/workflows/security.yml) із розкладом `0 2 * * *` (02:00 UTC) та `workflow_dispatch`:
- завдання `sca`: експортує `requirements.txt`, генерує SBOM `sbom.cdx.json` (артефакт `sbom`) і запускає `uvx pip-audit`;
- завдання `dast`: піднімає `student-portal-api` і запускає `zap-baseline.py -t http://127.0.0.1:8000/ -c rules.tsv -r baseline.html` (артефакт `zap-baseline`).

**Чому SCA і DAST запускаються щоночі, а не в `ci.yml` на кожен PR:**
- Нова CVE може з'явитися будь-якого дня без жодної зміни коду; якби червоний `pip-audit` блокував `ci.yml`, усі PR у репозиторії були б паралізовані до оновлення залежності.
- DAST (ZAP) триває кілька хвилин і потребує запущеного стенда та Docker-образу > 2 ГБ.
- **Політика контрольних точок:** блокують злиття швидкі й детерміновані перевірки у `ci.yml` (`lint`, `sast`, `unit`, `integration`, `e2e`, `coverage`, `diff-cover`); нічний `security.yml` **сповіщає** команду про нові CVE та регресії конфігурації заголовків.
- **Ручний запуск [`security.yml` #46524676505](https://github.com/VladMishchuk/testing-course-mishchuk/actions/runs/46524676505):** очікувано червоний (`sca` — `Found 10 known vulnerabilities in 1 package` для `python-multipart==0.0.22`; `dast` — `FAIL-NEW: 2` (`10020`, `10038`), `WARN-NEW: 3` (`10021`, `10063`, `90004`), `IGNORE: 3` (`10024`, `10049`, `10109`), код виходу `1`).
