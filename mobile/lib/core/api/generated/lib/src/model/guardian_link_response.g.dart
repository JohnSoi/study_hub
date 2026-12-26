// GENERATED CODE - DO NOT MODIFY BY HAND

part of 'guardian_link_response.dart';

// **************************************************************************
// BuiltValueGenerator
// **************************************************************************

class _$GuardianLinkResponse extends GuardianLinkResponse {
  @override
  final String id;
  @override
  final String guardianId;
  @override
  final String guardianFullName;
  @override
  final String studentId;
  @override
  final String studentFullName;
  @override
  final String relation;
  @override
  final GuardianLinkStatus status;
  @override
  final DateTime? confirmedAt;
  @override
  final DateTime createdAt;

  factory _$GuardianLinkResponse(
          [void Function(GuardianLinkResponseBuilder)? updates]) =>
      (GuardianLinkResponseBuilder()..update(updates))._build();

  _$GuardianLinkResponse._(
      {required this.id,
      required this.guardianId,
      required this.guardianFullName,
      required this.studentId,
      required this.studentFullName,
      required this.relation,
      required this.status,
      this.confirmedAt,
      required this.createdAt})
      : super._();
  @override
  GuardianLinkResponse rebuild(
          void Function(GuardianLinkResponseBuilder) updates) =>
      (toBuilder()..update(updates)).build();

  @override
  GuardianLinkResponseBuilder toBuilder() =>
      GuardianLinkResponseBuilder()..replace(this);

  @override
  bool operator ==(Object other) {
    if (identical(other, this)) return true;
    return other is GuardianLinkResponse &&
        id == other.id &&
        guardianId == other.guardianId &&
        guardianFullName == other.guardianFullName &&
        studentId == other.studentId &&
        studentFullName == other.studentFullName &&
        relation == other.relation &&
        status == other.status &&
        confirmedAt == other.confirmedAt &&
        createdAt == other.createdAt;
  }

  @override
  int get hashCode {
    var _$hash = 0;
    _$hash = $jc(_$hash, id.hashCode);
    _$hash = $jc(_$hash, guardianId.hashCode);
    _$hash = $jc(_$hash, guardianFullName.hashCode);
    _$hash = $jc(_$hash, studentId.hashCode);
    _$hash = $jc(_$hash, studentFullName.hashCode);
    _$hash = $jc(_$hash, relation.hashCode);
    _$hash = $jc(_$hash, status.hashCode);
    _$hash = $jc(_$hash, confirmedAt.hashCode);
    _$hash = $jc(_$hash, createdAt.hashCode);
    _$hash = $jf(_$hash);
    return _$hash;
  }

  @override
  String toString() {
    return (newBuiltValueToStringHelper(r'GuardianLinkResponse')
          ..add('id', id)
          ..add('guardianId', guardianId)
          ..add('guardianFullName', guardianFullName)
          ..add('studentId', studentId)
          ..add('studentFullName', studentFullName)
          ..add('relation', relation)
          ..add('status', status)
          ..add('confirmedAt', confirmedAt)
          ..add('createdAt', createdAt))
        .toString();
  }
}

class GuardianLinkResponseBuilder
    implements Builder<GuardianLinkResponse, GuardianLinkResponseBuilder> {
  _$GuardianLinkResponse? _$v;

  String? _id;
  String? get id => _$this._id;
  set id(String? id) => _$this._id = id;

  String? _guardianId;
  String? get guardianId => _$this._guardianId;
  set guardianId(String? guardianId) => _$this._guardianId = guardianId;

  String? _guardianFullName;
  String? get guardianFullName => _$this._guardianFullName;
  set guardianFullName(String? guardianFullName) =>
      _$this._guardianFullName = guardianFullName;

  String? _studentId;
  String? get studentId => _$this._studentId;
  set studentId(String? studentId) => _$this._studentId = studentId;

  String? _studentFullName;
  String? get studentFullName => _$this._studentFullName;
  set studentFullName(String? studentFullName) =>
      _$this._studentFullName = studentFullName;

  String? _relation;
  String? get relation => _$this._relation;
  set relation(String? relation) => _$this._relation = relation;

  GuardianLinkStatus? _status;
  GuardianLinkStatus? get status => _$this._status;
  set status(GuardianLinkStatus? status) => _$this._status = status;

  DateTime? _confirmedAt;
  DateTime? get confirmedAt => _$this._confirmedAt;
  set confirmedAt(DateTime? confirmedAt) => _$this._confirmedAt = confirmedAt;

  DateTime? _createdAt;
  DateTime? get createdAt => _$this._createdAt;
  set createdAt(DateTime? createdAt) => _$this._createdAt = createdAt;

  GuardianLinkResponseBuilder() {
    GuardianLinkResponse._defaults(this);
  }

  GuardianLinkResponseBuilder get _$this {
    final $v = _$v;
    if ($v != null) {
      _id = $v.id;
      _guardianId = $v.guardianId;
      _guardianFullName = $v.guardianFullName;
      _studentId = $v.studentId;
      _studentFullName = $v.studentFullName;
      _relation = $v.relation;
      _status = $v.status;
      _confirmedAt = $v.confirmedAt;
      _createdAt = $v.createdAt;
      _$v = null;
    }
    return this;
  }

  @override
  void replace(GuardianLinkResponse other) {
    _$v = other as _$GuardianLinkResponse;
  }

  @override
  void update(void Function(GuardianLinkResponseBuilder)? updates) {
    if (updates != null) updates(this);
  }

  @override
  GuardianLinkResponse build() => _build();

  _$GuardianLinkResponse _build() {
    final _$result = _$v ??
        _$GuardianLinkResponse._(
          id: BuiltValueNullFieldError.checkNotNull(
              id, r'GuardianLinkResponse', 'id'),
          guardianId: BuiltValueNullFieldError.checkNotNull(
              guardianId, r'GuardianLinkResponse', 'guardianId'),
          guardianFullName: BuiltValueNullFieldError.checkNotNull(
              guardianFullName, r'GuardianLinkResponse', 'guardianFullName'),
          studentId: BuiltValueNullFieldError.checkNotNull(
              studentId, r'GuardianLinkResponse', 'studentId'),
          studentFullName: BuiltValueNullFieldError.checkNotNull(
              studentFullName, r'GuardianLinkResponse', 'studentFullName'),
          relation: BuiltValueNullFieldError.checkNotNull(
              relation, r'GuardianLinkResponse', 'relation'),
          status: BuiltValueNullFieldError.checkNotNull(
              status, r'GuardianLinkResponse', 'status'),
          confirmedAt: confirmedAt,
          createdAt: BuiltValueNullFieldError.checkNotNull(
              createdAt, r'GuardianLinkResponse', 'createdAt'),
        );
    replace(_$result);
    return _$result;
  }
}

// ignore_for_file: deprecated_member_use_from_same_package,type=lint
