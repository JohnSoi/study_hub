/**
 * API-функции управления пользователями, филиалами и связями с подопечными.
 */
import { apiClient } from "./client";
import type {
  AdminUser,
  AdminUserCreatePayload,
  AdminUserList,
  AdminUserUpdatePayload,
  Branch,
  BranchCreatePayload,
  GuardianLink,
} from "./cabinetTypes";

/**
 * Загружает список пользователей для администратора или директора.
 *
 * @param params - Фильтры филиала/поиска и параметры пагинации.
 * @returns Страница пользователей с общим количеством.
 * @throws AxiosError При ошибке API или недостатке прав.
 * @remarks Доступ зависит от роли: директор видит только сотрудников видимых филиалов.
 * @example
 * const page = await fetchAdminUsers({ search: "teacher" });
 */
export async function fetchAdminUsers(params?: {
  branch_id?: string;
  search?: string;
  page?: number;
  page_size?: number;
}): Promise<AdminUserList> {
  const response = await apiClient.get<AdminUserList>("/admin/users", { params });
  return response.data;
}

/**
 * Создаёт сотрудника или администратора через панель управления.
 *
 * @param payload - Email, пароль, ФИО, роль и филиал доступа.
 * @returns Созданный пользователь.
 * @throws AxiosError При занятом email, ошибках валидации или недостатке прав.
 * @remarks Директор может создавать только роли из разрешённого набора.
 * @example
 * const user = await createAdminUser({ email: "t@example.com", password: "password-123456", full_name: "Иван", role: "teacher", branch_id });
 */
export async function createAdminUser(payload: AdminUserCreatePayload): Promise<AdminUser> {
  const response = await apiClient.post<AdminUser>("/admin/users", payload);
  return response.data;
}

/**
 * Изменяет профиль, роль, активность или пароль пользователя.
 *
 * @param userId - UUID пользователя.
 * @param payload - Изменяемые поля пользователя.
 * @returns Обновлённый пользователь.
 * @throws AxiosError При ошибке API, конфликте или недостатке прав.
 * @remarks Смена пароля и деактивация отзывают refresh-сессии пользователя.
 * @example
 * const user = await updateAdminUser(id, { is_active: false });
 */
export async function updateAdminUser(userId: string, payload: AdminUserUpdatePayload): Promise<AdminUser> {
  const response = await apiClient.patch<AdminUser>(`/admin/users/${userId}`, payload);
  return response.data;
}

/**
 * Загружает филиалы, видимые текущему сотруднику.
 *
 * @returns Список филиалов.
 * @throws AxiosError При ошибке API или недостатке прав.
 * @remarks Администратор с `has_all_branches` видит все филиалы.
 * @example
 * const branches = await fetchBranches();
 */
export async function fetchBranches(): Promise<Branch[]> {
  const response = await apiClient.get<Branch[]>("/branches");
  return response.data;
}

/**
 * Создаёт новый филиал.
 *
 * @param payload - Параметры филиала: название, часовой пояс, валюта и публичность.
 * @returns Созданный филиал.
 * @throws AxiosError При ошибке валидации или недостатке прав администратора.
 * @remarks Создавать филиалы может только администратор.
 * @example
 * const branch = await createBranch({ name: "Центр", timezone: "Europe/Moscow", currency: "RUB", is_online: false, is_public: true });
 */
export async function createBranch(payload: BranchCreatePayload): Promise<Branch> {
  const response = await apiClient.post<Branch>("/branches", payload);
  return response.data;
}

/**
 * Закрывает филиал с указанной датой и временем.
 *
 * @param branchId - UUID филиала.
 * @param closesAt - Дата закрытия в ISO 8601.
 * @returns Обновлённый филиал.
 * @throws AxiosError При активных группах/преподавателях (`409`) или недостатке прав.
 * @remarks Если `closes_at` наступит при наличии активных ресурсов, закрытие будет заблокировано.
 * @example
 * const branch = await closeBranch(branchId, new Date().toISOString());
 */
export async function closeBranch(branchId: string, closesAt: string): Promise<Branch> {
  const response = await apiClient.post<Branch>(`/branches/${branchId}/close`, { closes_at: closesAt });
  return response.data;
}

/**
 * Открывает ранее закрытый филиал.
 *
 * @param branchId - UUID филиала.
 * @returns Обновлённый филиал.
 * @throws AxiosError При ошибке API или недостатке прав.
 * @remarks Сбрасывает `closes_at` и возвращает филиал в активный режим.
 * @example
 * const branch = await reopenBranch(branchId);
 */
export async function reopenBranch(branchId: string): Promise<Branch> {
  const response = await apiClient.post<Branch>(`/branches/${branchId}/reopen`);
  return response.data;
}

/**
 * Загружает связи «родитель/куратор — студент» согласно роли пользователя.
 *
 * @returns Список связей от новых к старым.
 * @throws AxiosError При ошибке API или недостатке прав.
 * @remarks Родитель видит своих подопечных, студент — запросы связи с собой.
 * @example
 * const links = await fetchGuardianLinks();
 */
export async function fetchGuardianLinks(): Promise<GuardianLink[]> {
  const response = await apiClient.get<GuardianLink[]>("/guardian-links");
  return response.data;
}

/**
 * Создаёт запрос связи родителя со студентом по email.
 *
 * @param studentEmail - Email студента.
 * @param relation - Тип родственной связи.
 * @returns Созданная связь в статусе `pending`.
 * @throws AxiosError Если студент не найден (`404`) или связь уже существует (`409`).
 * @remarks Подтвердить связь должен сам студент в своём кабинете.
 * @example
 * const link = await createGuardianLink("student@example.com", "parent");
 */
export async function createGuardianLink(studentEmail: string, relation: string = "parent"): Promise<GuardianLink> {
  const response = await apiClient.post<GuardianLink>("/guardian-links", {
    student_email: studentEmail,
    relation,
  });
  return response.data;
}

/**
 * Отзывает связь с подопечным.
 *
 * @param linkId - UUID связи.
 * @returns Ничего не возвращает.
 * @throws AxiosError При ошибке API или недостатке прав.
 * @remarks Идемпотентно переводит связь в статус `revoked`.
 * @example
 * await revokeGuardianLink(linkId);
 */
export async function revokeGuardianLink(linkId: string): Promise<void> {
  await apiClient.delete(`/guardian-links/${linkId}`);
}
