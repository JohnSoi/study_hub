"""
Сервисы модуля schedule: запросы о занятиях групп.
"""

from typing import Any
from uuid import UUID

from sqlalchemy import select
from sqlalchemy.ext.asyncio import AsyncSession

from .models import Lesson
from .types import LessonStatus


async def group_has_held_lessons(session: AsyncSession, group_id: UUID) -> bool:
    """
    Проверяет наличие проведённых занятий у группы.

    Args:
        session: Асинхронная сессия SQLAlchemy.
        group_id: UUID группы.

    Returns:
        bool: `True`, если у группы есть занятие в статусе `held`.

    Notes:
        Используется для запрета отмены активной группы с проведёнными занятиями.

    Examples:
        >>> has_held = await group_has_held_lessons(session, group_id)
    """
    statement: Any = (
        select(Lesson.id).where(Lesson.group_id == group_id, Lesson.status == LessonStatus.HELD.value).limit(1)
    )
    result: Any = await session.execute(statement)

    return result.scalar_one_or_none() is not None


__all__ = ["group_has_held_lessons"]
