/// Построители тестовых моделей API для widget-тестов этапа 17.
library;

import 'package:built_collection/built_collection.dart';
import 'package:built_value/json_object.dart';
import 'package:studyhub_api/studyhub_api.dart' as generated;

generated.CalendarEventResponse testCalendarEvent({
  String id = 'lesson-1',
  String groupId = 'group-1',
  String groupTitle = 'Group A',
  String courseId = 'course-1',
  String courseTitle = 'Algebra',
  String planItemId = 'plan-1',
  String topicTitle = 'Fractions',
  DateTime? startsAt,
  DateTime? endsAt,
  generated.LessonStatus status = generated.LessonStatus.planned,
  String? meetingUrl,
  bool isRescheduled = false,
}) {
  final DateTime start = startsAt ?? DateTime.utc(2027, 1, 10, 15);
  final DateTime end = endsAt ?? start.add(const Duration(hours: 1));

  return generated.CalendarEventResponse(
    (generated.CalendarEventResponseBuilder builder) => builder
      ..id = id
      ..groupId = groupId
      ..groupTitle = groupTitle
      ..courseId = courseId
      ..courseTitle = courseTitle
      ..planItemId = planItemId
      ..topicTitle = topicTitle
      ..branchId = 'branch-1'
      ..branchName = 'Main'
      ..startsAt = start
      ..endsAt = end
      ..timezone = 'UTC'
      ..format = 'offline'
      ..location = 'Room 1'
      ..meetingUrl = meetingUrl
      ..status = status
      ..isRescheduled = isRescheduled
      ..cancellationReason = null,
  );
}

generated.LessonResponse testLesson({
  String id = 'lesson-1',
  String groupId = 'group-1',
  String planItemId = 'plan-1',
  String planItemTitle = 'Fractions',
  int planItemPosition = 1,
  String? teacherId = 'teacher-1',
  DateTime? startsAt,
  generated.LessonStatus status = generated.LessonStatus.planned,
  String? meetingUrl,
}) {
  final DateTime start = startsAt ?? DateTime.utc(2027, 1, 10, 15);

  return generated.LessonResponse(
    (generated.LessonResponseBuilder builder) => builder
      ..id = id
      ..groupId = groupId
      ..planItemId = planItemId
      ..planItemTitle = planItemTitle
      ..planItemPosition = planItemPosition
      ..teacherId = teacherId
      ..startsAt = start
      ..endsAt = start.add(const Duration(hours: 1))
      ..status = status
      ..format = 'offline'
      ..location = 'Room 1'
      ..meetingUrl = meetingUrl
      ..meetingLinkPublishedAt = null
      ..cancellationReason = null
      ..isRescheduled = false
      ..createdAt = start
      ..updatedAt = start,
  );
}

generated.MaterialResponse testMaterial({
  String id = 'material-1',
  String groupId = 'group-1',
  generated.MaterialType type = generated.MaterialType.text,
  String title = 'Text material',
  String? content = 'Material content',
  String? originalFilename,
}) {
  final DateTime now = DateTime.utc(2027, 1, 1);

  return generated.MaterialResponse(
    (generated.MaterialResponseBuilder builder) => builder
      ..id = id
      ..groupId = groupId
      ..moduleId = null
      ..planItemId = null
      ..type = type
      ..title = title
      ..content = content
      ..originalFilename = originalFilename
      ..mimeType = null
      ..sizeBytes = null
      ..createdBy = null
      ..createdVia = 'web'
      ..createdAt = now
      ..updatedAt = now,
  );
}

generated.AssignmentResponse testAssignment({
  String id = 'assignment-1',
  String groupId = 'group-1',
  String title = 'Homework 1',
  String? description = 'Solve fractions',
  DateTime? dueAt,
  int maxScore = 100,
  bool allowLate = false,
}) {
  final DateTime now = DateTime.utc(2027, 1, 1);
  final DateTime due = dueAt ?? DateTime.utc(2027, 1, 20, 18);

  return generated.AssignmentResponse(
    (generated.AssignmentResponseBuilder builder) => builder
      ..id = id
      ..groupId = groupId
      ..planItemId = null
      ..title = title
      ..description = description
      ..dueAt = due
      ..maxScore = maxScore
      ..allowLate = allowLate
      ..createdBy = null
      ..createdVia = 'web'
      ..createdAt = now
      ..updatedAt = now,
  );
}

