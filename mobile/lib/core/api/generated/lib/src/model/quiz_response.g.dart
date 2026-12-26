// GENERATED CODE - DO NOT MODIFY BY HAND

part of 'quiz_response.dart';

// **************************************************************************
// BuiltValueGenerator
// **************************************************************************

class _$QuizResponse extends QuizResponse {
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
  final int? timeLimitMinutes;
  @override
  final int maxAttempts;
  @override
  final int passingScore;
  @override
  final bool shuffleQuestions;
  @override
  final DateTime? availableFrom;
  @override
  final DateTime? availableUntil;
  @override
  final QuizStatus status;
  @override
  final String? createdBy;
  @override
  final String createdVia;
  @override
  final DateTime createdAt;
  @override
  final DateTime updatedAt;

  factory _$QuizResponse([void Function(QuizResponseBuilder)? updates]) =>
      (QuizResponseBuilder()..update(updates))._build();

  _$QuizResponse._(
      {required this.id,
      required this.groupId,
      this.planItemId,
      required this.title,
      this.description,
      this.timeLimitMinutes,
      required this.maxAttempts,
      required this.passingScore,
      required this.shuffleQuestions,
      this.availableFrom,
      this.availableUntil,
      required this.status,
      this.createdBy,
      required this.createdVia,
      required this.createdAt,
      required this.updatedAt})
      : super._();
  @override
  QuizResponse rebuild(void Function(QuizResponseBuilder) updates) =>
      (toBuilder()..update(updates)).build();

  @override
  QuizResponseBuilder toBuilder() => QuizResponseBuilder()..replace(this);

  @override
  bool operator ==(Object other) {
    if (identical(other, this)) return true;
    return other is QuizResponse &&
        id == other.id &&
        groupId == other.groupId &&
        planItemId == other.planItemId &&
        title == other.title &&
        description == other.description &&
        timeLimitMinutes == other.timeLimitMinutes &&
        maxAttempts == other.maxAttempts &&
        passingScore == other.passingScore &&
        shuffleQuestions == other.shuffleQuestions &&
        availableFrom == other.availableFrom &&
        availableUntil == other.availableUntil &&
        status == other.status &&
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
    _$hash = $jc(_$hash, timeLimitMinutes.hashCode);
    _$hash = $jc(_$hash, maxAttempts.hashCode);
    _$hash = $jc(_$hash, passingScore.hashCode);
    _$hash = $jc(_$hash, shuffleQuestions.hashCode);
    _$hash = $jc(_$hash, availableFrom.hashCode);
    _$hash = $jc(_$hash, availableUntil.hashCode);
    _$hash = $jc(_$hash, status.hashCode);
    _$hash = $jc(_$hash, createdBy.hashCode);
    _$hash = $jc(_$hash, createdVia.hashCode);
    _$hash = $jc(_$hash, createdAt.hashCode);
    _$hash = $jc(_$hash, updatedAt.hashCode);
    _$hash = $jf(_$hash);
    return _$hash;
  }

  @override
  String toString() {
    return (newBuiltValueToStringHelper(r'QuizResponse')
          ..add('id', id)
          ..add('groupId', groupId)
          ..add('planItemId', planItemId)
          ..add('title', title)
          ..add('description', description)
          ..add('timeLimitMinutes', timeLimitMinutes)
          ..add('maxAttempts', maxAttempts)
          ..add('passingScore', passingScore)
          ..add('shuffleQuestions', shuffleQuestions)
          ..add('availableFrom', availableFrom)
          ..add('availableUntil', availableUntil)
          ..add('status', status)
          ..add('createdBy', createdBy)
          ..add('createdVia', createdVia)
          ..add('createdAt', createdAt)
          ..add('updatedAt', updatedAt))
        .toString();
  }
}

