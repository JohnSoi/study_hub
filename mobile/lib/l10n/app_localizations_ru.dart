// ignore: unused_import
import 'package:intl/intl.dart' as intl;
import 'app_localizations.dart';

// ignore_for_file: type=lint

/// The translations for Russian (`ru`).
class AppLocalizationsRu extends AppLocalizations {
  AppLocalizationsRu([String locale = 'ru']) : super(locale);

  @override
  String get appTitle => 'StudyHub';

  @override
  String get loading => 'Загрузка…';

  @override
  String get retry => 'Повторить';

  @override
  String get settingsTitle => 'Настройки';

  @override
  String get settingsTheme => 'Тема';

  @override
  String get settingsLanguage => 'Язык';

  @override
  String get themeSystem => 'Системная';

  @override
  String get themeLight => 'Светлая';

  @override
  String get themeDark => 'Тёмная';

  @override
  String get languageRussian => 'Русский';

  @override
  String get languageEnglish => 'Английский';

  @override
  String get updateTitle => 'Требуется обновление';

  @override
  String updateMessage(String minVersion, String appVersion) {
    return 'Обновите StudyHub до версии $minVersion или новее. Текущая версия: $appVersion.';
  }

  @override
  String get startupErrorTitle => 'Не удалось запустить приложение';

  @override
  String get loginTitle => 'Вход в StudyHub';

  @override
  String get loginSubtitle => 'Войдите с помощью учётной записи StudyHub.';

  @override
  String get emailLabel => 'Email';

  @override
  String get emailHint => 'Ваш email';

  @override
  String get passwordLabel => 'Пароль';

  @override
  String get passwordHint => 'Минимум 15 символов';

  @override
  String get loginButton => 'Войти';

  @override
  String get loggingIn => 'Входим…';

  @override
  String get registerLinkPrompt => 'Нет аккаунта?';

  @override
  String get registerLink => 'Зарегистрироваться';

  @override
  String get sessionExpired => 'Сессия истекла. Войдите снова.';

  @override
  String get registerTitle => 'Регистрация студента';

  @override
  String get registerSubtitle => 'Создайте бесплатный аккаунт студента.';

  @override
  String get fullNameLabel => 'Полное имя';

  @override
  String get fullNameHint => 'Иван Иванов';

  @override
  String get passwordRequirements =>
      'Пароль должен содержать от 15 до 128 символов.';

  @override
  String get showPassword => 'Показать пароль';

  @override
  String get hidePassword => 'Скрыть пароль';

  @override
  String get registerButton => 'Зарегистрироваться';

  @override
  String get registering => 'Создаём аккаунт…';

  @override
  String get loginLinkPrompt => 'Уже есть аккаунт?';

  @override
  String get loginLink => 'Войти';

  @override
  String get validationRequired => 'Заполните это поле.';

  @override
  String get validationEmailInvalid => 'Введите корректный email.';

  @override
  String get validationPasswordShort =>
      'Пароль должен содержать минимум 15 символов.';

  @override
  String get homeTitle => 'StudyHub';

  @override
  String get homeSubtitle => 'Вы вошли в мобильное приложение StudyHub.';

  @override
  String welcome(String name) {
    return 'Здравствуйте, $name!';
  }

  @override
  String get roleLabel => 'Роль';

  @override
  String get logout => 'Выйти';

  @override
  String get logoutConfirmTitle => 'Выйти из аккаунта?';

  @override
  String get logoutConfirmMessage => 'Для продолжения потребуется войти снова.';

  @override
  String get cancel => 'Отмена';

  @override
  String get confirmLogout => 'Выйти';

  @override
  String get roleStudent => 'Студент';

  @override
  String get roleTeacher => 'Преподаватель';

  @override
  String get roleParent => 'Родитель';

  @override
  String get roleAdmin => 'Администратор';

  @override
  String get roleDirector => 'Директор';

  @override
  String get roleAcademicHead => 'Завуч';

  @override
  String get roleManager => 'Менеджер';

  @override
  String get errorNetwork =>
      'Не удалось связаться с сервером. Проверьте подключение и попробуйте снова.';

  @override
  String get errorTimeout => 'Сервер не ответил вовремя. Попробуйте ещё раз.';

  @override
  String get errorUnknown =>
      'Не удалось выполнить действие. Попробуйте ещё раз.';

