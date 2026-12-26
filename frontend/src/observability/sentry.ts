/**
 * Опциональная интеграция Sentry/GlitchTip для веб-клиента StudyHub.
 *
 * Инициализируется только при непустом `VITE_SENTRY_DSN`; SDK загружается
 * динамически, поэтому без DSN не попадает в основной чанк. Сбор PII отключён,
 * а события очищаются от тел запросов, cookie, query string и чувствительных
 * заголовков.
 */
import type { App } from "vue";
import type { Router } from "vue-router";

/** Модуль Sentry после динамической загрузки или `null`, если DSN не задан. */
type SentryModule = typeof import("@sentry/vue");

const SENSITIVE_HEADERS: ReadonlySet<string> = new Set([
  "authorization",
  "cookie",
  "set-cookie",
  "proxy-authorization",
  "x-api-key",
  "x-forwarded-for",
  "x-real-ip",
  "forwarded",
]);
const SENSITIVE_KEY_MARKERS: readonly string[] = [
  "password",
  "token",
  "authorization",
  "cookie",
  "secret",
  "api_key",
  "api-key",
  "apikey",
  "plain_key",
  "credential",
  "fcm_token",
  "telegram",
  "phone",
  "email",
];

let sentryModule: SentryModule | null = null;
let currentRequestId: string | null = null;

/**
 * Проверяет, содержит ли имя поля признак секрета или персональных данных.
 *
 * @param key - Имя поля события или заголовка.
 * @returns `true`, если значение поля нужно скрыть.
 * @throws Не выбрасывает исключений.
 * @remarks Используется при рекурсивной очистке `extra`, `tags`, `contexts` и заголовков.
 * @example
 * isSensitiveKey("Authorization"); // true
 */
function isSensitiveKey(key: string): boolean {
  const normalized: string = key.toLowerCase();
  return SENSITIVE_KEY_MARKERS.some((marker) => normalized.includes(marker));
}

/**
 * Очищает строку от секретов и персональных данных.
 *
 * @param value - Исходная строка события.
 * @returns Строка с замаскированными токенами, email, телефонами и query-параметрами.
 * @throws Не выбрасывает исключений.
 * @remarks Применяются простые шаблоны, аналогичные backend-редакции логов.
 * @example
 * sanitizeText("Bearer abc"); // "[REDACTED]"
 */
function sanitizeText(value: string): string {
  return value
    .replace(/\bBearer\s+[A-Za-z0-9._~+/=-]+/gi, "[REDACTED]")
    .replace(/\bshub_[A-Za-z0-9_-]{8,}\b/g, "[REDACTED]")
    .replace(/\b[A-Za-z0-9._%+-]+@[A-Za-z0-9.-]+\.[A-Za-z]{2,}\b/g, "[REDACTED]")
    .replace(/(?<!\d)(?:\+?\d[\s\-()]*){10,15}(?!\d)/g, "[REDACTED]");
}

/**
 * Рекурсивно очищает значение события Sentry от секретов и PII.
 *
 * @param value - Любое значение события.
 * @param key - Необязательное имя поля для проверки на чувствительный ключ.
 * @returns Безопасное значение для отправки в Sentry.
 * @throws Не выбрасывает исключений.
 * @remarks Словари и массивы очищаются рекурсивно; примитивы возвращаются как есть.
 * @example
 * sanitizeValue("user@example.com", "email"); // "[REDACTED]"
 */
function sanitizeValue(value: unknown, key?: string): unknown {
  if (key !== undefined && isSensitiveKey(key)) {
    return "[REDACTED]";
  }

  if (value === null || ["boolean", "number"].includes(typeof value)) {
    return value;
  }

  if (typeof value === "string") {
    return sanitizeText(value);
  }

  if (Array.isArray(value)) {
    return value.map((item) => sanitizeValue(item));
  }

  if (typeof value === "object") {
    const result: Record<string, unknown> = {};
    for (const [itemKey, itemValue] of Object.entries(value as Record<string, unknown>)) {
      result[itemKey] = sanitizeValue(itemValue, itemKey);
    }
    return result;
  }

  return value === undefined ? null : sanitizeText(String(value));
}

