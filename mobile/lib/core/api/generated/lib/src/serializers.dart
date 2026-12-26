//
// AUTO-GENERATED FILE, DO NOT MODIFY!
//

// ignore_for_file: unused_import

import 'package:one_of_serializer/any_of_serializer.dart';
import 'package:one_of_serializer/one_of_serializer.dart';
import 'package:built_collection/built_collection.dart';
import 'package:built_value/json_object.dart';
import 'package:built_value/serializer.dart';
import 'package:built_value/standard_json_plugin.dart';
import 'package:built_value/iso_8601_date_time_serializer.dart';
import 'package:studyhub_api/src/date_serializer.dart';
import 'package:studyhub_api/src/model/date.dart';

import 'package:studyhub_api/src/model/app_version_info.dart';
import 'package:studyhub_api/src/model/change_password_request.dart';
import 'package:studyhub_api/src/model/device_platform.dart';
import 'package:studyhub_api/src/model/device_register_request.dart';
import 'package:studyhub_api/src/model/device_response.dart';
import 'package:studyhub_api/src/model/http_validation_error.dart';
import 'package:studyhub_api/src/model/locale.dart';
import 'package:studyhub_api/src/model/login_request.dart';
import 'package:studyhub_api/src/model/meta_response.dart';
import 'package:studyhub_api/src/model/profile_update_request.dart';
import 'package:studyhub_api/src/model/refresh_request.dart';
import 'package:studyhub_api/src/model/register_request.dart';
import 'package:studyhub_api/src/model/token_response.dart';
import 'package:studyhub_api/src/model/user_response.dart';
import 'package:studyhub_api/src/model/user_role.dart';
import 'package:studyhub_api/src/model/validation_error.dart';
import 'package:studyhub_api/src/model/validation_error_loc_inner.dart';

part 'serializers.g.dart';

@SerializersFor([
  AppVersionInfo,
  ChangePasswordRequest,
  DevicePlatform,
  DeviceRegisterRequest,
  DeviceResponse,
  HTTPValidationError,
  Locale,
  LoginRequest,
  MetaResponse,
  ProfileUpdateRequest,
  RefreshRequest,
  RegisterRequest,
  TokenResponse,
  UserResponse,
  UserRole,
  ValidationError,
  ValidationErrorLocInner,
])
Serializers serializers = (_$serializers.toBuilder()
      ..addBuilderFactory(
        const FullType(BuiltList, [FullType(DeviceResponse)]),
        () => ListBuilder<DeviceResponse>(),
      )
      ..add(const OneOfSerializer())
      ..add(const AnyOfSerializer())
      ..add(const DateSerializer())
      ..add(Iso8601DateTimeSerializer()))
    .build();

Serializers standardSerializers =
    (serializers.toBuilder()..addPlugin(StandardJsonPlugin())).build();
