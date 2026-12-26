/**
 * API-функции отзывов, оценок преподавателей и модерации.
 */
import { apiClient } from "./client";
import type {
  ModerationDecision,
  ModerationQueue,
  Review,
  TeacherRating,
  TeacherRatingSummary,
} from "./cabinetTypes";

/**
 * Загружает очередь модерации отзывов и комментариев к оценкам.
 *
 * @returns Очередь из отзывов и оценок преподавателей.
 * @throws AxiosError При ошибке API или недостатке прав.
 * @remarks Доступно администратору, директору и менеджеру.
 * @example
 * const queue = await fetchModerationQueue();
 */
export async function fetchModerationQueue(): Promise<ModerationQueue> {
  const response = await apiClient.get<ModerationQueue>("/moderation/queue");
  return response.data;
}

/**
 * Принимает решение по отзыву о курсе.
 *
 * @param reviewId - UUID отзыва.
 * @param decision - Решение `approve` или `reject`.
 * @param reason - Причина отклонения (обязательна для `reject`).
 * @returns Обновлённый отзыв.
 * @throws AxiosError При отсутствии причины отклонения или недостатке прав.
 * @remarks При одобрении отзыв становится публичным; причины не содержат ПД.
 * @example
 * const review = await moderateReview(reviewId, "approve");
 */
export async function moderateReview(
  reviewId: string,
  decision: ModerationDecision,
  reason?: string,
): Promise<Review> {
  const response = await apiClient.post<Review>(`/reviews/${reviewId}/moderate`, {
    decision,
    reason: reason ?? null,
  });
  return response.data;
}

/**
 * Принимает решение по комментарию к оценке преподавателя.
 *
 * @param ratingId - UUID оценки.
 * @param decision - Решение `approve` или `reject`.
 * @param reason - Причина отклонения (обязательна для `reject`).
 * @returns Обновлённая оценка.
 * @throws AxiosError При отсутствии причины отклонения или недостатке прав.
 * @remarks Числовая оценка сохраняется независимо от решения по комментарию.
 * @example
 * const rating = await moderateTeacherRating(ratingId, "reject", "Некорректный текст");
 */
export async function moderateTeacherRating(
  ratingId: string,
  decision: ModerationDecision,
  reason?: string,
): Promise<TeacherRating> {
  const response = await apiClient.post<TeacherRating>(`/teacher-ratings/${ratingId}/moderate`, {
    decision,
    reason: reason ?? null,
  });
  return response.data;
}

/**
 * Загружает отзывы о курсе, видимые пользователю.
 *
 * @param courseId - UUID курса.
 * @returns Список отзывов о курсе.
 * @throws AxiosError При ошибке API или недоступном курсе.
 * @remarks Студент видит только свои отзывы, администратор и модератор — все.
 * @example
 * const reviews = await fetchCourseReviews(courseId);
 */
export async function fetchCourseReviews(courseId: string): Promise<Review[]> {
  const response = await apiClient.get<Review[]>(`/courses/${courseId}/reviews`);
  return response.data;
}

/**
 * Создаёт отзыв о курсе от имени студента.
 *
 * @param courseId - UUID курса.
 * @param payload - Оценка 1–5 и текст отзыва.
 * @returns Созданный отзыв в статусе `pending`.
 * @throws AxiosError Если у студента нет записи на курс или ошибка валидации.
 * @remarks Отзыв публикуется только после модерации.
 * @example
 * const review = await createCourseReview(courseId, { rating: 5, text: "Отличный курс" });
 */
export async function createCourseReview(
  courseId: string,
  payload: { rating: number; text: string },
): Promise<Review> {
  const response = await apiClient.post<Review>(`/courses/${courseId}/reviews`, payload);
  return response.data;
}

/**
 * Загружает собственную оценку преподавателя студентом.
 *
 * @param teacherId - UUID преподавателя.
 * @returns Оценка студента.
 * @throws AxiosError Если оценка ещё не выставлена (`404`).
 * @remarks Доступно только студенту.
 * @example
 * const rating = await fetchOwnTeacherRating(teacherId);
 */
export async function fetchOwnTeacherRating(teacherId: string): Promise<TeacherRating> {
  const response = await apiClient.get<TeacherRating>(`/teachers/${teacherId}/rating`);
  return response.data;
}

/**
 * Создаёт или обновляет оценку преподавателя студентом.
 *
 * @param teacherId - UUID преподавателя.
 * @param payload - Оценка 1–5 и необязательный комментарий.
 * @returns Созданная или обновлённая оценка.
 * @throws AxiosError При отсутствии записи в группе преподавателя или самооценке.
 * @remarks Комментарий проходит модерацию; числовая оценка учитывается сразу.
 * @example
 * const rating = await upsertTeacherRating(teacherId, { rating: 5, comment: "Отличный преподаватель" });
 */
export async function upsertTeacherRating(
  teacherId: string,
  payload: { rating: number; comment?: string | null },
): Promise<TeacherRating> {
  const response = await apiClient.put<TeacherRating>(`/teachers/${teacherId}/rating`, payload);
  return response.data;
}

/**
 * Загружает сводку оценок преподавателя.
 *
 * @param teacherId - UUID преподавателя.
 * @returns Средняя оценка, количество оценок и одобренные комментарии.
 * @throws AxiosError При ошибке API или недостатке прав.
 * @remarks Авторы оценок возвращаются только администратору, директору и завучу группы.
 * @example
 * const summary = await fetchTeacherRatingSummary(teacherId);
 */
export async function fetchTeacherRatingSummary(teacherId: string): Promise<TeacherRatingSummary> {
  const response = await apiClient.get<TeacherRatingSummary>(`/teachers/${teacherId}/rating-summary`);
  return response.data;
}
