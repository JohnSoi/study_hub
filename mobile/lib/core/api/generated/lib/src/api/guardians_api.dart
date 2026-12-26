//
// AUTO-GENERATED FILE, DO NOT MODIFY!
//

import 'dart:async';

import 'package:built_value/json_object.dart';
import 'package:built_value/serializer.dart';
import 'package:dio/dio.dart';

import 'package:built_collection/built_collection.dart';
import 'package:studyhub_api/src/api_util.dart';
import 'package:studyhub_api/src/model/guardian_link_create_request.dart';
import 'package:studyhub_api/src/model/guardian_link_response.dart';
import 'package:studyhub_api/src/model/http_validation_error.dart';

class GuardiansApi {

  final Dio _dio;

  final Serializers _serializers;

  const GuardiansApi(this._dio, this._serializers);

  /// Отзыв связи
  /// Отзывает связь «родитель/куратор — студент».  Args:     link_id: UUID связи.     current_user: Родитель, студент, администратор или директор.     session: Асинхронная сессия SQLAlchemy.  Returns:     None: Пустой ответ &#x60;204&#x60;.  Raises:     NotFoundError: Если связь не найдена или недоступна пользователю.  Notes:     Идемпотентно переводит связь в статус &#x60;revoked&#x60;.  Examples:     &gt;&gt;&gt; response &#x3D; client.delete(f\&quot;/api/v1/guardian-links/{link_id}\&quot;, headers&#x3D;parent_headers)
  ///
  /// Parameters:
  /// * [linkId] 
  /// * [cancelToken] - A [CancelToken] that can be used to cancel the operation
  /// * [headers] - Can be used to add additional headers to the request
  /// * [extras] - Can be used to add flags to the request
  /// * [validateStatus] - A [ValidateStatus] callback that can be used to determine request success based on the HTTP status of the response
  /// * [onSendProgress] - A [ProgressCallback] that can be used to get the send progress
  /// * [onReceiveProgress] - A [ProgressCallback] that can be used to get the receive progress
  ///
  /// Returns a [Future]
  /// Throws [DioException] if API call or serialization fails
  Future<Response<void>> deleteGuardianLinkApiV1GuardianLinksLinkIdDelete({ 
    required String linkId,
    CancelToken? cancelToken,
    Map<String, dynamic>? headers,
    Map<String, dynamic>? extra,
    ValidateStatus? validateStatus,
    ProgressCallback? onSendProgress,
    ProgressCallback? onReceiveProgress,
  }) async {
    final _path = r'/api/v1/guardian-links/{link_id}'.replaceAll('{' r'link_id' '}', encodeQueryParameter(_serializers, linkId, const FullType(String)).toString());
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

  /// Список связей с подопечными
  /// Возвращает связи «родитель/куратор — студент» согласно роли пользователя.  Args:     current_user: Аутентифицированный пользователь.     session: Асинхронная сессия SQLAlchemy.  Returns:     list[GuardianLinkResponse]: Связи от новых к старым.  Notes:     Родитель видит свои связи, студент — связи, где он студент; администратор     видит все связи, директор — связи студентов видимых филиалов.  Examples:     &gt;&gt;&gt; response &#x3D; client.get(\&quot;/api/v1/guardian-links\&quot;, headers&#x3D;parent_headers)
  ///
  /// Parameters:
  /// * [cancelToken] - A [CancelToken] that can be used to cancel the operation
  /// * [headers] - Can be used to add additional headers to the request
  /// * [extras] - Can be used to add flags to the request
  /// * [validateStatus] - A [ValidateStatus] callback that can be used to determine request success based on the HTTP status of the response
  /// * [onSendProgress] - A [ProgressCallback] that can be used to get the send progress
  /// * [onReceiveProgress] - A [ProgressCallback] that can be used to get the receive progress
  ///
  /// Returns a [Future] containing a [Response] with a [BuiltList<GuardianLinkResponse>] as data
  /// Throws [DioException] if API call or serialization fails
  Future<Response<BuiltList<GuardianLinkResponse>>> getGuardianLinksApiV1GuardianLinksGet({ 
    CancelToken? cancelToken,
    Map<String, dynamic>? headers,
    Map<String, dynamic>? extra,
    ValidateStatus? validateStatus,
    ProgressCallback? onSendProgress,
    ProgressCallback? onReceiveProgress,
  }) async {
    final _path = r'/api/v1/guardian-links';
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

    BuiltList<GuardianLinkResponse>? _responseData;

    try {
      final rawResponse = _response.data;
      _responseData = rawResponse == null ? null : _serializers.deserialize(
        rawResponse,
        specifiedType: const FullType(BuiltList, [FullType(GuardianLinkResponse)]),
      ) as BuiltList<GuardianLinkResponse>;

    } catch (error, stackTrace) {
      throw DioException(
        requestOptions: _response.requestOptions,
        response: _response,
        type: DioExceptionType.unknown,
        error: error,
        stackTrace: stackTrace,
      );
    }

    return Response<BuiltList<GuardianLinkResponse>>(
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

  /// Подтверждение связи студентом
  /// Подтверждает связь родителя студентом.  Args:     link_id: UUID связи.     current_user: Студент, подтверждающий связь.     session: Асинхронная сессия SQLAlchemy.  Returns:     GuardianLinkResponse: Связь в статусе &#x60;active&#x60;.  Raises:     NotFoundError: Если связь не найдена или принадлежит другому студенту.     ConflictError: Если связь не в статусе &#x60;pending&#x60;.  Notes:     Фиксирует время подтверждения &#x60;confirmed_at&#x60;.  Examples:     &gt;&gt;&gt; response &#x3D; client.post(     ...     f\&quot;/api/v1/guardian-links/{link_id}/confirm\&quot;,     ...     headers&#x3D;student_headers,     ... )
  ///
  /// Parameters:
  /// * [linkId] 
  /// * [cancelToken] - A [CancelToken] that can be used to cancel the operation
  /// * [headers] - Can be used to add additional headers to the request
  /// * [extras] - Can be used to add flags to the request
  /// * [validateStatus] - A [ValidateStatus] callback that can be used to determine request success based on the HTTP status of the response
  /// * [onSendProgress] - A [ProgressCallback] that can be used to get the send progress
  /// * [onReceiveProgress] - A [ProgressCallback] that can be used to get the receive progress
  ///
  /// Returns a [Future] containing a [Response] with a [GuardianLinkResponse] as data
  /// Throws [DioException] if API call or serialization fails
  Future<Response<GuardianLinkResponse>> postConfirmGuardianLinkApiV1GuardianLinksLinkIdConfirmPost({ 
    required String linkId,
    CancelToken? cancelToken,
    Map<String, dynamic>? headers,
    Map<String, dynamic>? extra,
    ValidateStatus? validateStatus,
    ProgressCallback? onSendProgress,
    ProgressCallback? onReceiveProgress,
  }) async {
    final _path = r'/api/v1/guardian-links/{link_id}/confirm'.replaceAll('{' r'link_id' '}', encodeQueryParameter(_serializers, linkId, const FullType(String)).toString());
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

    GuardianLinkResponse? _responseData;

    try {
      final rawResponse = _response.data;
      _responseData = rawResponse == null ? null : _serializers.deserialize(
        rawResponse,
        specifiedType: const FullType(GuardianLinkResponse),
      ) as GuardianLinkResponse;

    } catch (error, stackTrace) {
      throw DioException(
        requestOptions: _response.requestOptions,
        response: _response,
        type: DioExceptionType.unknown,
        error: error,
        stackTrace: stackTrace,
      );
    }

    return Response<GuardianLinkResponse>(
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

  /// Запрос связи родителя со студентом
  /// Создаёт запрос связи родителя со студентом по email.  Args:     payload: Email студента и тип связи.     current_user: Родитель или куратор.     session: Асинхронная сессия SQLAlchemy.  Returns:     GuardianLinkResponse: Созданная связь в статусе &#x60;pending&#x60;.  Raises:     NotFoundError: Если студент с указанным email не найден.     ConflictError: Если активная или ожидающая связь уже существует.  Notes:     Связь активируется после подтверждения студентом.  Examples:     &gt;&gt;&gt; response &#x3D; client.post(     ...     \&quot;/api/v1/guardian-links\&quot;,     ...     json&#x3D;{\&quot;student_email\&quot;: \&quot;student@example.com\&quot;},     ...     headers&#x3D;parent_headers,     ... )
  ///
  /// Parameters:
  /// * [guardianLinkCreateRequest] 
  /// * [cancelToken] - A [CancelToken] that can be used to cancel the operation
  /// * [headers] - Can be used to add additional headers to the request
  /// * [extras] - Can be used to add flags to the request
  /// * [validateStatus] - A [ValidateStatus] callback that can be used to determine request success based on the HTTP status of the response
  /// * [onSendProgress] - A [ProgressCallback] that can be used to get the send progress
  /// * [onReceiveProgress] - A [ProgressCallback] that can be used to get the receive progress
  ///
  /// Returns a [Future] containing a [Response] with a [GuardianLinkResponse] as data
  /// Throws [DioException] if API call or serialization fails
  Future<Response<GuardianLinkResponse>> postGuardianLinkApiV1GuardianLinksPost({ 
    required GuardianLinkCreateRequest guardianLinkCreateRequest,
    CancelToken? cancelToken,
    Map<String, dynamic>? headers,
    Map<String, dynamic>? extra,
    ValidateStatus? validateStatus,
    ProgressCallback? onSendProgress,
    ProgressCallback? onReceiveProgress,
  }) async {
    final _path = r'/api/v1/guardian-links';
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
      const _type = FullType(GuardianLinkCreateRequest);
      _bodyData = _serializers.serialize(guardianLinkCreateRequest, specifiedType: _type);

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

    GuardianLinkResponse? _responseData;

    try {
      final rawResponse = _response.data;
      _responseData = rawResponse == null ? null : _serializers.deserialize(
        rawResponse,
        specifiedType: const FullType(GuardianLinkResponse),
      ) as GuardianLinkResponse;

    } catch (error, stackTrace) {
      throw DioException(
        requestOptions: _response.requestOptions,
        response: _response,
        type: DioExceptionType.unknown,
        error: error,
        stackTrace: stackTrace,
      );
    }

    return Response<GuardianLinkResponse>(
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
