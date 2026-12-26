<!--
  Страница ошибки 404 (маршрут не найден).
-->
<script setup lang="ts">
import { useI18n } from "vue-i18n";
import { RouterLink } from "vue-router";

const { t } = useI18n();
</script>

<template>
  <section class="mx-auto max-w-xl rounded-3xl border border-slate-200 bg-white p-8 text-center shadow-sm dark:border-slate-800 dark:bg-slate-900">
    <p class="text-sm font-bold tracking-widest text-indigo-500 dark:text-indigo-400">{{ t("notFound.code") }}</p>
    <h1 class="mt-3 text-3xl font-bold tracking-tight text-slate-900 dark:text-white">{{ t("notFound.title") }}</h1>
    <p class="mt-3 text-sm leading-relaxed text-slate-600 dark:text-slate-300">{{ t("notFound.message") }}</p>
    <RouterLink
      :to="{ name: 'home' }"
      class="mt-6 inline-flex rounded-xl bg-indigo-600 px-5 py-3 text-sm font-semibold text-white transition hover:bg-indigo-500 focus:outline-none focus-visible:ring-2 focus-visible:ring-indigo-400"
    >
      {{ t("common.backHome") }}
    </RouterLink>
  </section>
</template>
