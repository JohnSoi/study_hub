"""
Сервисы абонементов, журнала списаний и списаний за посещаемость модуля billing.
"""

from datetime import UTC, datetime
from typing import Any
from uuid import UUID

from sqlalchemy import func, select
from sqlalchemy.ext.asyncio import AsyncSession

from app.core import AuditEvent, ConflictError, UnprocessableError, log_audit
from app.modules.identity import User
from app.modules.notifications import add_outbox_event, has_outbox_event

from .access import ensure_student_finance_access, get_subscription_or_404
from .consts import (
    LEDGER_ADJUSTMENT,
    LEDGER_ATTENDANCE_CHARGE,
    LOW_LESSONS_THRESHOLD,
    SUBSCRIPTION_ACTIVE_STATUS,
    SUBSCRIPTION_EXHAUSTED_EVENT_TYPE,
    SUBSCRIPTION_EXHAUSTED_STATUS,
    SUBSCRIPTION_EXPIRED_STATUS,
    SUBSCRIPTION_LOW_EVENT_TYPE,
)
from .models import Subscription, SubscriptionLedger
from .schemas import LedgerEntryResponse, SubscriptionAdjustRequest, SubscriptionResponse
from .types import SubscriptionStatus
from .utils import build_attendance_reference, calculate_remaining_lessons


def build_subscription_response(subscription: Subscription) -> SubscriptionResponse:
    """
    Собирает DTO абонемента с остатком занятий.

    Args:
        subscription: ORM-модель абонемента.

    Returns:
        SubscriptionResponse: Представление абонемента.

    Notes:
        Остаток считается как `lessons_total - lessons_used` (не меньше нуля).

    Examples:
        >>> response = build_subscription_response(subscription)
    """
    return SubscriptionResponse(
        id=subscription.id,
        student_id=subscription.student_id,
        course_id=subscription.course_id,
        lessons_total=subscription.lessons_total,
        lessons_used=subscription.lessons_used,
        lessons_remaining=calculate_remaining_lessons(subscription.lessons_total, subscription.lessons_used),
        valid_until=subscription.valid_until,
        status=SubscriptionStatus(subscription.status),
        created_at=subscription.created_at,
        updated_at=subscription.updated_at,
    )


async def list_student_subscriptions(
    session: AsyncSession,
    actor: User,
    student_id: UUID,
) -> list[SubscriptionResponse]:
    """
    Возвращает абонементы студента с проверкой доступа.

    Args:
        session: Асинхронная сессия SQLAlchemy.
        actor: Аутентифицированный пользователь.
        student_id: UUID студента.

    Returns:
        list[SubscriptionResponse]: Абонементы студента от новых к старым.

    Raises:
        NotFoundError: Если студент недоступен пользователю.
        UnprocessableError: Если цель не активный студент.

    Notes:
        Доступ имеют админ/директор (видимые филиалы), менеджер (свои лиды),
        сам студент и его подтверждённый родитель.

    Examples:
        >>> subscriptions = await list_student_subscriptions(session, actor, student_id)
    """
    await ensure_student_finance_access(session, actor, student_id)
    statement: Any = (
        select(Subscription).where(Subscription.student_id == student_id).order_by(Subscription.created_at.desc())
    )
    result: Any = await session.execute(statement)
    subscriptions: list[Subscription] = list(result.scalars().all())

    return [build_subscription_response(item) for item in subscriptions]


async def list_student_ledger(
    session: AsyncSession,
    actor: User,
    student_id: UUID,
    subscription_id: UUID | None = None,
) -> list[LedgerEntryResponse]:
    """
    Возвращает append-only журнал списаний по абонементам студента.

    Args:
        session: Асинхронная сессия SQLAlchemy.
        actor: Аутентифицированный пользователь.
        student_id: UUID студента.
        subscription_id: Необязательный фильтр по абонементу.

    Returns:
        list[LedgerEntryResponse]: Записи журнала от новых к старым.

    Raises:
        NotFoundError: Если студент недоступен пользователю.
        UnprocessableError: Если цель не активный студент.

    Notes:
        Доступ проверяется так же, как для списка абонементов.

    Examples:
        >>> entries = await list_student_ledger(session, actor, student_id)
    """
    await ensure_student_finance_access(session, actor, student_id)
    statement: Any = (
        select(SubscriptionLedger)
        .join(Subscription, Subscription.id == SubscriptionLedger.subscription_id)
        .where(Subscription.student_id == student_id)
        .order_by(SubscriptionLedger.created_at.desc())
    )

    if subscription_id is not None:
        statement = statement.where(SubscriptionLedger.subscription_id == subscription_id)

    result: Any = await session.execute(statement)

    return [LedgerEntryResponse.model_validate(item) for item in result.scalars().all()]


