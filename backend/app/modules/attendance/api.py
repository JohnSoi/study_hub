"""
HTTP-эндпоинты модуля attendance: посещаемость занятий и отработки.
"""

from uuid import UUID

from fastapi import APIRouter, Depends, Header, Query, Request, Response, status
from sqlalchemy.ext.asyncio import AsyncSession

from app.api import require_auth
from app.core import RateLimitScope, enforce_rate_limit, get_db_session, settings
from app.modules.identity import User

from .consts import (
    ATTENDANCE_MARK_ROLES,
    ATTENDANCE_READ_ROLES,
    MAKEUP_ACTOR_ROLES,
    MAKEUP_QUEUE_ROLES,
)
from .schemas import (
    AttendanceBulkUpsertRequest,
    AttendanceCorrectRequest,
    AttendanceResponse,
    MakeupAvailableSlotResponse,
    MakeupCreateRequest,
    MakeupResponse,
)
from .services import (
    cancel_makeup_booking,
    correct_attendance,
    create_makeup_booking,
    list_lesson_attendance,
    list_makeup_available_slots,
    list_makeups,
    upsert_lesson_attendance,
)

router: APIRouter = APIRouter(tags=["attendance"])


@router.get(
    "/lessons/{lesson_id}/attendance",
    response_model=list[AttendanceResponse],
    summary="Посещаемость занятия",
)
async def get_attendance(
    lesson_id: UUID,
    current_user: User = Depends(require_auth("attendance:read", roles=ATTENDANCE_READ_ROLES)),
    session: AsyncSession = Depends(get_db_session),
) -> list[AttendanceResponse]:
    """
    Возвращает отметки посещаемости занятия согласно роли пользователя.

    Args:
        lesson_id: UUID занятия.
        current_user: Аутентифицированный пользователь.
        session: Асинхронная сессия SQLAlchemy.

    Returns:
        list[AttendanceResponse]: Доступные отметки посещаемости.

    Raises:
        NotFoundError: Если занятие или группа не видимы пользователю.
        ForbiddenError: Если роль не может читать посещаемость.

    Notes:
        Сотрудники видят все отметки своей группы, студент — только свою,
        родитель — только отметки подопечных.

    Examples:
        >>> response = client.get(f"/api/v1/lessons/{lesson_id}/attendance", headers=headers)
    """
    return await list_lesson_attendance(session, current_user, lesson_id)


@router.put(
    "/lessons/{lesson_id}/attendance",
    response_model=list[AttendanceResponse],
    summary="Массовая отметка посещаемости",
)
async def put_attendance(
    lesson_id: UUID,
    payload: AttendanceBulkUpsertRequest,
    current_user: User = Depends(require_auth("attendance:write", roles=ATTENDANCE_MARK_ROLES)),
    idempotency_key: str | None = Header(default=None, alias="Idempotency-Key"),
    session: AsyncSession = Depends(get_db_session),
) -> list[AttendanceResponse]:
    """
    Массово создаёт или обновляет отметки посещаемости занятия.

    Args:
        lesson_id: UUID занятия.
        payload: Список отметок и причина исправления.
        current_user: Преподаватель группы или управляющий сотрудник.
        idempotency_key: Необязательный ключ идемпотентности `Idempotency-Key`.
        session: Асинхронная сессия SQLAlchemy.

    Returns:
        list[AttendanceResponse]: Все отметки занятия после операции.

    Raises:
        NotFoundError: Если занятие или группа не видимы пользователю.
        ForbiddenError: Если нет прав на отметки или истекло окно правки.
        ConflictError: Если занятие отменено.
        UnprocessableError: Если есть дубли студентов, неизвестный студент
            или не указана причина исправления после окна редактирования.

    Notes:
        Повтор запроса с тем же `Idempotency-Key` возвращает сохранённый ответ
        без повторного изменения записей.

    Examples:
        >>> response = client.put(
        ...     f"/api/v1/lessons/{lesson_id}/attendance",
        ...     json={"items": [{"student_id": student_id, "status": "present"}]},
        ...     headers={**headers, "Idempotency-Key": "mobile-1"},
        ... )
    """
    return await upsert_lesson_attendance(session, current_user, lesson_id, payload, idempotency_key)


@router.post(
    "/attendance/{attendance_id}/correct",
    response_model=AttendanceResponse,
    summary="Исправление отметки посещаемости",
)
async def post_correct_attendance(
    attendance_id: UUID,
    payload: AttendanceCorrectRequest,
    current_user: User = Depends(require_auth("attendance:write", roles=ATTENDANCE_MARK_ROLES)),
    session: AsyncSession = Depends(get_db_session),
) -> AttendanceResponse:
    """
    Исправляет отдельную отметку посещаемости.

    Args:
        attendance_id: UUID отметки.
        payload: Новый статус, комментарий и причина исправления.
        current_user: Преподаватель группы или управляющий сотрудник.
        session: Асинхронная сессия SQLAlchemy.

    Returns:
        AttendanceResponse: Обновлённая отметка.

    Raises:
        NotFoundError: Если отметка, занятие или группа не видимы.
        ForbiddenError: Если нет прав или преподаватель правит после окна.
        ConflictError: Если занятие отменено.
        UnprocessableError: Если после окна не указана причина.

    Notes:
        После `ATTENDANCE_EDIT_WINDOW_HOURS` правка доступна только завучу,
        директору и администратору с обязательной причиной.

    Examples:
        >>> response = client.post(
        ...     f"/api/v1/attendance/{attendance_id}/correct",
        ...     json={"status": "excused", "reason": "Справка"},
        ...     headers=headers,
        ... )
    """
    return await correct_attendance(session, current_user, attendance_id, payload)


