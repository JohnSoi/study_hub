<!--
  Кабинет преподавателя: задания группы, создание задания и проверка сдач.
-->
<script setup lang="ts">
import { onMounted, reactive, ref, watch, type Ref } from "vue";
import { useI18n } from "vue-i18n";

import {
  createAssignment,
  fetchAssignmentSubmissions,
  fetchGroupAssignments,
  fetchGroups,
  gradeSubmission,
} from "../../../api/academics";
import type { Assignment, Group, Submission } from "../../../api/cabinetTypes";
import { resolveErrorKey } from "../../../api/errors";
import DataState from "../../../components/DataState.vue";
import { useUiStore } from "../../../stores/ui";
import { formatDateTime } from "../../../utils/format";

const { t } = useI18n();
const ui = useUiStore();
const groups: Ref<Group[]> = ref<Group[]>([]);
const selectedGroupId: Ref<string> = ref<string>("");
const assignments: Ref<Assignment[]> = ref<Assignment[]>([]);
const submissions: Ref<Submission[]> = ref<Submission[]>([]);
const selectedAssignmentId: Ref<string> = ref<string>("");
const loading: Ref<boolean> = ref<boolean>(true);
const errorKey: Ref<string | null> = ref<string | null>(null);
const actionErrorKey: Ref<string | null> = ref<string | null>(null);
const successKey: Ref<string | null> = ref<string | null>(null);
const creating: Ref<boolean> = ref<boolean>(false);
const formTitle: Ref<string> = ref<string>("");
const formDescription: Ref<string> = ref<string>("");
const formDueAt: Ref<string> = ref<string>("");
const formMaxScore: Ref<string> = ref<string>("100");
const formAllowLate: Ref<boolean> = ref<boolean>(false);
const grades = reactive<Record<string, string>>({});
const feedbacks = reactive<Record<string, string>>({});

/**
 * Загружает группы преподавателя и задания выбранной группы.
 *
 * @returns Промис, завершающийся после загрузки или ошибки.
 * @throws Не выбрасывает исключений: ошибки преобразуются в ключ i18n.
 * @remarks После выбора группы подгружаются её задания.
 * @example
 * await loadInitial();
 */
async function loadInitial(): Promise<void> {
  loading.value = true;
  errorKey.value = null;

  try {
    groups.value = await fetchGroups();

    if (groups.value.length > 0) {
      selectedGroupId.value = groups.value[0].id;
      await loadAssignments();
    }
  } catch (error) {
    errorKey.value = resolveErrorKey(error);
  } finally {
    loading.value = false;
  }
}

/**
 * Загружает задания выбранной группы.
 *
 * @returns Промис, завершающийся после загрузки или ошибки.
 * @throws Не выбрасывает исключений: ошибки показываются сообщением.
 * @remarks Сбрасывает выбранное задание и список сдач.
 * @example
 * await loadAssignments();
 */
async function loadAssignments(): Promise<void> {
  if (selectedGroupId.value.length === 0) {
    assignments.value = [];
    return;
  }

  actionErrorKey.value = null;

  try {
    assignments.value = await fetchGroupAssignments(selectedGroupId.value);
    selectedAssignmentId.value = "";
    submissions.value = [];
  } catch (error) {
    actionErrorKey.value = resolveErrorKey(error);
  }
}

/**
 * Создаёт новое задание в выбранной группе.
 *
 * @returns Промис, завершающийся после создания или ошибки.
 * @throws Не выбрасывает исключений: ошибки показываются сообщением.
 * @remarks Срок сдачи переводится из локального времени в ISO 8601.
 * @example
 * await submitAssignmentCreate();
 */
async function submitAssignmentCreate(): Promise<void> {
  actionErrorKey.value = null;
  successKey.value = null;
  const maxScore: number = Number(formMaxScore.value);

  if (formTitle.value.trim().length === 0 || formDueAt.value.length === 0 || !Number.isFinite(maxScore) || maxScore <= 0) {
    actionErrorKey.value = "errors.validation_error";
    return;
  }

  creating.value = true;

  try {
    await createAssignment(selectedGroupId.value, {
      title: formTitle.value.trim(),
      description: formDescription.value.trim() || null,
      due_at: new Date(formDueAt.value).toISOString(),
      max_score: Math.round(maxScore),
      allow_late: formAllowLate.value,
    });
    successKey.value = "cabinet.common.created";
    formTitle.value = "";
    formDescription.value = "";
    formDueAt.value = "";
    await loadAssignments();
  } catch (error) {
    actionErrorKey.value = resolveErrorKey(error);
  } finally {
    creating.value = false;
  }
}