async def adjust_subscription(
    session: AsyncSession,
    actor: User,
    subscription_id: UUID,
    payload: SubscriptionAdjustRequest,
) -> SubscriptionResponse:
    """
    Вручную корректирует использованные занятия абонемента.

    Args:
        session: Асинхронная сессия SQLAlchemy.
        actor: Администратор или директор, видящий студента.
        subscription_id: UUID абонемента.
        payload: Изменение использованных занятий и причина.

    Returns:
        SubscriptionResponse: Обновлённый абонемент.

    Raises:
        NotFoundError: Если абонемент или студент недоступны.
        ConflictError: Если абонемент отменён или истёк (`subscription_not_adjustable`).
        UnprocessableError: Если итоговое значение вне `0..lessons_total`.

    Notes:
        Создаёт запись `adjustment` в журнале и обновляет статус
        (`exhausted`/`active`) при достижении границ.

    Examples:
        >>> subscription = await adjust_subscription(session, actor, subscription_id, payload)
    """
    subscription: Subscription = await get_subscription_or_404(session, subscription_id)
    await ensure_student_finance_access(session, actor, subscription.student_id)

    if subscription.status in {SUBSCRIPTION_EXPIRED_STATUS, "cancelled"}:
        raise ConflictError("Абонемент нельзя корректировать.", code="subscription_not_adjustable")

    new_used: int = subscription.lessons_used + payload.lessons_delta

    if new_used < 0 or new_used > subscription.lessons_total:
        raise UnprocessableError(
            "Итоговое число использованных занятий вне допустимого диапазона.",
            code="invalid_lessons_delta",
        )

    reference: str | None = payload.reason.strip() if payload.reason is not None and payload.reason.strip() else None
    entry: SubscriptionLedger = SubscriptionLedger(
        subscription_id=subscription.id,
        type=LEDGER_ADJUSTMENT,
        lessons_delta=payload.lessons_delta,
        reference=reference,
        created_by=actor.id,
    )
    session.add(entry)
    subscription.lessons_used = new_used

    if new_used >= subscription.lessons_total:
        subscription.status = SUBSCRIPTION_EXHAUSTED_STATUS
    elif subscription.status == SUBSCRIPTION_EXHAUSTED_STATUS:
        subscription.status = SUBSCRIPTION_ACTIVE_STATUS

    await session.commit()
    await session.refresh(subscription)
    log_audit(
        AuditEvent.SUBSCRIPTION_ADJUSTED,
        actor_id=actor.id,
        entity_type="subscription",
        entity_id=subscription.id,
        details={
            "student_id": str(subscription.student_id),
            "lessons_delta": payload.lessons_delta,
            "lessons_used": subscription.lessons_used,
            "status": subscription.status,
        },
    )

    return build_subscription_response(subscription)


async def get_attendance_ledger_net(session: AsyncSession, reference: str) -> int:
    """
    Считает текущее чистое списание по ссылке на отметку посещаемости.

    Args:
        session: Асинхронная сессия SQLAlchemy.
        reference: Ссылка журнала вида `attendance:{uuid}`.

    Returns:
        int: Сумма `lessons_delta` записей с этой ссылкой (0 — не списано).

    Notes:
        Положительное значение означает активное списание, ноль — отсутствие
        списания или компенсированное списание.

    Examples:
        >>> net = await get_attendance_ledger_net(session, reference)
    """
    statement: Any = select(func.coalesce(func.sum(SubscriptionLedger.lessons_delta), 0)).where(
        SubscriptionLedger.reference == reference
    )
    result: Any = await session.execute(statement)

    return int(result.scalar_one())


async def find_active_subscription(session: AsyncSession, student_id: UUID, course_id: UUID) -> Subscription | None:
    """
    Находит действующий абонемент студента на курс.

    Args:
        session: Асинхронная сессия SQLAlchemy.
        student_id: UUID студента.
        course_id: UUID курса.

    Returns:
        Subscription | None: Активный неистёкший абонемент (самый ранний) или `None`.

    Notes:
        Абонемент привязан к студенту и курсу, поэтому переживает перевод.

    Examples:
        >>> subscription = await find_active_subscription(session, student_id, course_id)
    """
    now: datetime = datetime.now(UTC)
    statement: Any = (
        select(Subscription)
        .where(
            Subscription.student_id == student_id,
            Subscription.course_id == course_id,
            Subscription.status == SUBSCRIPTION_ACTIVE_STATUS,
            (Subscription.valid_until.is_(None)) | (Subscription.valid_until > now),
            Subscription.lessons_used < Subscription.lessons_total,
        )
        .order_by(Subscription.created_at)
        .limit(1)
    )
    result: Any = await session.execute(statement)
    subscription: Subscription | None = result.scalar_one_or_none()

    return subscription


