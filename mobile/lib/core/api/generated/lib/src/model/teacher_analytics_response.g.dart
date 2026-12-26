// GENERATED CODE - DO NOT MODIFY BY HAND

part of 'teacher_analytics_response.dart';

// **************************************************************************
// BuiltValueGenerator
// **************************************************************************

class _$TeacherAnalyticsResponse extends TeacherAnalyticsResponse {
  @override
  final String teacherId;
  @override
  final AnalyticsPeriodInfo period;
  @override
  final int lessonsTotal;
  @override
  final int lessonsHeld;
  @override
  final num teachingHours;
  @override
  final int activeGroupsTotal;
  @override
  final AttendanceStats attendance;
  @override
  final int accrualsCount;
  @override
  final int accrualsTotalMinor;
  @override
  final BuiltList<TeacherAccrualSummary> accrualsByCurrency;
  @override
  final num? ratingAverage;
  @override
  final int ratingsCount;

  factory _$TeacherAnalyticsResponse(
          [void Function(TeacherAnalyticsResponseBuilder)? updates]) =>
      (TeacherAnalyticsResponseBuilder()..update(updates))._build();

  _$TeacherAnalyticsResponse._(
      {required this.teacherId,
      required this.period,
      required this.lessonsTotal,
      required this.lessonsHeld,
      required this.teachingHours,
      required this.activeGroupsTotal,
      required this.attendance,
      required this.accrualsCount,
      required this.accrualsTotalMinor,
      required this.accrualsByCurrency,
      this.ratingAverage,
      required this.ratingsCount})
      : super._();
  @override
  TeacherAnalyticsResponse rebuild(
          void Function(TeacherAnalyticsResponseBuilder) updates) =>
      (toBuilder()..update(updates)).build();

  @override
  TeacherAnalyticsResponseBuilder toBuilder() =>
      TeacherAnalyticsResponseBuilder()..replace(this);

  @override
  bool operator ==(Object other) {
    if (identical(other, this)) return true;
    return other is TeacherAnalyticsResponse &&
        teacherId == other.teacherId &&
        period == other.period &&
        lessonsTotal == other.lessonsTotal &&
        lessonsHeld == other.lessonsHeld &&
        teachingHours == other.teachingHours &&
        activeGroupsTotal == other.activeGroupsTotal &&
        attendance == other.attendance &&
        accrualsCount == other.accrualsCount &&
        accrualsTotalMinor == other.accrualsTotalMinor &&
        accrualsByCurrency == other.accrualsByCurrency &&
        ratingAverage == other.ratingAverage &&
        ratingsCount == other.ratingsCount;
  }

  @override
  int get hashCode {
    var _$hash = 0;
    _$hash = $jc(_$hash, teacherId.hashCode);
    _$hash = $jc(_$hash, period.hashCode);
    _$hash = $jc(_$hash, lessonsTotal.hashCode);
    _$hash = $jc(_$hash, lessonsHeld.hashCode);
    _$hash = $jc(_$hash, teachingHours.hashCode);
    _$hash = $jc(_$hash, activeGroupsTotal.hashCode);
    _$hash = $jc(_$hash, attendance.hashCode);
    _$hash = $jc(_$hash, accrualsCount.hashCode);
    _$hash = $jc(_$hash, accrualsTotalMinor.hashCode);
    _$hash = $jc(_$hash, accrualsByCurrency.hashCode);
    _$hash = $jc(_$hash, ratingAverage.hashCode);
    _$hash = $jc(_$hash, ratingsCount.hashCode);
    _$hash = $jf(_$hash);
    return _$hash;
  }

  @override
  String toString() {
    return (newBuiltValueToStringHelper(r'TeacherAnalyticsResponse')
          ..add('teacherId', teacherId)
          ..add('period', period)
          ..add('lessonsTotal', lessonsTotal)
          ..add('lessonsHeld', lessonsHeld)
          ..add('teachingHours', teachingHours)
          ..add('activeGroupsTotal', activeGroupsTotal)
          ..add('attendance', attendance)
          ..add('accrualsCount', accrualsCount)
          ..add('accrualsTotalMinor', accrualsTotalMinor)
          ..add('accrualsByCurrency', accrualsByCurrency)
          ..add('ratingAverage', ratingAverage)
          ..add('ratingsCount', ratingsCount))
        .toString();
  }
}

