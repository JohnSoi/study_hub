/**
 * Подвал публичных страниц StudyHub.
 */
<script setup lang="ts">
import { computed, type ComputedRef } from "vue";
import { useI18n } from "vue-i18n";

const { t } = useI18n();
const currentYear: ComputedRef<number> = computed<number>(() => new Date().getFullYear());
</script>

<template>
  <footer class="border-t border-slate-200 bg-white dark:border-slate-800 dark:bg-slate-950">
    <div
      class="mx-auto flex max-w-6xl flex-col gap-2 px-4 py-6 text-sm text-slate-500 sm:flex-row sm:items-center sm:justify-between sm:px-6 dark:text-slate-400"
    >
      <p>{{ t("footer.tagline") }}</p>
      <p>{{ t("footer.rights", { year: currentYear }) }}</p>
    </div>
  </footer>
</template>
