//
// AUTO-GENERATED FILE, DO NOT MODIFY!
//

import 'dart:async';

import 'package:built_value/json_object.dart';
import 'package:built_value/serializer.dart';
import 'package:dio/dio.dart';

import 'package:built_collection/built_collection.dart';
import 'package:studyhub_api/src/api_util.dart';
import 'package:studyhub_api/src/model/http_validation_error.dart';
import 'package:studyhub_api/src/model/quiz_attempt_result_response.dart';
import 'package:studyhub_api/src/model/quiz_attempt_start_response.dart';
import 'package:studyhub_api/src/model/quiz_attempt_submit_request.dart';
import 'package:studyhub_api/src/model/quiz_detail_response.dart';
import 'package:studyhub_api/src/model/quiz_response.dart';

class LearningQuizzesApi {

  final Dio _dio;

  final Serializers _serializers;

  const LearningQuizzesApi(this._dio, this._serializers);

  /// Тесты группы
  /// Возвращает тесты группы с учётом роли пользователя.  Args:     group_id: UUID группы.     current_user: Сотрудник или активный студент группы.     session: Асинхронная сессия SQLAlchemy.  Returns:     list[QuizResponse]: Тесты группы; студент видит только опубликованные.  Raises:     NotFoundError: Если группа недоступна пользователю.     ForbiddenError: Если роль не имеет доступа к тестам.  Notes:     Правильные ответы и вопросы в список не входят.  Examples:     &gt;&gt;&gt; response &#x3D; client.get(f\&quot;/api/v1/groups/{group_id}/quizzes\&quot;, headers&#x3D;headers)
  ///
  /// Parameters:
  /// * [groupId] 
  /// * [cancelToken] - A [CancelToken] that can be used to cancel the operation
  /// * [headers] - Can be used to add additional headers to the request
  /// * [extras] - Can be used to add flags to the request
  /// * [validateStatus] - A [ValidateStatus] callback that can be used to determine request success based on the HTTP status of the response
  /// * [onSendProgress] - A [ProgressCallback] that can be used to get the send progress
  /// * [onReceiveProgress] - A [ProgressCallback] that can be used to get the receive progress
  ///
  /// Returns a [Future] containing a [Response] with a [BuiltList<QuizResponse>] as data
  /// Throws [DioException] if API call or serialization fails
  Future<Response<BuiltList<QuizResponse>>> getGroupQuizzesApiV1GroupsGroupIdQuizzesGet({ 
    required String groupId,
    CancelToken? cancelToken,
    Map<String, dynamic>? headers,
    Map<String, dynamic>? extra,
    ValidateStatus? validateStatus,
    ProgressCallback? onSendProgress,
    ProgressCallback? onReceiveProgress,
  }) async {
    final _path = r'/api/v1/groups/{group_id}/quizzes'.replaceAll('{' r'group_id' '}', encodeQueryParameter(_serializers, groupId, const FullType(String)).toString());
    final _options = Options(
      method: r'GET',
      headers: <String, dynamic>{
        ...?headers,
      },
      extra: <String, dynamic>{
        'secure': <Map<String, String>>[],
        ...?extra,
      },
      validateStatus: validateStatus,
    );

    final _response = await _dio.request<Object>(
      _path,
      options: _options,
      cancelToken: cancelToken,
      onSendProgress: onSendProgress,
      onReceiveProgress: onReceiveProgress,
    );

    BuiltList<QuizResponse>? _responseData;

    try {
      final rawResponse = _response.data;
      _responseData = rawResponse == null ? null : _serializers.deserialize(
        rawResponse,
        specifiedType: const FullType(BuiltList, [FullType(QuizResponse)]),
      ) as BuiltList<QuizResponse>;

    } catch (error, stackTrace) {
      throw DioException(
        requestOptions: _response.requestOptions,
        response: _response,
        type: DioExceptionType.unknown,
        error: error,
        stackTrace: stackTrace,
      );
    }

    return Response<BuiltList<QuizResponse>>(
      data: _responseData,
      headers: _response.headers,
      isRedirect: _response.isRedirect,
      requestOptions: _response.requestOptions,
      redirects: _response.redirects,
      statusCode: _response.statusCode,
      statusMessage: _response.statusMessage,
      extra: _response.extra,
    );
  }

