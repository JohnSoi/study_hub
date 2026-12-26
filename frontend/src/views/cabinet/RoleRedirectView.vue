<!--
  Перенаправление пользователя с /cabinet в стартовый раздел его роли.
-->
<script setup lang="ts">
import { onMounted } from "vue";
import { useI18n } from "vue-i18n";
import { useRouter } from "vue-router";

import type { UserRole } from "../../api/types";
import { useAuthStore } from "../../stores/auth";

const ROLE_HOME: Record<UserRole, string> = {
  admin: "admin-users",
  director: "director-staff",
  academic_head: "head-groups",
  teacher: "teacher-lessons",
  manager: "manager-leads",
  student: "student-schedule",
  parent: "parent-wards",
};

const { t } = useI18n();
const router = useRouter();
const auth = useAuthStore();

/**
 * Переходит в домашний раздел роли пользователя.
 *
 * @returns Промис, завершающийся после перехода.
 * @throws Не выбрасывает исключений.
 * @remarks Если профиль ещё не загружен, возвращает на главную страницу.
 * @example
 * await redirectToRoleHome();
 */
async function redirectToRoleHome(): Promise<void> {
  const role: UserRole | undefined = auth.user?.role;

  if (role === undefined) {
    await router.replace({ name: "home" });
    return;
  }

  await router.replace({ name: ROLE_HOME[role] });
}

onMounted(() => {
  void redirectToRoleHome();
});
</script>

<template>
  <p class="text-sm text-slate-500 dark:text-slate-400">{{ t("common.loading") }}</p>
</template>