generated.SubmissionResponse testSubmission({
  String id = 'submission-1',
  String assignmentId = 'assignment-1',
  String studentId = 'student-1',
  String? textAnswer = 'My answer',
  String? originalFilename,
  generated.SubmissionStatus status = generated.SubmissionStatus.submitted,
  bool isLate = false,
  int? score,
  String? feedback,
}) {
  final DateTime now = DateTime.utc(2027, 1, 12);

  return generated.SubmissionResponse(
    (generated.SubmissionResponseBuilder builder) => builder
      ..id = id
      ..assignmentId = assignmentId
      ..studentId = studentId
      ..textAnswer = textAnswer
      ..originalFilename = originalFilename
      ..mimeType = null
      ..sizeBytes = null
      ..status = status
      ..isLate = isLate
      ..score = score
      ..feedback = feedback
      ..gradedBy = null
      ..gradedAt = null
      ..submittedAt = now
      ..updatedAt = now,
  );
}

generated.QuizResponse testQuiz({
  String id = 'quiz-1',
  String groupId = 'group-1',
  String title = 'Quiz 1',
  int maxAttempts = 2,
  int passingScore = 60,
}) {
  final DateTime now = DateTime.utc(2027, 1, 1);

  return generated.QuizResponse(
    (generated.QuizResponseBuilder builder) => builder
      ..id = id
      ..groupId = groupId
      ..planItemId = null
      ..title = title
      ..description = 'Fractions quiz'
      ..timeLimitMinutes = 15
      ..maxAttempts = maxAttempts
      ..passingScore = passingScore
      ..shuffleQuestions = false
      ..availableFrom = null
      ..availableUntil = null
      ..status = generated.QuizStatus.published
      ..createdBy = null
      ..createdVia = 'web'
      ..createdAt = now
      ..updatedAt = now,
  );
}

generated.QuizStudentQuestionResponse testQuizQuestion({
  String id = 'question-1',
  generated.QuestionType type = generated.QuestionType.singleChoice,
  String text = 'What is 1/2?',
  List<String>? options = const <String>['0.5', '0.25'],
  int points = 10,
}) {
  return generated.QuizStudentQuestionResponse(
    (generated.QuizStudentQuestionResponseBuilder builder) => builder
      ..id = id
      ..type = type
      ..text = text
      ..options = (options == null ? null : ListBuilder<String>(options))
      ..points = points
      ..position = 1,
  );
}

generated.QuizAttemptStartResponse testQuizAttempt({
  String id = 'attempt-1',
  String quizId = 'quiz-1',
  List<generated.QuizStudentQuestionResponse> questions =
      const <generated.QuizStudentQuestionResponse>[],
}) {
  final DateTime now = DateTime.utc(2027, 1, 12);

  return generated.QuizAttemptStartResponse(
    (generated.QuizAttemptStartResponseBuilder builder) => builder
      ..id = id
      ..quizId = quizId
      ..studentId = 'student-1'
      ..attemptNumber = 1
      ..status = generated.QuizAttemptStatus.inProgress
      ..startedAt = now
      ..expiresAt = now.add(const Duration(minutes: 15))
      ..completedAt = null
      ..answers = JsonObject(<String, dynamic>{})
      ..scorePercent = null
      ..passed = null
      ..questions =
          ListBuilder<generated.QuizStudentQuestionResponse>(questions),
  );
}

generated.QuizAttemptResultResponse testQuizResult({
  String id = 'attempt-1',
  int scorePercent = 100,
  bool passed = true,
}) {
  final DateTime now = DateTime.utc(2027, 1, 12);

  return generated.QuizAttemptResultResponse(
    (generated.QuizAttemptResultResponseBuilder builder) => builder
      ..id = id
      ..quizId = 'quiz-1'
      ..studentId = 'student-1'
      ..attemptNumber = 1
      ..status = generated.QuizAttemptStatus.completed
      ..startedAt = now
      ..expiresAt = now.add(const Duration(minutes: 15))
      ..completedAt = now.add(const Duration(minutes: 5))
      ..answers = JsonObject(<String, dynamic>{})
      ..scorePercent = scorePercent
      ..passed = passed,
  );
}

generated.AttendanceResponse testAttendance({
  String id = 'attendance-1',
  String lessonId = 'lesson-1',
  String studentId = 'student-1',
  generated.AttendanceStatus status = generated.AttendanceStatus.present,
  String? comment,
}) {
  return generated.AttendanceResponse(
    (generated.AttendanceResponseBuilder builder) => builder
      ..id = id
      ..lessonId = lessonId
      ..studentId = studentId
      ..status = status
      ..comment = comment
      ..markedBy = null
      ..markedAt = DateTime.utc(2027, 1, 10, 16)
      ..charged = true,
  );
}

