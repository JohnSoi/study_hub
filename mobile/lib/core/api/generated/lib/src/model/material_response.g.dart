// GENERATED CODE - DO NOT MODIFY BY HAND

part of 'material_response.dart';

// **************************************************************************
// BuiltValueGenerator
// **************************************************************************

class _$MaterialResponse extends MaterialResponse {
  @override
  final String id;
  @override
  final String groupId;
  @override
  final String? moduleId;
  @override
  final String? planItemId;
  @override
  final MaterialType type;
  @override
  final String title;
  @override
  final String? content;
  @override
  final String? originalFilename;
  @override
  final String? mimeType;
  @override
  final int? sizeBytes;
  @override
  final String? createdBy;
  @override
  final String createdVia;
  @override
  final DateTime createdAt;
  @override
  final DateTime updatedAt;

  factory _$MaterialResponse(
          [void Function(MaterialResponseBuilder)? updates]) =>
      (MaterialResponseBuilder()..update(updates))._build();

  _$MaterialResponse._(
      {required this.id,
      required this.groupId,
      this.moduleId,
      this.planItemId,
      required this.type,
      required this.title,
      this.content,
      this.originalFilename,
      this.mimeType,
      this.sizeBytes,
      this.createdBy,
      required this.createdVia,
      required this.createdAt,
      required this.updatedAt})
      : super._();
  @override
  MaterialResponse rebuild(void Function(MaterialResponseBuilder) updates) =>
      (toBuilder()..update(updates)).build();

  @override
  MaterialResponseBuilder toBuilder() =>
      MaterialResponseBuilder()..replace(this);

  @override
  bool operator ==(Object other) {
    if (identical(other, this)) return true;
    return other is MaterialResponse &&
        id == other.id &&
        groupId == other.groupId &&
        moduleId == other.moduleId &&
        planItemId == other.planItemId &&
        type == other.type &&
        title == other.title &&
        content == other.content &&
        originalFilename == other.originalFilename &&
        mimeType == other.mimeType &&
        sizeBytes == other.sizeBytes &&
        createdBy == other.createdBy &&
        createdVia == other.createdVia &&
        createdAt == other.createdAt &&
        updatedAt == other.updatedAt;
  }

  @override
  int get hashCode {
    var _$hash = 0;
    _$hash = $jc(_$hash, id.hashCode);
    _$hash = $jc(_$hash, groupId.hashCode);
    _$hash = $jc(_$hash, moduleId.hashCode);
    _$hash = $jc(_$hash, planItemId.hashCode);
    _$hash = $jc(_$hash, type.hashCode);
    _$hash = $jc(_$hash, title.hashCode);
    _$hash = $jc(_$hash, content.hashCode);
    _$hash = $jc(_$hash, originalFilename.hashCode);
    _$hash = $jc(_$hash, mimeType.hashCode);
    _$hash = $jc(_$hash, sizeBytes.hashCode);
    _$hash = $jc(_$hash, createdBy.hashCode);
    _$hash = $jc(_$hash, createdVia.hashCode);
    _$hash = $jc(_$hash, createdAt.hashCode);
    _$hash = $jc(_$hash, updatedAt.hashCode);
    _$hash = $jf(_$hash);
    return _$hash;
  }

  @override
  String toString() {
    return (newBuiltValueToStringHelper(r'MaterialResponse')
          ..add('id', id)
          ..add('groupId', groupId)
          ..add('moduleId', moduleId)
          ..add('planItemId', planItemId)
          ..add('type', type)
          ..add('title', title)
          ..add('content', content)
          ..add('originalFilename', originalFilename)
          ..add('mimeType', mimeType)
          ..add('sizeBytes', sizeBytes)
          ..add('createdBy', createdBy)
          ..add('createdVia', createdVia)
          ..add('createdAt', createdAt)
          ..add('updatedAt', updatedAt))
        .toString();
  }
}

