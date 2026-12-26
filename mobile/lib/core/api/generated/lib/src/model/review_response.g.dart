// GENERATED CODE - DO NOT MODIFY BY HAND

part of 'review_response.dart';

// **************************************************************************
// BuiltValueGenerator
// **************************************************************************

class _$ReviewResponse extends ReviewResponse {
  @override
  final String id;
  @override
  final String courseId;
  @override
  final String? authorUserId;
  @override
  final String authorName;
  @override
  final int rating;
  @override
  final String text;
  @override
  final ModerationStatus status;
  @override
  final bool isPublic;
  @override
  final String? moderatedBy;
  @override
  final DateTime? moderatedAt;
  @override
  final String? moderationReason;
  @override
  final DateTime createdAt;
  @override
  final DateTime updatedAt;

  factory _$ReviewResponse([void Function(ReviewResponseBuilder)? updates]) =>
      (ReviewResponseBuilder()..update(updates))._build();

  _$ReviewResponse._(
      {required this.id,
      required this.courseId,
      this.authorUserId,
      required this.authorName,
      required this.rating,
      required this.text,
      required this.status,
      required this.isPublic,
      this.moderatedBy,
      this.moderatedAt,
      this.moderationReason,
      required this.createdAt,
      required this.updatedAt})
      : super._();
  @override
  ReviewResponse rebuild(void Function(ReviewResponseBuilder) updates) =>
      (toBuilder()..update(updates)).build();

  @override
  ReviewResponseBuilder toBuilder() => ReviewResponseBuilder()..replace(this);

  @override
  bool operator ==(Object other) {
    if (identical(other, this)) return true;
    return other is ReviewResponse &&
        id == other.id &&
        courseId == other.courseId &&
        authorUserId == other.authorUserId &&
        authorName == other.authorName &&
        rating == other.rating &&
        text == other.text &&
        status == other.status &&
        isPublic == other.isPublic &&
        moderatedBy == other.moderatedBy &&
        moderatedAt == other.moderatedAt &&
        moderationReason == other.moderationReason &&
        createdAt == other.createdAt &&
        updatedAt == other.updatedAt;
  }

  @override
  int get hashCode {
    var _$hash = 0;
    _$hash = $jc(_$hash, id.hashCode);
    _$hash = $jc(_$hash, courseId.hashCode);
    _$hash = $jc(_$hash, authorUserId.hashCode);
    _$hash = $jc(_$hash, authorName.hashCode);
    _$hash = $jc(_$hash, rating.hashCode);
    _$hash = $jc(_$hash, text.hashCode);
    _$hash = $jc(_$hash, status.hashCode);
    _$hash = $jc(_$hash, isPublic.hashCode);
    _$hash = $jc(_$hash, moderatedBy.hashCode);
    _$hash = $jc(_$hash, moderatedAt.hashCode);
    _$hash = $jc(_$hash, moderationReason.hashCode);
    _$hash = $jc(_$hash, createdAt.hashCode);
    _$hash = $jc(_$hash, updatedAt.hashCode);
    _$hash = $jf(_$hash);
    return _$hash;
  }

  @override
  String toString() {
    return (newBuiltValueToStringHelper(r'ReviewResponse')
          ..add('id', id)
          ..add('courseId', courseId)
          ..add('authorUserId', authorUserId)
          ..add('authorName', authorName)
          ..add('rating', rating)
          ..add('text', text)
          ..add('status', status)
          ..add('isPublic', isPublic)
          ..add('moderatedBy', moderatedBy)
          ..add('moderatedAt', moderatedAt)
          ..add('moderationReason', moderationReason)
          ..add('createdAt', createdAt)
          ..add('updatedAt', updatedAt))
        .toString();
  }
}

