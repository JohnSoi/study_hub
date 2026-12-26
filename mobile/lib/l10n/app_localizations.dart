import 'dart:async';

import 'package:flutter/foundation.dart';
import 'package:flutter/widgets.dart';
import 'package:material_ui/material_ui.dart' show GlobalMaterialLocalizations;
import 'package:intl/intl.dart' as intl;

import 'app_localizations_en.dart';
import 'app_localizations_ru.dart';

// ignore_for_file: type=lint

/// Callers can lookup localized strings with an instance of AppLocalizations
/// returned by `AppLocalizations.of(context)`.
///
/// Applications need to include `AppLocalizations.delegate()` in their app's
/// `localizationDelegates` list, and the locales they support in the app's
/// `supportedLocales` list. For example:
///
/// ```dart
/// import 'l10n/app_localizations.dart';
///
/// return MaterialApp(
///   localizationsDelegates: AppLocalizations.localizationsDelegates,
///   supportedLocales: AppLocalizations.supportedLocales,
///   home: MyApplicationHome(),
/// );
/// ```
///
/// ## Update pubspec.yaml
///
/// Please make sure to update your pubspec.yaml to include the following
/// packages:
///
/// ```yaml
/// dependencies:
///   # Internationalization support.
///   flutter_localizations:
///     sdk: flutter
///   intl: any # Use the pinned version from flutter_localizations
///
///   # Rest of dependencies
/// ```
///
/// ## iOS Applications
///
/// iOS applications define key application metadata, including supported
/// locales, in an Info.plist file that is built into the application bundle.
/// To configure the locales supported by your app, you’ll need to edit this
/// file.
///
/// First, open your project’s ios/Runner.xcworkspace Xcode workspace file.
/// Then, in the Project Navigator, open the Info.plist file under the Runner
/// project’s Runner folder.
///
/// Next, select the Information Property List item, select Add Item from the
/// Editor menu, then select Localizations from the pop-up menu.
///
/// Select and expand the newly-created Localizations item then, for each
/// locale your application supports, add a new item and select the locale
/// you wish to add from the pop-up menu in the Value field. This list should
/// be consistent with the languages listed in the AppLocalizations.supportedLocales
/// property.
abstract class AppLocalizations {
  AppLocalizations(String locale)
      : localeName = intl.Intl.canonicalizedLocale(locale.toString());

  final String localeName;

  static AppLocalizations of(BuildContext context) {
    return Localizations.of<AppLocalizations>(context, AppLocalizations)!;
  }

  static const LocalizationsDelegate<AppLocalizations> delegate =
      _AppLocalizationsDelegate();

  /// A list of this localizations delegate along with the default localizations
  /// delegates.
  ///
  /// Returns a list of localizations delegates containing this delegate along with
  /// GlobalMaterialLocalizations.delegates.
  ///
  /// Additional delegates can be added by appending to this list in
  /// MaterialApp. This list does not have to be used at all if a custom list
  /// of delegates is preferred or required.
  static const List<LocalizationsDelegate<dynamic>> localizationsDelegates =
      <LocalizationsDelegate<dynamic>>[
    delegate,
    ...GlobalMaterialLocalizations.delegates,
  ];

  /// A list of this localizations delegate's supported locales.
  static const List<Locale> supportedLocales = <Locale>[
    Locale('en'),
    Locale('ru')
  ];

  /// No description provided for @appTitle.
  ///
  /// In en, this message translates to:
  /// **'StudyHub'**
  String get appTitle;

  /// No description provided for @loading.
  ///
  /// In en, this message translates to:
  /// **'Loading…'**
  String get loading;

  /// No description provided for @retry.
  ///
  /// In en, this message translates to:
  /// **'Retry'**
  String get retry;

  /// No description provided for @settingsTitle.
  ///
  /// In en, this message translates to:
  /// **'Settings'**
  String get settingsTitle;

  /// No description provided for @settingsTheme.
  ///
  /// In en, this message translates to:
  /// **'Theme'**
  String get settingsTheme;

  /// No description provided for @settingsLanguage.
  ///
  /// In en, this message translates to:
  /// **'Language'**
  String get settingsLanguage;

  /// No description provided for @themeSystem.
  ///
  /// In en, this message translates to:
  /// **'System'**
  String get themeSystem;

  /// No description provided for @themeLight.
  ///
  /// In en, this message translates to:
  /// **'Light'**
  String get themeLight;

  /// No description provided for @themeDark.
  ///
  /// In en, this message translates to:
  /// **'Dark'**
  String get themeDark;

  /// No description provided for @languageRussian.
  ///
  /// In en, this message translates to:
  /// **'Russian'**
  String get languageRussian;

  /// No description provided for @languageEnglish.
  ///
  /// In en, this message translates to:
  /// **'English'**
  String get languageEnglish;

  /// No description provided for @updateTitle.
  ///
  /// In en, this message translates to:
  /// **'Update required'**
  String get updateTitle;

  /// No description provided for @updateMessage.
  ///
  /// In en, this message translates to:
  /// **'Please update StudyHub to version {minVersion} or newer. Current version: {appVersion}.'**
  String updateMessage(String minVersion, String appVersion);

  /// No description provided for @startupErrorTitle.
  ///
  /// In en, this message translates to:
  /// **'Cannot start'**
  String get startupErrorTitle;

  /// No description provided for @loginTitle.
  ///
  /// In en, this message translates to:
  /// **'Log in to StudyHub'**
  String get loginTitle;

  /// No description provided for @loginSubtitle.
  ///
  /// In en, this message translates to:
  /// **'Use your StudyHub account to continue.'**
  String get loginSubtitle;

  /// No description provided for @emailLabel.
  ///
  /// In en, this message translates to:
  /// **'Email'**
  String get emailLabel;

  /// No description provided for @emailHint.
  ///
  /// In en, this message translates to:
  /// **'Your email'**
  String get emailHint;

  /// No description provided for @passwordLabel.
  ///
  /// In en, this message translates to:
  /// **'Password'**
  String get passwordLabel;

  /// No description provided for @passwordHint.
  ///
  /// In en, this message translates to:
  /// **'At least 15 characters'**
  String get passwordHint;

  /// No description provided for @loginButton.
  ///
  /// In en, this message translates to:
  /// **'Log in'**
  String get loginButton;

  /// No description provided for @loggingIn.
  ///
  /// In en, this message translates to:
  /// **'Logging in…'**
  String get loggingIn;

  /// No description provided for @registerLinkPrompt.
  ///
  /// In en, this message translates to:
  /// **'No account yet?'**
  String get registerLinkPrompt;

  /// No description provided for @registerLink.
  ///
  /// In en, this message translates to:
  /// **'Register'**
  String get registerLink;

  /// No description provided for @sessionExpired.
  ///
  /// In en, this message translates to:
  /// **'Your session has expired. Please log in again.'**
  String get sessionExpired;

  /// No description provided for @registerTitle.
  ///
  /// In en, this message translates to:
  /// **'Student registration'**
  String get registerTitle;

  /// No description provided for @registerSubtitle.
  ///
  /// In en, this message translates to:
  /// **'Create a free student account.'**
  String get registerSubtitle;

  /// No description provided for @fullNameLabel.
  ///
  /// In en, this message translates to:
  /// **'Full name'**
  String get fullNameLabel;

