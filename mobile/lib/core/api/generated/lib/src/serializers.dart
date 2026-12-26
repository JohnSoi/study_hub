//
// AUTO-GENERATED FILE, DO NOT MODIFY!
//

// ignore_for_file: unused_import

import 'package:one_of_serializer/any_of_serializer.dart';
import 'package:one_of_serializer/one_of_serializer.dart';
import 'package:built_collection/built_collection.dart';
import 'package:built_value/json_object.dart';
import 'package:built_value/serializer.dart';
import 'package:built_value/standard_json_plugin.dart';
import 'package:built_value/iso_8601_date_time_serializer.dart';
import 'package:studyhub_api/src/date_serializer.dart';
import 'package:studyhub_api/src/model/date.dart';

import 'package:studyhub_api/src/model/analytics_period_info.dart';
import 'package:studyhub_api/src/model/app_version_info.dart';
import 'package:studyhub_api/src/model/assignment_create_request.dart';
import 'package:studyhub_api/src/model/assignment_response.dart';
import 'package:studyhub_api/src/model/attendance_bulk_upsert_request.dart';
import 'package:studyhub_api/src/model/attendance_mark_input.dart';
import 'package:studyhub_api/src/model/attendance_response.dart';
import 'package:studyhub_api/src/model/attendance_stats.dart';
import 'package:studyhub_api/src/model/attendance_status.dart';
import 'package:studyhub_api/src/model/calendar_event_response.dart';
import 'package:studyhub_api/src/model/change_password_request.dart';
import 'package:studyhub_api/src/model/device_platform.dart';
import 'package:studyhub_api/src/model/device_register_request.dart';
import 'package:studyhub_api/src/model/device_response.dart';
import 'package:studyhub_api/src/model/group_response.dart';
import 'package:studyhub_api/src/model/group_schedule_slot_response.dart';
import 'package:studyhub_api/src/model/group_status.dart';
import 'package:studyhub_api/src/model/group_student_response.dart';
import 'package:studyhub_api/src/model/group_student_status.dart';
import 'package:studyhub_api/src/model/group_teacher_response.dart';
import 'package:studyhub_api/src/model/guardian_link_create_request.dart';
import 'package:studyhub_api/src/model/guardian_link_response.dart';
import 'package:studyhub_api/src/model/guardian_link_status.dart';
import 'package:studyhub_api/src/model/http_validation_error.dart';
import 'package:studyhub_api/src/model/invoice_response.dart';
import 'package:studyhub_api/src/model/invoice_status.dart';
import 'package:studyhub_api/src/model/ledger_entry_response.dart';
import 'package:studyhub_api/src/model/ledger_entry_type.dart';
import 'package:studyhub_api/src/model/lesson_meeting_link_request.dart';
import 'package:studyhub_api/src/model/lesson_response.dart';
import 'package:studyhub_api/src/model/lesson_status.dart';
import 'package:studyhub_api/src/model/locale.dart';
import 'package:studyhub_api/src/model/login_request.dart';
import 'package:studyhub_api/src/model/makeup_available_slot_response.dart';
import 'package:studyhub_api/src/model/makeup_create_request.dart';
import 'package:studyhub_api/src/model/makeup_response.dart';
import 'package:studyhub_api/src/model/makeup_status.dart';
import 'package:studyhub_api/src/model/material_response.dart';
import 'package:studyhub_api/src/model/material_type.dart';
import 'package:studyhub_api/src/model/meta_response.dart';
import 'package:studyhub_api/src/model/moderation_status.dart';
import 'package:studyhub_api/src/model/notification_channel.dart';
import 'package:studyhub_api/src/model/notification_preference_item.dart';
import 'package:studyhub_api/src/model/notification_preference_response.dart';
import 'package:studyhub_api/src/model/notification_preferences_update_request.dart';
import 'package:studyhub_api/src/model/notification_response.dart';
import 'package:studyhub_api/src/model/profile_update_request.dart';
import 'package:studyhub_api/src/model/question_type.dart';
import 'package:studyhub_api/src/model/quiz_attempt_result_response.dart';
import 'package:studyhub_api/src/model/quiz_attempt_start_response.dart';
import 'package:studyhub_api/src/model/quiz_attempt_status.dart';
import 'package:studyhub_api/src/model/quiz_attempt_submit_request.dart';
import 'package:studyhub_api/src/model/quiz_detail_response.dart';
import 'package:studyhub_api/src/model/quiz_question_response.dart';
import 'package:studyhub_api/src/model/quiz_response.dart';
import 'package:studyhub_api/src/model/quiz_stats.dart';
import 'package:studyhub_api/src/model/quiz_status.dart';
import 'package:studyhub_api/src/model/quiz_student_question_response.dart';
import 'package:studyhub_api/src/model/refresh_request.dart';
import 'package:studyhub_api/src/model/register_request.dart';
import 'package:studyhub_api/src/model/review_create_request.dart';
import 'package:studyhub_api/src/model/review_response.dart';
import 'package:studyhub_api/src/model/student_analytics_response.dart';
import 'package:studyhub_api/src/model/student_enrollment_item.dart';
import 'package:studyhub_api/src/model/student_rating_stats.dart';
import 'package:studyhub_api/src/model/submission_grade_request.dart';
import 'package:studyhub_api/src/model/submission_response.dart';
import 'package:studyhub_api/src/model/submission_stats.dart';
import 'package:studyhub_api/src/model/submission_status.dart';
import 'package:studyhub_api/src/model/subscription_response.dart';
import 'package:studyhub_api/src/model/subscription_status.dart';
import 'package:studyhub_api/src/model/teacher_accrual_summary.dart';
import 'package:studyhub_api/src/model/teacher_analytics_response.dart';
import 'package:studyhub_api/src/model/teacher_rating_response.dart';
import 'package:studyhub_api/src/model/teacher_rating_summary_response.dart';
import 'package:studyhub_api/src/model/teacher_rating_upsert_request.dart';
import 'package:studyhub_api/src/model/token_response.dart';
import 'package:studyhub_api/src/model/user_response.dart';
import 'package:studyhub_api/src/model/user_role.dart';
import 'package:studyhub_api/src/model/validation_error.dart';
import 'package:studyhub_api/src/model/validation_error_loc_inner.dart';

