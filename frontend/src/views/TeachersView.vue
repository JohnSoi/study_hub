<!--
  Страница публичных преподавателей StudyHub.
-->
<script setup lang="ts">
import { onMounted, ref, type Ref } from "vue";
import { useI18n } from "vue-i18n";
import { RouterLink } from "vue-router";

import { resolveErrorKey } from "../api/errors";
import { fetchPublicTeachers } from "../api/public";
import type { PublicTeacher } from "../api/types";
import DataState from "../components/DataState.vue";

const { t } = useI18n();
const teachers: Ref<PublicTeacher[]> = ref<PublicTeacher[]>([]);
const loading: Ref<boolean> = ref<boolean>(true);
const errorKey: Ref<string | null> = ref<string | null>(null);

/**
 * Загружает публичные профили преподавателей.
 *
 * @returns Промис, завершающийся после загрузки или ошибки.
 * @throws Не выбрасывает исключений: ошибки преобразуются в ключ i18n.
 * @remarks Использует публичный эндпоинт `/public/teachers`.
 * @example
 * await loadTeachers();
 */
async function loadTeachers(): Promise<void> {
  loading.value = true;
  errorKey.value = null;

  try {
    teachers.value = await fetchPublicTeachers();
  } catch (error) {
    errorKey.value = resolveErrorKey(error);
  } finally {
    loading.value = false;
  }
}

onMounted(() => {
  void loadTeachers();
});
</script>

<template>
  <section class="space-y-8">
    <header class="space-y-2">
      <h1 class="text-3xl font-bold tracking-tight text-slate-900 dark:text-white">{{ t("teachers.title") }}</h1>
      <p class="max-w-2xl text-sm text-slate-600 dark:text-slate-300">{{ t("teachers.subtitle") }}</p>
    </header>

    <DataState
      :loading="loading"
      :error-key="errorKey"
      :empty="teachers.length === 0"
      empty-key="teachers.empty"
      @retry="loadTeachers"
    >
      <div class="grid gap-5 sm:grid-cols-2 lg:grid-cols-3">
        <article
          v-for="teacher in teachers"
          :key="teacher.id"
          class="flex flex-col rounded-2xl border border-slate-200 bg-white p-6 shadow-sm dark:border-slate-800 dark:bg-slate-900"
        >
          <h2 class="text-lg font-semibold text-slate-900 dark:text-white">{{ teacher.display_name }}</h2>
          <p class="mt-2 flex-1 text-sm leading-relaxed text-slate-600 dark:text-slate-300">
            {{ teacher.bio ?? t("teachers.bioEmpty") }}
          </p>
          <RouterLink
            :to="{ name: 'teacher-detail', params: { id: teacher.id } }"
            class="mt-5 inline-flex justify-center rounded-xl border border-slate-300 px-4 py-2.5 text-sm font-semibold text-slate-700 transition hover:bg-slate-100 focus:outline-none focus-visible:ring-2 focus-visible:ring-indigo-500 dark:border-slate-700 dark:text-slate-200 dark:hover:bg-slate-800"
          >
            {{ t("teachers.details") }}
          </RouterLink>
        </article>
      </div>
    </DataState>
  </section>
</template>
