# StudyHub

**StudyHub** — self-hosted LMS для учебных центров и школ с филиалами: публичный сайт, курсы и строгие планы, группы и зачисление, расписание и переносы, посещаемость и отработки, материалы, задания и тесты, абонементы и счета, ставки и лиды, отзывы и оценки преподавателей, уведомления, аналитика, наблюдаемость и мониторинг.

## Статус

Проект прошёл этапы 0–20 `spec.md` §25. **Все этапы завершены:** инфраструктура, модели/миграции, безопасность, аутентификация и rate limiting, филиалы и пользователи, курсы и публичный каталог, группы с зачислением и переводами, занятия/переносы/онлайн-ссылки и календарь с iCal, посещаемость и отработки, учебный контент (материалы, задания, тесты), финансы (счета, платежи, абонементы, списания и долги), ставки, лиды и начисления с ведомостью, отзывы/оценки/модерация, уведомления (outbox-воркер, каналы, предпочтения, напоминания, Telegram), аналитика и отчёты, веб-база с публичным сайтом и входом, ролевые веб-кабинеты, мобильный каркас Flutter с входом/регистрацией и функциями студента, родителя и преподавателя (расписание, обучение, посещаемость и отработки, финансы, отзывы, уведомления, подопечные, преподавательские занятия/задания/аналитика, офлайн-кэш и push-переходы), наблюдаемость (JSON-логи с редакцией секретов и ПД, `X-Request-ID`, метрики Prometheus, JSON-логи Nginx, ротация Docker-логов), мониторинг и трейсинг (Prometheus/Grafana/Loki/Tempo/Alertmanager, OpenTelemetry, Sentry/GlitchTip опционально, аудит всех событий §17), продакшен (Nginx TLS/ACME/HSTS, `docker-compose.prod.yml`, production-валидация секретов, CI и release-сборки Flutter). API-ключи и MCP исключены из плана (§25).

- [`spec.md`](spec.md) — источник правды: архитектура, роли и доступ, доменные модули, модель данных, контракт API, безопасность, наблюдаемость, конфигурация и поэтапный план (Этапы 0–20).
- [`AGENTS.md`](AGENTS.md) — обязательные правила кода, стиля, архитектуры и процесса для ИИ-агентов и разработчиков, а также журнал принятых решений.

## Стек

- **Бэкенд:** Python 3.12+, FastAPI, SQLAlchemy 2.0 (async), PostgreSQL 16, Alembic, Redis 7, Pydantic v2, `pydantic-settings`
- **Фронтенд:** Vue 3, TypeScript, Vite 6, Tailwind CSS v4, Pinia, Vue Router, vue-i18n (RU/EN), axios, `@lucide/vue`
- **Мобильное приложение:** Flutter/Dart 3 (`mobile/`)
- **Инфраструктура:** Docker Compose, Nginx, локальное файловое хранилище `./data/uploads`
- **Наблюдаемость и мониторинг:** JSON-логи в `stderr` с редакцией секретов и ПД, сквозной `X-Request-ID`, безопасный access-лог, метрики Prometheus на внутреннем `GET /metrics`, JSON-логи Nginx, ротация Docker-логов, аудит `studyhub.audit`; отдельный стек `docker-compose.monitoring.yml` (Prometheus, Alertmanager, Loki, Promtail, Tempo, Grafana, node/postgres/redis/blackbox exporters, retention 15d/7d/7d, 13 правил алертов, 5 дашбордов); опционально OpenTelemetry → Tempo и Sentry/GlitchTip (backend и web)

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

Мониторинг и трейсинг поднимаются отдельно после основного стека:
`docker compose -f docker-compose.monitoring.yml up -d` (Grafana — `http://127.0.0.1:3000`, остальные порты только на `127.0.0.1`), подробности и проверка конфигов — в [`monitoring/README.md`](monitoring/README.md). Для трейсов включите `OTEL_ENABLED=true` у backend; для Sentry/GlitchTip — непустые `SENTRY_DSN` (backend) и `VITE_SENTRY_DSN` (web, build-arg).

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

## Продакшен

