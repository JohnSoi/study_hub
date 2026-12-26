"""
Сервисы ставок преподавателей модуля compensation.
"""

from datetime import UTC, datetime
from typing import Any
from uuid import UUID

from sqlalchemy import select
from sqlalchemy.ext.asyncio import AsyncSession

from app.core import AuditEvent, UnprocessableError, log_audit
from app.modules.catalog import get_course_or_404
from app.modules.identity import User

from .access import ensure_teacher_rates_access, get_teacher_or_404, list_teacher_rates_raw
from .models import TeacherRate
from .schemas import TeacherRateCreateRequest, TeacherRateResponse
from .utils import normalize_compensation_utc


def normalize_currency_code(value: str) -> str:
    """
    Проверяет и приводит код валюты ISO 4217 к верхнему регистру.

    Args:
        value: Код валюты из трёх латинских букв.

    Returns:
        str: Код валюты в верхнем регистре.

    Raises:
        UnprocessableError: Если код не состоит из трёх латинских букв
            (`invalid_currency`).

    Notes:
        Список валют ISO 4217 не сверяется; проверяется только формат.

    Examples:
        >>> normalize_currency_code("rub")
        'RUB'
    """
    cleaned: str = value.strip().upper()

    if len(cleaned) != 3 or not cleaned.isalpha() or not cleaned.isascii():
        raise UnprocessableError("Некорректный код валюты.", code="invalid_currency")

    return cleaned


def validate_rate_window(
    valid_from: datetime | None,
    valid_to: datetime | None,
) -> tuple[datetime, datetime | None]:
    """
    Проверяет и нормализует срок действия ставки.

    Args:
        valid_from: Необязательное начало действия.
        valid_to: Необязательное окончание действия.

    Returns:
        tuple[datetime, datetime | None]: Начало (UTC) и окончание (UTC) или `None`.

    Raises:
        UnprocessableError: Если окончание не позже начала (`invalid_valid_window`).

    Notes:
        При отсутствии начала ставка действует с текущего момента.

    Examples:
        >>> start, end = validate_rate_window(None, None)
    """
    start: datetime = normalize_compensation_utc(valid_from) if valid_from is not None else datetime.now(UTC)
    end: datetime | None = normalize_compensation_utc(valid_to) if valid_to is not None else None

    if end is not None and end <= start:
        raise UnprocessableError("Окончание действия ставки должно быть позже начала.", code="invalid_valid_window")

    return start, end


async def list_teacher_rates(
    session: AsyncSession,
    actor: User,
    teacher_id: UUID,
) -> list[TeacherRateResponse]:
    """
    Возвращает ставки преподавателя с проверкой доступа.

    Args:
        session: Асинхронная сессия SQLAlchemy.
        actor: Аутентифицированный пользователь.
        teacher_id: UUID преподавателя.

    Returns:
        list[TeacherRateResponse]: Ставки преподавателя от новых к старым.

    Raises:
        NotFoundError: Если преподаватель не найден или недоступен пользователю.

    Notes:
        Преподаватель видит только свои ставки, директор — преподавателей
        видимых филиалов, администратор — всех.

    Examples:
        >>> rates = await list_teacher_rates(session, actor, teacher_id)
    """
    await ensure_teacher_rates_access(session, actor, teacher_id)
    rates: list[TeacherRate] = await list_teacher_rates_raw(session, teacher_id)

    return [TeacherRateResponse.model_validate(item) for item in rates]


async def create_teacher_rate(
    session: AsyncSession,
    actor: User,
    teacher_id: UUID,
    payload: TeacherRateCreateRequest,
) -> TeacherRateResponse:
    """
    Создаёт ставку преподавателя для курса или базовую.

    Args:
        session: Асинхронная сессия SQLAlchemy.
        actor: Администратор.
        teacher_id: UUID преподавателя.
        payload: Сумма, валюта, курс и срок действия ставки.

    Returns:
        TeacherRateResponse: Созданная ставка.

    Raises:
        NotFoundError: Если преподаватель или курс не найдены.
        UnprocessableError: Если валюта или срок действия некорректны.

    Notes:
        Доступно только администратору; проверка роли выполняется в API.

    Examples:
        >>> rate = await create_teacher_rate(session, actor, teacher_id, payload)
    """
    _actor: User = actor
    teacher: User = await get_teacher_or_404(session, teacher_id)

    if not teacher.is_active:
        raise UnprocessableError("Преподаватель неактивен.", code="user_inactive")

    if payload.course_id is not None:
        await get_course_or_404(session, payload.course_id)

    currency: str = normalize_currency_code(payload.currency)
    start, end = validate_rate_window(payload.valid_from, payload.valid_to)
    rate: TeacherRate = TeacherRate(
        teacher_id=teacher.id,
        course_id=payload.course_id,
        amount_minor=payload.amount_minor,
        currency=currency,
        valid_from=start,
        valid_to=end,
    )
    session.add(rate)
    await session.commit()
    await session.refresh(rate)
    log_audit(
        AuditEvent.TEACHER_RATE_CHANGED,
        actor_id=actor.id,
        entity_type="teacher_rate",
        entity_id=rate.id,
        details={
            "teacher_id": str(rate.teacher_id),
            "course_id": str(rate.course_id) if rate.course_id is not None else None,
            "amount_minor": rate.amount_minor,
            "currency": rate.currency,
        },
    )

    return TeacherRateResponse.model_validate(rate)


async def resolve_teacher_rate(
    session: AsyncSession,
    teacher_id: UUID,
    course_id: UUID,
    at_time: datetime,
) -> TeacherRate | None:
    """
    Выбирает действующую ставку преподавателя по приоритету курс → базовая.

    Args:
        session: Асинхронная сессия SQLAlchemy.
        teacher_id: UUID преподавателя.
        course_id: UUID курса.
        at_time: Момент действия ставки (UTC).

    Returns:
        TeacherRate | None: Подходящая ставка или `None`.

    Notes:
        Учитываются только ставки, действующие на `at_time`; при наличии
        выбирается курсовая ставка, иначе базовая.

    Examples:
        >>> rate = await resolve_teacher_rate(session, teacher_id, course_id, now)
    """
    statement: Any = (
        select(TeacherRate)
        .where(
            TeacherRate.teacher_id == teacher_id,
            (TeacherRate.course_id == course_id) | (TeacherRate.course_id.is_(None)),
            TeacherRate.valid_from <= at_time,
            (TeacherRate.valid_to.is_(None)) | (TeacherRate.valid_to > at_time),
        )
        .order_by(TeacherRate.course_id.is_(None), TeacherRate.valid_from.desc())
        .limit(1)
    )
    result: Any = await session.execute(statement)
    rate: TeacherRate | None = result.scalar_one_or_none()

    return rate


__all__ = [
    "create_teacher_rate",
    "list_teacher_rates",
    "normalize_currency_code",
    "resolve_teacher_rate",
    "validate_rate_window",
]
