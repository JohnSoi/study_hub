"""
Константы модуля identity.
"""

REFRESH_COOKIE_NAME: str = "refresh_token"
REFRESH_COOKIE_PATH: str = "/api/v1/auth"
REFRESH_JTI_KEY_TEMPLATE: str = "refresh:{user_id}:{jti}"
REFRESH_FAMILY_KEY_TEMPLATE: str = "refresh:family:{user_id}:{fam}"
REFRESH_JTI_KEY_PATTERN: str = "refresh:{user_id}:*"
REFRESH_FAMILY_KEY_PATTERN: str = "refresh:family:{user_id}:*"
SECONDS_IN_DAY: int = 86400
MIN_SECONDS_TTL: int = 1