part 'serializers.g.dart';

@SerializersFor([
  AnalyticsPeriodInfo,
  AppVersionInfo,
  AssignmentCreateRequest,
  AssignmentResponse,
  AttendanceBulkUpsertRequest,
  AttendanceMarkInput,
  AttendanceResponse,
  AttendanceStats,
  AttendanceStatus,
  CalendarEventResponse,
  ChangePasswordRequest,
  DevicePlatform,
  DeviceRegisterRequest,
  DeviceResponse,
  GroupResponse,
  GroupScheduleSlotResponse,
  GroupStatus,
  GroupStudentResponse,
  GroupStudentStatus,
  GroupTeacherResponse,
  GuardianLinkCreateRequest,
  GuardianLinkResponse,
  GuardianLinkStatus,
  HTTPValidationError,
  InvoiceResponse,
  InvoiceStatus,
  LedgerEntryResponse,
  LedgerEntryType,
  LessonMeetingLinkRequest,
  LessonResponse,
  LessonStatus,
  Locale,
  LoginRequest,
  MakeupAvailableSlotResponse,
  MakeupCreateRequest,
  MakeupResponse,
  MakeupStatus,
  MaterialResponse,
  MaterialType,
  MetaResponse,
  ModerationStatus,
  NotificationChannel,
  NotificationPreferenceItem,
  NotificationPreferenceResponse,
  NotificationPreferencesUpdateRequest,
  NotificationResponse,
  ProfileUpdateRequest,
  QuestionType,
  QuizAttemptResultResponse,
  QuizAttemptStartResponse,
  QuizAttemptStatus,
  QuizAttemptSubmitRequest,
  QuizDetailResponse,
  QuizQuestionResponse,
  QuizResponse,
  QuizStats,
  QuizStatus,
  QuizStudentQuestionResponse,
  RefreshRequest,
  RegisterRequest,
  ReviewCreateRequest,
  ReviewResponse,
  StudentAnalyticsResponse,
  StudentEnrollmentItem,
  StudentRatingStats,
  SubmissionGradeRequest,
  SubmissionResponse,
  SubmissionStats,
  SubmissionStatus,
  SubscriptionResponse,
  SubscriptionStatus,
  TeacherAccrualSummary,
  TeacherAnalyticsResponse,
  TeacherRatingResponse,
  TeacherRatingSummaryResponse,
  TeacherRatingUpsertRequest,
  TokenResponse,
  UserResponse,
  UserRole,
  ValidationError,
  ValidationErrorLocInner,
])
Serializers serializers = (_$serializers.toBuilder()
      ..addBuilderFactory(
        const FullType(BuiltList, [FullType(AssignmentResponse)]),
        () => ListBuilder<AssignmentResponse>(),
      )
      ..addBuilderFactory(
        const FullType(BuiltList, [FullType(CalendarEventResponse)]),
        () => ListBuilder<CalendarEventResponse>(),
      )
      ..addBuilderFactory(
        const FullType(BuiltList, [FullType(MakeupResponse)]),
        () => ListBuilder<MakeupResponse>(),
      )
      ..addBuilderFactory(
        const FullType(BuiltList, [FullType(LedgerEntryResponse)]),
        () => ListBuilder<LedgerEntryResponse>(),
      )
      ..addBuilderFactory(
        const FullType(BuiltList, [FullType(SubmissionResponse)]),
        () => ListBuilder<SubmissionResponse>(),
      )
      ..addBuilderFactory(
        const FullType(BuiltList, [FullType(QuizResponse)]),
        () => ListBuilder<QuizResponse>(),
      )
      ..addBuilderFactory(
        const FullType(BuiltList, [FullType(InvoiceResponse)]),
        () => ListBuilder<InvoiceResponse>(),
      )
      ..addBuilderFactory(
        const FullType(BuiltList, [FullType(MakeupAvailableSlotResponse)]),
        () => ListBuilder<MakeupAvailableSlotResponse>(),
      )
      ..addBuilderFactory(
        const FullType(BuiltList, [FullType(DeviceResponse)]),
        () => ListBuilder<DeviceResponse>(),
      )
      ..addBuilderFactory(
        const FullType(BuiltList, [FullType(GroupStudentResponse)]),
        () => ListBuilder<GroupStudentResponse>(),
      )
      ..addBuilderFactory(
        const FullType(BuiltList, [FullType(ReviewResponse)]),
        () => ListBuilder<ReviewResponse>(),
      )
      ..addBuilderFactory(
        const FullType(BuiltList, [FullType(AttendanceResponse)]),
        () => ListBuilder<AttendanceResponse>(),
      )
      ..addBuilderFactory(
        const FullType(BuiltList, [FullType(GroupResponse)]),
        () => ListBuilder<GroupResponse>(),
      )
      ..addBuilderFactory(
        const FullType(BuiltList, [FullType(LessonResponse)]),
        () => ListBuilder<LessonResponse>(),
      )
      ..addBuilderFactory(
        const FullType(BuiltList, [FullType(SubscriptionResponse)]),
        () => ListBuilder<SubscriptionResponse>(),
      )
      ..addBuilderFactory(
        const FullType(BuiltList, [FullType(GuardianLinkResponse)]),
        () => ListBuilder<GuardianLinkResponse>(),
      )
      ..addBuilderFactory(
        const FullType(BuiltList, [FullType(NotificationPreferenceResponse)]),
        () => ListBuilder<NotificationPreferenceResponse>(),
      )
      ..addBuilderFactory(
        const FullType(BuiltList, [FullType(MaterialResponse)]),
        () => ListBuilder<MaterialResponse>(),
      )
      ..addBuilderFactory(
        const FullType(BuiltList, [FullType(NotificationResponse)]),
        () => ListBuilder<NotificationResponse>(),
      )
      ..add(const OneOfSerializer())
      ..add(const AnyOfSerializer())
      ..add(const DateSerializer())
      ..add(Iso8601DateTimeSerializer()))
    .build();

Serializers standardSerializers =
    (serializers.toBuilder()..addPlugin(StandardJsonPlugin())).build();
