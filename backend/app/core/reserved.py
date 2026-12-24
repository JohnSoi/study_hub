"""
Валидация доменных значений: slug, URL, пароль и MIME-типы загружаемых файлов.
"""

import unicodedata
from pathlib import PurePosixPath
from urllib.parse import SplitResult, urlsplit

from .config import settings
from .consts import (
    ALLOWED_UPLOAD_MIME_TYPES,
    ALLOWED_URL_SCHEMES,
    CYRILLIC_TRANSLITERATION,
    FILENAME_MAX_LENGTH,
    PASSWORD_MAX_LENGTH,
    PASSWORD_MIN_LENGTH,
    RESERVED_SLUGS,
    SLUG_ALLOWED_PATTERN,
    SLUG_MAX_LENGTH,
    SLUG_MIN_LENGTH,
    SLUG_PATTERN,
    URL_MAX_LENGTH,
)
from .exceptions import (
    InvalidPasswordError,
    InvalidSlugError,
    InvalidUrlError,
    UnsupportedFileTypeError,
)


def slugify(title: str) -> str:
    """
    Преобразует название в slug с транслитерацией кириллицы.

    Args:
        title: Исходное название курса или сущности.

    Returns:
        str: Slug из строчных латинских букв, цифр и дефисов длиной до 64 символов.

    Notes:
        Не гарантирует уникальность и минимальную длину 3 символа; для пустого
        результата возвращает `"item"`. Уникальность обеспечивается сервисом.

    Examples:
        >>> slugify("Алгебра 9 класс")
        'algebra-9-klass'
    """
    lowered: str = title.strip().lower()
    transliterated_parts: list[str] = []

    for char in lowered:
        if char in CYRILLIC_TRANSLITERATION:
            transliterated_parts.append(CYRILLIC_TRANSLITERATION[char])
        elif char.isascii():
            transliterated_parts.append(char)
        else:
            ascii_char: str = unicodedata.normalize("NFKD", char).encode("ascii", "ignore").decode("ascii")
            transliterated_parts.append(ascii_char.lower())

    combined: str = "".join(transliterated_parts)
    slug: str = SLUG_ALLOWED_PATTERN.sub("-", combined).strip("-")
    slug = slug[:SLUG_MAX_LENGTH].strip("-")

    if not slug:
        return "item"

    return slug


def validate_slug(slug: str, *, reserved: frozenset[str] | None = None) -> str:
    """
    Проверяет slug на формат, длину и зарезервированные слова.

    Args:
        slug: Проверяемый slug.
        reserved: Необязательное множество зарезервированных значений.

    Returns:
        str: Проверенный slug без изменений.

    Raises:
        InvalidSlugError: Если slug не соответствует шаблону, длине или зарезервирован.

    Notes:
        Разрешены только строчные латинские буквы, цифры и одиночные дефисы;
        длина — от 3 до 64 символов.

    Examples:
        >>> validate_slug("algebra-9-klass")
        'algebra-9-klass'
    """
    reserved_values: frozenset[str] = reserved if reserved is not None else RESERVED_SLUGS
    is_valid: bool = (
        SLUG_MIN_LENGTH <= len(slug) <= SLUG_MAX_LENGTH
        and SLUG_PATTERN.fullmatch(slug) is not None
        and slug not in reserved_values
    )

    if not is_valid:
        raise InvalidSlugError()

    return slug


def get_own_hosts() -> set[str]:
    """
    Возвращает множество хостов приложения, на которые нельзя ссылаться.

    Returns:
        set[str]: Нормализованные имена хостов из `BASE_URL` и локальные адреса.

    Notes:
        Для локального `BASE_URL` дополнительно блокируются `localhost`,
        `127.0.0.1` и `::1`, чтобы запретить самоссылки в dev-окружении.

    Examples:
        >>> hosts = get_own_hosts()
        >>> isinstance(hosts, set)
        True
    """
    try:
        own_host: str | None = urlsplit(settings.base_url).hostname
    except ValueError:
        own_host = None

    hosts: set[str] = set()

    if own_host:
        normalized: str = own_host.lower().rstrip(".")
        hosts.add(normalized)

        if normalized in {"localhost", "127.0.0.1", "::1"}:
            hosts.update({"localhost", "127.0.0.1", "::1"})

    return hosts


def contains_forbidden_url_chars(value: str) -> bool:
    """
    Проверяет наличие управляющих символов и пробелов в URL.

    Args:
        value: Проверяемая строка URL.

    Returns:
        bool: `True`, если найдены символы с кодом меньше 32 или пробельные символы.

    Notes:
        Пробелы и управляющие символы в URL запрещены, чтобы исключить
        обход проверки хоста и инъекции в заголовки.

    Examples:
        >>> contains_forbidden_url_chars("https://example.com/a b")
        True
    """
    return any(ord(char) < 32 or char.isspace() for char in value)


def is_own_host(hostname: str) -> bool:
    """
    Проверяет, относится ли хост к собственному приложению или его поддоменам.

    Args:
        hostname: Имя хоста из URL.

    Returns:
        bool: `True`, если хост совпадает с хостом приложения или его поддоменом.

    Notes:
        Сравнение выполняется без учёта регистра и завершающей точки DNS.

    Examples:
        >>> is_own_host("example.com") in {True, False}
        True
    """
    normalized_host: str = hostname.lower().rstrip(".")
    return any(normalized_host == own_host or normalized_host.endswith(f".{own_host}") for own_host in get_own_hosts())


def _normalize_url_input(url: str) -> str:
    """Обрезает пробелы и проверяет базовую длину и символы URL."""
    cleaned: str = url.strip()

    if not cleaned or len(cleaned) > URL_MAX_LENGTH:
        raise InvalidUrlError()

    if contains_forbidden_url_chars(cleaned):
        raise InvalidUrlError()

    return cleaned


