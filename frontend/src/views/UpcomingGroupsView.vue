<!--
  Страница ближайших публичных наборов групп StudyHub.
-->
<script setup lang="ts">
import { onMounted, ref, type Ref } from "vue";
import { useI18n } from "vue-i18n";
import { RouterLink } from "vue-router";

import { resolveErrorKey } from "../api/errors";
import { fetchUpcomingGroups } from "../api/public";
import type { PublicUpcomingGroup } from "../api/types";
import DataState from "../components/DataState.vue";
import { useUiStore } from "../stores/ui";
import { formatDate } from "../utils/format";

const { t } = useI18n();
const ui = useUiStore();
const groups: Ref<PublicUpcomingGroup[]> = ref<PublicUpcomingGroup[]>([]);
const loading: Ref<boolean> = ref<boolean>(true);
const errorKey: Ref<string | null> = ref<string | null>(null);

/**
 * Загружает ближайшие публичные наборы групп.
 *
 * @returns Промис, завершающийся после загрузки или ошибки.
 * @throws Не выбрасывает исключений: ошибки преобразуются в ключ i18n.
 * @remarks Использует публичный эндпоинт `/public/upcoming-groups`.
 * @example
 * await loadGroups();
 */
async function loadGroups(): Promise<void> {
  loading.value = true;
  errorKey.value = null;

  try {
    groups.value = await fetchUpcomingGroups();
  } catch (error) {
    errorKey.value = resolveErrorKey(error);
  } finally {
    loading.value = false;
  }
}

onMounted(() => {
  void loadGroups();
});
</script>

<template>
  <section class="space-y-8">
    <header class="space-y-2">
      <h1 class="text-3xl font-bold tracking-tight text-slate-900 dark:text-white">{{ t("upcoming.title") }}</h1>
      <p class="max-w-2xl text-sm text-slate-600 dark:text-slate-300">{{ t("upcoming.subtitle") }}</p>
    </header>

    <DataState
      :loading="loading"
      :error-key="errorKey"
      :empty="groups.length === 0"
      empty-key="upcoming.empty"
      @retry="loadGroups"
    >
      <div class="grid gap-5 lg:grid-cols-2">
        <article
          v-for="group in groups"
          :key="group.id"
          class="flex flex-col rounded-2xl border border-slate-200 bg-white p-6 shadow-sm dark:border-slate-800 dark:bg-slate-900"
        >
          <div class="flex flex-wrap items-start justify-between gap-3">
            <div>
              <p class="text-xs font-semibold uppercase tracking-wide text-indigo-600 dark:text-indigo-300">
                {{ group.course_title }}
              </p>
              <h2 class="mt-1 text-lg font-semibold text-slate-900 dark:text-white">{{ group.title }}</h2>
            </div>
            <span
              class="rounded-full bg-emerald-100 px-3 py-1 text-xs font-semibold text-emerald-800 dark:bg-emerald-900/40 dark:text-emerald-200"
            >
              {{ t("upcoming.freePlaces", { count: group.free_places }) }}
            </span>
          </div>

          <dl class="mt-4 space-y-1 text-sm text-slate-600 dark:text-slate-300">
            <div v-if="group.branch_city">
              <dt class="sr-only">{{ t("branches.title") }}</dt>
              <dd>{{ group.branch_city }}</dd>
            </div>
            <div>
              <dt class="sr-only">{{ t("upcoming.startLabel") }}</dt>
              <dd>{{ t("upcoming.startDate", { date: formatDate(group.start_date, ui.locale) }) }}</dd>
            </div>
          </dl>

          <div class="mt-4 flex-1">
            <h3 class="text-xs font-semibold uppercase tracking-wide text-slate-400 dark:text-slate-500">
              {{ t("upcoming.scheduleTitle") }}
            </h3>
            <ul class="mt-2 space-y-2">
              <li
                v-for="(slot, index) in group.schedule"
                :key="`${group.id}-${index}`"
                class="flex flex-wrap items-center gap-2 rounded-xl bg-slate-50 px-3 py-2 text-xs text-slate-600 dark:bg-slate-800/70 dark:text-slate-300"
              >
                <span class="font-semibold text-slate-800 dark:text-slate-100">
                  {{ t(`common.weekdays.${slot.weekday}`) }}, {{ slot.starts_local_time }}
                </span>
                <span>{{ t("upcoming.durationMinutes", { minutes: slot.duration_minutes }) }}</span>
                <span>· {{ t(`delivery.${slot.format}`) }}</span>
                <span v-if="slot.location">· {{ t("upcoming.location", { location: slot.location }) }}</span>
              </li>
            </ul>
          </div>

          <div class="mt-5 flex flex-wrap gap-3">
            <RouterLink
              :to="{ name: 'apply', query: { course: group.course_id, branch: group.branch_id } }"
              class="inline-flex rounded-xl bg-indigo-600 px-4 py-2.5 text-sm font-semibold text-white transition hover:bg-indigo-500 focus:outline-none focus-visible:ring-2 focus-visible:ring-indigo-400"
            >
              {{ t("upcoming.applyCta") }}
            </RouterLink>
            <RouterLink
              :to="{ name: 'course-detail', params: { slug: group.course_slug } }"
              class="inline-flex rounded-xl border border-slate-300 px-4 py-2.5 text-sm font-semibold text-slate-700 transition hover:bg-slate-100 focus:outline-none focus-visible:ring-2 focus-visible:ring-indigo-500 dark:border-slate-700 dark:text-slate-200 dark:hover:bg-slate-800"
            >
              {{ t("courses.details") }}
            </RouterLink>
          </div>
        </article>
      </div>
    </DataState>
  </section>
</template>
