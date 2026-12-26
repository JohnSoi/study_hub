# StudyHub Monitoring

Стек мониторинга и наблюдаемости StudyHub (§23 `spec.md`): Prometheus, Alertmanager,
Loki, Promtail, Tempo, Grafana, экспортеры `node_exporter`, `postgres_exporter`,
`redis_exporter`, `blackbox_exporter`. Все сервисы подключены к внешней сети
`studyhub_default` (создаётся `docker-compose.yml`) и имеют ротацию Docker-логов
`json-file` (`max-size: 10m`, `max-file: 5`).

## Запуск

1. Поднять основной стек (`docker compose up -d`), чтобы существовала сеть
   `studyhub_default` и контейнеры `backend`, `db`, `redis`.
2. Запустить мониторинг (порты опубликованы только на `127.0.0.1`):

   ```powershell
   docker compose -f docker-compose.monitoring.yml up -d
   ```

   Grafana: `http://127.0.0.1:3000` (`GRAFANA_ADMIN_USER` /
   `GRAFANA_ADMIN_PASSWORD`, dev-дефолт `admin`/`admin`).
   Prometheus: `http://127.0.0.1:9090`, Alertmanager: `http://127.0.0.1:9093`,
   Loki: `http://127.0.0.1:3100`, Tempo: `http://127.0.0.1:3200`.

3. Для трейсов включить `OTEL_ENABLED=true` у backend (в `.env` или окружении
   `docker compose up -d backend`); экспорт идёт на `http://tempo:4318/v1/traces`.
   Sentry/GlitchTip включается непустым `SENTRY_DSN` (backend) и `VITE_SENTRY_DSN`
   (web, build-arg образа `frontend`).

## Состав

| Каталог | Назначение |
|---|---|
| `monitoring/prometheus/` | `prometheus.yml` (scrape backend `/metrics`, Loki, Tempo, Alertmanager, экспортеров, blackbox-проб), `alerts.yml` (13 правил: доступность, 5xx, p95, 429, outbox lag, уведомления, онлайн-ссылки, TLS, диск, Redis eviction, цели) |
| `monitoring/alertmanager/` | `alertmanager.yml` (группировка, inhibition critical→warning, webhook-receiver; URL заменяется из `ALERT_WEBHOOK_URL`, dev-дефолт `http://host.docker.internal:5001/alerts`) |
| `monitoring/loki/` | `loki-config.yml` (single binary, filesystem, retention 168h/7 дней, compactor) |
| `monitoring/promtail/` | `promtail-config.yml` (Docker service discovery по `docker.sock`, метки из container labels `com.docker.compose.project/service`, JSON-pipeline) |
| `monitoring/tempo/` | `tempo.yml` (OTLP gRPC 4317/HTTP 4318, local storage, block retention 168h) |
| `monitoring/grafana/` | Провisioning datasources (`Prometheus`, `Loki`, `Tempo`) и 5 дашбордов: HTTP/API, отработки/переносы, финансы, уведомления/outbox, инфраструктура |
| `monitoring/blackbox/` | `blackbox.yml` (модули `http_2xx` и `tcp_connect`) |

Retention: Prometheus 15 дней (`--storage.tsdb.retention.time=15d`), Loki 7 дней,
Tempo 7 дней; логи/метрики/трейсы аудита — в Loki 7 дней (§23.4).

## Проверка конфигураций

```powershell
docker compose -f docker-compose.monitoring.yml config --quiet
docker run --rm --entrypoint /bin/promtool -v "D:\Project\studyhub\monitoring\prometheus:/etc/prometheus:ro" prom/prometheus:v2.55.1 check config /etc/prometheus/prometheus.yml
docker run --rm --entrypoint /bin/amtool -v "D:\Project\studyhub\monitoring\alertmanager:/etc/alertmanager:ro" prom/alertmanager:v0.27.0 check-config /etc/alertmanager/alertmanager.yml
docker run --rm --entrypoint /usr/bin/loki -v "D:\Project\studyhub\monitoring\loki:/etc/loki:ro" grafana/loki:3.2.1 --config.file=/etc/loki/loki-config.yml --verify-config
docker run --rm --entrypoint /usr/bin/promtail -v "D:\Project\studyhub\monitoring\promtail:/etc/promtail:ro" grafana/promtail:2.9.8 --config.file=/etc/promtail/promtail-config.yml --check-syntax
```

## Проверка доставки алертов

Для локального smoke-теста достаточно запустить HTTP-приёмник на порту `5001`
(путь `/alerts`), отправить тестовый алерт в Alertmanager и убедиться, что
webhook получен:

```powershell
Invoke-RestMethod -Method Post -Uri http://127.0.0.1:9093/api/v2/alerts -ContentType application/json -Body '[{"labels":{"alertname":"StudyHubSmokeAlert","severity":"warning","service":"smoke"}}]'
```

После проверки тестовый приёмник можно остановить; постоянный получатель задаётся
через `ALERT_WEBHOOK_URL` в `.env`.
