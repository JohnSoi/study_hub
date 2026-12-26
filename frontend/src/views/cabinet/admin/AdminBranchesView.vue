<!--
  Кабинет администратора: филиалы, создание, закрытие и повторное открытие.
-->
<script setup lang="ts">
import { onMounted, ref, type Ref } from "vue";
import { useI18n } from "vue-i18n";

import { closeBranch, createBranch, fetchBranches, reopenBranch } from "../../../api/admin";
import type { Branch } from "../../../api/cabinetTypes";
import { resolveErrorKey } from "../../../api/errors";
import DataState from "../../../components/DataState.vue";
import { formatDateTime } from "../../../utils/format";
import { useUiStore } from "../../../stores/ui";

const { t } = useI18n();
const ui = useUiStore();
const branches: Ref<Branch[]> = ref<Branch[]>([]);
const loading: Ref<boolean> = ref<boolean>(true);
const errorKey: Ref<string | null> = ref<string | null>(null);
const actionErrorKey: Ref<string | null> = ref<string | null>(null);
const successKey: Ref<string | null> = ref<string | null>(null);
const showCreate: Ref<boolean> = ref<boolean>(false);
const creating: Ref<boolean> = ref<boolean>(false);
const formName: Ref<string> = ref<string>("");
const formCity: Ref<string> = ref<string>("");
const formAddress: Ref<string> = ref<string>("");
const formPhone: Ref<string> = ref<string>("");
const formEmail: Ref<string> = ref<string>("");
const formTimezone: Ref<string> = ref<string>("UTC");
const formCurrency: Ref<string> = ref<string>("RUB");
const formIsOnline: Ref<boolean> = ref<boolean>(false);
const formIsPublic: Ref<boolean> = ref<boolean>(true);
const closeBranchId: Ref<string> = ref<string>("");
const closeAtLocal: Ref<string> = ref<string>("");

/**
 * Загружает филиалы, доступные администратору.
 *
 * @returns Промис, завершающийся после загрузки или ошибки.
 * @throws Не выбрасывает исключений: ошибки преобразуются в ключ i18n.
 * @remarks Использует `/branches`; администратор видит все филиалы.
 * @example
 * await loadBranches();
 */
async function loadBranches(): Promise<void> {
  loading.value = true;
  errorKey.value = null;

  try {
    branches.value = await fetchBranches();

    if (closeBranchId.value.length === 0 && branches.value.length > 0) {
      const open: Branch | undefined = branches.value.find((branch: Branch) => !branch.is_closed);
      closeBranchId.value = open?.id ?? branches.value[0].id;
    }
  } catch (error) {
    errorKey.value = resolveErrorKey(error);
  } finally {
    loading.value = false;
  }
}

/**
 * Создаёт новый филиал из формы.
 *
 * @returns Промис, завершающийся после создания или ошибки.
 * @throws Не выбрасывает исключений: ошибки показываются сообщением.
 * @remarks Обязательные поля — название, часовой пояс и валюта.
 * @example
 * await submitCreate();
 */
async function submitCreate(): Promise<void> {
  creating.value = true;
  actionErrorKey.value = null;
  successKey.value = null;

  try {
    await createBranch({
      name: formName.value.trim(),
      city: formCity.value.trim() || null,
      address: formAddress.value.trim() || null,
      phone: formPhone.value.trim() || null,
      email: formEmail.value.trim() || null,
      timezone: formTimezone.value.trim(),
      currency: formCurrency.value.trim().toUpperCase(),
      is_online: formIsOnline.value,
      is_public: formIsPublic.value,
    });
    successKey.value = "cabinet.common.created";
    showCreate.value = false;
    formName.value = "";
    formCity.value = "";
    formAddress.value = "";
    formPhone.value = "";
    formEmail.value = "";
    formIsOnline.value = false;
    formIsPublic.value = true;
    await loadBranches();
  } catch (error) {
    actionErrorKey.value = resolveErrorKey(error);
  } finally {
    creating.value = false;
  }
}

/**
 * Закрывает выбранный филиал на указанную дату.
 *
 * @returns Промис, завершающийся после запроса или ошибки.
 * @throws Не выбрасывает исключений: ошибки показываются сообщением.
 * @remarks При активных группах или преподавателях backend вернёт `409`.
 * @example
 * await submitClose();
 */
