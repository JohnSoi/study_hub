<!--
  Очередь модерации отзывов о курсах и комментариев к оценкам преподавателей.
-->
<script setup lang="ts">
import { onMounted, reactive, ref, type Ref } from "vue";
import { useI18n } from "vue-i18n";

import type { ModerationDecision, ModerationQueue, Review, TeacherRating } from "../../api/cabinetTypes";
import { resolveErrorKey } from "../../api/errors";
import { fetchModerationQueue, moderateReview, moderateTeacherRating } from "../../api/feedback";
import { formatDateTime } from "../../utils/format";
import { useUiStore } from "../../stores/ui";
import DataState from "../DataState.vue";

const { t } = useI18n();
const ui = useUiStore();
const queue: Ref<ModerationQueue> = ref<ModerationQueue>({ reviews: [], teacher_ratings: [] });
const reasons = reactive<Record<string, string>>({});
const loading: Ref<boolean> = ref<boolean>(true);
const errorKey: Ref<string | null> = ref<string | null>(null);
const actionErrorKey: Ref<string | null> = ref<string | null>(null);
const successKey: Ref<string | null> = ref<string | null>(null);

/**
 * Загружает очередь модерации с сервера.
 *
 * @returns Промис, завершающийся после загрузки или ошибки.
 * @throws Не выбрасывает исключений: ошибки преобразуются в ключ i18n.
 * @remarks Обновляет списки отзывов и оценок преподавателей.
 * @example
 * await loadQueue();
 */
async function loadQueue(): Promise<void> {
  loading.value = true;
  errorKey.value = null;

  try {
    queue.value = await fetchModerationQueue();
  } catch (error) {
    errorKey.value = resolveErrorKey(error);
  } finally {
    loading.value = false;
  }
}

/**
 * Принимает решение по отзыву о курсе.
 *
 * @param review - Отзыв из очереди.
 * @param decision - Решение `approve` или `reject`.
 * @returns Промис, завершающийся после обновления или ошибки.
 * @throws Не выбрасывает исключений: ошибки показываются сообщением.
 * @remarks Для отклонения требуется указанная причина.
 * @example
 * await moderateReviewItem(review, "approve");
 */
async function moderateReviewItem(review: Review, decision: ModerationDecision): Promise<void> {
  actionErrorKey.value = null;
  successKey.value = null;

  try {
    await moderateReview(review.id, decision, reasons[review.id]?.trim() || undefined);
    successKey.value = "cabinet.moderation.done";
    await loadQueue();
  } catch (error) {
    actionErrorKey.value = resolveErrorKey(error);
  }
}

/**
 * Принимает решение по комментарию к оценке преподавателя.
 *
 * @param rating - Оценка из очереди.
 * @param decision - Решение `approve` или `reject`.
 * @returns Промис, завершающийся после обновления или ошибки.
 * @throws Не выбрасывает исключений: ошибки показываются сообщением.
 * @remarks Числовая оценка сохраняется независимо от решения по комментарию.
 * @example
 * await moderateRatingItem(rating, "reject");
 */
async function moderateRatingItem(rating: TeacherRating, decision: ModerationDecision): Promise<void> {
  actionErrorKey.value = null;
  successKey.value = null;

  try {
    await moderateTeacherRating(rating.id, decision, reasons[rating.id]?.trim() || undefined);
    successKey.value = "cabinet.moderation.done";
    await loadQueue();
  } catch (error) {
    actionErrorKey.value = resolveErrorKey(error);
  }
}

onMounted(() => {
  void loadQueue();
});
</script>

<template>
  <section class="space-y-5">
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
      :empty="queue.reviews.length === 0 && queue.teacher_ratings.length === 0"
      empty-key="cabinet.moderation.empty"
      @retry="loadQueue"
    >
      <div class="space-y-6">
        <section v-if="queue.reviews.length > 0" class="space-y-3">
          <h2 class="text-lg font-semibold text-slate-900 dark:text-white">
            {{ t("cabinet.moderation.reviewsTitle") }}
          </h2>
          <article v-for="review in queue.reviews" :key="review.id" class="cabinet-card space-y-3">
            <div class="flex flex-wrap items-center justify-between gap-2">
              <p class="text-sm font-semibold text-slate-900 dark:text-white">
                {{ t("reviews.byAuthor", { author: review.author_name }) }} ·
                {{ t("reviews.ratingValue", { rating: review.rating }) }}
              </p>
              <span class="text-xs text-slate-500 dark:text-slate-400">
                {{ formatDateTime(review.created_at, ui.locale) }}
              </span>
            </div>
            <p class="text-sm text-slate-700 dark:text-slate-200">{{ review.text }}</p>
            <input
              v-model="reasons[review.id]"
              type="text"
              class="cabinet-input"
              :placeholder="t('cabinet.moderation.reasonPlaceholder')"
            />
            <div class="flex flex-wrap gap-2">
              <button type="button" class="cabinet-btn-primary px-3 py-1.5 text-xs" @click="moderateReviewItem(review, 'approve')">
                {{ t("cabinet.moderation.approve") }}
              </button>
              <button type="button" class="cabinet-btn-danger px-3 py-1.5 text-xs" @click="moderateReviewItem(review, 'reject')">
                {{ t("cabinet.moderation.reject") }}
              </button>
            </div>
          </article>
        </section>

        <section v-if="queue.teacher_ratings.length > 0" class="space-y-3">
          <h2 class="text-lg font-semibold text-slate-900 dark:text-white">
            {{ t("cabinet.moderation.ratingsTitle") }}
          </h2>
          <article v-for="rating in queue.teacher_ratings" :key="rating.id" class="cabinet-card space-y-3">
            <div class="flex flex-wrap items-center justify-between gap-2">
              <p class="text-sm font-semibold text-slate-900 dark:text-white">
                {{ t("reviews.ratingValue", { rating: rating.rating }) }}
              </p>
              <span class="text-xs text-slate-500 dark:text-slate-400">
                {{ formatDateTime(rating.created_at, ui.locale) }}
              </span>
            </div>
            <p v-if="rating.comment" class="text-sm text-slate-700 dark:text-slate-200">{{ rating.comment }}</p>
            <input
              v-model="reasons[rating.id]"
              type="text"
              class="cabinet-input"
              :placeholder="t('cabinet.moderation.reasonPlaceholder')"
            />
            <div class="flex flex-wrap gap-2">
              <button type="button" class="cabinet-btn-primary px-3 py-1.5 text-xs" @click="moderateRatingItem(rating, 'approve')">
                {{ t("cabinet.moderation.approve") }}
              </button>
              <button type="button" class="cabinet-btn-danger px-3 py-1.5 text-xs" @click="moderateRatingItem(rating, 'reject')">
                {{ t("cabinet.moderation.reject") }}
              </button>
            </div>
          </article>
        </section>
      </div>
    </DataState>
  </section>
</template>