class ReviewResponseBuilder
    implements Builder<ReviewResponse, ReviewResponseBuilder> {
  _$ReviewResponse? _$v;

  String? _id;
  String? get id => _$this._id;
  set id(String? id) => _$this._id = id;

  String? _courseId;
  String? get courseId => _$this._courseId;
  set courseId(String? courseId) => _$this._courseId = courseId;

  String? _authorUserId;
  String? get authorUserId => _$this._authorUserId;
  set authorUserId(String? authorUserId) => _$this._authorUserId = authorUserId;

  String? _authorName;
  String? get authorName => _$this._authorName;
  set authorName(String? authorName) => _$this._authorName = authorName;

  int? _rating;
  int? get rating => _$this._rating;
  set rating(int? rating) => _$this._rating = rating;

  String? _text;
  String? get text => _$this._text;
  set text(String? text) => _$this._text = text;

  ModerationStatus? _status;
  ModerationStatus? get status => _$this._status;
  set status(ModerationStatus? status) => _$this._status = status;

  bool? _isPublic;
  bool? get isPublic => _$this._isPublic;
  set isPublic(bool? isPublic) => _$this._isPublic = isPublic;

  String? _moderatedBy;
  String? get moderatedBy => _$this._moderatedBy;
  set moderatedBy(String? moderatedBy) => _$this._moderatedBy = moderatedBy;

  DateTime? _moderatedAt;
  DateTime? get moderatedAt => _$this._moderatedAt;
  set moderatedAt(DateTime? moderatedAt) => _$this._moderatedAt = moderatedAt;

  String? _moderationReason;
  String? get moderationReason => _$this._moderationReason;
  set moderationReason(String? moderationReason) =>
      _$this._moderationReason = moderationReason;

  DateTime? _createdAt;
  DateTime? get createdAt => _$this._createdAt;
  set createdAt(DateTime? createdAt) => _$this._createdAt = createdAt;

  DateTime? _updatedAt;
  DateTime? get updatedAt => _$this._updatedAt;
  set updatedAt(DateTime? updatedAt) => _$this._updatedAt = updatedAt;

  ReviewResponseBuilder() {
    ReviewResponse._defaults(this);
  }

  ReviewResponseBuilder get _$this {
    final $v = _$v;
    if ($v != null) {
      _id = $v.id;
      _courseId = $v.courseId;
      _authorUserId = $v.authorUserId;
      _authorName = $v.authorName;
      _rating = $v.rating;
      _text = $v.text;
      _status = $v.status;
      _isPublic = $v.isPublic;
      _moderatedBy = $v.moderatedBy;
      _moderatedAt = $v.moderatedAt;
      _moderationReason = $v.moderationReason;
      _createdAt = $v.createdAt;
      _updatedAt = $v.updatedAt;
      _$v = null;
    }
    return this;
  }

  @override
  void replace(ReviewResponse other) {
    _$v = other as _$ReviewResponse;
  }

  @override
  void update(void Function(ReviewResponseBuilder)? updates) {
    if (updates != null) updates(this);
  }

  @override
  ReviewResponse build() => _build();

  _$ReviewResponse _build() {
    final _$result = _$v ??
        _$ReviewResponse._(
          id: BuiltValueNullFieldError.checkNotNull(
              id, r'ReviewResponse', 'id'),
          courseId: BuiltValueNullFieldError.checkNotNull(
              courseId, r'ReviewResponse', 'courseId'),
          authorUserId: authorUserId,
          authorName: BuiltValueNullFieldError.checkNotNull(
              authorName, r'ReviewResponse', 'authorName'),
          rating: BuiltValueNullFieldError.checkNotNull(
              rating, r'ReviewResponse', 'rating'),
          text: BuiltValueNullFieldError.checkNotNull(
              text, r'ReviewResponse', 'text'),
          status: BuiltValueNullFieldError.checkNotNull(
              status, r'ReviewResponse', 'status'),
          isPublic: BuiltValueNullFieldError.checkNotNull(
              isPublic, r'ReviewResponse', 'isPublic'),
          moderatedBy: moderatedBy,
          moderatedAt: moderatedAt,
          moderationReason: moderationReason,
          createdAt: BuiltValueNullFieldError.checkNotNull(
              createdAt, r'ReviewResponse', 'createdAt'),
          updatedAt: BuiltValueNullFieldError.checkNotNull(
              updatedAt, r'ReviewResponse', 'updatedAt'),
        );
    replace(_$result);
    return _$result;
  }
}

// ignore_for_file: deprecated_member_use_from_same_package,type=lint
