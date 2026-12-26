<!--
  Кабинет завуча: публикация и скрытие профилей преподавателей своих групп.
-->
<script setup lang="ts">
import { onMounted, ref, type Ref } from "vue";
import { useI18n } from "vue-i18n";

import { fetchGroups, fetchTeacherProfile, publishTeacherProfile, unpublishTeacherProfile } from "../../../api/academics";
import type { Group, TeacherProfile } from "../../../api/cabinetTypes";
import { resolveErrorKey } from "../../../api/errors";
import DataState from "../../../components/DataState.vue";

const { t } = useI18n();
const profiles: Ref<TeacherProfile[]> = ref<TeacherProfile[]>([]);
const loading: Ref<boolean> = ref<boolean>(true);
const errorKey: Ref<string | null> = ref<string | null>(null);
const actionErrorKey: Ref<string | null> = ref<string | null>(null);
const successKey: Ref<string | null> = ref<string | null>(null);

/**
 * Загружает преподавателей своих групп и их профили.
 *
 * @returns Промис, завершающийся после загрузки или ошибки.
 * @throws Не выбрасывает исключений: ошибки преобразуются в ключ i18n.
 * @remarks Уникальные UUID преподавателей берутся из активных назначений групп.
 * @example
 * await loadProfiles();
 */
async function loadProfiles(): Promise<void> {
  loading.value = true;
  errorKey.value = null;

  try {
    const groups: Group[] = await fetchGroups();
    const teacherIds: string[] = [];

    for (const group of groups) {
      for (const assignment of group.teachers) {
        if (assignment.unassigned_at === null && !teacherIds.includes(assignment.teacher_id)) {
          teacherIds.push(assignment.teacher_id);
        }
      }
    }

    const loaded: TeacherProfile[] = [];

    for (const teacherId of teacherIds) {
      try {
        loaded.push(await fetchTeacherProfile(teacherId));
      } catch {
        // Профиль мог ещё не быть создан преподавателем.
      }
    }

    profiles.value = loaded;
  } catch (error) {
    errorKey.value = resolveErrorKey(error);
  } finally {
    loading.value = false;
  }
}

/**
 * Публикует или скрывает профиль преподавателя.
 *
 * @param profile - Профиль преподавателя.
 * @returns Промис, завершающийся после обновления или ошибки.
 * @throws Не выбрасывает исключений: ошибки показываются сообщением.
 * @remarks Действие зависит от текущего флага `is_public`.
 * @example
 * await togglePublication(profile);
 */
async function togglePublication(profile: TeacherProfile): Promise<void> {
  actionErrorKey.value = null;
  successKey.value = null;

  try {
    if (profile.is_public) {
      await unpublishTeacherProfile(profile.user_id);
    } else {
      await publishTeacherProfile(profile.user_id);
    }

    successKey.value = "cabinet.common.updated";
    await loadProfiles();
  } catch (error) {
    actionErrorKey.value = resolveErrorKey(error);
  }
}

onMounted(() => {
  void loadProfiles();
});
</script>

<template>
  <section class="space-y-5">
    <header>
      <h1 class="text-2xl font-bold tracking-tight text-slate-900 dark:text-white">
        {{ t("cabinet.head.teachers.title") }}
      </h1>
      <p class="mt-1 text-sm text-slate-600 dark:text-slate-300">{{ t("cabinet.head.teachers.subtitle") }}</p>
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

    <DataState
      :loading="loading"
      :error-key="errorKey"
      :empty="profiles.length === 0"
      empty-key="cabinet.head.teachers.empty"
      @retry="loadProfiles"
    >
      <div class="space-y-3">
        <article v-for="profile in profiles" :key="profile.id" class="cabinet-card space-y-2">
          <div class="flex flex-wrap items-center justify-between gap-2">
            <div>
              <h2 class="text-base font-semibold text-slate-900 dark:text-white">{{ profile.display_name }}</h2>
              <p class="text-xs text-slate-500 dark:text-slate-400">
                {{ profile.is_public ? t("cabinet.head.teachers.published") : t("cabinet.head.teachers.hidden") }}
              </p>
            </div>
            <button type="button" class="cabinet-btn-secondary px-3 py-1.5 text-xs" @click="togglePublication(profile)">
              {{ profile.is_public ? t("cabinet.head.teachers.unpublish") : t("cabinet.head.teachers.publish") }}
            </button>
          </div>
          <p class="text-sm text-slate-600 dark:text-slate-300">
            {{ profile.bio ?? t("teachers.bioEmpty") }}
          </p>
        </article>
      </div>
    </DataState>
  </section>
</template>
