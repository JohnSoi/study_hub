// GENERATED CODE - DO NOT MODIFY BY HAND

part of 'invoice_response.dart';

// **************************************************************************
// BuiltValueGenerator
// **************************************************************************

class _$InvoiceResponse extends InvoiceResponse {
  @override
  final String id;
  @override
  final String studentId;
  @override
  final String subscriptionPlanId;
  @override
  final String branchId;
  @override
  final int amountMinor;
  @override
  final String currency;
  @override
  final InvoiceStatus status;
  @override
  final int paidAmountMinor;
  @override
  final DateTime dueAt;
  @override
  final DateTime issuedAt;
  @override
  final DateTime? paidAt;
  @override
  final String? createdBy;
  @override
  final DateTime createdAt;
  @override
  final DateTime updatedAt;

  factory _$InvoiceResponse([void Function(InvoiceResponseBuilder)? updates]) =>
      (InvoiceResponseBuilder()..update(updates))._build();

  _$InvoiceResponse._(
      {required this.id,
      required this.studentId,
      required this.subscriptionPlanId,
      required this.branchId,
      required this.amountMinor,
      required this.currency,
      required this.status,
      required this.paidAmountMinor,
      required this.dueAt,
      required this.issuedAt,
      this.paidAt,
      this.createdBy,
      required this.createdAt,
      required this.updatedAt})
      : super._();
  @override
  InvoiceResponse rebuild(void Function(InvoiceResponseBuilder) updates) =>
      (toBuilder()..update(updates)).build();

  @override
  InvoiceResponseBuilder toBuilder() => InvoiceResponseBuilder()..replace(this);

  @override
  bool operator ==(Object other) {
    if (identical(other, this)) return true;
    return other is InvoiceResponse &&
        id == other.id &&
        studentId == other.studentId &&
        subscriptionPlanId == other.subscriptionPlanId &&
        branchId == other.branchId &&
        amountMinor == other.amountMinor &&
        currency == other.currency &&
        status == other.status &&
        paidAmountMinor == other.paidAmountMinor &&
        dueAt == other.dueAt &&
        issuedAt == other.issuedAt &&
        paidAt == other.paidAt &&
        createdBy == other.createdBy &&
        createdAt == other.createdAt &&
        updatedAt == other.updatedAt;
  }

  @override
  int get hashCode {
    var _$hash = 0;
    _$hash = $jc(_$hash, id.hashCode);
    _$hash = $jc(_$hash, studentId.hashCode);
    _$hash = $jc(_$hash, subscriptionPlanId.hashCode);
    _$hash = $jc(_$hash, branchId.hashCode);
    _$hash = $jc(_$hash, amountMinor.hashCode);
    _$hash = $jc(_$hash, currency.hashCode);
    _$hash = $jc(_$hash, status.hashCode);
    _$hash = $jc(_$hash, paidAmountMinor.hashCode);
    _$hash = $jc(_$hash, dueAt.hashCode);
    _$hash = $jc(_$hash, issuedAt.hashCode);
    _$hash = $jc(_$hash, paidAt.hashCode);
    _$hash = $jc(_$hash, createdBy.hashCode);
    _$hash = $jc(_$hash, createdAt.hashCode);
    _$hash = $jc(_$hash, updatedAt.hashCode);
    _$hash = $jf(_$hash);
    return _$hash;
  }

  @override
  String toString() {
    return (newBuiltValueToStringHelper(r'InvoiceResponse')
          ..add('id', id)
          ..add('studentId', studentId)
          ..add('subscriptionPlanId', subscriptionPlanId)
          ..add('branchId', branchId)
          ..add('amountMinor', amountMinor)
          ..add('currency', currency)
          ..add('status', status)
          ..add('paidAmountMinor', paidAmountMinor)
          ..add('dueAt', dueAt)
          ..add('issuedAt', issuedAt)
          ..add('paidAt', paidAt)
          ..add('createdBy', createdBy)
          ..add('createdAt', createdAt)
          ..add('updatedAt', updatedAt))
        .toString();
  }
}

