<!--
  Кабинет администратора: сводная аналитика по филиалам.
-->
<script setup lang="ts">
import { onMounted, ref, type Ref } from "vue";
import { useI18n } from "vue-i18n";

import { fetchOverviewAnalytics } from "../../../api/analytics";
import type { OverviewAnalytics } from "../../../api/cabinetTypes";
import { resolveErrorKey } from "../../../api/errors";
import DataState from "../../../components/DataState.vue";
import { useUiStore } from "../../../stores/ui";
import { formatMoney } from "../../../utils/format";

const { t } = useI18n();
const ui = useUiStore();
const today: Date = new Date();
const initialTo: string = today.toISOString().slice(0, 10);
const initialFrom: string = new Date(today.getTime() - 30 * 86400000).toISOString().slice(0, 10);
const fromDate: Ref<string> = ref<string>(initialFrom);
const toDate: Ref<string> = ref<string>(initialTo);
const report: Ref<OverviewAnalytics | null> = ref<OverviewAnalytics | null>(null);
const loading: Ref<boolean> = ref<boolean>(true);
const errorKey: Ref<string | null> = ref<string | null>(null);

/**
 * Загружает сводный обзор за выбранный период.
 *
 * @returns Промис, завершающийся после загрузки или ошибки.
 * @throws Не выбрасывает исключений: ошибки периода показываются сообщением.
 * @remarks Диапазон дат передаётся в `/analytics/overview`.
 * @example
 * await loadOverview();
 */
async function loadOverview(): Promise<void> {
  loading.value = true;
  errorKey.value = null;

  try {
    report.value = await fetchOverviewAnalytics(fromDate.value, toDate.value);
  } catch (error) {
    report.value = null;
    errorKey.value = resolveErrorKey(error);
  } finally {
    loading.value = false;
  }
}

onMounted(() => {
  void loadOverview();
});
</script>

