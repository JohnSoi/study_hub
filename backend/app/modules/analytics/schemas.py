"""
Схемы данных модуля analytics: отчёты по филиалу, группе, студенту, преподавателю и обзор.
"""

from datetime import date, datetime
from uuid import UUID

from pydantic import BaseModel

from app.modules.billing import SubscriptionResponse
from app.modules.groups import GroupStatus, GroupStudentStatus


class AnalyticsPeriodInfo(BaseModel):
    """
    Параметры периода отчёта.

    Attributes:
        from_date: Начальная локальная дата периода.
        to_date: Конечная локальная дата периода.
        timezone: Часовой пояс интерпретации дат (IANA).

    Notes:
        Границы периода включают обе даты в указанном часовом поясе.

    Examples:
        >>> AnalyticsPeriodInfo(from_date=date(2027, 1, 1), to_date=date(2027, 1, 31), timezone="UTC")
    """

    from_date: date
    to_date: date
    timezone: str


class AttendanceStats(BaseModel):
    """
    Агрегированная статистика посещаемости.

    Attributes:
        total_marks: Всего отметок посещаемости.
        present: Количество отметок `present`.
        late: Количество отметок `late`.
        absent: Количество отметок `absent`.
        excused: Количество отметок `excused`.
        makeup_attended: Количество отметок `makeup_attended`.
        attended: Количество засчитанных посещений (present + late + makeup_attended).
        attendance_rate_percent: Доля засчитанных посещений в процентах или `null`.

    Notes:
        Процент считается по всем отметкам периода, включая уважительные пропуски.

    Examples:
        >>> AttendanceStats(
        ...     total_marks=2,
        ...     present=1,
        ...     late=0,
        ...     absent=1,
        ...     excused=0,
        ...     makeup_attended=0,
        ...     attended=1,
        ...     attendance_rate_percent=50.0,
        ... )
    """

    total_marks: int
    present: int
    late: int
    absent: int
    excused: int
    makeup_attended: int
    attended: int
    attendance_rate_percent: float | None


class RevenueStats(BaseModel):
    """
    Агрегированная выручка и оплаты филиала за период.

    Attributes:
        currency: Код валюты ISO 4217.
        invoiced_minor: Сумма выставленных счетов за период.
        invoices_count: Количество выставленных счетов за период.
        payments_minor: Сумма платежей (с учётом отрицательных возвратов) за период.
        payments_count: Количество платежей за период.
        refunds_minor: Сумма возвратов (положительное число) за период.
        net_payments_minor: Итоговые поступления за вычетом возвратов.

    Notes:
        Отчёт доступен только администратору и директору.

    Examples:
        >>> RevenueStats(
        ...     currency="RUB",
        ...     invoiced_minor=100000,
        ...     invoices_count=1,
        ...     payments_minor=50000,
        ...     payments_count=1,
        ...     refunds_minor=0,
        ...     net_payments_minor=50000,
        ... )
    """

    currency: str
    invoiced_minor: int
    invoices_count: int
    payments_minor: int
    payments_count: int
    refunds_minor: int
    net_payments_minor: int


class DebtStats(BaseModel):
    """
    Сводка долгов филиала на текущий момент.

    Attributes:
        currency: Код валюты ISO 4217 филиала.
        overdue_invoices_count: Количество просроченных неоплаченных счетов.
        overdue_amount_minor: Сумма просроченных неоплаченных счетов.
        uncharged_attendances_count: Количество посещений без списания с абонемента
            (учитывается при включённом feature-флаге филиала).
        debt_on_uncharged_attendance_enabled: Признак правила «посещение без оплаты
            создаёт долг».

    Notes:
        Используются данные `get_debts_report` модуля billing.

    Examples:
        >>> DebtStats(
        ...     currency="RUB",
        ...     overdue_invoices_count=0,
        ...     overdue_amount_minor=0,
        ...     uncharged_attendances_count=0,
        ...     debt_on_uncharged_attendance_enabled=False,
        ... )
    """

    currency: str
    overdue_invoices_count: int
    overdue_amount_minor: int
    uncharged_attendances_count: int
    debt_on_uncharged_attendance_enabled: bool


