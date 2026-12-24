"""
Пакет доменных модулей StudyHub.
"""

from importlib import import_module

from .consts import MODULE_NAMES


def import_all_models() -> None:
    """
    Импортирует модели всех доменных модулей для регистрации в `Base.metadata`.

    Notes:
        Вызывается Alembic и тестами миграций до построения метаданных.
        Повторные вызовы безопасны благодаря кэшу импорта Python.

    Examples:
        >>> import_all_models()
    """

    for module_name in MODULE_NAMES:
        import_module(f"{__name__}.{module_name}")


__all__ = ["MODULE_NAMES", "import_all_models"]
