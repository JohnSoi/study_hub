"""
Сервисы публичного модуля: каталог, ближайшие наборы, преподаватели, филиалы и заявки.
"""

from datetime import date, datetime
from uuid import UUID
from zoneinfo import ZoneInfo

from sqlalchemy import select
from sqlalchemy.ext.asyncio import AsyncSession

from app.core import ConflictError, NotFoundError, UnprocessableError
from app.modules.catalog import (
    Course,
    CoursePlanItem,
    CourseTranslation,
    SubscriptionPlan,
    TeacherProfile,
    get_course_plan_items,
    get_course_translations,
    get_public_course_by_id,
    get_public_course_by_slug,
    get_public_teacher_profile,
    get_public_teacher_profiles_by_ids,
    list_active_course_subscription_plans,
    list_public_courses,
    list_public_teacher_profiles,
)
from app.modules.crm import Lead, LeadStatus, create_site_lead
from app.modules.feedback import (
    ReviewCreateRequest,
    create_course_review,
    list_approved_public_reviews,
    public_review_author_name,
)
from app.modules.groups import (
    PublicRecruitingGroupRef,
    get_public_course_teacher_ids,
    list_public_group_teacher_refs,
    list_public_recruiting_groups,
)
from app.modules.identity import User
from app.modules.organization import (
    Branch,
    get_branch_by_id,
    is_branch_closed,
    list_public_branches,
)

from .schemas import (
    PublicBranchResponse,
    PublicCourseCard,
    PublicCourseDetailResponse,
    PublicLeadCreatedResponse,
    PublicLeadCreateRequest,
    PublicPlanItem,
    PublicPrice,
    PublicReviewCreatedResponse,
    PublicReviewCreateRequest,
    PublicReviewResponse,
    PublicScheduleSlot,
    PublicTeacherResponse,
    PublicTeacherShort,
    PublicUpcomingGroupResponse,
)
from .utils import (
    build_public_course_card,
    read_cached_list,
    read_cached_model,
    write_cached_list,
    write_cached_model,
)


async def get_public_branches(session: AsyncSession) -> list[PublicBranchResponse]:
    """
    Возвращает публичные открытые филиалы с кэшированием.

    Args:
        session: Асинхронная сессия SQLAlchemy.

    Returns:
        list[PublicBranchResponse]: Публичные филиалы без контактов.

    Notes:
        Кэш инвалидируется изменением версии `catalog:public:version`.

    Examples:
        >>> branches = await get_public_branches(session)
    """
    cache_name: str = "branches"
    cached: list[PublicBranchResponse] | None = await read_cached_list(cache_name, PublicBranchResponse)

    if cached is not None:
        return cached

    branches: list[Branch] = await list_public_branches(session)
    items: list[PublicBranchResponse] = [
        PublicBranchResponse(
            id=branch.id,
            name=branch.name,
            city=branch.city,
            address=branch.address,
            timezone=branch.timezone,
            is_online=branch.is_online,
        )
        for branch in branches
    ]
    await write_cached_list(cache_name, items)

    return items


async def get_public_courses(session: AsyncSession, locale: str = "ru") -> list[PublicCourseCard]:
    """
    Возвращает публичный каталог курсов с кэшированием.

    Args:
        session: Асинхронная сессия SQLAlchemy.
        locale: Локаль переводимых полей.

    Returns:
        list[PublicCourseCard]: Карточки опубликованных публичных курсов.

    Notes:
        Кэш зависит от локали и версии каталога.

    Examples:
        >>> courses = await get_public_courses(session, "ru")
    """
    cache_name: str = f"courses:{locale}"
    cached: list[PublicCourseCard] | None = await read_cached_list(cache_name, PublicCourseCard)

    if cached is not None:
        return cached

    courses: list[Course] = await list_public_courses(session)
    items: list[PublicCourseCard] = []

    for course in courses:
        translations: list[CourseTranslation] = await get_course_translations(session, course.id)
        items.append(build_public_course_card(course, translations, locale))

    await write_cached_list(cache_name, items)

    return items


