"""
Проверки доступа и область видимости модуля feedback.
"""

from typing import Any
from uuid import UUID

from sqlalchemy import select
from sqlalchemy.ext.asyncio import AsyncSession

from app.core import ForbiddenError, NotFoundError, UserRole
from app.modules.catalog import SubscriptionPlan, get_course_or_404
from app.modules.groups import Group, GroupStudent, GroupTeacher
from app.modules.identity import User, get_user_by_id
from app.modules.organization import StaffBranchAccess, resolve_visible_branches

from .consts import MODERATION_STATUS_PENDING
from .models import Review, TeacherRating


async def get_review_or_404(session: AsyncSession, review_id: UUID) -> Review:
    """
    Возвращает отзыв по UUID или выбрасывает `404`.

    Args:
        session: Асинхронная сессия SQLAlchemy.
        review_id: UUID отзыва.

    Returns:
        Review: Найденный отзыв.

    Raises:
        NotFoundError: Если отзыв не существует.

    Notes:
        Используется модерацией отзывов.

    Examples:
        >>> review = await get_review_or_404(session, review_id)
    """
    statement: Any = select(Review).where(Review.id == review_id)
    result: Any = await session.execute(statement)
    review: Review | None = result.scalar_one_or_none()

    if review is None:
        raise NotFoundError()

    return review


async def get_teacher_rating_or_404(session: AsyncSession, rating_id: UUID) -> TeacherRating:
    """
    Возвращает оценку преподавателя по UUID или выбрасывает `404`.

    Args:
        session: Асинхронная сессия SQLAlchemy.
        rating_id: UUID оценки.

    Returns:
        TeacherRating: Найденная оценка.

    Raises:
        NotFoundError: Если оценка не существует.

    Notes:
        Используется модерацией комментариев к оценкам.

    Examples:
        >>> rating = await get_teacher_rating_or_404(session, rating_id)
    """
    statement: Any = select(TeacherRating).where(TeacherRating.id == rating_id)
    result: Any = await session.execute(statement)
    rating: TeacherRating | None = result.scalar_one_or_none()

    if rating is None:
        raise NotFoundError()

    return rating


async def get_teacher_target_or_404(session: AsyncSession, teacher_id: UUID) -> User:
    """
    Возвращает активного пользователя-преподавателя или выбрасывает `404`.

    Args:
        session: Асинхронная сессия SQLAlchemy.
        teacher_id: UUID преподавателя.

    Returns:
        User: Найденный преподаватель.

    Raises:
        NotFoundError: Если пользователь не найден или не является преподавателем.

    Notes:
        Используется оценками преподавателей и их сводкой.

    Examples:
        >>> teacher = await get_teacher_target_or_404(session, teacher_id)
    """
    user: User | None = await get_user_by_id(session, teacher_id)

    if user is None or user.role != UserRole.TEACHER.value:
        raise NotFoundError()

    return user


async def get_course_for_review_or_404(session: AsyncSession, course_id: UUID) -> Any:
    """
    Возвращает курс для отзыва или выбрасывает `404`.

    Args:
        session: Асинхронная сессия SQLAlchemy.
        course_id: UUID курса.

    Returns:
        Any: ORM-модель курса.

    Raises:
        NotFoundError: Если курс не существует.

    Notes:
        Делегирует публичному сервису каталога.

    Examples:
        >>> course = await get_course_for_review_or_404(session, course_id)
    """

    return await get_course_or_404(session, course_id)


async def student_has_course_record(session: AsyncSession, student_id: UUID, course_id: UUID) -> bool:
    """
    Проверяет наличие любой записи студента на группы курса.

    Args:
        session: Асинхронная сессия SQLAlchemy.
        student_id: UUID студента.
        course_id: UUID курса.

    Returns:
        bool: `True`, если есть запись в любой группе курса в любом статусе.

    Notes:
        Учитываются завершённые и исключённые записи; используется правом
        оставить отзыв о курсе.

    Examples:
        >>> allowed = await student_has_course_record(session, student_id, course_id)
    """
    statement: Any = (
        select(GroupStudent.id)
        .join(Group, Group.id == GroupStudent.group_id)
        .where(GroupStudent.student_id == student_id, Group.course_id == course_id)
        .limit(1)
    )
    result: Any = await session.execute(statement)

    return result.scalar_one_or_none() is not None