  /// No description provided for @fullNameHint.
  ///
  /// In en, this message translates to:
  /// **'John Smith'**
  String get fullNameHint;

  /// No description provided for @passwordRequirements.
  ///
  /// In en, this message translates to:
  /// **'Password must contain 15 to 128 characters.'**
  String get passwordRequirements;

  /// No description provided for @showPassword.
  ///
  /// In en, this message translates to:
  /// **'Show password'**
  String get showPassword;

  /// No description provided for @hidePassword.
  ///
  /// In en, this message translates to:
  /// **'Hide password'**
  String get hidePassword;

  /// No description provided for @registerButton.
  ///
  /// In en, this message translates to:
  /// **'Register'**
  String get registerButton;

  /// No description provided for @registering.
  ///
  /// In en, this message translates to:
  /// **'Creating account…'**
  String get registering;

  /// No description provided for @loginLinkPrompt.
  ///
  /// In en, this message translates to:
  /// **'Already have an account?'**
  String get loginLinkPrompt;

  /// No description provided for @loginLink.
  ///
  /// In en, this message translates to:
  /// **'Log in'**
  String get loginLink;

  /// No description provided for @validationRequired.
  ///
  /// In en, this message translates to:
  /// **'This field is required.'**
  String get validationRequired;

  /// No description provided for @validationEmailInvalid.
  ///
  /// In en, this message translates to:
  /// **'Enter a valid email address.'**
  String get validationEmailInvalid;

  /// No description provided for @validationPasswordShort.
  ///
  /// In en, this message translates to:
  /// **'Password must contain at least 15 characters.'**
  String get validationPasswordShort;

  /// No description provided for @homeTitle.
  ///
  /// In en, this message translates to:
  /// **'StudyHub'**
  String get homeTitle;

  /// No description provided for @homeSubtitle.
  ///
  /// In en, this message translates to:
  /// **'You are signed in to the StudyHub mobile app.'**
  String get homeSubtitle;

  /// No description provided for @welcome.
  ///
  /// In en, this message translates to:
  /// **'Hello, {name}!'**
  String welcome(String name);

  /// No description provided for @roleLabel.
  ///
  /// In en, this message translates to:
  /// **'Role'**
  String get roleLabel;

  /// No description provided for @logout.
  ///
  /// In en, this message translates to:
  /// **'Log out'**
  String get logout;

  /// No description provided for @logoutConfirmTitle.
  ///
  /// In en, this message translates to:
  /// **'Log out?'**
  String get logoutConfirmTitle;

  /// No description provided for @logoutConfirmMessage.
  ///
  /// In en, this message translates to:
  /// **'You will need to sign in again to continue.'**
  String get logoutConfirmMessage;

  /// No description provided for @cancel.
  ///
  /// In en, this message translates to:
  /// **'Cancel'**
  String get cancel;

  /// No description provided for @confirmLogout.
  ///
  /// In en, this message translates to:
  /// **'Log out'**
  String get confirmLogout;

  /// No description provided for @roleStudent.
  ///
  /// In en, this message translates to:
  /// **'Student'**
  String get roleStudent;

  /// No description provided for @roleTeacher.
  ///
  /// In en, this message translates to:
  /// **'Teacher'**
  String get roleTeacher;

  /// No description provided for @roleParent.
  ///
  /// In en, this message translates to:
  /// **'Parent'**
  String get roleParent;

  /// No description provided for @roleAdmin.
  ///
  /// In en, this message translates to:
  /// **'Administrator'**
  String get roleAdmin;

  /// No description provided for @roleDirector.
  ///
  /// In en, this message translates to:
  /// **'Director'**
  String get roleDirector;

  /// No description provided for @roleAcademicHead.
  ///
  /// In en, this message translates to:
  /// **'Academic head'**
  String get roleAcademicHead;

  /// No description provided for @roleManager.
  ///
  /// In en, this message translates to:
  /// **'Manager'**
  String get roleManager;

  /// No description provided for @errorNetwork.
  ///
  /// In en, this message translates to:
  /// **'Could not reach the server. Check your connection and try again.'**
  String get errorNetwork;

  /// No description provided for @errorTimeout.
  ///
  /// In en, this message translates to:
  /// **'The server did not respond in time. Please try again.'**
  String get errorTimeout;

  /// No description provided for @errorUnknown.
  ///
  /// In en, this message translates to:
  /// **'Could not complete the action. Please try again.'**
  String get errorUnknown;

  /// No description provided for @errorInvalidCredentials.
  ///
  /// In en, this message translates to:
  /// **'Incorrect email or password.'**
  String get errorInvalidCredentials;

  /// No description provided for @errorEmailTaken.
  ///
  /// In en, this message translates to:
  /// **'A user with this email is already registered.'**
  String get errorEmailTaken;

  /// No description provided for @errorInvalidPassword.
  ///
  /// In en, this message translates to:
  /// **'Password must contain 15 to 128 characters.'**
  String get errorInvalidPassword;

  /// No description provided for @errorValidation.
  ///
  /// In en, this message translates to:
  /// **'Please check the entered data.'**
  String get errorValidation;

  /// No description provided for @errorRateLimit.
  ///
  /// In en, this message translates to:
  /// **'Too many requests. Please try again a little later.'**
  String get errorRateLimit;

  /// No description provided for @errorSessionExpired.
  ///
  /// In en, this message translates to:
  /// **'Your session has expired. Please log in again.'**
  String get errorSessionExpired;

  /// No description provided for @errorDeviceInUse.
  ///
  /// In en, this message translates to:
  /// **'This device is already linked to another account.'**
  String get errorDeviceInUse;

  /// No description provided for @errorInternal.
  ///
  /// In en, this message translates to:
  /// **'Internal server error. Please try again later.'**
  String get errorInternal;

  /// No description provided for @errorServiceUnavailable.
  ///
  /// In en, this message translates to:
  /// **'The service is temporarily unavailable. Please try again later.'**
  String get errorServiceUnavailable;

  /// No description provided for @errorForbidden.
  ///
  /// In en, this message translates to:
  /// **'You do not have enough permissions for this action.'**
  String get errorForbidden;

  /// No description provided for @errorBadRequest.
  ///
  /// In en, this message translates to:
  /// **'The request is invalid.'**
  String get errorBadRequest;

  /// No description provided for @errorNotFound.
  ///
  /// In en, this message translates to:
  /// **'The requested data was not found.'**
  String get errorNotFound;

  /// No description provided for @errorConflict.
  ///
  /// In en, this message translates to:
  /// **'The action conflicts with the current state of the data.'**
  String get errorConflict;

  /// No description provided for @offlineCacheNotice.
  ///
  /// In en, this message translates to:
  /// **'Showing saved data — no connection to the server.'**
  String get offlineCacheNotice;

  /// No description provided for @commonRefresh.
  ///
  /// In en, this message translates to:
  /// **'Refresh'**
  String get commonRefresh;

  /// No description provided for @commonSave.
  ///
  /// In en, this message translates to:
  /// **'Save'**
  String get commonSave;

  /// No description provided for @commonOpen.
  ///
  /// In en, this message translates to:
  /// **'Open'**
  String get commonOpen;

  /// No description provided for @commonDownload.
  ///
  /// In en, this message translates to:
  /// **'Download'**
  String get commonDownload;

