"""
Общие константы интеграционных и юнит-тестов StudyHub.
"""

import tempfile
from pathlib import Path

TEST_DATABASE_URL: str = "postgresql+asyncpg://studyhub:studyhub@127.0.0.1:15432/studyhub"
TEST_REDIS_URL: str = "redis://127.0.0.1:16379/0"
TEST_UPLOAD_DIR: Path = Path(tempfile.gettempdir()) / "studyhub-test-uploads"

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
