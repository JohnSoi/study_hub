"""
Пользовательские типы и перечисления ядра приложения.
"""

from enum import StrEnum


class TokenType(StrEnum):
    """
    Тип JWT-токена.

    Notes:
        Используется в claim `type` и при проверке ожидаемого типа в `decode_token`.

    Examples:
        >>> TokenType.ACCESS.value
        'access'
    """

    ACCESS = "access"
    REFRESH = "refresh"


class UserRole(StrEnum):
    """
    Основная роль пользователя StudyHub.

    Notes:
        У пользователя одна основная роль; совмещение выражается назначениями.

    Examples:
        >>> UserRole.STUDENT.value
        'student'
    """

    STUDENT = "student"
    TEACHER = "teacher"
    ADMIN = "admin"
    PARENT = "parent"
    DIRECTOR = "director"
    ACADEMIC_HEAD = "academic_head"
    MANAGER = "manager"


class CreatedVia(StrEnum):
    """
    Источник создания сущности.

    Notes:
        Сущности, созданные через MCP, помечаются значением `mcp`.

    Examples:
        >>> CreatedVia.MCP.value
        'mcp'
    """

    WEB = "web"
    API = "api"
    MCP = "mcp"
    CLI = "cli"
    SYSTEM = "system"


class LessonFormat(StrEnum):
    """
    Формат проведения занятия или занятия в шаблоне расписания.

    Notes:
        Для формата `online` требуется ссылка на видеоконференцию.

    Examples:
        >>> LessonFormat.ONLINE.value
        'online'
    """

    OFFLINE = "offline"
    ONLINE = "online"


class Locale(StrEnum):
    """
    Локаль переводимых полей и интерфейсных текстов.

    Notes:
        Первая версия поддерживает `ru` и `en` с фолбэком на `ru`.

    Examples:
        >>> Locale.RU.value
        'ru'
    """

    RU = "ru"
    EN = "en"


class RateLimitScope(StrEnum):
    """
    Сценарий применения rate limiting.

    Notes:
        Значение используется для выбора префикса Redis-ключа из
        `RATE_LIMIT_KEY_PREFIXES`.

    Examples:
        >>> RateLimitScope.AUTH.value
        'auth'
    """

    PUBLIC = "public"
    AUTH = "auth"
    USER = "user"
    API_KEY = "api_key"
    API_KEY_CREATE = "api_key_create"
    UPLOAD = "upload"
    QUIZ_START = "quiz_start"
    REQUEST = "request"
    MAKEUP = "makeup"
    PASSWORD_ATTEMPT = "password_attempt"
    REDIRECT = "redirect"
    LEAD = "lead"


class AuditActorType(StrEnum):
    """
    Тип субъекта, выполнившего действие для аудита.

    Notes:
        Для обычных пользователей используется `user`; фоновые задачи и
        системные события — `system`; зарезервированы `api_key` и `mcp`.

    Examples:
        >>> AuditActorType.USER.value
        'user'
    """

    USER = "user"
    API_KEY = "api_key"
    MCP = "mcp"
    SYSTEM = "system"


class AuditResult(StrEnum):
    """
    Результат действия в записи аудита.

    Notes:
        Успешные действия пишутся с `success`, отказы/ошибки — с `failure`.

    Examples:
        >>> AuditResult.SUCCESS.value
        'success'
    """

    SUCCESS = "success"
    FAILURE = "failure"


class AuditEvent(StrEnum):
    """
    Имена значимых событий аудита StudyHub (§17).

    Notes:
        Значения совпадают с именами событий из `spec.md` §17;
        `api_key.*` и `mcp.*` зарезервированы для отложенных интеграций.

    Examples:
        >>> AuditEvent.COURSE_CREATED.value
        'course.created'
    """

    AUTH_REGISTER = "auth.register"
    AUTH_LOGIN = "auth.login"
    AUTH_LOGOUT = "auth.logout"
    AUTH_DEVICE_REVOKED = "auth.device_revoked"
    BRANCH_CREATED = "branch.created"
    BRANCH_UPDATED = "branch.updated"
    BRANCH_CLOSURE_SET = "branch.closure_set"
    BRANCH_CLOSURE_BLOCKED = "branch.closure_blocked"
    BRANCH_REOPENED = "branch.reopened"
    STAFF_CREATED = "staff.created"
    STAFF_ACCESS_CHANGED = "staff.access_changed"
    COURSE_CREATED = "course.created"
    COURSE_UPDATED = "course.updated"
    COURSE_VISIBILITY_CHANGED = "course.visibility_changed"
    COURSE_PLAN_CHANGED = "course.plan_changed"
    GROUP_CREATED = "group.created"
    GROUP_STATUS_CHANGED = "group.status_changed"
    GROUP_TEACHER_CHANGED = "group.teacher_changed"
    GROUP_ACADEMIC_HEAD_CHANGED = "group.academic_head_changed"
    GROUP_RATE_COEFFICIENT_CHANGED = "group.rate_coefficient_changed"
    STUDENT_ENROLLED = "student.enrolled"
    STUDENT_TRANSFERRED = "student.transferred"
    STUDENT_DROPPED = "student.dropped"
    LESSON_RESCHEDULED = "lesson.rescheduled"
    LESSON_CANCELLED_BY_SCHOOL = "lesson.cancelled_by_school"
    LESSON_HELD = "lesson.held"
    LESSON_MEETING_LINK_PUBLISHED = "lesson.meeting_link_published"
    MAKEUP_BOOKED = "makeup.booked"
    MAKEUP_CANCELLED = "makeup.cancelled"
    ATTENDANCE_MARKED = "attendance.marked"
    ATTENDANCE_CORRECTED = "attendance.corrected"
    INVOICE_ISSUED = "invoice.issued"
    INVOICE_CANCELLED = "invoice.cancelled"
    PAYMENT_RECORDED = "payment.recorded"
    SUBSCRIPTION_ADJUSTED = "subscription.adjusted"
    TEACHER_RATE_CHANGED = "teacher_rate.changed"
    PAYROLL_PERIOD_CLOSED = "payroll.period_closed"
    LEAD_CREATED = "lead.created"
    LEAD_STATUS_CHANGED = "lead.status_changed"
    LEAD_ASSIGNED = "lead.assigned"
    REVIEW_SUBMITTED = "review.submitted"
    REVIEW_MODERATED = "review.moderated"
    TEACHER_RATING_SUBMITTED = "teacher_rating.submitted"
    TEACHER_RATING_MODERATED = "teacher_rating.moderated"
    TEACHER_PROFILE_PUBLISHED = "teacher_profile.published"
    TEACHER_PROFILE_UNPUBLISHED = "teacher_profile.unpublished"
    API_KEY_CREATED = "api_key.created"
    API_KEY_REVOKED = "api_key.revoked"
    MCP_TOOL_CALL = "mcp.tool_call"
    ADMIN_USER_CREATED = "admin.user_created"
    ADMIN_USER_UPDATED = "admin.user_updated"
    ADMIN_DATA_EXPORTED = "admin.data_exported"
    ADMIN_DATA_ANONYMIZED = "admin.data_anonymized"
    NOTIFICATION_DELIVERY_FAILED = "notification.delivery_failed"
