# StudyHub — Техническая спецификация и поэтапный план разработки

> **Назначение:** Единый источник правды для ИИ-агентов и разработчиков, создающих **StudyHub** — self-hosted LMS для обеспечения учебной деятельности на **FastAPI**, **PostgreSQL**, **Redis**, **Vue 3 (TypeScript)** со встроенным **MCP-сервером**.
>
> Обязательные правила кода и процесса — в `AGENTS.md`. Выполняйте этапы строго последовательно. Не пропускайте проверку критериев готовности (DoD) в конце каждого этапа.

---

## 1. Обзор продукта

**StudyHub** — self-hosted платформа управления обучением (LMS), готовая к продакшену: курсы и учебные материалы, задания и сдачи с проверкой, расписание занятий и посещаемость, онлайн-тесты с автопроверкой, связи «родитель/куратор — студент», аналитика и отчёты, роли с разграничением доступа, API-ключи со scopes, интеграция с ИИ-агентами через **MCP**, двуязычный интерфейс (**RU / EN**) и контур наблюдаемости.

### 1.1 Роли и матрица доступа

| Возможность | Гость | Студент | Преподаватель | Администратор | Родитель / куратор |
|---|---|---|---|---|---|
| Просмотр публичного каталога курсов | Да | Да | Да | Да | Да |
| Регистрация (только роль `student`) | Да (10/мин/IP) | — | — | — | — |
| Просмотр материалов своих курсов | Нет | Только зачисленные курсы | Свои и со-преподаваемые курсы | Все курсы | Нет |
| Создание и изменение курсов, модулей, материалов | Нет | Нет | Свои курсы | Все курсы | Нет |
| Создание и изменение заданий, проверка сдач | Нет | Нет | Свои курсы | Все курсы | Нет |
| Сдача работ | Нет | Задания зачисленных курсов | Нет | Нет | Нет |
| Расписание и посещаемость | Нет | Свои занятия | Свои курсы | Все занятия | Занятия подопечных |
| Тесты: создание и вопросы | Нет | Нет | Свои курсы | Все курсы | Нет |
| Тесты: прохождение | Нет | Опубликованные тесты зачисленных курсов | Нет | Нет | Нет |
| Связи «родитель/куратор — студент» | Нет | Подтверждение запросов | Нет | Управление всеми | Запрос и отзыв связей |
| Аналитика и отчёты | Нет | Личная успеваемость | Отчёты своих курсов | Все отчёты | Успеваемость подопечных |
| Управление пользователями | Нет | Нет | Нет | Да | Нет |
| API-ключи (только JWT) | Нет | Свои | Свои | Свои | Свои |
| Доступ через API-ключ / MCP | Нет | По scopes и роли | По scopes и роли | По scopes и роли | По scopes и роли |

> **Строгая политика публичных эндпоинтов:** регистрация `POST /api/v1/auth/register` принимает только `email`, `password`, `full_name` (`extra="forbid"`); попытка передать `role` или иные поля отклоняется с `422`. Публичный каталог отдаёт только опубликованные курсы с `visibility="public"` и не раскрывает материалы, файлы и состав участников. Гость не имеет доступа к учебным материалам и персональным данным.

### 1.2 Ключевые возможности

1. **Роли и RBAC:** `student`, `teacher`, `admin`, `parent`; права проверяются по роли, владению/членству в курсе и активным связям «родитель/куратор — студент».
2. **Курсы и публичный каталог:** курс имеет владельца-преподавателя, статус (`draft`, `published`, `archived`), видимость (`public`, `private`), уникальный slug; опубликованные публичные курсы доступны в каталоге с поиском, пагинацией и кэшированием в Redis.
3. **Участники курса:** преподаватели и студенты; студент может самостоятельно записаться на опубликованный публичный курс, приватные курсы — только через преподавателя/администратора.
4. **Модули и материалы:** упорядоченные модули курса; материалы типов `text`, `link`, `file` с загрузкой файлов (whitelist MIME-типов, лимит размера, безопасное хранение и выдача только участникам курса).
5. **Задания и сдачи:** задания со сроком (`due_at`), максимальным баллом и флагом поздней сдачи; студент сдаёт работу (текст и/или файл) с возможностью повторной сдачи; преподаватель выставляет оценку и комментарий.
6. **Расписание и посещаемость:** занятия курса (офлайн/онлайн, время начала и окончания, аудитория или ссылка); преподаватель отмечает посещаемость (`present`, `absent`, `late`, `excused`), роли видят занятия по своим правам.
7. **Тесты и квизы:** конструктор тестов из вопросов трёх типов (`single_choice`, `multiple_choice`, `short_text`), лимит времени, ограничение попыток, окно доступности, автопроверка и расчёт проходного балла; правильные ответы не раскрываются студентам.
8. **Связи «родитель/куратор — студент»:** родитель/куратор создаёт заявку по email студента, студент подтверждает её; активная связь даёт доступ к расписанию, оценкам, посещаемости и аналитике подопечного, но не к материалам и файлам.
9. **Аналитика и отчёты:** отчёт по курсу (успеваемость, сдача заданий, посещаемость, результаты тестов, разбивка по студентам), отчёт по студенту и обзор для администратора; период, часовой пояс и ограничение диапазона до 366 дней.
10. **API-ключи и MCP:** ключи с префиксом `shub_`, SHA-256-хэшем, scopes, сроком действия и отзывом; встроенный Streamable HTTP MCP-сервер `/mcp` с инструментами для работы с курсами, материалами, заданиями, сдачами, расписанием, тестами и аналитикой.
11. **Мультиязычность (i18n):** полный перевод интерфейса на русский (`ru`) и английский (`en`), светлая и тёмная темы, адаптивная вёрстка.
12. **Наблюдаемость:** JSON-логи с `request_id`, метрики Prometheus (внутренний `/metrics`), опциональные Sentry/GlitchTip и OpenTelemetry → Tempo, структурированный аудит-лог без секретов и персональных данных.

### 1.3 Границы первой версии

В первую версию **не входят:** видеоконференции и потоковое видео, платежи и биллинг, email/push-уведомления и рассылки, SSO/LDAP, мобильные приложения, прокторинг и проверка на плагиат, экспорт документов, чат и форум. Автоматизация резервного копирования описывается как эксплуатационная задача (мониторинг может отслеживать метрику бэкапа).

---

## 2. Архитектура и стек технологий

### 2.1 Архитектура системы

```text
                     ┌─────────────────────────────────────┐
   Браузер / API     │        Nginx (Reverse Proxy)        │
   / MCP-клиент      │  • HTTPS / TLS (prod)               │
   ────────────────► │  • X-Forwarded-For / X-Real-IP      │
                     │  • X-Request-ID → backend           │
                     │  • /metrics → 404 снаружи           │
                     └───┬──────────────────────┬──────────┘
                         │ SPA-маршруты          │ /api/*, /mcp, /docs,
                         │ (статика Vue)         │ /health, /openapi.json
                         ▼                       ▼
                ┌──────────────────┐   ┌─────────────────────────────┐
                │ Vue 3 Frontend   │   │ FastAPI Backend             │
                │ Vite + TS +      │   │ • REST API (/api/v1/*)      │
                │ Tailwind CSS     │   │ • MCP-сервер (/mcp)         │
                └──────────────────┘   └──────┬───────┬───────┬──────┘
                                              │       │       │
                                    ┌─────────▼──┐ ┌──▼─────┐ ┌▼──────────────┐
                                    │ PostgreSQL │ │ Redis7 │ │ File storage  │
                                    │ 16         │ │ кэш,   │ │ /data/uploads │
                                    │ SQLAlchemy │ │ лимиты,│ │ (Docker volume)│
                                    │ + Alembic  │ │ refresh│ │               │
                                    └────────────┘ └────────┘ └───────────────┘
```

### 2.2 Бэкенд-стек

- **Среда выполнения:** Python 3.12+
- **Веб-фреймворк:** FastAPI + Uvicorn (с поддержкой `proxy-headers`)
- **ORM и БД:** SQLAlchemy 2.0 (async) + `asyncpg` + PostgreSQL 16
- **Миграции:** Alembic (асинхронный шаблон)
- **Кэш, лимиты и сессии:** `redis[hiredis]` (Redis 7)
- **Валидация и конфиг:** Pydantic v2 + `pydantic-settings`
- **Безопасность:** `pwdlib[argon2]` (Argon2id), `PyJWT` (access/refresh JWT)
- **Загрузка файлов:** `python-multipart` + локальное файловое хранилище в каталоге `UPLOAD_DIR`
- **MCP:** официальный Python SDK `mcp` (`MCPServer` в `mcp` 2.x, ранее `FastMCP`; Streamable HTTP)
- **Наблюдаемость:** JSON-логи (`logging` + `JsonLogFormatter`), `prometheus-client` (`/metrics`), `sentry-sdk` (опционально), OpenTelemetry SDK + OTLP HTTP exporter и инструментирование FastAPI/SQLAlchemy/Redis/HTTPX
- **Тесты и качество кода:** `pytest`, `pytest-asyncio`, `httpx`, `ruff`, `mypy`, `radon`

### 2.3 Фронтенд-стек

- **Фреймворк:** Vue 3 (Composition API, `<script setup lang="ts">`)
- **Сборка:** Vite 6 + TypeScript 5
- **Стили:** Tailwind CSS v4 (адаптивный дизайн, тёмная и светлая темы)
- **Состояние и роутинг:** Pinia + Vue Router 4
- **Локализация:** `vue-i18n` (RU / EN, язык из браузера или `ru` по умолчанию)
- **Графики:** `chart.js` + `vue-chartjs`
- **Иконки:** `@lucide/vue`
- **HTTP-клиент:** `axios` с типизированным инстансом и single-flight обновлением JWT при `401`

### 2.4 Инфраструктура и CI

- **Контейнеры:** Docker Compose (`docker-compose.yml` — разработка, `docker-compose.prod.yml` — продакшен, `docker-compose.monitoring.yml` — мониторинг)
- **CI:** GitHub Actions (`.github/workflows/ci.yml`) — линтинг, проверка типов, тесты бэкенда, сборка фронтенда, сборка образов и валидация compose-файлов
- **Nginx:** единая точка входа; dev — HTTP `:8080`, prod — HTTPS `:443` + ACME/редирект с `:80`

---

## 3. Структура репозитория

```text
StudyHub/
├── spec.md
├── AGENTS.md
├── README.md
├── .env.example
├── .gitignore
├── docker-compose.yml
├── docker-compose.prod.yml
├── docker-compose.monitoring.yml
├── .github/workflows/ci.yml
├── nginx/
│   ├── nginx.conf                 # Dev reverse proxy
│   ├── nginx.prod.conf            # Prod HTTPS/TLS
│   ├── acme/                      # Webroot для ACME-челленджей
│   └── certs/                     # Сертификаты (не коммитятся)
├── monitoring/
│   ├── prometheus/                # prometheus.yml, alerts.yml
│   ├── alertmanager/              # Маршрутизация и webhook-шаблон
│   ├── loki/
│   ├── tempo/
│   ├── promtail/
│   ├── blackbox/
│   └── grafana/                   # Provisioning и JSON-дашборды
├── data/
│   └── uploads/                   # Локальное файловое хранилище (volume, .gitkeep)
├── backend/
│   ├── Dockerfile
│   ├── pyproject.toml
│   ├── alembic.ini
│   ├── alembic/
│   │   ├── env.py
│   │   └── versions/              # 0001…0014 — по одной миграции на таблицу
│   ├── app/
│   │   ├── __init__.py
│   │   ├── main.py                # Фабрика FastAPI, lifespan, роутеры, MCP
│   │   ├── cli.py                 # bootstrap-команды (create_admin)
│   │   ├── core/
│   │   │   ├── __init__.py
│   │   │   ├── audit.py
│   │   │   ├── config.py
│   │   │   ├── consts.py
│   │   │   ├── database.py
│   │   │   ├── exceptions.py
│   │   │   ├── files.py           # Безопасное файловое хранилище
│   │   │   ├── logging.py
│   │   │   ├── metrics.py
│   │   │   ├── middleware.py
│   │   │   ├── rate_limit.py
│   │   │   ├── redis.py
│   │   │   ├── reserved.py        # Slug, URL, пароль, файлы, лимиты
│   │   │   ├── schemas.py
│   │   │   ├── security.py
│   │   │   ├── sentry.py
│   │   │   ├── tracing.py
│   │   │   ├── types.py
│   │   │   └── utils.py
│   │   ├── models/
│   │   │   ├── __init__.py
│   │   │   ├── base.py
│   │   │   ├── user.py
│   │   │   ├── api_key.py
│   │   │   ├── course.py
│   │   │   ├── course_member.py
│   │   │   ├── course_module.py
│   │   │   ├── material.py
│   │   │   ├── assignment.py
│   │   │   ├── submission.py
│   │   │   ├── schedule_lesson.py
│   │   │   ├── attendance.py
│   │   │   ├── quiz.py
│   │   │   ├── quiz_question.py
│   │   │   ├── quiz_attempt.py
│   │   │   └── guardian_link.py
│   │   ├── schemas/
│   │   │   ├── __init__.py
│   │   │   ├── analytics.py
│   │   │   ├── api_key.py
│   │   │   ├── assignment.py
│   │   │   ├── auth.py
│   │   │   ├── common.py
│   │   │   ├── course.py
│   │   │   ├── guardian.py
│   │   │   ├── material.py
│   │   │   ├── quiz.py
│   │   │   ├── schedule.py
│   │   │   ├── submission.py
│   │   │   ├── user.py
│   │   │   └── utils.py
│   │   ├── services/
│   │   │   ├── __init__.py
│   │   │   ├── analytics_service.py
│   │   │   ├── api_key_service.py
│   │   │   ├── assignment_service.py
│   │   │   ├── auth_service.py
│   │   │   ├── consts.py
│   │   │   ├── course_service.py
│   │   │   ├── guardian_service.py
│   │   │   ├── material_service.py
│   │   │   ├── quiz_service.py
│   │   │   ├── schedule_service.py
│   │   │   ├── types.py
│   │   │   ├── user_service.py
│   │   │   └── utils.py
│   │   ├── api/
│   │   │   ├── __init__.py
│   │   │   ├── deps.py            # JWT, роли, API-ключи, scopes, лимиты
│   │   │   ├── metrics.py         # Внутренний GET /metrics
│   │   │   ├── utils.py
│   │   │   └── v1/
│   │   │       ├── __init__.py
│   │   │       ├── router.py
│   │   │       ├── auth.py
│   │   │       ├── users.py       # /admin/users
│   │   │       ├── public_courses.py
│   │   │       ├── courses.py
│   │   │       ├── materials.py
│   │   │       ├── assignments.py
│   │   │       ├── schedule.py
│   │   │       ├── quizzes.py
│   │   │       ├── guardian_links.py
│   │   │       ├── analytics.py
│   │   │       ├── api_keys.py
│   │   │       └── health.py
│   │   └── mcp/
│   │       ├── __init__.py
│   │       ├── auth.py
│   │       ├── consts.py
│   │       ├── metrics.py
│   │       ├── server.py
│   │       └── utils.py
│   └── tests/
│       ├── conftest.py
│       ├── test_config.py
│       ├── test_proxy_headers.py
│       ├── test_health.py
│       ├── test_security.py
│       ├── test_reserved.py
│       ├── test_files.py
│       ├── test_auth.py
│       ├── test_rate_limit.py
│       ├── test_users.py
│       ├── test_courses.py
│       ├── test_materials.py
│       ├── test_assignments.py
│       ├── test_schedule.py
│       ├── test_quizzes.py
│       ├── test_guardians.py
│       ├── test_analytics.py
│       ├── test_api_keys.py
│       ├── test_mcp.py
│       ├── test_observability.py
│       └── test_audit.py
└── frontend/
    ├── Dockerfile
    ├── package.json
    ├── tsconfig.json
    ├── vite.config.ts
    ├── index.html
    └── src/
        ├── main.ts
        ├── App.vue
        ├── style.css
        ├── consts.ts
        ├── env.d.ts
        ├── i18n/{index.ts,ru.json,en.json}
        ├── api/{client.ts,auth.ts,courses.ts,materials.ts,assignments.ts,schedule.ts,quizzes.ts,guardians.ts,analytics.ts,apiKeys.ts,admin.ts}
        ├── stores/{auth.ts,ui.ts,courses.ts,learning.ts,analytics.ts}
        ├── router/index.ts
        ├── types/api.ts
        ├── utils/{errors.ts,format.ts,validation.ts,download.ts}
        ├── components/
        │   ├── layout/              # AppNavbar, AppFooter, LanguageSwitcher, ThemeToggle
        │   ├── common/              # Button, Input, Select, Modal, Badge, Toast, EmptyState
        │   ├── courses/             # CourseCard, CourseFormModal, ModuleList, MaterialItem, MaterialUpload
        │   ├── assignments/         # AssignmentFormModal, SubmissionForm, GradingPanel
        │   ├── schedule/            # LessonFormModal, ScheduleList, AttendancePanel
        │   ├── quizzes/             # QuizFormModal, QuestionEditor, QuizAttemptView, QuizResult
        │   ├── analytics/           # StatCard, LineChart, BreakdownList
        │   ├── apiKeys/             # ApiKeyTable, CreateApiKeyModal, McpGuideCard
        │   └── admin/               # UserTable, UserFormModal
        └── views/
            ├── HomeView.vue             # Лендинг + превью публичного каталога
            ├── CatalogView.vue          # Публичный каталог (/courses)
            ├── LoginView.vue
            ├── RegisterView.vue
            ├── DashboardView.vue        # Ролевой дашборд (/dashboard)
            ├── CourseView.vue           # Курс: материалы, задания, расписание, тесты, участники
            ├── AssignmentView.vue       # Задание: сдача / проверка
            ├── ScheduleView.vue         # Расписание и посещаемость
            ├── QuizView.vue             # Прохождение теста или управление тестом
            ├── ChildrenView.vue         # Подопечные родителя/куратора
            ├── AnalyticsView.vue        # Отчёты по курсу/студенту (/analytics)
            ├── ApiKeysView.vue          # API-ключи и инструкция MCP
            ├── AdminUsersView.vue       # Управление пользователями
            ├── ForbiddenView.vue        # 403
            └── NotFoundView.vue         # 404
```

