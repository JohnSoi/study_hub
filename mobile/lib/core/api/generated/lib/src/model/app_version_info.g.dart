// GENERATED CODE - DO NOT MODIFY BY HAND

part of 'app_version_info.dart';

// **************************************************************************
// BuiltValueGenerator
// **************************************************************************

class _$AppVersionInfo extends AppVersionInfo {
  @override
  final String android;
  @override
  final String ios;

  factory _$AppVersionInfo([void Function(AppVersionInfoBuilder)? updates]) =>
      (AppVersionInfoBuilder()..update(updates))._build();

  _$AppVersionInfo._({required this.android, required this.ios}) : super._();
  @override
  AppVersionInfo rebuild(void Function(AppVersionInfoBuilder) updates) =>
      (toBuilder()..update(updates)).build();

  @override
  AppVersionInfoBuilder toBuilder() => AppVersionInfoBuilder()..replace(this);

  @override
  bool operator ==(Object other) {
    if (identical(other, this)) return true;
    return other is AppVersionInfo &&
        android == other.android &&
        ios == other.ios;
  }

  @override
  int get hashCode {
    var _$hash = 0;
    _$hash = $jc(_$hash, android.hashCode);
    _$hash = $jc(_$hash, ios.hashCode);
    _$hash = $jf(_$hash);
    return _$hash;
  }

  @override
  String toString() {
    return (newBuiltValueToStringHelper(r'AppVersionInfo')
          ..add('android', android)
          ..add('ios', ios))
        .toString();
  }
}

class AppVersionInfoBuilder
    implements Builder<AppVersionInfo, AppVersionInfoBuilder> {
  _$AppVersionInfo? _$v;

  String? _android;
  String? get android => _$this._android;
  set android(String? android) => _$this._android = android;

  String? _ios;
  String? get ios => _$this._ios;
  set ios(String? ios) => _$this._ios = ios;

  AppVersionInfoBuilder() {
    AppVersionInfo._defaults(this);
  }

  AppVersionInfoBuilder get _$this {
    final $v = _$v;
    if ($v != null) {
      _android = $v.android;
      _ios = $v.ios;
      _$v = null;
    }
    return this;
  }

  @override
  void replace(AppVersionInfo other) {
    _$v = other as _$AppVersionInfo;
  }

  @override
  void update(void Function(AppVersionInfoBuilder)? updates) {
    if (updates != null) updates(this);
  }

  @override
  AppVersionInfo build() => _build();

  _$AppVersionInfo _build() {
    final _$result = _$v ??
        _$AppVersionInfo._(
          android: BuiltValueNullFieldError.checkNotNull(
              android, r'AppVersionInfo', 'android'),
          ios: BuiltValueNullFieldError.checkNotNull(
              ios, r'AppVersionInfo', 'ios'),
        );
    replace(_$result);
    return _$result;
  }
}

// ignore_for_file: deprecated_member_use_from_same_package,type=lint
