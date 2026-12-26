// GENERATED CODE - DO NOT MODIFY BY HAND

part of 'ledger_entry_response.dart';

// **************************************************************************
// BuiltValueGenerator
// **************************************************************************

class _$LedgerEntryResponse extends LedgerEntryResponse {
  @override
  final String id;
  @override
  final String subscriptionId;
  @override
  final LedgerEntryType type;
  @override
  final int lessonsDelta;
  @override
  final String? reference;
  @override
  final String? createdBy;
  @override
  final DateTime createdAt;

  factory _$LedgerEntryResponse(
          [void Function(LedgerEntryResponseBuilder)? updates]) =>
      (LedgerEntryResponseBuilder()..update(updates))._build();

  _$LedgerEntryResponse._(
      {required this.id,
      required this.subscriptionId,
      required this.type,
      required this.lessonsDelta,
      this.reference,
      this.createdBy,
      required this.createdAt})
      : super._();
  @override
  LedgerEntryResponse rebuild(
          void Function(LedgerEntryResponseBuilder) updates) =>
      (toBuilder()..update(updates)).build();

  @override
  LedgerEntryResponseBuilder toBuilder() =>
      LedgerEntryResponseBuilder()..replace(this);

  @override
  bool operator ==(Object other) {
    if (identical(other, this)) return true;
    return other is LedgerEntryResponse &&
        id == other.id &&
        subscriptionId == other.subscriptionId &&
        type == other.type &&
        lessonsDelta == other.lessonsDelta &&
        reference == other.reference &&
        createdBy == other.createdBy &&
        createdAt == other.createdAt;
  }

  @override
  int get hashCode {
    var _$hash = 0;
    _$hash = $jc(_$hash, id.hashCode);
    _$hash = $jc(_$hash, subscriptionId.hashCode);
    _$hash = $jc(_$hash, type.hashCode);
    _$hash = $jc(_$hash, lessonsDelta.hashCode);
    _$hash = $jc(_$hash, reference.hashCode);
    _$hash = $jc(_$hash, createdBy.hashCode);
    _$hash = $jc(_$hash, createdAt.hashCode);
    _$hash = $jf(_$hash);
    return _$hash;
  }

  @override
  String toString() {
    return (newBuiltValueToStringHelper(r'LedgerEntryResponse')
          ..add('id', id)
          ..add('subscriptionId', subscriptionId)
          ..add('type', type)
          ..add('lessonsDelta', lessonsDelta)
          ..add('reference', reference)
          ..add('createdBy', createdBy)
          ..add('createdAt', createdAt))
        .toString();
  }
}

class LedgerEntryResponseBuilder
    implements Builder<LedgerEntryResponse, LedgerEntryResponseBuilder> {
  _$LedgerEntryResponse? _$v;

  String? _id;
  String? get id => _$this._id;
  set id(String? id) => _$this._id = id;

  String? _subscriptionId;
  String? get subscriptionId => _$this._subscriptionId;
  set subscriptionId(String? subscriptionId) =>
      _$this._subscriptionId = subscriptionId;

  LedgerEntryType? _type;
  LedgerEntryType? get type => _$this._type;
  set type(LedgerEntryType? type) => _$this._type = type;

  int? _lessonsDelta;
  int? get lessonsDelta => _$this._lessonsDelta;
  set lessonsDelta(int? lessonsDelta) => _$this._lessonsDelta = lessonsDelta;

  String? _reference;
  String? get reference => _$this._reference;
  set reference(String? reference) => _$this._reference = reference;

  String? _createdBy;
  String? get createdBy => _$this._createdBy;
  set createdBy(String? createdBy) => _$this._createdBy = createdBy;

  DateTime? _createdAt;
  DateTime? get createdAt => _$this._createdAt;
  set createdAt(DateTime? createdAt) => _$this._createdAt = createdAt;

  LedgerEntryResponseBuilder() {
    LedgerEntryResponse._defaults(this);
  }

  LedgerEntryResponseBuilder get _$this {
    final $v = _$v;
    if ($v != null) {
      _id = $v.id;
      _subscriptionId = $v.subscriptionId;
      _type = $v.type;
      _lessonsDelta = $v.lessonsDelta;
      _reference = $v.reference;
      _createdBy = $v.createdBy;
      _createdAt = $v.createdAt;
      _$v = null;
    }
    return this;
  }

  @override
  void replace(LedgerEntryResponse other) {
    _$v = other as _$LedgerEntryResponse;
  }

  @override
  void update(void Function(LedgerEntryResponseBuilder)? updates) {
    if (updates != null) updates(this);
  }

  @override
  LedgerEntryResponse build() => _build();

  _$LedgerEntryResponse _build() {
    final _$result = _$v ??
        _$LedgerEntryResponse._(
          id: BuiltValueNullFieldError.checkNotNull(
              id, r'LedgerEntryResponse', 'id'),
          subscriptionId: BuiltValueNullFieldError.checkNotNull(
              subscriptionId, r'LedgerEntryResponse', 'subscriptionId'),
          type: BuiltValueNullFieldError.checkNotNull(
              type, r'LedgerEntryResponse', 'type'),
          lessonsDelta: BuiltValueNullFieldError.checkNotNull(
              lessonsDelta, r'LedgerEntryResponse', 'lessonsDelta'),
          reference: reference,
          createdBy: createdBy,
          createdAt: BuiltValueNullFieldError.checkNotNull(
              createdAt, r'LedgerEntryResponse', 'createdAt'),
        );
    replace(_$result);
    return _$result;
  }
}

// ignore_for_file: deprecated_member_use_from_same_package,type=lint
