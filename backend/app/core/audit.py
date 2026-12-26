"""
Безопасный аудит-лог StudyHub (`studyhub.audit`) с очисткой секретов и ПД.
"""

import logging
from typing import Any
from uuid import UUID

from .consts import AUDIT_LOGGER_NAME
from .logging import sanitize_log_value
from .types import AuditActorType, AuditEvent, AuditResult

_audit_logger: logging.Logger = logging.getLogger(AUDIT_LOGGER_NAME)


def log_audit(
    event: str | AuditEvent,
    *,
    actor_type: AuditActorType = AuditActorType.USER,
    actor_id: UUID | str | None = None,
    branch_id: UUID | str | None = None,
    entity_type: str | None = None,
    entity_id: UUID | str | None = None,
    result: AuditResult = AuditResult.SUCCESS,
    details: dict[str, Any] | None = None,
) -> None:
    """
    Записывает структурированное событие аудита в логгер `studyhub.audit`.

    Args:
        event: Имя события аудита из `AuditEvent` или строка.
        actor_type: Тип субъекта действия (`user`, `system`, ...).
        actor_id: UUID или строковый идентификатор субъекта.
        branch_id: UUID филиала, в котором выполнено действие.
        entity_type: Тип затронутой сущности (`course`, `lesson`, ...).
        entity_id: UUID или строковый идентификатор сущности.
        result: Результат действия (`success` или `failure`).
        details: Безопасные поля без секретов, паролей, email, телефонов,
            текстов отзывов и содержимого работ.

    Notes:
        Все значения `details` дополнительно очищаются `sanitize_log_value`,
        а `request_id`, `trace_id` и `span_id` добавляет `JsonLogFormatter`
        из контекста запроса. Аудит-события не должны бросать исключений
        бизнес-логики.

    Examples:
        >>> log_audit(AuditEvent.COURSE_CREATED, actor_id="user-1", entity_type="course", entity_id="course-1")
    """

    event_name: str = event.value if isinstance(event, AuditEvent) else str(event)
    safe_details: dict[str, Any] = sanitize_log_value(dict(details or {}))
    _audit_logger.info(
        event_name,
        extra={
            "audit": True,
            "event": event_name,
            "actor_type": actor_type.value,
            "actor_id": str(actor_id) if actor_id is not None else None,
            "branch_id": str(branch_id) if branch_id is not None else None,
            "entity_type": entity_type,
            "entity_id": str(entity_id) if entity_id is not None else None,
            "result": result.value,
            "details": safe_details,
        },
    )


__all__ = ["log_audit"]
