"""
HTTP-эндпоинты модуля compensation: ставки, правила менеджеров, начисления и периоды.
"""

from uuid import UUID

from fastapi import APIRouter, Depends, Query, Response, status
from fastapi.responses import JSONResponse
from sqlalchemy.ext.asyncio import AsyncSession

from app.api import require_auth
from app.core import UnprocessableError, get_db_session
from app.modules.identity import User

from .accrual_services import (
    build_payroll_export_rows,
    close_payroll_period,
    list_payroll_accruals,
    list_payroll_periods,
    render_payroll_csv,
)
from .consts import (
    ACCRUAL_READ_ROLES,
    CSV_EXPORT_FILENAME,
    CSV_EXPORT_MEDIA_TYPE,
    EXPORT_FORMAT_CSV,
    EXPORT_FORMAT_JSON,
    MANAGER_RULE_READ_ROLES,
    MANAGER_RULE_WRITE_ROLES,
    PAYROLL_MANAGE_ROLES,
    RATE_READ_ROLES,
    RATE_WRITE_ROLES,
)
from .manager_rule_services import create_manager_rule, list_manager_rules
from .rate_services import create_teacher_rate, list_teacher_rates
from .schemas import (
    ManagerRuleCreateRequest,
    ManagerRuleResponse,
    PayrollAccrualResponse,
    PayrollPeriodResponse,
    TeacherRateCreateRequest,
    TeacherRateResponse,
)
from .types import AccrualStatus, PayrollPeriodStatus

router: APIRouter = APIRouter(tags=["compensation"])


@router.get(
    "/teachers/{teacher_id}/rates",
    response_model=list[TeacherRateResponse],
    summary="Ставки преподавателя",
)
async def get_teacher_rates(
    teacher_id: UUID,
    current_user: User = Depends(require_auth("compensation:read", roles=RATE_READ_ROLES)),
    session: AsyncSession = Depends(get_db_session),
) -> list[TeacherRateResponse]:
    """
    Возвращает ставки преподавателя с проверкой доступа.

    Args:
        teacher_id: UUID преподавателя.
        current_user: Аутентифицированный пользователь.
        session: Асинхронная сессия SQLAlchemy.

    Returns:
        list[TeacherRateResponse]: Ставки преподавателя от новых к старым.

    Raises:
        NotFoundError: Если преподаватель не найден или недоступен пользователю.

    Notes:
        Преподаватель видит только свои ставки, директор — преподавателей
        видимых филиалов, администратор — всех.

    Examples:
        >>> response = client.get(f"/api/v1/teachers/{teacher_id}/rates", headers=headers)
    """
    return await list_teacher_rates(session, current_user, teacher_id)


@router.post(
    "/teachers/{teacher_id}/rates",
    response_model=TeacherRateResponse,
    status_code=status.HTTP_201_CREATED,
    summary="Создание ставки преподавателя",
)
async def post_teacher_rate(
    teacher_id: UUID,
    payload: TeacherRateCreateRequest,
    current_user: User = Depends(require_auth("compensation:write", roles=RATE_WRITE_ROLES)),
    session: AsyncSession = Depends(get_db_session),
) -> TeacherRateResponse:
    """
    Создаёт ставку преподавателя для курса или базовую.

    Args:
        teacher_id: UUID преподавателя.
        payload: Сумма, валюта, курс и срок действия ставки.
        current_user: Администратор.
        session: Асинхронная сессия SQLAlchemy.

    Returns:
        TeacherRateResponse: Созданная ставка.

    Raises:
        NotFoundError: Если преподаватель или курс не найдены.
        UnprocessableError: Если валюта или срок действия некорректны.

    Notes:
        Приоритет применения: ставка для курса, затем базовая (`course_id = null`).

    Examples:
        >>> response = client.post(f"/api/v1/teachers/{teacher_id}/rates", json={...}, headers=admin_headers)
    """
    return await create_teacher_rate(session, current_user, teacher_id, payload)


