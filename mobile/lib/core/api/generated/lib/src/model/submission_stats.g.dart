// GENERATED CODE - DO NOT MODIFY BY HAND

part of 'submission_stats.dart';

// **************************************************************************
// BuiltValueGenerator
// **************************************************************************

class _$SubmissionStats extends SubmissionStats {
  @override
  final int submissionsTotal;
  @override
  final int gradedTotal;
  @override
  final int lateTotal;
  @override
  final num? averageScorePercent;

  factory _$SubmissionStats([void Function(SubmissionStatsBuilder)? updates]) =>
      (SubmissionStatsBuilder()..update(updates))._build();

  _$SubmissionStats._(
      {required this.submissionsTotal,
      required this.gradedTotal,
      required this.lateTotal,
      this.averageScorePercent})
      : super._();
  @override
  SubmissionStats rebuild(void Function(SubmissionStatsBuilder) updates) =>
      (toBuilder()..update(updates)).build();

  @override
  SubmissionStatsBuilder toBuilder() => SubmissionStatsBuilder()..replace(this);

  @override
  bool operator ==(Object other) {
    if (identical(other, this)) return true;
    return other is SubmissionStats &&
        submissionsTotal == other.submissionsTotal &&
        gradedTotal == other.gradedTotal &&
        lateTotal == other.lateTotal &&
        averageScorePercent == other.averageScorePercent;
  }

  @override
  int get hashCode {
    var _$hash = 0;
    _$hash = $jc(_$hash, submissionsTotal.hashCode);
    _$hash = $jc(_$hash, gradedTotal.hashCode);
    _$hash = $jc(_$hash, lateTotal.hashCode);
    _$hash = $jc(_$hash, averageScorePercent.hashCode);
    _$hash = $jf(_$hash);
    return _$hash;
  }

  @override
  String toString() {
    return (newBuiltValueToStringHelper(r'SubmissionStats')
          ..add('submissionsTotal', submissionsTotal)
          ..add('gradedTotal', gradedTotal)
          ..add('lateTotal', lateTotal)
          ..add('averageScorePercent', averageScorePercent))
        .toString();
  }
}

class SubmissionStatsBuilder
    implements Builder<SubmissionStats, SubmissionStatsBuilder> {
  _$SubmissionStats? _$v;

  int? _submissionsTotal;
  int? get submissionsTotal => _$this._submissionsTotal;
  set submissionsTotal(int? submissionsTotal) =>
      _$this._submissionsTotal = submissionsTotal;

  int? _gradedTotal;
  int? get gradedTotal => _$this._gradedTotal;
  set gradedTotal(int? gradedTotal) => _$this._gradedTotal = gradedTotal;

  int? _lateTotal;
  int? get lateTotal => _$this._lateTotal;
  set lateTotal(int? lateTotal) => _$this._lateTotal = lateTotal;

  num? _averageScorePercent;
  num? get averageScorePercent => _$this._averageScorePercent;
  set averageScorePercent(num? averageScorePercent) =>
      _$this._averageScorePercent = averageScorePercent;

  SubmissionStatsBuilder() {
    SubmissionStats._defaults(this);
  }

  SubmissionStatsBuilder get _$this {
    final $v = _$v;
    if ($v != null) {
      _submissionsTotal = $v.submissionsTotal;
      _gradedTotal = $v.gradedTotal;
      _lateTotal = $v.lateTotal;
      _averageScorePercent = $v.averageScorePercent;
      _$v = null;
    }
    return this;
  }

  @override
  void replace(SubmissionStats other) {
    _$v = other as _$SubmissionStats;
  }

  @override
  void update(void Function(SubmissionStatsBuilder)? updates) {
    if (updates != null) updates(this);
  }

  @override
  SubmissionStats build() => _build();

  _$SubmissionStats _build() {
    final _$result = _$v ??
        _$SubmissionStats._(
          submissionsTotal: BuiltValueNullFieldError.checkNotNull(
              submissionsTotal, r'SubmissionStats', 'submissionsTotal'),
          gradedTotal: BuiltValueNullFieldError.checkNotNull(
              gradedTotal, r'SubmissionStats', 'gradedTotal'),
          lateTotal: BuiltValueNullFieldError.checkNotNull(
              lateTotal, r'SubmissionStats', 'lateTotal'),
          averageScorePercent: averageScorePercent,
        );
    replace(_$result);
    return _$result;
  }
}

// ignore_for_file: deprecated_member_use_from_same_package,type=lint
