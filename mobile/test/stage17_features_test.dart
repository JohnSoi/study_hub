/// Widget-тесты функций студента, родителя и преподавателя (этап 17).
library;

import 'package:flutter_test/flutter_test.dart';
import 'package:intl/date_symbol_data_local.dart';
import 'package:material_ui/material_ui.dart';
import 'package:studyhub_api/studyhub_api.dart' as generated;
import 'package:studyhub_mobile/app/app.dart';
import 'package:studyhub_mobile/core/api/api_client.dart';
import 'package:studyhub_mobile/core/api/app_models.dart';
import 'package:studyhub_mobile/core/consts.dart';
import 'package:studyhub_mobile/core/push/push_notification_service.dart';
import 'package:studyhub_mobile/core/push/push_route_resolver.dart';
import 'package:studyhub_mobile/core/session/auth_session.dart';
import 'package:studyhub_mobile/core/settings/app_settings.dart';
import 'package:studyhub_mobile/core/ui/formatters.dart';
import 'package:studyhub_mobile/l10n/app_localizations.dart';

import 'support/fakes.dart';
import 'support/stage17_fakes.dart';

class _FeatureHarness {
  _FeatureHarness({
    required this.session,
    required this.settings,
    required this.stage,
    required this.repository,
    required this.storage,
  });

  final AuthSession session;
  final AppSettings settings;
  final Stage17Services stage;
  final FakeAuthRepository repository;
  final InMemoryKeyValueStorage storage;
}

Future<_FeatureHarness> _pumpFeatureApp(
  WidgetTester tester, {
  required String role,
  void Function(Stage17Services stage)? configure,
  PushNotificationService? pushService,
}) async {
  tester.view.physicalSize = const Size(1000, 1800);
  tester.view.devicePixelRatio = 1.0;
  addTearDown(() {
    tester.view.resetPhysicalSize();
    tester.view.resetDevicePixelRatio();
  });

  final Stage17Services stage = Stage17Services();
  configure?.call(stage);

  final Map<String, String> initialStorage = <String, String>{
    refreshTokenStorageKey: 'refresh-token',
    deviceIdStorageKey: 'device-1',
  };
  final InMemoryKeyValueStorage storage =
      InMemoryKeyValueStorage(initialStorage);
  final FakeAuthRepository repository = FakeAuthRepository();
  repository.user = AppUser(
    id: role == 'teacher'
        ? 'teacher-1'
        : role == 'parent'
            ? 'parent-1'
            : 'student-1',
    email: '$role@example.com',
    role: role,
    fullName: 'Test $role',
    locale: 'ru',
  );
  final ApiClient apiClient = ApiClient(baseUrl: 'http://test.local');
  final AppSettings settings = AppSettings(storage: storage);
  await settings.load();
  final AuthSession session = AuthSession(
    repository: repository,
    apiClient: apiClient,
    storage: storage,
    pushTokenProvider: FakePushTokenProvider(),
    onLocalDataCleanup: stage.toAppServices().cache.clearAll,
  );
  await session.initialize();

  await tester.pumpWidget(
    StudyHubApp(
      session: session,
      settings: settings,
      services: stage.toAppServices(),
      pushService: pushService ?? const NoopPushNotificationService(),
    ),
  );
  await tester.pumpAndSettle();

  return _FeatureHarness(
    session: session,
    settings: settings,
    stage: stage,
    repository: repository,
    storage: storage,
  );
}

Future<void> _openTile(WidgetTester tester, String route) async {
  final Finder tile = find.byKey(Key('home-tile-$route'));

  await tester.scrollUntilVisible(tile, 150,
      scrollable: find.byType(Scrollable).first);
  await tester.tap(tile);
  await tester.pumpAndSettle();
}

