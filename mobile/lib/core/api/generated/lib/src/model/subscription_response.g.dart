// GENERATED CODE - DO NOT MODIFY BY HAND

part of 'subscription_response.dart';

// **************************************************************************
// BuiltValueGenerator
// **************************************************************************

class _$SubscriptionResponse extends SubscriptionResponse {
  @override
  final String id;
  @override
  final String studentId;
  @override
  final String courseId;
  @override
  final int lessonsTotal;
  @override
  final int lessonsUsed;
  @override
  final int lessonsRemaining;
  @override
  final DateTime? validUntil;
  @override
  final SubscriptionStatus status;
  @override
  final DateTime createdAt;
  @override
  final DateTime updatedAt;

  factory _$SubscriptionResponse(
          [void Function(SubscriptionResponseBuilder)? updates]) =>
      (SubscriptionResponseBuilder()..update(updates))._build();

  _$SubscriptionResponse._(
      {required this.id,
      required this.studentId,
      required this.courseId,
      required this.lessonsTotal,
      required this.lessonsUsed,
      required this.lessonsRemaining,
      this.validUntil,
      required this.status,
      required this.createdAt,
      required this.updatedAt})
      : super._();
  @override
  SubscriptionResponse rebuild(
          void Function(SubscriptionResponseBuilder) updates) =>
      (toBuilder()..update(updates)).build();

  @override
  SubscriptionResponseBuilder toBuilder() =>
      SubscriptionResponseBuilder()..replace(this);

  @override
  bool operator ==(Object other) {
    if (identical(other, this)) return true;
    return other is SubscriptionResponse &&
        id == other.id &&
        studentId == other.studentId &&
        courseId == other.courseId &&
        lessonsTotal == other.lessonsTotal &&
        lessonsUsed == other.lessonsUsed &&
        lessonsRemaining == other.lessonsRemaining &&
        validUntil == other.validUntil &&
        status == other.status &&
        createdAt == other.createdAt &&
        updatedAt == other.updatedAt;
  }

  @override
  int get hashCode {
    var _$hash = 0;
    _$hash = $jc(_$hash, id.hashCode);
    _$hash = $jc(_$hash, studentId.hashCode);
    _$hash = $jc(_$hash, courseId.hashCode);
    _$hash = $jc(_$hash, lessonsTotal.hashCode);
    _$hash = $jc(_$hash, lessonsUsed.hashCode);
    _$hash = $jc(_$hash, lessonsRemaining.hashCode);
    _$hash = $jc(_$hash, validUntil.hashCode);
    _$hash = $jc(_$hash, status.hashCode);
    _$hash = $jc(_$hash, createdAt.hashCode);
    _$hash = $jc(_$hash, updatedAt.hashCode);
    _$hash = $jf(_$hash);
    return _$hash;
  }

  @override
  String toString() {
    return (newBuiltValueToStringHelper(r'SubscriptionResponse')
          ..add('id', id)
          ..add('studentId', studentId)
          ..add('courseId', courseId)
          ..add('lessonsTotal', lessonsTotal)
          ..add('lessonsUsed', lessonsUsed)
          ..add('lessonsRemaining', lessonsRemaining)
          ..add('validUntil', validUntil)
          ..add('status', status)
          ..add('createdAt', createdAt)
          ..add('updatedAt', updatedAt))
        .toString();
  }
}

class SubscriptionResponseBuilder
    implements Builder<SubscriptionResponse, SubscriptionResponseBuilder> {
  _$SubscriptionResponse? _$v;

  String? _id;
  String? get id => _$this._id;
  set id(String? id) => _$this._id = id;

  String? _studentId;
  String? get studentId => _$this._studentId;
  set studentId(String? studentId) => _$this._studentId = studentId;

  String? _courseId;
  String? get courseId => _$this._courseId;
  set courseId(String? courseId) => _$this._courseId = courseId;

  int? _lessonsTotal;
  int? get lessonsTotal => _$this._lessonsTotal;
  set lessonsTotal(int? lessonsTotal) => _$this._lessonsTotal = lessonsTotal;

  int? _lessonsUsed;
  int? get lessonsUsed => _$this._lessonsUsed;
  set lessonsUsed(int? lessonsUsed) => _$this._lessonsUsed = lessonsUsed;

  int? _lessonsRemaining;
  int? get lessonsRemaining => _$this._lessonsRemaining;
  set lessonsRemaining(int? lessonsRemaining) =>
      _$this._lessonsRemaining = lessonsRemaining;

  DateTime? _validUntil;
  DateTime? get validUntil => _$this._validUntil;
  set validUntil(DateTime? validUntil) => _$this._validUntil = validUntil;

  SubscriptionStatus? _status;
  SubscriptionStatus? get status => _$this._status;
  set status(SubscriptionStatus? status) => _$this._status = status;

  DateTime? _createdAt;
  DateTime? get createdAt => _$this._createdAt;
  set createdAt(DateTime? createdAt) => _$this._createdAt = createdAt;

  DateTime? _updatedAt;
  DateTime? get updatedAt => _$this._updatedAt;
  set updatedAt(DateTime? updatedAt) => _$this._updatedAt = updatedAt;

  SubscriptionResponseBuilder() {
    SubscriptionResponse._defaults(this);
  }

  SubscriptionResponseBuilder get _$this {
    final $v = _$v;
    if ($v != null) {
      _id = $v.id;
      _studentId = $v.studentId;
      _courseId = $v.courseId;
      _lessonsTotal = $v.lessonsTotal;
      _lessonsUsed = $v.lessonsUsed;
      _lessonsRemaining = $v.lessonsRemaining;
      _validUntil = $v.validUntil;
      _status = $v.status;
      _createdAt = $v.createdAt;
      _updatedAt = $v.updatedAt;
      _$v = null;
    }
    return this;
  }

  @override
  void replace(SubscriptionResponse other) {
    _$v = other as _$SubscriptionResponse;
  }

  @override
  void update(void Function(SubscriptionResponseBuilder)? updates) {
    if (updates != null) updates(this);
  }

  @override
  SubscriptionResponse build() => _build();

  _$SubscriptionResponse _build() {
    final _$result = _$v ??
        _$SubscriptionResponse._(
          id: BuiltValueNullFieldError.checkNotNull(
              id, r'SubscriptionResponse', 'id'),
          studentId: BuiltValueNullFieldError.checkNotNull(
              studentId, r'SubscriptionResponse', 'studentId'),
          courseId: BuiltValueNullFieldError.checkNotNull(
              courseId, r'SubscriptionResponse', 'courseId'),
          lessonsTotal: BuiltValueNullFieldError.checkNotNull(
              lessonsTotal, r'SubscriptionResponse', 'lessonsTotal'),
          lessonsUsed: BuiltValueNullFieldError.checkNotNull(
              lessonsUsed, r'SubscriptionResponse', 'lessonsUsed'),
          lessonsRemaining: BuiltValueNullFieldError.checkNotNull(
              lessonsRemaining, r'SubscriptionResponse', 'lessonsRemaining'),
          validUntil: validUntil,
          status: BuiltValueNullFieldError.checkNotNull(
              status, r'SubscriptionResponse', 'status'),
          createdAt: BuiltValueNullFieldError.checkNotNull(
              createdAt, r'SubscriptionResponse', 'createdAt'),
          updatedAt: BuiltValueNullFieldError.checkNotNull(
              updatedAt, r'SubscriptionResponse', 'updatedAt'),
        );
    replace(_$result);
    return _$result;
  }
}

// ignore_for_file: deprecated_member_use_from_same_package,type=lint
