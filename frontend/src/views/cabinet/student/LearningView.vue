<!--
  Кабинет студента: учебные материалы, задания и тесты группы.
-->
<script setup lang="ts">
import { onMounted, reactive, ref, watch, type Ref } from "vue";
import { useI18n } from "vue-i18n";

import {
  downloadMaterial,
  fetchCalendar,
  fetchGroupAssignments,
  fetchGroupMaterials,
  fetchGroupQuizzes,
  fetchOwnSubmission,
  startQuizAttempt,
  submitAssignment,
  submitQuizAttempt,
} from "../../../api/academics";
import type {
  Assignment,
  Material,
  Quiz,
  QuizAttemptResult,
  QuizAttemptStart,
  Submission,
} from "../../../api/cabinetTypes";
import { extractApiError, resolveErrorKey } from "../../../api/errors";
import DataState from "../../../components/DataState.vue";
import { useUiStore } from "../../../stores/ui";
import { formatDateTime } from "../../../utils/format";
import { saveBlobFile } from "../../../utils/download";

interface StudentGroupOption {
  id: string;
  title: string;
  courseTitle: string;
}

const { t } = useI18n();
const ui = useUiStore();
const groups: Ref<StudentGroupOption[]> = ref<StudentGroupOption[]>([]);
const selectedGroupId: Ref<string> = ref<string>("");
const materials: Ref<Material[]> = ref<Material[]>([]);
const assignments: Ref<Assignment[]> = ref<Assignment[]>([]);
const quizzes: Ref<Quiz[]> = ref<Quiz[]>([]);
const loading: Ref<boolean> = ref<boolean>(true);
const errorKey: Ref<string | null> = ref<string | null>(null);
const actionErrorKey: Ref<string | null> = ref<string | null>(null);
const successKey: Ref<string | null> = ref<string | null>(null);
const activeAttempt: Ref<QuizAttemptStart | null> = ref<QuizAttemptStart | null>(null);
const attemptResult: Ref<QuizAttemptResult | null> = ref<QuizAttemptResult | null>(null);
const answers = reactive<Record<string, string | string[]>>({});
const answerDrafts = reactive<Record<string, string>>({});
const submissions = reactive<Record<string, Submission | null>>({});

/**
 * Загружает группы студента через календарные события.
 *
 * @returns Промис, завершающийся после загрузки или ошибки.
 * @throws Не выбрасывает исключений: ошибки преобразуются в ключ i18n.
 * @remarks Уникальные группы извлекаются из событий за широкий диапазон дат.
 * @example
 * await loadGroups();
 */
async function loadGroups(): Promise<void> {
  loading.value = true;
  errorKey.value = null;
  const now: number = Date.now();
  const from: string = new Date(now - 365 * 86400000).toISOString().slice(0, 10);
  const to: string = new Date(now + 365 * 86400000).toISOString().slice(0, 10);

  try {
    const events = await fetchCalendar(from, to);
    const map = new Map<string, StudentGroupOption>();

    for (const event of events) {
      if (!map.has(event.group_id)) {
        map.set(event.group_id, {
          id: event.group_id,
          title: event.group_title,
          courseTitle: event.course_title,
        });
      }
    }

    groups.value = Array.from(map.values());

    if (groups.value.length > 0) {
      selectedGroupId.value = groups.value[0].id;
      await loadContent();
    }
  } catch (error) {
    errorKey.value = resolveErrorKey(error);
  } finally {
    loading.value = false;
  }
}

/**
 * Загружает материалы, задания и тесты выбранной группы.
 *
 * @returns Промис, завершающийся после загрузки или ошибки.
 * @throws Не выбрасывает исключений: ошибки показываются сообщением.
 * @remarks Сбрасывает активную попытку теста и результаты.
 * @example
 * await loadContent();
 */
async function loadContent(): Promise<void> {
  if (selectedGroupId.value.length === 0) {
    return;
  }

  actionErrorKey.value = null;
  activeAttempt.value = null;
  attemptResult.value = null;

  try {
    const [materialList, assignmentList, quizList] = await Promise.all([
      fetchGroupMaterials(selectedGroupId.value),
      fetchGroupAssignments(selectedGroupId.value),
      fetchGroupQuizzes(selectedGroupId.value),
    ]);
    materials.value = materialList;
    assignments.value = assignmentList;
    quizzes.value = quizList;
  } catch (error) {
    actionErrorKey.value = resolveErrorKey(error);
  }
}

