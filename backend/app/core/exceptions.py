"""
Доменные исключения приложения StudyHub.
"""

from typing import Any

from fastapi import status


class AppError(Exception):
    """
    Базовое доменное исключение с HTTP-статусом, кодом и деталями.

    Notes:
        Обрабатывается централизованно в `register_exception_handlers`
        и сериализуется в единый формат ошибок API.

    Examples:
        >>> raise AppError("Ошибка", code="custom_error")
    """

    status_code: int = status.HTTP_500_INTERNAL_SERVER_ERROR
    code: str = "internal_error"
    default_message: str = "Внутренняя ошибка сервера."

    def __init__(
        self,
        message: str | None = None,
        *,
        code: str | None = None,
        details: dict[str, Any] | None = None,
        status_code: int | None = None,
        headers: dict[str, str] | None = None,
    ) -> None:
        """Инициализирует исключение, подставляя значения класса по умолчанию."""
        self.message: str = message if message is not None else self.default_message
        self.code: str = code if code is not None else self.code
        self.details: dict[str, Any] = details if details is not None else {}
        self.status_code: int = status_code if status_code is not None else self.status_code
        self.headers: dict[str, str] = headers if headers is not None else {}
        super().__init__(self.message)


class BadRequestError(AppError):
    """
    Ошибка некорректного запроса (`400`).

    Notes:
        Используется для ошибок формата, не покрытых валидацией Pydantic.

    Examples:
        >>> raise BadRequestError("Некорректный параметр.")
    """

    status_code: int = status.HTTP_400_BAD_REQUEST
    code: str = "bad_request"
    default_message: str = "Некорректный запрос."


class AuthenticationError(AppError):
    """
    Ошибка аутентификации (`401`).

    Notes:
        Сообщение не должно раскрывать, какое именно поле неверно.

    Examples:
        >>> raise AuthenticationError()
    """

    status_code: int = status.HTTP_401_UNAUTHORIZED
    code: str = "unauthorized"
    default_message: str = "Требуется аутентификация."


class InvalidTokenError(AuthenticationError):
    """
    Ошибка невалидного, просроченного или отозванного токена (`401`).

    Notes:
        Возвращается также при несовпадении типа токена.

    Examples:
        >>> raise InvalidTokenError()
    """

    code: str = "invalid_token"
    default_message: str = "Токен недействителен или истёк."


class ForbiddenError(AppError):
    """
    Ошибка недостаточных прав (`403`).

    Notes:
        Не раскрывает существование чужих сущностей — для них используется `404`.

    Examples:
        >>> raise ForbiddenError()
    """

    status_code: int = status.HTTP_403_FORBIDDEN
    code: str = "forbidden"
    default_message: str = "Недостаточно прав."


class NotFoundError(AppError):
    """
    Ошибка отсутствия сущности или доступа к ней (`404`).

    Notes:
        Чужие и несуществующие сущности неразличимы для клиента.

    Examples:
        >>> raise NotFoundError()
    """

    status_code: int = status.HTTP_404_NOT_FOUND
    code: str = "not_found"
    default_message: str = "Ресурс не найден."


class ConflictError(AppError):
    """
    Ошибка конфликта состояния ресурса (`409`).

    Notes:
        Детали содержат безопасные поля и причину конфликта.

    Examples:
        >>> raise ConflictError("Ресурс уже существует.", code="already_exists")
    """

    status_code: int = status.HTTP_409_CONFLICT
    code: str = "conflict"
    default_message: str = "Конфликт состояния ресурса."


class UnprocessableError(AppError):
    """
    Ошибка семантической валидации данных (`422`).

    Notes:
        Используется сервисами до обращения к БД.

    Examples:
        >>> raise UnprocessableError("Некорректные данные.", code="invalid_query")
    """

    status_code: int = status.HTTP_422_UNPROCESSABLE_CONTENT
    code: str = "validation_error"
    default_message: str = "Некорректные данные запроса."


class InvalidSlugError(UnprocessableError):
    """
    Ошибка невалидного или зарезервированного slug (`422`).

    Notes:
        Slug должен быть в нижнем регистре и не входить в `RESERVED_SLUGS`.

    Examples:
        >>> raise InvalidSlugError()
    """

    code: str = "invalid_slug"
    default_message: str = "Некорректный или зарезервированный slug."


