<!--
  Кабинет менеджера: собственные начисления.
-->
<script setup lang="ts">
import { onMounted, ref, type Ref } from "vue";
import { useI18n } from "vue-i18n";

import type { PayrollAccrual } from "../../../api/cabinetTypes";
import { resolveErrorKey } from "../../../api/errors";
import { fetchPayrollAccruals } from "../../../api/finance";
import DataState from "../../../components/DataState.vue";
import { useUiStore } from "../../../stores/ui";
import { formatDateTime, formatMoney } from "../../../utils/format";

const { t } = useI18n();
const ui = useUiStore();
const accruals: Ref<PayrollAccrual[]> = ref<PayrollAccrual[]>([]);
const loading: Ref<boolean> = ref<boolean>(true);
const errorKey: Ref<string | null> = ref<string | null>(null);

/**
 * Загружает собственные начисления менеджера.
 *
 * @returns Промис, завершающийся после загрузки или ошибки.
 * @throws Не выбрасывает исключений: ошибки преобразуются в ключ i18n.
 * @remarks Backend ограничивает выдачу начислениями текущего менеджера.
 * @example
 * await loadAccruals();
 */
async function loadAccruals(): Promise<void> {
  loading.value = true;
  errorKey.value = null;

  try {
    accruals.value = await fetchPayrollAccruals();
  } catch (error) {
    errorKey.value = resolveErrorKey(error);
  } finally {
    loading.value = false;
  }
}

onMounted(() => {
  void loadAccruals();
});
</script>

<template>
  <section class="space-y-5">
    <header>
      <h1 class="text-2xl font-bold tracking-tight text-slate-900 dark:text-white">
        {{ t("cabinet.manager.accruals.title") }}
      </h1>
      <p class="mt-1 text-sm text-slate-600 dark:text-slate-300">
        {{ t("cabinet.manager.accruals.subtitle") }}
      </p>
    </header>

    <DataState
      :loading="loading"
      :error-key="errorKey"
      :empty="accruals.length === 0"
      empty-key="cabinet.manager.accruals.empty"
      @retry="loadAccruals"
    >
      <div class="overflow-x-auto rounded-2xl border border-slate-200 bg-white shadow-sm dark:border-slate-800 dark:bg-slate-900">
        <table class="min-w-full divide-y divide-slate-200 text-left text-sm dark:divide-slate-800">
          <thead class="bg-slate-50 text-xs uppercase tracking-wide text-slate-500 dark:bg-slate-800/60 dark:text-slate-400">
            <tr>
              <th class="px-4 py-3">{{ t("cabinet.manager.accruals.date") }}</th>
              <th class="px-4 py-3">{{ t("cabinet.manager.accruals.source") }}</th>
              <th class="px-4 py-3">{{ t("cabinet.manager.accruals.amount") }}</th>
              <th class="px-4 py-3">{{ t("cabinet.common.status") }}</th>
            </tr>
          </thead>
          <tbody class="divide-y divide-slate-100 dark:divide-slate-800">
            <tr v-for="accrual in accruals" :key="accrual.id">
              <td class="px-4 py-3 text-slate-600 dark:text-slate-300">
                {{ formatDateTime(accrual.created_at, ui.locale) }}
              </td>
              <td class="px-4 py-3 text-slate-600 dark:text-slate-300">
                {{ t(`cabinet.accrualSource.${accrual.source_type}`) }}
              </td>
              <td class="px-4 py-3 font-semibold text-slate-900 dark:text-white">
                {{ formatMoney(accrual.amount_minor, accrual.currency, ui.locale) }}
              </td>
              <td class="px-4 py-3 text-slate-600 dark:text-slate-300">
                {{ t(`cabinet.accrualStatus.${accrual.status}`) }}
              </td>
            </tr>
          </tbody>
        </table>
      </div>
    </DataState>
  </section>
</template>
