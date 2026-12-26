<!--
  Заглушка защищённого раздела администратора StudyHub.
-->
<script setup lang="ts">
import { useI18n } from "vue-i18n";
import { RouterLink } from "vue-router";

const { t } = useI18n();
</script>

<template>
  <section class="mx-auto max-w-2xl space-y-6">
    <header class="space-y-2">
      <h1 class="text-3xl font-bold tracking-tight text-slate-900 dark:text-white">{{ t("admin.title") }}</h1>
      <p class="text-sm text-slate-600 dark:text-slate-300">{{ t("admin.subtitle") }}</p>
    </header>

    <article
      class="rounded-2xl border border-slate-200 bg-white p-6 shadow-sm sm:p-8 dark:border-slate-800 dark:bg-slate-900"
    >
      <p class="text-sm leading-relaxed text-slate-600 dark:text-slate-300">{{ t("admin.description") }}</p>
      <RouterLink
        :to="{ name: 'home' }"
        class="mt-6 inline-flex rounded-xl border border-slate-300 px-4 py-2.5 text-sm font-semibold text-slate-700 transition hover:bg-slate-100 focus:outline-none focus-visible:ring-2 focus-visible:ring-indigo-500 dark:border-slate-700 dark:text-slate-200 dark:hover:bg-slate-800"
      >
        {{ t("common.backHome") }}
      </RouterLink>
    </article>
  </section>
</template>
