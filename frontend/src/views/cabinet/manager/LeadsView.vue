<!--
  Кабинет менеджера: лиды, создание и ведение статуса воронки.
-->
<script setup lang="ts">
import { onMounted, reactive, ref, type Ref } from "vue";
import { useI18n } from "vue-i18n";

import { fetchBranches } from "../../../api/admin";
import { fetchCourses } from "../../../api/academics";
import type { Branch, Course, Lead, LeadStatus } from "../../../api/cabinetTypes";
import { createLead, fetchLeads, updateLead } from "../../../api/crm";
import { resolveErrorKey } from "../../../api/errors";
import DataState from "../../../components/DataState.vue";
import { useUiStore } from "../../../stores/ui";
import { formatDateTime } from "../../../utils/format";

const FUNNEL_STATUSES: readonly LeadStatus[] = ["new", "contacted", "trial", "lost"];

const { t } = useI18n();
const ui = useUiStore();
const leads: Ref<Lead[]> = ref<Lead[]>([]);
const courses: Ref<Course[]> = ref<Course[]>([]);
const branches: Ref<Branch[]> = ref<Branch[]>([]);
const loading: Ref<boolean> = ref<boolean>(true);
const errorKey: Ref<string | null> = ref<string | null>(null);
const actionErrorKey: Ref<string | null> = ref<string | null>(null);
const successKey: Ref<string | null> = ref<string | null>(null);
const showCreate: Ref<boolean> = ref<boolean>(false);
const creating: Ref<boolean> = ref<boolean>(false);
const formName: Ref<string> = ref<string>("");
const formPhone: Ref<string> = ref<string>("");
const formEmail: Ref<string> = ref<string>("");
const formCourseId: Ref<string> = ref<string>("");
const formBranchId: Ref<string> = ref<string>("");
const formComment: Ref<string> = ref<string>("");
const statusDrafts = reactive<Record<string, LeadStatus>>({});
const commentDrafts = reactive<Record<string, string>>({});

/**
 * Загружает лиды, курсы и филиалы.
 *
 * @returns Промис, завершающийся после загрузки или ошибки.
 * @throws Не выбрасывает исключений: ошибки преобразуются в ключ i18n.
 * @remarks Менеджер получает только назначенные ему лиды.
 * @example
 * await loadLeads();
 */
async function loadLeads(): Promise<void> {
  loading.value = true;
  errorKey.value = null;

  try {
    const [leadList, courseList, branchList] = await Promise.all([fetchLeads(), fetchCourses(), fetchBranches()]);
    leads.value = leadList;
    courses.value = courseList;
    branches.value = branchList;

    for (const lead of leadList) {
      statusDrafts[lead.id] = lead.status;
      commentDrafts[lead.id] = lead.comment ?? "";
    }
  } catch (error) {
    errorKey.value = resolveErrorKey(error);
  } finally {
    loading.value = false;
  }
}

/**
 * Создаёт новый лид менеджером.
 *
 * @returns Промис, завершающийся после создания или ошибки.
 * @throws Не выбрасывает исключений: ошибки показываются сообщением.
 * @remarks Нужно указать имя и хотя бы один контакт; пустые поля не отправляются.
 * @example
 * await submitCreate();
 */
async function submitCreate(): Promise<void> {
  actionErrorKey.value = null;
  successKey.value = null;
  const phone: string = formPhone.value.trim();
  const email: string = formEmail.value.trim();

  if (formName.value.trim().length === 0 || (phone.length === 0 && email.length === 0)) {
    actionErrorKey.value = "errors.validation_error";
    return;
  }

  creating.value = true;

  try {
    await createLead({
      name: formName.value.trim(),
      phone: phone || null,
      email: email || null,
      source: "manager",
      course_id: formCourseId.value || null,
      branch_id: formBranchId.value || null,
      comment: formComment.value.trim() || null,
    });
    successKey.value = "cabinet.common.created";
    showCreate.value = false;
    formName.value = "";
    formPhone.value = "";
    formEmail.value = "";
    formCourseId.value = "";
    formBranchId.value = "";
    formComment.value = "";
    await loadLeads();
  } catch (error) {
    actionErrorKey.value = resolveErrorKey(error);
  } finally {
    creating.value = false;
  }
}

/**
 * Сохраняет статус воронки и комментарий лида.
 *
 * @param lead - Лид из списка.
 * @returns Промис, завершающийся после обновления или ошибки.
 * @throws Не выбрасывает исключений: ошибки показываются сообщением.
 * @remarks Решение `accepted`/`rejected` доступно только директору и администратору.
 * @example
 * await saveLead(lead);
 */
async function saveLead(lead: Lead): Promise<void> {
  actionErrorKey.value = null;
  successKey.value = null;

  try {
    await updateLead(lead.id, {
      status: statusDrafts[lead.id] ?? lead.status,
      comment: commentDrafts[lead.id]?.trim() || null,
    });
    successKey.value = "cabinet.common.updated";
    await loadLeads();
  } catch (error) {
    actionErrorKey.value = resolveErrorKey(error);
  }
}

onMounted(() => {
  void loadLeads();
});
</script>

