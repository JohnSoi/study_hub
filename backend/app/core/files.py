"""
Безопасная работа с загружаемыми файлами: санитизация имён, проверка и ключи хранения.
"""

import unicodedata
from pathlib import Path
from urllib.parse import quote
from uuid import uuid4

from .config import settings
from .consts import (
    ALLOWED_UPLOAD_MIME_TYPES,
    BYTES_IN_MEGABYTE,
    FILENAME_MAX_LENGTH,
    FORBIDDEN_FILENAME_CHARS,
    UTF8_ENCODING,
)
from .exceptions import (
    ConfigurationError,
    FileTooLargeError,
    InvalidFileError,
    InvalidStorageKeyError,
    UnsupportedFileTypeError,
)
from .reserved import get_filename_extension, validate_mime_type
from .schemas import ValidatedFile


def sanitize_filename(filename: str) -> str:
    """
    Санитизирует отображаемое имя файла и убирает путь.

    Args:
        filename: Исходное имя файла или путь.

    Returns:
        str: Безопасное имя без каталогов, управляющих символов и опасных знаков.

    Notes:
        Учитываются разделители `/` и `\\`; имя ограничивается 255 символами
        с сохранением расширения. Пустой результат заменяется на `file`.

    Examples:
        >>> sanitize_filename("../../secret/report.pdf")
        'report.pdf'
    """
    normalized: str = unicodedata.normalize("NFC", filename).replace("\\", "/")
    basename: str = normalized.rsplit("/", 1)[-1]
    cleaned_chars: list[str] = []

    for char in basename:
        if unicodedata.category(char).startswith("C"):
            continue
        elif char in FORBIDDEN_FILENAME_CHARS:
            cleaned_chars.append("_")
        else:
            cleaned_chars.append(char)

    cleaned: str = "".join(cleaned_chars).strip()

    if not cleaned or cleaned in {".", ".."}:
        cleaned = "file"

    if len(cleaned) > FILENAME_MAX_LENGTH:
        extension: str = get_filename_extension(cleaned)
        base_limit: int = max(1, FILENAME_MAX_LENGTH - len(extension))
        base_name: str = cleaned[: -len(extension)] if extension else cleaned
        cleaned = f"{base_name[:base_limit]}{extension}"

    return cleaned


def validate_file_upload(
    filename: str,
    mime_type: str,
    size_bytes: int,
    *,
    max_size_mb: int | None = None,
) -> ValidatedFile:
    """
    Проверяет загружаемый файл по размеру, расширению и MIME-типу.

    Args:
        filename: Исходное имя файла.
        mime_type: Заявленный клиентом MIME-тип.
        size_bytes: Размер файла в байтах.
        max_size_mb: Необязательный лимит размера в мегабайтах; по умолчанию
            `MATERIAL_MAX_FILE_SIZE_MB`.

    Returns:
        ValidatedFile: Санитизированное имя, расширение, MIME-тип и размер.

    Raises:
        ConfigurationError: Если лимит размера в настройках не положителен.
        InvalidFileError: Если размер файла не положителен.
        FileTooLargeError: Если размер превышает лимит.
        UnsupportedFileTypeError: Если MIME-тип или расширение не в whitelist.

    Notes:
        Имя файла санитизируется до проверки расширения.

    Examples:
        >>> validated = validate_file_upload("report.pdf", "application/pdf", 1024)
        >>> validated.extension
        '.pdf'
    """
    limit_mb: int = max_size_mb if max_size_mb is not None else settings.material_max_file_size_mb

    if limit_mb <= 0:
        raise ConfigurationError("Лимит размера файла должен быть положительным.")

    if size_bytes <= 0:
        raise InvalidFileError("Файл пуст.")

    max_bytes: int = limit_mb * BYTES_IN_MEGABYTE

    if size_bytes > max_bytes:
        raise FileTooLargeError(details={"max_size_mb": limit_mb})

    sanitized: str = sanitize_filename(filename)
    extension: str = get_filename_extension(sanitized)
    normalized_mime: str = validate_mime_type(sanitized, mime_type)
    validated: ValidatedFile = ValidatedFile(
        sanitized_filename=sanitized,
        extension=extension,
        mime_type=normalized_mime,
        size_bytes=size_bytes,
    )

    return validated


