"""
Работа с локальным файловым хранилищем загрузок.
"""

import asyncio
import uuid
from pathlib import Path

from .config import settings
from .consts import UTF8_ENCODING


def ensure_upload_dir() -> Path:
    """
    Создаёт каталог файлового хранилища, если он отсутствует.

    Returns:
        Path: Путь к существующему каталогу загрузок.

    Notes:
        Каталог создаётся рекурсивно вместе с родительскими директориями.

    Examples:
        >>> upload_dir = ensure_upload_dir()
        >>> upload_dir.is_dir()
        True
    """
    upload_dir: Path = settings.upload_path
    upload_dir.mkdir(parents=True, exist_ok=True)

    return upload_dir


def _probe_storage() -> bool:
    """Проверяет возможность записи в каталог загрузок пробным файлом."""
    try:
        upload_dir: Path = ensure_upload_dir()
        probe_path: Path = upload_dir / f".probe-{uuid.uuid4().hex}"
        probe_path.write_text("ok", encoding=UTF8_ENCODING)
        probe_path.unlink()

    except OSError:
        return False

    return True


async def check_storage() -> bool:
    """
    Проверяет доступность и записываемость файлового хранилища.

    Returns:
        bool: `True`, если в каталог загрузок удалось записать пробный файл.

    Notes:
        Проверка выполняется в отдельном потоке, чтобы не блокировать event loop.

    Examples:
        >>> await check_storage()
        True
    """
    return await asyncio.to_thread(_probe_storage)
