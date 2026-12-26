<!--
  Кабинет преподавателя: собственный публичный профиль.
-->
<script setup lang="ts">
import { onMounted, ref, type Ref } from "vue";
import { useI18n } from "vue-i18n";

import { fetchTeacherProfile, updateTeacherProfile } from "../../../api/academics";
import type { TeacherProfile } from "../../../api/cabinetTypes";
import { extractApiError, resolveErrorKey } from "../../../api/errors";
import { useAuthStore } from "../../../stores/auth";

const { t } = useI18n();
const auth = useAuthStore();
const profile: Ref<TeacherProfile | null> = ref<TeacherProfile | null>(null);
const displayName: Ref<string> = ref<string>("");
const bio: Ref<string> = ref<string>("");
const loading: Ref<boolean> = ref<boolean>(true);
const errorKey: Ref<string | null> = ref<string | null>(null);
const actionErrorKey: Ref<string | null> = ref<string | null>(null);
const successKey: Ref<string | null> = ref<string | null>(null);
const saving: Ref<boolean> = ref<boolean>(false);

/**
 * Загружает собственный профиль преподавателя.
 *
 * @returns Промис, завершающийся после загрузки или ошибки.
 * @throws Не выбрасывает исключений: `404` означает ещё не созданный профиль.
 * @remarks При отсутствии профиля форма остаётся пустой для создания.
 * @example
 * await loadProfile();
 */
async function loadProfile(): Promise<void> {
  loading.value = true;
  errorKey.value = null;

  if (auth.user === null) {
    loading.value = false;
    return;
  }

  try {
    const loaded: TeacherProfile = await fetchTeacherProfile(auth.user.id);
    profile.value = loaded;
    displayName.value = loaded.display_name;
    bio.value = loaded.bio ?? "";
  } catch (error) {
    const info = extractApiError(error);

    if (info.code === "not_found" || info.status === 404) {
      profile.value = null;
    } else {
      errorKey.value = resolveErrorKey(error);
    }
  } finally {
    loading.value = false;
  }
}

/**
 * Сохраняет профиль преподавателя (создаёт или обновляет).
 *
 * @returns Промис, завершающийся после сохранения или ошибки.
 * @throws Не выбрасывает исключений: ошибки показываются сообщением.
 * @remarks Публичность профиля меняет только завуч, директор или администратор.
 * @example
 * await saveProfile();
 */
async function saveProfile(): Promise<void> {
  if (auth.user === null) {
    return;
  }

  actionErrorKey.value = null;
  successKey.value = null;

  if (displayName.value.trim().length === 0) {
    actionErrorKey.value = "errors.validation_error";
    return;
  }

  saving.value = true;

  try {
    const saved: TeacherProfile = await updateTeacherProfile(auth.user.id, {
      display_name: displayName.value.trim(),
      bio: bio.value.trim() || null,
    });
    profile.value = saved;
    successKey.value = "cabinet.common.updated";
  } catch (error) {
    actionErrorKey.value = resolveErrorKey(error);
  } finally {
    saving.value = false;
  }
}

onMounted(() => {
  void loadProfile();
});
</script>

<template>
  <section class="space-y-5">
    <header>
      <h1 class="text-2xl font-bold tracking-tight text-slate-900 dark:text-white">
        {{ t("cabinet.teacher.profile.title") }}
      </h1>
      <p class="mt-1 text-sm text-slate-600 dark:text-slate-300">
        {{ t("cabinet.teacher.profile.subtitle") }}
      </p>
    </header>

    <p
      v-if="errorKey !== null"
      role="alert"
      class="rounded-xl border border-rose-200 bg-rose-50 px-4 py-3 text-sm text-rose-700 dark:border-rose-900/60 dark:bg-rose-950/40 dark:text-rose-300"
    >
      {{ t(errorKey) }}
    </p>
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

    <p v-if="loading" class="text-sm text-slate-500 dark:text-slate-400">{{ t("common.loading") }}</p>

    <form v-else class="space-y-4 cabinet-card" novalidate @submit.prevent="saveProfile">
      <div class="flex flex-wrap items-center gap-2">
        <span
          class="rounded-full px-2.5 py-1 text-xs font-semibold"
          :class="
            profile?.is_public
              ? 'bg-emerald-100 text-emerald-700 dark:bg-emerald-900/40 dark:text-emerald-200'
              : 'bg-slate-200 text-slate-600 dark:bg-slate-700 dark:text-slate-300'
          "
        >
          {{ profile?.is_public ? t("cabinet.head.teachers.published") : t("cabinet.head.teachers.hidden") }}
        </span>
        <p class="text-xs text-slate-500 dark:text-slate-400">
          {{ t("cabinet.teacher.profile.publicationNote") }}
        </p>
      </div>
      <div class="space-y-1">
        <label for="profile-name" class="cabinet-label">{{ t("cabinet.teacher.profile.displayName") }}</label>
        <input id="profile-name" v-model="displayName" type="text" class="cabinet-input" />
      </div>
      <div class="space-y-1">
        <label for="profile-bio" class="cabinet-label">{{ t("cabinet.teacher.profile.bio") }}</label>
        <textarea id="profile-bio" v-model="bio" rows="5" class="cabinet-input" />
      </div>
      <button type="submit" :disabled="saving" class="cabinet-btn-primary">
        {{ saving ? t("cabinet.common.saving") : t("cabinet.common.save") }}
      </button>
    </form>
  </section>
</template>
