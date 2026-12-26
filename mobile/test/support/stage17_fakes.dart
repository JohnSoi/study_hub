/// Двойники репозиториев для widget-тестов этапа 17.
library;

import 'dart:async';

import 'package:studyhub_api/studyhub_api.dart' as generated;
import 'package:studyhub_mobile/core/api/analytics_repository.dart';
import 'package:studyhub_mobile/core/api/app_models.dart';
import 'package:studyhub_mobile/core/api/app_services.dart';
import 'package:studyhub_mobile/core/api/attendance_repository.dart';
import 'package:studyhub_mobile/core/api/billing_repository.dart';
import 'package:studyhub_mobile/core/api/feedback_repository.dart';
import 'package:studyhub_mobile/core/api/groups_repository.dart';
import 'package:studyhub_mobile/core/api/guardians_repository.dart';
import 'package:studyhub_mobile/core/api/learning_repository.dart';
import 'package:studyhub_mobile/core/api/notifications_repository.dart';
import 'package:studyhub_mobile/core/api/schedule_repository.dart';
import 'package:studyhub_mobile/core/push/push_notification_service.dart';
import 'package:studyhub_mobile/core/storage/offline_cache.dart';

import 'fakes.dart';
import 'stage17_models.dart';

export 'stage17_models.dart';

/// Двойник [ScheduleRepository].
class FakeScheduleRepository implements ScheduleRepository {
  CachedResult<List<generated.CalendarEventResponse>> calendarResult =
      const CachedResult<List<generated.CalendarEventResponse>>(
          data: <generated.CalendarEventResponse>[]);
  Map<String, List<generated.LessonResponse>> lessonsByGroup =
      <String, List<generated.LessonResponse>>{};
  List<String> markedHeldLessonIds = <String>[];
  List<Map<String, String>> publishedLinks = <Map<String, String>>[];

  @override
  Future<CachedResult<List<generated.CalendarEventResponse>>> getCalendar({
    required String cacheScope,
    required generated.Date from,
    required generated.Date to,
    String? tz,
  }) async {
    return calendarResult;
  }

  @override
  Future<List<generated.LessonResponse>> getGroupLessons(String groupId) async {
    return lessonsByGroup[groupId] ?? <generated.LessonResponse>[];
  }

  @override
  Future<generated.LessonResponse> markLessonHeld(String lessonId) async {
    markedHeldLessonIds.add(lessonId);

    return testLesson(id: lessonId, status: generated.LessonStatus.held);
  }

  @override
  Future<generated.LessonResponse> publishMeetingLink({
    required String lessonId,
    required String meetingUrl,
  }) async {
    publishedLinks
        .add(<String, String>{'lesson_id': lessonId, 'url': meetingUrl});

    return testLesson(id: lessonId, meetingUrl: meetingUrl);
  }

  @override
  dynamic noSuchMethod(Invocation invocation) => super.noSuchMethod(invocation);
}

/// Двойник [LearningRepository].
class FakeLearningRepository implements LearningRepository {
  Map<String, List<generated.MaterialResponse>> materialsByGroup =
      <String, List<generated.MaterialResponse>>{};
  Map<String, List<generated.AssignmentResponse>> assignmentsByGroup =
      <String, List<generated.AssignmentResponse>>{};
  Map<String, CachedResult<List<generated.AssignmentResponse>>>
      assignmentResults =
      <String, CachedResult<List<generated.AssignmentResponse>>>{};
  Map<String, CachedResult<generated.SubmissionResponse?>> ownSubmissions =
      <String, CachedResult<generated.SubmissionResponse?>>{};
  Map<String, List<generated.QuizResponse>> quizzesByGroup =
      <String, List<generated.QuizResponse>>{};
  Map<String, List<generated.SubmissionResponse>> submissionsByAssignment =
      <String, List<generated.SubmissionResponse>>{};
  generated.QuizAttemptStartResponse? quizAttempt;
  generated.QuizAttemptResultResponse? quizResult;
  List<Map<String, String?>> submittedAssignments = <Map<String, String?>>[];
  List<Map<String, Object?>> createdAssignments = <Map<String, Object?>>[];
  List<Map<String, Object?>> gradedSubmissions = <Map<String, Object?>>[];
  List<Map<String, dynamic>> submittedQuizAnswers = <Map<String, dynamic>>[];

