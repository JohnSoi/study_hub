<!--
  Кабинет студента: отзывы о курсах и оценка преподавателей.
-->
<script setup lang="ts">
import { onMounted, ref, type Ref } from "vue";
import { useI18n } from "vue-i18n";

import { fetchCalendar } from "../../../api/academics";
import type { Review, TeacherRating, TeacherRatingSummary } from "../../../api/cabinetTypes";
import { extractApiError, resolveErrorKey } from "../../../api/errors";
import {
  createCourseReview,
  fetchCourseReviews,
  fetchOwnTeacherRating,
  fetchTeacherRatingSummary,
  upsertTeacherRating,
} from "../../../api/feedback";
import DataState from "../../../components/DataState.vue";

interface StudentCourseOption {
  courseId: string;
  courseTitle: string;
}

const { t } = useI18n();
const courses: Ref<StudentCourseOption[]> = ref<StudentCourseOption[]>([]);
const selectedCourseId: Ref<string> = ref<string>("");
const reviews: Ref<Review[]> = ref<Review[]>([]);
const loading: Ref<boolean> = ref<boolean>(true);
const errorKey: Ref<string | null> = ref<string | null>(null);
const actionErrorKey: Ref<string | null> = ref<string | null>(null);
const successKey: Ref<string | null> = ref<string | null>(null);
const reviewRating: Ref<string> = ref<string>("5");
const reviewText: Ref<string> = ref<string>("");
const teacherId: Ref<string> = ref<string>("");
const teacherSummary: Ref<TeacherRatingSummary | null> = ref<TeacherRatingSummary | null>(null);
const ownTeacherRating: Ref<TeacherRating | null> = ref<TeacherRating | null>(null);
const teacherRating: Ref<string> = ref<string>("5");
const teacherComment: Ref<string> = ref<string>("");

/**
 * Загружает доступные студенту курсы из календарных событий.
 *
 * @returns Промис, завершающийся после загрузки или ошибки.
 * @throws Не выбрасывает исключений: ошибки преобразуются в ключ i18n.
 * @remarks Уникальные курсы извлекаются из событий групп студента.
 * @example
 * await loadCourses();
 */
async function loadCourses(): Promise<void> {
  loading.value = true;
  errorKey.value = null;
  const now: number = Date.now();
  const from: string = new Date(now - 365 * 86400000).toISOString().slice(0, 10);
  const to: string = new Date(now + 365 * 86400000).toISOString().slice(0, 10);

  try {
    const events = await fetchCalendar(from, to);
    const map = new Map<string, StudentCourseOption>();

    for (const event of events) {
      if (!map.has(event.course_id)) {
        map.set(event.course_id, { courseId: event.course_id, courseTitle: event.course_title });
      }
    }

    courses.value = Array.from(map.values());

    if (courses.value.length > 0) {
      selectedCourseId.value = courses.value[0].courseId;
      await loadReviews();
    }
  } catch (error) {
    errorKey.value = resolveErrorKey(error);
  } finally {
    loading.value = false;
  }
}

/**
 * Загружает отзывы выбранного курса.
 *
 * @returns Промис, завершающийся после загрузки или ошибки.
 * @throws Не выбрасывает исключений: ошибки показываются сообщением.
 * @remarks Студент видит только собственные отзывы о курсе.
 * @example
 * await loadReviews();
 */
async function loadReviews(): Promise<void> {
  if (selectedCourseId.value.length === 0) {
    reviews.value = [];
    return;
  }

  try {
    reviews.value = await fetchCourseReviews(selectedCourseId.value);
  } catch (error) {
    actionErrorKey.value = resolveErrorKey(error);
  }
}

/**
 * Создаёт отзыв студента о выбранном курсе.
 *
 * @returns Промис, завершающийся после отправки или ошибки.
 * @throws Не выбрасывает исключений: ошибки показываются сообщением.
 * @remarks Отзыв уходит на модерацию и появляется с статусом `pending`.
 * @example
 * await submitReview();
 */
