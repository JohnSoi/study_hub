// ignore: unused_import
import 'package:intl/intl.dart' as intl;
import 'app_localizations.dart';

// ignore_for_file: type=lint

/// The translations for English (`en`).
class AppLocalizationsEn extends AppLocalizations {
  AppLocalizationsEn([String locale = 'en']) : super(locale);

  @override
  String get appTitle => 'StudyHub';

  @override
  String get loading => 'Loading…';

  @override
  String get retry => 'Retry';

  @override
  String get settingsTitle => 'Settings';

  @override
  String get settingsTheme => 'Theme';

  @override
  String get settingsLanguage => 'Language';

  @override
  String get themeSystem => 'System';

  @override
  String get themeLight => 'Light';

  @override
  String get themeDark => 'Dark';

  @override
  String get languageRussian => 'Russian';

  @override
  String get languageEnglish => 'English';

  @override
  String get updateTitle => 'Update required';

  @override
  String updateMessage(String minVersion, String appVersion) {
    return 'Please update StudyHub to version $minVersion or newer. Current version: $appVersion.';
  }

  @override
  String get startupErrorTitle => 'Cannot start';

  @override
  String get loginTitle => 'Log in to StudyHub';

  @override
  String get loginSubtitle => 'Use your StudyHub account to continue.';

  @override
  String get emailLabel => 'Email';

  @override
  String get emailHint => 'Your email';

  @override
  String get passwordLabel => 'Password';

  @override
  String get passwordHint => 'At least 15 characters';

  @override
  String get loginButton => 'Log in';

  @override
  String get loggingIn => 'Logging in…';

  @override
  String get registerLinkPrompt => 'No account yet?';

  @override
  String get registerLink => 'Register';

  @override
  String get sessionExpired => 'Your session has expired. Please log in again.';

  @override
  String get registerTitle => 'Student registration';

  @override
  String get registerSubtitle => 'Create a free student account.';

  @override
  String get fullNameLabel => 'Full name';

  @override
  String get fullNameHint => 'John Smith';

  @override
  String get passwordRequirements =>
      'Password must contain 15 to 128 characters.';

  @override
  String get showPassword => 'Show password';

  @override
  String get hidePassword => 'Hide password';

  @override
  String get registerButton => 'Register';

  @override
  String get registering => 'Creating account…';

  @override
  String get loginLinkPrompt => 'Already have an account?';

  @override
  String get loginLink => 'Log in';

  @override
  String get validationRequired => 'This field is required.';

  @override
  String get validationEmailInvalid => 'Enter a valid email address.';

  @override
  String get validationPasswordShort =>
      'Password must contain at least 15 characters.';

  @override
  String get homeTitle => 'StudyHub';

  @override
  String get homeSubtitle => 'You are signed in to the StudyHub mobile app.';

  @override
  String welcome(String name) {
    return 'Hello, $name!';
  }

  @override
  String get roleLabel => 'Role';

  @override
  String get logout => 'Log out';

  @override
  String get logoutConfirmTitle => 'Log out?';

  @override
  String get logoutConfirmMessage =>
      'You will need to sign in again to continue.';

  @override
  String get cancel => 'Cancel';

  @override
  String get confirmLogout => 'Log out';

  @override
  String get roleStudent => 'Student';

  @override
  String get roleTeacher => 'Teacher';

  @override
  String get roleParent => 'Parent';

  @override
  String get roleAdmin => 'Administrator';

  @override
  String get roleDirector => 'Director';

  @override
  String get roleAcademicHead => 'Academic head';

  @override
  String get roleManager => 'Manager';

  @override
  String get errorNetwork =>
      'Could not reach the server. Check your connection and try again.';

  @override
  String get errorTimeout =>
      'The server did not respond in time. Please try again.';

  @override
  String get errorUnknown => 'Could not complete the action. Please try again.';

  @override
  String get errorInvalidCredentials => 'Incorrect email or password.';

  @override
  String get errorEmailTaken => 'A user with this email is already registered.';

  @override
  String get errorInvalidPassword =>
      'Password must contain 15 to 128 characters.';

  @override
  String get errorValidation => 'Please check the entered data.';

  @override
  String get errorRateLimit =>
      'Too many requests. Please try again a little later.';

  @override
  String get errorSessionExpired =>
      'Your session has expired. Please log in again.';

  @override
  String get errorDeviceInUse =>
      'This device is already linked to another account.';

  @override
  String get errorInternal => 'Internal server error. Please try again later.';

  @override
  String get errorServiceUnavailable =>
      'The service is temporarily unavailable. Please try again later.';

  @override
  String get errorForbidden =>
      'You do not have enough permissions for this action.';

  @override
  String get errorBadRequest => 'The request is invalid.';

  @override
  String get errorNotFound => 'The requested data was not found.';

  @override
  String get errorConflict =>
      'The action conflicts with the current state of the data.';
}
