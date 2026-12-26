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
import 'package:studyhub_api/src/model/invoice_response.dart';
import 'package:studyhub_api/src/model/invoice_status.dart';
import 'package:studyhub_api/src/model/ledger_entry_response.dart';
import 'package:studyhub_api/src/model/subscription_response.dart';

class BillingApi {

  final Dio _dio;

  final Serializers _serializers;

  const BillingApi(this._dio, this._serializers);

  /// Список счетов
  /// Возвращает счета, доступные пользователю, с фильтрами.  Args:     student_id: Необязательный фильтр по студенту.     branch_id: Необязательный фильтр по филиалу.     invoice_status: Необязательный фильтр по статусу счёта.     current_user: Аутентифицированный пользователь.     session: Асинхронная сессия SQLAlchemy.  Returns:     list[InvoiceResponse]: Доступные счета с суммами оплат.  Raises:     NotFoundError: Если фильтр филиала вне видимой области сотрудника.  Notes:     Админ/директор видят видимые филиалы, менеджер — студентов своих лидов,     студент — свои счета, родитель — счета подопечных.  Examples:     &gt;&gt;&gt; response &#x3D; client.get(\&quot;/api/v1/invoices\&quot;, headers&#x3D;headers)
  ///
  /// Parameters:
  /// * [studentId] 
  /// * [branchId] 
  /// * [status] 
  /// * [cancelToken] - A [CancelToken] that can be used to cancel the operation
  /// * [headers] - Can be used to add additional headers to the request
  /// * [extras] - Can be used to add flags to the request
  /// * [validateStatus] - A [ValidateStatus] callback that can be used to determine request success based on the HTTP status of the response
  /// * [onSendProgress] - A [ProgressCallback] that can be used to get the send progress
  /// * [onReceiveProgress] - A [ProgressCallback] that can be used to get the receive progress
  ///
  /// Returns a [Future] containing a [Response] with a [BuiltList<InvoiceResponse>] as data
  /// Throws [DioException] if API call or serialization fails
  Future<Response<BuiltList<InvoiceResponse>>> getInvoicesApiV1InvoicesGet({ 
    String? studentId,
    String? branchId,
    InvoiceStatus? status,
    CancelToken? cancelToken,
    Map<String, dynamic>? headers,
    Map<String, dynamic>? extra,
    ValidateStatus? validateStatus,
    ProgressCallback? onSendProgress,
    ProgressCallback? onReceiveProgress,
  }) async {
    final _path = r'/api/v1/invoices';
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
      r'student_id': encodeQueryParameter(_serializers, studentId, const FullType(String)),
      r'branch_id': encodeQueryParameter(_serializers, branchId, const FullType(String)),
      r'status': encodeQueryParameter(_serializers, status, const FullType(InvoiceStatus)),
    };

    final _response = await _dio.request<Object>(
      _path,
      options: _options,
      queryParameters: _queryParameters,
      cancelToken: cancelToken,
      onSendProgress: onSendProgress,
      onReceiveProgress: onReceiveProgress,
    );

    BuiltList<InvoiceResponse>? _responseData;

    try {
      final rawResponse = _response.data;
      _responseData = rawResponse == null ? null : _serializers.deserialize(
        rawResponse,
        specifiedType: const FullType(BuiltList, [FullType(InvoiceResponse)]),
      ) as BuiltList<InvoiceResponse>;

    } catch (error, stackTrace) {
      throw DioException(
        requestOptions: _response.requestOptions,
        response: _response,
        type: DioExceptionType.unknown,
        error: error,
        stackTrace: stackTrace,
      );
    }