def build_storage_key(extension: str) -> str:
    """
    Генерирует случайный ключ хранения файла: UUID и допустимое расширение.

    Args:
        extension: Расширение файла (например, `.pdf`).

    Returns:
        str: Ключ вида `<uuid4><extension>`.

    Raises:
        UnsupportedFileTypeError: Если расширение не входит в whitelist.

    Notes:
        Ключ не содержит исходного имени файла и безопасен для файловой системы.

    Examples:
        >>> key = build_storage_key(".pdf")
        >>> key.endswith(".pdf")
        True
    """
    normalized_extension: str = extension.strip().lower()
    allowed_extensions: set[str] = set().union(*ALLOWED_UPLOAD_MIME_TYPES.values())

    if normalized_extension not in allowed_extensions:
        raise UnsupportedFileTypeError(details={"extension": normalized_extension})

    storage_key: str = f"{uuid4()}{normalized_extension}"

    return storage_key


def resolve_storage_path(storage_key: str, *, upload_dir: Path | None = None) -> Path:
    """
    Возвращает безопасный путь к файлу внутри каталога загрузок.

    Args:
        storage_key: Ключ хранения, созданный `build_storage_key`.
        upload_dir: Необязательный каталог загрузок; по умолчанию `UPLOAD_DIR`.

    Returns:
        Path: Абсолютный путь к файлу внутри каталога загрузок.

    Raises:
        InvalidStorageKeyError: Если ключ пуст, содержит разделители пути,
            элементы `..` или выходит за пределы каталога загрузок.

    Notes:
        Защищает от path traversal и абсолютных путей; вложенные каталоги
        в ключе не допускаются.

    Examples:
        >>> path = resolve_storage_path("7b7c...-file.pdf")
    """
    is_invalid_key: bool = (
        not storage_key
        or storage_key in {".", ".."}
        or "/" in storage_key
        or "\\" in storage_key
        or "\x00" in storage_key
    )

    if is_invalid_key:
        raise InvalidStorageKeyError()

    base_dir: Path = (upload_dir if upload_dir is not None else settings.upload_path).resolve()
    candidate: Path = (base_dir / storage_key).resolve()
    is_inside_base: bool = candidate.parent == base_dir and candidate.name == storage_key

    if not is_inside_base:
        raise InvalidStorageKeyError()

    return candidate


def build_file_response_headers(filename: str, mime_type: str) -> dict[str, str]:
    """
    Формирует безопасные заголовки ответа для выдачи файла.

    Args:
        filename: Отображаемое имя файла для скачивания.
        mime_type: MIME-тип файла.

    Returns:
        dict[str, str]: Заголовки `Content-Disposition`, `Content-Type`
        `X-Content-Type-Options` и `Cache-Control`.

    Notes:
        Файл всегда отдаётся как вложение (`attachment`), с `nosniff`
        и запретом кэширования промежуточными прокси.

    Examples:
        >>> headers = build_file_response_headers("report.pdf", "application/pdf")
        >>> headers["X-Content-Type-Options"]
        'nosniff'
    """
    safe_name: str = sanitize_filename(filename)
    ascii_name: str = safe_name.encode("ascii", "ignore").decode("ascii").replace('"', "") or "file"
    encoded_name: str = quote(safe_name, safe="", encoding=UTF8_ENCODING)
    normalized_mime: str = mime_type.split(";", 1)[0].strip().lower() or "application/octet-stream"
    headers: dict[str, str] = {
        "Content-Disposition": f"attachment; filename=\"{ascii_name}\"; filename*=UTF-8''{encoded_name}",
        "Content-Type": normalized_mime,
        "X-Content-Type-Options": "nosniff",
        "Cache-Control": "private, no-store",
    }

    return headers
