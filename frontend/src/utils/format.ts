/**
 * Утилиты форматирования дат и денежных сумм для веб-интерфейса StudyHub.
 */
import type { Locale } from "../i18n";

function toIntlLocale(locale: Locale): string {
  return locale === "en" ? "en-US" : "ru-RU";
}

/**
 * Форматирует сумму в минорных единицах в локализованную строку валюты.
 *
 * @param amountMinor - Сумма в минорных единицах (копейках/центах).
 * @param currency - Код валюты ISO 4217.
 * @param locale - Язык форматирования (`ru` или `en`).
 * @returns Локализованная строка с суммой и символом/кодом валюты.
 * @throws Не выбрасывает исключений.
 * @remarks При неизвестном коде валюты возвращает числовую строку с кодом валюты.
 * @example
 * formatMoney(900000, "RUB", "ru");
 */
export function formatMoney(amountMinor: number, currency: string, locale: Locale): string {
  const amount: number = amountMinor / 100;

  try {
    return new Intl.NumberFormat(toIntlLocale(locale), {
      style: "currency",
      currency,
      minimumFractionDigits: 2,
      maximumFractionDigits: 2,
    }).format(amount);
  } catch {
    return `${amount.toFixed(2)} ${currency}`;
  }
}

/**
 * Форматирует дату `YYYY-MM-DD` без сдвига часового пояса.
 *
 * @param value - Строка даты в формате `YYYY-MM-DD`.
 * @param locale - Язык форматирования (`ru` или `en`).
 * @returns Локализованная дата без времени.
 * @throws Не выбрасывает исключений.
 * @remarks Для дат без времени создаётся локальная дата, чтобы избежать сдвига
 *          дня при разборе UTC-полуночи.
 * @example
 * formatDate("2027-01-15", "ru");
 */
export function formatDate(value: string, locale: Locale): string {
  const parts: string[] = value.split("-");
  let parsed: Date = new Date(value);

  if (parts.length === 3) {
    parsed = new Date(Number(parts[0]), Number(parts[1]) - 1, Number(parts[2]));
  }

  if (Number.isNaN(parsed.getTime())) {
    return value;
  }

  return new Intl.DateTimeFormat(toIntlLocale(locale), {
    year: "numeric",
    month: "long",
    day: "numeric",
  }).format(parsed);
}

/**
 * Форматирует дату и время ISO 8601 в локализованную строку.
 *
 * @param value - Строка даты-времени ISO 8601.
 * @param locale - Язык форматирования (`ru` или `en`).
 * @returns Локализованные дата и время (или исходная строка при ошибке разбора).
 * @throws Не выбрасывает исключений.
 * @remarks Используется для времени создания отзывов и заявок.
 * @example
 * formatDateTime("2026-12-26T10:00:00Z", "en");
 */
export function formatDateTime(value: string, locale: Locale): string {
  const parsed: Date = new Date(value);

  if (Number.isNaN(parsed.getTime())) {
    return value;
  }

  return new Intl.DateTimeFormat(toIntlLocale(locale), {
    year: "numeric",
    month: "long",
    day: "numeric",
    hour: "2-digit",
    minute: "2-digit",
  }).format(parsed);
}