  @override
  String get errorInvalidCredentials => 'Неверный email или пароль.';

  @override
  String get errorEmailTaken =>
      'Пользователь с таким email уже зарегистрирован.';

  @override
  String get errorInvalidPassword =>
      'Пароль должен содержать от 15 до 128 символов.';

  @override
  String get errorValidation => 'Проверьте введённые данные.';

  @override
  String get errorRateLimit => 'Слишком много запросов. Попробуйте чуть позже.';

  @override
  String get errorSessionExpired => 'Сессия истекла. Войдите снова.';

  @override
  String get errorDeviceInUse =>
      'Это устройство уже привязано к другому аккаунту.';

  @override
  String get errorInternal => 'Внутренняя ошибка сервера. Попробуйте позже.';

  @override
  String get errorServiceUnavailable =>
      'Сервис временно недоступен. Попробуйте позже.';

  @override
  String get errorForbidden => 'Недостаточно прав для этого действия.';

  @override
  String get errorBadRequest => 'Некорректный запрос.';

  @override
  String get errorNotFound => 'Запрошенные данные не найдены.';

  @override
  String get errorConflict =>
      'Действие конфликтует с текущим состоянием данных.';

  @override
  String get offlineCacheNotice =>
      'Показаны сохранённые данные — нет связи с сервером.';

  @override
  String get commonRefresh => 'Обновить';

  @override
  String get commonSave => 'Сохранить';

  @override
  String get commonOpen => 'Открыть';

  @override
  String get commonDownload => 'Скачать';

  @override
  String commonDownloaded(String path) {
    return 'Файл сохранён: $path';
  }

  @override
  String get commonApply => 'Применить';

  @override
  String get commonFrom => 'С';

  @override
  String get commonTo => 'По';

  @override
  String get commonPeriod => 'Период';

  @override
  String get commonNoData => 'Данных пока нет.';

  @override
  String get homeSectionSchedule => 'Расписание';

  @override
  String get homeSectionLearning => 'Обучение';

  @override
  String get homeSectionAttendance => 'Посещаемость и отработки';

  @override
  String get homeSectionFinance => 'Финансы';

  @override
  String get homeSectionReviews => 'Отзывы и оценки';

  @override
  String get homeSectionNotifications => 'Уведомления';

  @override
  String get homeSectionWards => 'Подопечные';

  @override
  String get homeSectionFamily => 'Семейные связи';

  @override
  String get homeSectionTeacherLessons => 'Занятия и отметки';

  @override
  String get homeSectionTeacherAssignments => 'Проверка заданий';

  @override
  String get homeSectionTeacherAnalytics => 'Аналитика';

  @override
  String get scheduleTitle => 'Расписание';

  @override
  String get scheduleEmpty => 'Занятий за выбранный период нет.';

  @override
  String get scheduleTopic => 'Тема';

  @override
  String get formatOffline => 'Очно';

  @override
  String get formatOnline => 'Онлайн';

  @override
  String get scheduleLocation => 'Место';

  @override
  String get scheduleOpenMeeting => 'Открыть онлайн-занятие';

  @override
  String get scheduleStatusPlanned => 'Запланировано';

  @override
  String get scheduleStatusHeld => 'Проведено';

  @override
  String get scheduleStatusCancelledBySchool => 'Отменено школой';

  @override
  String get scheduleStatusCancelledByTeacher => 'Отменено преподавателем';

  @override
  String scheduleCancelledReason(String reason) {
    return 'Причина отмены: $reason';
  }

  @override
  String get scheduleRescheduled => 'Перенесено';

  @override
  String get scheduleLessonDetails => 'Занятие';

  @override
  String get scheduleAttendance => 'Посещаемость';

  @override
  String get scheduleAttendanceEmpty => 'Отметок пока нет.';

  @override
  String get scheduleLinkOpenError => 'Не удалось открыть ссылку.';

  @override
  String get learningTitle => 'Обучение';

  @override
  String get learningGroup => 'Группа';

  @override
  String get learningNoGroups => 'Вы пока не записаны в активные группы.';

  @override
  String get learningTabCourse => 'Курс';

  @override
  String get learningTabMaterials => 'Материалы';

  @override
  String get learningTabAssignments => 'Задания';

  @override
  String get learningTabQuizzes => 'Тесты';

