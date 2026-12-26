"""
Общие константы интеграционных и юнит-тестов StudyHub.
"""

import tempfile
from pathlib import Path

TEST_DATABASE_URL: str = "postgresql+asyncpg://studyhub:studyhub@127.0.0.1:15432/studyhub"
TEST_DATABASE_DSN: str = "postgresql://studyhub:studyhub@127.0.0.1:15432/studyhub"
TEST_REDIS_URL: str = "redis://127.0.0.1:16379/0"
TEST_UPLOAD_DIR: Path = Path(tempfile.gettempdir()) / "studyhub-test-uploads"
TEST_FIELD_ENCRYPTION_KEY: str = "XP8g1X-gU14GJjomA8KNpPD6c6pqfw8wyS_C56xi5nY="
TEST_ENV_DEFAULTS: dict[str, str] = {
    "AUTH_RATE_LIMIT": "1000",
    "AUTH_RATE_WINDOW_SECONDS": "60",
    "PUBLIC_RATE_LIMIT": "1000",
    "PUBLIC_RATE_WINDOW_SECONDS": "60",
    "PASSWORD_ATTEMPT_LIMIT": "1000",
    "BRANCH_CLOSURE_CHECK_INTERVAL_SECONDS": "3600",
    "MEETING_LINK_CHECK_INTERVAL_SECONDS": "3600",
    "NOTIFICATION_WORKER_INTERVAL_SECONDS": "3600",
    "NOTIFICATION_RETRY_BASE_SECONDS": "1",
    "FIELD_ENCRYPTION_KEY": TEST_FIELD_ENCRYPTION_KEY,
}
TEST_USER_EMAIL_PATTERN: str = "test-%@example.com"
TEST_BRANCH_NAME_PATTERN: str = "test-%"
TEST_COURSE_SLUG_PATTERN: str = "test-%"
TEST_PASSWORD: str = "valid-password-12345"
TEST_NEW_PASSWORD: str = "new-password-12345"
TEST_REFRESH_COOKIE_NAME: str = "refresh_token"
TEST_HEADER_LIMIT: str = "X-RateLimit-Limit"
TEST_HEADER_REMAINING: str = "X-RateLimit-Remaining"
TEST_HEADER_RESET: str = "X-RateLimit-Reset"
TEST_HEADER_RETRY_AFTER: str = "Retry-After"
TEST_ACCESS_SCOPE: str = "courses:read"
TEST_BACKEND_DIR: Path = Path(__file__).resolve().parents[1]

EXPECTED_TABLES: frozenset[str] = frozenset(
    {
        "users",
        "user_devices",
        "api_keys",
        "calendar_feed_tokens",
        "branches",
        "staff_branch_access",
        "branch_features",
        "courses",
        "course_translations",
        "course_plan_items",
        "course_plan_versions",
        "teacher_profiles",
        "subscription_plans",
        "groups",
        "group_schedule_slots",
        "group_teachers",
        "group_students",
        "guardian_links",
        "lessons",
        "lesson_reschedules",
        "lesson_change_requests",
        "attendance",
        "makeup_bookings",
        "course_modules",
        "materials",
        "assignments",
        "submissions",
        "quizzes",
        "quiz_questions",
        "quiz_attempts",
        "invoices",
        "payments",
        "subscriptions",
        "subscription_ledger",
        "teacher_rates",
        "manager_rules",
        "payroll_periods",
        "payroll_accruals",
        "leads",
        "reviews",
        "teacher_ratings",
        "outbox_events",
        "notification_preferences",
        "telegram_links",
    }
)
