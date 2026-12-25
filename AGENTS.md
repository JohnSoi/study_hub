# AGENTS.md — Правила проекта и память для сессий агентов

> Этот файл автоматически задаёт правила и контекст для всех будущих сессий ИИ-агентов в проекте **StudyHub**.
> **Обязанность агента:** при получении от пользователя любых новых замечаний по коду, архитектуре или стилистике — **сразу добавлять их сюда**. Значимые технические рассуждения и принятые решения фиксировать в разделе «Журнал решений и контекста», чтобы новая сессия могла быстро включиться в работу.

---

## 1. Обязательные правила (код, стиль, процесс)

### Документация и язык
- **Всю документацию ведём на русском языке** (`spec.md`, `README.md`, `AGENTS.md`, описания задач и отчёты). Технические идентификаторы, пути файлов, эндпоинты API, SQL-типы и переменные окружения остаются в оригинальном написании.

### Документация кода (обязательно)
- **Каждый Python-файл начинается с краткого модульного docstring** на русском языке (одного-двух предложений о назначении модуля).
- **Python:** все публичные функции, методы и классы документируем **docstring'ами в стиле Google** на русском языке.
  - **Открывающие кавычки `"""` ставятся на отдельной строке, а описание начинается со следующей строки** (не в одну строку с кавычками):

    ```python
    """
    Создаёт новый учебный курс.
    """
    ```
  - Обязательно описываем: назначение, параметры (`Args`), результат (`Returns` / `Yields`), исключения (`Raises`), особенности и нюансы (`Notes`), а также **пример вызова публичной функции/метода** (`Examples`).
  - Секции, которые неприменимы (например, у функции нет параметров или она не выбрасывает исключений), можно опускать; `Notes` и `Examples` обязательны для публичных функций и методов.
  - **Приватные функции и методы** (начинаются с `_` или `__`) документируем кратко (назначение, при необходимости параметры/результат); секция `Examples` для них **не нужна**.
  - Пример оформления:

    ```python
    def create_course(title: str, owner_id: UUID, slug: str | None = None) -> Course:
        """
        Создаёт новый учебный курс.

        Args:
            title: Название курса (1–200 символов).
            owner_id: UUID владельца-преподавателя.
            slug: Необязательный уникальный slug (3–64 символа).

        Returns:
            Course: Созданная ORM-модель курса.

        Raises:
            InvalidSlugError: Если slug не прошёл валидацию или зарезервирован.
            ConflictError: Если slug уже занят.

        Notes:
            При отсутствии ``slug`` он генерируется из ``title`` с латинизацией
            кириллицы и числовым суффиксом при коллизии.

        Examples:
            >>> course = create_course("Алгебра 9 класс", owner_id)
            >>> course.slug
            'algebra-9-klass'
        """
    ```
- **TypeScript / Vue:** для публичных функций и методов модулей (`src/api/*`, `src/stores/*` и т. п.) пишем JSDoc на русском языке с `@param`, `@returns`, `@throws`, `@remarks` (особенности) и `@example` (пример вызова).
- **Перечисления (`StrEnum`):** фиксированные наборы доменных значений оформляем классами `enum.StrEnum` (Python 3.12+) в `types.py` соответствующего пакета (общие типы вроде `TokenType`, `UserRole`, `CreatedVia`, `LessonFormat`, `Locale` — в `app/core/types.py`), а не кортежами `tuple[str, ...]`. В `consts.py` остаются только не-перечислимые константы (лимиты, словари, наборы-подмножества вроде `CHARGED_ATTENDANCE_STATUSES`). CHECK-ограничения в моделях строим из enum'ов через `build_enum_check(column, EnumClass)`, чтобы не дублировать значения. В миграциях храним итоговый SQL-expression.
- Правило распространяется на весь новый код; при изменении существующих публичных функций/методов их документацию приводим в соответствие.
- **Модели и схемы данных:** в документации каждой ORM-модели обязательно описываем каждый атрибут (секция `Attributes:` в docstring — назначение каждой колонки, включая унаследованные `id`, `created_at`, `updated_at`). То же самое для Pydantic-схем: у каждого поля должно быть описание (секция `Attributes:` и/или `Field(description=...)`).

### Типизация (обязательно)
- **Все переменные типизируем явно**: локальные переменные, константы модулей, атрибуты классов и экземпляров получают аннотации типов (`token: str = ...`, `MAX_TITLE_LENGTH: int = 200`, `result: bool = ...`).
- Не оставляем «голых» присваиваний без типа, даже если тип очевиден из правой части.
- Для распаковки кортежей сначала аннотируем результат или объявляем переменные заранее:
  ```python
  checks: tuple[bool, bool] = await asyncio.gather(check_database(), check_redis())
  db_ok, redis_ok = checks
  ```
- Пустые коллекции и `None`-значения аннотируем явно: `items: list[str] = []`, `value: str | None = None`. Для заведомо динамических данных используем `Any` осознанно.

### Линтер, форматирование и проверки
- **Длина строки в Python — 120 символов** (`[tool.ruff] line-length = 120` в `backend/pyproject.toml`).
- Настройки `ruff`: `target-version = "py312"`, `select = ["E", "F", "I", "N", "W", "UP", "B", "C4", "SIM"]`, `ignore = ["B008"]`.
- Настройки `mypy`: `strict = true`, `ignore_missing_imports = true`, `disallow_untyped_defs = true`.
- После изменений запускаем `ruff format .`, `ruff check .`, `mypy app tests`, `radon cc app -s -n C` (должен быть пустым), `pytest`.
- Для фронтенда после изменений запускаем `npm run typecheck` и `npm run build` (без ошибок и без предупреждения о размере чанка; тяжёлые маршруты подключаем лениво).
- Проверять код принято после каждого логического шага/этапа, а не только в конце.

### HTTP-статусы, ошибки и константы
- **HTTP-статусы берём только из `fastapi.status`** (`status.HTTP_404_NOT_FOUND`, `status.HTTP_422_UNPROCESSABLE_CONTENT` и т. д.), не пишем числа в коде и тестах.
- **Константы храним в отдельном `consts.py`** (для ядра — `app/core/consts.py`, для моделей — `app/models/consts.py`, для пакета — свой `consts.py`). Имена констант — без ведущего подчёркивания (`HTTP_ERROR_DEFAULTS`, `DEFAULT_HTTP_DETAILS`, `RESERVED_SLUGS`, `ALLOWED_UPLOAD_MIME_TYPES`).
- Общие строковые константы (например, кодировка `UTF8_ENCODING = "utf-8"`) выносим в `app/core/consts.py` и переиспользуем.
- Настраиваемые параметры (JWT, API-ключи, TTL, лимиты, размеры файлов, retention) — в `Settings`, а не в `consts.py`.
- **Единый формат ошибок API:** `{"error": {"code": "...", "message": "...", "details": {...}}}`. Доменные исключения наследуются от общего `AppError`, содержат HTTP-статус, код и детали; обработчики регистрируются централизованно (`register_exception_handlers`).

### Разделение модулей внутри пакета
- `consts.py` — **только константы** пакета (лимиты, словари, наборы, naming convention и т. п.). Нельзя хранить константы (`UPPER_CASE`) в других модулях (например, `FORBIDDEN_FILENAME_CHARS`, `BYTES_IN_MEGABYTE`, `NAMING_CONVENTION`, `MODULE_NAMES` должны лежать в `consts.py`). Исключение — вычисляемые при импорте внутренние объекты с underscore-именем (`_dummy_password_hash`), которые не являются константами.
- `types.py` — пользовательские типы, type alias'ы и перечисления (`StrEnum`) пакета (например, `TokenType`, `UserRole`).
- `mixins.py` — общие ORM-миксины (`UUIDPrimaryKeyMixin`, `TimestampMixin`; для ядра — `app/core/mixins.py`), отдельно от `database.py`.
- `schemas.py` — схемы данных ядра (например, `TokenPayload`); прикладные Pydantic-схемы — в `app/schemas/`.
- `exceptions.py` — только классы исключений (в каждом пакете свой файл при необходимости).
- `utils.py` — служебные функции и обработчики (например, `register_exception_handlers` и обработчики ошибок в `app/core/utils.py`, SQL-запросы и расчёты в `app/services/utils.py`); в `exceptions.py` их не держим.
- `config.py` — `Settings` и зависящие от окружения параметры.

### Форматирование условий и блоков
- **До блока `if` и `for` и после него всегда оставляем пустую строку** (кроме случаев, когда блок — самая первая или самая последняя конструкция в теле блока/функции; после докстринга перед первым `if`/`for` — пустая строка). Эталон — `resolve_http_error` в `app/core/utils.py`.
- **`if` / `elif` / `else` между собой не разделяются пустой строкой** — цепочка пишется слитно; пустая строка ставится только до всей цепочки и после неё.
- **`try` / `except` / `finally` (и `else` у `try`) между собой не разделяются пустой строкой** — пишутся слитно; пустая строка ставится только до/после всей конструкции.
- **Логические блоки внутри функций разделяем пустой строкой**: подготовка данных → основная операция → проверка/ветвление → возврат результата.

### Конфигурация (обязательно)
- **Не хардкодим настраиваемые константы в модулях.** Алгоритм JWT, префикс и длины API-ключей, TTL, лимиты, соли, размеры загрузок, retention и прочие параметры окружения храним в `Settings` (`app/core/config.py`) и документируем в `.env.example` / `.env` / `spec.md`.
- В коде обращаемся к ним через `settings.<имя_поля>` (например, `settings.jwt_algorithm`, `settings.api_key_prefix`, `settings.api_key_random_part_length`, `settings.material_max_file_size_mb`).
- В `app/core/__init__.py` такие константы не экспортируем — снаружи используется `settings`.
- **Production-валидация секретов:** при `ENVIRONMENT=production` `Settings` (`model_validator`) обязан отклонять пустые, короткие и шаблонные секреты (`JWT_SECRET_KEY` ≥ 32, `IP_HASH_SALT` ≥ 32, пароль PostgreSQL ≥ 16, `GRAFANA_ADMIN_PASSWORD` ≥ 16 при использовании) и не выводить сами секреты в сообщения об ошибках. Значения-заглушки (`change-me`, `secret`, `password`, `studyhub` и т. п.) запрещены; в `.env.example` для production нет дефолтных паролей.

