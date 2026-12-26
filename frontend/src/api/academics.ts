/**
 * API-функции учебного процесса: курсы, группы, занятия, посещаемость,
 * материалы, задания, тесты и профили преподавателей.
 */
import { apiClient } from "./client";
import type {
  Assignment,
  AssignmentCreatePayload,
  AttendanceMarkPayload,
  AttendanceRecord,
  CalendarEvent,
  Course,
  Group,
  GroupCreatePayload,
  GroupStatus,
  GroupStudent,
  Lesson,
  MakeupBooking,
  Material,
  Quiz,
  QuizAttemptResult,
  QuizAttemptStart,
  QuizDetail,
  QuizStatus,
  Submission,
  TeacherProfile,
  TeacherProfileUpdatePayload,
} from "./cabinetTypes";

/**
 * Загружает доступные курсы.
 *
 * @returns Список курсов.
 * @throws AxiosError При ошибке API или недостатке прав.
 * @remarks Используется для выбора курса при создании группы и тарифов.
 * @example
 * const courses = await fetchCourses();
 */
export async function fetchCourses(): Promise<Course[]> {
  const response = await apiClient.get<Course[]>("/courses");
  return response.data;
}

/**
 * Загружает группы, видимые текущему пользователю.
 *
 * @returns Список групп с расписанием и преподавателями.
 * @throws AxiosError При ошибке API или недостатке прав.
 * @remarks Сотрудники видят группы по роли и филиалам.
 * @example
 * const groups = await fetchGroups();
 */
export async function fetchGroups(): Promise<Group[]> {
  const response = await apiClient.get<Group[]>("/groups");
  return response.data;
}

/**
 * Создаёт новую группу в статусе `draft`.
 *
 * @param payload - Параметры группы.
 * @returns Созданная группа.
 * @throws AxiosError При ошибке валидации, закрытом филиале или недостатке прав.
 * @remarks Для онлайн-курса требуется онлайн-филиал.
 * @example
 * const group = await createGroup({ course_id, branch_id, title: "B1", start_date: "2027-01-10", capacity: 12 });
 */
export async function createGroup(payload: GroupCreatePayload): Promise<Group> {
  const response = await apiClient.post<Group>("/groups", payload);
  return response.data;
}

/**
 * Меняет статус группы.
 *
 * @param groupId - UUID группы.
 * @param status - Новый статус группы.
 * @param reason - Необязательная причина отмены.
 * @returns Обновлённая группа.
 * @throws AxiosError При недопустимом переходе или недостатке прав.
 * @remarks Переходы ограничены матрицей статусов `draft → recruiting → active → finished`.
 * @example
 * const group = await updateGroupStatus(groupId, "recruiting");
 */
export async function updateGroupStatus(groupId: string, status: GroupStatus, reason?: string): Promise<Group> {
  const response = await apiClient.post<Group>(`/groups/${groupId}/status`, {
    status,
    reason: reason ?? null,
  });
  return response.data;
}

/**
 * Загружает студентов группы.
 *
 * @param groupId - UUID группы.
 * @returns Список записей студентов в группе.
 * @throws AxiosError При ошибке API или недостатке прав.
 * @remarks Включает активные, переведённые и исключённые записи.
 * @example
 * const students = await fetchGroupStudents(groupId);
 */
export async function fetchGroupStudents(groupId: string): Promise<GroupStudent[]> {
  const response = await apiClient.get<GroupStudent[]>(`/groups/${groupId}/students`);
  return response.data;
}

/**
 * Загружает занятия группы.
 *
 * @param groupId - UUID группы.
 * @returns Список занятий группы.
 * @throws AxiosError При ошибке API или недостатке прав.
 * @remarks Используется преподавателем, завучем и администратором.
 * @example
 * const lessons = await fetchGroupLessons(groupId);
 */
export async function fetchGroupLessons(groupId: string): Promise<Lesson[]> {
  const response = await apiClient.get<Lesson[]>(`/groups/${groupId}/lessons`);
  return response.data;
}

/**
 * Переносит занятие на новое время.
 *
 * @param lessonId - UUID занятия.
 * @param newStartsAt - Новое время начала в ISO 8601.
 * @param reason - Необязательная причина переноса.
 * @returns Обновлённое занятие.
 * @throws AxiosError При конфликте, прошедшем времени или недостатке прав.
 * @remarks Доступно администратору, директору и завучу своей группы.
 * @example
 * const lesson = await rescheduleLesson(lessonId, "2027-01-15T18:00:00Z", "Праздник");
 */