  @override
  String learningProgress(String done, String total) {
    return 'Пройдено тем: $done из $total';
  }

  @override
  String get learningTopicCompleted => 'Пройдена';

  @override
  String get learningTopicUpcoming => 'Впереди';

  @override
  String get learningNoTopics => 'Темы курса ещё не сформированы.';

  @override
  String get learningNoMaterials => 'Материалов пока нет.';

  @override
  String get learningMaterialTypeText => 'Текст';

  @override
  String get learningMaterialTypeLink => 'Ссылка';

  @override
  String get learningMaterialTypeFile => 'Файл';

  @override
  String get learningOpenLink => 'Открыть ссылку';

  @override
  String get learningDownloadFile => 'Скачать файл';

  @override
  String get learningNoAssignments => 'Заданий пока нет.';

  @override
  String learningAssignmentDue(String date) {
    return 'Срок: $date';
  }

  @override
  String learningAssignmentMaxScore(String score) {
    return 'Макс. балл: $score';
  }

  @override
  String get learningAssignmentStatusNone => 'Не сдано';

  @override
  String get learningAssignmentStatusSubmitted => 'Сдано';

  @override
  String get learningAssignmentStatusGraded => 'Оценено';

  @override
  String learningAssignmentScore(String score, String max) {
    return 'Оценка: $score из $max';
  }

  @override
  String get learningAssignmentLate => 'С опозданием';

  @override
  String learningAssignmentFeedback(String feedback) {
    return 'Комментарий: $feedback';
  }

  @override
  String get learningAssignmentAnswerLabel => 'Ответ';

  @override
  String get learningAssignmentAnswerHint =>
      'Введите ответ или прикрепите файл';

  @override
  String get learningAssignmentAttachFile => 'Прикрепить файл';

  @override
  String get learningAssignmentRemoveFile => 'Убрать файл';

  @override
  String get learningAssignmentSubmit => 'Сдать работу';

  @override
  String get learningAssignmentResubmit => 'Пересдать';

  @override
  String get learningAssignmentSubmitted => 'Работа отправлена.';

  @override
  String get learningAssignmentGradedLocked =>
      'Работа уже оценена, повторная сдача недоступна.';

  @override
  String get learningNoQuizzes => 'Тестов пока нет.';

  @override
  String learningQuizAttempts(String max) {
    return 'Попыток: $max';
  }

  @override
  String learningQuizPassing(String score) {
    return 'Проходной балл: $score%';
  }

  @override
  String learningQuizTimeLimit(String minutes) {
    return 'Время: $minutes мин.';
  }

  @override
  String get learningQuizStart => 'Начать тест';

  @override
  String learningQuizAttemptTitle(String number) {
    return 'Попытка №$number';
  }

  @override
  String learningQuizExpires(String date) {
    return 'До: $date';
  }

  @override
  String get learningQuizSubmit => 'Завершить тест';

  @override
  String learningQuizResult(String percent, String status) {
    return 'Результат: $percent% — $status';
  }

  @override
  String get learningQuizPassed => 'Зачтено';

  @override
  String get learningQuizFailed => 'Не зачтено';

  @override
  String learningQuizPoints(String points) {
    return 'Баллы: $points';
  }

  @override
  String get learningQuizAnswer => 'Ответ';

  @override
  String get learningQuizAnswerRequired => 'Ответьте на все вопросы.';

  @override
  String get attendanceTitle => 'Посещаемость и отработки';

  @override
  String get attendanceWard => 'Подопечный';

  @override
  String get attendanceSummary => 'Посещаемость';

  @override
  String attendanceTotal(String count) {
    return 'Всего отметок: $count';
  }

  @override
  String get attendancePresent => 'Присутствовал';

  @override
  String get attendanceLate => 'Опоздал';

  @override
  String get attendanceAbsent => 'Отсутствовал';

  @override
  String get attendanceExcused => 'Уважительная причина';

  @override
  String get attendanceMakeupAttended => 'Отработка';

  @override
  String attendanceRate(String rate) {
    return 'Посещаемость: $rate%';
  }

  @override
  String get attendanceGradesTitle => 'Оценки за период';

  @override
  String attendanceSubmissions(String total, String graded, String late) {
    return 'Задания: сдано $total, оценено $graded, просрочено $late';
  }

