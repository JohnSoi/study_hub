<!--
  Страница детальной публичной карточки курса StudyHub.
-->
<script setup lang="ts">
import { computed, onMounted, ref, watch, type ComputedRef, type Ref } from "vue";
import { useI18n } from "vue-i18n";
import { RouterLink, useRoute } from "vue-router";

import { resolveErrorKey } from "../api/errors";
import { fetchPublicCourse, fetchPublicReviews } from "../api/public";
import type { PublicCourseDetail, PublicReview } from "../api/types";
import DataState from "../components/DataState.vue";
import ReviewList from "../components/ReviewList.vue";
import { useUiStore } from "../stores/ui";
import { formatMoney } from "../utils/format";

const { t } = useI18n();
const route = useRoute();
const ui = useUiStore();
const course: Ref<PublicCourseDetail | null> = ref<PublicCourseDetail | null>(null);
const reviews: Ref<PublicReview[]> = ref<PublicReview[]>([]);
const loading: Ref<boolean> = ref<boolean>(true);
const errorKey: Ref<string | null> = ref<string | null>(null);
const slug: ComputedRef<string> = computed<string>(() => String(route.params.slug ?? ""));

/**
 * Загружает карточку курса и одобренные отзывы о нём.
 *
 * @returns Промис, завершающийся после загрузки или ошибки.
 * @throws Не выбрасывает исключений: ошибки преобразуются в ключ i18n.
 * @remarks Отзывы загружаются только после успешного получения курса.
 * @example
 * await loadCourse();
 */
async function loadCourse(): Promise<void> {
  loading.value = true;
  errorKey.value = null;
  course.value = null;
  reviews.value = [];

  try {
    const detail: PublicCourseDetail = await fetchPublicCourse(slug.value);
    course.value = detail;

    try {
      reviews.value = await fetchPublicReviews(detail.id);
    } catch {
      reviews.value = [];
    }
  } catch (error) {
    errorKey.value = resolveErrorKey(error);
  } finally {
    loading.value = false;
  }
}

onMounted(() => {
  void loadCourse();
});

watch(slug, () => {
  void loadCourse();
});

watch(
  () => ui.locale,
  () => {
    void loadCourse();
  },
);
</script>