---

## 4. Схема базы данных (PostgreSQL)

Все первичные ключи — `UUID` (`uuid4`), все метки времени — `TIMESTAMPTZ` (UTC). Каждая таблица создаётся **отдельной миграцией Alembic** в порядке внешних ключей: `0001_create_users_table`, `0002_create_api_keys_table`, `0003_create_courses_table`, `0004_create_course_members_table`, `0005_create_course_modules_table`, `0006_create_materials_table`, `0007_create_assignments_table`, `0008_create_submissions_table`, `0009_create_schedule_lessons_table`, `0010_create_attendance_table`, `0011_create_quizzes_table`, `0012_create_quiz_questions_table`, `0013_create_quiz_attempts_table`, `0014_create_guardian_links_table`.

Для `CheckConstraint` в миграциях передаётся короткое имя (`role_valid`, `member_role_valid`, …): naming convention `ck_%(table_name)s_%(constraint_name)s` добавит префикс сама.

### 4.0 Филиалы, публичность и закрытие филиалов

Новые таблицы, которые добавляются в список миграций (нумерация пересобирается при переходе к Этапу 1):

**`branches`** — филиал (физический центр или онлайн-площадка).

| Поле | Тип | Ограничения | Описание |
|---|---|---|---|
| `id` | `UUID` | PK | |
| `name` | `VARCHAR(200)` | NOT NULL | |
| `city` | `VARCHAR(100)` | NULLABLE | Для онлайн-площадки может быть пустым |
| `address` | `VARCHAR(255)` | NULLABLE | |
| `timezone` | `VARCHAR(64)` | NOT NULL | IANA, например `Asia/Yekaterinburg` |
| `currency` | `CHAR(3)` | NOT NULL | ISO 4217 |
| `is_online` | `BOOLEAN` | NOT NULL, DEFAULT `false` | Онлайн-площадка |
| `is_public` | `BOOLEAN` | NOT NULL, DEFAULT `false` | Показывать ли филиал на сайте |
| `closes_at` | `TIMESTAMPTZ` | NULLABLE | Дата и время закрытия (UTC); `NULL` — филиал работает |
| `created_at` / `updated_at` | `TIMESTAMPTZ` | NOT NULL | |

**`staff_branch_access`** — доступ сотрудника к филиалу.

| Поле | Тип | Ограничения | Описание |
|---|---|---|---|
| `id` | `UUID` | PK | |
| `user_id` | `UUID` | FK → `users.id` ON DELETE CASCADE, NOT NULL | Сотрудник (`admin`, `director`, `academic_head`, `teacher`, `manager`) |
| `branch_id` | `UUID` | FK → `branches.id` ON DELETE RESTRICT, NOT NULL | |
| `access_level` | `VARCHAR(16)` | NOT NULL | `'view' \| 'manage'` |
| `is_remote` | `BOOLEAN` | NOT NULL, DEFAULT `false` | Удалённый сотрудник (выделяется в карточке и списке) |
| `created_at` | `TIMESTAMPTZ` | NOT NULL | |

**Ограничения:** UNIQUE `(user_id, branch_id)`. Сотрудник в нескольких филиалах — несколько строк. Флаг «работает в нескольких филиалах» вычисляется, а не хранится. Доступ админа ко всем филиалам задаётся отдельным флагом на пользователе (`has_all_branches`), чтобы новые филиалы автоматически попадали в доступ.

**Закрытие филиала:**
- Филиал закрыт, если `closes_at <= now()`. Закрытый филиал не показывается в публичном каталоге и не выбирается при создании групп, назначении преподавателей, зачислении и переводе студентов.
- Закрытие с датой в будущем разрешено. Проверка «нет активных групп и преподавателей» выполняется **и при установке `closes_at`, и в момент его наступления**. Если в момент закрытия остались активные ресурсы, закрытие не применяется, а админ и директор получают уведомление.
- Установка `closes_at` при наличии активных ресурсов отклоняется с `409` и кодом `branch_has_active_resources`; в `details` перечисляются группы и преподаватели.
- Активными считаются: группы в статусе `recruiting` или `active`; преподаватели с активным назначением (`group_teachers`) в группах этого филиала.
- Закрытие не удаляет данные: история групп, занятий, оплат и посещаемости сохраняется, филиал только перестаёт принимать новые операции.

**Публичность филиала:** в каталоге только при `is_public = true` и `closes_at IS NULL OR closes_at > now()`.

**Публичность курсов и групп (дополнение к §4.3):**
- `courses.is_public BOOLEAN NOT NULL DEFAULT false` — курс попадает в каталог только при `status = 'published'` и `is_public = true`.
- Группа попадает в раздел «Ближайшие наборы» только при `status = 'recruiting'`, дате старта в будущем, `is_public = true`, публичном курсе и публичном открытом филиале.

**Публичность преподавателей:**
- Профиль преподавателя (`teacher_profiles`: `user_id`, `display_name`, `bio`, `photo_key`, `is_public`, `published_by`, `published_at`) публикуют **только** завуч, админ или директор. Сам преподаватель редактирует свой профиль, но не публикует его.
- Публичный API отдаёт только `display_name`, фото, `bio` и публичные курсы преподавателя. Ставка, контакты, нагрузка и история групп в публичных ответах не появляются никогда.
- Профиль преподавателя, работающего только в закрытых филиалах, в каталоге не показывается.

**Публичность отзывов (модерация обязательна):**
- `reviews`: `id`, `course_id`, `author_user_id` (NULLABLE), `author_name`, `rating` (1–5), `text`, `status` (`pending` / `approved` / `rejected`), `is_public`, `moderated_by`, `moderated_at`, `created_at`.
- На сайте отзыв только при `status = 'approved'` **и** `is_public = true`. Флаг `is_public` выставляется вместе с одобрением модератором (менеджер или админ) и не выставляется в обход модерации.
- Оставлять отзыв может только студент с записью на курс (`course_members`); без записи отзыв отклоняется.
- Каждый переход статуса пишется в аудит (`review.moderated`).

**Оценка и отзыв о преподавателе (`teacher_ratings`):**

| Поле | Тип | Ограничения | Описание |
|---|---|---|---|
| `id` | `UUID` | PK | |
| `teacher_id` | `UUID` | FK → `users.id` ON DELETE CASCADE, NOT NULL, INDEX | Оцениваемый преподаватель |
| `student_id` | `UUID` | FK → `users.id` ON DELETE CASCADE, NOT NULL, INDEX | Автор оценки (студент) |
| `rating` | `SMALLINT` | NOT NULL | CHECK `BETWEEN 1 AND 5` |
| `comment` | `TEXT` | NULLABLE | Текст отзыва, `NULL` — только оценка |
| `comment_status` | `VARCHAR(16)` | NULLABLE | `'pending' \| 'approved' \| 'rejected'`; `NULL`, если текста нет |
| `comment_is_public` | `BOOLEAN` | NOT NULL, DEFAULT `false` | Текст виден на сайте |
| `moderated_by` | `UUID` | FK → `users.id` ON DELETE SET NULL, NULLABLE | |
| `moderated_at` | `TIMESTAMPTZ` | NULLABLE | |
| `created_at` / `updated_at` | `TIMESTAMPTZ` | NOT NULL | |

**Ограничения:** UNIQUE `(teacher_id, student_id)` — одна актуальная оценка на пару «студент — преподаватель», студент может её изменить. CHECK: `teacher_id <> student_id`.

**Правила оценки:**
- Оценить может только студент, у которого есть запись в группе этого преподавателя (`group_teachers` + `course_members`); факт записи подтверждается при сохранении. Студент, исключённый из группы, сохраняет уже выставленную оценку.
- Оценка числовая (1–5) сохраняется сразу. Текстовый комментарий попадает на сайт только после модерации (`comment_status = 'approved'` и `comment_is_public = true`), как и отзывы о курсах.
- Преподаватель видит только агрегаты: средняя оценка, количество оценок и одобренные комментарии **без имени автора**. Студент не видит оценок других студентов.
- Завуч, директор и админ видят автора каждой оценки и комментария в пределах своих филиалов/групп.
- Публичная средняя оценка и число оценок показываются только при количестве оценок не меньше `TEACHER_RATING_MIN_COUNT` (по умолчанию 5). До этого на сайте выводится «недостаточно оценок».
- Родители не оценивают преподавателей (в первой версии).
- Каждое изменение статуса комментария пишется в аудит (`teacher_rating.moderated`), сам текст и автор в аудит не попадают.

**Публичность профиля преподавателя:** в публичном DTO добавляются `rating_avg` и `rating_count` (только при достижении минимума) и список `comment` одобренных комментариев без автора (`author_name` не выводится, только дата и оценка).

### 4.1 `users`

| Поле | Тип | Ограничения | Описание |
|---|---|---|---|
| `id` | `UUID` | PK | |
| `email` | `VARCHAR(255)` | UNIQUE, NOT NULL, INDEX | Хранится в нижнем регистре |
| `password_hash` | `VARCHAR(255)` | NOT NULL | Argon2id |
| `full_name` | `VARCHAR(200)` | NOT NULL | ФИО/имя |
| `role` | `VARCHAR(16)` | NOT NULL | `'student' \| 'teacher' \| 'admin' \| 'parent'` |
| `is_active` | `BOOLEAN` | NOT NULL, DEFAULT `true` | |
| `created_at` | `TIMESTAMPTZ` | NOT NULL | |
| `updated_at` | `TIMESTAMPTZ` | NOT NULL | |

### 4.2 `api_keys`

| Поле | Тип | Ограничения | Описание |
|---|---|---|---|
| `id` | `UUID` | PK | |
| `owner_id` | `UUID` | FK → `users.id` ON DELETE CASCADE, NOT NULL, INDEX | |
| `name` | `VARCHAR(100)` | NOT NULL | Человекочитаемое имя ключа |
| `prefix` | `VARCHAR(16)` | NOT NULL, INDEX | Видимая часть `shub_a1b2c3…` |
| `key_hash` | `VARCHAR(64)` | UNIQUE, NOT NULL | SHA-256 полного ключа |
| `scopes` | `JSONB` | NOT NULL | Массив scopes (см. §5.2) |
| `expires_at` | `TIMESTAMPTZ` | NULLABLE | `NULL` — бессрочный |
| `last_used_at` | `TIMESTAMPTZ` | NULLABLE | Обновляется с троттлингом (не чаще раза в минуту) |
| `is_revoked` | `BOOLEAN` | NOT NULL, DEFAULT `false` | |
| `created_at` | `TIMESTAMPTZ` | NOT NULL | |

### 4.3 `courses`

| Поле | Тип | Ограничения | Описание |
|---|---|---|---|
| `id` | `UUID` | PK | |
| `owner_id` | `UUID` | FK → `users.id` ON DELETE RESTRICT, NOT NULL, INDEX | Владелец-преподаватель |
| `title` | `VARCHAR(200)` | NOT NULL | Название курса |
| `slug` | `VARCHAR(80)` | NOT NULL | Уникален без учёта регистра (`lower(slug)`) |
| `description` | `TEXT` | NULLABLE | Описание |
| `status` | `VARCHAR(16)` | NOT NULL, DEFAULT `'draft'` | `'draft' \| 'published' \| 'archived'` |
| `visibility` | `VARCHAR(16)` | NOT NULL, DEFAULT `'private'` | `'public' \| 'private'` |
| `created_via` | `VARCHAR(16)` | NOT NULL, DEFAULT `'web'` | `'web' \| 'api_key' \| 'mcp'` |
| `created_at` | `TIMESTAMPTZ` | NOT NULL | |
| `updated_at` | `TIMESTAMPTZ` | NOT NULL | |

