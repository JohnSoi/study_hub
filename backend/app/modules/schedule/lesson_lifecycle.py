"""
Сервисы переносов, отмен, проведения и онлайн-ссылок занятий.
"""

from datetime import UTC, datetime, timedelta
from typing import Any
from uuid import UUID

from sqlalchemy import or_, select
from sqlalchemy.ext.asyncio import AsyncSession

from app.core import (
    AuditEvent,
    ConflictError,
    LessonFormat,
    NotFoundError,
    UnprocessableError,
    log_audit,
    record_lesson_rescheduled,
    record_meeting_link_missing,
    validate_url,
)
from app.modules.catalog import (
    Course,
    CoursePlanItem,
    get_course_plan_items,
)
from app.modules.compensation import accrue_teacher_lesson
from app.modules.groups import (
    Group,
    get_group_or_404,
)
from app.modules.identity import User
from app.modules.notifications import add_outbox_event, has_outbox_event
from app.modules.organization import (
    ensure_branch_open,
    get_branch_by_id,
)

from .access import (
    ensure_group_manage_access,
    ensure_group_teaching_access,
    get_lesson_or_404,
    get_visible_lesson,
    student_is_active_in_group,
)
from .consts import (
    LESSON_CANCELLED_BY_SCHOOL_STATUS,
    LESSON_CANCELLED_EVENT_TYPE,
    LESSON_HELD_STATUS,
    LESSON_MEETING_LINK_MISSING_EVENT_TYPE,
    LESSON_MEETING_LINK_PUBLISHED_EVENT_TYPE,
    LESSON_PLANNED_STATUS,
    LESSON_RESCHEDULED_EVENT_TYPE,
)
from .lessons import (
    build_single_lesson_response,
    ensure_no_lesson_conflicts,
)
from .models import Lesson, LessonChangeRequest, LessonReschedule
from .schemas import (
    LessonCancelRequest,
    LessonChangeDecisionRequest,
    LessonChangeRequestCreate,
    LessonChangeRequestResponse,
    LessonMeetingLinkRequest,
    LessonRescheduleRequest,
    LessonRescheduleResponse,
    LessonResponse,
)
from .types import LessonChangeRequestStatus
from .utils import (
    ensure_future_moment,
    normalize_utc,
)


async def validate_reschedule_target(
    session: AsyncSession,
    lesson: Lesson,
    group: Group,
    new_starts_at: datetime,
) -> tuple[datetime, datetime]:
    """
    Проверяет новое время переноса занятия.

    Args:
        session: Асинхронная сессия SQLAlchemy.
        lesson: Переносимое занятие.
        group: Группа занятия.
        new_starts_at: Желаемое время начала.

    Returns:
        tuple[datetime, datetime]: Проверенные начало и окончание в UTC.

    Raises:
        UnprocessableError: Если время в прошлом.
        NotFoundError: Если филиал не найден.
        ConflictError: Если филиал закрыт или есть пересечение занятий.

    Notes:
        Длительность занятия сохраняется, остальные занятия группы не меняются.

    Examples:
        >>> start, end = await validate_reschedule_target(session, lesson, group, new_start)
    """
    starts_at: datetime = ensure_future_moment(new_starts_at)
    duration: timedelta = normalize_utc(lesson.ends_at) - normalize_utc(lesson.starts_at)
    ends_at: datetime = starts_at + duration
    branch = await get_branch_by_id(session, group.branch_id)

    if branch is None:
        raise NotFoundError()

    ensure_branch_open(branch)
    await ensure_no_lesson_conflicts(session, group.id, lesson.teacher_id, starts_at, ends_at, lesson.id)

    return starts_at, ends_at