generated.MakeupResponse testMakeup({
  String id = 'makeup-1',
  String studentId = 'student-1',
  generated.MakeupStatus status = generated.MakeupStatus.booked,
}) {
  final DateTime now = DateTime.utc(2027, 1, 11);

  return generated.MakeupResponse(
    (generated.MakeupResponseBuilder builder) => builder
      ..id = id
      ..missedAttendanceId = 'attendance-missed'
      ..missedLessonId = 'lesson-missed'
      ..missedGroupId = 'group-1'
      ..missedGroupTitle = 'Group A'
      ..missedTopicTitle = 'Fractions'
      ..targetLessonId = 'lesson-slot'
      ..targetGroupId = 'group-2'
      ..targetGroupTitle = 'Group B'
      ..targetTopicTitle = 'Fractions'
      ..targetStartsAt = DateTime.utc(2027, 1, 15, 15)
      ..targetEndsAt = DateTime.utc(2027, 1, 15, 16)
      ..studentId = studentId
      ..status = status
      ..createdAt = now
      ..updatedAt = now
      ..cancelledAt = null,
  );
}

generated.MakeupAvailableSlotResponse testMakeupSlot({
  String id = 'slot-1',
  int freePlaces = 3,
}) {
  return generated.MakeupAvailableSlotResponse(
    (generated.MakeupAvailableSlotResponseBuilder builder) => builder
      ..id = id
      ..groupId = 'group-2'
      ..groupTitle = 'Group B'
      ..courseId = 'course-1'
      ..courseTitle = 'Algebra'
      ..planItemId = 'plan-1'
      ..topicTitle = 'Fractions'
      ..branchId = 'branch-1'
      ..branchName = 'Main'
      ..startsAt = DateTime.utc(2027, 1, 15, 15)
      ..endsAt = DateTime.utc(2027, 1, 15, 16)
      ..format = 'offline'
      ..location = 'Room 2'
      ..meetingUrl = null
      ..freePlaces = freePlaces,
  );
}

generated.GuardianLinkResponse testGuardianLink({
  String id = 'link-1',
  String guardianId = 'parent-1',
  String guardianFullName = 'Parent One',
  String studentId = 'student-1',
  String studentFullName = 'Student One',
  String relation = 'parent',
  generated.GuardianLinkStatus status = generated.GuardianLinkStatus.active,
}) {
  return generated.GuardianLinkResponse(
    (generated.GuardianLinkResponseBuilder builder) => builder
      ..id = id
      ..guardianId = guardianId
      ..guardianFullName = guardianFullName
      ..studentId = studentId
      ..studentFullName = studentFullName
      ..relation = relation
      ..status = status
      ..confirmedAt = status == generated.GuardianLinkStatus.active
          ? DateTime.utc(2027, 1, 2)
          : null
      ..createdAt = DateTime.utc(2027, 1, 1),
  );
}

generated.GroupResponse testGroup({
  String id = 'group-1',
  String title = 'Group A',
  String courseId = 'course-1',
  String branchId = 'branch-1',
}) {
  final DateTime now = DateTime.utc(2027, 1, 1);

  return generated.GroupResponse(
    (generated.GroupResponseBuilder builder) => builder
      ..id = id
      ..courseId = courseId
      ..branchId = branchId
      ..title = title
      ..status = generated.GroupStatus.active
      ..startDate = generated.Date(2027, 1, 10)
      ..endDate = null
      ..capacity = 12
      ..rateCoefficient = '1.0'
      ..planVersion = 1
      ..academicHeadId = null
      ..isPublic = false
      ..cancellationReason = null
      ..createdAt = now
      ..updatedAt = now
      ..scheduleSlots.replace(<generated.GroupScheduleSlotResponse>[])
      ..teachers.replace(<generated.GroupTeacherResponse>[]),
  );
}

generated.GroupStudentResponse testGroupStudent({
  String id = 'enrollment-1',
  String groupId = 'group-1',
  String studentId = 'student-1',
  generated.GroupStudentStatus status = generated.GroupStudentStatus.active,
}) {
  return generated.GroupStudentResponse(
    (generated.GroupStudentResponseBuilder builder) => builder
      ..id = id
      ..groupId = groupId
      ..studentId = studentId
      ..status = status
      ..joinedAt = DateTime.utc(2027, 1, 2)
      ..leftAt = null,
  );
}

