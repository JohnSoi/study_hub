"""
Локализованные шаблоны уведомлений RU/EN модуля notifications.
"""

from typing import Any

from .consts import DEFAULT_LOCALE, ENGLISH_LOCALE

TEMPLATES: dict[str, dict[str, tuple[str, str]]] = {
    "lesson.rescheduled": {
        "ru": ("Занятие перенесено", "Новое время начала занятия: {starts_at}."),
        "en": ("Lesson rescheduled", "New lesson start time: {starts_at}."),
    },
    "lesson.cancelled": {
        "ru": ("Занятие отменено школой", "Причина отмены: {reason}."),
        "en": ("Lesson cancelled by school", "Cancellation reason: {reason}."),
    },
    "lesson.meeting_link_published": {
        "ru": ("Опубликована ссылка на занятие", "Ссылка доступна в карточке занятия."),
        "en": ("Lesson meeting link published", "The link is available in the lesson card."),
    },
    "lesson.meeting_link_missing": {
        "ru": ("Не опубликована ссылка на онлайн-занятие", "Занятие начнётся в {starts_at}."),
        "en": ("Online lesson link is missing", "The lesson starts at {starts_at}."),
    },
    "lesson.reminder": {
        "ru": ("Скоро занятие", "Занятие начнётся в {starts_at}."),
        "en": ("Upcoming lesson", "The lesson starts at {starts_at}."),
    },
    "makeup.booked": {
        "ru": ("Запись на отработку", "Вы записаны на отработку пропущенного занятия."),
        "en": ("Makeup booked", "You are booked for a makeup lesson."),
    },
    "makeup.cancelled": {
        "ru": ("Отработка отменена", "Запись на отработку отменена."),
        "en": ("Makeup cancelled", "The makeup booking was cancelled."),
    },
    "attendance.marked": {
        "ru": ("Отметка посещаемости", "Статус посещаемости обновлён: {status}."),
        "en": ("Attendance marked", "Attendance status updated: {status}."),
    },
    "invoice.issued": {
        "ru": ("Выставлен счёт", "Сумма к оплате: {amount_minor} {currency}."),
        "en": ("Invoice issued", "Amount due: {amount_minor} {currency}."),
    },
    "invoice.due_soon": {
        "ru": ("Скоро срок оплаты счёта", "Оплатите счёт до {due_at}."),
        "en": ("Invoice due soon", "Please pay the invoice by {due_at}."),
    },
    "invoice.overdue": {
        "ru": ("Счёт просрочен", "Срок оплаты счёта истёк."),
        "en": ("Invoice overdue", "The invoice payment due date has passed."),
    },
    "payment.received": {
        "ru": ("Платёж получен", "Платёж на сумму {amount_minor} {currency} учтён."),
        "en": ("Payment received", "Payment of {amount_minor} {currency} recorded."),
    },
    "subscription.low": {
        "ru": ("Заканчивается абонемент", "Осталось занятий: {lessons_remaining}."),
        "en": ("Subscription is running low", "Lessons remaining: {lessons_remaining}."),
    },
    "subscription.exhausted": {
        "ru": ("Абонемент исчерпан", "Занятия абонемента закончились."),
        "en": ("Subscription exhausted", "No lessons remain in the subscription."),
    },
    "review.moderated": {
        "ru": ("Отзыв проверен модератором", "Решение: {decision}."),
        "en": ("Review moderated", "Decision: {decision}."),
    },
    "teacher_rating.moderated": {
        "ru": ("Комментарий к оценке проверен", "Решение: {decision}."),
        "en": ("Teacher rating comment moderated", "Decision: {decision}."),
    },
    "assignment.graded": {
        "ru": ("Задание оценено", "Балл: {score} из {max_score}."),
        "en": ("Assignment graded", "Score: {score} of {max_score}."),
    },
    "quiz.published": {
        "ru": ("Опубликован новый тест", "Тест доступен в разделе группы."),
        "en": ("New quiz published", "The quiz is available in the group section."),
    },
    "group.started": {
        "ru": ("Группа начала обучение", "Расписание доступно в календаре."),
        "en": ("Group started", "The schedule is available in the calendar."),
    },
    "group.transfer": {
        "ru": ("Перевод в другую группу", "Данные обучения обновлены."),
        "en": ("Group transfer", "Your study details were updated."),
    },
    "branch.closing_blocked": {
        "ru": ("Закрытие филиала отложено", "Есть активные группы или преподаватели."),
        "en": ("Branch closing blocked", "There are active groups or teachers."),
    },
    "guardian.request": {
        "ru": ("Запрос на связь с подопечным", "Подтвердите связь в кабинете."),
        "en": ("Guardian link request", "Please confirm the link in your account."),
    },
    "guardian.confirmed": {
        "ru": ("Связь с подопечным подтверждена", "Доступ к данным открыт."),
        "en": ("Guardian link confirmed", "Access to the data is now open."),
    },
    "lead.assigned": {
        "ru": ("Назначен новый лид", "Лид доступен в CRM."),
        "en": ("New lead assigned", "The lead is available in CRM."),
    },
    "lead.created": {
        "ru": ("Создан новый лид", "Лид доступен в CRM."),
        "en": ("New lead created", "The lead is available in CRM."),
    },
}


class _SafeFormatDict(dict[str, str]):
    """Словарь формата, возвращающий пустую строку для отсутствующих ключей."""

    def __missing__(self, key: str) -> str:
        return ""


def _stringify(value: Any) -> str:
    """Преобразует значение payload в безопасную строку для шаблона."""

    if value is None:
        return ""

    return str(value)


def normalize_template_locale(locale: str | None) -> str:
    """
    Приводит локаль к поддерживаемой для шаблонов уведомлений.

    Args:
        locale: Локаль пользователя или `None`.

    Returns:
        str: `en` для английской локали, иначе `ru`.

    Notes:
        Неизвестные значения получают русский шаблон по умолчанию.

    Examples:
        >>> normalize_template_locale("en")
        'en'
    """

    if locale is not None and locale.lower().startswith(ENGLISH_LOCALE):
        return ENGLISH_LOCALE

    return DEFAULT_LOCALE


def render_notification(
    event_type: str,
    locale: str | None,
    payload: dict[str, Any],
) -> tuple[str, str]:
    """
    Рендерит заголовок и текст уведомления по типу события и локали.

    Args:
        event_type: Тип доменного события.
        locale: Локаль получателя (`ru`/`en`).
        payload: Полезная нагрузка события.

    Returns:
        tuple[str, str]: Заголовок и тело уведомления.

    Notes:
        Отсутствующие поля payload подставляются пустыми строками; неизвестные
        события получают нейтральный шаблон на выбранном языке.

    Examples:
        >>> title, body = render_notification("lesson.cancelled", "en", {"reason": "Holiday"})
        >>> body
        'Cancellation reason: Holiday.'
    """
    language: str = normalize_template_locale(locale)
    template_pair: tuple[str, str] | None = TEMPLATES.get(event_type, {}).get(language)

    if template_pair is None:
        fallback: tuple[str, str] = (
            (
                "Уведомление StudyHub",
                "Произошло событие {event_type}.",
            )
            if language == DEFAULT_LOCALE
            else (
                "StudyHub notification",
                "Event {event_type} occurred.",
            )
        )
        template_pair = fallback

    values: _SafeFormatDict = _SafeFormatDict({key: _stringify(value) for key, value in payload.items()})
    values.setdefault("event_type", event_type)
    title: str = template_pair[0]
    body: str = template_pair[1].format_map(values)

    return title, body


__all__ = [
    "TEMPLATES",
    "normalize_template_locale",
    "render_notification",
]
