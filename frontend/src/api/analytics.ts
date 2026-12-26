/**
 * API-функции аналитики и отчётов StudyHub.
 */
import { apiClient } from "./client";
import type { OverviewAnalytics, TeacherAnalytics } from "./cabinetTypes";

/**
 * Загружает сводный обзор по видимым филиалам за период.
 *
 * @param from - Начальная дата `YYYY-MM-DD`.
 * @param to - Конечная дата `YYYY-MM-DD`.
 * @param tz - Необязательный часовой пояс IANA.
 * @returns Сводные показатели по филиалам.
 * @throws AxiosError При некорректном периоде (`422`) или недостатке прав.
 * @remarks Доступно только администратору и директору.
 * @example
 * const overview = await fetchOverviewAnalytics("2027-01-01", "2027-01-31");
 */
export async function fetchOverviewAnalytics(from: string, to: string, tz?: string): Promise<OverviewAnalytics> {
  const params: { from: string; to: string; tz?: string } = { from, to };

  if (tz !== undefined) {
    params.tz = tz;
  }

  const response = await apiClient.get<OverviewAnalytics>("/analytics/overview", { params });
  return response.data;
}

/**
 * Загружает отчёт по преподавателю за период.
 *
 * @param teacherId - UUID преподавателя.
 * @param from - Начальная дата `YYYY-MM-DD`.
 * @param to - Конечная дата `YYYY-MM-DD`.
 * @param tz - Необязательный часовой пояс IANA.
 * @returns Нагрузка, посещаемость, начисления и рейтинг преподавателя.
 * @throws AxiosError При некорректном периоде или недоступном преподавателе.
 * @remarks Преподаватель может запросить только собственный отчёт.
 * @example
 * const report = await fetchTeacherAnalytics(teacherId, "2027-01-01", "2027-01-31");
 */
export async function fetchTeacherAnalytics(
  teacherId: string,
  from: string,
  to: string,
  tz?: string,
): Promise<TeacherAnalytics> {
  const params: { from: string; to: string; tz?: string } = { from, to };

  if (tz !== undefined) {
    params.tz = tz;
  }

  const response = await apiClient.get<TeacherAnalytics>(`/analytics/teachers/${teacherId}`, { params });
  return response.data;
}
