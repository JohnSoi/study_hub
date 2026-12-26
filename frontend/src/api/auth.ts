/**
 * HTTP-эндпоинты аутентификации StudyHub для веб-клиента.
 */
import { apiClient } from "./client";
import type { LoginRequest, RegisterRequest, TokenResponse, User } from "./types";

/**
 * Выполняет web-вход пользователя (refresh-токен приходит в httpOnly cookie).
 *
 * @param payload - Email и пароль пользователя.
 * @returns Access-токен и срок его жизни.
 * @throws AxiosError При неверных учётных данных (`401`) или rate limit (`429`).
 * @remarks Refresh-токен устанавливается backend в cookie с путём `/api/v1/auth`.
 * @example
 * const tokens = await loginRequest({ email: "a@example.com", password: "password-123456" });
 */
export async function loginRequest(payload: LoginRequest): Promise<TokenResponse> {
  const response = await apiClient.post<TokenResponse>("/auth/login", payload);
  return response.data;
}

/**
 * Создаёт нового студента через публичную регистрацию.
 *
 * @param payload - Email, пароль и полное имя.
 * @returns Созданный профиль пользователя с ролью `student`.
 * @throws AxiosError При занятом email (`409`) или ошибках валидации (`422`).
 * @remarks Публичная регистрация всегда создаёт только роль `student`.
 * @example
 * const user = await registerRequest({ email: "a@example.com", password: "valid-password-123", full_name: "Иван" });
 */
export async function registerRequest(payload: RegisterRequest): Promise<User> {
  const response = await apiClient.post<User>("/auth/register", payload);
  return response.data;
}

/**
 * Загружает профиль текущего пользователя по access-токену.
 *
 * @returns Профиль аутентифицированного пользователя.
 * @throws AxiosError При недействительном токене (`401`).
 * @remarks Используется после входа и восстановления сессии.
 * @example
 * const user = await fetchCurrentUser();
 */
export async function fetchCurrentUser(): Promise<User> {
  const response = await apiClient.get<User>("/auth/me");
  return response.data;
}

/**
 * Завершает текущую сессию и очищает refresh-cookie.
 *
 * @returns Ничего не возвращает.
 * @throws AxiosError При сетевой ошибке; локальная сессия всё равно должна очищаться.
 * @remarks Эндпоинт идемпотентен и отвечает `204`.
 * @example
 * await logoutRequest();
 */
export async function logoutRequest(): Promise<void> {
  await apiClient.post("/auth/logout");
}
