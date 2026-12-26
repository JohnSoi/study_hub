# StudyHub

**StudyHub** — self-hosted LMS для учебных центров и школ с филиалами: публичный сайт, курсы и строгие планы, группы и зачисление, расписание и переносы, посещаемость и отработки, материалы, задания и тесты, абонементы и счета, ставки и лиды, отзывы и оценки преподавателей, уведомления, аналитика, API-ключи и MCP.

## Статус

Проект в разработке по этапам `spec.md` §25. **Этапы 0–18 завершены:** инфраструктура, модели/миграции, безопасность, аутентификация и rate limiting, филиалы и пользователи, курсы и публичный каталог, группы с зачислением и переводами, занятия/переносы/онлайн-ссылки и календарь с iCal, посещаемость и отработки, учебный контент (материалы, задания, тесты), финансы (счета, платежи, абонементы, списания и долги), ставки, лиды и начисления с ведомостью, отзывы/оценки/модерация, уведомления (outbox-воркер, каналы, предпочтения, напоминания, Telegram), аналитика и отчёты, веб-база с публичным сайтом и входом, ролевые веб-кабинеты, мобильный каркас Flutter с входом/регистрацией и функциями студента, родителя и преподавателя (расписание, обучение, посещаемость и отработки, финансы, отзывы, уведомления, подопечные, преподавательские занятия/задания/аналитика, офлайн-кэш и push-переходы), наблюдаемость (JSON-логи с редакцией секретов и ПД, `X-Request-ID` и безопасный access-лог, метрики Prometheus на внутреннем `/metrics`, JSON-логи Nginx, ротация Docker-логов).

- [`spec.md`](spec.md) — источник правды: архитектура, роли и доступ, доменные модули, модель данных, контракт API, безопасность, наблюдаемость, конфигурация и поэтапный план (Этапы 0–20).
- [`AGENTS.md`](AGENTS.md) — обязательные правила кода, стиля, архитектуры и процесса для ИИ-агентов и разработчиков, а также журнал принятых решений.

## Стек

- **Бэкенд:** Python 3.12+, FastAPI, SQLAlchemy 2.0 (async), PostgreSQL 16, Alembic, Redis 7, Pydantic v2, `pydantic-settings`
- **Фронтенд:** Vue 3, TypeScript, Vite 6, Tailwind CSS v4, Pinia, Vue Router, vue-i18n (RU/EN), axios, `@lucide/vue`
- **Мобильное приложение:** Flutter/Dart 3 (`mobile/`)
- **Инфраструктура:** Docker Compose, Nginx, локальное файловое хранилище `./data/uploads`
- **Наблюдаемость:** JSON-логи в `stderr` с редакцией секретов и ПД, сквозной `X-Request-ID`, безопасный access-лог, метрики Prometheus на внутреннем `GET /metrics`, JSON-логи Nginx, ротация Docker-логов; мониторинг (Prometheus, Grafana, Loki, Tempo, Alertmanager), Sentry/GlitchTip и OpenTelemetry — на следующих этапах

## Роли

`admin`, `director`, `academic_head` (завуч), `teacher`, `manager`, `student`, `parent` — полная матрица прав в `spec.md` §3.

## Быстрый старт

1. Для локальной разработки `.env` не обязателен (Compose использует dev-значения по умолчанию); при необходимости скопировать `.env.example` в `.env` и заменить dev-значения секретов.
2. Поднять стек:

   ```bash
   docker compose up --build
   ```

3. Проверить:
   - `GET http://localhost:8080/health` → `200`, `{"status":"ok","db":"ok","redis":"ok","storage":"ok"}`
   - фронтенд — `http://localhost:8080/`
   - документация API — `http://localhost:8080/docs`

### Локальные проверки бэкенда

```bash
cd backend
python -m venv .venv
.venv/Scripts/python -m pip install -e ".[dev]"
.venv/Scripts/python -m ruff format .
.venv/Scripts/python -m ruff check .
.venv/Scripts/python -m mypy app tests
.venv/Scripts/python -m radon cc app -s -n C
.venv/Scripts/python -m pytest
```

Тесты обращаются к PostgreSQL на `127.0.0.1:15432` и Redis на `127.0.0.1:16379`, проброшенным из dev-`docker-compose.yml` (`docker compose up -d db redis`).

### Локальные проверки фронтенда

```bash
cd frontend
npm.cmd install
npm.cmd run typecheck
npm.cmd run build
```

### Мобильное приложение

```bash
cd mobile
flutter pub get
flutter analyze
flutter test
```

Локальные особенности и сборка web-smoke описаны в [`mobile/README.md`](mobile/README.md). Версия приложения (`APP_VERSION`, по умолчанию `1.0.0`), адрес API (`API_BASE_URL`, по умолчанию `http://10.0.2.2:8080` для Android и `http://localhost:8080` для web/остальных) и включение FCM (`FCM_ENABLED`, по умолчанию `false`) задаются через `--dart-define`.

## Следующий шаг

**Этап 19** из `spec.md`: мониторинг, трейсинг, Sentry и аудит — `docker-compose.monitoring.yml` и конфиги §23.5 (Prometheus, Grafana, Loki, Tempo, Alertmanager, экспортеры), дашборды и алерты, OpenTelemetry → Tempo, опциональные Sentry/GlitchTip, `core/audit.py` и подключение событий §17, retention-политика.
