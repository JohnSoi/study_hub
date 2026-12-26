<!--
  Кабинет администратора: ставки преподавателей и выплатная ведомость.
-->
<script setup lang="ts">
import { computed, onMounted, ref, type ComputedRef, type Ref } from "vue";
import { useI18n } from "vue-i18n";

import { fetchAdminUsers, fetchBranches } from "../../../api/admin";
import { fetchCourses } from "../../../api/academics";
import type { PayrollAccrual, PayrollPeriod, TeacherRate } from "../../../api/cabinetTypes";
import { resolveErrorKey } from "../../../api/errors";
import {
  closePayrollPeriod,
  createTeacherRate,
  fetchPayrollAccruals,
  fetchPayrollPeriods,
  fetchTeacherRates,
} from "../../../api/finance";
import type { AdminUser, Branch, Course } from "../../../api/cabinetTypes";
import DataState from "../../../components/DataState.vue";
import { useUiStore } from "../../../stores/ui";
import { formatMoney } from "../../../utils/format";

const { t } = useI18n();
const ui = useUiStore();
const teachers: Ref<AdminUser[]> = ref<AdminUser[]>([]);
const courses: Ref<Course[]> = ref<Course[]>([]);
const branches: Ref<Branch[]> = ref<Branch[]>([]);
const rates: Ref<TeacherRate[]> = ref<TeacherRate[]>([]);
const accruals: Ref<PayrollAccrual[]> = ref<PayrollAccrual[]>([]);
const periods: Ref<PayrollPeriod[]> = ref<PayrollPeriod[]>([]);
const loading: Ref<boolean> = ref<boolean>(true);
const errorKey: Ref<string | null> = ref<string | null>(null);
const actionErrorKey: Ref<string | null> = ref<string | null>(null);
const successKey: Ref<string | null> = ref<string | null>(null);
const selectedTeacherId: Ref<string> = ref<string>("");
const formCourseId: Ref<string> = ref<string>("");
const formAmountMinor: Ref<string> = ref<string>("");
const formCurrency: Ref<string> = ref<string>("RUB");

const branchNames: ComputedRef<Record<string, string>> = computed<Record<string, string>>(() => {
  const result: Record<string, string> = {};

  for (const branch of branches.value) {
    result[branch.id] = branch.name;
  }

  return result;
});

/**
 * Загружает справочники, начисления, периоды и ставки выбранного преподавателя.
 *
 * @returns Промис, завершающийся после загрузки или ошибки.
 * @throws Не выбрасывает исключений: ошибки преобразуются в ключ i18n.
 * @remarks Преподаватели определяются из списка пользователей по роли `teacher`.
 * @example
 * await loadPayroll();
 */
async function loadPayroll(): Promise<void> {
  loading.value = true;
  errorKey.value = null;

  try {
    const [usersPage, courseList, branchList, accrualList, periodList] = await Promise.all([
      fetchAdminUsers({ page_size: 100 }),
      fetchCourses(),
      fetchBranches(),
      fetchPayrollAccruals(),
      fetchPayrollPeriods(),
    ]);
    teachers.value = usersPage.items.filter((user: AdminUser) => user.role === "teacher");
    courses.value = courseList;
    branches.value = branchList;
    accruals.value = accrualList;
    periods.value = periodList;

    if (selectedTeacherId.value.length === 0 && teachers.value.length > 0) {
      selectedTeacherId.value = teachers.value[0].id;
    }

    await loadRates();
  } catch (error) {
    errorKey.value = resolveErrorKey(error);
  } finally {
    loading.value = false;
  }
}

/**
 * Загружает ставки выбранного преподавателя.
 *
 * @returns Промис, завершающийся после загрузки или ошибки.
 * @throws Не выбрасывает исключений: ошибки показываются в сообщении.
 * @remarks Если преподаватель не выбран, список ставок очищается.
 * @example
 * await loadRates();
 */
async function loadRates(): Promise<void> {
  if (selectedTeacherId.value.length === 0) {
    rates.value = [];
    return;
  }

  try {
    rates.value = await fetchTeacherRates(selectedTeacherId.value);
  } catch (error) {
    actionErrorKey.value = resolveErrorKey(error);
  }
}

/**
 * Создаёт новую ставку для выбранного преподавателя.
 *
 * @returns Промис, завершающийся после создания или ошибки.
 * @throws Не выбрасывает исключений: ошибки показываются сообщением.
 * @remarks Сумма вводится в минорных единицах; курс необязателен для базовой ставки.
 * @example
 * await submitRate();
 */
