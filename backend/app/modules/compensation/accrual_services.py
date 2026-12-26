"""
Сервисы начислений и выплатных периодов модуля compensation.
"""

import csv
import io
from datetime import UTC, datetime
from decimal import Decimal
from typing import Any
from uuid import UUID

from sqlalchemy import select, update
from sqlalchemy.ext.asyncio import AsyncSession

from app.core import AuditEvent, ConflictError, log_audit
from app.modules.groups import GroupStudent, GroupStudentStatus
from app.modules.identity import User
from app.modules.organization import get_branch_by_id, resolve_visible_branches

from .access import (
    find_active_manager_rule,
    get_manageable_payroll_period,
    get_visible_payroll_branch,
    list_accruals_for_actor,
)
from .consts import (
    ACCRUAL_STATUS_ACCRUED,
    ACCRUAL_STATUS_APPROVED,
    ACCRUAL_STATUS_REVERSED,
    PAYROLL_PERIOD_CLOSED_STATUS,
    PAYROLL_PERIOD_OPEN_STATUS,
)
from .models import PayrollAccrual, PayrollPeriod
from .rate_services import resolve_teacher_rate
from .schemas import PayrollAccrualResponse, PayrollExportRow, PayrollPeriodResponse
from .types import AccrualSourceType, AccrualStatus, PayrollPeriodStatus, RecipientType
from .utils import (
    add_months,
    apply_percent_bp,
    apply_rate_coefficient,
    format_period_key,
    normalize_compensation_utc,
)


async def ensure_period_for_accrual(
    session: AsyncSession,
    branch_id: UUID,
    period_key: str,
) -> PayrollPeriod | None:
    """
    Возвращает открытый выплатной период филиала за месяц или создаёт его.

    Args:
        session: Асинхронная сессия SQLAlchemy.
        branch_id: UUID филиала.
        period_key: Период в формате `YYYY-MM`.

    Returns:
        PayrollPeriod | None: Открытый период или `None`, если период уже закрыт.

    Notes:
        Закрытые и оплаченные периоды не изменяются: начисление остаётся без
        привязки к периоду.

    Examples:
        >>> period = await ensure_period_for_accrual(session, branch_id, "2027-03")
    """
    statement: Any = select(PayrollPeriod).where(
        PayrollPeriod.branch_id == branch_id,
        PayrollPeriod.period == period_key,
    )
    result: Any = await session.execute(statement)
    existing: PayrollPeriod | None = result.scalar_one_or_none()

    if existing is not None:
        if existing.status != PAYROLL_PERIOD_OPEN_STATUS:
            return None

        return existing

    period: PayrollPeriod = PayrollPeriod(
        branch_id=branch_id,
        period=period_key,
        status=PAYROLL_PERIOD_OPEN_STATUS,
    )
    session.add(period)
    await session.flush()

    return period


async def create_payroll_accrual(
    session: AsyncSession,
    *,
    recipient_id: UUID,
    recipient_type: RecipientType,
    branch_id: UUID,
    source_type: AccrualSourceType,
    source_id: UUID,
    amount_minor: int,
    currency: str,
    at_time: datetime,
) -> PayrollAccrual | None:
    """
    Создаёт начисление с защитой от дубля и привязкой к открытому периоду.

    Args:
        session: Асинхронная сессия SQLAlchemy.
        recipient_id: UUID получателя начисления.
        recipient_type: Тип получателя (преподаватель или менеджер).
        branch_id: UUID филиала.
        source_type: Тип источника начисления.
        source_id: UUID сущности-источника.
        amount_minor: Сумма начисления в минорных единицах.
        currency: Код валюты ISO 4217.
        at_time: Момент источника для выбора выплатного периода.

    Returns:
        PayrollAccrual | None: Созданное начисление или `None` при нулевой сумме
        либо наличии дубля.

    Notes:
        Дубль определяется по тройке «получатель — тип источника — источник».
        Выполняет `flush` без `commit`.

    Examples:
        >>> accrual = await create_payroll_accrual(session, ...)
    """

    if amount_minor == 0:
        return None

    duplicate_stmt: Any = (
        select(PayrollAccrual.id)
        .where(
            PayrollAccrual.recipient_id == recipient_id,
            PayrollAccrual.recipient_type == recipient_type.value,
            PayrollAccrual.source_type == source_type.value,
            PayrollAccrual.source_id == source_id,
        )
        .limit(1)
    )
    duplicate_result: Any = await session.execute(duplicate_stmt)

    if duplicate_result.scalar_one_or_none() is not None:
        return None

    period_key: str = format_period_key(at_time)
    period: PayrollPeriod | None = await ensure_period_for_accrual(session, branch_id, period_key)
    accrual: PayrollAccrual = PayrollAccrual(
        recipient_id=recipient_id,
        recipient_type=recipient_type.value,
        branch_id=branch_id,
        source_type=source_type.value,
        source_id=source_id,
        amount_minor=amount_minor,
        currency=currency,
        status=ACCRUAL_STATUS_ACCRUED,
        payroll_period_id=period.id if period is not None else None,
    )
    session.add(accrual)
    await session.flush()

    return accrual