**Индексы:** уникальный функциональный `ix_courses_slug_lower` на `lower(slug)`, `ix_courses_owner_created` на `(owner_id, created_at DESC)`, `ix_courses_catalog` на `(status, visibility)`.

### 4.4 `course_members`

| Поле | Тип | Ограничения | Описание |
|---|---|---|---|
| `id` | `UUID` | PK | |
| `course_id` | `UUID` | FK → `courses.id` ON DELETE CASCADE, NOT NULL, INDEX | |
| `user_id` | `UUID` | FK → `users.id` ON DELETE CASCADE, NOT NULL, INDEX | |
| `member_role` | `VARCHAR(16)` | NOT NULL | `'teacher' \| 'student'` |
| `status` | `VARCHAR(16)` | NOT NULL, DEFAULT `'active'` | `'active' \| 'completed' \| 'removed'` |
| `enrolled_at` | `TIMESTAMPTZ` | NOT NULL | |
| `completed_at` | `TIMESTAMPTZ` | NULLABLE | |

**Ограничения:** UNIQUE `(course_id, user_id)`. При создании курса владелец автоматически добавляется в участники как `teacher` (`active`). Студентом курса может быть только пользователь с ролью `student`; преподавателем — `teacher` или `admin` (проверяется в сервисе).

### 4.5 `course_modules`

| Поле | Тип | Ограничения | Описание |
|---|---|---|---|
| `id` | `UUID` | PK | |
| `course_id` | `UUID` | FK → `courses.id` ON DELETE CASCADE, NOT NULL, INDEX | |
| `title` | `VARCHAR(200)` | NOT NULL | |
| `description` | `TEXT` | NULLABLE | |
| `position` | `INTEGER` | NOT NULL, DEFAULT `0` | Порядок в курсе |
| `created_at` | `TIMESTAMPTZ` | NOT NULL | |
| `updated_at` | `TIMESTAMPTZ` | NOT NULL | |

**Индексы:** `ix_course_modules_course_position` на `(course_id, position)`.

### 4.6 `materials`

| Поле | Тип | Ограничения | Описание |
|---|---|---|---|
| `id` | `UUID` | PK | |
| `course_id` | `UUID` | FK → `courses.id` ON DELETE CASCADE, NOT NULL, INDEX | |
| `module_id` | `UUID` | FK → `course_modules.id` ON DELETE SET NULL, NULLABLE, INDEX | |
| `created_by` | `UUID` | FK → `users.id` ON DELETE RESTRICT, NOT NULL | |
| `type` | `VARCHAR(16)` | NOT NULL | `'text' \| 'link' \| 'file'` |
| `title` | `VARCHAR(200)` | NOT NULL | |
| `content` | `TEXT` | NULLABLE | Текст для `type='text'` |
| `url` | `VARCHAR(2048)` | NULLABLE | Только `http://`/`https://` для `type='link'` |
| `file_key` | `VARCHAR(255)` | NULLABLE | Случайный ключ хранения файла |
| `file_name` | `VARCHAR(255)` | NULLABLE | Очищенное исходное имя файла |
| `mime_type` | `VARCHAR(127)` | NULLABLE | Whitelist MIME-типов |
| `file_size` | `BIGINT` | NULLABLE | Размер в байтах |
| `position` | `INTEGER` | NOT NULL, DEFAULT `0` | Порядок внутри курса/модуля |
| `created_at` | `TIMESTAMPTZ` | NOT NULL | |
| `updated_at` | `TIMESTAMPTZ` | NOT NULL | |

**Ограничения (CHECK):** для `text` обязателен `content`, `url`/`file_key` пусты; для `link` обязателен `url`; для `file` обязательны `file_key`, `file_name`, `mime_type`, `file_size`. **Индексы:** `ix_materials_course_position` на `(course_id, position)`, `ix_materials_module` на `(module_id)`.

### 4.7 `assignments`

| Поле | Тип | Ограничения | Описание |
|---|---|---|---|
| `id` | `UUID` | PK | |
| `course_id` | `UUID` | FK → `courses.id` ON DELETE CASCADE, NOT NULL, INDEX | |
| `module_id` | `UUID` | FK → `course_modules.id` ON DELETE SET NULL, NULLABLE | |
| `created_by` | `UUID` | FK → `users.id` ON DELETE RESTRICT, NOT NULL | |
| `title` | `VARCHAR(200)` | NOT NULL | |
| `description` | `TEXT` | NULLABLE | Условие задания |
| `due_at` | `TIMESTAMPTZ` | NULLABLE, INDEX | Срок сдачи (UTC) |
| `max_score` | `INTEGER` | NOT NULL, DEFAULT `100` | CHECK `max_score > 0` |
| `allow_late` | `BOOLEAN` | NOT NULL, DEFAULT `false` | Разрешать сдачу после срока |
| `created_at` | `TIMESTAMPTZ` | NOT NULL | |
| `updated_at` | `TIMESTAMPTZ` | NOT NULL | |

**Индексы:** `ix_assignments_course_due` на `(course_id, due_at)`.

### 4.8 `submissions`

| Поле | Тип | Ограничения | Описание |
|---|---|---|---|
| `id` | `UUID` | PK | |
| `assignment_id` | `UUID` | FK → `assignments.id` ON DELETE CASCADE, NOT NULL, INDEX | |
| `student_id` | `UUID` | FK → `users.id` ON DELETE RESTRICT, NOT NULL, INDEX | |
| `content` | `TEXT` | NULLABLE | Текстовый ответ |
| `file_key` | `VARCHAR(255)` | NULLABLE | Ключ прикреплённого файла |
| `file_name` | `VARCHAR(255)` | NULLABLE | |
| `mime_type` | `VARCHAR(127)` | NULLABLE | |
| `file_size` | `BIGINT` | NULLABLE | |
| `status` | `VARCHAR(16)` | NOT NULL, DEFAULT `'submitted'` | `'submitted' \| 'graded'` |
| `is_late` | `BOOLEAN` | NOT NULL, DEFAULT `false` | Сдан после `due_at` |
| `submitted_at` | `TIMESTAMPTZ` | NOT NULL | |
| `updated_at` | `TIMESTAMPTZ` | NOT NULL | Обновляется при повторной сдаче |
| `score` | `INTEGER` | NULLABLE | CHECK `score >= 0`; верхняя граница проверяется в сервисе по `max_score` |
| `feedback` | `TEXT` | NULLABLE | Комментарий преподавателя |
| `graded_by` | `UUID` | FK → `users.id` ON DELETE SET NULL, NULLABLE | |
| `graded_at` | `TIMESTAMPTZ` | NULLABLE | |

**Ограничения:** UNIQUE `(assignment_id, student_id)` (одна актуальная сдача на задание, повторная сдача перезаписывает её до оценивания или в пределах срока).

### 4.9 `schedule_lessons`

| Поле | Тип | Ограничения | Описание |
|---|---|---|---|
| `id` | `UUID` | PK | |
| `course_id` | `UUID` | FK → `courses.id` ON DELETE CASCADE, NOT NULL, INDEX | |
| `teacher_id` | `UUID` | FK → `users.id` ON DELETE SET NULL, NULLABLE | Преподаватель занятия |
| `title` | `VARCHAR(200)` | NOT NULL | Тема занятия |
| `description` | `TEXT` | NULLABLE | |
| `starts_at` | `TIMESTAMPTZ` | NOT NULL, INDEX | Начало |
| `ends_at` | `TIMESTAMPTZ` | NOT NULL | Окончание (`ends_at > starts_at`) |
| `format` | `VARCHAR(16)` | NOT NULL | `'offline' \| 'online'` |
| `location` | `VARCHAR(255)` | NULLABLE | Аудитория/адрес для `offline` |
| `meeting_url` | `VARCHAR(2048)` | NULLABLE | Только `http://`/`https://` для `online` |
| `created_by` | `UUID` | FK → `users.id` ON DELETE RESTRICT, NOT NULL | |
| `created_at` | `TIMESTAMPTZ` | NOT NULL | |
| `updated_at` | `TIMESTAMPTZ` | NOT NULL | |

**Индексы:** `ix_lessons_course_start` на `(course_id, starts_at)`, `ix_lessons_start` на `(starts_at)`.

### 4.10 `attendance`

| Поле | Тип | Ограничения | Описание |
|---|---|---|---|
| `id` | `UUID` | PK | |
| `lesson_id` | `UUID` | FK → `schedule_lessons.id` ON DELETE CASCADE, NOT NULL, INDEX | |
| `student_id` | `UUID` | FK → `users.id` ON DELETE CASCADE, NOT NULL, INDEX | |
| `status` | `VARCHAR(16)` | NOT NULL | `'present' \| 'absent' \| 'late' \| 'excused'` |
| `comment` | `VARCHAR(500)` | NULLABLE | |
| `marked_by` | `UUID` | FK → `users.id` ON DELETE RESTRICT, NOT NULL | |
| `marked_at` | `TIMESTAMPTZ` | NOT NULL | |

**Ограничения:** UNIQUE `(lesson_id, student_id)`.

### 4.11 `quizzes`

| Поле | Тип | Ограничения | Описание |
|---|---|---|---|
| `id` | `UUID` | PK | |
| `course_id` | `UUID` | FK → `courses.id` ON DELETE CASCADE, NOT NULL, INDEX | |
| `module_id` | `UUID` | FK → `course_modules.id` ON DELETE SET NULL, NULLABLE | |
| `created_by` | `UUID` | FK → `users.id` ON DELETE RESTRICT, NOT NULL | |
| `title` | `VARCHAR(200)` | NOT NULL | |
| `description` | `TEXT` | NULLABLE | |
| `status` | `VARCHAR(16)` | NOT NULL, DEFAULT `'draft'` | `'draft' \| 'published' \| 'archived'` |
| `time_limit_minutes` | `INTEGER` | NULLABLE | CHECK `> 0`; `NULL` — без ограничения |
| `max_attempts` | `INTEGER` | NOT NULL, DEFAULT `1` | CHECK `> 0` |
| `passing_score` | `INTEGER` | NULLABLE | Проходной балл в процентах, CHECK `BETWEEN 0 AND 100` |
| `shuffle_questions` | `BOOLEAN` | NOT NULL, DEFAULT `false` | Перемешивать вопросы в выдаче студенту |
| `available_from` | `TIMESTAMPTZ` | NULLABLE | Начало окна доступности |
| `available_until` | `TIMESTAMPTZ` | NULLABLE | Конец окна доступности (`until > from`, если оба заданы) |
| `created_at` | `TIMESTAMPTZ` | NOT NULL | |
| `updated_at` | `TIMESTAMPTZ` | NOT NULL | |

### 4.12 `quiz_questions`

| Поле | Тип | Ограничения | Описание |
|---|---|---|---|
| `id` | `UUID` | PK | |
| `quiz_id` | `UUID` | FK → `quizzes.id` ON DELETE CASCADE, NOT NULL, INDEX | |
| `type` | `VARCHAR(20)` | NOT NULL | `'single_choice' \| 'multiple_choice' \| 'short_text'` |
| `prompt` | `TEXT` | NOT NULL | Текст вопроса |
| `options` | `JSONB` | NOT NULL, DEFAULT `'[]'` | Массив строк для choice-типов; `[]` для `short_text` |
| `correct_answer` | `JSONB` | NOT NULL | `single_choice` — индекс; `multiple_choice` — массив индексов; `short_text` — массив допустимых строк (сравнение без учёта регистра и крайних пробелов) |
| `points` | `INTEGER` | NOT NULL, DEFAULT `1` | CHECK `> 0` |
| `position` | `INTEGER` | NOT NULL, DEFAULT `0` | |
| `created_at` | `TIMESTAMPTZ` | NOT NULL | |
| `updated_at` | `TIMESTAMPTZ` | NOT NULL | |

### 4.13 `quiz_attempts`

| Поле | Тип | Ограничения | Описание |
|---|---|---|---|
| `id` | `UUID` | PK | |
| `quiz_id` | `UUID` | FK → `quizzes.id` ON DELETE CASCADE, NOT NULL, INDEX | |
| `student_id` | `UUID` | FK → `users.id` ON DELETE CASCADE, NOT NULL, INDEX | |
| `attempt_number` | `INTEGER` | NOT NULL | Номер попытки с 1 |
| `status` | `VARCHAR(16)` | NOT NULL | `'in_progress' \| 'completed' \| 'expired'` |
| `started_at` | `TIMESTAMPTZ` | NOT NULL | |
| `expires_at` | `TIMESTAMPTZ` | NULLABLE | `started_at + time_limit_minutes` |
| `completed_at` | `TIMESTAMPTZ` | NULLABLE | |
| `answers` | `JSONB` | NULLABLE | Ответы студента: `{question_id: answer}` |
| `score` | `INTEGER` | NULLABLE | Набранные баллы |
| `max_score` | `INTEGER` | NOT NULL | Сумма `points` вопросов на момент старта |
| `passed` | `BOOLEAN` | NULLABLE | Результат по `passing_score` (или `NULL`, если порог не задан) |

**Ограничения:** UNIQUE `(quiz_id, student_id, attempt_number)`. **Индексы:** `ix_quiz_attempts_quiz_student` на `(quiz_id, student_id, started_at DESC)`.

### 4.14 `guardian_links`

| Поле | Тип | Ограничения | Описание |
|---|---|---|---|
| `id` | `UUID` | PK | |
| `guardian_id` | `UUID` | FK → `users.id` ON DELETE CASCADE, NOT NULL, INDEX | Пользователь с ролью `parent` |
| `student_id` | `UUID` | FK → `users.id` ON DELETE CASCADE, NOT NULL, INDEX | Пользователь с ролью `student` |
| `relation` | `VARCHAR(16)` | NOT NULL | `'parent' \| 'curator'` |
| `status` | `VARCHAR(16)` | NOT NULL, DEFAULT `'pending'` | `'pending' \| 'active' \| 'revoked'` |
| `created_at` | `TIMESTAMPTZ` | NOT NULL | |
| `confirmed_at` | `TIMESTAMPTZ` | NULLABLE | |
| `revoked_at` | `TIMESTAMPTZ` | NULLABLE | |

**Ограничения:** UNIQUE `(guardian_id, student_id)`. Повторный запрос после `revoked` переводит существующую запись в `pending` (без дублирования).

---

## 5. Безопасность, аутентификация и Rate Limiting

### 5.1 Детали аутентификации