async def student_can_rate_teacher(session: AsyncSession, student_id: UUID, teacher_id: UUID) -> bool:
    """
    Проверяет, что студент учился в группе преподавателя.

    Args:
        session: Асинхронная сессия SQLAlchemy.
        student_id: UUID студента.
        teacher_id: UUID преподавателя.

    Returns:
        bool: `True`, если есть запись студента в группе с назначением
        преподавателя (в том числе снятым).

    Notes:
        Исключённый из группы студент сохраняет право на уже выставленную
        оценку и её редактирование.

    Examples:
        >>> allowed = await student_can_rate_teacher(session, student_id, teacher_id)
    """
    statement: Any = (
        select(GroupStudent.id)
        .join(GroupTeacher, GroupTeacher.group_id == GroupStudent.group_id)
        .where(GroupStudent.student_id == student_id, GroupTeacher.teacher_id == teacher_id)
        .limit(1)
    )
    result: Any = await session.execute(statement)

    return result.scalar_one_or_none() is not None


async def teacher_visible_in_branches(
    session: AsyncSession,
    teacher_id: UUID,
    branches: frozenset[UUID],
) -> bool:
    """
    Проверяет связь преподавателя с видимыми филиалами.

    Args:
        session: Асинхронная сессия SQLAlchemy.
        teacher_id: UUID преподавателя.
        branches: Множество видимых UUID филиалов.

    Returns:
        bool: `True`, если преподаватель ведёт группу или имеет доступ к
        видимому филиалу.

    Notes:
        Используется областью видимости директора и менеджера.

    Examples:
        >>> visible = await teacher_visible_in_branches(session, teacher_id, branches)
    """

    if not branches:
        return False

    group_stmt: Any = (
        select(GroupTeacher.id)
        .join(Group, Group.id == GroupTeacher.group_id)
        .where(GroupTeacher.teacher_id == teacher_id, Group.branch_id.in_(branches))
        .limit(1)
    )
    group_result: Any = await session.execute(group_stmt)

    if group_result.scalar_one_or_none() is not None:
        return True

    access_stmt: Any = (
        select(StaffBranchAccess.id)
        .where(StaffBranchAccess.user_id == teacher_id, StaffBranchAccess.branch_id.in_(branches))
        .limit(1)
    )
    access_result: Any = await session.execute(access_stmt)

    return access_result.scalar_one_or_none() is not None


async def teacher_in_academic_head_groups(session: AsyncSession, teacher_id: UUID, head_id: UUID) -> bool:
    """
    Проверяет, что преподаватель ведёт группу завуча.

    Args:
        session: Асинхронная сессия SQLAlchemy.
        teacher_id: UUID преподавателя.
        head_id: UUID завуча.

    Returns:
        bool: `True`, если есть группа завуча с назначением преподавателя.

    Notes:
        Завуч видит авторов оценок только преподавателей своих групп.

    Examples:
        >>> allowed = await teacher_in_academic_head_groups(session, teacher_id, head_id)
    """
    statement: Any = (
        select(GroupTeacher.id)
        .join(Group, Group.id == GroupTeacher.group_id)
        .where(GroupTeacher.teacher_id == teacher_id, Group.academic_head_id == head_id)
        .limit(1)
    )
    result: Any = await session.execute(statement)

    return result.scalar_one_or_none() is not None


async def get_visible_course_ids(session: AsyncSession, branches: frozenset[UUID]) -> set[UUID]:
    """
    Собирает курсы, связанные с видимыми филиалами.

    Args:
        session: Асинхронная сессия SQLAlchemy.
        branches: Множество UUID видимых филиалов.

    Returns:
        set[UUID]: UUID курсов, у которых есть группа или тариф в этих филиалах.

    Notes:
        Используется фильтрацией отзывов в очереди модерации.

    Examples:
        >>> course_ids = await get_visible_course_ids(session, branches)
    """

    if not branches:
        return set()

    group_stmt: Any = select(Group.course_id).where(Group.branch_id.in_(branches)).distinct()
    group_result: Any = await session.execute(group_stmt)
    plan_stmt: Any = select(SubscriptionPlan.course_id).where(SubscriptionPlan.branch_id.in_(branches)).distinct()
    plan_result: Any = await session.execute(plan_stmt)
    course_ids: set[UUID] = set(group_result.scalars().all())
    course_ids.update(plan_result.scalars().all())

    return course_ids


