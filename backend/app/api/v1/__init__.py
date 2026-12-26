"""
Публичный API пакета HTTP API версии 1.
"""

from .health import router as health_router
from .metrics import router as metrics_router
from .router import router as api_v1_router

__all__ = ["api_v1_router", "health_router", "metrics_router"]
