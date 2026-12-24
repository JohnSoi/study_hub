"""
HTTP-эндпоинты модуля catalog: курсы, планы, тарифы и профили преподавателей.
"""

from uuid import UUID

from fastapi import APIRouter, Depends, status
from sqlalchemy.ext.asyncio import AsyncSession

from app.api import require_auth
from app.core import UserRole, get_db_session
from app.modules.identity import User

from .consts import COURSE_STAFF_ROLES, COURSE_WRITE_ROLES, TARIFF_WRITE_ROLES, TEACHER_PUBLISH_ROLES
from .models import Course, CoursePlanItem, SubscriptionPlan
from .schemas import (
    CourseCreateRequest,
    CourseDetailResponse,
    CoursePlanItemCreateRequest,
    CoursePlanItemResponse,
    CoursePlanItemUpdateRequest,
    CoursePlanVersionResponse,
    CourseResponse,
    CourseUpdateRequest,
    SubscriptionPlanCreateRequest,
    SubscriptionPlanResponse,
    TeacherProfileResponse,
    TeacherProfileUpdateRequest,
)
from .services import (
    build_course_detail,
    create_course,
    create_plan_item,
    create_plan_version,
    create_subscription_plan,
    delete_plan_item,
    get_course_or_404,
    get_course_plan_items,
    get_teacher_profile_response,
    list_courses,
    list_subscription_plans,
    set_teacher_profile_publication,
    update_course,
    update_plan_item,
    update_teacher_profile,
)

courses_router: APIRouter = APIRouter(prefix="/courses", tags=["courses"])
plan_items_router: APIRouter = APIRouter(prefix="/plan-items", tags=["courses"])
teachers_router: APIRouter = APIRouter(prefix="/teachers", tags=["teachers"])
router: APIRouter = APIRouter()


@courses_router.get("", response_model=list[CourseResponse], summary="Список курсов")
async def get_courses(
    _current_user: User = Depends(require_auth("courses:read", roles=COURSE_STAFF_ROLES)),
    session: AsyncSession = Depends(get_db_session),
) -> list[Course]:
    """
    Возвращает список курсов для сотрудников.

    Args:
        _current_user: Аутентифицированный сотрудник.
        session: Асинхронная сессия SQLAlchemy.

    Returns:
        list[Course]: Курсы каталога.

    Notes:
        Доступно сотрудникам; публичный каталог использует отдельные эндпоинты `/public/*`.

    Examples:
        >>> response = client.get("/api/v1/courses", headers=headers)
    """
    return await list_courses(session)


@courses_router.post(
    "",
    response_model=CourseDetailResponse,
    status_code=status.HTTP_201_CREATED,
    summary="Создание курса",
)
async def post_course(
    payload: CourseCreateRequest,
    current_user: User = Depends(require_auth("courses:write", roles=COURSE_WRITE_ROLES)),
    session: AsyncSession = Depends(get_db_session),
) -> CourseDetailResponse:
    """
    Создаёт новый курс.

    Args:
        payload: Данные нового курса.
        current_user: Администратор, директор или завуч.
        session: Асинхронная сессия SQLAlchemy.

    Returns:
        CourseDetailResponse: Созданный курс с планом и переводами.

    Raises:
        ForbiddenError: Если роль не позволяет создавать курсы.
        ConflictError: Если slug уже занят.

    Notes:
        При отсутствии slug генерируется из названия с транслитерацией.

    Examples:
        >>> response = client.post("/api/v1/courses", json={...}, headers=headers)
    """
    return await create_course(session, current_user, payload)


@courses_router.get("/{course_id}", response_model=CourseDetailResponse, summary="Получение курса")
async def get_course(
    course_id: UUID,
    _current_user: User = Depends(require_auth("courses:read", roles=COURSE_STAFF_ROLES)),
    session: AsyncSession = Depends(get_db_session),
) -> CourseDetailResponse:
    """
    Возвращает курс с переводами и темами плана.

    Args:
        course_id: UUID курса.
        _current_user: Аутентифицированный сотрудник.
        session: Асинхронная сессия SQLAlchemy.

    Returns:
        CourseDetailResponse: Детальное представление курса.

    Raises:
        NotFoundError: Если курс не найден.

    Notes:
        Темы плана отдаются в строгом порядке `position`.

    Examples:
        >>> response = client.get(f"/api/v1/courses/{course_id}", headers=headers)
    """
    course: Course = await get_course_or_404(session, course_id)

    return await build_course_detail(session, course)


