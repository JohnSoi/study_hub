// GENERATED CODE - DO NOT MODIFY BY HAND

part of 'assignment_create_request.dart';

// **************************************************************************
// BuiltValueGenerator
// **************************************************************************

class _$AssignmentCreateRequest extends AssignmentCreateRequest {
  @override
  final String title;
  @override
  final String? description;
  @override
  final String? planItemId;
  @override
  final DateTime dueAt;
  @override
  final int? maxScore;
  @override
  final bool? allowLate;

  factory _$AssignmentCreateRequest(
          [void Function(AssignmentCreateRequestBuilder)? updates]) =>
      (AssignmentCreateRequestBuilder()..update(updates))._build();

  _$AssignmentCreateRequest._(
      {required this.title,
      this.description,
      this.planItemId,
      required this.dueAt,
      this.maxScore,
      this.allowLate})
      : super._();
  @override
  AssignmentCreateRequest rebuild(
          void Function(AssignmentCreateRequestBuilder) updates) =>
      (toBuilder()..update(updates)).build();

  @override
  AssignmentCreateRequestBuilder toBuilder() =>
      AssignmentCreateRequestBuilder()..replace(this);

  @override
  bool operator ==(Object other) {
    if (identical(other, this)) return true;
    return other is AssignmentCreateRequest &&
        title == other.title &&
        description == other.description &&
        planItemId == other.planItemId &&
        dueAt == other.dueAt &&
        maxScore == other.maxScore &&
        allowLate == other.allowLate;
  }

  @override
  int get hashCode {
    var _$hash = 0;
    _$hash = $jc(_$hash, title.hashCode);
    _$hash = $jc(_$hash, description.hashCode);
    _$hash = $jc(_$hash, planItemId.hashCode);
    _$hash = $jc(_$hash, dueAt.hashCode);
    _$hash = $jc(_$hash, maxScore.hashCode);
    _$hash = $jc(_$hash, allowLate.hashCode);
    _$hash = $jf(_$hash);
    return _$hash;
  }

  @override
  String toString() {
    return (newBuiltValueToStringHelper(r'AssignmentCreateRequest')
          ..add('title', title)
          ..add('description', description)
          ..add('planItemId', planItemId)
          ..add('dueAt', dueAt)
          ..add('maxScore', maxScore)
          ..add('allowLate', allowLate))
        .toString();
  }
}

class AssignmentCreateRequestBuilder
    implements
        Builder<AssignmentCreateRequest, AssignmentCreateRequestBuilder> {
  _$AssignmentCreateRequest? _$v;

  String? _title;
  String? get title => _$this._title;
  set title(String? title) => _$this._title = title;

  String? _description;
  String? get description => _$this._description;
  set description(String? description) => _$this._description = description;

  String? _planItemId;
  String? get planItemId => _$this._planItemId;
  set planItemId(String? planItemId) => _$this._planItemId = planItemId;

  DateTime? _dueAt;
  DateTime? get dueAt => _$this._dueAt;
  set dueAt(DateTime? dueAt) => _$this._dueAt = dueAt;

  int? _maxScore;
  int? get maxScore => _$this._maxScore;
  set maxScore(int? maxScore) => _$this._maxScore = maxScore;

  bool? _allowLate;
  bool? get allowLate => _$this._allowLate;
  set allowLate(bool? allowLate) => _$this._allowLate = allowLate;

  AssignmentCreateRequestBuilder() {
    AssignmentCreateRequest._defaults(this);
  }

  AssignmentCreateRequestBuilder get _$this {
    final $v = _$v;
    if ($v != null) {
      _title = $v.title;
      _description = $v.description;
      _planItemId = $v.planItemId;
      _dueAt = $v.dueAt;
      _maxScore = $v.maxScore;
      _allowLate = $v.allowLate;
      _$v = null;
    }
    return this;
  }

  @override
  void replace(AssignmentCreateRequest other) {
    _$v = other as _$AssignmentCreateRequest;
  }

  @override
  void update(void Function(AssignmentCreateRequestBuilder)? updates) {
    if (updates != null) updates(this);
  }

  @override
  AssignmentCreateRequest build() => _build();

  _$AssignmentCreateRequest _build() {
    final _$result = _$v ??
        _$AssignmentCreateRequest._(
          title: BuiltValueNullFieldError.checkNotNull(
              title, r'AssignmentCreateRequest', 'title'),
          description: description,
          planItemId: planItemId,
          dueAt: BuiltValueNullFieldError.checkNotNull(
              dueAt, r'AssignmentCreateRequest', 'dueAt'),
          maxScore: maxScore,
          allowLate: allowLate,
        );
    replace(_$result);
    return _$result;
  }
}

// ignore_for_file: deprecated_member_use_from_same_package,type=lint