  @override
  Future<List<generated.MaterialResponse>> getGroupMaterials(
      String groupId) async {
    return materialsByGroup[groupId] ?? <generated.MaterialResponse>[];
  }

  @override
  Future<List<int>> downloadMaterial(String materialId) async => <int>[1, 2, 3];

  @override
  Future<CachedResult<List<generated.AssignmentResponse>>> getGroupAssignments({
    required String cacheScope,
    required String groupId,
  }) async {
    return assignmentResults[groupId] ??
        CachedResult<List<generated.AssignmentResponse>>(
          data: assignmentsByGroup[groupId] ?? <generated.AssignmentResponse>[],
        );
  }

  @override
  Future<CachedResult<generated.SubmissionResponse?>> getOwnSubmission({
    required String cacheScope,
    required String assignmentId,
  }) async {
    return ownSubmissions[assignmentId] ??
        const CachedResult<generated.SubmissionResponse?>(data: null);
  }

  @override
  Future<generated.SubmissionResponse> submitAssignment({
    required String assignmentId,
    String? textAnswer,
    String? filename,
    List<int>? fileBytes,
  }) async {
    submittedAssignments.add(<String, String?>{
      'assignment_id': assignmentId,
      'text_answer': textAnswer,
      'filename': filename,
    });

    return testSubmission(
      assignmentId: assignmentId,
      textAnswer: textAnswer,
      originalFilename: filename,
      status: generated.SubmissionStatus.submitted,
    );
  }

  @override
  Future<List<generated.SubmissionResponse>> getAssignmentSubmissions(
      String assignmentId) async {
    return submissionsByAssignment[assignmentId] ??
        <generated.SubmissionResponse>[];
  }

  @override
  Future<List<int>> downloadSubmissionFile(String submissionId) async =>
      <int>[1, 2];

  @override
  Future<generated.SubmissionResponse> gradeSubmission({
    required String submissionId,
    required int score,
    String? feedback,
  }) async {
    gradedSubmissions.add(<String, Object?>{
      'submission_id': submissionId,
      'score': score,
      'feedback': feedback,
    });

    return testSubmission(
      id: submissionId,
      status: generated.SubmissionStatus.graded,
      score: score,
      feedback: feedback,
    );
  }

  @override
  Future<generated.AssignmentResponse> createAssignment({
    required String groupId,
    required String title,
    String? description,
    required DateTime dueAt,
    required int maxScore,
    required bool allowLate,
  }) async {
    createdAssignments.add(<String, Object?>{
      'group_id': groupId,
      'title': title,
      'description': description,
      'max_score': maxScore,
      'allow_late': allowLate,
    });

    return testAssignment(
      id: 'assignment-created',
      groupId: groupId,
      title: title,
      description: description,
      dueAt: dueAt,
      maxScore: maxScore,
      allowLate: allowLate,
    );
  }

  @override
  Future<List<generated.QuizResponse>> getGroupQuizzes(String groupId) async {
    return quizzesByGroup[groupId] ?? <generated.QuizResponse>[];
  }

  @override
  Future<generated.QuizDetailResponse> getQuizDetail(String quizId) async {
    throw UnimplementedError();
  }

  @override
  Future<generated.QuizAttemptStartResponse> startQuizAttempt(
      String quizId) async {
    return quizAttempt ?? testQuizAttempt(quizId: quizId);
  }

  @override
  Future<generated.QuizAttemptResultResponse> submitQuizAttempt({
    required String attemptId,
    required Map<String, dynamic> answers,
  }) async {
    submittedQuizAnswers.add(answers);

    return quizResult ?? testQuizResult(id: attemptId);
  }