class InvoiceResponseBuilder
    implements Builder<InvoiceResponse, InvoiceResponseBuilder> {
  _$InvoiceResponse? _$v;

  String? _id;
  String? get id => _$this._id;
  set id(String? id) => _$this._id = id;

  String? _studentId;
  String? get studentId => _$this._studentId;
  set studentId(String? studentId) => _$this._studentId = studentId;

  String? _subscriptionPlanId;
  String? get subscriptionPlanId => _$this._subscriptionPlanId;
  set subscriptionPlanId(String? subscriptionPlanId) =>
      _$this._subscriptionPlanId = subscriptionPlanId;

  String? _branchId;
  String? get branchId => _$this._branchId;
  set branchId(String? branchId) => _$this._branchId = branchId;

  int? _amountMinor;
  int? get amountMinor => _$this._amountMinor;
  set amountMinor(int? amountMinor) => _$this._amountMinor = amountMinor;

  String? _currency;
  String? get currency => _$this._currency;
  set currency(String? currency) => _$this._currency = currency;

  InvoiceStatus? _status;
  InvoiceStatus? get status => _$this._status;
  set status(InvoiceStatus? status) => _$this._status = status;

  int? _paidAmountMinor;
  int? get paidAmountMinor => _$this._paidAmountMinor;
  set paidAmountMinor(int? paidAmountMinor) =>
      _$this._paidAmountMinor = paidAmountMinor;

  DateTime? _dueAt;
  DateTime? get dueAt => _$this._dueAt;
  set dueAt(DateTime? dueAt) => _$this._dueAt = dueAt;

  DateTime? _issuedAt;
  DateTime? get issuedAt => _$this._issuedAt;
  set issuedAt(DateTime? issuedAt) => _$this._issuedAt = issuedAt;

  DateTime? _paidAt;
  DateTime? get paidAt => _$this._paidAt;
  set paidAt(DateTime? paidAt) => _$this._paidAt = paidAt;

  String? _createdBy;
  String? get createdBy => _$this._createdBy;
  set createdBy(String? createdBy) => _$this._createdBy = createdBy;

  DateTime? _createdAt;
  DateTime? get createdAt => _$this._createdAt;
  set createdAt(DateTime? createdAt) => _$this._createdAt = createdAt;

  DateTime? _updatedAt;
  DateTime? get updatedAt => _$this._updatedAt;
  set updatedAt(DateTime? updatedAt) => _$this._updatedAt = updatedAt;

  InvoiceResponseBuilder() {
    InvoiceResponse._defaults(this);
  }

  InvoiceResponseBuilder get _$this {
    final $v = _$v;
    if ($v != null) {
      _id = $v.id;
      _studentId = $v.studentId;
      _subscriptionPlanId = $v.subscriptionPlanId;
      _branchId = $v.branchId;
      _amountMinor = $v.amountMinor;
      _currency = $v.currency;
      _status = $v.status;
      _paidAmountMinor = $v.paidAmountMinor;
      _dueAt = $v.dueAt;
      _issuedAt = $v.issuedAt;
      _paidAt = $v.paidAt;
      _createdBy = $v.createdBy;
      _createdAt = $v.createdAt;
      _updatedAt = $v.updatedAt;
      _$v = null;
    }
    return this;
  }

  @override
  void replace(InvoiceResponse other) {
    _$v = other as _$InvoiceResponse;
  }

  @override
  void update(void Function(InvoiceResponseBuilder)? updates) {
    if (updates != null) updates(this);
  }

  @override
  InvoiceResponse build() => _build();

  _$InvoiceResponse _build() {
    final _$result = _$v ??
        _$InvoiceResponse._(
          id: BuiltValueNullFieldError.checkNotNull(
              id, r'InvoiceResponse', 'id'),
          studentId: BuiltValueNullFieldError.checkNotNull(
              studentId, r'InvoiceResponse', 'studentId'),
          subscriptionPlanId: BuiltValueNullFieldError.checkNotNull(
              subscriptionPlanId, r'InvoiceResponse', 'subscriptionPlanId'),
          branchId: BuiltValueNullFieldError.checkNotNull(
              branchId, r'InvoiceResponse', 'branchId'),
          amountMinor: BuiltValueNullFieldError.checkNotNull(
              amountMinor, r'InvoiceResponse', 'amountMinor'),
          currency: BuiltValueNullFieldError.checkNotNull(
              currency, r'InvoiceResponse', 'currency'),
          status: BuiltValueNullFieldError.checkNotNull(
              status, r'InvoiceResponse', 'status'),
          paidAmountMinor: BuiltValueNullFieldError.checkNotNull(
              paidAmountMinor, r'InvoiceResponse', 'paidAmountMinor'),
          dueAt: BuiltValueNullFieldError.checkNotNull(
              dueAt, r'InvoiceResponse', 'dueAt'),
          issuedAt: BuiltValueNullFieldError.checkNotNull(
              issuedAt, r'InvoiceResponse', 'issuedAt'),
          paidAt: paidAt,
          createdBy: createdBy,
          createdAt: BuiltValueNullFieldError.checkNotNull(
              createdAt, r'InvoiceResponse', 'createdAt'),
          updatedAt: BuiltValueNullFieldError.checkNotNull(
              updatedAt, r'InvoiceResponse', 'updatedAt'),
        );
    replace(_$result);
    return _$result;
  }
}

// ignore_for_file: deprecated_member_use_from_same_package,type=lint
