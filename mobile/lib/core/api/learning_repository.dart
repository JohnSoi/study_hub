/// Репозиторий учебного контента: материалы, задания, сдачи и тесты.
library;

import 'package:built_value/json_object.dart';
import 'package:built_value/serializer.dart';
import 'package:dio/dio.dart';
import 'package:studyhub_api/studyhub_api.dart' as generated;

import '../storage/offline_cache.dart';
import 'api_client.dart';
import 'api_error.dart';
import 'app_models.dart';

/// Загружает материалы, задания, сдачи и тесты, кэшируя оценки для офлайна.
class LearningRepository {
  /// Создаёт репозиторий учебного контента.
  LearningRepository({
    required ApiClient apiClient,
    required OfflineCache cache,
  })  : _apiClient = apiClient,
        _materialsApi = generated.LearningMaterialsApi(
            apiClient.dio, generated.standardSerializers),
        _assignmentsApi = generated.LearningAssignmentsApi(
            apiClient.dio, generated.standardSerializers),
        _quizzesApi = generated.LearningQuizzesApi(
            apiClient.dio, generated.standardSerializers),
        _cache = cache;

  final ApiClient _apiClient;
  final generated.LearningMaterialsApi _materialsApi;
  final generated.LearningAssignmentsApi _assignmentsApi;
  final generated.LearningQuizzesApi _quizzesApi;
  final OfflineCache _cache;

  /// Загружает материалы группы.
  Future<List<generated.MaterialResponse>> getGroupMaterials(
      String groupId) async {
    final response = await runApiCall(
      () => _materialsApi.getGroupMaterialsApiV1GroupsGroupIdMaterialsGet(
          groupId: groupId),
    );

    return response.data?.toList() ?? <generated.MaterialResponse>[];
  }

  /// Скачивает файл материала (байты ответа).
  Future<List<int>> downloadMaterial(String materialId) async {
    final response = await runApiCall(
      () => _apiClient.dio.get<List<int>>(
        '/api/v1/materials/$materialId/download',
        options: Options(responseType: ResponseType.bytes),
      ),
    );

    return response.data ?? <int>[];
  }

  /// Загружает задания группы с офлайн-кэшем.
  Future<CachedResult<List<generated.AssignmentResponse>>> getGroupAssignments({
    required String cacheScope,
    required String groupId,
  }) async {
    final String key = 'assignments.$cacheScope.$groupId';

    try {
      final response = await runApiCall(
        () =>
            _assignmentsApi.getGroupAssignmentsApiV1GroupsGroupIdAssignmentsGet(
                groupId: groupId),
      );
      final List<generated.AssignmentResponse> items =
          response.data?.toList() ?? <generated.AssignmentResponse>[];
      await _cache.writeModels<generated.AssignmentResponse>(
        key,
        items,
        const FullType(generated.AssignmentResponse),
      );

      return CachedResult<List<generated.AssignmentResponse>>(data: items);
    } on ApiException catch (error) {
      if (!error.isTransportError) {
        rethrow;
      }

      final List<generated.AssignmentResponse>? cached =
          await _cache.readModels<generated.AssignmentResponse>(
        key,
        const FullType(generated.AssignmentResponse),
      );

      if (cached == null) {
        rethrow;
      }

      return CachedResult<List<generated.AssignmentResponse>>(
          data: cached, fromCache: true);
    }
  }

  /// Загружает собственную сдачу студента с офлайн-кэшем.
  Future<CachedResult<generated.SubmissionResponse?>> getOwnSubmission({
    required String cacheScope,
    required String assignmentId,
  }) async {
    final String key = 'submission.$cacheScope.$assignmentId';

    try {
      final response = await runApiCall(
        () => _assignmentsApi
            .getMyAssignmentSubmissionApiV1AssignmentsAssignmentIdSubmissionGet(
          assignmentId: assignmentId,
        ),
      );
      final generated.SubmissionResponse? submission = response.data;
      await _cache.writeModel<generated.SubmissionResponse>(
        key,
        submission,
        const FullType(generated.SubmissionResponse),
      );

      return CachedResult<generated.SubmissionResponse?>(data: submission);
    } on ApiException catch (error) {
      if (error.statusCode == 404 || error.code == 'not_found') {
        await _cache.writeModel<generated.SubmissionResponse>(
          key,
          null,
          const FullType(generated.SubmissionResponse),
        );

        return const CachedResult<generated.SubmissionResponse?>(data: null);
      }

      if (!error.isTransportError) {
        rethrow;
      }

      final CachedValue<generated.SubmissionResponse> cached =
          await _cache.readModel<generated.SubmissionResponse>(
        key,
        const FullType(generated.SubmissionResponse),
      );

      if (!cached.found) {
        rethrow;
      }

      return CachedResult<generated.SubmissionResponse?>(
          data: cached.value, fromCache: true);
    }
  }