### Пакетные импорты (обязательно)
- Если функционал (функции, классы, константы, схемы, роутеры) используется **за пределами текущего пакета**, он обязан быть реэкспортирован в `__init__.py` этого пакета и импортироваться снаружи только из пакета:
  ```python
  from app.core import settings, hash_password, validate_url
  ```
  а не `from app.core.config import settings` / `from app.core.security import hash_password`.
- В `__init__.py` публичный API явно перечисляется в `__all__`.
- **Реэкспортируем только реально используемый за пределами пакета функционал.** Внутренние модули и схемы (например, `app.api.v1.health`, `HealthResponse`) наружу не выводятся, если их не используют другие пакеты/`app.main`/`alembic`.
- Внутри одного пакета модули импортируют соседние модули **только относительными импортами**: `from .consts import UTF8_ENCODING`, `from .config import settings`, а не `from app.core.consts import ...`. Абсолютные импорты `from app.<package> import ...` используются только внешними потребителями (другие пакеты, `app.main`, `alembic/env.py`, тесты).

### Структура кода и читаемость
- **Размер одного файла кода — не более 1000 строк.** Если модуль разрастается больше лимита, его нужно разделить на несколько логически цельных модулей внутри пакета (роуты, сервисы по доменной области, вспомогательные модули) с реэкспортом публичного API через `__init__.py`/фасад `services.py`.
- **Функции должны быть короткими и читаемыми:** одна функция — один логический шаг. Если функция разрастается (много последовательных запросов/этапов сборки данных, ориентир — более ~30–40 строк тела), её нужно разбить на несколько более мелких функций с говорящими именами. Вспомогательные функции-помощники не оставляем в основных модулях (роуты, сервисы) — выносим их в `utils.py` пакета как публичные функции с документацией. Эталон — `get_link_analytics` в `app/services/analytics_service.py` и функции запросов аналитики в `app/services/utils.py`.
- **Цикломатическая сложность (radon):** функции со сложностью **C и выше** (11+ по шкале radon: C, D, E, F) нужно разбивать на более мелкие функции. Вспомогательные шаги выносим в `utils.py` пакета (или в профильный модуль-валидатор/ядро) как публичные функции с документацией; после разбиения повторно проверяем `radon cc app -s -n C` — вывод должен быть пустым.
- **Схемы данных всегда лежат отдельно** — не смешиваем Pydantic-схемы с роутами и сервисами. Для API v1 используем `app/api/v1/schemas.py` (пример — `HealthResponse`), для общих схем — `app/schemas/`.
- **Не добавляем приватные функции-помощники в основные модули** (роуты, сервисы) — это перегружает кодовую базу. Выносим их в отдельный `utils.py` (например, `app/api/v1/utils.py`) в виде публичных функций с обычной документацией. Пример: `is_geoip_available()` вынесена из `health.py` в `app/api/v1/utils.py`.

### Фронтенд (Vue 3 + TypeScript)
- В качестве HTTP-клиента использовать **`axios`** (типизированный инстанс в `frontend/src/api/client.ts` с интерцепторами и single-flight обновлением JWT при `401`). Не заменять на сырой `fetch`.
- **Access JWT хранить только в памяти** (не в `localStorage` / `sessionStorage`); `withCredentials: true` для refresh cookie.
- Интерфейс должен полностью поддерживать **RU и EN** через `vue-i18n` — никаких захардкоженных строк в компонентах; ключи в `ru.json` и `en.json` синхронизированы.
- **Нюанс vue-i18n:** символ `@` в сообщениях (например, placeholder `you@example.com`) является служебным синтаксисом linked message; в JSON его нужно экранировать как `{'@'}`.
- Тяжёлые маршруты (аналитика с Chart.js, админка и т. п.) подключать лениво (`() => import(...)`), чтобы не получать предупреждение Vite о размере чанка.
- Тема (светлая/тёмная) и язык сохраняются в `localStorage` (`studyhub.theme`, `studyhub.locale`); тёмная тема — class-стратегия Tailwind CSS v4 (`@custom-variant dark (&:where(.dark, .dark *));`).
- Ошибки API разбираются централизованно по коду/статусу и локализуются; сообщения об ошибках — из `i18n`, а не из сырого текста backend.

### Бэкенд, база данных и безопасность
- **Каждая миграция Alembic — отдельная на одну таблицу** (последовательная цепочка с учётом внешних ключей), чтобы изменения конкретной таблицы можно было откатить независимо (`alembic downgrade -1`), а не откатывать всю схему сразу.
  - Порядок миграций StudyHub определяется зависимостями таблиц (внешние ключи) из `spec.md` §18: сначала `users`, `branches`, затем зависящие от них. Одна таблица — одна миграция.
  - **Нюанс naming convention Alembic:** для `CheckConstraint` в миграциях нужно передавать короткое имя (`role_valid`, `member_role_valid`), а не полное `ck_...`: convention `ck_%(table_name)s_%(constraint_name)s` добавит префикс сама, иначе имя удвоится.
- **Пароли пользователей** хэшировать через **Argon2id** (`pwdlib[argon2]`), минимальная длина 15 символов. Хэширование и проверку выполнять в ограниченном `ThreadPoolExecutor` (`PASSWORD_HASH_MAX_WORKERS`) через асинхронные обёртки, не блокируя event loop; для несуществующего email проверять dummy-хэш; неверные данные и неактивный аккаунт возвращают одинаковый публичный `401`.
- **Refresh-токены:** хранить `jti` и семейство (`fam`) в Redis, выполнять ротацию и reuse-детекцию (повтор уже ротированного токена отзывает всё семейство, не затрагивая другие независимые входы).
- **API-ключи** хранить только в виде **SHA-256** хэша; открытый ключ показывать один раз при создании. Ключ ограничен `scopes` и ролью владельца; проверка прав — пересечение роли и scopes. Управление API-ключами и административные эндпоинты — только по JWT.
- **Сырые IP-адреса** посетителей **никогда не сохранять** в PostgreSQL и логах (только солёный/суточный хэш при необходимости).
- **Строгие публичные эндпоинты:** публичная регистрация создаёт только `student` и принимает строго разрешённые поля (`extra="forbid"`); публичный каталог не раскрывает материалы, файлы и участников.
- **Проверка владения и ролей:** чужая/недоступная сущность → `404` (не раскрываем существование), недостаток роли/scope → `403`; права на курс определяются владельцем/членством (`course_members`) или ролью `admin`; данные подопечного доступны родителю/куратору только при активной подтверждённой связи.
- **Rate limiting:** атомарный Lua-скрипт на Redis, заголовки `X-RateLimit-Limit/Remaining/Reset`, при `429` — `Retry-After`; лимиты и префиксы ключей — в `Settings`/`consts.py`.
- **Загрузка файлов:** только whitelist MIME-типов и расширений, лимит размера из `Settings`, случайные ключи хранения (UUID + расширение), защита от path traversal, санитизация имени, выдача только через авторизованные эндпоинты с `Content-Disposition: attachment` и `X-Content-Type-Options: nosniff`, без публичной статики; удаление файлов best-effort при удалении сущности.
- **Доверие к proxy:** backend доверяет `X-Forwarded-For` только от IP Nginx (`FORWARDED_ALLOW_IPS`), Nginx и backend — в отдельной Docker-сети со статическими адресами; не использовать `--forwarded-allow-ips "*"`.
- **Валидация URL и slug:** только `http://`/`https://` без самоссылок на собственный хост; slug и зарезервированные слова проверяются до сохранения; уникальность slug без учёта регистра обеспечивается функциональным уникальным индексом.

### API-ключи, scopes и MCP
- API-ключи: формат `shub_<32 urlsafe>`, префикс/длины — в `Settings`; хранить только SHA-256-хэш; троттлинг обновления `last_used_at` (не чаще раза в минуту).
- Каждый доменный эндпоинт, доступный по API-ключу, использует единую зависимость `require_auth(scope)`, которая поддерживает JWT (роль) и API-ключ (scope + роль владельца + лимит `rl:apikey:{key_id}`).
- **MCP-сервер** встроен в FastAPI на официальном SDK `mcp` (`MCPServer` в `mcp` 2.x, ранее `FastMCP`), транспорт — Streamable HTTP по `/mcp`; авторизация по API-ключу (`Authorization: Bearer shub_...` или `X-API-Key`); каждый инструмент проверяет scope/роль, переиспользует сервисы напрямую (без HTTP-запросов к самому себе) и пишет аудит/метрики. Создание сущностей через MCP помечается `created_via='mcp'`.
- Нюанс MCP: `session_manager.run()` можно запускать только один раз за процесс — в тестах MCP-сценарии выполняются под единым `async with`, а обычный тестовый клиент создаётся без lifespan.

