<!--
  Рабочее пространство занятий группы: список занятий, переносы, онлайн-ссылки,
  проведение занятия и отметки посещаемости.
-->
<script setup lang="ts">
import { computed, onMounted, reactive, ref, watch, type ComputedRef, type Ref } from "vue";
import { useI18n } from "vue-i18n";

import {
  cancelLessonBySchool,
  fetchGroupLessons,
  fetchGroupStudents,
  fetchGroups,
  fetchLessonAttendance,
  markLessonHeld,
  rescheduleLesson,
  saveLessonAttendance,
  setLessonMeetingLink,
} from "../../api/academics";
import type { AttendanceStatus, Group, GroupStudent, Lesson } from "../../api/cabinetTypes";
import { resolveErrorKey } from "../../api/errors";
import { useUiStore } from "../../stores/ui";
import { formatDateTime } from "../../utils/format";
import DataState from "../DataState.vue";

interface Props {
  canManageSchedule: boolean;
}

const ATTENDANCE_STATUSES: readonly AttendanceStatus[] = ["present", "late", "absent", "excused"];

const props = defineProps<Props>();
const { t } = useI18n();
const ui = useUiStore();
const groups: Ref<Group[]> = ref<Group[]>([]);
const selectedGroupId: Ref<string> = ref<string>("");
const lessons: Ref<Lesson[]> = ref<Lesson[]>([]);
const students: Ref<GroupStudent[]> = ref<GroupStudent[]>([]);
const loading: Ref<boolean> = ref<boolean>(true);
const errorKey: Ref<string | null> = ref<string | null>(null);
const actionErrorKey: Ref<string | null> = ref<string | null>(null);
const successKey: Ref<string | null> = ref<string | null>(null);
const rescheduleValues = reactive<Record<string, string>>({});
const rescheduleReasons = reactive<Record<string, string>>({});
const cancelReasons = reactive<Record<string, string>>({});
const meetingUrls = reactive<Record<string, string>>({});
const activeAttendanceLessonId: Ref<string> = ref<string>("");
const attendanceMarks = reactive<Record<string, AttendanceStatus>>({});
const attendanceReason: Ref<string> = ref<string>("");
const attendanceSaving: Ref<boolean> = ref<boolean>(false);

const activeStudents: ComputedRef<GroupStudent[]> = computed<GroupStudent[]>(() =>
  students.value.filter((item: GroupStudent) => item.status === "active"),
);

/**
 * Загружает доступные группы и выбирает первую.
 *
 * @returns Промис, завершающийся после загрузки или ошибки.
 * @throws Не выбрасывает исключений: ошибки преобразуются в ключ i18n.
 * @remarks После выбора группы вызывается загрузка занятий и студентов.
 * @example
 * await loadGroups();
 */
async function loadGroups(): Promise<void> {
  loading.value = true;
  errorKey.value = null;

  try {
    groups.value = await fetchGroups();

    if (groups.value.length > 0) {
      selectedGroupId.value = groups.value[0].id;
      await loadGroupData();
    }
  } catch (error) {
    errorKey.value = resolveErrorKey(error);
  } finally {
    loading.value = false;
  }
}

/**
 * Загружает занятия и студентов выбранной группы.
 *
 * @returns Промис, завершающийся после загрузки или ошибки.
 * @throws Не выбрасывает исключений: ошибки показываются сообщением.
 * @remarks Заполняет поля ввода ссылки на встречу текущим значением.
 * @example
 * await loadGroupData();
 */
async function loadGroupData(): Promise<void> {
  if (selectedGroupId.value.length === 0) {
    return;
  }

  actionErrorKey.value = null;

  try {
    const [lessonList, studentList] = await Promise.all([
      fetchGroupLessons(selectedGroupId.value),
      fetchGroupStudents(selectedGroupId.value),
    ]);
    lessons.value = lessonList;
    students.value = studentList;

    for (const lesson of lessonList) {
      if (meetingUrls[lesson.id] === undefined) {
        meetingUrls[lesson.id] = lesson.meeting_url ?? "";
      }
    }
  } catch (error) {
    actionErrorKey.value = resolveErrorKey(error);
  }
}

/**
 * Отмечает занятие проведённым и обновляет список.
 *
 * @param lesson - Занятие из списка.
 * @returns Промис, завершающийся после обновления или ошибки.
 * @throws Не выбрасывает исключений: ошибки показываются сообщением.
 * @remarks Backend проверяет строгий порядок тем плана.
 * @example
 * await markHeld(lesson);
 */
