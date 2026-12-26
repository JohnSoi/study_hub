/// Локализация статусов, типов и форматов сгенерированных моделей API.
library;

import 'package:built_value/serializer.dart';
import 'package:studyhub_api/studyhub_api.dart' as generated;

import '../../l10n/app_localizations.dart';
import '../api/enum_wire.dart';

/// Возвращает wire-значение статуса посещаемости.
String attendanceStatusWire(generated.AttendanceStatus status) =>
    enumToWire(status, const FullType(generated.AttendanceStatus));

/// Локализует статус посещаемости по wire-значению.
String localizeAttendanceStatus(AppLocalizations l10n, String status) {
  switch (status) {
    case 'present':
      return l10n.attendancePresent;
    case 'late':
      return l10n.attendanceLate;
    case 'absent':
      return l10n.attendanceAbsent;
    case 'excused':
      return l10n.attendanceExcused;
    case 'makeup_attended':
      return l10n.attendanceMakeupAttended;
    default:
      return status;
  }
}

/// Возвращает wire-значение статуса занятия.
String lessonStatusWire(generated.LessonStatus status) =>
    enumToWire(status, const FullType(generated.LessonStatus));

/// Локализует статус занятия по wire-значению.
String localizeLessonStatus(AppLocalizations l10n, String status) {
  switch (status) {
    case 'planned':
      return l10n.scheduleStatusPlanned;
    case 'held':
      return l10n.scheduleStatusHeld;
    case 'cancelled_by_school':
      return l10n.scheduleStatusCancelledBySchool;
    case 'cancelled_by_teacher':
      return l10n.scheduleStatusCancelledByTeacher;
    default:
      return status;
  }
}

/// Локализует формат занятия (`offline` или `online`).
String localizeLessonFormat(AppLocalizations l10n, String format) {
  return format == 'online' ? l10n.formatOnline : l10n.formatOffline;
}

/// Возвращает wire-значение типа материала.
String materialTypeWire(generated.MaterialType type) =>
    enumToWire(type, const FullType(generated.MaterialType));

/// Локализует тип материала.
String localizeMaterialType(AppLocalizations l10n, String type) {
  switch (type) {
    case 'text':
      return l10n.learningMaterialTypeText;
    case 'link':
      return l10n.learningMaterialTypeLink;
    case 'file':
      return l10n.learningMaterialTypeFile;
    default:
      return type;
  }
}

/// Возвращает wire-значение статуса сдачи.
String submissionStatusWire(generated.SubmissionStatus status) =>
    enumToWire(status, const FullType(generated.SubmissionStatus));

/// Локализует статус сдачи.
String localizeSubmissionStatus(AppLocalizations l10n, String status) {
  return status == 'graded'
      ? l10n.teacherSubmissionStatusGraded
      : l10n.teacherSubmissionStatusSubmitted;
}

/// Возвращает wire-значение статуса отработки.
String makeupStatusWire(generated.MakeupStatus status) =>
    enumToWire(status, const FullType(generated.MakeupStatus));

/// Локализует статус отработки.
String localizeMakeupStatus(AppLocalizations l10n, String status) {
  switch (status) {
    case 'booked':
      return l10n.attendanceMakeupStatusBooked;
    case 'attended':
      return l10n.attendanceMakeupStatusAttended;
    case 'missed':
      return l10n.attendanceMakeupStatusMissed;
    case 'cancelled':
      return l10n.attendanceMakeupStatusCancelled;
    default:
      return status;
  }
}

/// Возвращает wire-значение статуса счёта.
String invoiceStatusWire(generated.InvoiceStatus status) =>
    enumToWire(status, const FullType(generated.InvoiceStatus));

/// Локализует статус счёта.
String localizeInvoiceStatus(AppLocalizations l10n, String status) {
  switch (status) {
    case 'unpaid':
      return l10n.financeInvoiceStatusUnpaid;
    case 'paid':
      return l10n.financeInvoiceStatusPaid;
    case 'cancelled':
      return l10n.financeInvoiceStatusCancelled;
    case 'refunded':
      return l10n.financeInvoiceStatusRefunded;
    default:
      return status;
  }
}

/// Возвращает wire-значение статуса абонемента.
String subscriptionStatusWire(generated.SubscriptionStatus status) =>
    enumToWire(status, const FullType(generated.SubscriptionStatus));

/// Локализует статус абонемента.
String localizeSubscriptionStatus(AppLocalizations l10n, String status) {
  switch (status) {
    case 'active':
      return l10n.financeSubscriptionStatusActive;
    case 'exhausted':
      return l10n.financeSubscriptionStatusExhausted;
    case 'expired':
      return l10n.financeSubscriptionStatusExpired;
    case 'cancelled':
      return l10n.financeSubscriptionStatusCancelled;
    default:
      return status;
  }
}

/// Возвращает wire-значение типа записи журнала списаний.
String ledgerTypeWire(generated.LedgerEntryType type) =>
    enumToWire(type, const FullType(generated.LedgerEntryType));

/// Локализует тип записи журнала списаний.
String localizeLedgerType(AppLocalizations l10n, String type) {
  switch (type) {
    case 'attendance_charge':
      return l10n.financeLedgerCharge;
    case 'refund':
      return l10n.financeLedgerRefund;
    case 'adjustment':
      return l10n.financeLedgerAdjustment;
    case 'transfer_out':
      return l10n.financeLedgerTransferOut;
    default:
      return type;
  }
}

/// Возвращает wire-значение статуса модерации.
String moderationStatusWire(generated.ModerationStatus status) =>
    enumToWire(status, const FullType(generated.ModerationStatus));

/// Локализует статус модерации отзыва.
String localizeModerationStatus(AppLocalizations l10n, String status) {
  switch (status) {
    case 'pending':
      return l10n.reviewsStatusPending;
    case 'approved':
      return l10n.reviewsStatusApproved;
    case 'rejected':
      return l10n.reviewsStatusRejected;
    default:
      return status;
  }
}

/// Возвращает wire-значение канала уведомлений.
String notificationChannelWire(generated.NotificationChannel channel) =>
    enumToWire(channel, const FullType(generated.NotificationChannel));

/// Локализует канал уведомлений.
String localizeNotificationChannel(AppLocalizations l10n, String channel) {
  switch (channel) {
    case 'push':
      return l10n.notificationsChannelPush;
    case 'email':
      return l10n.notificationsChannelEmail;
    case 'telegram':
      return l10n.notificationsChannelTelegram;
    default:
      return channel;
  }
}

/// Возвращает wire-значение статуса связи с подопечным.
String guardianLinkStatusWire(generated.GuardianLinkStatus status) =>
    enumToWire(status, const FullType(generated.GuardianLinkStatus));

/// Локализует статус связи с подопечным.
String localizeGuardianLinkStatus(AppLocalizations l10n, String status) {
  switch (status) {
    case 'pending':
      return l10n.wardsStatusPending;
    case 'active':
      return l10n.wardsStatusActive;
    case 'revoked':
      return l10n.wardsStatusRevoked;
    default:
      return status;
  }
}

/// Возвращает wire-значение типа вопроса теста.
String questionTypeWire(generated.QuestionType type) =>
    enumToWire(type, const FullType(generated.QuestionType));

/// Возвращает wire-значение статуса попытки теста.
String quizAttemptStatusWire(generated.QuizAttemptStatus status) =>
    enumToWire(status, const FullType(generated.QuizAttemptStatus));

/// Возвращает wire-значение статуса теста.
String quizStatusWire(generated.QuizStatus status) =>
    enumToWire(status, const FullType(generated.QuizStatus));
