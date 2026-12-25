"""
Сервисы пользовательских аккаунтов модуля identity.
"""

from datetime import UTC, datetime
from typing import Any, cast
from uuid import UUID, uuid4

from sqlalchemy import func, or_, select
from sqlalchemy.exc import IntegrityError
from sqlalchemy.ext.asyncio import AsyncSession

from app.core import (
    ConflictError,
    Locale,
    UserRole,
    hash_password,
    validate_password,
)

from .models import User, UserDevice
from .utils import (
    normalize_email,
    normalize_full_name,
)


async def get_user_by_email(session: AsyncSession, email: str) -> User | None:
    """
    Находит пользователя по email без учёта регистра.

    Args:
        session: Асинхронная сессия SQLAlchemy.
        email: Email для поиска.

    Returns:
        User | None: Найденный пользователь или `None`.

    Notes:
        Поиск идёт по `lower(email)`, чтобы совпадать с уникальным индексом.

    Examples:
        >>> user = await get_user_by_email(session, "a@example.com")
    """
    normalized: str = normalize_email(email)
    statement: Any = select(User).where(func.lower(User.email) == normalized)
    result: Any = await session.execute(statement)

    return cast(User | None, result.scalar_one_or_none())


async def get_user_by_id(session: AsyncSession, user_id: UUID) -> User | None:
    """
    Находит пользователя по UUID.

    Args:
        session: Асинхронная сессия SQLAlchemy.
        user_id: UUID пользователя.

    Returns:
        User | None: Найденный пользователь или `None`.

    Notes:
        Используется зависимостями аутентификации и сервисами.

    Examples:
        >>> user = await get_user_by_id(session, user_id)
    """
    statement: Any = select(User).where(User.id == user_id)
    result: Any = await session.execute(statement)

    return cast(User | None, result.scalar_one_or_none())


async def create_user_account(
    session: AsyncSession,
    *,
    email: str,
    password: str,
    full_name: str,
    role: UserRole,
    has_all_branches: bool = False,
) -> User:
    """
    Создаёт учётную запись пользователя с проверкой пароля и уникальности email.

    Args:
        session: Асинхронная сессия SQLAlchemy.
        email: Email пользователя.
        password: Открытый пароль (минимум 15 символов).
        full_name: Полное имя пользователя.
        role: Роль создаваемого пользователя.
        has_all_branches: Признак доступа ко всем филиалам.

    Returns:
        User: Созданная ORM-модель пользователя.

    Raises:
        InvalidPasswordError: Если пароль не соответствует требованиям.
        UnprocessableError: Если имя пустое или слишком длинное.
        ConflictError: Если email уже занят.

    Notes:
        Пароль хэшируется Argon2id в ограниченном пуле потоков; в БД
        сохраняется нормализованный email в нижнем регистре.

    Examples:
        >>> user = await create_user_account(
        ...     session,
        ...     email="a@example.com",
        ...     password="valid-password-123",
        ...     full_name="Иван",
        ...     role=UserRole.STUDENT,
        ... )
    """
    validate_password(password)
    cleaned_name: str = normalize_full_name(full_name)
    normalized_email: str = normalize_email(email)
    existing: User | None = await get_user_by_email(session, normalized_email)

    if existing is not None:
        raise ConflictError("Пользователь с таким email уже существует.", code="email_taken")

    password_hash: str = await hash_password(password)
    user: User = User(
        email=normalized_email,
        password_hash=password_hash,
        role=role.value,
        full_name=cleaned_name,
        locale=Locale.RU.value,
        is_active=True,
        has_all_branches=has_all_branches,
    )
    session.add(user)

    try:
        await session.commit()
    except IntegrityError:
        await session.rollback()
        raise ConflictError("Пользователь с таким email уже существует.", code="email_taken") from None

    await session.refresh(user)

    return user


