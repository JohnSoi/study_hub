/**
 * Маршрутизатор StudyHub: публичные страницы, вход/регистрация и защищённые
 * кабинеты ролей с проверкой ролей в meta.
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

const cabinetChildren: RouteRecordRaw[] = [
  {
    path: "",
    name: "cabinet-home",
    component: () => import("../views/cabinet/RoleRedirectView.vue"),
    meta: { titleKey: "cabinet.title" },
  },
  {
    path: "profile",
    name: "cabinet-profile",
    component: () => import("../views/AccountView.vue"),
    meta: { titleKey: "account.title" },
  },
  {
    path: "admin/users",
    name: "admin-users",
    component: () => import("../views/cabinet/admin/AdminUsersView.vue"),
    meta: { titleKey: "cabinet.admin.users.title", roles: ["admin"] },
  },
  {
    path: "admin/branches",
    name: "admin-branches",
    component: () => import("../views/cabinet/admin/AdminBranchesView.vue"),
    meta: { titleKey: "cabinet.admin.branches.title", roles: ["admin"] },
  },
  {
    path: "admin/payroll",
    name: "admin-payroll",
    component: () => import("../views/cabinet/admin/AdminPayrollView.vue"),
    meta: { titleKey: "cabinet.admin.payroll.title", roles: ["admin"] },
  },
  {
    path: "admin/finance",
    name: "admin-finance",
    component: () => import("../views/cabinet/admin/AdminFinanceView.vue"),
    meta: { titleKey: "cabinet.admin.finance.title", roles: ["admin"] },
  },
  {
    path: "admin/moderation",
    name: "admin-moderation",
    component: () => import("../views/cabinet/admin/AdminModerationView.vue"),
    meta: { titleKey: "cabinet.admin.moderation.title", roles: ["admin"] },
  },
  {
    path: "admin/analytics",
    name: "admin-analytics",
    component: () => import("../views/cabinet/admin/AdminAnalyticsView.vue"),
    meta: { titleKey: "cabinet.admin.analytics.title", roles: ["admin"] },
  },
  {
    path: "director/staff",
    name: "director-staff",
    component: () => import("../views/cabinet/director/StaffView.vue"),
    meta: { titleKey: "cabinet.director.staff.title", roles: ["director"] },
  },
  {
    path: "director/groups",
    name: "director-groups",
    component: () => import("../views/cabinet/director/GroupsView.vue"),
    meta: { titleKey: "cabinet.director.groups.title", roles: ["director"] },
  },
  {
    path: "director/finance",
    name: "director-finance",
    component: () => import("../views/cabinet/director/FinanceView.vue"),
    meta: { titleKey: "cabinet.director.finance.title", roles: ["director"] },
  },
  {
    path: "academic-head/groups",
    name: "head-groups",
    component: () => import("../views/cabinet/head/GroupsView.vue"),
    meta: { titleKey: "cabinet.head.groups.title", roles: ["academic_head"] },
  },
  {
    path: "academic-head/makeups",
    name: "head-makeups",
    component: () => import("../views/cabinet/head/MakeupsView.vue"),
    meta: { titleKey: "cabinet.head.makeups.title", roles: ["academic_head"] },
  },
  {
    path: "academic-head/teachers",
    name: "head-teachers",
    component: () => import("../views/cabinet/head/TeachersView.vue"),
    meta: { titleKey: "cabinet.head.teachers.title", roles: ["academic_head"] },
  },
  {
    path: "teacher/lessons",
    name: "teacher-lessons",
    component: () => import("../views/cabinet/teacher/LessonsView.vue"),
    meta: { titleKey: "cabinet.teacher.lessons.title", roles: ["teacher"] },
  },
  {
    path: "teacher/assignments",
    name: "teacher-assignments",
    component: () => import("../views/cabinet/teacher/AssignmentsView.vue"),
    meta: { titleKey: "cabinet.teacher.assignments.title", roles: ["teacher"] },
  },
  {
    path: "teacher/quizzes",
    name: "teacher-quizzes",
    component: () => import("../views/cabinet/teacher/QuizzesView.vue"),
    meta: { titleKey: "cabinet.teacher.quizzes.title", roles: ["teacher"] },
  },
  {
    path: "teacher/profile",
    name: "teacher-profile",
    component: () => import("../views/cabinet/teacher/ProfileView.vue"),
    meta: { titleKey: "cabinet.teacher.profile.title", roles: ["teacher"] },
  },
  {
    path: "teacher/analytics",
    name: "teacher-analytics",
    component: () => import("../views/cabinet/teacher/AnalyticsView.vue"),
    meta: { titleKey: "cabinet.teacher.analytics.title", roles: ["teacher"] },
  },
  {
    path: "manager/leads",
    name: "manager-leads",
    component: () => import("../views/cabinet/manager/LeadsView.vue"),
    meta: { titleKey: "cabinet.manager.leads.title", roles: ["manager"] },
  },
  {
    path: "manager/moderation",
    name: "manager-moderation",
    component: () => import("../views/cabinet/manager/ModerationView.vue"),
    meta: { titleKey: "cabinet.manager.moderation.title", roles: ["manager"] },
  },
  {
    path: "manager/accruals",
    name: "manager-accruals",
    component: () => import("../views/cabinet/manager/AccrualsView.vue"),
    meta: { titleKey: "cabinet.manager.accruals.title", roles: ["manager"] },
  },
  {
    path: "student/schedule",
    name: "student-schedule",
    component: () => import("../views/cabinet/student/ScheduleView.vue"),
    meta: { titleKey: "cabinet.student.schedule.title", roles: ["student"] },
  },
  {
    path: "student/learning",
    name: "student-learning",
    component: () => import("../views/cabinet/student/LearningView.vue"),
    meta: { titleKey: "cabinet.student.learning.title", roles: ["student"] },
  },
  {
    path: "student/finance",
    name: "student-finance",
    component: () => import("../views/cabinet/student/FinanceView.vue"),
    meta: { titleKey: "cabinet.student.finance.title", roles: ["student"] },
  },
  {
    path: "student/reviews",
    name: "student-reviews",
    component: () => import("../views/cabinet/student/ReviewsView.vue"),
    meta: { titleKey: "cabinet.student.reviews.title", roles: ["student"] },
  },
  {
    path: "parent/wards",
    name: "parent-wards",
    component: () => import("../views/cabinet/parent/WardsView.vue"),
    meta: { titleKey: "cabinet.parent.wards.title", roles: ["parent"] },
  },
  {
    path: "parent/schedule",
    name: "parent-schedule",
    component: () => import("../views/cabinet/parent/ScheduleView.vue"),
    meta: { titleKey: "cabinet.parent.schedule.title", roles: ["parent"] },
  },
  {
    path: "parent/finance",
    name: "parent-finance",
    component: () => import("../views/cabinet/parent/FinanceView.vue"),
    meta: { titleKey: "cabinet.parent.finance.title", roles: ["parent"] },
  },
];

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
    redirect: { name: "cabinet-profile" },
  },
  {
    path: "/admin",
    redirect: { name: "admin-users" },
  },
  {
    path: "/cabinet",
    component: () => import("../views/cabinet/CabinetLayout.vue"),
    meta: { requiresAuth: true, titleKey: "cabinet.title" },
    children: cabinetChildren,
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
    return { name: "cabinet-home" };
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