async def accrue_teacher_lesson(
    session: AsyncSession,
    *,
    teacher_id: UUID | None,
    lesson_id: UUID,
    course_id: UUID,
    branch_id: UUID,
    rate_coefficient: Decimal,
    lesson_starts_at: datetime,
) -> PayrollAccrual | None:
    """
    Начисляет преподавателю за проведённое занятие по его ставке.

    Args:
        session: Асинхронная сессия SQLAlchemy.
        teacher_id: UUID преподавателя занятия или `None`.
        lesson_id: UUID занятия.
        course_id: UUID курса группы.
        branch_id: UUID филиала группы.
        rate_coefficient: Коэффициент ставки группы.
        lesson_starts_at: Время начала занятия (UTC).

    Returns:
        PayrollAccrual | None: Созданное начисление или `None`.

    Raises:
        Exception: Не выбрасывает явно; ошибки БД пробрасываются.

    Notes:
        Ставка выбирается по приоритету курс → базовая и умножается на
        коэффициент группы с банковским округлением. Дубль по занятию не
        создаётся. Выполняет `flush` без `commit`.

    Examples:
        >>> accrual = await accrue_teacher_lesson(session, teacher_id=teacher_id, ...)
    """

    if teacher_id is None:
        return None

    at_time: datetime = normalize_compensation_utc(lesson_starts_at)
    rate = await resolve_teacher_rate(session, teacher_id, course_id, at_time)

    if rate is None:
        return None

    amount_minor: int = apply_rate_coefficient(rate.amount_minor, rate_coefficient)

    if amount_minor <= 0:
        return None

    return await create_payroll_accrual(
        session,
        recipient_id=teacher_id,
        recipient_type=RecipientType.TEACHER,
        branch_id=branch_id,
        source_type=AccrualSourceType.LESSON,
        source_id=lesson_id,
        amount_minor=amount_minor,
        currency=rate.currency,
        at_time=at_time,
    )


async def accrue_manager_accepted_lead(
    session: AsyncSession,
    *,
    lead_id: UUID,
    manager_id: UUID | None,
    branch_id: UUID,
    at_time: datetime | None = None,
) -> PayrollAccrual | None:
    """
    Начисляет менеджеру фикс за принятого студента.

    Args:
        session: Асинхронная сессия SQLAlchemy.
        lead_id: UUID принятого лида.
        manager_id: UUID назначенного менеджера или `None`.
        branch_id: UUID филиала лида.
        at_time: Необязательный момент начисления.

    Returns:
        PayrollAccrual | None: Созданное начисление или `None`, если менеджера
        или правила с фиксом нет.

    Notes:
        Выполняет `flush` без `commit`; валюта берётся из филиала.

    Examples:
        >>> accrual = await accrue_manager_accepted_lead(
        ...     session,
        ...     lead_id=lead.id,
        ...     manager_id=manager_id,
        ...     branch_id=branch_id,
        ... )
    """

    if manager_id is None:
        return None

    moment: datetime = normalize_compensation_utc(at_time) if at_time is not None else datetime.now(UTC)
    rule = await find_active_manager_rule(session, manager_id, branch_id, moment)

    if rule is None or rule.fixed_per_accepted_minor <= 0:
        return None

    branch = await get_branch_by_id(session, branch_id)

    if branch is None:
        return None

    return await create_payroll_accrual(
        session,
        recipient_id=manager_id,
        recipient_type=RecipientType.MANAGER,
        branch_id=branch_id,
        source_type=AccrualSourceType.ACCEPTED_LEAD,
        source_id=lead_id,
        amount_minor=rule.fixed_per_accepted_minor,
        currency=branch.currency,
        at_time=moment,
    )