@router.get(
    "/makeups/available-slots",
    response_model=list[MakeupAvailableSlotResponse],
    summary="Свободные слоты для отработки",
)
async def get_makeup_available_slots(
    attendance_id: UUID = Query(),
    current_user: User = Depends(require_auth("attendance:read", roles=MAKEUP_ACTOR_ROLES)),
    session: AsyncSession = Depends(get_db_session),
) -> list[MakeupAvailableSlotResponse]:
    """
    Возвращает свободные занятия для отработки пропущенного занятия.

    Args:
        attendance_id: UUID отметки пропуска (`absent` или `excused`).
        current_user: Студент, родитель или завуч группы пропуска.
        session: Асинхронная сессия SQLAlchemy.

    Returns:
        list[MakeupAvailableSlotResponse]: Подходящие будущие занятия той же темы.

    Raises:
        NotFoundError: Если отметка не найдена или недоступна пользователю.
        ConflictError: Если отметка не является пропуском.

    Notes:
        Проверяются тема плана, будущее время, филиал, открытость филиала,
        вместимость и пересечения с занятиями/отработками студента.

    Examples:
        >>> response = client.get(
        ...     f"/api/v1/makeups/available-slots?attendance_id={attendance_id}",
        ...     headers=headers,
        ... )
    """
    return await list_makeup_available_slots(session, current_user, attendance_id)


@router.post(
    "/makeups",
    response_model=MakeupResponse,
    status_code=status.HTTP_201_CREATED,
    summary="Запись на отработку",
)
async def post_makeup(
    request: Request,
    response: Response,
    payload: MakeupCreateRequest,
    current_user: User = Depends(require_auth("attendance:write", roles=MAKEUP_ACTOR_ROLES)),
    session: AsyncSession = Depends(get_db_session),
) -> MakeupResponse:
    """
    Создаёт запись студента на отработку пропущенного занятия.

    Args:
        request: Текущий HTTP-запрос для rate limiting.
        response: Объект ответа для заголовков `X-RateLimit-*`.
        payload: Отметка пропуска и выбранное занятие.
        current_user: Студент, родитель или завуч группы пропуска.
        session: Асинхронная сессия SQLAlchemy.

    Returns:
        MakeupResponse: Созданная запись в статусе `booked`.

    Raises:
        RateLimitError: При превышении лимита `rl:makeup:{user_id}`.
        NotFoundError: Если отметка или целевое занятие не найдены/недоступны.
        ConflictError: Если пропуск не подходит, запись уже есть, филиал
            закрыт, мест нет или есть пересечение времени.
        UnprocessableError: Если тема или филиал слота не подходят.

    Notes:
        Одна отметка пропуска допускает только одну отработку; создание
        ограничено `MAKEUP_RATE_LIMIT` за `MAKEUP_RATE_WINDOW_SECONDS`.

    Examples:
        >>> response = client.post(
        ...     "/api/v1/makeups",
        ...     json={"attendance_id": attendance_id, "target_lesson_id": lesson_id},
        ...     headers=headers,
        ... )
    """
    await enforce_rate_limit(
        request,
        response,
        RateLimitScope.MAKEUP,
        str(current_user.id),
        limit=settings.makeup_rate_limit,
        window_seconds=settings.makeup_rate_window_seconds,
    )

    return await create_makeup_booking(session, current_user, payload)


@router.post(
    "/makeups/{booking_id}/cancel",
    response_model=MakeupResponse,
    summary="Отмена записи на отработку",
)
async def post_cancel_makeup(
    booking_id: UUID,
    current_user: User = Depends(require_auth("attendance:write", roles=MAKEUP_ACTOR_ROLES)),
    session: AsyncSession = Depends(get_db_session),
) -> MakeupResponse:
    """
    Отменяет запись на отработку не позднее `MAKEUP_CANCEL_HOURS` до занятия.

    Args:
        booking_id: UUID записи на отработку.
        current_user: Студент, родитель или завуч группы пропуска.
        session: Асинхронная сессия SQLAlchemy.

    Returns:
        MakeupResponse: Отменённая запись.

    Raises:
        NotFoundError: Если запись не найдена или недоступна пользователю.
        ConflictError: Если запись не активна или отмена слишком поздняя.

    Notes:
        При успешной отмене статус становится `cancelled`, а в outbox пишется
        `makeup.cancelled`.

    Examples:
        >>> response = client.post(f"/api/v1/makeups/{booking_id}/cancel", headers=headers)
    """
    return await cancel_makeup_booking(session, current_user, booking_id)


@router.get(
    "/makeups",
    response_model=list[MakeupResponse],
    summary="Очередь и список отработок",
)
async def get_makeups(
    current_user: User = Depends(require_auth("attendance:read", roles=MAKEUP_QUEUE_ROLES)),
    session: AsyncSession = Depends(get_db_session),
) -> list[MakeupResponse]:
    """
    Возвращает записи на отработку согласно роли пользователя.

    Args:
        current_user: Аутентифицированный пользователь.
        session: Асинхронная сессия SQLAlchemy.

    Returns:
        list[MakeupResponse]: Записи в порядке убывания даты создания.

    Raises:
        ForbiddenError: Если роль не может просматривать отработки.

    Notes:
        Завуч видит очередь своих групп, админ/директор — видимые филиалы,
        студент — свои записи, родитель — записи подопечных.

    Examples:
        >>> response = client.get("/api/v1/makeups", headers=headers)
    """
    return await list_makeups(session, current_user)


__all__ = ["router"]
