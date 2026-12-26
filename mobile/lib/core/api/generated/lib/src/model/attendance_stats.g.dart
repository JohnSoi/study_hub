// GENERATED CODE - DO NOT MODIFY BY HAND

part of 'attendance_stats.dart';

// **************************************************************************
// BuiltValueGenerator
// **************************************************************************

class _$AttendanceStats extends AttendanceStats {
  @override
  final int totalMarks;
  @override
  final int present;
  @override
  final int late_;
  @override
  final int absent;
  @override
  final int excused;
  @override
  final int makeupAttended;
  @override
  final int attended;
  @override
  final num? attendanceRatePercent;

  factory _$AttendanceStats([void Function(AttendanceStatsBuilder)? updates]) =>
      (AttendanceStatsBuilder()..update(updates))._build();

  _$AttendanceStats._(
      {required this.totalMarks,
      required this.present,
      required this.late_,
      required this.absent,
      required this.excused,
      required this.makeupAttended,
      required this.attended,
      this.attendanceRatePercent})
      : super._();
  @override
  AttendanceStats rebuild(void Function(AttendanceStatsBuilder) updates) =>
      (toBuilder()..update(updates)).build();

  @override
  AttendanceStatsBuilder toBuilder() => AttendanceStatsBuilder()..replace(this);

  @override
  bool operator ==(Object other) {
    if (identical(other, this)) return true;
    return other is AttendanceStats &&
        totalMarks == other.totalMarks &&
        present == other.present &&
        late_ == other.late_ &&
        absent == other.absent &&
        excused == other.excused &&
        makeupAttended == other.makeupAttended &&
        attended == other.attended &&
        attendanceRatePercent == other.attendanceRatePercent;
  }

  @override
  int get hashCode {
    var _$hash = 0;
    _$hash = $jc(_$hash, totalMarks.hashCode);
    _$hash = $jc(_$hash, present.hashCode);
    _$hash = $jc(_$hash, late_.hashCode);
    _$hash = $jc(_$hash, absent.hashCode);
    _$hash = $jc(_$hash, excused.hashCode);
    _$hash = $jc(_$hash, makeupAttended.hashCode);
    _$hash = $jc(_$hash, attended.hashCode);
    _$hash = $jc(_$hash, attendanceRatePercent.hashCode);
    _$hash = $jf(_$hash);
    return _$hash;
  }

  @override
  String toString() {
    return (newBuiltValueToStringHelper(r'AttendanceStats')
          ..add('totalMarks', totalMarks)
          ..add('present', present)
          ..add('late_', late_)
          ..add('absent', absent)
          ..add('excused', excused)
          ..add('makeupAttended', makeupAttended)
          ..add('attended', attended)
          ..add('attendanceRatePercent', attendanceRatePercent))
        .toString();
  }
}

class AttendanceStatsBuilder
    implements Builder<AttendanceStats, AttendanceStatsBuilder> {
  _$AttendanceStats? _$v;

  int? _totalMarks;
  int? get totalMarks => _$this._totalMarks;
  set totalMarks(int? totalMarks) => _$this._totalMarks = totalMarks;

  int? _present;
  int? get present => _$this._present;
  set present(int? present) => _$this._present = present;

  int? _late_;
  int? get late_ => _$this._late_;
  set late_(int? late_) => _$this._late_ = late_;

  int? _absent;
  int? get absent => _$this._absent;
  set absent(int? absent) => _$this._absent = absent;

  int? _excused;
  int? get excused => _$this._excused;
  set excused(int? excused) => _$this._excused = excused;

  int? _makeupAttended;
  int? get makeupAttended => _$this._makeupAttended;
  set makeupAttended(int? makeupAttended) =>
      _$this._makeupAttended = makeupAttended;

  int? _attended;
  int? get attended => _$this._attended;
  set attended(int? attended) => _$this._attended = attended;

  num? _attendanceRatePercent;
  num? get attendanceRatePercent => _$this._attendanceRatePercent;
  set attendanceRatePercent(num? attendanceRatePercent) =>
      _$this._attendanceRatePercent = attendanceRatePercent;

  AttendanceStatsBuilder() {
    AttendanceStats._defaults(this);
  }

  AttendanceStatsBuilder get _$this {
    final $v = _$v;
    if ($v != null) {
      _totalMarks = $v.totalMarks;
      _present = $v.present;
      _late_ = $v.late_;
      _absent = $v.absent;
      _excused = $v.excused;
      _makeupAttended = $v.makeupAttended;
      _attended = $v.attended;
      _attendanceRatePercent = $v.attendanceRatePercent;
      _$v = null;
    }
    return this;
  }

  @override
  void replace(AttendanceStats other) {
    _$v = other as _$AttendanceStats;
  }

  @override
  void update(void Function(AttendanceStatsBuilder)? updates) {
    if (updates != null) updates(this);
  }

  @override
  AttendanceStats build() => _build();

  _$AttendanceStats _build() {
    final _$result = _$v ??
        _$AttendanceStats._(
          totalMarks: BuiltValueNullFieldError.checkNotNull(
              totalMarks, r'AttendanceStats', 'totalMarks'),
          present: BuiltValueNullFieldError.checkNotNull(
              present, r'AttendanceStats', 'present'),
          late_: BuiltValueNullFieldError.checkNotNull(
              late_, r'AttendanceStats', 'late_'),
          absent: BuiltValueNullFieldError.checkNotNull(
              absent, r'AttendanceStats', 'absent'),
          excused: BuiltValueNullFieldError.checkNotNull(
              excused, r'AttendanceStats', 'excused'),
          makeupAttended: BuiltValueNullFieldError.checkNotNull(
              makeupAttended, r'AttendanceStats', 'makeupAttended'),
          attended: BuiltValueNullFieldError.checkNotNull(
              attended, r'AttendanceStats', 'attended'),
          attendanceRatePercent: attendanceRatePercent,
        );
    replace(_$result);
    return _$result;
  }
}

// ignore_for_file: deprecated_member_use_from_same_package,type=lint
