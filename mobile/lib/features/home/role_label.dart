/// Локализация названий ролей пользователей.
library;

import '../../l10n/app_localizations.dart';

/// Возвращает локализованное название роли по коду из API.
String localizeRole(AppLocalizations l10n, String role) {
  switch (role) {
    case 'student':
      return l10n.roleStudent;
    case 'teacher':
      return l10n.roleTeacher;
    case 'parent':
      return l10n.roleParent;
    case 'admin':
      return l10n.roleAdmin;
    case 'director':
      return l10n.roleDirector;
    case 'academic_head':
      return l10n.roleAcademicHead;
    case 'manager':
      return l10n.roleManager;
    default:
      return role;
  }
}
