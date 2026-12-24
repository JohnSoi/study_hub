"""
Асинхронное подключение к PostgreSQL и базовый класс ORM-моделей.
"""

from sqlalchemy import text
from sqlalchemy.ext.asyncio import AsyncEngine, AsyncSession, async_sessionmaker, create_async_engine
from sqlalchemy.orm import DeclarativeBase

from .config import settings


class Base(DeclarativeBase):
    """
    Базовый декларативный класс для всех ORM-моделей StudyHub.

    Notes:
        Метаданные `Base.metadata` используются Alembic для autogenerate.

    Examples:
        >>> class Example(Base):
        ...     __tablename__ = "example"
    """


engine: AsyncEngine = create_async_engine(
    settings.database_url,
    pool_pre_ping=True,
)

async_session_factory: async_sessionmaker[AsyncSession] = async_sessionmaker(
    engine,
    expire_on_commit=False,
    autoflush=False,
)


async def check_database() -> bool:
    """
    Проверяет доступность PostgreSQL простым запросом.

    Returns:
        bool: `True`, если соединение установлено и запрос выполнен успешно.

    Notes:
        Исключения подключения не пробрасываются, чтобы health-эндпоинт
        мог вернуть статус каждого компонента независимо.

    Examples:
        >>> await check_database()
        True
    """
    try:
        async with engine.connect() as connection:
            await connection.execute(text("SELECT 1"))

    except Exception:
        return False

    return True


async def dispose_engine() -> None:
    """
    Закрывает пул соединений SQLAlchemy при остановке приложения.

    Notes:
        Вызывается в lifespan FastAPI после завершения обработки запросов.

    Examples:
        >>> await dispose_engine()
    """
    await engine.dispose()
