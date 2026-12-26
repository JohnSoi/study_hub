"""
Сервисы зачисления, перевода и исключения студентов.
"""

from datetime import UTC, datetime
from typing import Any, cast
from uuid import UUID

from sqlalchemy import select
from sqlalchemy.ext.asyncio import AsyncSession

from app.core import (
    AuditEvent,
    ConflictError,
    NotFoundError,
    UnprocessableError,
    UserRole,
    invalidate_public_catalog_cache,
    log_audit,
)
from app.modules.identity import User, get_user_by_id
from app.modules.organization import (
    ensure_branch_open,
    get_branch_by_id,
)

from .group_services import (
    count_active_group_students,
    get_group_or_404,
)
from .models import Group, GroupStudent
from .schemas import (
    GroupEnrollRequest,
    GroupStudentResponse,
    GroupTransferRequest,
)
from .types import GroupStatus, GroupStudentStatus


async def get_active_enrollment(
    session: AsyncSession,
    group_id: UUID,
    student_id: UUID,
) -> GroupStudent | None:
    """
    Возвращает активную запись студента в группе.

    Args:
        session: Асинхронная сессия SQLAlchemy.
        group_id: UUID группы.
        student_id: UUID студента.

    Returns:
        GroupStudent | None: Активная запись или `None`.

    Notes:
        Используется при переводе, исключении и проверках дублей.

    Examples:
        >>> enrollment = await get_active_enrollment(session, group_id, student_id)
    """
    statement: Any = select(GroupStudent).where(
        GroupStudent.group_id == group_id,
        GroupStudent.student_id == student_id,
        GroupStudent.status == GroupStudentStatus.ACTIVE.value,
    )
    result: Any = await session.execute(statement)

    return cast(GroupStudent | None, result.scalar_one_or_none())


async def ensure_group_capacity(session: AsyncSession, group: Group) -> None:
    """
    Проверяет наличие свободного места в группе.

    Args:
        session: Асинхронная сессия SQLAlchemy.
        group: Проверяемая группа.

    Raises:
        ConflictError: С кодом `group_full`, если мест нет.

    Notes:
        Учитываются только активные записи студентов.

    Examples:
        >>> await ensure_group_capacity(session, group)
    """
    active_count: int = await count_active_group_students(session, group.id)

    if active_count >= group.capacity:
        raise ConflictError("В группе нет свободных мест.", code="group_full")


async def get_student_for_enrollment(session: AsyncSession, student_id: UUID) -> User:
    """
    Возвращает активного пользователя с ролью студента для зачисления.

    Args:
        session: Асинхронная сессия SQLAlchemy.
        student_id: UUID студента.

    Returns:
        User: Найденный активный студент.

    Raises:
        NotFoundError: Если пользователь не найден.
        UnprocessableError: Если пользователь не студент или неактивен.

    Notes:
        Используется при зачислении и переводе.

    Examples:
        >>> student = await get_student_for_enrollment(session, student_id)
    """
    student: User | None = await get_user_by_id(session, student_id)

    if student is None:
        raise NotFoundError()

    if student.role != UserRole.STUDENT.value:
        raise UnprocessableError("Зачислять можно только студентов.", code="user_not_student")

    if not student.is_active:
        raise UnprocessableError("Студент неактивен.", code="user_inactive")

    return student


async def ensure_student_enrollment_rules(
    session: AsyncSession,
    group: Group,
    student_id: UUID,
) -> None:
    """
    Проверяет правила активного филиала и курса для зачисления студента.

    Args:
        session: Асинхронная сессия SQLAlchemy.
        group: Целевая группа.
        student_id: UUID студента.

    Raises:
        ConflictError: Если студент уже активен в другом филиале или в этом
            филиале на том же курсе.

    Notes:
        Студент может быть активен только в одном филиале и иметь не более
        одной активной записи на курс в филиале.

    Examples:
        >>> await ensure_student_enrollment_rules(session, group, student_id)
    """
    statement: Any = (
        select(Group.branch_id, Group.course_id)
        .join(GroupStudent, GroupStudent.group_id == Group.id)
        .where(
            GroupStudent.student_id == student_id,
            GroupStudent.status == GroupStudentStatus.ACTIVE.value,
        )
    )
    result: Any = await session.execute(statement)
    rows: list[tuple[UUID, UUID]] = [(row[0], row[1]) for row in result.all()]

    for branch_id, course_id in rows:
        if branch_id != group.branch_id:
            raise ConflictError("Студент уже активен в другом филиале.", code="student_other_branch")

        if course_id == group.course_id:
            raise ConflictError(
                "Студент уже активен в группе этого курса в филиале.",
                code="student_already_enrolled",
            )