- **Пароли:** Argon2id через `pwdlib[argon2]`. Минимальная длина — **15 символов** для аккаунта (однофакторная аутентификация, ориентир NIST SP 800-63B-4), максимум 128. Хэширование и проверка выполняются в ограниченном пуле потоков (`PASSWORD_HASH_MAX_WORKERS`, по умолчанию 4), чтобы не блокировать event loop.
- **Защита от перебора логина:** для несуществующего email проверяется dummy Argon2id-хэш; неверные учётные данные и деактивированный аккаунт возвращают одинаковый публичный ответ `401` с сообщением `Неверный email или пароль` (внутренний аудит различает причины).
- **JWT Access Token:** HS256, TTL **15 минут**, возвращается в JSON и хранится **только в памяти** фронтенда.
- **JWT Refresh Token:** TTL **7 дней**, передаётся в `httpOnly`, `SameSite=Lax`, `Secure` (в продакшене) cookie с путём `/api/v1/auth`. Claims: `sub`, `type="refresh"`, `jti`, `fam` (идентификатор семейства), `iat`, `exp`.
  - В Redis хранятся `refresh:{user_id}:{jti}` и `refresh:family:{user_id}:{fam}` (текущий `jti` семейства).
  - Ротация: старый `jti` удаляется, новый токен остаётся в том же семействе.
  - Повторное использование уже ротированного refresh-токена при существующем семействе считается reuse-атакой и отзывает всё семейство (текущий активный токен и сессию), не затрагивая другие независимые входы пользователя.
  - `logout` удаляет `jti` и семейство из Redis и очищает cookie.
  - Refresh-токены без claim `fam` (обратная совместимость) рассматриваются как отдельное семейство по `jti`.
- **API-ключи:** формат `shub_<32 случайных urlsafe-символа>` (`API_KEY_PREFIX`, `API_KEY_RANDOM_PART_LENGTH` в `Settings`). В БД хранится только SHA-256-хэш; открытый ключ показывается один раз при создании. Передаются через `X-API-Key: shub_...` или `Authorization: Bearer shub_...`.
- **Bootstrap администратора:** первый администратор создаётся CLI-командой `python -m app.cli create_admin --email ... --full-name ...` (пароль запрашивается интерактивно или передаётся `--password`), чтобы не открывать публичную регистрацию преподавателей и администраторов.

### 5.2 Роли и области доступа (Scopes) API-ключей

Роль пользователя ограничивает доступ всегда; API-ключ дополнительно ограничен своим набором scopes (пересечение прав роли и scopes). Недостаток scope или запрет по роли → `403 Forbidden`.

| Scope | Назначение |
|---|---|
| `courses:read` | Просмотр доступных курсов, модулей, материалов и публичного каталога |
| `courses:write` | Создание/изменение курсов, модулей, материалов (только `teacher`/`admin`) |
| `members:read` | Просмотр участников доступных курсов |
| `members:write` | Добавление/удаление участников курса (только `teacher`/`admin`) |
| `assignments:read` | Просмотр заданий, своих сдач и (для преподавателя) сдач студентов |
| `assignments:write` | Создание/изменение заданий (только `teacher`/`admin`) |
| `submissions:submit` | Сдача работ (только `student`) |
| `submissions:grade` | Проверка и оценивание работ (только `teacher`/`admin`) |
| `schedule:read` | Просмотр расписания и посещаемости по своей роли |
| `schedule:write` | Управление занятиями и отметками посещаемости (только `teacher`/`admin`) |
| `quizzes:read` | Просмотр тестов (студентам — без правильных ответов и только опубликованных) |
| `quizzes:write` | Создание/изменение тестов и вопросов (только `teacher`/`admin`) |
| `quizzes:take` | Прохождение тестов (только `student`) |
| `analytics:read` | Просмотр отчётов и аналитики по своей роли |
| `guardians:read` | Просмотр связей «родитель/куратор — студент» |
| `guardians:write` | Создание заявок, подтверждение и отзыв связей |

### 5.3 Rate Limiting (Redis)

| Сценарий | Шаблон ключа | Лимит по умолчанию |
|---|---|---|
| Публичный каталог курсов | `rl:public:{ip}` | 120 запросов / минуту |
| Регистрация / вход / refresh / logout | `rl:auth:{ip}` | 10 запросов / минуту |
| Запросы по API-ключу / MCP | `rl:apikey:{key_id}` | 120 запросов / минуту |
| Создание API-ключа | `rl:apikey:create:{user_id}` | 10 запросов / минуту |
| Загрузка файлов (материалы, сдачи) | `rl:upload:{user_id}` | 30 загрузок / час |
| Старт попытки теста | `rl:quiz:start:{user_id}` | 20 попыток / час |
| Создание заявки родителя/куратора | `rl:guardian:{user_id}` | 10 запросов / час |

Лимитер реализуется атомарным Lua-скриптом (INCR + EXPIRE + TIME). Все ответы с ограничением содержат `X-RateLimit-Limit`, `X-RateLimit-Remaining`, `X-RateLimit-Reset`; при `429` — дополнительно `Retry-After`. Заголовки добавляются и к успешным ответам, и к доменным ошибкам.

### 5.4 Валидация, роли и владение

- **Пароль:** 15–128 символов. **`full_name`:** 1–200 символов после `strip()`. **Email:** нормализуется в нижний регистр, валидируется регулярным выражением.
- **Slug курса:** `^[a-z0-9][a-z0-9-]{1,62}[a-z0-9]$` (3–64 символа), только нижний регистр; при отсутствии генерируется из `title` (латинизация кириллицы) с добавлением числового суффикса при коллизии. Регистронезависимая уникальность.
- **Зарезервированные slug (регистронезависимо):** `api`, `mcp`, `docs`, `redoc`, `openapi.json`, `health`, `ready`, `login`, `register`, `logout`, `dashboard`, `courses`, `catalog`, `materials`, `assignments`, `submissions`, `schedule`, `quizzes`, `analytics`, `children`, `keys`, `settings`, `admin`, `users`, `p`, `expired`, `404`, `403`, `assets`, `static`, `favicon.ico`, `robots.txt`, `sitemap.xml`, `metrics`, `uploads`.
- **URL (ссылочные материалы, `meeting_url`):** только схемы `http://` и `https://`, длина ≤ 2048, без пробелов и управляющих символов, корректный порт, запрет самоссылок на хост `BASE_URL`.
- **Разграничение доступа:** недостаток роли/scope → `403`; чужая или недоступная сущность → `404` (не раскрываем существование); родитель/куратор получает данные подопечного только при `status='active'` в `guardian_links`; студент видит только зачисленные курсы (`course_members.status != 'removed'`), преподаватель — курсы, где он владелец или участник с `member_role='teacher'`; администратор — все.
- **Строгие схемы:** публичная регистрация и публичные формы используют `ConfigDict(extra="forbid")`.
- **Сырые IP-адреса** никогда не сохраняются в PostgreSQL; для аудита/антиабуза допускается только солёный SHA-256-хэш (`IP_HASH_SALT`).
- **Единый формат ошибок:** `{"error": {"code": "...", "message": "...", "details": {...}}}`.
- **Продакшен-валидация секретов:** при `ENVIRONMENT=production` приложение не стартует, если `JWT_SECRET_KEY` короче 32 символов, `IP_HASH_SALT` короче 32, пароль PostgreSQL в `DATABASE_URL`/`POSTGRES_PASSWORD` пустой/короче 16 символов, `GRAFANA_ADMIN_PASSWORD` (если мониторинг используется) короче 16, либо значения содержат заглушки `change-me`, `secret`, `password` и т. п. Сообщения ошибок не содержат самих секретов.
- **Доверие к proxy:** Uvicorn принимает `X-Forwarded-For` только от IP Nginx (`FORWARDED_ALLOW_IPS`), Nginx и backend находятся в отдельной Docker-сети `edge` со статическими адресами.

### 5.5 Загрузка файлов

- Whitelist MIME-типов (константы в `app/core/consts.py`): PDF, DOC/DOCX, PPT/PPTX, XLS/XLSX, TXT, Markdown, CSV, JPEG, PNG, WEBP, GIF, ZIP. Исполняемые файлы, скрипты, HTML и SVG запрещены.
- Проверка расширения по белому списку и соответствия MIME; размер ограничен `MATERIAL_MAX_FILE_SIZE_MB` / `SUBMISSION_MAX_FILE_SIZE_MB` (по умолчанию 20 МБ), при превышении — `413`/`422` с кодом `file_too_large`.
- Ключ хранения — случайный UUID + разрешённое расширение; файлы лежат в `UPLOAD_DIR` в подкаталогах `materials/` и `submissions/`. Доступ к файлам — только через авторизованные эндпоинты скачивания с проверкой членства/владельца; публичной статики для загрузок нет. Заголовки отдачи: `Content-Disposition: attachment`, `X-Content-Type-Options: nosniff`, `Cache-Control: private, no-store`.
- Имя файла очищается (`basename`, удаление управляющих символов, ограничение длины). Защита от path traversal обеспечивается генерацией ключа и проверкой принадлежности пути каталогу хранилища. При удалении материала/сдачи/курса файл удаляется best-effort.

### 5.6 Структура ключей Redis

- `refresh:{user_id}:{jti}` → `"1"` (TTL 7 дней)
- `refresh:family:{user_id}:{fam}` → текущий `jti` семейства (TTL 7 дней)
- `catalog:public:version` → целочисленная версия кэша каталога
- `catalog:public:{version}:{query_hash}` → JSON страницы публичного каталога (TTL `CATALOG_CACHE_TTL_SECONDS`)
- `rl:...` → счётчик лимита с `EXPIRE`

---

## 6. Контракт API

Префикс API — `/api/v1`. Формат дат — ISO 8601 UTC. Пагинация: `{"items": [...], "total": N, "page": 1, "page_size": 20, "pages": M}`. Параметры `page` (≥ 1), `page_size` (1..100).

Если не указано иное, эндпоинты принимают **JWT** или **API-ключ** (с проверкой scope и роли). Эндпоинты `/api/v1/api-keys*` и `/api/v1/admin/users*` доступны только по JWT.

### 6.1 Проверка состояния

- `GET /health` → `{"status": "ok", "db": "ok", "redis": "ok", "storage": "ok"}`; при ошибке БД/Redis/недоступности каталога загрузок — `503` с соответствующими полями. Проверки вынесены в отдельные функции, чтобы тесты могли их подменять.

### 6.2 Аутентификация (`/api/v1/auth`)

- `POST /api/v1/auth/register` — `{email, password, full_name}` (`extra="forbid"`, роль всегда `student`) → `201` `{access_token, token_type, user}` + refresh cookie.
- `POST /api/v1/auth/login` — `{email, password}` → `200` `{access_token, token_type, user}` + refresh cookie.
- `POST /api/v1/auth/refresh` — по refresh cookie → `200` `{access_token, token_type}` + ротация cookie.
- `POST /api/v1/auth/logout` — отзыв refresh-сессии и очистка cookie → `204`.
- `GET /api/v1/auth/me` — JWT → `200` `UserResponse` `{id, email, full_name, role, is_active, created_at}`.
- `PATCH /api/v1/auth/me` — JWT → изменение `full_name` и/или пароля (`current_password` + `new_password` при смене пароля; при успехе остальные refresh-сессии, кроме текущей, отзываются) → `200` `UserResponse`.

### 6.3 Публичный каталог (`/api/v1/public/courses`)

- `GET /api/v1/public/courses?search=&page=&page_size=` — только `status='published'` и `visibility='public'`; поиск по `title`/`description` (`ilike`); ответ — страница `PublicCourseResponse` `{id, slug, title, description, owner_name, updated_at}`; кэшируется в Redis с версионированием.
- `GET /api/v1/public/courses/{slug}` — карточка курса: `{id, slug, title, description, owner_name, modules: [{id, title, description}]}`; без материалов, файлов и участников. Неопубликованный/приватный/несуществующий → `404`.

### 6.4 Курсы и участники (`/api/v1/courses`)

- `GET /api/v1/courses` (`courses:read`) — ролевой список: студент — зачисленные; преподаватель — свои и со-преподаваемые; администратор — все; фильтры `search`, `status`, `visibility`, пагинация.
- `POST /api/v1/courses` (`courses:write`, роли `teacher`/`admin`) — `{title, description?, slug?, visibility?}` → `201` `CourseResponse` (`status='draft'`). Владелец автоматически добавляется участником-преподавателем. Инвалидирует кэш каталога при публикации.
- `GET /api/v1/courses/{course_id}` (`courses:read`) — `CourseResponse` с доступом по роли/членству; включает `modules` (кратко) и счётчики `members_count`, `assignments_count`, `quizzes_count`.
- `PATCH /api/v1/courses/{course_id}` (`courses:write`) — владелец курса или администратор: `title?`, `description?`, `slug?`, `status?`, `visibility?` → `200`.
- `DELETE /api/v1/courses/{course_id}` (`courses:write`) — владелец или администратор → `204` (каскадно удаляются модули, материалы, задания, сдачи, занятия, посещаемость, тесты, попытки; файлы удаляются best-effort).
- `POST /api/v1/courses/{course_id}/enroll` (`courses:read`, роль `student`) — самостоятельная запись на `published` + `public` курс → `201`; повторная запись идемпотентна; закрытый/неопубликованный курс → `404`.
- `GET /api/v1/courses/{course_id}/members` (`members:read`) — преподаватель/администратор: список участников; студент видит только преподавателей курса.
- `POST /api/v1/courses/{course_id}/members` (`members:write`) — `{email, member_role: "teacher" | "student"}` → `201`; роль пользователя должна соответствовать `member_role` (преподаватель/админ для `teacher`, студент для `student`), иначе `409`/`422`; дубликат → `409`.
- `DELETE /api/v1/courses/{course_id}/members/{user_id}` (`members:write`) — исключение участника (`status='removed'`), владельца исключить нельзя (`409`) → `204`.

### 6.5 Модули и материалы

- `POST /api/v1/courses/{course_id}/modules` (`courses:write`) — `{title, description?, position?}` → `201` `ModuleResponse`.
- `PATCH /api/v1/courses/{course_id}/modules/{module_id}` (`courses:write`) — `{title?, description?, position?}` → `200`.
- `DELETE /api/v1/courses/{course_id}/modules/{module_id}` (`courses:write`) — `204`; материалы/задания/тесты модуля не удаляются, а теряют привязку (`module_id = NULL`).
- `GET /api/v1/courses/{course_id}/materials` (`courses:read`) — материалы курса, доступно участникам курса (студентам — только активным), преподавателю/админу; фильтры `module_id`, сортировка по `position`.
- `POST /api/v1/courses/{course_id}/materials` (`courses:write`) — текстовый или ссылочный материал: `{type: "text" | "link", title, content?, url?, module_id?, position?}` → `201` `MaterialResponse`. Для `file` используется отдельная загрузка. Проверки согласованности полей по типу.
- `POST /api/v1/courses/{course_id}/materials/upload` (`courses:write`, rate limit `rl:upload`) — `multipart/form-data`: поля `title`, `module_id?`, `position?`, `file` → `201` `MaterialResponse` (`type='file'`).
- `GET /api/v1/materials/{material_id}/download` (`courses:read`) — только участникам курса/преподавателю/админу; отдаёт файл с `Content-Disposition: attachment` и `Cache-Control: private, no-store`; для `text`/`link` → `404`/`409` (не файл).
- `PATCH /api/v1/materials/{material_id}` (`courses:write`) — `{title?, content?, url?, module_id?, position?}` → `200` (для `file` метаданные, файл не заменяется).
- `DELETE /api/v1/materials/{material_id}` (`courses:write`) — `204`, файл удаляется best-effort.