async def apply_lesson_reschedule(
    session: AsyncSession,
    lesson: Lesson,
    group: Group,
    starts_at: datetime,
    ends_at: datetime,
    actor: User,
    reason: str | None,
) -> LessonReschedule:
    """
    Применяет перенос занятия и записывает историю с событием уведомления.

    Args:
        session: Асинхронная сессия SQLAlchemy.
        lesson: Переносимое занятие.
        group: Группа занятия.
        starts_at: Новое начало занятия (UTC).
        ends_at: Новое окончание занятия (UTC).
        actor: Инициатор переноса.
        reason: Причина переноса.

    Returns:
        LessonReschedule: Созданная запись истории переноса.

    Notes:
        Выполняет `flush`, но не `commit`; событие `lesson.rescheduled`
        пишется в outbox той же транзакции.

    Examples:
        >>> history = await apply_lesson_reschedule(session, lesson, group, start, end, actor, "Причина")
    """
    old_starts_at: datetime = normalize_utc(lesson.starts_at)
    old_ends_at: datetime = normalize_utc(lesson.ends_at)
    cleaned_reason: str | None = reason.strip() if reason else None
    history: LessonReschedule = LessonReschedule(
        lesson_id=lesson.id,
        old_starts_at=old_starts_at,
        old_ends_at=old_ends_at,
        new_starts_at=starts_at,
        new_ends_at=ends_at,
        initiated_by=actor.id,
        initiated_by_role=actor.role,
        reason=cleaned_reason,
    )
    lesson.starts_at = starts_at
    lesson.ends_at = ends_at
    session.add(history)
    await add_outbox_event(
        session,
        event_type=LESSON_RESCHEDULED_EVENT_TYPE,
        payload={
            "lesson_id": str(lesson.id),
            "group_id": str(group.id),
            "starts_at": starts_at.isoformat(),
            "ends_at": ends_at.isoformat(),
        },
    )
    await session.flush()
    record_lesson_rescheduled(actor.role)
    log_audit(
        AuditEvent.LESSON_RESCHEDULED,
        actor_id=actor.id,
        branch_id=group.branch_id,
        entity_type="lesson",
        entity_id=lesson.id,
        details={
            "old_starts_at": old_starts_at.isoformat(),
            "new_starts_at": starts_at.isoformat(),
        },
    )

    return history


async def reschedule_lesson(
    session: AsyncSession,
    actor: User,
    lesson_id: UUID,
    payload: LessonRescheduleRequest,
) -> LessonResponse:
    """
    Переносит одно занятие с проверкой конфликтов и сохранением истории.

    Args:
        session: Асинхронная сессия SQLAlchemy.
        actor: Завуч, директор, админ или преподаватель группы.
        lesson_id: UUID занятия.
        payload: Новое время и причина переноса.

    Returns:
        LessonResponse: Обновлённое занятие.

    Raises:
        NotFoundError: Если занятие или группа не видимы.
        ForbiddenError: Если нет прав на перенос.
        ConflictError: Если занятие не запланировано, филиал закрыт или
            новое время пересекается с занятиями.
        UnprocessableError: Если новое время в прошлом.

    Notes:
        Остальные занятия группы не сдвигаются; абонемент и оплата не меняются.

    Examples:
        >>> response = await reschedule_lesson(session, actor, lesson_id, payload)
    """
    lesson, group = await get_visible_lesson(session, actor, lesson_id)
    await ensure_group_teaching_access(session, actor, group)

    if lesson.status != LESSON_PLANNED_STATUS:
        raise ConflictError("Перенести можно только запланированное занятие.", code="lesson_not_planned")

    starts_at, ends_at = await validate_reschedule_target(session, lesson, group, payload.new_starts_at)
    await apply_lesson_reschedule(session, lesson, group, starts_at, ends_at, actor, payload.reason)
    await session.commit()
    await session.refresh(lesson)

    return await build_single_lesson_response(session, lesson)


