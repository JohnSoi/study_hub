"""
Пользовательские типы HTTP API версии 1.
"""

from typing import Literal

HealthState = Literal["ok", "error"]
HealthStatus = Literal["ok", "error"]
