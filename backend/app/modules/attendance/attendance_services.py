"""
Сервисы отметок посещаемости занятий.
"""

import json
from collections.abc import Awaitable
from datetime import UTC, datetime
from typing import Any, cast
from uuid import UUID

from sqlalchemy import select
from sqlalchemy.ext.asyncio import AsyncSession

from app.core import (
    AuditEvent,
    ForbiddenError,
    NotFoundError,
    UnprocessableError,
    UserRole,
    hash_token,
    log_audit,
    record_makeup_result,
    redis_client,
    settings,
)
from app.modules.billing import charge_attendance_if_possible, compensate_attendance_charge
from app.modules.groups import (
    Group,
    GroupStudent,
    GroupStudentStatus,
    GuardianLink,
    GuardianLinkStatus,
    get_group_or_404,
)
from app.modules.identity import User
from app.modules.notifications import add_outbox_event
from app.modules.schedule import (
    Lesson,
    ensure_group_teaching_access,
    get_lesson_or_404,
    get_visible_lesson,
)

from .consts import (
    ATTENDANCE_CORRECTED_EVENT_TYPE,
    ATTENDANCE_CORRECTION_ROLES,
    ATTENDANCE_MARKED_EVENT_TYPE,
    CHARGED_ATTENDANCE_STATUSES,
    MAKEUP_ATTENDED_STATUS,
    MAKEUP_BOOKED_STATUS,
    MAKEUP_MISSED_STATUS,
)
from .models import Attendance, MakeupBooking
from .schemas import (
    AttendanceBulkUpsertRequest,
    AttendanceCorrectRequest,
    AttendanceMarkInput,
    AttendanceResponse,
)
from .types import AttendanceStatus
from .utils import (
    build_attendance_idempotency_key,
    ensure_lesson_attendance_allowed,
    ensure_unique_attendance_items,
    is_attendance_edit_window_expired,
    normalize_idempotency_key,
)


async def get_attendance_or_404(session: AsyncSession, attendance_id: UUID) -> Attendance:
    """
    Возвращает отметку посещаемости по UUID или выбрасывает `404`.

    Args:
        session: Асинхронная сессия SQLAlchemy.
        attendance_id: UUID отметки.

    Returns:
        Attendance: Найденная отметка.

    Raises:
        NotFoundError: Если отметка не существует.

    Notes:
        Используется исправлением отметки и проверкой пропуска для отработки.

    Examples:
        >>> attendance = await get_attendance_or_404(session, attendance_id)
    """
    statement: Any = select(Attendance).where(Attendance.id == attendance_id)
    result: Any = await session.execute(statement)
    record: Attendance | None = result.scalar_one_or_none()

    if record is None:
        raise NotFoundError()

    return record


async def list_lesson_attendance_records(session: AsyncSession, lesson_id: UUID) -> list[Attendance]:
    """
    Возвращает все отметки посещаемости занятия.

    Args:
        session: Асинхронная сессия SQLAlchemy.
        lesson_id: UUID занятия.

    Returns:
        list[Attendance]: Отметки, упорядоченные по UUID студента.

    Notes:
        Учитываются только существующие записи; отсутствующие студенты
        считаются неотмеченными.

    Examples:
        >>> records = await list_lesson_attendance_records(session, lesson_id)
    """
    statement: Any = select(Attendance).where(Attendance.lesson_id == lesson_id).order_by(Attendance.student_id)
    result: Any = await session.execute(statement)

    return list(result.scalars().all())


async def is_active_guardian(session: AsyncSession, guardian_id: UUID, student_id: UUID) -> bool:
    """
    Проверяет активную подтверждённую связь родителя со студентом.

    Args:
        session: Асинхронная сессия SQLAlchemy.
        guardian_id: UUID родителя или куратора.
        student_id: UUID студента.

    Returns:
        bool: `True`, если связь существует в статусе `active`.

    Notes:
        Используется для доступа родителя к посещаемости и отработкам.

    Examples:
        >>> allowed = await is_active_guardian(session, guardian_id, student_id)
    """
    statement: Any = (
        select(GuardianLink.id)
        .where(
            GuardianLink.guardian_id == guardian_id,
            GuardianLink.student_id == student_id,
            GuardianLink.status == GuardianLinkStatus.ACTIVE.value,
        )
        .limit(1)
    )
    result: Any = await session.execute(statement)

    return result.scalar_one_or_none() is not None


