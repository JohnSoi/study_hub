// GENERATED CODE - DO NOT MODIFY BY HAND

part of 'analytics_period_info.dart';

// **************************************************************************
// BuiltValueGenerator
// **************************************************************************

class _$AnalyticsPeriodInfo extends AnalyticsPeriodInfo {
  @override
  final Date fromDate;
  @override
  final Date toDate;
  @override
  final String timezone;

  factory _$AnalyticsPeriodInfo(
          [void Function(AnalyticsPeriodInfoBuilder)? updates]) =>
      (AnalyticsPeriodInfoBuilder()..update(updates))._build();

  _$AnalyticsPeriodInfo._(
      {required this.fromDate, required this.toDate, required this.timezone})
      : super._();
  @override
  AnalyticsPeriodInfo rebuild(
          void Function(AnalyticsPeriodInfoBuilder) updates) =>
      (toBuilder()..update(updates)).build();

  @override
  AnalyticsPeriodInfoBuilder toBuilder() =>
      AnalyticsPeriodInfoBuilder()..replace(this);

  @override
  bool operator ==(Object other) {
    if (identical(other, this)) return true;
    return other is AnalyticsPeriodInfo &&
        fromDate == other.fromDate &&
        toDate == other.toDate &&
        timezone == other.timezone;
  }

  @override
  int get hashCode {
    var _$hash = 0;
    _$hash = $jc(_$hash, fromDate.hashCode);
    _$hash = $jc(_$hash, toDate.hashCode);
    _$hash = $jc(_$hash, timezone.hashCode);
    _$hash = $jf(_$hash);
    return _$hash;
  }

  @override
  String toString() {
    return (newBuiltValueToStringHelper(r'AnalyticsPeriodInfo')
          ..add('fromDate', fromDate)
          ..add('toDate', toDate)
          ..add('timezone', timezone))
        .toString();
  }
}

class AnalyticsPeriodInfoBuilder
    implements Builder<AnalyticsPeriodInfo, AnalyticsPeriodInfoBuilder> {
  _$AnalyticsPeriodInfo? _$v;

  Date? _fromDate;
  Date? get fromDate => _$this._fromDate;
  set fromDate(Date? fromDate) => _$this._fromDate = fromDate;

  Date? _toDate;
  Date? get toDate => _$this._toDate;
  set toDate(Date? toDate) => _$this._toDate = toDate;

  String? _timezone;
  String? get timezone => _$this._timezone;
  set timezone(String? timezone) => _$this._timezone = timezone;

  AnalyticsPeriodInfoBuilder() {
    AnalyticsPeriodInfo._defaults(this);
  }

  AnalyticsPeriodInfoBuilder get _$this {
    final $v = _$v;
    if ($v != null) {
      _fromDate = $v.fromDate;
      _toDate = $v.toDate;
      _timezone = $v.timezone;
      _$v = null;
    }
    return this;
  }

  @override
  void replace(AnalyticsPeriodInfo other) {
    _$v = other as _$AnalyticsPeriodInfo;
  }

  @override
  void update(void Function(AnalyticsPeriodInfoBuilder)? updates) {
    if (updates != null) updates(this);
  }

  @override
  AnalyticsPeriodInfo build() => _build();

  _$AnalyticsPeriodInfo _build() {
    final _$result = _$v ??
        _$AnalyticsPeriodInfo._(
          fromDate: BuiltValueNullFieldError.checkNotNull(
              fromDate, r'AnalyticsPeriodInfo', 'fromDate'),
          toDate: BuiltValueNullFieldError.checkNotNull(
              toDate, r'AnalyticsPeriodInfo', 'toDate'),
          timezone: BuiltValueNullFieldError.checkNotNull(
              timezone, r'AnalyticsPeriodInfo', 'timezone'),
        );
    replace(_$result);
    return _$result;
  }
}

// ignore_for_file: deprecated_member_use_from_same_package,type=lint
