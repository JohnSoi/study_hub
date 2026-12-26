//
// AUTO-GENERATED FILE, DO NOT MODIFY!
//

import 'dart:async';

import 'package:built_value/json_object.dart';
import 'package:built_value/serializer.dart';
import 'package:dio/dio.dart';

import 'package:studyhub_api/src/api_util.dart';
import 'package:studyhub_api/src/model/date.dart';
import 'package:studyhub_api/src/model/http_validation_error.dart';
import 'package:studyhub_api/src/model/student_analytics_response.dart';
import 'package:studyhub_api/src/model/teacher_analytics_response.dart';

class AnalyticsApi {

  final Dio _dio;

  final Serializers _serializers;

  const AnalyticsApi(this._dio, this._serializers);

  /// Отчёт по студенту
  /// Возвращает аналитический отчёт по студенту за период.  Args:     student_id: UUID студента.     from_date: Начальная дата периода (включительно).     to_date: Конечная дата периода (включительно).     tz: Необязательный часовой пояс IANA (по умолчанию часовой пояс         активной группы студента или &#x60;UTC&#x60;).     current_user: Аутентифицированный администратор, директор, сам студент         или его подтверждённый родитель.     session: Асинхронная сессия SQLAlchemy.  Returns:     StudentAnalyticsResponse: Посещаемость, сдачи, тесты, оценки, абонементы     и история переводов студента.  Raises:     NotFoundError: Если студент не найден или недоступен пользователю.     ForbiddenError: Если роль не может просматривать отчёт студента.     UnprocessableError: Если параметры периода некорректны (&#x60;invalid_query&#x60;).  Notes:     Преподаватель, завуч и менеджер получают &#x60;403&#x60;; студент видит только     себя, родитель — только подопечных с активной связью.  Examples:     &gt;&gt;&gt; response &#x3D; client.get(     ...     f\&quot;/api/v1/analytics/students/{student_id}?from&#x3D;2027-01-01&amp;to&#x3D;2027-01-31\&quot;,     ...     headers&#x3D;student_headers,     ... )
  ///
  /// Parameters:
  /// * [studentId] 
  /// * [from] 
  /// * [to] 
  /// * [tz] 
  /// * [cancelToken] - A [CancelToken] that can be used to cancel the operation
  /// * [headers] - Can be used to add additional headers to the request
  /// * [extras] - Can be used to add flags to the request
  /// * [validateStatus] - A [ValidateStatus] callback that can be used to determine request success based on the HTTP status of the response
  /// * [onSendProgress] - A [ProgressCallback] that can be used to get the send progress
  /// * [onReceiveProgress] - A [ProgressCallback] that can be used to get the receive progress
  ///
  /// Returns a [Future] containing a [Response] with a [StudentAnalyticsResponse] as data
  /// Throws [DioException] if API call or serialization fails
  Future<Response<StudentAnalyticsResponse>> getStudentAnalyticsEndpointApiV1AnalyticsStudentsStudentIdGet({ 
    required String studentId,
    required Date from,
    required Date to,
    String? tz,
    CancelToken? cancelToken,
    Map<String, dynamic>? headers,
    Map<String, dynamic>? extra,
    ValidateStatus? validateStatus,
    ProgressCallback? onSendProgress,
    ProgressCallback? onReceiveProgress,
  }) async {
    final _path = r'/api/v1/analytics/students/{student_id}'.replaceAll('{' r'student_id' '}', encodeQueryParameter(_serializers, studentId, const FullType(String)).toString());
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
      r'from': encodeQueryParameter(_serializers, from, const FullType(Date)),
      r'to': encodeQueryParameter(_serializers, to, const FullType(Date)),
      r'tz': encodeQueryParameter(_serializers, tz, const FullType(String)),
    };

    final _response = await _dio.request<Object>(
      _path,
      options: _options,
      queryParameters: _queryParameters,
      cancelToken: cancelToken,
      onSendProgress: onSendProgress,
      onReceiveProgress: onReceiveProgress,
    );

    StudentAnalyticsResponse? _responseData;

