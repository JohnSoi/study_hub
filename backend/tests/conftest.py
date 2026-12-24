"""
Общие настройки интеграционных тестов StudyHub.
"""

import os
import tempfile
from pathlib import Path

TEST_DATABASE_URL: str = "postgresql+asyncpg://studyhub:studyhub@127.0.0.1:15432/studyhub"
TEST_REDIS_URL: str = "redis://127.0.0.1:16379/0"
TEST_UPLOAD_DIR: Path = Path(tempfile.gettempdir()) / "studyhub-test-uploads"

TEST_UPLOAD_DIR.mkdir(parents=True, exist_ok=True)
os.environ.setdefault("DATABASE_URL", TEST_DATABASE_URL)
os.environ.setdefault("REDIS_URL", TEST_REDIS_URL)
os.environ.setdefault("UPLOAD_DIR", str(TEST_UPLOAD_DIR))
