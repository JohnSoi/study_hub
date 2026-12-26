//
// AUTO-GENERATED FILE, DO NOT MODIFY!
//

import 'dart:async';

import 'package:built_value/json_object.dart';
import 'package:built_value/serializer.dart';
import 'package:dio/dio.dart';

import 'package:built_collection/built_collection.dart';
import 'package:studyhub_api/src/api_util.dart';
import 'package:studyhub_api/src/model/attendance_bulk_upsert_request.dart';
import 'package:studyhub_api/src/model/attendance_response.dart';
import 'package:studyhub_api/src/model/http_validation_error.dart';
import 'package:studyhub_api/src/model/makeup_available_slot_response.dart';
import 'package:studyhub_api/src/model/makeup_create_request.dart';
import 'package:studyhub_api/src/model/makeup_response.dart';

class AttendanceApi {

  final Dio _dio;

  final Serializers _serializers;

  const AttendanceApi(this._dio, this._serializers);

  /// Посещаемость занятия
  /// Возвращает отметки посещаемости занятия согласно роли пользователя.  Args:     lesson_id: UUID занятия.     current_user: Аутентифицированный пользователь.     session: Асинхронная сессия SQLAlchemy.  Returns:     list[AttendanceResponse]: Доступные отметки посещаемости.  Raises:     NotFoundError: Если занятие или группа не видимы пользователю.     ForbiddenError: Если роль не может читать посещаемость.  Notes:     Сотрудники видят все отметки своей группы, студент — только свою,     родитель — только отметки подопечных.  Examples:     &gt;&gt;&gt; response &#x3D; client.get(f\&quot;/api/v1/lessons/{lesson_id}/attendance\&quot;, headers&#x3D;headers)
  ///
  /// Parameters:
  /// * [lessonId] 
  /// * [cancelToken] - A [CancelToken] that can be used to cancel the operation
  /// * [headers] - Can be used to add additional headers to the request
  /// * [extras] - Can be used to add flags to the request
  /// * [validateStatus] - A [ValidateStatus] callback that can be used to determine request success based on the HTTP status of the response
  /// * [onSendProgress] - A [ProgressCallback] that can be used to get the send progress
  /// * [onReceiveProgress] - A [ProgressCallback] that can be used to get the receive progress
  ///
  /// Returns a [Future] containing a [Response] with a [BuiltList<AttendanceResponse>] as data
  /// Throws [DioException] if API call or serialization fails
  Future<Response<BuiltList<AttendanceResponse>>> getAttendanceApiV1LessonsLessonIdAttendanceGet({ 
    required String lessonId,
    CancelToken? cancelToken,
    Map<String, dynamic>? headers,
    Map<String, dynamic>? extra,
    ValidateStatus? validateStatus,
    ProgressCallback? onSendProgress,
    ProgressCallback? onReceiveProgress,
  }) async {
    final _path = r'/api/v1/lessons/{lesson_id}/attendance'.replaceAll('{' r'lesson_id' '}', encodeQueryParameter(_serializers, lessonId, const FullType(String)).toString());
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

    BuiltList<AttendanceResponse>? _responseData;

    try {
      final rawResponse = _response.data;
      _responseData = rawResponse == null ? null : _serializers.deserialize(
        rawResponse,
        specifiedType: const FullType(BuiltList, [FullType(AttendanceResponse)]),
      ) as BuiltList<AttendanceResponse>;

    } catch (error, stackTrace) {
      throw DioException(
        requestOptions: _response.requestOptions,
        response: _response,
        type: DioExceptionType.unknown,
        error: error,
        stackTrace: stackTrace,
      );
    }

    return Response<BuiltList<AttendanceResponse>>(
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

  /// Свободные слоты для отработки
  /// Возвращает свободные занятия для отработки пропущенного занятия.  Args:     attendance_id: UUID отметки пропуска (&#x60;absent&#x60; или &#x60;excused&#x60;).     current_user: Студент, родитель или завуч группы пропуска.     session: Асинхронная сессия SQLAlchemy.  Returns:     list[MakeupAvailableSlotResponse]: Подходящие будущие занятия той же темы.  Raises:     NotFoundError: Если отметка не найдена или недоступна пользователю.     ConflictError: Если отметка не является пропуском.  Notes:     Проверяются тема плана, будущее время, филиал, открытость филиала,     вместимость и пересечения с занятиями/отработками студента.  Examples:     &gt;&gt;&gt; response &#x3D; client.get(     ...     f\&quot;/api/v1/makeups/available-slots?attendance_id&#x3D;{attendance_id}\&quot;,     ...     headers&#x3D;headers,     ... )
  ///
  /// Parameters:
  /// * [attendanceId] 
  /// * [cancelToken] - A [CancelToken] that can be used to cancel the operation
  /// * [headers] - Can be used to add additional headers to the request
  /// * [extras] - Can be used to add flags to the request
  /// * [validateStatus] - A [ValidateStatus] callback that can be used to determine request success based on the HTTP status of the response
  /// * [onSendProgress] - A [ProgressCallback] that can be used to get the send progress
  /// * [onReceiveProgress] - A [ProgressCallback] that can be used to get the receive progress
  ///
  /// Returns a [Future] containing a [Response] with a [BuiltList<MakeupAvailableSlotResponse>] as data
  /// Throws [DioException] if API call or serialization fails
  Future<Response<BuiltList<MakeupAvailableSlotResponse>>> getMakeupAvailableSlotsApiV1MakeupsAvailableSlotsGet({ 
    required String attendanceId,
    CancelToken? cancelToken,
    Map<String, dynamic>? headers,
    Map<String, dynamic>? extra,
    ValidateStatus? validateStatus,
    ProgressCallback? onSendProgress,
    ProgressCallback? onReceiveProgress,
  }) async {
    final _path = r'/api/v1/makeups/available-slots';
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

    final _queryParameters = <String, dynamic>{
      r'attendance_id': encodeQueryParameter(_serializers, attendanceId, const FullType(String)),
    };

    final _response = await _dio.request<Object>(
      _path,
      options: _options,
      queryParameters: _queryParameters,
      cancelToken: cancelToken,
      onSendProgress: onSendProgress,
      onReceiveProgress: onReceiveProgress,
    );

    BuiltList<MakeupAvailableSlotResponse>? _responseData;

    try {
      final rawResponse = _response.data;
      _responseData = rawResponse == null ? null : _serializers.deserialize(
        rawResponse,
        specifiedType: const FullType(BuiltList, [FullType(MakeupAvailableSlotResponse)]),
      ) as BuiltList<MakeupAvailableSlotResponse>;

    } catch (error, stackTrace) {
      throw DioException(
        requestOptions: _response.requestOptions,
        response: _response,
        type: DioExceptionType.unknown,
        error: error,
        stackTrace: stackTrace,
      );
    }

    return Response<BuiltList<MakeupAvailableSlotResponse>>(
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

  /// Очередь и список отработок
  /// Возвращает записи на отработку согласно роли пользователя.  Args:     current_user: Аутентифицированный пользователь.     session: Асинхронная сессия SQLAlchemy.  Returns:     list[MakeupResponse]: Записи в порядке убывания даты создания.  Raises:     ForbiddenError: Если роль не может просматривать отработки.  Notes:     Завуч видит очередь своих групп, админ/директор — видимые филиалы,     студент — свои записи, родитель — записи подопечных.  Examples:     &gt;&gt;&gt; response &#x3D; client.get(\&quot;/api/v1/makeups\&quot;, headers&#x3D;headers)
  ///
  /// Parameters:
  /// * [cancelToken] - A [CancelToken] that can be used to cancel the operation
  /// * [headers] - Can be used to add additional headers to the request
  /// * [extras] - Can be used to add flags to the request
  /// * [validateStatus] - A [ValidateStatus] callback that can be used to determine request success based on the HTTP status of the response
  /// * [onSendProgress] - A [ProgressCallback] that can be used to get the send progress
  /// * [onReceiveProgress] - A [ProgressCallback] that can be used to get the receive progress
  ///
  /// Returns a [Future] containing a [Response] with a [BuiltList<MakeupResponse>] as data
  /// Throws [DioException] if API call or serialization fails
  Future<Response<BuiltList<MakeupResponse>>> getMakeupsApiV1MakeupsGet({ 
    CancelToken? cancelToken,
    Map<String, dynamic>? headers,
    Map<String, dynamic>? extra,
    ValidateStatus? validateStatus,
    ProgressCallback? onSendProgress,
    ProgressCallback? onReceiveProgress,
  }) async {
    final _path = r'/api/v1/makeups';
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

    BuiltList<MakeupResponse>? _responseData;

    try {
      final rawResponse = _response.data;
      _responseData = rawResponse == null ? null : _serializers.deserialize(
        rawResponse,
        specifiedType: const FullType(BuiltList, [FullType(MakeupResponse)]),
      ) as BuiltList<MakeupResponse>;

    } catch (error, stackTrace) {
      throw DioException(
        requestOptions: _response.requestOptions,
        response: _response,
        type: DioExceptionType.unknown,
        error: error,
        stackTrace: stackTrace,
      );
    }

    return Response<BuiltList<MakeupResponse>>(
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

  /// Отмена записи на отработку
  /// Отменяет запись на отработку не позднее &#x60;MAKEUP_CANCEL_HOURS&#x60; до занятия.  Args:     booking_id: UUID записи на отработку.     current_user: Студент, родитель или завуч группы пропуска.     session: Асинхронная сессия SQLAlchemy.  Returns:     MakeupResponse: Отменённая запись.  Raises:     NotFoundError: Если запись не найдена или недоступна пользователю.     ConflictError: Если запись не активна или отмена слишком поздняя.  Notes:     При успешной отмене статус становится &#x60;cancelled&#x60;, а в outbox пишется     &#x60;makeup.cancelled&#x60;.  Examples:     &gt;&gt;&gt; response &#x3D; client.post(f\&quot;/api/v1/makeups/{booking_id}/cancel\&quot;, headers&#x3D;headers)
  ///
  /// Parameters:
  /// * [bookingId] 
  /// * [cancelToken] - A [CancelToken] that can be used to cancel the operation
  /// * [headers] - Can be used to add additional headers to the request
  /// * [extras] - Can be used to add flags to the request
  /// * [validateStatus] - A [ValidateStatus] callback that can be used to determine request success based on the HTTP status of the response
  /// * [onSendProgress] - A [ProgressCallback] that can be used to get the send progress
  /// * [onReceiveProgress] - A [ProgressCallback] that can be used to get the receive progress
  ///
  /// Returns a [Future] containing a [Response] with a [MakeupResponse] as data
  /// Throws [DioException] if API call or serialization fails
  Future<Response<MakeupResponse>> postCancelMakeupApiV1MakeupsBookingIdCancelPost({ 
    required String bookingId,
    CancelToken? cancelToken,
    Map<String, dynamic>? headers,
    Map<String, dynamic>? extra,
    ValidateStatus? validateStatus,
    ProgressCallback? onSendProgress,
    ProgressCallback? onReceiveProgress,
  }) async {
    final _path = r'/api/v1/makeups/{booking_id}/cancel'.replaceAll('{' r'booking_id' '}', encodeQueryParameter(_serializers, bookingId, const FullType(String)).toString());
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

    MakeupResponse? _responseData;

    try {
      final rawResponse = _response.data;
      _responseData = rawResponse == null ? null : _serializers.deserialize(
        rawResponse,
        specifiedType: const FullType(MakeupResponse),
      ) as MakeupResponse;

    } catch (error, stackTrace) {
      throw DioException(
        requestOptions: _response.requestOptions,
        response: _response,
        type: DioExceptionType.unknown,
        error: error,
        stackTrace: stackTrace,
      );
    }

    return Response<MakeupResponse>(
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

  /// Запись на отработку
  /// Создаёт запись студента на отработку пропущенного занятия.  Args:     request: Текущий HTTP-запрос для rate limiting.     response: Объект ответа для заголовков &#x60;X-RateLimit-*&#x60;.     payload: Отметка пропуска и выбранное занятие.     current_user: Студент, родитель или завуч группы пропуска.     session: Асинхронная сессия SQLAlchemy.  Returns:     MakeupResponse: Созданная запись в статусе &#x60;booked&#x60;.  Raises:     RateLimitError: При превышении лимита &#x60;rl:makeup:{user_id}&#x60;.     NotFoundError: Если отметка или целевое занятие не найдены/недоступны.     ConflictError: Если пропуск не подходит, запись уже есть, филиал         закрыт, мест нет или есть пересечение времени.     UnprocessableError: Если тема или филиал слота не подходят.  Notes:     Одна отметка пропуска допускает только одну отработку; создание     ограничено &#x60;MAKEUP_RATE_LIMIT&#x60; за &#x60;MAKEUP_RATE_WINDOW_SECONDS&#x60;.  Examples:     &gt;&gt;&gt; response &#x3D; client.post(     ...     \&quot;/api/v1/makeups\&quot;,     ...     json&#x3D;{\&quot;attendance_id\&quot;: attendance_id, \&quot;target_lesson_id\&quot;: lesson_id},     ...     headers&#x3D;headers,     ... )
  ///
  /// Parameters:
  /// * [makeupCreateRequest] 
  /// * [cancelToken] - A [CancelToken] that can be used to cancel the operation
  /// * [headers] - Can be used to add additional headers to the request
  /// * [extras] - Can be used to add flags to the request
  /// * [validateStatus] - A [ValidateStatus] callback that can be used to determine request success based on the HTTP status of the response
  /// * [onSendProgress] - A [ProgressCallback] that can be used to get the send progress
  /// * [onReceiveProgress] - A [ProgressCallback] that can be used to get the receive progress
  ///
  /// Returns a [Future] containing a [Response] with a [MakeupResponse] as data
  /// Throws [DioException] if API call or serialization fails
  Future<Response<MakeupResponse>> postMakeupApiV1MakeupsPost({ 
    required MakeupCreateRequest makeupCreateRequest,
    CancelToken? cancelToken,
    Map<String, dynamic>? headers,
    Map<String, dynamic>? extra,
    ValidateStatus? validateStatus,
    ProgressCallback? onSendProgress,
    ProgressCallback? onReceiveProgress,
  }) async {
    final _path = r'/api/v1/makeups';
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
      const _type = FullType(MakeupCreateRequest);
      _bodyData = _serializers.serialize(makeupCreateRequest, specifiedType: _type);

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

    MakeupResponse? _responseData;

    try {
      final rawResponse = _response.data;
      _responseData = rawResponse == null ? null : _serializers.deserialize(
        rawResponse,
        specifiedType: const FullType(MakeupResponse),
      ) as MakeupResponse;

    } catch (error, stackTrace) {
      throw DioException(
        requestOptions: _response.requestOptions,
        response: _response,
        type: DioExceptionType.unknown,
        error: error,
        stackTrace: stackTrace,
      );
    }

    return Response<MakeupResponse>(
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

  /// Массовая отметка посещаемости
  /// Массово создаёт или обновляет отметки посещаемости занятия.  Args:     lesson_id: UUID занятия.     payload: Список отметок и причина исправления.     current_user: Преподаватель группы или управляющий сотрудник.     idempotency_key: Необязательный ключ идемпотентности &#x60;Idempotency-Key&#x60;.     session: Асинхронная сессия SQLAlchemy.  Returns:     list[AttendanceResponse]: Все отметки занятия после операции.  Raises:     NotFoundError: Если занятие или группа не видимы пользователю.     ForbiddenError: Если нет прав на отметки или истекло окно правки.     ConflictError: Если занятие отменено.     UnprocessableError: Если есть дубли студентов, неизвестный студент         или не указана причина исправления после окна редактирования.  Notes:     Повтор запроса с тем же &#x60;Idempotency-Key&#x60; возвращает сохранённый ответ     без повторного изменения записей.  Examples:     &gt;&gt;&gt; response &#x3D; client.put(     ...     f\&quot;/api/v1/lessons/{lesson_id}/attendance\&quot;,     ...     json&#x3D;{\&quot;items\&quot;: [{\&quot;student_id\&quot;: student_id, \&quot;status\&quot;: \&quot;present\&quot;}]},     ...     headers&#x3D;{**headers, \&quot;Idempotency-Key\&quot;: \&quot;mobile-1\&quot;},     ... )
  ///
  /// Parameters:
  /// * [lessonId] 
  /// * [attendanceBulkUpsertRequest] 
  /// * [idempotencyKey] 
  /// * [cancelToken] - A [CancelToken] that can be used to cancel the operation
  /// * [headers] - Can be used to add additional headers to the request
  /// * [extras] - Can be used to add flags to the request
  /// * [validateStatus] - A [ValidateStatus] callback that can be used to determine request success based on the HTTP status of the response
  /// * [onSendProgress] - A [ProgressCallback] that can be used to get the send progress
  /// * [onReceiveProgress] - A [ProgressCallback] that can be used to get the receive progress
  ///
  /// Returns a [Future] containing a [Response] with a [BuiltList<AttendanceResponse>] as data
  /// Throws [DioException] if API call or serialization fails
  Future<Response<BuiltList<AttendanceResponse>>> putAttendanceApiV1LessonsLessonIdAttendancePut({ 
    required String lessonId,
    required AttendanceBulkUpsertRequest attendanceBulkUpsertRequest,
    String? idempotencyKey,
    CancelToken? cancelToken,
    Map<String, dynamic>? headers,
    Map<String, dynamic>? extra,
    ValidateStatus? validateStatus,
    ProgressCallback? onSendProgress,
    ProgressCallback? onReceiveProgress,
  }) async {
    final _path = r'/api/v1/lessons/{lesson_id}/attendance'.replaceAll('{' r'lesson_id' '}', encodeQueryParameter(_serializers, lessonId, const FullType(String)).toString());
    final _options = Options(
      method: r'PUT',
      headers: <String, dynamic>{
        r'Idempotency-Key': idempotencyKey,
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
      const _type = FullType(AttendanceBulkUpsertRequest);
      _bodyData = _serializers.serialize(attendanceBulkUpsertRequest, specifiedType: _type);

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

    BuiltList<AttendanceResponse>? _responseData;

    try {
      final rawResponse = _response.data;
      _responseData = rawResponse == null ? null : _serializers.deserialize(
        rawResponse,
        specifiedType: const FullType(BuiltList, [FullType(AttendanceResponse)]),
      ) as BuiltList<AttendanceResponse>;

    } catch (error, stackTrace) {
      throw DioException(
        requestOptions: _response.requestOptions,
        response: _response,
        type: DioExceptionType.unknown,
        error: error,
        stackTrace: stackTrace,
      );
    }

    return Response<BuiltList<AttendanceResponse>>(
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