async def register_student(
    session: AsyncSession,
    *,
    email: str,
    password: str,
    full_name: str,
) -> User:
    """
    Регистрирует нового студента через публичную форму.

    Args:
        session: Асинхронная сессия SQLAlchemy.
        email: Email студента.
        password: Пароль (минимум 15 символов).
        full_name: Полное имя студента.

    Returns:
        User: Созданный пользователь с ролью `student`.

    Notes:
        Публичная регистрация всегда создаёт только роль `student`.

    Examples:
        >>> student = await register_student(
        ...     session,
        ...     email="a@example.com",
        ...     password="valid-password-123",
        ...     full_name="Иван",
        ... )
    """
    return await create_user_account(
        session,
        email=email,
        password=password,
        full_name=full_name,
        role=UserRole.STUDENT,
    )


async def create_admin_account(
    session: AsyncSession,
    *,
    email: str,
    password: str,
    full_name: str,
) -> User:
    """
    Создаёт администратора системы с доступом ко всем филиалам.

    Args:
        session: Асинхронная сессия SQLAlchemy.
        email: Email администратора.
        password: Пароль (минимум 15 символов).
        full_name: Полное имя администратора.

    Returns:
        User: Созданный администратор.

    Raises:
        ConflictError: Если пользователь с таким email уже существует.

    Notes:
        Используется CLI `python -m app.cli create_admin`.

    Examples:
        >>> admin = await create_admin_account(
        ...     session,
        ...     email="admin@example.com",
        ...     password="valid-password-123",
        ...     full_name="Администратор",
        ... )
    """
    return await create_user_account(
        session,
        email=email,
        password=password,
        full_name=full_name,
        role=UserRole.ADMIN,
        has_all_branches=True,
    )


async def list_users(
    session: AsyncSession,
    *,
    user_ids: frozenset[UUID] | None = None,
    search: str | None = None,
    exclude_roles: frozenset[str] | None = None,
    limit: int = 100,
    offset: int = 0,
) -> tuple[list[User], int]:
    """
    Возвращает страницу пользователей с фильтрами для административных списков.

    Args:
        session: Асинхронная сессия SQLAlchemy.
        user_ids: Необязательное множество UUID для ограничения выборки.
        search: Необязательная подстрока для поиска по email или ФИО.
        exclude_roles: Необязательное множество ролей, исключаемых из выборки.
        limit: Максимальное число записей на странице.
        offset: Смещение страницы.

    Returns:
        tuple[list[User], int]: Пользователи страницы и общее число подходящих записей.

    Notes:
        Если `user_ids` передан пустым множеством, возвращается пустой результат
        без запроса к БД. Поиск нечувствителен к регистру.

    Examples:
        >>> users, total = await list_users(session, limit=20, offset=0)
    """
    conditions: list[Any] = []

    if user_ids is not None:
        if not user_ids:
            return [], 0

        conditions.append(User.id.in_(user_ids))

    if exclude_roles:
        conditions.append(User.role.notin_(exclude_roles))

    if search is not None and search.strip():
        pattern: str = f"%{search.strip()}%"
        conditions.append(or_(User.email.ilike(pattern), User.full_name.ilike(pattern)))

    count_statement: Any = select(func.count()).select_from(User).where(*conditions)
    count_result: Any = await session.execute(count_statement)
    total: int = int(count_result.scalar_one())
    statement: Any = select(User).where(*conditions).order_by(User.created_at.desc()).limit(limit).offset(offset)
    result: Any = await session.execute(statement)
    users: list[User] = list(result.scalars().all())

    return users, total


async def count_active_admins(
    session: AsyncSession,
    *,
    excluding_user_id: UUID | None = None,
) -> int:
    """
    Считает активных администраторов системы.

    Args:
        session: Асинхронная сессия SQLAlchemy.
        excluding_user_id: Необязательный UUID пользователя, исключаемого из подсчёта.

    Returns:
        int: Количество активных пользователей с ролью `admin`.

    Notes:
        Используется для защиты последнего администратора от деактивации
        или смены роли.

    Examples:
        >>> admins_count = await count_active_admins(session, excluding_user_id=user_id)
    """
    statement: Any = (
        select(func.count())
        .select_from(User)
        .where(
            User.role == UserRole.ADMIN.value,
            User.is_active.is_(True),
        )
    )

    if excluding_user_id is not None:
        statement = statement.where(User.id != excluding_user_id)

    result: Any = await session.execute(statement)

    return int(result.scalar_one())


