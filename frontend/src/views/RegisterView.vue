<!--
  Страница публичной регистрации студента StudyHub.
-->
<script setup lang="ts">
import { ref, type Ref } from "vue";
import { useI18n } from "vue-i18n";
import { RouterLink, useRoute, useRouter } from "vue-router";

import { resolveErrorKey } from "../api/errors";
import { useAuthStore } from "../stores/auth";
import { safeRedirectPath } from "../utils/navigation";

const { t } = useI18n();
const route = useRoute();
const router = useRouter();
const auth = useAuthStore();
const fullName: Ref<string> = ref<string>("");
const email: Ref<string> = ref<string>("");
const password: Ref<string> = ref<string>("");
const submitting: Ref<boolean> = ref<boolean>(false);
const errorKey: Ref<string | null> = ref<string | null>(null);

/**
 * Регистрирует нового студента, выполняет вход и перенаправляет в кабинет.
 *
 * @returns Промис, завершающийся после регистрации и перехода.
 * @throws Не выбрасывает исключений: ошибки показываются в форме.
 * @remarks Публичная регистрация создаёт только роль `student`.
 * @example
 * await submitRegister();
 */
async function submitRegister(): Promise<void> {
  errorKey.value = null;
  submitting.value = true;

  try {
    await auth.register({
      email: email.value.trim(),
      password: password.value,
      full_name: fullName.value.trim(),
    });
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
      <h1 class="text-2xl font-bold tracking-tight text-slate-900 dark:text-white">{{ t("auth.registerTitle") }}</h1>
      <p class="text-sm text-slate-600 dark:text-slate-300">{{ t("auth.registerSubtitle") }}</p>
    </header>

    <form
      class="space-y-5 rounded-2xl border border-slate-200 bg-white p-6 shadow-sm dark:border-slate-800 dark:bg-slate-900"
      novalidate
      @submit.prevent="submitRegister"
    >
      <div
        v-if="errorKey !== null"
        role="alert"
        class="rounded-xl border border-rose-200 bg-rose-50 px-4 py-3 text-sm text-rose-700 dark:border-rose-900/60 dark:bg-rose-950/40 dark:text-rose-300"
      >
        {{ t(errorKey) }}
      </div>

      <div class="space-y-1.5">
        <label for="register-name" class="block text-sm font-medium text-slate-700 dark:text-slate-200">
          {{ t("auth.fullName") }}
        </label>
        <input
          id="register-name"
          v-model="fullName"
          name="full_name"
          type="text"
          autocomplete="name"
          :placeholder="t('auth.fullNamePlaceholder')"
          class="w-full rounded-xl border border-slate-300 bg-white px-3.5 py-2.5 text-sm text-slate-900 outline-none transition focus:border-indigo-500 focus:ring-2 focus:ring-indigo-500/30 dark:border-slate-700 dark:bg-slate-950 dark:text-white"
        />
      </div>

      <div class="space-y-1.5">
        <label for="register-email" class="block text-sm font-medium text-slate-700 dark:text-slate-200">
          {{ t("auth.email") }}
        </label>
        <input
          id="register-email"
          v-model="email"
          name="email"
          type="email"
          autocomplete="email"
          :placeholder="t('auth.emailPlaceholder')"
          class="w-full rounded-xl border border-slate-300 bg-white px-3.5 py-2.5 text-sm text-slate-900 outline-none transition focus:border-indigo-500 focus:ring-2 focus:ring-indigo-500/30 dark:border-slate-700 dark:bg-slate-950 dark:text-white"
        />
      </div>

      <div class="space-y-1.5">
        <label for="register-password" class="block text-sm font-medium text-slate-700 dark:text-slate-200">
          {{ t("auth.password") }}
        </label>
        <input
          id="register-password"
          v-model="password"
          name="password"
          type="password"
          autocomplete="new-password"
          minlength="15"
          :placeholder="t('auth.passwordPlaceholder')"
          class="w-full rounded-xl border border-slate-300 bg-white px-3.5 py-2.5 text-sm text-slate-900 outline-none transition focus:border-indigo-500 focus:ring-2 focus:ring-indigo-500/30 dark:border-slate-700 dark:bg-slate-950 dark:text-white"
        />
        <p class="text-xs text-slate-500 dark:text-slate-400">{{ t("auth.passwordHint") }}</p>
      </div>

      <button
        type="submit"
        :disabled="submitting"
        class="inline-flex w-full justify-center rounded-xl bg-indigo-600 px-5 py-3 text-sm font-semibold text-white transition hover:bg-indigo-500 focus:outline-none focus-visible:ring-2 focus-visible:ring-indigo-400 disabled:cursor-not-allowed disabled:opacity-60"
      >
        {{ submitting ? t("auth.registerSubmitting") : t("auth.registerButton") }}
      </button>

      <p class="text-center text-sm text-slate-600 dark:text-slate-300">
        {{ t("auth.haveAccount") }}
        <RouterLink :to="{ name: 'login' }" class="font-semibold text-indigo-600 hover:text-indigo-500 dark:text-indigo-300">
          {{ t("auth.goLogin") }}
        </RouterLink>
      </p>
    </form>
  </section>
</template>
