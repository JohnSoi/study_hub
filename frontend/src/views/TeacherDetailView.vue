<!--
  Страница публичного профиля преподавателя StudyHub.
-->
<script setup lang="ts">
import { computed, onMounted, ref, watch, type ComputedRef, type Ref } from "vue";
import { useI18n } from "vue-i18n";
import { RouterLink, useRoute } from "vue-router";

import { resolveErrorKey } from "../api/errors";
import { fetchPublicTeacher } from "../api/public";
import type { PublicTeacher } from "../api/types";
import DataState from "../components/DataState.vue";

const { t } = useI18n();
const route = useRoute();
const teacher: Ref<PublicTeacher | null> = ref<PublicTeacher | null>(null);
const loading: Ref<boolean> = ref<boolean>(true);
const errorKey: Ref<string | null> = ref<string | null>(null);
const teacherId: ComputedRef<string> = computed<string>(() => String(route.params.id ?? ""));

/**
 * Загружает публичный профиль преподавателя по UUID из маршрута.
 *
 * @returns Промис, завершающийся после загрузки или ошибки.
 * @throws Не выбрасывает исключений: ошибки преобразуются в ключ i18n.
 * @remarks Неопубликованный профиль возвращает `404` и отображается как ошибка.
 * @example
 * await loadTeacher();
 */
async function loadTeacher(): Promise<void> {
  loading.value = true;
  errorKey.value = null;
  teacher.value = null;

  try {
    teacher.value = await fetchPublicTeacher(teacherId.value);
  } catch (error) {
    errorKey.value = resolveErrorKey(error);
  } finally {
    loading.value = false;
  }
}

onMounted(() => {
  void loadTeacher();
});

watch(teacherId, () => {
  void loadTeacher();
});
</script>

<template>
  <section class="space-y-6">
    <RouterLink
      :to="{ name: 'teachers' }"
      class="inline-flex text-sm font-semibold text-indigo-600 transition hover:text-indigo-500 dark:text-indigo-300"
    >
      ← {{ t("teachers.backToTeachers") }}
    </RouterLink>

    <DataState
      :loading="loading"
      :error-key="errorKey"
      :empty="teacher === null"
      empty-key="teachers.empty"
      @retry="loadTeacher"
    >
      <article
        v-if="teacher"
        class="rounded-3xl border border-slate-200 bg-white p-6 shadow-sm sm:p-8 dark:border-slate-800 dark:bg-slate-900"
      >
        <h1 class="text-3xl font-bold tracking-tight text-slate-900 dark:text-white">{{ teacher.display_name }}</h1>
        <p class="mt-4 max-w-3xl whitespace-pre-line text-sm leading-relaxed text-slate-600 dark:text-slate-300">
          {{ teacher.bio ?? t("teachers.bioEmpty") }}
        </p>
      </article>
    </DataState>
  </section>
</template>
