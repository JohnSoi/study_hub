/**
 * Сегментированный переключатель языка интерфейса (RU/EN).
 */
<script setup lang="ts">
import { useI18n } from "vue-i18n";

import type { Locale } from "../i18n";
import { useUiStore } from "../stores/ui";

interface LocaleOption {
  code: Locale;
  labelKey: string;
}

const LOCALE_OPTIONS: readonly LocaleOption[] = [
  { code: "ru", labelKey: "common.languageRu" },
  { code: "en", labelKey: "common.languageEn" },
];

const { t } = useI18n();
const ui = useUiStore();

/**
 * Переключает язык интерфейса на выбранный сегмент без перезагрузки страницы.
 *
 * @param code - Новый язык интерфейса (`ru` или `en`).
 * @returns Ничего не возвращает.
 * @throws Не выбрасывает исключений.
 * @remarks Сохраняет выбор через Pinia-хранилище `ui` и `localStorage`.
 * @example
 * selectLocale("en");
 */
function selectLocale(code: Locale): void {
  ui.setLocale(code);
}
</script>

<template>
  <div
    class="inline-flex items-center rounded-lg border border-slate-200 bg-slate-100/70 p-0.5 dark:border-slate-700 dark:bg-slate-900"
    role="group"
    :aria-label="t('common.switchLanguage')"
  >
    <button
      v-for="option in LOCALE_OPTIONS"
      :key="option.code"
      type="button"
      class="cursor-pointer rounded-md px-2 py-1 text-xs font-semibold transition focus-visible:outline-none focus-visible:ring-2 focus-visible:ring-indigo-500"
      :class="
        ui.locale === option.code
          ? 'bg-white text-indigo-700 shadow-sm dark:bg-slate-700 dark:text-white'
          : 'text-slate-500 hover:text-slate-800 dark:text-slate-400 dark:hover:text-slate-200'
      "
      :aria-pressed="ui.locale === option.code"
      @click="selectLocale(option.code)"
    >
      {{ t(option.labelKey) }}
    </button>
  </div>
</template>