  /// No description provided for @commonDownloaded.
  ///
  /// In en, this message translates to:
  /// **'File saved: {path}'**
  String commonDownloaded(String path);

  /// No description provided for @commonApply.
  ///
  /// In en, this message translates to:
  /// **'Apply'**
  String get commonApply;

  /// No description provided for @commonFrom.
  ///
  /// In en, this message translates to:
  /// **'From'**
  String get commonFrom;

  /// No description provided for @commonTo.
  ///
  /// In en, this message translates to:
  /// **'To'**
  String get commonTo;

  /// No description provided for @commonPeriod.
  ///
  /// In en, this message translates to:
  /// **'Period'**
  String get commonPeriod;

  /// No description provided for @commonNoData.
  ///
  /// In en, this message translates to:
  /// **'No data yet.'**
  String get commonNoData;

  /// No description provided for @homeSectionSchedule.
  ///
  /// In en, this message translates to:
  /// **'Schedule'**
  String get homeSectionSchedule;

  /// No description provided for @homeSectionLearning.
  ///
  /// In en, this message translates to:
  /// **'Learning'**
  String get homeSectionLearning;

  /// No description provided for @homeSectionAttendance.
  ///
  /// In en, this message translates to:
  /// **'Attendance & makeups'**
  String get homeSectionAttendance;

  /// No description provided for @homeSectionFinance.
  ///
  /// In en, this message translates to:
  /// **'Finance'**
  String get homeSectionFinance;

  /// No description provided for @homeSectionReviews.
  ///
  /// In en, this message translates to:
  /// **'Reviews & ratings'**
  String get homeSectionReviews;

  /// No description provided for @homeSectionNotifications.
  ///
  /// In en, this message translates to:
  /// **'Notifications'**
  String get homeSectionNotifications;

  /// No description provided for @homeSectionWards.
  ///
  /// In en, this message translates to:
  /// **'Wards'**
  String get homeSectionWards;

  /// No description provided for @homeSectionFamily.
  ///
  /// In en, this message translates to:
  /// **'Family links'**
  String get homeSectionFamily;

  /// No description provided for @homeSectionTeacherLessons.
  ///
  /// In en, this message translates to:
  /// **'Lessons & attendance'**
  String get homeSectionTeacherLessons;

  /// No description provided for @homeSectionTeacherAssignments.
  ///
  /// In en, this message translates to:
  /// **'Assignment grading'**
  String get homeSectionTeacherAssignments;

  /// No description provided for @homeSectionTeacherAnalytics.
  ///
  /// In en, this message translates to:
  /// **'Analytics'**
  String get homeSectionTeacherAnalytics;

  /// No description provided for @scheduleTitle.
  ///
  /// In en, this message translates to:
  /// **'Schedule'**
  String get scheduleTitle;

  /// No description provided for @scheduleEmpty.
  ///
  /// In en, this message translates to:
  /// **'No lessons in the selected period.'**
  String get scheduleEmpty;

  /// No description provided for @scheduleTopic.
  ///
  /// In en, this message translates to:
  /// **'Topic'**
  String get scheduleTopic;

  /// No description provided for @formatOffline.
  ///
  /// In en, this message translates to:
  /// **'Offline'**
  String get formatOffline;

  /// No description provided for @formatOnline.
  ///
  /// In en, this message translates to:
  /// **'Online'**
  String get formatOnline;

  /// No description provided for @scheduleLocation.
  ///
  /// In en, this message translates to:
  /// **'Location'**
  String get scheduleLocation;

  /// No description provided for @scheduleOpenMeeting.
  ///
  /// In en, this message translates to:
  /// **'Join online lesson'**
  String get scheduleOpenMeeting;

  /// No description provided for @scheduleStatusPlanned.
  ///
  /// In en, this message translates to:
  /// **'Planned'**
  String get scheduleStatusPlanned;

  /// No description provided for @scheduleStatusHeld.
  ///
  /// In en, this message translates to:
  /// **'Held'**
  String get scheduleStatusHeld;

  /// No description provided for @scheduleStatusCancelledBySchool.
  ///
  /// In en, this message translates to:
  /// **'Cancelled by school'**
  String get scheduleStatusCancelledBySchool;

  /// No description provided for @scheduleStatusCancelledByTeacher.
  ///
  /// In en, this message translates to:
  /// **'Cancelled by teacher'**
  String get scheduleStatusCancelledByTeacher;

  /// No description provided for @scheduleCancelledReason.
  ///
  /// In en, this message translates to:
  /// **'Cancellation reason: {reason}'**
  String scheduleCancelledReason(String reason);

  /// No description provided for @scheduleRescheduled.
  ///
  /// In en, this message translates to:
  /// **'Rescheduled'**
  String get scheduleRescheduled;

  /// No description provided for @scheduleLessonDetails.
  ///
  /// In en, this message translates to:
  /// **'Lesson'**
  String get scheduleLessonDetails;

  /// No description provided for @scheduleAttendance.
  ///
  /// In en, this message translates to:
  /// **'Attendance'**
  String get scheduleAttendance;

  /// No description provided for @scheduleAttendanceEmpty.
  ///
  /// In en, this message translates to:
  /// **'No attendance marks yet.'**
  String get scheduleAttendanceEmpty;

  /// No description provided for @scheduleLinkOpenError.
  ///
  /// In en, this message translates to:
  /// **'Could not open the link.'**
  String get scheduleLinkOpenError;

  /// No description provided for @learningTitle.
  ///
  /// In en, this message translates to:
  /// **'Learning'**
  String get learningTitle;

  /// No description provided for @learningGroup.
  ///
  /// In en, this message translates to:
  /// **'Group'**
  String get learningGroup;

  /// No description provided for @learningNoGroups.
  ///
  /// In en, this message translates to:
  /// **'You are not enrolled in active groups yet.'**
  String get learningNoGroups;

  /// No description provided for @learningTabCourse.
  ///
  /// In en, this message translates to:
  /// **'Course'**
  String get learningTabCourse;

  /// No description provided for @learningTabMaterials.
  ///
  /// In en, this message translates to:
  /// **'Materials'**
  String get learningTabMaterials;

  /// No description provided for @learningTabAssignments.
  ///
  /// In en, this message translates to:
  /// **'Assignments'**
  String get learningTabAssignments;

  /// No description provided for @learningTabQuizzes.
  ///
  /// In en, this message translates to:
  /// **'Quizzes'**
  String get learningTabQuizzes;

  /// No description provided for @learningProgress.
  ///
  /// In en, this message translates to:
  /// **'Topics completed: {done} of {total}'**
  String learningProgress(String done, String total);

  /// No description provided for @learningTopicCompleted.
  ///
  /// In en, this message translates to:
  /// **'Completed'**
  String get learningTopicCompleted;

  /// No description provided for @learningTopicUpcoming.
  ///
  /// In en, this message translates to:
  /// **'Upcoming'**
  String get learningTopicUpcoming;

  /// No description provided for @learningNoTopics.
  ///
  /// In en, this message translates to:
  /// **'Course topics are not available yet.'**
  String get learningNoTopics;

  /// No description provided for @learningNoMaterials.
  ///
  /// In en, this message translates to:
  /// **'No materials yet.'**
  String get learningNoMaterials;