async function markHeld(lesson: Lesson): Promise<void> {
  actionErrorKey.value = null;
  successKey.value = null;

  try {
    await markLessonHeld(lesson.id);
    successKey.value = "cabinet.common.updated";
    await loadGroupData();
  } catch (error) {
    actionErrorKey.value = resolveErrorKey(error);
  }
}

/**
 * Публикует онлайн-ссылку занятия.
 *
 * @param lesson - Занятие из списка.
 * @returns Промис, завершающийся после обновления или ошибки.
 * @throws Не выбрасывает исключений: ошибки показываются сообщением.
 * @remarks Ссылка должна быть валидным URL `http(s)`.
 * @example
 * await publishLink(lesson);
 */
async function publishLink(lesson: Lesson): Promise<void> {
  actionErrorKey.value = null;
  successKey.value = null;
  const url: string = meetingUrls[lesson.id]?.trim() ?? "";

  try {
    await setLessonMeetingLink(lesson.id, url);
    successKey.value = "cabinet.common.updated";
    await loadGroupData();
  } catch (error) {
    actionErrorKey.value = resolveErrorKey(error);
  }
}

/**
 * Переносит занятие на указанное локальное время.
 *
 * @param lesson - Занятие из списка.
 * @returns Промис, завершающийся после переноса или ошибки.
 * @throws Не выбрасывает исключений: ошибки показываются сообщением.
 * @remarks Время из `datetime-local` переводится в ISO 8601.
 * @example
 * await reschedule(lesson);
 */
async function reschedule(lesson: Lesson): Promise<void> {
  actionErrorKey.value = null;
  successKey.value = null;
  const value: string = rescheduleValues[lesson.id] ?? "";

  if (value.length === 0) {
    actionErrorKey.value = "errors.validation_error";
    return;
  }

  try {
    await rescheduleLesson(
      lesson.id,
      new Date(value).toISOString(),
      rescheduleReasons[lesson.id]?.trim() || undefined,
    );
    successKey.value = "cabinet.common.updated";
    await loadGroupData();
  } catch (error) {
    actionErrorKey.value = resolveErrorKey(error);
  }
}

/**
 * Отменяет занятие школой с указанной причиной.
 *
 * @param lesson - Занятие из списка.
 * @returns Промис, завершающийся после отмены или ошибки.
 * @throws Не выбрасывает исключений: ошибки показываются сообщением.
 * @remarks Причина отмены обязательна.
 * @example
 * await cancelLesson(lesson);
 */
async function cancelLesson(lesson: Lesson): Promise<void> {
  actionErrorKey.value = null;
  successKey.value = null;
  const reason: string = cancelReasons[lesson.id]?.trim() ?? "";

  if (reason.length === 0) {
    actionErrorKey.value = "errors.validation_error";
    return;
  }

  try {
    await cancelLessonBySchool(lesson.id, reason);
    successKey.value = "cabinet.common.updated";
    await loadGroupData();
  } catch (error) {
    actionErrorKey.value = resolveErrorKey(error);
  }
}

/**
 * Открывает панель посещаемости занятия и загружает существующие отметки.
 *
 * @param lesson - Занятие из списка.
 * @returns Промис, завершающийся после загрузки отметок или ошибки.
 * @throws Не выбрасывает исключений: ошибки показываются сообщением.
 * @remarks Для студентов без отметки подставляется статус `present`.
 * @example
 * await openAttendance(lesson);
 */
async function openAttendance(lesson: Lesson): Promise<void> {
  actionErrorKey.value = null;
  activeAttendanceLessonId.value = lesson.id;
  attendanceReason.value = "";

  try {
    const records = await fetchLessonAttendance(lesson.id);

    for (const student of activeStudents.value) {
      attendanceMarks[student.student_id] = "present";
    }

    for (const record of records) {
      attendanceMarks[record.student_id] = record.status;
    }
  } catch (error) {
    actionErrorKey.value = resolveErrorKey(error);
  }
}

/**
 * Сохраняет массовые отметки посещаемости активного занятия.
 *
 * @returns Промис, завершающийся после сохранения или ошибки.
 * @throws Не выбрасывает исключений: ошибки показываются сообщением.
 * @remarks Отправляются только активные студенты группы.
 * @example
 * await saveAttendance();
 */