async function submitReview(): Promise<void> {
  actionErrorKey.value = null;
  successKey.value = null;
  const rating: number = Number(reviewRating.value);

  if (reviewText.value.trim().length === 0 || !Number.isFinite(rating)) {
    actionErrorKey.value = "errors.validation_error";
    return;
  }

  try {
    await createCourseReview(selectedCourseId.value, {
      rating: Math.round(rating),
      text: reviewText.value.trim(),
    });
    successKey.value = "cabinet.student.reviews.reviewCreated";
    reviewText.value = "";
    await loadReviews();
  } catch (error) {
    actionErrorKey.value = resolveErrorKey(error);
  }
}

/**
 * Загружает сводку и собственную оценку указанного преподавателя.
 *
 * @returns Промис, завершающийся после загрузки или ошибки.
 * @throws Не выбрасывает исключений: ошибки показываются сообщением.
 * @remarks При отсутствии собственной оценки подставляется оценка 5.
 * @example
 * await loadTeacher();
 */
async function loadTeacher(): Promise<void> {
  actionErrorKey.value = null;
  teacherSummary.value = null;
  ownTeacherRating.value = null;
  const id: string = teacherId.value.trim();

  if (id.length === 0) {
    return;
  }

  try {
    teacherSummary.value = await fetchTeacherRatingSummary(id);

    try {
      ownTeacherRating.value = await fetchOwnTeacherRating(id);
      teacherRating.value = String(ownTeacherRating.value.rating);
      teacherComment.value = ownTeacherRating.value.comment ?? "";
    } catch (error) {
      const info = extractApiError(error);

      if (info.status !== 404) {
        actionErrorKey.value = resolveErrorKey(error);
      }
    }
  } catch (error) {
    actionErrorKey.value = resolveErrorKey(error);
  }
}

/**
 * Сохраняет оценку преподавателя и комментарий.
 *
 * @returns Промис, завершающийся после сохранения или ошибки.
 * @throws Не выбрасывает исключений: ошибки показываются сообщением.
 * @remarks Комментарий отправляется на модерацию, оценка учитывается сразу.
 * @example
 * await saveTeacherRating();
 */
async function saveTeacherRating(): Promise<void> {
  actionErrorKey.value = null;
  successKey.value = null;
  const rating: number = Number(teacherRating.value);

  if (teacherId.value.trim().length === 0 || !Number.isFinite(rating)) {
    actionErrorKey.value = "errors.validation_error";
    return;
  }

  try {
    await upsertTeacherRating(teacherId.value.trim(), {
      rating: Math.round(rating),
      comment: teacherComment.value.trim() || null,
    });
    successKey.value = "cabinet.student.reviews.ratingSaved";
    await loadTeacher();
  } catch (error) {
    actionErrorKey.value = resolveErrorKey(error);
  }
}

onMounted(() => {
  void loadCourses();
});
</script>

