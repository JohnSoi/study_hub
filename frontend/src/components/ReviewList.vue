/**
 * Список публичных отзывов о курсах.
 */
<script setup lang="ts">
import { useI18n } from "vue-i18n";

import type { PublicReview } from "../api/types";
import { formatDateTime } from "../utils/format";

interface Props {
  reviews: PublicReview[];
}

const props = defineProps<Props>();
const { t, locale } = useI18n();

/**
 * Форматирует дату создания отзыва на текущем языке интерфейса.
 *
 * @param value - Строка даты-времени ISO 8601.
 * @returns Локализованная дата и время.
 * @throws Не выбрасывает исключений.
 * @remarks Использует активную локаль из `vue-i18n`.
 * @example
 * const label = formatCreatedAt(review.created_at);
 */
function formatCreatedAt(value: string): string {
  return formatDateTime(value, locale.value === "en" ? "en" : "ru");
}
</script>

<template>
  <ul class="space-y-4">
    <li
      v-for="review in props.reviews"
      :key="review.id"
      class="rounded-2xl border border-slate-200 bg-white p-5 shadow-sm dark:border-slate-800 dark:bg-slate-900"
    >
      <div class="flex flex-wrap items-start justify-between gap-3">
        <div>
          <p class="text-sm font-semibold text-slate-900 dark:text-white">{{ review.course_title }}</p>
          <p class="mt-0.5 text-xs text-slate-500 dark:text-slate-400">
            {{ t("reviews.byAuthor", { author: review.author_name }) }}
          </p>
        </div>
        <span
          class="rounded-full bg-amber-100 px-3 py-1 text-xs font-semibold text-amber-800 dark:bg-amber-900/40 dark:text-amber-200"
        >
          {{ t("reviews.ratingValue", { rating: review.rating }) }}
        </span>
      </div>
      <p class="mt-3 text-sm leading-relaxed text-slate-700 dark:text-slate-200">{{ review.text }}</p>
      <p class="mt-3 text-xs text-slate-400 dark:text-slate-500">
        {{ t("reviews.dateLabel", { date: formatCreatedAt(review.created_at) }) }}
      </p>
    </li>
  </ul>
</template>