  /// Отправляет решение задания (текст и/или файл).
  Future<generated.SubmissionResponse> submitAssignment({
    required String assignmentId,
    String? textAnswer,
    String? filename,
    List<int>? fileBytes,
  }) async {
    final MultipartFile? file = fileBytes == null || filename == null
        ? null
        : MultipartFile.fromBytes(fileBytes, filename: filename);
    final response = await runApiCall(
      () => _assignmentsApi
          .postAssignmentSubmissionApiV1AssignmentsAssignmentIdSubmissionPost(
        assignmentId: assignmentId,
        textAnswer: textAnswer,
        file: file,
      ),
    );

    return response.data!;
  }

  /// Загружает все сдачи задания для проверки преподавателем.
  Future<List<generated.SubmissionResponse>> getAssignmentSubmissions(
      String assignmentId) async {
    final response = await runApiCall(
      () => _assignmentsApi
          .getAssignmentSubmissionsApiV1AssignmentsAssignmentIdSubmissionsGet(
        assignmentId: assignmentId,
      ),
    );

    return response.data?.toList() ?? <generated.SubmissionResponse>[];
  }

  /// Скачивает файл сдачи задания.
  Future<List<int>> downloadSubmissionFile(String submissionId) async {
    final response = await runApiCall(
      () => _apiClient.dio.get<List<int>>(
        '/api/v1/submissions/$submissionId/file',
        options: Options(responseType: ResponseType.bytes),
      ),
    );

    return response.data ?? <int>[];
  }

  /// Выставляет оценку и комментарий по сдаче.
  Future<generated.SubmissionResponse> gradeSubmission({
    required String submissionId,
    required int score,
    String? feedback,
  }) async {
    final generated.SubmissionGradeRequest request =
        generated.SubmissionGradeRequest(
      (generated.SubmissionGradeRequestBuilder builder) => builder
        ..score = score
        ..feedback = feedback,
    );
    final response = await runApiCall(
      () => _assignmentsApi
          .patchSubmissionGradeApiV1SubmissionsSubmissionIdGradePatch(
        submissionId: submissionId,
        submissionGradeRequest: request,
      ),
    );

    return response.data!;
  }

  /// Создаёт задание в группе.
  Future<generated.AssignmentResponse> createAssignment({
    required String groupId,
    required String title,
    String? description,
    required DateTime dueAt,
    required int maxScore,
    required bool allowLate,
  }) async {
    final generated.AssignmentCreateRequest request =
        generated.AssignmentCreateRequest(
      (generated.AssignmentCreateRequestBuilder builder) => builder
        ..title = title
        ..description = description
        ..dueAt = dueAt
        ..maxScore = maxScore
        ..allowLate = allowLate,
    );
    final response = await runApiCall(
      () =>
          _assignmentsApi.postGroupAssignmentApiV1GroupsGroupIdAssignmentsPost(
        groupId: groupId,
        assignmentCreateRequest: request,
      ),
    );

    return response.data!;
  }

  /// Загружает тесты группы.
  Future<List<generated.QuizResponse>> getGroupQuizzes(String groupId) async {
    final response = await runApiCall(
      () => _quizzesApi.getGroupQuizzesApiV1GroupsGroupIdQuizzesGet(
          groupId: groupId),
    );

    return response.data?.toList() ?? <generated.QuizResponse>[];
  }

  /// Загружает детальную карточку теста с вопросами (для преподавателя).
  Future<generated.QuizDetailResponse> getQuizDetail(String quizId) async {
    final response = await runApiCall(
      () => _quizzesApi.getQuizApiV1QuizzesQuizIdGet(quizId: quizId),
    );

    return response.data!;
  }

  /// Стартует или возобновляет попытку прохождения теста.
  Future<generated.QuizAttemptStartResponse> startQuizAttempt(
      String quizId) async {
    final response = await runApiCall(
      () => _quizzesApi.postQuizAttemptApiV1QuizzesQuizIdAttemptsPost(
          quizId: quizId),
    );

    return response.data!;
  }

  /// Отправляет ответы на попытку теста.
  Future<generated.QuizAttemptResultResponse> submitQuizAttempt({
    required String attemptId,
    required Map<String, dynamic> answers,
  }) async {
    final generated.QuizAttemptSubmitRequest request =
        generated.QuizAttemptSubmitRequest(
      (generated.QuizAttemptSubmitRequestBuilder builder) =>
          builder..answers = JsonObject(answers),
    );
    final response = await runApiCall(
      () =>
          _quizzesApi.postQuizAttemptSubmitApiV1QuizAttemptsAttemptIdSubmitPost(
        attemptId: attemptId,
        quizAttemptSubmitRequest: request,
      ),
    );

    return response.data!;
  }
}