class InvalidUrlError(UnprocessableError):
    """
    Ошибка невалидного URL или ссылки на собственный хост (`422`).

    Notes:
        Разрешены только схемы `http` и `https`.

    Examples:
        >>> raise InvalidUrlError()
    """

    code: str = "invalid_url"
    default_message: str = "Некорректный URL."


class InvalidPasswordError(UnprocessableError):
    """
    Ошибка несоответствия пароля требованиям (`422`).

    Notes:
        Минимальная длина пароля задаётся `PASSWORD_MIN_LENGTH`.

    Examples:
        >>> raise InvalidPasswordError()
    """

    code: str = "invalid_password"
    default_message: str = "Пароль не соответствует требованиям."


class InvalidFileError(UnprocessableError):
    """
    Ошибка невалидного файла или имени (`422`).

    Notes:
        Используется при загрузке файлов.

    Examples:
        >>> raise InvalidFileError()
    """

    code: str = "invalid_file"
    default_message: str = "Некорректный файл."


class UnsupportedFileTypeError(UnprocessableError):
    """
    Ошибка неподдерживаемого MIME-типа или расширения файла (`422`).

    Notes:
        Проверяется по whitelist `ALLOWED_UPLOAD_MIME_TYPES`.

    Examples:
        >>> raise UnsupportedFileTypeError()
    """

    code: str = "unsupported_file_type"
    default_message: str = "Неподдерживаемый тип файла."


class FileTooLargeError(AppError):
    """
    Ошибка превышения допустимого размера файла (`413`).

    Notes:
        Лимит задаётся в настройках или передаётся аргументом.

    Examples:
        >>> raise FileTooLargeError()
    """

    status_code: int = status.HTTP_413_CONTENT_TOO_LARGE
    code: str = "file_too_large"
    default_message: str = "Файл превышает допустимый размер."


class InvalidStorageKeyError(UnprocessableError):
    """
    Ошибка недопустимого ключа файлового хранилища (`422`).

    Notes:
        Защищает от path traversal и абсолютных путей.

    Examples:
        >>> raise InvalidStorageKeyError()
    """

    code: str = "invalid_storage_key"
    default_message: str = "Некорректный ключ хранения файла."


class InvalidIpAddressError(UnprocessableError):
    """
    Ошибка некорректного IP-адреса (`422`).

    Notes:
        Сырые IP-адреса не сохраняются в БД и логи.

    Examples:
        >>> raise InvalidIpAddressError()
    """

    code: str = "invalid_ip_address"
    default_message: str = "Некорректный IP-адрес."


class ConfigurationError(AppError):
    """
    Ошибка отсутствия или некорректности настройки (`500`).

    Notes:
        Сообщение не должно содержать значения секретов.

    Examples:
        >>> raise ConfigurationError("FIELD_ENCRYPTION_KEY не задан.")
    """

    status_code: int = status.HTTP_500_INTERNAL_SERVER_ERROR
    code: str = "configuration_error"
    default_message: str = "Конфигурация приложения некорректна."


class FieldEncryptionError(AppError):
    """
    Ошибка шифрования или расшифровки значения поля (`500`).

    Notes:
        Исходное значение и ключ никогда не попадают в сообщение.

    Examples:
        >>> raise FieldEncryptionError()
    """

    status_code: int = status.HTTP_500_INTERNAL_SERVER_ERROR
    code: str = "field_encryption_error"
    default_message: str = "Не удалось обработать защищённое поле."


class InvalidCredentialsError(AuthenticationError):
    """
    Ошибка неверных учётных данных или неактивного аккаунта (`401`).

    Notes:
        Одинаковый ответ используется для неверного пароля, несуществующего
        email и неактивного аккаунта, чтобы не раскрывать наличие учётной записи.

    Examples:
        >>> raise InvalidCredentialsError()
    """

    code: str = "invalid_credentials"
    default_message: str = "Неверный email или пароль."


class RateLimitError(AppError):
    """
    Ошибка превышения лимита запросов (`429`).

    Notes:
        Заголовки лимита и `Retry-After` передаются в `headers` и попадают
        в HTTP-ответ через обработчик `AppError`.

    Examples:
        >>> raise RateLimitError(headers={"Retry-After": "10"})
    """

    status_code: int = status.HTTP_429_TOO_MANY_REQUESTS
    code: str = "rate_limit_exceeded"
    default_message: str = "Слишком много запросов."
