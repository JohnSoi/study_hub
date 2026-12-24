"""
Асинхронное подключение к PostgreSQL и базовый класс ORM-моделей.
"""

from collections.abc import AsyncIterator
from enum import StrEnum

from sqlalchemy import MetaData, text
from sqlalchemy.ext.asyncio import AsyncEngine, AsyncSession, async_sessionmaker, create_async_engine
from sqlalchemy.orm import DeclarativeBase

from .config import settings
from .consts import NAMING_CONVENTION


class Base(DeclarativeBase):
    """
    Базовый декларативный класс для всех ORM-моделей StudyHub.

    Notes:
        Метаданные `Base.metadata` используют единый naming convention
        для ограничений и индексов и применяются Alembic для autogenerate.

    Examples:
        >>> class Example(Base):
        ...     __tablename__ = "example"
    """

    metadata = MetaData(naming_convention=NAMING_CONVENTION)


engine: AsyncEngine = create_async_engine(
    settings.database_url,
    pool_pre_ping=True,
)

async_session_factory: async_sessionmaker[AsyncSession] = async_sessionmaker(
    engine,
    expire_on_commit=False,
    autoflush=False,
)


def build_enum_check(column: str, enum_type: type[StrEnum]) -> str:
    """
    Строит SQL-выражение `CHECK` со списком допустимых значений `StrEnum`.

    Args:
        column: Имя проверяемой колонки в SQL-выражении.
        enum_type: Класс `StrEnum` с допустимыми значениями в нужном порядке.

    Returns:
        str: Выражение вида `column IN ('a', 'b')`.

    Notes:
        Позволяет держать единый источник истины для допустимых значений
        в моделях и не дублировать строковые литералы в `CheckConstraint`.

    Examples:
        >>> build_enum_check("type", TokenType)
        "type IN ('access', 'refresh')"
    """
    values: str = ", ".join(f"'{member.value}'" for member in enum_type)

    return f"{column} IN ({values})"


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


async def get_db_session() -> AsyncIterator[AsyncSession]:
    """
    Предоставляет асинхронную сессию SQLAlchemy как FastAPI-зависимость.

    Yields:
        AsyncSession: Сессия для запросов к PostgreSQL в рамках одного HTTP-запроса.

    Notes:
        При исключении сессия откатывается; коммит выполняет сервис или эндпоинт.

    Examples:
        >>> async for session in get_db_session():
        ...     pass
    """
    async with async_session_factory() as session:
        try:
            yield session
        except Exception:
            await session.rollback()
            raise


async def dispose_engine() -> None:
    """
    Закрывает пул соединений SQLAlchemy при остановке приложения.

    Notes:
        Вызывается в lifespan FastAPI после завершения обработки запросов.

    Examples:
        >>> await dispose_engine()
    """
    await engine.dispose()