void main() {
  setUpAll(() async {
    await initializeDateFormatting();
  });

  final AppLocalizations ru = lookupAppLocalizations(const Locale('ru'));

  group('resolvePushRoute', () {
    test('студент и родитель получают экраны своих разделов', () {
      expect(
        resolvePushRoute(
          payload: const PushNotificationPayload(
              type: 'assignment.graded', entityId: 'a-1'),
          role: 'student',
        ),
        '/learning?tab=assignments&assignmentId=a-1',
      );
      expect(
        resolvePushRoute(
          payload: const PushNotificationPayload(
              type: 'quiz.published', entityId: 'q-1'),
          role: 'parent',
        ),
        '/learning?tab=quizzes&quizId=q-1',
      );
      expect(
        resolvePushRoute(
          payload: const PushNotificationPayload(
              type: 'invoice.issued', entityId: 'i-1'),
          role: 'student',
        ),
        '/finance',
      );
      expect(
        resolvePushRoute(
          payload: const PushNotificationPayload(
              type: 'lesson.reminder', entityId: 'l-1'),
          role: 'student',
        ),
        '/schedule?lessonId=l-1',
      );
      expect(
        resolvePushRoute(
          payload: const PushNotificationPayload(type: 'guardian.request'),
          role: 'parent',
        ),
        '/wards',
      );
    });

    test('преподаватель получает занятия и проверку заданий', () {
      expect(
        resolvePushRoute(
          payload: const PushNotificationPayload(
              type: 'lesson.rescheduled', entityId: 'l-1'),
          role: 'teacher',
        ),
        '/teacher/lessons?lessonId=l-1',
      );
      expect(
        resolvePushRoute(
          payload: const PushNotificationPayload(
              type: 'assignment.graded', entityId: 'a-1'),
          role: 'teacher',
        ),
        '/teacher/assignments?assignmentId=a-1',
      );
      expect(
        resolvePushRoute(
          payload: const PushNotificationPayload(
              type: 'branch.closing_blocked', entityId: 'b-1'),
          role: 'teacher',
        ),
        '/notifications',
      );
    });
  });

  testWidgets('студент видит расписание, офлайн-баннер и посещаемость занятия',
      (WidgetTester tester) async {
    final _FeatureHarness harness = await _pumpFeatureApp(
      tester,
      role: 'student',
      configure: (Stage17Services stage) {
        stage.schedule.calendarResult =
            CachedResult<List<generated.CalendarEventResponse>>(
          data: <generated.CalendarEventResponse>[
            testCalendarEvent(
              id: 'lesson-1',
              meetingUrl: 'https://meet.example.com/lesson-1',
            ),
          ],
          fromCache: true,
        );
        stage.attendance.attendanceByLesson['lesson-1'] =
            <generated.AttendanceResponse>[
          testAttendance(status: generated.AttendanceStatus.present),
        ];
      },
    );

    expect(find.byKey(const Key('home-tile-/schedule')), findsOneWidget);
    await _openTile(tester, '/schedule');

    expect(find.byKey(const Key('offline-banner')), findsOneWidget);
    expect(find.text('Algebra — Group A'), findsOneWidget);
    expect(find.text('Fractions'), findsOneWidget);
    expect(find.text(ru.scheduleOpenMeeting), findsOneWidget);

    await tester.tap(find.byKey(const Key('schedule-event-lesson-1')));
    await tester.pumpAndSettle();

    expect(find.text(ru.scheduleLessonDetails), findsOneWidget);
    expect(find.text(ru.attendancePresent), findsOneWidget);
    expect(harness.stage.schedule.calendarResult.fromCache, isTrue);
  });

  testWidgets('студент проходит вкладки обучения, сдаёт задание и тест',
      (WidgetTester tester) async {
    final _FeatureHarness harness = await _pumpFeatureApp(
      tester,
      role: 'student',
      configure: (Stage17Services stage) {
        stage.schedule.calendarResult =
            CachedResult<List<generated.CalendarEventResponse>>(
          data: <generated.CalendarEventResponse>[testCalendarEvent()],
        );
        stage.schedule.lessonsByGroup['group-1'] = <generated.LessonResponse>[
          testLesson(
            id: 'lesson-1',
            planItemId: 'plan-1',
            planItemTitle: 'Fractions',
            planItemPosition: 1,
            status: generated.LessonStatus.held,
          ),
          testLesson(
            id: 'lesson-2',
            planItemId: 'plan-2',
            planItemTitle: 'Decimals',
            planItemPosition: 2,
          ),
        ];
        stage.learning.materialsByGroup['group-1'] =
            <generated.MaterialResponse>[
          testMaterial(title: 'Fractions guide', content: 'Read the rules'),
        ];
        stage.learning.assignmentsByGroup['group-1'] =
            <generated.AssignmentResponse>[
          testAssignment(id: 'assignment-1', title: 'Homework 1'),
        ];
        stage.learning.quizzesByGroup['group-1'] = <generated.QuizResponse>[
          testQuiz(id: 'quiz-1', title: 'Quiz 1'),
        ];
        stage.learning.quizAttempt = testQuizAttempt(
          questions: <generated.QuizStudentQuestionResponse>[
            testQuizQuestion()
          ],
        );
        stage.learning.quizResult = testQuizResult();
      },
    );

    await _openTile(tester, '/learning');

    expect(find.text(ru.learningProgress('1', '2')), findsOneWidget);
    expect(find.text('1. Fractions'), findsOneWidget);
    expect(find.text('2. Decimals'), findsOneWidget);

    await tester.tap(find.text(ru.learningTabMaterials));
    await tester.pumpAndSettle();
    expect(find.text('Fractions guide'), findsOneWidget);
    expect(find.text('Read the rules'), findsOneWidget);

    await tester.tap(find.text(ru.learningTabAssignments));
    await tester.pumpAndSettle();
    await tester.enterText(
        find.byKey(const Key('assignment-answer-assignment-1')), 'My solution');
    await tester
        .ensureVisible(find.byKey(const Key('assignment-submit-assignment-1')));
    await tester.tap(find.byKey(const Key('assignment-submit-assignment-1')));
    await tester.pumpAndSettle();

    expect(harness.stage.learning.submittedAssignments, hasLength(1));
    expect(harness.stage.learning.submittedAssignments.single['assignment_id'],
        'assignment-1');
    expect(harness.stage.learning.submittedAssignments.single['text_answer'],
        'My solution');
    expect(find.text(ru.learningAssignmentSubmitted), findsOneWidget);

    await tester.tap(find.text(ru.learningTabQuizzes));
    await tester.pumpAndSettle();
    await tester.tap(find.byKey(const Key('quiz-start-quiz-1')));
    await tester.pumpAndSettle();
    expect(find.text('What is 1/2?'), findsOneWidget);
    await tester.tap(find.text('0.5'));
    await tester.pumpAndSettle();
    await tester.ensureVisible(find.byKey(const Key('quiz-submit')));
    await tester.tap(find.byKey(const Key('quiz-submit')));
    await tester.pumpAndSettle();

    expect(harness.stage.learning.submittedQuizAnswers, hasLength(1));
    expect(harness.stage.learning.submittedQuizAnswers.single['question-1'],
        '0.5');
    expect(find.text(ru.learningQuizResult('100', ru.learningQuizPassed)),
        findsOneWidget);
  });

  testWidgets('push-уведомление об оценке открывает нужное задание',
      (WidgetTester tester) async {
    final TestPushNotificationService pushService =
        TestPushNotificationService();

    await _pumpFeatureApp(
      tester,
      role: 'student',
      pushService: pushService,
      configure: (Stage17Services stage) {
        stage.schedule.calendarResult =
            CachedResult<List<generated.CalendarEventResponse>>(
          data: <generated.CalendarEventResponse>[testCalendarEvent()],
        );
        stage.learning.assignmentsByGroup['group-1'] =
            <generated.AssignmentResponse>[
          testAssignment(id: 'assignment-push', title: 'Push Homework'),
        ];
      },
    );

    expect(find.byKey(Key('home-tile-/schedule')), findsOneWidget);
    pushService.controller.add(
      const PushNotificationPayload(
          type: 'assignment.graded', entityId: 'assignment-push'),
    );
    await tester.pumpAndSettle();

    expect(find.text(ru.learningTitle), findsOneWidget);
    expect(find.byKey(const Key('assignment-card-assignment-push')),
        findsOneWidget);
    expect(find.text('Push Homework'), findsOneWidget);
    await pushService.controller.close();
  });

  testWidgets('родитель видит финансы подопечного',
      (WidgetTester tester) async {
    await _pumpFeatureApp(
      tester,
      role: 'parent',
      configure: (Stage17Services stage) {
        stage.guardians.links = <generated.GuardianLinkResponse>[
          testGuardianLink(
              studentId: 'student-1', studentFullName: 'Student One'),
        ];
        stage.billing.subscriptions = <generated.SubscriptionResponse>[
          testSubscription(studentId: 'student-1'),
        ];
        stage.billing.invoices = <generated.InvoiceResponse>[
          testInvoice(studentId: 'student-1'),
        ];
        stage.billing.ledger = <generated.LedgerEntryResponse>[
          testLedgerEntry()
        ];
      },
    );

    expect(find.byKey(const Key('home-tile-/wards')), findsOneWidget);
    await _openTile(tester, '/finance');

    expect(find.byKey(const Key('finance-ward-selector')), findsOneWidget);
    expect(find.text(ru.financeSubscriptionRemaining('5')), findsOneWidget);
    expect(find.text(ru.financeSubscriptionStatusActive), findsOneWidget);
    expect(find.text(ru.financeInvoiceStatusUnpaid), findsOneWidget);
    expect(find.text(ru.financeLedgerCharge), findsOneWidget);
  });

  testWidgets(
      'родитель видит посещаемость и записывает подопечного на отработку',
      (WidgetTester tester) async {
    final _FeatureHarness harness = await _pumpFeatureApp(
      tester,
      role: 'parent',
      configure: (Stage17Services stage) {
        stage.guardians.links = <generated.GuardianLinkResponse>[
          testGuardianLink(
              studentId: 'student-1', studentFullName: 'Student One'),
        ];
        stage.analytics.studentResult =
            CachedResult<generated.StudentAnalyticsResponse>(
          data: testStudentAnalytics(studentId: 'student-1'),
          fromCache: true,
        );
        stage.attendance.attendanceByLesson['lesson-past'] =
            <generated.AttendanceResponse>[
          testAttendance(
            id: 'attendance-missed',
            lessonId: 'lesson-past',
            studentId: 'student-1',
            status: generated.AttendanceStatus.absent,
          ),
        ];
        stage.attendance.slots = <generated.MakeupAvailableSlotResponse>[
          testMakeupSlot()
        ];
        stage.schedule.calendarResult =
            CachedResult<List<generated.CalendarEventResponse>>(
          data: <generated.CalendarEventResponse>[
            testCalendarEvent(
              id: 'lesson-past',
              status: generated.LessonStatus.held,
              startsAt: DateTime.now().subtract(const Duration(days: 2)),
            ),
          ],
        );
      },
    );

    await _openTile(tester, '/attendance');

    expect(find.byKey(const Key('offline-banner')), findsOneWidget);
    expect(find.text(ru.attendanceTotal('10')), findsOneWidget);
    expect(find.text(ru.attendanceRate('70')), findsOneWidget);
    expect(find.text(ru.attendanceSubmissions('4', '3', '1')), findsOneWidget);

    await tester.tap(find.byKey(const Key('attendance-lesson-selector')));
    await tester.pumpAndSettle();
    await tester.tap(find.textContaining('Fractions').last);
    await tester.pumpAndSettle();
    final DropdownButton<String> lessonDropdown =
        tester.widget(find.byKey(const Key('attendance-lesson-selector')));
    expect(lessonDropdown.value, 'lesson-past');
    await tester.tap(find.byKey(const Key('attendance-find-slots')));
    await tester.pumpAndSettle();

    expect(find.text(ru.attendanceNoMissedAttendance), findsNothing);
    expect(find.text(ru.attendanceNoSlots), findsNothing);
    expect(find.text('Algebra — Group B'), findsOneWidget);
    await tester.ensureVisible(find.byKey(const Key('makeup-book-slot-1')));
    await tester.tap(find.byKey(const Key('makeup-book-slot-1')));
    await tester.pumpAndSettle();

    expect(harness.stage.attendance.createdMakeups, hasLength(1));
    expect(harness.stage.attendance.createdMakeups.single['attendance_id'],
        'attendance-missed');
    expect(harness.stage.attendance.createdMakeups.single['target_lesson_id'],
        'slot-1');
    expect(find.text(ru.attendanceMakeupBookedSuccess), findsOneWidget);
  });

  testWidgets('родитель создаёт и отзывает связь с подопечным',
      (WidgetTester tester) async {
    final _FeatureHarness harness = await _pumpFeatureApp(
      tester,
      role: 'parent',
      configure: (Stage17Services stage) {
        stage.guardians.links = <generated.GuardianLinkResponse>[
          testGuardianLink(
              id: 'link-active',
              studentId: 'student-1',
              studentFullName: 'Student One'),
        ];
      },
    );

    await _openTile(tester, '/wards');
    expect(find.text(ru.wardsAddTitle), findsOneWidget);

    await tester.enterText(
        find.byKey(const Key('wards-email')), 'new@example.com');
    await tester.ensureVisible(find.byKey(const Key('wards-add')));
    await tester.tap(find.byKey(const Key('wards-add')));
    await tester.pumpAndSettle();

    expect(harness.stage.guardians.createdLinks, hasLength(1));
    expect(harness.stage.guardians.createdLinks.single['email'],
        'new@example.com');
    expect(find.text(ru.wardsRequestSent), findsOneWidget);

    await tester
        .ensureVisible(find.byKey(const Key('wards-revoke-link-active')));
    await tester.tap(find.byKey(const Key('wards-revoke-link-active')));
    await tester.pumpAndSettle();
    expect(harness.stage.guardians.revokedLinkIds, <String>['link-active']);
  });

  testWidgets(
      'преподаватель отмечает занятие проведённым и сохраняет посещаемость',
      (WidgetTester tester) async {
    final _FeatureHarness harness = await _pumpFeatureApp(
      tester,
      role: 'teacher',
      configure: (Stage17Services stage) {
        stage.groups.groups = <generated.GroupResponse>[testGroup()];
        stage.groups.studentsByGroup['group-1'] =
            <generated.GroupStudentResponse>[
          testGroupStudent(studentId: 'student-1'),
        ];
        stage.schedule.lessonsByGroup['group-1'] = <generated.LessonResponse>[
          testLesson(
              id: 'lesson-teach',
              planItemTitle: 'Fractions',
              status: generated.LessonStatus.planned),
        ];
      },
    );

    expect(find.byKey(const Key('home-tile-/teacher/lessons')), findsOneWidget);
    await _openTile(tester, '/teacher/lessons');
    expect(find.text('Fractions'), findsOneWidget);

    await tester.tap(find.byKey(const Key('teacher-mark-held-lesson-teach')));
    await tester.pumpAndSettle();
    expect(
        harness.stage.schedule.markedHeldLessonIds, <String>['lesson-teach']);
    expect(find.text(ru.teacherHeldSuccess), findsOneWidget);

    await tester.ensureVisible(
        find.byKey(const Key('teacher-attendance-lesson-teach')));
    await tester.tap(find.byKey(const Key('teacher-attendance-lesson-teach')));
    await tester.pumpAndSettle();

    expect(find.byKey(const Key('attendance-save')), findsOneWidget);
    expect(find.byKey(const Key('attendance-mark-student-1')), findsOneWidget);
    await tester.ensureVisible(find.byKey(const Key('attendance-save')));
    await tester.tap(find.byKey(const Key('attendance-save')));
    await tester.pumpAndSettle();

    expect(harness.stage.attendance.savedMarks, hasLength(1));
    expect(harness.stage.attendance.savedMarks.single.single.studentId,
        'student-1');
    expect(harness.stage.attendance.savedMarks.single.single.status, 'present');
    expect(find.text(ru.teacherAttendanceSaved), findsOneWidget);
  });

  testWidgets('преподаватель создаёт задание и оценивает сдачу',
      (WidgetTester tester) async {
    final _FeatureHarness harness = await _pumpFeatureApp(
      tester,
      role: 'teacher',
      configure: (Stage17Services stage) {
        stage.groups.groups = <generated.GroupResponse>[testGroup()];
        stage.learning.assignmentsByGroup['group-1'] =
            <generated.AssignmentResponse>[
          testAssignment(id: 'assignment-1', title: 'Homework 1', maxScore: 10),
        ];
        stage.learning.submissionsByAssignment['assignment-1'] =
            <generated.SubmissionResponse>[
          testSubmission(
              id: 'submission-1',
              assignmentId: 'assignment-1',
              textAnswer: 'Answer text'),
        ];
      },
    );

    await _openTile(tester, '/teacher/assignments');
    expect(find.text(ru.teacherAssignmentsCreateTitle), findsOneWidget);

    await tester.enterText(
        find.byKey(const Key('assignment-create-title')), 'Essay');
    await tester
        .ensureVisible(find.byKey(const Key('assignment-create-max-score')));
    await tester.enterText(
        find.byKey(const Key('assignment-create-max-score')), '10');
    await tester
        .ensureVisible(find.byKey(const Key('assignment-create-submit')));
    await tester.tap(find.byKey(const Key('assignment-create-submit')));
    await tester.pumpAndSettle();

    expect(harness.stage.learning.createdAssignments, hasLength(1));
    expect(harness.stage.learning.createdAssignments.single['title'], 'Essay');
    expect(harness.stage.learning.createdAssignments.single['max_score'], 10);
    expect(find.text(ru.teacherAssignmentCreated), findsOneWidget);

    await tester.ensureVisible(
        find.byKey(const Key('teacher-open-submissions-assignment-1')));
    await tester
        .tap(find.byKey(const Key('teacher-open-submissions-assignment-1')));
    await tester.pumpAndSettle();
    expect(find.text('Answer text'), findsOneWidget);

    await tester.enterText(
        find.byKey(const Key('submission-score-submission-1')), '8');
    await tester.enterText(
        find.byKey(const Key('submission-feedback-submission-1')), 'Good job');
    await tester
        .ensureVisible(find.byKey(const Key('submission-grade-submission-1')));
    await tester.tap(find.byKey(const Key('submission-grade-submission-1')));
    await tester.pumpAndSettle();

    expect(harness.stage.learning.gradedSubmissions, hasLength(1));
    expect(harness.stage.learning.gradedSubmissions.single['score'], 8);
    expect(harness.stage.learning.gradedSubmissions.single['feedback'],
        'Good job');
    expect(find.text(ru.teacherSubmissionGraded), findsOneWidget);
  });

  testWidgets('преподаватель видит агрегаты аналитики',
      (WidgetTester tester) async {
    await _pumpFeatureApp(
      tester,
      role: 'teacher',
      configure: (Stage17Services stage) {
        stage.analytics.teacherResult =
            CachedResult<generated.TeacherAnalyticsResponse>(
          data: testTeacherAnalytics(),
          fromCache: true,
        );
      },
    );

    await _openTile(tester, '/teacher/analytics');
    expect(find.byKey(const Key('offline-banner')), findsOneWidget);
    expect(find.text('9 / 12'), findsOneWidget);
    expect(find.text('80%'), findsOneWidget);
    expect(find.text(ru.teacherAnalyticsRatingsCount('5')), findsOneWidget);
    expect(find.text(ru.teacherAnalyticsNoData), findsOneWidget);
  });

  testWidgets('уведомления показывают ленту и меняют настройку канала',
      (WidgetTester tester) async {
    final _FeatureHarness harness = await _pumpFeatureApp(
      tester,
      role: 'student',
      configure: (Stage17Services stage) {
        stage.notifications.notifications = <generated.NotificationResponse>[
          testNotification(title: 'Upcoming lesson', body: 'Starts soon'),
        ];
        stage.notifications.preferences =
            <generated.NotificationPreferenceResponse>[
          testPreference(
              eventType: 'lesson.rescheduled',
              channel: generated.NotificationChannel.push,
              enabled: true),
        ];
      },
    );

    await _openTile(tester, '/notifications');
    expect(find.text('Upcoming lesson'), findsOneWidget);
    expect(find.text('Starts soon'), findsOneWidget);

    await tester.tap(find.text(ru.notificationsTabPreferences));
    await tester.pumpAndSettle();
    expect(find.text('lesson.rescheduled'), findsOneWidget);

    await tester.tap(
        find.byKey(const Key('notification-pref-lesson.rescheduled:push')));
    await tester.pumpAndSettle();

    expect(harness.stage.notifications.updatedPreferences, hasLength(1));
    expect(harness.stage.notifications.updatedPreferences.single['enabled'],
        isFalse);
  });

  testWidgets('студент оставляет отзыв о курсе и оценивает преподавателя',
      (WidgetTester tester) async {
    final _FeatureHarness harness = await _pumpFeatureApp(
      tester,
      role: 'student',
      configure: (Stage17Services stage) {
        stage.schedule.calendarResult =
            CachedResult<List<generated.CalendarEventResponse>>(
          data: <generated.CalendarEventResponse>[testCalendarEvent()],
        );
        stage.schedule.lessonsByGroup['group-1'] = <generated.LessonResponse>[
          testLesson(teacherId: 'teacher-1'),
        ];
        stage.feedback.reviews = <generated.ReviewResponse>[
          testReview(text: 'Existing review')
        ];
        stage.feedback.summary = testTeacherSummary();
      },
    );

    await _openTile(tester, '/reviews');
    expect(find.text('Existing review'), findsOneWidget);
    expect(find.text(ru.reviewsTeacherAverage(formatAverage(4.5, 'ru'))),
        findsOneWidget);

    await tester.enterText(
        find.byKey(const Key('review-text')), 'Great course');
    await tester.ensureVisible(find.byKey(const Key('review-submit')));
    await tester.tap(find.byKey(const Key('review-submit')));
    await tester.pumpAndSettle();
    expect(harness.stage.feedback.createdReviews, hasLength(1));
    expect(
        harness.stage.feedback.createdReviews.single['text'], 'Great course');

    await tester.ensureVisible(find.byKey(const Key('teacher-comment')));
    await tester.enterText(
        find.byKey(const Key('teacher-comment')), 'Nice teacher');
    await tester.ensureVisible(find.byKey(const Key('teacher-rating-save')));
    await tester.tap(find.byKey(const Key('teacher-rating-save')));
    await tester.pumpAndSettle();
    expect(harness.stage.feedback.savedRatings, hasLength(1));
    expect(
        harness.stage.feedback.savedRatings.single['teacher_id'], 'teacher-1');
    expect(
        harness.stage.feedback.savedRatings.single['comment'], 'Nice teacher');
  });
}
