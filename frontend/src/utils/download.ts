/**
 * Утилиты работы с файлами в браузере.
 */

/**
 * Инициирует скачивание `Blob` в браузере под указанным именем файла.
 *
 * @param blob - Содержимое файла.
 * @param filename - Имя сохраняемого файла.
 * @returns Ничего не возвращает.
 * @throws Не выбрасывает исключений.
 * @remarks Создаёт временную object URL и освобождает её после клика.
 * @example
 * const blob = await downloadMaterial(id);
 * saveBlobFile(blob, "lecture.pdf");
 */
export function saveBlobFile(blob: Blob, filename: string): void {
  const url: string = URL.createObjectURL(blob);
  const link: HTMLAnchorElement = document.createElement("a");
  link.href = url;
  link.download = filename;
  document.body.appendChild(link);
  link.click();
  link.remove();
  URL.revokeObjectURL(url);
}
