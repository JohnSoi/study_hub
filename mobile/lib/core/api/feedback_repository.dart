/// Репозиторий отзывов о курсах и оценок преподавателей.
library;

import 'package:studyhub_api/studyhub_api.dart' as generated;

import 'api_client.dart';
import 'api_error.dart';

/// Загружает и сохраняет отзывы и оценки преподавателей.
class FeedbackRepository {
  /// Создаёт репозиторий обратной связи.
  FeedbackRepository({required ApiClient apiClient})
      : _api =
            generated.FeedbackApi(apiClient.dio, generated.standardSerializers);

  final generated.FeedbackApi _api;

  /// Загружает отзывы о курсе, видимые текущему пользователю.
  Future<List<generated.ReviewResponse>> getCourseReviews(
      String courseId) async {
    final response = await runApiCall(
      () => _api.getCourseReviewsApiV1CoursesCourseIdReviewsGet(
          courseId: courseId),
    );

    return response.data?.toList() ?? <generated.ReviewResponse>[];
  }

  /// Создаёт отзыв о курсе (уходит на модерацию).
  Future<generated.ReviewResponse> createCourseReview({
    required String courseId,
    required int rating,
    required String text,
  }) async {
    final generated.ReviewCreateRequest request = generated.ReviewCreateRequest(
      (generated.ReviewCreateRequestBuilder builder) => builder
        ..rating = rating
        ..text = text,
    );
    final response = await runApiCall(
      () => _api.postCourseReviewApiV1CoursesCourseIdReviewsPost(
        courseId: courseId,
        reviewCreateRequest: request,
      ),
    );

    return response.data!;
  }

  /// Загружает собственную оценку преподавателя или `null`, если её нет.
  Future<generated.TeacherRatingResponse?> getOwnTeacherRating(
      String teacherId) async {
    try {
      final response = await runApiCall(
        () => _api.getTeacherRatingApiV1TeachersTeacherIdRatingGet(
            teacherId: teacherId),
      );

      return response.data;
    } on ApiException catch (error) {
      if (error.statusCode == 404 || error.code == 'not_found') {
        return null;
      }

      rethrow;
    }
  }

  /// Загружает сводку оценок преподавателя.
  Future<generated.TeacherRatingSummaryResponse> getTeacherRatingSummary(
      String teacherId) async {
    final response = await runApiCall(
      () => _api
          .getTeacherRatingSummaryEndpointApiV1TeachersTeacherIdRatingSummaryGet(
        teacherId: teacherId,
      ),
    );

    return response.data!;
  }

  /// Создаёт или обновляет оценку преподавателя.
  Future<generated.TeacherRatingResponse> upsertTeacherRating({
    required String teacherId,
    required int rating,
    String? comment,
  }) async {
    final generated.TeacherRatingUpsertRequest request =
        generated.TeacherRatingUpsertRequest(
      (generated.TeacherRatingUpsertRequestBuilder builder) => builder
        ..rating = rating
        ..comment = comment,
    );
    final response = await runApiCall(
      () => _api.putTeacherRatingApiV1TeachersTeacherIdRatingPut(
        teacherId: teacherId,
        teacherRatingUpsertRequest: request,
      ),
    );

    return response.data!;
  }
}
