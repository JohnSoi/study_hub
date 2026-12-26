// GENERATED CODE - DO NOT MODIFY BY HAND

part of 'profile_update_request.dart';

// **************************************************************************
// BuiltValueGenerator
// **************************************************************************

class _$ProfileUpdateRequest extends ProfileUpdateRequest {
  @override
  final String? fullName;
  @override
  final Locale? locale;

  factory _$ProfileUpdateRequest(
          [void Function(ProfileUpdateRequestBuilder)? updates]) =>
      (ProfileUpdateRequestBuilder()..update(updates))._build();

  _$ProfileUpdateRequest._({this.fullName, this.locale}) : super._();
  @override
  ProfileUpdateRequest rebuild(
          void Function(ProfileUpdateRequestBuilder) updates) =>
      (toBuilder()..update(updates)).build();

  @override
  ProfileUpdateRequestBuilder toBuilder() =>
      ProfileUpdateRequestBuilder()..replace(this);

  @override
  bool operator ==(Object other) {
    if (identical(other, this)) return true;
    return other is ProfileUpdateRequest &&
        fullName == other.fullName &&
        locale == other.locale;
  }

  @override
  int get hashCode {
    var _$hash = 0;
    _$hash = $jc(_$hash, fullName.hashCode);
    _$hash = $jc(_$hash, locale.hashCode);
    _$hash = $jf(_$hash);
    return _$hash;
  }

  @override
  String toString() {
    return (newBuiltValueToStringHelper(r'ProfileUpdateRequest')
          ..add('fullName', fullName)
          ..add('locale', locale))
        .toString();
  }
}

class ProfileUpdateRequestBuilder
    implements Builder<ProfileUpdateRequest, ProfileUpdateRequestBuilder> {
  _$ProfileUpdateRequest? _$v;

  String? _fullName;
  String? get fullName => _$this._fullName;
  set fullName(String? fullName) => _$this._fullName = fullName;

  Locale? _locale;
  Locale? get locale => _$this._locale;
  set locale(Locale? locale) => _$this._locale = locale;

  ProfileUpdateRequestBuilder() {
    ProfileUpdateRequest._defaults(this);
  }

  ProfileUpdateRequestBuilder get _$this {
    final $v = _$v;
    if ($v != null) {
      _fullName = $v.fullName;
      _locale = $v.locale;
      _$v = null;
    }
    return this;
  }

  @override
  void replace(ProfileUpdateRequest other) {
    _$v = other as _$ProfileUpdateRequest;
  }

  @override
  void update(void Function(ProfileUpdateRequestBuilder)? updates) {
    if (updates != null) updates(this);
  }

  @override
  ProfileUpdateRequest build() => _build();

  _$ProfileUpdateRequest _build() {
    final _$result = _$v ??
        _$ProfileUpdateRequest._(
          fullName: fullName,
          locale: locale,
        );
    replace(_$result);
    return _$result;
  }
}

// ignore_for_file: deprecated_member_use_from_same_package,type=lint
