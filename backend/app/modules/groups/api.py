"""
HTTP-эндпоинты модуля groups: группы, расписание, преподаватели, зачисление и переводы.
"""

from uuid import UUID

from fastapi import APIRouter, Depends, status
from sqlalchemy.ext.asyncio import AsyncSession

from app.api import require_auth
from app.core import get_db_session
from app.modules.identity import User

from .consts import (
    ENROLLMENT_MANAGEMENT_ROLES,
    GROUP_ACADEMIC_HEAD_ROLES,
    GROUP_MANAGEMENT_ROLES,
    GROUP_READ_ROLES,
)
from .models import Group
from .schemas import (
    AcademicHeadUpdateRequest,
    GroupCreateRequest,
    GroupEnrollRequest,
    GroupResponse,
    GroupScheduleSlotResponse,
    GroupScheduleSlotsReplaceRequest,
    GroupStatusChangeRequest,
    GroupStudentResponse,
    GroupTeacherAssignRequest,
    GroupTeacherResponse,
    GroupTransferRequest,
    GroupUpdateRequest,
    RateCoefficientUpdateRequest,
)
from .services import (
    assign_group_teacher,
    build_group_response,
    change_group_status,
    create_group,
    drop_student_from_group,
    enroll_student_in_group,
    get_manageable_group,
    get_visible_group,
    list_group_students,
    list_groups_for_actor,
    replace_schedule_slots,
    set_group_academic_head,
    transfer_student_between_groups,
    unassign_group_teacher,
    update_group,
    update_group_rate_coefficient,
)

router: APIRouter = APIRouter(prefix="/groups", tags=["groups"])


@router.get("", response_model=list[GroupResponse], summary="Список групп")
async def get_groups(
    current_user: User = Depends(require_auth("groups:read", roles=GROUP_READ_ROLES)),
    session: AsyncSession = Depends(get_db_session),
) -> list[GroupResponse]:
    """
    Возвращает группы, видимые текущему пользователю.

    Args:
        current_user: Аутентифицированный сотрудник.
        session: Асинхронная сессия SQLAlchemy.

    Returns:
        list[GroupResponse]: Видимые группы с расписанием и преподавателями.

    Notes:
        Видимость зависит от роли: админ — все, завуч — свои, преподаватель —
        группы с активным назначением, директор/менеджер — видимые филиалы.

    Examples:
        >>> response = client.get("/api/v1/groups", headers=headers)
    """
    groups: list[Group] = await list_groups_for_actor(session, current_user)
    return [await build_group_response(session, group) for group in groups]


@router.post(
    "",
    response_model=GroupResponse,
    status_code=status.HTTP_201_CREATED,
    summary="Создание группы",
)
async def post_group(
    payload: GroupCreateRequest,
    current_user: User = Depends(require_auth("groups:write", roles=GROUP_MANAGEMENT_ROLES)),
    session: AsyncSession = Depends(get_db_session),
) -> GroupResponse:
    """
    Создаёт новую группу в статусе `draft`.

    Args:
        payload: Параметры новой группы.
        current_user: Администратор, директор или завуч.
        session: Асинхронная сессия SQLAlchemy.

    Returns:
        GroupResponse: Созданная группа.

    Raises:
        ConflictError: Если филиал закрыт.
        UnprocessableError: Если онлайн-курс в офлайн-филиале или неверный завуч.

    Notes:
        Требуется `manage`-доступ к филиалу; для онлайн-курса — онлайн-филиал.

    Examples:
        >>> response = client.post("/api/v1/groups", json={...}, headers=headers)
    """
    return await create_group(session, current_user, payload)


@router.get("/{group_id}", response_model=GroupResponse, summary="Получение группы")
async def get_group(
    group_id: UUID,
    current_user: User = Depends(require_auth("groups:read", roles=GROUP_READ_ROLES)),
    session: AsyncSession = Depends(get_db_session),
) -> GroupResponse:
    """
    Возвращает группу по UUID, если она видима пользователю.

    Args:
        group_id: UUID группы.
        current_user: Аутентифицированный сотрудник.
        session: Асинхронная сессия SQLAlchemy.

    Returns:
        GroupResponse: Группа с расписанием и преподавателями.

    Raises:
        NotFoundError: Если группа не существует или не видима пользователю.

    Notes:
        Чужая группа скрывается за `404`.

    Examples:
        >>> response = client.get(f"/api/v1/groups/{group_id}", headers=headers)
    """
    group: Group = await get_visible_group(session, current_user, group_id)
    return await build_group_response(session, group)


