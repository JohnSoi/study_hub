"""
HTTP-эндпоинты аутентификации, профиля и устройств модуля identity.
"""

from uuid import UUID

from fastapi import APIRouter, Body, Depends, Request, Response, status
from sqlalchemy.ext.asyncio import AsyncSession

from app.api import auth_rate_limit, get_current_token, get_current_user
from app.core import (
    AuditEvent,
    InvalidTokenError,
    TokenPayload,
    TokenType,
    decode_token,
    get_db_session,
    log_audit,
)

from .consts import REFRESH_COOKIE_NAME
from .models import User, UserDevice
from .schemas import (
    ChangePasswordRequest,
    DeviceRegisterRequest,
    DeviceResponse,
    LoginRequest,
    ProfileUpdateRequest,
    RefreshRequest,
    RegisterRequest,
    TokenResponse,
    UserResponse,
)
from .services import (
    authenticate_user,
    change_user_password,
    issue_session,
    list_user_devices,
    register_or_update_device,
    register_student,
    revoke_all_user_sessions,
    revoke_family,
    revoke_user_device,
    rotate_session,
    update_user_profile,
)
from .utils import clear_refresh_cookie, extract_bearer_token, set_refresh_cookie

router: APIRouter = APIRouter(prefix="/auth", tags=["auth"])


@router.post(
    "/register",
    response_model=UserResponse,
    status_code=status.HTTP_201_CREATED,
    dependencies=[Depends(auth_rate_limit)],
    summary="Публичная регистрация студента",
)
async def register(
    payload: RegisterRequest,
    session: AsyncSession = Depends(get_db_session),
) -> User:
    """
    Регистрирует нового студента.

    Args:
        payload: Email, пароль и полное имя нового пользователя.
        session: Асинхронная сессия SQLAlchemy.

    Returns:
        User: Созданный пользователь с ролью `student`.

    Notes:
        Создаёт только роль `student`; принимает строгий набор полей.
        Защищён лимитом `rl:auth:{ip_hash}`.

    Examples:
        >>> response = client.post("/api/v1/auth/register", json={...})
    """
    user: User = await register_student(
        session,
        email=payload.email,
        password=payload.password,
        full_name=payload.full_name,
    )
    log_audit(AuditEvent.AUTH_REGISTER, actor_id=user.id, entity_type="user", entity_id=user.id)

    return user


@router.post(
    "/login",
    response_model=TokenResponse,
    dependencies=[Depends(auth_rate_limit)],
    summary="Вход в систему",
)
async def login(
    payload: LoginRequest,
    response: Response,
    session: AsyncSession = Depends(get_db_session),
) -> TokenResponse:
    """
    Аутентифицирует пользователя и выдаёт токены.

    Args:
        payload: Учётные данные и необязательные поля устройства.
        response: Объект ответа для установки refresh-cookie (web).
        session: Асинхронная сессия SQLAlchemy.

    Returns:
        TokenResponse: Access JWT и (для mobile) refresh JWT в теле ответа.

    Raises:
        InvalidCredentialsError: При неверных данных или неактивном аккаунте.

    Notes:
        Без `device_id` считается web-входом и устанавливает httpOnly cookie;
        с `device_id` — mobile-входом и возвращает refresh в теле ответа.

    Examples:
        >>> response = client.post("/api/v1/auth/login", json={"email": "...", "password": "..."})
    """
    user: User = await authenticate_user(
        session,
        email=payload.email,
        password=payload.password,
    )
    tokens = await issue_session(
        session,
        user,
        device_id=payload.device_id,
        platform=payload.platform,
        app_version=payload.app_version,
        fcm_token=payload.fcm_token,
    )
    log_audit(AuditEvent.AUTH_LOGIN, actor_id=user.id, entity_type="user", entity_id=user.id)
    refresh_token: str | None = None

    if payload.device_id is None:
        set_refresh_cookie(response, tokens.refresh_token)
    else:
        refresh_token = tokens.refresh_token

    return TokenResponse(
        access_token=tokens.access_token,
        expires_in=tokens.expires_in,
        refresh_token=refresh_token,
    )


