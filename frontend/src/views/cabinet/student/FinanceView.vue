<!--
  Кабинет студента: абонементы, списания и счета.
-->
<script setup lang="ts">
import { useI18n } from "vue-i18n";

import StudentFinancePanel from "../../../components/cabinet/StudentFinancePanel.vue";
import { useAuthStore } from "../../../stores/auth";

const { t } = useI18n();
const auth = useAuthStore();
</script>

<template>
  <section class="space-y-5">
    <header>
      <h1 class="text-2xl font-bold tracking-tight text-slate-900 dark:text-white">
        {{ t("cabinet.student.finance.title") }}
      </h1>
      <p class="mt-1 text-sm text-slate-600 dark:text-slate-300">
        {{ t("cabinet.student.finance.subtitle") }}
      </p>
    </header>
    <StudentFinancePanel v-if="auth.user" :student-id="auth.user.id" />
  </section>
</template>