async def get_public_course_detail(
    session: AsyncSession,
    slug: str,
    locale: str = "ru",
) -> PublicCourseDetailResponse:
    """
    Возвращает детальную публичную карточку курса по slug.

    Args:
        session: Асинхронная сессия SQLAlchemy.
        slug: Slug курса.
        locale: Локаль переводимых полей.

    Returns:
        PublicCourseDetailResponse: Курс с планом, ценами и преподавателями.

    Raises:
        NotFoundError: Если публичный курс не найден.

    Notes:
        В ответ попадают только активные тарифы публичных открытых филиалов
        и опубликованные профили преподавателей.

    Examples:
        >>> detail = await get_public_course_detail(session, "english-b1", "ru")
    """
    cache_name: str = f"course:{locale}:{slug.lower()}"
    cached: PublicCourseDetailResponse | None = await read_cached_model(cache_name, PublicCourseDetailResponse)

    if cached is not None:
        return cached

    course: Course | None = await get_public_course_by_slug(session, slug)

    if course is None:
        raise NotFoundError()

    translations: list[CourseTranslation] = await get_course_translations(session, course.id)
    plan_items: list[CoursePlanItem] = await get_course_plan_items(session, course.id)
    card: PublicCourseCard = build_public_course_card(course, translations, locale)
    branches: list[Branch] = await list_public_branches(session)
    public_branches: dict[UUID, Branch] = {branch.id: branch for branch in branches}
    plans: list[SubscriptionPlan] = await list_active_course_subscription_plans(session, course.id)
    prices: list[PublicPrice] = [
        PublicPrice(
            branch_id=plan.branch_id,
            city=public_branches[plan.branch_id].city,
            lessons_count=plan.lessons_count,
            price_minor=plan.price_minor,
            currency=plan.currency,
        )
        for plan in plans
        if plan.branch_id in public_branches
    ]
    teacher_ids: frozenset[UUID] = await get_public_course_teacher_ids(session, course.id)
    profiles: list[TeacherProfile] = await get_public_teacher_profiles_by_ids(session, teacher_ids)
    teachers: list[PublicTeacherShort] = [
        PublicTeacherShort(
            id=profile.user_id,
            display_name=profile.display_name,
            photo_key=profile.photo_key,
        )
        for profile in profiles
    ]
    detail: PublicCourseDetailResponse = PublicCourseDetailResponse(
        **card.model_dump(),
        plan=[
            PublicPlanItem(
                position=item.position,
                title=item.title,
                description=item.description,
                planned_minutes=item.planned_minutes,
            )
            for item in plan_items
        ],
        prices=prices,
        teachers=teachers,
    )
    await write_cached_model(cache_name, detail)

    return detail


async def get_public_upcoming_groups(session: AsyncSession) -> list[PublicUpcomingGroupResponse]:
    """
    Возвращает ближайшие публичные наборы групп с кэшированием.

    Args:
        session: Асинхронная сессия SQLAlchemy.

    Returns:
        list[PublicUpcomingGroupResponse]: Наборы в публичных курсах и открытых филиалах.

    Raises:
        ConflictError: Не выбрасывается; ошибка оставлена для сигнатуры.

    Notes:
        Группа должна быть `recruiting` и `is_public`; курс опубликован и публичен;
        филиал публичен и открыт; дата старта — в будущем по часовому поясу филиала.

    Examples:
        >>> groups = await get_public_upcoming_groups(session)
    """
    cache_name: str = "upcoming-groups"
    cached: list[PublicUpcomingGroupResponse] | None = await read_cached_list(cache_name, PublicUpcomingGroupResponse)

    if cached is not None:
        return cached

    group_refs: list[PublicRecruitingGroupRef] = await list_public_recruiting_groups(session)
    branches: list[Branch] = await list_public_branches(session)
    public_branches: dict[UUID, Branch] = {branch.id: branch for branch in branches}
    courses: list[Course] = await list_public_courses(session)
    public_courses: dict[UUID, Course] = {course.id: course for course in courses}
    items: list[PublicUpcomingGroupResponse] = []

    for ref in group_refs:
        branch: Branch | None = public_branches.get(ref.branch_id)
        course: Course | None = public_courses.get(ref.course_id)

        if branch is None or course is None:
            continue

        local_today: date = datetime.now(ZoneInfo(branch.timezone)).date()

        if ref.start_date <= local_today:
            continue

        free_places: int = max(0, ref.capacity - ref.active_students_count)
        items.append(
            PublicUpcomingGroupResponse(
                id=ref.id,
                course_id=course.id,
                course_slug=course.slug,
                course_title=course.title,
                branch_id=branch.id,
                branch_city=branch.city,
                title=ref.title,
                start_date=ref.start_date,
                schedule=[
                    PublicScheduleSlot(
                        weekday=slot.weekday,
                        starts_local_time=slot.starts_local_time.strftime("%H:%M"),
                        duration_minutes=slot.duration_minutes,
                        format=slot.format,
                        location=slot.location,
                    )
                    for slot in ref.slots
                ],
                free_places=free_places,
            )
        )

    await write_cached_list(cache_name, items)

    return items


