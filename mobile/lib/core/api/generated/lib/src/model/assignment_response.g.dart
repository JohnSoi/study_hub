// GENERATED CODE - DO NOT MODIFY BY HAND

part of 'assignment_response.dart';

// **************************************************************************
// BuiltValueGenerator
// **************************************************************************

class _$AssignmentResponse extends AssignmentResponse {
  @override
  final String id;
  @override
  final String groupId;
  @override
  final String? planItemId;
  @override
  final String title;
  @override
  final String? description;
  @override
  final DateTime dueAt;
  @override
  final int maxScore;
  @override
  final bool allowLate;
  @override
  final String? createdBy;
  @override
  final String createdVia;
  @override
  final DateTime createdAt;
  @override
  final DateTime updatedAt;

  factory _$AssignmentResponse(
          [void Function(AssignmentResponseBuilder)? updates]) =>
      (AssignmentResponseBuilder()..update(updates))._build();

  _$AssignmentResponse._(
      {required this.id,
      required this.groupId,
      this.planItemId,
      required this.title,
      this.description,
      required this.dueAt,
      required this.maxScore,
      required this.allowLate,
      this.createdBy,
      required this.createdVia,
      required this.createdAt,
      required this.updatedAt})
      : super._();
  @override
  AssignmentResponse rebuild(
          void Function(AssignmentResponseBuilder) updates) =>
      (toBuilder()..update(updates)).build();

  @override
  AssignmentResponseBuilder toBuilder() =>
      AssignmentResponseBuilder()..replace(this);

  @override
  bool operator ==(Object other) {
    if (identical(other, this)) return true;
    return other is AssignmentResponse &&
        id == other.id &&
        groupId == other.groupId &&
        planItemId == other.planItemId &&
        title == other.title &&
        description == other.description &&
        dueAt == other.dueAt &&
        maxScore == other.maxScore &&
        allowLate == other.allowLate &&
        createdBy == other.createdBy &&
        createdVia == other.createdVia &&
        createdAt == other.createdAt &&
        updatedAt == other.updatedAt;
  }

  @override
  int get hashCode {
    var _$hash = 0;
    _$hash = $jc(_$hash, id.hashCode);
    _$hash = $jc(_$hash, groupId.hashCode);
    _$hash = $jc(_$hash, planItemId.hashCode);
    _$hash = $jc(_$hash, title.hashCode);
    _$hash = $jc(_$hash, description.hashCode);
    _$hash = $jc(_$hash, dueAt.hashCode);
    _$hash = $jc(_$hash, maxScore.hashCode);
    _$hash = $jc(_$hash, allowLate.hashCode);
    _$hash = $jc(_$hash, createdBy.hashCode);
    _$hash = $jc(_$hash, createdVia.hashCode);
    _$hash = $jc(_$hash, createdAt.hashCode);
    _$hash = $jc(_$hash, updatedAt.hashCode);
    _$hash = $jf(_$hash);
    return _$hash;
  }

  @override
  String toString() {
    return (newBuiltValueToStringHelper(r'AssignmentResponse')
          ..add('id', id)
          ..add('groupId', groupId)
          ..add('planItemId', planItemId)
          ..add('title', title)
          ..add('description', description)
          ..add('dueAt', dueAt)
          ..add('maxScore', maxScore)
          ..add('allowLate', allowLate)
          ..add('createdBy', createdBy)
          ..add('createdVia', createdVia)
          ..add('createdAt', createdAt)
          ..add('updatedAt', updatedAt))
        .toString();
  }
}

