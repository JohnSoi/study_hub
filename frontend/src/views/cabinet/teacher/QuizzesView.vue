<!--
  Кабинет преподавателя: тесты группы, вопросы, публикация и структура тестов.
-->
<script setup lang="ts">
import { onMounted, ref, watch, type Ref } from "vue";
import { useI18n } from "vue-i18n";

import {
  addQuizQuestion,
  createQuiz,
  fetchGroupQuizzes,
  fetchGroups,
  fetchQuizDetail,
  updateQuiz,
} from "../../../api/academics";
import type { Group, QuestionType, Quiz, QuizDetail } from "../../../api/cabinetTypes";
import { resolveErrorKey } from "../../../api/errors";
import DataState from "../../../components/DataState.vue";

const QUESTION_TYPES: readonly QuestionType[] = ["single_choice", "multiple_choice", "short_text"];

const { t } = useI18n();
const groups: Ref<Group[]> = ref<Group[]>([]);
const selectedGroupId: Ref<string> = ref<string>("");
const quizzes: Ref<Quiz[]> = ref<Quiz[]>([]);
const selectedQuiz: Ref<QuizDetail | null> = ref<QuizDetail | null>(null);
const loading: Ref<boolean> = ref<boolean>(true);
const errorKey: Ref<string | null> = ref<string | null>(null);
const actionErrorKey: Ref<string | null> = ref<string | null>(null);
const successKey: Ref<string | null> = ref<string | null>(null);
const formTitle: Ref<string> = ref<string>("");
const formMaxAttempts: Ref<string> = ref<string>("1");
const formPassingScore: Ref<string> = ref<string>("60");
const questionType: Ref<QuestionType> = ref<QuestionType>("single_choice");
const questionText: Ref<string> = ref<string>("");
const questionOptions: Ref<string> = ref<string>("");
const questionAnswer: Ref<string> = ref<string>("");
const questionPoints: Ref<string> = ref<string>("1");

/**
 * Загружает группы и тесты выбранной группы.
 *
 * @returns Промис, завершающийся после загрузки или ошибки.
 * @throws Не выбрасывает исключений: ошибки преобразуются в ключ i18n.
 * @remarks После выбора группы подгружаются её тесты.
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
      await loadQuizzes();
    }
  } catch (error) {
    errorKey.value = resolveErrorKey(error);
  } finally {
    loading.value = false;
  }
}

/**
 * Загружает тесты выбранной группы.
 *
 * @returns Промис, завершающийся после загрузки или ошибки.
 * @throws Не выбрасывает исключений: ошибки показываются сообщением.
 * @remarks Сбрасывает выбранный тест.
 * @example
 * await loadQuizzes();
 */
async function loadQuizzes(): Promise<void> {
  if (selectedGroupId.value.length === 0) {
    quizzes.value = [];
    return;
  }

  actionErrorKey.value = null;

  try {
    quizzes.value = await fetchGroupQuizzes(selectedGroupId.value);
    selectedQuiz.value = null;
  } catch (error) {
    actionErrorKey.value = resolveErrorKey(error);
  }
}

/**
 * Создаёт новый тест в выбранной группе.
 *
 * @returns Промис, завершающийся после создания или ошибки.
 * @throws Не выбрасывает исключений: ошибки показываются сообщением.
 * @remarks Числовые параметры проверяются на конечность и положительность.
 * @example
 * await submitQuizCreate();
 */
async function submitQuizCreate(): Promise<void> {
  actionErrorKey.value = null;
  successKey.value = null;
  const maxAttempts: number = Number(formMaxAttempts.value);
  const passingScore: number = Number(formPassingScore.value);

  if (
    formTitle.value.trim().length === 0 ||
    !Number.isFinite(maxAttempts) ||
    maxAttempts <= 0 ||
    !Number.isFinite(passingScore) ||
    passingScore < 0 ||
    passingScore > 100
  ) {
    actionErrorKey.value = "errors.validation_error";
    return;
  }

  try {
    const created: Quiz = await createQuiz(selectedGroupId.value, {
      title: formTitle.value.trim(),
      max_attempts: Math.round(maxAttempts),
      passing_score: Math.round(passingScore),
    });
    successKey.value = "cabinet.common.created";
    formTitle.value = "";
    await loadQuizzes();
    await openQuiz(created);
  } catch (error) {
    actionErrorKey.value = resolveErrorKey(error);
  }
}

/**
 * Открывает тест для просмотра вопросов.
 *
 * @param quiz - Тест из списка.
 * @returns Промис, завершающийся после загрузки или ошибки.
 * @throws Не выбрасывает исключений: ошибки показываются сообщением.
 * @remarks Загружает детальную карточку `/quizzes/{id}`.
 * @example
 * await openQuiz(quiz);
 */