async def emit_subscription_low_event(
    session: AsyncSession,
    subscription: Subscription,
    *,
    group_id: UUID,
    remaining: int,
) -> None:
    """
    Пишет событие `subscription.low` при достижении порога остатка.

    Args:
        session: Асинхронная сессия SQLAlchemy.
        subscription: Абонемент.
        group_id: UUID группы занятия для контекста уведомления.
        remaining: Остаток занятий после списания.

    Notes:
        Событие пишется в той же транзакции, что и списание.

    Examples:
        >>> await emit_subscription_low_event(session, subscription, group_id=group_id, remaining=2)
    """
    await add_outbox_event(
        session,
        event_type=SUBSCRIPTION_LOW_EVENT_TYPE,
        payload={
            "subscription_id": str(subscription.id),
            "student_id": str(subscription.student_id),
            "course_id": str(subscription.course_id),
            "group_id": str(group_id),
            "lessons_remaining": remaining,
        },
    )


async def emit_subscription_exhausted_event(
    session: AsyncSession,
    *,
    subscription: Subscription | None,
    student_id: UUID,
    course_id: UUID,
    group_id: UUID,
    lesson_id: UUID,
    attendance_id: UUID,
) -> None:
    """
    Пишет событие `subscription.exhausted` без дублей по одной отметке.

    Args:
        session: Асинхронная сессия SQLAlchemy.
        subscription: Исчерпанный абонемент или `None`, если абонемента не было.
        student_id: UUID студента.
        course_id: UUID курса.
        group_id: UUID группы занятия.
        lesson_id: UUID занятия.
        attendance_id: UUID отметки посещаемости.

    Notes:
        Проверяет наличие события с тем же `attendance_id` в payload, чтобы
        повторные исправления не порождали дубли.

    Examples:
        >>> await emit_subscription_exhausted_event(session, subscription=None, ...)
    """
    exists: bool = await has_outbox_event(
        session,
        event_type=SUBSCRIPTION_EXHAUSTED_EVENT_TYPE,
        payload_key="attendance_id",
        payload_value=str(attendance_id),
    )

    if exists:
        return

    await add_outbox_event(
        session,
        event_type=SUBSCRIPTION_EXHAUSTED_EVENT_TYPE,
        payload={
            "subscription_id": str(subscription.id) if subscription is not None else None,
            "student_id": str(student_id),
            "course_id": str(course_id),
            "group_id": str(group_id),
            "lesson_id": str(lesson_id),
            "attendance_id": str(attendance_id),
        },
    )


