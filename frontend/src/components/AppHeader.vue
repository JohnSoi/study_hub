/**
 * Верхняя навигационная панель StudyHub: разделы, язык, тема и аккаунт.
 */
<script setup lang="ts">
import { computed, onMounted, ref, type ComputedRef, type Ref } from "vue";
import { useI18n } from "vue-i18n";
import { RouterLink, useRouter } from "vue-router";

import { fetchPublicBranches, fetchPublicTeachers } from "../api/public";
import { useAuthStore } from "../stores/auth";

import LanguageSwitcher from "./LanguageSwitcher.vue";
import ThemeToggle from "./ThemeToggle.vue";

type NavRequirement = "teachers" | "branches";

interface NavItem {
  name: string;
  labelKey: string;
  requires?: NavRequirement;
}

const NAV_ITEMS: readonly NavItem[] = [
  { name: "home", labelKey: "nav.home" },
  { name: "courses", labelKey: "nav.courses" },
  { name: "upcoming-groups", labelKey: "nav.upcomingGroups" },
  { name: "teachers", labelKey: "nav.teachers", requires: "teachers" },
  { name: "branches", labelKey: "nav.branches", requires: "branches" },
  { name: "reviews", labelKey: "nav.reviews" },
  { name: "apply", labelKey: "nav.apply" },
];

const { t } = useI18n();
const router = useRouter();
const auth = useAuthStore();
const hasTeachers: Ref<boolean> = ref<boolean>(false);
const hasBranches: Ref<boolean> = ref<boolean>(false);

const visibleNavItems: ComputedRef<NavItem[]> = computed<NavItem[]>(() =>
  NAV_ITEMS.filter((item: NavItem) => {
    if (item.requires === "teachers") {
      return hasTeachers.value;
    }

    if (item.requires === "branches") {
      return hasBranches.value;
    }

    return true;
  }),
);

/**
 * Проверяет наличие публичных преподавателей и филиалов для показа пунктов меню.
 *
 * @returns Промис, завершающийся после попытки загрузки обоих публичных списков.
 * @throws Не выбрасывает исключений: при ошибке соответствующий пункт скрывается.
 * @remarks Запросы выполняются параллельно; пустой список или ошибка скрывают
 *          пункт навигации «Преподаватели» или «Филиалы».
 * @example
 * await loadNavigationAvailability();
 */
async function loadNavigationAvailability(): Promise<void> {
  const [branchesResult, teachersResult] = await Promise.allSettled([
    fetchPublicBranches(),
    fetchPublicTeachers(),
  ]);
  hasBranches.value = branchesResult.status === "fulfilled" && branchesResult.value.length > 0;
  hasTeachers.value = teachersResult.status === "fulfilled" && teachersResult.value.length > 0;
}

onMounted(() => {
  void loadNavigationAvailability();
});

/**
 * Завершает сессию пользователя и возвращает на главную страницу.
 *
 * @returns Промис, завершающийся после выхода и перехода.
 * @throws Не выбрасывает исключений.
 * @remarks Локальная сессия очищается даже при сетевой ошибке выхода.
 * @example
 * await handleLogout();
 */
async function handleLogout(): Promise<void> {
  await auth.logout();
  await router.push({ name: "home" });
}

/**
 * Возвращает классы навигационной ссылки с учётом активного состояния.
 *
 * @param isActive - Признак активного маршрута.
 * @returns Строка Tailwind-классов для ссылки.
 * @throws Не выбрасывает исключений.
 * @remarks Активная ссылка выделяется контрастным фоном в обеих темах.
 * @example
 * const classes = navLinkClass(true);
 */
function navLinkClass(isActive: boolean): string {
  const base: string =
    "rounded-full px-3 py-1.5 text-sm font-medium transition focus:outline-none focus-visible:ring-2 focus-visible:ring-indigo-500";

  if (isActive) {
    return `${base} bg-slate-900 text-white dark:bg-white dark:text-slate-900`;
  }

  return `${base} text-slate-600 hover:bg-slate-100 hover:text-slate-900 dark:text-slate-300 dark:hover:bg-slate-800 dark:hover:text-white`;
}
</script>

<template>
  <header
    class="sticky top-0 z-30 border-b border-slate-200/80 bg-white/85 backdrop-blur dark:border-slate-800/80 dark:bg-slate-950/85"
  >
    <div class="mx-auto flex max-w-6xl flex-wrap items-center gap-3 px-4 py-3 sm:px-6">
      <RouterLink
        :to="{ name: 'home' }"
        class="mr-2 text-lg font-bold tracking-tight text-slate-900 dark:text-white"
      >
        {{ t("app.title") }}
      </RouterLink>

      <nav class="flex flex-1 flex-wrap items-center gap-1" :aria-label="t('nav.mainNavigation')">
        <RouterLink
          v-for="item in visibleNavItems"
          :key="item.name"
          :to="{ name: item.name }"
          custom
          v-slot="{ href, navigate, isActive }"
        >
          <a :href="href" :class="navLinkClass(isActive)" @click="navigate">
            {{ t(item.labelKey) }}
          </a>
        </RouterLink>
      </nav>

      <div class="flex flex-wrap items-center gap-2">
        <LanguageSwitcher />
        <ThemeToggle />

        <template v-if="auth.isAuthenticated && auth.user">
          <RouterLink
            :to="{ name: 'account' }"
            class="rounded-full bg-indigo-600 px-3 py-1.5 text-xs font-semibold text-white transition hover:bg-indigo-500 focus:outline-none focus-visible:ring-2 focus-visible:ring-indigo-400"
          >
            {{ t("nav.account") }}
          </RouterLink>
          <RouterLink
            v-if="auth.user.role === 'admin'"
            :to="{ name: 'admin' }"
            class="rounded-full border border-slate-300 px-3 py-1.5 text-xs font-semibold text-slate-700 transition hover:bg-slate-100 dark:border-slate-700 dark:text-slate-200 dark:hover:bg-slate-800"
          >
            {{ t("nav.admin") }}
          </RouterLink>
          <span class="hidden text-xs text-slate-500 sm:inline dark:text-slate-400">
            {{ auth.user.full_name }}
          </span>
          <button
            type="button"
            class="rounded-full border border-slate-300 px-3 py-1.5 text-xs font-semibold text-slate-600 transition hover:bg-slate-100 focus:outline-none focus-visible:ring-2 focus-visible:ring-indigo-500 dark:border-slate-700 dark:text-slate-300 dark:hover:bg-slate-800"
            @click="handleLogout"
          >
            {{ t("nav.logout") }}
          </button>
        </template>
        <template v-else>
          <RouterLink
            :to="{ name: 'login' }"
            class="rounded-full border border-slate-300 px-3 py-1.5 text-xs font-semibold text-slate-700 transition hover:bg-slate-100 focus:outline-none focus-visible:ring-2 focus-visible:ring-indigo-500 dark:border-slate-700 dark:text-slate-200 dark:hover:bg-slate-800"
          >
            {{ t("nav.login") }}
          </RouterLink>
          <RouterLink
            :to="{ name: 'register' }"
            class="rounded-full bg-indigo-600 px-3 py-1.5 text-xs font-semibold text-white transition hover:bg-indigo-500 focus:outline-none focus-visible:ring-2 focus-visible:ring-indigo-400"
          >
            {{ t("nav.register") }}
          </RouterLink>
        </template>
      </div>
    </div>
  </header>
</template>
