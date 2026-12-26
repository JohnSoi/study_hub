/// Преобразование строковых wire-значений перечислений API.
library;

import 'package:built_value/serializer.dart';
import 'package:studyhub_api/studyhub_api.dart' show standardSerializers;

/// Возвращает wire-значение сгенерированного `EnumClass` для API.
String enumToWire(Object value, FullType enumType) {
  return standardSerializers.serialize(value, specifiedType: enumType)
      as String;
}

/// Разбирает wire-значение API в сгенерированный `EnumClass`.
T enumFromWire<T>(String value, FullType enumType) {
  return standardSerializers.deserialize(value, specifiedType: enumType) as T;
}
