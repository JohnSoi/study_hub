//
// AUTO-GENERATED FILE, DO NOT MODIFY!
//

import 'dart:async';

import 'package:built_value/json_object.dart';
import 'package:built_value/serializer.dart';
import 'package:dio/dio.dart';

import 'package:studyhub_api/src/model/meta_response.dart';

class MetaApi {

  final Dio _dio;

  final Serializers _serializers;

  const MetaApi(this._dio, this._serializers);

  /// Метаданные API
  /// Возвращает версию API и минимальные поддерживаемые версии мобильных приложений.  Returns:     MetaResponse: Версия API и минимальные версии для Android/iOS.  Notes:     Эндпоинт публичный; мобильный клиент с версией ниже минимальной     показывает экран обновления.  Examples:     &gt;&gt;&gt; # GET /api/v1/meta -&gt; 200     &gt;&gt;&gt; # {\&quot;api_version\&quot;: \&quot;v1\&quot;, \&quot;min_app_version\&quot;: {\&quot;android\&quot;: \&quot;1.0.0\&quot;, \&quot;ios\&quot;: \&quot;1.0.0\&quot;}}
  ///
  /// Parameters:
  /// * [cancelToken] - A [CancelToken] that can be used to cancel the operation
  /// * [headers] - Can be used to add additional headers to the request
  /// * [extras] - Can be used to add flags to the request
  /// * [validateStatus] - A [ValidateStatus] callback that can be used to determine request success based on the HTTP status of the response
  /// * [onSendProgress] - A [ProgressCallback] that can be used to get the send progress
  /// * [onReceiveProgress] - A [ProgressCallback] that can be used to get the receive progress
  ///
  /// Returns a [Future] containing a [Response] with a [MetaResponse] as data
  /// Throws [DioException] if API call or serialization fails
  Future<Response<MetaResponse>> getMetaApiV1MetaGet({ 
    CancelToken? cancelToken,
    Map<String, dynamic>? headers,
    Map<String, dynamic>? extra,
    ValidateStatus? validateStatus,
    ProgressCallback? onSendProgress,
    ProgressCallback? onReceiveProgress,
  }) async {
    final _path = r'/api/v1/meta';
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

    MetaResponse? _responseData;

    try {
      final rawResponse = _response.data;
      _responseData = rawResponse == null ? null : _serializers.deserialize(
        rawResponse,
        specifiedType: const FullType(MetaResponse),
      ) as MetaResponse;

    } catch (error, stackTrace) {
      throw DioException(
        requestOptions: _response.requestOptions,
        response: _response,
        type: DioExceptionType.unknown,
        error: error,
        stackTrace: stackTrace,
      );
    }

    return Response<MetaResponse>(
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