async function openQuiz(quiz: Quiz): Promise<void> {
  actionErrorKey.value = null;

  try {
    selectedQuiz.value = await fetchQuizDetail(quiz.id);
  } catch (error) {
    actionErrorKey.value = resolveErrorKey(error);
  }
}

/**
 * Добавляет вопрос в выбранный черновик теста.
 *
 * @returns Промис, завершающийся после добавления или ошибки.
 * @throws Не выбрасывает исключений: ошибки показываются сообщением.
 * @remarks Варианты и несколько правильных ответов разделяются запятой.
 * @example
 * await submitQuestion();
 */
async function submitQuestion(): Promise<void> {
  if (selectedQuiz.value === null) {
    return;
  }

  actionErrorKey.value = null;
  successKey.value = null;
  const points: number = Number(questionPoints.value);

  if (questionText.value.trim().length === 0 || !Number.isFinite(points) || points <= 0) {
    actionErrorKey.value = "errors.validation_error";
    return;
  }

  const options: string[] = questionOptions.value
    .split(",")
    .map((item: string) => item.trim())
    .filter((item: string) => item.length > 0);
  const answers: string[] = questionAnswer.value
    .split(",")
    .map((item: string) => item.trim())
    .filter((item: string) => item.length > 0);
  const isChoice: boolean = questionType.value !== "short_text";

  try {
    await addQuizQuestion(selectedQuiz.value.id, {
      type: questionType.value,
      text: questionText.value.trim(),
      options: isChoice ? options : null,
      correct_answer: questionType.value === "multiple_choice" ? answers : (answers[0] ?? ""),
      points: Math.round(points),
    });
    successKey.value = "cabinet.common.created";
    questionText.value = "";
    questionOptions.value = "";
    questionAnswer.value = "";
    selectedQuiz.value = await fetchQuizDetail(selectedQuiz.value.id);
  } catch (error) {
    actionErrorKey.value = resolveErrorKey(error);
  }
}

/**
 * Публикует выбранный тест.
 *
 * @returns Промис, завершающийся после публикации или ошибки.
 * @throws Не выбрасывает исключений: ошибки показываются сообщением.
 * @remarks Публикация требует наличия хотя бы одного вопроса.
 * @example
 * await publishSelected();
 */
async function publishSelected(): Promise<void> {
  if (selectedQuiz.value === null) {
    return;
  }

  actionErrorKey.value = null;
  successKey.value = null;

  try {
    await updateQuiz(selectedQuiz.value.id, { status: "published" });
    successKey.value = "cabinet.common.updated";
    selectedQuiz.value = await fetchQuizDetail(selectedQuiz.value.id);
    await loadQuizzes();
  } catch (error) {
    actionErrorKey.value = resolveErrorKey(error);
  }
}

onMounted(() => {
  void loadInitial();
});

watch(selectedGroupId, () => {
  void loadQuizzes();
});
</script>

