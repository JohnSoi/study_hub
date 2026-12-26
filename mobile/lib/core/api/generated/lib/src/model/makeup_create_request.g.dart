// GENERATED CODE - DO NOT MODIFY BY HAND

part of 'makeup_create_request.dart';

// **************************************************************************
// BuiltValueGenerator
// **************************************************************************

class _$MakeupCreateRequest extends MakeupCreateRequest {
  @override
  final String attendanceId;
  @override
  final String targetLessonId;

  factory _$MakeupCreateRequest(
          [void Function(MakeupCreateRequestBuilder)? updates]) =>
      (MakeupCreateRequestBuilder()..update(updates))._build();

  _$MakeupCreateRequest._(
      {required this.attendanceId, required this.targetLessonId})
      : super._();
  @override
  MakeupCreateRequest rebuild(
          void Function(MakeupCreateRequestBuilder) updates) =>
      (toBuilder()..update(updates)).build();

  @override
  MakeupCreateRequestBuilder toBuilder() =>
      MakeupCreateRequestBuilder()..replace(this);

  @override
  bool operator ==(Object other) {
    if (identical(other, this)) return true;
    return other is MakeupCreateRequest &&
        attendanceId == other.attendanceId &&
        targetLessonId == other.targetLessonId;
  }

  @override
  int get hashCode {
    var _$hash = 0;
    _$hash = $jc(_$hash, attendanceId.hashCode);
    _$hash = $jc(_$hash, targetLessonId.hashCode);
    _$hash = $jf(_$hash);
    return _$hash;
  }

  @override
  String toString() {
    return (newBuiltValueToStringHelper(r'MakeupCreateRequest')
          ..add('attendanceId', attendanceId)
          ..add('targetLessonId', targetLessonId))
        .toString();
  }
}

class MakeupCreateRequestBuilder
    implements Builder<MakeupCreateRequest, MakeupCreateRequestBuilder> {
  _$MakeupCreateRequest? _$v;

  String? _attendanceId;
  String? get attendanceId => _$this._attendanceId;
  set attendanceId(String? attendanceId) => _$this._attendanceId = attendanceId;

  String? _targetLessonId;
  String? get targetLessonId => _$this._targetLessonId;
  set targetLessonId(String? targetLessonId) =>
      _$this._targetLessonId = targetLessonId;

  MakeupCreateRequestBuilder() {
    MakeupCreateRequest._defaults(this);
  }

  MakeupCreateRequestBuilder get _$this {
    final $v = _$v;
    if ($v != null) {
      _attendanceId = $v.attendanceId;
      _targetLessonId = $v.targetLessonId;
      _$v = null;
    }
    return this;
  }

  @override
  void replace(MakeupCreateRequest other) {
    _$v = other as _$MakeupCreateRequest;
  }

  @override
  void update(void Function(MakeupCreateRequestBuilder)? updates) {
    if (updates != null) updates(this);
  }

  @override
  MakeupCreateRequest build() => _build();

  _$MakeupCreateRequest _build() {
    final _$result = _$v ??
        _$MakeupCreateRequest._(
          attendanceId: BuiltValueNullFieldError.checkNotNull(
              attendanceId, r'MakeupCreateRequest', 'attendanceId'),
          targetLessonId: BuiltValueNullFieldError.checkNotNull(
              targetLessonId, r'MakeupCreateRequest', 'targetLessonId'),
        );
    replace(_$result);
    return _$result;
  }
}

// ignore_for_file: deprecated_member_use_from_same_package,type=lint