class LeadConversionStats(BaseModel):
    """
    Конверсия лидов филиала за период.

    Attributes:
        leads_total: Всего лидов, созданных за период.
        leads_accepted: Из них перешедших в статус `accepted`.
        conversion_percent: Доля принятых лидов в процентах или `null`.

    Notes:
        Считаются лиды с `created_at` в пределах периода в часовом поясе отчёта.

    Examples:
        >>> LeadConversionStats(leads_total=4, leads_accepted=1, conversion_percent=25.0)
    """

    leads_total: int
    leads_accepted: int
    conversion_percent: float | None


class PlanProgressStats(BaseModel):
    """
    Прогресс группы по темам учебного плана.

    Attributes:
        plan_items_total: Всего тем в плане курса.
        topics_completed: Количество тем, по которым есть проведённое занятие.
        completion_percent: Доля пройденных тем в процентах или `null`.

    Notes:
        Темы считаются в строгом порядке плана; прогресс рассчитывается по всей
        истории группы, без ограничения периодом.

    Examples:
        >>> PlanProgressStats(plan_items_total=4, topics_completed=2, completion_percent=50.0)
    """

    plan_items_total: int
    topics_completed: int
    completion_percent: float | None


class AssignmentStats(BaseModel):
    """
    Статистика заданий и сдач группы за период.

    Attributes:
        assignments_total: Всего заданий группы (на текущий момент).
        submissions_total: Сдач, отправленных за период.
        graded_total: Оценённых сдач среди отправленных за период.
        late_total: Просроченных сдач среди отправленных за период.
        average_score_percent: Средний процент выполнения оценённых сдач или `null`.

    Notes:
        Процент по сдаче — `score / max_score * 100`; учитываются только
        оценённые сдачи (`score IS NOT NULL`).

    Examples:
        >>> AssignmentStats(
        ...     assignments_total=2,
        ...     submissions_total=3,
        ...     graded_total=2,
        ...     late_total=1,
        ...     average_score_percent=85.0,
        ... )
    """

    assignments_total: int
    submissions_total: int
    graded_total: int
    late_total: int
    average_score_percent: float | None


class SubmissionStats(BaseModel):
    """
    Статистика сдач заданий одного студента за период.

    Attributes:
        submissions_total: Сдач, отправленных за период.
        graded_total: Оценённых сдач среди отправленных за период.
        late_total: Просроченных сдач среди отправленных за период.
        average_score_percent: Средний процент выполнения оценённых сдач или `null`.

    Notes:
        Используется отчётом по студенту.

    Examples:
        >>> SubmissionStats(submissions_total=2, graded_total=1, late_total=0, average_score_percent=90.0)
    """

    submissions_total: int
    graded_total: int
    late_total: int
    average_score_percent: float | None


class QuizStats(BaseModel):
    """
    Статистика попыток тестов за период.

    Attributes:
        attempts_total: Всего попыток, начатых за период.
        completed_total: Завершённых попыток с результатом.
        passed_total: Успешных попыток.
        average_score_percent: Средний результат завершённых попыток или `null`.

    Notes:
        Истёкшие и незавершённые попытки учитываются только в `attempts_total`.

    Examples:
        >>> QuizStats(
        ...     attempts_total=3,
        ...     completed_total=2,
        ...     passed_total=1,
        ...     average_score_percent=70.0,
        ... )
    """

    attempts_total: int
    completed_total: int
    passed_total: int
    average_score_percent: float | None


class MakeupStats(BaseModel):
    """
    Статистика отработок, связанных с группой, за период.

    Attributes:
        total: Всего записей на отработку, созданных за период.
        booked: Записей в статусе `booked`.
        attended: Записей в статусе `attended`.
        missed: Записей в статусе `missed`.
        cancelled: Записей в статусе `cancelled`.

    Notes:
        Учитываются заявки по пропускам занятий группы.

    Examples:
        >>> MakeupStats(total=2, booked=1, attended=1, missed=0, cancelled=0)
    """

    total: int
    booked: int
    attended: int
    missed: int
    cancelled: int