@router.patch("/{group_id}", response_model=GroupResponse, summary="Изменение группы")
async def patch_group(
    group_id: UUID,
    payload: GroupUpdateRequest,
    current_user: User = Depends(require_auth("groups:write", roles=GROUP_MANAGEMENT_ROLES)),
    session: AsyncSession = Depends(get_db_session),
) -> GroupResponse:
    """
    Частично обновляет группу.

    Args:
        group_id: UUID группы.
        payload: Изменяемые поля группы.
        current_user: Администратор, директор или завуч-владелец.
        session: Асинхронная сессия SQLAlchemy.

    Returns:
        GroupResponse: Обновлённая группа.

    Raises:
        NotFoundError: Если группа не видима пользователю.
        ForbiddenError: Если нет `manage`-доступа к филиалу.
        ConflictError: При уменьшении вместимости ниже числа студентов.

    Notes:
        Публичность группы возможна только в статусе `recruiting` и при
        публичных курсе и открытом публичном филиале.

    Examples:
        >>> response = client.patch(f"/api/v1/groups/{group_id}", json={...}, headers=headers)
    """
    group: Group = await get_manageable_group(session, current_user, group_id)
    return await update_group(session, current_user, group, payload)


@router.post("/{group_id}/status", response_model=GroupResponse, summary="Смена статуса группы")
async def post_group_status(
    group_id: UUID,
    payload: GroupStatusChangeRequest,
    current_user: User = Depends(require_auth("groups:write", roles=GROUP_MANAGEMENT_ROLES)),
    session: AsyncSession = Depends(get_db_session),
) -> GroupResponse:
    """
    Переводит группу в новый статус согласно матрице переходов.

    Args:
        group_id: UUID группы.
        payload: Целевой статус и причина отмены.
        current_user: Администратор, директор или завуч-владелец.
        session: Асинхронная сессия SQLAlchemy.

    Returns:
        GroupResponse: Обновлённая группа.

    Raises:
        ConflictError: При недопустимом переходе, отсутствии преподавателя/плана
            или попытке отменить активную группу с проведёнными занятиями.

    Notes:
        Переход `recruiting → active` требует преподавателя и непустого плана курса.

    Examples:
        >>> response = client.post(f"/api/v1/groups/{group_id}/status", json={"status": "recruiting"}, headers=headers)
    """
    group: Group = await get_manageable_group(session, current_user, group_id)
    return await change_group_status(session, current_user, group, payload)


@router.put(
    "/{group_id}/schedule-slots",
    response_model=list[GroupScheduleSlotResponse],
    summary="Шаблон расписания группы",
)
async def put_group_schedule_slots(
    group_id: UUID,
    payload: GroupScheduleSlotsReplaceRequest,
    current_user: User = Depends(require_auth("groups:write", roles=GROUP_MANAGEMENT_ROLES)),
    session: AsyncSession = Depends(get_db_session),
) -> list[GroupScheduleSlotResponse]:
    """
    Заменяет шаблон расписания группы.

    Args:
        group_id: UUID группы.
        payload: Новый список слотов.
        current_user: Администратор, директор или завуч-владелец.
        session: Асинхронная сессия SQLAlchemy.

    Returns:
        list[GroupScheduleSlotResponse]: Новый шаблон расписания.

    Raises:
        UnprocessableError: Если время вне `allowed_start_times`, онлайн-курс
            получил офлайн-слот или URL некорректен.

    Notes:
        Длительность по умолчанию берётся из курса.

    Examples:
        >>> response = client.put(f"/api/v1/groups/{group_id}/schedule-slots", json={"slots": [...]}, headers=headers)
    """
    group: Group = await get_manageable_group(session, current_user, group_id)
    return await replace_schedule_slots(session, current_user, group, payload)


@router.post(
    "/{group_id}/teachers",
    response_model=GroupTeacherResponse,
    status_code=status.HTTP_201_CREATED,
    summary="Назначение преподавателя на группу",
)
async def post_group_teacher(
    group_id: UUID,
    payload: GroupTeacherAssignRequest,
    current_user: User = Depends(require_auth("groups:write", roles=GROUP_MANAGEMENT_ROLES)),
    session: AsyncSession = Depends(get_db_session),
) -> GroupTeacherResponse:
    """
    Назначает преподавателя на группу.

    Args:
        group_id: UUID группы.
        payload: Преподаватель и признак основного.
        current_user: Администратор, директор или завуч-владелец.
        session: Асинхронная сессия SQLAlchemy.

    Returns:
        GroupTeacherResponse: Созданное назначение.

    Raises:
        ConflictError: Если филиал закрыт или преподаватель уже назначен.
        UnprocessableError: Если пользователь не преподаватель или без доступа к филиалу.

    Notes:
        Первый преподаватель автоматически становится основным; новый основной
        снимает признак основного у прежнего.

    Examples:
        >>> response = client.post(f"/api/v1/groups/{group_id}/teachers", json={...}, headers=headers)
    """
    group: Group = await get_manageable_group(session, current_user, group_id)
    return await assign_group_teacher(session, current_user, group, payload)


