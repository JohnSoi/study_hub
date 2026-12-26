"""
Метрики Prometheus StudyHub с низкой кардинальностью меток.
"""

from prometheus_client import CONTENT_TYPE_LATEST, CollectorRegistry, Counter, Gauge, Histogram, generate_latest

_metrics_registry: CollectorRegistry = CollectorRegistry(auto_describe=False)

_http_requests_total: Counter = Counter(
    "studyhub_http_requests_total",
    "Количество HTTP-запросов.",
    ("method", "route", "status"),
    registry=_metrics_registry,
)
_http_request_duration_seconds: Histogram = Histogram(
    "studyhub_http_request_duration_seconds",
    "Длительность HTTP-запросов в секундах.",
    ("method", "route"),
    registry=_metrics_registry,
)
_lessons_rescheduled_total: Counter = Counter(
    "studyhub_lessons_rescheduled_total",
    "Количество переносов занятий.",
    ("initiated_by_role",),
    registry=_metrics_registry,
)
_makeups_total: Counter = Counter(
    "studyhub_makeups_total",
    "Количество событий отработок.",
    ("result",),
    registry=_metrics_registry,
)
_payments_total: Counter = Counter(
    "studyhub_payments_total",
    "Количество записанных платежей.",
    ("method",),
    registry=_metrics_registry,
)
_notifications_total: Counter = Counter(
    "studyhub_notifications_total",
    "Количество результатов доставки уведомлений.",
    ("channel", "result"),
    registry=_metrics_registry,
)
_outbox_lag_seconds: Gauge = Gauge(
    "studyhub_outbox_lag_seconds",
    "Задержка обработки старейшего доступного события outbox в секундах.",
    registry=_metrics_registry,
)
_rate_limit_exceeded_total: Counter = Counter(
    "studyhub_rate_limit_exceeded_total",
    "Количество отказов rate limiting (`429`).",
    ("scope",),
    registry=_metrics_registry,
)
_cache_requests_total: Counter = Counter(
    "studyhub_cache_requests_total",
    "Количество обращений к кэшу.",
    ("cache", "result"),
    registry=_metrics_registry,
)
_mcp_tool_calls_total: Counter = Counter(
    "studyhub_mcp_tool_calls_total",
    "Количество вызовов MCP-инструментов.",
    ("tool", "status"),
    registry=_metrics_registry,
)
_background_errors_total: Counter = Counter(
    "studyhub_background_errors_total",
    "Количество ошибок фоновых задач.",
    ("task",),
    registry=_metrics_registry,
)
_meeting_link_missing_total: Counter = Counter(
    "studyhub_meeting_link_missing_total",
    "Количество занятий без опубликованной онлайн-ссылки к дедлайну.",
    registry=_metrics_registry,
)


def observe_http_request(
    method: str,
    route: str,
    status_code: int,
    duration_seconds: float,
) -> None:
    """
    Учитывает HTTP-запрос в счётчике и гистограмме длительности.

    Args:
        method: HTTP-метод запроса.
        route: Шаблон маршрута (например, `/api/v1/courses/{course_id}`)
            или `unmatched`, но не сырой путь с идентификаторами.
        status_code: Итоговый HTTP-статус ответа.
        duration_seconds: Длительность обработки запроса в секундах.

    Notes:
        Статус и метод нормализуются к верхнему регистру/строке, чтобы
        метки оставались низкой кардинальности.

    Examples:
        >>> observe_http_request("get", "/health", 200, 0.012)
    """

    normalized_method: str = method.upper() or "UNKNOWN"
    status_label: str = str(status_code)
    _http_requests_total.labels(method=normalized_method, route=route, status=status_label).inc()
    _http_request_duration_seconds.labels(method=normalized_method, route=route).observe(max(0.0, duration_seconds))


def record_lesson_rescheduled(initiated_by_role: str) -> None:
    """
    Увеличивает счётчик переносов занятий по роли инициатора.

    Args:
        initiated_by_role: Роль пользователя, выполнившего перенос.

    Notes:
        Роль берётся из `LessonReschedule.initiated_by_role`.

    Examples:
        >>> record_lesson_rescheduled("academic_head")
    """

    _lessons_rescheduled_total.labels(initiated_by_role=initiated_by_role).inc()


def record_makeup_result(result: str) -> None:
    """
    Увеличивает счётчик событий отработок по результату.

    Args:
        result: Результат (`booked`, `attended`, `missed` или `cancelled`).

    Notes:
        Значение соответствует статусам `MakeupStatus`.

    Examples:
        >>> record_makeup_result("booked")
    """

    _makeups_total.labels(result=result).inc()