async function saveAttendance(): Promise<void> {
  if (activeAttendanceLessonId.value.length === 0) {
    return;
  }

  attendanceSaving.value = true;
  actionErrorKey.value = null;
  successKey.value = null;

  try {
    const items = activeStudents.value.map((student: GroupStudent) => ({
      student_id: student.student_id,
      status: attendanceMarks[student.student_id] ?? "present",
    }));
    await saveLessonAttendance(
      activeAttendanceLessonId.value,
      items,
      attendanceReason.value.trim() || undefined,
    );
    successKey.value = "cabinet.common.updated";
  } catch (error) {
    actionErrorKey.value = resolveErrorKey(error);
  } finally {
    attendanceSaving.value = false;
  }
}

onMounted(() => {
  void loadGroups();
});

watch(selectedGroupId, () => {
  activeAttendanceLessonId.value = "";
  void loadGroupData();
});
</script>

<template>
  <div class="space-y-5">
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
      :empty="groups.length === 0"
      empty-key="cabinet.lessons.noGroups"
      @retry="loadGroups"
    >
      <div class="space-y-5">
        <div class="cabinet-card">
          <label for="lesson-group" class="cabinet-label">{{ t("cabinet.lessons.group") }}</label>
          <select id="lesson-group" v-model="selectedGroupId" class="cabinet-input mt-1 max-w-md">
            <option v-for="group in groups" :key="group.id" :value="group.id">{{ group.title }}</option>
          </select>
        </div>

        <DataState
          :loading="false"
          :error-key="null"
          :empty="lessons.length === 0"
          empty-key="cabinet.lessons.empty"
        >
          <div class="space-y-4">
            <article v-for="lesson in lessons" :key="lesson.id" class="cabinet-card space-y-3">
              <div class="flex flex-wrap items-start justify-between gap-2">
                <div>
                  <p class="text-sm font-semibold text-slate-900 dark:text-white">
                    {{ lesson.plan_item_title }}
                  </p>
                  <p class="text-xs text-slate-500 dark:text-slate-400">
                    {{ formatDateTime(lesson.starts_at, ui.locale) }} — {{ formatDateTime(lesson.ends_at, ui.locale) }}
                  </p>
                  <p class="text-xs text-slate-500 dark:text-slate-400">
                    {{ t(`delivery.${lesson.format}`) }} · {{ t(`cabinet.lessonStatus.${lesson.status}`) }}
                    <span v-if="lesson.location"> · {{ lesson.location }}</span>
                  </p>
                </div>
                <span
                  class="rounded-full px-2.5 py-1 text-xs font-semibold"
                  :class="
                    lesson.status === 'held'
                      ? 'bg-emerald-100 text-emerald-700 dark:bg-emerald-900/40 dark:text-emerald-200'
                      : lesson.status === 'planned'
                        ? 'bg-sky-100 text-sky-700 dark:bg-sky-500/20 dark:text-sky-200'
                        : 'bg-slate-200 text-slate-600 dark:bg-slate-700 dark:text-slate-300'
                  "
                >
                  {{ t(`cabinet.lessonStatus.${lesson.status}`) }}
                </span>
              </div>

              <div class="flex flex-wrap items-center gap-2">
                <button
                  v-if="lesson.status === 'planned'"
                  type="button"
                  class="cabinet-btn-primary px-3 py-1.5 text-xs"
                  @click="markHeld(lesson)"
                >
                  {{ t("cabinet.lessons.markHeld") }}
                </button>
                <button
                  type="button"
                  class="cabinet-btn-secondary px-3 py-1.5 text-xs"
                  @click="openAttendance(lesson)"
                >
                  {{ t("cabinet.lessons.attendance") }}
                </button>
              </div>

              <div class="grid gap-2 sm:grid-cols-[minmax(0,1fr)_auto] sm:items-end">
                <div class="space-y-1">
                  <label :for="`meeting-${lesson.id}`" class="cabinet-label">
                    {{ t("cabinet.lessons.meetingUrl") }}
                  </label>
                  <input
                    :id="`meeting-${lesson.id}`"
                    v-model="meetingUrls[lesson.id]"
                    type="url"
                    class="cabinet-input"
                    :placeholder="t('cabinet.lessons.meetingPlaceholder')"
                  />
                </div>
                <button
                  type="button"
                  class="cabinet-btn-secondary justify-center px-3 py-2 text-xs"
                  @click="publishLink(lesson)"
                >
                  {{ t("cabinet.lessons.publishLink") }}
                </button>
              </div>
              <p v-if="lesson.meeting_url" class="text-xs text-slate-500 dark:text-slate-400">
                <a :href="lesson.meeting_url" target="_blank" rel="noreferrer" class="text-indigo-600 underline dark:text-indigo-300">
                  {{ lesson.meeting_url }}
                </a>
              </p>

              <details v-if="props.canManageSchedule && lesson.status === 'planned'" class="rounded-xl border border-slate-200 p-3 dark:border-slate-800">
                <summary class="cursor-pointer text-xs font-semibold text-slate-700 dark:text-slate-200">
                  {{ t("cabinet.lessons.manageTitle") }}
                </summary>
                <div class="mt-3 grid gap-3 sm:grid-cols-2">
                  <div class="space-y-1">
                    <label :for="`reschedule-${lesson.id}`" class="cabinet-label">
                      {{ t("cabinet.lessons.newTime") }}
                    </label>
                    <input
                      :id="`reschedule-${lesson.id}`"
                      v-model="rescheduleValues[lesson.id]"
                      type="datetime-local"
                      class="cabinet-input"
                    />
                  </div>
                  <div class="space-y-1">
                    <label :for="`reschedule-reason-${lesson.id}`" class="cabinet-label">
                      {{ t("cabinet.lessons.reason") }}
                    </label>
                    <input
                      :id="`reschedule-reason-${lesson.id}`"
                      v-model="rescheduleReasons[lesson.id]"
                      type="text"
                      class="cabinet-input"
                    />
                  </div>
                  <div class="sm:col-span-2">
                    <button type="button" class="cabinet-btn-primary px-3 py-1.5 text-xs" @click="reschedule(lesson)">
                      {{ t("cabinet.lessons.reschedule") }}
                    </button>
                  </div>
                  <div class="space-y-1 sm:col-span-2">
                    <label :for="`cancel-reason-${lesson.id}`" class="cabinet-label">
                      {{ t("cabinet.lessons.cancelReason") }}
                    </label>
                    <input
                      :id="`cancel-reason-${lesson.id}`"
                      v-model="cancelReasons[lesson.id]"
                      type="text"
                      class="cabinet-input"
                    />
                  </div>
                  <div class="sm:col-span-2">
                    <button type="button" class="cabinet-btn-danger px-3 py-1.5 text-xs" @click="cancelLesson(lesson)">
                      {{ t("cabinet.lessons.cancelLesson") }}
                    </button>
                  </div>
                </div>
              </details>
            </article>

            <section v-if="activeAttendanceLessonId.length > 0" class="cabinet-card space-y-3">
              <h3 class="text-base font-semibold text-slate-900 dark:text-white">
                {{ t("cabinet.lessons.attendanceTitle") }}
              </h3>
              <div v-if="activeStudents.length > 0" class="space-y-2">
                <div
                  v-for="student in activeStudents"
                  :key="student.student_id"
                  class="flex flex-wrap items-center justify-between gap-2 rounded-lg border border-slate-200 px-3 py-2 dark:border-slate-800"
                >
                  <span class="font-mono text-xs text-slate-600 dark:text-slate-300">
                    {{ student.student_id.slice(0, 8) }}
                  </span>
                  <select v-model="attendanceMarks[student.student_id]" class="cabinet-input max-w-[200px] py-1.5 text-xs">
                    <option v-for="status in ATTENDANCE_STATUSES" :key="status" :value="status">
                      {{ t(`cabinet.attendanceStatus.${status}`) }}
                    </option>
                  </select>
                </div>
                <div class="space-y-1">
                  <label for="attendance-reason" class="cabinet-label">{{ t("cabinet.lessons.reason") }}</label>
                  <input id="attendance-reason" v-model="attendanceReason" type="text" class="cabinet-input" />
                </div>
                <button type="button" :disabled="attendanceSaving" class="cabinet-btn-primary" @click="saveAttendance">
                  {{ attendanceSaving ? t("cabinet.common.saving") : t("cabinet.common.save") }}
                </button>
              </div>
              <p v-else class="text-sm text-slate-500 dark:text-slate-400">
                {{ t("cabinet.lessons.noStudents") }}
              </p>
            </section>
          </div>
        </DataState>
      </div>
    </DataState>
  </div>
</template>
