<!--
  Кабинет родителя: расписание занятий подопечных.
-->
<script setup lang="ts">
import { useI18n } from "vue-i18n";

import CalendarPanel from "../../../components/cabinet/CalendarPanel.vue";

const { t } = useI18n();
</script>

<template>
  <section class="space-y-5">
    <header>
      <h1 class="text-2xl font-bold tracking-tight text-slate-900 dark:text-white">
        {{ t("cabinet.parent.schedule.title") }}
      </h1>
      <p class="mt-1 text-sm text-slate-600 dark:text-slate-300">
        {{ t("cabinet.parent.schedule.subtitle") }}
      </p>
    </header>
    <CalendarPanel />
  </section>
</template>
