// GENERATED CODE - DO NOT MODIFY BY HAND

part of 'teacher_accrual_summary.dart';

// **************************************************************************
// BuiltValueGenerator
// **************************************************************************

class _$TeacherAccrualSummary extends TeacherAccrualSummary {
  @override
  final String currency;
  @override
  final int amountMinor;
  @override
  final int count;

  factory _$TeacherAccrualSummary(
          [void Function(TeacherAccrualSummaryBuilder)? updates]) =>
      (TeacherAccrualSummaryBuilder()..update(updates))._build();

  _$TeacherAccrualSummary._(
      {required this.currency, required this.amountMinor, required this.count})
      : super._();
  @override
  TeacherAccrualSummary rebuild(
          void Function(TeacherAccrualSummaryBuilder) updates) =>
      (toBuilder()..update(updates)).build();

  @override
  TeacherAccrualSummaryBuilder toBuilder() =>
      TeacherAccrualSummaryBuilder()..replace(this);

  @override
  bool operator ==(Object other) {
    if (identical(other, this)) return true;
    return other is TeacherAccrualSummary &&
        currency == other.currency &&
        amountMinor == other.amountMinor &&
        count == other.count;
  }

  @override
  int get hashCode {
    var _$hash = 0;
    _$hash = $jc(_$hash, currency.hashCode);
    _$hash = $jc(_$hash, amountMinor.hashCode);
    _$hash = $jc(_$hash, count.hashCode);
    _$hash = $jf(_$hash);
    return _$hash;
  }

  @override
  String toString() {
    return (newBuiltValueToStringHelper(r'TeacherAccrualSummary')
          ..add('currency', currency)
          ..add('amountMinor', amountMinor)
          ..add('count', count))
        .toString();
  }
}

class TeacherAccrualSummaryBuilder
    implements Builder<TeacherAccrualSummary, TeacherAccrualSummaryBuilder> {
  _$TeacherAccrualSummary? _$v;

  String? _currency;
  String? get currency => _$this._currency;
  set currency(String? currency) => _$this._currency = currency;

  int? _amountMinor;
  int? get amountMinor => _$this._amountMinor;
  set amountMinor(int? amountMinor) => _$this._amountMinor = amountMinor;

  int? _count;
  int? get count => _$this._count;
  set count(int? count) => _$this._count = count;

  TeacherAccrualSummaryBuilder() {
    TeacherAccrualSummary._defaults(this);
  }

  TeacherAccrualSummaryBuilder get _$this {
    final $v = _$v;
    if ($v != null) {
      _currency = $v.currency;
      _amountMinor = $v.amountMinor;
      _count = $v.count;
      _$v = null;
    }
    return this;
  }

  @override
  void replace(TeacherAccrualSummary other) {
    _$v = other as _$TeacherAccrualSummary;
  }

  @override
  void update(void Function(TeacherAccrualSummaryBuilder)? updates) {
    if (updates != null) updates(this);
  }

  @override
  TeacherAccrualSummary build() => _build();

  _$TeacherAccrualSummary _build() {
    final _$result = _$v ??
        _$TeacherAccrualSummary._(
          currency: BuiltValueNullFieldError.checkNotNull(
              currency, r'TeacherAccrualSummary', 'currency'),
          amountMinor: BuiltValueNullFieldError.checkNotNull(
              amountMinor, r'TeacherAccrualSummary', 'amountMinor'),
          count: BuiltValueNullFieldError.checkNotNull(
              count, r'TeacherAccrualSummary', 'count'),
        );
    replace(_$result);
    return _$result;
  }
}

// ignore_for_file: deprecated_member_use_from_same_package,type=lint
