// GENERATED CODE - DO NOT MODIFY BY HAND

part of 'meta_response.dart';

// **************************************************************************
// BuiltValueGenerator
// **************************************************************************

class _$MetaResponse extends MetaResponse {
  @override
  final String apiVersion;
  @override
  final AppVersionInfo minAppVersion;

  factory _$MetaResponse([void Function(MetaResponseBuilder)? updates]) =>
      (MetaResponseBuilder()..update(updates))._build();

  _$MetaResponse._({required this.apiVersion, required this.minAppVersion})
      : super._();
  @override
  MetaResponse rebuild(void Function(MetaResponseBuilder) updates) =>
      (toBuilder()..update(updates)).build();

  @override
  MetaResponseBuilder toBuilder() => MetaResponseBuilder()..replace(this);

  @override
  bool operator ==(Object other) {
    if (identical(other, this)) return true;
    return other is MetaResponse &&
        apiVersion == other.apiVersion &&
        minAppVersion == other.minAppVersion;
  }

  @override
  int get hashCode {
    var _$hash = 0;
    _$hash = $jc(_$hash, apiVersion.hashCode);
    _$hash = $jc(_$hash, minAppVersion.hashCode);
    _$hash = $jf(_$hash);
    return _$hash;
  }

  @override
  String toString() {
    return (newBuiltValueToStringHelper(r'MetaResponse')
          ..add('apiVersion', apiVersion)
          ..add('minAppVersion', minAppVersion))
        .toString();
  }
}

class MetaResponseBuilder
    implements Builder<MetaResponse, MetaResponseBuilder> {
  _$MetaResponse? _$v;

  String? _apiVersion;
  String? get apiVersion => _$this._apiVersion;
  set apiVersion(String? apiVersion) => _$this._apiVersion = apiVersion;

  AppVersionInfoBuilder? _minAppVersion;
  AppVersionInfoBuilder get minAppVersion =>
      _$this._minAppVersion ??= AppVersionInfoBuilder();
  set minAppVersion(AppVersionInfoBuilder? minAppVersion) =>
      _$this._minAppVersion = minAppVersion;

  MetaResponseBuilder() {
    MetaResponse._defaults(this);
  }

  MetaResponseBuilder get _$this {
    final $v = _$v;
    if ($v != null) {
      _apiVersion = $v.apiVersion;
      _minAppVersion = $v.minAppVersion.toBuilder();
      _$v = null;
    }
    return this;
  }

  @override
  void replace(MetaResponse other) {
    _$v = other as _$MetaResponse;
  }

  @override
  void update(void Function(MetaResponseBuilder)? updates) {
    if (updates != null) updates(this);
  }

  @override
  MetaResponse build() => _build();

  _$MetaResponse _build() {
    _$MetaResponse _$result;
    try {
      _$result = _$v ??
          _$MetaResponse._(
            apiVersion: BuiltValueNullFieldError.checkNotNull(
                apiVersion, r'MetaResponse', 'apiVersion'),
            minAppVersion: minAppVersion.build(),
          );
    } catch (_) {
      late String _$failedField;
      try {
        _$failedField = 'minAppVersion';
        minAppVersion.build();
      } catch (e) {
        throw BuiltValueNestedFieldError(
            r'MetaResponse', _$failedField, e.toString());
      }
      rethrow;
    }
    replace(_$result);
    return _$result;
  }
}

// ignore_for_file: deprecated_member_use_from_same_package,type=lint