export async function rescheduleLesson(lessonId: string, newStartsAt: string, reason?: string): Promise<Lesson> {
  const response = await apiClient.post<Lesson>(`/lessons/${lessonId}/reschedule`, {
    new_starts_at: newStartsAt,
    reason: reason ?? null,
  });
  return response.data;
}

/**
 * Отменяет занятие школой с указанием причины.
 *
 * @param lessonId - UUID занятия.
 * @param reason - Причина отмены.
 * @returns Обновлённое занятие.
 * @throws AxiosError При ошибке валидации или недостатке прав.
 * @remarks Отмена школой не сдвигает темы плана.
 * @example
 * const lesson = await cancelLessonBySchool(lessonId, "Болезнь преподавателя");
 */
export async function cancelLessonBySchool(lessonId: string, reason: string): Promise<Lesson> {
  const response = await apiClient.post<Lesson>(`/lessons/${lessonId}/cancel-by-school`, { reason });
  return response.data;
}

/**
 * Отмечает занятие проведённым.
 *
 * @param lessonId - UUID занятия.
 * @returns Обновлённое занятие.
 * @throws AxiosError При нарушении порядка тем (`409`) или недостатке прав.
 * @remarks Создаёт начисление преподавателю по действующей ставке.
 * @example
 * const lesson = await markLessonHeld(lessonId);
 */
export async function markLessonHeld(lessonId: string): Promise<Lesson> {
  const response = await apiClient.post<Lesson>(`/lessons/${lessonId}/held`);
  return response.data;
}

/**
 * Публикует или обновляет онлайн-ссылку занятия.
 *
 * @param lessonId - UUID занятия.
 * @param meetingUrl - URL онлайн-встречи.
 * @returns Обновлённое занятие.
 * @throws AxiosError При неверном URL или недостатке прав.
 * @remarks Фиксирует время публикации ссылки.
 * @example
 * const lesson = await setLessonMeetingLink(lessonId, "https://meet.example.com/lesson");
 */
export async function setLessonMeetingLink(lessonId: string, meetingUrl: string): Promise<Lesson> {
  const response = await apiClient.put<Lesson>(`/lessons/${lessonId}/meeting-link`, {
    meeting_url: meetingUrl,
  });
  return response.data;
}

/**
 * Загружает календарь занятий пользователя за диапазон дат.
 *
 * @param from - Начальная дата `YYYY-MM-DD`.
 * @param to - Конечная дата `YYYY-MM-DD`.
 * @param tz - Необязательный часовой пояс IANA.
 * @returns События календаря согласно роли пользователя.
 * @throws AxiosError При неверном диапазоне/поясе или ошибке API.
 * @remarks Студент видит свои группы, родитель — подопечных, преподаватель — свои занятия.
 * @example
 * const events = await fetchCalendar("2027-01-01", "2027-01-31");
 */
export async function fetchCalendar(from: string, to: string, tz?: string): Promise<CalendarEvent[]> {
  const params: { from: string; to: string; tz?: string } = { from, to };

  if (tz !== undefined) {
    params.tz = tz;
  }

  const response = await apiClient.get<CalendarEvent[]>("/calendar", { params });
  return response.data;
}

/**
 * Загружает отметки посещаемости занятия.
 *
 * @param lessonId - UUID занятия.
 * @returns Список отметок посещаемости.
 * @throws AxiosError При ошибке API или недостатке прав.
 * @remarks Доступно преподавателям, завучу, администратору, директору, студенту и родителю.
 * @example
 * const records = await fetchLessonAttendance(lessonId);
 */
export async function fetchLessonAttendance(lessonId: string): Promise<AttendanceRecord[]> {
  const response = await apiClient.get<AttendanceRecord[]>(`/lessons/${lessonId}/attendance`);
  return response.data;
}

/**
 * Сохраняет массовые отметки посещаемости занятия.
 *
 * @param lessonId - UUID занятия.
 * @param items - Список отметок студентов.
 * @param reason - Причина исправления вне окна редактирования.
 * @returns Сохранённые отметки.
 * @throws AxiosError При ошибке валидации, конфликте или недостатке прав.
 * @remarks Отправляет заголовок `Idempotency-Key`, чтобы повтор не создавал дубли.
 * @example
 * const saved = await saveLessonAttendance(lessonId, [{ student_id, status: "present" }]);
 */
