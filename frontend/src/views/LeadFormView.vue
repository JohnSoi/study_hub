<!--
  Страница публичной заявки на обучение StudyHub.
-->
<script setup lang="ts">
import { onMounted, reactive, ref, type Ref } from "vue";
import { useI18n } from "vue-i18n";
import { useRoute } from "vue-router";

import { resolveErrorKey } from "../api/errors";
import { createPublicLead, fetchPublicBranches, fetchPublicCourses } from "../api/public";
import type { PublicBranch, PublicCourseCard, PublicLeadCreateRequest } from "../api/types";

interface LeadFormState {
  name: string;
  phone: string;
  email: string;
  courseId: string;
  branchId: string;
  comment: string;
}

const { t } = useI18n();
const route = useRoute();
const courses: Ref<PublicCourseCard[]> = ref<PublicCourseCard[]>([]);
const branches: Ref<PublicBranch[]> = ref<PublicBranch[]>([]);
const optionsLoading: Ref<boolean> = ref<boolean>(true);
const optionsErrorKey: Ref<string | null> = ref<string | null>(null);
const submitting: Ref<boolean> = ref<boolean>(false);
const submitted: Ref<boolean> = ref<boolean>(false);
const errorKey: Ref<string | null> = ref<string | null>(null);
const form = reactive<LeadFormState>({
  name: "",
  phone: "",
  email: "",
  courseId: "",
  branchId: "",
  comment: "",
});

function readQueryValue(value: unknown): string {
  return typeof value === "string" ? value : "";
}

function applyQuerySelection(): void {
  const requestedCourse: string = readQueryValue(route.query.course);

  if (requestedCourse.length > 0 && courses.value.some((course) => course.id === requestedCourse)) {
    form.courseId = requestedCourse;
  }

  const requestedBranch: string = readQueryValue(route.query.branch);

  if (requestedBranch.length > 0 && branches.value.some((branch) => branch.id === requestedBranch)) {
    form.branchId = requestedBranch;
  }
}

/**
 * Загружает доступные курсы и филиалы для выпадающих списков формы.
 *
 * @returns Промис, завершающийся после загрузки или ошибки опций.
 * @throws Не выбрасывает исключений: ошибки отображаются рядом со списками.
 * @remarks После загрузки применяет предзаполнение из query-параметров маршрута.
 * @example
 * await loadOptions();
 */
async function loadOptions(): Promise<void> {
  optionsLoading.value = true;
  optionsErrorKey.value = null;

  try {
    const loaded: [PublicCourseCard[], PublicBranch[]] = await Promise.all([
      fetchPublicCourses(),
      fetchPublicBranches(),
    ]);
    courses.value = loaded[0];
    branches.value = loaded[1];
    applyQuerySelection();
  } catch (error) {
    optionsErrorKey.value = resolveErrorKey(error);
  } finally {
    optionsLoading.value = false;
  }
}

/**
 * Проверяет и отправляет публичную заявку на обучение.
 *
 * @returns Промис, завершающийся после ответа backend или ошибки.
 * @throws Не выбрасывает исключений: ошибки валидации и API показываются в форме.
 * @remarks Клиентская проверка требует имя и хотя бы один контакт; пустые
 *          необязательные поля не отправляются.
 * @example
 * await submitLead();
 */
async function submitLead(): Promise<void> {
  errorKey.value = null;
  const name: string = form.name.trim();

  if (name.length === 0) {
    errorKey.value = "lead.errors.nameRequired";
    return;
  }

  const phone: string = form.phone.trim();
  const email: string = form.email.trim();

  if (phone.length === 0 && email.length === 0) {
    errorKey.value = "lead.errors.contactRequired";
    return;
  }

  const payload: PublicLeadCreateRequest = { name };

  if (phone.length > 0) {
    payload.phone = phone;
  }

  if (email.length > 0) {
    payload.email = email;
  }

  if (form.courseId.length > 0) {
    payload.course_id = form.courseId;
  }

  if (form.branchId.length > 0) {
    payload.branch_id = form.branchId;
  }

  const comment: string = form.comment.trim();

  if (comment.length > 0) {
    payload.comment = comment;
  }

  submitting.value = true;

  try {
    await createPublicLead(payload);
    submitted.value = true;
  } catch (error) {
    errorKey.value = resolveErrorKey(error);
  } finally {
    submitting.value = false;
  }
}

