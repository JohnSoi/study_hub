"""
Схемы данных модуля groups для межмодульных запросов о ресурсах филиала.
"""

from uuid import UUID

from pydantic import BaseModel, ConfigDict

from .types import GroupStatus


class ActiveGroupRef(BaseModel):
    """
    Краткая ссылка на активную группу филиала.

    Attributes:
        id: UUID группы.
        title: Название группы.
        status: Статус группы (`recruiting` или `active`).

    Notes:
        Используется при проверке возможности закрытия филиала, без раскрытия
        лишних данных о группе.

    Examples:
        >>> ActiveGroupRef(id=group_id, title="B1 вечерняя", status=GroupStatus.ACTIVE)
    """

    model_config = ConfigDict(frozen=True)

    id: UUID
    title: str
    status: GroupStatus


class ActiveTeacherRef(BaseModel):
    """
    Краткая ссылка на активное назначение преподавателя на группу филиала.

    Attributes:
        id: UUID записи `group_teachers`.
        group_id: UUID группы.
        teacher_id: UUID преподавателя.

    Notes:
        Возвращается при проверке закрытия филиала для деталей `409`.

    Examples:
        >>> ActiveTeacherRef(id=assignment_id, group_id=group_id, teacher_id=teacher_id)
    """

    model_config = ConfigDict(frozen=True)

    id: UUID
    group_id: UUID
    teacher_id: UUID


__all__ = ["ActiveGroupRef", "ActiveTeacherRef"]