class AssignmentResponseBuilder
    implements Builder<AssignmentResponse, AssignmentResponseBuilder> {
  _$AssignmentResponse? _$v;

  String? _id;
  String? get id => _$this._id;
  set id(String? id) => _$this._id = id;

  String? _groupId;
  String? get groupId => _$this._groupId;
  set groupId(String? groupId) => _$this._groupId = groupId;

  String? _planItemId;
  String? get planItemId => _$this._planItemId;
  set planItemId(String? planItemId) => _$this._planItemId = planItemId;

  String? _title;
  String? get title => _$this._title;
  set title(String? title) => _$this._title = title;

  String? _description;
  String? get description => _$this._description;
  set description(String? description) => _$this._description = description;

  DateTime? _dueAt;
  DateTime? get dueAt => _$this._dueAt;
  set dueAt(DateTime? dueAt) => _$this._dueAt = dueAt;

  int? _maxScore;
  int? get maxScore => _$this._maxScore;
  set maxScore(int? maxScore) => _$this._maxScore = maxScore;

  bool? _allowLate;
  bool? get allowLate => _$this._allowLate;
  set allowLate(bool? allowLate) => _$this._allowLate = allowLate;

  String? _createdBy;
  String? get createdBy => _$this._createdBy;
  set createdBy(String? createdBy) => _$this._createdBy = createdBy;

  String? _createdVia;
  String? get createdVia => _$this._createdVia;
  set createdVia(String? createdVia) => _$this._createdVia = createdVia;

  DateTime? _createdAt;
  DateTime? get createdAt => _$this._createdAt;
  set createdAt(DateTime? createdAt) => _$this._createdAt = createdAt;

  DateTime? _updatedAt;
  DateTime? get updatedAt => _$this._updatedAt;
  set updatedAt(DateTime? updatedAt) => _$this._updatedAt = updatedAt;

  AssignmentResponseBuilder() {
    AssignmentResponse._defaults(this);
  }

  AssignmentResponseBuilder get _$this {
    final $v = _$v;
    if ($v != null) {
      _id = $v.id;
      _groupId = $v.groupId;
      _planItemId = $v.planItemId;
      _title = $v.title;
      _description = $v.description;
      _dueAt = $v.dueAt;
      _maxScore = $v.maxScore;
      _allowLate = $v.allowLate;
      _createdBy = $v.createdBy;
      _createdVia = $v.createdVia;
      _createdAt = $v.createdAt;
      _updatedAt = $v.updatedAt;
      _$v = null;
    }
    return this;
  }

  @override
  void replace(AssignmentResponse other) {
    _$v = other as _$AssignmentResponse;
  }

  @override
  void update(void Function(AssignmentResponseBuilder)? updates) {
    if (updates != null) updates(this);
  }

  @override
  AssignmentResponse build() => _build();

  _$AssignmentResponse _build() {
    final _$result = _$v ??
        _$AssignmentResponse._(
          id: BuiltValueNullFieldError.checkNotNull(
              id, r'AssignmentResponse', 'id'),
          groupId: BuiltValueNullFieldError.checkNotNull(
              groupId, r'AssignmentResponse', 'groupId'),
          planItemId: planItemId,
          title: BuiltValueNullFieldError.checkNotNull(
              title, r'AssignmentResponse', 'title'),
          description: description,
          dueAt: BuiltValueNullFieldError.checkNotNull(
              dueAt, r'AssignmentResponse', 'dueAt'),
          maxScore: BuiltValueNullFieldError.checkNotNull(
              maxScore, r'AssignmentResponse', 'maxScore'),
          allowLate: BuiltValueNullFieldError.checkNotNull(
              allowLate, r'AssignmentResponse', 'allowLate'),
          createdBy: createdBy,
          createdVia: BuiltValueNullFieldError.checkNotNull(
              createdVia, r'AssignmentResponse', 'createdVia'),
          createdAt: BuiltValueNullFieldError.checkNotNull(
              createdAt, r'AssignmentResponse', 'createdAt'),
          updatedAt: BuiltValueNullFieldError.checkNotNull(
              updatedAt, r'AssignmentResponse', 'updatedAt'),
        );
    replace(_$result);
    return _$result;
  }
}

// ignore_for_file: deprecated_member_use_from_same_package,type=lint
