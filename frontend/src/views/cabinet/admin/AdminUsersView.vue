<!--
  Кабинет администратора: список, создание и активация пользователей.
-->
<script setup lang="ts">
import { onMounted, ref, type Ref } from "vue";
import { useI18n } from "vue-i18n";

import { createAdminUser, fetchAdminUsers, fetchBranches, updateAdminUser } from "../../../api/admin";
import type { AdminUser, Branch, StaffAccessLevel } from "../../../api/cabinetTypes";
import { resolveErrorKey } from "../../../api/errors";
import type { UserRole } from "../../../api/types";
import DataState from "../../../components/DataState.vue";

const ROLES: readonly UserRole[] = [
  "admin",
  "director",
  "academic_head",
  "teacher",
  "manager",
  "student",
  "parent",
];

const { t } = useI18n();
const users: Ref<AdminUser[]> = ref<AdminUser[]>([]);
const branches: Ref<Branch[]> = ref<Branch[]>([]);
const loading: Ref<boolean> = ref<boolean>(true);
const errorKey: Ref<string | null> = ref<string | null>(null);
const actionErrorKey: Ref<string | null> = ref<string | null>(null);
const successKey: Ref<string | null> = ref<string | null>(null);
const search: Ref<string> = ref<string>("");
const showCreate: Ref<boolean> = ref<boolean>(false);
const creating: Ref<boolean> = ref<boolean>(false);
const formEmail: Ref<string> = ref<string>("");
const formPassword: Ref<string> = ref<string>("");
const formFullName: Ref<string> = ref<string>("");
const formRole: Ref<UserRole> = ref<UserRole>("teacher");
const formBranchId: Ref<string> = ref<string>("");
const formAccessLevel: Ref<StaffAccessLevel> = ref<StaffAccessLevel>("manage");
const formIsRemote: Ref<boolean> = ref<boolean>(false);

/**
 * Загружает пользователей и список филиалов для формы.
 *
 * @returns Промис, завершающийся после загрузки или ошибки.
 * @throws Не выбрасывает исключений: ошибки преобразуются в ключ i18n.
 * @remarks Поиск передаётся параметром `search` в `/admin/users`.
 * @example
 * await loadUsers();
 */
async function loadUsers(): Promise<void> {
  loading.value = true;
  errorKey.value = null;

  try {
    const params: { search?: string; page_size: number } = { page_size: 100 };

    if (search.value.trim().length > 0) {
      params.search = search.value.trim();
    }

    const [page, branchList] = await Promise.all([fetchAdminUsers(params), fetchBranches()]);
    users.value = page.items;
    branches.value = branchList;
  } catch (error) {
    errorKey.value = resolveErrorKey(error);
  } finally {
    loading.value = false;
  }
}

/**
 * Создаёт нового пользователя из формы администратора.
 *
 * @returns Промис, завершающийся после создания или ошибки.
 * @throws Не выбрасывает исключений: ошибка показывается сообщением формы.
 * @remarks Пустой филиал не отправляется; пароль проверяется backend.
 * @example
 * await submitCreate();
 */
async function submitCreate(): Promise<void> {
  creating.value = true;
  actionErrorKey.value = null;
  successKey.value = null;

  try {
    await createAdminUser({
      email: formEmail.value.trim(),
      password: formPassword.value,
      full_name: formFullName.value.trim(),
      role: formRole.value,
      branch_id: formBranchId.value.length > 0 ? formBranchId.value : null,
      access_level: formAccessLevel.value,
      is_remote: formIsRemote.value,
    });
    successKey.value = "cabinet.common.created";
    showCreate.value = false;
    formEmail.value = "";
    formPassword.value = "";
    formFullName.value = "";
    formBranchId.value = "";
    formIsRemote.value = false;
    await loadUsers();
  } catch (error) {
    actionErrorKey.value = resolveErrorKey(error);
  } finally {
    creating.value = false;
  }
}

