/// Репозиторий посещаемости и отработок.
library;

import 'package:built_value/serializer.dart';
import 'package:studyhub_api/studyhub_api.dart' as generated;

import 'api_client.dart';
import 'api_error.dart';
import 'enum_wire.dart';

/// Одна отметка посещаемости для массового сохранения.
class AttendanceMarkDraft {
  /// Создаёт черновик отметки.
  const AttendanceMarkDraft({
    required this.studentId,
    required this.status,
    this.comment,
  });

  /// UUID студента.
  final String studentId;

  /// Wire-статус (`present`, `late`, `absent`, `excused`).
  final String status;

  /// Необязательный комментарий.
  final String? comment;
}

/// Загружает и сохраняет посещаемость, а также управляет отработками.
class AttendanceRepository {
  /// Создаёт репозиторий посещаемости.
  AttendanceRepository({required ApiClient apiClient})
      : _api = generated.AttendanceApi(
            apiClient.dio, generated.standardSerializers);

  final generated.AttendanceApi _api;

  /// Загружает отметки посещаемости занятия, видимые текущему пользователю.
  Future<List<generated.AttendanceResponse>> getLessonAttendance(
      String lessonId) async {
    final response = await runApiCall(
      () => _api.getAttendanceApiV1LessonsLessonIdAttendanceGet(
          lessonId: lessonId),
    );

    return response.data?.toList() ?? <generated.AttendanceResponse>[];
  }

  /// Массово сохраняет отметки посещаемости занятия.
  Future<List<generated.AttendanceResponse>> saveLessonAttendance({
    required String lessonId,
    required List<AttendanceMarkDraft> marks,
    required String idempotencyKey,
    String? reason,
  }) async {
    final generated.AttendanceBulkUpsertRequest request =
        generated.AttendanceBulkUpsertRequest(
      (generated.AttendanceBulkUpsertRequestBuilder builder) {
        builder
          ..items.replace(
            marks.map(
              (AttendanceMarkDraft mark) => generated.AttendanceMarkInput(
                (generated.AttendanceMarkInputBuilder itemBuilder) =>
                    itemBuilder
                      ..studentId = mark.studentId
                      ..status = enumFromWire<generated.AttendanceStatus>(
                        mark.status,
                        const FullType(generated.AttendanceStatus),
                      )
                      ..comment = mark.comment,
              ),
            ),
          )
          ..reason = reason;
      },
    );
    final response = await runApiCall(
      () => _api.putAttendanceApiV1LessonsLessonIdAttendancePut(
        lessonId: lessonId,
        attendanceBulkUpsertRequest: request,
        idempotencyKey: idempotencyKey,
      ),
    );

    return response.data?.toList() ?? <generated.AttendanceResponse>[];
  }

  /// Загружает отработки, видимые пользователю.
  Future<List<generated.MakeupResponse>> getMakeups() async {
    final response = await runApiCall(() => _api.getMakeupsApiV1MakeupsGet());

    return response.data?.toList() ?? <generated.MakeupResponse>[];
  }

  /// Загружает свободные слоты для пропущенного занятия.
  Future<List<generated.MakeupAvailableSlotResponse>> getAvailableSlots(
      String attendanceId) async {
    final response = await runApiCall(
      () => _api.getMakeupAvailableSlotsApiV1MakeupsAvailableSlotsGet(
          attendanceId: attendanceId),
    );

    return response.data?.toList() ?? <generated.MakeupAvailableSlotResponse>[];
  }

  /// Записывает студента на отработку.
  Future<generated.MakeupResponse> createMakeup({
    required String attendanceId,
    required String targetLessonId,
  }) async {
    final generated.MakeupCreateRequest request = generated.MakeupCreateRequest(
      (generated.MakeupCreateRequestBuilder builder) => builder
        ..attendanceId = attendanceId
        ..targetLessonId = targetLessonId,
    );
    final response = await runApiCall(
        () => _api.postMakeupApiV1MakeupsPost(makeupCreateRequest: request));

    return response.data!;
  }

  /// Отменяет запись на отработку.
  Future<generated.MakeupResponse> cancelMakeup(String bookingId) async {
    final response = await runApiCall(
      () => _api.postCancelMakeupApiV1MakeupsBookingIdCancelPost(
          bookingId: bookingId),
    );

    return response.data!;
  }
}
