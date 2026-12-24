"""
Вспомогательные функции публичного модуля: локализация, кэш и DTO-сборка.
"""

from collections.abc import Sequence

from pydantic import BaseModel, ValidationError

from app.core import (
    Locale,
    get_public_cache_value,
    set_public_cache_value,
    settings,
)
from app.modules.catalog import Course, CourseDelivery, CourseTranslation

from .schemas import PublicCourseCard


def resolve_request_locale(accept_language: str | None) -> str:
    """
    Определяет локаль ответа по заголовку `Accept-Language`.

    Args:
        accept_language: Значение заголовка `Accept-Language` или `None`.

    Returns:
        str: Код поддерживаемой локали (`ru` или `en`); по умолчанию `ru`.

    Notes:
        Берётся первый язык заголовка; при отсутствии поддержки используется
        `DEFAULT_LOCALE`.

    Examples:
        >>> resolve_request_locale("en-US,en;q=0.9")
        'en'
    """
    supported: list[str] = settings.supported_locales_list
    default_locale: str = settings.default_locale if settings.default_locale in supported else Locale.RU.value

    if not accept_language:
        return default_locale

    primary: str = accept_language.split(",", 1)[0].split(";", 1)[0].strip().lower()
    language: str = primary.split("-", 1)[0]

    if language in supported:
        return language

    return default_locale


def localized_course_text(
    course: Course,
    translations: Sequence[CourseTranslation],
    locale: str,
) -> tuple[str, str | None]:
    """
    Возвращает локализованные название и описание курса.

    Args:
        course: ORM-модель курса.
        translations: Переводы курса.
        locale: Запрошенная локаль.

    Returns:
        tuple[str, str | None]: Название и описание на запрошенной локали
        или базовые значения курса.

    Notes:
        При отсутствии перевода используется исходный текст курса (`ru`).

    Examples:
        >>> title, description = localized_course_text(course, translations, "en")
    """

    for translation in translations:
        if translation.locale == locale:
            return translation.title, translation.description

    return course.title, course.description


def build_public_course_card(
    course: Course,
    translations: Sequence[CourseTranslation],
    locale: str,
) -> PublicCourseCard:
    """
    Собирает публичную карточку курса с локализованным текстом.

    Args:
        course: ORM-модель курса.
        translations: Переводы курса.
        locale: Запрошенная локаль.

    Returns:
        PublicCourseCard: Карточка курса только с публичными полями.

    Notes:
        В карточку не попадают владелец, статусы и служебные поля.

    Examples:
        >>> card = build_public_course_card(course, translations, "ru")
    """
    title: str
    description: str | None
    title, description = localized_course_text(course, translations, locale)

    return PublicCourseCard(
        id=course.id,
        slug=course.slug,
        title=title,
        description=description,
        delivery=CourseDelivery(course.delivery),
        lesson_duration_minutes=course.lesson_duration_minutes,
    )


async def read_cached_list[ModelT: BaseModel](
    name: str,
    model_type: type[ModelT],
) -> list[ModelT] | None:
    """
    Читает список DTO из кэша публичного каталога.

    Args:
        name: Логическое имя кэша.
        model_type: Класс Pydantic-модели элементов списка.

    Returns:
        list[ModelT] | None: Список моделей или `None` при промахе/повреждении кэша.

    Notes:
        Повреждённое значение игнорируется.

    Examples:
        >>> cached = await read_cached_list("courses", PublicCourseCard)
    """
    raw: object = await get_public_cache_value(name)

    if not isinstance(raw, list):
        return None

    try:
        return [model_type.model_validate(item) for item in raw]
    except ValidationError:
        return None


async def write_cached_list(name: str, items: Sequence[BaseModel]) -> None:
    """
    Сохраняет список DTO в кэш публичного каталога.

    Args:
        name: Логическое имя кэша.
        items: Список Pydantic-моделей.

    Notes:
        Данные сериализуются в JSON-совместимый вид.

    Examples:
        >>> await write_cached_list("courses", cards)
    """
    await set_public_cache_value(name, [item.model_dump(mode="json") for item in items])


async def read_cached_model[ModelT: BaseModel](
    name: str,
    model_type: type[ModelT],
) -> ModelT | None:
    """
    Читает DTO-модель из кэша публичного каталога.

    Args:
        name: Логическое имя кэша.
        model_type: Класс Pydantic-модели.

    Returns:
        ModelT | None: Модель или `None` при промахе/повреждении кэша.

    Notes:
        Повреждённое значение игнорируется.

    Examples:
        >>> cached = await read_cached_model("branches", ...)
    """
    raw: object = await get_public_cache_value(name)

    if not isinstance(raw, dict):
        return None

    try:
        return model_type.model_validate(raw)
    except ValidationError:
        return None


async def write_cached_model(name: str, model: BaseModel) -> None:
    """
    Сохраняет DTO-модель в кэш публичного каталога.

    Args:
        name: Логическое имя кэша.
        model: Pydantic-модель.

    Notes:
        Данные сериализуются в JSON-совместимый вид.

    Examples:
        >>> await write_cached_model("course:en:english-b1", detail)
    """
    await set_public_cache_value(name, model.model_dump(mode="json"))


__all__ = [
    "build_public_course_card",
    "localized_course_text",
    "read_cached_list",
    "read_cached_model",
    "resolve_request_locale",
    "write_cached_list",
    "write_cached_model",
]