### Наблюдаемость и логирование
- **Никаких секретов и персональных данных в логах/метриках/аудите:** запрещены пароли, JWT, refresh/API-ключи, `Authorization`/`Set-Cookie`, `plain_key`, email, содержимое работ/файлов, query string; сырые IP не пишутся ни в БД, ни в логи.
- **JSON-логи** в `stderr` с `JsonLogFormatter`, уровнями из `LOG_LEVEL`, `request_id` из `ContextVar`, `trace_id`/`span_id` при активном span, редакцией секретов (`password`, `token`, `authorization`, `cookie`, `secret`, `api_key`/`api-key`/`apikey`, `plain_key`, `credential`, `shub_...`, `Bearer ...`).
- **Сквозной `X-Request-ID`:** принимаем валидный `^[A-Za-z0-9._-]{1,64}$`, иначе генерируем `uuid4().hex`; возвращаем в ответе, пишем в access-лог `studyhub.access` (без query/headers/body) и передаём из Nginx (`proxy_set_header X-Request-ID $request_id`).
- **Метрики:** низкая кардинальность меток (шаблоны маршрутов, статус, метод, результат, `created_via`, `scope`, `tool`); префикс `studyhub_`; внутренний `GET /metrics` вне OpenAPI, через публичный Nginx — `404`, slug `metrics` зарезервирован.
- **Аудит-лог** `studyhub.audit` (`audit: true`) для значимых действий (auth, CRUD курсов/материалов/заданий/сдач/занятий/посещаемости/тестов/попыток, связи, API-ключи, админ-действия, MCP-вызовы) без секретов/PII; `details` содержит только безопасные поля.
- **Nginx:** JSON `log_format studyhub_json` с `request_id="$request_id"`, `path="$uri"` (без query), без `remote_addr`; `location = /metrics { return 404; }`.
- **Docker-логи** ограничиваем ротацией (`json-file`, `max-size: 10m`, `max-file: 5`) во всех сервисах прод- и monitoring-compose.
- **Опциональные интеграции:** Sentry/GlitchTip (`SENTRY_DSN`/`VITE_SENTRY_DSN`, без PII, тег `request_id`, чистка заголовков/тел), OpenTelemetry → Tempo (`OTEL_ENABLED=false` по умолчанию, инструментирование FastAPI/SQLAlchemy/Redis/HTTPX, `trace_id`/`span_id` в логах). При пустых DSN/флагах интеграции полностью отключены.
- Мониторинг вынесен в `docker-compose.monitoring.yml` + `monitoring/` и не публикуется наружу (Grafana только на `127.0.0.1`); Prometheus/Loki/Tempo имеют явный retention; алерты и дашборды описаны в `spec.md` §11.

### Инфраструктура, Docker и продакшен
- Контейнеры работают от непривилегированных пользователей; в прод-compose — `restart: always`, healthcheck'и, `security_opt: no-new-privileges`, named volumes для БД/Redis/загрузок, наружу публикуются только Nginx (`80`/`443`).
- Прод-compose требует `POSTGRES_PASSWORD` через `${POSTGRES_PASSWORD:?}`; секреты не коммитятся; `.env.example` — шаблон без боевых значений.
- Nginx prod: HTTPS/TLS 1.2+ (сертификаты монтируются read-only), HTTP→HTTPS `301`, ACME webroot, HSTS и security-заголовки, gzip, immutable-кэш `/assets/`, `no-store` для API/`/mcp`/`/health` (с сохранением `Cache-Control`, если backend задал свой), `proxy_cache off` для динамики.
- CI (`.github/workflows/ci.yml`): backend (`ruff`, `mypy`, `radon`, `alembic upgrade head`, `pytest` с Postgres 16 и Redis 7), frontend (`npm ci`, `typecheck`, `build`), docker (сборка образов, валидация compose-конфигов, проверка `promtool`/`amtool` при наличии).

### Репозиторий и поэтапная разработка
- Источник правды по архитектуре, контрактам API и этапам разработки — `spec.md`.
- Выполнять разработку строго по этапам (Этап 0 → Этап 21, `spec.md` §25) с проверкой всех критериев готовности (DoD) перед переходом к следующему этапу.
- Структура бэкенда — модульный монолит (`app/modules/<модуль>/`), см. `spec.md` §2. Модули не импортируют внутренние модели друг друга, только публичные сервисы из `__init__.py`.
- Схемы БД, эндпоинты, имена переменных окружения, метрики и аудит-события менять только синхронно с `spec.md` и `AGENTS.md`.
- После любого изменения кода обновлять документацию к нему и фиксировать значимые решения в журнале ниже.

### Особенности локального окружения (Windows)
- Из-за политики выполнения PowerShell скрипт `npm.ps1` заблокирован — для команд npm использовать `npm.cmd` (например, `npm.cmd install`, `npm.cmd run build`, `npm.cmd run typecheck`).
- Глобально доступен Python 3.14; лаунчер `py -0p` показывает Python 3.12, но соответствующий `python.exe` отсутствует, поэтому локальный `backend/.venv` создаётся на Python 3.14 (контейнер бэкенда — на `python:3.12-slim`). Зависимости бэкенда ставить в `backend/.venv` (`.\.venv\Scripts\python.exe -m pip install -e ".[dev]"`).
- Flutter SDK в текущем окружении не установлен; мобильный скелет создан вручную в `mobile/` (`pubspec.yaml`, `analysis_options.yaml`, `lib/main.dart`, `test/widget_test.dart`). Платформенные каталоги (`android/`, `ios/`) добавляются командой `flutter create .` в `mobile/` при наличии SDK; `flutter analyze`/`flutter test` нужно прогнать после установки Flutter.
- При запуске `docker compose up` возможен конфликт портов `8080`, `15432`, `16379` с соседним проектом Shortify (его контейнеры используют те же порты); перед проверкой StudyHub контейнеры Shortify нужно остановить.
- Для запуска Docker требуется предварительно запустить Docker Desktop; проверить готовность: `docker version`.
- В `docker-compose.yml` backend монтируется из `./backend` с `--reload` (dev-режим).
- Для локального запуска интеграционных тестов на хосте PostgreSQL и Redis из dev-`docker-compose.yml` проброшены на `127.0.0.1:15432` и `127.0.0.1:16379` (не на стандартные порты, чтобы не конфликтовать с локальными службами). `tests/conftest.py` подставляет эти адреса через `os.environ.setdefault` до импорта `app`.
- В `.env` (не коммитится) локально лежат dev-настройки; шаблон — `.env.example`.
- В тестах для фикстур с реальными PostgreSQL/Redis используется очистка тестовых данных и общий `session` scope для event loop (`asyncio_default_fixture_loop_scope = "session"`, `asyncio_default_test_loop_scope = "session"`), чтобы пулы соединений не пересекали разные event loop'ы.