### 6.6 Задания и сдачи

- `GET /api/v1/courses/{course_id}/assignments` (`assignments:read`) — участникам курса; пагинация, сортировка по `due_at`.
- `POST /api/v1/courses/{course_id}/assignments` (`assignments:write`) — `{title, description?, module_id?, due_at?, max_score?, allow_late?}` → `201` `AssignmentResponse`.
- `GET /api/v1/assignments/{assignment_id}` (`assignments:read`) — участникам курса/преподавателю/админу; для студента включает `my_submission` (если есть).
- `PATCH /api/v1/assignments/{assignment_id}` (`assignments:write`) — `{title?, description?, module_id?, due_at?, max_score?, allow_late?}` → `200`.
- `DELETE /api/v1/assignments/{assignment_id}` (`assignments:write`) — `204` (сдачи и файлы удаляются).
- `GET /api/v1/assignments/{assignment_id}/submission` (`assignments:read`, роль `student`) — своя сдача или `404`.
- `POST /api/v1/assignments/{assignment_id}/submission` (`submissions:submit`, роль `student`) — сдача/повторная сдача: JSON `{content?}` или `multipart/form-data` с `content?` и `file?`. Должны быть переданы текст и/или файл, иначе `422`. После `due_at` при `allow_late=false` → `409` с кодом `deadline_passed`; при `allow_late=true` выставляется `is_late=true` и возвращённый балл не ограничивается. Уже оценённая сдача не перезаписывается (`409` `already_graded`). Ответ `201`/`200` `SubmissionResponse`.
- `GET /api/v1/assignments/{assignment_id}/submissions` (`assignments:read`, `teacher`/`admin`) — все сдачи задания с пагинацией и фильтром `status`.
- `PATCH /api/v1/submissions/{submission_id}/grade` (`submissions:grade`, `teacher`/`admin`) — `{score, feedback?}`: `0 ≤ score ≤ assignment.max_score`, статус → `graded`, фиксируются `graded_by`, `graded_at` → `200` `SubmissionResponse`.
- `GET /api/v1/submissions/{submission_id}/download` (`assignments:read`) — файл сдачи доступен студенту-автору, преподавателю курса, администратору.

`SubmissionResponse`: `{id, assignment_id, student_id, student_name, content, file_name, mime_type, file_size, status, is_late, submitted_at, updated_at, score, feedback, graded_by, graded_at}` (без `file_key`).

### 6.7 Расписание и посещаемость

- `GET /api/v1/schedule?from=&to=&course_id=` (`schedule:read`) — ролевой список занятий: студент — занятия своих курсов; преподаватель — занятия своих курсов; родитель — занятия курсов подопечных (по активным связям); администратор — все. Диапазон `from`/`to` обязателен или по умолчанию 7 дней; максимум 366 дней. Для студента/родителя к занятию добавляется статус посещаемости подопечного/свой.
- `POST /api/v1/courses/{course_id}/lessons` (`schedule:write`) — `{title, description?, starts_at, ends_at, format: "offline" | "online", location?, meeting_url?, teacher_id?}` → `201` `LessonResponse`; проверки `ends_at > starts_at`, полей формата, `teacher_id` — участник-преподаватель курса.
- `PATCH /api/v1/lessons/{lesson_id}` (`schedule:write`) — частичное обновление полей занятия → `200`.
- `DELETE /api/v1/lessons/{lesson_id}` (`schedule:write`) — `204` (посещаемость каскадно удаляется).
- `GET /api/v1/lessons/{lesson_id}/attendance` (`schedule:read`, `teacher`/`admin`) — список студентов курса с отметками (или `null`, если не отмечено).
- `PUT /api/v1/lessons/{lesson_id}/attendance` (`schedule:write`, `teacher`/`admin`) — `{records: [{student_id, status, comment?}]}`: bulk-upsert посещаемости; студенты должны быть активными участниками курса, иначе `422`; ответ — актуальный список отметок.

### 6.8 Тесты и квизы

- `GET /api/v1/courses/{course_id}/quizzes` (`quizzes:read`) — преподаватель/админ видят все тесты курса; студенты — только `published` в окне доступности; пагинация.
- `POST /api/v1/courses/{course_id}/quizzes` (`quizzes:write`, `teacher`/`admin`) — `{title, description?, module_id?, time_limit_minutes?, max_attempts?, passing_score?, shuffle_questions?, available_from?, available_until?}` → `201` `QuizResponse`.
- `GET /api/v1/quizzes/{quiz_id}` (`quizzes:read`) — преподаватель/админ получают тест с вопросами и правильными ответами; студент — только если тест `published`, доступен по окну и курс активен, вопросы без `correct_answer` (с перемешиванием при `shuffle_questions=true`).
- `PATCH /api/v1/quizzes/{quiz_id}` (`quizzes:write`) — метаданные теста → `200`.
- `DELETE /api/v1/quizzes/{quiz_id}` (`quizzes:write`) — `204` (вопросы и попытки каскадно удаляются).
- `POST /api/v1/quizzes/{quiz_id}/questions` (`quizzes:write`) — `{type, prompt, options?, correct_answer, points?, position?}` → `201` `QuestionResponse` (для преподавателя с ответами). Валидация: `single_choice` — ≥ 2 вариантов, `correct_answer` — один индекс; `multiple_choice` — ≥ 2 вариантов, массив непустых уникальных индексов; `short_text` — `options=[]`, `correct_answer` — непустой массив строк.
- `PATCH /api/v1/questions/{question_id}` (`quizzes:write`) — частичное обновление вопроса → `200`.
- `DELETE /api/v1/questions/{question_id}` (`quizzes:write`) — `204`.
- `POST /api/v1/quizzes/{quiz_id}/attempts` (`quizzes:take`, роль `student`, rate limit `rl:quiz:start`) — старт новой попытки: проверки публикации, окна доступности, лимита попыток (`409` `attempts_exhausted`), активной незавершённой попытки (возвращается она же) → `201` `AttemptResponse` `{id, quiz_id, attempt_number, status, started_at, expires_at, max_score, questions: [{id, type, prompt, options, points}]}`.
- `GET /api/v1/quiz-attempts/{attempt_id}` (`quizzes:take`/`quizzes:read` по роли) — студент видит свою попытку; после завершения — `score`, `max_score`, `passed`, `completed_at`; преподаватель/админ видят любую попытку своего курса с ответами студента.
- `POST /api/v1/quiz-attempts/{attempt_id}/submit` (`quizzes:take`, студент-владелец) — `{answers: {question_id: answer}}`. Если время вышло (`now > expires_at`) — попытка переводится в `expired`, ответ `409` с кодом `attempt_expired`; иначе автопроверка (частичный балл за `multiple_choice` не начисляется — балл за вопрос начисляется только при полном совпадении; `short_text` сравнивается без учёта регистра и крайних пробелов), статус `completed`, `passed` вычисляется по `passing_score` → `200` `AttemptResultResponse`.
- `GET /api/v1/quizzes/{quiz_id}/attempts` (`quizzes:read`) — преподаватель/админ видят все попытки студентов курса; студент — только свои.

### 6.9 Связи «родитель/куратор — студент»

- `GET /api/v1/guardian-links` (`guardians:read`) — родитель/куратор видит свои заявки и связи; студент — входящие запросы и активные связи; администратор — все с фильтрами `status`, `student_id`, `guardian_id`.
- `POST /api/v1/guardian-links` (`guardians:write`, роль `parent`, rate limit `rl:guardian`) — `{student_email, relation: "parent" | "curator"}` → `201` `GuardianLinkResponse` (`status='pending'`). Если студент с таким email не найден — `404`; повторная заявка при `revoked` переводит запись в `pending`; при `pending`/`active` — `409`.
- `POST /api/v1/guardian-links/{link_id}/confirm` (`guardians:write`, роль `student`) — подтверждает входящую заявку своему аккаунту → `200`, `status='active'`, `confirmed_at`.
- `DELETE /api/v1/guardian-links/{link_id}` (`guardians:write`) — отзыв родителем/куратором, студентом или администратором → `204`, `status='revoked'`, `revoked_at`.

`GuardianLinkResponse`: `{id, guardian_id, guardian_name, student_id, student_name, relation, status, created_at, confirmed_at, revoked_at}`.

### 6.10 Аналитика и отчёты

Параметры `from`, `to`, `tz` (IANA, по умолчанию `UTC`); период ограничен 366 днями, даты не раньше `1970-01-01` и не в будущем, иначе `422` `invalid_query`. Все отчёты доступны с JWT или API-ключом со scope `analytics:read` и проверкой роли/членства.

- `GET /api/v1/analytics/courses/{course_id}?from=&to=&tz=` — преподаватель курса/админ. Ответ:
  - `period` `{from, to, tz}`
  - `students_count`, `assignments` `{total, submissions, graded, average_score_percent}`, `attendance` `{lessons, present, absent, late, excused, attendance_rate}`, `quizzes` `{attempts, average_score_percent, passed_rate}`
  - `students`: `[{student_id, full_name, submissions_done, submissions_graded, average_score_percent, attendance_rate, quiz_average_percent}]`
- `GET /api/v1/analytics/students/{student_id}?from=&to=&tz=` — сам студент, активный родитель/куратор, преподаватель любого курса студента или админ. Ответ: `period`, `courses`: `[{course_id, title, average_score_percent, attendance_rate, quiz_average_percent, submissions_done, submissions_total}]`, `attendance` `{present, absent, late, excused, attendance_rate}`, `assignments`: `[{assignment_id, title, course_id, submitted_at, is_late, score, max_score, status}]`, `quizzes`: `[{quiz_id, title, course_id, attempts, best_score_percent, passed}]`.
- `GET /api/v1/analytics/overview?from=&to=&tz=` — только `admin` (+ scope `analytics:read`): `{users: {students, teachers, parents, admins, active}, courses: {total, published, draft, archived}, assignments_count, submissions_count, quizzes_count, attendance_rate}`.

### 6.11 API-ключи (`/api/v1/api-keys`)

Доступно **только по JWT** (API-ключи не могут управлять API-ключами).

- `GET /api/v1/api-keys` — список своих ключей (метаданные без `plain_key`/`key_hash`), новые сверху.
- `POST /api/v1/api-keys` — `{name, scopes, expires_at?}` (rate limit `rl:apikey:create`) → `201` `{key: ApiKeyResponse, plain_key: "shub_..."}`; `plain_key` возвращается **единожды**; scopes валидируются по списку §5.2; `expires_at` должен быть в будущем.
- `DELETE /api/v1/api-keys/{key_id}` — отзыв своего ключа (идемпотентно) → `204`.

### 6.12 Администрирование пользователей (`/api/v1/admin/users`)

Доступно **только по JWT с ролью `admin`** (API-ключи не допускаются).

- `GET /api/v1/admin/users?search=&role=&is_active=&page=&page_size=` — пагинированный список пользователей.
- `POST /api/v1/admin/users` — `{email, password, full_name, role: "student" | "teacher" | "admin" | "parent"}` → `201` `UserResponse` (без хэша пароля).
- `PATCH /api/v1/admin/users/{user_id}` — `{full_name?, role?, is_active?}` → `200`; нельзя деактивировать или понизить роль последнего активного администратора (`409`).

---

## 7. Спецификация MCP-сервера (`/mcp`)

Встроен внутрь FastAPI на базе официального Python SDK `mcp` (транспорт **Streamable HTTP** по адресу `/mcp`, `TransportSecuritySettings(enable_dns_rebinding_protection=False)` — сервис за Nginx).

### 7.1 Аутентификация

- Каждый запрос к `/mcp` обязан содержать валидный API-ключ в заголовке `Authorization: Bearer shub_...` или `X-API-Key: shub_...`.
- Отсутствующий, неверный, отозванный или просроченный ключ → `401 Unauthorized` в едином JSON-формате.
- На ключ действует лимит `rl:apikey:{key_id}` → `429` с `Retry-After`.
- Каждый инструмент проверяет `scopes` ключа и роль владельца; при нехватке прав возвращается понятная ошибка инструмента (`ToolError`).
- Курсы, созданные через MCP, помечаются `created_via='mcp'`; аудит пишет `mcp.tool_call` без аргументов и персональных данных.
- Все инструменты переиспользуют сервисы напрямую (без HTTP-вызовов к самому себе).

### 7.2 Инструменты MCP

| Имя инструмента | Требуемый scope | Параметры | Возвращаемое значение |
|---|---|---|---|
| `list_courses` | `courses:read` | `page?`, `page_size?`, `search?` | Доступные владельцу ключа курсы с пагинацией |
| `get_course` | `courses:read` | `course_id` или `slug` | Курс с модулями и краткими счётчиками |
| `create_course` | `courses:write` | `title`, `description?`, `slug?`, `visibility?` | Созданный курс (`created_via='mcp'`) |
| `add_material` | `courses:write` | `course_id`, `module_id?`, `type` (`text`/`link`), `title`, `content?`, `url?` | Созданный материал (файлы через MCP не передаются) |
| `list_assignments` | `assignments:read` | `course_id`, `page?`, `page_size?` | Список заданий курса |
| `create_assignment` | `assignments:write` | `course_id`, `title`, `description?`, `due_at?`, `max_score?`, `allow_late?` | Созданное задание |
| `submit_assignment` | `submissions:submit` | `assignment_id`, `content` | Сдача/обновление текстовой сдачи |
| `grade_submission` | `submissions:grade` | `submission_id`, `score`, `feedback?` | Оценённая сдача |
| `get_schedule` | `schedule:read` | `from?`, `to?`, `course_id?` | Занятия доступных курсов (для роли владельца ключа) |
| `list_quizzes` | `quizzes:read` | `course_id` | Тесты курса (для студента — без правильных ответов) |
| `get_analytics_report` | `analytics:read` | `course_id?` или `student_id?`, `from?`, `to?`, `tz?` | Отчёт по курсу, студенту или обзор (для админа) |

---

## 8. Переменные окружения (`.env.example`)

