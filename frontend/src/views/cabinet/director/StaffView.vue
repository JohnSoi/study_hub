<!--
  Кабинет директора: сотрудники филиала, создание и активация.
-->
<script setup lang="ts">
import { onMounted, ref, type Ref } from "vue";
import { useI18n } from "vue-i18n";

import { createAdminUser, fetchAdminUsers, fetchBranches, updateAdminUser } from "../../../api/admin";
import type { AdminUser, Branch, StaffAccessLevel } from "../../../api/cabinetTypes";
import { resolveErrorKey } from "../../../api/errors";
import type { UserRole } from "../../../api/types";
import DataState from "../../../components/DataState.vue";

const CREATABLE_ROLES: readonly UserRole[] = ["director", "academic_head", "teacher", "manager"];

const { t } = useI18n();
const staff: Ref<AdminUser[]> = ref<AdminUser[]>([]);
const branches: Ref<Branch[]> = ref<Branch[]>([]);
const loading: Ref<boolean> = ref<boolean>(true);
const errorKey: Ref<string | null> = ref<string | null>(null);
const actionErrorKey: Ref<string | null> = ref<string | null>(null);
const successKey: Ref<string | null> = ref<string | null>(null);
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
 * Загружает сотрудников видимых филиалов и справочник филиалов.
 *
 * @returns Промис, завершающийся после загрузки или ошибки.
 * @throws Не выбрасывает исключений: ошибки преобразуются в ключ i18n.
 * @remarks Директор видит только сотрудников своих филиалов.
 * @example
 * await loadStaff();
 */
async function loadStaff(): Promise<void> {
  loading.value = true;
  errorKey.value = null;

  try {
    const [usersPage, branchList] = await Promise.all([fetchAdminUsers({ page_size: 100 }), fetchBranches()]);
    staff.value = usersPage.items;
    branches.value = branchList;

    if (formBranchId.value.length === 0 && branchList.length > 0) {
      formBranchId.value = branchList[0].id;
    }
  } catch (error) {
    errorKey.value = resolveErrorKey(error);
  } finally {
    loading.value = false;
  }
}

/**
 * Создаёт сотрудника в выбранном филиале.
 *
 * @returns Промис, завершающийся после создания или ошибки.
 * @throws Не выбрасывает исключений: ошибки формы показываются сообщением.
 * @remarks Доступные роли ограничены набором директора.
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
    formIsRemote.value = false;
    await loadStaff();
  } catch (error) {
    actionErrorKey.value = resolveErrorKey(error);
  } finally {
    creating.value = false;
  }
}

/**
 * Меняет активность сотрудника.
 *
 * @param member - Сотрудник из списка.
 * @returns Промис, завершающийся после обновления или ошибки.
 * @throws Не выбрасывает исключений: ошибки показываются сообщением.
 * @remarks Деактивация отзывает сессии сотрудника.
 * @example
 * await toggleActive(member);
 */
async function toggleActive(member: AdminUser): Promise<void> {
  actionErrorKey.value = null;
  successKey.value = null;

  try {
    await updateAdminUser(member.id, { is_active: !member.is_active });
    successKey.value = "cabinet.common.updated";
    await loadStaff();
  } catch (error) {
    actionErrorKey.value = resolveErrorKey(error);
  }
}

onMounted(() => {
  void loadStaff();
});
</script>