async def get_active_ward_ids(session: AsyncSession, guardian_id: UUID) -> set[UUID]:
    """
    Возвращает UUID подопечных с активной связью родителя.

    Args:
        session: Асинхронная сессия SQLAlchemy.
        guardian_id: UUID родителя или куратора.

    Returns:
        set[UUID]: UUID студентов с активной связью.

    Notes:
        Используется фильтрацией посещаемости и отработок родителя.

    Examples:
        >>> ward_ids = await get_active_ward_ids(session, guardian_id)
    """
    statement: Any = select(GuardianLink.student_id).where(
        GuardianLink.guardian_id == guardian_id,
        GuardianLink.status == GuardianLinkStatus.ACTIVE.value,
    )
    result: Any = await session.execute(statement)

    return set(result.scalars().all())


async def get_visible_attendance_records(
    session: AsyncSession,
    actor: User,
    lesson: Lesson,
) -> list[Attendance]:
    """
    Возвращает отметки занятия согласно роли пользователя.

    Args:
        session: Асинхронная сессия SQLAlchemy.
        actor: Аутентифицированный пользователь.
        lesson: Занятие.

    Returns:
        list[Attendance]: Доступные пользователю отметки.

    Raises:
        ForbiddenError: Если роль не имеет права читать посещаемость.

    Notes:
        Сотрудники видят все отметки группы; студент — только свою;
        родитель — только отметки подопечных.

    Examples:
        >>> records = await get_visible_attendance_records(session, actor, lesson)
    """
    records: list[Attendance] = await list_lesson_attendance_records(session, lesson.id)

    if actor.role in {
        UserRole.ADMIN.value,
        UserRole.DIRECTOR.value,
        UserRole.ACADEMIC_HEAD.value,
        UserRole.TEACHER.value,
    }:
        return records

    if actor.role == UserRole.STUDENT.value:
        return [record for record in records if record.student_id == actor.id]

    if actor.role == UserRole.PARENT.value:
        ward_ids: set[UUID] = await get_active_ward_ids(session, actor.id)
        return [record for record in records if record.student_id in ward_ids]

    raise ForbiddenError()


async def list_lesson_attendance(
    session: AsyncSession,
    actor: User,
    lesson_id: UUID,
) -> list[AttendanceResponse]:
    """
    Возвращает посещаемость занятия с проверкой видимости.

    Args:
        session: Асинхронная сессия SQLAlchemy.
        actor: Аутентифицированный пользователь.
        lesson_id: UUID занятия.

    Returns:
        list[AttendanceResponse]: Доступные отметки посещаемости.

    Raises:
        NotFoundError: Если занятие или группа не видимы пользователю.
        ForbiddenError: Если роль не может читать посещаемость.

    Notes:
        Чтение доступно преподавателям и завучам своих групп, студенту по себе
        и родителю по подопечным.

    Examples:
        >>> records = await list_lesson_attendance(session, actor, lesson_id)
    """
    lesson, _group = await get_visible_lesson(session, actor, lesson_id)
    records: list[Attendance] = await get_visible_attendance_records(session, actor, lesson)

    return [AttendanceResponse.model_validate(record) for record in records]


async def load_allowed_attendance_student_ids(
    session: AsyncSession,
    lesson_id: UUID,
    group_id: UUID,
) -> set[UUID]:
    """
    Собирает студентов, допустимых для отметки на занятии.

    Args:
        session: Асинхронная сессия SQLAlchemy.
        lesson_id: UUID занятия.
        group_id: UUID группы занятия.

    Returns:
        set[UUID]: Активные студенты группы, уже отмеченные студенты и
        студенты с записью на отработку в это занятие.

    Notes:
        Позволяет преподавателю отмечать как участников группы, так и
        пришедших на отработку студентов.

    Examples:
        >>> allowed_ids = await load_allowed_attendance_student_ids(session, lesson_id, group_id)
    """
    active_stmt: Any = select(GroupStudent.student_id).where(
        GroupStudent.group_id == group_id,
        GroupStudent.status == GroupStudentStatus.ACTIVE.value,
    )
    active_result: Any = await session.execute(active_stmt)
    allowed_ids: set[UUID] = set(active_result.scalars().all())
    existing_stmt: Any = select(Attendance.student_id).where(Attendance.lesson_id == lesson_id)
    existing_result: Any = await session.execute(existing_stmt)
    allowed_ids.update(existing_result.scalars().all())
    makeup_stmt: Any = select(MakeupBooking.student_id).where(
        MakeupBooking.target_lesson_id == lesson_id,
        MakeupBooking.status == MAKEUP_BOOKED_STATUS,
    )
    makeup_result: Any = await session.execute(makeup_stmt)
    allowed_ids.update(makeup_result.scalars().all())

    return allowed_ids


