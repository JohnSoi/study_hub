"""
Внутренний эндпоинт метрик Prometheus StudyHub (вне OpenAPI).
"""

from fastapi import APIRouter, Response

from app.core import METRICS_PATH, render_metrics

router: APIRouter = APIRouter(include_in_schema=False)


@router.get(METRICS_PATH, include_in_schema=False, summary="Метрики Prometheus")
async def get_metrics() -> Response:
    """
    Отдаёт метрики Prometheus для внутреннего scrape.

    Returns:
        Response: Текстовый ответ в формате Prometheus 0.0.4/1.0.0.

    Notes:
        Маршрут не включается в OpenAPI и закрыт от внешнего доступа Nginx
        (`location = /metrics { return 404; }`); доступен только внутри сети
        Docker.

    Examples:
        >>> # GET /metrics -> 200 text/plain
        >>> # studyhub_http_requests_total{...} 1.0
    """

    payload: bytes
    content_type: str
    payload, content_type = render_metrics()

    return Response(content=payload, media_type=content_type)
