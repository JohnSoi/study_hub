"""
HTTP-эндпоинты модуля schedule: занятия, переносы, запросы, календарь и iCal.
"""

from datetime import date
from uuid import UUID

from fastapi import APIRouter, Depends, Query, Response, status
from sqlalchemy.ext.asyncio import AsyncSession

from app.api import require_auth
from app.core import get_db_session
from app.modules.identity import User

from .consts import (
    CALENDAR_DEFAULT_TIMEZONE,
    CALENDAR_FEED_FILENAME,
    LESSON_CHANGE_DECISION_ROLES,
    LESSON_CHANGE_REQUEST_ROLES,
    LESSON_MANAGEMENT_ROLES,
    LESSON_TEACHING_ROLES,
)
from .schemas import (
    CalendarEventResponse,
    CalendarFeedTokenResponse,
    LessonCancelRequest,
    LessonChangeDecisionRequest,
    LessonChangeRequestCreate,
    LessonChangeRequestResponse,
    LessonGenerateRequest,
    LessonMeetingLinkRequest,
    LessonRescheduleRequest,
    LessonRescheduleResponse,
    LessonResponse,
    LessonUpdateRequest,
)
from .services import (
    build_calendar_feed,
    cancel_lesson_by_school,
    create_lesson_change_request,
    decide_lesson_change_request,
    generate_group_lessons_action,
    get_calendar,
    issue_calendar_feed_token,
    list_group_lessons,
    list_lesson_reschedules,
    mark_lesson_held,
    publish_lesson_meeting_link,
    reschedule_lesson,
    revoke_calendar_feed_tokens,
    update_lesson,
)

router: APIRouter = APIRouter(tags=["schedule"])


@router.get("/calendar", response_model=list[CalendarEventResponse], summary="Календарь пользователя")
async def get_user_calendar(
    from_date: date = Query(alias="from"),
    to_date: date = Query(alias="to"),
    tz: str = Query(default=CALENDAR_DEFAULT_TIMEZONE),
    current_user: User = Depends(require_auth("calendar:read")),
    session: AsyncSession = Depends(get_db_session),
) -> list[CalendarEventResponse]:
    """
    Возвращает занятия пользователя за диапазон дат с учётом его роли.

    Args:
        from_date: Начальная локальная дата диапазона.
        to_date: Конечная локальная дата диапазона.
        tz: Часовой пояс выдачи IANA.
        current_user: Аутентифицированный пользователь.
        session: Асинхронная сессия SQLAlchemy.

    Returns:
        list[CalendarEventResponse]: Элементы календаря пользователя.

    Raises:
        UnprocessableError: Если диапазон дат или часовой пояс некорректны.

    Notes:
        Студент видит свои группы, родитель — группы подопечных, преподаватель —
        свои занятия, завуч — свои группы, директор/админ — доступные филиалы.

    Examples:
        >>> response = client.get("/api/v1/calendar?from=2027-01-01&to=2027-01-31&tz=UTC", headers=headers)
    """
    return await get_calendar(session, current_user, from_date, to_date, tz)


@router.post(
    "/calendar/feed-token",
    response_model=CalendarFeedTokenResponse,
    status_code=status.HTTP_201_CREATED,
    summary="Выдача токена iCal-подписки",
)
async def post_calendar_feed_token(
    current_user: User = Depends(require_auth("calendar:read")),
    session: AsyncSession = Depends(get_db_session),
) -> CalendarFeedTokenResponse:
    """
    Выдаёт новый персональный токен iCal-подписки.

    Args:
        current_user: Аутентифицированный пользователь.
        session: Асинхронная сессия SQLAlchemy.

    Returns:
        CalendarFeedTokenResponse: Открытый токен, URL ленты и срок действия.

    Notes:
        Прежние активные токены пользователя отзываются; открытый токен
        возвращается только один раз.

    Examples:
        >>> response = client.post("/api/v1/calendar/feed-token", headers=headers)
    """
    return await issue_calendar_feed_token(session, current_user)


@router.delete(
    "/calendar/feed-token",
    status_code=status.HTTP_204_NO_CONTENT,
    summary="Отзыв токенов iCal-подписки",
)
async def delete_calendar_feed_token(
    current_user: User = Depends(require_auth("calendar:read")),
    session: AsyncSession = Depends(get_db_session),
) -> None:
    """
    Отзывает все активные токены iCal-подписки пользователя.

    Args:
        current_user: Аутентифицированный пользователь.
        session: Асинхронная сессия SQLAlchemy.

    Notes:
        Ранее выданные ссылки лент перестают работать.

    Examples:
        >>> response = client.delete("/api/v1/calendar/feed-token", headers=headers)
    """
    await revoke_calendar_feed_tokens(session, current_user)