export async function saveLessonAttendance(
  lessonId: string,
  items: AttendanceMarkPayload[],
  reason?: string,
): Promise<AttendanceRecord[]> {
  const response = await apiClient.put<AttendanceRecord[]>(
    `/lessons/${lessonId}/attendance`,
    { items, reason: reason ?? null },
    { headers: { "Idempotency-Key": crypto.randomUUID() } },
  );
  return response.data;
}

/**
 * Загружает очередь отработок.
 *
 * @returns Список записей на отработку и об их статусах.
 * @throws AxiosError При ошибке API или недостатке прав.
 * @remarks Завуч видит очередь своих групп, студент и родитель — свои записи.
 * @example
 * const makeups = await fetchMakeups();
 */
export async function fetchMakeups(): Promise<MakeupBooking[]> {
  const response = await apiClient.get<MakeupBooking[]>("/makeups");
  return response.data;
}

/**
 * Загружает учебные материалы группы.
 *
 * @param groupId - UUID группы.
 * @returns Список материалов группы.
 * @throws AxiosError При ошибке API или недостатке прав.
 * @remarks Родитель не имеет доступа к материалам (403).
 * @example
 * const materials = await fetchGroupMaterials(groupId);
 */
export async function fetchGroupMaterials(groupId: string): Promise<Material[]> {
  const response = await apiClient.get<Material[]>(`/groups/${groupId}/materials`);
  return response.data;
}

/**
 * Скачивает файл материала через авторизованный запрос.
 *
 * @param materialId - UUID материала.
 * @returns Содержимое файла в виде `Blob`.
 * @throws AxiosError При ошибке API или отсутствии файла.
 * @remarks Возвращает файл для сохранения на клиенте; статика не используется.
 * @example
 * const blob = await downloadMaterial(materialId);
 */
export async function downloadMaterial(materialId: string): Promise<Blob> {
  const response = await apiClient.get<Blob>(`/materials/${materialId}/download`, { responseType: "blob" });
  return response.data;
}

/**
 * Загружает задания группы.
 *
 * @param groupId - UUID группы.
 * @returns Список заданий группы.
 * @throws AxiosError При ошибке API или недостатке прав.
 * @remarks Студент видит задания своей активной группы.
 * @example
 * const assignments = await fetchGroupAssignments(groupId);
 */
export async function fetchGroupAssignments(groupId: string): Promise<Assignment[]> {
  const response = await apiClient.get<Assignment[]>(`/groups/${groupId}/assignments`);
  return response.data;
}

/**
 * Создаёт задание в группе.
 *
 * @param groupId - UUID группы.
 * @param payload - Параметры задания.
 * @returns Созданное задание.
 * @throws AxiosError При ошибке валидации или недостатке прав.
 * @remarks Доступно преподавателю своей группы, завучу, директору и администратору.
 * @example
 * const assignment = await createAssignment(groupId, { title: "Эссе", due_at: "2027-02-01T18:00:00Z" });
 */
export async function createAssignment(groupId: string, payload: AssignmentCreatePayload): Promise<Assignment> {
  const response = await apiClient.post<Assignment>(`/groups/${groupId}/assignments`, payload);
  return response.data;
}

/**
 * Отправляет сдачу задания студентом (текст и/или файл).
 *
 * @param assignmentId - UUID задания.
 * @param form - Данные multipart-формы с текстом и файлом.
 * @returns Созданная или обновлённая сдача.
 * @throws AxiosError При дедлайне (`409`), ошибке валидации или недостатке прав.
 * @remarks До оценки повторная сдача перезаписывает предыдущую.
 * @example
 * const form = new FormData();
 * form.append("text_answer", "Ответ");
 * const submission = await submitAssignment(assignmentId, form);
 */
export async function submitAssignment(assignmentId: string, form: FormData): Promise<Submission> {
  const response = await apiClient.post<Submission>(`/assignments/${assignmentId}/submission`, form, {
    headers: { "Content-Type": "multipart/form-data" },
  });
  return response.data;
}

/**
 * Загружает свою сдачу задания студентом.
 *
 * @param assignmentId - UUID задания.
 * @returns Сдача студента.
 * @throws AxiosError Если сдача ещё не отправлена (`404`) или недостаточно прав.
 * @remarks Используется для отображения оценки и статуса сдачи.
 * @example
 * const submission = await fetchOwnSubmission(assignmentId);
 */
