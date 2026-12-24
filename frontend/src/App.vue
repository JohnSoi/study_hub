<script setup lang="ts">
import { computed } from "vue";
import { useI18n } from "vue-i18n";

import { setLocale, type Locale } from "./i18n";

const { t, locale } = useI18n();

const currentLocale = computed<Locale>(() => (locale.value === "en" ? "en" : "ru"));

/**
 * Переключает язык интерфейса между русским и английским.
 *
 * @returns Ничего не возвращает.
 * @throws Не выбрасывает исключений.
 * @remarks Использует централизованную функцию `setLocale`.
 * @example
 * toggleLocale();
 */
function toggleLocale(): void {
  const nextLocale: Locale = currentLocale.value === "ru" ? "en" : "ru";

  setLocale(nextLocale);
}
</script>

<template>
  <main class="min-h-screen bg-slate-50 text-slate-900 dark:bg-slate-950 dark:text-slate-100">
    <section
      class="mx-auto flex min-h-screen max-w-3xl flex-col items-center justify-center gap-6 px-6 text-center"
    >
      <h1 class="text-4xl font-bold tracking-tight sm:text-5xl">{{ t("app.title") }}</h1>
      <p class="text-lg text-slate-600 dark:text-slate-300">{{ t("app.tagline") }}</p>
      <button
        type="button"
        class="rounded-lg border border-slate-300 px-4 py-2 text-sm font-medium transition hover:bg-slate-100 dark:border-slate-700 dark:hover:bg-slate-800"
        :aria-label="t('common.switchLanguage')"
        @click="toggleLocale"
      >
        {{ currentLocale === "ru" ? "EN" : "RU" }}
      </button>
    </section>
  </main>
</template>
