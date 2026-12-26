// GENERATED CODE - DO NOT MODIFY BY HAND

part of 'quiz_student_question_response.dart';

// **************************************************************************
// BuiltValueGenerator
// **************************************************************************

class _$QuizStudentQuestionResponse extends QuizStudentQuestionResponse {
  @override
  final String id;
  @override
  final QuestionType type;
  @override
  final String text;
  @override
  final BuiltList<String>? options;
  @override
  final int points;
  @override
  final int position;

  factory _$QuizStudentQuestionResponse(
          [void Function(QuizStudentQuestionResponseBuilder)? updates]) =>
      (QuizStudentQuestionResponseBuilder()..update(updates))._build();

  _$QuizStudentQuestionResponse._(
      {required this.id,
      required this.type,
      required this.text,
      this.options,
      required this.points,
      required this.position})
      : super._();
  @override
  QuizStudentQuestionResponse rebuild(
          void Function(QuizStudentQuestionResponseBuilder) updates) =>
      (toBuilder()..update(updates)).build();

  @override
  QuizStudentQuestionResponseBuilder toBuilder() =>
      QuizStudentQuestionResponseBuilder()..replace(this);

  @override
  bool operator ==(Object other) {
    if (identical(other, this)) return true;
    return other is QuizStudentQuestionResponse &&
        id == other.id &&
        type == other.type &&
        text == other.text &&
        options == other.options &&
        points == other.points &&
        position == other.position;
  }

  @override
  int get hashCode {
    var _$hash = 0;
    _$hash = $jc(_$hash, id.hashCode);
    _$hash = $jc(_$hash, type.hashCode);
    _$hash = $jc(_$hash, text.hashCode);
    _$hash = $jc(_$hash, options.hashCode);
    _$hash = $jc(_$hash, points.hashCode);
    _$hash = $jc(_$hash, position.hashCode);
    _$hash = $jf(_$hash);
    return _$hash;
  }

  @override
  String toString() {
    return (newBuiltValueToStringHelper(r'QuizStudentQuestionResponse')
          ..add('id', id)
          ..add('type', type)
          ..add('text', text)
          ..add('options', options)
          ..add('points', points)
          ..add('position', position))
        .toString();
  }
}

class QuizStudentQuestionResponseBuilder
    implements
        Builder<QuizStudentQuestionResponse,
            QuizStudentQuestionResponseBuilder> {
  _$QuizStudentQuestionResponse? _$v;

  String? _id;
  String? get id => _$this._id;
  set id(String? id) => _$this._id = id;

  QuestionType? _type;
  QuestionType? get type => _$this._type;
  set type(QuestionType? type) => _$this._type = type;

  String? _text;
  String? get text => _$this._text;
  set text(String? text) => _$this._text = text;

  ListBuilder<String>? _options;
  ListBuilder<String> get options => _$this._options ??= ListBuilder<String>();
  set options(ListBuilder<String>? options) => _$this._options = options;

  int? _points;
  int? get points => _$this._points;
  set points(int? points) => _$this._points = points;

  int? _position;
  int? get position => _$this._position;
  set position(int? position) => _$this._position = position;

  QuizStudentQuestionResponseBuilder() {
    QuizStudentQuestionResponse._defaults(this);
  }

  QuizStudentQuestionResponseBuilder get _$this {
    final $v = _$v;
    if ($v != null) {
      _id = $v.id;
      _type = $v.type;
      _text = $v.text;
      _options = $v.options?.toBuilder();
      _points = $v.points;
      _position = $v.position;
      _$v = null;
    }
    return this;
  }

  @override
  void replace(QuizStudentQuestionResponse other) {
    _$v = other as _$QuizStudentQuestionResponse;
  }

  @override
  void update(void Function(QuizStudentQuestionResponseBuilder)? updates) {
    if (updates != null) updates(this);
  }

  @override
  QuizStudentQuestionResponse build() => _build();

  _$QuizStudentQuestionResponse _build() {
    _$QuizStudentQuestionResponse _$result;
    try {
      _$result = _$v ??
          _$QuizStudentQuestionResponse._(
            id: BuiltValueNullFieldError.checkNotNull(
                id, r'QuizStudentQuestionResponse', 'id'),
            type: BuiltValueNullFieldError.checkNotNull(
                type, r'QuizStudentQuestionResponse', 'type'),
            text: BuiltValueNullFieldError.checkNotNull(
                text, r'QuizStudentQuestionResponse', 'text'),
            options: _options?.build(),
            points: BuiltValueNullFieldError.checkNotNull(
                points, r'QuizStudentQuestionResponse', 'points'),
            position: BuiltValueNullFieldError.checkNotNull(
                position, r'QuizStudentQuestionResponse', 'position'),
          );
    } catch (_) {
      late String _$failedField;
      try {
        _$failedField = 'options';
        _options?.build();
      } catch (e) {
        throw BuiltValueNestedFieldError(
            r'QuizStudentQuestionResponse', _$failedField, e.toString());
      }
      rethrow;
    }
    replace(_$result);
    return _$result;
  }
}

// ignore_for_file: deprecated_member_use_from_same_package,type=lint