class TeacherAnalyticsResponseBuilder
    implements
        Builder<TeacherAnalyticsResponse, TeacherAnalyticsResponseBuilder> {
  _$TeacherAnalyticsResponse? _$v;

  String? _teacherId;
  String? get teacherId => _$this._teacherId;
  set teacherId(String? teacherId) => _$this._teacherId = teacherId;

  AnalyticsPeriodInfoBuilder? _period;
  AnalyticsPeriodInfoBuilder get period =>
      _$this._period ??= AnalyticsPeriodInfoBuilder();
  set period(AnalyticsPeriodInfoBuilder? period) => _$this._period = period;

  int? _lessonsTotal;
  int? get lessonsTotal => _$this._lessonsTotal;
  set lessonsTotal(int? lessonsTotal) => _$this._lessonsTotal = lessonsTotal;

  int? _lessonsHeld;
  int? get lessonsHeld => _$this._lessonsHeld;
  set lessonsHeld(int? lessonsHeld) => _$this._lessonsHeld = lessonsHeld;

  num? _teachingHours;
  num? get teachingHours => _$this._teachingHours;
  set teachingHours(num? teachingHours) =>
      _$this._teachingHours = teachingHours;

  int? _activeGroupsTotal;
  int? get activeGroupsTotal => _$this._activeGroupsTotal;
  set activeGroupsTotal(int? activeGroupsTotal) =>
      _$this._activeGroupsTotal = activeGroupsTotal;

  AttendanceStatsBuilder? _attendance;
  AttendanceStatsBuilder get attendance =>
      _$this._attendance ??= AttendanceStatsBuilder();
  set attendance(AttendanceStatsBuilder? attendance) =>
      _$this._attendance = attendance;

  int? _accrualsCount;
  int? get accrualsCount => _$this._accrualsCount;
  set accrualsCount(int? accrualsCount) =>
      _$this._accrualsCount = accrualsCount;

  int? _accrualsTotalMinor;
  int? get accrualsTotalMinor => _$this._accrualsTotalMinor;
  set accrualsTotalMinor(int? accrualsTotalMinor) =>
      _$this._accrualsTotalMinor = accrualsTotalMinor;

  ListBuilder<TeacherAccrualSummary>? _accrualsByCurrency;
  ListBuilder<TeacherAccrualSummary> get accrualsByCurrency =>
      _$this._accrualsByCurrency ??= ListBuilder<TeacherAccrualSummary>();
  set accrualsByCurrency(
          ListBuilder<TeacherAccrualSummary>? accrualsByCurrency) =>
      _$this._accrualsByCurrency = accrualsByCurrency;

  num? _ratingAverage;
  num? get ratingAverage => _$this._ratingAverage;
  set ratingAverage(num? ratingAverage) =>
      _$this._ratingAverage = ratingAverage;

  int? _ratingsCount;
  int? get ratingsCount => _$this._ratingsCount;
  set ratingsCount(int? ratingsCount) => _$this._ratingsCount = ratingsCount;

  TeacherAnalyticsResponseBuilder() {
    TeacherAnalyticsResponse._defaults(this);
  }

  TeacherAnalyticsResponseBuilder get _$this {
    final $v = _$v;
    if ($v != null) {
      _teacherId = $v.teacherId;
      _period = $v.period.toBuilder();
      _lessonsTotal = $v.lessonsTotal;
      _lessonsHeld = $v.lessonsHeld;
      _teachingHours = $v.teachingHours;
      _activeGroupsTotal = $v.activeGroupsTotal;
      _attendance = $v.attendance.toBuilder();
      _accrualsCount = $v.accrualsCount;
      _accrualsTotalMinor = $v.accrualsTotalMinor;
      _accrualsByCurrency = $v.accrualsByCurrency.toBuilder();
      _ratingAverage = $v.ratingAverage;
      _ratingsCount = $v.ratingsCount;
      _$v = null;
    }
    return this;
  }

  @override
  void replace(TeacherAnalyticsResponse other) {
    _$v = other as _$TeacherAnalyticsResponse;
  }

  @override
  void update(void Function(TeacherAnalyticsResponseBuilder)? updates) {
    if (updates != null) updates(this);
  }

  @override
  TeacherAnalyticsResponse build() => _build();

  _$TeacherAnalyticsResponse _build() {
    _$TeacherAnalyticsResponse _$result;
    try {
      _$result = _$v ??
          _$TeacherAnalyticsResponse._(
            teacherId: BuiltValueNullFieldError.checkNotNull(
                teacherId, r'TeacherAnalyticsResponse', 'teacherId'),
            period: period.build(),
            lessonsTotal: BuiltValueNullFieldError.checkNotNull(
                lessonsTotal, r'TeacherAnalyticsResponse', 'lessonsTotal'),
            lessonsHeld: BuiltValueNullFieldError.checkNotNull(
                lessonsHeld, r'TeacherAnalyticsResponse', 'lessonsHeld'),
            teachingHours: BuiltValueNullFieldError.checkNotNull(
                teachingHours, r'TeacherAnalyticsResponse', 'teachingHours'),
            activeGroupsTotal: BuiltValueNullFieldError.checkNotNull(
                activeGroupsTotal,
                r'TeacherAnalyticsResponse',
                'activeGroupsTotal'),
            attendance: attendance.build(),
            accrualsCount: BuiltValueNullFieldError.checkNotNull(
                accrualsCount, r'TeacherAnalyticsResponse', 'accrualsCount'),
            accrualsTotalMinor: BuiltValueNullFieldError.checkNotNull(
                accrualsTotalMinor,
                r'TeacherAnalyticsResponse',
                'accrualsTotalMinor'),
            accrualsByCurrency: accrualsByCurrency.build(),
            ratingAverage: ratingAverage,
            ratingsCount: BuiltValueNullFieldError.checkNotNull(
                ratingsCount, r'TeacherAnalyticsResponse', 'ratingsCount'),
          );
    } catch (_) {
      late String _$failedField;
      try {
        _$failedField = 'period';
        period.build();

        _$failedField = 'attendance';
        attendance.build();

        _$failedField = 'accrualsByCurrency';
        accrualsByCurrency.build();
      } catch (e) {
        throw BuiltValueNestedFieldError(
            r'TeacherAnalyticsResponse', _$failedField, e.toString());
      }
      rethrow;
    }
    replace(_$result);
    return _$result;
  }
}

// ignore_for_file: deprecated_member_use_from_same_package,type=lint
