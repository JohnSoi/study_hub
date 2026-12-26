<!--
  Страница входа в StudyHub.
-->
<script setup lang="ts">
import { computed, ref, type ComputedRef, type Ref } from "vue";
import { useI18n } from "vue-i18n";
import { RouterLink, useRoute, useRouter } from "vue-router";

import { resolveErrorKey } from "../api/errors";
import { useAuthStore } from "../stores/auth";
import { safeRedirectPath } from "../utils/navigation";

const { t } = useI18n();
const route = useRoute();
const router = useRouter();
const auth = useAuthStore();
const email: Ref<string> = ref<string>("");
const password: Ref<string> = ref<string>("");
const submitting: Ref<boolean> = ref<boolean>(false);
const errorKey: Ref<string | null> = ref<string | null>(null);
const sessionExpired: ComputedRef<boolean> = computed<boolean>(() => route.query.sessionExpired === "1");

/**
 * Выполняет вход пользователя и перенаправляет в личный кабинет или на
 * запрошенную защищённую страницу.
 *
 * @returns Промис, завершающийся после ответа backend и перехода.
 * @throws Не выбрасывает исключений: ошибки входа показываются в форме.
 * @remarks Перед переходом проверяет локальность пути из `redirect`.
 * @example
 * await submitLogin();
 */
async function submitLogin(): Promise<void> {
  errorKey.value = null;
  submitting.value = true;

  try {
    await auth.login(email.value.trim(), password.value);
    const redirect: string | null = safeRedirectPath(route.query.redirect);
    await router.replace(redirect ?? { name: "cabinet-home" });
  } catch (error) {
    errorKey.value = resolveErrorKey(error);
  } finally {
    submitting.value = false;
  }
}
</script>

<template>
  <section class="mx-auto max-w-md space-y-6">
    <header class="space-y-2 text-center">
      <h1 class="text-2xl font-bold tracking-tight text-slate-900 dark:text-white">{{ t("auth.loginTitle") }}</h1>
      <p class="text-sm text-slate-600 dark:text-slate-300">{{ t("auth.loginSubtitle") }}</p>
    </header>

    <div
      v-if="sessionExpired"
      role="status"
      class="rounded-xl border border-amber-200 bg-amber-50 px-4 py-3 text-sm text-amber-800 dark:border-amber-900/60 dark:bg-amber-950/30 dark:text-amber-200"
    >
      {{ t("auth.sessionExpired") }}
    </div>

    <form
      class="space-y-5 rounded-2xl border border-slate-200 bg-white p-6 shadow-sm dark:border-slate-800 dark:bg-slate-900"
      novalidate
      @submit.prevent="submitLogin"
    >
      <div
        v-if="errorKey !== null"
        role="alert"
        class="rounded-xl border border-rose-200 bg-rose-50 px-4 py-3 text-sm text-rose-700 dark:border-rose-900/60 dark:bg-rose-950/40 dark:text-rose-300"
      >
        {{ t(errorKey) }}
      </div>

      <div class="space-y-1.5">
        <label for="login-email" class="block text-sm font-medium text-slate-700 dark:text-slate-200">
          {{ t("auth.email") }}
        </label>
        <input
          id="login-email"
          v-model="email"
          name="email"
          type="email"
          autocomplete="email"
          :placeholder="t('auth.emailPlaceholder')"
          class="w-full rounded-xl border border-slate-300 bg-white px-3.5 py-2.5 text-sm text-slate-900 outline-none transition focus:border-indigo-500 focus:ring-2 focus:ring-indigo-500/30 dark:border-slate-700 dark:bg-slate-950 dark:text-white"
        />
      </div>

      <div class="space-y-1.5">
        <label for="login-password" class="block text-sm font-medium text-slate-700 dark:text-slate-200">
          {{ t("auth.password") }}
        </label>
        <input
          id="login-password"
          v-model="password"
          name="password"
          type="password"
          autocomplete="current-password"
          :placeholder="t('auth.passwordPlaceholder')"
          class="w-full rounded-xl border border-slate-300 bg-white px-3.5 py-2.5 text-sm text-slate-900 outline-none transition focus:border-indigo-500 focus:ring-2 focus:ring-indigo-500/30 dark:border-slate-700 dark:bg-slate-950 dark:text-white"
        />
      </div>

      <button
        type="submit"
        :disabled="submitting"
        class="inline-flex w-full justify-center rounded-xl bg-indigo-600 px-5 py-3 text-sm font-semibold text-white transition hover:bg-indigo-500 focus:outline-none focus-visible:ring-2 focus-visible:ring-indigo-400 disabled:cursor-not-allowed disabled:opacity-60"
      >
        {{ submitting ? t("auth.loginSubmitting") : t("auth.loginButton") }}
      </button>

      <p class="text-center text-sm text-slate-600 dark:text-slate-300">
        {{ t("auth.noAccount") }}
        <RouterLink :to="{ name: 'register' }" class="font-semibold text-indigo-600 hover:text-indigo-500 dark:text-indigo-300">
          {{ t("auth.goRegister") }}
        </RouterLink>
      </p>
    </form>
  </section>
</template>