  @override
  String attendanceAverageScore(String percent) {
    return 'Средний балл: $percent%';
  }

  @override
  String attendanceQuizzes(String attempts, String passed) {
    return 'Тесты: попыток $attempts, пройдено $passed';
  }

  @override
  String get attendanceMakeupsTitle => 'Отработки';

  @override
  String get attendanceNoMakeups => 'Отработок нет.';

  @override
  String get attendanceMakeupStatusBooked => 'Записана';

  @override
  String get attendanceMakeupStatusAttended => 'Посещена';

  @override
  String get attendanceMakeupStatusMissed => 'Пропущена';

  @override
  String get attendanceMakeupStatusCancelled => 'Отменена';

  @override
  String attendanceMakeupLesson(String topic) {
    return 'Тема: $topic';
  }

  @override
  String attendanceMakeupTarget(String date, String group) {
    return 'На занятие: $date, $group';
  }

  @override
  String get attendanceCancelMakeup => 'Отменить отработку';

  @override
  String get attendanceMakeupCancelledSuccess => 'Отработка отменена.';

  @override
  String get attendanceMakeupBookedSuccess => 'Вы записаны на отработку.';

  @override
  String get attendanceBookNewTitle => 'Записаться на отработку';

  @override
  String get attendanceSelectMissedLesson => 'Выберите пропущенное занятие';

  @override
  String get attendanceNoMissedLessons =>
      'Прошедших занятий для отработки не найдено.';

  @override
  String get attendanceFindSlots => 'Найти свободные слоты';

  @override
  String get attendanceNoMissedAttendance =>
      'Пропуск не отмечен как уважительный или неуважительный.';

  @override
  String get attendanceNoSlots => 'Свободных слотов нет.';

  @override
  String attendanceSlotFreePlaces(String count) {
    return 'Свободных мест: $count';
  }

  @override
  String get attendanceBookSlot => 'Записаться';

  @override
  String attendanceMissedLesson(String topic, String date) {
    return 'Пропущено: $topic, $date';
  }

  @override
  String get financeTitle => 'Финансы';

  @override
  String get financeWard => 'Подопечный';

  @override
  String get financeNoWards => 'Нет подтверждённых подопечных.';

  @override
  String get financeEmpty => 'Финансовых данных пока нет.';

  @override
  String get financeSubscriptions => 'Абонементы';

  @override
  String financeSubscriptionRemaining(String remaining) {
    return 'Осталось занятий: $remaining';
  }

  @override
  String financeSubscriptionUsed(String used, String total) {
    return 'Использовано $used из $total';
  }

  @override
  String financeSubscriptionValidUntil(String date) {
    return 'Действует до: $date';
  }

  @override
  String get financeSubscriptionStatusActive => 'Активен';

  @override
  String get financeSubscriptionStatusExhausted => 'Исчерпан';

  @override
  String get financeSubscriptionStatusExpired => 'Истёк';

  @override
  String get financeSubscriptionStatusCancelled => 'Отменён';

  @override
  String get financeInvoices => 'Счета';

  @override
  String get financeInvoiceStatusUnpaid => 'Не оплачен';

  @override
  String get financeInvoiceStatusPaid => 'Оплачен';

  @override
  String get financeInvoiceStatusCancelled => 'Отменён';

  @override
  String get financeInvoiceStatusRefunded => 'Возврат';

  @override
  String financeInvoicePaidPart(String amount) {
    return 'Оплачено: $amount';
  }

  @override
  String financeInvoiceDue(String date) {
    return 'Оплатить до: $date';
  }

  @override
  String financeInvoiceIssued(String date) {
    return 'Выставлен: $date';
  }

  @override
  String get financeLedger => 'Журнал списаний';

  @override
  String get financeLedgerCharge => 'Списание за занятие';

  @override
  String get financeLedgerRefund => 'Возврат';

  @override
  String get financeLedgerAdjustment => 'Корректировка';

  @override
  String get financeLedgerTransferOut => 'Перенос';

  @override
  String get reviewsTitle => 'Отзывы и оценки';

  @override
  String get reviewsCourse => 'Курс';

  @override
  String get reviewsNoCourses => 'Нет курсов для отзыва.';

  @override
  String get reviewsMyReviews => 'Мои отзывы';