async def get_public_activity_teacher_ids(session: AsyncSession) -> frozenset[UUID]:
    """
    Возвращает UUID преподавателей с публичной активностью в открытом филиале.

    Args:
        session: Асинхронная сессия SQLAlchemy.

    Returns:
        frozenset[UUID]: Преподаватели публичных наборов/групп в открытых публичных филиалах.

    Notes:
        Используется для условия показа публичного профиля преподавателя.

    Examples:
        >>> teacher_ids = await get_public_activity_teacher_ids(session)
    """
    teacher_refs = await list_public_group_teacher_refs(session)
    branches: list[Branch] = await list_public_branches(session)
    branch_ids: frozenset[UUID] = frozenset(branch.id for branch in branches)

    return frozenset(ref.teacher_id for ref in teacher_refs if ref.branch_id in branch_ids)


async def get_public_teachers(session: AsyncSession) -> list[PublicTeacherResponse]:
    """
    Возвращает публичные профили преподавателей с публичной активностью.

    Args:
        session: Асинхронная сессия SQLAlchemy.

    Returns:
        list[PublicTeacherResponse]: Опубликованные профили преподавателей.

    Notes:
        Профиль без публичной группы в открытом филиале скрыт.

    Examples:
        >>> teachers = await get_public_teachers(session)
    """
    cache_name: str = "teachers"
    cached: list[PublicTeacherResponse] | None = await read_cached_list(cache_name, PublicTeacherResponse)

    if cached is not None:
        return cached

    profiles: list[TeacherProfile] = await list_public_teacher_profiles(session)
    allowed_ids: frozenset[UUID] = await get_public_activity_teacher_ids(session)
    items: list[PublicTeacherResponse] = [
        PublicTeacherResponse(
            id=profile.user_id,
            display_name=profile.display_name,
            bio=profile.bio,
            photo_key=profile.photo_key,
        )
        for profile in profiles
        if profile.user_id in allowed_ids
    ]
    await write_cached_list(cache_name, items)

    return items


async def get_public_teacher(session: AsyncSession, teacher_id: UUID) -> PublicTeacherResponse:
    """
    Возвращает публичный профиль преподавателя по UUID.

    Args:
        session: Асинхронная сессия SQLAlchemy.
        teacher_id: UUID преподавателя.

    Returns:
        PublicTeacherResponse: Публичный профиль преподавателя.

    Raises:
        NotFoundError: Если профиль не опубликован или у преподавателя нет
            публичной активности в открытом филиале.

    Notes:
        Контакты и нагрузка в ответ не включаются.

    Examples:
        >>> teacher = await get_public_teacher(session, teacher_id)
    """
    cache_name: str = f"teacher:{teacher_id}"
    cached: PublicTeacherResponse | None = await read_cached_model(cache_name, PublicTeacherResponse)

    if cached is not None:
        return cached

    profile: TeacherProfile | None = await get_public_teacher_profile(session, teacher_id)

    if profile is None:
        raise NotFoundError()

    allowed_ids: frozenset[UUID] = await get_public_activity_teacher_ids(session)

    if teacher_id not in allowed_ids:
        raise NotFoundError()

    response: PublicTeacherResponse = PublicTeacherResponse(
        id=profile.user_id,
        display_name=profile.display_name,
        bio=profile.bio,
        photo_key=profile.photo_key,
    )
    await write_cached_model(cache_name, response)

    return response


