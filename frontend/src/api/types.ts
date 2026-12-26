/**
 * Типы данных HTTP API StudyHub для веб-клиента.
 */
import type { Locale } from "../i18n";

/**
 * Роль пользователя в системе.
 */
export type UserRole =
  | "student"
  | "teacher"
  | "admin"
  | "parent"
  | "director"
  | "academic_head"
  | "manager";

/**
 * Формат проведения курса или занятия.
 */
export type CourseDelivery = "offline" | "online";

/**
 * Запрос входа в систему.
 */
export interface LoginRequest {
  email: string;
  password: string;
}

/**
 * Запрос публичной регистрации студента.
 */
export interface RegisterRequest {
  email: string;
  password: string;
  full_name: string;
}

/**
 * Ответ API с токенами аутентификации.
 */
export interface TokenResponse {
  access_token: string;
  token_type: string;
  expires_in: number;
  refresh_token: string | null;
}

/**
 * Профиль текущего пользователя.
 */
export interface User {
  id: string;
  email: string;
  role: UserRole;
  full_name: string;
  locale: Locale;
  is_active: boolean;
  has_all_branches: boolean;
  mfa_enabled: boolean;
  created_at: string;
}

/**
 * Публичная карточка филиала.
 */
export interface PublicBranch {
  id: string;
  name: string;
  city: string | null;
  address: string | null;
  timezone: string;
  is_online: boolean;
}

/**
 * Публичная краткая ссылка на преподавателя.
 */
export interface PublicTeacherShort {
  id: string;
  display_name: string;
  photo_key: string | null;
}

/**
 * Публичный профиль преподавателя.
 */
export interface PublicTeacher {
  id: string;
  display_name: string;
  bio: string | null;
  photo_key: string | null;
}

/**
 * Публичная цена тарифа курса в филиале.
 */
export interface PublicPrice {
  branch_id: string;
  city: string | null;
  lessons_count: number;
  price_minor: number;
  currency: string;
}

/**
 * Публичная тема учебного плана курса.
 */
export interface PublicPlanItem {
  position: number;
  title: string;
  description: string | null;
  planned_minutes: number | null;
}

/**
 * Публичная карточка курса в каталоге.
 */
export interface PublicCourseCard {
  id: string;
  slug: string;
  title: string;
  description: string | null;
  delivery: CourseDelivery;
  lesson_duration_minutes: number;
}

/**
 * Публичная детальная карточка курса.
 */
export interface PublicCourseDetail extends PublicCourseCard {
  plan: PublicPlanItem[];
  prices: PublicPrice[];
  teachers: PublicTeacherShort[];
}

/**
 * Публичный слот шаблона расписания группы.
 */
export interface PublicScheduleSlot {
  weekday: number;
  starts_local_time: string;
  duration_minutes: number;
  format: CourseDelivery;
  location: string | null;
}

/**
 * Публичная карточка ближайшего набора группы.
 */
export interface PublicUpcomingGroup {
  id: string;
  course_id: string;
  course_slug: string;
  course_title: string;
  branch_id: string;
  branch_city: string | null;
  title: string;
  start_date: string;
  schedule: PublicScheduleSlot[];
  free_places: number;
}

/**
 * Публичный одобренный отзыв о курсе.
 */
export interface PublicReview {
  id: string;
  course_id: string;
  course_title: string;
  author_name: string;
  rating: number;
  text: string;
  created_at: string;
}

/**
 * Тело публичной заявки на обучение.
 */
export interface PublicLeadCreateRequest {
  name: string;
  phone?: string | null;
  email?: string | null;
  course_id?: string | null;
  branch_id?: string | null;
  comment?: string | null;
}

/**
 * Ответ на создание публичной заявки.
 */
export interface PublicLeadCreated {
  id: string;
  status: string;
}