  @override
  dynamic noSuchMethod(Invocation invocation) => super.noSuchMethod(invocation);
}

/// Двойник [AttendanceRepository].
class FakeAttendanceRepository implements AttendanceRepository {
  Map<String, List<generated.AttendanceResponse>> attendanceByLesson =
      <String, List<generated.AttendanceResponse>>{};
  List<generated.MakeupResponse> makeups = <generated.MakeupResponse>[];
  List<generated.MakeupAvailableSlotResponse> slots =
      <generated.MakeupAvailableSlotResponse>[];
  List<List<AttendanceMarkDraft>> savedMarks = <List<AttendanceMarkDraft>>[];
  List<Map<String, String>> createdMakeups = <Map<String, String>>[];
  List<String> cancelledMakeupIds = <String>[];

  @override
  Future<List<generated.AttendanceResponse>> getLessonAttendance(
      String lessonId) async {
    return attendanceByLesson[lessonId] ?? <generated.AttendanceResponse>[];
  }

  @override
  Future<List<generated.MakeupResponse>> getMakeups() async => makeups;

  @override
  Future<List<generated.MakeupAvailableSlotResponse>> getAvailableSlots(
          String attendanceId) async =>
      slots;

  @override
  Future<generated.MakeupResponse> createMakeup({
    required String attendanceId,
    required String targetLessonId,
  }) async {
    createdMakeups.add(<String, String>{
      'attendance_id': attendanceId,
      'target_lesson_id': targetLessonId
    });

    return testMakeup();
  }

  @override
  Future<generated.MakeupResponse> cancelMakeup(String bookingId) async {
    cancelledMakeupIds.add(bookingId);

    return testMakeup(id: bookingId, status: generated.MakeupStatus.cancelled);
  }

  @override
  Future<List<generated.AttendanceResponse>> saveLessonAttendance({
    required String lessonId,
    required List<AttendanceMarkDraft> marks,
    required String idempotencyKey,
    String? reason,
  }) async {
    savedMarks.add(marks);

    return marks
        .map(
          (AttendanceMarkDraft mark) => testAttendance(
            id: 'attendance-${mark.studentId}',
            lessonId: lessonId,
            studentId: mark.studentId,
          ),
        )
        .toList();
  }

  @override
  dynamic noSuchMethod(Invocation invocation) => super.noSuchMethod(invocation);
}

/// Двойник [BillingRepository].
class FakeBillingRepository implements BillingRepository {
  List<generated.SubscriptionResponse> subscriptions =
      <generated.SubscriptionResponse>[];
  List<generated.InvoiceResponse> invoices = <generated.InvoiceResponse>[];
  List<generated.LedgerEntryResponse> ledger =
      <generated.LedgerEntryResponse>[];

  @override
  Future<List<generated.InvoiceResponse>> getInvoices(
          {String? studentId}) async =>
      invoices;

  @override
  Future<List<generated.SubscriptionResponse>> getStudentSubscriptions(
          String studentId) async =>
      subscriptions;

  @override
  Future<List<generated.LedgerEntryResponse>> getStudentLedger(
          String studentId) async =>
      ledger;

  @override
  dynamic noSuchMethod(Invocation invocation) => super.noSuchMethod(invocation);
}

/// Двойник [FeedbackRepository].
class FakeFeedbackRepository implements FeedbackRepository {
  List<generated.ReviewResponse> reviews = <generated.ReviewResponse>[];
  generated.TeacherRatingSummaryResponse summary = testTeacherSummary();
  generated.TeacherRatingResponse? ownRating;
  List<Map<String, Object?>> createdReviews = <Map<String, Object?>>[];
  List<Map<String, Object?>> savedRatings = <Map<String, Object?>>[];

  @override
  Future<List<generated.ReviewResponse>> getCourseReviews(
          String courseId) async =>
      reviews;