```env
# Приложение
APP_NAME=StudyHub
ENVIRONMENT=development           # development | production
LOG_LEVEL=INFO                    # DEBUG | INFO | WARNING | ERROR
BASE_URL=http://localhost:8080    # Публичный URL сервиса
CORS_ORIGINS=http://localhost:5173,http://localhost:8080

# Секреты и параметры JWT / API-ключей (в продакшене сгенерируйте криптостойкие значения;
# значения change-me... и studyhub отклоняются production-валидацией backend)
JWT_SECRET_KEY=change-me-super-secret-jwt-key
JWT_ALGORITHM=HS256
ACCESS_TOKEN_EXPIRE_MINUTES=15
REFRESH_TOKEN_EXPIRE_DAYS=7
API_KEY_PREFIX=shub_
API_KEY_RANDOM_PART_LENGTH=32
API_KEY_DISPLAY_LENGTH=12
API_KEY_LAST_USED_THROTTLE_SECONDS=60
IP_HASH_SALT=change-me-random-salt-for-ip-hashing
PASSWORD_HASH_MAX_WORKERS=4

# База данных и Redis
DATABASE_URL=postgresql+asyncpg://studyhub:studyhub@db:5432/studyhub
REDIS_URL=redis://redis:6379/0
# В production POSTGRES_PASSWORD обязателен (пустое значение разрешено только для dev)
POSTGRES_PASSWORD=

# Файловое хранилище
UPLOAD_DIR=/data/uploads
MATERIAL_MAX_FILE_SIZE_MB=20
SUBMISSION_MAX_FILE_SIZE_MB=20

# Оценки преподавателей
TEACHER_RATING_MIN_COUNT=5

# Кэширование каталога и лимиты аналитики
CATALOG_CACHE_TTL_SECONDS=60
ANALYTICS_MAX_RANGE_DAYS=366

# Rate limiting (Redis): число запросов и окно в секундах
PUBLIC_RATE_LIMIT=120
PUBLIC_RATE_WINDOW_SECONDS=60
AUTH_RATE_LIMIT=10
AUTH_RATE_WINDOW_SECONDS=60
API_KEY_RATE_LIMIT=120
API_KEY_RATE_WINDOW_SECONDS=60
API_KEY_CREATE_RATE_LIMIT=10
API_KEY_CREATE_RATE_WINDOW_SECONDS=60
UPLOAD_RATE_LIMIT=30
UPLOAD_RATE_WINDOW_SECONDS=3600
QUIZ_START_RATE_LIMIT=20
QUIZ_START_RATE_WINDOW_SECONDS=3600
GUARDIAN_REQUEST_RATE_LIMIT=10
GUARDIAN_REQUEST_RATE_WINDOW_SECONDS=3600

# Sentry / GlitchTip (пусто — отключено)
SENTRY_DSN=
SENTRY_RELEASE=studyhub-backend@0.1.0
SENTRY_TRACES_SAMPLE_RATE=0

# OpenTelemetry / Tempo
OTEL_ENABLED=false
OTEL_SERVICE_NAME=studyhub-backend
OTEL_EXPORTER_OTLP_ENDPOINT=http://tempo:4318/v1/traces
OTEL_TRACES_SAMPLE_RATIO=1.0

# Мониторинг (docker-compose.monitoring.yml)
GRAFANA_ADMIN_USER=admin
GRAFANA_ADMIN_PASSWORD=            # обязателен для запуска Grafana; не change-me...
GRAFANA_PORT=3000
ALERT_WEBHOOK_URL=

# Docker-сеть Nginx → backend (меняйте парой при конфликте подсети)
# STUDYHUB_EDGE_SUBNET=172.31.250.0/24
# STUDYHUB_NGINX_EDGE_IP=172.31.250.10

# Фронтенд (при сборке)
VITE_API_BASE_URL=
VITE_SENTRY_DSN=
VITE_SENTRY_ENVIRONMENT=development
VITE_SENTRY_TRACES_SAMPLE_RATE=0
```

---

## 9. Поэтапный план разработки

Каждый этап самодостаточен и содержит **цель**, **задачи** и **критерии готовности (DoD)**. До перехода к следующему этапу все проверки (включая `ruff`, `mypy`, `radon`, `pytest`, `npm run typecheck`, `npm run build` для затронутых частей) должны быть зелёными.

---

### Этап 0 — Инициализация репозитория и инфраструктурный скелет

**Цель:** запускаемый пустой стек FastAPI + Vue 3 + PostgreSQL + Redis + файловое хранилище через Docker Compose.
- **Задачи:**
  1. Создать `.gitignore`, `.env.example` (по §8), `backend/pyproject.toml` (зависимости, `ruff`, `mypy`, `pytest`, `radon`), `backend/Dockerfile`, `frontend/Dockerfile`.
  2. Поднять минимальное FastAPI-приложение (`app/main.py`, `app/core/config.py`, `app/core/database.py`, `app/core/redis.py`, `app/core/files.py`, `app/api/v1/health.py`) с проверками `db`, `redis`, `storage`.
  3. Инициализировать Vue 3 + TypeScript + Vite + Tailwind CSS в `frontend/` (тёмная тема через class-стратегию).
  4. Настроить `docker-compose.yml` (`db`, `redis`, `backend`, `frontend`, `nginx`, volume для `./data/uploads`), `nginx/nginx.conf`; пробросить Postgres на `127.0.0.1:15432` и Redis на `127.0.0.1:16379` для локальных тестов.
  5. Настроить Alembic (`alembic.ini`, асинхронный `alembic/env.py`, импорт `app.models`).
- **DoD:**
  - `docker compose up --build` запускается без ошибок; `GET http://localhost:8080/health` → `200` с `db: "ok"`, `redis: "ok"`, `storage: "ok"`.
  - Фронтенд открывается по `http://localhost:8080`.
  - `pytest` проходит на `test_health.py`; `ruff check`, `mypy`, `radon cc app -s -n C` чисты.

---

### Этап 1 — Модели БД, миграции и ядро безопасности

**Цель:** полная схема PostgreSQL и базовые криптографические, файловые и валидационные примитивы.
- **Задачи:**
  1. Реализовать все 14 ORM-моделей из §4 с индексами и ограничениями (включая функциональный уникальный индекс на `lower(slug)`).
  2. Создать **14 отдельных последовательных миграций Alembic** (`0001`–`0014`, по одной таблице, в порядке зависимостей из §4).
  3. Реализовать `app/core/security.py`: синхронные и асинхронные (через ограниченный `ThreadPoolExecutor`) Argon2id-функции, dummy-хэш, выпуск/декодирование access/refresh JWT с `fam`, генерацию API-ключей `shub_...` и SHA-256, солёный хэш IP.
  4. Реализовать `app/core/reserved.py`: валидацию slug и зарезервированных slug, URL-валидацию (http/https, длина, порт, самоссылки), проверку пароля, whitelist MIME-типов и расширений.
  5. Реализовать `app/core/files.py`: сохранение/удаление/поиск файлов в `UPLOAD_DIR` по случайному ключу с защитой от path traversal и санитизацией имени.
  6. Реализовать иерархию исключений `app/core/exceptions.py`, единый JSON-формат ошибок и `register_exception_handlers` в `app/core/utils.py`.
- **DoD:**
  - В `alembic/versions/` ровно 14 миграций; `alembic upgrade head`, пошаговый `alembic downgrade -1`, полный `alembic downgrade base` и `alembic upgrade head` работают чисто.
  - Юнит-тесты покрывают Argon2id (sync/async, dummy), JWT (access/refresh/fam, истечение), API-ключи, хэш IP, slug/URL/файлы, исключения и единый формат ошибок.

---

### Этап 2 — Rate limiter, аутентификация JWT и управление пользователями

**Цель:** полный жизненный цикл аккаунта, роли и bootstrap администратора.
- **Задачи:**
  1. Реализовать `app/core/rate_limit.py` (атомарный Lua-скрипт, заголовки `X-RateLimit-*`, `429` + `Retry-After`).
  2. Реализовать `app/services/auth_service.py` и `app/api/v1/auth.py`: `register` (только `student`, `extra="forbid"`), `login` (dummy-хэш, единый ответ для неверных данных/неактивного аккаунта), `refresh` с ротацией и семействами, `logout`, `me`, `PATCH /auth/me`.
  3. Настроить refresh cookie (`httpOnly`, `SameSite=Lax`, `Secure` в production, путь `/api/v1/auth`).
  4. Реализовать `app/cli.py` с командой `create_admin` (bootstrap первого администратора).
  5. Реализовать `app/services/user_service.py` и `app/api/v1/users.py` (`/admin/users`: список, создание, изменение; защита последнего активного администратора).
  6. Реализовать `app/api/deps.py`: `get_current_user` (JWT), `require_role`, базовые зависимости ролей.
- **DoD:**
  - Интеграционные тесты: `register → login → me → refresh (ротация) → повтор старого refresh (reuse-детект) → logout`; независимые сессии не отзывают друг друга при reuse; неактивный аккаунт и неверный пароль дают одинаковый публичный `401`.
  - Администратор создаётся CLI; `admin` управляет пользователями, обычный пользователь получает `403`; нельзя деактивировать последнего администратора.
  - Тест лимитера: `429`, `Retry-After` и заголовки `X-RateLimit-*`.

---

### Этап 3 — Курсы, участники и публичный каталог

**Цель:** CRUD курсов, членство, самостоятельная запись студентов и публичный каталог с кэшем.
- **Задачи:**
  1. Реализовать `app/services/course_service.py`: создание курса (владелец автоматически участник-`teacher`), slug-генерация/валидация/уникальность, изменение, удаление, ролевой список, проверки доступа (владелец/участник-преподаватель/админ/студент).
  2. Реализовать участников: добавление по email с проверкой соответствия роли, исключение (`status='removed'`), самостоятельная запись на `published`+`public` курс.
  3. Реализовать публичный каталог (`app/api/v1/public_courses.py`) с поиском, пагинацией, rate limit `rl:public` и версионируемым кэшем в Redis (инвалидация при изменении/публикации/удалении курса).
  4. Добавить аудит событий `course.create/update/delete`, `member.add/remove`.
  5. Проставить `created_via` по способу создания: `web` для JWT, `api_key`/`mcp` — параметр сервиса, подключаемый на этапах 10–11.
- **DoD:**
  - Тесты ролевого доступа: студент не создаёт/не меняет/не удаляет курсы (`403`), преподаватель управляет только своими (`404` на чужие), админ — всеми; чужие/недоступные курсы → `404`.
  - Slug уникален без учёта регистра, зарезервированные и невалидные slug отклоняются; конфликт → `409`.
  - Публичный каталог показывает только `published`+`public`, не раскрывает материалы; повторный запрос обслуживается из кэша, публикация/изменение/удаление инвалидируют кэш.
  - Аудит-события курсов и участников пишутся без секретов/PII.

---

### Этап 4 — Учебные модули и материалы

**Цель:** структура курса и материалы трёх типов с безопасной загрузкой и выдачей файлов.
- **Задачи:**
  1. Реализовать `app/services/material_service.py`: CRUD модулей (порядок `position`, удаление с `module_id=NULL` у материалов/заданий/тестов), материалы `text`/`link`/`file`, согласованность полей по типу.
  2. Реализовать загрузку файлов `POST /api/v1/courses/{course_id}/materials/upload` с multipart, проверкой whitelist MIME/расширения и размера, санитизацией имени, rate limit `rl:upload`, сохранением в `UPLOAD_DIR/materials/`.
  3. Реализовать авторизованное скачивание файлов (`GET /api/v1/materials/{material_id}/download`) с проверкой членства и заголовками безопасности; удаление материала/курса удаляет файл best-effort.
  4. Добавить аудит `material.create/upload/update/delete`.
- **DoD:**
  - Студент зачисленного курса читает материалы и скачивает файлы; посторонний пользователь получает `404`; гость — `401`.
  - Загрузка запрещённого типа/слишком большого файла отклоняется (`422`/`413`); имя файла не содержит путей и управляющих символов; скачивание доступно только через эндпоинт (нет публичной статики).
  - Удаление материала/курса удаляет файл; тесты покрывают `text`/`link`/`file`, модули и порядок.

---

### Этап 5 — Задания, сдачи и оценивание

**Цель:** полный цикл «задание → сдача → проверка».
- **Задачи:**
  1. Реализовать `app/services/assignment_service.py`: CRUD заданий преподавателем/админом курса, выдача заданий участникам, проверка `due_at`/`allow_late`/`max_score`.
  2. Реализовать сдачи: студент сдаёт текст и/или файл (`multipart` или JSON), повторная сдача до оценивания; при просрочке `deadline_passed` (`409`) или `is_late=true`; оценённая сдача не перезаписывается (`409`); хранение файлов в `UPLOAD_DIR/submissions/`.
  3. Реализовать проверку: список сдач задания, оценивание `score` в диапазоне `0..max_score`, `feedback`, `graded_by`/`graded_at`, скачивание файла сдачи по правам.
  4. Добавить аудит `assignment.create/update/delete`, `submission.submit/grade`.
- **DoD:**
  - Студент видит и сдаёт только задания своих курсов; чужие сдачи/задания → `404`; преподаватель проверяет только свои курсы.
  - Просрочка без `allow_late` → `409`; с `allow_late` → `is_late=true`; оценка вне диапазона → `422`; повторная сдача после оценки → `409`.
  - Файлы сдач недоступны посторонним и удаляются при удалении задания/курса; аудит без содержимого работ.

---

### Этап 6 — Расписание занятий и посещаемость

**Цель:** управление занятиями и отметками посещаемости с ролевым доступом.
- **Задачи:**
  1. Реализовать `app/services/schedule_service.py`: CRUD занятий преподавателем/админом курса, валидация времени и полей формата (`offline`/`online`), проверка `teacher_id`.
  2. Реализовать ролевую выдачу расписания (`GET /api/v1/schedule`) для студента, преподавателя, родителя (по активным связям), админа с ограничением диапазона дат.
  3. Реализовать bulk-отметку посещаемости (`PUT /lessons/{id}/attendance`) с проверкой активных студентов курса и комментариев; чтение отметок преподавателем/админом.
  4. Добавить аудит `lesson.create/update/delete`, `attendance.mark`.
- **DoD:**
  - Тесты CRUD занятий, валидации `ends_at > starts_at` и форматов; расписание отдаёт корректные занятия для каждой роли; родитель не видит чужие курсы/занятия.
  - Bulk-отметка обновляет/создаёт записи, отклоняет не-студентов курса (`422`); удаление занятия каскадно удаляет посещаемость.

---

### Этап 7 — Тесты и квизы

**Цель:** конструктор тестов, прохождение с серверным таймером и автопроверка.
- **Задачи:**
  1. Реализовать `app/services/quiz_service.py`: CRUD тестов и вопросов, валидация вопросов по типам, статусы `draft/published/archived`, окно доступности, лимит попыток, `passing_score`.
  2. Реализовать старт попытки (`POST /quizzes/{id}/attempts`) с rate limit `rl:quiz:start`, проверками публикации/окна/лимита, возвратом вопросов без правильных ответов (с перемешиванием).
  3. Реализовать завершение попытки: серверная проверка `expires_at`, автопроверка `single_choice`/`multiple_choice`/`short_text`, расчёт `score`/`passed`, статусы `completed`/`expired`.
  4. Реализовать выдачу попыток преподавателю (с ответами студентов) и студенту (свои результаты); скрывать `correct_answer` от студентов всегда.
  5. Добавить аудит `quiz.create/update/delete`, `quiz_attempt.start/submit`.
