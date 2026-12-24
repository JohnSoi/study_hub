"""
Вспомогательные функции модуля organization: валидация филиалов и флагов.
"""

from datetime import UTC, datetime
from typing import Any
from zoneinfo import ZoneInfo

from app.core import ConflictError, UnprocessableError, UserRole
from app.modules.identity import User

from .consts import CURRENCY_PATTERN, FEATURE_KEY_PATTERN, UPDATABLE_BRANCH_FIELDS
from .models import Branch, StaffBranchAccess
from .schemas import BranchUpdateRequest, StaffAccessResponse
from .types import StaffAccessLevel


def validate_timezone(value: str) -> str:
    """
    Проверяет и нормализует часовой пояс IANA.

    Args:
        value: Строка часового пояса (например, `Europe/Moscow`).

    Returns:
        str: Очищенная строка часового пояса.

    Raises:
        UnprocessableError: Если часовой пояс отсутствует в базе IANA.

    Notes:
        Использует стандартный `zoneinfo.ZoneInfo` без внешних зависимостей.

    Examples:
        >>> validate_timezone("Europe/Moscow")
        'Europe/Moscow'
    """
    cleaned: str = value.strip()

    try:
        ZoneInfo(cleaned)
    except (KeyError, ValueError):
        raise UnprocessableError("Некорректный часовой пояс.", code="invalid_timezone") from None

    return cleaned


def normalize_currency(value: str) -> str:
    """
    Проверяет и приводит код валюты ISO 4217 к верхнему регистру.

    Args:
        value: Код валюты из трёх латинских букв.

    Returns:
        str: Код валюты в верхнем регистре.

    Raises:
        UnprocessableError: Если код не состоит из трёх латинских букв.

    Notes:
        Полный перечень валют ISO 4217 не проверяется; формат фиксирован.

    Examples:
        >>> normalize_currency(" rub ")
        'RUB'
    """
    cleaned: str = value.strip().upper()

    if CURRENCY_PATTERN.fullmatch(cleaned) is None:
        raise UnprocessableError("Некорректный код валюты.", code="invalid_currency")

    return cleaned


def validate_feature_key(value: str) -> str:
    """
    Проверяет ключ feature-флага филиала.

    Args:
        value: Ключ флага (например, `debt_on_uncharged_attendance`).

    Returns:
        str: Проверенный ключ без изменений.

    Raises:
        UnprocessableError: Если ключ не соответствует шаблону.

    Notes:
        Разрешены строчные латинские буквы, цифры и подчёркивания;
        ключ начинается с буквы и имеет длину до 64 символов.

    Examples:
        >>> validate_feature_key("telegram_enabled")
        'telegram_enabled'
    """
    cleaned: str = value.strip()

    if FEATURE_KEY_PATTERN.fullmatch(cleaned) is None:
        raise UnprocessableError("Некорректный ключ feature-флага.", code="invalid_feature_key")

    return cleaned


def is_branch_closed(branch: Branch, *, now: datetime | None = None) -> bool:
    """
    Проверяет, наступила ли дата закрытия филиала.

    Args:
        branch: ORM-модель филиала.
        now: Необязательное текущее время UTC; по умолчанию текущее время.

    Returns:
        bool: `True`, если `closes_at` задана и не позже `now`.

    Notes:
        Закрытый филиал не принимает новые группы, преподавателей, зачисления
        и переводы, но остаётся доступен на чтение.

    Examples:
        >>> is_branch_closed(branch)
        False
    """
    current_time: datetime = now if now is not None else datetime.now(UTC)

    if branch.closes_at is None:
        return False

    closes_at: datetime = branch.closes_at

    if closes_at.tzinfo is None:
        closes_at = closes_at.replace(tzinfo=UTC)

    return closes_at <= current_time


def ensure_branch_open(branch: Branch) -> None:
    """
    Проверяет, что филиал открыт для новых операций.

    Args:
        branch: ORM-модель филиала.

    Raises:
        ConflictError: Если филиал закрыт (код `branch_closed`).

    Notes:
        Используется операциями, которые запрещены в закрытом филиале
        (новые группы, назначения, зачисления, переводы, лиды, отработки).

    Examples:
        >>> ensure_branch_open(branch)
    """

    if is_branch_closed(branch):
        raise ConflictError("Филиал закрыт.", code="branch_closed")


def validate_branch_city(is_online: bool, city: str | None) -> None:
    """
    Проверяет наличие города для офлайн-филиала.

    Args:
        is_online: Признак онлайн-площадки.
        city: Название города или `None`.

    Raises:
        UnprocessableError: Если для офлайн-филиала город не указан.

    Notes:
        У онлайн-площадки город может отсутствовать.

    Examples:
        >>> validate_branch_city(True, None)
    """
    cleaned_city: str | None = city.strip() if city is not None else None

    if not is_online and not cleaned_city:
        raise UnprocessableError("Для офлайн-филиала необходимо указать город.", code="branch_city_required")