async def load_existing_attendance_map(session: AsyncSession, lesson_id: UUID) -> dict[UUID, Attendance]:
    """
    Загружает существующие отметки занятия по UUID студента.

    Args:
        session: Асинхронная сессия SQLAlchemy.
        lesson_id: UUID занятия.

    Returns:
        dict[UUID, Attendance]: Карта отметок занятия.

    Notes:
        Используется массовым upsert для различения создания и исправления.

    Examples:
        >>> existing = await load_existing_attendance_map(session, lesson_id)
    """
    records: list[Attendance] = await list_lesson_attendance_records(session, lesson_id)

    return {record.student_id: record for record in records}


def check_existing_attendance_edit_permission(
    actor: User,
    record: Attendance,
    now: datetime,
    reason: str | None,
) -> None:
    """
    Проверяет право исправлять существующую отметку вне окна редактирования.

    Args:
        actor: Пользователь, изменяющий отметку.
        record: Текущая отметка посещаемости.
        now: Текущее время UTC.
        reason: Причина исправления из запроса.

    Raises:
        ForbiddenError: Если преподаватель пытается исправить отметку после
            `ATTENDANCE_EDIT_WINDOW_HOURS`.
        UnprocessableError: Если завуч/директор/админ не указал причину.

    Notes:
        В пределах окна редактирования причина не требуется.

    Examples:
        >>> check_existing_attendance_edit_permission(actor, record, now, None)
    """

    if not is_attendance_edit_window_expired(record.marked_at, now):
        return

    if actor.role == UserRole.TEACHER.value:
        raise ForbiddenError(
            "Окно редактирования отметок истекло.",
            code="attendance_edit_window_expired",
        )

    correction_roles: frozenset[str] = frozenset(role.value for role in ATTENDANCE_CORRECTION_ROLES)

    if actor.role in correction_roles:
        cleaned_reason: str = reason.strip() if reason else ""

        if not cleaned_reason:
            raise UnprocessableError(
                "Для исправления отметки после окна редактирования нужна причина.",
                code="attendance_correction_reason_required",
            )

        return

    raise ForbiddenError()


async def sync_makeup_booking_on_attendance(
    session: AsyncSession,
    lesson_id: UUID,
    student_id: UUID,
    status: AttendanceStatus,
) -> None:
    """
    Обновляет статус отработки при отметке на целевом занятии.

    Args:
        session: Асинхронная сессия SQLAlchemy.
        lesson_id: UUID целевого занятия.
        student_id: UUID студента.
        status: Выставленный статус посещаемости.

    Notes:
        `makeup_attended` переводит запись в `attended`, `absent` — в `missed`.
        Выполняет изменения без коммита.

    Examples:
        >>> await sync_makeup_booking_on_attendance(session, lesson_id, student_id, status)
    """
    statement: Any = select(MakeupBooking).where(
        MakeupBooking.target_lesson_id == lesson_id,
        MakeupBooking.student_id == student_id,
        MakeupBooking.status == MAKEUP_BOOKED_STATUS,
    )
    result: Any = await session.execute(statement)
    booking: MakeupBooking | None = result.scalar_one_or_none()

    if booking is None:
        return

    if status == AttendanceStatus.MAKEUP_ATTENDED:
        booking.status = MAKEUP_ATTENDED_STATUS
        record_makeup_result(MAKEUP_ATTENDED_STATUS)

    if status == AttendanceStatus.ABSENT:
        booking.status = MAKEUP_MISSED_STATUS
        record_makeup_result(MAKEUP_MISSED_STATUS)


