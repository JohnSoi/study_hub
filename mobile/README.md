# StudyHub Mobile (Flutter)

Мобильное приложение StudyHub для студентов, родителей и преподавателей (Flutter/Dart 3).
Этапы 16–17 реализуют каркас, вход и пользовательские функции: `dio` с перехватчиками и
single-flight refresh, безопасное хранилище `flutter_secure_storage`, `device_id`, `go_router`,
светлую/тёмную тему Material 3, локализацию ARB RU/EN (332 синхронизированных ключа), экран
обязательного обновления по `min_app_version`, вход/регистрацию студента с автологином,
регистрацию устройства и FCM-токена, офлайн-кэш и экраны расписания, обучения, посещаемости и
отработок, финансов, отзывов и оценок преподавателей, уведомлений, подопечных и
преподавательских занятий/заданий/аналитики.

## Структура

- `lib/core/api/` — `ApiClient`, `ApiException`, модели, репозитории (`auth`, `schedule`,
  `learning`, `attendance`, `billing`, `feedback`, `notifications`, `guardians`, `groups`,
  `analytics`), `AppServices` (бандл репозиториев и кэша) и сгенерированный из OpenAPI клиент в
  `generated/` (path-пакет `studyhub_api`).
- `lib/core/session/` — `AuthSession`: инициализация, проверка версии, восстановление сессии по
  refresh-токену и офлайн-профилю, вход/регистрация/выход, обработка невосстановимого `401`,
  регистрация устройства и FCM-токена.
- `lib/core/storage/` — `KeyValueStorage`/`SecureKeyValueStorage` и `OfflineCache` (кэш на
  built_value для календаря, заданий/сдач и агрегатов аналитики).
- `lib/core/push/` — `PushTokenProvider` (FCM за флагом) и `PushNotificationService` с
  `push_route_resolver.dart` (переход по `type`/`entity_id`).
- `lib/core/files/` — сохранение/выбор файлов (web blob / IO, conditional import).
- `lib/core/ui/` — `AsyncContent`, `OfflineBanner`, `ActionErrorBanner`, форматтеры, локализация
  enum-статусов, открытие ссылок; `device/`, `settings/`, `theme/`, `version/`, `config/` —
  инфраструктура клиента.
- `lib/app/` — корневой виджет, `StudyHubScope` (`app_scope.dart`) и маршрутизация `go_router`.
- `lib/features/` — `splash`, `update`, `auth`, `home` (ролевая панель), `schedule`, `learning`
  (темы курса, материалы, задания, тесты), `attendance`, `finance`, `reviews`, `notifications`,
  `parent` (подопечные), `teacher` (занятия и отметки, задания, аналитика), `settings`.
- `lib/l10n/` — ARB-файлы `app_ru.arb`/`app_en.arb` и сгенерированные `app_localizations*.dart`.
- `test/` — модульные и widget-тесты (55 тестов), фейки в `test/support/`.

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

Access-токен хранится только в памяти; refresh-токен, `device_id`, тема, язык и минимальный
офлайн-профиль — в `flutter_secure_storage`. Заголовок `Accept-Language` берётся из выбранного
языка, пароль не логируется и не сохраняется.

## Офлайн-режим и push

- `OfflineCache` сохраняет календарь по пользователю и scope, задания/сдачи по группе и агрегаты
  аналитики студента/преподавателя. При сетевой ошибке репозитории возвращают данные из кэша с
  `fromCache=true`, а экраны показывают `OfflineBanner`; расписание и оценки доступны без сети.
- При сетевом сбое refresh и наличии сохранённого профиля `AuthSession` открывает приложение в
  офлайн-режиме; при недействительном refresh и выходе профиль и кэш очищаются.
- Backend присылает FCM `data` только с `type` и `entity_id`; `PushNotificationService` слушает
  `onMessageOpenedApp`, foreground `onMessage` и `getInitialMessage()`, а `resolvePushRoute`
  подбирает маршрут по типу события и роли пользователя (pending-переход выполняется после входа).
  Реальная доставка FCM требует `FCM_ENABLED=true` и настроенного Firebase-проекта.

## Генерация OpenAPI-клиента

Клиент в `lib/core/api/generated/` сгенерирован `openapi-generator` (генератор `dart-dio`,
7.10.0) из OpenAPI-схемы backend. Вручную генерируемый код не правится и не форматируется.
Текущее подмножество — 46 путей / 55 операций / 82 модели: `AuthApi`, `DevicesApi`, `MetaApi`,
`ScheduleApi`, `AttendanceApi`, `LearningMaterialsApi`, `LearningAssignmentsApi`,
`LearningQuizzesApi` (тег `learning` разделён на три набора), `BillingApi`, `FeedbackApi`,
`NotificationsApi`, `GuardiansApi`, `GroupsApi`, `AnalyticsApi`.

Порядок обновления:

1. Получить `GET /openapi.json` с backend в чистый UTF-8 JSON без BOM.
2. Отфильтровать нужные пути/операции и транзитивные схемы из `components.schemas` (для
   `learning` разделить тег на `learning_materials`/`learning_assignments`/`learning_quizzes`,
   чтобы файлы API не превышали 1000 строк).
3. Запустить `openapi-generator-cli generate -g dart-dio -i <subset>.json -o <temp> --additional-properties=pubName=studyhub_api,pubVersion=0.1.0 --skip-validate-spec`.
4. В `<temp>/pubspec.yaml` поднять `environment.sdk` до `>=3.5.0 <4.0.0` (Dart 3), выполнить
   `dart pub get` и `dart run build_runner build` — `.g.dart` built_value сгенерируются в
   формате Dart 3 (`mixin` вместо старого class-mixin).
5. Скопировать `<temp>/lib` в `mobile/lib/core/api/generated/lib`; `pubspec.yaml` path-пакета
   оставить с `sdk: '>=3.5.0 <4.0.0'`.

Нюансы: у built_value `EnumClass` берём `.name`; сгенерированный dart-dio включает пустые
необязательные query-параметры — `ApiClient` удаляет `null`/пустые строки в `onRequest`;
перед форматированием дат через `DateFormat` вызывается `initializeDateFormatting()`.

## Проверки и ограничения

- `flutter analyze --no-pub` — без замечаний; `flutter test --no-pub` — 55 тестов; web-сборка
  успешна; smoke на Edge против dev-backend (`http://localhost:8080`) пройден по ролям студента,
  родителя и преподавателя.
- В локальном окружении нет Android-эмулятора/устройства, поэтому интеграционные тесты на
  эмуляторе не запускались; сценарии покрыты widget/unit-тестами и web-smoke. Реальный FCM
  отключён по умолчанию.

## CI и релизные сборки

`.github/workflows/ci.yml` запускает `flutter analyze --no-pub` и `flutter test --no-pub` на
Flutter 3.50.4, а также собирает релизные артефакты: `flutter build apk --release --no-pub`
(job `mobile-android-release`, артефакт `studyhub-android-apk`) и
`flutter build ios --release --no-codesign --no-pub` (job `mobile-ios-release`, артефакт
`studyhub-ios-app`). Адрес API и версия передаются через `--dart-define=API_BASE_URL=...`
(repository variable `API_BASE_URL`, дефолт `https://studyhub.example.com`) и
`--dart-define=APP_VERSION=...` (repository variable `APP_VERSION`, дефолт `1.0.0`).