/**
 * Меняет активность выбранного пользователя.
 *
 * @param user - Пользователь из таблицы.
 * @returns Промис, завершающийся после обновления или ошибки.
 * @throws Не выбрасывает исключений: ошибка показывается сообщением.
 * @remarks Деактивация отзывает refresh-сессии пользователя на backend.
 * @example
 * await toggleActive(user);
 */
async function toggleActive(user: AdminUser): Promise<void> {
  actionErrorKey.value = null;
  successKey.value = null;

  try {
    await updateAdminUser(user.id, { is_active: !user.is_active });
    successKey.value = "cabinet.common.updated";
    await loadUsers();
  } catch (error) {
    actionErrorKey.value = resolveErrorKey(error);
  }
}

onMounted(() => {
  void loadUsers();
});
</script>

<template>
  <section class="space-y-5">
    <header class="flex flex-wrap items-start justify-between gap-3">
      <div>
        <h1 class="text-2xl font-bold tracking-tight text-slate-900 dark:text-white">
          {{ t("cabinet.admin.users.title") }}
        </h1>
        <p class="mt-1 text-sm text-slate-600 dark:text-slate-300">{{ t("cabinet.admin.users.subtitle") }}</p>
      </div>
      <button
        type="button"
        class="cursor-pointer rounded-xl bg-indigo-600 px-4 py-2 text-sm font-semibold text-white transition hover:bg-indigo-500"
        @click="showCreate = !showCreate"
      >
        {{ showCreate ? t("cabinet.common.cancel") : t("cabinet.admin.users.create") }}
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
      class="grid gap-4 rounded-2xl border border-slate-200 bg-white p-5 shadow-sm sm:grid-cols-2 dark:border-slate-800 dark:bg-slate-900"
      novalidate
      @submit.prevent="submitCreate"
    >
      <div class="space-y-1">
        <label for="user-email" class="text-sm font-medium text-slate-700 dark:text-slate-200">
          {{ t("cabinet.admin.users.email") }}
        </label>
        <input id="user-email" v-model="formEmail" type="email" class="cabinet-input" />
      </div>
      <div class="space-y-1">
        <label for="user-full-name" class="text-sm font-medium text-slate-700 dark:text-slate-200">
          {{ t("cabinet.admin.users.fullName") }}
        </label>
        <input id="user-full-name" v-model="formFullName" type="text" class="cabinet-input" />
      </div>
      <div class="space-y-1">
        <label for="user-password" class="text-sm font-medium text-slate-700 dark:text-slate-200">
          {{ t("cabinet.admin.users.password") }}
        </label>
        <input id="user-password" v-model="formPassword" type="password" class="cabinet-input" />
        <p class="text-xs text-slate-500 dark:text-slate-400">{{ t("auth.passwordHint") }}</p>
      </div>
      <div class="space-y-1">
        <label for="user-role" class="text-sm font-medium text-slate-700 dark:text-slate-200">
          {{ t("cabinet.admin.users.role") }}
        </label>
        <select id="user-role" v-model="formRole" class="cabinet-input">
          <option v-for="role in ROLES" :key="role" :value="role">{{ t(`roles.${role}`) }}</option>
        </select>
      </div>
      <div class="space-y-1">
        <label for="user-branch" class="text-sm font-medium text-slate-700 dark:text-slate-200">
          {{ t("cabinet.admin.users.branch") }}
        </label>
        <select id="user-branch" v-model="formBranchId" class="cabinet-input">
          <option value="">{{ t("cabinet.common.noBranch") }}</option>
          <option v-for="branch in branches" :key="branch.id" :value="branch.id">{{ branch.name }}</option>
        </select>
      </div>
      <div class="space-y-1">
        <label for="user-access" class="text-sm font-medium text-slate-700 dark:text-slate-200">
          {{ t("cabinet.admin.users.accessLevel") }}
        </label>
        <select id="user-access" v-model="formAccessLevel" class="cabinet-input">
          <option value="manage">{{ t("cabinet.common.manage") }}</option>
          <option value="view">{{ t("cabinet.common.view") }}</option>
        </select>
      </div>
      <label class="flex items-center gap-2 text-sm text-slate-700 sm:col-span-2 dark:text-slate-200">
        <input v-model="formIsRemote" type="checkbox" class="h-4 w-4 rounded border-slate-300" />
        {{ t("cabinet.admin.users.remote") }}
      </label>
      <div class="sm:col-span-2">
        <button
          type="submit"
          :disabled="creating"
          class="cursor-pointer rounded-xl bg-indigo-600 px-4 py-2.5 text-sm font-semibold text-white transition hover:bg-indigo-500 disabled:opacity-60"
        >
          {{ creating ? t("cabinet.common.saving") : t("cabinet.common.create") }}
        </button>
      </div>
    </form>

    <div class="flex flex-wrap items-end gap-2">
      <div class="min-w-[220px] flex-1 space-y-1">
        <label for="users-search" class="text-xs font-medium text-slate-500 dark:text-slate-400">
          {{ t("cabinet.common.search") }}
        </label>
        <input
          id="users-search"
          v-model="search"
          type="search"
          class="cabinet-input"
          :placeholder="t('cabinet.common.searchPlaceholder')"
          @keyup.enter="loadUsers"
        />
      </div>
      <button
        type="button"
        class="cursor-pointer rounded-xl border border-slate-300 px-4 py-2.5 text-sm font-semibold text-slate-700 transition hover:bg-slate-100 dark:border-slate-700 dark:text-slate-200 dark:hover:bg-slate-800"
        @click="loadUsers"
      >
        {{ t("cabinet.common.searchAction") }}
      </button>
    </div>

    <DataState
      :loading="loading"
      :error-key="errorKey"
      :empty="users.length === 0"
      empty-key="cabinet.admin.users.empty"
      @retry="loadUsers"
    >
      <div class="overflow-x-auto rounded-2xl border border-slate-200 bg-white shadow-sm dark:border-slate-800 dark:bg-slate-900">
        <table class="min-w-full divide-y divide-slate-200 text-left text-sm dark:divide-slate-800">
          <thead class="bg-slate-50 text-xs uppercase tracking-wide text-slate-500 dark:bg-slate-800/60 dark:text-slate-400">
            <tr>
              <th class="px-4 py-3">{{ t("cabinet.admin.users.fullName") }}</th>
              <th class="px-4 py-3">{{ t("cabinet.admin.users.email") }}</th>
              <th class="px-4 py-3">{{ t("cabinet.admin.users.role") }}</th>
              <th class="px-4 py-3">{{ t("cabinet.common.status") }}</th>
              <th class="px-4 py-3">{{ t("cabinet.common.actions") }}</th>
            </tr>
          </thead>
          <tbody class="divide-y divide-slate-100 dark:divide-slate-800">
            <tr v-for="user in users" :key="user.id">
              <td class="px-4 py-3 font-medium text-slate-900 dark:text-white">{{ user.full_name }}</td>
              <td class="px-4 py-3 text-slate-600 dark:text-slate-300">{{ user.email }}</td>
              <td class="px-4 py-3 text-slate-600 dark:text-slate-300">{{ t(`roles.${user.role}`) }}</td>
              <td class="px-4 py-3">
                <span
                  class="rounded-full px-2.5 py-1 text-xs font-semibold"
                  :class="
                    user.is_active
                      ? 'bg-emerald-100 text-emerald-700 dark:bg-emerald-900/40 dark:text-emerald-200'
                      : 'bg-slate-200 text-slate-600 dark:bg-slate-700 dark:text-slate-300'
                  "
                >
                  {{ user.is_active ? t("cabinet.common.active") : t("cabinet.common.inactive") }}
                </span>
              </td>
              <td class="px-4 py-3">
                <button
                  type="button"
                  class="cursor-pointer rounded-lg border border-slate-300 px-3 py-1.5 text-xs font-semibold text-slate-700 transition hover:bg-slate-100 dark:border-slate-700 dark:text-slate-200 dark:hover:bg-slate-800"
                  @click="toggleActive(user)"
                >
                  {{ user.is_active ? t("cabinet.common.deactivate") : t("cabinet.common.activate") }}
                </button>
              </td>
            </tr>
          </tbody>
        </table>
      </div>
    </DataState>
  </section>
</template>
