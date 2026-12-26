/**
 * Верхняя навигационная панель StudyHub: разделы, язык, тема и аккаунт.
 */
<script setup lang="ts">
import { LayoutDashboard, LogIn, LogOut, Menu, User, UserPlus, X } from "@lucide/vue";
import { computed, onMounted, ref, watch, type ComputedRef, type Ref } from "vue";
import { useI18n } from "vue-i18n";
import { RouterLink, useRoute, useRouter } from "vue-router";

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

const LOGIN_TONE: string =
  "border border-indigo-200 bg-indigo-50 text-indigo-700 hover:border-indigo-300 hover:bg-indigo-100 dark:border-indigo-400/30 dark:bg-indigo-500/15 dark:text-indigo-200 dark:hover:border-indigo-400/50 dark:hover:bg-indigo-500/25";
const REGISTER_TONE: string =
  "border border-indigo-600 bg-indigo-600 text-white hover:border-indigo-500 hover:bg-indigo-500 dark:border-indigo-500 dark:bg-indigo-500 dark:hover:border-indigo-400 dark:hover:bg-indigo-400";
const DESKTOP_AUTH_BASE: string =
  "inline-flex cursor-pointer items-center gap-1.5 rounded-full px-3 py-1.5 text-xs font-semibold transition focus:outline-none focus-visible:ring-2 focus-visible:ring-indigo-500 focus-visible:ring-offset-2 focus-visible:ring-offset-white dark:focus-visible:ring-offset-slate-950";
const MOBILE_AUTH_BASE: string =
  "flex items-center justify-center gap-2 rounded-xl px-3 py-2.5 text-sm font-medium transition focus-visible:outline-none focus-visible:ring-2 focus-visible:ring-indigo-500 focus-visible:ring-offset-2 focus-visible:ring-offset-white dark:focus-visible:ring-offset-slate-950";
const DESKTOP_LOGIN_STYLE: string = `${DESKTOP_AUTH_BASE} ${LOGIN_TONE}`;
const DESKTOP_REGISTER_STYLE: string = `${DESKTOP_AUTH_BASE} ${REGISTER_TONE}`;
const MOBILE_LOGIN_STYLE: string = `${MOBILE_AUTH_BASE} ${LOGIN_TONE}`;
const MOBILE_REGISTER_STYLE: string = `${MOBILE_AUTH_BASE} ${REGISTER_TONE}`;

const { t } = useI18n();
const route = useRoute();
const router = useRouter();
const auth = useAuthStore();
const hasTeachers: Ref<boolean> = ref<boolean>(false);
const hasBranches: Ref<boolean> = ref<boolean>(false);
const mobileOpen: Ref<boolean> = ref<boolean>(false);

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

/**
 * Переключает видимость мобильной панели навигации.
 *
 * @returns Ничего не возвращает.
 * @throws Не выбрасывает исключений.
 * @remarks Используется кнопкой-бургером при ширине меньше `lg`.
 * @example
 * toggleMobile();
 */
function toggleMobile(): void {
  mobileOpen.value = !mobileOpen.value;
}

/**
 * Закрывает мобильную панель навигации.
 *
 * @returns Ничего не возвращает.
 * @throws Не выбрасывает исключений.
 * @remarks Вызывается после выбора пункта или действия в мобильном меню.
 * @example
 * closeMobile();
 */
function closeMobile(): void {
  mobileOpen.value = false;
}

/**
 * Завершает сессию пользователя и возвращает на главную страницу.
 *
 * @returns Промис, завершающийся после выхода и перехода.
 * @throws Не выбрасывает исключений.
 * @remarks Локальная сессия очищается даже при сетевой ошибке выхода;
 *          мобильная панель закрывается перед переходом.
 * @example
 * await handleLogout();
 */