    try {
      final rawResponse = _response.data;
      _responseData = rawResponse == null ? null : _serializers.deserialize(
        rawResponse,
        specifiedType: const FullType(StudentAnalyticsResponse),
      ) as StudentAnalyticsResponse;

    } catch (error, stackTrace) {
      throw DioException(
        requestOptions: _response.requestOptions,
        response: _response,
        type: DioExceptionType.unknown,
        error: error,
        stackTrace: stackTrace,
      );
    }

    return Response<StudentAnalyticsResponse>(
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

  /// Отчёт по преподавателю
  /// Возвращает аналитический отчёт по преподавателю за период.  Args:     teacher_id: UUID преподавателя.     from_date: Начальная дата периода (включительно).     to_date: Конечная дата периода (включительно).     tz: Необязательный часовой пояс IANA (по умолчанию часовой пояс         филиала первой группы преподавателя или &#x60;UTC&#x60;).     current_user: Аутентифицированный администратор, директор, завуч или         сам преподаватель.     session: Асинхронная сессия SQLAlchemy.  Returns:     TeacherAnalyticsResponse: Нагрузка, посещаемость его групп, начисления     и средняя оценка преподавателя.  Raises:     NotFoundError: Если преподаватель не найден или недоступен пользователю.     ForbiddenError: Если роль не может просматривать отчёт преподавателя.     UnprocessableError: Если параметры периода некорректны (&#x60;invalid_query&#x60;).  Notes:     Преподаватель видит только себя; завуч — преподавателей своих групп;     директор — преподавателей видимых филиалов.  Examples:     &gt;&gt;&gt; response &#x3D; client.get(     ...     f\&quot;/api/v1/analytics/teachers/{teacher_id}?from&#x3D;2027-01-01&amp;to&#x3D;2027-01-31\&quot;,     ...     headers&#x3D;teacher_headers,     ... )
  ///
  /// Parameters:
  /// * [teacherId] 
  /// * [from] 
  /// * [to] 
  /// * [tz] 
  /// * [cancelToken] - A [CancelToken] that can be used to cancel the operation
  /// * [headers] - Can be used to add additional headers to the request
  /// * [extras] - Can be used to add flags to the request
  /// * [validateStatus] - A [ValidateStatus] callback that can be used to determine request success based on the HTTP status of the response
  /// * [onSendProgress] - A [ProgressCallback] that can be used to get the send progress
  /// * [onReceiveProgress] - A [ProgressCallback] that can be used to get the receive progress
  ///
  /// Returns a [Future] containing a [Response] with a [TeacherAnalyticsResponse] as data
  /// Throws [DioException] if API call or serialization fails
  Future<Response<TeacherAnalyticsResponse>> getTeacherAnalyticsEndpointApiV1AnalyticsTeachersTeacherIdGet({ 
    required String teacherId,
    required Date from,
    required Date to,
    String? tz,
    CancelToken? cancelToken,
    Map<String, dynamic>? headers,
    Map<String, dynamic>? extra,
    ValidateStatus? validateStatus,
    ProgressCallback? onSendProgress,
    ProgressCallback? onReceiveProgress,
  }) async {
    final _path = r'/api/v1/analytics/teachers/{teacher_id}'.replaceAll('{' r'teacher_id' '}', encodeQueryParameter(_serializers, teacherId, const FullType(String)).toString());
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
      r'from': encodeQueryParameter(_serializers, from, const FullType(Date)),
      r'to': encodeQueryParameter(_serializers, to, const FullType(Date)),
      r'tz': encodeQueryParameter(_serializers, tz, const FullType(String)),
    };

    final _response = await _dio.request<Object>(
      _path,
      options: _options,
      queryParameters: _queryParameters,
      cancelToken: cancelToken,
      onSendProgress: onSendProgress,
      onReceiveProgress: onReceiveProgress,
    );

    TeacherAnalyticsResponse? _responseData;

    try {
      final rawResponse = _response.data;
      _responseData = rawResponse == null ? null : _serializers.deserialize(
        rawResponse,
        specifiedType: const FullType(TeacherAnalyticsResponse),
      ) as TeacherAnalyticsResponse;

    } catch (error, stackTrace) {
      throw DioException(
        requestOptions: _response.requestOptions,
        response: _response,
        type: DioExceptionType.unknown,
        error: error,
        stackTrace: stackTrace,
      );
    }

    return Response<TeacherAnalyticsResponse>(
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