@router.get(
    "/manager-rules",
    response_model=list[ManagerRuleResponse],
    summary="Правила оплаты менеджеров",
)
async def get_manager_rules(
    branch_id: UUID | None = Query(default=None),
    manager_id: UUID | None = Query(default=None),
    current_user: User = Depends(require_auth("compensation:read", roles=MANAGER_RULE_READ_ROLES)),
    session: AsyncSession = Depends(get_db_session),
) -> list[ManagerRuleResponse]:
    """
    Возвращает правила оплаты менеджеров в доступной области.

    Args:
        branch_id: Необязательный фильтр по филиалу.
        manager_id: Необязательный фильтр по менеджеру.
        current_user: Аутентифицированный пользователь.
        session: Асинхронная сессия SQLAlchemy.

    Returns:
        list[ManagerRuleResponse]: Правила от новых к старым.

    Raises:
        NotFoundError: Если фильтр филиала вне видимой области сотрудника.

    Notes:
        Администратор и директор видят правила видимых филиалов, менеджер —
        только свои правила.

    Examples:
        >>> response = client.get("/api/v1/manager-rules", headers=headers)
    """
    return await list_manager_rules(session, current_user, branch_id=branch_id, manager_id=manager_id)


@router.post(
    "/manager-rules",
    response_model=ManagerRuleResponse,
    status_code=status.HTTP_201_CREATED,
    summary="Создание правила оплаты менеджера",
)
async def post_manager_rule(
    payload: ManagerRuleCreateRequest,
    current_user: User = Depends(require_auth("compensation:write", roles=MANAGER_RULE_WRITE_ROLES)),
    session: AsyncSession = Depends(get_db_session),
) -> ManagerRuleResponse:
    """
    Создаёт правило оплаты менеджера.

    Args:
        payload: Параметры комбинированной ставки менеджера.
        current_user: Администратор.
        session: Асинхронная сессия SQLAlchemy.

    Returns:
        ManagerRuleResponse: Созданное правило.

    Raises:
        NotFoundError: Если менеджер или филиал не найдены.
        ForbiddenError: Если нет `manage`-доступа к филиалу.
        UnprocessableError: Если пользователь не активный менеджер или срок
            действия некорректен.

    Notes:
        Создавать правила может только администратор.

    Examples:
        >>> response = client.post("/api/v1/manager-rules", json={...}, headers=admin_headers)
    """
    return await create_manager_rule(session, current_user, payload)


@router.get(
    "/payroll/accruals",
    response_model=list[PayrollAccrualResponse],
    summary="Начисления ведомости",
)
async def get_payroll_accruals(
    branch_id: UUID | None = Query(default=None),
    recipient_id: UUID | None = Query(default=None),
    payroll_period_id: UUID | None = Query(default=None),
    accrual_status: AccrualStatus | None = Query(default=None, alias="status"),
    current_user: User = Depends(require_auth("compensation:read", roles=ACCRUAL_READ_ROLES)),
    session: AsyncSession = Depends(get_db_session),
) -> list[PayrollAccrualResponse]:
    """
    Возвращает начисления в доступной области с фильтрами.

    Args:
        branch_id: Необязательный фильтр по филиалу.
        recipient_id: Необязательный фильтр по получателю.
        payroll_period_id: Необязательный фильтр по периоду.
        accrual_status: Необязательный фильтр по статусу начисления.
        current_user: Аутентифицированный пользователь.
        session: Асинхронная сессия SQLAlchemy.

    Returns:
        list[PayrollAccrualResponse]: Начисления от новых к старым.

    Raises:
        NotFoundError: Если фильтр филиала вне видимой области сотрудника.

    Notes:
        Администратор/директор видят видимые филиалы, менеджер и преподаватель —
        только свои начисления.

    Examples:
        >>> response = client.get("/api/v1/payroll/accruals", headers=headers)
    """
    return await list_payroll_accruals(
        session,
        current_user,
        branch_id=branch_id,
        recipient_id=recipient_id,
        payroll_period_id=payroll_period_id,
        status=accrual_status,
    )


