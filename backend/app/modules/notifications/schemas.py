"""
Схемы данных модуля notifications: предпочтения, лента и Telegram-привязка.
"""

from datetime import datetime
from typing import Self

from pydantic import BaseModel, ConfigDict, Field, model_validator

from .types import NotificationChannel


class NotificationPreferenceItem(BaseModel):
    """
    Одно изменение предпочтения доставки уведомлений.

    Attributes:
        event_type: Тип доменного события.
        channel: Канал доставки (`push`/`email`/`telegram`).
        enabled: Включает или отключает канал для события.

    Notes:
        Обязательные типы событий (счета, отмены занятий, безопасность)
        отключить нельзя.

    Examples:
        >>> NotificationPreferenceItem(event_type="lesson.rescheduled", channel="push", enabled=False)
    """

    model_config = ConfigDict(extra="forbid")

    event_type: str = Field(min_length=1, max_length=64)
    channel: NotificationChannel
    enabled: bool


class NotificationPreferencesUpdateRequest(BaseModel):
    """
    Тело запроса изменения предпочтений уведомлений.

    Attributes:
        items: Список изменяемых предпочтений.
        event_type: Тип события для одиночного изменения.
        channel: Канал для одиночного изменения.
        enabled: Новое состояние для одиночного изменения.

    Notes:
        Допускается либо список `items`, либо одиночная тройка
        `event_type`/`channel`/`enabled`.

    Examples:
        >>> NotificationPreferencesUpdateRequest(
        ...     items=[
        ...         NotificationPreferenceItem(event_type="lesson.rescheduled", channel="push", enabled=False)
        ...     ]
        ... )
    """

    model_config = ConfigDict(extra="forbid")

    items: list[NotificationPreferenceItem] | None = None
    event_type: str | None = Field(default=None, min_length=1, max_length=64)
    channel: NotificationChannel | None = None
    enabled: bool | None = None

    @model_validator(mode="after")
    def validate_shape(self) -> Self:
        """
        Проверяет форму запроса предпочтений.

        Returns:
            Self: Проверенная модель запроса.

        Raises:
            ValueError: Если не передан корректный список или одиночная тройка.

        Notes:
            Вызывается автоматически Pydantic после разбора полей.

        Examples:
            >>> NotificationPreferencesUpdateRequest(
            ...     event_type="lesson.reminder",
            ...     channel="email",
            ...     enabled=True,
            ... )
        """

        if self.items is not None:
            if self.event_type is not None or self.channel is not None or self.enabled is not None:
                raise ValueError("Укажите либо items, либо одиночное предпочтение.")

            return self

        if self.event_type is None or self.channel is None or self.enabled is None:
            raise ValueError("Нужны items или event_type, channel и enabled.")

        return self

    def normalized_items(self) -> list[NotificationPreferenceItem]:
        """
        Возвращает список изменений в едином формате.

        Returns:
            list[NotificationPreferenceItem]: Изменения предпочтений.

        Notes:
            Одиночная тройка оборачивается в список.

        Examples:
            >>> request.normalized_items()
        """

        if self.items is not None:
            return self.items

        return [
            NotificationPreferenceItem(
                event_type=str(self.event_type),
                channel=self.channel,  # type: ignore[arg-type]
                enabled=bool(self.enabled),
            )
        ]


class NotificationPreferenceResponse(BaseModel):
    """
    Представление предпочтения пользователя по каналу и событию.

    Attributes:
        event_type: Тип доменного события.
        channel: Канал доставки.
        enabled: Признак включённости канала.

    Notes:
        Для обязательных событий и отсутствующих записей действует включённое
        значение по умолчанию.

    Examples:
        >>> NotificationPreferenceResponse(
        ...     event_type="lesson.rescheduled",
        ...     channel="push",
        ...     enabled=True,
        ... )
    """

    event_type: str
    channel: NotificationChannel
    enabled: bool


class NotificationResponse(BaseModel):
    """
    Элемент ленты уведомлений пользователя.

    Attributes:
        id: UUID outbox-события.
        event_type: Тип доменного события.
        title: Локализованный заголовок уведомления.
        body: Локализованный текст уведомления.
        channels: Каналы, на которые уведомление фактически отправлено.
        created_at: Время создания события (UTC).
        processed_at: Время успешной обработки события (UTC).

    Notes:
        В ленту попадают только обработанные события, по которым пользователю
        было отправлено хотя бы одно уведомление.

    Examples:
        >>> NotificationResponse(...)
    """

    id: str
    event_type: str
    title: str
    body: str
    channels: list[NotificationChannel]
    created_at: datetime
    processed_at: datetime | None


class TelegramLinkCodeResponse(BaseModel):
    """
    Ответ выдачи одноразового кода привязки Telegram.

    Attributes:
        code: Одноразовый код привязки (действует ограниченное время).
        expires_at: Время истечения кода (UTC).
        bot_username: Имя Telegram-бота из настроек или `null`.
        deep_link: Ссылка для запуска бота с кодом или `null`.

    Notes:
        Код хранится в Redis и удаляется после успешной привязки.

    Examples:
        >>> TelegramLinkCodeResponse(
        ...     code="ABCDEF",
        ...     expires_at=datetime.now(UTC),
        ...     bot_username="studyhub_bot",
        ...     deep_link="https://t.me/studyhub_bot?start=ABCDEF",
        ... )
    """

    code: str
    expires_at: datetime
    bot_username: str | None
    deep_link: str | None


__all__ = [
    "NotificationPreferenceItem",
    "NotificationPreferenceResponse",
    "NotificationPreferencesUpdateRequest",
    "NotificationResponse",
    "TelegramLinkCodeResponse",
]
