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

  @override
  String get offlineCacheNotice =>
      'Showing saved data — no connection to the server.';

  @override
  String get commonRefresh => 'Refresh';

  @override
  String get commonSave => 'Save';

  @override
  String get commonOpen => 'Open';

  @override
  String get commonDownload => 'Download';

  @override
  String commonDownloaded(String path) {
    return 'File saved: $path';
  }

  @override
  String get commonApply => 'Apply';

  @override
  String get commonFrom => 'From';

  @override
  String get commonTo => 'To';

  @override
  String get commonPeriod => 'Period';

  @override
  String get commonNoData => 'No data yet.';

  @override
  String get homeSectionSchedule => 'Schedule';

  @override
  String get homeSectionLearning => 'Learning';

  @override
  String get homeSectionAttendance => 'Attendance & makeups';

  @override
  String get homeSectionFinance => 'Finance';

  @override
  String get homeSectionReviews => 'Reviews & ratings';

  @override
  String get homeSectionNotifications => 'Notifications';

  @override
  String get homeSectionWards => 'Wards';

  @override
  String get homeSectionFamily => 'Family links';

  @override
  String get homeSectionTeacherLessons => 'Lessons & attendance';

  @override
  String get homeSectionTeacherAssignments => 'Assignment grading';

  @override
  String get homeSectionTeacherAnalytics => 'Analytics';

  @override
  String get scheduleTitle => 'Schedule';

  @override
  String get scheduleEmpty => 'No lessons in the selected period.';

  @override
  String get scheduleTopic => 'Topic';

  @override
  String get formatOffline => 'Offline';

  @override
  String get formatOnline => 'Online';

  @override
  String get scheduleLocation => 'Location';

  @override
  String get scheduleOpenMeeting => 'Join online lesson';

  @override
  String get scheduleStatusPlanned => 'Planned';

  @override
  String get scheduleStatusHeld => 'Held';

  @override
  String get scheduleStatusCancelledBySchool => 'Cancelled by school';

  @override
  String get scheduleStatusCancelledByTeacher => 'Cancelled by teacher';

  @override
  String scheduleCancelledReason(String reason) {
    return 'Cancellation reason: $reason';
  }

  @override
  String get scheduleRescheduled => 'Rescheduled';

  @override
  String get scheduleLessonDetails => 'Lesson';

  @override
  String get scheduleAttendance => 'Attendance';

  @override
  String get scheduleAttendanceEmpty => 'No attendance marks yet.';

  @override
  String get scheduleLinkOpenError => 'Could not open the link.';

  @override
  String get learningTitle => 'Learning';

  @override
  String get learningGroup => 'Group';

  @override
  String get learningNoGroups => 'You are not enrolled in active groups yet.';

  @override
  String get learningTabCourse => 'Course';

  @override
  String get learningTabMaterials => 'Materials';

  @override
  String get learningTabAssignments => 'Assignments';

  @override
  String get learningTabQuizzes => 'Quizzes';

  @override
  String learningProgress(String done, String total) {
    return 'Topics completed: $done of $total';
  }

  @override
  String get learningTopicCompleted => 'Completed';

  @override
  String get learningTopicUpcoming => 'Upcoming';

  @override
  String get learningNoTopics => 'Course topics are not available yet.';

  @override
  String get learningNoMaterials => 'No materials yet.';

  @override
  String get learningMaterialTypeText => 'Text';

  @override
  String get learningMaterialTypeLink => 'Link';

  @override
  String get learningMaterialTypeFile => 'File';

  @override
  String get learningOpenLink => 'Open link';

  @override
  String get learningDownloadFile => 'Download file';

  @override
  String get learningNoAssignments => 'No assignments yet.';

  @override
  String learningAssignmentDue(String date) {
    return 'Due: $date';
  }

  @override
  String learningAssignmentMaxScore(String score) {
    return 'Max score: $score';
  }

  @override
  String get learningAssignmentStatusNone => 'Not submitted';

  @override
  String get learningAssignmentStatusSubmitted => 'Submitted';

  @override
  String get learningAssignmentStatusGraded => 'Graded';

  @override
  String learningAssignmentScore(String score, String max) {
    return 'Score: $score of $max';
  }

  @override
  String get learningAssignmentLate => 'Late';

  @override
  String learningAssignmentFeedback(String feedback) {
    return 'Feedback: $feedback';
  }

  @override
  String get learningAssignmentAnswerLabel => 'Answer';

  @override
  String get learningAssignmentAnswerHint =>
      'Enter your answer or attach a file';

  @override
  String get learningAssignmentAttachFile => 'Attach file';

  @override
  String get learningAssignmentRemoveFile => 'Remove file';

  @override
  String get learningAssignmentSubmit => 'Submit';

  @override
  String get learningAssignmentResubmit => 'Resubmit';

  @override
  String get learningAssignmentSubmitted => 'Submission sent.';

  @override
  String get learningAssignmentGradedLocked =>
      'The work is graded and cannot be resubmitted.';

  @override
  String get learningNoQuizzes => 'No quizzes yet.';

  @override
  String learningQuizAttempts(String max) {
    return 'Attempts: $max';
  }

  @override
  String learningQuizPassing(String score) {
    return 'Passing score: $score%';
  }

  @override
  String learningQuizTimeLimit(String minutes) {
    return 'Time limit: $minutes min';
  }

  @override
  String get learningQuizStart => 'Start quiz';

  @override
  String learningQuizAttemptTitle(String number) {
    return 'Attempt #$number';
  }

  @override
  String learningQuizExpires(String date) {
    return 'Expires: $date';
  }

  @override
  String get learningQuizSubmit => 'Finish quiz';

  @override
  String learningQuizResult(String percent, String status) {
    return 'Result: $percent% — $status';
  }

  @override
  String get learningQuizPassed => 'Passed';

  @override
  String get learningQuizFailed => 'Failed';

  @override
  String learningQuizPoints(String points) {
    return 'Points: $points';
  }

  @override
  String get learningQuizAnswer => 'Answer';

  @override
  String get learningQuizAnswerRequired => 'Answer all questions.';

  @override
  String get attendanceTitle => 'Attendance & makeups';

  @override
  String get attendanceWard => 'Ward';

  @override
  String get attendanceSummary => 'Attendance';

  @override
  String attendanceTotal(String count) {
    return 'Total marks: $count';
  }

  @override
  String get attendancePresent => 'Present';

  @override
  String get attendanceLate => 'Late';

  @override
  String get attendanceAbsent => 'Absent';

  @override
  String get attendanceExcused => 'Excused';

  @override
  String get attendanceMakeupAttended => 'Makeup attended';

  @override
  String attendanceRate(String rate) {
    return 'Attendance rate: $rate%';
  }

  @override
  String get attendanceGradesTitle => 'Grades for the period';

  @override
  String attendanceSubmissions(String total, String graded, String late) {
    return 'Assignments: $total submitted, $graded graded, $late late';
  }

  @override
  String attendanceAverageScore(String percent) {
    return 'Average score: $percent%';
  }

  @override
  String attendanceQuizzes(String attempts, String passed) {
    return 'Quizzes: $attempts attempts, $passed passed';
  }

  @override
  String get attendanceMakeupsTitle => 'Makeups';

  @override
  String get attendanceNoMakeups => 'No makeups.';

  @override
  String get attendanceMakeupStatusBooked => 'Booked';

  @override
  String get attendanceMakeupStatusAttended => 'Attended';

  @override
  String get attendanceMakeupStatusMissed => 'Missed';

  @override
  String get attendanceMakeupStatusCancelled => 'Cancelled';

  @override
  String attendanceMakeupLesson(String topic) {
    return 'Topic: $topic';
  }

  @override
  String attendanceMakeupTarget(String date, String group) {
    return 'Target lesson: $date, $group';
  }

  @override
  String get attendanceCancelMakeup => 'Cancel makeup';

  @override
  String get attendanceMakeupCancelledSuccess => 'Makeup cancelled.';

  @override
  String get attendanceMakeupBookedSuccess =>
      'You are booked for a makeup lesson.';

  @override
  String get attendanceBookNewTitle => 'Book a makeup';

  @override
  String get attendanceSelectMissedLesson => 'Select a missed lesson';

  @override
  String get attendanceNoMissedLessons =>
      'No past lessons available for a makeup.';

  @override
  String get attendanceFindSlots => 'Find available slots';

  @override
  String get attendanceNoMissedAttendance =>
      'No absent or excused mark found for this lesson.';

  @override
  String get attendanceNoSlots => 'No available slots.';

  @override
  String attendanceSlotFreePlaces(String count) {
    return 'Free places: $count';
  }

  @override
  String get attendanceBookSlot => 'Book';

  @override
  String attendanceMissedLesson(String topic, String date) {
    return 'Missed: $topic, $date';
  }

  @override
  String get financeTitle => 'Finance';

  @override
  String get financeWard => 'Ward';

  @override
  String get financeNoWards => 'No confirmed wards.';

  @override
  String get financeEmpty => 'No finance data yet.';

  @override
  String get financeSubscriptions => 'Subscriptions';

  @override
  String financeSubscriptionRemaining(String remaining) {
    return 'Lessons remaining: $remaining';
  }

  @override
  String financeSubscriptionUsed(String used, String total) {
    return 'Used $used of $total';
  }

  @override
  String financeSubscriptionValidUntil(String date) {
    return 'Valid until: $date';
  }

  @override
  String get financeSubscriptionStatusActive => 'Active';

  @override
  String get financeSubscriptionStatusExhausted => 'Exhausted';

  @override
  String get financeSubscriptionStatusExpired => 'Expired';

  @override
  String get financeSubscriptionStatusCancelled => 'Cancelled';

  @override
  String get financeInvoices => 'Invoices';

  @override
  String get financeInvoiceStatusUnpaid => 'Unpaid';

  @override
  String get financeInvoiceStatusPaid => 'Paid';

  @override
  String get financeInvoiceStatusCancelled => 'Cancelled';

  @override
  String get financeInvoiceStatusRefunded => 'Refunded';

  @override
  String financeInvoicePaidPart(String amount) {
    return 'Paid: $amount';
  }

  @override
  String financeInvoiceDue(String date) {
    return 'Due: $date';
  }

  @override
  String financeInvoiceIssued(String date) {
    return 'Issued: $date';
  }

  @override
  String get financeLedger => 'Lesson ledger';

  @override
  String get financeLedgerCharge => 'Lesson charge';

  @override
  String get financeLedgerRefund => 'Refund';

  @override
  String get financeLedgerAdjustment => 'Adjustment';

  @override
  String get financeLedgerTransferOut => 'Transfer';

  @override
  String get reviewsTitle => 'Reviews & ratings';

  @override
  String get reviewsCourse => 'Course';

  @override
  String get reviewsNoCourses => 'No courses to review.';

  @override
  String get reviewsMyReviews => 'My reviews';

  @override
  String get reviewsNoReviews => 'No reviews yet.';

  @override
  String get reviewsRating => 'Rating';

  @override
  String get reviewsText => 'Review text';

  @override
  String get reviewsSend => 'Send review';

  @override
  String get reviewsCreated => 'Review sent for moderation.';

  @override
  String get reviewsStatusPending => 'Pending moderation';

  @override
  String get reviewsStatusApproved => 'Approved';

  @override
  String get reviewsStatusRejected => 'Rejected';

  @override
  String get reviewsTeacherTitle => 'Teacher rating';

  @override
  String get reviewsTeacherId => 'Teacher ID';

  @override
  String get reviewsLoadTeacher => 'Load';

  @override
  String reviewsTeacherAverage(String value) {
    return 'Average rating: $value';
  }

  @override
  String reviewsTeacherCount(String count) {
    return 'Ratings: $count';
  }

  @override
  String reviewsTeacherPublicNotEnough(String count) {
    return 'Public average appears after $count ratings.';
  }

  @override
  String get reviewsComment => 'Comment';

  @override
  String get reviewsSaveRating => 'Save rating';

  @override
  String get reviewsRatingSaved => 'Rating saved.';

  @override
  String get reviewsCommentPending => 'Comment pending moderation';

  @override
  String get reviewsNoTeacherComments => 'No approved comments yet.';

  @override
  String get reviewsTeacherInvalid => 'Enter a valid teacher UUID.';

  @override
  String get notificationsTitle => 'Notifications';

  @override
  String get notificationsEmpty => 'No notifications yet.';

  @override
  String get notificationsTabFeed => 'Feed';

  @override
  String get notificationsTabPreferences => 'Preferences';

  @override
  String get notificationsPreferencesEmpty =>
      'No notification preferences yet.';

  @override
  String get notificationsMandatory =>
      'Mandatory notifications cannot be disabled.';

  @override
  String get notificationsChannelPush => 'Push';

  @override
  String get notificationsChannelEmail => 'Email';

  @override
  String get notificationsChannelTelegram => 'Telegram';

  @override
  String get wardsTitle => 'Wards';

  @override
  String get wardsTitleStudent => 'Family links';

  @override
  String get wardsAddTitle => 'Add a ward';

  @override
  String get wardsEmail => 'Student email';

  @override
  String get wardsRelation => 'Relation';

  @override
  String get wardsRelationParent => 'Parent';

  @override
  String get wardsRelationGuardian => 'Guardian';

  @override
  String get wardsAdd => 'Send request';

  @override
  String get wardsEmpty => 'No links yet.';

  @override
  String get wardsStatusPending => 'Pending confirmation';

  @override
  String get wardsStatusActive => 'Active';

  @override
  String get wardsStatusRevoked => 'Revoked';

  @override
  String get wardsConfirm => 'Confirm';

  @override
  String get wardsRevoke => 'Revoke';

  @override
  String get wardsRequestSent => 'Request sent to the student.';

  @override
  String get wardsConfirmedSuccess => 'Link confirmed.';

  @override
  String get wardsRevokedSuccess => 'Link revoked.';

  @override
  String wardsConfirmedAt(String date) {
    return 'Confirmed $date';
  }

  @override
  String get wardsPendingForYou => 'Requests to confirm';

  @override
  String get wardsMyLinks => 'My links';

  @override
  String get teacherLessonsTitle => 'Lessons & attendance';

  @override
  String get teacherAssignmentsTitle => 'Assignment grading';

  @override
  String get teacherAnalyticsTitle => 'Analytics';

  @override
  String get teacherGroup => 'Group';

  @override
  String get teacherNoGroups => 'No available groups.';

  @override
  String get teacherNoLessons => 'No lessons yet.';

  @override
  String get teacherMarkHeld => 'Mark as held';

  @override
  String get teacherHeldSuccess => 'Lesson marked as held.';

  @override
  String get teacherMeetingLink => 'Online lesson link';

  @override
  String get teacherMeetingLinkHint => 'https://...';

  @override
  String get teacherPublishLink => 'Publish link';

  @override
  String get teacherLinkPublished => 'Link published.';

  @override
  String get teacherAttendance => 'Attendance marks';

  @override
  String get teacherNoStudents => 'No active students in the group.';

  @override
  String get teacherReason => 'Correction reason';

  @override
  String get teacherReasonHint => 'If changing existing marks';

  @override
  String get teacherSaveAttendance => 'Save attendance';

  @override
  String get teacherAttendanceSaved => 'Attendance saved.';

  @override
  String get teacherAssignmentsCreateTitle => 'New assignment';

  @override
  String get teacherAssignmentTitle => 'Title';

  @override
  String get teacherAssignmentDescription => 'Description';

  @override
  String get teacherAssignmentDue => 'Due date';

  @override
  String get teacherAssignmentMaxScore => 'Max score';

  @override
  String get teacherAssignmentAllowLate => 'Allow late submissions';

  @override
  String get teacherAssignmentCreate => 'Create assignment';

  @override
  String get teacherAssignmentCreated => 'Assignment created.';

  @override
  String get teacherAssignmentSubmissions => 'Submissions';

  @override
  String get teacherAssignmentNoSubmissions => 'No submissions yet.';

  @override
  String get teacherSubmissionText => 'Student answer';

  @override
  String get teacherSubmissionFile => 'File';

  @override
  String teacherSubmissionStudent(String id) {
    return 'Student: $id';
  }

  @override
  String get teacherSubmissionLate => 'Submitted late';

  @override
  String get teacherSubmissionGrade => 'Score';

  @override
  String get teacherSubmissionFeedback => 'Feedback';

  @override
  String get teacherSubmissionGradeButton => 'Grade';

  @override
  String get teacherSubmissionGraded => 'Submission graded.';

  @override
  String get teacherSubmissionStatusSubmitted => 'Submitted';

  @override
  String get teacherSubmissionStatusGraded => 'Graded';

  @override
  String get teacherAnalyticsLessons => 'Lessons';

  @override
  String get teacherAnalyticsHours => 'Teaching hours';

  @override
  String get teacherAnalyticsGroups => 'Active groups';

  @override
  String get teacherAnalyticsAttendance => 'Attendance';

  @override
  String get teacherAnalyticsRating => 'Rating';

  @override
  String teacherAnalyticsRatingsCount(String count) {
    return 'Ratings: $count';
  }

  @override
  String get teacherAnalyticsAccruals => 'Accruals';

  @override
  String get teacherAnalyticsNoData => 'No data for the period.';

  @override
  String get errorDeadlinePassed => 'The assignment deadline has passed.';

  @override
  String get errorAlreadyGraded => 'The submission is already graded.';

  @override
  String get errorQuizNotAvailable => 'The quiz is not available now.';

  @override
  String get errorAttemptLimitReached => 'No quiz attempts left.';

  @override
  String get errorAttemptExpired => 'The attempt has expired.';

  @override
  String get errorAttemptAlreadyCompleted =>
      'The attempt is already completed.';

  @override
  String get errorMakeupAlreadyBooked =>
      'A makeup for this absence is already booked.';

  @override
  String get errorMakeupSlotFull => 'The selected lesson is full.';

  @override
  String get errorMakeupTimeConflict =>
      'You already have a lesson at this time.';

  @override
  String get errorMakeupTopicMismatch =>
      'The lesson topic does not match the missed one.';

  @override
  String get errorMakeupCancelTooLate =>
      'The makeup can no longer be cancelled.';

  @override
  String get errorCourseRecordRequired =>
      'You need an enrollment in a course group.';

  @override
  String get errorRatingNotAllowed =>
      'Only the teacher\'s students can rate them.';

  @override
  String get errorSelfRatingForbidden => 'You cannot rate yourself.';

  @override
  String get errorBranchClosed => 'The branch is closed.';

  @override
  String get errorPlanOrderViolation => 'Course topic order is violated.';
}