- **DoD:**
  - Тесты автопроверки всех типов, частичного/полного совпадения, `passed` при `passing_score`, исчерпания попыток (`409`), просроченной попытки (`expired`/`409`), окна доступности.
  - Ответы студентам и в списках никогда не содержат `correct_answer`; чужие попытки недоступны (`404`); преподаватель видит попытки только своих курсов.
  - Повторный старт при активной незавершённой попытке возвращает её же; rate limit старта работает.

---

### Этап 8 — Связи «родитель/куратор — студент»

**Цель:** безопасный механизм подтверждаемых связей и доступа родителя/куратора к данным подопечных.
- **Задачи:**
  1. Реализовать `app/services/guardian_service.py`: заявка родителя по email студента (rate limit `rl:guardian`), подтверждение студентом, отзыв любой стороной/админом, повторная заявка после `revoked`, список связей по роли.
  2. Внедрить проверку активной связи в сервисы расписания и аналитики: родитель/куратор получает доступ к успеваемости, расписанию, посещаемости и сдачам (оценки) только подопечных при `status='active'`.
  3. Исключить для роли `parent` доступ к материалам, файлам курса и чатам (их нет); проверить все существующие эндпоинты.
  4. Добавить аудит `guardian.request/confirm/revoke`.
- **DoD:**
  - Тесты переходов `pending → active → revoked → pending`; повторная активная заявка → `409`; заявка на несуществующего студента → `404`.
  - До подтверждения и после отзыва родитель получает `404` на данные подопечного; после подтверждения видит расписание, оценки и аналитику подопечного, но не материалы/файлы и не данные других студентов.

---

### Этап 9 — Аналитика и отчёты

**Цель:** агрегированные отчёты по курсу, студенту и обзор для администратора с корректными ролями и периодами.
- **Задачи:**
  1. Реализовать `app/services/analytics_service.py` и SQL-запросы в `app/services/utils.py`: агрегаты по заданиям/сдачам, посещаемости, попыткам тестов, разбивка по студентам.
  2. Реализовать валидацию периода (`from`, `to`, `tz` через `ZoneInfo`, максимум 366 дней, не раньше 1970-01-01, не в будущем) с ошибкой `422 invalid_query`.
  3. Реализовать эндпоинты §6.10 с проверкой прав: курс — преподаватель/админ; студент — сам, активный родитель/куратор, преподаватель его курсов, админ; обзор — только админ.
  4. Покрыть тестами расчёты, таймзоны, граничные периоды и разграничение доступа.
- **DoD:**
  - Тесты подтверждают корректность всех агрегатов на подготовленных данных, заполнение нулями/пустыми списками и валидацию периода.
  - Родитель без активной связи и посторонний студент получают `404`; преподаватель видит отчёт только своего курса; обзор доступен только админу.

---

### Этап 10 — API-ключи и проверка прав по scopes

**Цель:** полный жизненный цикл API-ключей и единая проверка прав для JWT и API-ключей.
- **Задачи:**
  1. Реализовать `app/services/api_key_service.py`: создание (`plain_key` один раз, `shub_...`, SHA-256 в БД, scopes, срок), список метаданных, отзыв, аутентификация (формат, хэш, `is_revoked`, `expires_at`, активность владельца), троттлинг `last_used_at`.
  2. Реализовать `/api/v1/api-keys` (только JWT) с лимитом `rl:apikey:create`.
  3. В `app/api/deps.py` реализовать `require_auth(scope)`/`authorize_api_key_request`: JWT проходит по роли; API-ключ проверяет scope, роль владельца и лимит `rl:apikey:{key_id}`, устанавливает `request.state.created_via="api_key"`.
  4. Подключить проверки scopes ко всем доменным эндпоинтам (§6.3–§6.10), сохранив JWT-only для `/api-keys` и `/admin/users`.
  5. При создании курса по API-ключу проставлять `created_via='api_key'`; добавить аудит `api_key.create/revoke`.
- **DoD:**
  - Открытый ключ и его хэш никогда не возвращаются повторно и не попадают в логи/БД в открытом виде.
  - Тесты всех scopes: нехватка scope или запрет роли → `403`; отозванный/просроченный/неверный ключ → `401`; API-ключ не имеет доступа к `/api-keys` и `/admin/users`.
  - Лимит `rl:apikey` работает (`429` + заголовки), `created_via` корректен для `web`/`api_key`.

---

### Этап 11 — Встроенный MCP-сервер (`/mcp`)

**Цель:** доступ ИИ-агентов к StudyHub через Streamable HTTP MCP внутри FastAPI.
- **Задачи:**
  1. Реализовать `app/mcp/auth.py`: ASGI-middleware проверки API-ключа (`X-API-Key`/`Authorization: Bearer shub_...`), `401` в едином JSON-формате, лимит `rl:apikey`, заголовки `X-RateLimit-*`, сохранение principal в `scope["state"]`.
  2. Реализовать `app/mcp/server.py` на `MCPServer` с инструментами из §7.2, переиспользуя сервисы напрямую; проверять scopes и роль владельца в каждом инструменте.
  3. Реализовать `app/mcp/metrics.py` (счётчик и длительность вызовов инструментов) и аудит `mcp.tool_call` без аргументов; проставлять `created_via='mcp'` для курсов.
  4. Смонтировать MCP-приложение в `app/main.py` по `/mcp` после API-роутеров и связать `session_manager.run()` с lifespan; `TransportSecuritySettings(enable_dns_rebinding_protection=False)`.
- **DoD:**
  - Тест с официальным MCP-клиентом проходит полный цикл: список инструментов, `list_courses`, `create_course`, `add_material`, `create_assignment`, `submit_assignment`, `grade_submission`, `get_schedule`, `get_analytics_report`; проверяется отказ при нехватке scope.
  - Запрос без ключа/с неверным/отозванным ключом → `401`; превышение лимита → `429`; метрики MCP и аудит пишутся.

---

### Этап 12 — Frontend: база, авторизация, публичный каталог и оболочка курса

**Цель:** аккуратное SPA Vue 3 с i18n, темами, axios-клиентом и публичной частью.
- **Задачи:**
  1. Настроить Vue Router (history), Pinia (`auth`, `ui`), `vue-i18n` (`ru.json`/`en.json`), Tailwind-темы, переключение языка/темы с сохранением в `localStorage`.
  2. Реализовать `src/api/client.ts` (axios, `withCredentials`, access JWT в памяти, single-flight refresh на `401`, обработчик истечения сессии) и API-модули авторизации/каталога/курсов.
  3. Создать лэйаут и общие компоненты (`AppNavbar`, `AppFooter`, `LanguageSwitcher`, `ThemeToggle`, `Button`, `Input`, `Select`, `Modal`, `Badge`, `Toast`, `EmptyState`).
  4. Реализовать `HomeView`, `CatalogView` (поиск, пагинация, карточки), `LoginView`, `RegisterView`, `DashboardView` (ролевой обзор-заглушка с переходами), `ForbiddenView`, `NotFoundView`; защиту маршрутов guard'ами (`requiresAuth`, роли).
- **DoD:**
  - `npm run typecheck` и `npm run build` проходят без ошибок; тяжёлые маршруты подключаются лениво.
  - Гость просматривает публичный каталог и карточку курса, регистрируется как студент и входит; refresh сессии восстанавливает авторизацию после перезагрузки.
  - RU/EN и тема переключаются мгновенно и сохраняются после перезагрузки; захардкоженных строк нет.

---

### Этап 13 — Frontend: учебные сценарии (материалы, задания, расписание, тесты)

**Цель:** полноценный интерфейс обучения и преподавания.
- **Задачи:**
  1. `CourseView`: вкладки/секции курса — модули и материалы (`text`/`link`/файлы со скачиванием), участники (для преподавателя/админа), формы создания/редактирования курса и материалов, загрузка файлов с прогрессом и обработкой ошибок.
  2. `AssignmentView`: задание, форма сдачи (текст + файл), повторная сдача, статус/оценка/комментарий; для преподавателя — список сдач, панель оценивания, скачивание файлов, форма создания задания.
  3. `ScheduleView`: ролевой список/календарь занятий с фильтром периода; для преподавателя — форма занятия и панель отметки посещаемости (bulk), для студента — статус посещаемости.
  4. `QuizView`: для преподавателя — управление тестом, редактор вопросов трёх типов, публикация; для студента — старт попытки, таймер, ответы, отправка, результат, история попыток.
  5. Pinia-сторы (`courses`, `learning`) с защитой от устаревших ответов, debounce поиска, обработкой `401/403/404/409/422/429` и локализованными ошибками.
- **DoD:**
  - `npm run typecheck` и `npm run build` без ошибок; все новые строки в `ru.json`/`en.json`.
  - Smoke в браузере: преподаватель создаёт курс, модуль, материалы (включая файл), задание, занятие, тест; студент записывается, скачивает файл, сдаёт работу, проходит тест; преподаватель оценивает работу и отмечает посещаемость.

---

### Этап 14 — Frontend: родитель, аналитика, API-ключи/MCP и администрирование

**Цель:** завершить интерфейсы для всех ролей и интеграций.
- **Задачи:**
  1. `ChildrenView` (родитель/куратор): список подопечных, создание заявки по email, просмотр успеваемости/расписания; для студента — блок подтверждения входящих запросов (в дашборде/профиле).
  2. `AnalyticsView`: отчёты по курсу/студенту/обзор с фильтром периода и пресетами (7/30 дней), KPI-карточки, графики Chart.js, разбивка по студентам, локализация статусов.
  3. `ApiKeysView`: таблица ключей, модалка создания с чекбоксами scopes и сроком, одноразовый показ `plain_key`, отзыв; `McpGuideCard` с URL `{origin}/mcp` и копируемым JSON-сниппетом.
  4. `AdminUsersView`: список пользователей, поиск/фильтры, создание преподавателей/родителей/админов, изменение роли/активности.
  5. Проверить адаптивность и отсутствие захардкоженных строк; ленивая загрузка тяжёлых маршрутов.
- **DoD:**
  - `npm run typecheck` и `npm run build` без предупреждений о размере чанка; RU/EN синхронизированы.
  - Smoke в браузере: родитель создаёт заявку, студент подтверждает, родитель видит отчёты подопечного (и не видит материалы); аналитика всех уровней работает; API-ключ создаётся/отзывается; админ управляет пользователями.

---

### Этап 15 — Подготовка к продакшену, Nginx, CI и README

**Цель:** надёжный деплой, автоматический CI и полная проверка качества.
- **Задачи:**
  1. `nginx/nginx.prod.conf`: HTTPS/TLS 1.2/1.3, ACME webroot и `301` с HTTP, HSTS, security-заголовки, gzip, `X-Request-ID`, immutable-кэш `/assets/`, `no-store` для API, блокировка `/metrics` снаружи.
  2. `docker-compose.prod.yml`: `restart: always`, healthcheck'и для `db`/`redis`/`backend`/`frontend`/`nginx`, непробрасываемые наружу БД/Redis/backend, named volumes (`postgres_data`, `redis_data`, `uploads_data` или bind `./data/uploads`), non-root контейнеры, `security_opt: no-new-privileges`, сеть `edge` со статическим IP Nginx, `FORWARDED_ALLOW_IPS`, `ENVIRONMENT=production`, обязательный `${POSTGRES_PASSWORD:?}`.
  3. Production-валидация секретов в `Settings` и тесты (`test_config.py`), тесты доверия к proxy-заголовкам (`test_proxy_headers.py`).
  4. `.github/workflows/ci.yml`: backend (`ruff check`, `ruff format --check`, `mypy`, `radon cc app -s -n C`, `alembic upgrade head`, `pytest` с Postgres 16 и Redis 7), frontend (`npm ci`, `npm run typecheck`, `npm run build`), docker (сборка образов, `docker compose config`).
  5. `README.md` на русском: возможности, матрица ролей, быстрый старт, `.env`, bootstrap администратора, загрузка файлов, примеры API/MCP, продакшен и TLS, структура проекта, проверки и CI.
- **DoD:**
  - Все проверки бэкенда и фронтенда зелёные; `docker compose -f docker-compose.prod.yml config` валиден (с тестовыми секретами).
  - Прод-стек поднят с самоподписанным сертификатом; smoke через HTTPS подтверждает роли (студент/преподаватель/родитель/админ), публичный каталог, загрузку/скачивание файлов, API-ключи и MCP; HTTP→HTTPS редирект и security-заголовки работают. Smoke-данные очищены.

---

### Этап 16 — Наблюдаемость: базовый контур (логи, request ID, метрики, ротация)

**Цель:** структурированные JSON-логи, сквозной `X-Request-ID`, метрики Prometheus и безопасная ротация логов.
- **Задачи:**
  1. Реализовать `app/core/logging.py`: `JsonLogFormatter` (timestamp, level, service, logger, message, request_id, trace_id/span_id, exception, extra), редакция секретов (`password`, `token`, `authorization`, `cookie`, `secret`, `api_key`/`api-key`/`apikey`, `plain_key`, `credential`, `shub_...`, `Bearer ...`), `configure_logging()`, контекст `request_id`.
  2. Реализовать `app/core/middleware.py` — `RequestContextMiddleware` (чистый ASGI): приём/валидация/генерация `X-Request-ID`, access-лог `studyhub.access` без query/headers/body/email/IP, уровень `ERROR` для `5xx`, обработка необработанных исключений с сохранением `request_id`.
  3. Реализовать `app/core/metrics.py` и `app/api/metrics.py`: внутренний `GET /metrics` (вне OpenAPI) с метриками §11.3, только низкокардинальные метки; подключить инкременты в auth, courses, rate_limit, MCP, файлы, каталог.
  4. Настроить Nginx (dev/prod): JSON `log_format studyhub_json`, `proxy_set_header X-Request-ID $request_id`, `location = /metrics { return 404; }`; добавить `metrics` в `RESERVED_ALIASES`.
  5. Добавить ротацию Docker-логов (`json-file`, `max-size: 10m`, `max-file: 5`) в `docker-compose.prod.yml`; `LOG_LEVEL` в `.env.example`/README/§8.
  6. Тесты `tests/test_observability.py`: `X-Request-ID`, поля access-лога, редакция секретов, `/metrics` и счётчики.
- **DoD:**
  - `ruff`/`mypy`/`radon`/`pytest` зелёные; ответы содержат `X-Request-ID`; access-логи backend и Nginx — валидный JSON с совпадающим `request_id`.
  - Секреты и PII не попадают в логи; `/metrics` доступен внутри backend и возвращает `404` через публичный Nginx; метрики содержат только разрешённые метки.

---

### Этап 17 — Стек мониторинга: Prometheus, Grafana, Loki и алерты