generated.SubscriptionResponse testSubscription({
  String id = 'subscription-1',
  String studentId = 'student-1',
  int lessonsTotal = 8,
  int lessonsUsed = 3,
  int lessonsRemaining = 5,
  generated.SubscriptionStatus status = generated.SubscriptionStatus.active,
}) {
  final DateTime now = DateTime.utc(2027, 1, 1);

  return generated.SubscriptionResponse(
    (generated.SubscriptionResponseBuilder builder) => builder
      ..id = id
      ..studentId = studentId
      ..courseId = 'course-1'
      ..lessonsTotal = lessonsTotal
      ..lessonsUsed = lessonsUsed
      ..lessonsRemaining = lessonsRemaining
      ..validUntil = DateTime.utc(2027, 6, 1)
      ..status = status
      ..createdAt = now
      ..updatedAt = now,
  );
}

generated.InvoiceResponse testInvoice({
  String id = 'invoice-1',
  String studentId = 'student-1',
  int amountMinor = 500000,
  int paidAmountMinor = 0,
  String currency = 'RUB',
  generated.InvoiceStatus status = generated.InvoiceStatus.unpaid,
}) {
  final DateTime now = DateTime.utc(2027, 1, 1);

  return generated.InvoiceResponse(
    (generated.InvoiceResponseBuilder builder) => builder
      ..id = id
      ..studentId = studentId
      ..subscriptionPlanId = 'plan-1'
      ..branchId = 'branch-1'
      ..amountMinor = amountMinor
      ..currency = currency
      ..status = status
      ..paidAmountMinor = paidAmountMinor
      ..dueAt = DateTime.utc(2027, 1, 20)
      ..issuedAt = now
      ..paidAt = null
      ..createdBy = null
      ..createdAt = now
      ..updatedAt = now,
  );
}

generated.LedgerEntryResponse testLedgerEntry({
  String id = 'ledger-1',
  generated.LedgerEntryType type = generated.LedgerEntryType.attendanceCharge,
  int lessonsDelta = -1,
}) {
  return generated.LedgerEntryResponse(
    (generated.LedgerEntryResponseBuilder builder) => builder
      ..id = id
      ..subscriptionId = 'subscription-1'
      ..type = type
      ..lessonsDelta = lessonsDelta
      ..reference = 'attendance:1'
      ..createdBy = null
      ..createdAt = DateTime.utc(2027, 1, 12),
  );
}

generated.ReviewResponse testReview({
  String id = 'review-1',
  String courseId = 'course-1',
  int rating = 5,
  String text = 'Great course',
  generated.ModerationStatus status = generated.ModerationStatus.pending,
}) {
  final DateTime now = DateTime.utc(2027, 1, 12);

  return generated.ReviewResponse(
    (generated.ReviewResponseBuilder builder) => builder
      ..id = id
      ..courseId = courseId
      ..authorUserId = 'student-1'
      ..authorName = 'Student One'
      ..rating = rating
      ..text = text
      ..status = status
      ..isPublic = status == generated.ModerationStatus.approved
      ..moderatedBy = null
      ..moderatedAt = null
      ..moderationReason = null
      ..createdAt = now
      ..updatedAt = now,
  );
}

generated.TeacherRatingResponse testTeacherRating({
  String id = 'rating-1',
  String teacherId = 'teacher-1',
  int rating = 5,
  String? comment,
}) {
  final DateTime now = DateTime.utc(2027, 1, 12);

  return generated.TeacherRatingResponse(
    (generated.TeacherRatingResponseBuilder builder) => builder
      ..id = id
      ..teacherId = teacherId
      ..studentId = 'student-1'
      ..rating = rating
      ..comment = comment
      ..commentStatus = generated.ModerationStatus.pending
      ..commentIsPublic = false
      ..moderatedBy = null
      ..moderatedAt = null
      ..moderationReason = null
      ..createdAt = now
      ..updatedAt = now,
  );
}

generated.TeacherRatingSummaryResponse testTeacherSummary({
  String teacherId = 'teacher-1',
  double averageRating = 4.5,
  int ratingsCount = 2,
  List<String> comments = const <String>['Good teacher'],
}) {
  return generated.TeacherRatingSummaryResponse(
    (generated.TeacherRatingSummaryResponseBuilder builder) => builder
      ..teacherId = teacherId
      ..ratingsCount = ratingsCount
      ..averageRating = averageRating
      ..publicAverageRating = 4.5
      ..enoughRatings = true
      ..minRatingsCount = 5
      ..approvedComments.replace(comments)
      ..ratings.replace(<generated.TeacherRatingResponse>[]),
  );
}