class BranchAnalyticsResponse(BaseModel):
    """
    Отчёт по филиалу за период.

    Attributes:
        branch_id: UUID филиала.
        branch_name: Название филиала.
        currency: Код валюты ISO 4217 филиала.
        period: Параметры периода отчёта.
        groups_total: Всего групп филиала.
        active_groups_total: Групп в статусе `recruiting` или `active`.
        capacity_total: Суммарная вместимость активных/набирающих групп.
        active_students_total: Уникальных студентов с активной записью в группах
            активных/набирающих групп филиала.
        occupancy_percent: Заполняемость (`active_students_total / capacity_total`).
        attendance: Статистика посещаемости занятий филиала за период.
        revenue: Выручка по счетам и платежам филиала за период.
        debts: Текущая сводка долгов филиала.
        leads: Конверсия лидов филиала за период.
        teacher_rating_average: Средняя оценка преподавателей филиала за период.
        teacher_ratings_count: Количество оценок преподавателей филиала за период.

    Notes:
        Доступно только администратору и директору видимого филиала.

    Examples:
        >>> BranchAnalyticsResponse(...)
    """

    branch_id: UUID
    branch_name: str
    currency: str
    period: AnalyticsPeriodInfo
    groups_total: int
    active_groups_total: int
    capacity_total: int
    active_students_total: int
    occupancy_percent: float | None
    attendance: AttendanceStats
    revenue: RevenueStats
    debts: DebtStats
    leads: LeadConversionStats
    teacher_rating_average: float | None
    teacher_ratings_count: int


class StudentEnrollmentItem(BaseModel):
    """
    Запись студента в группу в истории переводов.

    Attributes:
        group_id: UUID группы.
        group_title: Название группы.
        course_id: UUID курса группы.
        status: Статус записи студента.
        joined_at: Время зачисления (UTC).
        left_at: Время выбытия (UTC) или `null`.

    Notes:
        История включает все записи студента, включая переведённые и исключённые.

    Examples:
        >>> StudentEnrollmentItem(...)
    """

    group_id: UUID
    group_title: str
    course_id: UUID
    status: GroupStudentStatus
    joined_at: datetime
    left_at: datetime | None


class GroupAnalyticsResponse(BaseModel):
    """
    Отчёт по группе за период.

    Attributes:
        group_id: UUID группы.
        course_id: UUID курса.
        branch_id: UUID филиала.
        title: Название группы.
        status: Статус группы.
        period: Параметры периода отчёта.
        plan_progress: Прогресс группы по темам плана курса.
        attendance: Посещаемость занятий группы за период.
        assignments: Задания и сдачи группы за период.
        quizzes: Попытки тестов группы за период.
        makeups: Отработки по пропускам группы за период.
        lessons_total: Всего занятий группы, начинающихся в периоде.
        lessons_held: Проведённых занятий группы за период.

    Notes:
        Доступно администратору, директору, завучу и преподавателю видимой группы.

    Examples:
        >>> GroupAnalyticsResponse(...)
    """

    group_id: UUID
    course_id: UUID
    branch_id: UUID
    title: str
    status: GroupStatus
    period: AnalyticsPeriodInfo
    plan_progress: PlanProgressStats
    attendance: AttendanceStats
    assignments: AssignmentStats
    quizzes: QuizStats
    makeups: MakeupStats
    lessons_total: int
    lessons_held: int


class StudentRatingStats(BaseModel):
    """
    Статистика оценок преподавателей, выставленных студентом за период.

    Attributes:
        ratings_given_count: Количество оценок, созданных/обновлённых за период.
        average_rating_given: Средняя выставленная оценка или `null`.

    Notes:
        Учитываются только числовые оценки; комментарии не раскрываются.

    Examples:
        >>> StudentRatingStats(ratings_given_count=2, average_rating_given=4.5)
    """

    ratings_given_count: int
    average_rating_given: float | None


class StudentAnalyticsResponse(BaseModel):
    """
    Отчёт по студенту за период.

    Attributes:
        student_id: UUID студента.
        period: Параметры периода отчёта.
        attendance: Посещаемость занятий студента за период.
        submissions: Сдачи заданий студента за период.
        quizzes: Попытки тестов студента за период.
        ratings: Оценки преподавателей, выставленные студентом за период.
        subscriptions: Все абонементы студента.
        active_subscriptions_count: Количество активных абонементов.
        lessons_remaining_total: Суммарный остаток занятий по активным абонементам.
        group_history: История записей студента в группы (включая переводы).
        transfers_count: Количество записей в статусе `transferred`.

    Notes:
        Доступно администратору/директору видимого студента, самому студенту и
        его подтверждённому родителю. Преподаватели и менеджеры получают `403`.

    Examples:
        >>> StudentAnalyticsResponse(...)
    """

    student_id: UUID
    period: AnalyticsPeriodInfo
    attendance: AttendanceStats
    submissions: SubmissionStats
    quizzes: QuizStats
    ratings: StudentRatingStats
    subscriptions: list[SubscriptionResponse]
    active_subscriptions_count: int
    lessons_remaining_total: int
    group_history: list[StudentEnrollmentItem]
    transfers_count: int