**Цель:** централизованный сбор метрик и логов, дашборды и алертинг.
- **Задачи:**
  1. Создать `docker-compose.monitoring.yml` (проект `studyhub-monitoring`, внешняя сеть `studyhub_default`) и конфиги в `monitoring/`: Prometheus, Alertmanager (webhook-шаблон через `ALERT_WEBHOOK_URL`), Loki, Promtail, `node_exporter`, `postgres_exporter`, `redis_exporter`, `blackbox_exporter`, Grafana (provisioning datasource'ов и дашбордов; порт только `127.0.0.1:${GRAFANA_PORT:-3000}`; валидация `GRAFANA_ADMIN_PASSWORD` в entrypoint).
  2. Настроить jobs Prometheus: backend `/metrics`, exporters, blackbox HTTPS-проба `/health`; правила алертов (backend down, Postgres/Redis down, TLS < 14 дней, HTTPS probe failed, высокий 5xx, p95 latency, всплеск 429, ошибки загрузок/фоновых задач, диск < 15%, соединения Postgres, eviction/память Redis).
  3. Дашборды Grafana: `studyhub-overview` (HTTP, латентность, роли/входы, курсы, лимиты, MCP, кэш каталога, загрузки, логи с `request_id`) и `studyhub-infrastructure` (PostgreSQL, Redis, CPU/RAM/диск, RSS, up targets, TLS).
  4. Обновить `README.md` и `monitoring/README.md`; переменные `GRAFANA_ADMIN_USER`, `GRAFANA_ADMIN_PASSWORD`, `GRAFANA_PORT`, `ALERT_WEBHOOK_URL` — в `.env.example`.
- **DoD:**
  - `docker compose -f docker-compose.monitoring.yml config` валиден; `promtool check config`, `amtool check-config`, `loki -verify-config`, `promtail -check-syntax`, `blackbox_exporter --config.check` проходят.
  - Все scrape-таргеты `up`, дашборды отображают живые метрики и логи; тестовое срабатывание алерта доставлено в Alertmanager; сервисы мониторинга не опубликованы публично.

---

### Этап 18 — Трейсинг, Sentry/GlitchTip и аудит

**Цель:** сквозная диагностика запросов и ошибок, структурированный аудит.
- **Задачи:**
  1. Реализовать `app/core/audit.py` (`log_audit_event` → JSON-логгер `studyhub.audit`) и подключить события: `auth.register/login/logout`, `course.create/update/delete`, `member.add/remove`, `material.create/upload/update/delete`, `assignment.create/update/delete`, `submission.submit/grade`, `lesson.create/update/delete`, `attendance.mark`, `quiz.create/update/delete`, `quiz_attempt.start/submit`, `guardian.request/confirm/revoke`, `api_key.create/revoke`, `admin.user.create/update`, `mcp.tool_call` — без паролей, токенов, `plain_key`, email, URL, IP, содержимого файлов и ответов.
  2. Реализовать `app/core/sentry.py` (только при непустом `SENTRY_DSN`; `send_default_pii=False`, `max_request_body_size="never"`, тег `request_id`, чистка чувствительных заголовков/данных) и интеграцию `@sentry/vue` на фронтенде (без PII, build-args Dockerfile).
  3. Реализовать `app/core/tracing.py` (`OTEL_ENABLED`, OTLP HTTP exporter, инструментирование FastAPI/SQLAlchemy/Redis/HTTPX, `trace_id`/`span_id` в JSON-логах, `shutdown_tracing()` в lifespan) и добавить сервис Tempo в `docker-compose.monitoring.yml` + datasource Grafana.
  4. Добавить настройки (§8), тесты `tests/test_audit.py` (события, `request_id`, отсутствие секретов/PII; отключённые Sentry/OTel при пустых настройках).
- **DoD:**
  - Трейсы приложения с HTTP-спаном, SQL и Redis видны в Tempo; `trace_id`/`span_id` присутствуют в JSON-логах и аудите.
  - Аудит пишется по всем перечисленным событиям и не содержит секретов/PII; при пустых DSN и `OTEL_ENABLED=false` интеграции не активны.
  - Все проверки зелёные; документация обновлена.

---

## 10. Общий чек-лист приёмки (для агентов)

- [ ] Регистрация публичная создаёт только `student` и принимает строго `{email, password, full_name}` (`extra="forbid"`).
- [ ] Пароли аккаунтов хэшируются Argon2id (15+ символов) и проверяются в ограниченном пуле потоков; dummy-хэш защищает от перебора email.
- [ ] Access JWT хранится только в памяти фронтенда; refresh JWT — в `httpOnly` cookie с ротацией, семействами и reuse-детекцией в Redis.
- [ ] API-ключи (`shub_...`) хранятся только как SHA-256-хэш, показываются один раз, ограничены scopes и ролью владельца; `/api-keys` и `/admin/users` — только JWT.
- [ ] Для каждой из 14 таблиц создана отдельная миграция Alembic с независимым откатом.
- [ ] Публичный каталог показывает только опубликованные публичные курсы, не раскрывает материалы и кэшируется в Redis с инвалидацией.
- [ ] Разграничение доступа: чужие/недоступные сущности → `404`, недостаток роли/scope → `403`.
- [ ] Родитель/куратор получает данные подопечного только при активной подтверждённой связи и не имеет доступа к материалам/файлам.
- [ ] Файлы проходят whitelist MIME/расширений и лимит размера, хранятся под случайными ключами, скачиваются только авторизованными эндпоинтами, удаляются best-effort.
- [ ] Сырые IP-адреса не сохраняются в PostgreSQL; email и секреты не попадают в логи, метрики и аудит.
- [ ] Задания учитывают `due_at`/`allow_late`; оценивание ограничено `0..max_score`; оценённые сдачи не перезаписываются.
- [ ] Тесты скрывают правильные ответы от студентов, ограничивают попытки и время, автопроверяют три типа вопросов.
- [ ] Аналитика ограничена периодом 366 дней и проверяет роли/членство; отчёт по студенту доступен активному родителю/куратору.
- [ ] MCP-эндпоинт `/mcp` проверяет API-ключ, его scopes и лимит; инструменты переиспользуют сервисы и пишут аудит/метрики.
- [ ] Локализация `RU` и `EN` полностью заполнена, захардкоженных строк нет.
- [ ] Секреты не хранятся в репозитории; production-валидация отклоняет пустые/короткие/шаблонные значения; все переменные описаны в `.env.example`.
- [ ] `ruff format --check`, `ruff check`, `mypy`, `radon cc app -s -n C`, `pytest`, `npm run typecheck`, `npm run build` — чисто.

---

## 11. Мониторинг, логирование и наблюдаемость

### 11.1 Принципы

- **Никаких секретов и персональных данных в логах/метриках:** запрещены пароли, JWT, refresh- и API-ключи, `Authorization`/`Set-Cookie`, `plain_key`, email, содержимое сдач и файлов, query string; сырые IP-адреса не пишутся ни в PostgreSQL, ни в логи.
- **Низкая кардинальность меток:** только шаблоны маршрутов (`/api/v1/courses/{course_id}`), статус, метод, результат, `created_via`, `scope`, `tool`; запрещены `course_id`, `user_id`, slug, email, IP, произвольные URL.
- **Внутренний контур:** `/metrics` и стек мониторинга не публикуются через публичный Nginx; доступ только из внутренней Docker-сети, через VPN или basic auth + allowlist.
- **Единый контекст запроса:** Nginx генерирует `$request_id` и передаёт его в backend как `X-Request-ID`; backend принимает/валидирует или генерирует свой, возвращает клиенту и добавляет во все JSON-логи, включая фоновые задачи и исключения.
- **Ротация и retention:** логи Docker ограничены (`max-size: 10m`, `max-file: 5`), для метрик/логов/трейсов задаются явные сроки хранения.

### 11.2 Логирование

**Backend (`app/core/logging.py`, `app/core/middleware.py`):**
- JSON-строки в `stderr` с полями `timestamp`, `level`, `service` (`studyhub-backend`), `logger`, `message`; при наличии — `request_id`, `trace_id`, `span_id`, `exception`, `extra`.
- Access-лог `studyhub.access`: `event="http_request"`, `method`, `path` (без query, обрезан), `route` (шаблон), `status_code`, `duration_ms`, `auth_method` (`jwt`/`api_key`/`none`), `created_via` (при создании сущности). Уровень `ERROR` для `5xx`, иначе `INFO`; `uvicorn.access` отключается.
- Аудит-лог `studyhub.audit` (`audit: true`) пишется через `log_audit_event` и получает `request_id`/`trace_id`/`span_id`.
- Редакция: ключи с `password`, `token`, `authorization`, `cookie`, `secret`, `api_key`/`api-key`/`apikey`, `plain_key`, `credential` → `[REDACTED]`; в строках маскируются `shub_...` и `Bearer ...`.
- Уровень задаётся `LOG_LEVEL` (по умолчанию `INFO`).

**Nginx (`nginx/nginx.conf`, `nginx/nginx.prod.conf`):**
- JSON `log_format studyhub_json`: `timestamp`, `level`, `service="nginx"`, `event="http_request"`, `request_id="$request_id"`, `method`, `path="$uri"` (без query), `status`, `duration_seconds`, `bytes_sent`, `upstream_response_time`; без `remote_addr` и query string.
- `X-Request-ID: $request_id` передаётся в backend для `/api/`, `/mcp`, `/health`, `/openapi.json`, `/docs`, `/redoc`.
- `location = /metrics { return 404; }` в публичных конфигах.

### 11.3 Метрики (Prometheus)

| Метрика | Тип | Метки | Назначение |
|---|---|---|---|
| `studyhub_http_requests_total` | Counter | `method`, `route`, `status` | Общее число HTTP-запросов |
| `studyhub_http_request_duration_seconds` | Histogram | `method`, `route` | Латентность HTTP-запросов |
| `studyhub_auth_events_total` | Counter | `event` (`register`, `login`, `logout`), `result` (`success`, `failure`) | События аутентификации |
| `studyhub_courses_created_total` | Counter | `created_via` (`web`, `api_key`, `mcp`) | Созданные курсы по источнику |
| `studyhub_rate_limit_exceeded_total` | Counter | `scope` (`public`, `auth`, `api_key`, `api_key_create`, `upload`, `quiz_attempt`, `guardian`, `other`) | Отказы `429` по сценариям |
| `studyhub_mcp_tool_calls_total` | Counter | `tool`, `status` (`ok`, `error`) | Вызовы MCP-инструментов |
| `studyhub_mcp_tool_call_duration_seconds` | Histogram | `tool` | Длительность выполнения MCP-инструментов |
| `studyhub_cache_requests_total` | Counter | `cache` (`catalog`), `result` (`hit`, `miss`) | Эффективность кэша каталога |
| `studyhub_file_uploads_total` | Counter | `kind` (`material`, `submission`), `result` (`ok`, `rejected`, `error`) | Загрузки файлов |
| `studyhub_background_errors_total` | Counter | `task` | Ошибки фоновых операций (например, `file_cleanup`) |

Эндпоинт `GET /metrics` (вне OpenAPI) доступен только из внутренней сети и отдаёт формат Prometheus (`text/plain; version=0.0.4`). В публичных Nginx-конфигах `/metrics` возвращает `404`, а `metrics` входит в `RESERVED_ALIASES`.

### 11.4 Алерты

Минимальный набор правил (этап 17): backend down, недоступность PostgreSQL/Redis, истечение TLS-сертификата < 14 дней, провал HTTPS-пробы `/health`, `5xx` > 1% за 5 минут, p95 latency API выше SLO, всплеск `429`, рост ошибок загрузок/фоновых задач, заполнение диска > 85% (свободно < 15%), высокое число соединений PostgreSQL, memory/evictions Redis, недоступность target'ов мониторинга, отсутствие свежего бэкапа PostgreSQL (при появлении метрики бэкапа). Уведомления — Telegram/email/webhook через Alertmanager или Grafana Alerting.

### 11.5 Рекомендуемый стек

| Задача | Инструмент |
|---|---|
| Метрики | Prometheus + `node_exporter`, `postgres_exporter`, `redis_exporter`, `blackbox_exporter` |
| Дашборды и алерты | Grafana + Alertmanager (или Grafana Alerting) |
| Логи | Loki + Promtail/Grafana Alloy |
| Доступность снаружи | blackbox-проба HTTPS `/health` или Uptime Kuma |
| Ошибки исключений | Sentry или self-hosted GlitchTip |
| Трассировка | OpenTelemetry → Tempo |

Мониторинг вынесен в отдельный `docker-compose.monitoring.yml` (каталог `monitoring/`), использует внешнюю сеть `studyhub_default` и не публикует сервисы наружу (Grafana — только `127.0.0.1`).

### 11.6 Чек-лист внедрения наблюдаемости (запланировано)

- [ ] `app/core/logging.py`, `app/core/middleware.py`: JSON-логи, `X-Request-ID`, access-лог, редакция секретов.
- [ ] `app/core/metrics.py`, `app/api/metrics.py`: `/metrics` и метрики §11.3; блокировка `/metrics` в Nginx; резерв slug `metrics`.
- [ ] `LOG_LEVEL` и ротация Docker-логов; JSON-логи Nginx с `X-Request-ID`.
- [ ] `docker-compose.monitoring.yml` и конфиги Prometheus/Alertmanager/Loki/Promtail/Grafana/Tempo/exporters; дашборды и алерты; проверка срабатывания алерта.
- [ ] Sentry/GlitchTip (backend + frontend) и OpenTelemetry → Tempo (опционально, по env).
- [ ] Аудит-лог `studyhub.audit` по всем значимым действиям без секретов/PII.

### 11.7 Аудит-лог

Аудит пишется структурированным JSON-логгером `studyhub.audit` и не содержит секретов, паролей, токенов, `plain_key`, email, сырых IP, содержимого файлов и ответов.

| Поле | Описание |
|---|---|
| `audit` | Всегда `true` |
| `event` | `auth.register`, `auth.login`, `auth.logout`, `course.create/update/delete`, `member.add/remove`, `material.create/upload/update/delete`, `assignment.create/update/delete`, `submission.submit/grade`, `lesson.create/update/delete`, `attendance.mark`, `quiz.create/update/delete`, `quiz_attempt.start/submit`, `guardian.request/confirm/revoke`, `api_key.create/revoke`, `admin.user.create/update`, `mcp.tool_call` |
| `actor_type` | `user`, `mcp` или `anonymous` |
| `actor_id` | UUID пользователя/владельца ключа (если известен) |
| `entity_type` / `entity_id` | Тип (`user`, `course`, `material`, `assignment`, `submission`, `lesson`, `quiz`, `quiz_attempt`, `guardian_link`, `api_key`, `mcp_tool`) и UUID объекта (если применимо) |
| `result` | `success` или `failure` |
| `details` | Безопасные детали: `created_via`, `role`, `changed_fields`, `scopes`, `tool`, `status`, `member_role` и т. п. |
| `request_id`, `trace_id`, `span_id` | Корреляция с HTTP-запросом, трейсом и логами |

Хранение аудита определяется retention Loki (по умолчанию 7 дней); при необходимости долгосрочного хранения лог `studyhub.audit` может быть направлен в отдельный sink/БД без изменения формата событий.
