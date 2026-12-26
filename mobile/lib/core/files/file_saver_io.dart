/// Сохранение скачанных файлов на мобильных и настольных платформах.
library;

import 'dart:io';

import 'package:path_provider/path_provider.dart';

/// Сохраняет байты файла в каталог документов приложения.
Future<String> saveDownloadedFile({
  required String filename,
  required List<int> bytes,
}) async {
  final Directory directory = await getApplicationDocumentsDirectory();
  final Directory target =
      Directory('${directory.path}${Platform.pathSeparator}StudyHub');

  if (!await target.exists()) {
    await target.create(recursive: true);
  }

  final String safeName = filename.replaceAll(RegExp(r'[\\/:*?"<>|]'), '_');
  final String fileName = safeName.trim().isEmpty ? 'file' : safeName.trim();
  final File file = File('${target.path}${Platform.pathSeparator}$fileName');

  await file.writeAsBytes(bytes, flush: true);

  return file.path;
}
