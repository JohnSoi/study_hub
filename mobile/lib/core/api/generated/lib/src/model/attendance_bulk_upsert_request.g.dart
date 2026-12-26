// GENERATED CODE - DO NOT MODIFY BY HAND

part of 'attendance_bulk_upsert_request.dart';

// **************************************************************************
// BuiltValueGenerator
// **************************************************************************

class _$AttendanceBulkUpsertRequest extends AttendanceBulkUpsertRequest {
  @override
  final BuiltList<AttendanceMarkInput> items;
  @override
  final String? reason;

  factory _$AttendanceBulkUpsertRequest(
          [void Function(AttendanceBulkUpsertRequestBuilder)? updates]) =>
      (AttendanceBulkUpsertRequestBuilder()..update(updates))._build();

  _$AttendanceBulkUpsertRequest._({required this.items, this.reason})
      : super._();
  @override
  AttendanceBulkUpsertRequest rebuild(
          void Function(AttendanceBulkUpsertRequestBuilder) updates) =>
      (toBuilder()..update(updates)).build();

  @override
  AttendanceBulkUpsertRequestBuilder toBuilder() =>
      AttendanceBulkUpsertRequestBuilder()..replace(this);

  @override
  bool operator ==(Object other) {
    if (identical(other, this)) return true;
    return other is AttendanceBulkUpsertRequest &&
        items == other.items &&
        reason == other.reason;
  }

  @override
  int get hashCode {
    var _$hash = 0;
    _$hash = $jc(_$hash, items.hashCode);
    _$hash = $jc(_$hash, reason.hashCode);
    _$hash = $jf(_$hash);
    return _$hash;
  }

  @override
  String toString() {
    return (newBuiltValueToStringHelper(r'AttendanceBulkUpsertRequest')
          ..add('items', items)
          ..add('reason', reason))
        .toString();
  }
}

class AttendanceBulkUpsertRequestBuilder
    implements
        Builder<AttendanceBulkUpsertRequest,
            AttendanceBulkUpsertRequestBuilder> {
  _$AttendanceBulkUpsertRequest? _$v;

  ListBuilder<AttendanceMarkInput>? _items;
  ListBuilder<AttendanceMarkInput> get items =>
      _$this._items ??= ListBuilder<AttendanceMarkInput>();
  set items(ListBuilder<AttendanceMarkInput>? items) => _$this._items = items;

  String? _reason;
  String? get reason => _$this._reason;
  set reason(String? reason) => _$this._reason = reason;

  AttendanceBulkUpsertRequestBuilder() {
    AttendanceBulkUpsertRequest._defaults(this);
  }

  AttendanceBulkUpsertRequestBuilder get _$this {
    final $v = _$v;
    if ($v != null) {
      _items = $v.items.toBuilder();
      _reason = $v.reason;
      _$v = null;
    }
    return this;
  }

  @override
  void replace(AttendanceBulkUpsertRequest other) {
    _$v = other as _$AttendanceBulkUpsertRequest;
  }

  @override
  void update(void Function(AttendanceBulkUpsertRequestBuilder)? updates) {
    if (updates != null) updates(this);
  }

  @override
  AttendanceBulkUpsertRequest build() => _build();

  _$AttendanceBulkUpsertRequest _build() {
    _$AttendanceBulkUpsertRequest _$result;
    try {
      _$result = _$v ??
          _$AttendanceBulkUpsertRequest._(
            items: items.build(),
            reason: reason,
          );
    } catch (_) {
      late String _$failedField;
      try {
        _$failedField = 'items';
        items.build();
      } catch (e) {
        throw BuiltValueNestedFieldError(
            r'AttendanceBulkUpsertRequest', _$failedField, e.toString());
      }
      rethrow;
    }
    replace(_$result);
    return _$result;
  }
}

// ignore_for_file: deprecated_member_use_from_same_package,type=lint
