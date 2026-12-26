/// Репозиторий групп и студентов группы для преподавателя.
library;

import 'package:studyhub_api/studyhub_api.dart' as generated;

import 'api_client.dart';
import 'api_error.dart';

/// Загружает доступные преподавателю группы и их активных студентов.
class GroupsRepository {
  /// Создаёт репозиторий групп.
  GroupsRepository({required ApiClient apiClient})
      : _api =
            generated.GroupsApi(apiClient.dio, generated.standardSerializers);

  final generated.GroupsApi _api;

  /// Загружает группы, видимые текущему сотруднику.
  Future<List<generated.GroupResponse>> getGroups() async {
    final response = await runApiCall(() => _api.getGroupsApiV1GroupsGet());

    return response.data?.toList() ?? <generated.GroupResponse>[];
  }

  /// Загружает карточку группы.
  Future<generated.GroupResponse> getGroup(String groupId) async {
    final response = await runApiCall(
      () => _api.getGroupApiV1GroupsGroupIdGet(groupId: groupId),
    );

    return response.data!;
  }

  /// Загружает записи студентов группы.
  Future<List<generated.GroupStudentResponse>> getGroupStudents(
      String groupId) async {
    final response = await runApiCall(
      () =>
          _api.getGroupStudentsApiV1GroupsGroupIdStudentsGet(groupId: groupId),
    );

    return response.data?.toList() ?? <generated.GroupStudentResponse>[];
  }
}
