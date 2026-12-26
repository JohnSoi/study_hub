<!--
  Страница публичных филиалов StudyHub.
-->
<script setup lang="ts">
import { onMounted, ref, type Ref } from "vue";
import { useI18n } from "vue-i18n";

import { resolveErrorKey } from "../api/errors";
import { fetchPublicBranches } from "../api/public";
import type { PublicBranch } from "../api/types";
import DataState from "../components/DataState.vue";

const { t } = useI18n();
const branches: Ref<PublicBranch[]> = ref<PublicBranch[]>([]);
const loading: Ref<boolean> = ref<boolean>(true);
const errorKey: Ref<string | null> = ref<string | null>(null);

/**
 * Загружает публичные открытые филиалы.
 *
 * @returns Промис, завершающийся после загрузки или ошибки.
 * @throws Не выбрасывает исключений: ошибки преобразуются в ключ i18n.
 * @remarks Использует публичный эндпоинт `/public/branches` без контактов.
 * @example
 * await loadBranches();
 */
async function loadBranches(): Promise<void> {
  loading.value = true;
  errorKey.value = null;

  try {
    branches.value = await fetchPublicBranches();
  } catch (error) {
    errorKey.value = resolveErrorKey(error);
  } finally {
    loading.value = false;
  }
}

onMounted(() => {
  void loadBranches();
});
</script>

<template>
  <section class="space-y-8">
    <header class="space-y-2">
      <h1 class="text-3xl font-bold tracking-tight text-slate-900 dark:text-white">{{ t("branches.title") }}</h1>
      <p class="max-w-2xl text-sm text-slate-600 dark:text-slate-300">{{ t("branches.subtitle") }}</p>
    </header>

    <DataState
      :loading="loading"
      :error-key="errorKey"
      :empty="branches.length === 0"
      empty-key="branches.empty"
      @retry="loadBranches"
    >
      <div class="grid gap-5 sm:grid-cols-2 lg:grid-cols-3">
        <article
          v-for="branch in branches"
          :key="branch.id"
          class="flex flex-col rounded-2xl border border-slate-200 bg-white p-6 shadow-sm dark:border-slate-800 dark:bg-slate-900"
        >
          <span
            class="mb-3 inline-flex w-fit rounded-full px-2.5 py-1 text-xs font-semibold"
            :class="
              branch.is_online
                ? 'bg-sky-100 text-sky-700 dark:bg-sky-500/20 dark:text-sky-200'
                : 'bg-slate-100 text-slate-600 dark:bg-slate-800 dark:text-slate-300'
            "
          >
            {{ branch.is_online ? t("branches.online") : t("branches.offline") }}
          </span>
          <h2 class="text-lg font-semibold text-slate-900 dark:text-white">{{ branch.name }}</h2>
          <p v-if="branch.city" class="mt-1 text-sm text-slate-600 dark:text-slate-300">{{ branch.city }}</p>
          <p class="mt-2 flex-1 text-sm text-slate-600 dark:text-slate-300">
            {{ branch.address ?? t("branches.addressMissing") }}
          </p>
          <p class="mt-4 text-xs text-slate-400 dark:text-slate-500">
            {{ t("branches.timezone", { timezone: branch.timezone }) }}
          </p>
        </article>
      </div>
    </DataState>
  </section>
</template>