@router.get("/calendar/feed/{token}.ics", summary="iCal-лента календаря")
async def get_calendar_feed(
    token: str,
    session: AsyncSession = Depends(get_db_session),
) -> Response:
    """
    Отдаёт персональную iCal-ленту по токену подписки.

    Args:
        token: Открытый токен из URL ленты.
        session: Асинхронная сессия SQLAlchemy.

    Returns:
        Response: Содержимое `.ics` с типом `text/calendar`.

    Raises:
        NotFoundError: Если токен недействителен или пользователь неактивен.

    Notes:
        Доступ только на чтение данных владельца токена согласно его роли;
        авторизация JWT не требуется.

    Examples:
        >>> response = client.get("/api/v1/calendar/feed/<token>.ics")
    """
    payload: bytes = await build_calendar_feed(session, token)

    return Response(
        content=payload,
        media_type="text/calendar",
        headers={"Content-Disposition": f'inline; filename="{CALENDAR_FEED_FILENAME}"'},
    )


@router.get(
    "/groups/{group_id}/lessons",
    response_model=list[LessonResponse],
    summary="Занятия группы",
)
async def get_group_lessons(
    group_id: UUID,
    current_user: User = Depends(require_auth("schedule:read")),
    session: AsyncSession = Depends(get_db_session),
) -> list[LessonResponse]:
    """
    Возвращает занятия группы, доступные текущему пользователю.

    Args:
        group_id: UUID группы.
        current_user: Аутентифицированный пользователь.
        session: Асинхронная сессия SQLAlchemy.

    Returns:
        list[LessonResponse]: Занятия группы в хронологическом порядке.

    Raises:
        NotFoundError: Если группа не видна пользователю.

    Notes:
        Доступ имеют сотрудники по правилам групп, студенты группы и их родители.

    Examples:
        >>> response = client.get(f"/api/v1/groups/{group_id}/lessons", headers=headers)
    """
    return await list_group_lessons(session, current_user, group_id)


@router.post(
    "/groups/{group_id}/lessons",
    response_model=list[LessonResponse],
    status_code=status.HTTP_201_CREATED,
    summary="Генерация занятий группы",
)
async def post_group_lessons(
    group_id: UUID,
    payload: LessonGenerateRequest | None = None,
    current_user: User = Depends(require_auth("schedule:write", roles=LESSON_MANAGEMENT_ROLES)),
    session: AsyncSession = Depends(get_db_session),
) -> list[LessonResponse]:
    """
    Генерирует занятия группы или создаёт одно новое занятие для темы.

    Args:
        group_id: UUID группы.
        payload: Необязательные параметры нового занятия.
        current_user: Администратор, директор или завуч-владелец.
        session: Асинхронная сессия SQLAlchemy.

    Returns:
        list[LessonResponse]: Созданные занятия.

    Raises:
        NotFoundError: Если группа не видна пользователю.
        ForbiddenError: Если нет прав управления группой.
        ConflictError: Если группа не активна, занятия уже созданы или конфликт времени.
        UnprocessableError: Если параметры нового занятия некорректны.

    Notes:
        Без `plan_item_id` и `starts_at` генерируется всё расписание по шаблону
        и плану; с ними создаётся одно новое занятие (например, после отмены).

    Examples:
        >>> response = client.post(f"/api/v1/groups/{group_id}/lessons", json={}, headers=headers)
    """
    request_payload: LessonGenerateRequest = payload if payload is not None else LessonGenerateRequest()

    return await generate_group_lessons_action(session, current_user, group_id, request_payload)


@router.patch("/lessons/{lesson_id}", response_model=LessonResponse, summary="Изменение занятия")
async def patch_lesson(
    lesson_id: UUID,
    payload: LessonUpdateRequest,
    current_user: User = Depends(require_auth("schedule:write", roles=LESSON_TEACHING_ROLES)),
    session: AsyncSession = Depends(get_db_session),
) -> LessonResponse:
    """
    Частично обновляет параметры запланированного занятия.

    Args:
        lesson_id: UUID занятия.
        payload: Изменяемые поля занятия.
        current_user: Преподаватель группы или управляющий сотрудник.
        session: Асинхронная сессия SQLAlchemy.

    Returns:
        LessonResponse: Обновлённое занятие.

    Raises:
        NotFoundError: Если занятие не видно пользователю.
        ForbiddenError: Если нет прав на изменение занятия.
        ConflictError: Если занятие уже не запланировано.
        UnprocessableError: Если новый преподаватель не подходит.

    Notes:
        Время меняется переносом, ссылка — отдельным эндпоинтом.

    Examples:
        >>> response = client.patch(f"/api/v1/lessons/{lesson_id}", json={"location": "202"}, headers=headers)
    """
    return await update_lesson(session, current_user, lesson_id, payload)