  /// No description provided for @learningMaterialTypeText.
  ///
  /// In en, this message translates to:
  /// **'Text'**
  String get learningMaterialTypeText;

  /// No description provided for @learningMaterialTypeLink.
  ///
  /// In en, this message translates to:
  /// **'Link'**
  String get learningMaterialTypeLink;

  /// No description provided for @learningMaterialTypeFile.
  ///
  /// In en, this message translates to:
  /// **'File'**
  String get learningMaterialTypeFile;

  /// No description provided for @learningOpenLink.
  ///
  /// In en, this message translates to:
  /// **'Open link'**
  String get learningOpenLink;

  /// No description provided for @learningDownloadFile.
  ///
  /// In en, this message translates to:
  /// **'Download file'**
  String get learningDownloadFile;

  /// No description provided for @learningNoAssignments.
  ///
  /// In en, this message translates to:
  /// **'No assignments yet.'**
  String get learningNoAssignments;

  /// No description provided for @learningAssignmentDue.
  ///
  /// In en, this message translates to:
  /// **'Due: {date}'**
  String learningAssignmentDue(String date);

  /// No description provided for @learningAssignmentMaxScore.
  ///
  /// In en, this message translates to:
  /// **'Max score: {score}'**
  String learningAssignmentMaxScore(String score);

  /// No description provided for @learningAssignmentStatusNone.
  ///
  /// In en, this message translates to:
  /// **'Not submitted'**
  String get learningAssignmentStatusNone;

  /// No description provided for @learningAssignmentStatusSubmitted.
  ///
  /// In en, this message translates to:
  /// **'Submitted'**
  String get learningAssignmentStatusSubmitted;

  /// No description provided for @learningAssignmentStatusGraded.
  ///
  /// In en, this message translates to:
  /// **'Graded'**
  String get learningAssignmentStatusGraded;

  /// No description provided for @learningAssignmentScore.
  ///
  /// In en, this message translates to:
  /// **'Score: {score} of {max}'**
  String learningAssignmentScore(String score, String max);

  /// No description provided for @learningAssignmentLate.
  ///
  /// In en, this message translates to:
  /// **'Late'**
  String get learningAssignmentLate;

  /// No description provided for @learningAssignmentFeedback.
  ///
  /// In en, this message translates to:
  /// **'Feedback: {feedback}'**
  String learningAssignmentFeedback(String feedback);

  /// No description provided for @learningAssignmentAnswerLabel.
  ///
  /// In en, this message translates to:
  /// **'Answer'**
  String get learningAssignmentAnswerLabel;

  /// No description provided for @learningAssignmentAnswerHint.
  ///
  /// In en, this message translates to:
  /// **'Enter your answer or attach a file'**
  String get learningAssignmentAnswerHint;

  /// No description provided for @learningAssignmentAttachFile.
  ///
  /// In en, this message translates to:
  /// **'Attach file'**
  String get learningAssignmentAttachFile;

  /// No description provided for @learningAssignmentRemoveFile.
  ///
  /// In en, this message translates to:
  /// **'Remove file'**
  String get learningAssignmentRemoveFile;

  /// No description provided for @learningAssignmentSubmit.
  ///
  /// In en, this message translates to:
  /// **'Submit'**
  String get learningAssignmentSubmit;

  /// No description provided for @learningAssignmentResubmit.
  ///
  /// In en, this message translates to:
  /// **'Resubmit'**
  String get learningAssignmentResubmit;

  /// No description provided for @learningAssignmentSubmitted.
  ///
  /// In en, this message translates to:
  /// **'Submission sent.'**
  String get learningAssignmentSubmitted;

  /// No description provided for @learningAssignmentGradedLocked.
  ///
  /// In en, this message translates to:
  /// **'The work is graded and cannot be resubmitted.'**
  String get learningAssignmentGradedLocked;

  /// No description provided for @learningNoQuizzes.
  ///
  /// In en, this message translates to:
  /// **'No quizzes yet.'**
  String get learningNoQuizzes;

  /// No description provided for @learningQuizAttempts.
  ///
  /// In en, this message translates to:
  /// **'Attempts: {max}'**
  String learningQuizAttempts(String max);

  /// No description provided for @learningQuizPassing.
  ///
  /// In en, this message translates to:
  /// **'Passing score: {score}%'**
  String learningQuizPassing(String score);

  /// No description provided for @learningQuizTimeLimit.
  ///
  /// In en, this message translates to:
  /// **'Time limit: {minutes} min'**
  String learningQuizTimeLimit(String minutes);

  /// No description provided for @learningQuizStart.
  ///
  /// In en, this message translates to:
  /// **'Start quiz'**
  String get learningQuizStart;

  /// No description provided for @learningQuizAttemptTitle.
  ///
  /// In en, this message translates to:
  /// **'Attempt #{number}'**
  String learningQuizAttemptTitle(String number);

  /// No description provided for @learningQuizExpires.
  ///
  /// In en, this message translates to:
  /// **'Expires: {date}'**
  String learningQuizExpires(String date);

  /// No description provided for @learningQuizSubmit.
  ///
  /// In en, this message translates to:
  /// **'Finish quiz'**
  String get learningQuizSubmit;

  /// No description provided for @learningQuizResult.
  ///
  /// In en, this message translates to:
  /// **'Result: {percent}% — {status}'**
  String learningQuizResult(String percent, String status);

  /// No description provided for @learningQuizPassed.
  ///
  /// In en, this message translates to:
  /// **'Passed'**
  String get learningQuizPassed;

  /// No description provided for @learningQuizFailed.
  ///
  /// In en, this message translates to:
  /// **'Failed'**
  String get learningQuizFailed;

  /// No description provided for @learningQuizPoints.
  ///
  /// In en, this message translates to:
  /// **'Points: {points}'**
  String learningQuizPoints(String points);

  /// No description provided for @learningQuizAnswer.
  ///
  /// In en, this message translates to:
  /// **'Answer'**
  String get learningQuizAnswer;

  /// No description provided for @learningQuizAnswerRequired.
  ///
  /// In en, this message translates to:
  /// **'Answer all questions.'**
  String get learningQuizAnswerRequired;

  /// No description provided for @attendanceTitle.
  ///
  /// In en, this message translates to:
  /// **'Attendance & makeups'**
  String get attendanceTitle;

  /// No description provided for @attendanceWard.
  ///
  /// In en, this message translates to:
  /// **'Ward'**
  String get attendanceWard;

  /// No description provided for @attendanceSummary.
  ///
  /// In en, this message translates to:
  /// **'Attendance'**
  String get attendanceSummary;

  /// No description provided for @attendanceTotal.
  ///
  /// In en, this message translates to:
  /// **'Total marks: {count}'**
  String attendanceTotal(String count);

  /// No description provided for @attendancePresent.
  ///
  /// In en, this message translates to:
  /// **'Present'**
  String get attendancePresent;

  /// No description provided for @attendanceLate.
  ///
  /// In en, this message translates to:
  /// **'Late'**
  String get attendanceLate;

  /// No description provided for @attendanceAbsent.
  ///
  /// In en, this message translates to:
  /// **'Absent'**
  String get attendanceAbsent;

  /// No description provided for @attendanceExcused.
  ///
  /// In en, this message translates to:
  /// **'Excused'**
  String get attendanceExcused;