export async function fetchOwnSubmission(assignmentId: string): Promise<Submission> {
  const response = await apiClient.get<Submission>(`/assignments/${assignmentId}/submission`);
  return response.data;
}

/**
 * Загружает все сдачи задания для проверки преподавателем.
 *
 * @param assignmentId - UUID задания.
 * @returns Список сдач задания.
 * @throws AxiosError При ошибке API или недостатке прав.
 * @remarks Доступно преподавателю группы, завучу, директору и администратору.
 * @example
 * const submissions = await fetchAssignmentSubmissions(assignmentId);
 */
export async function fetchAssignmentSubmissions(assignmentId: string): Promise<Submission[]> {
  const response = await apiClient.get<Submission[]>(`/assignments/${assignmentId}/submissions`);
  return response.data;
}

/**
 * Выставляет оценку и отзыв по сдаче задания.
 *
 * @param submissionId - UUID сдачи.
 * @param payload - Балл и комментарий преподавателя.
 * @returns Оценённая сдача.
 * @throws AxiosError При балле вне диапазона или недостатке прав.
 * @remarks Статус сдачи переходит в `graded`; студенту отправляется уведомление.
 * @example
 * const submission = await gradeSubmission(submissionId, { score: 9, feedback: "Хорошо" });
 */
export async function gradeSubmission(
  submissionId: string,
  payload: { score: number; feedback?: string | null },
): Promise<Submission> {
  const response = await apiClient.patch<Submission>(`/submissions/${submissionId}/grade`, payload);
  return response.data;
}

/**
 * Загружает тесты группы.
 *
 * @param groupId - UUID группы.
 * @returns Список тестов группы.
 * @throws AxiosError При ошибке API или недостатке прав.
 * @remarks Студент видит опубликованные тесты; преподаватель — все.
 * @example
 * const quizzes = await fetchGroupQuizzes(groupId);
 */
export async function fetchGroupQuizzes(groupId: string): Promise<Quiz[]> {
  const response = await apiClient.get<Quiz[]>(`/groups/${groupId}/quizzes`);
  return response.data;
}

/**
 * Создаёт тест группы.
 *
 * @param groupId - UUID группы.
 * @param payload - Название и параметры теста.
 * @returns Созданный тест в статусе `draft`.
 * @throws AxiosError При ошибке валидации или недостатке прав.
 * @remarks Для публикации тест должен содержать хотя бы один вопрос.
 * @example
 * const quiz = await createQuiz(groupId, { title: "Тест 1", max_attempts: 2 });
 */
export async function createQuiz(
  groupId: string,
  payload: { title: string; description?: string | null; max_attempts?: number; passing_score?: number },
): Promise<Quiz> {
  const response = await apiClient.post<Quiz>(`/groups/${groupId}/quizzes`, payload);
  return response.data;
}

/**
 * Загружает детальную карточку теста с вопросами.
 *
 * @param quizId - UUID теста.
 * @returns Тест с вопросами и правильными ответами.
 * @throws AxiosError При ошибке API или недостатке прав.
 * @remarks Доступно преподавателю группы, завучу, директору и администратору.
 * @example
 * const quiz = await fetchQuizDetail(quizId);
 */
export async function fetchQuizDetail(quizId: string): Promise<QuizDetail> {
  const response = await apiClient.get<QuizDetail>(`/quizzes/${quizId}`);
  return response.data;
}

/**
 * Обновляет параметры или статус теста.
 *
 * @param quizId - UUID теста.
 * @param payload - Изменяемые поля теста.
 * @returns Обновлённый тест.
 * @throws AxiosError При ошибке валидации или недостатке прав.
 * @remarks Публикация (`status: "published"`) требует наличия вопросов.
 * @example
 * const quiz = await updateQuiz(quizId, { status: "published" });
 */
export async function updateQuiz(
  quizId: string,
  payload: { status?: QuizStatus; title?: string; description?: string | null },
): Promise<Quiz> {
  const response = await apiClient.patch<Quiz>(`/quizzes/${quizId}`, payload);
  return response.data;
}

/**
 * Добавляет вопрос в черновик теста.
 *
 * @param quizId - UUID теста.
 * @param payload - Тип, текст, варианты и правильный ответ вопроса.
 * @returns Созданный вопрос.
 * @throws AxiosError При ошибке валидации или если тест уже не черновик.
 * @remarks Доступно только для теста в статусе `draft`.
 * @example
 * const question = await addQuizQuestion(quizId, { type: "short_text", text: "2+2?", correct_answer: "4" });
 */
