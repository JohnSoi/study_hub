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
import 'package:studyhub_api/src/model/review_create_request.dart';
import 'package:studyhub_api/src/model/review_response.dart';
import 'package:studyhub_api/src/model/teacher_rating_response.dart';
import 'package:studyhub_api/src/model/teacher_rating_summary_response.dart';
import 'package:studyhub_api/src/model/teacher_rating_upsert_request.dart';

class FeedbackApi {

  final Dio _dio;

  final Serializers _serializers;

  const FeedbackApi(this._dio, this._serializers);

  /// Отзывы курса
  /// Возвращает отзывы курса с учётом роли пользователя.  Args:     course_id: UUID курса.     current_user: Аутентифицированный пользователь.     session: Асинхронная сессия SQLAlchemy.  Returns:     list[ReviewResponse]: Отзывы курса от новых к старым.  Raises:     NotFoundError: Если курс не найден или вне видимой области модератора.     ForbiddenError: Если роль не имеет доступа к списку отзывов.  Notes:     Студент видит только свои отзывы; администратор — все; директор и     менеджер — отзывы курсов видимых филиалов.  Examples:     &gt;&gt;&gt; response &#x3D; client.get(f\&quot;/api/v1/courses/{course_id}/reviews\&quot;, headers&#x3D;headers)
  ///
  /// Parameters:
  /// * [courseId] 
  /// * [cancelToken] - A [CancelToken] that can be used to cancel the operation
  /// * [headers] - Can be used to add additional headers to the request
  /// * [extras] - Can be used to add flags to the request
  /// * [validateStatus] - A [ValidateStatus] callback that can be used to determine request success based on the HTTP status of the response
  /// * [onSendProgress] - A [ProgressCallback] that can be used to get the send progress
  /// * [onReceiveProgress] - A [ProgressCallback] that can be used to get the receive progress
  ///
  /// Returns a [Future] containing a [Response] with a [BuiltList<ReviewResponse>] as data
  /// Throws [DioException] if API call or serialization fails
  Future<Response<BuiltList<ReviewResponse>>> getCourseReviewsApiV1CoursesCourseIdReviewsGet({ 
    required String courseId,
    CancelToken? cancelToken,
    Map<String, dynamic>? headers,
    Map<String, dynamic>? extra,
    ValidateStatus? validateStatus,
    ProgressCallback? onSendProgress,
    ProgressCallback? onReceiveProgress,
  }) async {
    final _path = r'/api/v1/courses/{course_id}/reviews'.replaceAll('{' r'course_id' '}', encodeQueryParameter(_serializers, courseId, const FullType(String)).toString());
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

    BuiltList<ReviewResponse>? _responseData;

    try {
      final rawResponse = _response.data;
      _responseData = rawResponse == null ? null : _serializers.deserialize(
        rawResponse,
        specifiedType: const FullType(BuiltList, [FullType(ReviewResponse)]),
      ) as BuiltList<ReviewResponse>;

    } catch (error, stackTrace) {
      throw DioException(
        requestOptions: _response.requestOptions,
        response: _response,
        type: DioExceptionType.unknown,
        error: error,
        stackTrace: stackTrace,
      );
    }

    return Response<BuiltList<ReviewResponse>>(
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

  /// Своя оценка преподавателя
  /// Возвращает собственную оценку студента для преподавателя.  Args:     teacher_id: UUID преподавателя.     current_user: Студент.     session: Асинхронная сессия SQLAlchemy.  Returns:     TeacherRatingResponse: Оценка студента.  Raises:     NotFoundError: Если преподаватель или оценка не найдены.     ForbiddenError: Если роль не студент.  Notes:     Студенты не видят чужие оценки.  Examples:     &gt;&gt;&gt; response &#x3D; client.get(f\&quot;/api/v1/teachers/{teacher_id}/rating\&quot;, headers&#x3D;student_headers)
  ///
  /// Parameters:
  /// * [teacherId] 
  /// * [cancelToken] - A [CancelToken] that can be used to cancel the operation
  /// * [headers] - Can be used to add additional headers to the request
  /// * [extras] - Can be used to add flags to the request
  /// * [validateStatus] - A [ValidateStatus] callback that can be used to determine request success based on the HTTP status of the response
  /// * [onSendProgress] - A [ProgressCallback] that can be used to get the send progress
  /// * [onReceiveProgress] - A [ProgressCallback] that can be used to get the receive progress
  ///
  /// Returns a [Future] containing a [Response] with a [TeacherRatingResponse] as data
  /// Throws [DioException] if API call or serialization fails
  Future<Response<TeacherRatingResponse>> getTeacherRatingApiV1TeachersTeacherIdRatingGet({ 
    required String teacherId,
    CancelToken? cancelToken,
    Map<String, dynamic>? headers,
    Map<String, dynamic>? extra,
    ValidateStatus? validateStatus,
    ProgressCallback? onSendProgress,
    ProgressCallback? onReceiveProgress,
  }) async {
    final _path = r'/api/v1/teachers/{teacher_id}/rating'.replaceAll('{' r'teacher_id' '}', encodeQueryParameter(_serializers, teacherId, const FullType(String)).toString());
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

    TeacherRatingResponse? _responseData;

    try {
      final rawResponse = _response.data;
      _responseData = rawResponse == null ? null : _serializers.deserialize(
        rawResponse,
        specifiedType: const FullType(TeacherRatingResponse),
      ) as TeacherRatingResponse;

    } catch (error, stackTrace) {
      throw DioException(
        requestOptions: _response.requestOptions,
        response: _response,
        type: DioExceptionType.unknown,
        error: error,
        stackTrace: stackTrace,
      );
    }

    return Response<TeacherRatingResponse>(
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

  /// Сводка оценок преподавателя
  /// Возвращает сводку оценок преподавателя по роли пользователя.  Args:     teacher_id: UUID преподавателя.     current_user: Аутентифицированный пользователь.     session: Асинхронная сессия SQLAlchemy.  Returns:     TeacherRatingSummaryResponse: Агрегаты, публичная средняя, одобренные     комментарии и (для привилегированных ролей) оценки с авторами.  Raises:     NotFoundError: Если преподаватель не найден или вне области видимости.     ForbiddenError: Если роль не может просматривать сводку.  Notes:     Преподаватель видит агрегаты и одобренные комментарии без имён; завуч,     директор и админ видят авторов в своей области; публичная средняя     скрыта до &#x60;TEACHER_RATING_MIN_COUNT&#x60; оценок.  Examples:     &gt;&gt;&gt; response &#x3D; client.get(f\&quot;/api/v1/teachers/{teacher_id}/rating-summary\&quot;, headers&#x3D;teacher_headers)
  ///
  /// Parameters:
  /// * [teacherId] 
  /// * [cancelToken] - A [CancelToken] that can be used to cancel the operation
  /// * [headers] - Can be used to add additional headers to the request
  /// * [extras] - Can be used to add flags to the request
  /// * [validateStatus] - A [ValidateStatus] callback that can be used to determine request success based on the HTTP status of the response
  /// * [onSendProgress] - A [ProgressCallback] that can be used to get the send progress
  /// * [onReceiveProgress] - A [ProgressCallback] that can be used to get the receive progress
  ///
  /// Returns a [Future] containing a [Response] with a [TeacherRatingSummaryResponse] as data
  /// Throws [DioException] if API call or serialization fails
  Future<Response<TeacherRatingSummaryResponse>> getTeacherRatingSummaryEndpointApiV1TeachersTeacherIdRatingSummaryGet({ 
    required String teacherId,
    CancelToken? cancelToken,
    Map<String, dynamic>? headers,
    Map<String, dynamic>? extra,
    ValidateStatus? validateStatus,
    ProgressCallback? onSendProgress,
    ProgressCallback? onReceiveProgress,
  }) async {
    final _path = r'/api/v1/teachers/{teacher_id}/rating-summary'.replaceAll('{' r'teacher_id' '}', encodeQueryParameter(_serializers, teacherId, const FullType(String)).toString());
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

    TeacherRatingSummaryResponse? _responseData;

    try {
      final rawResponse = _response.data;
      _responseData = rawResponse == null ? null : _serializers.deserialize(
        rawResponse,
        specifiedType: const FullType(TeacherRatingSummaryResponse),
      ) as TeacherRatingSummaryResponse;

    } catch (error, stackTrace) {
      throw DioException(
        requestOptions: _response.requestOptions,
        response: _response,
        type: DioExceptionType.unknown,
        error: error,
        stackTrace: stackTrace,
      );
    }

    return Response<TeacherRatingSummaryResponse>(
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

  /// Отзыв студента о курсе
  /// Создаёт отзыв студента о курсе в статусе &#x60;pending&#x60;.  Args:     course_id: UUID курса.     payload: Оценка 1–5 и текст отзыва.     current_user: Студент с записью в группе курса.     session: Асинхронная сессия SQLAlchemy.  Returns:     ReviewResponse: Созданный отзыв в статусе &#x60;pending&#x60;.  Raises:     NotFoundError: Если курс не найден.     ForbiddenError: Если нет записи на курс (&#x60;course_record_required&#x60;).     UnprocessableError: Если текст отзыва пуст.  Notes:     Отзыв публикуется только после одобрения модератором; &#x60;is_public&#x60;     сбрасывается в &#x60;false&#x60; до решения.  Examples:     &gt;&gt;&gt; response &#x3D; client.post(     ...     f\&quot;/api/v1/courses/{course_id}/reviews\&quot;,     ...     json&#x3D;{\&quot;rating\&quot;: 5, \&quot;text\&quot;: \&quot;Отличный курс\&quot;},     ...     headers&#x3D;student_headers,     ... )
  ///
  /// Parameters:
  /// * [courseId] 
  /// * [reviewCreateRequest] 
  /// * [cancelToken] - A [CancelToken] that can be used to cancel the operation
  /// * [headers] - Can be used to add additional headers to the request
  /// * [extras] - Can be used to add flags to the request
  /// * [validateStatus] - A [ValidateStatus] callback that can be used to determine request success based on the HTTP status of the response
  /// * [onSendProgress] - A [ProgressCallback] that can be used to get the send progress
  /// * [onReceiveProgress] - A [ProgressCallback] that can be used to get the receive progress
  ///
  /// Returns a [Future] containing a [Response] with a [ReviewResponse] as data
  /// Throws [DioException] if API call or serialization fails
  Future<Response<ReviewResponse>> postCourseReviewApiV1CoursesCourseIdReviewsPost({ 
    required String courseId,
    required ReviewCreateRequest reviewCreateRequest,
    CancelToken? cancelToken,
    Map<String, dynamic>? headers,
    Map<String, dynamic>? extra,
    ValidateStatus? validateStatus,
    ProgressCallback? onSendProgress,
    ProgressCallback? onReceiveProgress,
  }) async {
    final _path = r'/api/v1/courses/{course_id}/reviews'.replaceAll('{' r'course_id' '}', encodeQueryParameter(_serializers, courseId, const FullType(String)).toString());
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
      const _type = FullType(ReviewCreateRequest);
      _bodyData = _serializers.serialize(reviewCreateRequest, specifiedType: _type);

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

    ReviewResponse? _responseData;

    try {
      final rawResponse = _response.data;
      _responseData = rawResponse == null ? null : _serializers.deserialize(
        rawResponse,
        specifiedType: const FullType(ReviewResponse),
      ) as ReviewResponse;

    } catch (error, stackTrace) {
      throw DioException(
        requestOptions: _response.requestOptions,
        response: _response,
        type: DioExceptionType.unknown,
        error: error,
        stackTrace: stackTrace,
      );
    }

    return Response<ReviewResponse>(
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

  /// Оценка преподавателя студентом
  /// Создаёт или редактирует оценку преподавателя студентом.  Args:     teacher_id: UUID преподавателя.     payload: Оценка 1–5 и необязательный комментарий.     current_user: Студент, учившийся или учащихся в группе преподавателя.     session: Асинхронная сессия SQLAlchemy.  Returns:     TeacherRatingResponse: Созданная или обновлённая оценка.  Raises:     UnprocessableError: Если студент оценивает себя (&#x60;self_rating_forbidden&#x60;).     ForbiddenError: Если нет записи в группе преподавателя (&#x60;rating_not_allowed&#x60;).     NotFoundError: Если преподаватель не найден.  Notes:     Числовая оценка учитывается сразу; новый/изменённый комментарий уходит     на модерацию, после чего публикуется без имён авторов.  Examples:     &gt;&gt;&gt; response &#x3D; client.put(     ...     f\&quot;/api/v1/teachers/{teacher_id}/rating\&quot;,     ...     json&#x3D;{\&quot;rating\&quot;: 5, \&quot;comment\&quot;: \&quot;Отличный преподаватель\&quot;},     ...     headers&#x3D;student_headers,     ... )
  ///
  /// Parameters:
  /// * [teacherId] 
  /// * [teacherRatingUpsertRequest] 
  /// * [cancelToken] - A [CancelToken] that can be used to cancel the operation
  /// * [headers] - Can be used to add additional headers to the request
  /// * [extras] - Can be used to add flags to the request
  /// * [validateStatus] - A [ValidateStatus] callback that can be used to determine request success based on the HTTP status of the response
  /// * [onSendProgress] - A [ProgressCallback] that can be used to get the send progress
  /// * [onReceiveProgress] - A [ProgressCallback] that can be used to get the receive progress
  ///
  /// Returns a [Future] containing a [Response] with a [TeacherRatingResponse] as data
  /// Throws [DioException] if API call or serialization fails
  Future<Response<TeacherRatingResponse>> putTeacherRatingApiV1TeachersTeacherIdRatingPut({ 
    required String teacherId,
    required TeacherRatingUpsertRequest teacherRatingUpsertRequest,
    CancelToken? cancelToken,
    Map<String, dynamic>? headers,
    Map<String, dynamic>? extra,
    ValidateStatus? validateStatus,
    ProgressCallback? onSendProgress,
    ProgressCallback? onReceiveProgress,
  }) async {
    final _path = r'/api/v1/teachers/{teacher_id}/rating'.replaceAll('{' r'teacher_id' '}', encodeQueryParameter(_serializers, teacherId, const FullType(String)).toString());
    final _options = Options(
      method: r'PUT',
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
      const _type = FullType(TeacherRatingUpsertRequest);
      _bodyData = _serializers.serialize(teacherRatingUpsertRequest, specifiedType: _type);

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

    TeacherRatingResponse? _responseData;

    try {
      final rawResponse = _response.data;
      _responseData = rawResponse == null ? null : _serializers.deserialize(
        rawResponse,
        specifiedType: const FullType(TeacherRatingResponse),
      ) as TeacherRatingResponse;

    } catch (error, stackTrace) {
      throw DioException(
        requestOptions: _response.requestOptions,
        response: _response,
        type: DioExceptionType.unknown,
        error: error,
        stackTrace: stackTrace,
      );
    }

    return Response<TeacherRatingResponse>(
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
