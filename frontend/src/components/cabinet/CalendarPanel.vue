<!--
  Панель календаря занятий пользователя за выбранный диапазон дат.
-->
<script setup lang="ts">
import { onMounted, ref, type Ref } from "vue";
import { useI18n } from "vue-i18n";

import { fetchCalendar } from "../../api/academics";
import type { CalendarEvent } from "../../api/cabinetTypes";
import { resolveErrorKey } from "../../api/errors";
import { useUiStore } from "../../stores/ui";
import { formatDateTime } from "../../utils/format";
import DataState from "../DataState.vue";

const { t } = useI18n();
const ui = useUiStore();
const today: Date = new Date();
const fromDate: Ref<string> = ref<string>(new Date(today.getTime() - 30 * 86400000).toISOString().slice(0, 10));
const toDate: Ref<string> = ref<string>(new Date(today.getTime() + 60 * 86400000).toISOString().slice(0, 10));
const events: Ref<CalendarEvent[]> = ref<CalendarEvent[]>([]);
const loading: Ref<boolean> = ref<boolean>(true);
const errorKey: Ref<string | null> = ref<string | null>(null);

/**
 * Загружает события календаря за выбранный диапазон.
 *
 * @returns Промис, завершающийся после загрузки или ошибки.
 * @throws Не выбрасывает исключений: ошибки преобразуются в ключ i18n.
 * @remarks Состав событий зависит от роли пользователя на backend.
 * @example
 * await loadEvents();
 */
async function loadEvents(): Promise<void> {
  loading.value = true;
  errorKey.value = null;

  try {
    events.value = await fetchCalendar(fromDate.value, toDate.value);
  } catch (error) {
    errorKey.value = resolveErrorKey(error);
  } finally {
    loading.value = false;
  }
}

onMounted(() => {
  void loadEvents();
});
</script>

<template>
  <div class="space-y-5">
    <form class="grid gap-3 cabinet-card sm:grid-cols-3 sm:items-end" novalidate @submit.prevent="loadEvents">
      <div class="space-y-1">
        <label for="calendar-from" class="cabinet-label">{{ t("cabinet.calendar.from") }}</label>
        <input id="calendar-from" v-model="fromDate" type="date" class="cabinet-input" />
      </div>
      <div class="space-y-1">
        <label for="calendar-to" class="cabinet-label">{{ t("cabinet.calendar.to") }}</label>
        <input id="calendar-to" v-model="toDate" type="date" class="cabinet-input" />
      </div>
      <button type="submit" class="cabinet-btn-primary justify-center">{{ t("cabinet.calendar.refresh") }}</button>
    </form>

    <DataState
      :loading="loading"
      :error-key="errorKey"
      :empty="events.length === 0"
      empty-key="cabinet.calendar.empty"
      @retry="loadEvents"
    >
      <div class="space-y-3">
        <article v-for="event in events" :key="event.id" class="cabinet-card space-y-2">
          <div class="flex flex-wrap items-start justify-between gap-2">
            <div>
              <p class="text-sm font-semibold text-slate-900 dark:text-white">
                {{ event.course_title }} — {{ event.group_title }}
              </p>
              <p class="text-sm text-slate-600 dark:text-slate-300">{{ event.topic_title }}</p>
              <p class="text-xs text-slate-500 dark:text-slate-400">
                {{ formatDateTime(event.starts_at, ui.locale) }} — {{ formatDateTime(event.ends_at, ui.locale) }}
              </p>
              <p class="text-xs text-slate-500 dark:text-slate-400">
                {{ event.branch_name }} · {{ t(`delivery.${event.format}`) }}
                <span v-if="event.location"> · {{ event.location }}</span>
              </p>
            </div>
            <span class="rounded-full bg-indigo-100 px-2.5 py-1 text-xs font-semibold text-indigo-700 dark:bg-indigo-500/20 dark:text-indigo-200">
              {{ t(`cabinet.lessonStatus.${event.status}`) }}
            </span>
          </div>
          <p v-if="event.cancellation_reason" class="text-xs text-rose-600 dark:text-rose-300">
            {{ t("cabinet.calendar.cancelReason", { reason: event.cancellation_reason }) }}
          </p>
          <a
            v-if="event.meeting_url"
            :href="event.meeting_url"
            target="_blank"
            rel="noreferrer"
            class="inline-flex text-sm font-semibold text-indigo-600 underline dark:text-indigo-300"
          >
            {{ t("cabinet.calendar.join") }}
          </a>
        </article>
      </div>
    </DataState>
  </div>
</template>