/**
 * Удаляет из URL query string и fragment перед отправкой в Sentry.
 *
 * @param url - Исходный URL запроса.
 * @returns URL без query string и fragment.
 * @throws Не выбрасывает исключений.
 * @remarks Нужен, чтобы токены и email в query не попадали в события.
 * @example
 * stripUrlQuery("https://example.com/a?token=1"); // "https://example.com/a"
 */
function stripUrlQuery(url: string): string {
  return url.split("?", 1)[0]?.split("#", 1)[0] ?? "";
}

/**
 * Очищает заголовки запроса от чувствительных полей.
 *
 * @param headers - Заголовки из события Sentry.
 * @returns Словарь безопасных заголовков.
 * @throws Не выбрасывает исключений.
 * @remarks Удаляются `Authorization`, `Cookie`, `X-API-Key`, `X-Forwarded-For` и подобные.
 * @example
 * cleanHeaders({ Authorization: "Bearer x", "User-Agent": "UA" }); // { "User-Agent": "UA" }
 */
function cleanHeaders(headers: unknown): Record<string, unknown> {
  if (headers === null || typeof headers !== "object") {
    return {};
  }

  const cleaned: Record<string, unknown> = {};

  for (const [key, value] of Object.entries(headers as Record<string, unknown>)) {
    if (SENSITIVE_HEADERS.has(key.toLowerCase())) {
      continue;
    }
    cleaned[key] = sanitizeValue(value, key);
  }

  return cleaned;
}

/**
 * Удаляет тело, cookie, query и секреты из HTTP-интерфейса события Sentry.
 *
 * @param request - Объект `request` события Sentry.
 * @returns Очищенный объект запроса.
 * @throws Не выбрасывает исключений.
 * @remarks Используется для корневого события и хлебных крошек.
 * @example
 * cleanRequest({ url: "https://x/a?b=1", data: { password: "p" } });
 */
function cleanRequest(request: unknown): Record<string, unknown> | unknown {
  if (request === null || typeof request !== "object") {
    return sanitizeValue(request);
  }

  const cleaned: Record<string, unknown> = { ...(request as Record<string, unknown>) };

  for (const field of ["data", "cookies", "query_string", "env", "body"]) {
    delete cleaned[field];
  }

  if (typeof cleaned.url === "string") {
    cleaned.url = stripUrlQuery(cleaned.url);
  }

  if ("headers" in cleaned) {
    cleaned.headers = cleanHeaders(cleaned.headers);
  }

  return sanitizeValue(cleaned) as Record<string, unknown>;
}

/**
 * Очищает хлебные крошки события Sentry от тел и секретов.
 *
 * @param breadcrumbs - Объект `breadcrumbs` события Sentry.
 * @returns Очищенный объект хлебных крошек.
 * @throws Не выбрасывает исключений.
 * @remarks У каждой крошки удаляется `data` и очищаются вложенные запросы/ответы.
 * @example
 * cleanBreadcrumbs({ values: [{ data: { body: "secret" } }] });
 */
function cleanBreadcrumbs(breadcrumbs: unknown): Record<string, unknown> | unknown {
  if (breadcrumbs === null || typeof breadcrumbs !== "object") {
    return sanitizeValue(breadcrumbs);
  }

  const cleaned: Record<string, unknown> = { ...(breadcrumbs as Record<string, unknown>) };
  const values: unknown = cleaned.values;

  if (Array.isArray(values)) {
    cleaned.values = values.map((item: unknown): unknown => {
      if (item === null || typeof item !== "object") {
        return sanitizeValue(item);
      }

      const breadcrumb: Record<string, unknown> = { ...(item as Record<string, unknown>) };
      delete breadcrumb.data;

      for (const field of ["request", "response"]) {
        if (field in breadcrumb) {
          breadcrumb[field] = cleanRequest(breadcrumb[field]);
        }
      }

      return sanitizeValue(breadcrumb);
    });
  }

  return sanitizeValue(cleaned);
}

