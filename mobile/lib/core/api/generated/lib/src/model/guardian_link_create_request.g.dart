// GENERATED CODE - DO NOT MODIFY BY HAND

part of 'guardian_link_create_request.dart';

// **************************************************************************
// BuiltValueGenerator
// **************************************************************************

class _$GuardianLinkCreateRequest extends GuardianLinkCreateRequest {
  @override
  final String studentEmail;
  @override
  final String? relation;

  factory _$GuardianLinkCreateRequest(
          [void Function(GuardianLinkCreateRequestBuilder)? updates]) =>
      (GuardianLinkCreateRequestBuilder()..update(updates))._build();

  _$GuardianLinkCreateRequest._({required this.studentEmail, this.relation})
      : super._();
  @override
  GuardianLinkCreateRequest rebuild(
          void Function(GuardianLinkCreateRequestBuilder) updates) =>
      (toBuilder()..update(updates)).build();

  @override
  GuardianLinkCreateRequestBuilder toBuilder() =>
      GuardianLinkCreateRequestBuilder()..replace(this);

  @override
  bool operator ==(Object other) {
    if (identical(other, this)) return true;
    return other is GuardianLinkCreateRequest &&
        studentEmail == other.studentEmail &&
        relation == other.relation;
  }

  @override
  int get hashCode {
    var _$hash = 0;
    _$hash = $jc(_$hash, studentEmail.hashCode);
    _$hash = $jc(_$hash, relation.hashCode);
    _$hash = $jf(_$hash);
    return _$hash;
  }

  @override
  String toString() {
    return (newBuiltValueToStringHelper(r'GuardianLinkCreateRequest')
          ..add('studentEmail', studentEmail)
          ..add('relation', relation))
        .toString();
  }
}

class GuardianLinkCreateRequestBuilder
    implements
        Builder<GuardianLinkCreateRequest, GuardianLinkCreateRequestBuilder> {
  _$GuardianLinkCreateRequest? _$v;

  String? _studentEmail;
  String? get studentEmail => _$this._studentEmail;
  set studentEmail(String? studentEmail) => _$this._studentEmail = studentEmail;

  String? _relation;
  String? get relation => _$this._relation;
  set relation(String? relation) => _$this._relation = relation;

  GuardianLinkCreateRequestBuilder() {
    GuardianLinkCreateRequest._defaults(this);
  }

  GuardianLinkCreateRequestBuilder get _$this {
    final $v = _$v;
    if ($v != null) {
      _studentEmail = $v.studentEmail;
      _relation = $v.relation;
      _$v = null;
    }
    return this;
  }

  @override
  void replace(GuardianLinkCreateRequest other) {
    _$v = other as _$GuardianLinkCreateRequest;
  }

  @override
  void update(void Function(GuardianLinkCreateRequestBuilder)? updates) {
    if (updates != null) updates(this);
  }

  @override
  GuardianLinkCreateRequest build() => _build();

  _$GuardianLinkCreateRequest _build() {
    final _$result = _$v ??
        _$GuardianLinkCreateRequest._(
          studentEmail: BuiltValueNullFieldError.checkNotNull(
              studentEmail, r'GuardianLinkCreateRequest', 'studentEmail'),
          relation: relation,
        );
    replace(_$result);
    return _$result;
  }
}

// ignore_for_file: deprecated_member_use_from_same_package,type=lint