/**
 * Скачивает файл материала через авторизованный запрос.
 *
 * @param material - Материал типа `file`.
 * @returns Промис, завершающийся после сохранения файла или ошибки.
 * @throws Не выбрасывает исключений: ошибки показываются сообщением.
 * @remarks Имя файла берётся из `original_filename` или названия материала.
 * @example
 * await download(material);
 */
async function download(material: Material): Promise<void> {
  actionErrorKey.value = null;

  try {
    const blob: Blob = await downloadMaterial(material.id);
    saveBlobFile(blob, material.original_filename ?? material.title);
  } catch (error) {
    actionErrorKey.value = resolveErrorKey(error);
  }
}

/**
 * Отправляет текстовый ответ студента на задание.
 *
 * @param assignment - Задание из списка.
 * @returns Промис, завершающийся после отправки или ошибки.
 * @throws Не выбрасывает исключений: ошибки показываются сообщением.
 * @remarks Текст ответа передаётся multipart-полем `text_answer`.
 * @example
 * await sendSubmission(assignment);
 */
async function sendSubmission(assignment: Assignment): Promise<void> {
  actionErrorKey.value = null;
  successKey.value = null;
  const text: string = answerDrafts[assignment.id]?.trim() ?? "";

  if (text.length === 0) {
    actionErrorKey.value = "errors.validation_error";
    return;
  }

  const form = new FormData();
  form.append("text_answer", text);

  try {
    submissions[assignment.id] = await submitAssignment(assignment.id, form);
    successKey.value = "cabinet.student.learning.submitted";
    answerDrafts[assignment.id] = "";
  } catch (error) {
    actionErrorKey.value = resolveErrorKey(error);
  }
}

/**
 * Загружает существующую сдачу студента по заданию.
 *
 * @param assignment - Задание из списка.
 * @returns Промис, завершающийся после загрузки или ошибки.
 * @throws Не выбрасывает исключений: отсутствие сдачи считается пустым результатом.
 * @example
 * await loadSubmission(assignment);
 */
async function loadSubmission(assignment: Assignment): Promise<void> {
  actionErrorKey.value = null;

  try {
    submissions[assignment.id] = await fetchOwnSubmission(assignment.id);
  } catch (error) {
    const info = extractApiError(error);

    if (info.status === 404 || info.code === "not_found") {
      submissions[assignment.id] = null;
    } else {
      actionErrorKey.value = resolveErrorKey(error);
    }
  }
}

/**
 * Стартует попытку прохождения теста или возобновляет активную.
 *
 * @param quiz - Тест из списка.
 * @returns Промис, завершающийся после старта или ошибки.
 * @throws Не выбрасывает исключений: ошибки показываются сообщением.
 * @remarks Для каждого вопроса инициализируется пустой ответ.
 * @example
 * await startQuiz(quiz);
 */
async function startQuiz(quiz: Quiz): Promise<void> {
  actionErrorKey.value = null;
  successKey.value = null;
  attemptResult.value = null;

  try {
    const attempt: QuizAttemptStart = await startQuizAttempt(quiz.id);
    activeAttempt.value = attempt;

    for (const question of attempt.questions) {
      answers[question.id] = question.type === "multiple_choice" ? [] : "";
    }
  } catch (error) {
    actionErrorKey.value = resolveErrorKey(error);
  }
}

/**
 * Отправляет ответы активной попытки теста.
 *
 * @returns Промис, завершающийся после проверки или ошибки.
 * @throws Не выбрасывает исключений: ошибки показываются сообщением.
 * @remarks После проверки показывается процент и признак прохождения.
 * @example
 * await sendQuiz();
 */
async function sendQuiz(): Promise<void> {
  if (activeAttempt.value === null) {
    return;
  }

  actionErrorKey.value = null;
  successKey.value = null;

  try {
    attemptResult.value = await submitQuizAttempt(activeAttempt.value.id, { ...answers });
    activeAttempt.value = null;
  } catch (error) {
    actionErrorKey.value = resolveErrorKey(error);
  }
}

onMounted(() => {
  void loadGroups();
});

watch(selectedGroupId, () => {
  void loadContent();
});
</script>