async def list_lesson_reschedules(
    session: AsyncSession,
    actor: User,
    lesson_id: UUID,
) -> list[LessonRescheduleResponse]:
    """
    Возвращает историю переносов занятия.

    Args:
        session: Асинхронная сессия SQLAlchemy.
        actor: Аутентифицированный пользователь.
        lesson_id: UUID занятия.

    Returns:
        list[LessonRescheduleResponse]: Записи истории в порядке создания.

    Raises:
        NotFoundError: Если занятие или группа не видимы пользователю.

    Notes:
        Используется журналом переносов и отображением актуального времени.

    Examples:
        >>> history = await list_lesson_reschedules(session, actor, lesson_id)
    """
    lesson, _group = await get_visible_lesson(session, actor, lesson_id)
    statement: Any = (
        select(LessonReschedule).where(LessonReschedule.lesson_id == lesson.id).order_by(LessonReschedule.created_at)
    )
    result: Any = await session.execute(statement)
    rows: list[LessonReschedule] = list(result.scalars().all())

    return [LessonRescheduleResponse.model_validate(row) for row in rows]


async def cancel_lesson_by_school(
    session: AsyncSession,
    actor: User,
    lesson_id: UUID,
    payload: LessonCancelRequest,
) -> LessonResponse:
    """
    Отменяет занятие школой без сдвига тем плана.

    Args:
        session: Асинхронная сессия SQLAlchemy.
        actor: Пользователь с правом управления группой.
        lesson_id: UUID занятия.
        payload: Причина отмены.

    Returns:
        LessonResponse: Отменённое занятие.

    Raises:
        NotFoundError: Если занятие или группа не видимы.
        ForbiddenError: Если нет прав управления группой.
        ConflictError: Если занятие не запланировано.
        UnprocessableError: Если причина пустая.

    Notes:
        Тема остаётся непройденной и переходит на новое занятие, создаваемое
        завучем; в outbox пишется событие `lesson.cancelled`.

    Examples:
        >>> response = await cancel_lesson_by_school(session, actor, lesson_id, payload)
    """
    lesson, group = await get_visible_lesson(session, actor, lesson_id)
    await ensure_group_manage_access(session, actor, group)

    if lesson.status != LESSON_PLANNED_STATUS:
        raise ConflictError("Отменить можно только запланированное занятие.", code="lesson_not_planned")

    reason: str = payload.reason.strip()

    if not reason:
        raise UnprocessableError("Причина отмены не может быть пустой.", code="invalid_cancellation_reason")

    lesson.status = LESSON_CANCELLED_BY_SCHOOL_STATUS
    lesson.cancellation_reason = reason
    await add_outbox_event(
        session,
        event_type=LESSON_CANCELLED_EVENT_TYPE,
        payload={
            "lesson_id": str(lesson.id),
            "group_id": str(group.id),
            "reason": reason,
        },
    )
    await session.commit()
    await session.refresh(lesson)
    log_audit(
        AuditEvent.LESSON_CANCELLED_BY_SCHOOL,
        actor_id=actor.id,
        branch_id=group.branch_id,
        entity_type="lesson",
        entity_id=lesson.id,
        details={"group_id": str(group.id)},
    )

    return await build_single_lesson_response(session, lesson)


async def resolve_current_plan_item_id(session: AsyncSession, group: Group) -> UUID | None:
    """
    Определяет тему плана, которую группа должна провести следующей.

    Args:
        session: Асинхронная сессия SQLAlchemy.
        group: Группа.

    Returns:
        UUID | None: UUID первой непроведённой темы или `None`, если все темы проведены.

    Notes:
        Строгий порядок тем проверяется по позициям `course_plan_items`
        и наличию хотя бы одного занятия со статусом `held` для темы.

    Examples:
        >>> current_id = await resolve_current_plan_item_id(session, group)
    """
    plan_items: list[CoursePlanItem] = await get_course_plan_items(session, group.course_id)
    held_stmt: Any = (
        select(Lesson.plan_item_id).where(Lesson.group_id == group.id, Lesson.status == LESSON_HELD_STATUS).distinct()
    )
    held_result: Any = await session.execute(held_stmt)
    held_ids: set[UUID] = set(held_result.scalars().all())

    for plan_item in plan_items:
        if plan_item.id not in held_ids:
            return plan_item.id

    return None