async def apply_attendance_charge_state(
    session: AsyncSession,
    actor: User,
    lesson: Lesson,
    group: Group,
    record: Attendance,
    new_status: AttendanceStatus,
) -> bool:
    """
    Синхронизирует списание с абонемента с новым статусом отметки.

    Args:
        session: Асинхронная сессия SQLAlchemy.
        actor: Пользователь, выполняющий отметку или исправление.
        lesson: Занятие.
        group: Группа занятия.
        record: Отметка посещаемости (с актуальным `charged`).
        new_status: Новый статус посещаемости.

    Returns:
        bool: Новое значение `record.charged`.

    Notes:
        Статусы `present`, `late`, `absent` списывают занятие при наличии
        активного абонемента; `excused` и `makeup_attended` не списывают.
        При смене списываемого статуса на несписываемый создаётся
        компенсирующая запись в журнале. Выполняет `flush`, но не `commit`.

    Examples:
        >>> charged = await apply_attendance_charge_state(session, actor, lesson, group, record, new_status)
    """
    was_charged: bool = record.charged
    should_charge: bool = new_status in CHARGED_ATTENDANCE_STATUSES

    if should_charge and not was_charged:
        charged_now: bool = await charge_attendance_if_possible(
            session,
            actor_id=actor.id,
            student_id=record.student_id,
            course_id=group.course_id,
            group_id=group.id,
            lesson_id=lesson.id,
            attendance_id=record.id,
        )

        return charged_now

    if not should_charge and was_charged:
        await compensate_attendance_charge(session, actor_id=actor.id, attendance_id=record.id)

        return False

    return was_charged


async def apply_attendance_upsert_item(
    session: AsyncSession,
    actor: User,
    lesson: Lesson,
    group: Group,
    existing: Attendance | None,
    item: AttendanceMarkInput,
    reason: str | None,
    now: datetime,
) -> None:
    """
    Создаёт или исправляет одну отметку посещаемости.

    Args:
        session: Асинхронная сессия SQLAlchemy.
        actor: Пользователь, выполняющий отметку.
        lesson: Занятие.
        group: Группа занятия.
        existing: Существующая отметка или `None`.
        item: Новая отметка студента.
        reason: Причина исправления вне окна редактирования.
        now: Текущее время UTC.

    Notes:
        Не выполняет коммит; пишет событие аудита в outbox той же транзакции.
        Списание с абонемента и компенсация выполняются через модуль billing.

    Examples:
        >>> await apply_attendance_upsert_item(session, actor, lesson, group, None, item, None, now)
    """

    if existing is not None:
        if existing.status == item.status.value and existing.comment == item.comment:
            return

        check_existing_attendance_edit_permission(actor, existing, now, reason)
        old_status: str = existing.status
        existing.status = item.status.value
        existing.comment = item.comment
        existing.marked_by = actor.id
        existing.marked_at = now
        existing.charged = await apply_attendance_charge_state(session, actor, lesson, group, existing, item.status)
        await sync_makeup_booking_on_attendance(session, lesson.id, item.student_id, item.status)
        await add_outbox_event(
            session,
            event_type=ATTENDANCE_CORRECTED_EVENT_TYPE,
            payload={
                "attendance_id": str(existing.id),
                "lesson_id": str(lesson.id),
                "group_id": str(group.id),
                "student_id": str(item.student_id),
                "status_from": old_status,
                "status_to": item.status.value,
                "reason": reason.strip() if reason and reason.strip() else None,
            },
        )
        return

    record: Attendance = Attendance(
        lesson_id=lesson.id,
        student_id=item.student_id,
        status=item.status.value,
        comment=item.comment,
        marked_by=actor.id,
        marked_at=now,
        charged=False,
    )
    session.add(record)
    await session.flush()
    record.charged = await apply_attendance_charge_state(session, actor, lesson, group, record, item.status)
    await sync_makeup_booking_on_attendance(session, lesson.id, item.student_id, item.status)
    await add_outbox_event(
        session,
        event_type=ATTENDANCE_MARKED_EVENT_TYPE,
        payload={
            "attendance_id": str(record.id),
            "lesson_id": str(lesson.id),
            "group_id": str(group.id),
            "student_id": str(item.student_id),
            "status": item.status.value,
        },
    )


