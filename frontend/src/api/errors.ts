/**
 * Централизованный разбор ошибок API и их сопоставление с ключами i18n.
 */
import axios from "axios";

/**
 * Безопасная информация об ошибке API.
 */
export interface ApiErrorInfo {
  status: number | null;
  code: string;
}

const ERROR_CODE_KEYS: Readonly<Record<string, string>> = {
  network_error: "errors.network",
  timeout: "errors.timeout",
  unknown_error: "errors.unknown",
  http_error: "errors.unknown",
  unauthorized: "errors.unauthorized",
  invalid_credentials: "errors.invalid_credentials",
  invalid_token: "errors.session_expired",
  refresh_token_reused: "errors.session_expired",
  forbidden: "errors.forbidden",
  not_found: "errors.not_found",
  conflict: "errors.conflict",
  validation_error: "errors.validation_error",
  invalid_password: "errors.invalid_password",
  email_taken: "errors.email_taken",
  rate_limit_exceeded: "errors.rate_limit_exceeded",
  branch_closed: "errors.branch_closed",
  branch_unavailable: "errors.branch_unavailable",
  course_unavailable: "errors.course_unavailable",
  lead_contact_required: "errors.lead_contact_required",
  invalid_lead_name: "errors.invalid_lead_name",
  course_record_required: "errors.course_record_required",
  moderation_reason_required: "errors.moderation_reason_required",
  guardian_link_exists: "errors.guardian_link_exists",
  guardian_link_not_pending: "errors.guardian_link_not_pending",
  already_graded: "errors.already_graded",
  deadline_passed: "errors.deadline_passed",
  quiz_not_available: "errors.quiz_not_available",
  attempt_limit_reached: "errors.attempt_limit_reached",
  attempt_expired: "errors.attempt_expired",
  attempt_already_completed: "errors.attempt_already_completed",
  internal_error: "errors.internal_error",
  service_unavailable: "errors.service_unavailable",
};

/**
 * Извлекает HTTP-статус и код ошибки из исключения axios без раскрытия сырого текста.
 *
 * @param error - Перехваченное исключение произвольного типа.
 * @returns Безопасная информация об ошибке (`status` и `code`).
 * @throws Не выбрасывает исключений.
 * @remarks Для сетевых сбоев возвращается статус `null` и код `network_error`
 *          или `timeout`. Сообщение backend никогда не возвращается как есть.
 * @example
 * try {
 *   await fetchPublicCourses();
 * } catch (error) {
 *   const info = extractApiError(error);
 *   console.log(info.code);
 * }
 */
export function extractApiError(error: unknown): ApiErrorInfo {
  if (!axios.isAxiosError(error)) {
    return { status: null, code: "unknown_error" };
  }

  const status: number | null = error.response?.status ?? null;

  if (status === null) {
    const code: string = error.code === "ECONNABORTED" ? "timeout" : "network_error";
    return { status, code };
  }

  const payload: unknown = error.response?.data;
  let code: string = "http_error";

  if (typeof payload === "object" && payload !== null && "error" in payload) {
    const inner: unknown = (payload as { error?: unknown }).error;

    if (typeof inner === "object" && inner !== null) {
      const candidate: unknown = (inner as { code?: unknown }).code;

      if (typeof candidate === "string" && candidate.length > 0) {
        code = candidate;
      }
    }
  }

  return { status, code };
}

/**
 * Возвращает ключ i18n для локализованного сообщения об ошибке API.
 *
 * @param error - Перехваченное исключение произвольного типа.
 * @returns Ключ сообщения в `ru.json` / `en.json` (секция `errors`).
 * @throws Не выбрасывает исключений.
 * @remarks Использует код ошибки backend, а при неизвестном коде — HTTP-статус;
 *          сырые сообщения backend в интерфейс не выводятся.
 * @example
 * const errorKey = resolveErrorKey(error);
 * const message = t(errorKey);
 */
export function resolveErrorKey(error: unknown): string {
  const info: ApiErrorInfo = extractApiError(error);
  const mapped: string | undefined = ERROR_CODE_KEYS[info.code];

  if (mapped !== undefined) {
    return mapped;
  }

  if (info.status === 401) {
    return "errors.unauthorized";
  }

  if (info.status === 403) {
    return "errors.forbidden";
  }

  if (info.status === 404) {
    return "errors.not_found";
  }

  if (info.status === 409) {
    return "errors.conflict";
  }

  if (info.status === 422) {
    return "errors.validation_error";
  }

  if (info.status === 429) {
    return "errors.rate_limit_exceeded";
  }

  if (info.status !== null && info.status >= 500) {
    return "errors.internal_error";
  }

  return "errors.unknown";
}