  /// Тест с вопросами
  /// Возвращает тест с вопросами и правильными ответами для сотрудника.  Args:     quiz_id: UUID теста.     current_user: Преподаватель группы или управляющий сотрудник.     session: Асинхронная сессия SQLAlchemy.  Returns:     QuizDetailResponse: Тест и его вопросы с правильными ответами.  Raises:     NotFoundError: Если тест или группа не видимы.     ForbiddenError: Если нет прав на просмотр вопросов теста.  Notes:     Студентам полный тест недоступен.  Examples:     &gt;&gt;&gt; response &#x3D; client.get(f\&quot;/api/v1/quizzes/{quiz_id}\&quot;, headers&#x3D;teacher_headers)
  ///
  /// Parameters:
  /// * [quizId] 
  /// * [cancelToken] - A [CancelToken] that can be used to cancel the operation
  /// * [headers] - Can be used to add additional headers to the request
  /// * [extras] - Can be used to add flags to the request
  /// * [validateStatus] - A [ValidateStatus] callback that can be used to determine request success based on the HTTP status of the response
  /// * [onSendProgress] - A [ProgressCallback] that can be used to get the send progress
  /// * [onReceiveProgress] - A [ProgressCallback] that can be used to get the receive progress
  ///
  /// Returns a [Future] containing a [Response] with a [QuizDetailResponse] as data
  /// Throws [DioException] if API call or serialization fails
  Future<Response<QuizDetailResponse>> getQuizApiV1QuizzesQuizIdGet({ 
    required String quizId,
    CancelToken? cancelToken,
    Map<String, dynamic>? headers,
    Map<String, dynamic>? extra,
    ValidateStatus? validateStatus,
    ProgressCallback? onSendProgress,
    ProgressCallback? onReceiveProgress,
  }) async {
    final _path = r'/api/v1/quizzes/{quiz_id}'.replaceAll('{' r'quiz_id' '}', encodeQueryParameter(_serializers, quizId, const FullType(String)).toString());
    final _options = Options(
      method: r'GET',
      headers: <String, dynamic>{
        ...?headers,
      },
      extra: <String, dynamic>{
        'secure': <Map<String, String>>[],
        ...?extra,
      },
      validateStatus: validateStatus,
    );

    final _response = await _dio.request<Object>(
      _path,
      options: _options,
      cancelToken: cancelToken,
      onSendProgress: onSendProgress,
      onReceiveProgress: onReceiveProgress,
    );

    QuizDetailResponse? _responseData;

    try {
      final rawResponse = _response.data;
      _responseData = rawResponse == null ? null : _serializers.deserialize(
        rawResponse,
        specifiedType: const FullType(QuizDetailResponse),
      ) as QuizDetailResponse;

    } catch (error, stackTrace) {
      throw DioException(
        requestOptions: _response.requestOptions,
        response: _response,
        type: DioExceptionType.unknown,
        error: error,
        stackTrace: stackTrace,
      );
    }

    return Response<QuizDetailResponse>(
      data: _responseData,
      headers: _response.headers,
      isRedirect: _response.isRedirect,
      requestOptions: _response.requestOptions,
      redirects: _response.redirects,
      statusCode: _response.statusCode,
      statusMessage: _response.statusMessage,
      extra: _response.extra,
    );
  }

