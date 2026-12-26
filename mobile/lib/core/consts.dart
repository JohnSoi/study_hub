/// Константы мобильного приложения StudyHub.
library;

const String refreshTokenStorageKey = 'studyhub.mobile.refresh_token';
const String deviceIdStorageKey = 'studyhub.mobile.device_id';
const String themeModeStorageKey = 'studyhub.mobile.theme_mode';
const String localeStorageKey = 'studyhub.mobile.locale';
const String userProfileStorageKey = 'studyhub.mobile.user_profile';
const String offlineCachePrefix = 'studyhub.mobile.cache.';
const String offlineCacheIndexKey = 'studyhub.mobile.cache_index';
const String defaultTimezone = 'UTC';
const Duration apiConnectTimeout = Duration(seconds: 15);
const Duration apiReceiveTimeout = Duration(seconds: 20);
const int passwordMinLength = 15;
const int passwordMaxLength = 128;
const String defaultLocaleCode = 'ru';