export async function addQuizQuestion(
  quizId: string,
  payload: {
    type: "single_choice" | "multiple_choice" | "short_text";
    text: string;
    options?: string[] | null;
    correct_answer: string | string[];
    points?: number;
  },
): Promise<QuizDetail["questions"][number]> {
  const response = await apiClient.post<QuizDetail["questions"][number]>(`/quizzes/${quizId}/questions`, payload);
  return response.data;
}

/**
 * Стартует или возобновляет попытку прохождения теста студентом.
 *
 * @param quizId - UUID теста.
 * @returns Попытка с вопросами без правильных ответов.
 * @throws AxiosError При недоступном окне, лимите попыток или недостатке прав.
 * @remarks Активная попытка возвращается повторно до истечения таймера.
 * @example
 * const attempt = await startQuizAttempt(quizId);
 */
export async function startQuizAttempt(quizId: string): Promise<QuizAttemptStart> {
  const response = await apiClient.post<QuizAttemptStart>(`/quizzes/${quizId}/attempts`);
  return response.data;
}

/**
 * Отправляет ответы на попытку теста и получает результат автопроверки.
 *
 * @param attemptId - UUID попытки.
 * @param answers - Ответы по идентификаторам вопросов.
 * @returns Результат попытки с процентом и признаком прохождения.
 * @throws AxiosError При истёкшей или завершённой попытке.
 * @remarks После отправки попытка становится `completed`.
 * @example
 * const result = await submitQuizAttempt(attemptId, { [questionId]: "4" });
 */
export async function submitQuizAttempt(
  attemptId: string,
  answers: Record<string, string | string[]>,
): Promise<QuizAttemptResult> {
  const response = await apiClient.post<QuizAttemptResult>(`/quiz-attempts/${attemptId}/submit`, { answers });
  return response.data;
}

/**
 * Загружает профиль преподавателя.
 *
 * @param teacherId - UUID преподавателя.
 * @returns Профиль преподавателя.
 * @throws AxiosError При ошибке API или недостатке прав.
 * @remarks Сотрудники с доступом к каталогу могут просматривать профиль.
 * @example
 * const profile = await fetchTeacherProfile(teacherId);
 */
export async function fetchTeacherProfile(teacherId: string): Promise<TeacherProfile> {
  const response = await apiClient.get<TeacherProfile>(`/teachers/${teacherId}/profile`);
  return response.data;
}

/**
 * Создаёт или обновляет собственный профиль преподавателя.
 *
 * @param teacherId - UUID преподавателя.
 * @param payload - Отображаемое имя, биография и ключ фото.
 * @returns Обновлённый профиль.
 * @throws AxiosError При недостатке прав или ошибке валидации.
 * @remarks Доступно только самому преподавателю; публичность не меняется.
 * @example
 * const profile = await updateTeacherProfile(teacherId, { display_name: "Иван Иванов", bio: "..." });
 */
export async function updateTeacherProfile(
  teacherId: string,
  payload: TeacherProfileUpdatePayload,
): Promise<TeacherProfile> {
  const response = await apiClient.patch<TeacherProfile>(`/teachers/${teacherId}/profile`, payload);
  return response.data;
}

/**
 * Публикует профиль преподавателя в публичном каталоге.
 *
 * @param teacherId - UUID преподавателя.
 * @returns Опубликованный профиль.
 * @throws AxiosError При недостатке прав или отсутствии профиля.
 * @remarks Доступно завучу, директору и администратору.
 * @example
 * const profile = await publishTeacherProfile(teacherId);
 */
export async function publishTeacherProfile(teacherId: string): Promise<TeacherProfile> {
  const response = await apiClient.post<TeacherProfile>(`/teachers/${teacherId}/profile/publish`);
  return response.data;
}

/**
 * Скрывает профиль преподавателя из публичного каталога.
 *
 * @param teacherId - UUID преподавателя.
 * @returns Скрытый профиль.
 * @throws AxiosError При недостатке прав или отсутствии профиля.
 * @remarks Доступно завучу, директору и администратору.
 * @example
 * const profile = await unpublishTeacherProfile(teacherId);
 */
export async function unpublishTeacherProfile(teacherId: string): Promise<TeacherProfile> {
  const response = await apiClient.post<TeacherProfile>(`/teachers/${teacherId}/profile/unpublish`);
  return response.data;
}
