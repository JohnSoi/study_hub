<!--
  Панель финансов: сводка долгов и счета с возможностью принять оплату.
-->
<script setup lang="ts">
import { onMounted, ref, type Ref } from "vue";
import { useI18n } from "vue-i18n";

import type { BranchDebt, Invoice } from "../../api/cabinetTypes";
import { resolveErrorKey } from "../../api/errors";
import { fetchDebts, fetchInvoices, payInvoice } from "../../api/finance";
import { useUiStore } from "../../stores/ui";
import { formatDate, formatMoney } from "../../utils/format";
import DataState from "../DataState.vue";

const { t } = useI18n();
const ui = useUiStore();
const invoices: Ref<Invoice[]> = ref<Invoice[]>([]);
const debts: Ref<BranchDebt[]> = ref<BranchDebt[]>([]);
const loading: Ref<boolean> = ref<boolean>(true);
const errorKey: Ref<string | null> = ref<string | null>(null);
const actionErrorKey: Ref<string | null> = ref<string | null>(null);
const successKey: Ref<string | null> = ref<string | null>(null);

/**
 * Загружает счета и сводку долгов.
 *
 * @returns Промис, завершающийся после загрузки или ошибки.
 * @throws Не выбрасывает исключений: ошибки преобразуются в ключ i18n.
 * @remarks Использует `/invoices` и `/reports/debts` в доступной области роли.
 * @example
 * await loadFinance();
 */
async function loadFinance(): Promise<void> {
  loading.value = true;
  errorKey.value = null;

  try {
    const [invoiceList, debtList] = await Promise.all([fetchInvoices(), fetchDebts()]);
    invoices.value = invoiceList;
    debts.value = debtList;
  } catch (error) {
    errorKey.value = resolveErrorKey(error);
  } finally {
    loading.value = false;
  }
}

/**
 * Принимает оставшуюся сумму платежа по счёту.
 *
 * @param invoice - Счёт из таблицы.
 * @returns Промис, завершающийся после оплаты или ошибки.
 * @throws Не выбрасывает исключений: ошибки показываются сообщением.
 * @remarks Метод оплаты — `card_terminal`; ключ идемпотентности генерируется API-функцией.
 * @example
 * await payRemaining(invoice);
 */
async function payRemaining(invoice: Invoice): Promise<void> {
  actionErrorKey.value = null;
  successKey.value = null;
  const remaining: number = invoice.amount_minor - invoice.paid_amount_minor;

  if (remaining <= 0) {
    return;
  }

  try {
    await payInvoice(invoice.id, { amount_minor: remaining, method: "card_terminal" });
    successKey.value = "cabinet.common.updated";
    await loadFinance();
  } catch (error) {
    actionErrorKey.value = resolveErrorKey(error);
  }
}

onMounted(() => {
  void loadFinance();
});
</script>

<template>
  <div class="space-y-5">
    <p
      v-if="actionErrorKey !== null"
      role="alert"
      class="rounded-xl border border-rose-200 bg-rose-50 px-4 py-3 text-sm text-rose-700 dark:border-rose-900/60 dark:bg-rose-950/40 dark:text-rose-300"
    >
      {{ t(actionErrorKey) }}
    </p>
    <p
      v-if="successKey !== null"
      role="status"
      class="rounded-xl border border-emerald-200 bg-emerald-50 px-4 py-3 text-sm text-emerald-700 dark:border-emerald-900/60 dark:bg-emerald-950/40 dark:text-emerald-300"
    >
      {{ t(successKey) }}
    </p>

    <DataState
      :loading="loading"
      :error-key="errorKey"
      :empty="invoices.length === 0 && debts.length === 0"
      empty-key="cabinet.finance.empty"
      @retry="loadFinance"
    >
      <div class="space-y-6">
        <section class="space-y-3">
          <h2 class="text-lg font-semibold text-slate-900 dark:text-white">{{ t("cabinet.finance.debtsTitle") }}</h2>
          <div v-if="debts.length > 0" class="grid gap-4 md:grid-cols-2">
            <article v-for="debt in debts" :key="debt.branch_id" class="cabinet-card space-y-1">
              <p class="text-sm font-semibold text-slate-900 dark:text-white">{{ debt.branch_name }}</p>
              <p class="text-sm text-slate-600 dark:text-slate-300">
                {{ t("cabinet.finance.overdueInvoices", { count: debt.overdue_invoices_count }) }} —
                {{ formatMoney(debt.overdue_amount_minor, debt.currency, ui.locale) }}
              </p>
              <p class="text-xs text-slate-500 dark:text-slate-400">
                {{ t("cabinet.finance.uncharged", { count: debt.uncharged_attendances_count }) }}
              </p>
            </article>
          </div>
          <p v-else class="text-sm text-slate-500 dark:text-slate-400">{{ t("cabinet.finance.noDebts") }}</p>
        </section>

        <section class="cabinet-card space-y-3">
          <h2 class="text-lg font-semibold text-slate-900 dark:text-white">{{ t("cabinet.finance.invoicesTitle") }}</h2>
          <div v-if="invoices.length > 0" class="overflow-x-auto">
            <table class="min-w-full divide-y divide-slate-200 text-left text-sm dark:divide-slate-800">
              <thead class="text-xs uppercase text-slate-500 dark:text-slate-400">
                <tr>
                  <th class="py-2 pr-4">{{ t("cabinet.finance.student") }}</th>
                  <th class="py-2 pr-4">{{ t("cabinet.finance.amount") }}</th>
                  <th class="py-2 pr-4">{{ t("cabinet.common.status") }}</th>
                  <th class="py-2 pr-4">{{ t("cabinet.finance.dueAt") }}</th>
                  <th class="py-2">{{ t("cabinet.common.actions") }}</th>
                </tr>
              </thead>
              <tbody class="divide-y divide-slate-100 dark:divide-slate-800">
                <tr v-for="invoice in invoices" :key="invoice.id">
                  <td class="py-2 pr-4 font-mono text-xs text-slate-600 dark:text-slate-300">
                    {{ invoice.student_id.slice(0, 8) }}
                  </td>
                  <td class="py-2 pr-4 text-slate-900 dark:text-white">
                    {{ formatMoney(invoice.amount_minor, invoice.currency, ui.locale) }}
                    <span v-if="invoice.paid_amount_minor > 0" class="block text-xs text-slate-500 dark:text-slate-400">
                      {{ t("cabinet.finance.paid", { amount: formatMoney(invoice.paid_amount_minor, invoice.currency, ui.locale) }) }}
                    </span>
                  </td>
                  <td class="py-2 pr-4 text-slate-600 dark:text-slate-300">
                    {{ t(`cabinet.invoiceStatus.${invoice.status}`) }}
                  </td>
                  <td class="py-2 pr-4 text-slate-600 dark:text-slate-300">
                    {{ formatDate(invoice.due_at.slice(0, 10), ui.locale) }}
                  </td>
                  <td class="py-2">
                    <button
                      v-if="invoice.status === 'unpaid' && invoice.paid_amount_minor < invoice.amount_minor"
                      type="button"
                      class="cabinet-btn-primary px-3 py-1.5 text-xs"
                      @click="payRemaining(invoice)"
                    >
                      {{ t("cabinet.finance.acceptPayment") }}
                    </button>
                  </td>
                </tr>
              </tbody>
            </table>
          </div>
          <p v-else class="text-sm text-slate-500 dark:text-slate-400">{{ t("cabinet.finance.noInvoices") }}</p>
        </section>
      </div>
    </DataState>
  </div>
</template>
