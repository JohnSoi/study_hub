/// Сохранение скачанных файлов в браузере (Flutter Web).
library;

import 'dart:js_interop';
import 'dart:typed_data';

import 'package:web/web.dart' as web;

/// Инициирует скачивание файла в браузере и возвращает его имя.
Future<String> saveDownloadedFile({
  required String filename,
  required List<int> bytes,
}) async {
  final Uint8List data = Uint8List.fromList(bytes);
  final web.Blob blob = web.Blob(<JSAny>[data.toJS].toJS);
  final String url = web.URL.createObjectURL(blob);
  final web.HTMLAnchorElement anchor = web.HTMLAnchorElement()
    ..href = url
    ..download = filename;
  anchor.style.display = 'none';
  web.document.body?.append(anchor);
  anchor.click();
  anchor.remove();
  web.URL.revokeObjectURL(url);

  return filename;
}
