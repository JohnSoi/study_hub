/**
 * Маршрутизатор StudyHub: публичные страницы, вход/регистрация и защищённые
 * разделы с проверкой ролей.
 */
import { createRouter, createWebHistory, type RouteLocationNormalized, type RouteRecordRaw } from "vue-router";

import type { UserRole } from "../api/types";
import { i18n } from "../i18n";
import { useAuthStore } from "../stores/auth";

declare module "vue-router" {
  interface RouteMeta {
    titleKey?: string;
    requiresAuth?: boolean;
    guestOnly?: boolean;
    roles?: UserRole[];
  }
}

const routes: RouteRecordRaw[] = [
  {
    path: "/",
    name: "home",
    component: () => import("../views/HomeView.vue"),
    meta: { titleKey: "nav.home" },
  },
  {
    path: "/courses",
    name: "courses",
    component: () => import("../views/CoursesView.vue"),
    meta: { titleKey: "courses.title" },
  },
  {
    path: "/courses/:slug",
    name: "course-detail",
    component: () => import("../views/CourseDetailView.vue"),
    meta: { titleKey: "courses.title" },
  },
  {
    path: "/upcoming-groups",
    name: "upcoming-groups",
    component: () => import("../views/UpcomingGroupsView.vue"),
    meta: { titleKey: "upcoming.title" },
  },
  {
    path: "/teachers",
    name: "teachers",
    component: () => import("../views/TeachersView.vue"),
    meta: { titleKey: "teachers.title" },
  },
  {
    path: "/teachers/:id",
    name: "teacher-detail",
    component: () => import("../views/TeacherDetailView.vue"),
    meta: { titleKey: "teachers.title" },
  },
  {
    path: "/branches",
    name: "branches",
    component: () => import("../views/BranchesView.vue"),
    meta: { titleKey: "branches.title" },
  },
  {
    path: "/reviews",
    name: "reviews",
    component: () => import("../views/ReviewsView.vue"),
    meta: { titleKey: "reviews.title" },
  },
  {
    path: "/apply",
    name: "apply",
    component: () => import("../views/LeadFormView.vue"),
    meta: { titleKey: "lead.title" },
  },
  {
    path: "/login",
    name: "login",
    component: () => import("../views/LoginView.vue"),
    meta: { titleKey: "auth.loginTitle", guestOnly: true },
  },
  {
    path: "/register",
    name: "register",
    component: () => import("../views/RegisterView.vue"),
    meta: { titleKey: "auth.registerTitle", guestOnly: true },
  },
  {
    path: "/account",
    name: "account",
    component: () => import("../views/AccountView.vue"),
    meta: { titleKey: "account.title", requiresAuth: true },
  },
  {
    path: "/admin",
    name: "admin",
    component: () => import("../views/AdminView.vue"),
    meta: { titleKey: "admin.title", requiresAuth: true, roles: ["admin"] },
  },
  {
    path: "/forbidden",
    name: "forbidden",
    component: () => import("../views/ForbiddenView.vue"),
    meta: { titleKey: "forbidden.title" },
  },
  {
    path: "/:pathMatch(.*)*",
    name: "not-found",
    component: () => import("../views/NotFoundView.vue"),
    meta: { titleKey: "notFound.title" },
  },
];

/**
 * Экземпляр Vue Router с историей браузера.
 */
export const router = createRouter({
  history: createWebHistory(),
  routes,
  scrollBehavior: (_to, _from, savedPosition) => {
    if (savedPosition !== null && savedPosition !== undefined) {
      return savedPosition;
    }

    return { top: 0 };
  },
});

router.beforeEach(async (to: RouteLocationNormalized) => {
  const auth = useAuthStore();

  if (!auth.initialized) {
    await auth.restoreSession();
  }

  if (to.meta.requiresAuth === true && !auth.isAuthenticated) {
    return {
      name: "login",
      query: { redirect: to.fullPath },
    };
  }

  if (to.meta.guestOnly === true && auth.isAuthenticated) {
    return { name: "account" };
  }

  if (to.meta.roles !== undefined && (auth.user === null || !to.meta.roles.includes(auth.user.role))) {
    return { name: "forbidden" };
  }

  return true;
});

/**
 * Обновляет заголовок документа по ключу i18n текущего маршрута.
 *
 * @param titleKey - Ключ i18n заголовка страницы или `undefined`.
 * @returns Ничего не возвращает.
 * @throws Не выбрасывает исключений.
 * @remarks Используется после навигации и при переключении языка интерфейса.
 * @example
 * applyDocumentTitle("courses.title");
 */
export function applyDocumentTitle(titleKey: string | undefined): void {
  const appTitle: string = i18n.global.t("app.title");
  document.title = titleKey === undefined ? appTitle : `${i18n.global.t(titleKey)} — ${appTitle}`;
}

router.afterEach((to: RouteLocationNormalized) => {
  applyDocumentTitle(to.meta.titleKey);
});

export default router;