async def mark_lesson_held(
    session: AsyncSession,
    actor: User,
    lesson_id: UUID,
) -> LessonResponse:
    """
    Отмечает занятие как проведённое с проверкой строгого порядка тем.

    Args:
        session: Асинхронная сессия SQLAlchemy.
        actor: Преподаватель группы или управляющий сотрудник.
        lesson_id: UUID занятия.

    Returns:
        LessonResponse: Проведённое занятие.

    Raises:
        NotFoundError: Если занятие или группа не видимы.
        ForbiddenError: Если нет прав на проведение.
        ConflictError: Если занятие не запланировано или нарушает порядок тем
            (`plan_order_violation`).

    Notes:
        Провести можно только занятие текущей темы группы; после этого
        открывается следующая тема плана.

    Examples:
        >>> response = await mark_lesson_held(session, actor, lesson_id)
    """
    lesson, group = await get_visible_lesson(session, actor, lesson_id)
    await ensure_group_teaching_access(session, actor, group)

    if lesson.status != LESSON_PLANNED_STATUS:
        raise ConflictError("Провести можно только запланированное занятие.", code="lesson_not_planned")

    current_plan_item_id: UUID | None = await resolve_current_plan_item_id(session, group)

    if current_plan_item_id != lesson.plan_item_id:
        raise ConflictError(
            "Нельзя провести занятие не по текущей теме плана.",
            code="plan_order_violation",
        )

    lesson.status = LESSON_HELD_STATUS
    await accrue_teacher_lesson(
        session,
        teacher_id=lesson.teacher_id,
        lesson_id=lesson.id,
        course_id=group.course_id,
        branch_id=group.branch_id,
        rate_coefficient=group.rate_coefficient,
        lesson_starts_at=lesson.starts_at,
    )
    await session.commit()
    await session.refresh(lesson)
    log_audit(
        AuditEvent.LESSON_HELD,
        actor_id=actor.id,
        branch_id=group.branch_id,
        entity_type="lesson",
        entity_id=lesson.id,
        details={"group_id": str(group.id)},
    )

    return await build_single_lesson_response(session, lesson)


async def publish_lesson_meeting_link(
    session: AsyncSession,
    actor: User,
    lesson_id: UUID,
    payload: LessonMeetingLinkRequest,
) -> LessonResponse:
    """
    Публикует или изменяет онлайн-ссылку занятия.

    Args:
        session: Асинхронная сессия SQLAlchemy.
        actor: Преподаватель группы или управляющий сотрудник.
        lesson_id: UUID занятия.
        payload: URL видеоконференции.

    Returns:
        LessonResponse: Обновлённое занятие.

    Raises:
        NotFoundError: Если занятие или группа не видимы.
        ForbiddenError: Если нет прав на изменение занятия.
        ConflictError: Если занятие не запланировано.
        InvalidUrlError: Если URL не прошёл валидацию.

    Notes:
        Фиксирует `meeting_link_published_at` и пишет событие
        `lesson.meeting_link_published` в outbox для уведомления студентов.

    Examples:
        >>> response = await publish_lesson_meeting_link(session, actor, lesson_id, payload)
    """
    lesson, group = await get_visible_lesson(session, actor, lesson_id)
    await ensure_group_teaching_access(session, actor, group)

    if lesson.status != LESSON_PLANNED_STATUS:
        raise ConflictError("Публиковать ссылку можно только для запланированного занятия.", code="lesson_not_planned")

    validated_url: str = validate_url(payload.meeting_url)
    lesson.meeting_url = validated_url
    lesson.meeting_link_published_at = datetime.now(UTC)
    await add_outbox_event(
        session,
        event_type=LESSON_MEETING_LINK_PUBLISHED_EVENT_TYPE,
        payload={
            "lesson_id": str(lesson.id),
            "group_id": str(group.id),
        },
    )
    await session.commit()
    await session.refresh(lesson)
    log_audit(
        AuditEvent.LESSON_MEETING_LINK_PUBLISHED,
        actor_id=actor.id,
        branch_id=group.branch_id,
        entity_type="lesson",
        entity_id=lesson.id,
        details={"group_id": str(group.id)},
    )

    return await build_single_lesson_response(session, lesson)


