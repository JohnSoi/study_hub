/**
 * Pinia-хранилище интерфейсных настроек StudyHub: тема и язык.
 */
import { defineStore } from "pinia";
import { ref } from "vue";

import { getCurrentLocale, setLocale as setI18nLocale, type Locale } from "../i18n";

const THEME_STORAGE_KEY = "studyhub.theme";

/**
 * Поддерживаемые темы интерфейса.
 */
export type Theme = "light" | "dark";

function resolveInitialTheme(): Theme {
  const saved: string | null = localStorage.getItem(THEME_STORAGE_KEY);

  if (saved === "light" || saved === "dark") {
    return saved;
  }

  if (typeof window !== "undefined" && window.matchMedia("(prefers-color-scheme: dark)").matches) {
    return "dark";
  }

  return "light";
}

function applyTheme(theme: Theme): void {
  document.documentElement.classList.toggle("dark", theme === "dark");
  document.documentElement.style.colorScheme = theme;
}

/**
 * Хранилище темы и языка интерфейса.
 *
 * @remarks Тема сохраняется в `localStorage` под ключом `studyhub.theme`,
 *          язык — под ключом `studyhub.locale` средствами i18n.
 * @example
 * const ui = useUiStore();
 * ui.toggleTheme();
 */
export const useUiStore = defineStore("ui", () => {
  const theme = ref<Theme>(resolveInitialTheme());
  const locale = ref<Locale>(getCurrentLocale());

  applyTheme(theme.value);

  /**
   * Устанавливает тему интерфейса и сохраняет её в localStorage.
   *
   * @param nextTheme - Новая тема (`light` или `dark`).
   * @returns Ничего не возвращает.
   * @throws Не выбрасывает исключений.
   * @remarks Применяет класс `dark` на корневом элементе документа.
   * @example
   * ui.setTheme("dark");
   */
  function setTheme(nextTheme: Theme): void {
    theme.value = nextTheme;
    localStorage.setItem(THEME_STORAGE_KEY, nextTheme);
    applyTheme(nextTheme);
  }

  /**
   * Переключает тему между светлой и тёмной.
   *
   * @returns Ничего не возвращает.
   * @throws Не выбрасывает исключений.
   * @remarks Сохраняет выбранную тему через `setTheme`.
   * @example
   * ui.toggleTheme();
   */
  function toggleTheme(): void {
    setTheme(theme.value === "dark" ? "light" : "dark");
  }

  /**
   * Устанавливает язык интерфейса и сохраняет его в localStorage.
   *
   * @param nextLocale - Новый язык интерфейса (`ru` или `en`).
   * @returns Ничего не возвращает.
   * @throws Не выбрасывает исключений.
   * @remarks Делегирует сохранение и обновление атрибута `lang` в i18n.
   * @example
   * ui.setLocale("en");
   */
  function setLocale(nextLocale: Locale): void {
    locale.value = nextLocale;
    setI18nLocale(nextLocale);
  }

  /**
   * Переключает язык интерфейса между русским и английским.
   *
   * @returns Ничего не возвращает.
   * @throws Не выбрасывает исключений.
   * @remarks Сохраняет язык через `setLocale` без перезагрузки страницы.
   * @example
   * ui.toggleLocale();
   */
  function toggleLocale(): void {
    setLocale(locale.value === "ru" ? "en" : "ru");
  }

  return { theme, locale, setTheme, toggleTheme, setLocale, toggleLocale };
});