async def charge_attendance_if_possible(
    session: AsyncSession,
    *,
    actor_id: UUID | None,
    student_id: UUID,
    course_id: UUID,
    group_id: UUID,
    lesson_id: UUID,
    attendance_id: UUID,
) -> bool:
    """
    Списывает одно занятие с активного абонемента за отметку посещаемости.

    Args:
        session: Асинхронная сессия SQLAlchemy.
        actor_id: UUID сотрудника, выставившего отметку.
        student_id: UUID студента.
        course_id: UUID курса группы.
        group_id: UUID группы занятия.
        lesson_id: UUID занятия.
        attendance_id: UUID отметки посещаемости.

    Returns:
        bool: `True`, если занятие списано; `False`, если абонемента нет
        или он исчерпан.

    Notes:
        Защищено от двойного списания: чистое списание по ссылке
        `attendance:{id}` больше нуля означает, что списание уже активно.
        Если активного абонемента нет или он исчерпан, пишет
        `subscription.exhausted`. При остатке ≤ 2 пишет `subscription.low`.
        Выполняет `flush`, но не `commit`.

    Examples:
        >>> charged = await charge_attendance_if_possible(session, actor_id=actor.id, ...)
    """
    reference: str = build_attendance_reference(attendance_id)
    net: int = await get_attendance_ledger_net(session, reference)

    if net > 0:
        return True

    subscription: Subscription | None = await find_active_subscription(session, student_id, course_id)

    if subscription is None or subscription.lessons_used >= subscription.lessons_total:
        await emit_subscription_exhausted_event(
            session,
            subscription=subscription,
            student_id=student_id,
            course_id=course_id,
            group_id=group_id,
            lesson_id=lesson_id,
            attendance_id=attendance_id,
        )
        return False

    existing_charge_stmt: Any = (
        select(SubscriptionLedger.id)
        .where(
            SubscriptionLedger.subscription_id == subscription.id,
            SubscriptionLedger.type == LEDGER_ATTENDANCE_CHARGE,
            SubscriptionLedger.reference == reference,
        )
        .limit(1)
    )
    existing_result: Any = await session.execute(existing_charge_stmt)
    entry_type: str = LEDGER_ATTENDANCE_CHARGE if existing_result.scalar_one_or_none() is None else LEDGER_ADJUSTMENT
    old_used: int = subscription.lessons_used
    old_remaining: int = subscription.lessons_total - old_used
    new_used: int = old_used + 1
    session.add(
        SubscriptionLedger(
            subscription_id=subscription.id,
            type=entry_type,
            lessons_delta=1,
            reference=reference,
            created_by=actor_id,
        )
    )
    subscription.lessons_used = new_used
    new_remaining: int = subscription.lessons_total - new_used

    if new_remaining <= 0:
        subscription.status = SUBSCRIPTION_EXHAUSTED_STATUS
        await emit_subscription_exhausted_event(
            session,
            subscription=subscription,
            student_id=student_id,
            course_id=course_id,
            group_id=group_id,
            lesson_id=lesson_id,
            attendance_id=attendance_id,
        )
    elif new_remaining <= LOW_LESSONS_THRESHOLD and old_remaining > LOW_LESSONS_THRESHOLD:
        await emit_subscription_low_event(
            session,
            subscription,
            group_id=group_id,
            remaining=new_remaining,
        )

    await session.flush()

    return True


async def compensate_attendance_charge(
    session: AsyncSession,
    *,
    actor_id: UUID | None,
    attendance_id: UUID,
) -> bool:
    """
    Компенсирует активное списание занятия при исправлении отметки.

    Args:
        session: Асинхронная сессия SQLAlchemy.
        actor_id: UUID сотрудника, исправившего отметку.
        attendance_id: UUID отметки посещаемости.

    Returns:
        bool: `True`, если компенсирующая запись создана; `False`, если
        активного списания нет.

    Notes:
        Создаёт запись `adjustment` с `lessons_delta = -1` по той же ссылке
        `attendance:{id}`, уменьшает `lessons_used` и возвращает абонемент
        из `exhausted` в `active`. Выполняет `flush`, но не `commit`.

    Examples:
        >>> compensated = await compensate_attendance_charge(session, actor_id=actor.id, attendance_id=attendance.id)
    """
    reference: str = build_attendance_reference(attendance_id)
    net: int = await get_attendance_ledger_net(session, reference)

    if net <= 0:
        return False

    latest_stmt: Any = (
        select(SubscriptionLedger)
        .where(SubscriptionLedger.reference == reference)
        .order_by(SubscriptionLedger.created_at.desc())
        .limit(1)
    )
    latest_result: Any = await session.execute(latest_stmt)
    latest: SubscriptionLedger | None = latest_result.scalar_one_or_none()

    if latest is None:
        return False

    subscription_stmt: Any = select(Subscription).where(Subscription.id == latest.subscription_id)
    subscription_result: Any = await session.execute(subscription_stmt)
    subscription: Subscription | None = subscription_result.scalar_one_or_none()

    if subscription is None or subscription.lessons_used <= 0:
        return False

    session.add(
        SubscriptionLedger(
            subscription_id=subscription.id,
            type=LEDGER_ADJUSTMENT,
            lessons_delta=-1,
            reference=reference,
            created_by=actor_id,
        )
    )
    subscription.lessons_used = subscription.lessons_used - 1

    if subscription.status == SUBSCRIPTION_EXHAUSTED_STATUS and subscription.lessons_used < subscription.lessons_total:
        subscription.status = SUBSCRIPTION_ACTIVE_STATUS

    await session.flush()

    return True


__all__ = [
    "adjust_subscription",
    "build_subscription_response",
    "charge_attendance_if_possible",
    "compensate_attendance_charge",
    "emit_subscription_exhausted_event",
    "emit_subscription_low_event",
    "find_active_subscription",
    "get_attendance_ledger_net",
    "list_student_ledger",
    "list_student_subscriptions",
]