  /// No description provided for @attendanceMakeupAttended.
  ///
  /// In en, this message translates to:
  /// **'Makeup attended'**
  String get attendanceMakeupAttended;

  /// No description provided for @attendanceRate.
  ///
  /// In en, this message translates to:
  /// **'Attendance rate: {rate}%'**
  String attendanceRate(String rate);

  /// No description provided for @attendanceGradesTitle.
  ///
  /// In en, this message translates to:
  /// **'Grades for the period'**
  String get attendanceGradesTitle;

  /// No description provided for @attendanceSubmissions.
  ///
  /// In en, this message translates to:
  /// **'Assignments: {total} submitted, {graded} graded, {late} late'**
  String attendanceSubmissions(String total, String graded, String late);

  /// No description provided for @attendanceAverageScore.
  ///
  /// In en, this message translates to:
  /// **'Average score: {percent}%'**
  String attendanceAverageScore(String percent);

  /// No description provided for @attendanceQuizzes.
  ///
  /// In en, this message translates to:
  /// **'Quizzes: {attempts} attempts, {passed} passed'**
  String attendanceQuizzes(String attempts, String passed);

  /// No description provided for @attendanceMakeupsTitle.
  ///
  /// In en, this message translates to:
  /// **'Makeups'**
  String get attendanceMakeupsTitle;

  /// No description provided for @attendanceNoMakeups.
  ///
  /// In en, this message translates to:
  /// **'No makeups.'**
  String get attendanceNoMakeups;

  /// No description provided for @attendanceMakeupStatusBooked.
  ///
  /// In en, this message translates to:
  /// **'Booked'**
  String get attendanceMakeupStatusBooked;

  /// No description provided for @attendanceMakeupStatusAttended.
  ///
  /// In en, this message translates to:
  /// **'Attended'**
  String get attendanceMakeupStatusAttended;

  /// No description provided for @attendanceMakeupStatusMissed.
  ///
  /// In en, this message translates to:
  /// **'Missed'**
  String get attendanceMakeupStatusMissed;

  /// No description provided for @attendanceMakeupStatusCancelled.
  ///
  /// In en, this message translates to:
  /// **'Cancelled'**
  String get attendanceMakeupStatusCancelled;

  /// No description provided for @attendanceMakeupLesson.
  ///
  /// In en, this message translates to:
  /// **'Topic: {topic}'**
  String attendanceMakeupLesson(String topic);

  /// No description provided for @attendanceMakeupTarget.
  ///
  /// In en, this message translates to:
  /// **'Target lesson: {date}, {group}'**
  String attendanceMakeupTarget(String date, String group);

  /// No description provided for @attendanceCancelMakeup.
  ///
  /// In en, this message translates to:
  /// **'Cancel makeup'**
  String get attendanceCancelMakeup;

  /// No description provided for @attendanceMakeupCancelledSuccess.
  ///
  /// In en, this message translates to:
  /// **'Makeup cancelled.'**
  String get attendanceMakeupCancelledSuccess;

  /// No description provided for @attendanceMakeupBookedSuccess.
  ///
  /// In en, this message translates to:
  /// **'You are booked for a makeup lesson.'**
  String get attendanceMakeupBookedSuccess;

  /// No description provided for @attendanceBookNewTitle.
  ///
  /// In en, this message translates to:
  /// **'Book a makeup'**
  String get attendanceBookNewTitle;

  /// No description provided for @attendanceSelectMissedLesson.
  ///
  /// In en, this message translates to:
  /// **'Select a missed lesson'**
  String get attendanceSelectMissedLesson;

  /// No description provided for @attendanceNoMissedLessons.
  ///
  /// In en, this message translates to:
  /// **'No past lessons available for a makeup.'**
  String get attendanceNoMissedLessons;

  /// No description provided for @attendanceFindSlots.
  ///
  /// In en, this message translates to:
  /// **'Find available slots'**
  String get attendanceFindSlots;

  /// No description provided for @attendanceNoMissedAttendance.
  ///
  /// In en, this message translates to:
  /// **'No absent or excused mark found for this lesson.'**
  String get attendanceNoMissedAttendance;

  /// No description provided for @attendanceNoSlots.
  ///
  /// In en, this message translates to:
  /// **'No available slots.'**
  String get attendanceNoSlots;

  /// No description provided for @attendanceSlotFreePlaces.
  ///
  /// In en, this message translates to:
  /// **'Free places: {count}'**
  String attendanceSlotFreePlaces(String count);

  /// No description provided for @attendanceBookSlot.
  ///
  /// In en, this message translates to:
  /// **'Book'**
  String get attendanceBookSlot;

  /// No description provided for @attendanceMissedLesson.
  ///
  /// In en, this message translates to:
  /// **'Missed: {topic}, {date}'**
  String attendanceMissedLesson(String topic, String date);

  /// No description provided for @financeTitle.
  ///
  /// In en, this message translates to:
  /// **'Finance'**
  String get financeTitle;

  /// No description provided for @financeWard.
  ///
  /// In en, this message translates to:
  /// **'Ward'**
  String get financeWard;

  /// No description provided for @financeNoWards.
  ///
  /// In en, this message translates to:
  /// **'No confirmed wards.'**
  String get financeNoWards;

  /// No description provided for @financeEmpty.
  ///
  /// In en, this message translates to:
  /// **'No finance data yet.'**
  String get financeEmpty;

  /// No description provided for @financeSubscriptions.
  ///
  /// In en, this message translates to:
  /// **'Subscriptions'**
  String get financeSubscriptions;

  /// No description provided for @financeSubscriptionRemaining.
  ///
  /// In en, this message translates to:
  /// **'Lessons remaining: {remaining}'**
  String financeSubscriptionRemaining(String remaining);

  /// No description provided for @financeSubscriptionUsed.
  ///
  /// In en, this message translates to:
  /// **'Used {used} of {total}'**
  String financeSubscriptionUsed(String used, String total);

  /// No description provided for @financeSubscriptionValidUntil.
  ///
  /// In en, this message translates to:
  /// **'Valid until: {date}'**
  String financeSubscriptionValidUntil(String date);

  /// No description provided for @financeSubscriptionStatusActive.
  ///
  /// In en, this message translates to:
  /// **'Active'**
  String get financeSubscriptionStatusActive;

  /// No description provided for @financeSubscriptionStatusExhausted.
  ///
  /// In en, this message translates to:
  /// **'Exhausted'**
  String get financeSubscriptionStatusExhausted;

  /// No description provided for @financeSubscriptionStatusExpired.
  ///
  /// In en, this message translates to:
  /// **'Expired'**
  String get financeSubscriptionStatusExpired;

  /// No description provided for @financeSubscriptionStatusCancelled.
  ///
  /// In en, this message translates to:
  /// **'Cancelled'**
  String get financeSubscriptionStatusCancelled;

  /// No description provided for @financeInvoices.
  ///
  /// In en, this message translates to:
  /// **'Invoices'**
  String get financeInvoices;

  /// No description provided for @financeInvoiceStatusUnpaid.
  ///
  /// In en, this message translates to:
  /// **'Unpaid'**
  String get financeInvoiceStatusUnpaid;

  /// No description provided for @financeInvoiceStatusPaid.
  ///
  /// In en, this message translates to:
  /// **'Paid'**
  String get financeInvoiceStatusPaid;

