<!--
  Кабинет преподавателя: личные агрегаты нагрузки, посещаемости и начислений.
-->
<script setup lang="ts">
import { onMounted, ref, type Ref } from "vue";
import { useI18n } from "vue-i18n";

import { fetchTeacherAnalytics } from "../../../api/analytics";
import type { TeacherAnalytics } from "../../../api/cabinetTypes";
import { resolveErrorKey } from "../../../api/errors";
import DataState from "../../../components/DataState.vue";
import { useAuthStore } from "../../../stores/auth";
import { useUiStore } from "../../../stores/ui";
import { formatMoney } from "../../../utils/format";

const { t } = useI18n();
const ui = useUiStore();
const auth = useAuthStore();
const today: Date = new Date();
const initialTo: string = today.toISOString().slice(0, 10);
const initialFrom: string = new Date(today.getTime() - 30 * 86400000).toISOString().slice(0, 10);
const fromDate: Ref<string> = ref<string>(initialFrom);
const toDate: Ref<string> = ref<string>(initialTo);
const report: Ref<TeacherAnalytics | null> = ref<TeacherAnalytics | null>(null);
const loading: Ref<boolean> = ref<boolean>(true);
const errorKey: Ref<string | null> = ref<string | null>(null);

/**
 * Загружает личный отчёт преподавателя за период.
 *
 * @returns Промис, завершающийся после загрузки или ошибки.
 * @throws Не выбрасывает исключений: ошибки периода показываются сообщением.
 * @remarks Использует UUID текущего пользователя из auth-хранилища.
 * @example
 * await loadReport();
 */
async function loadReport(): Promise<void> {
  loading.value = true;
  errorKey.value = null;

  if (auth.user === null) {
    loading.value = false;
    return;
  }

  try {
    report.value = await fetchTeacherAnalytics(auth.user.id, fromDate.value, toDate.value);
  } catch (error) {
    report.value = null;
    errorKey.value = resolveErrorKey(error);
  } finally {
    loading.value = false;
  }
}

onMounted(() => {
  void loadReport();
});
</script>

<template>
  <section class="space-y-5">
    <header>
      <h1 class="text-2xl font-bold tracking-tight text-slate-900 dark:text-white">
        {{ t("cabinet.teacher.analytics.title") }}
      </h1>
      <p class="mt-1 text-sm text-slate-600 dark:text-slate-300">
        {{ t("cabinet.teacher.analytics.subtitle") }}
      </p>
    </header>

    <form class="grid gap-3 cabinet-card sm:grid-cols-3 sm:items-end" novalidate @submit.prevent="loadReport">
      <div class="space-y-1">
        <label for="teacher-from" class="cabinet-label">{{ t("cabinet.analytics.from") }}</label>
        <input id="teacher-from" v-model="fromDate" type="date" class="cabinet-input" />
      </div>
      <div class="space-y-1">
        <label for="teacher-to" class="cabinet-label">{{ t("cabinet.analytics.to") }}</label>
        <input id="teacher-to" v-model="toDate" type="date" class="cabinet-input" />
      </div>
      <button type="submit" class="cabinet-btn-primary justify-center">{{ t("cabinet.analytics.refresh") }}</button>
    </form>

    <DataState
      :loading="loading"
      :error-key="errorKey"
      :empty="report === null"
      empty-key="cabinet.analytics.empty"
      @retry="loadReport"
    >
      <div v-if="report" class="grid gap-4 sm:grid-cols-2 lg:grid-cols-3">
        <article class="cabinet-card">
          <p class="text-xs uppercase text-slate-500 dark:text-slate-400">{{ t("cabinet.teacher.analytics.lessons") }}</p>
          <p class="mt-1 text-2xl font-bold text-slate-900 dark:text-white">
            {{ report.lessons_held }} / {{ report.lessons_total }}
          </p>
        </article>
        <article class="cabinet-card">
          <p class="text-xs uppercase text-slate-500 dark:text-slate-400">{{ t("cabinet.teacher.analytics.hours") }}</p>
          <p class="mt-1 text-2xl font-bold text-slate-900 dark:text-white">{{ report.teaching_hours }}</p>
        </article>
        <article class="cabinet-card">
          <p class="text-xs uppercase text-slate-500 dark:text-slate-400">{{ t("cabinet.teacher.analytics.groups") }}</p>
          <p class="mt-1 text-2xl font-bold text-slate-900 dark:text-white">{{ report.active_groups_total }}</p>
        </article>
        <article class="cabinet-card">
          <p class="text-xs uppercase text-slate-500 dark:text-slate-400">{{ t("cabinet.teacher.analytics.attendance") }}</p>
          <p class="mt-1 text-2xl font-bold text-slate-900 dark:text-white">
            {{ report.attendance.attendance_rate_percent !== null ? `${report.attendance.attendance_rate_percent}%` : "—" }}
          </p>
        </article>
        <article class="cabinet-card">
          <p class="text-xs uppercase text-slate-500 dark:text-slate-400">{{ t("cabinet.teacher.analytics.rating") }}</p>
          <p class="mt-1 text-2xl font-bold text-slate-900 dark:text-white">
            {{ report.rating_average !== null ? report.rating_average : "—" }}
          </p>
          <p class="text-xs text-slate-500 dark:text-slate-400">
            {{ t("cabinet.teacher.analytics.ratingsCount", { count: report.ratings_count }) }}
          </p>
        </article>
        <article class="cabinet-card">
          <p class="text-xs uppercase text-slate-500 dark:text-slate-400">{{ t("cabinet.teacher.analytics.accruals") }}</p>
          <p v-if="report.accruals_by_currency.length > 0" class="mt-1 text-lg font-bold text-slate-900 dark:text-white">
            <span v-for="item in report.accruals_by_currency" :key="item.currency" class="block">
              {{ formatMoney(item.amount_minor, item.currency, ui.locale) }}
            </span>
          </p>
          <p v-else class="mt-1 text-sm text-slate-500 dark:text-slate-400">{{ t("cabinet.analytics.noData") }}</p>
        </article>
      </div>
    </DataState>
  </section>
</template>
