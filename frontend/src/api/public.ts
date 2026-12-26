/**
 * Публичные HTTP-эндпоинты StudyHub для каталога, преподавателей, филиалов,
 * отзывов и заявок.
 */
import { apiClient } from "./client";
import type {
  PublicBranch,
  PublicCourseCard,
  PublicCourseDetail,
  PublicLeadCreated,
  PublicLeadCreateRequest,
  PublicReview,
  PublicTeacher,
  PublicUpcomingGroup,
} from "./types";

/**
 * Загружает публичный каталог курсов.
 *
 * @returns Список опубликованных публичных курсов.
 * @throws AxiosError При сетевой ошибке или ошибке ответа API.
 * @remarks Язык переводимых полей передаётся заголовком `Accept-Language`.
 * @example
 * const courses = await fetchPublicCourses();
 */
export async function fetchPublicCourses(): Promise<PublicCourseCard[]> {
  const response = await apiClient.get<PublicCourseCard[]>("/public/courses");
  return response.data;
}

/**
 * Загружает детальную публичную карточку курса по slug.
 *
 * @param slug - URL-идентификатор курса.
 * @returns Курс с планом, ценами и преподавателями.
 * @throws AxiosError При сетевой ошибке или ответе `404`.
 * @remarks Если курс не опубликован или скрыт, backend возвращает `404`.
 * @example
 * const course = await fetchPublicCourse("english-b1");
 */
export async function fetchPublicCourse(slug: string): Promise<PublicCourseDetail> {
  const response = await apiClient.get<PublicCourseDetail>(`/public/courses/${encodeURIComponent(slug)}`);
  return response.data;
}

/**
 * Загружает ближайшие публичные наборы групп.
 *
 * @returns Список наборов с расписанием и свободными местами.
 * @throws AxiosError При сетевой ошибке или ошибке ответа API.
 * @remarks Возвращаются только группы в публичных курсах и открытых филиалах.
 * @example
 * const groups = await fetchUpcomingGroups();
 */
export async function fetchUpcomingGroups(): Promise<PublicUpcomingGroup[]> {
  const response = await apiClient.get<PublicUpcomingGroup[]>("/public/upcoming-groups");
  return response.data;
}

/**
 * Загружает публичные открытые филиалы.
 *
 * @returns Список филиалов без контактных данных.
 * @throws AxiosError При сетевой ошибке или ошибке ответа API.
 * @remarks Закрытые и непубличные филиалы не возвращаются.
 * @example
 * const branches = await fetchPublicBranches();
 */
export async function fetchPublicBranches(): Promise<PublicBranch[]> {
  const response = await apiClient.get<PublicBranch[]>("/public/branches");
  return response.data;
}

/**
 * Загружает публичные профили преподавателей.
 *
 * @returns Список опубликованных профилей с публичной активностью.
 * @throws AxiosError При сетевой ошибке или ошибке ответа API.
 * @remarks Контакты и нагрузка преподавателей не раскрываются.
 * @example
 * const teachers = await fetchPublicTeachers();
 */
export async function fetchPublicTeachers(): Promise<PublicTeacher[]> {
  const response = await apiClient.get<PublicTeacher[]>("/public/teachers");
  return response.data;
}

/**
 * Загружает публичный профиль преподавателя по UUID.
 *
 * @param teacherId - UUID преподавателя.
 * @returns Публичный профиль преподавателя.
 * @throws AxiosError При сетевой ошибке или ответе `404`.
 * @remarks Неопубликованный профиль без публичной активности скрывается за `404`.
 * @example
 * const teacher = await fetchPublicTeacher("00000000-0000-0000-0000-000000000000");
 */
export async function fetchPublicTeacher(teacherId: string): Promise<PublicTeacher> {
  const response = await apiClient.get<PublicTeacher>(`/public/teachers/${encodeURIComponent(teacherId)}`);
  return response.data;
}

/**
 * Загружает одобренные публичные отзывы о курсах.
 *
 * @param courseId - Необязательный UUID курса для фильтрации.
 * @returns Список публичных отзывов от новых к старым.
 * @throws AxiosError При сетевой ошибке или ошибке ответа API.
 * @remarks Неодобренные и скрытые отзывы не возвращаются.
 * @example
 * const reviews = await fetchPublicReviews(courseId);
 */
export async function fetchPublicReviews(courseId?: string): Promise<PublicReview[]> {
  const config = courseId === undefined ? undefined : { params: { course_id: courseId } };
  const response = await apiClient.get<PublicReview[]>("/public/reviews", config);
  return response.data;
}

/**
 * Отправляет публичную заявку на обучение.
 *
 * @param payload - Имя, контакт и необязательные курс, филиал и комментарий.
 * @returns UUID и статус созданного лида.
 * @throws AxiosError При ошибке валидации, закрытом филиале или rate limit.
 * @remarks Аккаунт студента не создаётся; телефон шифруется на backend.
 * @example
 * const lead = await createPublicLead({ name: "Иван", phone: "+79990000000" });
 */
export async function createPublicLead(payload: PublicLeadCreateRequest): Promise<PublicLeadCreated> {
  const response = await apiClient.post<PublicLeadCreated>("/public/leads", payload);
  return response.data;
}
