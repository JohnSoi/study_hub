<!--
  Кабинет родителя: абонементы и счета подопечных.
-->
<script setup lang="ts">
import { computed, onMounted, ref, type ComputedRef, type Ref } from "vue";
import { useI18n } from "vue-i18n";

import { fetchGuardianLinks } from "../../../api/admin";
import type { GuardianLink } from "../../../api/cabinetTypes";
import { resolveErrorKey } from "../../../api/errors";
import DataState from "../../../components/DataState.vue";
import StudentFinancePanel from "../../../components/cabinet/StudentFinancePanel.vue";

const { t } = useI18n();
const links: Ref<GuardianLink[]> = ref<GuardianLink[]>([]);
const loading: Ref<boolean> = ref<boolean>(true);
const errorKey: Ref<string | null> = ref<string | null>(null);
const activeWards: ComputedRef<GuardianLink[]> = computed<GuardianLink[]>(() =>
  links.value.filter((link: GuardianLink) => link.status === "active"),
);

/**
 * Загружает активных подопечных родителя.
 *
 * @returns Промис, завершающийся после загрузки или ошибки.
 * @throws Не выбрасывает исключений: ошибки преобразуются в ключ i18n.
 * @remarks Финансовые панели показываются только для подтверждённых связей.
 * @example
 * await loadWards();
 */
async function loadWards(): Promise<void> {
  loading.value = true;
  errorKey.value = null;

  try {
    links.value = await fetchGuardianLinks();
  } catch (error) {
    errorKey.value = resolveErrorKey(error);
  } finally {
    loading.value = false;
  }
}

onMounted(() => {
  void loadWards();
});
</script>

<template>
  <section class="space-y-5">
    <header>
      <h1 class="text-2xl font-bold tracking-tight text-slate-900 dark:text-white">
        {{ t("cabinet.parent.finance.title") }}
      </h1>
      <p class="mt-1 text-sm text-slate-600 dark:text-slate-300">
        {{ t("cabinet.parent.finance.subtitle") }}
      </p>
    </header>

    <DataState
      :loading="loading"
      :error-key="errorKey"
      :empty="activeWards.length === 0"
      empty-key="cabinet.parent.finance.noWards"
      @retry="loadWards"
    >
      <div class="space-y-6">
        <section v-for="ward in activeWards" :key="ward.id" class="space-y-3">
          <h2 class="text-lg font-semibold text-slate-900 dark:text-white">{{ ward.student_full_name }}</h2>
          <StudentFinancePanel :student-id="ward.student_id" />
        </section>
      </div>
    </DataState>
  </section>
</template>
