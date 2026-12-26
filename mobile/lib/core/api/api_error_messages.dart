/// Локализация ошибок API StudyHub по безопасному коду и HTTP-статусу.
library;

import '../../l10n/app_localizations.dart';
import 'api_error.dart';

/// Преобразует [error] в локализованное сообщение без вывода сырого текста backend.
String localizeApiError(AppLocalizations l10n, Object error) {
  if (error is! ApiException) {
    return l10n.errorUnknown;
  }

  switch (error.code) {
    case 'invalid_credentials':
      return l10n.errorInvalidCredentials;
    case 'email_taken':
      return l10n.errorEmailTaken;
    case 'invalid_password':
      return l10n.errorInvalidPassword;
    case 'validation_error':
    case 'invalid_full_name':
      return l10n.errorValidation;
    case 'rate_limit_exceeded':
      return l10n.errorRateLimit;
    case 'invalid_token':
    case 'refresh_token_reused':
      return l10n.errorSessionExpired;
    case 'device_in_use':
      return l10n.errorDeviceInUse;
    case 'network_error':
      return l10n.errorNetwork;
    case 'timeout':
      return l10n.errorTimeout;
    case 'forbidden':
      return l10n.errorForbidden;
    case 'not_found':
      return l10n.errorNotFound;
    case 'conflict':
      return l10n.errorConflict;
    case 'internal_error':
      return l10n.errorInternal;
    case 'service_unavailable':
      return l10n.errorServiceUnavailable;
    case 'deadline_passed':
      return l10n.errorDeadlinePassed;
    case 'already_graded':
      return l10n.errorAlreadyGraded;
    case 'quiz_not_available':
      return l10n.errorQuizNotAvailable;
    case 'attempt_limit_reached':
      return l10n.errorAttemptLimitReached;
    case 'attempt_expired':
      return l10n.errorAttemptExpired;
    case 'attempt_already_completed':
      return l10n.errorAttemptAlreadyCompleted;
    case 'makeup_already_exists':
      return l10n.errorMakeupAlreadyBooked;
    case 'makeup_slot_full':
      return l10n.errorMakeupSlotFull;
    case 'makeup_time_conflict':
      return l10n.errorMakeupTimeConflict;
    case 'makeup_topic_mismatch':
      return l10n.errorMakeupTopicMismatch;
    case 'makeup_cancel_too_late':
      return l10n.errorMakeupCancelTooLate;
    case 'course_record_required':
      return l10n.errorCourseRecordRequired;
    case 'rating_not_allowed':
      return l10n.errorRatingNotAllowed;
    case 'self_rating_forbidden':
      return l10n.errorSelfRatingForbidden;
    case 'branch_closed':
      return l10n.errorBranchClosed;
    case 'plan_order_violation':
      return l10n.errorPlanOrderViolation;
    case 'mandatory_notification':
      return l10n.notificationsMandatory;
    case 'invalid_response':
      return l10n.errorUnknown;
  }

  switch (error.statusCode) {
    case 400:
      return l10n.errorBadRequest;
    case 401:
      return l10n.errorSessionExpired;
    case 403:
      return l10n.errorForbidden;
    case 404:
      return l10n.errorNotFound;
    case 409:
      return l10n.errorConflict;
    case 422:
      return l10n.errorValidation;
    case 429:
      return l10n.errorRateLimit;
    case 503:
      return l10n.errorServiceUnavailable;
  }

  if (error.statusCode != null && error.statusCode! >= 500) {
    return l10n.errorInternal;
  }

  return l10n.errorUnknown;
}
