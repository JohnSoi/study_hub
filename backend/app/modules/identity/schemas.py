"""
Схемы данных модуля identity (запросы и ответы аутентификации).
"""

from datetime import datetime
from typing import Self
from uuid import UUID

from pydantic import BaseModel, ConfigDict, EmailStr, Field, model_validator

from app.core import Locale, UserRole

from .types import DevicePlatform, RefreshTokenStatus


class RegisterRequest(BaseModel):
    """
    Тело запроса публичной регистрации студента.

    Attributes:
        email: Email нового пользователя.
        password: Пароль (минимум 15 символов, проверяется сервисом).
        full_name: Полное имя (1–200 символов).

    Notes:
        Принимает только перечисленные поля (`extra="forbid"`); роль
        всегда создаётся как `student`.

    Examples:
        >>> RegisterRequest(email="a@example.com", password="valid-password-123", full_name="Иван")
    """

    model_config = ConfigDict(extra="forbid")

    email: EmailStr
    password: str
    full_name: str = Field(min_length=1, max_length=200)


class LoginRequest(BaseModel):
    """
    Тело запроса входа для web и mobile клиентов.

    Attributes:
        email: Email пользователя.
        password: Пароль пользователя.
        device_id: Идентификатор устройства для мобильного входа.
        platform: Платформа устройства (android/ios/web) при mobile-входе.
        app_version: Версия мобильного клиента.
        fcm_token: Токен Firebase Cloud Messaging устройства.

    Notes:
        Без `device_id` вход считается web-входом (refresh в cookie);
        с `device_id` — mobile-входом (refresh в теле ответа), при этом
        `platform` обязателен.

    Examples:
        >>> LoginRequest(email="a@example.com", password="valid-password-123")
    """

    model_config = ConfigDict(extra="forbid")

    email: EmailStr
    password: str
    device_id: str | None = Field(default=None, max_length=128)
    platform: DevicePlatform | None = None
    app_version: str | None = Field(default=None, max_length=32)
    fcm_token: str | None = Field(default=None, max_length=512)

    @model_validator(mode="after")
    def validate_device_fields(self) -> Self:
        """
        Проверяет согласованность полей устройства при mobile-входе.

        Returns:
            Self: Проверенная модель запроса.

        Raises:
            ValueError: Если при `device_id` не указана платформа или поля
                устройства переданы без `device_id`.

        Notes:
            Вызывается автоматически Pydantic после разбора полей.

        Examples:
            >>> LoginRequest(email="a@example.com", password="x", device_id="d1", platform="android")
        """
        has_device_fields: bool = any(value is not None for value in (self.platform, self.app_version, self.fcm_token))

        if self.device_id is not None and self.platform is None:
            raise ValueError("При device_id необходимо указать platform.")

        if self.device_id is None and has_device_fields:
            raise ValueError("Поля устройства требуют указания device_id.")

        return self


class RefreshRequest(BaseModel):
    """
    Тело запроса обновления токенов для мобильного клиента.

    Attributes:
        refresh_token: Текущий refresh JWT.
        device_id: Идентификатор устройства, совпадающий с claim `did`.

    Notes:
        Используется только mobile-клиентом; web передаёт refresh в cookie.

    Examples:
        >>> RefreshRequest(refresh_token="jwt", device_id="device-1")
    """

    model_config = ConfigDict(extra="forbid")

    refresh_token: str = Field(min_length=1)
    device_id: str = Field(min_length=1, max_length=128)


class ProfileUpdateRequest(BaseModel):
    """
    Тело запроса обновления собственного профиля пользователя.

    Attributes:
        full_name: Новое полное имя (1–200 символов).
        locale: Новая локаль интерфейса (`ru` или `en`).

    Notes:
        Нужно передать хотя бы одно из полей.

    Examples:
        >>> ProfileUpdateRequest(full_name="Иван Иванов")
    """

    model_config = ConfigDict(extra="forbid")

    full_name: str | None = Field(default=None, min_length=1, max_length=200)
    locale: Locale | None = None

    @model_validator(mode="after")
    def validate_not_empty(self) -> Self:
        """
        Проверяет, что передан хотя бы один изменяемый атрибут.

        Returns:
            Self: Проверенная модель запроса.

        Raises:
            ValueError: Если оба поля отсутствуют.

        Notes:
            Вызывается автоматически Pydantic после разбора полей.

        Examples:
            >>> ProfileUpdateRequest(locale="en")
        """

        if self.full_name is None and self.locale is None:
            raise ValueError("Нужно передать хотя бы одно поле профиля.")

        return self


class ChangePasswordRequest(BaseModel):
    """
    Тело запроса смены пароля пользователя.

    Attributes:
        old_password: Текущий пароль пользователя.
        new_password: Новый пароль (минимум 15 символов, проверяется сервисом).

    Notes:
        После смены пароля отзываются все сессии, кроме текущей.

    Examples:
        >>> ChangePasswordRequest(old_password="old-password-12345", new_password="new-password-12345")
    """

    model_config = ConfigDict(extra="forbid")

    old_password: str
    new_password: str


