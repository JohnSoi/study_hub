<!--
  Кабинет директора: группы филиалов, создание и смена статуса.
-->
<script setup lang="ts">
import { computed, onMounted, ref, type ComputedRef, type Ref } from "vue";
import { useI18n } from "vue-i18n";

import { fetchBranches } from "../../../api/admin";
import { createGroup, fetchCourses, fetchGroups, updateGroupStatus } from "../../../api/academics";
import type { Branch, Course, Group, GroupStatus } from "../../../api/cabinetTypes";
import { resolveErrorKey } from "../../../api/errors";
import DataState from "../../../components/DataState.vue";
import { formatDate } from "../../../utils/format";
import { useUiStore } from "../../../stores/ui";

const NEXT_STATUS: Record<GroupStatus, GroupStatus | null> = {
  draft: "recruiting",
  recruiting: "active",
  active: "finished",
  finished: null,
  cancelled: null,
};

const { t } = useI18n();
const ui = useUiStore();
const groups: Ref<Group[]> = ref<Group[]>([]);
const courses: Ref<Course[]> = ref<Course[]>([]);
const branches: Ref<Branch[]> = ref<Branch[]>([]);
const loading: Ref<boolean> = ref<boolean>(true);
const errorKey: Ref<string | null> = ref<string | null>(null);
const actionErrorKey: Ref<string | null> = ref<string | null>(null);
const successKey: Ref<string | null> = ref<string | null>(null);
const showCreate: Ref<boolean> = ref<boolean>(false);
const creating: Ref<boolean> = ref<boolean>(false);
const formCourseId: Ref<string> = ref<string>("");
const formBranchId: Ref<string> = ref<string>("");
const formTitle: Ref<string> = ref<string>("");
const formStartDate: Ref<string> = ref<string>(new Date(Date.now() + 30 * 86400000).toISOString().slice(0, 10));
const formCapacity: Ref<string> = ref<string>("12");

const courseTitles: ComputedRef<Record<string, string>> = computed<Record<string, string>>(() => {
  const result: Record<string, string> = {};

  for (const course of courses.value) {
    result[course.id] = course.title;
  }

  return result;
});
const branchNames: ComputedRef<Record<string, string>> = computed<Record<string, string>>(() => {
  const result: Record<string, string> = {};

  for (const branch of branches.value) {
    result[branch.id] = branch.name;
  }

  return result;
});

/**
 * Загружает группы, курсы и филиалы директора.
 *
 * @returns Промис, завершающийся после загрузки или ошибки.
 * @throws Не выбрасывает исключений: ошибки преобразуются в ключ i18n.
 * @remarks Первый курс и филиал подставляются в форму создания.
 * @example
 * await loadGroups();
 */
async function loadGroups(): Promise<void> {
  loading.value = true;
  errorKey.value = null;

  try {
    const [groupList, courseList, branchList] = await Promise.all([
      fetchGroups(),
      fetchCourses(),
      fetchBranches(),
    ]);
    groups.value = groupList;
    courses.value = courseList;
    branches.value = branchList;

    if (formCourseId.value.length === 0 && courseList.length > 0) {
      formCourseId.value = courseList[0].id;
    }

    if (formBranchId.value.length === 0 && branchList.length > 0) {
      formBranchId.value = branchList[0].id;
    }
  } catch (error) {
    errorKey.value = resolveErrorKey(error);
  } finally {
    loading.value = false;
  }
}

/**
 * Создаёт новую группу в статусе `draft`.
 *
 * @returns Промис, завершающийся после создания или ошибки.
 * @throws Не выбрасывает исключений: ошибки формы показываются сообщением.
 * @remarks Вместимость должна быть положительным целым числом.
 * @example
 * await submitCreate();
 */
async function submitCreate(): Promise<void> {
  const capacity: number = Number(formCapacity.value);

  actionErrorKey.value = null;
  successKey.value = null;

  if (!Number.isFinite(capacity) || capacity <= 0 || formTitle.value.trim().length === 0) {
    actionErrorKey.value = "errors.validation_error";
    return;
  }

  creating.value = true;

  try {
    await createGroup({
      course_id: formCourseId.value,
      branch_id: formBranchId.value,
      title: formTitle.value.trim(),
      start_date: formStartDate.value,
      capacity: Math.round(capacity),
    });
    successKey.value = "cabinet.common.created";
    showCreate.value = false;
    formTitle.value = "";
    await loadGroups();
  } catch (error) {
    actionErrorKey.value = resolveErrorKey(error);
  } finally {
    creating.value = false;
  }
}

/**
 * Переводит группу в следующий статус.
 *
 * @param group - Группа из списка.
 * @returns Промис, завершающийся после обновления или ошибки.
 * @throws Не выбрасывает исключений: ошибки показываются сообщением.
 * @remarks Для запуска группы нужны преподаватель, план и слоты расписания.
 * @example
 * await advanceGroup(group);
 */
