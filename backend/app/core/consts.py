"""
Общие константы ядра приложения.
"""

from typing import Literal

APP_VERSION: str = "0.1.0"
API_V1_PREFIX: str = "/api/v1"
UTF8_ENCODING: str = "utf-8"
HEALTH_STATE_OK: Literal["ok"] = "ok"
HEALTH_STATE_ERROR: Literal["error"] = "error"
