//
// AUTO-GENERATED FILE, DO NOT MODIFY!
//

import 'dart:async';

import 'package:built_value/json_object.dart';
import 'package:built_value/serializer.dart';
import 'package:dio/dio.dart';

import 'package:built_collection/built_collection.dart';
import 'package:built_value/json_object.dart';
import 'package:studyhub_api/src/api_util.dart';
import 'package:studyhub_api/src/model/assignment_create_request.dart';
import 'package:studyhub_api/src/model/assignment_response.dart';
import 'package:studyhub_api/src/model/http_validation_error.dart';
import 'package:studyhub_api/src/model/submission_grade_request.dart';
import 'package:studyhub_api/src/model/submission_response.dart';

class LearningAssignmentsApi {

  final Dio _dio;

  final Serializers _serializers;

  const LearningAssignmentsApi(this._dio, this._serializers);

  /// Сдачи задания
  /// Возвращает сдачи задания для преподавателя или управляющего сотрудника.  Args:     assignment_id: UUID задания.     current_user: Преподаватель группы или управляющий сотрудник.     session: Асинхронная сессия SQLAlchemy.  Returns:     list[SubmissionResponse]: Сдачи в порядке отправки.  Raises:     NotFoundError: Если задание не найдено или группа не видима.     ForbiddenError: Если нет прав на просмотр сдач группы.  Notes:     Студенты и родители чужие сдачи не видят.  Examples:     &gt;&gt;&gt; response &#x3D; client.get(f\&quot;/api/v1/assignments/{assignment_id}/submissions\&quot;, headers&#x3D;headers)
  ///
  /// Parameters:
  /// * [assignmentId] 
  /// * [cancelToken] - A [CancelToken] that can be used to cancel the operation
  /// * [headers] - Can be used to add additional headers to the request
  /// * [extras] - Can be used to add flags to the request
  /// * [validateStatus] - A [ValidateStatus] callback that can be used to determine request success based on the HTTP status of the response
  /// * [onSendProgress] - A [ProgressCallback] that can be used to get the send progress
  /// * [onReceiveProgress] - A [ProgressCallback] that can be used to get the receive progress
  ///
  /// Returns a [Future] containing a [Response] with a [BuiltList<SubmissionResponse>] as data
  /// Throws [DioException] if API call or serialization fails
  Future<Response<BuiltList<SubmissionResponse>>> getAssignmentSubmissionsApiV1AssignmentsAssignmentIdSubmissionsGet({ 
    required String assignmentId,
    CancelToken? cancelToken,
    Map<String, dynamic>? headers,
    Map<String, dynamic>? extra,
    ValidateStatus? validateStatus,
    ProgressCallback? onSendProgress,
    ProgressCallback? onReceiveProgress,
  }) async {
    final _path = r'/api/v1/assignments/{assignment_id}/submissions'.replaceAll('{' r'assignment_id' '}', encodeQueryParameter(_serializers, assignmentId, const FullType(String)).toString());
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

    BuiltList<SubmissionResponse>? _responseData;

    try {
      final rawResponse = _response.data;
      _responseData = rawResponse == null ? null : _serializers.deserialize(
        rawResponse,
        specifiedType: const FullType(BuiltList, [FullType(SubmissionResponse)]),
      ) as BuiltList<SubmissionResponse>;

    } catch (error, stackTrace) {
      throw DioException(
        requestOptions: _response.requestOptions,
        response: _response,
        type: DioExceptionType.unknown,
        error: error,
        stackTrace: stackTrace,
      );
    }

    return Response<BuiltList<SubmissionResponse>>(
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

  /// Задания группы
  /// Возвращает задания группы, доступные пользователю.  Args:     group_id: UUID группы.     current_user: Сотрудник или активный студент группы.     session: Асинхронная сессия SQLAlchemy.  Returns:     list[AssignmentResponse]: Задания группы по сроку сдачи.  Raises:     NotFoundError: Если группа недоступна пользователю.     ForbiddenError: Если роль не имеет доступа к заданиям.  Notes:     Родители и посторонние студенты получают отказ.  Examples:     &gt;&gt;&gt; response &#x3D; client.get(f\&quot;/api/v1/groups/{group_id}/assignments\&quot;, headers&#x3D;headers)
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
  /// Returns a [Future] containing a [Response] with a [BuiltList<AssignmentResponse>] as data
  /// Throws [DioException] if API call or serialization fails
  Future<Response<BuiltList<AssignmentResponse>>> getGroupAssignmentsApiV1GroupsGroupIdAssignmentsGet({ 
    required String groupId,
    CancelToken? cancelToken,
    Map<String, dynamic>? headers,
    Map<String, dynamic>? extra,
    ValidateStatus? validateStatus,
    ProgressCallback? onSendProgress,
    ProgressCallback? onReceiveProgress,
  }) async {
    final _path = r'/api/v1/groups/{group_id}/assignments'.replaceAll('{' r'group_id' '}', encodeQueryParameter(_serializers, groupId, const FullType(String)).toString());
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

    BuiltList<AssignmentResponse>? _responseData;

    try {
      final rawResponse = _response.data;
      _responseData = rawResponse == null ? null : _serializers.deserialize(
        rawResponse,
        specifiedType: const FullType(BuiltList, [FullType(AssignmentResponse)]),
      ) as BuiltList<AssignmentResponse>;

    } catch (error, stackTrace) {
      throw DioException(
        requestOptions: _response.requestOptions,
        response: _response,
        type: DioExceptionType.unknown,
        error: error,
        stackTrace: stackTrace,
      );
    }

    return Response<BuiltList<AssignmentResponse>>(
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

  /// Своя сдача задания
  /// Возвращает собственную сдачу студента по заданию.  Args:     assignment_id: UUID задания.     current_user: Активный студент группы задания.     session: Асинхронная сессия SQLAlchemy.  Returns:     SubmissionResponse: Собственная сдача студента.  Raises:     NotFoundError: Если задание не найдено, студент не в группе или сдачи нет.  Notes:     Используется студентом для просмотра статуса и оценки.  Examples:     &gt;&gt;&gt; response &#x3D; client.get(f\&quot;/api/v1/assignments/{assignment_id}/submission\&quot;, headers&#x3D;student_headers)
  ///
  /// Parameters:
  /// * [assignmentId] 
  /// * [cancelToken] - A [CancelToken] that can be used to cancel the operation
  /// * [headers] - Can be used to add additional headers to the request
  /// * [extras] - Can be used to add flags to the request
  /// * [validateStatus] - A [ValidateStatus] callback that can be used to determine request success based on the HTTP status of the response
  /// * [onSendProgress] - A [ProgressCallback] that can be used to get the send progress
  /// * [onReceiveProgress] - A [ProgressCallback] that can be used to get the receive progress
  ///
  /// Returns a [Future] containing a [Response] with a [SubmissionResponse] as data
  /// Throws [DioException] if API call or serialization fails
  Future<Response<SubmissionResponse>> getMyAssignmentSubmissionApiV1AssignmentsAssignmentIdSubmissionGet({ 
    required String assignmentId,
    CancelToken? cancelToken,
    Map<String, dynamic>? headers,
    Map<String, dynamic>? extra,
    ValidateStatus? validateStatus,
    ProgressCallback? onSendProgress,
    ProgressCallback? onReceiveProgress,
  }) async {
    final _path = r'/api/v1/assignments/{assignment_id}/submission'.replaceAll('{' r'assignment_id' '}', encodeQueryParameter(_serializers, assignmentId, const FullType(String)).toString());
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

    SubmissionResponse? _responseData;

    try {
      final rawResponse = _response.data;
      _responseData = rawResponse == null ? null : _serializers.deserialize(
        rawResponse,
        specifiedType: const FullType(SubmissionResponse),
      ) as SubmissionResponse;

    } catch (error, stackTrace) {
      throw DioException(
        requestOptions: _response.requestOptions,
        response: _response,
        type: DioExceptionType.unknown,
        error: error,
        stackTrace: stackTrace,
      );
    }

    return Response<SubmissionResponse>(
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

  /// Скачивание файла сдачи
  /// Отдаёт файл сдачи задания преподавателю или студенту-владельцу.  Args:     submission_id: UUID сдачи.     current_user: Преподаватель/управляющий сотрудник или студент-владелец.     session: Асинхронная сессия SQLAlchemy.  Returns:     Response: Файл с безопасными заголовками скачивания.  Raises:     NotFoundError: Если сдача/файл не найдены или чужой студент пытается         скачать файл.     ForbiddenError: Если роль не имеет доступа к файлам сдач.  Notes:     Родители файлы сдач не видят.  Examples:     &gt;&gt;&gt; response &#x3D; client.get(f\&quot;/api/v1/submissions/{submission_id}/file\&quot;, headers&#x3D;headers)
  ///
  /// Parameters:
  /// * [submissionId] 
  /// * [cancelToken] - A [CancelToken] that can be used to cancel the operation
  /// * [headers] - Can be used to add additional headers to the request
  /// * [extras] - Can be used to add flags to the request
  /// * [validateStatus] - A [ValidateStatus] callback that can be used to determine request success based on the HTTP status of the response
  /// * [onSendProgress] - A [ProgressCallback] that can be used to get the send progress
  /// * [onReceiveProgress] - A [ProgressCallback] that can be used to get the receive progress
  ///
  /// Returns a [Future] containing a [Response] with a [JsonObject] as data
  /// Throws [DioException] if API call or serialization fails
  Future<Response<JsonObject>> getSubmissionFileApiV1SubmissionsSubmissionIdFileGet({ 
    required String submissionId,
    CancelToken? cancelToken,
    Map<String, dynamic>? headers,
    Map<String, dynamic>? extra,
    ValidateStatus? validateStatus,
    ProgressCallback? onSendProgress,
    ProgressCallback? onReceiveProgress,
  }) async {
    final _path = r'/api/v1/submissions/{submission_id}/file'.replaceAll('{' r'submission_id' '}', encodeQueryParameter(_serializers, submissionId, const FullType(String)).toString());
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

    JsonObject? _responseData;

    try {
      final rawResponse = _response.data;
      _responseData = rawResponse == null ? null : _serializers.deserialize(
        rawResponse,
        specifiedType: const FullType(JsonObject),
      ) as JsonObject;

    } catch (error, stackTrace) {
      throw DioException(
        requestOptions: _response.requestOptions,
        response: _response,
        type: DioExceptionType.unknown,
        error: error,
        stackTrace: stackTrace,
      );
    }

    return Response<JsonObject>(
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

  /// Оценивание сдачи задания
  /// Оценивает сдачу задания.  Args:     submission_id: UUID сдачи.     payload: Балл и обратная связь.     current_user: Преподаватель группы или управляющий сотрудник.     session: Асинхронная сессия SQLAlchemy.  Returns:     SubmissionResponse: Оценённая сдача.  Raises:     NotFoundError: Если сдача или задание не найдены.     ForbiddenError: Если нет прав на оценивание.     UnprocessableError: Если балл вне диапазона &#x60;0..max_score&#x60;.  Notes:     Ставит статус &#x60;graded&#x60; и пишет событие &#x60;assignment.graded&#x60; в outbox.  Examples:     &gt;&gt;&gt; response &#x3D; client.patch(     ...     f\&quot;/api/v1/submissions/{submission_id}/grade\&quot;,     ...     json&#x3D;{\&quot;score\&quot;: 9, \&quot;feedback\&quot;: \&quot;Отлично\&quot;},     ...     headers&#x3D;teacher_headers,     ... )
  ///
  /// Parameters:
  /// * [submissionId] 
  /// * [submissionGradeRequest] 
  /// * [cancelToken] - A [CancelToken] that can be used to cancel the operation
  /// * [headers] - Can be used to add additional headers to the request
  /// * [extras] - Can be used to add flags to the request
  /// * [validateStatus] - A [ValidateStatus] callback that can be used to determine request success based on the HTTP status of the response
  /// * [onSendProgress] - A [ProgressCallback] that can be used to get the send progress
  /// * [onReceiveProgress] - A [ProgressCallback] that can be used to get the receive progress
  ///
  /// Returns a [Future] containing a [Response] with a [SubmissionResponse] as data
  /// Throws [DioException] if API call or serialization fails
  Future<Response<SubmissionResponse>> patchSubmissionGradeApiV1SubmissionsSubmissionIdGradePatch({ 
    required String submissionId,
    required SubmissionGradeRequest submissionGradeRequest,
    CancelToken? cancelToken,
    Map<String, dynamic>? headers,
    Map<String, dynamic>? extra,
    ValidateStatus? validateStatus,
    ProgressCallback? onSendProgress,
    ProgressCallback? onReceiveProgress,
  }) async {
    final _path = r'/api/v1/submissions/{submission_id}/grade'.replaceAll('{' r'submission_id' '}', encodeQueryParameter(_serializers, submissionId, const FullType(String)).toString());
    final _options = Options(
      method: r'PATCH',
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
      const _type = FullType(SubmissionGradeRequest);
      _bodyData = _serializers.serialize(submissionGradeRequest, specifiedType: _type);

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

    SubmissionResponse? _responseData;

    try {
      final rawResponse = _response.data;
      _responseData = rawResponse == null ? null : _serializers.deserialize(
        rawResponse,
        specifiedType: const FullType(SubmissionResponse),
      ) as SubmissionResponse;

    } catch (error, stackTrace) {
      throw DioException(
        requestOptions: _response.requestOptions,
        response: _response,
        type: DioExceptionType.unknown,
        error: error,
        stackTrace: stackTrace,
      );
    }

    return Response<SubmissionResponse>(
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

  /// Сдача задания студентом
  /// Создаёт или перезаписывает сдачу задания студентом.  Args:     request: Текущий HTTP-запрос для rate limiting.     response: Объект ответа для заголовков &#x60;X-RateLimit-*&#x60;.     assignment_id: UUID задания.     text_answer: Необязательный текстовый ответ.     file: Необязательный файл сдачи.     current_user: Активный студент группы задания.     session: Асинхронная сессия SQLAlchemy.  Returns:     SubmissionResponse: Созданная или обновлённая сдача.  Raises:     RateLimitError: При превышении лимита &#x60;rl:upload:{user_id}&#x60; (для файла).     NotFoundError: Если задание не найдено или студент не зачислен в группу.     ConflictError: Если срок истёк без &#x60;allow_late&#x60; (&#x60;deadline_passed&#x60;)         или сдача уже оценена (&#x60;already_graded&#x60;).     UnprocessableError: Если не передан ни текст, ни файл.  Notes:     Повторная сдача до оценки перезаписывает содержимое; после оценки     возвращается &#x60;409 already_graded&#x60;.  Examples:     &gt;&gt;&gt; response &#x3D; client.post(     ...     f\&quot;/api/v1/assignments/{assignment_id}/submission\&quot;,     ...     data&#x3D;{\&quot;text_answer\&quot;: \&quot;Мой ответ\&quot;},     ...     headers&#x3D;student_headers,     ... )
  ///
  /// Parameters:
  /// * [assignmentId] 
  /// * [textAnswer] 
  /// * [file] 
  /// * [cancelToken] - A [CancelToken] that can be used to cancel the operation
  /// * [headers] - Can be used to add additional headers to the request
  /// * [extras] - Can be used to add flags to the request
  /// * [validateStatus] - A [ValidateStatus] callback that can be used to determine request success based on the HTTP status of the response
  /// * [onSendProgress] - A [ProgressCallback] that can be used to get the send progress
  /// * [onReceiveProgress] - A [ProgressCallback] that can be used to get the receive progress
  ///
  /// Returns a [Future] containing a [Response] with a [SubmissionResponse] as data
  /// Throws [DioException] if API call or serialization fails
  Future<Response<SubmissionResponse>> postAssignmentSubmissionApiV1AssignmentsAssignmentIdSubmissionPost({ 
    required String assignmentId,
    String? textAnswer,
    MultipartFile? file,
    CancelToken? cancelToken,
    Map<String, dynamic>? headers,
    Map<String, dynamic>? extra,
    ValidateStatus? validateStatus,
    ProgressCallback? onSendProgress,
    ProgressCallback? onReceiveProgress,
  }) async {
    final _path = r'/api/v1/assignments/{assignment_id}/submission'.replaceAll('{' r'assignment_id' '}', encodeQueryParameter(_serializers, assignmentId, const FullType(String)).toString());
    final _options = Options(
      method: r'POST',
      headers: <String, dynamic>{
        ...?headers,
      },
      extra: <String, dynamic>{
        'secure': <Map<String, String>>[],
        ...?extra,
      },
      contentType: 'multipart/form-data',
      validateStatus: validateStatus,
    );

    dynamic _bodyData;

    try {
      _bodyData = FormData.fromMap(<String, dynamic>{
        r'text_answer': encodeFormParameter(_serializers, textAnswer, const FullType(String)),
        r'file': file,
      });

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

    SubmissionResponse? _responseData;

    try {
      final rawResponse = _response.data;
      _responseData = rawResponse == null ? null : _serializers.deserialize(
        rawResponse,
        specifiedType: const FullType(SubmissionResponse),
      ) as SubmissionResponse;

    } catch (error, stackTrace) {
      throw DioException(
        requestOptions: _response.requestOptions,
        response: _response,
        type: DioExceptionType.unknown,
        error: error,
        stackTrace: stackTrace,
      );
    }

    return Response<SubmissionResponse>(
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

  /// Создание задания группы
  /// Создаёт задание группы.  Args:     group_id: UUID группы.     payload: Параметры задания.     current_user: Преподаватель группы или управляющий сотрудник.     session: Асинхронная сессия SQLAlchemy.  Returns:     AssignmentResponse: Созданное задание.  Raises:     NotFoundError: Если группа или тема плана не найдены.     ForbiddenError: Если нет прав на создание задания.     UnprocessableError: Если название пустое или тема плана чужая курсу.  Notes:     Для темы плана проверяется принадлежность курсу группы.  Examples:     &gt;&gt;&gt; response &#x3D; client.post(f\&quot;/api/v1/groups/{group_id}/assignments\&quot;, json&#x3D;{...}, headers&#x3D;headers)
  ///
  /// Parameters:
  /// * [groupId] 
  /// * [assignmentCreateRequest] 
  /// * [cancelToken] - A [CancelToken] that can be used to cancel the operation
  /// * [headers] - Can be used to add additional headers to the request
  /// * [extras] - Can be used to add flags to the request
  /// * [validateStatus] - A [ValidateStatus] callback that can be used to determine request success based on the HTTP status of the response
  /// * [onSendProgress] - A [ProgressCallback] that can be used to get the send progress
  /// * [onReceiveProgress] - A [ProgressCallback] that can be used to get the receive progress
  ///
  /// Returns a [Future] containing a [Response] with a [AssignmentResponse] as data
  /// Throws [DioException] if API call or serialization fails
  Future<Response<AssignmentResponse>> postGroupAssignmentApiV1GroupsGroupIdAssignmentsPost({ 
    required String groupId,
    required AssignmentCreateRequest assignmentCreateRequest,
    CancelToken? cancelToken,
    Map<String, dynamic>? headers,
    Map<String, dynamic>? extra,
    ValidateStatus? validateStatus,
    ProgressCallback? onSendProgress,
    ProgressCallback? onReceiveProgress,
  }) async {
    final _path = r'/api/v1/groups/{group_id}/assignments'.replaceAll('{' r'group_id' '}', encodeQueryParameter(_serializers, groupId, const FullType(String)).toString());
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
      const _type = FullType(AssignmentCreateRequest);
      _bodyData = _serializers.serialize(assignmentCreateRequest, specifiedType: _type);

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

    AssignmentResponse? _responseData;

    try {
      final rawResponse = _response.data;
      _responseData = rawResponse == null ? null : _serializers.deserialize(
        rawResponse,
        specifiedType: const FullType(AssignmentResponse),
      ) as AssignmentResponse;

    } catch (error, stackTrace) {
      throw DioException(
        requestOptions: _response.requestOptions,
        response: _response,
        type: DioExceptionType.unknown,
        error: error,
        stackTrace: stackTrace,
      );
    }

    return Response<AssignmentResponse>(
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