async function advanceGroup(group: Group): Promise<void> {
  const nextStatus: GroupStatus | null = NEXT_STATUS[group.status];

  if (nextStatus === null) {
    return;
  }

  actionErrorKey.value = null;
  successKey.value = null;

  try {
    await updateGroupStatus(group.id, nextStatus);
    successKey.value = "cabinet.common.updated";
    await loadGroups();
  } catch (error) {
    actionErrorKey.value = resolveErrorKey(error);
  }
}

onMounted(() => {
  void loadGroups();
});
</script>

<template>
  <section class="space-y-5">
    <header class="flex flex-wrap items-start justify-between gap-3">
      <div>
        <h1 class="text-2xl font-bold tracking-tight text-slate-900 dark:text-white">
          {{ t("cabinet.director.groups.title") }}
        </h1>
        <p class="mt-1 text-sm text-slate-600 dark:text-slate-300">
          {{ t("cabinet.director.groups.subtitle") }}
        </p>
      </div>
      <button type="button" class="cabinet-btn-primary" @click="showCreate = !showCreate">
        {{ showCreate ? t("cabinet.common.cancel") : t("cabinet.director.groups.create") }}
      </button>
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

    <form v-if="showCreate" class="grid gap-4 cabinet-card sm:grid-cols-2" novalidate @submit.prevent="submitCreate">
      <div class="space-y-1">
        <label for="group-course" class="cabinet-label">{{ t("cabinet.director.groups.course") }}</label>
        <select id="group-course" v-model="formCourseId" class="cabinet-input">
          <option v-for="course in courses" :key="course.id" :value="course.id">{{ course.title }}</option>
        </select>
      </div>
      <div class="space-y-1">
        <label for="group-branch" class="cabinet-label">{{ t("cabinet.director.groups.branch") }}</label>
        <select id="group-branch" v-model="formBranchId" class="cabinet-input">
          <option v-for="branch in branches" :key="branch.id" :value="branch.id">{{ branch.name }}</option>
        </select>
      </div>
      <div class="space-y-1">
        <label for="group-title" class="cabinet-label">{{ t("cabinet.director.groups.name") }}</label>
        <input id="group-title" v-model="formTitle" type="text" class="cabinet-input" />
      </div>
      <div class="space-y-1">
        <label for="group-start" class="cabinet-label">{{ t("cabinet.director.groups.startDate") }}</label>
        <input id="group-start" v-model="formStartDate" type="date" class="cabinet-input" />
      </div>
      <div class="space-y-1">
        <label for="group-capacity" class="cabinet-label">{{ t("cabinet.director.groups.capacity") }}</label>
        <input id="group-capacity" v-model="formCapacity" type="number" min="1" class="cabinet-input" />
      </div>
      <div class="flex items-end sm:col-span-2">
        <button type="submit" :disabled="creating" class="cabinet-btn-primary">
          {{ creating ? t("cabinet.common.saving") : t("cabinet.common.create") }}
        </button>
      </div>
    </form>

    <DataState
      :loading="loading"
      :error-key="errorKey"
      :empty="groups.length === 0"
      empty-key="cabinet.director.groups.empty"
      @retry="loadGroups"
    >
      <div class="grid gap-4">
        <article v-for="group in groups" :key="group.id" class="cabinet-card space-y-2">
          <div class="flex flex-wrap items-start justify-between gap-2">
            <div>
              <h2 class="text-lg font-semibold text-slate-900 dark:text-white">{{ group.title }}</h2>
              <p class="text-xs text-slate-500 dark:text-slate-400">
                {{ courseTitles[group.course_id] ?? group.course_id }} ·
                {{ branchNames[group.branch_id] ?? group.branch_id }} ·
                {{ t("cabinet.director.groups.startValue", { date: formatDate(group.start_date, ui.locale) }) }}
              </p>
            </div>
            <span class="rounded-full bg-indigo-100 px-2.5 py-1 text-xs font-semibold text-indigo-700 dark:bg-indigo-500/20 dark:text-indigo-200">
              {{ t(`cabinet.groupStatus.${group.status}`) }}
            </span>
          </div>
          <p class="text-sm text-slate-600 dark:text-slate-300">
            {{ t("cabinet.director.groups.capacityValue", { capacity: group.capacity }) }}
          </p>
          <div v-if="NEXT_STATUS[group.status] !== null" class="pt-1">
            <button type="button" class="cabinet-btn-secondary px-3 py-1.5 text-xs" @click="advanceGroup(group)">
              {{ t("cabinet.director.groups.moveTo", { status: t(`cabinet.groupStatus.${NEXT_STATUS[group.status]}`) }) }}
            </button>
          </div>
        </article>
      </div>
    </DataState>
  </section>
</template>
