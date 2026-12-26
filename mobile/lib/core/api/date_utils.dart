/// Вспомогательные преобразования дат для запросов API.
library;

import 'package:studyhub_api/studyhub_api.dart' as generated;

/// Преобразует [DateTime] в календарную дату сгенерированного API-клиента.
generated.Date toApiDate(DateTime value) {
  return generated.Date(value.year, value.month, value.day);
}