  /// No description provided for @financeInvoiceStatusCancelled.
  ///
  /// In en, this message translates to:
  /// **'Cancelled'**
  String get financeInvoiceStatusCancelled;

  /// No description provided for @financeInvoiceStatusRefunded.
  ///
  /// In en, this message translates to:
  /// **'Refunded'**
  String get financeInvoiceStatusRefunded;

  /// No description provided for @financeInvoicePaidPart.
  ///
  /// In en, this message translates to:
  /// **'Paid: {amount}'**
  String financeInvoicePaidPart(String amount);

  /// No description provided for @financeInvoiceDue.
  ///
  /// In en, this message translates to:
  /// **'Due: {date}'**
  String financeInvoiceDue(String date);

  /// No description provided for @financeInvoiceIssued.
  ///
  /// In en, this message translates to:
  /// **'Issued: {date}'**
  String financeInvoiceIssued(String date);

  /// No description provided for @financeLedger.
  ///
  /// In en, this message translates to:
  /// **'Lesson ledger'**
  String get financeLedger;

  /// No description provided for @financeLedgerCharge.
  ///
  /// In en, this message translates to:
  /// **'Lesson charge'**
  String get financeLedgerCharge;

  /// No description provided for @financeLedgerRefund.
  ///
  /// In en, this message translates to:
  /// **'Refund'**
  String get financeLedgerRefund;

  /// No description provided for @financeLedgerAdjustment.
  ///
  /// In en, this message translates to:
  /// **'Adjustment'**
  String get financeLedgerAdjustment;

  /// No description provided for @financeLedgerTransferOut.
  ///
  /// In en, this message translates to:
  /// **'Transfer'**
  String get financeLedgerTransferOut;

  /// No description provided for @reviewsTitle.
  ///
  /// In en, this message translates to:
  /// **'Reviews & ratings'**
  String get reviewsTitle;

  /// No description provided for @reviewsCourse.
  ///
  /// In en, this message translates to:
  /// **'Course'**
  String get reviewsCourse;

  /// No description provided for @reviewsNoCourses.
  ///
  /// In en, this message translates to:
  /// **'No courses to review.'**
  String get reviewsNoCourses;

  /// No description provided for @reviewsMyReviews.
  ///
  /// In en, this message translates to:
  /// **'My reviews'**
  String get reviewsMyReviews;

  /// No description provided for @reviewsNoReviews.
  ///
  /// In en, this message translates to:
  /// **'No reviews yet.'**
  String get reviewsNoReviews;

  /// No description provided for @reviewsRating.
  ///
  /// In en, this message translates to:
  /// **'Rating'**
  String get reviewsRating;

  /// No description provided for @reviewsText.
  ///
  /// In en, this message translates to:
  /// **'Review text'**
  String get reviewsText;

  /// No description provided for @reviewsSend.
  ///
  /// In en, this message translates to:
  /// **'Send review'**
  String get reviewsSend;

  /// No description provided for @reviewsCreated.
  ///
  /// In en, this message translates to:
  /// **'Review sent for moderation.'**
  String get reviewsCreated;

  /// No description provided for @reviewsStatusPending.
  ///
  /// In en, this message translates to:
  /// **'Pending moderation'**
  String get reviewsStatusPending;

  /// No description provided for @reviewsStatusApproved.
  ///
  /// In en, this message translates to:
  /// **'Approved'**
  String get reviewsStatusApproved;

  /// No description provided for @reviewsStatusRejected.
  ///
  /// In en, this message translates to:
  /// **'Rejected'**
  String get reviewsStatusRejected;

  /// No description provided for @reviewsTeacherTitle.
  ///
  /// In en, this message translates to:
  /// **'Teacher rating'**
  String get reviewsTeacherTitle;

  /// No description provided for @reviewsTeacherId.
  ///
  /// In en, this message translates to:
  /// **'Teacher ID'**
  String get reviewsTeacherId;

  /// No description provided for @reviewsLoadTeacher.
  ///
  /// In en, this message translates to:
  /// **'Load'**
  String get reviewsLoadTeacher;

  /// No description provided for @reviewsTeacherAverage.
  ///
  /// In en, this message translates to:
  /// **'Average rating: {value}'**
  String reviewsTeacherAverage(String value);

  /// No description provided for @reviewsTeacherCount.
  ///
  /// In en, this message translates to:
  /// **'Ratings: {count}'**
  String reviewsTeacherCount(String count);

  /// No description provided for @reviewsTeacherPublicNotEnough.
  ///
  /// In en, this message translates to:
  /// **'Public average appears after {count} ratings.'**
  String reviewsTeacherPublicNotEnough(String count);

  /// No description provided for @reviewsComment.
  ///
  /// In en, this message translates to:
  /// **'Comment'**
  String get reviewsComment;

  /// No description provided for @reviewsSaveRating.
  ///
  /// In en, this message translates to:
  /// **'Save rating'**
  String get reviewsSaveRating;

  /// No description provided for @reviewsRatingSaved.
  ///
  /// In en, this message translates to:
  /// **'Rating saved.'**
  String get reviewsRatingSaved;

  /// No description provided for @reviewsCommentPending.
  ///
  /// In en, this message translates to:
  /// **'Comment pending moderation'**
  String get reviewsCommentPending;

  /// No description provided for @reviewsNoTeacherComments.
  ///
  /// In en, this message translates to:
  /// **'No approved comments yet.'**
  String get reviewsNoTeacherComments;

  /// No description provided for @reviewsTeacherInvalid.
  ///
  /// In en, this message translates to:
  /// **'Enter a valid teacher UUID.'**
  String get reviewsTeacherInvalid;

  /// No description provided for @notificationsTitle.
  ///
  /// In en, this message translates to:
  /// **'Notifications'**
  String get notificationsTitle;

  /// No description provided for @notificationsEmpty.
  ///
  /// In en, this message translates to:
  /// **'No notifications yet.'**
  String get notificationsEmpty;

  /// No description provided for @notificationsTabFeed.
  ///
  /// In en, this message translates to:
  /// **'Feed'**
  String get notificationsTabFeed;

  /// No description provided for @notificationsTabPreferences.
  ///
  /// In en, this message translates to:
  /// **'Preferences'**
  String get notificationsTabPreferences;

  /// No description provided for @notificationsPreferencesEmpty.
  ///
  /// In en, this message translates to:
  /// **'No notification preferences yet.'**
  String get notificationsPreferencesEmpty;

  /// No description provided for @notificationsMandatory.
  ///
  /// In en, this message translates to:
  /// **'Mandatory notifications cannot be disabled.'**
  String get notificationsMandatory;

  /// No description provided for @notificationsChannelPush.
  ///
  /// In en, this message translates to:
  /// **'Push'**
  String get notificationsChannelPush;

  /// No description provided for @notificationsChannelEmail.
  ///
  /// In en, this message translates to:
  /// **'Email'**
  String get notificationsChannelEmail;

  /// No description provided for @notificationsChannelTelegram.
  ///
  /// In en, this message translates to:
  /// **'Telegram'**
  String get notificationsChannelTelegram;

  /// No description provided for @wardsTitle.
  ///
  /// In en, this message translates to:
  /// **'Wards'**
  String get wardsTitle;

  /// No description provided for @wardsTitleStudent.
  ///
  /// In en, this message translates to:
  /// **'Family links'**
  String get wardsTitleStudent;