<template>
  <section class="space-y-5">
    <header>
      <h1 class="text-2xl font-bold tracking-tight text-slate-900 dark:text-white">
        {{ t("cabinet.teacher.quizzes.title") }}
      </h1>
      <p class="mt-1 text-sm text-slate-600 dark:text-slate-300">{{ t("cabinet.teacher.quizzes.subtitle") }}</p>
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
          <label for="quiz-group" class="cabinet-label">{{ t("cabinet.lessons.group") }}</label>
          <select id="quiz-group" v-model="selectedGroupId" class="cabinet-input mt-1 max-w-md">
            <option v-for="group in groups" :key="group.id" :value="group.id">{{ group.title }}</option>
          </select>
        </div>

        <form class="grid gap-4 cabinet-card sm:grid-cols-3" novalidate @submit.prevent="submitQuizCreate">
          <h2 class="text-lg font-semibold text-slate-900 sm:col-span-3 dark:text-white">
            {{ t("cabinet.teacher.quizzes.createTitle") }}
          </h2>
          <div class="space-y-1">
            <label for="quiz-title" class="cabinet-label">{{ t("cabinet.teacher.quizzes.name") }}</label>
            <input id="quiz-title" v-model="formTitle" type="text" class="cabinet-input" />
          </div>
          <div class="space-y-1">
            <label for="quiz-attempts" class="cabinet-label">{{ t("cabinet.teacher.quizzes.maxAttempts") }}</label>
            <input id="quiz-attempts" v-model="formMaxAttempts" type="number" min="1" class="cabinet-input" />
          </div>
          <div class="space-y-1">
            <label for="quiz-passing" class="cabinet-label">{{ t("cabinet.teacher.quizzes.passingScore") }}</label>
            <input id="quiz-passing" v-model="formPassingScore" type="number" min="0" max="100" class="cabinet-input" />
          </div>
          <div class="sm:col-span-3">
            <button type="submit" class="cabinet-btn-primary">{{ t("cabinet.common.create") }}</button>
          </div>
        </form>

        <div v-if="quizzes.length > 0" class="grid gap-3 md:grid-cols-2">
          <article v-for="quiz in quizzes" :key="quiz.id" class="cabinet-card space-y-2">
            <div class="flex flex-wrap items-start justify-between gap-2">
              <h3 class="text-base font-semibold text-slate-900 dark:text-white">{{ quiz.title }}</h3>
              <span class="rounded-full bg-indigo-100 px-2.5 py-1 text-xs font-semibold text-indigo-700 dark:bg-indigo-500/20 dark:text-indigo-200">
                {{ t(`cabinet.quizStatus.${quiz.status}`) }}
              </span>
            </div>
            <p class="text-xs text-slate-500 dark:text-slate-400">
              {{ t("cabinet.teacher.quizzes.params", { attempts: quiz.max_attempts, passing: quiz.passing_score }) }}
            </p>
            <button type="button" class="cabinet-btn-secondary px-3 py-1.5 text-xs" @click="openQuiz(quiz)">
              {{ t("cabinet.teacher.quizzes.open") }}
            </button>
          </article>
        </div>
        <p v-else class="text-sm text-slate-500 dark:text-slate-400">
          {{ t("cabinet.teacher.quizzes.empty") }}
        </p>

        <section v-if="selectedQuiz" class="space-y-4">
          <div class="cabinet-card space-y-3">
            <div class="flex flex-wrap items-center justify-between gap-2">
              <h2 class="text-lg font-semibold text-slate-900 dark:text-white">{{ selectedQuiz.title }}</h2>
              <button
                v-if="selectedQuiz.status === 'draft'"
                type="button"
                class="cabinet-btn-primary px-3 py-1.5 text-xs"
                @click="publishSelected"
              >
                {{ t("cabinet.teacher.quizzes.publish") }}
              </button>
            </div>
            <ol class="space-y-2 text-sm text-slate-700 dark:text-slate-200">
              <li v-for="(item, index) in selectedQuiz.questions" :key="item.id" class="rounded-lg border border-slate-200 p-3 dark:border-slate-800">
                <p class="font-medium">{{ index + 1 }}. {{ item.text }}</p>
                <p class="mt-1 text-xs text-slate-500 dark:text-slate-400">
                  {{ t(`cabinet.questionType.${item.type}`) }} · {{ t("cabinet.teacher.quizzes.pointsValue", { points: item.points }) }}
                </p>
              </li>
            </ol>
          </div>

          <form
            v-if="selectedQuiz.status === 'draft'"
            class="grid gap-4 cabinet-card sm:grid-cols-2"
            novalidate
            @submit.prevent="submitQuestion"
          >
            <h2 class="text-lg font-semibold text-slate-900 sm:col-span-2 dark:text-white">
              {{ t("cabinet.teacher.quizzes.addQuestion") }}
            </h2>
            <div class="space-y-1">
              <label for="question-type" class="cabinet-label">{{ t("cabinet.teacher.quizzes.questionType") }}</label>
              <select id="question-type" v-model="questionType" class="cabinet-input">
                <option v-for="type in QUESTION_TYPES" :key="type" :value="type">{{ t(`cabinet.questionType.${type}`) }}</option>
              </select>
            </div>
            <div class="space-y-1">
              <label for="question-points" class="cabinet-label">{{ t("cabinet.teacher.quizzes.points") }}</label>
              <input id="question-points" v-model="questionPoints" type="number" min="1" class="cabinet-input" />
            </div>
            <div class="space-y-1 sm:col-span-2">
              <label for="question-text" class="cabinet-label">{{ t("cabinet.teacher.quizzes.questionText") }}</label>
              <input id="question-text" v-model="questionText" type="text" class="cabinet-input" />
            </div>
            <div v-if="questionType !== 'short_text'" class="space-y-1 sm:col-span-2">
              <label for="question-options" class="cabinet-label">{{ t("cabinet.teacher.quizzes.options") }}</label>
              <input id="question-options" v-model="questionOptions" type="text" class="cabinet-input" />
            </div>
            <div class="space-y-1 sm:col-span-2">
              <label for="question-answer" class="cabinet-label">{{ t("cabinet.teacher.quizzes.correctAnswer") }}</label>
              <input id="question-answer" v-model="questionAnswer" type="text" class="cabinet-input" />
            </div>
            <div class="sm:col-span-2">
              <button type="submit" class="cabinet-btn-primary">{{ t("cabinet.common.create") }}</button>
            </div>
          </form>
        </section>
      </div>
    </DataState>
  </section>
</template>
