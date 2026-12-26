"""
Константы модуля notifications: события, обязательные уведомления и Telegram.
"""

from .types import NotificationChannel

KNOWN_EVENT_TYPES: tuple[str, ...] = (
    "lesson.rescheduled",
    "lesson.cancelled",
    "lesson.meeting_link_published",
    "lesson.meeting_link_missing",
    "lesson.reminder",
    "makeup.booked",
    "makeup.cancelled",
    "attendance.marked",
    "invoice.issued",
    "invoice.due_soon",
    "invoice.overdue",
    "payment.received",
    "subscription.low",
    "subscription.exhausted",
    "review.moderated",
    "teacher_rating.moderated",
    "assignment.graded",
    "quiz.published",
    "group.started",
    "group.transfer",
    "branch.closing_blocked",
    "guardian.request",
    "guardian.confirmed",
    "lead.assigned",
    "lead.created",
)
KNOWN_EVENT_TYPE_SET: frozenset[str] = frozenset(KNOWN_EVENT_TYPES)
MANDATORY_EVENT_TYPES: frozenset[str] = frozenset(
    {
        "lesson.cancelled",
        "lesson.meeting_link_missing",
        "invoice.issued",
        "invoice.due_soon",
        "invoice.overdue",
        "payment.received",
        "subscription.exhausted",
        "branch.closing_blocked",
    }
)
NOTIFICATION_CHANNELS: tuple[NotificationChannel, ...] = (
    NotificationChannel.PUSH,
    NotificationChannel.EMAIL,
    NotificationChannel.TELEGRAM,
)
DEFAULT_LOCALE: str = "ru"
ENGLISH_LOCALE: str = "en"
GROUP_EVENT_TYPES: frozenset[str] = frozenset(
    {
        "lesson.rescheduled",
        "lesson.cancelled",
        "lesson.meeting_link_published",
        "lesson.reminder",
        "quiz.published",
        "group.started",
        "group.transfer",
    }
)
STUDENT_PARENT_EVENT_TYPES: frozenset[str] = frozenset(
    {
        "invoice.issued",
        "invoice.due_soon",
        "invoice.overdue",
        "payment.received",
        "subscription.low",
        "subscription.exhausted",
        "assignment.graded",
        "makeup.booked",
        "makeup.cancelled",
    }
)
ATTENDANCE_PARENT_EVENT_TYPE: str = "attendance.marked"
LESSON_REMINDER_EVENT_TYPE: str = "lesson.reminder"
TELEGRAM_LINK_CODE_KEY_PREFIX: str = "telegram:link:"
TELEGRAM_DEEP_LINK_TEMPLATE: str = "https://t.me/{username}?start={code}"
TELEGRAM_LINK_CODE_BYTES: int = 6
TELEGRAM_LINK_CODE_ALPHABET: str = "ABCDEFGHJKLMNPQRSTUVWXYZ23456789"
OUTBOX_BATCH_LIMIT: int = 100
DELIVERY_SENT: str = "sent"
DELIVERY_FAILED: str = "failed"
DELIVERY_DISABLED: str = "disabled"
DELIVERY_SKIPPED: str = "skipped"
DELIVERY_RESULTS_KEY: str = "deliveries"
DEFAULT_NOTIFICATION_TITLE: str = "Уведомление StudyHub"
DEFAULT_NOTIFICATION_BODY: str = "Произошло событие {event_type}."
PUSH_DATA_TYPE_KEY: str = "type"
PUSH_DATA_ENTITY_ID_KEY: str = "entity_id"
PUSH_ENTITY_KEYS_BY_EVENT_TYPE: dict[str, tuple[str, ...]] = {
    "lesson.rescheduled": ("lesson_id",),
    "lesson.cancelled": ("lesson_id",),
    "lesson.meeting_link_published": ("lesson_id",),
    "lesson.meeting_link_missing": ("lesson_id",),
    "lesson.reminder": ("lesson_id",),
    "makeup.booked": ("makeup_id", "missed_attendance_id"),
    "makeup.cancelled": ("makeup_id",),
    "attendance.marked": ("lesson_id", "attendance_id"),
    "attendance.corrected": ("lesson_id", "attendance_id"),
    "invoice.issued": ("invoice_id",),
    "invoice.due_soon": ("invoice_id",),
    "invoice.overdue": ("invoice_id",),
    "payment.received": ("invoice_id", "payment_id"),
    "subscription.low": ("subscription_id", "student_id"),
    "subscription.exhausted": ("subscription_id", "student_id"),
    "review.moderated": ("review_id",),
    "teacher_rating.moderated": ("rating_id",),
    "assignment.graded": ("assignment_id",),
    "quiz.published": ("quiz_id",),
    "group.started": ("group_id",),
    "group.transfer": ("group_id",),
    "branch.closing_blocked": ("branch_id",),
    "guardian.request": ("link_id", "guardian_link_id", "student_id"),
    "guardian.confirmed": ("link_id", "guardian_link_id", "student_id"),
    "lead.assigned": ("lead_id",),
    "lead.created": ("lead_id",),
}