async def accrue_manager_first_payment(
    session: AsyncSession,
    *,
    payment_id: UUID,
    student_id: UUID,
    branch_id: UUID,
    amount_minor: int,
    currency: str,
    at_time: datetime | None = None,
) -> PayrollAccrual | None:
    """
    Начисляет менеджеру процент от первого платежа принятого студента.

    Args:
        session: Асинхронная сессия SQLAlchemy.
        payment_id: UUID платежа.
        student_id: UUID студента.
        branch_id: UUID филиала счёта.
        amount_minor: Сумма платежа в минорных единицах.
        currency: Код валюты ISO 4217.
        at_time: Необязательный момент начисления.

    Returns:
        PayrollAccrual | None: Созданное начисление или `None`, если у студента
        нет принятого лида с менеджером или нет правила с процентом.

    Notes:
        Процент задаётся в базисных пунктах и округляется банковским способом.
        Выполняет `flush` без `commit`.

    Examples:
        >>> accrual = await accrue_manager_first_payment(session, payment_id=payment.id, ...)
    """

    if amount_minor <= 0:
        return None

    from app.modules.crm import Lead

    lead_stmt: Any = (
        select(Lead)
        .where(
            Lead.student_id == student_id,
            Lead.status == "accepted",
            Lead.assigned_manager_id.is_not(None),
        )
        .order_by(Lead.updated_at.desc())
        .limit(1)
    )
    lead_result: Any = await session.execute(lead_stmt)
    lead: Any | None = lead_result.scalar_one_or_none()

    if lead is None or lead.assigned_manager_id is None:
        return None

    moment: datetime = normalize_compensation_utc(at_time) if at_time is not None else datetime.now(UTC)
    rule = await find_active_manager_rule(session, lead.assigned_manager_id, branch_id, moment)

    if rule is None or rule.percent_first_payment_bp <= 0:
        return None

    bonus_amount: int = apply_percent_bp(amount_minor, rule.percent_first_payment_bp)

    if bonus_amount <= 0:
        return None

    return await create_payroll_accrual(
        session,
        recipient_id=lead.assigned_manager_id,
        recipient_type=RecipientType.MANAGER,
        branch_id=branch_id,
        source_type=AccrualSourceType.FIRST_PAYMENT,
        source_id=payment_id,
        amount_minor=bonus_amount,
        currency=currency,
        at_time=moment,
    )


async def reverse_first_payment_accruals(
    session: AsyncSession,
    payment_ids: list[UUID],
    actor_id: UUID | None,
) -> int:
    """
    Сторнирует начисления за первый платёж при возврате.

    Args:
        session: Асинхронная сессия SQLAlchemy.
        payment_ids: UUID платежей счёта (включая исходный первый платёж).
        actor_id: UUID сотрудника, оформившего возврат.

    Returns:
        int: Количество сторнированных начислений.

    Notes:
        В открытом периоде начисление переводится в `reversed`. Если период
        закрыт, создаётся компенсирующее начисление `adjustment` с отрицательной
        суммой в текущем открытом периоде. Выполняет `flush` без `commit`.

    Examples:
        >>> reversed_count = await reverse_first_payment_accruals(session, payment_ids, actor.id)
    """

    if not payment_ids:
        return 0

    statement: Any = select(PayrollAccrual).where(
        PayrollAccrual.source_type == AccrualSourceType.FIRST_PAYMENT.value,
        PayrollAccrual.source_id.in_(payment_ids),
        PayrollAccrual.status != ACCRUAL_STATUS_REVERSED,
    )
    result: Any = await session.execute(statement)
    accruals: list[PayrollAccrual] = list(result.scalars().all())
    reversed_count: int = 0
    now: datetime = datetime.now(UTC)

    for accrual in accruals:
        period: PayrollPeriod | None = None

        if accrual.payroll_period_id is not None:
            period_stmt: Any = select(PayrollPeriod).where(PayrollPeriod.id == accrual.payroll_period_id)
            period_result: Any = await session.execute(period_stmt)
            period = period_result.scalar_one_or_none()

        if period is None or period.status == PAYROLL_PERIOD_OPEN_STATUS:
            accrual.status = ACCRUAL_STATUS_REVERSED
            reversed_count += 1
            continue

        adjustment: PayrollAccrual | None = await create_payroll_accrual(
            session,
            recipient_id=accrual.recipient_id,
            recipient_type=RecipientType(accrual.recipient_type),
            branch_id=accrual.branch_id,
            source_type=AccrualSourceType.ADJUSTMENT,
            source_id=accrual.source_id,
            amount_minor=-accrual.amount_minor,
            currency=accrual.currency,
            at_time=now,
        )

        if adjustment is not None:
            reversed_count += 1

    await session.flush()

    return reversed_count