/**
 * Очищает событие Sentry и добавляет тег `request_id` при наличии контекста.
 *
 * @param event - Событие Sentry (`beforeSend`/`beforeSendTransaction`).
 * @returns Безопасное событие того же типа.
 * @throws Не выбрасывает исключений.
 * @remarks Удаляются тела запросов, cookie, query string и чувствительные заголовки;
 *          строковые значения и `extra` проходят редакцию секретов/PII.
 * @example
 * const safe = sanitizeSentryEvent(event);
 */
export function sanitizeSentryEvent<T>(event: T): T {
  const source: Record<string, unknown> = { ...(event as Record<string, unknown>) };

  if ("request" in source) {
    source.request = cleanRequest(source.request);
  }

  if ("breadcrumbs" in source) {
    source.breadcrumbs = cleanBreadcrumbs(source.breadcrumbs);
  }

  for (const field of ["extra", "contexts", "tags"]) {
    if (field in source) {
      source[field] = sanitizeValue(source[field]);
    }
  }

  const tags: Record<string, unknown> =
    source.tags !== null && typeof source.tags === "object"
      ? { ...(source.tags as Record<string, unknown>) }
      : {};

  if (currentRequestId !== null) {
    tags.request_id = currentRequestId;
  }

  if (Object.keys(tags).length > 0) {
    source.tags = tags;
  }

  return source as T;
}

/**
 * Сохраняет идентификатор запроса и обновляет тег текущего scope Sentry.
 *
 * @param requestId - Значение заголовка `X-Request-ID` ответа backend.
 * @returns Ничего не возвращает.
 * @throws Не выбрасывает исключений.
 * @remarks При отключённом Sentry только запоминает последний request_id.
 * @example
 * setSentryRequestId("b6ac3634f96351983bb167b93355e2db");
 */
export function setSentryRequestId(requestId: string): void {
  currentRequestId = requestId;

  if (sentryModule !== null) {
    sentryModule.setTag("request_id", requestId);
  }
}

/**
 * Инициализирует Sentry/Vue только при непустом `VITE_SENTRY_DSN`.
 *
 * @param app - Экземпляр Vue-приложения.
 * @param router - Экземпляр Vue Router для трассировки переходов.
 * @returns Промис, завершающийся после проверки DSN и возможной загрузки SDK.
 * @throws Не выбрасывает исключений: ошибки загрузки SDK подавляются.
 * @remarks SDK загружается динамически (`import("@sentry/vue")`), включены
 *          `sendDefaultPii: false`, очистка событий и тег `request_id`.
 * @example
 * await initSentry(app, router);
 */
export async function initSentry(app: App, router: Router): Promise<void> {
  const dsn: string = String(import.meta.env.VITE_SENTRY_DSN ?? "").trim();

  if (dsn.length === 0) {
    return;
  }

  const rawSampleRate: string = String(import.meta.env.VITE_SENTRY_TRACES_SAMPLE_RATE ?? "0");
  const parsedRate: number = Number.parseFloat(rawSampleRate);
  const tracesSampleRate: number = Number.isFinite(parsedRate) ? Math.min(1, Math.max(0, parsedRate)) : 0;
  const environment: string = String(import.meta.env.VITE_SENTRY_ENVIRONMENT ?? "development");

  try {
    const module: SentryModule = await import("@sentry/vue");
    sentryModule = module;
    module.init({
      app,
      dsn,
      environment,
      tracesSampleRate,
      sendDefaultPii: false,
      integrations: [module.browserTracingIntegration({ router })],
      beforeSend: (event) => sanitizeSentryEvent(event),
      beforeSendTransaction: (event) => sanitizeSentryEvent(event),
    });

    if (currentRequestId !== null) {
      module.setTag("request_id", currentRequestId);
    }
  } catch {
    sentryModule = null;
  }
}
