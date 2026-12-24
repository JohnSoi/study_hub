"""
Общие настройки интеграционных тестов StudyHub.
"""

import os

from tests.consts import TEST_DATABASE_URL, TEST_REDIS_URL, TEST_UPLOAD_DIR

TEST_UPLOAD_DIR.mkdir(parents=True, exist_ok=True)
os.environ.setdefault("DATABASE_URL", TEST_DATABASE_URL)
os.environ.setdefault("REDIS_URL", TEST_REDIS_URL)
os.environ.setdefault("UPLOAD_DIR", str(TEST_UPLOAD_DIR))
