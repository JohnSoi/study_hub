// GENERATED CODE - DO NOT MODIFY BY HAND

part of 'user_response.dart';

// **************************************************************************
// BuiltValueGenerator
// **************************************************************************

class _$UserResponse extends UserResponse {
  @override
  final String id;
  @override
  final String email;
  @override
  final UserRole role;
  @override
  final String fullName;
  @override
  final Locale locale;
  @override
  final bool isActive;
  @override
  final bool hasAllBranches;
  @override
  final bool mfaEnabled;
  @override
  final DateTime createdAt;

  factory _$UserResponse([void Function(UserResponseBuilder)? updates]) =>
      (UserResponseBuilder()..update(updates))._build();

  _$UserResponse._(
      {required this.id,
      required this.email,
      required this.role,
      required this.fullName,
      required this.locale,
      required this.isActive,
      required this.hasAllBranches,
      required this.mfaEnabled,
      required this.createdAt})
      : super._();
  @override
  UserResponse rebuild(void Function(UserResponseBuilder) updates) =>
      (toBuilder()..update(updates)).build();

  @override
  UserResponseBuilder toBuilder() => UserResponseBuilder()..replace(this);

  @override
  bool operator ==(Object other) {
    if (identical(other, this)) return true;
    return other is UserResponse &&
        id == other.id &&
        email == other.email &&
        role == other.role &&
        fullName == other.fullName &&
        locale == other.locale &&
        isActive == other.isActive &&
        hasAllBranches == other.hasAllBranches &&
        mfaEnabled == other.mfaEnabled &&
        createdAt == other.createdAt;
  }

  @override
  int get hashCode {
    var _$hash = 0;
    _$hash = $jc(_$hash, id.hashCode);
    _$hash = $jc(_$hash, email.hashCode);
    _$hash = $jc(_$hash, role.hashCode);
    _$hash = $jc(_$hash, fullName.hashCode);
    _$hash = $jc(_$hash, locale.hashCode);
    _$hash = $jc(_$hash, isActive.hashCode);
    _$hash = $jc(_$hash, hasAllBranches.hashCode);
    _$hash = $jc(_$hash, mfaEnabled.hashCode);
    _$hash = $jc(_$hash, createdAt.hashCode);
    _$hash = $jf(_$hash);
    return _$hash;
  }

  @override
  String toString() {
    return (newBuiltValueToStringHelper(r'UserResponse')
          ..add('id', id)
          ..add('email', email)
          ..add('role', role)
          ..add('fullName', fullName)
          ..add('locale', locale)
          ..add('isActive', isActive)
          ..add('hasAllBranches', hasAllBranches)
          ..add('mfaEnabled', mfaEnabled)
          ..add('createdAt', createdAt))
        .toString();
  }
}

class UserResponseBuilder
    implements Builder<UserResponse, UserResponseBuilder> {
  _$UserResponse? _$v;

  String? _id;
  String? get id => _$this._id;
  set id(String? id) => _$this._id = id;

  String? _email;
  String? get email => _$this._email;
  set email(String? email) => _$this._email = email;

  UserRole? _role;
  UserRole? get role => _$this._role;
  set role(UserRole? role) => _$this._role = role;

  String? _fullName;
  String? get fullName => _$this._fullName;
  set fullName(String? fullName) => _$this._fullName = fullName;

  Locale? _locale;
  Locale? get locale => _$this._locale;
  set locale(Locale? locale) => _$this._locale = locale;

  bool? _isActive;
  bool? get isActive => _$this._isActive;
  set isActive(bool? isActive) => _$this._isActive = isActive;

  bool? _hasAllBranches;
  bool? get hasAllBranches => _$this._hasAllBranches;
  set hasAllBranches(bool? hasAllBranches) =>
      _$this._hasAllBranches = hasAllBranches;

  bool? _mfaEnabled;
  bool? get mfaEnabled => _$this._mfaEnabled;
  set mfaEnabled(bool? mfaEnabled) => _$this._mfaEnabled = mfaEnabled;

  DateTime? _createdAt;
  DateTime? get createdAt => _$this._createdAt;
  set createdAt(DateTime? createdAt) => _$this._createdAt = createdAt;

  UserResponseBuilder() {
    UserResponse._defaults(this);
  }

  UserResponseBuilder get _$this {
    final $v = _$v;
    if ($v != null) {
      _id = $v.id;
      _email = $v.email;
      _role = $v.role;
      _fullName = $v.fullName;
      _locale = $v.locale;
      _isActive = $v.isActive;
      _hasAllBranches = $v.hasAllBranches;
      _mfaEnabled = $v.mfaEnabled;
      _createdAt = $v.createdAt;
      _$v = null;
    }
    return this;
  }

  @override
  void replace(UserResponse other) {
    _$v = other as _$UserResponse;
  }

  @override
  void update(void Function(UserResponseBuilder)? updates) {
    if (updates != null) updates(this);
  }

  @override
  UserResponse build() => _build();

  _$UserResponse _build() {
    final _$result = _$v ??
        _$UserResponse._(
          id: BuiltValueNullFieldError.checkNotNull(id, r'UserResponse', 'id'),
          email: BuiltValueNullFieldError.checkNotNull(
              email, r'UserResponse', 'email'),
          role: BuiltValueNullFieldError.checkNotNull(
              role, r'UserResponse', 'role'),
          fullName: BuiltValueNullFieldError.checkNotNull(
              fullName, r'UserResponse', 'fullName'),
          locale: BuiltValueNullFieldError.checkNotNull(
              locale, r'UserResponse', 'locale'),
          isActive: BuiltValueNullFieldError.checkNotNull(
              isActive, r'UserResponse', 'isActive'),
          hasAllBranches: BuiltValueNullFieldError.checkNotNull(
              hasAllBranches, r'UserResponse', 'hasAllBranches'),
          mfaEnabled: BuiltValueNullFieldError.checkNotNull(
              mfaEnabled, r'UserResponse', 'mfaEnabled'),
          createdAt: BuiltValueNullFieldError.checkNotNull(
              createdAt, r'UserResponse', 'createdAt'),
        );
    replace(_$result);
    return _$result;
  }
}

// ignore_for_file: deprecated_member_use_from_same_package,type=lint