/**
 * Сбрасывает форму для отправки новой заявки.
 *
 * @returns Ничего не возвращает.
 * @throws Не выбрасывает исключений.
 * @remarks Очищает поля, ошибку и состояние успешной отправки.
 * @example
 * resetForm();
 */
function resetForm(): void {
  form.name = "";
  form.phone = "";
  form.email = "";
  form.courseId = "";
  form.branchId = "";
  form.comment = "";
  errorKey.value = null;
  submitted.value = false;
}

onMounted(() => {
  void loadOptions();
});
</script>

<template>
  <section class="mx-auto max-w-2xl space-y-8">
    <header class="space-y-2">
      <h1 class="text-3xl font-bold tracking-tight text-slate-900 dark:text-white">{{ t("lead.title") }}</h1>
      <p class="text-sm text-slate-600 dark:text-slate-300">{{ t("lead.subtitle") }}</p>
    </header>

    <div
      v-if="submitted"
      role="status"
      class="rounded-2xl border border-emerald-200 bg-emerald-50 p-6 shadow-sm dark:border-emerald-900/60 dark:bg-emerald-950/40"
    >
      <h2 class="text-lg font-semibold text-emerald-800 dark:text-emerald-200">{{ t("lead.successTitle") }}</h2>
      <p class="mt-2 text-sm text-emerald-700 dark:text-emerald-300">{{ t("lead.successMessage") }}</p>
      <button
        type="button"
        class="mt-5 rounded-xl bg-emerald-600 px-4 py-2.5 text-sm font-semibold text-white transition hover:bg-emerald-500 focus:outline-none focus-visible:ring-2 focus-visible:ring-emerald-400"
        @click="resetForm"
      >
        {{ t("lead.newRequest") }}
      </button>
    </div>

    <form
      v-else
      class="space-y-5 rounded-2xl border border-slate-200 bg-white p-6 shadow-sm sm:p-8 dark:border-slate-800 dark:bg-slate-900"
      novalidate
      @submit.prevent="submitLead"
    >
      <div v-if="errorKey !== null" role="alert" class="rounded-xl border border-rose-200 bg-rose-50 px-4 py-3 text-sm text-rose-700 dark:border-rose-900/60 dark:bg-rose-950/40 dark:text-rose-300">
        {{ t(errorKey) }}
      </div>

      <div class="space-y-1.5">
        <label for="lead-name" class="block text-sm font-medium text-slate-700 dark:text-slate-200">
          {{ t("lead.name") }}
        </label>
        <input
          id="lead-name"
          v-model="form.name"
          name="name"
          type="text"
          autocomplete="name"
          :placeholder="t('lead.namePlaceholder')"
          class="w-full rounded-xl border border-slate-300 bg-white px-3.5 py-2.5 text-sm text-slate-900 outline-none transition focus:border-indigo-500 focus:ring-2 focus:ring-indigo-500/30 dark:border-slate-700 dark:bg-slate-950 dark:text-white"
        />
      </div>

      <div class="grid gap-5 sm:grid-cols-2">
        <div class="space-y-1.5">
          <label for="lead-phone" class="block text-sm font-medium text-slate-700 dark:text-slate-200">
            {{ t("lead.phone") }}
          </label>
          <input
            id="lead-phone"
            v-model="form.phone"
            name="phone"
            type="tel"
            autocomplete="tel"
            :placeholder="t('lead.phonePlaceholder')"
            class="w-full rounded-xl border border-slate-300 bg-white px-3.5 py-2.5 text-sm text-slate-900 outline-none transition focus:border-indigo-500 focus:ring-2 focus:ring-indigo-500/30 dark:border-slate-700 dark:bg-slate-950 dark:text-white"
          />
        </div>
        <div class="space-y-1.5">
          <label for="lead-email" class="block text-sm font-medium text-slate-700 dark:text-slate-200">
            {{ t("lead.email") }}
          </label>
          <input
            id="lead-email"
            v-model="form.email"
            name="email"
            type="email"
            autocomplete="email"
            :placeholder="t('lead.emailPlaceholder')"
            class="w-full rounded-xl border border-slate-300 bg-white px-3.5 py-2.5 text-sm text-slate-900 outline-none transition focus:border-indigo-500 focus:ring-2 focus:ring-indigo-500/30 dark:border-slate-700 dark:bg-slate-950 dark:text-white"
          />
        </div>
      </div>

      <div v-if="optionsErrorKey !== null" class="flex items-center justify-between gap-3 rounded-xl border border-amber-200 bg-amber-50 px-4 py-3 text-xs text-amber-800 dark:border-amber-900/60 dark:bg-amber-950/30 dark:text-amber-200">
        <span>{{ t(optionsErrorKey) }}</span>
        <button
          type="button"
          class="shrink-0 rounded-lg bg-amber-600 px-3 py-1.5 font-semibold text-white transition hover:bg-amber-500"
          @click="loadOptions"
        >
          {{ t("common.retry") }}
        </button>
      </div>

      <div class="grid gap-5 sm:grid-cols-2">
        <div class="space-y-1.5">
          <label for="lead-course" class="block text-sm font-medium text-slate-700 dark:text-slate-200">
            {{ t("lead.course") }}
          </label>
          <select
            id="lead-course"
            v-model="form.courseId"
            name="course"
            :disabled="optionsLoading"
            class="w-full rounded-xl border border-slate-300 bg-white px-3.5 py-2.5 text-sm text-slate-900 outline-none transition focus:border-indigo-500 focus:ring-2 focus:ring-indigo-500/30 disabled:opacity-60 dark:border-slate-700 dark:bg-slate-950 dark:text-white"
          >
            <option value="">{{ optionsLoading ? t("lead.optionsLoading") : t("lead.courseNotSelected") }}</option>
            <option v-for="course in courses" :key="course.id" :value="course.id">{{ course.title }}</option>
          </select>
        </div>
        <div class="space-y-1.5">
          <label for="lead-branch" class="block text-sm font-medium text-slate-700 dark:text-slate-200">
            {{ t("lead.branch") }}
          </label>
          <select
            id="lead-branch"
            v-model="form.branchId"
            name="branch"
            :disabled="optionsLoading"
            class="w-full rounded-xl border border-slate-300 bg-white px-3.5 py-2.5 text-sm text-slate-900 outline-none transition focus:border-indigo-500 focus:ring-2 focus:ring-indigo-500/30 disabled:opacity-60 dark:border-slate-700 dark:bg-slate-950 dark:text-white"
          >
            <option value="">{{ optionsLoading ? t("lead.optionsLoading") : t("lead.branchNotSelected") }}</option>
            <option v-for="branch in branches" :key="branch.id" :value="branch.id">
              {{ branch.city ? `${branch.name} · ${branch.city}` : branch.name }}
            </option>
          </select>
        </div>
      </div>

      <div class="space-y-1.5">
        <label for="lead-comment" class="block text-sm font-medium text-slate-700 dark:text-slate-200">
          {{ t("lead.comment") }}
        </label>
        <textarea
          id="lead-comment"
          v-model="form.comment"
          name="comment"
          rows="4"
          :placeholder="t('lead.commentPlaceholder')"
          class="w-full rounded-xl border border-slate-300 bg-white px-3.5 py-2.5 text-sm text-slate-900 outline-none transition focus:border-indigo-500 focus:ring-2 focus:ring-indigo-500/30 dark:border-slate-700 dark:bg-slate-950 dark:text-white"
        />
      </div>

      <button
        type="submit"
        :disabled="submitting"
        class="inline-flex w-full justify-center rounded-xl bg-indigo-600 px-5 py-3 text-sm font-semibold text-white transition hover:bg-indigo-500 focus:outline-none focus-visible:ring-2 focus-visible:ring-indigo-400 disabled:cursor-not-allowed disabled:opacity-60 sm:w-auto"
      >
        {{ submitting ? t("lead.submitting") : t("lead.submit") }}
      </button>
    </form>
  </section>
</template>
