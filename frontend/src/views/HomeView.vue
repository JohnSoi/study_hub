<!--
  Главная страница публичного сайта StudyHub.
-->
<script setup lang="ts">
import { useI18n } from "vue-i18n";
import { RouterLink } from "vue-router";

const { t } = useI18n();

interface FeatureItem {
  titleKey: string;
  textKey: string;
}

const FEATURES: readonly FeatureItem[] = [
  { titleKey: "home.features.courses.title", textKey: "home.features.courses.text" },
  { titleKey: "home.features.schedule.title", textKey: "home.features.schedule.text" },
  { titleKey: "home.features.teachers.title", textKey: "home.features.teachers.text" },
];
</script>

<template>
  <div class="space-y-16">
    <section
      class="relative overflow-hidden rounded-3xl border border-slate-200 bg-gradient-to-br from-indigo-50 via-white to-sky-50 px-6 py-14 shadow-sm sm:px-12 sm:py-20 dark:border-slate-800 dark:from-slate-900 dark:via-slate-950 dark:to-indigo-950"
    >
      <div class="max-w-3xl">
        <span
          class="inline-flex rounded-full bg-indigo-100 px-3 py-1 text-xs font-semibold uppercase tracking-wide text-indigo-700 dark:bg-indigo-500/20 dark:text-indigo-200"
        >
          {{ t("home.badge") }}
        </span>
        <h1 class="mt-5 text-3xl font-bold tracking-tight text-slate-900 sm:text-5xl dark:text-white">
          {{ t("home.title") }}
        </h1>
        <p class="mt-4 max-w-2xl text-base leading-relaxed text-slate-600 sm:text-lg dark:text-slate-300">
          {{ t("home.text") }}
        </p>
        <div class="mt-8 flex flex-wrap gap-3">
          <RouterLink
            :to="{ name: 'courses' }"
            class="rounded-xl bg-indigo-600 px-5 py-3 text-sm font-semibold text-white shadow-sm transition hover:bg-indigo-500 focus:outline-none focus-visible:ring-2 focus-visible:ring-indigo-400"
          >
            {{ t("home.coursesCta") }}
          </RouterLink>
          <RouterLink
            :to="{ name: 'apply' }"
            class="rounded-xl border border-slate-300 bg-white/80 px-5 py-3 text-sm font-semibold text-slate-800 transition hover:bg-white focus:outline-none focus-visible:ring-2 focus-visible:ring-indigo-500 dark:border-slate-700 dark:bg-slate-900/70 dark:text-slate-100 dark:hover:bg-slate-900"
          >
            {{ t("home.applyCta") }}
          </RouterLink>
        </div>
      </div>
    </section>

    <section class="grid gap-5 sm:grid-cols-3">
      <article
        v-for="feature in FEATURES"
        :key="feature.titleKey"
        class="rounded-2xl border border-slate-200 bg-white p-6 shadow-sm dark:border-slate-800 dark:bg-slate-900"
      >
        <h2 class="text-lg font-semibold text-slate-900 dark:text-white">{{ t(feature.titleKey) }}</h2>
        <p class="mt-2 text-sm leading-relaxed text-slate-600 dark:text-slate-300">{{ t(feature.textKey) }}</p>
      </article>
    </section>
  </div>
</template>