async def get_attendance_idempotency_cached(
    actor_id: UUID,
    idempotency_key: str,
) -> list[AttendanceResponse] | None:
    """
    Читает сохранённый ответ массовой отметки по ключу идемпотентности.

    Args:
        actor_id: UUID пользователя.
        idempotency_key: Значение заголовка `Idempotency-Key`.

    Returns:
        list[AttendanceResponse] | None: Закэшированный ответ или `None`.

    Notes:
        Повреждённое значение кэша игнорируется и считается промахом.

    Examples:
        >>> cached = await get_attendance_idempotency_cached(actor_id, "key")
    """
    cache_key: str = build_attendance_idempotency_key(actor_id, hash_token(idempotency_key))
    raw: str | None = await cast(Awaitable[str | None], redis_client.get(cache_key))

    if raw is None:
        return None

    try:
        parsed: Any = json.loads(raw)
        return [AttendanceResponse.model_validate(item) for item in parsed]
    except Exception:
        return None


async def store_attendance_idempotency_cached(
    actor_id: UUID,
    idempotency_key: str,
    responses: list[AttendanceResponse],
) -> None:
    """
    Сохраняет ответ массовой отметки в Redis по ключу идемпотентности.

    Args:
        actor_id: UUID пользователя.
        idempotency_key: Значение заголовка `Idempotency-Key`.
        responses: Ответ для повторного возврата.

    Notes:
        TTL задаётся `ATTENDANCE_IDEMPOTENCY_TTL_SECONDS`.

    Examples:
        >>> await store_attendance_idempotency_cached(actor_id, "key", responses)
    """
    cache_key: str = build_attendance_idempotency_key(actor_id, hash_token(idempotency_key))
    payload: str = json.dumps([item.model_dump(mode="json") for item in responses], ensure_ascii=False)
    ttl: int = max(1, settings.attendance_idempotency_ttl_seconds)
    await cast(Awaitable[Any], redis_client.set(cache_key, payload, ex=ttl))


async def upsert_lesson_attendance(
    session: AsyncSession,
    actor: User,
    lesson_id: UUID,
    payload: AttendanceBulkUpsertRequest,
    idempotency_key: str | None,
) -> list[AttendanceResponse]:
    """
    Массово создаёт или обновляет отметки посещаемости занятия.

    Args:
        session: Асинхронная сессия SQLAlchemy.
        actor: Преподаватель группы или управляющий сотрудник.
        lesson_id: UUID занятия.
        payload: Список отметок и причина исправления.
        idempotency_key: Необязательный заголовок `Idempotency-Key`.

    Returns:
        list[AttendanceResponse]: Все отметки занятия после операции.

    Raises:
        NotFoundError: Если занятие или группа не видимы.
        ForbiddenError: Если нет прав на отметки или истекло окно правки.
        ConflictError: Если занятие отменено.
        UnprocessableError: Если есть дубли студентов, неизвестный студент
            или не указана причина исправления после окна.

    Notes:
        Повтор запроса с тем же `Idempotency-Key` возвращает сохранённый ответ
        без повторного изменения записей. Каждое изменение пишет событие в
        outbox (`attendance.marked`/`attendance.corrected`).

    Examples:
        >>> records = await upsert_lesson_attendance(session, actor, lesson_id, payload, "mobile-1")
    """
    normalized_key: str | None = normalize_idempotency_key(idempotency_key)

    if normalized_key is not None:
        cached: list[AttendanceResponse] | None = await get_attendance_idempotency_cached(actor.id, normalized_key)

        if cached is not None:
            return cached

    lesson, group = await get_visible_lesson(session, actor, lesson_id)
    await ensure_group_teaching_access(session, actor, group)
    ensure_lesson_attendance_allowed(lesson)
    ensure_unique_attendance_items(payload.items)
    allowed_ids: set[UUID] = await load_allowed_attendance_student_ids(session, lesson.id, group.id)

    for item in payload.items:
        if item.student_id not in allowed_ids:
            raise UnprocessableError(
                "Студент не относится к занятию.",
                code="student_not_in_group",
            )

    existing_map: dict[UUID, Attendance] = await load_existing_attendance_map(session, lesson.id)
    now: datetime = datetime.now(UTC)

    for item in payload.items:
        await apply_attendance_upsert_item(
            session,
            actor,
            lesson,
            group,
            existing_map.get(item.student_id),
            item,
            payload.reason,
            now,
        )

    await session.commit()
    records: list[Attendance] = await list_lesson_attendance_records(session, lesson.id)
    responses: list[AttendanceResponse] = [AttendanceResponse.model_validate(record) for record in records]
    log_audit(
        AuditEvent.ATTENDANCE_MARKED,
        actor_id=actor.id,
        branch_id=group.branch_id,
        entity_type="lesson",
        entity_id=lesson.id,
        details={"group_id": str(group.id), "marks_count": len(payload.items)},
    )

    if normalized_key is not None:
        await store_attendance_idempotency_cached(actor.id, normalized_key, responses)

    return responses