async function submitClose(): Promise<void> {
  actionErrorKey.value = null;
  successKey.value = null;

  if (closeBranchId.value.length === 0 || closeAtLocal.value.length === 0) {
    actionErrorKey.value = "errors.validation_error";
    return;
  }

  try {
    await closeBranch(closeBranchId.value, new Date(closeAtLocal.value).toISOString());
    successKey.value = "cabinet.common.updated";
    closeAtLocal.value = "";
    await loadBranches();
  } catch (error) {
    actionErrorKey.value = resolveErrorKey(error);
  }
}

/**
 * Повторно открывает филиал.
 *
 * @param branchId - UUID филиала.
 * @returns Промис, завершающийся после обновления или ошибки.
 * @throws Не выбрасывает исключений: ошибки показываются сообщением.
 * @remarks Сбрасывает `closes_at` на backend.
 * @example
 * await reopen(branch.id);
 */
async function reopen(branchId: string): Promise<void> {
  actionErrorKey.value = null;
  successKey.value = null;

  try {
    await reopenBranch(branchId);
    successKey.value = "cabinet.common.updated";
    await loadBranches();
  } catch (error) {
    actionErrorKey.value = resolveErrorKey(error);
  }
}

onMounted(() => {
  void loadBranches();
});
</script>

<template>
  <section class="space-y-5">
    <header class="flex flex-wrap items-start justify-between gap-3">
      <div>
        <h1 class="text-2xl font-bold tracking-tight text-slate-900 dark:text-white">
          {{ t("cabinet.admin.branches.title") }}
        </h1>
        <p class="mt-1 text-sm text-slate-600 dark:text-slate-300">
          {{ t("cabinet.admin.branches.subtitle") }}
        </p>
      </div>
      <button
        type="button"
        class="cursor-pointer rounded-xl bg-indigo-600 px-4 py-2 text-sm font-semibold text-white transition hover:bg-indigo-500"
        @click="showCreate = !showCreate"
      >
        {{ showCreate ? t("cabinet.common.cancel") : t("cabinet.admin.branches.create") }}
      </button>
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

    <form
      v-if="showCreate"
      class="grid gap-4 cabinet-card sm:grid-cols-2"
      novalidate
      @submit.prevent="submitCreate"
    >
      <div class="space-y-1">
        <label for="branch-name" class="cabinet-label">{{ t("cabinet.admin.branches.name") }}</label>
        <input id="branch-name" v-model="formName" type="text" class="cabinet-input" />
      </div>
      <div class="space-y-1">
        <label for="branch-city" class="cabinet-label">{{ t("cabinet.admin.branches.city") }}</label>
        <input id="branch-city" v-model="formCity" type="text" class="cabinet-input" />
      </div>
      <div class="space-y-1">
        <label for="branch-address" class="cabinet-label">{{ t("cabinet.admin.branches.address") }}</label>
        <input id="branch-address" v-model="formAddress" type="text" class="cabinet-input" />
      </div>
      <div class="space-y-1">
        <label for="branch-phone" class="cabinet-label">{{ t("cabinet.admin.branches.phone") }}</label>
        <input id="branch-phone" v-model="formPhone" type="text" class="cabinet-input" />
      </div>
      <div class="space-y-1">
        <label for="branch-email" class="cabinet-label">{{ t("cabinet.admin.branches.email") }}</label>
        <input id="branch-email" v-model="formEmail" type="email" class="cabinet-input" />
      </div>
      <div class="space-y-1">
        <label for="branch-tz" class="cabinet-label">{{ t("cabinet.admin.branches.timezone") }}</label>
        <input id="branch-tz" v-model="formTimezone" type="text" class="cabinet-input" />
      </div>
      <div class="space-y-1">
        <label for="branch-currency" class="cabinet-label">{{ t("cabinet.admin.branches.currency") }}</label>
        <input id="branch-currency" v-model="formCurrency" type="text" maxlength="3" class="cabinet-input" />
      </div>
      <div class="flex flex-wrap items-center gap-5 pt-1 sm:col-span-2">
        <label class="flex items-center gap-2 text-sm text-slate-700 dark:text-slate-200">
          <input v-model="formIsOnline" type="checkbox" class="h-4 w-4 rounded border-slate-300" />
          {{ t("cabinet.admin.branches.isOnline") }}
        </label>
        <label class="flex items-center gap-2 text-sm text-slate-700 dark:text-slate-200">
          <input v-model="formIsPublic" type="checkbox" class="h-4 w-4 rounded border-slate-300" />
          {{ t("cabinet.admin.branches.isPublic") }}
        </label>
      </div>
      <div class="sm:col-span-2">
        <button type="submit" :disabled="creating" class="cabinet-btn-primary">
          {{ creating ? t("cabinet.common.saving") : t("cabinet.common.create") }}
        </button>
      </div>
    </form>

    <form
      class="grid gap-3 cabinet-card sm:grid-cols-3 sm:items-end"
      novalidate
      @submit.prevent="submitClose"
    >
      <div class="space-y-1">
        <label for="close-branch" class="cabinet-label">{{ t("cabinet.admin.branches.closeTarget") }}</label>
        <select id="close-branch" v-model="closeBranchId" class="cabinet-input">
          <option v-for="branch in branches" :key="branch.id" :value="branch.id">
            {{ branch.name }}
          </option>
        </select>
      </div>
      <div class="space-y-1">
        <label for="close-at" class="cabinet-label">{{ t("cabinet.admin.branches.closeAt") }}</label>
        <input id="close-at" v-model="closeAtLocal" type="datetime-local" class="cabinet-input" />
      </div>
      <button type="submit" class="cabinet-btn-secondary justify-center">
        {{ t("cabinet.admin.branches.closeAction") }}
      </button>
    </form>

    <DataState
      :loading="loading"
      :error-key="errorKey"
      :empty="branches.length === 0"
      empty-key="cabinet.admin.branches.empty"
      @retry="loadBranches"
    >
      <div class="grid gap-4 md:grid-cols-2">
        <article v-for="branch in branches" :key="branch.id" class="cabinet-card space-y-2">
          <div class="flex flex-wrap items-start justify-between gap-2">
            <div>
              <h2 class="text-lg font-semibold text-slate-900 dark:text-white">{{ branch.name }}</h2>
              <p class="text-xs text-slate-500 dark:text-slate-400">
                {{ branch.city ?? t("branches.addressMissing") }} · {{ branch.timezone }} · {{ branch.currency }}
              </p>
            </div>
            <span
              class="rounded-full px-2.5 py-1 text-xs font-semibold"
              :class="
                branch.is_closed
                  ? 'bg-rose-100 text-rose-700 dark:bg-rose-900/40 dark:text-rose-200'
                  : 'bg-emerald-100 text-emerald-700 dark:bg-emerald-900/40 dark:text-emerald-200'
              "
            >
              {{ branch.is_closed ? t("cabinet.common.closed") : t("cabinet.common.open") }}
            </span>
          </div>
          <p v-if="branch.address" class="text-sm text-slate-600 dark:text-slate-300">{{ branch.address }}</p>
          <p v-if="branch.closes_at" class="text-xs text-slate-500 dark:text-slate-400">
            {{ t("cabinet.admin.branches.closesAtValue", { date: formatDateTime(branch.closes_at, ui.locale) }) }}
          </p>
          <div class="flex flex-wrap gap-2 pt-2">
            <span
              class="rounded-full px-2.5 py-1 text-xs font-semibold"
              :class="
                branch.is_online
                  ? 'bg-sky-100 text-sky-700 dark:bg-sky-500/20 dark:text-sky-200'
                  : 'bg-slate-100 text-slate-600 dark:bg-slate-800 dark:text-slate-300'
              "
            >
              {{ branch.is_online ? t("branches.online") : t("branches.offline") }}
            </span>
            <span
              v-if="branch.is_public"
              class="rounded-full bg-indigo-100 px-2.5 py-1 text-xs font-semibold text-indigo-700 dark:bg-indigo-500/20 dark:text-indigo-200"
            >
              {{ t("cabinet.admin.branches.publicBadge") }}
            </span>
            <button
              v-if="branch.is_closed"
              type="button"
              class="ml-auto cursor-pointer rounded-lg border border-slate-300 px-3 py-1.5 text-xs font-semibold text-slate-700 transition hover:bg-slate-100 dark:border-slate-700 dark:text-slate-200 dark:hover:bg-slate-800"
              @click="reopen(branch.id)"
            >
              {{ t("cabinet.admin.branches.reopen") }}
            </button>
          </div>
        </article>
      </div>
    </DataState>
  </section>
</template>