@courses_router.patch("/{course_id}", response_model=CourseDetailResponse, summary="Изменение курса")
async def patch_course(
    course_id: UUID,
    payload: CourseUpdateRequest,
    current_user: User = Depends(require_auth("courses:write", roles=COURSE_WRITE_ROLES)),
    session: AsyncSession = Depends(get_db_session),
) -> CourseDetailResponse:
    """
    Частично обновляет курс.

    Args:
        course_id: UUID курса.
        payload: Изменяемые поля курса.
        current_user: Администратор, директор или завуч-владелец.
        session: Асинхронная сессия SQLAlchemy.

    Returns:
        CourseDetailResponse: Обновлённый курс.

    Raises:
        NotFoundError: Если курс не найден.
        ForbiddenError: Если нет права изменять курс.
        ConflictError: Если новый slug занят.

    Notes:
        Изменение курса инвалидирует кэш публичного каталога.

    Examples:
        >>> response = client.patch(f"/api/v1/courses/{course_id}", json={...}, headers=headers)
    """
    course: Course = await get_course_or_404(session, course_id)

    return await update_course(session, current_user, course, payload)


@courses_router.get(
    "/{course_id}/plan-items",
    response_model=list[CoursePlanItemResponse],
    summary="Темы плана курса",
)
async def get_plan_items(
    course_id: UUID,
    _current_user: User = Depends(require_auth("courses:read", roles=COURSE_STAFF_ROLES)),
    session: AsyncSession = Depends(get_db_session),
) -> list[CoursePlanItem]:
    """
    Возвращает темы плана курса в строгом порядке.

    Args:
        course_id: UUID курса.
        _current_user: Аутентифицированный сотрудник.
        session: Асинхронная сессия SQLAlchemy.

    Returns:
        list[CoursePlanItem]: Темы плана.

    Raises:
        NotFoundError: Если курс не найден.

    Notes:
        Позиции идут 1..N без пропусков.

    Examples:
        >>> response = client.get(f"/api/v1/courses/{course_id}/plan-items", headers=headers)
    """
    await get_course_or_404(session, course_id)

    return await get_course_plan_items(session, course_id)


@courses_router.post(
    "/{course_id}/plan-items",
    response_model=CoursePlanItemResponse,
    status_code=status.HTTP_201_CREATED,
    summary="Добавление темы плана",
)
async def post_plan_item(
    course_id: UUID,
    payload: CoursePlanItemCreateRequest,
    current_user: User = Depends(require_auth("courses:write", roles=COURSE_WRITE_ROLES)),
    session: AsyncSession = Depends(get_db_session),
) -> CoursePlanItemResponse:
    """
    Добавляет тему в план курса.

    Args:
        course_id: UUID курса.
        payload: Данные новой темы.
        current_user: Администратор, директор или завуч-владелец.
        session: Асинхронная сессия SQLAlchemy.

    Returns:
        CoursePlanItemResponse: Созданная тема.

    Raises:
        UnprocessableError: При пропуске позиции.
        ConflictError: Если позиция уже занята.

    Notes:
        Без позиции тема добавляется в конец плана.

    Examples:
        >>> response = client.post(f"/api/v1/courses/{course_id}/plan-items", json={...}, headers=headers)
    """
    return await create_plan_item(session, current_user, course_id, payload)


@plan_items_router.patch(
    "/{item_id}",
    response_model=CoursePlanItemResponse,
    summary="Изменение темы плана",
)
async def patch_plan_item(
    item_id: UUID,
    payload: CoursePlanItemUpdateRequest,
    current_user: User = Depends(require_auth("courses:write", roles=COURSE_WRITE_ROLES)),
    session: AsyncSession = Depends(get_db_session),
) -> CoursePlanItemResponse:
    """
    Изменяет тему плана курса и при необходимости её позицию.

    Args:
        item_id: UUID темы плана.
        payload: Изменяемые поля темы.
        current_user: Администратор, директор или завуч-владелец.
        session: Асинхронная сессия SQLAlchemy.

    Returns:
        CoursePlanItemResponse: Обновлённая тема.

    Raises:
        NotFoundError: Если тема не найдена.
        ForbiddenError: Если нет прав изменять курс.

    Notes:
        При смене позиции остальные темы сдвигаются, сохраняя порядок 1..N.

    Examples:
        >>> response = client.patch(f"/api/v1/plan-items/{item_id}", json={...}, headers=headers)
    """
    return await update_plan_item(session, current_user, item_id, payload)