class TeacherAccrualSummary(BaseModel):
    """
    Сумма начислений преподавателя в разрезе валюты.

    Attributes:
        currency: Код валюты ISO 4217.
        amount_minor: Сумма начислений в минорных единицах.
        count: Количество начислений.

    Notes:
        Сторнированные начисления (`reversed`) не включаются.

    Examples:
        >>> TeacherAccrualSummary(currency="RUB", amount_minor=7000, count=1)
    """

    currency: str
    amount_minor: int
    count: int


class TeacherAnalyticsResponse(BaseModel):
    """
    Отчёт по преподавателю за период.

    Attributes:
        teacher_id: UUID преподавателя.
        period: Параметры периода отчёта.
        lessons_total: Всего занятий преподавателя, начинающихся в периоде.
        lessons_held: Проведённых занятий преподавателя за период.
        teaching_hours: Часы проведённых занятий за период.
        active_groups_total: Количество групп с активным назначением преподавателя.
        attendance: Посещаемость занятий преподавателя за период.
        accruals_count: Количество не сторнированных начислений за период.
        accruals_total_minor: Сумма не сторнированных начислений за период.
        accruals_by_currency: Суммы начислений в разрезе валют.
        rating_average: Средняя оценка преподавателя (все актуальные оценки).
        ratings_count: Количество оценок преподавателя.

    Notes:
        Доступно администратору, директору/завучу своей области и самому
        преподавателю (без чужих данных).

    Examples:
        >>> TeacherAnalyticsResponse(...)
    """

    teacher_id: UUID
    period: AnalyticsPeriodInfo
    lessons_total: int
    lessons_held: int
    teaching_hours: float
    active_groups_total: int
    attendance: AttendanceStats
    accruals_count: int
    accruals_total_minor: int
    accruals_by_currency: list[TeacherAccrualSummary]
    rating_average: float | None
    ratings_count: int


class OverviewAnalyticsResponse(BaseModel):
    """
    Сводный обзор по всем видимым филиалам за период.

    Attributes:
        period: Параметры периода отчёта.
        branches_total: Количество видимых филиалов.
        groups_total: Всего групп в видимых филиалах.
        active_groups_total: Групп в статусе `recruiting` или `active`.
        capacity_total: Суммарная вместимость активных/набирающих групп.
        active_students_total: Уникальных активных студентов в филиалах.
        occupancy_percent: Заполняемость активных/набирающих групп.
        attendance: Посещаемость занятий видимых филиалов за период.
        revenue_by_currency: Выручка по валютам видимых филиалов за период.
        debts_by_currency: Текущие долги по валютам видимых филиалов.
        leads: Конверсия лидов видимых филиалов за период.
        teacher_rating_average: Средняя оценка преподавателей за период.
        teacher_ratings_count: Количество оценок преподавателей за период.

    Notes:
        Доступно только администратору и директору; выручка и долги
        группируются по валютам филиалов.

    Examples:
        >>> OverviewAnalyticsResponse(...)
    """

    period: AnalyticsPeriodInfo
    branches_total: int
    groups_total: int
    active_groups_total: int
    capacity_total: int
    active_students_total: int
    occupancy_percent: float | None
    attendance: AttendanceStats
    revenue_by_currency: list[RevenueStats]
    debts_by_currency: list[DebtStats]
    leads: LeadConversionStats
    teacher_rating_average: float | None
    teacher_ratings_count: int


__all__ = [
    "AnalyticsPeriodInfo",
    "AssignmentStats",
    "AttendanceStats",
    "BranchAnalyticsResponse",
    "DebtStats",
    "GroupAnalyticsResponse",
    "LeadConversionStats",
    "MakeupStats",
    "OverviewAnalyticsResponse",
    "PlanProgressStats",
    "QuizStats",
    "RevenueStats",
    "StudentAnalyticsResponse",
    "StudentEnrollmentItem",
    "StudentRatingStats",
    "SubmissionStats",
    "TeacherAccrualSummary",
    "TeacherAnalyticsResponse",
]