@router.post(
    "/lessons/{lesson_id}/reschedule",
    response_model=LessonResponse,
    summary="Перенос занятия",
)
async def post_reschedule_lesson(
    lesson_id: UUID,
    payload: LessonRescheduleRequest,
    current_user: User = Depends(require_auth("schedule:write", roles=LESSON_TEACHING_ROLES)),
    session: AsyncSession = Depends(get_db_session),
) -> LessonResponse:
    """
    Переносит одно занятие с проверкой конфликтов и записью истории.

    Args:
        lesson_id: UUID занятия.
        payload: Новое время и причина переноса.
        current_user: Преподаватель группы или управляющий сотрудник.
        session: Асинхронная сессия SQLAlchemy.

    Returns:
        LessonResponse: Обновлённое занятие.

    Raises:
        NotFoundError: Если занятие не видно пользователю.
        ForbiddenError: Если нет прав на перенос.
        ConflictError: Если занятие не запланировано, филиал закрыт или есть
            пересечение с занятиями преподавателя/группы.
        UnprocessableError: Если новое время в прошлом.

    Notes:
        Остальные занятия группы не сдвигаются; событие `lesson.rescheduled`
        пишется в outbox.

    Examples:
        >>> response = client.post(
        ...     f"/api/v1/lessons/{lesson_id}/reschedule",
        ...     json={"new_starts_at": "2027-01-12T18:00:00Z", "reason": "Болезнь"},
        ...     headers=headers,
        ... )
    """
    return await reschedule_lesson(session, current_user, lesson_id, payload)


@router.post(
    "/lessons/{lesson_id}/cancel-by-school",
    response_model=LessonResponse,
    summary="Отмена занятия школой",
)
async def post_cancel_lesson_by_school(
    lesson_id: UUID,
    payload: LessonCancelRequest,
    current_user: User = Depends(require_auth("schedule:write", roles=LESSON_MANAGEMENT_ROLES)),
    session: AsyncSession = Depends(get_db_session),
) -> LessonResponse:
    """
    Отмечает занятие отменённым школой без сдвига тем плана.

    Args:
        lesson_id: UUID занятия.
        payload: Причина отмены.
        current_user: Администратор, директор или завуч-владелец.
        session: Асинхронная сессия SQLAlchemy.

    Returns:
        LessonResponse: Отменённое занятие.

    Raises:
        NotFoundError: Если занятие не видно пользователю.
        ForbiddenError: Если нет прав управления группой.
        ConflictError: Если занятие не запланировано.
        UnprocessableError: Если причина пустая.

    Notes:
        Тема остаётся непройденной и переносится на новое занятие; в outbox
        пишется событие `lesson.cancelled`.

    Examples:
        >>> response = client.post(
        ...     f"/api/v1/lessons/{lesson_id}/cancel-by-school",
        ...     json={"reason": "Праздник"},
        ...     headers=headers,
        ... )
    """
    return await cancel_lesson_by_school(session, current_user, lesson_id, payload)


@router.post(
    "/lessons/{lesson_id}/held",
    response_model=LessonResponse,
    summary="Проведение занятия",
)
async def post_mark_lesson_held(
    lesson_id: UUID,
    current_user: User = Depends(require_auth("schedule:write", roles=LESSON_TEACHING_ROLES)),
    session: AsyncSession = Depends(get_db_session),
) -> LessonResponse:
    """
    Отмечает занятие проведённым с проверкой строгого порядка тем.

    Args:
        lesson_id: UUID занятия.
        current_user: Преподаватель группы или управляющий сотрудник.
        session: Асинхронная сессия SQLAlchemy.

    Returns:
        LessonResponse: Проведённое занятие.

    Raises:
        NotFoundError: Если занятие не видно пользователю.
        ForbiddenError: Если нет прав на проведение.
        ConflictError: Если занятие не запланировано или тема не текущая
            (`plan_order_violation`).

    Notes:
        После проведения текущей темы открывается следующая тема плана.

    Examples:
        >>> response = client.post(f"/api/v1/lessons/{lesson_id}/held", headers=headers)
    """
    return await mark_lesson_held(session, current_user, lesson_id)