def normalize_branch_name(value: Any) -> str:
    """
    Проверяет и нормализует название филиала при обновлении.

    Args:
        value: Новое название филиала из запроса.

    Returns:
        str: Название без крайних пробелов.

    Raises:
        UnprocessableError: Если название пустое.

    Notes:
        Пустое или состоящее из пробелов название отклоняется.

    Examples:
        >>> normalize_branch_name("  Центр  ")
        'Центр'
    """
    cleaned_name: str = str(value).strip() if value is not None else ""

    if not cleaned_name:
        raise UnprocessableError("Название филиала не может быть пустым.", code="invalid_branch_name")

    return cleaned_name


def normalize_branch_optional_text(value: Any) -> str | None:
    """
    Нормализует необязательное текстовое поле филиала.

    Args:
        value: Строковое значение или `None`.

    Returns:
        str | None: Обрезанная строка или `None`, если значение пустое/не строковое.

    Notes:
        Позволяет очистить поле, передав пустую строку или `null`.

    Examples:
        >>> normalize_branch_optional_text("  Москва ")
        'Москва'
    """

    if isinstance(value, str):
        stripped: str = value.strip()
        return stripped or None

    return None


def normalize_branch_update_field(field_name: str, value: Any) -> Any:
    """
    Нормализует значение одного поля частичного обновления филиала.

    Args:
        field_name: Имя поля филиала.
        value: Значение из запроса.

    Returns:
        Any: Нормализованное значение (или `None` для очищаемых необязательных полей).

    Raises:
        UnprocessableError: При некорректном названии, часовом поясе или валюте.

    Notes:
        Значения булевых полей возвращаются как есть; фильтрация `None`
        выполняется в `prepare_branch_updates`.

    Examples:
        >>> normalize_branch_update_field("currency", "rub")
        'RUB'
    """

    if field_name == "name":
        return normalize_branch_name(value)

    if field_name == "timezone":
        return validate_timezone(str(value)) if value is not None else None

    if field_name == "currency":
        return normalize_currency(str(value)) if value is not None else None

    if field_name == "email":
        return str(value).lower() if value is not None else None

    if field_name in {"city", "address", "phone"}:
        return normalize_branch_optional_text(value)

    return value


def prepare_branch_updates(branch: Branch, payload: BranchUpdateRequest) -> dict[str, Any]:
    """
    Проверяет и нормализует поля частичного обновления филиала.

    Args:
        branch: Текущее состояние филиала.
        payload: Частично заполненные новые поля.

    Returns:
        dict[str, Any]: Нормализованные поля для применения к модели.

    Raises:
        UnprocessableError: Если название пустое, часовой пояс/валюта некорректны
            или у офлайн-филиала отсутствует город.
        ConflictError: Если закрытый филиал пытаются сделать публичным.

    Notes:
        Учитывает явную передачу `null` для очистки необязательных полей.

    Examples:
        >>> updates = prepare_branch_updates(branch, BranchUpdateRequest(is_public=True))
    """
    updates: dict[str, Any] = payload.model_dump(exclude_unset=True)
    prepared: dict[str, Any] = {}

    for field_name in updates:
        if field_name not in UPDATABLE_BRANCH_FIELDS:
            continue

        normalized: Any = normalize_branch_update_field(field_name, updates[field_name])

        if field_name in {"is_online", "is_public"} and normalized is None:
            continue

        prepared[field_name] = normalized

    next_is_online: bool = bool(prepared.get("is_online", branch.is_online))
    next_city: str | None = prepared.get("city", branch.city)
    validate_branch_city(next_is_online, next_city)

    if prepared.get("is_public") is True and is_branch_closed(branch):
        raise ConflictError("Нельзя сделать закрытый филиал публичным.", code="branch_closed")

    return prepared


def build_staff_access_response(access: StaffBranchAccess, user: User) -> StaffAccessResponse:
    """
    Собирает DTO доступа сотрудника из записи доступа и пользователя.

    Args:
        access: ORM-запись `staff_branch_access`.
        user: Пользователь-сотрудник.

    Returns:
        StaffAccessResponse: DTO доступа с email, ФИО и ролью сотрудника.

    Notes:
        Использует публичную модель `User` модуля identity.

    Examples:
        >>> response = build_staff_access_response(access, user)
    """
    return StaffAccessResponse(
        id=access.id,
        user_id=access.user_id,
        email=user.email,
        full_name=user.full_name,
        role=UserRole(user.role),
        access_level=StaffAccessLevel(access.access_level),
        is_remote=access.is_remote,
        created_at=access.created_at,
    )


__all__ = [
    "build_staff_access_response",
    "ensure_branch_open",
    "is_branch_closed",
    "normalize_branch_name",
    "normalize_branch_optional_text",
    "normalize_branch_update_field",
    "normalize_currency",
    "prepare_branch_updates",
    "validate_branch_city",
    "validate_feature_key",
    "validate_timezone",
]