  /// Старт попытки теста
  /// Начинает попытку прохождения теста или возвращает активную.  Args:     request: Текущий HTTP-запрос для rate limiting.     response: Объект ответа для заголовков &#x60;X-RateLimit-*&#x60;.     quiz_id: UUID теста.     current_user: Активный студент группы теста.     session: Асинхронная сессия SQLAlchemy.  Returns:     QuizAttemptStartResponse: Попытка с вопросами без правильных ответов.  Raises:     RateLimitError: При превышении лимита &#x60;rl:quiz:start:{user_id}&#x60;.     NotFoundError: Если тест не найден или студент не в группе.     ConflictError: Если тест не опубликован, окно закрыто, лимит попыток         исчерпан или нет вопросов.  Notes:     Правильные ответы студенту не отдаются; повторный старт возвращает     активную неистёкшую попытку.  Examples:     &gt;&gt;&gt; response &#x3D; client.post(f\&quot;/api/v1/quizzes/{quiz_id}/attempts\&quot;, headers&#x3D;student_headers)
  ///
  /// Parameters:
  /// * [quizId] 
  /// * [cancelToken] - A [CancelToken] that can be used to cancel the operation
  /// * [headers] - Can be used to add additional headers to the request
  /// * [extras] - Can be used to add flags to the request
  /// * [validateStatus] - A [ValidateStatus] callback that can be used to determine request success based on the HTTP status of the response
  /// * [onSendProgress] - A [ProgressCallback] that can be used to get the send progress
  /// * [onReceiveProgress] - A [ProgressCallback] that can be used to get the receive progress
  ///
  /// Returns a [Future] containing a [Response] with a [QuizAttemptStartResponse] as data
  /// Throws [DioException] if API call or serialization fails
  Future<Response<QuizAttemptStartResponse>> postQuizAttemptApiV1QuizzesQuizIdAttemptsPost({ 
    required String quizId,
    CancelToken? cancelToken,
    Map<String, dynamic>? headers,
    Map<String, dynamic>? extra,
    ValidateStatus? validateStatus,
    ProgressCallback? onSendProgress,
    ProgressCallback? onReceiveProgress,
  }) async {
    final _path = r'/api/v1/quizzes/{quiz_id}/attempts'.replaceAll('{' r'quiz_id' '}', encodeQueryParameter(_serializers, quizId, const FullType(String)).toString());
    final _options = Options(
      method: r'POST',
      headers: <String, dynamic>{
        ...?headers,
      },
      extra: <String, dynamic>{
        'secure': <Map<String, String>>[],
        ...?extra,
      },
      validateStatus: validateStatus,
    );

    final _response = await _dio.request<Object>(
      _path,
      options: _options,
      cancelToken: cancelToken,
      onSendProgress: onSendProgress,
      onReceiveProgress: onReceiveProgress,
    );

    QuizAttemptStartResponse? _responseData;

    try {
      final rawResponse = _response.data;
      _responseData = rawResponse == null ? null : _serializers.deserialize(
        rawResponse,
        specifiedType: const FullType(QuizAttemptStartResponse),
      ) as QuizAttemptStartResponse;

    } catch (error, stackTrace) {
      throw DioException(
        requestOptions: _response.requestOptions,
        response: _response,
        type: DioExceptionType.unknown,
        error: error,
        stackTrace: stackTrace,
      );
    }

    return Response<QuizAttemptStartResponse>(
      data: _responseData,
      headers: _response.headers,
      isRedirect: _response.isRedirect,
      requestOptions: _response.requestOptions,
      redirects: _response.redirects,
      statusCode: _response.statusCode,
      statusMessage: _response.statusMessage,
      extra: _response.extra,
    );
  }

