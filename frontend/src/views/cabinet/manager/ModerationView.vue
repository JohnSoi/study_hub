<!--
  Кабинет менеджера: модерация отзывов и комментариев.
-->
<script setup lang="ts">
import { useI18n } from "vue-i18n";

import ModerationQueuePanel from "../../../components/cabinet/ModerationQueuePanel.vue";

const { t } = useI18n();
</script>

<template>
  <section class="space-y-5">
    <header>
      <h1 class="text-2xl font-bold tracking-tight text-slate-900 dark:text-white">
        {{ t("cabinet.manager.moderation.title") }}
      </h1>
      <p class="mt-1 text-sm text-slate-600 dark:text-slate-300">
        {{ t("cabinet.manager.moderation.subtitle") }}
      </p>
    </header>
    <ModerationQueuePanel />
  </section>
</template>
