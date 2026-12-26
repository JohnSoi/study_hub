/**
 * Pinia-хранилище аутентификации StudyHub: access-токен в памяти, профиль
 * пользователя и восстановление сессии по refresh-cookie.
 */
import { defineStore } from "pinia";
import { computed, ref, type ComputedRef, type Ref } from "vue";

import { fetchCurrentUser, loginRequest, logoutRequest, registerRequest } from "../api/auth";
import { refreshAccessToken, setAccessToken } from "../api/client";
import type { RegisterRequest, User } from "../api/types";

/**
 * Хранилище аутентификации пользователя.
 *
 * @remarks Access JWT хранится только в памяти API-клиента; профиль
 *          загружается через `/auth/me` после входа или обновления сессии.
 * @example
 * const auth = useAuthStore();
 * await auth.restoreSession();
 */
export const useAuthStore = defineStore("auth", () => {
  const user: Ref<User | null> = ref<User | null>(null);
  const initialized: Ref<boolean> = ref<boolean>(false);
  const isAuthenticated: ComputedRef<boolean> = computed<boolean>(() => user.value !== null);
  let restorePromise: Promise<void> | null = null;

  /**
   * Восстанавливает сессию по httpOnly refresh-cookie при запуске приложения.
   *
   * @returns Промис, завершающийся после попытки восстановления сессии.
   * @throws Не выбрасывает исключений: при отсутствии сессии профиль очищается.
   * @remarks Повторные вызовы до завершения инициализации ожидают один и тот же
   *          промис; запрос обновления выполняется в режиме single-flight.
   * @example
   * await auth.restoreSession();
   */
  async function restoreSession(): Promise<void> {
    if (initialized.value) {
      return;
    }

    if (restorePromise !== null) {
      await restorePromise;
      return;
    }

    restorePromise = (async (): Promise<void> => {
      try {
        const token: string | null = await refreshAccessToken();

        if (token === null) {
          user.value = null;
          return;
        }

        try {
          user.value = await fetchCurrentUser();
        } catch {
          setAccessToken(null);
          user.value = null;
        }
      } finally {
        initialized.value = true;
        restorePromise = null;
      }
    })();

    await restorePromise;
  }

  /**
   * Выполняет вход по email и паролю.
   *
   * @param email - Email пользователя.
   * @param password - Пароль пользователя.
   * @returns Промис, завершающийся после загрузки профиля пользователя.
   * @throws AxiosError При неверных учётных данных, rate limit или сетевой ошибке.
   * @remarks Access-токен сохраняется только в памяти API-клиента; refresh-токен
   *          устанавливается backend в httpOnly cookie.
   * @example
   * await auth.login("student@example.com", "valid-password-12345");
   */
  async function login(email: string, password: string): Promise<void> {
    const tokens = await loginRequest({ email, password });
    setAccessToken(tokens.access_token);

    try {
      user.value = await fetchCurrentUser();
      initialized.value = true;
    } catch (error) {
      setAccessToken(null);
      user.value = null;
      throw error;
    }
  }

  /**
   * Регистрирует нового студента и выполняет вход в созданный аккаунт.
   *
   * @param payload - Email, пароль и полное имя нового пользователя.
   * @returns Промис, завершающийся после входа и загрузки профиля.
   * @throws AxiosError При занятом email, ошибках валидации или входе.
   * @remarks Публичная регистрация всегда создаёт пользователя с ролью `student`.
   * @example
   * await auth.register({ email: "a@example.com", password: "valid-password-12345", full_name: "Иван" });
   */
  async function register(payload: RegisterRequest): Promise<void> {
    await registerRequest(payload);
    await login(payload.email, payload.password);
  }

  /**
   * Завершает сессию пользователя и очищает локальное состояние.
   *
   * @returns Промис, завершающийся после попытки выхода на backend.
   * @throws Не выбрасывает исключений: локальная сессия очищается всегда.
   * @remarks Access-токен и профиль очищаются даже при сетевой ошибке выхода.
   * @example
   * await auth.logout();
   */
  async function logout(): Promise<void> {
    try {
      await logoutRequest();
    } catch {
      // Локальная сессия очищается независимо от ответа backend.
    } finally {
      setAccessToken(null);
      user.value = null;
      initialized.value = true;
    }
  }

  /**
   * Обрабатывает истечение сессии после неудачного обновления токена.
   *
   * @returns Ничего не возвращает.
   * @throws Не выбрасывает исключений.
   * @remarks Вызывается глобальным обработчиком API-клиента при финальном `401`.
   * @example
   * auth.handleSessionExpired();
   */
  function handleSessionExpired(): void {
    setAccessToken(null);
    user.value = null;
    initialized.value = true;
  }

  return {
    user,
    initialized,
    isAuthenticated,
    restoreSession,
    login,
    register,
    logout,
    handleSessionExpired,
  };
});