async def process_missing_meeting_links(session: AsyncSession) -> int:
    """
    Создаёт уведомления о пропущенных онлайн-ссылках перед началом занятий.

    Args:
        session: Асинхронная сессия SQLAlchemy.

    Returns:
        int: Количество созданных outbox-событий.

    Raises:
        OSError: Не выбрасывается явно; ошибки БД пробрасываются вызывающим кодом.

    Notes:
        Проверяет запланированные онлайн-занятия без ссылки, до старта которых
        осталось не больше `meeting_link_lead_minutes` минут курса. Повторное
        событие по тому же занятию не создаётся.

    Examples:
        >>> count = await process_missing_meeting_links(session)
    """
    now: datetime = datetime.now(UTC)
    statement: Any = (
        select(Lesson, Group, Course)
        .join(Group, Group.id == Lesson.group_id)
        .join(Course, Course.id == Group.course_id)
        .where(
            Lesson.format == LessonFormat.ONLINE.value,
            Lesson.status == LESSON_PLANNED_STATUS,
            or_(Lesson.meeting_url.is_(None), Lesson.meeting_url == ""),
            Lesson.starts_at > now,
        )
    )
    result: Any = await session.execute(statement)
    created_count: int = 0

    for row in result.all():
        lesson: Lesson = row[0]
        group: Group = row[1]
        course: Course = row[2]
        lead_minutes: int = course.meeting_link_lead_minutes
        deadline: datetime = normalize_utc(lesson.starts_at) - timedelta(minutes=lead_minutes)

        if now < deadline:
            continue

        exists: bool = await has_outbox_event(
            session,
            event_type=LESSON_MEETING_LINK_MISSING_EVENT_TYPE,
            payload_key="lesson_id",
            payload_value=str(lesson.id),
        )

        if exists:
            continue

        await add_outbox_event(
            session,
            event_type=LESSON_MEETING_LINK_MISSING_EVENT_TYPE,
            payload={
                "lesson_id": str(lesson.id),
                "group_id": str(group.id),
                "teacher_id": str(lesson.teacher_id) if lesson.teacher_id is not None else None,
                "academic_head_id": str(group.academic_head_id) if group.academic_head_id is not None else None,
                "starts_at": normalize_utc(lesson.starts_at).isoformat(),
            },
        )
        created_count += 1

    if created_count:
        await session.commit()
        record_meeting_link_missing(created_count)

    return created_count


async def get_change_request_or_404(session: AsyncSession, request_id: UUID) -> LessonChangeRequest:
    """
    Возвращает запрос на перенос по UUID или выбрасывает `404`.

    Args:
        session: Асинхронная сессия SQLAlchemy.
        request_id: UUID запроса.

    Returns:
        LessonChangeRequest: Найденный запрос.

    Raises:
        NotFoundError: Если запрос не существует.

    Notes:
        Используется сервисом решения запроса.

    Examples:
        >>> request = await get_change_request_or_404(session, request_id)
    """
    statement: Any = select(LessonChangeRequest).where(LessonChangeRequest.id == request_id)
    result: Any = await session.execute(statement)
    request: LessonChangeRequest | None = result.scalar_one_or_none()

    if request is None:
        raise NotFoundError()

    return request