@router.put(
    "/lessons/{lesson_id}/meeting-link",
    response_model=LessonResponse,
    summary="Публикация онлайн-ссылки занятия",
)
async def put_lesson_meeting_link(
    lesson_id: UUID,
    payload: LessonMeetingLinkRequest,
    current_user: User = Depends(require_auth("schedule:write", roles=LESSON_TEACHING_ROLES)),
    session: AsyncSession = Depends(get_db_session),
) -> LessonResponse:
    """
    Публикует или изменяет онлайн-ссылку запланированного занятия.

    Args:
        lesson_id: UUID занятия.
        payload: URL видеоконференции.
        current_user: Преподаватель группы или управляющий сотрудник.
        session: Асинхронная сессия SQLAlchemy.

    Returns:
        LessonResponse: Обновлённое занятие.

    Raises:
        NotFoundError: Если занятие не видно пользователю.
        ForbiddenError: Если нет прав на изменение занятия.
        ConflictError: Если занятие не запланировано.
        InvalidUrlError: Если URL не прошёл валидацию.

    Notes:
        Фиксирует время публикации и пишет событие `lesson.meeting_link_published`.

    Examples:
        >>> response = client.put(
        ...     f"/api/v1/lessons/{lesson_id}/meeting-link",
        ...     json={"meeting_url": "https://meet.example.com/abc"},
        ...     headers=headers,
        ... )
    """
    return await publish_lesson_meeting_link(session, current_user, lesson_id, payload)


@router.get(
    "/lessons/{lesson_id}/reschedules",
    response_model=list[LessonRescheduleResponse],
    summary="История переносов занятия",
)
async def get_lesson_reschedules(
    lesson_id: UUID,
    current_user: User = Depends(require_auth("schedule:read")),
    session: AsyncSession = Depends(get_db_session),
) -> list[LessonRescheduleResponse]:
    """
    Возвращает историю переносов занятия.

    Args:
        lesson_id: UUID занятия.
        current_user: Аутентифицированный пользователь.
        session: Асинхронная сессия SQLAlchemy.

    Returns:
        list[LessonRescheduleResponse]: Записи истории в порядке создания.

    Raises:
        NotFoundError: Если занятие не видно пользователю.

    Notes:
        Календарь показывает актуальное время, журнал — всю историю.

    Examples:
        >>> response = client.get(f"/api/v1/lessons/{lesson_id}/reschedules", headers=headers)
    """
    return await list_lesson_reschedules(session, current_user, lesson_id)


@router.post(
    "/lessons/{lesson_id}/change-requests",
    response_model=LessonChangeRequestResponse,
    status_code=status.HTTP_201_CREATED,
    summary="Запрос студента на перенос занятия",
)
async def post_lesson_change_request(
    lesson_id: UUID,
    payload: LessonChangeRequestCreate,
    current_user: User = Depends(require_auth("schedule:write", roles=LESSON_CHANGE_REQUEST_ROLES)),
    session: AsyncSession = Depends(get_db_session),
) -> LessonChangeRequestResponse:
    """
    Создаёт запрос студента группы на перенос занятия.

    Args:
        lesson_id: UUID занятия.
        payload: Желаемое время и причина.
        current_user: Студент, зачисленный в группу занятия.
        session: Асинхронная сессия SQLAlchemy.

    Returns:
        LessonChangeRequestResponse: Созданный запрос в статусе `pending`.

    Raises:
        NotFoundError: Если занятие не найдено или студент не зачислен в группу.
        ConflictError: Если занятие не запланировано.
        UnprocessableError: Если желаемое время в прошлом.

    Notes:
        Расписание не меняется до решения завуча.

    Examples:
        >>> response = client.post(
        ...     f"/api/v1/lessons/{lesson_id}/change-requests",
        ...     json={"requested_starts_at": "2027-01-12T18:00:00Z", "reason": "Соревнования"},
        ...     headers=student_headers,
        ... )
    """
    return await create_lesson_change_request(session, current_user, lesson_id, payload)


@router.post(
    "/change-requests/{request_id}/decide",
    response_model=LessonChangeRequestResponse,
    summary="Решение по запросу на перенос",
)
async def post_decide_change_request(
    request_id: UUID,
    payload: LessonChangeDecisionRequest,
    current_user: User = Depends(require_auth("schedule:write", roles=LESSON_CHANGE_DECISION_ROLES)),
    session: AsyncSession = Depends(get_db_session),
) -> LessonChangeRequestResponse:
    """
    Принимает решение завуча по запросу студента на перенос.

    Args:
        request_id: UUID запроса.
        payload: Решение и комментарий.
        current_user: Администратор, директор или завуч-владелец группы.
        session: Асинхронная сессия SQLAlchemy.

    Returns:
        LessonChangeRequestResponse: Запрос с заполненным решением.

    Raises:
        NotFoundError: Если запрос не найден или группа не видима.
        ForbiddenError: Если нет прав управления группой.
        ConflictError: Если запрос уже решён или занятие не запланировано.
        UnprocessableError: Если статус решения недопустим или не указано время.

    Notes:
        При одобрении занятие переносится на запрошенное время с проверкой
        конфликтов и записью истории.

    Examples:
        >>> response = client.post(
        ...     f"/api/v1/change-requests/{request_id}/decide",
        ...     json={"status": "approved", "decision_comment": "Согласовано"},
        ...     headers=head_headers,
        ... )
    """
    return await decide_lesson_change_request(session, current_user, request_id, payload)


__all__ = ["router"]