<template>
  <section class="space-y-5">
    <header>
      <h1 class="text-2xl font-bold tracking-tight text-slate-900 dark:text-white">
        {{ t("cabinet.admin.analytics.title") }}
      </h1>
      <p class="mt-1 text-sm text-slate-600 dark:text-slate-300">
        {{ t("cabinet.admin.analytics.subtitle") }}
      </p>
    </header>

    <form class="grid gap-3 cabinet-card sm:grid-cols-3 sm:items-end" novalidate @submit.prevent="loadOverview">
      <div class="space-y-1">
        <label for="analytics-from" class="cabinet-label">{{ t("cabinet.analytics.from") }}</label>
        <input id="analytics-from" v-model="fromDate" type="date" class="cabinet-input" />
      </div>
      <div class="space-y-1">
        <label for="analytics-to" class="cabinet-label">{{ t("cabinet.analytics.to") }}</label>
        <input id="analytics-to" v-model="toDate" type="date" class="cabinet-input" />
      </div>
      <button type="submit" class="cabinet-btn-primary justify-center">{{ t("cabinet.analytics.refresh") }}</button>
    </form>

    <DataState
      :loading="loading"
      :error-key="errorKey"
      :empty="report === null"
      empty-key="cabinet.analytics.empty"
      @retry="loadOverview"
    >
      <div v-if="report" class="space-y-5">
        <div class="grid gap-4 sm:grid-cols-2 lg:grid-cols-4">
          <article class="cabinet-card">
            <p class="text-xs uppercase text-slate-500 dark:text-slate-400">{{ t("cabinet.analytics.branches") }}</p>
            <p class="mt-1 text-2xl font-bold text-slate-900 dark:text-white">{{ report.branches_total }}</p>
          </article>
          <article class="cabinet-card">
            <p class="text-xs uppercase text-slate-500 dark:text-slate-400">{{ t("cabinet.analytics.groups") }}</p>
            <p class="mt-1 text-2xl font-bold text-slate-900 dark:text-white">
              {{ report.active_groups_total }} / {{ report.groups_total }}
            </p>
          </article>
          <article class="cabinet-card">
            <p class="text-xs uppercase text-slate-500 dark:text-slate-400">{{ t("cabinet.analytics.students") }}</p>
            <p class="mt-1 text-2xl font-bold text-slate-900 dark:text-white">{{ report.active_students_total }}</p>
          </article>
          <article class="cabinet-card">
            <p class="text-xs uppercase text-slate-500 dark:text-slate-400">{{ t("cabinet.analytics.occupancy") }}</p>
            <p class="mt-1 text-2xl font-bold text-slate-900 dark:text-white">
              {{ report.occupancy_percent !== null ? `${report.occupancy_percent}%` : "—" }}
            </p>
          </article>
          <article class="cabinet-card">
            <p class="text-xs uppercase text-slate-500 dark:text-slate-400">{{ t("cabinet.analytics.attendance") }}</p>
            <p class="mt-1 text-2xl font-bold text-slate-900 dark:text-white">
              {{ report.attendance.attendance_rate_percent !== null ? `${report.attendance.attendance_rate_percent}%` : "—" }}
            </p>
            <p class="text-xs text-slate-500 dark:text-slate-400">
              {{ t("cabinet.analytics.attendanceMarks", { count: report.attendance.total_marks }) }}
            </p>
          </article>
          <article class="cabinet-card">
            <p class="text-xs uppercase text-slate-500 dark:text-slate-400">{{ t("cabinet.analytics.leads") }}</p>
            <p class="mt-1 text-2xl font-bold text-slate-900 dark:text-white">
              {{ report.leads.leads_accepted }} / {{ report.leads.leads_total }}
            </p>
            <p class="text-xs text-slate-500 dark:text-slate-400">
              {{ report.leads.conversion_percent !== null ? `${report.leads.conversion_percent}%` : "—" }}
            </p>
          </article>
          <article class="cabinet-card">
            <p class="text-xs uppercase text-slate-500 dark:text-slate-400">{{ t("cabinet.analytics.rating") }}</p>
            <p class="mt-1 text-2xl font-bold text-slate-900 dark:text-white">
              {{ report.teacher_rating_average !== null ? report.teacher_rating_average : "—" }}
            </p>
            <p class="text-xs text-slate-500 dark:text-slate-400">
              {{ t("cabinet.analytics.ratingsCount", { count: report.teacher_ratings_count }) }}
            </p>
          </article>
          <article class="cabinet-card">
            <p class="text-xs uppercase text-slate-500 dark:text-slate-400">{{ t("cabinet.analytics.capacity") }}</p>
            <p class="mt-1 text-2xl font-bold text-slate-900 dark:text-white">{{ report.capacity_total }}</p>
            <p class="text-xs text-slate-500 dark:text-slate-400">
              {{ report.period.from_date }} — {{ report.period.to_date }}
            </p>
          </article>
        </div>

        <section class="grid gap-4 lg:grid-cols-2">
          <article class="cabinet-card space-y-2">
            <h2 class="text-lg font-semibold text-slate-900 dark:text-white">{{ t("cabinet.analytics.revenue") }}</h2>
            <div v-if="report.revenue_by_currency.length > 0" class="space-y-2 text-sm">
              <div v-for="item in report.revenue_by_currency" :key="item.currency" class="flex flex-wrap justify-between gap-2">
                <span class="font-semibold text-slate-900 dark:text-white">{{ item.currency }}</span>
                <span class="text-slate-600 dark:text-slate-300">
                  {{ t("cabinet.analytics.invoiced", { amount: formatMoney(item.invoiced_minor, item.currency, ui.locale) }) }}
                </span>
                <span class="text-slate-600 dark:text-slate-300">
                  {{ t("cabinet.analytics.paidAmount", { amount: formatMoney(item.payments_minor, item.currency, ui.locale) }) }}
                </span>
              </div>
            </div>
            <p v-else class="text-sm text-slate-500 dark:text-slate-400">{{ t("cabinet.analytics.noData") }}</p>
          </article>
          <article class="cabinet-card space-y-2">
            <h2 class="text-lg font-semibold text-slate-900 dark:text-white">{{ t("cabinet.analytics.debts") }}</h2>
            <div v-if="report.debts_by_currency.length > 0" class="space-y-2 text-sm">
              <div v-for="item in report.debts_by_currency" :key="item.currency" class="flex flex-wrap justify-between gap-2">
                <span class="font-semibold text-slate-900 dark:text-white">{{ item.currency }}</span>
                <span class="text-slate-600 dark:text-slate-300">
                  {{ t("cabinet.analytics.overdue", { count: item.overdue_invoices_count }) }} —
                  {{ formatMoney(item.overdue_amount_minor, item.currency, ui.locale) }}
                </span>
              </div>
            </div>
            <p v-else class="text-sm text-slate-500 dark:text-slate-400">{{ t("cabinet.analytics.noData") }}</p>
          </article>
        </section>
      </div>
    </DataState>
  </section>
</template>
