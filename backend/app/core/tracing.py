"""
Опциональная интеграция OpenTelemetry: трейсы FastAPI, SQLAlchemy, Redis и HTTPX в Tempo.
"""

from typing import Any

from fastapi import FastAPI

from .config import settings

_tracer_provider: Any = None


def setup_tracing(application: FastAPI) -> None:
    """
    Включает OpenTelemetry-инструментирование, если `OTEL_ENABLED=true`.

    Args:
        application: Экземпляр FastAPI для инструментирования HTTP-запросов.

    Notes:
        При `OTEL_ENABLED=false` интеграция полностью отключена: пакеты
        OpenTelemetry не импортируются, экспортер и спаны не создаются.
        При включении настраиваются `FastAPI`, `SQLAlchemy` (sync_engine),
        `Redis` и `HTTPX` с OTLP/HTTP-экспортом на `OTEL_EXPORTER_OTLP_ENDPOINT`.
        Повторный вызов не создаёт второй провайдер.

    Examples:
        >>> setup_tracing(application)
    """

    global _tracer_provider

    if not settings.otel_enabled or _tracer_provider is not None:
        return

    from opentelemetry import trace
    from opentelemetry.exporter.otlp.proto.http.trace_exporter import OTLPSpanExporter
    from opentelemetry.instrumentation.fastapi import FastAPIInstrumentor
    from opentelemetry.instrumentation.httpx import HTTPXClientInstrumentor
    from opentelemetry.instrumentation.redis import RedisInstrumentor
    from opentelemetry.instrumentation.sqlalchemy import SQLAlchemyInstrumentor
    from opentelemetry.sdk.resources import Resource
    from opentelemetry.sdk.trace import TracerProvider
    from opentelemetry.sdk.trace.export import BatchSpanProcessor
    from opentelemetry.sdk.trace.sampling import TraceIdRatioBased

    from .database import engine

    provider: TracerProvider = TracerProvider(
        resource=Resource.create({"service.name": settings.otel_service_name}),
        sampler=TraceIdRatioBased(max(0.0, min(1.0, settings.otel_traces_sample_ratio))),
    )
    provider.add_span_processor(BatchSpanProcessor(OTLPSpanExporter(endpoint=settings.otel_exporter_otlp_endpoint)))
    trace.set_tracer_provider(provider)
    FastAPIInstrumentor.instrument_app(
        application,
        tracer_provider=provider,
        excluded_urls="/metrics",
    )
    SQLAlchemyInstrumentor().instrument(engine=engine.sync_engine, tracer_provider=provider)
    RedisInstrumentor().instrument(tracer_provider=provider)
    HTTPXClientInstrumentor().instrument(tracer_provider=provider)
    _tracer_provider = provider


def shutdown_tracing() -> None:
    """
    Принудительно отправляет накопленные спаны и останавливает провайдер трейсинга.

    Notes:
        Вызывается в lifespan при остановке приложения; при выключенной
        интеграции ничего не делает.

    Examples:
        >>> shutdown_tracing()
    """

    global _tracer_provider

    if _tracer_provider is None:
        return

    provider: Any = _tracer_provider
    _tracer_provider = None
    provider.shutdown()


def is_tracing_enabled() -> bool:
    """
    Возвращает признак инициализированного OpenTelemetry-провайдера.

    Returns:
        bool: `True`, если трейсинг включён и провайдер создан.

    Examples:
        >>> enabled = is_tracing_enabled()
    """

    return _tracer_provider is not None


__all__ = ["is_tracing_enabled", "setup_tracing", "shutdown_tracing"]
