/**
 * Настройка локализации интерфейса StudyHub (RU/EN).
 */
import { createI18n } from "vue-i18n";

import en from "./locales/en.json";
import ru from "./locales/ru.json";

/**
 * Поддерживаемые языки интерфейса.
 */
export type Locale = "ru" | "en";

const SAVED_LOCALE_KEY = "studyhub.locale";

const savedLocale: string | null = localStorage.getItem(SAVED_LOCALE_KEY);
const initialLocale: Locale = savedLocale === "en" ? "en" : "ru";

document.documentElement.lang = initialLocale;

/**
 * Экземпляр vue-i18n в Composition API режиме.
 */
export const i18n = createI18n({
  legacy: false,
  locale: initialLocale,
  fallbackLocale: "ru",
  messages: { ru, en },
});

/**
 * Возвращает текущий язык интерфейса.
 *
 * @returns Текущая локаль (`ru` или `en`).
 * @throws Не выбрасывает исключений.
 * @remarks Используется API-клиентом для заголовка `Accept-Language` и
 *          Pinia-хранилищем `ui` для синхронизации состояния.
 * @example
 * const locale = getCurrentLocale();
 */
export function getCurrentLocale(): Locale {
  return i18n.global.locale.value === "en" ? "en" : "ru";
}

/**
 * Переключает язык интерфейса и сохраняет выбор в localStorage.
 *
 * @param locale - Новый язык интерфейса (`ru` или `en`).
 * @returns Ничего не возвращает.
 * @throws Не выбрасывает исключений.
 * @remarks Значение сохраняется под ключом `studyhub.locale` и применяется
 *          к атрибуту `lang` корневого элемента документа.
 * @example
 * setLocale("en");
 */
export function setLocale(locale: Locale): void {
  i18n.global.locale.value = locale;
  localStorage.setItem(SAVED_LOCALE_KEY, locale);
  document.documentElement.lang = locale;
}
