"""
Юнит-тесты валидации файлов, санитизации имён и безопасных путей хранения.
"""

from pathlib import Path
from uuid import UUID

import pytest

from app.core import (
    FileTooLargeError,
    InvalidFileError,
    InvalidStorageKeyError,
    UnsupportedFileTypeError,
    build_file_response_headers,
    build_storage_key,
    resolve_storage_path,
    sanitize_filename,
    validate_file_upload,
)


def test_sanitize_filename_strips_paths_and_unsafe_chars() -> None:
    """Проверяет удаление каталогов, управляющих символов и опасных знаков."""
    assert sanitize_filename("../../secret/report.pdf") == "report.pdf"
    assert sanitize_filename("C:\\temp\\file<1>?.txt") == "file_1__.txt"
    assert sanitize_filename("bad\x00name\n.txt") == "badname.txt"
    assert sanitize_filename("") == "file"
    assert sanitize_filename("..") == "file"


def test_sanitize_filename_truncates_preserving_extension() -> None:
    """Проверяет ограничение длины имени с сохранением расширения."""
    sanitized: str = sanitize_filename(f"{'a' * 400}.pdf")

    assert len(sanitized) == 255
    assert sanitized.endswith(".pdf")


def test_validate_file_upload_success() -> None:
    """Проверяет успешную валидацию файла."""
    validated = validate_file_upload("C:\\docs\\Report.PDF", "application/pdf; charset=binary", 1024, max_size_mb=5)

    assert validated.sanitized_filename == "Report.PDF"
    assert validated.extension == ".pdf"
    assert validated.mime_type == "application/pdf"
    assert validated.size_bytes == 1024


def test_validate_file_upload_rejects_empty_large_and_wrong_type() -> None:
    """Проверяет ошибки пустого файла, превышения размера и типа."""
    with pytest.raises(InvalidFileError):
        validate_file_upload("report.pdf", "application/pdf", 0, max_size_mb=5)

    with pytest.raises(FileTooLargeError):
        validate_file_upload("report.pdf", "application/pdf", 6 * 1024 * 1024, max_size_mb=5)

    with pytest.raises(UnsupportedFileTypeError):
        validate_file_upload("report.pdf", "image/png", 1024, max_size_mb=5)


def test_build_storage_key_has_uuid_and_allowed_extension() -> None:
    """Проверяет формат ключа хранения и отклонение недопустимых расширений."""
    key: str = build_storage_key(".PDF")

    uuid_part: str = key[: -len(".pdf")]
    parsed: UUID = UUID(uuid_part)
    assert str(parsed) == uuid_part
    assert key.endswith(".pdf")

    with pytest.raises(UnsupportedFileTypeError):
        build_storage_key(".exe")


def test_resolve_storage_path_prevents_traversal(tmp_path: Path) -> None:
    """Проверяет возврат безопасного пути и защиту от path traversal."""
    storage_key: str = build_storage_key(".pdf")
    path: Path = resolve_storage_path(storage_key, upload_dir=tmp_path)

    assert path.parent == tmp_path.resolve()
    assert path.name == storage_key

    for invalid_key in ("", ".", "..", "../secret.pdf", "sub/file.pdf", "C:\\file.pdf", "bad\x00key.pdf"):
        with pytest.raises(InvalidStorageKeyError):
            resolve_storage_path(invalid_key, upload_dir=tmp_path)


def test_build_file_response_headers() -> None:
    """Проверяет заголовки безопасной выдачи файла."""
    headers: dict[str, str] = build_file_response_headers("Отчёт 2026.pdf", "application/pdf")

    assert headers["Content-Disposition"].startswith("attachment;")
    assert "filename*=UTF-8''" in headers["Content-Disposition"]
    assert headers["Content-Type"] == "application/pdf"
    assert headers["X-Content-Type-Options"] == "nosniff"
    assert headers["Cache-Control"] == "private, no-store"
