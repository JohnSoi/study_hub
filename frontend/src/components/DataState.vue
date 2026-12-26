/**
 * Компонент отображения состояний загрузки, ошибки и пустой выборки.
 */
<script setup lang="ts">
import { useI18n } from "vue-i18n";

interface Props {
  loading: boolean;
  errorKey: string | null;
  empty: boolean;
  emptyKey: string;
}

const props = defineProps<Props>();
const emit = defineEmits<{
  retry: [];
}>();

const { t } = useI18n();

/**
 * Повторяет запрос данных по нажатию кнопки «Повторить».
 *
 * @returns Ничего не возвращает.
 * @throws Не выбрасывает исключений.
 * @remarks Передаёт событие `retry` родительскому компоненту.
 * @example
 * retry();
 */
function retry(): void {
  emit("retry");
}
</script>

<template>
  <div
    v-if="props.loading"
    role="status"
    class="flex items-center justify-center rounded-2xl border border-slate-200 bg-white px-6 py-12 text-slate-600 shadow-sm dark:border-slate-800 dark:bg-slate-900 dark:text-slate-300"
  >
    <span class="inline-flex items-center gap-3 text-sm font-medium">
      <span
        class="h-4 w-4 animate-spin rounded-full border-2 border-slate-300 border-t-slate-900 dark:border-slate-700 dark:border-t-white"
        aria-hidden="true"
      />
      {{ t("common.loading") }}
    </span>
  </div>
  <div
    v-else-if="props.errorKey !== null"
    role="alert"
    class="rounded-2xl border border-rose-200 bg-rose-50 px-6 py-8 text-center dark:border-rose-900/60 dark:bg-rose-950/40"
  >
    <p class="text-sm font-medium text-rose-700 dark:text-rose-300">{{ t(props.errorKey) }}</p>
    <button
      type="button"
      class="mt-4 rounded-lg bg-rose-600 px-4 py-2 text-sm font-semibold text-white transition hover:bg-rose-500 focus:outline-none focus-visible:ring-2 focus-visible:ring-rose-400 focus-visible:ring-offset-2 dark:focus-visible:ring-offset-slate-950"
      @click="retry"
    >
      {{ t("common.retry") }}
    </button>
  </div>
  <div
    v-else-if="props.empty"
    class="rounded-2xl border border-dashed border-slate-300 bg-white/70 px-6 py-12 text-center text-sm text-slate-500 dark:border-slate-700 dark:bg-slate-900/60 dark:text-slate-400"
  >
    {{ t(props.emptyKey) }}
  </div>
  <slot v-else />
</template>
