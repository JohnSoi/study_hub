"""
Сервисы аутентификации, refresh-сессий и устройств модуля identity.
"""

from collections.abc import AsyncIterator, Awaitable
from datetime import UTC, datetime
from typing import Any, cast
from uuid import UUID, uuid4

from sqlalchemy import func, or_, select
from sqlalchemy.exc import IntegrityError
from sqlalchemy.ext.asyncio import AsyncSession

from app.core import (
    ConflictError,
    InvalidCredentialsError,
    InvalidTokenError,
    Locale,
    NotFoundError,
    TokenPayload,
    TokenType,
    UnprocessableError,
    UserRole,
    create_access_token,
    create_refresh_token,
    decode_token,
    hash_password,
    redis_client,
    settings,
    validate_password,
    verify_password,
    verify_password_or_dummy,
)

from .consts import MIN_SECONDS_TTL
from .models import User, UserDevice
from .schemas import (
    IssuedTokens,
    RefreshSessionRecord,
)
from .types import DevicePlatform, RefreshTokenStatus
from .utils import (
    build_refresh_family_key,
    build_refresh_jti_key,
    build_user_family_pattern,
    build_user_refresh_pattern,
    decode_refresh_session,
    encode_refresh_session,
    normalize_email,
    normalize_full_name,
    refresh_family_ttl_seconds,
    refresh_ttl_from_exp,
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


async def authenticate_user(session: AsyncSession, *, email: str, password: str) -> User:
    """
    Проверяет учётные данные пользователя.

    Args:
        session: Асинхронная сессия SQLAlchemy.
        email: Email пользователя.
        password: Открытый пароль.

    Returns:
        User: Аутентифицированный активный пользователь.

    Raises:
        InvalidCredentialsError: При неверном пароле, несуществующем email
            или неактивном аккаунте — с одинаковым публичным ответом `401`.

    Notes:
        Для несуществующего email выполняется проверка по dummy-хэшу,
        чтобы время ответа не раскрывало наличие учётной записи.

    Examples:
        >>> user = await authenticate_user(session, email="a@example.com", password="valid-password-123")
    """
    user: User | None = await get_user_by_email(session, email)
    password_hash: str | None = user.password_hash if user is not None else None
    password_valid: bool = await verify_password_or_dummy(password, password_hash)

    if user is None or not user.is_active or not password_valid:
        raise InvalidCredentialsError()

    return user


async def update_user_profile(
    session: AsyncSession,
    user: User,
    *,
    full_name: str | None,
    locale: Locale | None,
) -> User:
    """
    Обновляет разрешённые поля собственного профиля пользователя.

    Args:
        session: Асинхронная сессия SQLAlchemy.
        user: Изменяемый пользователь.
        full_name: Новое полное имя или `None`, если не меняется.
        locale: Новая локаль интерфейса или `None`, если не меняется.

    Returns:
        User: Обновлённый пользователь.

    Raises:
        UnprocessableError: Если новое имя некорректно.

    Notes:
        Email и роль через этот сервис не изменяются.

    Examples:
        >>> user = await update_user_profile(session, user, full_name="Иван", locale=None)
    """

    if full_name is not None:
        user.full_name = normalize_full_name(full_name)

    if locale is not None:
        user.locale = locale.value

    await session.commit()
    await session.refresh(user)

    return user


async def change_user_password(
    session: AsyncSession,
    user: User,
    *,
    old_password: str,
    new_password: str,
) -> None:
    """
    Меняет пароль пользователя после проверки текущего пароля.

    Args:
        session: Асинхронная сессия SQLAlchemy.
        user: Пользователь, меняющий пароль.
        old_password: Текущий пароль.
        new_password: Новый пароль (минимум 15 символов).

    Raises:
        InvalidCredentialsError: Если текущий пароль неверен.
        InvalidPasswordError: Если новый пароль не соответствует требованиям.

    Notes:
        Отзыв refresh-сессий выполняет вызывающий слой после успешного коммита.

    Examples:
        >>> await change_user_password(
        ...     session,
        ...     user,
        ...     old_password="old-password-12345",
        ...     new_password="new-password-12345",
        ... )
    """
    is_current_valid: bool = await verify_password(old_password, user.password_hash)

    if not is_current_valid:
        raise InvalidCredentialsError("Неверный текущий пароль.", code="invalid_current_password")

    validate_password(new_password)
    user.password_hash = await hash_password(new_password)
    await session.commit()


async def save_refresh_session(
    user_id: UUID,
    payload: TokenPayload,
    record: RefreshSessionRecord,
    *,
    ttl_seconds: int,
) -> None:
    """
    Сохраняет запись refresh-токена и добавляет `jti` в множество семейства.

    Args:
        user_id: UUID пользователя.
        payload: Claims refresh-токена (`jti`, `fam`, `exp`).
        record: Сохраняемое состояние токена.
        ttl_seconds: TTL ключа `jti` в секундах.

    Notes:
        Семейство получает полный TTL refresh-токена; старое значение
        обновляется при ротации.

    Examples:
        >>> await save_refresh_session(user.id, payload, record, ttl_seconds=600)
    """
    jti_key: str = build_refresh_jti_key(user_id, payload.jti)
    family_key: str = build_refresh_family_key(user_id, payload.fam)
    ttl: int = max(MIN_SECONDS_TTL, ttl_seconds)
    encoded: str = encode_refresh_session(record)
    await cast(Awaitable[Any], redis_client.set(jti_key, encoded, ex=ttl))
    await cast(Awaitable[Any], redis_client.sadd(family_key, payload.jti))
    await cast(Awaitable[Any], redis_client.expire(family_key, refresh_family_ttl_seconds()))


async def get_refresh_session(user_id: UUID, jti: str) -> RefreshSessionRecord | None:
    """
    Читает состояние refresh-токена из Redis.

    Args:
        user_id: UUID пользователя.
        jti: Идентификатор refresh-токена.

    Returns:
        RefreshSessionRecord | None: Запись сессии или `None`, если ключ отсутствует
        либо повреждён.

    Notes:
        Ключ строится по шаблону `refresh:{user_id}:{jti}`.

    Examples:
        >>> record = await get_refresh_session(user.id, "jti-1")
    """
    jti_key: str = build_refresh_jti_key(user_id, jti)
    raw_value: str | None = await cast(Awaitable[str | None], redis_client.get(jti_key))

    if raw_value is None:
        return None

    return decode_refresh_session(raw_value)


async def revoke_family(user_id: UUID, family_id: str) -> None:
    """
    Отзывает всё семейство refresh-токенов пользователя.

    Args:
        user_id: UUID пользователя.
        family_id: Идентификатор семейства (`fam`).

    Notes:
        Удаляет все ключи `jti` и множество семейства; повторный вызов безопасен.

    Examples:
        >>> await revoke_family(user.id, payload.fam)
    """
    family_key: str = build_refresh_family_key(user_id, family_id)
    members: set[str] = await cast(Awaitable[set[str]], redis_client.smembers(family_key))
    keys_to_delete: list[str] = [build_refresh_jti_key(user_id, jti) for jti in members]

    if not members:
        await cast(Awaitable[Any], redis_client.delete(family_key))
        return

    keys_to_delete.append(family_key)
    await cast(Awaitable[Any], redis_client.delete(*keys_to_delete))


async def revoke_all_user_sessions(user_id: UUID, *, except_family_id: str | None = None) -> None:
    """
    Отзывает все refresh-сессии пользователя, кроме текущей.

    Args:
        user_id: UUID пользователя.
        except_family_id: Семейство, которое нужно оставить активным
            (обычно текущая сессия смены пароля).

    Notes:
        Сканирует ключи `refresh:{user_id}:*` и `refresh:family:{user_id}:*`
        через `SCAN`, не используя блокирующую команду `KEYS`.

    Examples:
        >>> await revoke_all_user_sessions(user.id, except_family_id=current_payload.fam)
    """
    families_to_revoke: set[str] = set()
    jti_pattern: str = build_user_refresh_pattern(user_id)
    jti_keys: AsyncIterator[str] = cast(
        AsyncIterator[str],
        redis_client.scan_iter(match=jti_pattern, count=100),
    )

    async for key in jti_keys:
        raw_value: str | None = await cast(Awaitable[str | None], redis_client.get(key))

        if raw_value is None:
            continue

        record: RefreshSessionRecord | None = decode_refresh_session(raw_value)

        if record is not None and record.fam != except_family_id:
            families_to_revoke.add(record.fam)

    family_pattern: str = build_user_family_pattern(user_id)
    family_keys: AsyncIterator[str] = cast(
        AsyncIterator[str],
        redis_client.scan_iter(match=family_pattern, count=100),
    )

    async for family_key in family_keys:
        family_id: str = family_key.rsplit(":", 1)[-1]

        if family_id != except_family_id:
            families_to_revoke.add(family_id)

    for family_id in families_to_revoke:
        await revoke_family(user_id, family_id)


async def revoke_device_sessions(user_id: UUID, device_id: str) -> None:
    """
    Отзывает refresh-семейства, привязанные к устройству.

    Args:
        user_id: UUID пользователя.
        device_id: Идентификатор устройства клиента.

    Notes:
        Находит семейства через поля `did` в записях Redis и отзывает
        каждое из них.

    Examples:
        >>> await revoke_device_sessions(user.id, "device-1")
    """
    families_to_revoke: set[str] = set()
    pattern: str = build_user_refresh_pattern(user_id)
    keys: AsyncIterator[str] = cast(AsyncIterator[str], redis_client.scan_iter(match=pattern, count=100))

    async for key in keys:
        raw_value: str | None = await cast(Awaitable[str | None], redis_client.get(key))

        if raw_value is None:
            continue

        record: RefreshSessionRecord | None = decode_refresh_session(raw_value)

        if record is not None and record.did == device_id:
            families_to_revoke.add(record.fam)

    for family_id in families_to_revoke:
        await revoke_family(user_id, family_id)


async def register_or_update_device(
    session: AsyncSession,
    user: User,
    *,
    device_id: str,
    platform: DevicePlatform | None,
    app_version: str | None,
    fcm_token: str | None,
) -> UserDevice:
    """
    Регистрирует или обновляет устройство пользователя при mobile-входе.

    Args:
        session: Асинхронная сессия SQLAlchemy.
        user: Владелец устройства.
        device_id: Идентификатор устройства клиента.
        platform: Платформа устройства (обязательна для нового входа).
        app_version: Версия клиента.
        fcm_token: Токен Firebase Cloud Messaging.

    Returns:
        UserDevice: Созданная или обновлённая запись устройства.

    Raises:
        UnprocessableError: Если не указана платформа устройства.
        ConflictError: Если `device_id` уже привязан к другому пользователю.

    Notes:
        Повторный вход с того же устройства обновляет активность и снимает
        прежний признак отзыва.

    Examples:
        >>> device = await register_or_update_device(
        ...     session,
        ...     user,
        ...     device_id="device-1",
        ...     platform=DevicePlatform.ANDROID,
        ...     app_version="1.0.0",
        ...     fcm_token=None,
        ... )
    """

    if platform is None:
        raise UnprocessableError("Для устройства необходимо указать platform.", code="platform_required")

    statement: Any = select(UserDevice).where(UserDevice.device_id == device_id)
    result: Any = await session.execute(statement)
    device: UserDevice | None = cast(UserDevice | None, result.scalar_one_or_none())

    if device is not None and device.user_id != user.id:
        raise ConflictError("Устройство уже привязано к другому пользователю.", code="device_in_use")

    now: datetime = datetime.now(UTC)

    if device is None:
        device = UserDevice(
            user_id=user.id,
            platform=platform.value,
            device_id=device_id,
            app_version=app_version,
            fcm_token=fcm_token,
            last_seen_at=now,
            revoked_at=None,
        )
        session.add(device)
    else:
        device.platform = platform.value
        device.app_version = app_version
        device.fcm_token = fcm_token
        device.last_seen_at = now
        device.revoked_at = None

    await session.commit()
    await session.refresh(device)

    return device


async def issue_session(
    session: AsyncSession,
    user: User,
    *,
    device_id: str | None = None,
    platform: DevicePlatform | None = None,
    app_version: str | None = None,
    fcm_token: str | None = None,
) -> IssuedTokens:
    """
    Создаёт новую сессию пользователя: JWT-пару и запись refresh в Redis.

    Args:
        session: Асинхронная сессия SQLAlchemy.
        user: Аутентифицированный пользователь.
        device_id: Идентификатор устройства для mobile-входа.
        platform: Платформа устройства для mobile-входа.
        app_version: Версия клиента.
        fcm_token: Токен Firebase Cloud Messaging.

    Returns:
        IssuedTokens: Новые access- и refresh-токены.

    Notes:
        Для mobile-входа создаёт или обновляет запись `user_devices`;
        access- и refresh-токены принадлежат одному новому семейству.

    Examples:
        >>> tokens = await issue_session(session, user)
    """

    if device_id is not None:
        await register_or_update_device(
            session,
            user,
            device_id=device_id,
            platform=platform,
            app_version=app_version,
            fcm_token=fcm_token,
        )

    family_id: str = str(uuid4())
    device_claim: str | None = device_id
    access_token: str = create_access_token(
        user.id,
        family_id=family_id,
        device_id=device_claim,
    )
    refresh_token: str = create_refresh_token(
        user.id,
        family_id=family_id,
        device_id=device_claim,
    )
    refresh_payload: TokenPayload = decode_token(refresh_token, expected_type=TokenType.REFRESH)
    record: RefreshSessionRecord = RefreshSessionRecord(
        fam=family_id,
        did=device_claim,
        status=RefreshTokenStatus.ACTIVE,
    )
    ttl: int = refresh_ttl_from_exp(refresh_payload.exp)
    await save_refresh_session(user.id, refresh_payload, record, ttl_seconds=ttl)
    tokens: IssuedTokens = IssuedTokens(
        access_token=access_token,
        refresh_token=refresh_token,
        expires_in=settings.access_token_expire_minutes * 60,
    )

    return tokens


async def validate_refresh_context(
    session: AsyncSession,
    payload: TokenPayload,
    provided_device_id: str | None,
) -> User:
    """
    Проверяет пользователя, устройство и активность для refresh-токена.

    Args:
        session: Асинхронная сессия SQLAlchemy.
        payload: Claims refresh-токена.
        provided_device_id: Идентификатор устройства из тела запроса
            (для web-запроса — `None`).

    Returns:
        User: Активный пользователь-владелец токена.

    Raises:
        InvalidTokenError: Если пользователь неактивен, не найден, устройство
            не совпадает с claim `did` или отозвано.

    Notes:
        Для web-токена (`did` отсутствует) передача `device_id` запрещена;
        для mobile-токена `device_id` обязателен и должен совпадать.

    Examples:
        >>> user = await validate_refresh_context(session, payload, device_id)
    """
    expected_device: str | None = payload.did

    if expected_device is None:
        if provided_device_id is not None:
            raise InvalidTokenError()
    elif provided_device_id is None or provided_device_id != expected_device:
        raise InvalidTokenError()

    user: User | None = await get_user_by_id(session, payload.sub)

    if user is None or not user.is_active:
        await revoke_family(payload.sub, payload.fam)
        raise InvalidTokenError()

    if expected_device is not None:
        device_stmt: Any = select(UserDevice).where(
            UserDevice.user_id == user.id,
            UserDevice.device_id == expected_device,
            UserDevice.revoked_at.is_(None),
        )
        device_result: Any = await session.execute(device_stmt)
        device: UserDevice | None = cast(UserDevice | None, device_result.scalar_one_or_none())

        if device is None:
            raise InvalidTokenError()

    return user


async def rotate_session(
    session: AsyncSession,
    *,
    payload: TokenPayload,
    provided_device_id: str | None,
) -> IssuedTokens:
    """
    Выполняет ротацию refresh-токена с reuse-детекцией.

    Args:
        session: Асинхронная сессия SQLAlchemy.
        payload: Claims предъявленного refresh-токена.
        provided_device_id: Идентификатор устройства из тела mobile-запроса.

    Returns:
        IssuedTokens: Новая пара access- и refresh-токенов того же семейства.

    Raises:
        InvalidTokenError: Если токен неизвестен, отозван, просрочен,
            не прошёл проверку контекста или уже был ротирован.
            При повторном использовании ротированного токена отзывается
            всё семейство (код `refresh_token_reused`).

    Notes:
        Старый `jti` сохраняется со статусом `rotated` до истечения его `exp`,
        чтобы обнаружить повторное использование.

    Examples:
        >>> tokens = await rotate_session(session, payload=refresh_payload, provided_device_id=None)
    """
    await validate_refresh_context(session, payload, provided_device_id)
    record: RefreshSessionRecord | None = await get_refresh_session(payload.sub, payload.jti)

    if record is None or record.fam != payload.fam:
        raise InvalidTokenError()

    if record.status == RefreshTokenStatus.ROTATED:
        await revoke_family(payload.sub, payload.fam)
        raise InvalidTokenError(
            "Refresh-токен уже был использован.",
            code="refresh_token_reused",
        )

    if record.status != RefreshTokenStatus.ACTIVE:
        raise InvalidTokenError()

    access_token: str = create_access_token(
        payload.sub,
        family_id=payload.fam,
        device_id=payload.did,
    )
    refresh_token: str = create_refresh_token(
        payload.sub,
        family_id=payload.fam,
        device_id=payload.did,
    )
    new_payload: TokenPayload = decode_token(refresh_token, expected_type=TokenType.REFRESH)
    old_ttl: int = refresh_ttl_from_exp(payload.exp)
    rotated_record: RefreshSessionRecord = RefreshSessionRecord(
        fam=payload.fam,
        did=payload.did,
        status=RefreshTokenStatus.ROTATED,
    )
    active_record: RefreshSessionRecord = RefreshSessionRecord(
        fam=payload.fam,
        did=payload.did,
        status=RefreshTokenStatus.ACTIVE,
    )
    new_ttl: int = refresh_ttl_from_exp(new_payload.exp)
    await save_refresh_session(payload.sub, payload, rotated_record, ttl_seconds=old_ttl)
    await save_refresh_session(payload.sub, new_payload, active_record, ttl_seconds=new_ttl)
    tokens: IssuedTokens = IssuedTokens(
        access_token=access_token,
        refresh_token=refresh_token,
        expires_in=settings.access_token_expire_minutes * 60,
    )

    return tokens


async def list_user_devices(session: AsyncSession, user_id: UUID) -> list[UserDevice]:
    """
    Возвращает активные устройства пользователя.

    Args:
        session: Асинхронная сессия SQLAlchemy.
        user_id: UUID пользователя.

    Returns:
        list[UserDevice]: Активные устройства, сначала недавно активные.

    Notes:
        Устройства с заполненным `revoked_at` в список не попадают.

    Examples:
        >>> devices = await list_user_devices(session, user.id)
    """
    statement: Any = (
        select(UserDevice)
        .where(UserDevice.user_id == user_id, UserDevice.revoked_at.is_(None))
        .order_by(UserDevice.last_seen_at.desc().nullslast(), UserDevice.created_at.desc())
    )
    result: Any = await session.execute(statement)

    return list(result.scalars().all())


async def revoke_user_device(session: AsyncSession, user: User, device_id: str) -> None:
    """
    Отзывает устройство пользователя и связанные с ним refresh-сессии.

    Args:
        session: Асинхронная сессия SQLAlchemy.
        user: Пользователь-владелец устройства.
        device_id: Идентификатор устройства клиента.

    Raises:
        NotFoundError: Если активное устройство пользователя не найдено.

    Notes:
        Очищает `fcm_token`, выставляет `revoked_at` и удаляет refresh-семейства
        устройства из Redis.

    Examples:
        >>> await revoke_user_device(session, user, "device-1")
    """
    statement: Any = select(UserDevice).where(
        UserDevice.user_id == user.id,
        UserDevice.device_id == device_id,
        UserDevice.revoked_at.is_(None),
    )
    result: Any = await session.execute(statement)
    device: UserDevice | None = cast(UserDevice | None, result.scalar_one_or_none())

    if device is None:
        raise NotFoundError()

    device.revoked_at = datetime.now(UTC)
    device.fcm_token = None
    await session.commit()
    await revoke_device_sessions(user.id, device_id)


__all__ = [
    "anonymize_user_account",
    "anonymize_user_devices",
    "authenticate_user",
    "change_user_password",
    "count_active_admins",
    "create_admin_account",
    "create_user_account",
    "get_refresh_session",
    "get_user_by_email",
    "get_user_by_id",
    "issue_session",
    "list_user_devices",
    "list_users",
    "register_or_update_device",
    "register_student",
    "revoke_all_user_sessions",
    "revoke_device_sessions",
    "revoke_family",
    "revoke_user_device",
    "rotate_session",
    "save_refresh_session",
    "update_user_account",
    "update_user_profile",
    "validate_refresh_context",
]