async def get_visible_teacher_ids(session: AsyncSession, branches: frozenset[UUID]) -> set[UUID]:
    """
    Собирает преподавателей, связанных с видимыми филиалами.

    Args:
        session: Асинхронная сессия SQLAlchemy.
        branches: Множество UUID видимых филиалов.

    Returns:
        set[UUID]: UUID преподавателей с группами или доступом в этих филиалах.

    Notes:
        Используется фильтрацией комментариев в очереди модерации.

    Examples:
        >>> teacher_ids = await get_visible_teacher_ids(session, branches)
    """

    if not branches:
        return set()

    group_stmt: Any = (
        select(GroupTeacher.teacher_id)
        .join(Group, Group.id == GroupTeacher.group_id)
        .where(Group.branch_id.in_(branches))
        .distinct()
    )
    group_result: Any = await session.execute(group_stmt)
    access_stmt: Any = select(StaffBranchAccess.user_id).where(StaffBranchAccess.branch_id.in_(branches)).distinct()
    access_result: Any = await session.execute(access_stmt)
    teacher_ids: set[UUID] = set(group_result.scalars().all())
    teacher_ids.update(access_result.scalars().all())

    return teacher_ids


async def course_visible_in_branches(session: AsyncSession, course_id: UUID, branches: frozenset[UUID]) -> bool:
    """
    Проверяет связь курса с видимыми филиалами.

    Args:
        session: Асинхронная сессия SQLAlchemy.
        course_id: UUID курса.
        branches: Множество UUID видимых филиалов.

    Returns:
        bool: `True`, если у курса есть группа или тариф в видимом филиале.

    Notes:
        Используется доступом модератора к отзыву курса.

    Examples:
        >>> visible = await course_visible_in_branches(session, course_id, branches)
    """
    course_ids: set[UUID] = await get_visible_course_ids(session, branches)

    return course_id in course_ids


async def ensure_moderator_review_access(session: AsyncSession, actor: User, review: Review) -> None:
    """
    Проверяет право модератора решать судьбу отзыва о курсе.

    Args:
        session: Асинхронная сессия SQLAlchemy.
        actor: Аутентифицированный пользователь.
        review: Проверяемый отзыв.

    Raises:
        ForbiddenError: Если роль не может модерировать отзывы.
        NotFoundError: Если курс отзыва вне видимых филиалов модератора.

    Notes:
        Администратор модерирует все отзывы; директор и менеджер — только
        курсы видимых филиалов.

    Examples:
        >>> await ensure_moderator_review_access(session, actor, review)
    """

    if actor.role == UserRole.ADMIN.value:
        return

    if actor.role not in {UserRole.DIRECTOR.value, UserRole.MANAGER.value}:
        raise ForbiddenError()

    scope = await resolve_visible_branches(session, actor)

    if not await course_visible_in_branches(session, review.course_id, scope.visible):
        raise NotFoundError()


async def ensure_moderator_rating_access(session: AsyncSession, actor: User, rating: TeacherRating) -> None:
    """
    Проверяет право модератора решать судьбу комментария к оценке.

    Args:
        session: Асинхронная сессия SQLAlchemy.
        actor: Аутентифицированный пользователь.
        rating: Проверяемая оценка преподавателя.

    Raises:
        ForbiddenError: Если роль не может модерировать оценки.
        NotFoundError: Если преподаватель вне видимых филиалов модератора.

    Notes:
        Администратор модерирует все комментарии; директор и менеджер — только
        преподавателей видимых филиалов.

    Examples:
        >>> await ensure_moderator_rating_access(session, actor, rating)
    """

    if actor.role == UserRole.ADMIN.value:
        return

    if actor.role not in {UserRole.DIRECTOR.value, UserRole.MANAGER.value}:
        raise ForbiddenError()

    scope = await resolve_visible_branches(session, actor)

    if not await teacher_visible_in_branches(session, rating.teacher_id, scope.visible):
        raise NotFoundError()


