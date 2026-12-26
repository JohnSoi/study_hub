"""
HTTP-эндпоинты модуля analytics: отчёты по филиалу, группе, студенту, преподавателю и обзор.
"""

from datetime import date
from uuid import UUID

from fastapi import APIRouter, Depends, Query
from sqlalchemy.ext.asyncio import AsyncSession

from app.api import require_auth
from app.core import get_db_session
from app.modules.identity import User

from .branch_services import get_branch_analytics, get_overview_analytics
from .consts import (
    ANALYTICS_BRANCH_ROLES,
    ANALYTICS_GROUP_ROLES,
    ANALYTICS_OVERVIEW_ROLES,
    ANALYTICS_STUDENT_ROLES,
    ANALYTICS_TEACHER_ROLES,
)
from .group_services import get_group_analytics
from .schemas import (
    BranchAnalyticsResponse,
    GroupAnalyticsResponse,
    OverviewAnalyticsResponse,
    StudentAnalyticsResponse,
    TeacherAnalyticsResponse,
)
from .student_services import get_student_analytics
from .teacher_services import get_teacher_analytics

router: APIRouter = APIRouter(prefix="/analytics", tags=["analytics"])


@router.get(
    "/branches/{branch_id}",
    response_model=BranchAnalyticsResponse,
    summary="Отчёт по филиалу",
)
async def get_branch_analytics_endpoint(
    branch_id: UUID,
    from_date: date = Query(alias="from"),
    to_date: date = Query(alias="to"),
    tz: str | None = Query(default=None),
    current_user: User = Depends(require_auth("analytics:read", roles=ANALYTICS_BRANCH_ROLES)),
    session: AsyncSession = Depends(get_db_session),
) -> BranchAnalyticsResponse:
    """
    Возвращает аналитический отчёт по филиалу за период.

    Args:
        branch_id: UUID филиала.
        from_date: Начальная дата периода (включительно).
        to_date: Конечная дата периода (включительно).
        tz: Необязательный часовой пояс IANA (по умолчанию часовой пояс филиала).
        current_user: Аутентифицированный администратор или директор.
        session: Асинхронная сессия SQLAlchemy.

    Returns:
        BranchAnalyticsResponse: Заполняемость, посещаемость, выручка, долги,
        конверсия лидов и рейтинг преподавателей филиала.

    Raises:
        NotFoundError: Если филиал не найден или вне видимой области.
        ForbiddenError: Если роль не может просматривать отчёт филиала.
        UnprocessableError: Если параметры периода некорректны (`invalid_query`).

    Notes:
        Отчёт по выручке, долгам и лидам доступен только администратору и
        директору видимого филиала; чужой филиал неразличим с несуществующим.

    Examples:
        >>> response = client.get(
        ...     f"/api/v1/analytics/branches/{branch_id}?from=2027-01-01&to=2027-01-31",
        ...     headers=director_headers,
        ... )
    """
    return await get_branch_analytics(
        session,
        current_user,
        branch_id,
        from_date,
        to_date,
        tz,
    )


@router.get(
    "/groups/{group_id}",
    response_model=GroupAnalyticsResponse,
    summary="Отчёт по группе",
)
async def get_group_analytics_endpoint(
    group_id: UUID,
    from_date: date = Query(alias="from"),
    to_date: date = Query(alias="to"),
    tz: str | None = Query(default=None),
    current_user: User = Depends(require_auth("analytics:read", roles=ANALYTICS_GROUP_ROLES)),
    session: AsyncSession = Depends(get_db_session),
) -> GroupAnalyticsResponse:
    """
    Возвращает аналитический отчёт по группе за период.

    Args:
        group_id: UUID группы.
        from_date: Начальная дата периода (включительно).
        to_date: Конечная дата периода (включительно).
        tz: Необязательный часовой пояс IANA (по умолчанию часовой пояс филиала).
        current_user: Аутентифицированный администратор, директор, завуч или
            преподаватель группы.
        session: Асинхронная сессия SQLAlchemy.

    Returns:
        GroupAnalyticsResponse: Прогресс по плану, посещаемость, сдачи заданий,
        результаты тестов и отработки группы.

    Raises:
        NotFoundError: Если группа не найдена или вне видимой области.
        ForbiddenError: Если роль не может просматривать отчёт группы.
        UnprocessableError: Если параметры периода некорректны (`invalid_query`).

    Notes:
        Чужая группа завучу или преподавателю неразличима с несуществующей.

    Examples:
        >>> response = client.get(
        ...     f"/api/v1/analytics/groups/{group_id}?from=2027-01-01&to=2027-01-31",
        ...     headers=teacher_headers,
        ... )
    """
    return await get_group_analytics(
        session,
        current_user,
        group_id,
        from_date,
        to_date,
        tz,
    )


