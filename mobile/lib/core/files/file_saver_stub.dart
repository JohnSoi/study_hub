/// Заглушка сохранения файлов для платформ без файловой системы.
library;

/// Возвращает имя файла без фактической записи.
Future<String> saveDownloadedFile({
  required String filename,
  required List<int> bytes,
}) async {
  return filename;
}