async function submitRate(): Promise<void> {
  actionErrorKey.value = null;
  successKey.value = null;

  if (selectedTeacherId.value.length === 0) {
    actionErrorKey.value = "errors.validation_error";
    return;
  }

  const amount: number = Number(formAmountMinor.value);

  if (!Number.isFinite(amount) || amount <= 0) {
    actionErrorKey.value = "errors.validation_error";
    return;
  }

  try {
    await createTeacherRate(selectedTeacherId.value, {
      course_id: formCourseId.value.length > 0 ? formCourseId.value : null,
      amount_minor: Math.round(amount),
      currency: formCurrency.value.trim().toUpperCase(),
    });
    successKey.value = "cabinet.common.created";
    formAmountMinor.value = "";
    await loadPayroll();
  } catch (error) {
    actionErrorKey.value = resolveErrorKey(error);
  }
}

/**
 * Закрывает выплатной период.
 *
 * @param periodId - UUID периода.
 * @returns Промис, завершающийся после обновления или ошибки.
 * @throws Не выбрасывает исключений: ошибки показываются сообщением.
 * @remarks После закрытия период становится только для чтения.
 * @example
 * await closePeriod(period.id);
 */
async function closePeriod(periodId: string): Promise<void> {
  actionErrorKey.value = null;
  successKey.value = null;

  try {
    await closePayrollPeriod(periodId);
    successKey.value = "cabinet.common.updated";
    await loadPayroll();
  } catch (error) {
    actionErrorKey.value = resolveErrorKey(error);
  }
}

onMounted(() => {
  void loadPayroll();
});
</script>