async def create_public_lead(
    session: AsyncSession,
    payload: PublicLeadCreateRequest,
) -> PublicLeadCreatedResponse:
    """
    Создаёт лид из публичной формы заявки.

    Args:
        session: Асинхронная сессия SQLAlchemy.
        payload: Данные заявки (имя, контакт, курс/филиал, комментарий).

    Returns:
        PublicLeadCreatedResponse: UUID и статус созданного лида.

    Raises:
        ConflictError: Если выбранный филиал закрыт (код `branch_closed`).
        UnprocessableError: Если филиал/курс недоступны публично.

    Notes:
        Телефон шифруется в сервисе crm; аккаунт студента не создаётся.

    Examples:
        >>> lead = await create_public_lead(session, payload)
    """

    if payload.branch_id is not None:
        branch: Branch | None = await get_branch_by_id(session, payload.branch_id)

        if branch is None or not branch.is_public:
            raise UnprocessableError("Филиал недоступен.", code="branch_unavailable")

        if is_branch_closed(branch):
            raise ConflictError("Филиал закрыт.", code="branch_closed")

    if payload.course_id is not None:
        course: Course | None = await get_public_course_by_id(session, payload.course_id)

        if course is None:
            raise UnprocessableError("Курс недоступен.", code="course_unavailable")

    email_value: str | None = str(payload.email) if payload.email is not None else None
    lead: Lead = await create_site_lead(
        session,
        name=payload.name,
        phone=payload.phone,
        email=email_value,
        course_id=payload.course_id,
        branch_id=payload.branch_id,
        comment=payload.comment,
    )

    return PublicLeadCreatedResponse(id=lead.id, status=LeadStatus(lead.status))


async def get_public_reviews(
    session: AsyncSession,
    course_id: UUID | None = None,
) -> list[PublicReviewResponse]:
    """
    Возвращает одобренные публичные отзывы о курсах.

    Args:
        session: Асинхронная сессия SQLAlchemy.
        course_id: Необязательный фильтр по курсу.

    Returns:
        list[PublicReviewResponse]: Публичные отзывы от новых к старым.

    Notes:
        В выдачу попадают только отзывы в статусе `approved` с `is_public`;
        имена обезличенных авторов заменяются на «Студент».

    Examples:
        >>> reviews = await get_public_reviews(session)
    """

    reviews = await list_approved_public_reviews(session, course_id)
    course_ids: set[UUID] = {review.course_id for review in reviews}
    course_titles: dict[UUID, str] = {}

    if course_ids:
        result = await session.execute(select(Course.id, Course.title).where(Course.id.in_(course_ids)))
        course_titles = {row[0]: row[1] for row in result.all()}

    items: list[PublicReviewResponse] = []

    for review in reviews:
        items.append(
            PublicReviewResponse(
                id=review.id,
                course_id=review.course_id,
                course_title=course_titles.get(review.course_id, ""),
                author_name=public_review_author_name(review),
                rating=review.rating,
                text=review.text,
                created_at=review.created_at,
            )
        )

    return items


async def create_public_review(
    session: AsyncSession,
    actor: User,
    payload: PublicReviewCreateRequest,
) -> PublicReviewCreatedResponse:
    """
    Создаёт отзыв о курсе из публичного интерфейса (с модерацией).

    Args:
        session: Асинхронная сессия SQLAlchemy.
        actor: Авторизованный студент.
        payload: Курс, оценка и текст отзыва.

    Returns:
        PublicReviewCreatedResponse: UUID и статус `pending` созданного отзыва.

    Raises:
        ForbiddenError: Если пользователь не студент или не имеет записи на курс.
        NotFoundError: Если курс не найден.
        UnprocessableError: Если текст отзыва пуст.

    Notes:
        Делегирует создание отзыва модулю feedback; публикация только после
        решения модератора.

    Examples:
        >>> created = await create_public_review(session, student, payload)
    """

    created = await create_course_review(
        session,
        actor,
        payload.course_id,
        ReviewCreateRequest(rating=payload.rating, text=payload.text),
    )

    return PublicReviewCreatedResponse(id=created.id, status=created.status)


__all__ = [
    "create_public_lead",
    "create_public_review",
    "get_public_activity_teacher_ids",
    "get_public_branches",
    "get_public_course_detail",
    "get_public_courses",
    "get_public_reviews",
    "get_public_teacher",
    "get_public_teachers",
    "get_public_upcoming_groups",
]