def _split_url(value: str) -> SplitResult:
    """Разбирает URL и преобразует ошибку синтаксиса в `InvalidUrlError`."""
    try:
        return urlsplit(value)
    except ValueError:
        raise InvalidUrlError() from None


def _extract_url_hostname(parsed: SplitResult) -> str:
    """Проверяет схему, хост, порт и отсутствие учётных данных в URL."""

    if parsed.scheme.lower() not in ALLOWED_URL_SCHEMES:
        raise InvalidUrlError()

    hostname: str | None = parsed.hostname

    if not hostname:
        raise InvalidUrlError()

    if parsed.username is not None or parsed.password is not None:
        raise InvalidUrlError()

    try:
        port: int | None = parsed.port
    except ValueError:
        raise InvalidUrlError() from None

    if port is not None and not 1 <= port <= 65535:
        raise InvalidUrlError()

    return hostname


def parse_url(url: str) -> SplitResult:
    """
    Разбирает и проверяет базовый синтаксис HTTP/HTTPS URL.

    Args:
        url: Проверяемая строка URL.

    Returns:
        SplitResult: Результат разбора URL с проверенными схемой, хостом и портом.

    Raises:
        InvalidUrlError: Если URL пуст, слишком длинный, содержит запрещённые
            символы или имеет недопустимую схему, хост, порт либо учётные данные.

    Notes:
        Проверка самоссылок на собственный хост выполняется отдельно в `validate_url`.

    Examples:
        >>> parse_url("https://example.com/room").hostname
        'example.com'
    """
    cleaned: str = _normalize_url_input(url)
    parsed: SplitResult = _split_url(cleaned)
    _extract_url_hostname(parsed)

    return parsed


def validate_url(url: str) -> str:
    """
    Проверяет URL: только `http`/`https` и без самоссылок на собственный хост.

    Args:
        url: Проверяемая строка URL.

    Returns:
        str: Проверенный URL без ведущих и хвостовых пробелов.

    Raises:
        InvalidUrlError: Если URL некорректен, использует запрещённую схему,
            содержит учётные данные или указывает на собственный хост.

    Notes:
        Ссылки с учётными данными (`user:pass@host`), пробелами и управляющими
        символами отклоняются. Длина ограничена 2048 символами.

    Examples:
        >>> validate_url("https://meet.example.com/room/1")
        'https://meet.example.com/room/1'
    """
    parsed: SplitResult = parse_url(url)
    hostname: str | None = parsed.hostname

    if hostname is None or is_own_host(hostname):
        raise InvalidUrlError()

    return url.strip()


def validate_password(password: str) -> str:
    """
    Проверяет пароль на минимальную и максимальную длину.

    Args:
        password: Проверяемый пароль.

    Returns:
        str: Проверенный пароль без изменений.

    Raises:
        InvalidPasswordError: Если пароль короче 15, длиннее 128 символов
            или состоит только из пробельных символов.

    Notes:
        Пробелы внутри пароля разрешены; ведущие и хвостовые не обрезаются.

    Examples:
        >>> validate_password("correct-horse-battery")
        'correct-horse-battery'
    """
    is_valid: bool = PASSWORD_MIN_LENGTH <= len(password) <= PASSWORD_MAX_LENGTH and bool(password.strip())

    if not is_valid:
        raise InvalidPasswordError(
            details={
                "min_length": PASSWORD_MIN_LENGTH,
                "max_length": PASSWORD_MAX_LENGTH,
            }
        )

    return password


def get_filename_extension(filename: str) -> str:
    """
    Возвращает расширение файла в нижнем регистре с ведущей точкой.

    Args:
        filename: Имя файла или путь к нему.

    Returns:
        str: Расширение (например, `.pdf`) или пустая строка, если его нет.

    Notes:
        Учитывается только последний сегмент пути; регистр расширения не важен.

    Examples:
        >>> get_filename_extension("C:/docs/Report.PDF")
        '.pdf'
    """
    basename: str = PurePosixPath(filename.replace("\\", "/")).name

    return PurePosixPath(basename).suffix.lower()


def validate_mime_type(filename: str, mime_type: str) -> str:
    """
    Проверяет MIME-тип и расширение файла по whitelist.

    Args:
        filename: Имя файла с расширением.
        mime_type: Заявленный MIME-тип (параметры после `;` игнорируются).

    Returns:
        str: Нормализованный MIME-тип из whitelist.

    Raises:
        UnsupportedFileTypeError: Если MIME-тип не входит в whitelist или
            расширение файла не соответствует допустимым для этого типа.

    Notes:
        Допустимые пары MIME-тип — расширение задаются `ALLOWED_UPLOAD_MIME_TYPES`.

    Examples:
        >>> validate_mime_type("report.pdf", "application/pdf")
        'application/pdf'
    """
    normalized_mime: str = mime_type.split(";", 1)[0].strip().lower()
    allowed_extensions: frozenset[str] | None = ALLOWED_UPLOAD_MIME_TYPES.get(normalized_mime)

    if allowed_extensions is None:
        raise UnsupportedFileTypeError(details={"mime_type": normalized_mime})

    extension: str = get_filename_extension(filename)

    if extension not in allowed_extensions:
        raise UnsupportedFileTypeError(details={"mime_type": normalized_mime, "extension": extension})

    return normalized_mime


def get_max_filename_length() -> int:
    """
    Возвращает максимальную длину имени файла.

    Returns:
        int: Значение константы `FILENAME_MAX_LENGTH`.

    Notes:
        Ограничение учитывает расширение и используется при санитизации.

    Examples:
        >>> get_max_filename_length()
        255
    """
    return FILENAME_MAX_LENGTH
