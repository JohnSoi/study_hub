<!--
  Панель абонементов, журнала списаний и счетов студента.
-->
<script setup lang="ts">
import { onMounted, ref, watch, type Ref } from "vue";
import { useI18n } from "vue-i18n";

import type { Invoice, LedgerEntry, Subscription } from "../../api/cabinetTypes";
import { resolveErrorKey } from "../../api/errors";
import { fetchInvoices, fetchStudentLedger, fetchStudentSubscriptions } from "../../api/finance";
import { useUiStore } from "../../stores/ui";
import { formatDate, formatDateTime, formatMoney } from "../../utils/format";
import DataState from "../DataState.vue";

interface Props {
  studentId: string;
}

const props = defineProps<Props>();
const { t } = useI18n();
const ui = useUiStore();
const subscriptions: Ref<Subscription[]> = ref<Subscription[]>([]);
const ledger: Ref<LedgerEntry[]> = ref<LedgerEntry[]>([]);
const invoices: Ref<Invoice[]> = ref<Invoice[]>([]);
const loading: Ref<boolean> = ref<boolean>(true);
const errorKey: Ref<string | null> = ref<string | null>(null);

/**
 * Загружает абонементы, журнал и счета студента.
 *
 * @returns Промис, завершающийся после загрузки или ошибки.
 * @throws Не выбрасывает исключений: ошибки преобразуются в ключ i18n.
 * @remarks Использует UUID студента из свойства компонента.
 * @example
 * await loadFinance();
 */
async function loadFinance(): Promise<void> {
  loading.value = true;
  errorKey.value = null;

  try {
    const [subscriptionList, ledgerList, invoiceList] = await Promise.all([
      fetchStudentSubscriptions(props.studentId),
      fetchStudentLedger(props.studentId),
      fetchInvoices({ student_id: props.studentId }),
    ]);
    subscriptions.value = subscriptionList;
    ledger.value = ledgerList;
    invoices.value = invoiceList;
  } catch (error) {
    errorKey.value = resolveErrorKey(error);
  } finally {
    loading.value = false;
  }
}

onMounted(() => {
  void loadFinance();
});

watch(
  () => props.studentId,
  () => {
    void loadFinance();
  },
);
</script>

<template>
  <DataState
    :loading="loading"
    :error-key="errorKey"
    :empty="subscriptions.length === 0 && invoices.length === 0"
    empty-key="cabinet.student.finance.empty"
    @retry="loadFinance"
  >
    <div class="space-y-5">
      <section v-if="subscriptions.length > 0" class="space-y-3">
        <h3 class="text-base font-semibold text-slate-900 dark:text-white">
          {{ t("cabinet.student.finance.subscriptions") }}
        </h3>
        <div class="grid gap-3 md:grid-cols-2">
          <article v-for="subscription in subscriptions" :key="subscription.id" class="cabinet-card space-y-1">
            <div class="flex flex-wrap items-center justify-between gap-2">
              <p class="text-sm font-semibold text-slate-900 dark:text-white">
                {{ t("cabinet.student.finance.remaining", { remaining: subscription.lessons_remaining }) }}
              </p>
              <span class="rounded-full bg-indigo-100 px-2.5 py-1 text-xs font-semibold text-indigo-700 dark:bg-indigo-500/20 dark:text-indigo-200">
                {{ t(`cabinet.subscriptionStatus.${subscription.status}`) }}
              </span>
            </div>
            <p class="text-xs text-slate-500 dark:text-slate-400">
              {{ t("cabinet.student.finance.used", { used: subscription.lessons_used, total: subscription.lessons_total }) }}
            </p>
            <p v-if="subscription.valid_until" class="text-xs text-slate-500 dark:text-slate-400">
              {{ t("cabinet.student.finance.validUntil", { date: formatDate(subscription.valid_until.slice(0, 10), ui.locale) }) }}
            </p>
          </article>
        </div>
      </section>

      <section v-if="invoices.length > 0" class="cabinet-card space-y-3">
        <h3 class="text-base font-semibold text-slate-900 dark:text-white">
          {{ t("cabinet.student.finance.invoices") }}
        </h3>
        <div class="overflow-x-auto">
          <table class="min-w-full divide-y divide-slate-200 text-left text-sm dark:divide-slate-800">
            <thead class="text-xs uppercase text-slate-500 dark:text-slate-400">
              <tr>
                <th class="py-2 pr-4">{{ t("cabinet.finance.amount") }}</th>
                <th class="py-2 pr-4">{{ t("cabinet.common.status") }}</th>
                <th class="py-2">{{ t("cabinet.finance.dueAt") }}</th>
              </tr>
            </thead>
            <tbody class="divide-y divide-slate-100 dark:divide-slate-800">
              <tr v-for="invoice in invoices" :key="invoice.id">
                <td class="py-2 pr-4 font-medium text-slate-900 dark:text-white">
                  {{ formatMoney(invoice.amount_minor, invoice.currency, ui.locale) }}
                </td>
                <td class="py-2 pr-4 text-slate-600 dark:text-slate-300">
                  {{ t(`cabinet.invoiceStatus.${invoice.status}`) }}
                </td>
                <td class="py-2 text-slate-600 dark:text-slate-300">
                  {{ formatDate(invoice.due_at.slice(0, 10), ui.locale) }}
                </td>
              </tr>
            </tbody>
          </table>
        </div>
      </section>

      <section v-if="ledger.length > 0" class="cabinet-card space-y-3">
        <h3 class="text-base font-semibold text-slate-900 dark:text-white">
          {{ t("cabinet.student.finance.ledger") }}
        </h3>
        <ul class="divide-y divide-slate-200 text-sm dark:divide-slate-800">
          <li v-for="entry in ledger" :key="entry.id" class="flex flex-wrap justify-between gap-2 py-2">
            <span class="text-slate-700 dark:text-slate-200">
              {{ t(`cabinet.ledgerType.${entry.type}`) }}
              <span class="text-xs text-slate-500 dark:text-slate-400">
                ({{ entry.lessons_delta > 0 ? "+" : "" }}{{ entry.lessons_delta }})
              </span>
            </span>
            <span class="text-xs text-slate-500 dark:text-slate-400">
              {{ formatDateTime(entry.created_at, ui.locale) }}
            </span>
          </li>
        </ul>
      </section>
    </div>
  </DataState>
</template>