def record_payment(method: str) -> None:
    """
    Увеличивает счётчик записанных платежей по способу оплаты.

    Args:
        method: Способ оплаты из `PaymentMethod`.

    Notes:
        Учитываются и платежи, и оформленные возвраты.

    Examples:
        >>> record_payment("card_terminal")
    """

    _payments_total.labels(method=method).inc()


def record_notification_delivery(channel: str, result: str) -> None:
    """
    Учитывает результат доставки уведомления по каналу.

    Args:
        channel: Канал доставки (`push`, `email`, `telegram`).
        result: Результат (`sent`, `failed`, `skipped`, `disabled`).

    Notes:
        Тексты уведомлений, адреса и идентификаторы получателей в метки
        не попадают.

    Examples:
        >>> record_notification_delivery("email", "sent")
    """

    _notifications_total.labels(channel=channel, result=result).inc()


def set_outbox_lag_seconds(lag_seconds: float) -> None:
    """
    Устанавливает текущую задержку обработки outbox в секундах.

    Args:
        lag_seconds: Возраст старейшего доступного события outbox; отрицательные
            значения приводятся к нулю.

    Notes:
        Значение обновляет воркер уведомлений при каждом проходе; при пустой
        очереди устанавливается `0`.

    Examples:
        >>> set_outbox_lag_seconds(0.0)
    """

    _outbox_lag_seconds.set(max(0.0, lag_seconds))


def record_rate_limit_exceeded(scope: str) -> None:
    """
    Увеличивает счётчик отказов rate limiting по сценарию.

    Args:
        scope: Значение `RateLimitScope` (например, `auth`).

    Notes:
        Инкрементируется в `enforce_rate_limit` при отказе с `429`.

    Examples:
        >>> record_rate_limit_exceeded("auth")
    """

    _rate_limit_exceeded_total.labels(scope=scope).inc()


def record_cache_request(cache: str, result: str) -> None:
    """
    Учитывает обращение к кэшу по имени и результату.

    Args:
        cache: Имя кэша (например, `catalog`).
        result: Результат (`hit` или `miss`).

    Notes:
        Кэш публичного каталога учитывает попадания и промахи в `get_public_cache_value`.

    Examples:
        >>> record_cache_request("catalog", "hit")
    """

    _cache_requests_total.labels(cache=cache, result=result).inc()


def record_mcp_tool_call(tool: str, status: str) -> None:
    """
    Увеличивает счётчик вызовов MCP-инструментов.

    Args:
        tool: Имя инструмента MCP.
        status: Статус вызова (`ok` или `error`).

    Notes:
        Метрика зарезервирована для будущего MCP-сервера; инструменты
        и их названия относятся к низкой кардинальности.

    Examples:
        >>> record_mcp_tool_call("list_courses", "ok")
    """

    _mcp_tool_calls_total.labels(tool=tool, status=status).inc()


def record_background_error(task: str) -> None:
    """
    Увеличивает счётчик ошибок фоновых задач по имени задачи.

    Args:
        task: Стабильное имя фоновой задачи (например, `notification_worker`).

    Notes:
        Имя задачи фиксировано и не содержит идентификаторов или ПД.

    Examples:
        >>> record_background_error("notification_worker")
    """

    _background_errors_total.labels(task=task).inc()


def record_meeting_link_missing(count: int = 1) -> None:
    """
    Увеличивает счётчик занятий без онлайн-ссылки к дедлайну.

    Args:
        count: Количество созданных событий `lesson.meeting_link_missing`
            за проход воркера (неотрицательное число).

    Notes:
        Используется в алерте «отсутствие онлайн-ссылки за
        `meeting_link_lead_minutes`»; отрицательные значения игнорируются.

    Examples:
        >>> record_meeting_link_missing(1)
    """

    if count > 0:
        _meeting_link_missing_total.inc(count)


def render_metrics() -> tuple[bytes, str]:
    """
    Сериализует метрики реестра StudyHub в формате Prometheus.

    Returns:
        tuple[bytes, str]: Текстовый payload метрик и значение заголовка
        `Content-Type`.

    Notes:
        Используется внутренним эндпоинтом `GET /metrics`, который закрыт
        от внешнего доступа через Nginx.

    Examples:
        >>> payload, content_type = render_metrics()
        >>> content_type.startswith("text/plain")
        True
    """

    return generate_latest(_metrics_registry), CONTENT_TYPE_LATEST


__all__ = [
    "observe_http_request",
    "record_background_error",
    "record_cache_request",
    "record_lesson_rescheduled",
    "record_makeup_result",
    "record_mcp_tool_call",
    "record_meeting_link_missing",
    "record_notification_delivery",
    "record_payment",
    "record_rate_limit_exceeded",
    "render_metrics",
    "set_outbox_lag_seconds",
]