  /// Завершение попытки теста
  /// Завершает попытку теста и автоматически проверяет ответы.  Args:     attempt_id: UUID попытки.     payload: Ответы студента по UUID вопросов.     current_user: Студент-владелец попытки.     session: Асинхронная сессия SQLAlchemy.  Returns:     QuizAttemptResultResponse: Результат попытки без правильных ответов.  Raises:     NotFoundError: Если попытка не найдена или принадлежит другому студенту.     ConflictError: Если попытка уже завершена (&#x60;attempt_already_completed&#x60;)         или истекла (&#x60;attempt_expired&#x60;).  Notes:     Автопроверка поддерживает &#x60;single_choice&#x60;, &#x60;multiple_choice&#x60; (без     частичного балла) и &#x60;short_text&#x60;.  Examples:     &gt;&gt;&gt; response &#x3D; client.post(     ...     f\&quot;/api/v1/quiz-attempts/{attempt_id}/submit\&quot;,     ...     json&#x3D;{\&quot;answers\&quot;: {\&quot;&lt;question_id&gt;\&quot;: \&quot;Python\&quot;}},     ...     headers&#x3D;student_headers,     ... )
  ///
  /// Parameters:
  /// * [attemptId] 
  /// * [quizAttemptSubmitRequest] 
  /// * [cancelToken] - A [CancelToken] that can be used to cancel the operation
  /// * [headers] - Can be used to add additional headers to the request
  /// * [extras] - Can be used to add flags to the request
  /// * [validateStatus] - A [ValidateStatus] callback that can be used to determine request success based on the HTTP status of the response
  /// * [onSendProgress] - A [ProgressCallback] that can be used to get the send progress
  /// * [onReceiveProgress] - A [ProgressCallback] that can be used to get the receive progress
  ///
  /// Returns a [Future] containing a [Response] with a [QuizAttemptResultResponse] as data
  /// Throws [DioException] if API call or serialization fails
  Future<Response<QuizAttemptResultResponse>> postQuizAttemptSubmitApiV1QuizAttemptsAttemptIdSubmitPost({ 
    required String attemptId,
    required QuizAttemptSubmitRequest quizAttemptSubmitRequest,
    CancelToken? cancelToken,
    Map<String, dynamic>? headers,
    Map<String, dynamic>? extra,
    ValidateStatus? validateStatus,
    ProgressCallback? onSendProgress,
    ProgressCallback? onReceiveProgress,
  }) async {
    final _path = r'/api/v1/quiz-attempts/{attempt_id}/submit'.replaceAll('{' r'attempt_id' '}', encodeQueryParameter(_serializers, attemptId, const FullType(String)).toString());
    final _options = Options(
      method: r'POST',
      headers: <String, dynamic>{
        ...?headers,
      },
      extra: <String, dynamic>{
        'secure': <Map<String, String>>[],
        ...?extra,
      },
      contentType: 'application/json',
      validateStatus: validateStatus,
    );

    dynamic _bodyData;

    try {
      const _type = FullType(QuizAttemptSubmitRequest);
      _bodyData = _serializers.serialize(quizAttemptSubmitRequest, specifiedType: _type);

    } catch(error, stackTrace) {
      throw DioException(
         requestOptions: _options.compose(
          _dio.options,
          _path,
        ),
        type: DioExceptionType.unknown,
        error: error,
        stackTrace: stackTrace,
      );
    }

    final _response = await _dio.request<Object>(
      _path,
      data: _bodyData,
      options: _options,
      cancelToken: cancelToken,
      onSendProgress: onSendProgress,
      onReceiveProgress: onReceiveProgress,
    );

    QuizAttemptResultResponse? _responseData;

    try {
      final rawResponse = _response.data;
      _responseData = rawResponse == null ? null : _serializers.deserialize(
        rawResponse,
        specifiedType: const FullType(QuizAttemptResultResponse),
      ) as QuizAttemptResultResponse;

    } catch (error, stackTrace) {
      throw DioException(
        requestOptions: _response.requestOptions,
        response: _response,
        type: DioExceptionType.unknown,
        error: error,
        stackTrace: stackTrace,
      );
    }

    return Response<QuizAttemptResultResponse>(
      data: _responseData,
      headers: _response.headers,
      isRedirect: _response.isRedirect,
      requestOptions: _response.requestOptions,
      redirects: _response.redirects,
      statusCode: _response.statusCode,
      statusMessage: _response.statusMessage,
      extra: _response.extra,
    );
  }

}