@router.get(
    "/payroll/periods",
    response_model=list[PayrollPeriodResponse],
    summary="Выплатные периоды",
)
async def get_payroll_periods(
    branch_id: UUID | None = Query(default=None),
    period: str | None = Query(default=None),
    period_status: PayrollPeriodStatus | None = Query(default=None, alias="status"),
    current_user: User = Depends(require_auth("compensation:read", roles=PAYROLL_MANAGE_ROLES)),
    session: AsyncSession = Depends(get_db_session),
) -> list[PayrollPeriodResponse]:
    """
    Возвращает выплатные периоды видимых филиалов.

    Args:
        branch_id: Необязательный фильтр по филиалу.
        period: Необязательный фильтр по периоду `YYYY-MM`.
        period_status: Необязательный фильтр по статусу периода.
        current_user: Администратор или директор.
        session: Асинхронная сессия SQLAlchemy.

    Returns:
        list[PayrollPeriodResponse]: Периоды от новых к старым.

    Raises:
        NotFoundError: Если фильтр филиала вне видимой области сотрудника.

    Notes:
        Периоды создаются автоматически при появлении начислений.

    Examples:
        >>> response = client.get("/api/v1/payroll/periods", headers=director_headers)
    """
    return await list_payroll_periods(
        session,
        current_user,
        branch_id=branch_id,
        period=period,
        status=period_status,
    )


@router.post(
    "/payroll/periods/{period_id}/close",
    response_model=PayrollPeriodResponse,
    summary="Закрытие выплатного периода",
)
async def post_close_payroll_period(
    period_id: UUID,
    current_user: User = Depends(require_auth("compensation:write", roles=PAYROLL_MANAGE_ROLES)),
    session: AsyncSession = Depends(get_db_session),
) -> PayrollPeriodResponse:
    """
    Закрывает выплатной период филиала.

    Args:
        period_id: UUID периода.
        current_user: Администратор или директор филиала.
        session: Асинхронная сессия SQLAlchemy.

    Returns:
        PayrollPeriodResponse: Закрытый период.

    Raises:
        NotFoundError: Если период или филиал не найдены/не видимы.
        ForbiddenError: Если нет `manage`-доступа к филиалу.
        ConflictError: Если период уже закрыт или оплачен (`payroll_period_not_open`).

    Notes:
        Переводит начисления периода `accrued` → `approved`; после закрытия
        начисления периода не изменяются.

    Examples:
        >>> response = client.post(f"/api/v1/payroll/periods/{period_id}/close", headers=director_headers)
    """
    return await close_payroll_period(session, current_user, period_id)


@router.get(
    "/payroll/periods/{period_id}/export",
    response_model=None,
    summary="Выгрузка ведомости периода",
)
async def get_payroll_period_export(
    period_id: UUID,
    export_format: str = Query(default=EXPORT_FORMAT_JSON, alias="format"),
    current_user: User = Depends(require_auth("compensation:read", roles=PAYROLL_MANAGE_ROLES)),
    session: AsyncSession = Depends(get_db_session),
) -> Response:
    """
    Выгружает ведомость периода в JSON или CSV.

    Args:
        period_id: UUID периода.
        export_format: Формат выгрузки `json` или `csv`.
        current_user: Администратор или директор филиала.
        session: Асинхронная сессия SQLAlchemy.

    Returns:
        Response: JSON-массив строк ведомости или CSV-файл с заголовком
        `Content-Disposition: attachment`.

    Raises:
        NotFoundError: Если период или филиал не найдены/не видимы.
        ForbiddenError: Если нет `manage`-доступа к филиалу.
        UnprocessableError: Если формат выгрузки не поддерживается
            (`invalid_export_format`).

    Notes:
        CSV включает заголовок и все начисления периода, включая сторнированные.

    Examples:
        >>> response = client.get(
        ...     f"/api/v1/payroll/periods/{period_id}/export?format=csv",
        ...     headers=director_headers,
        ... )
    """
    normalized: str = export_format.strip().lower()

    if normalized not in {EXPORT_FORMAT_JSON, EXPORT_FORMAT_CSV}:
        raise UnprocessableError("Поддерживаются форматы json и csv.", code="invalid_export_format")

    rows = await build_payroll_export_rows(session, current_user, period_id)

    if normalized == EXPORT_FORMAT_CSV:
        csv_text: str = render_payroll_csv(rows)

        return Response(
            content=csv_text,
            media_type=CSV_EXPORT_MEDIA_TYPE,
            headers={"Content-Disposition": f'attachment; filename="{CSV_EXPORT_FILENAME}"'},
        )

    return JSONResponse(content=[row.model_dump(mode="json") for row in rows])


__all__ = ["router"]