generated.NotificationResponse testNotification({
  String id = 'notification-1',
  String eventType = 'lesson.reminder',
  String title = 'Upcoming lesson',
  String body = 'The lesson starts soon',
}) {
  return generated.NotificationResponse(
    (generated.NotificationResponseBuilder builder) => builder
      ..id = id
      ..eventType = eventType
      ..title = title
      ..body = body
      ..channels.replace(
          <generated.NotificationChannel>[generated.NotificationChannel.push])
      ..createdAt = DateTime.utc(2027, 1, 12)
      ..processedAt = null,
  );
}

generated.NotificationPreferenceResponse testPreference({
  String eventType = 'lesson.rescheduled',
  generated.NotificationChannel channel = generated.NotificationChannel.push,
  bool enabled = true,
}) {
  return generated.NotificationPreferenceResponse(
    (generated.NotificationPreferenceResponseBuilder builder) => builder
      ..eventType = eventType
      ..channel = channel
      ..enabled = enabled,
  );
}

generated.StudentAnalyticsResponse testStudentAnalytics({
  String studentId = 'student-1',
}) {
  return generated.StudentAnalyticsResponse(
    (generated.StudentAnalyticsResponseBuilder builder) => builder
      ..studentId = studentId
      ..period = generated.AnalyticsPeriodInfo(
        (generated.AnalyticsPeriodInfoBuilder info) => info
          ..fromDate = generated.Date(2027, 1, 1)
          ..toDate = generated.Date(2027, 1, 31)
          ..timezone = 'UTC',
      ).toBuilder()
      ..attendance = generated.AttendanceStats(
        (generated.AttendanceStatsBuilder stats) => stats
          ..totalMarks = 10
          ..present = 7
          ..late_ = 1
          ..absent = 1
          ..excused = 1
          ..makeupAttended = 0
          ..attended = 7
          ..attendanceRatePercent = 70,
      ).toBuilder()
      ..submissions = generated.SubmissionStats(
        (generated.SubmissionStatsBuilder stats) => stats
          ..submissionsTotal = 4
          ..gradedTotal = 3
          ..lateTotal = 1
          ..averageScorePercent = 82.5,
      ).toBuilder()
      ..quizzes = generated.QuizStats(
        (generated.QuizStatsBuilder stats) => stats
          ..attemptsTotal = 2
          ..completedTotal = 2
          ..passedTotal = 1
          ..averageScorePercent = 75,
      ).toBuilder()
      ..ratings = generated.StudentRatingStats(
        (generated.StudentRatingStatsBuilder stats) => stats
          ..ratingsGivenCount = 1
          ..averageRatingGiven = 5,
      ).toBuilder()
      ..subscriptions.replace(<generated.SubscriptionResponse>[])
      ..activeSubscriptionsCount = 1
      ..lessonsRemainingTotal = 4
      ..groupHistory.replace(<generated.StudentEnrollmentItem>[])
      ..transfersCount = 0,
  );
}

generated.TeacherAnalyticsResponse testTeacherAnalytics(
    {String teacherId = 'teacher-1'}) {
  return generated.TeacherAnalyticsResponse(
    (generated.TeacherAnalyticsResponseBuilder builder) => builder
      ..teacherId = teacherId
      ..period = generated.AnalyticsPeriodInfo(
        (generated.AnalyticsPeriodInfoBuilder info) => info
          ..fromDate = generated.Date(2027, 1, 1)
          ..toDate = generated.Date(2027, 1, 31)
          ..timezone = 'UTC',
      ).toBuilder()
      ..lessonsTotal = 12
      ..lessonsHeld = 9
      ..teachingHours = 9
      ..activeGroupsTotal = 2
      ..attendance = generated.AttendanceStats(
        (generated.AttendanceStatsBuilder stats) => stats
          ..totalMarks = 20
          ..present = 16
          ..late_ = 1
          ..absent = 2
          ..excused = 1
          ..makeupAttended = 0
          ..attended = 16
          ..attendanceRatePercent = 80,
      ).toBuilder()
      ..accrualsCount = 9
      ..accrualsTotalMinor = 900000
      ..accrualsByCurrency.replace(<generated.TeacherAccrualSummary>[])
      ..ratingAverage = 4.7
      ..ratingsCount = 5,
  );
}
