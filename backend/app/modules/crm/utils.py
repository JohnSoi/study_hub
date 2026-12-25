"""
Вспомогательные функции модуля crm: контакты лида и расшифровка телефона.
"""

from app.core import FieldEncryptionError, decrypt_field, encrypt_field

from .models import Lead


def normalize_lead_email(value: str | None) -> str | None:
    """
    Нормализует email лида к нижнему регистру.

    Args:
        value: Email или `None`.

    Returns:
        str | None: Очищенный email в нижнем регистре или `None`.

    Notes:
        Пустая строка считается отсутствием email.

    Examples:
        >>> normalize_lead_email(" User@Example.com ")
        'user@example.com'
    """

    if value is None:
        return None

    cleaned: str = value.strip().lower()

    return cleaned or None


def normalize_lead_phone(value: str | None) -> str | None:
    """
    Очищает телефон лида от крайних пробелов.

    Args:
        value: Телефон или `None`.

    Returns:
        str | None: Очищенный телефон или `None`.

    Notes:
        Пустая строка считается отсутствием телефона.

    Examples:
        >>> normalize_lead_phone(" +7 900 123-45-67 ")
        '+7 900 123-45-67'
    """

    if value is None:
        return None

    cleaned: str = value.strip()

    return cleaned or None


def encrypt_lead_phone(value: str | None) -> str | None:
    """
    Шифрует телефон лида для хранения в БД.

    Args:
        value: Очищенный телефон или `None`.

    Returns:
        str | None: Шифротекст Fernet или `None`.

    Notes:
        Открытый телефон в БД не сохраняется.

    Examples:
        >>> ciphertext = encrypt_lead_phone("+79001234567")
    """

    if value is None:
        return None

    return encrypt_field(value)


def decrypt_lead_phone(lead: Lead) -> str | None:
    """
    Расшифровывает телефон лида для авторизованного ответа CRM.

    Args:
        lead: ORM-модель лида.

    Returns:
        str | None: Открытый телефон или `None`, если он отсутствует/повреждён.

    Notes:
        Повреждённый шифротекст не приводит к ошибке ответа API.

    Examples:
        >>> phone = decrypt_lead_phone(lead)
    """

    if not lead.phone:
        return None

    try:
        return decrypt_field(lead.phone)
    except FieldEncryptionError:
        return None


__all__ = [
    "decrypt_lead_phone",
    "encrypt_lead_phone",
    "normalize_lead_email",
    "normalize_lead_phone",
]