async def process_retention_bonuses(session: AsyncSession, now: datetime | None = None) -> int:
    """
    Начисляет бонусы за удержание студентам после срока `retention_months`.

    Args:
        session: Асинхронная сессия SQLAlchemy.
        now: Необязательный текущий момент UTC.

    Returns:
        int: Количество созданных начислений.

    Notes:
        Бонус начисляется единовременно принятому лиду, если студент всё ещё
        активен в группе и с даты зачисления прошло не меньше `retention_months`
        месяцев; повторное начисление по тому же лиду не создаётся.

    Examples:
        >>> created = await process_retention_bonuses(session)
    """

    from app.modules.crm import Lead

    moment: datetime = normalize_compensation_utc(now) if now is not None else datetime.now(UTC)
    statement: Any = (
        select(Lead)
        .where(
            Lead.status == "accepted",
            Lead.student_id.is_not(None),
            Lead.assigned_manager_id.is_not(None),
            Lead.branch_id.is_not(None),
        )
        .order_by(Lead.updated_at)
    )
    result: Any = await session.execute(statement)
    leads: list[Any] = list(result.scalars().all())
    created_count: int = 0

    for lead in leads:
        created: PayrollAccrual | None = await process_single_retention_lead(session, lead, moment)

        if created is not None:
            created_count += 1

    if created_count:
        await session.commit()

    return created_count


async def process_single_retention_lead(
    session: AsyncSession,
    lead: Any,
    moment: datetime,
) -> PayrollAccrual | None:
    """
    Проверяет и начисляет бонус за удержание по одному принятому лиду.

    Args:
        session: Асинхронная сессия SQLAlchemy.
        lead: ORM-модель принятого лида.
        moment: Текущий момент UTC.

    Returns:
        PayrollAccrual | None: Созданное начисление или `None`.

    Notes:
        Дата зачисления берётся из самой ранней записи `group_students`
        студента; требуется наличие хотя бы одной активной записи.

    Examples:
        >>> accrual = await process_single_retention_lead(session, lead, moment)
    """

    if lead.assigned_manager_id is None or lead.branch_id is None or lead.student_id is None:
        return None

    rule = await find_active_manager_rule(session, lead.assigned_manager_id, lead.branch_id, moment)

    if rule is None or rule.retention_bonus_minor <= 0:
        return None

    joined_at: datetime | None = await get_student_first_joined_at(session, lead.student_id)

    if joined_at is None:
        return None

    if moment < add_months(joined_at, rule.retention_months):
        return None

    active: bool = await student_has_active_enrollment(session, lead.student_id)

    if not active:
        return None

    branch = await get_branch_by_id(session, lead.branch_id)

    if branch is None:
        return None

    return await create_payroll_accrual(
        session,
        recipient_id=lead.assigned_manager_id,
        recipient_type=RecipientType.MANAGER,
        branch_id=lead.branch_id,
        source_type=AccrualSourceType.RETENTION,
        source_id=lead.id,
        amount_minor=rule.retention_bonus_minor,
        currency=branch.currency,
        at_time=moment,
    )


async def get_student_first_joined_at(session: AsyncSession, student_id: UUID) -> datetime | None:
    """
    Возвращает дату самого раннего зачисления студента в группу.

    Args:
        session: Асинхронная сессия SQLAlchemy.
        student_id: UUID студента.

    Returns:
        datetime | None: Время зачисления (UTC) или `None`, если записей нет.

    Notes:
        Используется расчётом срока удержания для бонуса менеджера.

    Examples:
        >>> joined_at = await get_student_first_joined_at(session, student_id)
    """
    statement: Any = (
        select(GroupStudent.joined_at)
        .where(GroupStudent.student_id == student_id)
        .order_by(GroupStudent.joined_at)
        .limit(1)
    )
    result: Any = await session.execute(statement)
    joined_at: datetime | None = result.scalar_one_or_none()

    return normalize_compensation_utc(joined_at) if joined_at is not None else None


