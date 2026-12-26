// GENERATED CODE - DO NOT MODIFY BY HAND

part of 'student_rating_stats.dart';

// **************************************************************************
// BuiltValueGenerator
// **************************************************************************

class _$StudentRatingStats extends StudentRatingStats {
  @override
  final int ratingsGivenCount;
  @override
  final num? averageRatingGiven;

  factory _$StudentRatingStats(
          [void Function(StudentRatingStatsBuilder)? updates]) =>
      (StudentRatingStatsBuilder()..update(updates))._build();

  _$StudentRatingStats._(
      {required this.ratingsGivenCount, this.averageRatingGiven})
      : super._();
  @override
  StudentRatingStats rebuild(
          void Function(StudentRatingStatsBuilder) updates) =>
      (toBuilder()..update(updates)).build();

  @override
  StudentRatingStatsBuilder toBuilder() =>
      StudentRatingStatsBuilder()..replace(this);

  @override
  bool operator ==(Object other) {
    if (identical(other, this)) return true;
    return other is StudentRatingStats &&
        ratingsGivenCount == other.ratingsGivenCount &&
        averageRatingGiven == other.averageRatingGiven;
  }

  @override
  int get hashCode {
    var _$hash = 0;
    _$hash = $jc(_$hash, ratingsGivenCount.hashCode);
    _$hash = $jc(_$hash, averageRatingGiven.hashCode);
    _$hash = $jf(_$hash);
    return _$hash;
  }

  @override
  String toString() {
    return (newBuiltValueToStringHelper(r'StudentRatingStats')
          ..add('ratingsGivenCount', ratingsGivenCount)
          ..add('averageRatingGiven', averageRatingGiven))
        .toString();
  }
}

class StudentRatingStatsBuilder
    implements Builder<StudentRatingStats, StudentRatingStatsBuilder> {
  _$StudentRatingStats? _$v;

  int? _ratingsGivenCount;
  int? get ratingsGivenCount => _$this._ratingsGivenCount;
  set ratingsGivenCount(int? ratingsGivenCount) =>
      _$this._ratingsGivenCount = ratingsGivenCount;

  num? _averageRatingGiven;
  num? get averageRatingGiven => _$this._averageRatingGiven;
  set averageRatingGiven(num? averageRatingGiven) =>
      _$this._averageRatingGiven = averageRatingGiven;

  StudentRatingStatsBuilder() {
    StudentRatingStats._defaults(this);
  }

  StudentRatingStatsBuilder get _$this {
    final $v = _$v;
    if ($v != null) {
      _ratingsGivenCount = $v.ratingsGivenCount;
      _averageRatingGiven = $v.averageRatingGiven;
      _$v = null;
    }
    return this;
  }

  @override
  void replace(StudentRatingStats other) {
    _$v = other as _$StudentRatingStats;
  }

  @override
  void update(void Function(StudentRatingStatsBuilder)? updates) {
    if (updates != null) updates(this);
  }

  @override
  StudentRatingStats build() => _build();

  _$StudentRatingStats _build() {
    final _$result = _$v ??
        _$StudentRatingStats._(
          ratingsGivenCount: BuiltValueNullFieldError.checkNotNull(
              ratingsGivenCount, r'StudentRatingStats', 'ratingsGivenCount'),
          averageRatingGiven: averageRatingGiven,
        );
    replace(_$result);
    return _$result;
  }
}

// ignore_for_file: deprecated_member_use_from_same_package,type=lint