### Проверенные технические нюансы
- `Settings.cors_origins` хранится строкой через запятую и разбирается свойством `cors_origins_list`: `pydantic-settings` пытается парсить `list[str]` из env как JSON и падает на формате `a,b`.
- Для ограничений SQLAlchemy (`Index(...)` с `DESC`/функциональными выражениями) из-за ограничений стабов в mypy допускается точечный `# type: ignore[arg-type]` у объявления индекса.
- Для `CheckConstraint` в миграциях передавать короткое имя (см. выше) — иначе convention удвоит префикс.
- В `docker-compose.monitoring.yml` bind-монтирование `/:/host:ro,rslave` для `node_exporter` падает на Docker Desktop (`not a shared or slave mount`) — использовать `/:/host:ro` (совместимо и с Linux-хостом).
- При `promtail` relabel для Docker-логов использовать container labels (`__meta_docker_container_label_com_docker_compose_project`/`..._service`), а не `__meta_docker_compose_*` (их нет в Docker SD).
- Sentry на фронтенде (`@sentry/vue`) инициализируется только при непустом `VITE_SENTRY_DSN` (DSN передаётся build-arg'ом Dockerfile) с отключённым сбором PII; без DSN код tree-shaken.
- В dev-режиме Vite проксирует `/api`, `/health`, `/mcp`, `/docs`, `/redoc`, `/openapi.json` на backend (`127.0.0.1:8000`); Nginx в dev проксирует те же системные пути на `backend:8000`, остальное — на `frontend:8080` (статика SPA).
- В dev-стеке и edge Nginx, и frontend-nginx запускаются на `nginxinc/nginx-unprivileged:1.27-alpine` (non-root) и слушают порт `8080`; наружу опубликован `8080:8080`. `nginx/nginx.conf` — server-блок для `/etc/nginx/conf.d/default.conf`. `location = /metrics` возвращает `404`.
- В `backend/.dockerignore` и `frontend/.dockerignore` исключены `.venv`, `node_modules`, кэши и `dist`, чтобы контекст сборки Docker оставался компактным.
- **Alembic и JSONB:** при ручной/скриптовой генерации миграций с `JSONB` нужно добавлять в файл миграции `from sqlalchemy.dialects import postgresql` и использовать `postgresql.JSONB(astext_type=sa.Text())` (стандартный рендер может оставить `Text()` без префикса). Функциональные индексы рендерятся как `sa.literal_column('lower(email)')`; для `CheckConstraint` в миграциях имя передаётся коротким (`name='role_valid'`), convention сам добавит `ck_<table>_`.
- **JSONB-колонки моделей:** для JSONB-полей с коллекцией задаём `default=list`/`default=dict` и `server_default=text("'[]'::jsonb")`/`text("'{}'::jsonb")`, чтобы значения корректно заполнялись и в ORM, и в SQL.
- **`users.email` и `courses.slug`:** уникальность без учёта регистра обеспечивается функциональными индексами `uq_users_email_lower` / `uq_courses_slug_lower` на `lower(...)`; сами значения хранятся в исходном регистре (email) / нижнем регистре (slug после валидации).
- **Тесты и event loop:** глобальные `engine` (asyncpg-пул) и `redis_client` привязаны к event loop, на котором открыто соединение; нельзя смешивать в одной сессии `pytest-asyncio` async-тесты с использованием глобальных `engine`/`redis_client` и синхронный `TestClient(app)` (он запускает приложение на отдельном портальном loop) — иначе `Future attached to a different loop`. Интеграционные тесты аутентификации/rate limit — синхронные через единый session-scoped `TestClient` (`client`/`auth_client` в `tests/conftest.py`), а `pytest-asyncio` async-тесты используют только чистые функции без глобальных пулов.
- **Rate limit заголовки на ошибках:** `enforce_rate_limit` пишет `X-RateLimit-*`/`Retry-After` в `Response` и дублирует их в `request.state.rate_limit_headers`; обработчики исключений (`register_exception_handlers`) добавляют эти заголовки к `JSONResponse` ошибок (`401`, `422`, `429` и др.). `AppError` поддерживает необязательные `headers`.
- **Timezone/IANA на Windows:** для `zoneinfo.ZoneInfo` добавлена зависимость `tzdata` в `pyproject.toml` (нужна на Windows и минимальных Linux-образах); без неё валидация IANA-поясов падает с `ZoneInfoNotFoundError`.
- **Фоновые задачи в lifespan:** `run_branch_closure_worker` запускается в `app.main.lifespan` через `asyncio.create_task`, при остановке отменяется с `suppress(asyncio.CancelledError)` до закрытия пула БД/Redis. Интервал — `BRANCH_CLOSURE_CHECK_INTERVAL_SECONDS` (в тестах `3600`, обработчик проверяется напрямую с отдельным `create_async_engine`, чтобы не смешивать event loop). События для будущей доставки пишутся в `outbox_events` через публичный сервис `notifications.add_outbox_event` в той же транзакции.
- **Тестовый cleanup:** фикстура `auth_client` (`tests/conftest.py`) очищает Redis (`refresh:*`, `rl:*`), cookie и тестовые данные БД по префиксам `test-%` (пользователи, филиалы, курсы, группы, outbox-события). Тестовые helpers для фикстурных сущностей используют имена/email/slug с префиксом `test-`.

---

## 2. Журнал решений и контекста

Фиксируются ключевые решения и «почему сделано именно так», чтобы не переобсуждать их в новых сессиях.

- **Решения по публичности и филиалам (зафиксированы при проектировании v2):**
  - Публичность — явный флаг `is_public` на сущностях (филиал, курс, группа, профиль преподавателя, отзыв), а не вывод из статуса. Публичный вывод требует выполнения всех условий в цепочке (курс опубликован, филиал открыт и публичен и т. д.). Публичные ответы строятся по whitelist-DTO.
  - Филиал закрывается датой и временем `closes_at`. Закрытие с активными группами или активными преподавателями запрещено (`409 branch_has_active_resources`), проверка повторяется в момент наступления даты. Закрытый филиал не принимает новых групп, преподавателей, зачислений и переводов.
  - Профиль преподавателя публикуют только завуч, админ или директор; сам преподаватель не публикует.
  - Отзыв публикуется только после модерации (`status = approved`); флаг публикации не обходит модерацию.
  - Студент с записью в группе преподавателя может оценить его (1–5) и оставить комментарий. Одна актуальная оценка на пару «студент — преподаватель». Преподаватель видит только агрегаты без имён, завуч, директор и админ видят автора. Публичный рейтинг показывается только при `TEACHER_RATING_MIN_COUNT` оценках (по умолчанию 5). Текст комментария публикуется только после модерации; числовая оценка учитывается сразу.
  - Сотрудник может работать в нескольких филиалах (`staff_branch_access`, флаг `is_remote`); доступ админа ко всем филиалам — флагом `has_all_branches`.

- **2026-12-25 — Этап 9: финансы — счета, платежи, абонементы, списания и долги:**
  - `billing`: добавлены `consts.py`, `utils.py` (ключи идемпотентности, ссылки журнала), `schemas.py`, `access.py`, `invoice_services.py`, `subscription_services.py`, `debt_services.py`, `api.py`. Эндпоинты: `GET/POST /invoices`, `POST /invoices/{id}/cancel`, `POST /invoices/{id}/payments` (`Idempotency-Key`), `GET /students/{id}/subscriptions`, `GET /students/{id}/ledger`, `POST /subscriptions/{id}/adjust`, `GET /reports/debts`.
  - Счета: создаёт админ/директор филиала тарифа (только `subscription_plans.is_active`, сумма/валюта/филиал из тарифа), пишется `invoice.issued`; отмена только у `unpaid` (`409 invoice_not_cancellable`); чтение по ролям (админ/директор — видимые филиалы, менеджер — студенты своих лидов, студент — свои, родитель — подопечные; фильтры `student_id`/`branch_id`/`status`).
  - Платежи: частичная оплата допустима; ключ идемпотентности хранится в `payments.idempotency_key` как `payment:{actor_id}:{sha256}` (без заголовка — уникальный auto-ключ), повтор возвращает тот же платёж без дубля; полная оплата переводит счёт в `paid`, создаёт активный абонемент (`lessons_total = plan.lessons_count`) и пишет `payment.received`; отмена/возврат счёта оплачивать нельзя (`409 invoice_not_payable`), повторная положительная оплата `paid` — `409 invoice_already_paid`. Отрицательный платёж — возврат: частичный оставляет `paid`, полный переводит счёт в `refunded`, отменяет абонемент и при наличии использованных занятий пишет `refund` в журнал; превышение возврата — `422 refund_exceeds_paid`.
  - Абонементы и списания: `attendance` при отметке `present`/`late`/`absent` вызывает `charge_attendance_if_possible`: ищет активный неистёкший абонемент студента на курс, списывает ровно одно занятие за отметку (`reference = attendance:{attendance_id}`, защита от дубля по сумме журнала и уникальному индексу `attendance_charge`), обновляет `lessons_used` и статус (`exhausted` при остатке 0), пишет `subscription.low` при переходе остатка через порог ≤ 2 и `subscription.exhausted` при исчерпании или отсутствии активного абонемента. Исправление отметки на несписываемый статус (`excused`, `makeup_attended`) создаёт компенсирующую запись `adjustment` с `lessons_delta = -1` и возвращает абонемент в `active`; повторное списание после компенсации идёт через `adjustment` без нарушения уникальности. Ручная корректировка `POST /subscriptions/{id}/adjust` создаёт `adjustment` и проверяет диапазон `0..lessons_total` (`422 invalid_lessons_delta`).
  - Долги: `GET /reports/debts?branch_id=` (только админ/директор) считает по видимым филиалам просроченные неоплаченные счета и при включённом feature-флаге `debt_on_uncharged_attendance` — посещения с `charged = false` и списываемым статусом.
  - Доступы по матрице §3.3: создание/оплата/отмена/корректировка — только админ и директор; чтение — также менеджер (свои лиды), студент (себя) и родитель (подопечных); преподаватель/завуч получают `403`.
  - В `tests/conftest.py` cleanup исправлен порядок удаления outbox-событий до удаления групп/филиалов и добавлено удаление платежей/счетов тестовых студентов. Тесты `tests/test_billing.py`: счета, частичные платежи, идемпотентность, отмена, возврат, доступы, списания/компенсации, события low/exhausted, ручная корректировка, отчёт по долгам и feature-флаг.
  - Проверено: `ruff format/check`, `mypy app tests` (158 файлов), `radon cc app -s -n C` (пусто), `pytest` — **77 passed**.

- **2026-12-25 — Этап 8: учебный контент — материалы, задания и тесты:**
  - `learning`: добавлены `consts.py`, `utils.py` (вопросы/автопроверка, сроки, окно теста, файлы), `schemas.py`, `access.py` (доступ к контенту группы), `material_services.py`, `assignment_services.py`, `quiz_services.py`, `api.py`.
  - Модули и материалы: `GET/POST /courses/{id}/modules`, `GET/POST /groups/{id}/materials`, `POST /groups/{id}/materials/upload`, `GET /materials/{id}/download`. Текстовые и ссылочные материалы создаются JSON (`link` валидируется `validate_url`), файловые — multipart-загрузкой с лимитом `MATERIAL_MAX_FILE_SIZE_MB`, whitelist MIME/расширений, случайным ключом хранения, санитизацией имени и rate limit `rl:upload:{user_id}` (`UPLOAD_RATE_LIMIT`/`UPLOAD_RATE_WINDOW_SECONDS`). Скачивание только по авторизации (`attachment`, `nosniff`, `private, no-store`), без публичной статики; привязки модуля/темы проверяются по курсу группы.
  - Задания и сдачи: `GET/POST /groups/{id}/assignments`, `POST /assignments/{id}/submission` (multipart: текст и/или файл, лимит `SUBMISSION_MAX_FILE_SIZE_MB`, rate limit загрузки), `GET /assignments/{id}/submission` и `GET /assignments/{id}/submissions`, `PATCH /submissions/{id}/grade`, `GET /submissions/{id}/file`. Сдача до оценки перезаписывается (новый файл заменяет старый, старый удаляется best-effort), после оценки — `409 already_graded`; срок истёк без `allow_late` — `409 deadline_passed`; балл проверяется `0..max_score` (`422 score_out_of_range`), оценивание ставит `graded` и пишет `assignment.graded` в outbox.
  - Тесты: `GET/POST /groups/{id}/quizzes`, `GET/PATCH /quizzes/{id}`, `POST /quizzes/{id}/questions`, `POST /quizzes/{id}/attempts` (rate limit `rl:quiz:start:{user_id}`), `POST /quiz-attempts/{id}/submit`. Вопросы `single_choice`, `multiple_choice` (без частичного балла), `short_text` (сравнение без учёта регистра и крайних пробелов); правильные ответы никогда не отдаются студенту (`QuizStudentQuestionResponse`), доступны только сотрудникам в `GET /quizzes/{id}`. Статусы `draft/published/archived`, публикация требует вопросов (`409 quiz_has_no_questions`) и пишет `quiz.published`; окно доступности проверяется при старте (`409 quiz_not_available`), лимит попыток — `409 attempt_limit_reached`, активная неистёкшая попытка возвращается повторно, истёкшая помечается `expired`, отправка после истечения — `409 attempt_expired`, повторная отправка — `409 attempt_already_completed`.
  - Доступы: создание контента — админ, директор, завуч (свои группы/курсы) и преподаватель группы; чтение — те же роли и активный студент группы; родители и менеджеры получают `403`, посторонние студенты — `404`. Родители не видят материалы, задания, тесты и файлы сдач.
  - Добавлена зависимость `python-multipart>=0.0.20,<1`; в `core` экспортированы `ensure_upload_dir` и `BYTES_IN_MEGABYTE`. В `spec.md` §19.2 дополнены эндпоинты учебного контента. Тесты `tests/test_learning.py`: материалы/модули/файлы и права, задания/сроки/перезапись/оценивание, тесты/автопроверка/истечение/окно/лимиты/скрытие ответов.
  - Проверено: `ruff format/check`, `mypy app tests` (149 файлов), `radon cc app -s -n C` (пусто), `pytest` — **75 passed**.

- **2026-12-25 — Лимит размера файла кода 1000 строк:**
  - В `AGENTS.md` закреплено правило: файл кода — не более 1000 строк; крупные сервисы делим на профильные модули внутри пакета с фасадом `services.py`.
  - `schedule/services.py` разделён на `access.py`, `lessons.py`, `lesson_lifecycle.py`, `calendar.py` и фасад `services.py`.
  - `attendance/services.py` разделён на `attendance_services.py`, `makeup_availability.py`, `makeup_booking.py` и фасад `services.py`.
  - `groups/services.py` разделён на `public_services.py`, `group_services.py`, `teacher_services.py`, `enrollment_services.py` и фасад `services.py`.
  - `catalog/services.py` разделён на `course_services.py`, `teacher_services.py`, `public_services.py` и фасад `services.py`; `identity/services.py` — на `user_services.py`, `session_services.py` и фасад `services.py`.
  - Все файлы `backend/app` и `backend/tests` теперь ≤ 1000 строк; проверено: `ruff format/check`, `mypy app tests` (140 файлов), `radon cc app -s -n C` (пусто), `pytest` — **72 passed**.

- **2026-12-25 — Этап 7: посещаемость и отработки:**
  - `attendance`: добавлены `consts.py` (роли, события, лимиты, паттерн `Idempotency-Key`), `utils.py` (нормализация ключа идемпотентности, окно правок, дедлайн отмены, пересечения интервалов), `schemas.py`, `services.py`, `api.py`. Эндпоинты: `GET/PUT /lessons/{id}/attendance`, `POST /attendance/{id}/correct`, `GET /makeups/available-slots?attendance_id=`, `GET/POST /makeups`, `POST /makeups/{id}/cancel`.
  - Массовая отметка `PUT /lessons/{id}/attendance`: upsert по `(lesson_id, student_id)`, валидация допустимых студентов (активные группы + существующие отметки + записанные на отработку), уникальность студентов в запросе, причины исправлений; `Idempotency-Key` кэшируется в Redis (`idempotency:attendance:{user_id}:{sha256}`) с TTL `ATTENDANCE_IDEMPOTENCY_TTL_SECONDS` (добавлено в `Settings`, `.env.example`, `spec.md` §24) и возвращает сохранённый ответ без дублирования записей.
  - Окно исправлений `ATTENDANCE_EDIT_WINDOW_HOURS` отсчитывается от `attendance.marked_at`: внутри окна правка доступна преподавателю/завучу/директору/админу; после — преподаватель получает `403 attendance_edit_window_expired`, а завуч/директор/админ обязаны передать причину (`422 attendance_correction_reason_required`). В outbox пишутся `attendance.marked` и `attendance.corrected` (с `status_from/status_to` и причиной); флаг `charged` пока `False`, списание с абонемента и `subscription_ledger` реализуются на этапе 9.
  - Отработки: `GET /makeups/available-slots` отдаёт будущие занятия той же темы плана в открытом доступном филиале (совпадение филиала студента или онлайн-филиал для онлайн-курса) со свободной вместимостью (`capacity` минус активные студенты и `booked`-отработки) и без пересечений с занятиями активных групп и другими отработками студента. `POST /makeups` создаёт `booked` (одна запись на `missed_attendance_id` — UNIQUE, `409 makeup_already_exists`), проверяет статус пропуска `absent`/`excused`, тему (`422 makeup_topic_mismatch`), закрытый филиал (`409 branch_closed`), вместимость (`409 makeup_slot_full`) и пересечения (`409 makeup_time_conflict`), пишет `makeup.booked`; создание ограничено `rl:makeup:{user_id}` (`MAKEUP_RATE_LIMIT` / `MAKEUP_RATE_WINDOW_SECONDS`). `POST /makeups/{id}/cancel` разрешён не позднее `MAKEUP_CANCEL_HOURS` (`409 makeup_cancel_too_late`), пишет `makeup.cancelled`; отметка `makeup_attended` на целевом занятии переводит запись в `attended`, `absent` — в `missed`, и не списывает абонемент. `GET /makeups` — очередь по ролям (завуч — свои группы, админ/директор — видимые филиалы, студент/родитель — свои/подопечные).
  - Доступы по матрице §3.3: отметки — admin/director/academic_head/teacher (свой группы), чтение — плюс student (себя) и parent (подопечных); отработки создают/отменяют student/parent/academic_head, преподаватель и менеджер не видят очередь (`403`).
  - Тесты `tests/test_attendance.py`: bulk upsert и `Idempotency-Key`, роли чтения, окно правок и причина, слоты отработок (тема/филиал/закрытый филиал/вместимость/пересечение), уникальность пропуска, отсутствие списания абонемента, отмена и дедлайн, очереди по ролям, rate limiting. Проверено: `ruff format/check`, `mypy app tests` (124 файла), `radon cc app -s -n C` (пусто), `pytest` — **72 passed**.

- **2026-12-24 — Этап 6: занятия, переносы, онлайн-ссылки и календарь:**
  - `schedule`: добавлены `consts.py`, `utils.py` (часовые пояса/DST, преобразование диапазонов календаря, iCal-сериализация), `schemas.py`, `services.py`, `api.py`, `worker.py`. Эндпоинты: `GET /calendar`, `POST/DELETE /calendar/feed-token`, `GET /calendar/feed/{token}.ics`, `GET/POST /groups/{id}/lessons`, `PATCH /lessons/{id}`, `POST /lessons/{id}/reschedule`, `POST /lessons/{id}/cancel-by-school`, `POST /lessons/{id}/held`, `PUT /lessons/{id}/meeting-link`, `GET /lessons/{id}/reschedules`, `POST /lessons/{id}/change-requests`, `POST /change-requests/{id}/decide`.
  - Генерация занятий при переходе группы `recruiting → active` (и вручную `POST /groups/{id}/lessons`): каждой теме плана в порядке `position` соответствует занятие по слотам группы от `start_date` в часовом поясе филиала (`ZoneInfo`) с сохранением в UTC, длительность из слота, преподаватель — основной активный; без слотов переход возвращает `409 group_schedule_required`.
  - Перенос одного занятия (`lesson_reschedules` + событие `lesson.rescheduled`) проверяет будущее время, открытость филиала, пересечения с занятиями преподавателя и группы (`teacher_schedule_conflict`/`group_schedule_conflict`), не двигает остальные занятия и темы. Отмена школой (`cancelled_by_school`, событие `lesson.cancelled`) не сдвигает темы: новое занятие для той же темы создаётся через `POST /groups/{id}/lessons` с `plan_item_id` и `starts_at`. Проведение занятия проверяет строгий порядок непроведённых тем (`409 plan_order_violation`).
  - Онлайн-ссылка публикуется через `PUT /lessons/{id}/meeting-link` с `meeting_link_published_at` и событием `lesson.meeting_link_published`; фоновая задача `run_meeting_link_worker` (интервал `MEETING_LINK_CHECK_INTERVAL_SECONDS` в `Settings`, `.env.example`, `spec.md` §24) пишет без дублей `lesson.meeting_link_missing`, если до старта онлайн-занятия осталось не больше `meeting_link_lead_minutes` минут, а ссылки нет. Запросы студентов на перенос (`lesson_change_requests`) решает завуч группы; при `approved` выполняется перенос на запрошенное время.
  - Календарь `GET /calendar?from=&to=&tz=` фильтрует занятия по ролям (студент — свои активные группы, родитель — активные группы подопечных, преподаватель — свои занятия, завуч — свои группы, директор/менеджер — видимые филиалы, админ с `has_all_branches` — все) и отдаёт темы, филиал, формат, ссылку, статус и признак переноса. iCal-токен хранится SHA-256-хэшем (`calendar_feed_tokens`), прежние токены отзываются при выдаче нового, `DELETE /calendar/feed-token` отзывает активные; лента `.ics` формируется через `icalendar` по тем же правилам видимости.
  - Добавлена зависимость `icalendar>=6.1,<7`; в `tests/conftest.py` cleanup удаляет outbox-события занятий по `payload->>'group_id'`; тесты `tests/test_schedule.py` покрывают DST-генерацию, перенос и конфликты, порядок тем, отмену/замену темы, онлайн-ссылку и дедлайн-уведомление, запросы студентов, ролевую изоляцию календаря и чтение iCal через `icalendar`.
  - Проверено: `ruff format/check`, `mypy app tests` (119 файлов), `radon cc app -s -n C` (пусто), `pytest` — **70 passed**.

- **2026-12-24 — Этап 5: группы, зачисление и переводы:**
  - `groups`: CRUD групп (`POST/GET/PATCH /groups`, `GET /groups/{id}`), статусы с матрицей переходов (`draft → recruiting → active → finished`, отмена с причиной), проверка `recruiting → active` (нужен активный преподаватель и непустой план курса, фиксируется `plan_version`), запрет отмены активной группы с проведёнными занятиями (`409 group_has_held_lessons`); публичность группы только в `recruiting` и при публичных курсе/открытом филиале; шаблон расписания (`PUT /groups/{id}/schedule-slots`) с проверкой `allowed_start_times`, онлайн-формата для онлайн-курса и URL; преподаватели (`POST/DELETE /groups/{id}/teachers`) с проверкой роли teacher, доступа к филиалу, открытости филиала, уникальности активного назначения и единственного основного; завуч группы (`PUT /groups/{id}/academic-head`, только admin/director); коэффициент ставки (`PATCH /groups/{id}/rate-coefficient`); видимость групп по ролям (админ — все, завуч — свои, преподаватель — свои назначения, директор/менеджер — видимые филиалы).
  - `groups` зачисление и переводы: `POST/GET /groups/{id}/students`, запрет зачисления не в `recruiting`, проверка вместимости (`409 group_full`), активный студент только в одном филиале (`409 student_other_branch`) и одна активная запись на курс в филиале (`409 student_already_enrolled`), `POST .../transfer` в另一个 филиал того же курса в одной транзакции (`transferred` + новая активная запись, история и абонемент сохраняются, проверки курса/филиала/статуса/вместимости), `POST .../drop` (`dropped` + `left_at`).
  - `schedule` получил публичный сервис `group_has_held_lessons`; `catalog` — `get_latest_plan_version_number`; кэш публичного каталога инвалидируется при изменениях групп, расписания, преподавателей и зачислений; создание группы проверяет, что онлайн-курс ведётся в онлайн-филиале (`online_branch_required`).
  - Тесты `tests/test_groups.py`: жизненный цикл и переходы, расписание и `start_time_not_allowed`, требования запуска, доступы преподавателей и завучей, вместимость, один филиал, перевод с сохранением истории/абонемента, исключение, запреты перевода (курс/филиал/закрытый филиал).
  - Проверено: `ruff format/check`, `mypy app tests` (113 файлов), `radon cc app -s -n C` (пусто), `pytest` — **66 passed**.

- **2026-12-24 — Этап 4: курсы, планы и публичный каталог:**
  - `catalog`: CRUD курсов с `delivery`, `allowed_start_times`, `meeting_link_lead_minutes`, переводами и владельцем (`owner_id`), генерацией уникального slug и проверкой прав владельца/админа; темы плана со строгим порядком `1..N` (перемещение со сдвигом, перенумерация после удаления, запрет пропусков и дублей позиций); версии плана со снимком тем; тарифы `subscription_plans` с валютой филиала и запретом в закрытом филиале; `teacher_profiles` (редактирует только сам преподаватель, публикует/скрывает только завуч/директор/админ, `403` для преподавателя); публичные getter-сервисы для `public`.
  - `core/cache.py`: версионируемый кэш публичного каталога (`catalog:public:version`, префикс `catalog:public:{version}:...`, TTL `CATALOG_CACHE_TTL_SECONDS`); инвалидация вызывается при изменении курса, плана, тарифа, профиля преподавателя, филиала и группы.
  - `crm`: `create_site_lead` — создание лида из публичной заявки с шифрованием телефона Fernet, email в нижнем регистре, `source='site'`, `created_via='web'`; dev-ключ `FIELD_ENCRYPTION_KEY` добавлен в `docker-compose.yml` и тестовые env-настройки.
  - `public`: whitelist-DTO каталога, ближайших наборов, филиалов, преподавателей и заявки (без контактов, ставок, нагрузки и служебных полей), кэширование ответов, локализация по `Accept-Language`, видимость групп только для `recruiting`+`is_public` в публичном открытом филиале публичного курса с будущей датой старта по TZ филиала, публичная активность преподавателя через публичную группу в открытом филиале, лимиты `rl:public:{ip_hash}` и `rl:lead:{ip_hash}` (новый `RateLimitScope.LEAD`).
  - `groups` дополнен публичными сервисами `list_public_recruiting_groups`, `get_public_course_teacher_ids`, `list_public_group_teacher_refs`; `organization` — `list_public_branches`, `get_public_branch_by_id`, `get_branch_by_id` и инвалидацией кэша при изменении филиала (импорт `groups` в `organization` сделан ленивым, чтобы избежать цикла при импорте).
  - Тесты `tests/test_catalog.py`: строгий порядок тем и версии плана, slug-валидация, тарифы и закрытый филиал, whitelist публичных ответов, кэш и его сброс, видимость преподавателей/наборов/закрытого филиала, публичные лиды с шифрованием и валидацией, rate limit заявок.
  - Проверено: `ruff format/check`, `mypy app tests` (108 файлов), `radon cc app -s -n C` (пусто), `pytest` — **64 passed**.

- **2026-12-24 — Этап 3: филиалы, сотрудники и администрирование пользователей:**
  - `app/modules/organization`: `consts.py` (событие `branch.closing_blocked`, шаблоны ключа флага/валюты, наборы ролей `STAFF_ROLES`, `BRANCH_MANAGEMENT_ROLES`, `DIRECTOR_CREATABLE_ROLES`, обновляемые поля филиала), `utils.py` (валидация IANA-пояса, валюты ISO 4217, ключа feature-флага, нормализация обновлений филиала, признаки закрытия/открытия), `schemas.py` (DTO филиалов, feature-флагов, staff-access, пользователей, экспорта, ресурсов закрытия — все поля описаны в `Attributes:`).
  - `organization/services.py`: `resolve_visible_branches` (админ с `has_all_branches` — все филиалы; остальные — по `staff_branch_access`: `visible`/`manageable`), `list_visible_branches`, `get_visible_branch` (чужой → `404`), `get_manageable_branch` (view-only → `403`), CRUD филиалов, feature-флаги, staff-access (`assign_staff_access`, `list_branch_staff`, `update_staff_access`), проверка активных ресурсов закрытия через публичные сервисы `groups`, `close_branch`/`reopen_branch`, `process_due_branch_closures` (при активных группах/преподавателях `closes_at` сбрасывается, создаётся outbox-событие `branch.closing_blocked` без PII; без ресурсов филиал остаётся закрытым).
  - `organization/admin_services.py`: `list_admin_users` (админ — все; директор — только сотрудники управляемых филиалов без роли `admin`), `create_admin_user` (директор не создаёт `admin`, роли только из `DIRECTOR_CREATABLE_ROLES`, филиал назначается с проверкой `manage`; при одном филиале можно не указывать `branch_id`), `update_admin_user` (защита последнего активного администратора `409 last_admin_protected`, сброс пароля/деактивация отзывают refresh-сессии), `export_admin_user_data` (без password_hash/FCM), `anonymize_admin_user` (обезличивание email/имени/устройств, блокировка входа, отзыв сессий; только `admin`; последний админ защищён).
  - `organization/api.py` (router `/api/v1`): `GET/POST /branches`, `GET/PATCH /branches/{id}`, `POST /branches/{id}/close`, `POST /branches/{id}/reopen`, `GET/POST /branches/{id}/staff`, `PATCH /staff-access/{id}`, `GET /branches/{id}/features`, `PUT /branches/{id}/features/{feature_key}`, `GET/POST /admin/users`, `PATCH /admin/users/{id}`, `GET /admin/users/{id}/export`, `POST /admin/users/{id}/anonymize`. Роли: создание филиала — только `admin`; изменение/закрытие/staff/features — `admin`/`director` с `manage`; чтение филиалов — `STAFF_ROLES`; `/admin/users` — `admin`/`director` (anonymize — только `admin`).
  - `organization/worker.py` + `main.lifespan`: фоновая проверка наступивших `closes_at` с интервалом `BRANCH_CLOSURE_CHECK_INTERVAL_SECONDS` (добавлено в `Settings`, `.env.example`, `spec.md` §24).
  - Публичные межмодульные сервисы: `groups.services.get_active_group_refs/get_active_teacher_refs` (без импорта внутренних моделей из organization), `notifications.services.add_outbox_event` (запись события без commit для той же транзакции), `identity` дополнен `list_users`, `count_active_admins`, `update_user_account`, `anonymize_user_account`, `anonymize_user_devices` и реэкспортом `list_user_devices`/`revoke_all_user_sessions`.
  - Добавлена зависимость `tzdata` (IANA-пояса на Windows/минимальных образах). В `spec.md` §19.2 добавлены endpoints feature-флагов.
  - Тесты `tests/test_organization.py`: CRUD/валидация филиалов, видимость и запреты директора (чужой → `404`, создание филиала/admin → `403`), блокировка закрытия активными группами и преподавателями (`409 branch_has_active_resources`), фоновая проверка `closes_at` (закрытие применяется / блокируется и создаёт outbox-событие), feature-флаги и staff-access, защита последнего администратора, экспорт и обезличивание пользователя.
  - Проверено: `ruff format/check`, `mypy app tests` (95 файлов), `radon cc app -s -n C` (пусто), `pytest` — **59 passed**, backend-образ пересобран, `GET /health` → `200`.

- **2026-12-24 — Этап 2: аутентификация, устройства и rate limiting:**
  - `core/rate_limit.py`: атомарный Lua-скрипт (`INCR` + `EXPIRE` + `TIME`) с `RateLimitScope`/`RATE_LIMIT_KEY_PREFIXES`/`RATE_LIMIT_LUA_SCRIPT` в `core/consts.py`; `RateLimitResult` в `core/schemas.py`; `hit_rate_limit`, `enforce_rate_limit`, `get_request_identifier` (суточный `hash_ip` или хэш хоста для не-IP клиентов в тестах), заголовки `X-RateLimit-Limit/Remaining/Reset` и `Retry-After` на `429`; `RateLimitError` и `AppError.headers`; заголовки сохраняются в `request.state.rate_limit_headers` и добавляются обработчиками ошибок.
  - `app/modules/identity`: `consts.py` (cookie/Redis-шаблоны), `utils.py` (ключи, cookie, JSON-запись refresh-сессии, нормализация email/имени, извлечение Bearer), `schemas.py` (строгие запросы/ответы с `Attributes:`), `services.py` (создание/аутентификация пользователя, смена пароля, выдача/ротация refresh-сессий, reuse detection с отзывом семейства, отзыв семейства/всех сессий кроме текущей/сессий устройства, CRUD устройств), `api.py` (`/auth/register`, `/auth/login`, `/auth/refresh`, `/auth/logout`, `/auth/me`, `/auth/change-password`, `/auth/devices`, `DELETE /auth/devices/{device_id}`). Web получает refresh в `httpOnly` cookie (`SameSite=Lax`, `Path=/api/v1/auth`, `Secure` в production), mobile — в теле ответа и обязан передавать `device_id` при refresh; при повторном использовании ротированного токена отзывается всё семейство (`refresh_token_reused`).
  - `app/api/deps.py` (реэкспорт из `app/api/__init__.py`): `get_current_token`, `get_current_user`, `require_auth(scope, roles=...)` (проверка access JWT + активности + роли; `scope` зарезервирован для API-ключей этапа 20), `auth_rate_limit` (лимит `rl:auth:{ip_hash}` на register/login/refresh).
  - `GET /api/v1/meta` (`app/api/v1/meta.py`): `{"api_version": "v1", "min_app_version": {"android": ..., "ios": ...}}`.
  - CLI `app/cli.py`: `python -m app.cli create_admin [--email] [--password] [--full-name]`; хэширует пароль Argon2id, создаёт `admin` с `has_all_branches = true`, обрабатывает ошибки без вывода секретов; интерактивный ввод недостающих полей через `input`/`getpass`.
  - Запрещено раскрывать существование аккаунта: неверный пароль, неизвестный email и неактивный аккаунт возвращают одинаковый `401 invalid_credentials`; dummy-проверка Argon2id выполняется и для отсутствующего пользователя.
  - В `spec.md` §19.2 уточнены эндпоинты auth (`POST /auth/change-password`, `GET /auth/devices`, `DELETE /auth/devices/{device_id}`).
  - Добавлена зависимость `email-validator` (для `EmailStr`). В тестах добавлены `tests/consts.py` (общие константы/env), session-scoped `client` и очищающий `auth_client` с Redis/PostgreSQL cleanup; тесты: `test_auth.py` (web/mobile цепочки, reuse, logout, устройства, смена пароля, одинаковый 401), `test_rate_limit.py`, `test_deps.py`, `test_meta.py`, `test_cli.py`.
  - Проверено: `ruff format/check`, `mypy app tests` (84 файла), `radon cc app -s -n C` (пусто), `pytest` — **52 passed**, пересборка backend-образа и smoke `GET /health`/`GET /api/v1/meta` → `200`.

- **2026-12-24 — Замечания пользователя по оформлению кода:**
  - `NAMING_CONVENTION` перенесена из `core/database.py` в `core/consts.py`.
  - ORM-миксины вынесены в отдельный `app/core/mixins.py` (`UUIDPrimaryKeyMixin`, `TimestampMixin`), `core/database.py` оставлен для `Base`, `build_enum_check`, подключения и health-проверки БД.
  - Константы перенесены в `consts.py`: `FORBIDDEN_FILENAME_CHARS`, `BYTES_IN_MEGABYTE`, `DEFAULT_ERROR_CODE`, `DEFAULT_ERROR_MESSAGE`, `SLUG_PATTERN`, `SLUG_ALLOWED_PATTERN`, `CYRILLIC_TRANSLITERATION`; `MODULE_NAMES` — в `app/modules/consts.py`; тестовые константы (`TEST_DATABASE_URL`, `TEST_REDIS_URL`, `TEST_UPLOAD_DIR`, `EXPECTED_TABLES`) — в `tests/consts.py`; `DUMMY_PASSWORD_HASH` переименован во внутренний `_dummy_password_hash`.
  - Отступы приведены к правилу: пустая строка до и после блоков `if` и `for` (кроме первого/последнего блока в теле; после докстринга — обязательна), `if`/`elif`/`else` и `try`/`except`/`finally` пишутся слитно без пустых строк между ветвями. Проверено временным AST/строковым чекером (0 нарушений).
  - В docstring'и всех 44 ORM-моделей добавлена секция `Attributes:` с назначением каждой колонки (включая `id`, `created_at`, `updated_at`), аналогично описаны поля Pydantic-схем (`TokenPayload`, `ApiKeyMaterial`, `ValidatedFile`, `HealthResponse`).
  - Правила закреплены в `AGENTS.md` (раздел «Форматирование условий и блоков», «Разделение модулей внутри пакета», «Документация кода»).

- **2026-12-24 — Замечание пользователя: перечисления переведены на `StrEnum`:**
  - Все доменные перечисления (ранее `tuple[str, ...]` в `consts.py`) переведены на `enum.StrEnum`. Общие: `TokenType`, `UserRole`, `CreatedVia`, `LessonFormat`, `Locale` — в `app/core/types.py`; доменные — в `app/modules/<модуль>/types.py` (`DevicePlatform`, `StaffAccessLevel`, `CourseStatus`, `CourseDelivery`, `GroupStatus`, `GroupStudentStatus`, `GuardianLinkStatus`, `LessonStatus`, `LessonChangeRequestStatus`, `AttendanceStatus`, `MakeupStatus`, `MaterialType`, `SubmissionStatus`, `QuizStatus`, `QuestionType`, `QuizAttemptStatus`, `InvoiceStatus`, `PaymentMethod`, `SubscriptionStatus`, `LedgerEntryType`, `RecipientType`, `AccrualSourceType`, `AccrualStatus`, `PayrollPeriodStatus`, `LeadSource`, `LeadStatus`, `ModerationStatus`, `OutboxStatus`, `NotificationChannel`).
  - `attendance/consts.py` оставлен только для `CHARGED_ATTENDANCE_STATUSES: frozenset[AttendanceStatus]`.
  - Добавлена `build_enum_check(column, enum_type)` в `core/database.py`; все CHECK-ограничения моделей со статусами теперь строятся из enum'ов (SQL-expression не изменился, `alembic check` подтверждает отсутствие расхождений с миграциями).
  - `TokenPayload.type` типизирован `TokenType`, в JWT записывается `token_type.value`.

- **2026-12-24 — Этап 1: модели, миграции и ядро безопасности:**
  - Созданы 12 доменных пакетов в `app/modules/` (`identity`, `organization`, `catalog`, `groups`, `schedule`, `attendance`, `learning`, `billing`, `compensation`, `crm`, `feedback`, `notifications`) с `types.py` (перечисления `StrEnum`), `consts.py` (при необходимости), `models.py` и публичными реэкспортами в `__init__.py`; всего **44 ORM-модели** по таблицам §18 (`users` … `telegram_links`). Нет ORM `relationship()` между модулями — только FK по строковым именам таблиц, чтобы модули не импортировали внутренние модели друг друга.
  - В `app/core/database.py` добавлены `NAMING_CONVENTION`, миксины `UUIDPrimaryKeyMixin` (UUID PK, `gen_random_uuid()`) и `TimestampMixin` (`created_at`/`updated_at`). Партиальные уникальные индексы: активные преподаватели группы (`uq_group_teachers_active`, `uq_group_teachers_primary_active`), активная запись студента в группе (`uq_group_students_active_group_student`), активная пара родитель-студент (`uq_guardian_links_active_pair`), единственное списание на ссылку (`uq_subscription_ledger_charge_reference`), активные Telegram-привязки. Дополнительные поля реализации: `courses.owner_id` (владелец курса для «своих курсов» завуча), `invoices.branch_id`/`currency`, `subscriptions` без привязки к филиалу, `leads.anonymized_at`, `payments.currency`, `teacher_profiles.display_name` и др. (полные поля — в `app/modules/*/models.py`).
  - Созданы **44 миграции Alembic** — по одной на таблицу, линейная цепочка в порядке внешних ключей (от `users` до `telegram_links`); `alembic/env.py` вызывает `import_all_models()`. Каждая `upgrade()` создаёт таблицу с ограничениями и индексами, `downgrade()` удаляет только эту таблицу.
  - `app/core/security.py`: Argon2id через `pwdlib` (`hash_password_sync`/`hash_password`, `verify_password_sync`/`verify_password`, dummy-хэш и `verify_password_or_dummy` в ограниченном `ThreadPoolExecutor`); JWT access/refresh (`create_access_token`, `create_refresh_token`, `decode_token`, claims `sub/type/jti/fam/iat/exp` и опциональный `did`); API-ключи `shub_<32 urlsafe>` (генерация, SHA-256, префикс, проверка формата); SHA-256 токенов; суточный солёный `hash_ip` (IPv4/IPv6, нормализация); шифрование полей Fernet (`encrypt_field`/`decrypt_field`, `generate_field_encryption_key`). `TokenPayload`, `ApiKeyMaterial`, `ValidatedFile` — в `app/core/schemas.py`.
  - `app/core/exceptions.py` (`AppError` и подклассы) и `app/core/utils.py` (`resolve_http_error`, `register_exception_handlers`) — единый формат `{"error":{"code","message","details"}}`, обработка `AppError`, `RequestValidationError` (без исходных значений), `HTTPException` и необработанных исключений (`500` без деталей); обработчики подключены в `app/main.py`.
  - `app/core/reserved.py`: `slugify` (транслитерация кириллицы), `validate_slug` (3–64, `^[a-z0-9]+(-[a-z0-9]+)*$`, `RESERVED_SLUGS`), `validate_url`/`parse_url` (только `http`/`https`, без userinfo, пробелов и самоссылок на `BASE_URL`/localhost), `validate_password` (15–128), `validate_mime_type` и whitelist `ALLOWED_UPLOAD_MIME_TYPES`.
  - `app/core/files.py`: `sanitize_filename`, `validate_file_upload` (размер/тип/расширение), `build_storage_key` (UUID + расширение), `resolve_storage_path` (защита от path traversal), `build_file_response_headers` (`attachment`, `filename*`, `nosniff`, `private, no-store`).
  - Добавлены зависимости `pwdlib[argon2]`, `PyJWT`, `cryptography`; dev-значение `JWT_SECRET_KEY` в `config.py`/`.env.example`/`docker-compose.yml` удлинено до ≥32 байт (устранено предупреждение PyJWT).
  - Проверено: `ruff format/check` чисто (включая миграции), `mypy app tests` — 0 ошибок (65 файлов), `radon cc app -s -n C` пусто, `pytest` — **37 passed** (`test_security.py`, `test_reserved.py`, `test_files.py`, `test_errors.py`, `test_models.py`, `test_health.py`); `alembic upgrade head` (44 шага), `alembic downgrade base`, 44× пошаговый `alembic downgrade -1`, повторный `upgrade head`, `alembic check` — `No new upgrade operations detected`; в БД 45 таблиц (44 + `alembic_version`); backend-образ пересобран, `GET /health` → `200 ok`.

- **2026-12-24 — Этап 0: инфраструктурный скелет:**
  - Создан бэкенд: `backend/pyproject.toml` (ruff/mypy/pytest/radon), `app/main.py` (lifespan с закрытием пула PostgreSQL и Redis), `app/core/` (`config.py` с полным набором настроек §24, `consts.py`, `database.py`, `redis.py`, `storage.py`), `app/api/v1/` (`health.py`, `schemas.py`, `types.py`, `router.py`), асинхронный `alembic/env.py` и `alembic.ini`.
  - `GET /health` проверяет PostgreSQL (`SELECT 1`), Redis (`PING`) и запись пробного файла в `UPLOAD_DIR`; ответ плоский: `{"status":"ok","db":"ok","redis":"ok","storage":"ok"}`, при сбое любого компонента — HTTP `503` с тем же набором полей. Тест — `tests/test_health.py` против PostgreSQL `127.0.0.1:15432` и Redis `127.0.0.1:16379`.
  - Создан фронтенд: Vue 3 + TypeScript + Vite 6 + Tailwind CSS v4 + Pinia + vue-i18n (RU/EN) + axios-инстанс `src/api/client.ts`, тёмная тема через class-стратегию Tailwind; сборка без предупреждений о размере чанка.
  - Создан мобильный Flutter-скелет (`mobile/`) вручную, так как Flutter SDK в окружении отсутствует; `flutter analyze`/`flutter test` не запускались.
  - `docker-compose.yml`: `db` (PostgreSQL 16, порт `15432`), `redis` (Redis 7, порт `16379`), `backend`, `frontend`, `nginx` (unprivileged, наружу `8080:8080`), bind-том `./data/uploads`; healthcheck'и у всех сервисов; dev-бэкенд монтируется с `--reload`.
  - Добавлены `.env.example` (все переменные §24, dev-заглушки секретов), обновлён `.gitignore`, `README.md` и `AGENTS.md`.
  - Проверено: `ruff format/check`, `mypy app tests`, `radon cc app -s -n C` (пусто), `pytest` (1 passed), `alembic upgrade head`, `npm run typecheck`, `npm run build`, `docker compose up -d --build`; `GET http://localhost:8080/health` → `200` с `db=redis=storage=ok`; фронтенд открывается на `:8080`.
  - Исторические записи журнала ниже относятся к ранней v1-спецификации; актуальная схема БД и план этапов (0–21) — в `spec.md` v2.

- **2026-12-24 — Формирование проекта StudyHub и перенос правил:**
  - Создан отдельный репозиторий `D:\Project\studyhub` для **StudyHub** — self-hosted LMS для обеспечения учебной деятельности.
  - Правила и архитектурные практики выделены из опыта проекта Shortify (документация, типизация, структура модулей, импорты, миграции «одна таблица — одна миграция», безопасность, Rate Limiting, API-ключи/scopes, MCP, наблюдаемость, CI/деплой) и перенесены в этот `AGENTS.md` без проектной специфики Shortify.
  - Стек: **FastAPI + PostgreSQL 16 + Redis 7 + Vue 3 (TypeScript, Vite, Tailwind CSS v4) + Nginx + Docker**; дополнительные контуры — файловое хранилище `/data/uploads`, MCP-сервер `/mcp`, API-ключи со scopes, Prometheus/Grafana/Loki/Tempo, опциональные Sentry/GlitchTip и OpenTelemetry.
  - Роли: `student`, `teacher`, `admin`, `parent` (родитель/куратор). Публичная регистрация создаёт только студента; первый администратор создаётся CLI `python -m app.cli create_admin`; преподаватели и родители создаются администратором.
  - Доменные модули первой версии: курсы и участники, модули и материалы (text/link/file), задания и сдачи с оцениванием, расписание и посещаемость, тесты и попытки с автопроверкой, подтверждаемые связи «родитель/куратор — студент», аналитика и отчёты, API-ключи, MCP, администрирование пользователей.
  - Схема БД включает 14 таблиц (`users`, `api_keys`, `courses`, `course_members`, `course_modules`, `materials`, `assignments`, `submissions`, `schedule_lessons`, `attendance`, `quizzes`, `quiz_questions`, `quiz_attempts`, `guardian_links`) — по одной миграции Alembic на каждую.
  - `spec.md` содержит полную спецификацию (§1–§11): роли/матрица доступа, архитектура, структура репозитория, схема БД, безопасность и лимиты, контракт API, MCP-инструменты, переменные окружения, поэтапный план на **18 этапов (0–18)** с DoD, чек-лист приёмки и наблюдаемость.
  - Код приложения ещё не создан: текущая точка старта — Этап 0 (инфраструктурный скелет). До начала этапа 0 зафиксированы только `spec.md`, `AGENTS.md`, `README.md`.

---

## 3. Текущее состояние проекта

- **Готово:**
  - Этап 0 — инфраструктурный скелет: FastAPI (`/health` с проверкой PostgreSQL, Redis и файлового хранилища), настройки §24, асинхронный Alembic, Vue 3 + TypeScript + Tailwind CSS v4 скелет с RU/EN, `mobile/` Flutter-скелет, `docker-compose.yml` (db, redis, backend, frontend, nginx, `./data/uploads`), `nginx/nginx.conf`, `.env.example`, `README.md`, `AGENTS.md`.
  - Этап 1 — модели и ядро безопасности: 44 ORM-модели в 12 модулях, 44 миграции Alembic (по одной таблице), `core/security.py` (Argon2id, JWT, API-ключи, хэш IP, шифрование полей), единый формат ошибок, валидаторы slug/URL/пароля/MIME и файловые утилиты; 37 тестов проходят, миграции проверены upgrade/downgrade и `alembic check`.
  - Этап 2 — аутентификация, устройства и rate limiting: Redis Lua rate limiting с заголовками/`429`/`Retry-After`, регистрация/вход/refresh с ротацией и reuse-детекцией для web (cookie) и mobile (тело + `device_id`), logout, смена пароля с отзывом сессий, устройства и их отзыв, `GET /api/v1/meta`, CLI `create_admin`, `get_current_user`/`require_auth(scope)` с ролями; 52 теста проходят.
  - Этап 3 — филиалы и сотрудники: CRUD филиалов, `resolve_visible_branches`, `staff_branch_access` (view/manage, `is_remote`), feature-флаги, закрытие с датой и проверкой `branch_has_active_resources` сразу и фоновой задачей (с событием `branch.closing_blocked` в outbox), reopening, `/admin/users` с ограничениями директора, защитой последнего администратора, экспортом и обезличиванием; 59 тестов проходят.
  - Этап 4 — курсы, планы и публичный каталог: CRUD курсов/планов/версий/тарифов/профилей преподавателей, строгий порядок тем, whitelist-DTO публичного каталога и наборов с кэшем и версионированием, публичные заявки лидов с шифрованием телефона и rate limiting; 64 теста проходят.
  - Этап 5 — группы, зачисление и переводы: статусы/переходы групп, расписание, преподаватели, завуч, коэффициент, зачисление с проверкой вместимости/филиала/курса, перевод между филиалами с сохранением истории и абонемента, исключение; 66 тестов проходят.
  - Этап 6 — занятия, переносы, онлайн-ссылки и календарь: генерация занятий по шаблону и плану с учётом часового пояса/DST, статусы и строгий порядок тем, переносы с историей и проверкой конфликтов, отмена школой без сдвига тем, запросы студентов, публикация онлайн-ссылок и фоновая проверка дедлайна, календарь по ролям и персональная iCal-подписка с отзывом токена; 70 тестов проходят.
  - Этап 7 — посещаемость и отработки: массовая отметка посещаемости с `Idempotency-Key`, окно исправлений и причины, чтение по ролям, слоты отработок по теме/филиалу/вместимости/пересечениям, запись/отмена с дедлайном, статусы отработок, очередь завуча и rate limiting; 72 теста проходят.
  - Этап 8 — учебный контент: модули курса, материалы text/link/file с загрузкой и авторизованным скачиванием, задания и сдачи с дедлайном/перезаписью/оцениванием, тесты трёх типов вопросов с автопроверкой, таймером, окном доступности и скрытием правильных ответов; 75 тестов проходят.
  - Этап 9 — финансы: счета и платежи с `Idempotency-Key`, абонементы, append-only журнал списаний, списание/компенсация при отметках посещаемости, события `subscription.low`/`exhausted`, ручная корректировка, возвраты и отчёт по долгам с feature-флагом; 77 тестов проходят.
  - `spec.md` — техническая спецификация v2 и поэтапный план (Этапы 0–21).
  - `AGENTS.md` — правила проекта, проверенные технические нюансы и журнал решений.
  - `README.md` — описание проекта, статус и инструкции запуска.
- **Следующий шаг:** Этап 10 из `spec.md` — ставки, лиды и менеджерские начисления: `teacher_rates` (приоритет курс → базовая), начисления за `held` с `rate_coefficient`, лиды (воронка, назначение, шифрование, обезличивание), `manager_rules`, `payroll_periods` и выгрузка ведомости.
