/// Репозиторий финансов: счета, абонементы и журнал списаний.
library;

import 'package:studyhub_api/studyhub_api.dart' as generated;

import 'api_client.dart';
import 'api_error.dart';

/// Загружает счета, абонементы и журнал списаний студента.
class BillingRepository {
  /// Создаёт репозиторий финансов.
  BillingRepository({required ApiClient apiClient})
      : _api =
            generated.BillingApi(apiClient.dio, generated.standardSerializers);

  final generated.BillingApi _api;

  /// Загружает счета (с фильтром по студенту при необходимости).
  Future<List<generated.InvoiceResponse>> getInvoices(
      {String? studentId}) async {
    final response = await runApiCall(
      () => _api.getInvoicesApiV1InvoicesGet(studentId: studentId),
    );

    return response.data?.toList() ?? <generated.InvoiceResponse>[];
  }

  /// Загружает абонементы студента.
  Future<List<generated.SubscriptionResponse>> getStudentSubscriptions(
      String studentId) async {
    final response = await runApiCall(
      () => _api.getStudentSubscriptionsApiV1StudentsStudentIdSubscriptionsGet(
          studentId: studentId),
    );

    return response.data?.toList() ?? <generated.SubscriptionResponse>[];
  }

  /// Загружает журнал списаний студента.
  Future<List<generated.LedgerEntryResponse>> getStudentLedger(
      String studentId) async {
    final response = await runApiCall(
      () => _api.getStudentLedgerApiV1StudentsStudentIdLedgerGet(
          studentId: studentId),
    );

    return response.data?.toList() ?? <generated.LedgerEntryResponse>[];
  }
}
