/// Репозиторий связей «родитель/куратор — студент».
library;

import 'package:studyhub_api/studyhub_api.dart' as generated;

import 'api_client.dart';
import 'api_error.dart';

/// Загружает, создаёт, подтверждает и отзывает связи с подопечными.
class GuardiansRepository {
  /// Создаёт репозиторий связей с подопечными.
  GuardiansRepository({required ApiClient apiClient})
      : _api = generated.GuardiansApi(
            apiClient.dio, generated.standardSerializers);

  final generated.GuardiansApi _api;

  /// Загружает связи согласно роли пользователя.
  Future<List<generated.GuardianLinkResponse>> getLinks() async {
    final response =
        await runApiCall(() => _api.getGuardianLinksApiV1GuardianLinksGet());

    return response.data?.toList() ?? <generated.GuardianLinkResponse>[];
  }

  /// Создаёт запрос связи по email студента.
  Future<generated.GuardianLinkResponse> createLink({
    required String studentEmail,
    String relation = 'parent',
  }) async {
    final generated.GuardianLinkCreateRequest request =
        generated.GuardianLinkCreateRequest(
      (generated.GuardianLinkCreateRequestBuilder builder) => builder
        ..studentEmail = studentEmail
        ..relation = relation,
    );
    final response = await runApiCall(
      () => _api.postGuardianLinkApiV1GuardianLinksPost(
          guardianLinkCreateRequest: request),
    );

    return response.data!;
  }

  /// Подтверждает запрос связи студентом.
  Future<generated.GuardianLinkResponse> confirmLink(String linkId) async {
    final response = await runApiCall(
      () => _api.postConfirmGuardianLinkApiV1GuardianLinksLinkIdConfirmPost(
          linkId: linkId),
    );

    return response.data!;
  }

  /// Отзывает связь.
  Future<void> revokeLink(String linkId) async {
    await runApiCall(
      () =>
          _api.deleteGuardianLinkApiV1GuardianLinksLinkIdDelete(linkId: linkId),
    );
  }
}
