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
import 'package:studyhub_api/src/model/http_validation_error.dart';
import 'package:studyhub_api/src/model/material_response.dart';

class LearningMaterialsApi {

  final Dio _dio;

  final Serializers _serializers;

  const LearningMaterialsApi(this._dio, this._serializers);

  /// Материалы группы
  /// Возвращает материалы группы, доступные пользователю.  Args:     group_id: UUID группы.     current_user: Сотрудник или активный студент группы.     session: Асинхронная сессия SQLAlchemy.  Returns:     list[MaterialResponse]: Материалы группы в порядке создания.  Raises:     NotFoundError: Если группа недоступна пользователю.     ForbiddenError: Если роль не имеет доступа к материалам.  Notes:     Родители и посторонние студенты получают отказ.  Examples:     &gt;&gt;&gt; response &#x3D; client.get(f\&quot;/api/v1/groups/{group_id}/materials\&quot;, headers&#x3D;headers)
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
  /// Returns a [Future] containing a [Response] with a [BuiltList<MaterialResponse>] as data
  /// Throws [DioException] if API call or serialization fails
  Future<Response<BuiltList<MaterialResponse>>> getGroupMaterialsApiV1GroupsGroupIdMaterialsGet({ 
    required String groupId,
    CancelToken? cancelToken,
    Map<String, dynamic>? headers,
    Map<String, dynamic>? extra,
    ValidateStatus? validateStatus,
    ProgressCallback? onSendProgress,
    ProgressCallback? onReceiveProgress,
  }) async {
    final _path = r'/api/v1/groups/{group_id}/materials'.replaceAll('{' r'group_id' '}', encodeQueryParameter(_serializers, groupId, const FullType(String)).toString());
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

    BuiltList<MaterialResponse>? _responseData;

    try {
      final rawResponse = _response.data;
      _responseData = rawResponse == null ? null : _serializers.deserialize(
        rawResponse,
        specifiedType: const FullType(BuiltList, [FullType(MaterialResponse)]),
      ) as BuiltList<MaterialResponse>;

    } catch (error, stackTrace) {
      throw DioException(
        requestOptions: _response.requestOptions,
        response: _response,
        type: DioExceptionType.unknown,
        error: error,
        stackTrace: stackTrace,
      );
    }

    return Response<BuiltList<MaterialResponse>>(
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

  /// Скачивание файла материала
  /// Отдаёт файл учебного материала авторизованному участнику группы.  Args:     material_id: UUID материала.     current_user: Сотрудник или активный студент группы.     session: Асинхронная сессия SQLAlchemy.  Returns:     Response: Файл с &#x60;Content-Disposition: attachment&#x60; и &#x60;nosniff&#x60;.  Raises:     NotFoundError: Если материал не найден, не является файлом или группа         недоступна пользователю.     ForbiddenError: Если роль не имеет доступа к материалам.  Notes:     Публичной статики нет: без авторизации эндпоинт возвращает &#x60;401&#x60;.  Examples:     &gt;&gt;&gt; response &#x3D; client.get(f\&quot;/api/v1/materials/{material_id}/download\&quot;, headers&#x3D;headers)
  ///
  /// Parameters:
  /// * [materialId] 
  /// * [cancelToken] - A [CancelToken] that can be used to cancel the operation
  /// * [headers] - Can be used to add additional headers to the request
  /// * [extras] - Can be used to add flags to the request
  /// * [validateStatus] - A [ValidateStatus] callback that can be used to determine request success based on the HTTP status of the response
  /// * [onSendProgress] - A [ProgressCallback] that can be used to get the send progress
  /// * [onReceiveProgress] - A [ProgressCallback] that can be used to get the receive progress
  ///
  /// Returns a [Future] containing a [Response] with a [JsonObject] as data
  /// Throws [DioException] if API call or serialization fails
  Future<Response<JsonObject>> getMaterialDownloadApiV1MaterialsMaterialIdDownloadGet({ 
    required String materialId,
    CancelToken? cancelToken,
    Map<String, dynamic>? headers,
    Map<String, dynamic>? extra,
    ValidateStatus? validateStatus,
    ProgressCallback? onSendProgress,
    ProgressCallback? onReceiveProgress,
  }) async {
    final _path = r'/api/v1/materials/{material_id}/download'.replaceAll('{' r'material_id' '}', encodeQueryParameter(_serializers, materialId, const FullType(String)).toString());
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

}
