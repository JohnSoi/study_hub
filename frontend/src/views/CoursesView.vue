<!--
  Страница публичного каталога курсов StudyHub.
-->
<script setup lang="ts">
import { onMounted, ref, watch, type Ref } from "vue";
import { useI18n } from "vue-i18n";
import { RouterLink } from "vue-router";

import { resolveErrorKey } from "../api/errors";
import { fetchPublicCourses } from "../api/public";
import type { PublicCourseCard } from "../api/types";
import DataState from "../components/DataState.vue";
import { useUiStore } from "../stores/ui";

const { t } = useI18n();
const ui = useUiStore();
const courses: Ref<PublicCourseCard[]> = ref<PublicCourseCard[]>([]);
const loading: Ref<boolean> = ref<boolean>(true);
const errorKey: Ref<string | null> = ref<string | null>(null);

/**
 * Загружает публичный каталог курсов.
 *
 * @returns Промис, завершающийся после загрузки или ошибки.
 * @throws Не выбрасывает исключений: ошибки преобразуются в ключ i18n.
 * @remarks При смене языка каталог перезапрашивается для локализованных полей.
 * @example
 * await loadCourses();
 */
async function loadCourses(): Promise<void> {
  loading.value = true;
  errorKey.value = null;

  try {
    courses.value = await fetchPublicCourses();
  } catch (error) {
    errorKey.value = resolveErrorKey(error);
  } finally {
    loading.value = false;
  }
}

onMounted(() => {
  void loadCourses();
});

watch(
  () => ui.locale,
  () => {
    void loadCourses();
  },
);
</script>

<template>
  <section class="space-y-8">
    <header class="space-y-2">
      <h1 class="text-3xl font-bold tracking-tight text-slate-900 dark:text-white">{{ t("courses.title") }}</h1>
      <p class="max-w-2xl text-sm text-slate-600 dark:text-slate-300">{{ t("courses.subtitle") }}</p>
    </header>

    <DataState
      :loading="loading"
      :error-key="errorKey"
      :empty="courses.length === 0"
      empty-key="courses.empty"
      @retry="loadCourses"
    >
      <div class="grid gap-5 sm:grid-cols-2 lg:grid-cols-3">
        <article
          v-for="course in courses"
          :key="course.id"
          class="flex flex-col rounded-2xl border border-slate-200 bg-white p-5 shadow-sm transition hover:-translate-y-0.5 hover:shadow-md dark:border-slate-800 dark:bg-slate-900"
        >
          <div class="flex flex-wrap items-center gap-2 text-xs font-semibold">
            <span
              class="rounded-full bg-indigo-100 px-2.5 py-1 text-indigo-700 dark:bg-indigo-500/20 dark:text-indigo-200"
            >
              {{ t(`delivery.${course.delivery}`) }}
            </span>
            <span class="rounded-full bg-slate-100 px-2.5 py-1 text-slate-600 dark:bg-slate-800 dark:text-slate-300">
              {{ t("courses.durationMinutes", { minutes: course.lesson_duration_minutes }) }}
            </span>
          </div>
          <h2 class="mt-4 text-lg font-semibold text-slate-900 dark:text-white">{{ course.title }}</h2>
          <p v-if="course.description" class="mt-2 flex-1 text-sm leading-relaxed text-slate-600 dark:text-slate-300">
            {{ course.description }}
          </p>
          <p v-else class="flex-1" />
          <RouterLink
            :to="{ name: 'course-detail', params: { slug: course.slug } }"
            class="mt-5 inline-flex justify-center rounded-xl bg-slate-900 px-4 py-2.5 text-sm font-semibold text-white transition hover:bg-slate-700 focus:outline-none focus-visible:ring-2 focus-visible:ring-indigo-500 dark:bg-white dark:text-slate-900 dark:hover:bg-slate-200"
          >
            {{ t("courses.details") }}
          </RouterLink>
        </article>
      </div>
    </DataState>
  </section>
</template>
