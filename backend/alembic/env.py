"""
Асинхронное окружение Alembic для миграций StudyHub.
"""

import asyncio
from logging.config import fileConfig

from sqlalchemy import pool
from sqlalchemy.engine import Connection
from sqlalchemy.ext.asyncio import AsyncEngine, async_engine_from_config

from alembic import context
from app.core import Base, settings
from app.modules import import_all_models

import_all_models()

config = context.config

if config.config_file_name is not None:
    fileConfig(config.config_file_name)

config.set_main_option("sqlalchemy.url", settings.database_url.replace("%", "%%"))
target_metadata = Base.metadata


def run_migrations_offline() -> None:
    """
    Запускает генерацию миграций в offline-режиме без подключения к БД.

    Notes:
        Используется URL из `Settings` и literal-режим для SQL-скриптов.

    Examples:
        >>> run_migrations_offline()  # при вызове с флагом --sql
    """
    url: str = settings.database_url
    context.configure(
        url=url,
        target_metadata=target_metadata,
        literal_binds=True,
        dialect_opts={"paramstyle": "named"},
        compare_type=True,
    )

    with context.begin_transaction():
        context.run_migrations()


def do_run_migrations(connection: Connection) -> None:
    """
    Выполняет миграции в синхронной обёртке поверх async-соединения.

    Args:
        connection: Синхронное соединение SQLAlchemy из `run_sync`.

    Notes:
        Вызывается через `AsyncConnection.run_sync`.

    Examples:
        >>> await async_connection.run_sync(do_run_migrations)
    """
    context.configure(
        connection=connection,
        target_metadata=target_metadata,
        compare_type=True,
    )

    with context.begin_transaction():
        context.run_migrations()


async def run_async_migrations() -> None:
    """
    Создаёт асинхронный движок и применяет миграции в одном соединении.

    Notes:
        Пул `NullPool` не удерживает соединения после завершения миграций.

    Examples:
        >>> asyncio.run(run_async_migrations())
    """
    connectable: AsyncEngine = async_engine_from_config(
        config.get_section(config.config_ini_section, {}),
        prefix="sqlalchemy.",
        poolclass=pool.NullPool,
    )

    async with connectable.connect() as connection:
        await connection.run_sync(do_run_migrations)

    await connectable.dispose()


def run_migrations_online() -> None:
    """
    Запускает online-миграции через асинхронное событие.

    Notes:
        Использует отдельный event loop, так как Alembic CLI синхронный.

    Examples:
        >>> run_migrations_online()
    """
    asyncio.run(run_async_migrations())


if context.is_offline_mode():
    run_migrations_offline()
else:
    run_migrations_online()
