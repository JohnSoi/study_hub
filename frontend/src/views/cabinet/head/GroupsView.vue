<!--
  Кабинет завуча: занятия, переносы, отмена, онлайн-ссылки и отметки посещаемости.
-->
<script setup lang="ts">
import { useI18n } from "vue-i18n";

import LessonWorkspace from "../../../components/cabinet/LessonWorkspace.vue";

const { t } = useI18n();
</script>

<template>
  <section class="space-y-5">
    <header>
      <h1 class="text-2xl font-bold tracking-tight text-slate-900 dark:text-white">
        {{ t("cabinet.head.groups.title") }}
      </h1>
      <p class="mt-1 text-sm text-slate-600 dark:text-slate-300">{{ t("cabinet.head.groups.subtitle") }}</p>
    </header>
    <LessonWorkspace :can-manage-schedule="true" />
  </section>
</template>