async def enroll_student_in_group(
    session: AsyncSession,
    actor: User,
    group: Group,
    payload: GroupEnrollRequest,
) -> GroupStudentResponse:
    """
    Зачисляет студента в группу курса, открытую для набора.

    Args:
        session: Асинхронная сессия SQLAlchemy.
        actor: Пользователь с правом управлять группой.
        group: Целевая группа.
        payload: UUID студента.

    Returns:
        GroupStudentResponse: Созданная активная запись.

    Raises:
        ConflictError: Если филиал закрыт, группа не в наборе, мест нет,
            студент активен в другом филиале или на этом курсе.
        UnprocessableError: Если пользователь не активный студент.

    Notes:
        Зачисление доступно только в группу в статусе `recruiting`.

    Examples:
        >>> enrollment = await enroll_student_in_group(session, actor, group, payload)
    """
    branch = await get_branch_by_id(session, group.branch_id)

    if branch is None:
        raise NotFoundError()

    ensure_branch_open(branch)

    if group.status != GroupStatus.RECRUITING.value:
        raise ConflictError("Группа не открыта для набора.", code="group_not_active")

    await ensure_group_capacity(session, group)
    await get_student_for_enrollment(session, payload.student_id)
    await ensure_student_enrollment_rules(session, group, payload.student_id)
    enrollment: GroupStudent = GroupStudent(
        group_id=group.id,
        student_id=payload.student_id,
        status=GroupStudentStatus.ACTIVE.value,
        joined_at=datetime.now(UTC),
    )
    session.add(enrollment)
    await session.commit()
    await session.refresh(enrollment)
    await invalidate_public_catalog_cache()
    log_audit(
        AuditEvent.STUDENT_ENROLLED,
        actor_id=actor.id,
        branch_id=group.branch_id,
        entity_type="group_student",
        entity_id=enrollment.id,
        details={"group_id": str(group.id), "student_id": str(payload.student_id)},
    )

    return GroupStudentResponse.model_validate(enrollment)


async def list_group_students(session: AsyncSession, group: Group) -> list[GroupStudentResponse]:
    """
    Возвращает все записи студентов группы с учётом истории.

    Args:
        session: Асинхронная сессия SQLAlchemy.
        group: Группа.

    Returns:
        list[GroupStudentResponse]: Записи студентов, упорядоченные по зачислению.

    Notes:
        Включает переведённых и исключённых студентов для сохранения истории.

    Examples:
        >>> students = await list_group_students(session, group)
    """
    statement: Any = select(GroupStudent).where(GroupStudent.group_id == group.id).order_by(GroupStudent.joined_at)
    result: Any = await session.execute(statement)
    enrollments: list[GroupStudent] = list(result.scalars().all())

    return [GroupStudentResponse.model_validate(enrollment) for enrollment in enrollments]


async def ensure_student_transfer_rules(
    session: AsyncSession,
    source_enrollment: GroupStudent,
    target_group: Group,
) -> None:
    """
    Проверяет отсутствие других активных записей студента при переводе.

    Args:
        session: Асинхронная сессия SQLAlchemy.
        source_enrollment: Переводимая активная запись.
        target_group: Целевая группа.

    Raises:
        ConflictError: Если студент активен в другом филиале или уже активен
            в целевом филиале на том же курсе.

    Notes:
        Текущая переводимая запись исключается из проверки.

    Examples:
        >>> await ensure_student_transfer_rules(session, source_enrollment, target_group)
    """
    statement: Any = (
        select(Group.branch_id, Group.course_id)
        .join(GroupStudent, GroupStudent.group_id == Group.id)
        .where(
            GroupStudent.student_id == source_enrollment.student_id,
            GroupStudent.status == GroupStudentStatus.ACTIVE.value,
            GroupStudent.id != source_enrollment.id,
        )
    )
    result: Any = await session.execute(statement)
    rows: list[tuple[UUID, UUID]] = [(row[0], row[1]) for row in result.all()]

    for branch_id, course_id in rows:
        if branch_id != target_group.branch_id:
            raise ConflictError("Студент уже активен в другом филиале.", code="student_other_branch")

        if course_id == target_group.course_id:
            raise ConflictError(
                "Студент уже активен в группе этого курса в целевом филиале.",
                code="student_already_enrolled",
            )