@router.post(
    "/refresh",
    response_model=TokenResponse,
    dependencies=[Depends(auth_rate_limit)],
    summary="Обновление токенов",
)
async def refresh(
    request: Request,
    response: Response,
    payload: RefreshRequest | None = Body(default=None),
    session: AsyncSession = Depends(get_db_session),
) -> TokenResponse:
    """
    Ротирует refresh-токен и выдаёт новую пару токенов.

    Args:
        request: HTTP-запрос для чтения refresh-cookie (web).
        response: Объект ответа для обновления refresh-cookie (web).
        payload: Тело запроса с refresh-токеном и `device_id` (mobile).
        session: Асинхронная сессия SQLAlchemy.

    Returns:
        TokenResponse: Новая пара токенов; для mobile refresh возвращается в теле.

    Raises:
        InvalidTokenError: Если токен недействителен, отозван или обнаружен reuse.

    Notes:
        При повторном использовании уже ротированного токена отзывается
        всё семейство refresh-токенов (reuse detection).

    Examples:
        >>> response = client.post("/api/v1/auth/refresh", json={"refresh_token": "...", "device_id": "device-1"})
    """
    refresh_token: str | None
    device_id: str | None

    if payload is not None:
        refresh_token = payload.refresh_token
        device_id = payload.device_id
    else:
        refresh_token = request.cookies.get(REFRESH_COOKIE_NAME)
        device_id = None

    if not refresh_token:
        raise InvalidTokenError()

    refresh_payload: TokenPayload = decode_token(refresh_token, expected_type=TokenType.REFRESH)
    tokens = await rotate_session(
        session,
        payload=refresh_payload,
        provided_device_id=device_id,
    )
    response_refresh: str | None = None

    if refresh_payload.did is None:
        set_refresh_cookie(response, tokens.refresh_token)
    else:
        response_refresh = tokens.refresh_token

    return TokenResponse(
        access_token=tokens.access_token,
        expires_in=tokens.expires_in,
        refresh_token=response_refresh,
    )


@router.post(
    "/logout",
    status_code=status.HTTP_204_NO_CONTENT,
    summary="Выход из системы",
)
async def logout(
    request: Request,
    response: Response,
    payload: RefreshRequest | None = Body(default=None),
) -> None:
    """
    Отзывает текущую сессию пользователя и очищает refresh-cookie.

    Args:
        request: HTTP-запрос с необязательным access-токеном.
        response: Объект ответа для удаления refresh-cookie.
        payload: Необязательное тело с refresh-токеном mobile-клиента.

    Notes:
        Отзывается семейство, к которому относится access-токен (или refresh-токен
        из cookie/тела). Эндпоинт идемпотентен и всегда возвращает `204`.

    Examples:
        >>> response = client.post("/api/v1/auth/logout", headers={"Authorization": f"Bearer {access}"})
    """
    user_id: UUID | None = None
    family_id: str | None = None
    access_token: str | None = extract_bearer_token(request)

    if access_token is not None:
        try:
            access_payload: TokenPayload = decode_token(access_token, expected_type=TokenType.ACCESS)
            user_id = access_payload.sub
            family_id = access_payload.fam
        except InvalidTokenError:
            pass

    if family_id is None:
        refresh_token: str | None = (
            payload.refresh_token if payload is not None else request.cookies.get(REFRESH_COOKIE_NAME)
        )

        if refresh_token:
            try:
                refresh_payload: TokenPayload = decode_token(refresh_token, expected_type=TokenType.REFRESH)
                user_id = refresh_payload.sub
                family_id = refresh_payload.fam
            except InvalidTokenError:
                pass

    if user_id is not None and family_id is not None:
        await revoke_family(user_id, family_id)
        log_audit(AuditEvent.AUTH_LOGOUT, actor_id=user_id, entity_type="session", entity_id=family_id)

    clear_refresh_cookie(response)


@router.get("/me", response_model=UserResponse, summary="Текущий пользователь")
async def get_me(user: User = Depends(get_current_user)) -> User:
    """
    Возвращает профиль текущего аутентифицированного пользователя.

    Args:
        user: Пользователь из зависимости `get_current_user`.

    Returns:
        User: ORM-модель текущего пользователя.

    Notes:
        Требует валидный access JWT.

    Examples:
        >>> response = client.get("/api/v1/auth/me", headers={"Authorization": f"Bearer {access}"})
    """
    return user


@router.patch("/me", response_model=UserResponse, summary="Обновление профиля")
async def update_me(
    payload: ProfileUpdateRequest,
    user: User = Depends(get_current_user),
    session: AsyncSession = Depends(get_db_session),
) -> User:
    """
    Обновляет разрешённые поля профиля текущего пользователя.

    Args:
        payload: Новое имя и/или локаль пользователя.
        user: Пользователь из зависимости `get_current_user`.
        session: Асинхронная сессия SQLAlchemy.

    Returns:
        User: Обновлённый пользователь.

    Notes:
        Можно изменить только `full_name` и `locale`.

    Examples:
        >>> response = client.patch("/api/v1/auth/me", json={"locale": "en"})
    """
    updated: User = await update_user_profile(
        session,
        user,
        full_name=payload.full_name,
        locale=payload.locale,
    )

    return updated


