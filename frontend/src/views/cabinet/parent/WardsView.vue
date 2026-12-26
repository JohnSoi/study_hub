<!--
  Кабинет родителя: подопечные и запросы связи со студентами.
-->
<script setup lang="ts">
import { onMounted, ref, type Ref } from "vue";
import { useI18n } from "vue-i18n";

import { createGuardianLink, fetchGuardianLinks, revokeGuardianLink } from "../../../api/admin";
import type { GuardianLink } from "../../../api/cabinetTypes";
import { resolveErrorKey } from "../../../api/errors";
import DataState from "../../../components/DataState.vue";
import { useUiStore } from "../../../stores/ui";
import { formatDateTime } from "../../../utils/format";

const { t } = useI18n();
const ui = useUiStore();
const links: Ref<GuardianLink[]> = ref<GuardianLink[]>([]);
const loading: Ref<boolean> = ref<boolean>(true);
const errorKey: Ref<string | null> = ref<string | null>(null);
const actionErrorKey: Ref<string | null> = ref<string | null>(null);
const successKey: Ref<string | null> = ref<string | null>(null);
const studentEmail: Ref<string> = ref<string>("");
const creating: Ref<boolean> = ref<boolean>(false);

/**
 * Загружает связи родителя со студентами.
 *
 * @returns Промис, завершающийся после загрузки или ошибки.
 * @throws Не выбрасывает исключений: ошибки преобразуются в ключ i18n.
 * @remarks Возвращаются связи в статусах `pending`, `active` и `revoked`.
 * @example
 * await loadLinks();
 */
async function loadLinks(): Promise<void> {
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

/**
 * Отправляет запрос связи со студентом по email.
 *
 * @returns Промис, завершающийся после создания или ошибки.
 * @throws Не выбрасывает исключений: ошибки показываются сообщением.
 * @remarks Связь станет активной после подтверждения студентом.
 * @example
 * await submitCreate();
 */
async function submitCreate(): Promise<void> {
  actionErrorKey.value = null;
  successKey.value = null;

  if (studentEmail.value.trim().length === 0) {
    actionErrorKey.value = "errors.validation_error";
    return;
  }

  creating.value = true;

  try {
    await createGuardianLink(studentEmail.value.trim());
    successKey.value = "cabinet.parent.wards.requestSent";
    studentEmail.value = "";
    await loadLinks();
  } catch (error) {
    actionErrorKey.value = resolveErrorKey(error);
  } finally {
    creating.value = false;
  }
}

/**
 * Отзывает связь со студентом.
 *
 * @param link - Связь из списка.
 * @returns Промис, завершающийся после обновления или ошибки.
 * @throws Не выбрасывает исключений: ошибки показываются сообщением.
 * @remarks После отзыва доступ к данным подопечного закрывается.
 * @example
 * await revoke(link);
 */
async function revoke(link: GuardianLink): Promise<void> {
  actionErrorKey.value = null;
  successKey.value = null;

  try {
    await revokeGuardianLink(link.id);
    successKey.value = "cabinet.common.updated";
    await loadLinks();
  } catch (error) {
    actionErrorKey.value = resolveErrorKey(error);
  }
}

onMounted(() => {
  void loadLinks();
});
</script>

<template>
  <section class="space-y-5">
    <header>
      <h1 class="text-2xl font-bold tracking-tight text-slate-900 dark:text-white">
        {{ t("cabinet.parent.wards.title") }}
      </h1>
      <p class="mt-1 text-sm text-slate-600 dark:text-slate-300">
        {{ t("cabinet.parent.wards.subtitle") }}
      </p>
    </header>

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

    <form class="flex flex-wrap items-end gap-3 cabinet-card" novalidate @submit.prevent="submitCreate">
      <div class="min-w-[240px] flex-1 space-y-1">
        <label for="ward-email" class="cabinet-label">{{ t("cabinet.parent.wards.email") }}</label>
        <input id="ward-email" v-model="studentEmail" type="email" class="cabinet-input" />
      </div>
      <button type="submit" :disabled="creating" class="cabinet-btn-primary">
        {{ creating ? t("cabinet.common.saving") : t("cabinet.parent.wards.add") }}
      </button>
    </form>

    <DataState
      :loading="loading"
      :error-key="errorKey"
      :empty="links.length === 0"
      empty-key="cabinet.parent.wards.empty"
      @retry="loadLinks"
    >
      <div class="space-y-3">
        <article v-for="link in links" :key="link.id" class="cabinet-card space-y-2">
          <div class="flex flex-wrap items-start justify-between gap-2">
            <div>
              <h2 class="text-base font-semibold text-slate-900 dark:text-white">{{ link.student_full_name }}</h2>
              <p class="text-xs text-slate-500 dark:text-slate-400">
                {{ link.relation }}
                <span v-if="link.confirmed_at">
                  · {{ t("cabinet.parent.wards.confirmedAt", { date: formatDateTime(link.confirmed_at, ui.locale) }) }}
                </span>
              </p>
            </div>
            <span
              class="rounded-full px-2.5 py-1 text-xs font-semibold"
              :class="
                link.status === 'active'
                  ? 'bg-emerald-100 text-emerald-700 dark:bg-emerald-900/40 dark:text-emerald-200'
                  : link.status === 'pending'
                    ? 'bg-amber-100 text-amber-800 dark:bg-amber-900/40 dark:text-amber-200'
                    : 'bg-slate-200 text-slate-600 dark:bg-slate-700 dark:text-slate-300'
              "
            >
              {{ t(`cabinet.guardianStatus.${link.status}`) }}
            </span>
          </div>
          <button
            v-if="link.status !== 'revoked'"
            type="button"
            class="cabinet-btn-secondary px-3 py-1.5 text-xs"
            @click="revoke(link)"
          >
            {{ t("cabinet.parent.wards.revoke") }}
          </button>
        </article>
      </div>
    </DataState>
  </section>
</template>