async def create_lesson_change_request(
    session: AsyncSession,
    actor: User,
    lesson_id: UUID,
    payload: LessonChangeRequestCreate,
) -> LessonChangeRequestResponse:
    """
    Создаёт запрос студента группы на перенос занятия.

    Args:
        session: Асинхронная сессия SQLAlchemy.
        actor: Студент, активно зачисленный в группу занятия.
        lesson_id: UUID занятия.
        payload: Желаемое время и причина.

    Returns:
        LessonChangeRequestResponse: Созданный запрос в статусе `pending`.

    Raises:
        ForbiddenError: Если пользователь не студент.
        NotFoundError: Если занятие не найдено или студент не зачислен в группу.
        ConflictError: Если занятие не запланировано.
        UnprocessableError: Если желаемое время в прошлом.

    Notes:
        Запрос не меняет расписание до решения завуча группы.

    Examples:
        >>> response = await create_lesson_change_request(session, actor, lesson_id, payload)
    """
    lesson: Lesson = await get_lesson_or_404(session, lesson_id)
    group: Group = await get_group_or_404(session, lesson.group_id)

    if not await student_is_active_in_group(session, group.id, actor.id):
        raise NotFoundError()

    if lesson.status != LESSON_PLANNED_STATUS:
        raise ConflictError("Запросить перенос можно только для запланированного занятия.", code="lesson_not_planned")

    requested: datetime | None = None

    if payload.requested_starts_at is not None:
        requested = ensure_future_moment(payload.requested_starts_at, code="requested_time_in_past")

    reason: str | None = payload.reason.strip() if payload.reason else None
    request: LessonChangeRequest = LessonChangeRequest(
        lesson_id=lesson.id,
        student_id=actor.id,
        requested_starts_at=requested,
        reason=reason,
        status=LessonChangeRequestStatus.PENDING.value,
    )
    session.add(request)
    await session.commit()
    await session.refresh(request)

    return LessonChangeRequestResponse.model_validate(request)


async def decide_lesson_change_request(
    session: AsyncSession,
    actor: User,
    request_id: UUID,
    payload: LessonChangeDecisionRequest,
) -> LessonChangeRequestResponse:
    """
    Принимает решение завуча по запросу студента на перенос.

    Args:
        session: Асинхронная сессия SQLAlchemy.
        actor: Управляющий сотрудник (админ, директор, завуч группы).
        request_id: UUID запроса.
        payload: Решение и комментарий.

    Returns:
        LessonChangeRequestResponse: Запрос с заполненным решением.

    Raises:
        NotFoundError: Если запрос или группа не видимы.
        ForbiddenError: Если нет прав управления группой.
        ConflictError: Если запрос уже решён или занятие не запланировано.
        UnprocessableError: Если статус решения недопустим или не указано время.

    Notes:
        При одобрении занятие переносится на запрошенное студентом время
        с проверкой конфликтов и записью истории.

    Examples:
        >>> response = await decide_lesson_change_request(session, actor, request_id, payload)
    """
    request: LessonChangeRequest = await get_change_request_or_404(session, request_id)
    lesson: Lesson = await get_lesson_or_404(session, request.lesson_id)
    group: Group = await get_group_or_404(session, lesson.group_id)
    await ensure_group_manage_access(session, actor, group)

    if request.status != LessonChangeRequestStatus.PENDING.value:
        raise ConflictError("Запрос уже рассмотрен.", code="change_request_decided")

    if payload.status not in {LessonChangeRequestStatus.APPROVED, LessonChangeRequestStatus.REJECTED}:
        raise UnprocessableError("Решение должно быть approved или rejected.", code="invalid_decision_status")

    if payload.status == LessonChangeRequestStatus.APPROVED:
        if request.requested_starts_at is None:
            raise UnprocessableError("Не указано желаемое время переноса.", code="requested_time_required")

        if lesson.status != LESSON_PLANNED_STATUS:
            raise ConflictError("Перенести можно только запланированное занятие.", code="lesson_not_planned")

        starts_at, ends_at = await validate_reschedule_target(
            session,
            lesson,
            group,
            request.requested_starts_at,
        )
        await apply_lesson_reschedule(
            session,
            lesson,
            group,
            starts_at,
            ends_at,
            actor,
            request.reason or payload.decision_comment,
        )

    request.status = payload.status.value
    request.decided_by = actor.id
    request.decided_at = datetime.now(UTC)
    request.decision_comment = payload.decision_comment
    await session.commit()
    await session.refresh(request)

    return LessonChangeRequestResponse.model_validate(request)


__all__ = [
    "apply_lesson_reschedule",
    "cancel_lesson_by_school",
    "create_lesson_change_request",
    "decide_lesson_change_request",
    "get_change_request_or_404",
    "list_lesson_reschedules",
    "mark_lesson_held",
    "process_missing_meeting_links",
    "publish_lesson_meeting_link",
    "reschedule_lesson",
    "resolve_current_plan_item_id",
    "validate_reschedule_target",
]