class MaterialResponseBuilder
    implements Builder<MaterialResponse, MaterialResponseBuilder> {
  _$MaterialResponse? _$v;

  String? _id;
  String? get id => _$this._id;
  set id(String? id) => _$this._id = id;

  String? _groupId;
  String? get groupId => _$this._groupId;
  set groupId(String? groupId) => _$this._groupId = groupId;

  String? _moduleId;
  String? get moduleId => _$this._moduleId;
  set moduleId(String? moduleId) => _$this._moduleId = moduleId;

  String? _planItemId;
  String? get planItemId => _$this._planItemId;
  set planItemId(String? planItemId) => _$this._planItemId = planItemId;

  MaterialType? _type;
  MaterialType? get type => _$this._type;
  set type(MaterialType? type) => _$this._type = type;

  String? _title;
  String? get title => _$this._title;
  set title(String? title) => _$this._title = title;

  String? _content;
  String? get content => _$this._content;
  set content(String? content) => _$this._content = content;

  String? _originalFilename;
  String? get originalFilename => _$this._originalFilename;
  set originalFilename(String? originalFilename) =>
      _$this._originalFilename = originalFilename;

  String? _mimeType;
  String? get mimeType => _$this._mimeType;
  set mimeType(String? mimeType) => _$this._mimeType = mimeType;

  int? _sizeBytes;
  int? get sizeBytes => _$this._sizeBytes;
  set sizeBytes(int? sizeBytes) => _$this._sizeBytes = sizeBytes;

  String? _createdBy;
  String? get createdBy => _$this._createdBy;
  set createdBy(String? createdBy) => _$this._createdBy = createdBy;

  String? _createdVia;
  String? get createdVia => _$this._createdVia;
  set createdVia(String? createdVia) => _$this._createdVia = createdVia;

  DateTime? _createdAt;
  DateTime? get createdAt => _$this._createdAt;
  set createdAt(DateTime? createdAt) => _$this._createdAt = createdAt;

  DateTime? _updatedAt;
  DateTime? get updatedAt => _$this._updatedAt;
  set updatedAt(DateTime? updatedAt) => _$this._updatedAt = updatedAt;

  MaterialResponseBuilder() {
    MaterialResponse._defaults(this);
  }

  MaterialResponseBuilder get _$this {
    final $v = _$v;
    if ($v != null) {
      _id = $v.id;
      _groupId = $v.groupId;
      _moduleId = $v.moduleId;
      _planItemId = $v.planItemId;
      _type = $v.type;
      _title = $v.title;
      _content = $v.content;
      _originalFilename = $v.originalFilename;
      _mimeType = $v.mimeType;
      _sizeBytes = $v.sizeBytes;
      _createdBy = $v.createdBy;
      _createdVia = $v.createdVia;
      _createdAt = $v.createdAt;
      _updatedAt = $v.updatedAt;
      _$v = null;
    }
    return this;
  }

  @override
  void replace(MaterialResponse other) {
    _$v = other as _$MaterialResponse;
  }

  @override
  void update(void Function(MaterialResponseBuilder)? updates) {
    if (updates != null) updates(this);
  }

  @override
  MaterialResponse build() => _build();

  _$MaterialResponse _build() {
    final _$result = _$v ??
        _$MaterialResponse._(
          id: BuiltValueNullFieldError.checkNotNull(
              id, r'MaterialResponse', 'id'),
          groupId: BuiltValueNullFieldError.checkNotNull(
              groupId, r'MaterialResponse', 'groupId'),
          moduleId: moduleId,
          planItemId: planItemId,
          type: BuiltValueNullFieldError.checkNotNull(
              type, r'MaterialResponse', 'type'),
          title: BuiltValueNullFieldError.checkNotNull(
              title, r'MaterialResponse', 'title'),
          content: content,
          originalFilename: originalFilename,
          mimeType: mimeType,
          sizeBytes: sizeBytes,
          createdBy: createdBy,
          createdVia: BuiltValueNullFieldError.checkNotNull(
              createdVia, r'MaterialResponse', 'createdVia'),
          createdAt: BuiltValueNullFieldError.checkNotNull(
              createdAt, r'MaterialResponse', 'createdAt'),
          updatedAt: BuiltValueNullFieldError.checkNotNull(
              updatedAt, r'MaterialResponse', 'updatedAt'),
        );
    replace(_$result);
    return _$result;
  }
}

// ignore_for_file: deprecated_member_use_from_same_package,type=lint
