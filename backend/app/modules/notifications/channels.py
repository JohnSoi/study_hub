"""
Каналы доставки уведомлений: FCM push, email (SMTP) и Telegram Bot API.
"""

import asyncio
import json
import logging
import smtplib
import urllib.request
from email.message import EmailMessage

from app.core import settings

logger = logging.getLogger(__name__)


def _send_email_sync(email: str, subject: str, body: str) -> bool:
    """Отправляет письмо через SMTP синхронно (в рабочем потоке)."""
    message: EmailMessage = EmailMessage()
    message["From"] = settings.smtp_from
    message["To"] = email
    message["Subject"] = subject
    message.set_content(body)
    port: int = settings.smtp_port
    smtp: smtplib.SMTP = smtplib.SMTP(settings.smtp_host, port, timeout=15)

    try:
        if port == 587:
            smtp.starttls()

        if settings.smtp_user:
            smtp.login(settings.smtp_user, settings.smtp_password)

        smtp.send_message(message)
    finally:
        smtp.quit()

    return True


async def deliver_email(email: str, subject: str, body: str) -> bool:
    """
    Отправляет уведомление по email через SMTP.

    Args:
        email: Адрес получателя.
        subject: Тема письма.
        body: Текст письма.

    Returns:
        bool: `True`, если письмо отправлено (или SMTP не настроен — no-op).

    Raises:
        OSError: При ошибке сети/SMTP (обрабатывается воркером).

    Notes:
        Если `SMTP_HOST` пуст, доставка считается успешной без реальной отправки
        (режим разработки/тестов). Логи не содержат адрес и тело.

    Examples:
        >>> await deliver_email("user@example.com", "Тема", "Текст")
        True
    """

    if not settings.smtp_host:
        logger.debug("notification.email.noop")

        return True

    await asyncio.to_thread(_send_email_sync, email, subject, body)

    return True


def _send_telegram_sync(chat_id: str, text: str) -> bool:
    """Отправляет сообщение Telegram Bot API синхронно (в рабочем потоке)."""
    url: str = f"https://api.telegram.org/bot{settings.telegram_bot_token}/sendMessage"
    payload: bytes = json.dumps({"chat_id": chat_id, "text": text, "disable_web_page_preview": True}).encode("utf-8")
    request: urllib.request.Request = urllib.request.Request(
        url,
        data=payload,
        headers={"Content-Type": "application/json"},
        method="POST",
    )
    timeout: float = 15.0

    with urllib.request.urlopen(request, timeout=timeout) as response:
        if response.status >= 400:
            raise OSError("telegram_delivery_failed")

    return True


async def deliver_telegram(chat_id: str, text: str) -> bool:
    """
    Отправляет уведомление в Telegram через Bot API.

    Args:
        chat_id: Идентификатор чата Telegram.
        text: Текст сообщения.

    Returns:
        bool: `True`, если сообщение отправлено (или токен не настроен — no-op).

    Raises:
        OSError: При ошибке сети или ответе Telegram (обрабатывается воркером).

    Notes:
        Если `TELEGRAM_BOT_TOKEN` пуст, доставка считается успешной без
        реального запроса. Токен и chat_id не логируются.

    Examples:
        >>> await deliver_telegram("123456", "Текст")
        True
    """

    if not settings.telegram_bot_token:
        logger.debug("notification.telegram.noop")

        return True

    await asyncio.to_thread(_send_telegram_sync, chat_id, text)

    return True


def _send_fcm_sync(tokens: list[str], title: str, body: str, data: dict[str, str] | None = None) -> bool:
    """Отправляет push-уведомления через Firebase Admin SDK синхронно."""
    try:
        import firebase_admin
        from firebase_admin import credentials, messaging
    except ImportError as error:
        raise RuntimeError("fcm_library_unavailable") from error

    if not firebase_admin._apps:
        credential = credentials.Certificate(settings.fcm_credentials_path)
        firebase_admin.initialize_app(credential)

    message = messaging.MulticastMessage(
        notification=messaging.Notification(title=title, body=body),
        data=dict(data or {}),
        tokens=tokens,
    )
    response = messaging.send_each_for_multicast(message)

    if response.failure_count > 0 and response.success_count == 0:
        raise RuntimeError("fcm_delivery_failed")

    return True


async def deliver_push(
    tokens: list[str],
    title: str,
    body: str,
    data: dict[str, str] | None = None,
) -> bool:
    """
    Отправляет push-уведомление на FCM-токены устройств пользователя.

    Args:
        tokens: Список активных FCM-токенов.
        title: Заголовок уведомления.
        body: Текст уведомления.
        data: Безопасные data-поля перехода (`type` и `entity_id`) или `None`.

    Returns:
        bool: `True`, если хотя бы одно сообщение принято FCM (или провайдер
        не настроен — no-op).

    Raises:
        RuntimeError: Если настроен путь к сервисному аккаунту, но библиотека
            недоступна или FCM отклонил все сообщения.

    Notes:
        При пустом `FCM_CREDENTIALS_PATH` доставка считается успешной без
        реального запроса; токены и тексты не логируются.

    Examples:
        >>> await deliver_push(["fcm-token"], "Тема", "Текст")
        True
    """

    if not settings.fcm_credentials_path:
        logger.debug("notification.push.noop")

        return True

    if not tokens:
        return True

    await asyncio.to_thread(_send_fcm_sync, tokens, title, body, data)

    return True


__all__ = [
    "deliver_email",
    "deliver_push",
    "deliver_telegram",
]