async def update_user_account(
    session: AsyncSession,
    user: User,
    *,
    full_name: str | None = None,
    role: UserRole | None = None,
    is_active: bool | None = None,
    password: str | None = None,
) -> User:
    """
    Обновляет административные поля пользователя.

    Args:
        session: Асинхронная сессия SQLAlchemy.
        user: Изменяемый пользователь.
        full_name: Новое полное имя или `None`, если не меняется.
        role: Новая роль или `None`, если не меняется.
        is_active: Новый признак активности или `None`, если не меняется.
        password: Новый пароль (минимум 15 символов) или `None`.

    Returns:
        User: Обновлённый пользователь.

    Raises:
        UnprocessableError: Если имя некорректно.
        InvalidPasswordError: Если новый пароль не соответствует требованиям.

    Notes:
        При назначении роли `admin` выставляется `has_all_branches=True`,
        при смене на другую роль — `False`. Отзыв Redis-сессий выполняет
        вызывающий слой при необходимости.

    Examples:
        >>> user = await update_user_account(session, user, full_name="Новое Имя")
    """

    if full_name is not None:
        user.full_name = normalize_full_name(full_name)

    if role is not None:
        user.role = role.value
        user.has_all_branches = role == UserRole.ADMIN

    if is_active is not None:
        user.is_active = is_active

    if password is not None:
        validate_password(password)
        user.password_hash = await hash_password(password)

    await session.commit()
    await session.refresh(user)

    return user


async def anonymize_user_account(session: AsyncSession, user: User) -> User:
    """
    Обезличивает персональные данные пользователя с сохранением истории.

    Args:
        session: Асинхронная сессия SQLAlchemy.
        user: Обезличиваемый пользователь.

    Returns:
        User: Обновлённый неактивный пользователь с обезличенными полями.

    Notes:
        Email и имя заменяются нейтральными значениями, вход блокируется
        (невалидный хеш пароля), роль сохраняется для истории финансовых
        и учебных записей.

    Examples:
        >>> user = await anonymize_user_account(session, user)
    """
    user.email = f"anonymized-{uuid4().hex}@invalid.local"
    user.full_name = "Анонимизированный пользователь"
    user.password_hash = f"disabled-{uuid4().hex}"
    user.is_active = False
    user.has_all_branches = False
    await session.commit()
    await session.refresh(user)

    return user


async def anonymize_user_devices(session: AsyncSession, user_id: UUID) -> None:
    """
    Обезличивает идентификаторы устройств пользователя и отзывает их.

    Args:
        session: Асинхронная сессия SQLAlchemy.
        user_id: UUID пользователя.

    Notes:
        Очищает `fcm_token` и `app_version`, заменяет `device_id` случайным
        значением и выставляет `revoked_at`.

    Examples:
        >>> await anonymize_user_devices(session, user.id)
    """
    statement: Any = select(UserDevice).where(UserDevice.user_id == user_id)
    result: Any = await session.execute(statement)
    devices: list[UserDevice] = list(result.scalars().all())
    now: datetime = datetime.now(UTC)

    for device in devices:
        device.device_id = f"anon-{uuid4().hex}"
        device.fcm_token = None
        device.app_version = None
        device.revoked_at = now

    await session.commit()


__all__ = [
    "anonymize_user_account",
    "anonymize_user_devices",
    "count_active_admins",
    "create_admin_account",
    "create_user_account",
    "get_user_by_email",
    "get_user_by_id",
    "list_users",
    "register_student",
    "update_user_account",
]