  @override
  String get reviewsNoReviews => 'Отзывов пока нет.';

  @override
  String get reviewsRating => 'Оценка';

  @override
  String get reviewsText => 'Текст отзыва';

  @override
  String get reviewsSend => 'Отправить отзыв';

  @override
  String get reviewsCreated => 'Отзыв отправлен на модерацию.';

  @override
  String get reviewsStatusPending => 'На модерации';

  @override
  String get reviewsStatusApproved => 'Опубликован';

  @override
  String get reviewsStatusRejected => 'Отклонён';

  @override
  String get reviewsTeacherTitle => 'Оценка преподавателя';

  @override
  String get reviewsTeacherId => 'ID преподавателя';

  @override
  String get reviewsLoadTeacher => 'Загрузить';

  @override
  String reviewsTeacherAverage(String value) {
    return 'Средняя оценка: $value';
  }

  @override
  String reviewsTeacherCount(String count) {
    return 'Оценок: $count';
  }

  @override
  String reviewsTeacherPublicNotEnough(String count) {
    return 'Публичная средняя появится после $count оценок.';
  }

  @override
  String get reviewsComment => 'Комментарий';

  @override
  String get reviewsSaveRating => 'Сохранить оценку';

  @override
  String get reviewsRatingSaved => 'Оценка сохранена.';

  @override
  String get reviewsCommentPending => 'Комментарий на модерации';

  @override
  String get reviewsNoTeacherComments => 'Одобренных комментариев пока нет.';

  @override
  String get reviewsTeacherInvalid => 'Введите корректный UUID преподавателя.';

  @override
  String get notificationsTitle => 'Уведомления';

  @override
  String get notificationsEmpty => 'Уведомлений пока нет.';

  @override
  String get notificationsTabFeed => 'Лента';

  @override
  String get notificationsTabPreferences => 'Настройки';

  @override
  String get notificationsPreferencesEmpty => 'Настроек уведомлений пока нет.';

  @override
  String get notificationsMandatory =>
      'Обязательное уведомление нельзя отключить.';

  @override
  String get notificationsChannelPush => 'Push';

  @override
  String get notificationsChannelEmail => 'Email';

  @override
  String get notificationsChannelTelegram => 'Telegram';

  @override
  String get wardsTitle => 'Подопечные';

  @override
  String get wardsTitleStudent => 'Семейные связи';

  @override
  String get wardsAddTitle => 'Добавить подопечного';

  @override
  String get wardsEmail => 'Email студента';

  @override
  String get wardsRelation => 'Родство';

  @override
  String get wardsRelationParent => 'Родитель';

  @override
  String get wardsRelationGuardian => 'Куратор';

  @override
  String get wardsAdd => 'Отправить запрос';

  @override
  String get wardsEmpty => 'Связей пока нет.';

  @override
  String get wardsStatusPending => 'Ожидает подтверждения';

  @override
  String get wardsStatusActive => 'Подтверждена';

  @override
  String get wardsStatusRevoked => 'Отозвана';

  @override
  String get wardsConfirm => 'Подтвердить';

  @override
  String get wardsRevoke => 'Отозвать';

  @override
  String get wardsRequestSent => 'Запрос отправлен студенту.';

  @override
  String get wardsConfirmedSuccess => 'Связь подтверждена.';

  @override
  String get wardsRevokedSuccess => 'Связь отозвана.';

  @override
  String wardsConfirmedAt(String date) {
    return 'Подтверждена $date';
  }

  @override
  String get wardsPendingForYou => 'Запросы на подтверждение';

  @override
  String get wardsMyLinks => 'Мои связи';

  @override
  String get teacherLessonsTitle => 'Занятия и отметки';

  @override
  String get teacherAssignmentsTitle => 'Проверка заданий';

  @override
  String get teacherAnalyticsTitle => 'Аналитика';

  @override
  String get teacherGroup => 'Группа';

  @override
  String get teacherNoGroups => 'Нет доступных групп.';

  @override
  String get teacherNoLessons => 'Занятий пока нет.';

  @override
  String get teacherMarkHeld => 'Провести занятие';

  @override
  String get teacherHeldSuccess => 'Занятие отмечено проведённым.';

  @override
  String get teacherMeetingLink => 'Ссылка на онлайн-занятие';

  @override
  String get teacherMeetingLinkHint => 'https://...';