@router.post(
    "/change-password",
    status_code=status.HTTP_204_NO_CONTENT,
    summary="Смена пароля",
)
async def change_password(
    payload: ChangePasswordRequest,
    user: User = Depends(get_current_user),
    token: TokenPayload = Depends(get_current_token),
    session: AsyncSession = Depends(get_db_session),
) -> None:
    """
    Меняет пароль пользователя и отзывает остальные сессии.

    Args:
        payload: Текущий и новый пароли.
        user: Пользователь из зависимости `get_current_user`.
        token: Claims текущего access-токена (для сохранения текущей сессии).
        session: Асинхронная сессия SQLAlchemy.

    Raises:
        InvalidCredentialsError: Если текущий пароль неверен.
        InvalidPasswordError: Если новый пароль не соответствует требованиям.

    Notes:
        Отзывает все refresh-семейства пользователя, кроме семейства
        текущего access-токена.

    Examples:
        >>> response = client.post("/api/v1/auth/change-password", json={...})
    """
    await change_user_password(
        session,
        user,
        old_password=payload.old_password,
        new_password=payload.new_password,
    )
    await revoke_all_user_sessions(user.id, except_family_id=token.fam)


@router.get("/devices", response_model=list[DeviceResponse], summary="Список устройств")
async def get_devices(
    user: User = Depends(get_current_user),
    session: AsyncSession = Depends(get_db_session),
) -> list[UserDevice]:
    """
    Возвращает активные устройства текущего пользователя.

    Args:
        user: Пользователь из зависимости `get_current_user`.
        session: Асинхронная сессия SQLAlchemy.

    Returns:
        list[UserDevice]: Активные устройства пользователя.

    Notes:
        FCM-токены и отозванные устройства в ответ не включаются.

    Examples:
        >>> response = client.get("/api/v1/auth/devices", headers={"Authorization": f"Bearer {access}"})
    """
    return await list_user_devices(session, user.id)


@router.delete(
    "/devices/{device_id}",
    status_code=status.HTTP_204_NO_CONTENT,
    summary="Отзыв устройства",
)
async def delete_device(
    device_id: str,
    user: User = Depends(get_current_user),
    session: AsyncSession = Depends(get_db_session),
) -> None:
    """
    Отзывает устройство пользователя и связанные refresh-сессии.

    Args:
        device_id: Идентификатор устройства клиента.
        user: Пользователь из зависимости `get_current_user`.
        session: Асинхронная сессия SQLAlchemy.

    Raises:
        NotFoundError: Если активное устройство пользователя не найдено.

    Notes:
        Чужие и несуществующие устройства неразличимы (`404`). Отзыв очищает
        FCM-токен и отзывает refresh-семейства устройства.

    Examples:
        >>> response = client.delete("/api/v1/auth/devices/device-1", headers={"Authorization": f"Bearer {access}"})
    """
    await revoke_user_device(session, user, device_id)
    log_audit(AuditEvent.AUTH_DEVICE_REVOKED, actor_id=user.id, entity_type="device", entity_id=device_id)


devices_router: APIRouter = APIRouter(prefix="/devices", tags=["devices"])


@devices_router.post(
    "",
    response_model=DeviceResponse,
    status_code=status.HTTP_201_CREATED,
    summary="Регистрация устройства и FCM-токена",
)
async def post_device(
    payload: DeviceRegisterRequest,
    user: User = Depends(get_current_user),
    session: AsyncSession = Depends(get_db_session),
) -> UserDevice:
    """
    Регистрирует устройство пользователя и его FCM-токен.

    Args:
        payload: Идентификатор устройства, платформа, версия и FCM-токен.
        user: Пользователь из зависимости `get_current_user`.
        session: Асинхронная сессия SQLAlchemy.

    Returns:
        UserDevice: Созданная или обновлённая запись устройства.

    Raises:
        ConflictError: Если `device_id` уже привязан к другому пользователю
            (`device_in_use`).

    Notes:
        Повторная регистрация своего устройства обновляет токен и активность;
        FCM-токен в ответе не возвращается.

    Examples:
        >>> response = client.post(
        ...     "/api/v1/devices",
        ...     json={"device_id": "device-1", "platform": "android", "fcm_token": "token"},
        ...     headers=headers,
        ... )
    """
    return await register_or_update_device(
        session,
        user,
        device_id=payload.device_id,
        platform=payload.platform,
        app_version=payload.app_version,
        fcm_token=payload.fcm_token,
    )


@devices_router.delete(
    "/{device_id}",
    status_code=status.HTTP_204_NO_CONTENT,
    summary="Отзыв устройства",
)
async def delete_device_root(
    device_id: str,
    user: User = Depends(get_current_user),
    session: AsyncSession = Depends(get_db_session),
) -> None:
    """
    Отзывает устройство пользователя и связанные refresh-сессии.

    Args:
        device_id: Идентификатор устройства клиента.
        user: Пользователь из зависимости `get_current_user`.
        session: Асинхронная сессия SQLAlchemy.

    Raises:
        NotFoundError: Если активное устройство пользователя не найдено.

    Notes:
        Чужие и несуществующие устройства скрываются за `404`; FCM-токен
        очищается, refresh-семейства устройства отзываются.

    Examples:
        >>> response = client.delete("/api/v1/devices/device-1", headers=headers)
    """
    await revoke_user_device(session, user, device_id)
    log_audit(AuditEvent.AUTH_DEVICE_REVOKED, actor_id=user.id, entity_type="device", entity_id=device_id)