async def transfer_student_between_groups(
    session: AsyncSession,
    actor: User,
    group: Group,
    student_id: UUID,
    payload: GroupTransferRequest,
) -> GroupStudentResponse:
    """
    Переводит студента из группы в группу другого филиала того же курса.

    Args:
        session: Асинхронная сессия SQLAlchemy.
        actor: Пользователь с правом управлять исходной группой.
        group: Исходная группа.
        student_id: UUID студента.
        payload: UUID целевой группы.

    Returns:
        GroupStudentResponse: Новая активная запись в целевой группе.

    Raises:
        NotFoundError: Если активная запись или целевая группа не найдены.
        ConflictError: Если целевая группа того же филиала/курса, закрыта,
            не активна или заполнена.

    Notes:
        В одной транзакции исходная запись получает статус `transferred`
        с `left_at`, создаётся новая запись в целевой группе. История и абонемент
        сохраняются.

    Examples:
        >>> enrollment = await transfer_student_between_groups(session, actor, group, student_id, payload)
    """
    source_enrollment: GroupStudent | None = await get_active_enrollment(session, group.id, student_id)

    if source_enrollment is None:
        raise NotFoundError()

    target: Group = await get_group_or_404(session, payload.target_group_id)

    if target.id == group.id:
        raise UnprocessableError("Нельзя перевести студента в ту же группу.", code="transfer_same_group")

    if target.branch_id == group.branch_id:
        raise ConflictError("Перевод возможен только в другой филиал.", code="transfer_same_branch")

    if target.course_id != group.course_id:
        raise ConflictError("Перевод возможен только на тот же курс.", code="transfer_course_mismatch")

    target_branch = await get_branch_by_id(session, target.branch_id)

    if target_branch is None:
        raise NotFoundError()

    ensure_branch_open(target_branch)

    if target.status not in {GroupStatus.RECRUITING.value, GroupStatus.ACTIVE.value}:
        raise ConflictError("Целевая группа не активна и не в наборе.", code="group_not_active")

    await ensure_group_capacity(session, target)
    await ensure_student_transfer_rules(session, source_enrollment, target)
    now: datetime = datetime.now(UTC)
    source_enrollment.status = GroupStudentStatus.TRANSFERRED.value
    source_enrollment.left_at = now
    await session.flush()
    new_enrollment: GroupStudent = GroupStudent(
        group_id=target.id,
        student_id=student_id,
        status=GroupStudentStatus.ACTIVE.value,
        joined_at=now,
    )
    session.add(new_enrollment)
    await session.commit()
    await session.refresh(new_enrollment)
    await invalidate_public_catalog_cache()
    log_audit(
        AuditEvent.STUDENT_TRANSFERRED,
        actor_id=actor.id,
        branch_id=target.branch_id,
        entity_type="group_student",
        entity_id=new_enrollment.id,
        details={
            "student_id": str(student_id),
            "source_group_id": str(group.id),
            "target_group_id": str(target.id),
        },
    )

    return GroupStudentResponse.model_validate(new_enrollment)


async def drop_student_from_group(
    session: AsyncSession,
    actor: User,
    group: Group,
    student_id: UUID,
) -> GroupStudentResponse:
    """
    Исключает студента из группы.

    Args:
        session: Асинхронная сессия SQLAlchemy.
        actor: Пользователь с правом управлять группой.
        group: Группа.
        student_id: UUID студента.

    Returns:
        GroupStudentResponse: Запись со статусом `dropped`.

    Raises:
        NotFoundError: Если активная запись студента в группе не найдена.

    Notes:
        Запись сохраняется в истории со статусом `dropped` и `left_at`.

    Examples:
        >>> enrollment = await drop_student_from_group(session, actor, group, student_id)
    """
    enrollment: GroupStudent | None = await get_active_enrollment(session, group.id, student_id)

    if enrollment is None:
        raise NotFoundError()

    enrollment.status = GroupStudentStatus.DROPPED.value
    enrollment.left_at = datetime.now(UTC)
    await session.commit()
    await session.refresh(enrollment)
    await invalidate_public_catalog_cache()
    log_audit(
        AuditEvent.STUDENT_DROPPED,
        actor_id=actor.id,
        branch_id=group.branch_id,
        entity_type="group_student",
        entity_id=enrollment.id,
        details={"group_id": str(group.id), "student_id": str(student_id)},
    )

    return GroupStudentResponse.model_validate(enrollment)


__all__ = [
    "drop_student_from_group",
    "enroll_student_in_group",
    "ensure_group_capacity",
    "ensure_student_enrollment_rules",
    "ensure_student_transfer_rules",
    "get_active_enrollment",
    "get_student_for_enrollment",
    "list_group_students",
    "transfer_student_between_groups",
]
