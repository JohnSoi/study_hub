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
import 'package:studyhub_api/src/model/notification_preference_response.dart';
import 'package:studyhub_api/src/model/notification_preferences_update_request.dart';
import 'package:studyhub_api/src/model/notification_response.dart';

class NotificationsApi {

  final Dio _dio;

  final Serializers _serializers;

  const NotificationsApi(this._dio, this._serializers);

  /// Сохранённые предпочтения
  /// Возвращает сохранённые предпочтения уведомлений пользователя.  Args:     current_user: Аутентифицированный пользователь.     session: Асинхронная сессия SQLAlchemy.  Returns:     list[NotificationPreferenceResponse]: Сохранённые предпочтения.  Notes:     Отсутствующие в списке каналы включены по умолчанию.  Examples:     &gt;&gt;&gt; response &#x3D; client.get(\&quot;/api/v1/notifications/preferences\&quot;, headers&#x3D;headers)
  ///
  /// Parameters:
  /// * [cancelToken] - A [CancelToken] that can be used to cancel the operation
  /// * [headers] - Can be used to add additional headers to the request
  /// * [extras] - Can be used to add flags to the request
  /// * [validateStatus] - A [ValidateStatus] callback that can be used to determine request success based on the HTTP status of the response
  /// * [onSendProgress] - A [ProgressCallback] that can be used to get the send progress
  /// * [onReceiveProgress] - A [ProgressCallback] that can be used to get the receive progress
  ///
  /// Returns a [Future] containing a [Response] with a [BuiltList<NotificationPreferenceResponse>] as data
  /// Throws [DioException] if API call or serialization fails
  Future<Response<BuiltList<NotificationPreferenceResponse>>> getNotificationPreferencesApiV1NotificationsPreferencesGet({ 
    CancelToken? cancelToken,
    Map<String, dynamic>? headers,
    Map<String, dynamic>? extra,
    ValidateStatus? validateStatus,
    ProgressCallback? onSendProgress,
    ProgressCallback? onReceiveProgress,
  }) async {
    final _path = r'/api/v1/notifications/preferences';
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

    BuiltList<NotificationPreferenceResponse>? _responseData;

    try {
      final rawResponse = _response.data;
      _responseData = rawResponse == null ? null : _serializers.deserialize(
        rawResponse,
        specifiedType: const FullType(BuiltList, [FullType(NotificationPreferenceResponse)]),
      ) as BuiltList<NotificationPreferenceResponse>;

    } catch (error, stackTrace) {
      throw DioException(
        requestOptions: _response.requestOptions,
        response: _response,
        type: DioExceptionType.unknown,
        error: error,
        stackTrace: stackTrace,
      );
    }

    return Response<BuiltList<NotificationPreferenceResponse>>(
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

  /// Лента уведомлений
  /// Возвращает последние доставленные уведомления пользователя.  Args:     limit: Максимальное число записей ленты.     current_user: Аутентифицированный пользователь.     session: Асинхронная сессия SQLAlchemy.  Returns:     list[NotificationResponse]: Локализованные уведомления от новых к старым.  Notes:     В ленту попадают только обработанные события, по которым пользователю     было отправлено хотя бы одно уведомление; в ответе только его каналы.  Examples:     &gt;&gt;&gt; response &#x3D; client.get(\&quot;/api/v1/notifications\&quot;, headers&#x3D;headers)
  ///
  /// Parameters:
  /// * [limit] 
  /// * [cancelToken] - A [CancelToken] that can be used to cancel the operation
  /// * [headers] - Can be used to add additional headers to the request
  /// * [extras] - Can be used to add flags to the request
  /// * [validateStatus] - A [ValidateStatus] callback that can be used to determine request success based on the HTTP status of the response
  /// * [onSendProgress] - A [ProgressCallback] that can be used to get the send progress
  /// * [onReceiveProgress] - A [ProgressCallback] that can be used to get the receive progress
  ///
  /// Returns a [Future] containing a [Response] with a [BuiltList<NotificationResponse>] as data
  /// Throws [DioException] if API call or serialization fails
  Future<Response<BuiltList<NotificationResponse>>> getNotificationsApiV1NotificationsGet({ 
    int? limit = 20,
    CancelToken? cancelToken,
    Map<String, dynamic>? headers,
    Map<String, dynamic>? extra,
    ValidateStatus? validateStatus,
    ProgressCallback? onSendProgress,
    ProgressCallback? onReceiveProgress,
  }) async {
    final _path = r'/api/v1/notifications';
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
      if (limit != null) r'limit': encodeQueryParameter(_serializers, limit, const FullType(int)),
    };

    final _response = await _dio.request<Object>(
      _path,
      options: _options,
      queryParameters: _queryParameters,
      cancelToken: cancelToken,
      onSendProgress: onSendProgress,
      onReceiveProgress: onReceiveProgress,
    );

    BuiltList<NotificationResponse>? _responseData;

    try {
      final rawResponse = _response.data;
      _responseData = rawResponse == null ? null : _serializers.deserialize(
        rawResponse,
        specifiedType: const FullType(BuiltList, [FullType(NotificationResponse)]),
      ) as BuiltList<NotificationResponse>;

    } catch (error, stackTrace) {
      throw DioException(
        requestOptions: _response.requestOptions,
        response: _response,
        type: DioExceptionType.unknown,
        error: error,
        stackTrace: stackTrace,
      );
    }

    return Response<BuiltList<NotificationResponse>>(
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

  /// Предпочтения уведомлений
  /// Обновляет предпочтения доставки уведомлений пользователя.  Args:     payload: Список изменений или одиночное предпочтение.     current_user: Аутентифицированный пользователь.     session: Асинхронная сессия SQLAlchemy.  Returns:     list[NotificationPreferenceResponse]: Сохранённые предпочтения пользователя.  Raises:     UnprocessableError: Если тип события неизвестен (&#x60;invalid_event_type&#x60;)         или отключается обязательное уведомление (&#x60;mandatory_notification&#x60;).  Notes:     Обязательные уведомления (счета, отмены занятий, безопасность) отключить     нельзя; отсутствующие записи означают включённый канал.  Examples:     &gt;&gt;&gt; response &#x3D; client.patch(     ...     \&quot;/api/v1/notifications/preferences\&quot;,     ...     json&#x3D;{\&quot;items\&quot;: [{\&quot;event_type\&quot;: \&quot;lesson.rescheduled\&quot;, \&quot;channel\&quot;: \&quot;push\&quot;, \&quot;enabled\&quot;: False}]},     ...     headers&#x3D;headers,     ... )
  ///
  /// Parameters:
  /// * [notificationPreferencesUpdateRequest] 
  /// * [cancelToken] - A [CancelToken] that can be used to cancel the operation
  /// * [headers] - Can be used to add additional headers to the request
  /// * [extras] - Can be used to add flags to the request
  /// * [validateStatus] - A [ValidateStatus] callback that can be used to determine request success based on the HTTP status of the response
  /// * [onSendProgress] - A [ProgressCallback] that can be used to get the send progress
  /// * [onReceiveProgress] - A [ProgressCallback] that can be used to get the receive progress
  ///
  /// Returns a [Future] containing a [Response] with a [BuiltList<NotificationPreferenceResponse>] as data
  /// Throws [DioException] if API call or serialization fails
  Future<Response<BuiltList<NotificationPreferenceResponse>>> patchNotificationPreferencesApiV1NotificationsPreferencesPatch({ 
    required NotificationPreferencesUpdateRequest notificationPreferencesUpdateRequest,
    CancelToken? cancelToken,
    Map<String, dynamic>? headers,
    Map<String, dynamic>? extra,
    ValidateStatus? validateStatus,
    ProgressCallback? onSendProgress,
    ProgressCallback? onReceiveProgress,
  }) async {
    final _path = r'/api/v1/notifications/preferences';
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
      const _type = FullType(NotificationPreferencesUpdateRequest);
      _bodyData = _serializers.serialize(notificationPreferencesUpdateRequest, specifiedType: _type);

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

    BuiltList<NotificationPreferenceResponse>? _responseData;

    try {
      final rawResponse = _response.data;
      _responseData = rawResponse == null ? null : _serializers.deserialize(
        rawResponse,
        specifiedType: const FullType(BuiltList, [FullType(NotificationPreferenceResponse)]),
      ) as BuiltList<NotificationPreferenceResponse>;

    } catch (error, stackTrace) {
      throw DioException(
        requestOptions: _response.requestOptions,
        response: _response,
        type: DioExceptionType.unknown,
        error: error,
        stackTrace: stackTrace,
      );
    }

    return Response<BuiltList<NotificationPreferenceResponse>>(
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