<template>
  <section class="space-y-6">
    <RouterLink
      :to="{ name: 'courses' }"
      class="inline-flex text-sm font-semibold text-indigo-600 transition hover:text-indigo-500 dark:text-indigo-300"
    >
      ← {{ t("courses.backToCatalog") }}
    </RouterLink>

    <DataState
      :loading="loading"
      :error-key="errorKey"
      :empty="course === null"
      empty-key="courses.empty"
      @retry="loadCourse"
    >
      <div v-if="course" class="space-y-8">
        <header
          class="rounded-3xl border border-slate-200 bg-white p-6 shadow-sm sm:p-8 dark:border-slate-800 dark:bg-slate-900"
        >
          <div class="flex flex-wrap items-center gap-2 text-xs font-semibold">
            <span
              class="rounded-full bg-indigo-100 px-2.5 py-1 text-indigo-700 dark:bg-indigo-500/20 dark:text-indigo-200"
            >
              {{ t(`delivery.${course.delivery}`) }}
            </span>
            <span class="rounded-full bg-slate-100 px-2.5 py-1 text-slate-600 dark:bg-slate-800 dark:text-slate-300">
              {{ t("courses.durationMinutes", { minutes: course.lesson_duration_minutes }) }}
            </span>
          </div>
          <h1 class="mt-4 text-3xl font-bold tracking-tight text-slate-900 dark:text-white">{{ course.title }}</h1>
          <p v-if="course.description" class="mt-3 max-w-3xl text-sm leading-relaxed text-slate-600 dark:text-slate-300">
            {{ course.description }}
          </p>
          <div class="mt-6">
            <RouterLink
              :to="{ name: 'apply', query: { course: course.id } }"
              class="inline-flex rounded-xl bg-indigo-600 px-5 py-3 text-sm font-semibold text-white transition hover:bg-indigo-500 focus:outline-none focus-visible:ring-2 focus-visible:ring-indigo-400"
            >
              {{ t("courses.applyCta") }}
            </RouterLink>
          </div>
        </header>

        <section class="grid gap-6 lg:grid-cols-2">
          <article
            class="rounded-2xl border border-slate-200 bg-white p-6 shadow-sm dark:border-slate-800 dark:bg-slate-900"
          >
            <h2 class="text-lg font-semibold text-slate-900 dark:text-white">{{ t("courses.planTitle") }}</h2>
            <ol v-if="course.plan.length > 0" class="mt-4 space-y-4">
              <li v-for="item in course.plan" :key="item.position" class="flex gap-3">
                <span
                  class="flex h-7 w-7 shrink-0 items-center justify-center rounded-full bg-indigo-100 text-xs font-bold text-indigo-700 dark:bg-indigo-500/20 dark:text-indigo-200"
                >
                  {{ item.position }}
                </span>
                <div>
                  <p class="text-sm font-semibold text-slate-900 dark:text-white">{{ item.title }}</p>
                  <p v-if="item.description" class="mt-1 text-sm text-slate-600 dark:text-slate-300">
                    {{ item.description }}
                  </p>
                  <p v-if="item.planned_minutes !== null" class="mt-1 text-xs text-slate-400 dark:text-slate-500">
                    {{ t("courses.plannedMinutes", { minutes: item.planned_minutes }) }}
                  </p>
                </div>
              </li>
            </ol>
            <p v-else class="mt-4 text-sm text-slate-500 dark:text-slate-400">{{ t("courses.planEmpty") }}</p>
          </article>

          <article
            class="rounded-2xl border border-slate-200 bg-white p-6 shadow-sm dark:border-slate-800 dark:bg-slate-900"
          >
            <h2 class="text-lg font-semibold text-slate-900 dark:text-white">{{ t("courses.pricesTitle") }}</h2>
            <ul v-if="course.prices.length > 0" class="mt-4 space-y-3">
              <li
                v-for="price in course.prices"
                :key="`${price.branch_id}-${price.lessons_count}`"
                class="rounded-xl border border-slate-200 px-4 py-3 dark:border-slate-800"
              >
                <p class="text-base font-semibold text-slate-900 dark:text-white">
                  {{ formatMoney(price.price_minor, price.currency, ui.locale) }}
                </p>
                <p class="mt-1 text-xs text-slate-500 dark:text-slate-400">
                  {{
                    t("courses.priceMeta", {
                      lessons: price.lessons_count,
                      city: price.city ?? t("courses.cityUnknown"),
                    })
                  }}
                </p>
              </li>
            </ul>
            <p v-else class="mt-4 text-sm text-slate-500 dark:text-slate-400">{{ t("courses.pricesEmpty") }}</p>
          </article>
        </section>

        <section
          class="rounded-2xl border border-slate-200 bg-white p-6 shadow-sm dark:border-slate-800 dark:bg-slate-900"
        >
          <h2 class="text-lg font-semibold text-slate-900 dark:text-white">{{ t("courses.teachersTitle") }}</h2>
          <ul v-if="course.teachers.length > 0" class="mt-4 grid gap-4 sm:grid-cols-2">
            <li v-for="teacher in course.teachers" :key="teacher.id">
              <RouterLink
                :to="{ name: 'teacher-detail', params: { id: teacher.id } }"
                class="block rounded-xl border border-slate-200 px-4 py-3 transition hover:border-indigo-300 hover:bg-indigo-50/60 dark:border-slate-800 dark:hover:border-indigo-500/50 dark:hover:bg-indigo-950/30"
              >
                <p class="text-sm font-semibold text-slate-900 dark:text-white">{{ teacher.display_name }}</p>
                <p class="mt-1 text-xs font-medium text-indigo-600 dark:text-indigo-300">
                  {{ t("teachers.details") }}
                </p>
              </RouterLink>
            </li>
          </ul>
          <p v-else class="mt-4 text-sm text-slate-500 dark:text-slate-400">{{ t("courses.teachersEmpty") }}</p>
        </section>

        <section class="space-y-4">
          <h2 class="text-lg font-semibold text-slate-900 dark:text-white">{{ t("courses.reviewsTitle") }}</h2>
          <ReviewList v-if="reviews.length > 0" :reviews="reviews" />
          <p v-else class="text-sm text-slate-500 dark:text-slate-400">{{ t("courses.reviewsEmpty") }}</p>
        </section>
      </div>
    </DataState>
  </section>
</template>
