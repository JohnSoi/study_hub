/**
 * Типизированный HTTP-клиент StudyHub на базе axios с access-токеном в памяти
 * и single-flight обновлением refresh-сессии.
 */
import axios, {
  type AxiosError,
  type AxiosInstance,
  type AxiosResponse,
  type InternalAxiosRequestConfig,
} from "axios";

import { getCurrentLocale } from "../i18n";
import { setSentryRequestId } from "../observability/sentry";
import type { TokenResponse } from "./types";

const API_PREFIX = "/api/v1";
const AUTH_EXCLUDED_PATHS: readonly string[] = [
  "/auth/login",
  "/auth/register",
  "/auth/refresh",
  "/auth/logout",
];

interface RetryableRequestConfig extends InternalAxiosRequestConfig {
  _retry?: boolean;
}

type SessionExpiredHandler = () => void;

let accessToken: string | null = null;
let refreshPromise: Promise<string | null> | null = null;
let sessionExpiredHandler: SessionExpiredHandler | null = null;

/**
 * Сохраняет или очищает access JWT только в памяти модуля.
 *
 * @param token - Новый access-токен или `null` для очистки.
 * @returns Ничего не возвращает.
 * @throws Не выбрасывает исключений.
 * @remarks Access-токен никогда не записывается в `localStorage` или
 *          `sessionStorage`; refresh-токен хранится только в httpOnly cookie.
 * @example
 * setAccessToken("eyJ...");
 */
export function setAccessToken(token: string | null): void {
  accessToken = token;
}

/**
 * Регистрирует обработчик истечения сессии для перенаправления на вход.
 *
 * @param handler - Функция без аргументов или `null` для сброса обработчика.
 * @returns Ничего не возвращает.
 * @throws Не выбрасывает исключений.
 * @remarks Вызывается при неуспешном обновлении refresh-сессии.
 * @example
 * setSessionExpiredHandler(() => authStore.handleSessionExpired());
 */
export function setSessionExpiredHandler(handler: SessionExpiredHandler | null): void {
  sessionExpiredHandler = handler;
}

/**
 * Обновляет access-токен по httpOnly refresh-cookie (single-flight).
 *
 * @returns Промис с новым access-токеном или `null`, если сессия недействительна.
 * @throws Не выбрасывает исключений: ошибки обновления возвращают `null`.
 * @remarks Параллельные вызовы получают один и тот же промис обновления,
 *          поэтому запрос `/auth/refresh` отправляется один раз.
 * @example
 * const token = await refreshAccessToken();
 */
export async function refreshAccessToken(): Promise<string | null> {
  if (refreshPromise === null) {
    refreshPromise = requestTokenRefresh().finally(() => {
      refreshPromise = null;
    });
  }

  return refreshPromise;
}

async function requestTokenRefresh(): Promise<string | null> {
  try {
    const response = await axios.post<TokenResponse>(`${API_PREFIX}/auth/refresh`, null, {
      withCredentials: true,
      headers: {
        "Accept-Language": getCurrentLocale(),
      },
    });
    accessToken = response.data.access_token;
    return accessToken;
  } catch {
    accessToken = null;
    return null;
  }
}

function isAuthExcludedPath(url: string | undefined): boolean {
  const target: string = url ?? "";
  return AUTH_EXCLUDED_PATHS.some((path) => target.includes(path));
}

function captureRequestId(headers: unknown): void {
  if (headers === null || typeof headers !== "object") {
    return;
  }

  const value: unknown = (headers as Record<string, unknown>)["x-request-id"];

  if (typeof value === "string" && value.length > 0) {
    setSentryRequestId(value);
  }
}

function notifySessionExpired(): void {
  if (sessionExpiredHandler !== null) {
    sessionExpiredHandler();
  }
}

/**
 * Общий экземпляр axios с поддержкой refresh-cookie и single-flight refresh на `401`.
 */
export const apiClient: AxiosInstance = axios.create({
  baseURL: API_PREFIX,
  withCredentials: true,
  headers: {
    "Content-Type": "application/json",
  },
});

apiClient.interceptors.request.use((config: InternalAxiosRequestConfig): InternalAxiosRequestConfig => {
  config.headers.set("Accept-Language", getCurrentLocale());

  if (accessToken !== null) {
    config.headers.set("Authorization", `Bearer ${accessToken}`);
  }

  return config;
});

apiClient.interceptors.response.use(
  (response: AxiosResponse): AxiosResponse => {
    captureRequestId(response.headers);
    return response;
  },
  async (error: AxiosError): Promise<AxiosResponse> => {
    captureRequestId(error.response?.headers);
    const config: RetryableRequestConfig | undefined = error.config as RetryableRequestConfig | undefined;

    if (error.response?.status !== 401 || config === undefined || isAuthExcludedPath(config.url)) {
      return Promise.reject(error);
    }

    if (config._retry === true) {
      notifySessionExpired();
      return Promise.reject(error);
    }

    config._retry = true;
    const newToken: string | null = await refreshAccessToken();

    if (newToken === null) {
      notifySessionExpired();
      return Promise.reject(error);
    }

    config.headers.set("Authorization", `Bearer ${newToken}`);
    return apiClient.request<unknown, AxiosResponse>(config);
  },
);
