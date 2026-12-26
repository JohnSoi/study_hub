# StudyHub Mobile (Flutter)

Мобильное приложение StudyHub для студентов, родителей и преподавателей (Flutter/Dart 3).
Этап 16 реализует каркас и вход: `core`-слой (`dio` с перехватчиками и single-flight refresh),
безопасное хранилище `flutter_secure_storage`, `device_id`, `go_router`, светлую/тёмную тему
Material 3, локализацию ARB RU/EN, экран обязательного обновления по `min_app_version`, вход,
регистрацию студента с автологином, регистрацию устройства и FCM-токена.

## Структура

- `lib/core/api/` — `ApiClient`, `ApiException`, модели, репозиторий аутентификации и
  сгенерированный из OpenAPI клиент в `generated/` (path-пакет `studyhub_api`).
- `lib/core/session/` — `AuthSession`: инициализация, проверка версии, восстановление сессии по
  refresh-токену, вход/регистрация/выход, обработка невосстановимого `401`.
- `lib/core/storage/`, `lib/core/device/`, `lib/core/push/`, `lib/core/settings/`,
  `lib/core/theme/`, `lib/core/version/`, `lib/core/config/` — инфраструктура клиента.
- `lib/app/` — корневой виджет и маршрутизация `go_router`.
- `lib/features/` — экраны `splash`, `update`, `auth`, `home`, `settings`.
- `lib/l10n/` — ARB-файлы `app_ru.arb`/`app_en.arb` и сгенерированные `app_localizations*.dart`.
- `test/` — модульные и widget-тесты (33 теста).

## Локальные команды

```powershell
$env:Path = "C:\Users\RS_JOHN\Documents\flutter\bin;$env:Path"  # если SDK не в PATH
cd mobile
dart pub get
flutter gen-l10n
flutter analyze --no-pub
flutter test --no-pub
```

На Windows без включённого Developer Mode команда `flutter pub get` может ругаться на симлинки
плагинов (`Building with plugins requires symlink support`); тогда используйте `dart pub get`.
Сборка web для smoke-проверки:

```powershell
flutter build web --no-pub --no-wasm-dry-run
python -m http.server 5173 --bind 127.0.0.1  # из каталога build/web
```

## Параметры сборки (`--dart-define`)

| Параметр | По умолчанию | Назначение |
|---|---|---|
| `APP_VERSION` | `1.0.0` | Версия приложения для заголовка `X-App-Version` и проверки `min_app_version` |
| `API_BASE_URL` | `http://10.0.2.2:8080` (Android), `http://localhost:8080` (web/остальные) | Базовый URL API без `/api/v1` |
| `FCM_ENABLED` | `false` | Ленивая инициализация Firebase/FCM и регистрация FCM-токена |

Access-токен хранится только в памяти; refresh-токен, `device_id`, тема и язык — в
`flutter_secure_storage`. Заголовок `Accept-Language` берётся из выбранного языка, пароль не
логируется и не сохраняется.

## Генерация OpenAPI-клиента

Клиент в `lib/core/api/generated/` сгенерирован `openapi-generator` (генератор `dart-dio`,
7.10.0) из OpenAPI-схемы backend. Вручную генерируемый код не правится. Для этапа 16 включены
только пути `/api/v1/auth*`, `/api/v1/devices*`, `/api/v1/meta` и их транзитивные схемы, чтобы
файлы не превышали 1000 строк; на следующих этапах подмножество расширяется.

Порядок обновления:

1. Получить `GET /openapi.json` с backend в чистый UTF-8 JSON без BOM.
2. Отфильтровать нужные пути и транзитивные схемы из `components.schemas`.
3. Запустить `openapi-generator-cli generate -g dart-dio -i <subset>.json -o <temp> --additional-properties=pubName=studyhub_api,pubVersion=0.1.0 --skip-validate-spec`.
4. В `<temp>/pubspec.yaml` поднять `environment.sdk` до `>=3.5.0 <4.0.0` (Dart 3), выполнить
   `dart pub get` и `dart run build_runner build` — `.g.dart` built_value сгенерируются в
   формате Dart 3 (`mixin` вместо старого class-mixin).
5. Скопировать `<temp>/lib` в `mobile/lib/core/api/generated/lib`; `pubspec.yaml` path-пакета
   оставить с `sdk: '>=3.5.0 <4.0.0'`.