async def correct_attendance(
    session: AsyncSession,
    actor: User,
    attendance_id: UUID,
    payload: AttendanceCorrectRequest,
) -> AttendanceResponse:
    """
    Исправляет отдельную отметку посещаемости с учётом окна редактирования.

    Args:
        session: Асинхронная сессия SQLAlchemy.
        actor: Преподаватель группы или управляющий сотрудник.
        attendance_id: UUID отметки.
        payload: Новый статус, комментарий и причина.

    Returns:
        AttendanceResponse: Обновлённая отметка.

    Raises:
        NotFoundError: Если отметка, занятие или группа не видимы.
        ForbiddenError: Если нет прав или преподаватель правит после окна.
        ConflictError: Если занятие отменено.
        UnprocessableError: Если после окна не указана причина.

    Notes:
        После окна редактирования правка доступна только завучу, директору
        и администратору с указанием причины.

    Examples:
        >>> response = await correct_attendance(session, actor, attendance_id, payload)
    """
    record: Attendance = await get_attendance_or_404(session, attendance_id)
    lesson: Lesson = await get_lesson_or_404(session, record.lesson_id)
    group: Group = await get_group_or_404(session, lesson.group_id)
    await ensure_group_teaching_access(session, actor, group)
    ensure_lesson_attendance_allowed(lesson)
    now: datetime = datetime.now(UTC)
    check_existing_attendance_edit_permission(actor, record, now, payload.reason)

    if record.status == payload.status.value and record.comment == payload.comment:
        return AttendanceResponse.model_validate(record)

    old_status: str = record.status
    record.status = payload.status.value
    record.comment = payload.comment
    record.marked_by = actor.id
    record.marked_at = now
    record.charged = await apply_attendance_charge_state(session, actor, lesson, group, record, payload.status)
    await sync_makeup_booking_on_attendance(session, lesson.id, record.student_id, payload.status)
    await add_outbox_event(
        session,
        event_type=ATTENDANCE_CORRECTED_EVENT_TYPE,
        payload={
            "attendance_id": str(record.id),
            "lesson_id": str(lesson.id),
            "group_id": str(group.id),
            "student_id": str(record.student_id),
            "status_from": old_status,
            "status_to": payload.status.value,
            "reason": payload.reason.strip() if payload.reason and payload.reason.strip() else None,
        },
    )
    await session.commit()
    await session.refresh(record)
    log_audit(
        AuditEvent.ATTENDANCE_CORRECTED,
        actor_id=actor.id,
        branch_id=group.branch_id,
        entity_type="attendance",
        entity_id=record.id,
        details={
            "lesson_id": str(lesson.id),
            "status_from": old_status,
            "status_to": record.status,
        },
    )

    return AttendanceResponse.model_validate(record)


__all__ = [
    "apply_attendance_charge_state",
    "apply_attendance_upsert_item",
    "check_existing_attendance_edit_permission",
    "correct_attendance",
    "get_active_ward_ids",
    "get_attendance_idempotency_cached",
    "get_attendance_or_404",
    "get_visible_attendance_records",
    "is_active_guardian",
    "list_lesson_attendance",
    "list_lesson_attendance_records",
    "load_allowed_attendance_student_ids",
    "load_existing_attendance_map",
    "store_attendance_idempotency_cached",
    "sync_makeup_booking_on_attendance",
    "upsert_lesson_attendance",
]
