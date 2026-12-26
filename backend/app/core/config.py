"""
Конфигурация приложения StudyHub на основе переменных окружения.
"""

from functools import lru_cache
from pathlib import Path

from pydantic_settings import BaseSettings, SettingsConfigDict

from .consts import UTF8_ENCODING


class Settings(BaseSettings):
    """
    Настройки приложения, загружаемые из переменных окружения и файлов `.env`.

    Notes:
        Значения по умолчанию предназначены для локальной разработки.
        В production секреты обязательны и проверяются отдельно.

    Examples:
        >>> settings.app_name
        'StudyHub'
    """

    model_config = SettingsConfigDict(
        env_file=("../.env", ".env"),
        env_file_encoding=UTF8_ENCODING,
        extra="ignore",
        case_sensitive=False,
    )

    # Приложение
    app_name: str = "StudyHub"
    environment: str = "development"
    log_level: str = "INFO"
    base_url: str = "http://localhost:8080"
    cors_origins: str = "http://localhost:5173,http://localhost:8080"
    default_locale: str = "ru"
    supported_locales: str = "ru,en"

    # Секреты и аутентификация
    jwt_secret_key: str = "change-me-super-secret-jwt-key-at-least-32-bytes"
    jwt_algorithm: str = "HS256"
    access_token_expire_minutes: int = 15
    refresh_token_expire_days: int = 7
    api_key_prefix: str = "shub_"
    api_key_random_part_length: int = 32
    api_key_display_length: int = 12
    api_key_last_used_throttle_seconds: int = 60
    ip_hash_salt: str = "change-me-random-salt-for-ip-hashing"
    field_encryption_key: str = ""
    password_hash_max_workers: int = 4

    # База данных и Redis
    database_url: str = "postgresql+asyncpg://studyhub:studyhub@db:5432/studyhub"
    redis_url: str = "redis://redis:6379/0"
    postgres_password: str = ""

    # Файлы
    upload_dir: str = "/data/uploads"
    material_max_file_size_mb: int = 20
    submission_max_file_size_mb: int = 20

    # Доменные правила
    teacher_rating_min_count: int = 5
    attendance_edit_window_hours: int = 72
    attendance_idempotency_ttl_seconds: int = 86400
    makeup_cancel_hours: int = 2
    lead_retention_days: int = 365
    default_meeting_link_lead_minutes: int = 30
    calendar_token_ttl_days: int = 365
    branch_closure_check_interval_seconds: int = 60
    meeting_link_check_interval_seconds: int = 60

    # Уведомления
    fcm_credentials_path: str = ""
    smtp_host: str = ""
    smtp_port: int = 587
    smtp_user: str = ""
    smtp_password: str = ""
    smtp_from: str = "noreply@example.com"
    telegram_bot_token: str = ""
    telegram_bot_username: str = ""
    notification_max_attempts: int = 8
    notification_retry_base_seconds: int = 60
    notification_worker_interval_seconds: int = 60
    telegram_link_code_ttl_seconds: int = 600
    reminder_before_minutes: int = 60

    # Кэш и лимиты
    catalog_cache_ttl_seconds: int = 60
    analytics_max_range_days: int = 366
    public_rate_limit: int = 120
    public_rate_window_seconds: int = 60
    auth_rate_limit: int = 10
    auth_rate_window_seconds: int = 60
    user_rate_limit: int = 300
    user_rate_window_seconds: int = 60
    api_key_rate_limit: int = 120
    api_key_rate_window_seconds: int = 60
    api_key_create_rate_limit: int = 10
    api_key_create_rate_window_seconds: int = 60
    upload_rate_limit: int = 30
    upload_rate_window_seconds: int = 3600
    quiz_start_rate_limit: int = 20
    quiz_start_rate_window_seconds: int = 3600
    request_rate_limit: int = 10
    request_rate_window_seconds: int = 3600
    makeup_rate_limit: int = 10
    makeup_rate_window_seconds: int = 86400
    lead_rate_limit: int = 5
    lead_rate_window_seconds: int = 3600
    password_attempt_limit: int = 10
    password_attempt_window_seconds: int = 600

    # Мобильное приложение
    min_app_version_android: str = "1.0.0"
    min_app_version_ios: str = "1.0.0"

    # Наблюдаемость
    sentry_dsn: str = ""
    sentry_release: str = "studyhub-backend@0.1.0"
    sentry_traces_sample_rate: float = 0.0
    otel_enabled: bool = False
    otel_service_name: str = "studyhub-backend"
    otel_exporter_otlp_endpoint: str = "http://tempo:4318/v1/traces"
    otel_traces_sample_ratio: float = 1.0

    # Мониторинг
    grafana_admin_user: str = "admin"
    grafana_admin_password: str = ""
    grafana_port: int = 3000
    alert_webhook_url: str = ""

    @property
    def cors_origins_list(self) -> list[str]:
        """
        Возвращает список разрешённых origin для CORS.

        Returns:
            list[str]: Список origin без пустых элементов.

        Notes:
            В окружении значение хранится строкой через запятую, так как
            pydantic-settings пытается парсить списки как JSON.

        Examples:
            >>> settings.cors_origins_list
            ['http://localhost:5173', 'http://localhost:8080']
        """
        return [origin.strip() for origin in self.cors_origins.split(",") if origin.strip()]

    @property
    def supported_locales_list(self) -> list[str]:
        """
        Возвращает список поддерживаемых языков интерфейса.

        Returns:
            list[str]: Коды локалей из строки через запятую.

        Notes:
            Порядок сохраняется таким, как указан в настройке.

        Examples:
            >>> settings.supported_locales_list
            ['ru', 'en']
        """
        return [locale.strip() for locale in self.supported_locales.split(",") if locale.strip()]

    @property
    def upload_path(self) -> Path:
        """
        Возвращает путь к каталогу файлового хранилища.

        Returns:
            Path: Абсолютный или относительный путь из настройки `UPLOAD_DIR`.

        Notes:
            Каталог может ещё не существовать; его создаёт проверка хранилища.

        Examples:
            >>> settings.upload_path
            PosixPath('/data/uploads')
        """
        return Path(self.upload_dir)


@lru_cache(maxsize=1)
def get_settings() -> Settings:
    """
    Возвращает кэшированный экземпляр настроек приложения.

    Returns:
        Settings: Единственный экземпляр настроек для текущего процесса.

    Notes:
        Кэш сбрасывается через `get_settings.cache_clear()` в тестах,
        если нужно перечитать переменные окружения.

    Examples:
        >>> settings = get_settings()
        >>> settings.environment
        'development'
    """
    return Settings()


settings: Settings = get_settings()