/**
 * Загружает сдачи выбранного задания.
 *
 * @param assignment - Задание из списка.
 * @returns Промис, завершающийся после загрузки или ошибки.
 * @throws Не выбрасывает исключений: ошибки показываются сообщением.
 * @remarks Заполняет поля оценки текущими значениями.
 * @example
 * await openSubmissions(assignment);
 */
async function openSubmissions(assignment: Assignment): Promise<void> {
  actionErrorKey.value = null;
  selectedAssignmentId.value = assignment.id;

  try {
    submissions.value = await fetchAssignmentSubmissions(assignment.id);

    for (const submission of submissions.value) {
      grades[submission.id] = submission.score !== null ? String(submission.score) : "";
      feedbacks[submission.id] = submission.feedback ?? "";
    }
  } catch (error) {
    actionErrorKey.value = resolveErrorKey(error);
  }
}

/**
 * Выставляет оценку по сдаче задания.
 *
 * @param submission - Сдача из списка.
 * @returns Промис, завершающийся после сохранения или ошибки.
 * @throws Не выбрасывает исключений: ошибки показываются сообщением.
 * @remarks Балл проверяется backend в пределах `0..max_score`.
 * @example
 * await submitGrade(submission);
 */
async function submitGrade(submission: Submission): Promise<void> {
  actionErrorKey.value = null;
  successKey.value = null;
  const score: number = Number(grades[submission.id]);

  if (!Number.isFinite(score)) {
    actionErrorKey.value = "errors.validation_error";
    return;
  }

  try {
    await gradeSubmission(submission.id, {
      score: Math.round(score),
      feedback: feedbacks[submission.id]?.trim() || null,
    });
    successKey.value = "cabinet.common.updated";
    const assignment: Assignment | undefined = assignments.value.find(
      (item: Assignment) => item.id === selectedAssignmentId.value,
    );

    if (assignment !== undefined) {
      await openSubmissions(assignment);
    }
  } catch (error) {
    actionErrorKey.value = resolveErrorKey(error);
  }
}

onMounted(() => {
  void loadInitial();
});

watch(selectedGroupId, () => {
  void loadAssignments();
});
</script>

