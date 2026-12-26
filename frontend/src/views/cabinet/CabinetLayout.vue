<!--
  Адаптивная оболочка кабинета роли: боковое меню на десктопе и вкладки на мобильных.
-->
<script setup lang="ts">
import { computed, type ComputedRef } from "vue";
import { useI18n } from "vue-i18n";
import { RouterLink, RouterView } from "vue-router";

import type { UserRole } from "../../api/types";
import { useAuthStore } from "../../stores/auth";

interface CabinetNavItem {
  name: string;
  labelKey: string;
}

const ROLE_NAV: Record<UserRole, readonly CabinetNavItem[]> = {
  admin: [
    { name: "admin-users", labelKey: "cabinet.nav.users" },
    { name: "admin-branches", labelKey: "cabinet.nav.branches" },
    { name: "admin-payroll", labelKey: "cabinet.nav.payroll" },
    { name: "admin-finance", labelKey: "cabinet.nav.finance" },
    { name: "admin-moderation", labelKey: "cabinet.nav.moderation" },
    { name: "admin-analytics", labelKey: "cabinet.nav.analytics" },
  ],
  director: [
    { name: "director-staff", labelKey: "cabinet.nav.staff" },
    { name: "director-groups", labelKey: "cabinet.nav.groups" },
    { name: "director-finance", labelKey: "cabinet.nav.finance" },
  ],
  academic_head: [
    { name: "head-groups", labelKey: "cabinet.nav.lessons" },
    { name: "head-makeups", labelKey: "cabinet.nav.makeups" },
    { name: "head-teachers", labelKey: "cabinet.nav.teachers" },
  ],
  teacher: [
    { name: "teacher-lessons", labelKey: "cabinet.nav.lessons" },
    { name: "teacher-assignments", labelKey: "cabinet.nav.assignments" },
    { name: "teacher-quizzes", labelKey: "cabinet.nav.quizzes" },
    { name: "teacher-profile", labelKey: "cabinet.nav.profile" },
    { name: "teacher-analytics", labelKey: "cabinet.nav.analytics" },
  ],
  manager: [
    { name: "manager-leads", labelKey: "cabinet.nav.leads" },
    { name: "manager-moderation", labelKey: "cabinet.nav.moderation" },
    { name: "manager-accruals", labelKey: "cabinet.nav.accruals" },
  ],
  student: [
    { name: "student-schedule", labelKey: "cabinet.nav.schedule" },
    { name: "student-learning", labelKey: "cabinet.nav.learning" },
    { name: "student-finance", labelKey: "cabinet.nav.finance" },
    { name: "student-reviews", labelKey: "cabinet.nav.reviews" },
  ],
  parent: [
    { name: "parent-wards", labelKey: "cabinet.nav.wards" },
    { name: "parent-schedule", labelKey: "cabinet.nav.schedule" },
    { name: "parent-finance", labelKey: "cabinet.nav.finance" },
  ],
};

const { t } = useI18n();
const auth = useAuthStore();
const navItems: ComputedRef<readonly CabinetNavItem[]> = computed<readonly CabinetNavItem[]>(() =>
  auth.user === null ? [] : ROLE_NAV[auth.user.role],
);

/**
 * Возвращает классы навигационной ссылки кабинета с учётом активного маршрута.
 *
 * @param isActive - Признак активного маршрута.
 * @returns Строка Tailwind-классов для ссылки или вкладки.
 * @throws Не выбрасывает исключений.
 * @remarks Используется и в боковом меню, и в мобильных вкладках.
 * @example
 * const classes = navItemClass(true);
 */
function navItemClass(isActive: boolean): string {
  const base: string =
    "block whitespace-nowrap rounded-xl px-3 py-2 text-sm font-medium transition focus:outline-none focus-visible:ring-2 focus-visible:ring-indigo-500";

  if (isActive) {
    return `${base} bg-indigo-600 text-white shadow-sm dark:bg-indigo-500`;
  }

  return `${base} text-slate-600 hover:bg-slate-100 hover:text-slate-900 dark:text-slate-300 dark:hover:bg-slate-800 dark:hover:text-white`;
}
</script>

<template>
  <section v-if="auth.user" class="space-y-6">
    <header
      class="flex flex-wrap items-center justify-between gap-3 rounded-2xl border border-slate-200 bg-white p-5 shadow-sm dark:border-slate-800 dark:bg-slate-900"
    >
      <div>
        <p class="text-sm font-semibold text-slate-900 dark:text-white">
          {{ t("cabinet.welcome", { name: auth.user.full_name }) }}
        </p>
        <p class="mt-0.5 text-xs font-medium text-indigo-600 dark:text-indigo-300">
          {{ t(`roles.${auth.user.role}`) }}
        </p>
      </div>
      <RouterLink
        :to="{ name: 'cabinet-profile' }"
        class="rounded-lg border border-slate-300 px-3 py-1.5 text-xs font-semibold text-slate-700 transition hover:bg-slate-100 dark:border-slate-700 dark:text-slate-200 dark:hover:bg-slate-800"
      >
        {{ t("nav.account") }}
      </RouterLink>
    </header>

    <div class="grid gap-6 lg:grid-cols-[220px_minmax(0,1fr)]">
      <aside class="hidden lg:block">
        <nav
          class="sticky top-24 space-y-1 rounded-2xl border border-slate-200 bg-white p-2 shadow-sm dark:border-slate-800 dark:bg-slate-900"
          :aria-label="t('cabinet.navigation')"
        >
          <RouterLink
            v-for="item in navItems"
            :key="item.name"
            :to="{ name: item.name }"
            custom
            v-slot="{ href, navigate, isActive }"
          >
            <a :href="href" :class="navItemClass(isActive)" @click="navigate">
              {{ t(item.labelKey) }}
            </a>
          </RouterLink>
        </nav>
      </aside>

      <div class="min-w-0 space-y-4">
        <nav
          class="flex gap-1 overflow-x-auto rounded-2xl border border-slate-200 bg-white p-1 shadow-sm lg:hidden dark:border-slate-800 dark:bg-slate-900"
          :aria-label="t('cabinet.navigation')"
        >
          <RouterLink
            v-for="item in navItems"
            :key="item.name"
            :to="{ name: item.name }"
            custom
            v-slot="{ href, navigate, isActive }"
          >
            <a :href="href" :class="navItemClass(isActive)" @click="navigate">
              {{ t(item.labelKey) }}
            </a>
          </RouterLink>
        </nav>

        <RouterView />
      </div>
    </div>
  </section>
  <p v-else class="text-sm text-slate-500 dark:text-slate-400">{{ t("common.loading") }}</p>
</template>