async def student_has_active_enrollment(session: AsyncSession, student_id: UUID) -> bool:
    """
    Проверяет наличие активной записи студента хотя бы в одной группе.

    Args:
        session: Асинхронная сессия SQLAlchemy.
        student_id: UUID студента.

    Returns:
        bool: `True`, если есть активная запись `group_students`.

    Notes:
        Используется условием удержания студента.

    Examples:
        >>> active = await student_has_active_enrollment(session, student_id)
    """
    statement: Any = (
        select(GroupStudent.id)
        .where(
            GroupStudent.student_id == student_id,
            GroupStudent.status == GroupStudentStatus.ACTIVE.value,
        )
        .limit(1)
    )
    result: Any = await session.execute(statement)

    return result.scalar_one_or_none() is not None


async def list_payroll_accruals(
    session: AsyncSession,
    actor: User,
    *,
    branch_id: UUID | None = None,
    recipient_id: UUID | None = None,
    payroll_period_id: UUID | None = None,
    status: AccrualStatus | None = None,
) -> list[PayrollAccrualResponse]:
    """
    Возвращает начисления в доступной области с фильтрами.

    Args:
        session: Асинхронная сессия SQLAlchemy.
        actor: Аутентифицированный пользователь.
        branch_id: Необязательный фильтр по филиалу.
        recipient_id: Необязательный фильтр по получателю.
        payroll_period_id: Необязательный фильтр по периоду.
        status: Необязательный фильтр по статусу.

    Returns:
        list[PayrollAccrualResponse]: Начисления от новых к старым.

    Raises:
        NotFoundError: Если фильтр филиала вне видимой области сотрудника.

    Notes:
        Менеджер и преподаватель видят только свои начисления.

    Examples:
        >>> accruals = await list_payroll_accruals(session, actor)
    """
    accruals: list[PayrollAccrual] = await list_accruals_for_actor(
        session,
        actor,
        branch_id=branch_id,
        recipient_id=recipient_id,
        payroll_period_id=payroll_period_id,
        status=status.value if status is not None else None,
    )

    return [PayrollAccrualResponse.model_validate(item) for item in accruals]


async def list_payroll_periods(
    session: AsyncSession,
    actor: User,
    *,
    branch_id: UUID | None = None,
    period: str | None = None,
    status: PayrollPeriodStatus | None = None,
) -> list[PayrollPeriodResponse]:
    """
    Возвращает выплатные периоды видимых филиалов.

    Args:
        session: Асинхронная сессия SQLAlchemy.
        actor: Администратор или директор.
        branch_id: Необязательный фильтр по филиалу.
        period: Необязательный фильтр по периоду `YYYY-MM`.
        status: Необязательный фильтр по статусу периода.

    Returns:
        list[PayrollPeriodResponse]: Периоды от новых к старым.

    Raises:
        NotFoundError: Если фильтр филиала вне видимой области сотрудника.

    Notes:
        Фильтрация по видимым филиалам выполняется через `resolve_visible_branches`.

    Examples:
        >>> periods = await list_payroll_periods(session, actor)
    """
    statement: Any = select(PayrollPeriod)

    if branch_id is not None:
        await get_visible_payroll_branch(session, actor, branch_id)
        statement = statement.where(PayrollPeriod.branch_id == branch_id)
    else:
        scope = await resolve_visible_branches(session, actor)
        statement = statement.where(PayrollPeriod.branch_id.in_(scope.visible))

    if period is not None:
        statement = statement.where(PayrollPeriod.period == period)

    if status is not None:
        statement = statement.where(PayrollPeriod.status == status.value)

    statement = statement.order_by(PayrollPeriod.period.desc(), PayrollPeriod.created_at.desc())
    result: Any = await session.execute(statement)

    return [PayrollPeriodResponse.model_validate(item) for item in result.scalars().all()]