  @override
  Future<generated.ReviewResponse> createCourseReview({
    required String courseId,
    required int rating,
    required String text,
  }) async {
    createdReviews.add(<String, Object?>{
      'course_id': courseId,
      'rating': rating,
      'text': text
    });

    return testReview(courseId: courseId, rating: rating, text: text);
  }

  @override
  Future<generated.TeacherRatingResponse?> getOwnTeacherRating(
          String teacherId) async =>
      ownRating;

  @override
  Future<generated.TeacherRatingSummaryResponse> getTeacherRatingSummary(
          String teacherId) async =>
      summary;

  @override
  Future<generated.TeacherRatingResponse> upsertTeacherRating({
    required String teacherId,
    required int rating,
    String? comment,
  }) async {
    savedRatings.add(<String, Object?>{
      'teacher_id': teacherId,
      'rating': rating,
      'comment': comment
    });

    return testTeacherRating(
        teacherId: teacherId, rating: rating, comment: comment);
  }

  @override
  dynamic noSuchMethod(Invocation invocation) => super.noSuchMethod(invocation);
}

/// Двойник [NotificationsRepository].
class FakeNotificationsRepository implements NotificationsRepository {
  List<generated.NotificationResponse> notifications =
      <generated.NotificationResponse>[];
  List<generated.NotificationPreferenceResponse> preferences =
      <generated.NotificationPreferenceResponse>[];
  List<Map<String, Object?>> updatedPreferences = <Map<String, Object?>>[];

  @override
  Future<List<generated.NotificationResponse>> getNotifications(
          {int limit = 50}) async =>
      notifications;

  @override
  Future<List<generated.NotificationPreferenceResponse>>
      getPreferences() async => preferences;

  @override
  Future<List<generated.NotificationPreferenceResponse>> updatePreference({
    required String eventType,
    required String channel,
    required bool enabled,
  }) async {
    updatedPreferences.add(<String, Object?>{
      'event_type': eventType,
      'channel': channel,
      'enabled': enabled,
    });
    preferences = preferences
        .map(
          (generated.NotificationPreferenceResponse item) => item.eventType ==
                      eventType &&
                  item.channel.name ==
                      (channel == 'push'
                          ? 'push'
                          : channel == 'email'
                              ? 'email'
                              : 'telegram')
              ? generated.NotificationPreferenceResponse(
                  (generated.NotificationPreferenceResponseBuilder builder) =>
                      builder
                        ..eventType = item.eventType
                        ..channel = item.channel
                        ..enabled = enabled,
                )
              : item,
        )
        .toList();

    return preferences;
  }

  @override
  dynamic noSuchMethod(Invocation invocation) => super.noSuchMethod(invocation);
}

/// Двойник [GuardiansRepository].
class FakeGuardiansRepository implements GuardiansRepository {
  List<generated.GuardianLinkResponse> links =
      <generated.GuardianLinkResponse>[];
  List<Map<String, String>> createdLinks = <Map<String, String>>[];
  List<String> confirmedLinkIds = <String>[];
  List<String> revokedLinkIds = <String>[];

  @override
  Future<List<generated.GuardianLinkResponse>> getLinks() async => links;

  @override
  Future<generated.GuardianLinkResponse> createLink({
    required String studentEmail,
    String relation = 'parent',
  }) async {
    createdLinks
        .add(<String, String>{'email': studentEmail, 'relation': relation});

    return testGuardianLink(
        id: 'link-created',
        studentFullName: 'New Student',
        status: generated.GuardianLinkStatus.pending);
  }

  @override
  Future<generated.GuardianLinkResponse> confirmLink(String linkId) async {
    confirmedLinkIds.add(linkId);

    return testGuardianLink(id: linkId);
  }

  @override
  Future<void> revokeLink(String linkId) async {
    revokedLinkIds.add(linkId);
  }

  @override
  dynamic noSuchMethod(Invocation invocation) => super.noSuchMethod(invocation);
}