@plan_items_router.delete(
    "/{item_id}",
    status_code=status.HTTP_204_NO_CONTENT,
    summary="Удаление темы плана",
)
async def remove_plan_item(
    item_id: UUID,
    current_user: User = Depends(require_auth("courses:write", roles=COURSE_WRITE_ROLES)),
    session: AsyncSession = Depends(get_db_session),
) -> None:
    """
    Удаляет тему плана и перенумеровывает оставшиеся.

    Args:
        item_id: UUID темы плана.
        current_user: Администратор, директор или завуч-владелец.
        session: Асинхронная сессия SQLAlchemy.

    Raises:
        NotFoundError: Если тема не найдена.
        ForbiddenError: Если нет прав изменять курс.

    Notes:
        После удаления позиции тем остаются непрерывными 1..N.

    Examples:
        >>> response = client.delete(f"/api/v1/plan-items/{item_id}", headers=headers)
    """
    await delete_plan_item(session, current_user, item_id)


@courses_router.post(
    "/{course_id}/plan-versions",
    response_model=CoursePlanVersionResponse,
    status_code=status.HTTP_201_CREATED,
    summary="Публикация версии плана",
)
async def post_plan_version(
    course_id: UUID,
    current_user: User = Depends(require_auth("courses:write", roles=COURSE_WRITE_ROLES)),
    session: AsyncSession = Depends(get_db_session),
) -> CoursePlanVersionResponse:
    """
    Создаёт новую версию плана курса со снимком тем.

    Args:
        course_id: UUID курса.
        current_user: Администратор, директор или завуч-владелец.
        session: Асинхронная сессия SQLAlchemy.

    Returns:
        CoursePlanVersionResponse: Созданная версия плана.

    Raises:
        NotFoundError: Если курс не найден.
        ForbiddenError: Если нет прав изменять курс.

    Notes:
        Активные группы сохраняют версию плана, зафиксированную при старте.

    Examples:
        >>> response = client.post(f"/api/v1/courses/{course_id}/plan-versions", headers=headers)
    """
    return await create_plan_version(session, current_user, course_id)


@courses_router.get(
    "/{course_id}/subscription-plans",
    response_model=list[SubscriptionPlanResponse],
    summary="Тарифы курса",
)
async def get_subscription_plans(
    course_id: UUID,
    current_user: User = Depends(require_auth("courses:read", roles=COURSE_STAFF_ROLES)),
    session: AsyncSession = Depends(get_db_session),
) -> list[SubscriptionPlan]:
    """
    Возвращает тарифы курса в видимых филиалах.

    Args:
        course_id: UUID курса.
        current_user: Аутентифицированный сотрудник.
        session: Асинхронная сессия SQLAlchemy.

    Returns:
        list[SubscriptionPlan]: Тарифы курса.

    Raises:
        NotFoundError: Если курс не найден.

    Notes:
        Фильтрация выполняется по доступным пользователю филиалам.

    Examples:
        >>> response = client.get(f"/api/v1/courses/{course_id}/subscription-plans", headers=headers)
    """
    return await list_subscription_plans(session, current_user, course_id)


@courses_router.post(
    "/{course_id}/subscription-plans",
    response_model=SubscriptionPlanResponse,
    status_code=status.HTTP_201_CREATED,
    summary="Создание тарифа курса",
)
async def post_subscription_plan(
    course_id: UUID,
    payload: SubscriptionPlanCreateRequest,
    current_user: User = Depends(require_auth("courses:write", roles=TARIFF_WRITE_ROLES)),
    session: AsyncSession = Depends(get_db_session),
) -> SubscriptionPlan:
    """
    Создаёт тариф курса для филиала.

    Args:
        course_id: UUID курса.
        payload: Параметры тарифа и UUID филиала.
        current_user: Администратор или директор филиала.
        session: Асинхронная сессия SQLAlchemy.

    Returns:
        SubscriptionPlan: Созданный тариф.

    Raises:
        NotFoundError: Если курс или филиал не найдены.
        ForbiddenError: Если нет уровня `manage` в филиале.
        ConflictError: Если филиал закрыт.

    Notes:
        Валюта тарифа берётся из филиала.

    Examples:
        >>> response = client.post(f"/api/v1/courses/{course_id}/subscription-plans", json={...}, headers=headers)
    """
    return await create_subscription_plan(session, current_user, course_id, payload)