async function handleLogout(): Promise<void> {
  await auth.logout();
  closeMobile();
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

watch(
  () => route.fullPath,
  () => {
    closeMobile();
  },
);

onMounted(() => {
  void loadNavigationAvailability();
});
</script>

<template>
  <header
    class="sticky top-0 z-30 border-b border-slate-200/80 bg-white/85 backdrop-blur dark:border-slate-800/80 dark:bg-slate-950/85"
  >
    <div class="mx-auto flex max-w-6xl items-center gap-3 px-4 py-3 sm:px-6">
      <RouterLink
        :to="{ name: 'home' }"
        class="mr-2 shrink-0 text-lg font-bold tracking-tight text-slate-900 dark:text-white"
      >
        {{ t("app.title") }}
      </RouterLink>

      <nav class="hidden min-w-0 flex-1 flex-wrap items-center gap-1 lg:flex" :aria-label="t('nav.mainNavigation')">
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

      <div class="ml-auto flex shrink-0 items-center gap-2">
        <LanguageSwitcher />
        <ThemeToggle />

        <div class="hidden items-center gap-2 lg:flex">
          <template v-if="auth.isAuthenticated && auth.user">
            <RouterLink
              :to="{ name: 'cabinet-home' }"
              class="rounded-full bg-indigo-600 px-3 py-1.5 text-xs font-semibold text-white transition hover:bg-indigo-500 focus:outline-none focus-visible:ring-2 focus-visible:ring-indigo-400"
            >
              {{ t("nav.account") }}
            </RouterLink>
            <RouterLink
              v-if="auth.user.role === 'admin'"
              :to="{ name: 'admin-users' }"
              class="rounded-full border border-slate-300 px-3 py-1.5 text-xs font-semibold text-slate-700 transition hover:bg-slate-100 focus:outline-none focus-visible:ring-2 focus-visible:ring-indigo-500 dark:border-slate-700 dark:text-slate-200 dark:hover:bg-slate-800"
            >
              {{ t("nav.admin") }}
            </RouterLink>
            <span class="hidden max-w-[140px] truncate text-xs text-slate-500 xl:inline dark:text-slate-400">
              {{ auth.user.full_name }}
            </span>
            <button
              type="button"
              class="cursor-pointer rounded-full border border-slate-300 px-3 py-1.5 text-xs font-semibold text-slate-600 transition hover:bg-slate-100 focus:outline-none focus-visible:ring-2 focus-visible:ring-indigo-500 dark:border-slate-700 dark:text-slate-300 dark:hover:bg-slate-800"
              @click="handleLogout"
            >
              {{ t("nav.logout") }}
            </button>
          </template>
          <template v-else>
            <RouterLink :to="{ name: 'login' }" :class="DESKTOP_LOGIN_STYLE">
              <LogIn :size="14" aria-hidden="true" />
              {{ t("nav.login") }}
            </RouterLink>
            <RouterLink :to="{ name: 'register' }" :class="DESKTOP_REGISTER_STYLE">
              <UserPlus :size="14" aria-hidden="true" />
              {{ t("nav.register") }}
            </RouterLink>
          </template>
        </div>

        <button
          type="button"
          class="inline-flex h-9 w-9 cursor-pointer items-center justify-center rounded-lg border border-slate-200 bg-white text-slate-600 transition hover:bg-slate-50 hover:text-slate-900 focus-visible:outline-none focus-visible:ring-2 focus-visible:ring-indigo-500 lg:hidden dark:border-slate-700 dark:bg-slate-900 dark:text-slate-300 dark:hover:bg-slate-800 dark:hover:text-white"
          :aria-label="t('nav.menu')"
          :aria-expanded="mobileOpen"
          aria-controls="mobile-menu"
          @click="toggleMobile"
        >
          <X v-if="mobileOpen" :size="18" aria-hidden="true" />
          <Menu v-else :size="18" aria-hidden="true" />
        </button>
      </div>
    </div>

    <div
      v-if="mobileOpen"
      id="mobile-menu"
      class="border-t border-slate-200 bg-white px-4 py-4 sm:px-6 lg:hidden dark:border-slate-800 dark:bg-slate-950"
    >
      <nav class="flex flex-col gap-1" :aria-label="t('nav.mainNavigation')">
        <RouterLink
          v-for="item in visibleNavItems"
          :key="item.name"
          :to="{ name: item.name }"
          class="rounded-lg px-3 py-2.5 text-sm font-medium text-slate-700 transition hover:bg-slate-100 dark:text-slate-200 dark:hover:bg-slate-800"
          active-class="bg-slate-100 text-slate-900 dark:bg-slate-800 dark:text-white"
          @click="closeMobile"
        >
          {{ t(item.labelKey) }}
        </RouterLink>
      </nav>

      <div class="mt-3 border-t border-slate-200 pt-3 dark:border-slate-800">
        <template v-if="auth.isAuthenticated && auth.user">
          <div class="flex flex-wrap items-center gap-x-2 px-3 text-xs text-slate-500 dark:text-slate-400">
            <span class="truncate font-medium text-slate-700 dark:text-slate-200">{{ auth.user.full_name }}</span>
            <span>{{ t(`roles.${auth.user.role}`) }}</span>
          </div>
          <RouterLink
            :to="{ name: 'cabinet-home' }"
            class="mt-2 flex items-center gap-2 rounded-lg px-3 py-2.5 text-sm font-medium text-slate-700 transition hover:bg-slate-100 dark:text-slate-200 dark:hover:bg-slate-800"
            @click="closeMobile"
          >
            <User :size="16" aria-hidden="true" />
            {{ t("nav.account") }}
          </RouterLink>
          <RouterLink
            v-if="auth.user.role === 'admin'"
            :to="{ name: 'admin-users' }"
            class="flex items-center gap-2 rounded-lg px-3 py-2.5 text-sm font-medium text-slate-700 transition hover:bg-slate-100 dark:text-slate-200 dark:hover:bg-slate-800"
            @click="closeMobile"
          >
            <LayoutDashboard :size="16" aria-hidden="true" />
            {{ t("nav.admin") }}
          </RouterLink>
          <button
            type="button"
            class="mt-1 flex w-full cursor-pointer items-center gap-2 rounded-lg px-3 py-2.5 text-left text-sm font-medium text-rose-600 transition hover:bg-rose-50 focus-visible:outline-none focus-visible:ring-2 focus-visible:ring-rose-400 dark:text-rose-400 dark:hover:bg-rose-500/10"
            @click="handleLogout"
          >
            <LogOut :size="16" aria-hidden="true" />
            {{ t("nav.logout") }}
          </button>
        </template>
        <template v-else>
          <RouterLink :to="{ name: 'login' }" :class="MOBILE_LOGIN_STYLE" @click="closeMobile">
            <LogIn :size="16" aria-hidden="true" />
            {{ t("nav.login") }}
          </RouterLink>
          <RouterLink
            :to="{ name: 'register' }"
            class="mt-1"
            :class="MOBILE_REGISTER_STYLE"
            @click="closeMobile"
          >
            <UserPlus :size="16" aria-hidden="true" />
            {{ t("nav.register") }}
          </RouterLink>
        </template>
      </div>
    </div>
  </header>
</template>