async def close_payroll_period(
    session: AsyncSession,
    actor: User,
    period_id: UUID,
) -> PayrollPeriodResponse:
    """
    Закрывает выплатной период филиала.

    Args:
        session: Асинхронная сессия SQLAlchemy.
        actor: Администратор или директор филиала.
        period_id: UUID периода.

    Returns:
        PayrollPeriodResponse: Закрытый период.

    Raises:
        NotFoundError: Если период или филиал не найдены/не видимы.
        ForbiddenError: Если нет `manage`-доступа к филиалу.
        ConflictError: Если период уже закрыт или оплачен (`payroll_period_not_open`).

    Notes:
        Переводит все начисления периода из `accrued` в `approved`; после
        закрытия начисления периода не изменяются.

    Examples:
        >>> period = await close_payroll_period(session, actor, period_id)
    """
    period: PayrollPeriod = await get_manageable_payroll_period(session, actor, period_id)

    if period.status != PAYROLL_PERIOD_OPEN_STATUS:
        raise ConflictError("Выплатной период уже закрыт.", code="payroll_period_not_open")

    period.status = PAYROLL_PERIOD_CLOSED_STATUS
    period.closed_at = datetime.now(UTC)
    period.closed_by = actor.id
    await session.execute(
        update(PayrollAccrual)
        .where(
            PayrollAccrual.payroll_period_id == period.id,
            PayrollAccrual.status == ACCRUAL_STATUS_ACCRUED,
        )
        .values(status=ACCRUAL_STATUS_APPROVED)
    )
    await session.commit()
    await session.refresh(period)
    log_audit(
        AuditEvent.PAYROLL_PERIOD_CLOSED,
        actor_id=actor.id,
        branch_id=period.branch_id,
        entity_type="payroll_period",
        entity_id=period.id,
        details={"period": period.period},
    )

    return PayrollPeriodResponse.model_validate(period)


async def build_payroll_export_rows(
    session: AsyncSession,
    actor: User,
    period_id: UUID,
) -> list[PayrollExportRow]:
    """
    Готовит строки выгрузки ведомости закрытого или открытого периода.

    Args:
        session: Асинхронная сессия SQLAlchemy.
        actor: Администратор или директор филиала.
        period_id: UUID периода.

    Returns:
        list[PayrollExportRow]: Строки ведомости в стабильном порядке.

    Raises:
        NotFoundError: Если период или филиал не найдены/не видимы.
        ForbiddenError: Если нет `manage`-доступа к филиалу.

    Notes:
        В выгрузку попадают все начисления периода, включая сторнированные,
        чтобы бухгалтерия видела полную картину.

    Examples:
        >>> rows = await build_payroll_export_rows(session, actor, period_id)
    """
    period: PayrollPeriod = await get_manageable_payroll_period(session, actor, period_id)
    statement: Any = (
        select(PayrollAccrual)
        .where(PayrollAccrual.payroll_period_id == period.id)
        .order_by(PayrollAccrual.created_at, PayrollAccrual.id)
    )
    result: Any = await session.execute(statement)
    accruals: list[PayrollAccrual] = list(result.scalars().all())

    return [
        PayrollExportRow(
            accrual_id=item.id,
            recipient_id=item.recipient_id,
            recipient_type=RecipientType(item.recipient_type),
            source_type=AccrualSourceType(item.source_type),
            source_id=item.source_id,
            amount_minor=item.amount_minor,
            currency=item.currency,
            status=AccrualStatus(item.status),
            created_at=item.created_at,
        )
        for item in accruals
    ]


def render_payroll_csv(rows: list[PayrollExportRow]) -> str:
    """
    Формирует CSV-выгрузку ведомости.

    Args:
        rows: Строки ведомости.

    Returns:
        str: CSV-текст с заголовком и строками ведомости.

    Notes:
        Разделитель — запятая; переводы строк — `\\n`; используется `csv.writer`
        с экранированием значений.

    Examples:
        >>> csv_text = render_payroll_csv(rows)
    """
    buffer: io.StringIO = io.StringIO()
    writer: Any = csv.writer(buffer, lineterminator="\n")
    writer.writerow(
        [
            "accrual_id",
            "recipient_id",
            "recipient_type",
            "source_type",
            "source_id",
            "amount_minor",
            "currency",
            "status",
            "created_at",
        ]
    )

    for row in rows:
        writer.writerow(
            [
                str(row.accrual_id),
                str(row.recipient_id),
                row.recipient_type.value,
                row.source_type.value,
                str(row.source_id),
                row.amount_minor,
                row.currency,
                row.status.value,
                row.created_at.isoformat(),
            ]
        )

    return buffer.getvalue()


__all__ = [
    "accrue_manager_accepted_lead",
    "accrue_manager_first_payment",
    "accrue_teacher_lesson",
    "build_payroll_export_rows",
    "close_payroll_period",
    "create_payroll_accrual",
    "ensure_period_for_accrual",
    "get_student_first_joined_at",
    "list_payroll_accruals",
    "list_payroll_periods",
    "process_retention_bonuses",
    "process_single_retention_lead",
    "render_payroll_csv",
    "reverse_first_payment_accruals",
    "student_has_active_enrollment",
]
