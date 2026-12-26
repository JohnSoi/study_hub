/**
 * API-функции CRM: лиды и работа менеджера с ними.
 */
import { apiClient } from "./client";
import type { Lead, LeadCreatePayload, LeadUpdatePayload } from "./cabinetTypes";

/**
 * Загружает лиды в доступной области.
 *
 * @returns Список лидов от новых к старым.
 * @throws AxiosError При ошибке API или недостатке прав.
 * @remarks Менеджер видит только назначенные ему лиды.
 * @example
 * const leads = await fetchLeads();
 */
export async function fetchLeads(): Promise<Lead[]> {
  const response = await apiClient.get<Lead[]>("/leads");
  return response.data;
}

/**
 * Создаёт лид сотрудником CRM.
 *
 * @param payload - Контакты, источник, курс, филиал и комментарий.
 * @returns Созданный лид.
 * @throws AxiosError При ошибке валидации или недостатке прав.
 * @remarks Менеджер может создавать лиды; телефон шифруется backend.
 * @example
 * const lead = await createLead({ name: "Иван", phone: "+79990000000", email: "ivan@example.com" });
 */
export async function createLead(payload: LeadCreatePayload): Promise<Lead> {
  const response = await apiClient.post<Lead>("/leads", payload);
  return response.data;
}

/**
 * Обновляет разрешённые поля лида.
 *
 * @param leadId - UUID лида.
 * @param payload - Новый комментарий, статус воронки или контакт/ссылки.
 * @returns Обновлённый лид.
 * @throws AxiosError При запрещённом поле для роли или устаревшем статусе.
 * @remarks Менеджер может менять только комментарий и статус воронки без `accepted`/`rejected`.
 * @example
 * const lead = await updateLead(leadId, { comment: "Созвонились", status: "contacted" });
 */
export async function updateLead(leadId: string, payload: LeadUpdatePayload): Promise<Lead> {
  const response = await apiClient.patch<Lead>(`/leads/${leadId}`, payload);
  return response.data;
}