<template>
  <section class="space-y-5">
    <header class="flex flex-wrap items-start justify-between gap-3">
      <div>
        <h1 class="text-2xl font-bold tracking-tight text-slate-900 dark:text-white">
          {{ t("cabinet.manager.leads.title") }}
        </h1>
        <p class="mt-1 text-sm text-slate-600 dark:text-slate-300">
          {{ t("cabinet.manager.leads.subtitle") }}
        </p>
      </div>
      <button type="button" class="cabinet-btn-primary" @click="showCreate = !showCreate">
        {{ showCreate ? t("cabinet.common.cancel") : t("cabinet.manager.leads.create") }}
      </button>
    </header>

    <p
      v-if="actionErrorKey !== null"
      role="alert"
      class="rounded-xl border border-rose-200 bg-rose-50 px-4 py-3 text-sm text-rose-700 dark:border-rose-900/60 dark:bg-rose-950/40 dark:text-rose-300"
    >
      {{ t(actionErrorKey) }}
    </p>
    <p
      v-if="successKey !== null"
      role="status"
      class="rounded-xl border border-emerald-200 bg-emerald-50 px-4 py-3 text-sm text-emerald-700 dark:border-emerald-900/60 dark:bg-emerald-950/40 dark:text-emerald-300"
    >
      {{ t(successKey) }}
    </p>

    <form v-if="showCreate" class="grid gap-4 cabinet-card sm:grid-cols-2" novalidate @submit.prevent="submitCreate">
      <div class="space-y-1">
        <label for="lead-name" class="cabinet-label">{{ t("cabinet.manager.leads.name") }}</label>
        <input id="lead-name" v-model="formName" type="text" class="cabinet-input" />
      </div>
      <div class="space-y-1">
        <label for="lead-phone" class="cabinet-label">{{ t("cabinet.manager.leads.phone") }}</label>
        <input id="lead-phone" v-model="formPhone" type="tel" class="cabinet-input" />
      </div>
      <div class="space-y-1">
        <label for="lead-email" class="cabinet-label">{{ t("cabinet.manager.leads.email") }}</label>
        <input id="lead-email" v-model="formEmail" type="email" class="cabinet-input" />
      </div>
      <div class="space-y-1">
        <label for="lead-course" class="cabinet-label">{{ t("cabinet.manager.leads.course") }}</label>
        <select id="lead-course" v-model="formCourseId" class="cabinet-input">
          <option value="">{{ t("cabinet.common.noCourse") }}</option>
          <option v-for="course in courses" :key="course.id" :value="course.id">{{ course.title }}</option>
        </select>
      </div>
      <div class="space-y-1">
        <label for="lead-branch" class="cabinet-label">{{ t("cabinet.manager.leads.branch") }}</label>
        <select id="lead-branch" v-model="formBranchId" class="cabinet-input">
          <option value="">{{ t("cabinet.common.noBranch") }}</option>
          <option v-for="branch in branches" :key="branch.id" :value="branch.id">{{ branch.name }}</option>
        </select>
      </div>
      <div class="space-y-1">
        <label for="lead-comment" class="cabinet-label">{{ t("cabinet.manager.leads.comment") }}</label>
        <input id="lead-comment" v-model="formComment" type="text" class="cabinet-input" />
      </div>
      <div class="sm:col-span-2">
        <button type="submit" :disabled="creating" class="cabinet-btn-primary">
          {{ creating ? t("cabinet.common.saving") : t("cabinet.common.create") }}
        </button>
      </div>
    </form>

    <DataState
      :loading="loading"
      :error-key="errorKey"
      :empty="leads.length === 0"
      empty-key="cabinet.manager.leads.empty"
      @retry="loadLeads"
    >
      <div class="space-y-4">
        <article v-for="lead in leads" :key="lead.id" class="cabinet-card space-y-3">
          <div class="flex flex-wrap items-start justify-between gap-2">
            <div>
              <h2 class="text-base font-semibold text-slate-900 dark:text-white">{{ lead.name }}</h2>
              <p class="text-xs text-slate-500 dark:text-slate-400">
                <span v-if="lead.phone">{{ lead.phone }}</span>
                <span v-if="lead.phone && lead.email"> · </span>
                <span v-if="lead.email">{{ lead.email }}</span>
              </p>
              <p class="mt-1 text-xs text-slate-500 dark:text-slate-400">
                {{ t(`cabinet.leadSource.${lead.source}`) }} · {{ formatDateTime(lead.created_at, ui.locale) }}
              </p>
            </div>
            <span class="rounded-full bg-indigo-100 px-2.5 py-1 text-xs font-semibold text-indigo-700 dark:bg-indigo-500/20 dark:text-indigo-200">
              {{ t(`cabinet.leadStatus.${lead.status}`) }}
            </span>
          </div>
          <div class="grid gap-3 sm:grid-cols-[180px_1fr_auto] sm:items-end">
            <div class="space-y-1">
              <label :for="`lead-status-${lead.id}`" class="cabinet-label">
                {{ t("cabinet.manager.leads.status") }}
              </label>
              <select :id="`lead-status-${lead.id}`" v-model="statusDrafts[lead.id]" class="cabinet-input">
                <option v-for="status in FUNNEL_STATUSES" :key="status" :value="status">
                  {{ t(`cabinet.leadStatus.${status}`) }}
                </option>
              </select>
            </div>
            <div class="space-y-1">
              <label :for="`lead-comment-${lead.id}`" class="cabinet-label">
                {{ t("cabinet.manager.leads.comment") }}
              </label>
              <input :id="`lead-comment-${lead.id}`" v-model="commentDrafts[lead.id]" type="text" class="cabinet-input" />
            </div>
            <button type="button" class="cabinet-btn-primary px-3 py-2.5 text-xs" @click="saveLead(lead)">
              {{ t("cabinet.common.save") }}
            </button>
          </div>
        </article>
      </div>
    </DataState>
  </section>
</template>
