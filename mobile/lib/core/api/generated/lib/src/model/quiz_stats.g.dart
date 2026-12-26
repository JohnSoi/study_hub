// GENERATED CODE - DO NOT MODIFY BY HAND

part of 'quiz_stats.dart';

// **************************************************************************
// BuiltValueGenerator
// **************************************************************************

class _$QuizStats extends QuizStats {
  @override
  final int attemptsTotal;
  @override
  final int completedTotal;
  @override
  final int passedTotal;
  @override
  final num? averageScorePercent;

  factory _$QuizStats([void Function(QuizStatsBuilder)? updates]) =>
      (QuizStatsBuilder()..update(updates))._build();

  _$QuizStats._(
      {required this.attemptsTotal,
      required this.completedTotal,
      required this.passedTotal,
      this.averageScorePercent})
      : super._();
  @override
  QuizStats rebuild(void Function(QuizStatsBuilder) updates) =>
      (toBuilder()..update(updates)).build();

  @override
  QuizStatsBuilder toBuilder() => QuizStatsBuilder()..replace(this);

  @override
  bool operator ==(Object other) {
    if (identical(other, this)) return true;
    return other is QuizStats &&
        attemptsTotal == other.attemptsTotal &&
        completedTotal == other.completedTotal &&
        passedTotal == other.passedTotal &&
        averageScorePercent == other.averageScorePercent;
  }

  @override
  int get hashCode {
    var _$hash = 0;
    _$hash = $jc(_$hash, attemptsTotal.hashCode);
    _$hash = $jc(_$hash, completedTotal.hashCode);
    _$hash = $jc(_$hash, passedTotal.hashCode);
    _$hash = $jc(_$hash, averageScorePercent.hashCode);
    _$hash = $jf(_$hash);
    return _$hash;
  }

  @override
  String toString() {
    return (newBuiltValueToStringHelper(r'QuizStats')
          ..add('attemptsTotal', attemptsTotal)
          ..add('completedTotal', completedTotal)
          ..add('passedTotal', passedTotal)
          ..add('averageScorePercent', averageScorePercent))
        .toString();
  }
}

class QuizStatsBuilder implements Builder<QuizStats, QuizStatsBuilder> {
  _$QuizStats? _$v;

  int? _attemptsTotal;
  int? get attemptsTotal => _$this._attemptsTotal;
  set attemptsTotal(int? attemptsTotal) =>
      _$this._attemptsTotal = attemptsTotal;

  int? _completedTotal;
  int? get completedTotal => _$this._completedTotal;
  set completedTotal(int? completedTotal) =>
      _$this._completedTotal = completedTotal;

  int? _passedTotal;
  int? get passedTotal => _$this._passedTotal;
  set passedTotal(int? passedTotal) => _$this._passedTotal = passedTotal;

  num? _averageScorePercent;
  num? get averageScorePercent => _$this._averageScorePercent;
  set averageScorePercent(num? averageScorePercent) =>
      _$this._averageScorePercent = averageScorePercent;

  QuizStatsBuilder() {
    QuizStats._defaults(this);
  }

  QuizStatsBuilder get _$this {
    final $v = _$v;
    if ($v != null) {
      _attemptsTotal = $v.attemptsTotal;
      _completedTotal = $v.completedTotal;
      _passedTotal = $v.passedTotal;
      _averageScorePercent = $v.averageScorePercent;
      _$v = null;
    }
    return this;
  }

  @override
  void replace(QuizStats other) {
    _$v = other as _$QuizStats;
  }

  @override
  void update(void Function(QuizStatsBuilder)? updates) {
    if (updates != null) updates(this);
  }

  @override
  QuizStats build() => _build();

  _$QuizStats _build() {
    final _$result = _$v ??
        _$QuizStats._(
          attemptsTotal: BuiltValueNullFieldError.checkNotNull(
              attemptsTotal, r'QuizStats', 'attemptsTotal'),
          completedTotal: BuiltValueNullFieldError.checkNotNull(
              completedTotal, r'QuizStats', 'completedTotal'),
          passedTotal: BuiltValueNullFieldError.checkNotNull(
              passedTotal, r'QuizStats', 'passedTotal'),
          averageScorePercent: averageScorePercent,
        );
    replace(_$result);
    return _$result;
  }
}

// ignore_for_file: deprecated_member_use_from_same_package,type=lint