<template>
  <section class="space-y-6">
    <header>
      <h1 class="text-2xl font-bold tracking-tight text-slate-900 dark:text-white">
        {{ t("cabinet.admin.payroll.title") }}
      </h1>
      <p class="mt-1 text-sm text-slate-600 dark:text-slate-300">{{ t("cabinet.admin.payroll.subtitle") }}</p>
    </header>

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
      :empty="teachers.length === 0"
      empty-key="cabinet.admin.payroll.noTeachers"
      @retry="loadPayroll"
    >
      <div class="space-y-6">
        <section class="cabinet-card space-y-4">
          <h2 class="text-lg font-semibold text-slate-900 dark:text-white">
            {{ t("cabinet.admin.payroll.ratesTitle") }}
          </h2>
          <div class="grid gap-3 sm:grid-cols-2 lg:grid-cols-4">
            <div class="space-y-1">
              <label for="rate-teacher" class="cabinet-label">{{ t("cabinet.admin.payroll.teacher") }}</label>
              <select id="rate-teacher" v-model="selectedTeacherId" class="cabinet-input" @change="loadRates">
                <option v-for="teacher in teachers" :key="teacher.id" :value="teacher.id">
                  {{ teacher.full_name }}
                </option>
              </select>
            </div>
            <div class="space-y-1">
              <label for="rate-course" class="cabinet-label">{{ t("cabinet.admin.payroll.course") }}</label>
              <select id="rate-course" v-model="formCourseId" class="cabinet-input">
                <option value="">{{ t("cabinet.common.noCourse") }}</option>
                <option v-for="course in courses" :key="course.id" :value="course.id">{{ course.title }}</option>
              </select>
            </div>
            <div class="space-y-1">
              <label for="rate-amount" class="cabinet-label">{{ t("cabinet.admin.payroll.amountMinor") }}</label>
              <input id="rate-amount" v-model="formAmountMinor" type="number" min="1" class="cabinet-input" />
            </div>
            <div class="space-y-1">
              <label for="rate-currency" class="cabinet-label">{{ t("cabinet.admin.payroll.currency") }}</label>
              <input id="rate-currency" v-model="formCurrency" type="text" maxlength="3" class="cabinet-input" />
            </div>
          </div>
          <button type="button" class="cabinet-btn-primary" @click="submitRate">
            {{ t("cabinet.admin.payroll.addRate") }}
          </button>
          <ul v-if="rates.length > 0" class="divide-y divide-slate-200 text-sm dark:divide-slate-800">
            <li v-for="rate in rates" :key="rate.id" class="flex flex-wrap justify-between gap-2 py-2">
              <span class="text-slate-700 dark:text-slate-200">
                {{ formatMoney(rate.amount_minor, rate.currency, ui.locale) }}
                <span v-if="rate.course_id" class="text-xs text-slate-500 dark:text-slate-400">
                  · {{ courses.find((course) => course.id === rate.course_id)?.title ?? rate.course_id }}
                </span>
              </span>
              <span class="text-xs text-slate-500 dark:text-slate-400">
                {{ formatMoney(rate.amount_minor, rate.currency, ui.locale) }}
              </span>
            </li>
          </ul>
          <p v-else class="text-sm text-slate-500 dark:text-slate-400">
            {{ t("cabinet.admin.payroll.noRates") }}
          </p>
        </section>

        <section class="cabinet-card space-y-4">
          <h2 class="text-lg font-semibold text-slate-900 dark:text-white">
            {{ t("cabinet.admin.payroll.periodsTitle") }}
          </h2>
          <div v-if="periods.length > 0" class="overflow-x-auto">
            <table class="min-w-full divide-y divide-slate-200 text-left text-sm dark:divide-slate-800">
              <thead class="text-xs uppercase text-slate-500 dark:text-slate-400">
                <tr>
                  <th class="py-2 pr-4">{{ t("cabinet.admin.payroll.period") }}</th>
                  <th class="py-2 pr-4">{{ t("cabinet.admin.payroll.branch") }}</th>
                  <th class="py-2 pr-4">{{ t("cabinet.common.status") }}</th>
                  <th class="py-2">{{ t("cabinet.common.actions") }}</th>
                </tr>
              </thead>
              <tbody class="divide-y divide-slate-100 dark:divide-slate-800">
                <tr v-for="period in periods" :key="period.id">
                  <td class="py-2 pr-4 font-medium text-slate-900 dark:text-white">{{ period.period }}</td>
                  <td class="py-2 pr-4 text-slate-600 dark:text-slate-300">
                    {{ branchNames[period.branch_id] ?? period.branch_id }}
                  </td>
                  <td class="py-2 pr-4 text-slate-600 dark:text-slate-300">
                    {{ t(`cabinet.payrollStatus.${period.status}`) }}
                  </td>
                  <td class="py-2">
                    <button
                      v-if="period.status === 'open'"
                      type="button"
                      class="cabinet-btn-secondary px-3 py-1.5 text-xs"
                      @click="closePeriod(period.id)"
                    >
                      {{ t("cabinet.admin.payroll.closePeriod") }}
                    </button>
                  </td>
                </tr>
              </tbody>
            </table>
          </div>
          <p v-else class="text-sm text-slate-500 dark:text-slate-400">
            {{ t("cabinet.admin.payroll.noPeriods") }}
          </p>
        </section>

        <section class="cabinet-card space-y-4">
          <h2 class="text-lg font-semibold text-slate-900 dark:text-white">
            {{ t("cabinet.admin.payroll.accrualsTitle") }}
          </h2>
          <div v-if="accruals.length > 0" class="overflow-x-auto">
            <table class="min-w-full divide-y divide-slate-200 text-left text-sm dark:divide-slate-800">
              <thead class="text-xs uppercase text-slate-500 dark:text-slate-400">
                <tr>
                  <th class="py-2 pr-4">{{ t("cabinet.admin.payroll.recipient") }}</th>
                  <th class="py-2 pr-4">{{ t("cabinet.admin.payroll.source") }}</th>
                  <th class="py-2 pr-4">{{ t("cabinet.admin.payroll.amount") }}</th>
                  <th class="py-2">{{ t("cabinet.common.status") }}</th>
                </tr>
              </thead>
              <tbody class="divide-y divide-slate-100 dark:divide-slate-800">
                <tr v-for="accrual in accruals" :key="accrual.id">
                  <td class="py-2 pr-4 font-mono text-xs text-slate-600 dark:text-slate-300">
                    {{ accrual.recipient_id.slice(0, 8) }}
                  </td>
                  <td class="py-2 pr-4 text-slate-600 dark:text-slate-300">{{ accrual.source_type }}</td>
                  <td class="py-2 pr-4 font-medium text-slate-900 dark:text-white">
                    {{ formatMoney(accrual.amount_minor, accrual.currency, ui.locale) }}
                  </td>
                  <td class="py-2 text-slate-600 dark:text-slate-300">
                    {{ t(`cabinet.accrualStatus.${accrual.status}`) }}
                  </td>
                </tr>
              </tbody>
            </table>
          </div>
          <p v-else class="text-sm text-slate-500 dark:text-slate-400">
            {{ t("cabinet.admin.payroll.noAccruals") }}
          </p>
        </section>
      </div>
    </DataState>
  </section>
</template>
