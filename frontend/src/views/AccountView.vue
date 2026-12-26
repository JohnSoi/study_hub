<!--
  Страница личного кабинета StudyHub (базовый профиль пользователя).
-->
<script setup lang="ts">
import { useI18n } from "vue-i18n";
import { useRouter } from "vue-router";

import { useAuthStore } from "../stores/auth";

const { t } = useI18n();
const router = useRouter();
const auth = useAuthStore();

/**
 * Завершает сессию пользователя и возвращает на главную страницу.
 *
 * @returns Промис, завершающийся после выхода и перехода.
 * @throws Не выбрасывает исключений.
 * @remarks Локальное состояние очищается независимо от ответа backend.
 * @example
 * await handleLogout();
 */
async function handleLogout(): Promise<void> {
  await auth.logout();
  await router.push({ name: "home" });
}
</script>

<template>
  <section class="mx-auto max-w-2xl space-y-6">
    <header class="space-y-2">
      <h1 class="text-3xl font-bold tracking-tight text-slate-900 dark:text-white">{{ t("account.title") }}</h1>
      <p class="text-sm text-slate-600 dark:text-slate-300">{{ t("account.subtitle") }}</p>
    </header>

    <article
      v-if="auth.user"
      class="rounded-2xl border border-slate-200 bg-white p-6 shadow-sm sm:p-8 dark:border-slate-800 dark:bg-slate-900"
    >
      <p class="text-lg font-semibold text-slate-900 dark:text-white">
        {{ t("account.greeting", { name: auth.user.full_name }) }}
      </p>
      <h2 class="mt-6 text-xs font-semibold uppercase tracking-wide text-slate-400 dark:text-slate-500">
        {{ t("account.profileTitle") }}
      </h2>
      <dl class="mt-3 divide-y divide-slate-200 text-sm dark:divide-slate-800">
        <div class="grid gap-1 py-3 sm:grid-cols-3">
          <dt class="font-medium text-slate-500 dark:text-slate-400">{{ t("account.fullName") }}</dt>
          <dd class="text-slate-900 sm:col-span-2 dark:text-white">{{ auth.user.full_name }}</dd>
        </div>
        <div class="grid gap-1 py-3 sm:grid-cols-3">
          <dt class="font-medium text-slate-500 dark:text-slate-400">{{ t("account.email") }}</dt>
          <dd class="text-slate-900 sm:col-span-2 dark:text-white">{{ auth.user.email }}</dd>
        </div>
        <div class="grid gap-1 py-3 sm:grid-cols-3">
          <dt class="font-medium text-slate-500 dark:text-slate-400">{{ t("account.role") }}</dt>
          <dd class="text-slate-900 sm:col-span-2 dark:text-white">{{ t(`roles.${auth.user.role}`) }}</dd>
        </div>
      </dl>
      <button
        type="button"
        class="mt-6 rounded-xl border border-slate-300 px-4 py-2.5 text-sm font-semibold text-slate-700 transition hover:bg-slate-100 focus:outline-none focus-visible:ring-2 focus-visible:ring-indigo-500 dark:border-slate-700 dark:text-slate-200 dark:hover:bg-slate-800"
        @click="handleLogout"
      >
        {{ t("account.logout") }}
      </button>
    </article>
  </section>
</template>