class IssuedTokens(BaseModel):
    """
    Выпущенная пара JWT-токенов и время жизни access-токена.

    Attributes:
        access_token: Подписанный access JWT.
        refresh_token: Подписанный refresh JWT.
        expires_in: Время жизни access-токена в секундах.

    Notes:
        Внутренняя модель сервиса аутентификации; в ответе API
        мобильный клиент получает `TokenResponse.refresh_token`.

    Examples:
        >>> tokens.expires_in
        900
    """

    model_config = ConfigDict(frozen=True)

    access_token: str
    refresh_token: str
    expires_in: int


class TokenResponse(BaseModel):
    """
    Ответ API с токенами аутентификации.

    Attributes:
        access_token: Подписанный access JWT (хранится клиентом только в памяти).
        token_type: Тип токена, всегда `bearer`.
        expires_in: Время жизни access-токена в секундах.
        refresh_token: Refresh JWT для mobile-клиента; для web не возвращается
            (передаётся в httpOnly cookie).

    Notes:
        Для web-входа `refresh_token` равен `null`, а `Set-Cookie` содержит
        refresh-токен с путём `/api/v1/auth`.

    Examples:
        >>> TokenResponse(access_token="jwt", expires_in=900)
    """

    access_token: str
    token_type: str = "bearer"
    expires_in: int
    refresh_token: str | None = None


class UserResponse(BaseModel):
    """
    Публичное представление пользователя в ответах API.

    Attributes:
        id: UUID пользователя.
        email: Email пользователя.
        role: Основная роль пользователя.
        full_name: Полное имя пользователя.
        locale: Язык интерфейса пользователя (`ru` или `en`).
        is_active: Признак активности учётной записи.
        has_all_branches: Признак доступа ко всем филиалам.
        mfa_enabled: Признак включения MFA.
        created_at: Время создания записи (UTC).

    Notes:
        Не содержит `password_hash` и других чувствительных полей.

    Examples:
        >>> UserResponse.model_validate(user)
    """

    model_config = ConfigDict(from_attributes=True)

    id: UUID
    email: str
    role: UserRole
    full_name: str
    locale: Locale
    is_active: bool
    has_all_branches: bool
    mfa_enabled: bool
    created_at: datetime


class DeviceRegisterRequest(BaseModel):
    """
    Тело запроса регистрации устройства пользователя и FCM-токена.

    Attributes:
        device_id: Уникальный идентификатор устройства клиента.
        platform: Платформа устройства (`android`/`ios`/`web`).
        app_version: Необязательная версия клиента.
        fcm_token: Необязательный токен Firebase Cloud Messaging.

    Notes:
        Повторная регистрация того же устройства владельцем обновляет токен и
        снимает признак отзыва; чужое устройство даёт `409`.

    Examples:
        >>> DeviceRegisterRequest(device_id="device-1", platform="android", fcm_token="fcm-token")
    """

    model_config = ConfigDict(extra="forbid")

    device_id: str = Field(min_length=1, max_length=128)
    platform: DevicePlatform
    app_version: str | None = Field(default=None, max_length=32)
    fcm_token: str | None = Field(default=None, max_length=512)


class DeviceResponse(BaseModel):
    """
    Описание зарегистрированного устройства пользователя.

    Attributes:
        id: UUID записи устройства в БД.
        platform: Платформа устройства (`android`, `ios`, `web`).
        device_id: Уникальный идентификатор устройства с клиента.
        app_version: Версия клиента на устройстве.
        last_seen_at: Время последней активности устройства (UTC).
        created_at: Время регистрации устройства (UTC).

    Notes:
        FCM-токен не возвращается в списке устройств.

    Examples:
        >>> DeviceResponse.model_validate(device)
    """

    model_config = ConfigDict(from_attributes=True)

    id: UUID
    platform: DevicePlatform
    device_id: str
    app_version: str | None
    last_seen_at: datetime | None
    created_at: datetime


class RefreshSessionRecord(BaseModel):
    """
    Запись refresh-сессии в Redis для конкретного `jti`.

    Attributes:
        fam: Идентификатор семейства refresh-токенов.
        did: Идентификатор устройства (`did`) или `None` для web-сессии.
        status: Текущий статус токена (`active`, `rotated`, `revoked`).

    Notes:
        Сериализуется в JSON в ключе `refresh:{user_id}:{jti}`.

    Examples:
        >>> RefreshSessionRecord(fam="family-1", did=None, status=RefreshTokenStatus.ACTIVE)
    """

    model_config = ConfigDict(frozen=True)

    fam: str
    did: str | None = None
    status: RefreshTokenStatus


__all__ = [
    "ChangePasswordRequest",
    "DeviceRegisterRequest",
    "DeviceResponse",
    "IssuedTokens",
    "LoginRequest",
    "ProfileUpdateRequest",
    "RefreshRequest",
    "RefreshSessionRecord",
    "RegisterRequest",
    "TokenResponse",
    "UserResponse",
]