  @override
  String get teacherPublishLink => 'Опубликовать ссылку';

  @override
  String get teacherLinkPublished => 'Ссылка опубликована.';

  @override
  String get teacherAttendance => 'Отметки посещаемости';

  @override
  String get teacherNoStudents => 'В группе нет активных студентов.';

  @override
  String get teacherReason => 'Причина исправления';

  @override
  String get teacherReasonHint => 'Если меняете уже выставленные отметки';

  @override
  String get teacherSaveAttendance => 'Сохранить отметки';

  @override
  String get teacherAttendanceSaved => 'Отметки сохранены.';

  @override
  String get teacherAssignmentsCreateTitle => 'Новое задание';

  @override
  String get teacherAssignmentTitle => 'Название';

  @override
  String get teacherAssignmentDescription => 'Описание';

  @override
  String get teacherAssignmentDue => 'Срок сдачи';

  @override
  String get teacherAssignmentMaxScore => 'Максимальный балл';

  @override
  String get teacherAssignmentAllowLate => 'Разрешить сдачу после срока';

  @override
  String get teacherAssignmentCreate => 'Создать задание';

  @override
  String get teacherAssignmentCreated => 'Задание создано.';

  @override
  String get teacherAssignmentSubmissions => 'Сдачи';

  @override
  String get teacherAssignmentNoSubmissions => 'Сдач пока нет.';

  @override
  String get teacherSubmissionText => 'Ответ студента';

  @override
  String get teacherSubmissionFile => 'Файл';

  @override
  String teacherSubmissionStudent(String id) {
    return 'Студент: $id';
  }

  @override
  String get teacherSubmissionLate => 'Сдано с опозданием';

  @override
  String get teacherSubmissionGrade => 'Оценка';

  @override
  String get teacherSubmissionFeedback => 'Комментарий';

  @override
  String get teacherSubmissionGradeButton => 'Оценить';

  @override
  String get teacherSubmissionGraded => 'Оценка выставлена.';

  @override
  String get teacherSubmissionStatusSubmitted => 'На проверке';

  @override
  String get teacherSubmissionStatusGraded => 'Оценено';

  @override
  String get teacherAnalyticsLessons => 'Занятия';

  @override
  String get teacherAnalyticsHours => 'Часы';

  @override
  String get teacherAnalyticsGroups => 'Активные группы';

  @override
  String get teacherAnalyticsAttendance => 'Посещаемость';

  @override
  String get teacherAnalyticsRating => 'Рейтинг';

  @override
  String teacherAnalyticsRatingsCount(String count) {
    return 'Оценок: $count';
  }

  @override
  String get teacherAnalyticsAccruals => 'Начисления';

  @override
  String get teacherAnalyticsNoData => 'Нет данных за период.';

  @override
  String get errorDeadlinePassed => 'Срок сдачи задания истёк.';

  @override
  String get errorAlreadyGraded => 'Работа уже оценена.';

  @override
  String get errorQuizNotAvailable => 'Тест сейчас недоступен.';

  @override
  String get errorAttemptLimitReached =>
      'Закончились попытки прохождения теста.';

  @override
  String get errorAttemptExpired => 'Время попытки истекло.';

  @override
  String get errorAttemptAlreadyCompleted => 'Попытка уже завершена.';

  @override
  String get errorMakeupAlreadyBooked =>
      'Отработка по этому пропуску уже записана.';

  @override
  String get errorMakeupSlotFull => 'На выбранном занятии нет свободных мест.';

  @override
  String get errorMakeupTimeConflict => 'У вас уже есть занятие в это время.';

  @override
  String get errorMakeupTopicMismatch =>
      'Тема занятия не совпадает с пропущенной.';

  @override
  String get errorMakeupCancelTooLate => 'Отработку уже нельзя отменить.';

  @override
  String get errorCourseRecordRequired =>
      'Нужна запись хотя бы в одну группу курса.';

  @override
  String get errorRatingNotAllowed =>
      'Оценка доступна только студентам преподавателя.';

  @override
  String get errorSelfRatingForbidden => 'Нельзя оценить самого себя.';

  @override
  String get errorBranchClosed => 'Филиал закрыт.';

  @override
  String get errorPlanOrderViolation => 'Нарушен порядок тем плана.';
}