@router.get(
    "/students/{student_id}",
    response_model=StudentAnalyticsResponse,
    summary="Отчёт по студенту",
)
async def get_student_analytics_endpoint(
    student_id: UUID,
    from_date: date = Query(alias="from"),
    to_date: date = Query(alias="to"),
    tz: str | None = Query(default=None),
    current_user: User = Depends(require_auth("analytics:read", roles=ANALYTICS_STUDENT_ROLES)),
    session: AsyncSession = Depends(get_db_session),
) -> StudentAnalyticsResponse:
    """
    Возвращает аналитический отчёт по студенту за период.

    Args:
        student_id: UUID студента.
        from_date: Начальная дата периода (включительно).
        to_date: Конечная дата периода (включительно).
        tz: Необязательный часовой пояс IANA (по умолчанию часовой пояс
            активной группы студента или `UTC`).
        current_user: Аутентифицированный администратор, директор, сам студент
            или его подтверждённый родитель.
        session: Асинхронная сессия SQLAlchemy.

    Returns:
        StudentAnalyticsResponse: Посещаемость, сдачи, тесты, оценки, абонементы
        и история переводов студента.

    Raises:
        NotFoundError: Если студент не найден или недоступен пользователю.
        ForbiddenError: Если роль не может просматривать отчёт студента.
        UnprocessableError: Если параметры периода некорректны (`invalid_query`).

    Notes:
        Преподаватель, завуч и менеджер получают `403`; студент видит только
        себя, родитель — только подопечных с активной связью.

    Examples:
        >>> response = client.get(
        ...     f"/api/v1/analytics/students/{student_id}?from=2027-01-01&to=2027-01-31",
        ...     headers=student_headers,
        ... )
    """
    return await get_student_analytics(
        session,
        current_user,
        student_id,
        from_date,
        to_date,
        tz,
    )


@router.get(
    "/teachers/{teacher_id}",
    response_model=TeacherAnalyticsResponse,
    summary="Отчёт по преподавателю",
)
async def get_teacher_analytics_endpoint(
    teacher_id: UUID,
    from_date: date = Query(alias="from"),
    to_date: date = Query(alias="to"),
    tz: str | None = Query(default=None),
    current_user: User = Depends(require_auth("analytics:read", roles=ANALYTICS_TEACHER_ROLES)),
    session: AsyncSession = Depends(get_db_session),
) -> TeacherAnalyticsResponse:
    """
    Возвращает аналитический отчёт по преподавателю за период.

    Args:
        teacher_id: UUID преподавателя.
        from_date: Начальная дата периода (включительно).
        to_date: Конечная дата периода (включительно).
        tz: Необязательный часовой пояс IANA (по умолчанию часовой пояс
            филиала первой группы преподавателя или `UTC`).
        current_user: Аутентифицированный администратор, директор, завуч или
            сам преподаватель.
        session: Асинхронная сессия SQLAlchemy.

    Returns:
        TeacherAnalyticsResponse: Нагрузка, посещаемость его групп, начисления
        и средняя оценка преподавателя.

    Raises:
        NotFoundError: Если преподаватель не найден или недоступен пользователю.
        ForbiddenError: Если роль не может просматривать отчёт преподавателя.
        UnprocessableError: Если параметры периода некорректны (`invalid_query`).

    Notes:
        Преподаватель видит только себя; завуч — преподавателей своих групп;
        директор — преподавателей видимых филиалов.

    Examples:
        >>> response = client.get(
        ...     f"/api/v1/analytics/teachers/{teacher_id}?from=2027-01-01&to=2027-01-31",
        ...     headers=teacher_headers,
        ... )
    """
    return await get_teacher_analytics(
        session,
        current_user,
        teacher_id,
        from_date,
        to_date,
        tz,
    )


@router.get(
    "/overview",
    response_model=OverviewAnalyticsResponse,
    summary="Сводный обзор по филиалам",
)
async def get_overview_analytics_endpoint(
    from_date: date = Query(alias="from"),
    to_date: date = Query(alias="to"),
    tz: str | None = Query(default=None),
    current_user: User = Depends(require_auth("analytics:read", roles=ANALYTICS_OVERVIEW_ROLES)),
    session: AsyncSession = Depends(get_db_session),
) -> OverviewAnalyticsResponse:
    """
    Возвращает сводный обзор по всем видимым филиалам за период.

    Args:
        from_date: Начальная дата периода (включительно).
        to_date: Конечная дата периода (включительно).
        tz: Необязательный часовой пояс IANA (по умолчанию часовой пояс
            первого видимого филиала или `UTC`).
        current_user: Аутентифицированный администратор или директор.
        session: Асинхронная сессия SQLAlchemy.

    Returns:
        OverviewAnalyticsResponse: Группы, заполняемость, посещаемость, выручка и
        долги по валютам, конверсия лидов и рейтинг преподавателей.

    Raises:
        ForbiddenError: Если роль не может просматривать сводный обзор.
        UnprocessableError: Если параметры периода некорректны (`invalid_query`).

    Notes:
        Выручка и долги группируются по валютам филиалов; пустой список
        филиалов возвращает нулевые показатели.

    Examples:
        >>> response = client.get(
        ...     "/api/v1/analytics/overview?from=2027-01-01&to=2027-01-31",
        ...     headers=director_headers,
        ... )
    """
    return await get_overview_analytics(session, current_user, from_date, to_date, tz)


__all__ = ["router"]