  /// No description provided for @wardsAddTitle.
  ///
  /// In en, this message translates to:
  /// **'Add a ward'**
  String get wardsAddTitle;

  /// No description provided for @wardsEmail.
  ///
  /// In en, this message translates to:
  /// **'Student email'**
  String get wardsEmail;

  /// No description provided for @wardsRelation.
  ///
  /// In en, this message translates to:
  /// **'Relation'**
  String get wardsRelation;

  /// No description provided for @wardsRelationParent.
  ///
  /// In en, this message translates to:
  /// **'Parent'**
  String get wardsRelationParent;

  /// No description provided for @wardsRelationGuardian.
  ///
  /// In en, this message translates to:
  /// **'Guardian'**
  String get wardsRelationGuardian;

  /// No description provided for @wardsAdd.
  ///
  /// In en, this message translates to:
  /// **'Send request'**
  String get wardsAdd;

  /// No description provided for @wardsEmpty.
  ///
  /// In en, this message translates to:
  /// **'No links yet.'**
  String get wardsEmpty;

  /// No description provided for @wardsStatusPending.
  ///
  /// In en, this message translates to:
  /// **'Pending confirmation'**
  String get wardsStatusPending;

  /// No description provided for @wardsStatusActive.
  ///
  /// In en, this message translates to:
  /// **'Active'**
  String get wardsStatusActive;

  /// No description provided for @wardsStatusRevoked.
  ///
  /// In en, this message translates to:
  /// **'Revoked'**
  String get wardsStatusRevoked;

  /// No description provided for @wardsConfirm.
  ///
  /// In en, this message translates to:
  /// **'Confirm'**
  String get wardsConfirm;

  /// No description provided for @wardsRevoke.
  ///
  /// In en, this message translates to:
  /// **'Revoke'**
  String get wardsRevoke;

  /// No description provided for @wardsRequestSent.
  ///
  /// In en, this message translates to:
  /// **'Request sent to the student.'**
  String get wardsRequestSent;

  /// No description provided for @wardsConfirmedSuccess.
  ///
  /// In en, this message translates to:
  /// **'Link confirmed.'**
  String get wardsConfirmedSuccess;

  /// No description provided for @wardsRevokedSuccess.
  ///
  /// In en, this message translates to:
  /// **'Link revoked.'**
  String get wardsRevokedSuccess;

  /// No description provided for @wardsConfirmedAt.
  ///
  /// In en, this message translates to:
  /// **'Confirmed {date}'**
  String wardsConfirmedAt(String date);

  /// No description provided for @wardsPendingForYou.
  ///
  /// In en, this message translates to:
  /// **'Requests to confirm'**
  String get wardsPendingForYou;

  /// No description provided for @wardsMyLinks.
  ///
  /// In en, this message translates to:
  /// **'My links'**
  String get wardsMyLinks;

  /// No description provided for @teacherLessonsTitle.
  ///
  /// In en, this message translates to:
  /// **'Lessons & attendance'**
  String get teacherLessonsTitle;

  /// No description provided for @teacherAssignmentsTitle.
  ///
  /// In en, this message translates to:
  /// **'Assignment grading'**
  String get teacherAssignmentsTitle;

  /// No description provided for @teacherAnalyticsTitle.
  ///
  /// In en, this message translates to:
  /// **'Analytics'**
  String get teacherAnalyticsTitle;

  /// No description provided for @teacherGroup.
  ///
  /// In en, this message translates to:
  /// **'Group'**
  String get teacherGroup;

  /// No description provided for @teacherNoGroups.
  ///
  /// In en, this message translates to:
  /// **'No available groups.'**
  String get teacherNoGroups;

  /// No description provided for @teacherNoLessons.
  ///
  /// In en, this message translates to:
  /// **'No lessons yet.'**
  String get teacherNoLessons;

  /// No description provided for @teacherMarkHeld.
  ///
  /// In en, this message translates to:
  /// **'Mark as held'**
  String get teacherMarkHeld;

  /// No description provided for @teacherHeldSuccess.
  ///
  /// In en, this message translates to:
  /// **'Lesson marked as held.'**
  String get teacherHeldSuccess;

  /// No description provided for @teacherMeetingLink.
  ///
  /// In en, this message translates to:
  /// **'Online lesson link'**
  String get teacherMeetingLink;

  /// No description provided for @teacherMeetingLinkHint.
  ///
  /// In en, this message translates to:
  /// **'https://...'**
  String get teacherMeetingLinkHint;

  /// No description provided for @teacherPublishLink.
  ///
  /// In en, this message translates to:
  /// **'Publish link'**
  String get teacherPublishLink;

  /// No description provided for @teacherLinkPublished.
  ///
  /// In en, this message translates to:
  /// **'Link published.'**
  String get teacherLinkPublished;

  /// No description provided for @teacherAttendance.
  ///
  /// In en, this message translates to:
  /// **'Attendance marks'**
  String get teacherAttendance;

  /// No description provided for @teacherNoStudents.
  ///
  /// In en, this message translates to:
  /// **'No active students in the group.'**
  String get teacherNoStudents;

  /// No description provided for @teacherReason.
  ///
  /// In en, this message translates to:
  /// **'Correction reason'**
  String get teacherReason;

  /// No description provided for @teacherReasonHint.
  ///
  /// In en, this message translates to:
  /// **'If changing existing marks'**
  String get teacherReasonHint;

  /// No description provided for @teacherSaveAttendance.
  ///
  /// In en, this message translates to:
  /// **'Save attendance'**
  String get teacherSaveAttendance;

  /// No description provided for @teacherAttendanceSaved.
  ///
  /// In en, this message translates to:
  /// **'Attendance saved.'**
  String get teacherAttendanceSaved;

  /// No description provided for @teacherAssignmentsCreateTitle.
  ///
  /// In en, this message translates to:
  /// **'New assignment'**
  String get teacherAssignmentsCreateTitle;

  /// No description provided for @teacherAssignmentTitle.
  ///
  /// In en, this message translates to:
  /// **'Title'**
  String get teacherAssignmentTitle;

  /// No description provided for @teacherAssignmentDescription.
  ///
  /// In en, this message translates to:
  /// **'Description'**
  String get teacherAssignmentDescription;

  /// No description provided for @teacherAssignmentDue.
  ///
  /// In en, this message translates to:
  /// **'Due date'**
  String get teacherAssignmentDue;

  /// No description provided for @teacherAssignmentMaxScore.
  ///
  /// In en, this message translates to:
  /// **'Max score'**
  String get teacherAssignmentMaxScore;

  /// No description provided for @teacherAssignmentAllowLate.
  ///
  /// In en, this message translates to:
  /// **'Allow late submissions'**
  String get teacherAssignmentAllowLate;

  /// No description provided for @teacherAssignmentCreate.
  ///
  /// In en, this message translates to:
  /// **'Create assignment'**
  String get teacherAssignmentCreate;

  /// No description provided for @teacherAssignmentCreated.
  ///
  /// In en, this message translates to:
  /// **'Assignment created.'**
  String get teacherAssignmentCreated;

  /// No description provided for @teacherAssignmentSubmissions.
  ///
  /// In en, this message translates to:
  /// **'Submissions'**
  String get teacherAssignmentSubmissions;

