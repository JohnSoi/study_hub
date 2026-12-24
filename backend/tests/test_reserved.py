"""
Юнит-тесты валидации slug, URL, пароля и MIME-типов.
"""

import pytest

from app.core import (
    InvalidPasswordError,
    InvalidSlugError,
    InvalidUrlError,
    UnsupportedFileTypeError,
    get_filename_extension,
    settings,
    slugify,
    validate_mime_type,
    validate_password,
    validate_slug,
    validate_url,
)


def test_slugify_transliterates_cyrillic() -> None:
    """Проверяет транслитерацию кириллицы и формат slug."""
    assert slugify("Алгебра 9 класс") == "algebra-9-klass"
    assert slugify("  English B1: Speaking!  ") == "english-b1-speaking"
    assert slugify("!!!") == "item"


def test_validate_slug_accepts_valid_and_rejects_invalid() -> None:
    """Проверяет допустимый slug, формат, длину и зарезервированные слова."""
    assert validate_slug("algebra-9-klass") == "algebra-9-klass"

    for invalid_slug in ("ab", "Algebra", "with_underscore", "double--dash", "-lead", "trail-", "metrics"):
        with pytest.raises(InvalidSlugError):
            validate_slug(invalid_slug)

    with pytest.raises(InvalidSlugError):
        validate_slug("a" * 65)


def test_validate_url_accepts_http_and_https() -> None:
    """Проверяет допустимые HTTP/HTTPS ссылки."""
    assert validate_url("https://meet.example.com/room/1") == "https://meet.example.com/room/1"
    assert validate_url("  http://example.org/path?x=1  ") == "http://example.org/path?x=1"


def test_validate_url_rejects_bad_urls_and_self_host() -> None:
    """Проверяет отклонение опасных схем, учётных данных и ссылок на свой хост."""
    invalid_urls: list[str] = [
        "ftp://example.com/file",
        "javascript:alert(1)",
        "https://user:pass@example.com/room",
        "https://example.com/with space",
        "not-a-url",
        "https://",
        f"{settings.base_url}/self",
        "http://localhost:8080/docs",
    ]

    for url in invalid_urls:
        with pytest.raises(InvalidUrlError):
            validate_url(url)


def test_validate_password_length_limits() -> None:
    """Проверяет минимальную и максимальную длину пароля."""
    assert validate_password("correct-horse-battery") == "correct-horse-battery"
    assert validate_password("a" * 128) == "a" * 128

    for password in ("short", "a" * 14, " " * 20, "a" * 129):
        with pytest.raises(InvalidPasswordError):
            validate_password(password)


def test_validate_mime_type_matches_extension() -> None:
    """Проверяет whitelist MIME-типов и соответствие расширению."""
    assert validate_mime_type("report.pdf", "application/pdf") == "application/pdf"
    assert validate_mime_type("report.pdf", "application/pdf; charset=binary") == "application/pdf"
    assert validate_mime_type("photo.JPG", "image/jpeg") == "image/jpeg"

    with pytest.raises(UnsupportedFileTypeError):
        validate_mime_type("report.pdf", "image/png")

    with pytest.raises(UnsupportedFileTypeError):
        validate_mime_type("script.exe", "application/x-msdownload")

    with pytest.raises(UnsupportedFileTypeError):
        validate_mime_type("report.pdf", "application/octet-stream")


def test_get_filename_extension_handles_paths_and_case() -> None:
    """Проверяет извлечение расширения из путей и регистра."""
    assert get_filename_extension("C:\\docs\\Report.PDF") == ".pdf"
    assert get_filename_extension("archive.tar.gz") == ".gz"
    assert get_filename_extension(".gitignore") == ""