<template>
  <section class="space-y-5">
    <header>
      <h1 class="text-2xl font-bold tracking-tight text-slate-900 dark:text-white">
        {{ t("cabinet.student.learning.title") }}
      </h1>
      <p class="mt-1 text-sm text-slate-600 dark:text-slate-300">
        {{ t("cabinet.student.learning.subtitle") }}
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
      empty-key="cabinet.student.learning.noGroups"
      @retry="loadGroups"
    >
      <div class="space-y-5">
        <div class="cabinet-card">
          <label for="learning-group" class="cabinet-label">{{ t("cabinet.lessons.group") }}</label>
          <select id="learning-group" v-model="selectedGroupId" class="cabinet-input mt-1 max-w-md">
            <option v-for="group in groups" :key="group.id" :value="group.id">
              {{ group.courseTitle }} — {{ group.title }}
            </option>
          </select>
        </div>

        <section class="space-y-3">
          <h2 class="text-lg font-semibold text-slate-900 dark:text-white">
            {{ t("cabinet.student.learning.materials") }}
          </h2>
          <div v-if="materials.length > 0" class="grid gap-3 md:grid-cols-2">
            <article v-for="material in materials" :key="material.id" class="cabinet-card space-y-2">
              <div class="flex flex-wrap items-start justify-between gap-2">
                <h3 class="text-base font-semibold text-slate-900 dark:text-white">{{ material.title }}</h3>
                <span class="rounded-full bg-slate-100 px-2.5 py-1 text-xs font-semibold text-slate-600 dark:bg-slate-800 dark:text-slate-300">
                  {{ t(`cabinet.materialType.${material.type}`) }}
                </span>
              </div>
              <p v-if="material.type === 'text' && material.content" class="whitespace-pre-line text-sm text-slate-600 dark:text-slate-300">
                {{ material.content }}
              </p>
              <a
                v-if="material.type === 'link' && material.content"
                :href="material.content"
                target="_blank"
                rel="noreferrer"
                class="text-sm font-semibold text-indigo-600 underline dark:text-indigo-300"
              >
                {{ material.content }}
              </a>
              <button
                v-if="material.type === 'file'"
                type="button"
                class="cabinet-btn-secondary px-3 py-1.5 text-xs"
                @click="download(material)"
              >
                {{ t("cabinet.student.learning.download", { name: material.original_filename ?? material.title }) }}
              </button>
            </article>
          </div>
          <p v-else class="text-sm text-slate-500 dark:text-slate-400">
            {{ t("cabinet.student.learning.noMaterials") }}
          </p>
        </section>

        <section class="space-y-3">
          <h2 class="text-lg font-semibold text-slate-900 dark:text-white">
            {{ t("cabinet.student.learning.assignments") }}
          </h2>
          <div v-if="assignments.length > 0" class="space-y-3">
            <article v-for="assignment in assignments" :key="assignment.id" class="cabinet-card space-y-3">
              <div class="flex flex-wrap items-start justify-between gap-2">
                <div>
                  <h3 class="text-base font-semibold text-slate-900 dark:text-white">{{ assignment.title }}</h3>
                  <p class="text-xs text-slate-500 dark:text-slate-400">
                    {{ t("cabinet.teacher.assignments.dueValue", { date: formatDateTime(assignment.due_at, ui.locale) }) }}
                    · {{ t("cabinet.teacher.assignments.scoreValue", { score: assignment.max_score }) }}
                  </p>
                </div>
                <button type="button" class="cabinet-btn-secondary px-3 py-1.5 text-xs" @click="loadSubmission(assignment)">
                  {{ t("cabinet.student.learning.mySubmission") }}
                </button>
              </div>
              <p v-if="assignment.description" class="text-sm text-slate-600 dark:text-slate-300">
                {{ assignment.description }}
              </p>
              <div v-if="submissions[assignment.id]" class="rounded-xl bg-slate-50 p-3 text-sm dark:bg-slate-800/60">
                <p class="text-slate-700 dark:text-slate-200">
                  {{ t(`cabinet.submissionStatus.${submissions[assignment.id]?.status}`) }}
                  <span v-if="submissions[assignment.id]?.score !== null">
                    · {{ t("cabinet.student.learning.score", { score: submissions[assignment.id]?.score, max: assignment.max_score }) }}
                  </span>
                </p>
                <p v-if="submissions[assignment.id]?.feedback" class="mt-1 text-xs text-slate-500 dark:text-slate-400">
                  {{ submissions[assignment.id]?.feedback }}
                </p>
              </div>
              <div class="space-y-1">
                <label :for="`answer-${assignment.id}`" class="cabinet-label">
                  {{ t("cabinet.student.learning.answer") }}
                </label>
                <input :id="`answer-${assignment.id}`" v-model="answerDrafts[assignment.id]" type="text" class="cabinet-input" />
              </div>
              <button type="button" class="cabinet-btn-primary px-3 py-1.5 text-xs" @click="sendSubmission(assignment)">
                {{ t("cabinet.student.learning.submitAssignment") }}
              </button>
            </article>
          </div>
          <p v-else class="text-sm text-slate-500 dark:text-slate-400">
            {{ t("cabinet.student.learning.noAssignments") }}
          </p>
        </section>

        <section class="space-y-3">
          <h2 class="text-lg font-semibold text-slate-900 dark:text-white">
            {{ t("cabinet.student.learning.quizzes") }}
          </h2>
          <div v-if="quizzes.length > 0" class="grid gap-3 md:grid-cols-2">
            <article v-for="quiz in quizzes" :key="quiz.id" class="cabinet-card space-y-2">
              <h3 class="text-base font-semibold text-slate-900 dark:text-white">{{ quiz.title }}</h3>
              <p v-if="quiz.description" class="text-sm text-slate-600 dark:text-slate-300">{{ quiz.description }}</p>
              <p class="text-xs text-slate-500 dark:text-slate-400">
                {{ t("cabinet.teacher.quizzes.params", { attempts: quiz.max_attempts, passing: quiz.passing_score }) }}
              </p>
              <button type="button" class="cabinet-btn-primary px-3 py-1.5 text-xs" @click="startQuiz(quiz)">
                {{ t("cabinet.student.learning.startQuiz") }}
              </button>
            </article>
          </div>
          <p v-else class="text-sm text-slate-500 dark:text-slate-400">
            {{ t("cabinet.student.learning.noQuizzes") }}
          </p>
        </section>

        <section v-if="activeAttempt" class="cabinet-card space-y-4">
          <h2 class="text-lg font-semibold text-slate-900 dark:text-white">
            {{ t("cabinet.student.learning.attemptTitle", { number: activeAttempt.attempt_number }) }}
          </h2>
          <p class="text-xs text-slate-500 dark:text-slate-400">
            {{ t("cabinet.student.learning.attemptUntil", { date: formatDateTime(activeAttempt.expires_at, ui.locale) }) }}
          </p>
          <div v-for="question in activeAttempt.questions" :key="question.id" class="space-y-2 rounded-xl border border-slate-200 p-3 dark:border-slate-800">
            <p class="text-sm font-medium text-slate-900 dark:text-white">
              {{ question.text }} ({{ t("cabinet.teacher.quizzes.pointsValue", { points: question.points }) }})
            </p>
            <template v-if="question.type === 'single_choice'">
              <label v-for="option in question.options ?? []" :key="option" class="flex items-center gap-2 text-sm text-slate-700 dark:text-slate-200">
                <input v-model="answers[question.id]" type="radio" :value="option" :name="question.id" />
                {{ option }}
              </label>
            </template>
            <template v-else-if="question.type === 'multiple_choice'">
              <label v-for="option in question.options ?? []" :key="option" class="flex items-center gap-2 text-sm text-slate-700 dark:text-slate-200">
                <input v-model="answers[question.id]" type="checkbox" :value="option" />
                {{ option }}
              </label>
            </template>
            <input
              v-else
              v-model="answers[question.id]"
              type="text"
              class="cabinet-input"
              :placeholder="t('cabinet.student.learning.answer')"
            />
          </div>
          <button type="button" class="cabinet-btn-primary" @click="sendQuiz">
            {{ t("cabinet.student.learning.finishQuiz") }}
          </button>
        </section>

        <p
          v-if="attemptResult"
          role="status"
          class="rounded-xl border border-emerald-200 bg-emerald-50 px-4 py-3 text-sm text-emerald-700 dark:border-emerald-900/60 dark:bg-emerald-950/40 dark:text-emerald-300"
        >
          {{ t("cabinet.student.learning.quizResult", {
            percent: attemptResult.score_percent ?? 0,
            passed: attemptResult.passed ? t("cabinet.student.learning.passed") : t("cabinet.student.learning.failed"),
          }) }}
        </p>
      </div>
    </DataState>
  </section>
</template>