@teachers_router.get(
    "/{teacher_id}/profile",
    response_model=TeacherProfileResponse,
    summary="Профиль преподавателя",
)
async def get_teacher_profile(
    teacher_id: UUID,
    _current_user: User = Depends(require_auth("teachers:read", roles=COURSE_STAFF_ROLES)),
    session: AsyncSession = Depends(get_db_session),
) -> TeacherProfileResponse:
    """
    Возвращает профиль преподавателя.

    Args:
        teacher_id: UUID преподавателя.
        _current_user: Аутентифицированный сотрудник.
        session: Асинхронная сессия SQLAlchemy.

    Returns:
        TeacherProfileResponse: Профиль преподавателя.

    Raises:
        NotFoundError: Если профиль не создан.

    Notes:
        Флаг публичности изменяется только через publish/unpublish.

    Examples:
        >>> response = client.get(f"/api/v1/teachers/{teacher_id}/profile", headers=headers)
    """
    return await get_teacher_profile_response(session, teacher_id)


@teachers_router.patch(
    "/{teacher_id}/profile",
    response_model=TeacherProfileResponse,
    summary="Редактирование профиля преподавателя",
)
async def patch_teacher_profile(
    teacher_id: UUID,
    payload: TeacherProfileUpdateRequest,
    current_user: User = Depends(require_auth("teachers:profile", roles=frozenset({UserRole.TEACHER}))),
    session: AsyncSession = Depends(get_db_session),
) -> TeacherProfileResponse:
    """
    Создаёт или обновляет собственный профиль преподавателя.

    Args:
        teacher_id: UUID преподавателя.
        payload: Изменяемые поля профиля.
        current_user: Преподаватель (должен совпадать с `teacher_id`).
        session: Асинхронная сессия SQLAlchemy.

    Returns:
        TeacherProfileResponse: Обновлённый профиль.

    Raises:
        ForbiddenError: Если преподаватель редактирует чужой профиль.
        UnprocessableError: Если пользователь не преподаватель или не указано имя.

    Notes:
        Поле `is_public` в запросе запрещено; публикация выполняется отдельно.

    Examples:
        >>> response = client.patch(f"/api/v1/teachers/{teacher_id}/profile", json={...}, headers=headers)
    """
    return await update_teacher_profile(session, current_user, teacher_id, payload)


@teachers_router.post(
    "/{teacher_id}/profile/publish",
    response_model=TeacherProfileResponse,
    summary="Публикация профиля преподавателя",
)
async def publish_teacher_profile(
    teacher_id: UUID,
    current_user: User = Depends(require_auth("teachers:publish", roles=TEACHER_PUBLISH_ROLES)),
    session: AsyncSession = Depends(get_db_session),
) -> TeacherProfileResponse:
    """
    Публикует профиль преподавателя в каталоге.

    Args:
        teacher_id: UUID преподавателя.
        current_user: Администратор, директор или завуч.
        session: Асинхронная сессия SQLAlchemy.

    Returns:
        TeacherProfileResponse: Опубликованный профиль.

    Raises:
        ForbiddenError: Если роль актора не может публиковать профили (например, преподаватель).
        NotFoundError: Если профиль не найден.

    Notes:
        Фиксирует `published_by` и `published_at`; инвалидирует кэш каталога.

    Examples:
        >>> response = client.post(f"/api/v1/teachers/{teacher_id}/profile/publish", headers=headers)
    """
    return await set_teacher_profile_publication(session, current_user, teacher_id, publish=True)


@teachers_router.post(
    "/{teacher_id}/profile/unpublish",
    response_model=TeacherProfileResponse,
    summary="Скрытие профиля преподавателя",
)
async def unpublish_teacher_profile(
    teacher_id: UUID,
    current_user: User = Depends(require_auth("teachers:publish", roles=TEACHER_PUBLISH_ROLES)),
    session: AsyncSession = Depends(get_db_session),
) -> TeacherProfileResponse:
    """
    Скрывает профиль преподавателя из публичного каталога.

    Args:
        teacher_id: UUID преподавателя.
        current_user: Администратор, директор или завуч.
        session: Асинхронная сессия SQLAlchemy.

    Returns:
        TeacherProfileResponse: Скрытый профиль.

    Raises:
        ForbiddenError: Если роль актора не может управлять публикацией.
        NotFoundError: Если профиль не найден.

    Notes:
        Инвалидирует кэш публичного каталога.

    Examples:
        >>> response = client.post(f"/api/v1/teachers/{teacher_id}/profile/unpublish", headers=headers)
    """
    return await set_teacher_profile_publication(session, current_user, teacher_id, publish=False)


router.include_router(courses_router)
router.include_router(plan_items_router)
router.include_router(teachers_router)

__all__ = [
    "courses_router",
    "plan_items_router",
    "router",
    "teachers_router",
]