    return Response<BuiltList<InvoiceResponse>>(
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

  /// Журнал списаний студента
  /// Возвращает append-only журнал списаний по абонементам студента.  Args:     student_id: UUID студента.     subscription_id: Необязательный фильтр по абонементу.     current_user: Аутентифицированный пользователь.     session: Асинхронная сессия SQLAlchemy.  Returns:     list[LedgerEntryResponse]: Записи журнала от новых к старым.  Raises:     NotFoundError: Если студент недоступен пользователю.     UnprocessableError: Если цель не активный студент.  Notes:     Записи журнала не изменяются; исправления создают компенсирующие записи.  Examples:     &gt;&gt;&gt; response &#x3D; client.get(f\&quot;/api/v1/students/{student_id}/ledger\&quot;, headers&#x3D;headers)
  ///
  /// Parameters:
  /// * [studentId] 
  /// * [subscriptionId] 
  /// * [cancelToken] - A [CancelToken] that can be used to cancel the operation
  /// * [headers] - Can be used to add additional headers to the request
  /// * [extras] - Can be used to add flags to the request
  /// * [validateStatus] - A [ValidateStatus] callback that can be used to determine request success based on the HTTP status of the response
  /// * [onSendProgress] - A [ProgressCallback] that can be used to get the send progress
  /// * [onReceiveProgress] - A [ProgressCallback] that can be used to get the receive progress
  ///
  /// Returns a [Future] containing a [Response] with a [BuiltList<LedgerEntryResponse>] as data
  /// Throws [DioException] if API call or serialization fails
  Future<Response<BuiltList<LedgerEntryResponse>>> getStudentLedgerApiV1StudentsStudentIdLedgerGet({ 
    required String studentId,
    String? subscriptionId,
    CancelToken? cancelToken,
    Map<String, dynamic>? headers,
    Map<String, dynamic>? extra,
    ValidateStatus? validateStatus,
    ProgressCallback? onSendProgress,
    ProgressCallback? onReceiveProgress,
  }) async {
    final _path = r'/api/v1/students/{student_id}/ledger'.replaceAll('{' r'student_id' '}', encodeQueryParameter(_serializers, studentId, const FullType(String)).toString());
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
      r'subscription_id': encodeQueryParameter(_serializers, subscriptionId, const FullType(String)),
    };

    final _response = await _dio.request<Object>(
      _path,
      options: _options,
      queryParameters: _queryParameters,
      cancelToken: cancelToken,
      onSendProgress: onSendProgress,
      onReceiveProgress: onReceiveProgress,
    );

    BuiltList<LedgerEntryResponse>? _responseData;

    try {
      final rawResponse = _response.data;
      _responseData = rawResponse == null ? null : _serializers.deserialize(
        rawResponse,
        specifiedType: const FullType(BuiltList, [FullType(LedgerEntryResponse)]),
      ) as BuiltList<LedgerEntryResponse>;

    } catch (error, stackTrace) {
      throw DioException(
        requestOptions: _response.requestOptions,
        response: _response,
        type: DioExceptionType.unknown,
        error: error,
        stackTrace: stackTrace,
      );
    }

    return Response<BuiltList<LedgerEntryResponse>>(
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

  /// Абонементы студента
  /// Возвращает абонементы студента с проверкой доступа.  Args:     student_id: UUID студента.     current_user: Аутентифицированный пользователь.     session: Асинхронная сессия SQLAlchemy.  Returns:     list[SubscriptionResponse]: Абонементы студента от новых к старым.  Raises:     NotFoundError: Если студент недоступен пользователю.     UnprocessableError: Если цель не активный студент.  Notes:     Доступ имеют админ/директор, менеджер своих лидов, студент и родитель.  Examples:     &gt;&gt;&gt; response &#x3D; client.get(f\&quot;/api/v1/students/{student_id}/subscriptions\&quot;, headers&#x3D;headers)
  ///
  /// Parameters:
  /// * [studentId] 
  /// * [cancelToken] - A [CancelToken] that can be used to cancel the operation
  /// * [headers] - Can be used to add additional headers to the request
  /// * [extras] - Can be used to add flags to the request
  /// * [validateStatus] - A [ValidateStatus] callback that can be used to determine request success based on the HTTP status of the response
  /// * [onSendProgress] - A [ProgressCallback] that can be used to get the send progress
  /// * [onReceiveProgress] - A [ProgressCallback] that can be used to get the receive progress
  ///
  /// Returns a [Future] containing a [Response] with a [BuiltList<SubscriptionResponse>] as data
  /// Throws [DioException] if API call or serialization fails
  Future<Response<BuiltList<SubscriptionResponse>>> getStudentSubscriptionsApiV1StudentsStudentIdSubscriptionsGet({ 
    required String studentId,
    CancelToken? cancelToken,
    Map<String, dynamic>? headers,
    Map<String, dynamic>? extra,
    ValidateStatus? validateStatus,
    ProgressCallback? onSendProgress,
    ProgressCallback? onReceiveProgress,
  }) async {
    final _path = r'/api/v1/students/{student_id}/subscriptions'.replaceAll('{' r'student_id' '}', encodeQueryParameter(_serializers, studentId, const FullType(String)).toString());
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

    BuiltList<SubscriptionResponse>? _responseData;

    try {
      final rawResponse = _response.data;
      _responseData = rawResponse == null ? null : _serializers.deserialize(
        rawResponse,
        specifiedType: const FullType(BuiltList, [FullType(SubscriptionResponse)]),
      ) as BuiltList<SubscriptionResponse>;

    } catch (error, stackTrace) {
      throw DioException(
        requestOptions: _response.requestOptions,
        response: _response,
        type: DioExceptionType.unknown,
        error: error,
        stackTrace: stackTrace,
      );
    }

    return Response<BuiltList<SubscriptionResponse>>(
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
