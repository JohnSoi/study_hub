/// Безопасное открытие внешних HTTP(S)-ссылок.
library;

import 'package:url_launcher/url_launcher.dart';

/// Открывает внешний HTTP(S)-адрес; возвращает `false` при ошибке.
Future<bool> openExternalUrl(String value) async {
  final Uri? uri = Uri.tryParse(value.trim());

  if (uri == null || (uri.scheme != 'http' && uri.scheme != 'https')) {
    return false;
  }

  try {
    return await launchUrl(uri, mode: LaunchMode.externalApplication);
  } catch (_) {
    return false;
  }
}