<template>
  <section class="space-y-5">
    <header>
      <h1 class="text-2xl font-bold tracking-tight text-slate-900 dark:text-white">
        {{ t("cabinet.teacher.assignments.title") }}
      </h1>
      <p class="mt-1 text-sm text-slate-600 dark:text-slate-300">
        {{ t("cabinet.teacher.assignments.subtitle") }}
      </p>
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

    <DataState
      :loading="loading"
      :error-key="errorKey"
      :empty="groups.length === 0"
      empty-key="cabinet.lessons.noGroups"
      @retry="loadInitial"
    >
      <div class="space-y-5">
        <div class="cabinet-card">
          <label for="assignment-group" class="cabinet-label">{{ t("cabinet.lessons.group") }}</label>
          <select id="assignment-group" v-model="selectedGroupId" class="cabinet-input mt-1 max-w-md">
            <option v-for="group in groups" :key="group.id" :value="group.id">{{ group.title }}</option>
          </select>
        </div>

        <form class="grid gap-4 cabinet-card sm:grid-cols-2" novalidate @submit.prevent="submitAssignmentCreate">
          <h2 class="text-lg font-semibold text-slate-900 sm:col-span-2 dark:text-white">
            {{ t("cabinet.teacher.assignments.createTitle") }}
          </h2>
          <div class="space-y-1">
            <label for="assignment-title" class="cabinet-label">{{ t("cabinet.teacher.assignments.name") }}</label>
            <input id="assignment-title" v-model="formTitle" type="text" class="cabinet-input" />
          </div>
          <div class="space-y-1">
            <label for="assignment-due" class="cabinet-label">{{ t("cabinet.teacher.assignments.dueAt") }}</label>
            <input id="assignment-due" v-model="formDueAt" type="datetime-local" class="cabinet-input" />
          </div>
          <div class="space-y-1">
            <label for="assignment-max" class="cabinet-label">{{ t("cabinet.teacher.assignments.maxScore") }}</label>
            <input id="assignment-max" v-model="formMaxScore" type="number" min="1" class="cabinet-input" />
          </div>
          <div class="space-y-1">
            <label for="assignment-desc" class="cabinet-label">{{ t("cabinet.teacher.assignments.description") }}</label>
            <input id="assignment-desc" v-model="formDescription" type="text" class="cabinet-input" />
          </div>
          <label class="flex items-center gap-2 text-sm text-slate-700 sm:col-span-2 dark:text-slate-200">
            <input v-model="formAllowLate" type="checkbox" class="h-4 w-4 rounded border-slate-300" />
            {{ t("cabinet.teacher.assignments.allowLate") }}
          </label>
          <div class="sm:col-span-2">
            <button type="submit" :disabled="creating" class="cabinet-btn-primary">
              {{ creating ? t("cabinet.common.saving") : t("cabinet.common.create") }}
            </button>
          </div>
        </form>

        <div v-if="assignments.length > 0" class="grid gap-3">
          <article v-for="assignment in assignments" :key="assignment.id" class="cabinet-card space-y-2">
            <div class="flex flex-wrap items-start justify-between gap-2">
              <div>
                <h3 class="text-base font-semibold text-slate-900 dark:text-white">{{ assignment.title }}</h3>
                <p class="text-xs text-slate-500 dark:text-slate-400">
                  {{ t("cabinet.teacher.assignments.dueValue", { date: formatDateTime(assignment.due_at, ui.locale) }) }}
                  · {{ t("cabinet.teacher.assignments.scoreValue", { score: assignment.max_score }) }}
                </p>
              </div>
              <button type="button" class="cabinet-btn-secondary px-3 py-1.5 text-xs" @click="openSubmissions(assignment)">
                {{ t("cabinet.teacher.assignments.submissions") }}
              </button>
            </div>
            <p v-if="assignment.description" class="text-sm text-slate-600 dark:text-slate-300">
              {{ assignment.description }}
            </p>
          </article>
        </div>
        <p v-else class="text-sm text-slate-500 dark:text-slate-400">
          {{ t("cabinet.teacher.assignments.empty") }}
        </p>

        <section v-if="selectedAssignmentId.length > 0" class="space-y-3">
          <h2 class="text-lg font-semibold text-slate-900 dark:text-white">
            {{ t("cabinet.teacher.assignments.submissionsTitle") }}
          </h2>
          <div v-if="submissions.length > 0" class="space-y-3">
            <article v-for="submission in submissions" :key="submission.id" class="cabinet-card space-y-3">
              <div class="flex flex-wrap items-center justify-between gap-2 text-sm">
                <span class="font-mono text-xs text-slate-500 dark:text-slate-400">
                  {{ submission.student_id.slice(0, 8) }}
                </span>
                <span class="text-xs text-slate-500 dark:text-slate-400">
                  {{ formatDateTime(submission.submitted_at, ui.locale) }} ·
                  {{ t(`cabinet.submissionStatus.${submission.status}`) }}
                </span>
              </div>
              <p v-if="submission.text_answer" class="whitespace-pre-line text-sm text-slate-700 dark:text-slate-200">
                {{ submission.text_answer }}
              </p>
              <p v-if="submission.original_filename" class="text-xs text-slate-500 dark:text-slate-400">
                {{ submission.original_filename }}
              </p>
              <div class="grid gap-3 sm:grid-cols-[120px_1fr_auto] sm:items-end">
                <div class="space-y-1">
                  <label :for="`score-${submission.id}`" class="cabinet-label">
                    {{ t("cabinet.teacher.assignments.score") }}
                  </label>
                  <input :id="`score-${submission.id}`" v-model="grades[submission.id]" type="number" class="cabinet-input" />
                </div>
                <div class="space-y-1">
                  <label :for="`feedback-${submission.id}`" class="cabinet-label">
                    {{ t("cabinet.teacher.assignments.feedback") }}
                  </label>
                  <input :id="`feedback-${submission.id}`" v-model="feedbacks[submission.id]" type="text" class="cabinet-input" />
                </div>
                <button type="button" class="cabinet-btn-primary px-3 py-2.5 text-xs" @click="submitGrade(submission)">
                  {{ t("cabinet.teacher.assignments.grade") }}
                </button>
              </div>
            </article>
          </div>
          <p v-else class="text-sm text-slate-500 dark:text-slate-400">
            {{ t("cabinet.teacher.assignments.noSubmissions") }}
          </p>
        </section>
      </div>
    </DataState>
  </section>
</template>
