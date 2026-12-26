<!--
  Кабинет завуча: очередь отработок по группам.
-->
<script setup lang="ts">
import { onMounted, ref, type Ref } from "vue";
import { useI18n } from "vue-i18n";

import { fetchMakeups } from "../../../api/academics";
import type { MakeupBooking } from "../../../api/cabinetTypes";
import { resolveErrorKey } from "../../../api/errors";
import DataState from "../../../components/DataState.vue";
import { useUiStore } from "../../../stores/ui";
import { formatDateTime } from "../../../utils/format";

const { t } = useI18n();
const ui = useUiStore();
const makeups: Ref<MakeupBooking[]> = ref<MakeupBooking[]>([]);
const loading: Ref<boolean> = ref<boolean>(true);
const errorKey: Ref<string | null> = ref<string | null>(null);

/**
 * Загружает очередь отработок.
 *
 * @returns Промис, завершающийся после загрузки или ошибки.
 * @throws Не выбрасывает исключений: ошибки преобразуются в ключ i18n.
 * @remarks Завуч видит отработки по занятиям своих групп.
 * @example
 * await loadMakeups();
 */
async function loadMakeups(): Promise<void> {
  loading.value = true;
  errorKey.value = null;

  try {
    makeups.value = await fetchMakeups();
  } catch (error) {
    errorKey.value = resolveErrorKey(error);
  } finally {
    loading.value = false;
  }
}

onMounted(() => {
  void loadMakeups();
});
</script>

<template>
  <section class="space-y-5">
    <header>
      <h1 class="text-2xl font-bold tracking-tight text-slate-900 dark:text-white">
        {{ t("cabinet.head.makeups.title") }}
      </h1>
      <p class="mt-1 text-sm text-slate-600 dark:text-slate-300">{{ t("cabinet.head.makeups.subtitle") }}</p>
    </header>

    <DataState
      :loading="loading"
      :error-key="errorKey"
      :empty="makeups.length === 0"
      empty-key="cabinet.head.makeups.empty"
      @retry="loadMakeups"
    >
      <div class="space-y-3">
        <article v-for="item in makeups" :key="item.id" class="cabinet-card space-y-1">
          <div class="flex flex-wrap items-center justify-between gap-2">
            <p class="text-sm font-semibold text-slate-900 dark:text-white">
              {{ item.missed_group_title }} → {{ item.target_group_title }}
            </p>
            <span class="rounded-full bg-indigo-100 px-2.5 py-1 text-xs font-semibold text-indigo-700 dark:bg-indigo-500/20 dark:text-indigo-200">
              {{ t(`cabinet.makeupStatus.${item.status}`) }}
            </span>
          </div>
          <p class="text-sm text-slate-600 dark:text-slate-300">
            {{ item.missed_topic_title }} → {{ item.target_topic_title }}
          </p>
          <p class="text-xs text-slate-500 dark:text-slate-400">
            {{ formatDateTime(item.target_starts_at, ui.locale) }} · {{ t("cabinet.head.makeups.student") }}:
            <span class="font-mono">{{ item.student_id.slice(0, 8) }}</span>
          </p>
        </article>
      </div>
    </DataState>
  </section>
</template>