@router.delete(
    "/{group_id}/teachers/{teacher_id}",
    status_code=status.HTTP_204_NO_CONTENT,
    summary="Снятие преподавателя с группы",
)
async def delete_group_teacher(
    group_id: UUID,
    teacher_id: UUID,
    current_user: User = Depends(require_auth("groups:write", roles=GROUP_MANAGEMENT_ROLES)),
    session: AsyncSession = Depends(get_db_session),
) -> None:
    """
    Снимает активное назначение преподавателя с группы.

    Args:
        group_id: UUID группы.
        teacher_id: UUID преподавателя.
        current_user: Администратор, директор или завуч-владелец.
        session: Асинхронная сессия SQLAlchemy.

    Raises:
        NotFoundError: Если активное назначение не найдено.

    Notes:
        История назначения сохраняется через `unassigned_at`.

    Examples:
        >>> response = client.delete(f"/api/v1/groups/{group_id}/teachers/{teacher_id}", headers=headers)
    """
    group: Group = await get_manageable_group(session, current_user, group_id)
    await unassign_group_teacher(session, current_user, group, teacher_id)


@router.put(
    "/{group_id}/academic-head",
    response_model=GroupResponse,
    summary="Назначение завуча группы",
)
async def put_group_academic_head(
    group_id: UUID,
    payload: AcademicHeadUpdateRequest,
    current_user: User = Depends(require_auth("groups:academic_head", roles=GROUP_ACADEMIC_HEAD_ROLES)),
    session: AsyncSession = Depends(get_db_session),
) -> GroupResponse:
    """
    Назначает или снимает завуча группы.

    Args:
        group_id: UUID группы.
        payload: UUID завуча или `null`.
        current_user: Администратор или директор.
        session: Асинхронная сессия SQLAlchemy.

    Returns:
        GroupResponse: Обновлённая группа.

    Raises:
        ForbiddenError: Если роль не позволяет назначать завуча.
        UnprocessableError: Если пользователь не имеет роли `academic_head`.

    Notes:
        Назначать завуча может только администратор или директор филиала.

    Examples:
        >>> response = client.put(
        ...     f"/api/v1/groups/{group_id}/academic-head",
        ...     json={"academic_head_id": "..."},
        ...     headers=headers,
        ... )
    """
    group: Group = await get_manageable_group(session, current_user, group_id)
    return await set_group_academic_head(session, current_user, group, payload)


@router.patch(
    "/{group_id}/rate-coefficient",
    response_model=GroupResponse,
    summary="Коэффициент ставки преподавателя группы",
)
async def patch_group_rate_coefficient(
    group_id: UUID,
    payload: RateCoefficientUpdateRequest,
    current_user: User = Depends(require_auth("groups:write", roles=GROUP_MANAGEMENT_ROLES)),
    session: AsyncSession = Depends(get_db_session),
) -> GroupResponse:
    """
    Изменяет коэффициент ставки преподавателя группы.

    Args:
        group_id: UUID группы.
        payload: Новый коэффициент.
        current_user: Администратор, директор или завуч-владелец.
        session: Асинхронная сессия SQLAlchemy.

    Returns:
        GroupResponse: Обновлённая группа.

    Notes:
        Коэффициент действует только для ещё не начисленных занятий.

    Examples:
        >>> response = client.patch(
        ...     f"/api/v1/groups/{group_id}/rate-coefficient",
        ...     json={"rate_coefficient": "0.70"},
        ...     headers=headers,
        ... )
    """
    group: Group = await get_manageable_group(session, current_user, group_id)
    return await update_group_rate_coefficient(session, current_user, group, payload)


