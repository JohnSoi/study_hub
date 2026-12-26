/**
 * Утилиты безопасного перенаправления после входа и регистрации.
 */

/**
 * Проверяет, что путь перенаправления является локальным и безопасным.
 *
 * @param value - Значение query-параметра `redirect`.
 * @returns Локальный путь, начинающийся с `/`, или `null`.
 * @throws Не выбрасывает исключений.
 * @remarks Отклоняет внешние URL и protocol-relative пути (`//host`), чтобы
 *          исключить open redirect после аутентификации.
 * @example
 * const redirect = safeRedirectPath(route.query.redirect);
 */
export function safeRedirectPath(value: unknown): string | null {
  if (typeof value !== "string") {
    return null;
  }

  if (!value.startsWith("/") || value.startsWith("//") || value.startsWith("/\\")) {
    return null;
  }

  return value;
}