  /// No description provided for @teacherAssignmentNoSubmissions.
  ///
  /// In en, this message translates to:
  /// **'No submissions yet.'**
  String get teacherAssignmentNoSubmissions;

  /// No description provided for @teacherSubmissionText.
  ///
  /// In en, this message translates to:
  /// **'Student answer'**
  String get teacherSubmissionText;

  /// No description provided for @teacherSubmissionFile.
  ///
  /// In en, this message translates to:
  /// **'File'**
  String get teacherSubmissionFile;

  /// No description provided for @teacherSubmissionStudent.
  ///
  /// In en, this message translates to:
  /// **'Student: {id}'**
  String teacherSubmissionStudent(String id);

  /// No description provided for @teacherSubmissionLate.
  ///
  /// In en, this message translates to:
  /// **'Submitted late'**
  String get teacherSubmissionLate;

  /// No description provided for @teacherSubmissionGrade.
  ///
  /// In en, this message translates to:
  /// **'Score'**
  String get teacherSubmissionGrade;

  /// No description provided for @teacherSubmissionFeedback.
  ///
  /// In en, this message translates to:
  /// **'Feedback'**
  String get teacherSubmissionFeedback;

  /// No description provided for @teacherSubmissionGradeButton.
  ///
  /// In en, this message translates to:
  /// **'Grade'**
  String get teacherSubmissionGradeButton;

  /// No description provided for @teacherSubmissionGraded.
  ///
  /// In en, this message translates to:
  /// **'Submission graded.'**
  String get teacherSubmissionGraded;

  /// No description provided for @teacherSubmissionStatusSubmitted.
  ///
  /// In en, this message translates to:
  /// **'Submitted'**
  String get teacherSubmissionStatusSubmitted;

  /// No description provided for @teacherSubmissionStatusGraded.
  ///
  /// In en, this message translates to:
  /// **'Graded'**
  String get teacherSubmissionStatusGraded;

  /// No description provided for @teacherAnalyticsLessons.
  ///
  /// In en, this message translates to:
  /// **'Lessons'**
  String get teacherAnalyticsLessons;

  /// No description provided for @teacherAnalyticsHours.
  ///
  /// In en, this message translates to:
  /// **'Teaching hours'**
  String get teacherAnalyticsHours;

  /// No description provided for @teacherAnalyticsGroups.
  ///
  /// In en, this message translates to:
  /// **'Active groups'**
  String get teacherAnalyticsGroups;

  /// No description provided for @teacherAnalyticsAttendance.
  ///
  /// In en, this message translates to:
  /// **'Attendance'**
  String get teacherAnalyticsAttendance;

  /// No description provided for @teacherAnalyticsRating.
  ///
  /// In en, this message translates to:
  /// **'Rating'**
  String get teacherAnalyticsRating;

  /// No description provided for @teacherAnalyticsRatingsCount.
  ///
  /// In en, this message translates to:
  /// **'Ratings: {count}'**
  String teacherAnalyticsRatingsCount(String count);

  /// No description provided for @teacherAnalyticsAccruals.
  ///
  /// In en, this message translates to:
  /// **'Accruals'**
  String get teacherAnalyticsAccruals;

  /// No description provided for @teacherAnalyticsNoData.
  ///
  /// In en, this message translates to:
  /// **'No data for the period.'**
  String get teacherAnalyticsNoData;

  /// No description provided for @errorDeadlinePassed.
  ///
  /// In en, this message translates to:
  /// **'The assignment deadline has passed.'**
  String get errorDeadlinePassed;

  /// No description provided for @errorAlreadyGraded.
  ///
  /// In en, this message translates to:
  /// **'The submission is already graded.'**
  String get errorAlreadyGraded;

  /// No description provided for @errorQuizNotAvailable.
  ///
  /// In en, this message translates to:
  /// **'The quiz is not available now.'**
  String get errorQuizNotAvailable;

  /// No description provided for @errorAttemptLimitReached.
  ///
  /// In en, this message translates to:
  /// **'No quiz attempts left.'**
  String get errorAttemptLimitReached;

  /// No description provided for @errorAttemptExpired.
  ///
  /// In en, this message translates to:
  /// **'The attempt has expired.'**
  String get errorAttemptExpired;

  /// No description provided for @errorAttemptAlreadyCompleted.
  ///
  /// In en, this message translates to:
  /// **'The attempt is already completed.'**
  String get errorAttemptAlreadyCompleted;

  /// No description provided for @errorMakeupAlreadyBooked.
  ///
  /// In en, this message translates to:
  /// **'A makeup for this absence is already booked.'**
  String get errorMakeupAlreadyBooked;

  /// No description provided for @errorMakeupSlotFull.
  ///
  /// In en, this message translates to:
  /// **'The selected lesson is full.'**
  String get errorMakeupSlotFull;

  /// No description provided for @errorMakeupTimeConflict.
  ///
  /// In en, this message translates to:
  /// **'You already have a lesson at this time.'**
  String get errorMakeupTimeConflict;

  /// No description provided for @errorMakeupTopicMismatch.
  ///
  /// In en, this message translates to:
  /// **'The lesson topic does not match the missed one.'**
  String get errorMakeupTopicMismatch;

  /// No description provided for @errorMakeupCancelTooLate.
  ///
  /// In en, this message translates to:
  /// **'The makeup can no longer be cancelled.'**
  String get errorMakeupCancelTooLate;

  /// No description provided for @errorCourseRecordRequired.
  ///
  /// In en, this message translates to:
  /// **'You need an enrollment in a course group.'**
  String get errorCourseRecordRequired;

  /// No description provided for @errorRatingNotAllowed.
  ///
  /// In en, this message translates to:
  /// **'Only the teacher\'s students can rate them.'**
  String get errorRatingNotAllowed;

  /// No description provided for @errorSelfRatingForbidden.
  ///
  /// In en, this message translates to:
  /// **'You cannot rate yourself.'**
  String get errorSelfRatingForbidden;

  /// No description provided for @errorBranchClosed.
  ///
  /// In en, this message translates to:
  /// **'The branch is closed.'**
  String get errorBranchClosed;

  /// No description provided for @errorPlanOrderViolation.
  ///
  /// In en, this message translates to:
  /// **'Course topic order is violated.'**
  String get errorPlanOrderViolation;
}

class _AppLocalizationsDelegate
    extends LocalizationsDelegate<AppLocalizations> {
  const _AppLocalizationsDelegate();

  @override
  Future<AppLocalizations> load(Locale locale) {
    return SynchronousFuture<AppLocalizations>(lookupAppLocalizations(locale));
  }

  @override
  bool isSupported(Locale locale) =>
      <String>['en', 'ru'].contains(locale.languageCode);

  @override
  bool shouldReload(_AppLocalizationsDelegate old) => false;
}

AppLocalizations lookupAppLocalizations(Locale locale) {
  // Lookup logic when only language code is specified.
  switch (locale.languageCode) {
    case 'en':
      return AppLocalizationsEn();
    case 'ru':
      return AppLocalizationsRu();
  }

  throw FlutterError(
      'AppLocalizations.delegate failed to load unsupported locale "$locale". This is likely '
      'an issue with the localizations generation tool. Please file an issue '
      'on GitHub with a reproducible sample app and the gen-l10n configuration '
      'that was used.');
}