@router.get(
    "/{group_id}/students",
    response_model=list[GroupStudentResponse],
    summary="Студенты группы",
)
async def get_group_students(
    group_id: UUID,
    current_user: User = Depends(require_auth("groups:read", roles=GROUP_READ_ROLES)),
    session: AsyncSession = Depends(get_db_session),
) -> list[GroupStudentResponse]:
    """
    Возвращает записи студентов группы с историей статусов.

    Args:
        group_id: UUID группы.
        current_user: Аутентифицированный сотрудник.
        session: Асинхронная сессия SQLAlchemy.

    Returns:
        list[GroupStudentResponse]: Записи студентов группы.

    Raises:
        NotFoundError: Если группа не видима пользователю.

    Notes:
        Включает переведённых и исключённых студентов.

    Examples:
        >>> response = client.get(f"/api/v1/groups/{group_id}/students", headers=headers)
    """
    group: Group = await get_visible_group(session, current_user, group_id)
    return await list_group_students(session, group)


@router.post(
    "/{group_id}/students",
    response_model=GroupStudentResponse,
    status_code=status.HTTP_201_CREATED,
    summary="Зачисление студента в группу",
)
async def post_group_student(
    group_id: UUID,
    payload: GroupEnrollRequest,
    current_user: User = Depends(require_auth("groups:write", roles=ENROLLMENT_MANAGEMENT_ROLES)),
    session: AsyncSession = Depends(get_db_session),
) -> GroupStudentResponse:
    """
    Зачисляет студента в группу, открытую для набора.

    Args:
        group_id: UUID группы.
        payload: UUID студента.
        current_user: Администратор, директор или завуч-владелец.
        session: Асинхронная сессия SQLAlchemy.

    Returns:
        GroupStudentResponse: Созданная активная запись.

    Raises:
        ConflictError: Если филиал закрыт, группа не в наборе, мест нет,
            или студент уже активен в другом филиале/курсе.
        UnprocessableError: Если пользователь не активный студент.

    Notes:
        Студент может быть активен только в одном филиале одновременно.

    Examples:
        >>> response = client.post(f"/api/v1/groups/{group_id}/students", json={"student_id": "..."}, headers=headers)
    """
    group: Group = await get_manageable_group(session, current_user, group_id)
    return await enroll_student_in_group(session, current_user, group, payload)


@router.post(
    "/{group_id}/students/{student_id}/transfer",
    response_model=GroupStudentResponse,
    summary="Перевод студента в другой филиал",
)
async def post_transfer_student(
    group_id: UUID,
    student_id: UUID,
    payload: GroupTransferRequest,
    current_user: User = Depends(require_auth("groups:write", roles=ENROLLMENT_MANAGEMENT_ROLES)),
    session: AsyncSession = Depends(get_db_session),
) -> GroupStudentResponse:
    """
    Переводит студента в группу другого филиала того же курса.

    Args:
        group_id: UUID исходной группы.
        student_id: UUID студента.
        payload: UUID целевой группы.
        current_user: Администратор, директор или завуч-владелец.
        session: Асинхронная сессия SQLAlchemy.

    Returns:
        GroupStudentResponse: Новая активная запись в целевой группе.

    Raises:
        NotFoundError: Если активная запись или целевая группа не найдены.
        ConflictError: Если филиал закрыт, курс/филиал не совпадают,
            целевая группа неактивна или заполнена.

    Notes:
        Исходная запись получает статус `transferred`; история и абонемент
        сохраняются; обе операции выполняются в одной транзакции.

    Examples:
        >>> response = client.post(
        ...     f"/api/v1/groups/{group_id}/students/{student_id}/transfer",
        ...     json={...},
        ...     headers=headers,
        ... )
    """
    group: Group = await get_manageable_group(session, current_user, group_id)
    return await transfer_student_between_groups(session, current_user, group, student_id, payload)


@router.post(
    "/{group_id}/students/{student_id}/drop",
    response_model=GroupStudentResponse,
    summary="Исключение студента из группы",
)
async def post_drop_student(
    group_id: UUID,
    student_id: UUID,
    current_user: User = Depends(require_auth("groups:write", roles=ENROLLMENT_MANAGEMENT_ROLES)),
    session: AsyncSession = Depends(get_db_session),
) -> GroupStudentResponse:
    """
    Исключает студента из группы.

    Args:
        group_id: UUID группы.
        student_id: UUID студента.
        current_user: Администратор, директор или завуч-владелец.
        session: Асинхронная сессия SQLAlchemy.

    Returns:
        GroupStudentResponse: Запись со статусом `dropped`.

    Raises:
        NotFoundError: Если активная запись студента не найдена.

    Notes:
        Запись сохраняется в истории с `dropped` и `left_at`.

    Examples:
        >>> response = client.post(f"/api/v1/groups/{group_id}/students/{student_id}/drop", headers=headers)
    """
    group: Group = await get_manageable_group(session, current_user, group_id)
    return await drop_student_from_group(session, current_user, group, student_id)


__all__ = ["router"]