Продакшен-стек описан в `docker-compose.prod.yml` (PostgreSQL, Redis, backend, frontend и Nginx с TLS) и `nginx/nginx.prod.conf`:

- HTTPS на `443` (TLS 1.2/1.3, HTTP/2, HSTS, `nosniff`, `X-Frame-Options`, `Referrer-Policy`, `Permissions-Policy`), HTTP `80` → `301` на HTTPS, ACME webroot `/.well-known/acme-challenge/` (`./nginx/acme` → `/var/www/acme`), сертификаты читаются из `./nginx/certs` (монтируются read-only).
- API/`/health`/`/mcp`/`/docs`/`/openapi.json` проксируются на backend с `Cache-Control: no-store` (сохраняется `Cache-Control` backend, если он задан) и `X-Request-ID`; `/assets/` — immutable-кэш 1 год; `/metrics` снаружи возвращает `404`.
- Все сервисы с `restart: always`, healthcheck, `no-new-privileges`, named volumes (`postgres_data`, `redis_data`, `uploads_data`) и ротацией Docker-логов `json-file`; БД и Redis находятся только во внутренней сети, Nginx имеет статический адрес в сети `edge`, backend доверяет `X-Forwarded-For` только IP Nginx (`--forwarded-allow-ips`).
- `POSTGRES_PASSWORD` обязателен (`${POSTGRES_PASSWORD:?}`); при `ENVIRONMENT=production` `Settings` отклоняет пустые, короткие и шаблонные секреты: `JWT_SECRET_KEY` ≥ 32, `IP_HASH_SALT` ≥ 32, `FIELD_ENCRYPTION_KEY` задан, `POSTGRES_PASSWORD` ≥ 16, `GRAFANA_ADMIN_PASSWORD` ≥ 16 (если используется); текст ошибки не содержит значений секретов.

Порядок запуска (значения секретов генерируются и не коммитятся):

```powershell
$env:POSTGRES_PASSWORD = "<случайный пароль ≥ 16>"
$env:JWT_SECRET_KEY = "<случайный ключ ≥ 32>"
$env:IP_HASH_SALT = "<случайная соль ≥ 32>"
$env:FIELD_ENCRYPTION_KEY = "<Fernet-ключ>"
$env:BASE_URL = "https://studyhub.example.com"
$env:CORS_ORIGINS = "https://studyhub.example.com"

docker compose -f docker-compose.prod.yml up -d --build
docker compose -f docker-compose.prod.yml exec -T backend alembic upgrade head
```

Для локального smoke с самоподписанным сертификатом положите `fullchain.pem` и `privkey.pem` в `nginx/certs/` (каталог в `.gitignore`); проверить: `curl -k https://localhost/health` → `200` и `curl -i http://localhost/` → `301` на HTTPS. Сертификаты Let's Encrypt выпускаются через ACME webroot `./nginx/acme` и монтируются в `nginx/certs`.

## CI

`.github/workflows/ci.yml` содержит задания:

- **backend** — PostgreSQL 16 и Redis 7 сервисы, `ruff format --check`, `ruff check`, `mypy app tests`, `radon cc app -s -n C`, `alembic upgrade head`, `pytest`;
- **frontend** — `npm ci`, `npm run typecheck`, `npm run build`;
- **mobile** — `dart pub get`, `flutter gen-l10n`, `flutter analyze --no-pub`, `flutter test --no-pub`;
- **mobile-android-release** — `flutter build apk --release` (артефакт `studyhub-android-apk`), **mobile-ios-release** — `flutter build ios --release --no-codesign` (артефакт `studyhub-ios-app`);
- **docker** — сборка образов backend/frontend, `docker compose config` для dev/monitoring/prod, `promtool check config` и `amtool check-config`.

## Приёмка

Чек-лист приёмки — `spec.md` §26. Локальный production-smoke через HTTPS (самоподписанный сертификат) подтверждает здоровье стека, публичный сайт и каталог, вход/выход/refresh для web и mobile, работу всех ролей (`admin`, `director`, `academic_head`, `teacher`, `manager`, `student`, `parent`), загрузку и скачивание файлов, счета и платежи; smoke-данные после проверки очищены. API-ключи и MCP в объём первой версии не входят.
