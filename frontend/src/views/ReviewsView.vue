<!--
  Страница публичных отзывов о курсах StudyHub.
-->
<script setup lang="ts">
import { onMounted, ref, type Ref } from "vue";
import { useI18n } from "vue-i18n";

import { resolveErrorKey } from "../api/errors";
import { fetchPublicReviews } from "../api/public";
import type { PublicReview } from "../api/types";
import DataState from "../components/DataState.vue";
import ReviewList from "../components/ReviewList.vue";

const { t } = useI18n();
const reviews: Ref<PublicReview[]> = ref<PublicReview[]>([]);
const loading: Ref<boolean> = ref<boolean>(true);
const errorKey: Ref<string | null> = ref<string | null>(null);

/**
 * Загружает одобренные публичные отзывы о курсах.
 *
 * @returns Промис, завершающийся после загрузки или ошибки.
 * @throws Не выбрасывает исключений: ошибки преобразуются в ключ i18n.
 * @remarks Использует публичный эндпоинт `/public/reviews`.
 * @example
 * await loadReviews();
 */
async function loadReviews(): Promise<void> {
  loading.value = true;
  errorKey.value = null;

  try {
    reviews.value = await fetchPublicReviews();
  } catch (error) {
    errorKey.value = resolveErrorKey(error);
  } finally {
    loading.value = false;
  }
}

onMounted(() => {
  void loadReviews();
});
</script>

<template>
  <section class="space-y-8">
    <header class="space-y-2">
      <h1 class="text-3xl font-bold tracking-tight text-slate-900 dark:text-white">{{ t("reviews.title") }}</h1>
      <p class="max-w-2xl text-sm text-slate-600 dark:text-slate-300">{{ t("reviews.subtitle") }}</p>
    </header>

    <DataState
      :loading="loading"
      :error-key="errorKey"
      :empty="reviews.length === 0"
      empty-key="reviews.empty"
      @retry="loadReviews"
    >
      <ReviewList :reviews="reviews" />
    </DataState>
  </section>
</template>