async def ensure_teacher_summary_access(
    session: AsyncSession,
    actor: User,
    teacher_id: UUID,
) -> tuple[User, bool]:
    """
    Проверяет доступ к сводке оценок преподавателя и видимость авторов.

    Args:
        session: Асинхронная сессия SQLAlchemy.
        actor: Аутентифицированный пользователь.
        teacher_id: UUID преподавателя.

    Returns:
        tuple[User, bool]: Преподаватель и признак показа авторов оценок.

    Raises:
        NotFoundError: Если преподаватель не найден или недоступен пользователю.
        ForbiddenError: Если роль не может просматривать сводку.

    Notes:
        Администратор видит авторов всех оценок; директор — преподавателей
        видимых филиалов; завуч — преподавателей своих групп; преподаватель —
        только свою сводку без авторов; студент — сводку без авторов.

    Examples:
        >>> teacher, include_authors = await ensure_teacher_summary_access(session, actor, teacher_id)
    """
    teacher: User = await get_teacher_target_or_404(session, teacher_id)

    if actor.role == UserRole.ADMIN.value:
        return teacher, True

    if actor.role == UserRole.DIRECTOR.value:
        scope = await resolve_visible_branches(session, actor)

        if not await teacher_visible_in_branches(session, teacher.id, scope.visible):
            raise NotFoundError()

        return teacher, True

    if actor.role == UserRole.ACADEMIC_HEAD.value:
        if not await teacher_in_academic_head_groups(session, teacher.id, actor.id):
            raise NotFoundError()

        return teacher, True

    if actor.role == UserRole.TEACHER.value:
        if actor.id != teacher.id:
            raise NotFoundError()

        return teacher, False

    if actor.role == UserRole.STUDENT.value:
        return teacher, False

    raise ForbiddenError()


async def list_pending_reviews_for_actor(session: AsyncSession, actor: User) -> list[Review]:
    """
    Возвращает отзывы, ожидающие модерации, в области видимости модератора.

    Args:
        session: Асинхронная сессия SQLAlchemy.
        actor: Модератор (администратор, директор или менеджер).

    Returns:
        list[Review]: Ожидающие отзывы от старых к новым.

    Notes:
        Директор и менеджер видят только курсы видимых филиалов.

    Examples:
        >>> reviews = await list_pending_reviews_for_actor(session, actor)
    """
    statement: Any = select(Review).where(Review.status == MODERATION_STATUS_PENDING).order_by(Review.created_at)

    if actor.role != UserRole.ADMIN.value:
        scope = await resolve_visible_branches(session, actor)
        course_ids: set[UUID] = await get_visible_course_ids(session, scope.visible)

        if not course_ids:
            return []

        statement = statement.where(Review.course_id.in_(course_ids))

    result: Any = await session.execute(statement)

    return list(result.scalars().all())


async def list_pending_rating_comments_for_actor(session: AsyncSession, actor: User) -> list[TeacherRating]:
    """
    Возвращает комментарии к оценкам, ожидающие модерации.

    Args:
        session: Асинхронная сессия SQLAlchemy.
        actor: Модератор (администратор, директор или менеджер).

    Returns:
        list[TeacherRating]: Ожидающие комментарии от старых к новым.

    Notes:
        Директор и менеджер видят только преподавателей видимых филиалов.

    Examples:
        >>> ratings = await list_pending_rating_comments_for_actor(session, actor)
    """
    statement: Any = (
        select(TeacherRating)
        .where(
            TeacherRating.comment_status == MODERATION_STATUS_PENDING,
            TeacherRating.comment.is_not(None),
        )
        .order_by(TeacherRating.created_at)
    )

    if actor.role != UserRole.ADMIN.value:
        scope = await resolve_visible_branches(session, actor)
        teacher_ids: set[UUID] = await get_visible_teacher_ids(session, scope.visible)

        if not teacher_ids:
            return []

        statement = statement.where(TeacherRating.teacher_id.in_(teacher_ids))

    result: Any = await session.execute(statement)

    return list(result.scalars().all())


__all__ = [
    "course_visible_in_branches",
    "ensure_moderator_rating_access",
    "ensure_moderator_review_access",
    "ensure_teacher_summary_access",
    "get_course_for_review_or_404",
    "get_review_or_404",
    "get_teacher_rating_or_404",
    "get_teacher_target_or_404",
    "get_visible_course_ids",
    "get_visible_teacher_ids",
    "list_pending_rating_comments_for_actor",
    "list_pending_reviews_for_actor",
    "student_can_rate_teacher",
    "student_has_course_record",
    "teacher_in_academic_head_groups",
    "teacher_visible_in_branches",
]