<template>
  <section class="space-y-5">
    <header class="flex flex-wrap items-start justify-between gap-3">
      <div>
        <h1 class="text-2xl font-bold tracking-tight text-slate-900 dark:text-white">
          {{ t("cabinet.director.staff.title") }}
        </h1>
        <p class="mt-1 text-sm text-slate-600 dark:text-slate-300">
          {{ t("cabinet.director.staff.subtitle") }}
        </p>
      </div>
      <button type="button" class="cabinet-btn-primary" @click="showCreate = !showCreate">
        {{ showCreate ? t("cabinet.common.cancel") : t("cabinet.director.staff.create") }}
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

    <form v-if="showCreate" class="grid gap-4 cabinet-card sm:grid-cols-2" novalidate @submit.prevent="submitCreate">
      <div class="space-y-1">
        <label for="staff-email" class="cabinet-label">{{ t("cabinet.admin.users.email") }}</label>
        <input id="staff-email" v-model="formEmail" type="email" class="cabinet-input" />
      </div>
      <div class="space-y-1">
        <label for="staff-name" class="cabinet-label">{{ t("cabinet.admin.users.fullName") }}</label>
        <input id="staff-name" v-model="formFullName" type="text" class="cabinet-input" />
      </div>
      <div class="space-y-1">
        <label for="staff-password" class="cabinet-label">{{ t("cabinet.admin.users.password") }}</label>
        <input id="staff-password" v-model="formPassword" type="password" class="cabinet-input" />
        <p class="text-xs text-slate-500 dark:text-slate-400">{{ t("auth.passwordHint") }}</p>
      </div>
      <div class="space-y-1">
        <label for="staff-role" class="cabinet-label">{{ t("cabinet.admin.users.role") }}</label>
        <select id="staff-role" v-model="formRole" class="cabinet-input">
          <option v-for="role in CREATABLE_ROLES" :key="role" :value="role">{{ t(`roles.${role}`) }}</option>
        </select>
      </div>
      <div class="space-y-1">
        <label for="staff-branch" class="cabinet-label">{{ t("cabinet.admin.users.branch") }}</label>
        <select id="staff-branch" v-model="formBranchId" class="cabinet-input">
          <option v-for="branch in branches" :key="branch.id" :value="branch.id">{{ branch.name }}</option>
        </select>
      </div>
      <div class="space-y-1">
        <label for="staff-access" class="cabinet-label">{{ t("cabinet.admin.users.accessLevel") }}</label>
        <select id="staff-access" v-model="formAccessLevel" class="cabinet-input">
          <option value="manage">{{ t("cabinet.common.manage") }}</option>
          <option value="view">{{ t("cabinet.common.view") }}</option>
        </select>
      </div>
      <label class="flex items-center gap-2 text-sm text-slate-700 sm:col-span-2 dark:text-slate-200">
        <input v-model="formIsRemote" type="checkbox" class="h-4 w-4 rounded border-slate-300" />
        {{ t("cabinet.admin.users.remote") }}
      </label>
      <div class="sm:col-span-2">
        <button type="submit" :disabled="creating" class="cabinet-btn-primary">
          {{ creating ? t("cabinet.common.saving") : t("cabinet.common.create") }}
        </button>
      </div>
    </form>

    <DataState
      :loading="loading"
      :error-key="errorKey"
      :empty="staff.length === 0"
      empty-key="cabinet.director.staff.empty"
      @retry="loadStaff"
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
            <tr v-for="member in staff" :key="member.id">
              <td class="px-4 py-3 font-medium text-slate-900 dark:text-white">{{ member.full_name }}</td>
              <td class="px-4 py-3 text-slate-600 dark:text-slate-300">{{ member.email }}</td>
              <td class="px-4 py-3 text-slate-600 dark:text-slate-300">{{ t(`roles.${member.role}`) }}</td>
              <td class="px-4 py-3 text-slate-600 dark:text-slate-300">
                {{ member.is_active ? t("cabinet.common.active") : t("cabinet.common.inactive") }}
              </td>
              <td class="px-4 py-3">
                <button type="button" class="cabinet-btn-secondary px-3 py-1.5 text-xs" @click="toggleActive(member)">
                  {{ member.is_active ? t("cabinet.common.deactivate") : t("cabinet.common.activate") }}
                </button>
              </td>
            </tr>
          </tbody>
        </table>
      </div>
    </DataState>
  </section>
</template>