<template>
  <section class="space-y-5">
    <header>
      <h1 class="text-2xl font-bold tracking-tight text-slate-900 dark:text-white">
        {{ t("cabinet.student.reviews.title") }}
      </h1>
      <p class="mt-1 text-sm text-slate-600 dark:text-slate-300">
        {{ t("cabinet.student.reviews.subtitle") }}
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
      :empty="courses.length === 0"
      empty-key="cabinet.student.reviews.noCourses"
      @retry="loadCourses"
    >
      <div class="space-y-6">
        <section class="cabinet-card space-y-3">
          <h2 class="text-lg font-semibold text-slate-900 dark:text-white">
            {{ t("cabinet.student.reviews.courseReviews") }}
          </h2>
          <label for="review-course" class="cabinet-label">{{ t("cabinet.student.reviews.course") }}</label>
          <select id="review-course" v-model="selectedCourseId" class="cabinet-input" @change="loadReviews">
            <option v-for="course in courses" :key="course.courseId" :value="course.courseId">
              {{ course.courseTitle }}
            </option>
          </select>
          <div class="grid gap-3 sm:grid-cols-[140px_1fr]">
            <div class="space-y-1">
              <label for="review-rating" class="cabinet-label">{{ t("cabinet.student.reviews.rating") }}</label>
              <select id="review-rating" v-model="reviewRating" class="cabinet-input">
                <option v-for="value in [5, 4, 3, 2, 1]" :key="value" :value="String(value)">{{ value }}</option>
              </select>
            </div>
            <div class="space-y-1">
              <label for="review-text" class="cabinet-label">{{ t("cabinet.student.reviews.text") }}</label>
              <input id="review-text" v-model="reviewText" type="text" class="cabinet-input" />
            </div>
          </div>
          <button type="button" class="cabinet-btn-primary" @click="submitReview">
            {{ t("cabinet.student.reviews.sendReview") }}
          </button>
          <div v-if="reviews.length > 0" class="space-y-2 pt-2">
            <article v-for="review in reviews" :key="review.id" class="rounded-xl border border-slate-200 p-3 dark:border-slate-800">
              <div class="flex flex-wrap items-center justify-between gap-2 text-xs text-slate-500 dark:text-slate-400">
                <span>{{ t("reviews.ratingValue", { rating: review.rating }) }}</span>
                <span>{{ t(`cabinet.moderationStatus.${review.status}`) }}</span>
              </div>
              <p class="mt-1 text-sm text-slate-700 dark:text-slate-200">{{ review.text }}</p>
            </article>
          </div>
          <p v-else class="text-sm text-slate-500 dark:text-slate-400">
            {{ t("cabinet.student.reviews.noReviews") }}
          </p>
        </section>

        <section class="cabinet-card space-y-3">
          <h2 class="text-lg font-semibold text-slate-900 dark:text-white">
            {{ t("cabinet.student.reviews.teacherRating") }}
          </h2>
          <label for="teacher-id" class="cabinet-label">{{ t("cabinet.student.reviews.teacherId") }}</label>
          <div class="flex flex-wrap gap-2">
            <input id="teacher-id" v-model="teacherId" type="text" class="cabinet-input max-w-md" />
            <button type="button" class="cabinet-btn-secondary px-3 py-2 text-xs" @click="loadTeacher">
              {{ t("cabinet.student.reviews.loadTeacher") }}
            </button>
          </div>
          <div v-if="teacherSummary" class="text-sm text-slate-600 dark:text-slate-300">
            <p>
              {{ t("cabinet.student.reviews.average", { value: teacherSummary.average_rating ?? "—" }) }}
              · {{ t("cabinet.student.reviews.count", { count: teacherSummary.ratings_count }) }}
            </p>
            <ul v-if="teacherSummary.approved_comments.length > 0" class="mt-2 space-y-1 text-xs text-slate-500 dark:text-slate-400">
              <li v-for="(comment, index) in teacherSummary.approved_comments" :key="index">«{{ comment }}»</li>
            </ul>
          </div>
          <div class="grid gap-3 sm:grid-cols-[140px_1fr]">
            <div class="space-y-1">
              <label for="teacher-rating" class="cabinet-label">{{ t("cabinet.student.reviews.rating") }}</label>
              <select id="teacher-rating" v-model="teacherRating" class="cabinet-input">
                <option v-for="value in [5, 4, 3, 2, 1]" :key="value" :value="String(value)">{{ value }}</option>
              </select>
            </div>
            <div class="space-y-1">
              <label for="teacher-comment" class="cabinet-label">{{ t("cabinet.student.reviews.comment") }}</label>
              <input id="teacher-comment" v-model="teacherComment" type="text" class="cabinet-input" />
            </div>
          </div>
          <button type="button" class="cabinet-btn-primary" @click="saveTeacherRating">
            {{ t("cabinet.common.save") }}
          </button>
        </section>
      </div>
    </DataState>
  </section>
</template>