class QuizResponseBuilder
    implements Builder<QuizResponse, QuizResponseBuilder> {
  _$QuizResponse? _$v;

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

  int? _timeLimitMinutes;
  int? get timeLimitMinutes => _$this._timeLimitMinutes;
  set timeLimitMinutes(int? timeLimitMinutes) =>
      _$this._timeLimitMinutes = timeLimitMinutes;

  int? _maxAttempts;
  int? get maxAttempts => _$this._maxAttempts;
  set maxAttempts(int? maxAttempts) => _$this._maxAttempts = maxAttempts;

  int? _passingScore;
  int? get passingScore => _$this._passingScore;
  set passingScore(int? passingScore) => _$this._passingScore = passingScore;

  bool? _shuffleQuestions;
  bool? get shuffleQuestions => _$this._shuffleQuestions;
  set shuffleQuestions(bool? shuffleQuestions) =>
      _$this._shuffleQuestions = shuffleQuestions;

  DateTime? _availableFrom;
  DateTime? get availableFrom => _$this._availableFrom;
  set availableFrom(DateTime? availableFrom) =>
      _$this._availableFrom = availableFrom;

  DateTime? _availableUntil;
  DateTime? get availableUntil => _$this._availableUntil;
  set availableUntil(DateTime? availableUntil) =>
      _$this._availableUntil = availableUntil;

  QuizStatus? _status;
  QuizStatus? get status => _$this._status;
  set status(QuizStatus? status) => _$this._status = status;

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

  QuizResponseBuilder() {
    QuizResponse._defaults(this);
  }

  QuizResponseBuilder get _$this {
    final $v = _$v;
    if ($v != null) {
      _id = $v.id;
      _groupId = $v.groupId;
      _planItemId = $v.planItemId;
      _title = $v.title;
      _description = $v.description;
      _timeLimitMinutes = $v.timeLimitMinutes;
      _maxAttempts = $v.maxAttempts;
      _passingScore = $v.passingScore;
      _shuffleQuestions = $v.shuffleQuestions;
      _availableFrom = $v.availableFrom;
      _availableUntil = $v.availableUntil;
      _status = $v.status;
      _createdBy = $v.createdBy;
      _createdVia = $v.createdVia;
      _createdAt = $v.createdAt;
      _updatedAt = $v.updatedAt;
      _$v = null;
    }
    return this;
  }

  @override
  void replace(QuizResponse other) {
    _$v = other as _$QuizResponse;
  }

  @override
  void update(void Function(QuizResponseBuilder)? updates) {
    if (updates != null) updates(this);
  }

  @override
  QuizResponse build() => _build();

  _$QuizResponse _build() {
    final _$result = _$v ??
        _$QuizResponse._(
          id: BuiltValueNullFieldError.checkNotNull(id, r'QuizResponse', 'id'),
          groupId: BuiltValueNullFieldError.checkNotNull(
              groupId, r'QuizResponse', 'groupId'),
          planItemId: planItemId,
          title: BuiltValueNullFieldError.checkNotNull(
              title, r'QuizResponse', 'title'),
          description: description,
          timeLimitMinutes: timeLimitMinutes,
          maxAttempts: BuiltValueNullFieldError.checkNotNull(
              maxAttempts, r'QuizResponse', 'maxAttempts'),
          passingScore: BuiltValueNullFieldError.checkNotNull(
              passingScore, r'QuizResponse', 'passingScore'),
          shuffleQuestions: BuiltValueNullFieldError.checkNotNull(
              shuffleQuestions, r'QuizResponse', 'shuffleQuestions'),
          availableFrom: availableFrom,
          availableUntil: availableUntil,
          status: BuiltValueNullFieldError.checkNotNull(
              status, r'QuizResponse', 'status'),
          createdBy: createdBy,
          createdVia: BuiltValueNullFieldError.checkNotNull(
              createdVia, r'QuizResponse', 'createdVia'),
          createdAt: BuiltValueNullFieldError.checkNotNull(
              createdAt, r'QuizResponse', 'createdAt'),
          updatedAt: BuiltValueNullFieldError.checkNotNull(
              updatedAt, r'QuizResponse', 'updatedAt'),
        );
    replace(_$result);
    return _$result;
  }
}

// ignore_for_file: deprecated_member_use_from_same_package,type=lint
