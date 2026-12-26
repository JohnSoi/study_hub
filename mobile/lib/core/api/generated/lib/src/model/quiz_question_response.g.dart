// GENERATED CODE - DO NOT MODIFY BY HAND

part of 'quiz_question_response.dart';

// **************************************************************************
// BuiltValueGenerator
// **************************************************************************

class _$QuizQuestionResponse extends QuizQuestionResponse {
  @override
  final String id;
  @override
  final String quizId;
  @override
  final QuestionType type;
  @override
  final String text;
  @override
  final BuiltList<String>? options;
  @override
  final JsonObject? correctAnswer;
  @override
  final int points;
  @override
  final int position;
  @override
  final DateTime createdAt;
  @override
  final DateTime updatedAt;

  factory _$QuizQuestionResponse(
          [void Function(QuizQuestionResponseBuilder)? updates]) =>
      (QuizQuestionResponseBuilder()..update(updates))._build();

  _$QuizQuestionResponse._(
      {required this.id,
      required this.quizId,
      required this.type,
      required this.text,
      this.options,
      this.correctAnswer,
      required this.points,
      required this.position,
      required this.createdAt,
      required this.updatedAt})
      : super._();
  @override
  QuizQuestionResponse rebuild(
          void Function(QuizQuestionResponseBuilder) updates) =>
      (toBuilder()..update(updates)).build();

  @override
  QuizQuestionResponseBuilder toBuilder() =>
      QuizQuestionResponseBuilder()..replace(this);

  @override
  bool operator ==(Object other) {
    if (identical(other, this)) return true;
    return other is QuizQuestionResponse &&
        id == other.id &&
        quizId == other.quizId &&
        type == other.type &&
        text == other.text &&
        options == other.options &&
        correctAnswer == other.correctAnswer &&
        points == other.points &&
        position == other.position &&
        createdAt == other.createdAt &&
        updatedAt == other.updatedAt;
  }

  @override
  int get hashCode {
    var _$hash = 0;
    _$hash = $jc(_$hash, id.hashCode);
    _$hash = $jc(_$hash, quizId.hashCode);
    _$hash = $jc(_$hash, type.hashCode);
    _$hash = $jc(_$hash, text.hashCode);
    _$hash = $jc(_$hash, options.hashCode);
    _$hash = $jc(_$hash, correctAnswer.hashCode);
    _$hash = $jc(_$hash, points.hashCode);
    _$hash = $jc(_$hash, position.hashCode);
    _$hash = $jc(_$hash, createdAt.hashCode);
    _$hash = $jc(_$hash, updatedAt.hashCode);
    _$hash = $jf(_$hash);
    return _$hash;
  }

  @override
  String toString() {
    return (newBuiltValueToStringHelper(r'QuizQuestionResponse')
          ..add('id', id)
          ..add('quizId', quizId)
          ..add('type', type)
          ..add('text', text)
          ..add('options', options)
          ..add('correctAnswer', correctAnswer)
          ..add('points', points)
          ..add('position', position)
          ..add('createdAt', createdAt)
          ..add('updatedAt', updatedAt))
        .toString();
  }
}

class QuizQuestionResponseBuilder
    implements Builder<QuizQuestionResponse, QuizQuestionResponseBuilder> {
  _$QuizQuestionResponse? _$v;

  String? _id;
  String? get id => _$this._id;
  set id(String? id) => _$this._id = id;

  String? _quizId;
  String? get quizId => _$this._quizId;
  set quizId(String? quizId) => _$this._quizId = quizId;

  QuestionType? _type;
  QuestionType? get type => _$this._type;
  set type(QuestionType? type) => _$this._type = type;

  String? _text;
  String? get text => _$this._text;
  set text(String? text) => _$this._text = text;

  ListBuilder<String>? _options;
  ListBuilder<String> get options => _$this._options ??= ListBuilder<String>();
  set options(ListBuilder<String>? options) => _$this._options = options;

  JsonObject? _correctAnswer;
  JsonObject? get correctAnswer => _$this._correctAnswer;
  set correctAnswer(JsonObject? correctAnswer) =>
      _$this._correctAnswer = correctAnswer;

  int? _points;
  int? get points => _$this._points;
  set points(int? points) => _$this._points = points;

  int? _position;
  int? get position => _$this._position;
  set position(int? position) => _$this._position = position;

  DateTime? _createdAt;
  DateTime? get createdAt => _$this._createdAt;
  set createdAt(DateTime? createdAt) => _$this._createdAt = createdAt;

  DateTime? _updatedAt;
  DateTime? get updatedAt => _$this._updatedAt;
  set updatedAt(DateTime? updatedAt) => _$this._updatedAt = updatedAt;

  QuizQuestionResponseBuilder() {
    QuizQuestionResponse._defaults(this);
  }

  QuizQuestionResponseBuilder get _$this {
    final $v = _$v;
    if ($v != null) {
      _id = $v.id;
      _quizId = $v.quizId;
      _type = $v.type;
      _text = $v.text;
      _options = $v.options?.toBuilder();
      _correctAnswer = $v.correctAnswer;
      _points = $v.points;
      _position = $v.position;
      _createdAt = $v.createdAt;
      _updatedAt = $v.updatedAt;
      _$v = null;
    }
    return this;
  }

  @override
  void replace(QuizQuestionResponse other) {
    _$v = other as _$QuizQuestionResponse;
  }

  @override
  void update(void Function(QuizQuestionResponseBuilder)? updates) {
    if (updates != null) updates(this);
  }

  @override
  QuizQuestionResponse build() => _build();

  _$QuizQuestionResponse _build() {
    _$QuizQuestionResponse _$result;
    try {
      _$result = _$v ??
          _$QuizQuestionResponse._(
            id: BuiltValueNullFieldError.checkNotNull(
                id, r'QuizQuestionResponse', 'id'),
            quizId: BuiltValueNullFieldError.checkNotNull(
                quizId, r'QuizQuestionResponse', 'quizId'),
            type: BuiltValueNullFieldError.checkNotNull(
                type, r'QuizQuestionResponse', 'type'),
            text: BuiltValueNullFieldError.checkNotNull(
                text, r'QuizQuestionResponse', 'text'),
            options: _options?.build(),
            correctAnswer: correctAnswer,
            points: BuiltValueNullFieldError.checkNotNull(
                points, r'QuizQuestionResponse', 'points'),
            position: BuiltValueNullFieldError.checkNotNull(
                position, r'QuizQuestionResponse', 'position'),
            createdAt: BuiltValueNullFieldError.checkNotNull(
                createdAt, r'QuizQuestionResponse', 'createdAt'),
            updatedAt: BuiltValueNullFieldError.checkNotNull(
                updatedAt, r'QuizQuestionResponse', 'updatedAt'),
          );
    } catch (_) {
      late String _$failedField;
      try {
        _$failedField = 'options';
        _options?.build();
      } catch (e) {
        throw BuiltValueNestedFieldError(
            r'QuizQuestionResponse', _$failedField, e.toString());
      }
      rethrow;
    }
    replace(_$result);
    return _$result;
  }
}

// ignore_for_file: deprecated_member_use_from_same_package,type=lint
