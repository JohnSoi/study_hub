//
// AUTO-GENERATED FILE, DO NOT MODIFY!
//

import 'dart:async';

import 'package:built_value/json_object.dart';
import 'package:built_value/serializer.dart';
import 'package:dio/dio.dart';

import 'package:studyhub_api/src/api_util.dart';
import 'package:studyhub_api/src/model/device_register_request.dart';
import 'package:studyhub_api/src/model/device_response.dart';
import 'package:studyhub_api/src/model/http_validation_error.dart';

class DevicesApi {

  final Dio _dio;

  final Serializers _serializers;

  const DevicesApi(this._dio, this._serializers);

  /// Отзыв устройства
  /// Отзывает устройство пользователя и связанные refresh-сессии.  Args:     device_id: Идентификатор устройства клиента.     user: Пользователь из зависимости &#x60;get_current_user&#x60;.     session: Асинхронная сессия SQLAlchemy.  Raises:     NotFoundError: Если активное устройство пользователя не найдено.  Notes:     Чужие и несуществующие устройства скрываются за &#x60;404&#x60;; FCM-токен     очищается, refresh-семейства устройства отзываются.  Examples:     &gt;&gt;&gt; response &#x3D; client.delete(\&quot;/api/v1/devices/device-1\&quot;, headers&#x3D;headers)
  ///
  /// Parameters:
  /// * [deviceId] 
  /// * [cancelToken] - A [CancelToken] that can be used to cancel the operation
  /// * [headers] - Can be used to add additional headers to the request
  /// * [extras] - Can be used to add flags to the request
  /// * [validateStatus] - A [ValidateStatus] callback that can be used to determine request success based on the HTTP status of the response
  /// * [onSendProgress] - A [ProgressCallback] that can be used to get the send progress
  /// * [onReceiveProgress] - A [ProgressCallback] that can be used to get the receive progress
  ///
  /// Returns a [Future]
  /// Throws [DioException] if API call or serialization fails
  Future<Response<void>> deleteDeviceRootApiV1DevicesDeviceIdDelete({ 
    required String deviceId,
    CancelToken? cancelToken,
    Map<String, dynamic>? headers,
    Map<String, dynamic>? extra,
    ValidateStatus? validateStatus,
    ProgressCallback? onSendProgress,
    ProgressCallback? onReceiveProgress,
  }) async {
    final _path = r'/api/v1/devices/{device_id}'.replaceAll('{' r'device_id' '}', encodeQueryParameter(_serializers, deviceId, const FullType(String)).toString());
    final _options = Options(
      method: r'DELETE',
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

    return _response;
  }

  /// Регистрация устройства и FCM-токена
  /// Регистрирует устройство пользователя и его FCM-токен.  Args:     payload: Идентификатор устройства, платформа, версия и FCM-токен.     user: Пользователь из зависимости &#x60;get_current_user&#x60;.     session: Асинхронная сессия SQLAlchemy.  Returns:     UserDevice: Созданная или обновлённая запись устройства.  Raises:     ConflictError: Если &#x60;device_id&#x60; уже привязан к другому пользователю         (&#x60;device_in_use&#x60;).  Notes:     Повторная регистрация своего устройства обновляет токен и активность;     FCM-токен в ответе не возвращается.  Examples:     &gt;&gt;&gt; response &#x3D; client.post(     ...     \&quot;/api/v1/devices\&quot;,     ...     json&#x3D;{\&quot;device_id\&quot;: \&quot;device-1\&quot;, \&quot;platform\&quot;: \&quot;android\&quot;, \&quot;fcm_token\&quot;: \&quot;token\&quot;},     ...     headers&#x3D;headers,     ... )
  ///
  /// Parameters:
  /// * [deviceRegisterRequest] 
  /// * [cancelToken] - A [CancelToken] that can be used to cancel the operation
  /// * [headers] - Can be used to add additional headers to the request
  /// * [extras] - Can be used to add flags to the request
  /// * [validateStatus] - A [ValidateStatus] callback that can be used to determine request success based on the HTTP status of the response
  /// * [onSendProgress] - A [ProgressCallback] that can be used to get the send progress
  /// * [onReceiveProgress] - A [ProgressCallback] that can be used to get the receive progress
  ///
  /// Returns a [Future] containing a [Response] with a [DeviceResponse] as data
  /// Throws [DioException] if API call or serialization fails
  Future<Response<DeviceResponse>> postDeviceApiV1DevicesPost({ 
    required DeviceRegisterRequest deviceRegisterRequest,
    CancelToken? cancelToken,
    Map<String, dynamic>? headers,
    Map<String, dynamic>? extra,
    ValidateStatus? validateStatus,
    ProgressCallback? onSendProgress,
    ProgressCallback? onReceiveProgress,
  }) async {
    final _path = r'/api/v1/devices';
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
      const _type = FullType(DeviceRegisterRequest);
      _bodyData = _serializers.serialize(deviceRegisterRequest, specifiedType: _type);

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

    DeviceResponse? _responseData;

    try {
      final rawResponse = _response.data;
      _responseData = rawResponse == null ? null : _serializers.deserialize(
        rawResponse,
        specifiedType: const FullType(DeviceResponse),
      ) as DeviceResponse;

    } catch (error, stackTrace) {
      throw DioException(
        requestOptions: _response.requestOptions,
        response: _response,
        type: DioExceptionType.unknown,
        error: error,
        stackTrace: stackTrace,
      );
    }

    return Response<DeviceResponse>(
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