/// Двойник [GroupsRepository].
class FakeGroupsRepository implements GroupsRepository {
  List<generated.GroupResponse> groups = <generated.GroupResponse>[];
  Map<String, List<generated.GroupStudentResponse>> studentsByGroup =
      <String, List<generated.GroupStudentResponse>>{};

  @override
  Future<List<generated.GroupResponse>> getGroups() async => groups;

  @override
  Future<generated.GroupResponse> getGroup(String groupId) async =>
      groups.firstWhere((generated.GroupResponse group) => group.id == groupId);

  @override
  Future<List<generated.GroupStudentResponse>> getGroupStudents(
      String groupId) async {
    return studentsByGroup[groupId] ?? <generated.GroupStudentResponse>[];
  }

  @override
  dynamic noSuchMethod(Invocation invocation) => super.noSuchMethod(invocation);
}

/// Двойник [AnalyticsRepository].
class FakeAnalyticsRepository implements AnalyticsRepository {
  CachedResult<generated.StudentAnalyticsResponse> studentResult =
      CachedResult<generated.StudentAnalyticsResponse>(
          data: testStudentAnalytics());
  CachedResult<generated.TeacherAnalyticsResponse> teacherResult =
      CachedResult<generated.TeacherAnalyticsResponse>(
          data: testTeacherAnalytics());

  @override
  Future<CachedResult<generated.StudentAnalyticsResponse>> getStudentAnalytics({
    required String studentId,
    required generated.Date from,
    required generated.Date to,
    String? tz,
  }) async {
    return studentResult;
  }

  @override
  Future<CachedResult<generated.TeacherAnalyticsResponse>> getTeacherAnalytics({
    required String teacherId,
    required generated.Date from,
    required generated.Date to,
    String? tz,
  }) async {
    return teacherResult;
  }

  @override
  dynamic noSuchMethod(Invocation invocation) => super.noSuchMethod(invocation);
}

/// Тестовый источник push-переходов.
class TestPushNotificationService implements PushNotificationService {
  /// Контроллер потока push-уведомлений.
  final StreamController<PushNotificationPayload> controller =
      StreamController<PushNotificationPayload>.broadcast();

  /// Начальное уведомление при запуске.
  PushNotificationPayload? initialPayload;

  @override
  Stream<PushNotificationPayload> get onNotification => controller.stream;

  @override
  Future<PushNotificationPayload?> getInitialNotification() async =>
      initialPayload;
}

/// Создаёт [AppServices] с тестовыми репозиториями.
class Stage17Services {
  /// Создаёт набор двойников репозиториев.
  Stage17Services()
      : schedule = FakeScheduleRepository(),
        learning = FakeLearningRepository(),
        attendance = FakeAttendanceRepository(),
        billing = FakeBillingRepository(),
        feedback = FakeFeedbackRepository(),
        notifications = FakeNotificationsRepository(),
        guardians = FakeGuardiansRepository(),
        groups = FakeGroupsRepository(),
        analytics = FakeAnalyticsRepository();

  /// Двойник расписания.
  final FakeScheduleRepository schedule;

  /// Двойник учебного контента.
  final FakeLearningRepository learning;

  /// Двойник посещаемости.
  final FakeAttendanceRepository attendance;

  /// Двойник финансов.
  final FakeBillingRepository billing;

  /// Двойник отзывов.
  final FakeFeedbackRepository feedback;

  /// Двойник уведомлений.
  final FakeNotificationsRepository notifications;

  /// Двойник связей с подопечными.
  final FakeGuardiansRepository guardians;

  /// Двойник групп.
  final FakeGroupsRepository groups;

  /// Двойник аналитики.
  final FakeAnalyticsRepository analytics;

  /// Возвращает [AppServices] с этими двойниками.
  AppServices toAppServices() {
    return AppServices(
      cache: OfflineCache(storage: InMemoryKeyValueStorage()),
      schedule: schedule,
      learning: learning,
      attendance: attendance,
      billing: billing,
      feedback: feedback,
      notifications: notifications,
      guardians: guardians,
      groups: groups,
      analytics: analytics,
    );
  }
}
