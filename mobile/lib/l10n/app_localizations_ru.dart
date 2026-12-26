// ignore: unused_import
import 'package:intl/intl.dart' as intl;
import 'app_localizations.dart';

// ignore_for_file: type=lint

/// The translations for Russian (`ru`).
class AppLocalizationsRu extends AppLocalizations {
  AppLocalizationsRu([String locale = 'ru']) : super(locale);

  @override
  String get appTitle => 'StudyHub';

  @override
  String get loading => 'Загрузка…';

  @override
  String get retry => 'Повторить';

  @override
  String get settingsTitle => 'Настройки';

  @override
  String get settingsTheme => 'Тема';

  @override
  String get settingsLanguage => 'Язык';

  @override
  String get themeSystem => 'Системная';

  @override
  String get themeLight => 'Светлая';

  @override
  String get themeDark => 'Тёмная';

  @override
  String get languageRussian => 'Русский';

  @override
  String get languageEnglish => 'Английский';

  @override
  String get updateTitle => 'Требуется обновление';

  @override
  String updateMessage(String minVersion, String appVersion) {
    return 'Обновите StudyHub до версии $minVersion или новее. Текущая версия: $appVersion.';
  }

  @override
  String get startupErrorTitle => 'Не удалось запустить приложение';

  @override
  String get loginTitle => 'Вход в StudyHub';

  @override
  String get loginSubtitle => 'Войдите с помощью учётной записи StudyHub.';

  @override
  String get emailLabel => 'Email';

  @override
  String get emailHint => 'Ваш email';

  @override
  String get passwordLabel => 'Пароль';

  @override
  String get passwordHint => 'Минимум 15 символов';

  @override
  String get loginButton => 'Войти';

  @override
  String get loggingIn => 'Входим…';

  @override
  String get registerLinkPrompt => 'Нет аккаунта?';

  @override
  String get registerLink => 'Зарегистрироваться';

  @override
  String get sessionExpired => 'Сессия истекла. Войдите снова.';

  @override
  String get registerTitle => 'Регистрация студента';

  @override
  String get registerSubtitle => 'Создайте бесплатный аккаунт студента.';

  @override
  String get fullNameLabel => 'Полное имя';

  @override
  String get fullNameHint => 'Иван Иванов';

  @override
  String get passwordRequirements =>
      'Пароль должен содержать от 15 до 128 символов.';

  @override
  String get showPassword => 'Показать пароль';

  @override
  String get hidePassword => 'Скрыть пароль';

  @override
  String get registerButton => 'Зарегистрироваться';

  @override
  String get registering => 'Создаём аккаунт…';

  @override
  String get loginLinkPrompt => 'Уже есть аккаунт?';

  @override
  String get loginLink => 'Войти';

  @override
  String get validationRequired => 'Заполните это поле.';

  @override
  String get validationEmailInvalid => 'Введите корректный email.';

  @override
  String get validationPasswordShort =>
      'Пароль должен содержать минимум 15 символов.';

  @override
  String get homeTitle => 'StudyHub';

  @override
  String get homeSubtitle => 'Вы вошли в мобильное приложение StudyHub.';

  @override
  String welcome(String name) {
    return 'Здравствуйте, $name!';
  }

  @override
  String get roleLabel => 'Роль';

  @override
  String get logout => 'Выйти';

  @override
  String get logoutConfirmTitle => 'Выйти из аккаунта?';

  @override
  String get logoutConfirmMessage => 'Для продолжения потребуется войти снова.';

  @override
  String get cancel => 'Отмена';

  @override
  String get confirmLogout => 'Выйти';

  @override
  String get roleStudent => 'Студент';

  @override
  String get roleTeacher => 'Преподаватель';

  @override
  String get roleParent => 'Родитель';

  @override
  String get roleAdmin => 'Администратор';

  @override
  String get roleDirector => 'Директор';

  @override
  String get roleAcademicHead => 'Завуч';

  @override
  String get roleManager => 'Менеджер';

  @override
  String get errorNetwork =>
      'Не удалось связаться с сервером. Проверьте подключение и попробуйте снова.';

  @override
  String get errorTimeout => 'Сервер не ответил вовремя. Попробуйте ещё раз.';

  @override
  String get errorUnknown =>
      'Не удалось выполнить действие. Попробуйте ещё раз.';

  @override
  String get errorInvalidCredentials => 'Неверный email или пароль.';

  @override
  String get errorEmailTaken =>
      'Пользователь с таким email уже зарегистрирован.';

  @override
  String get errorInvalidPassword =>
      'Пароль должен содержать от 15 до 128 символов.';

  @override
  String get errorValidation => 'Проверьте введённые данные.';

  @override
  String get errorRateLimit => 'Слишком много запросов. Попробуйте чуть позже.';

  @override
  String get errorSessionExpired => 'Сессия истекла. Войдите снова.';

  @override
  String get errorDeviceInUse =>
      'Это устройство уже привязано к другому аккаунту.';

  @override
  String get errorInternal => 'Внутренняя ошибка сервера. Попробуйте позже.';

  @override
  String get errorServiceUnavailable =>
      'Сервис временно недоступен. Попробуйте позже.';

  @override
  String get errorForbidden => 'Недостаточно прав для этого действия.';

  @override
  String get errorBadRequest => 'Некорректный запрос.';

  @override
  String get errorNotFound => 'Запрошенные данные не найдены.';

  @override
  String get errorConflict =>
      'Действие конфликтует с текущим состоянием данных.';
}
