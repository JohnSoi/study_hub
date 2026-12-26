// GENERATED CODE - DO NOT MODIFY BY HAND

part of 'teacher_rating_response.dart';

// **************************************************************************
// BuiltValueGenerator
// **************************************************************************

class _$TeacherRatingResponse extends TeacherRatingResponse {
  @override
  final String id;
  @override
  final String teacherId;
  @override
  final String studentId;
  @override
  final int rating;
  @override
  final String? comment;
  @override
  final ModerationStatus? commentStatus;
  @override
  final bool commentIsPublic;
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

  factory _$TeacherRatingResponse(
          [void Function(TeacherRatingResponseBuilder)? updates]) =>
      (TeacherRatingResponseBuilder()..update(updates))._build();

  _$TeacherRatingResponse._(
      {required this.id,
      required this.teacherId,
      required this.studentId,
      required this.rating,
      this.comment,
      this.commentStatus,
      required this.commentIsPublic,
      this.moderatedBy,
      this.moderatedAt,
      this.moderationReason,
      required this.createdAt,
      required this.updatedAt})
      : super._();
  @override
  TeacherRatingResponse rebuild(
          void Function(TeacherRatingResponseBuilder) updates) =>
      (toBuilder()..update(updates)).build();

  @override
  TeacherRatingResponseBuilder toBuilder() =>
      TeacherRatingResponseBuilder()..replace(this);

  @override
  bool operator ==(Object other) {
    if (identical(other, this)) return true;
    return other is TeacherRatingResponse &&
        id == other.id &&
        teacherId == other.teacherId &&
        studentId == other.studentId &&
        rating == other.rating &&
        comment == other.comment &&
        commentStatus == other.commentStatus &&
        commentIsPublic == other.commentIsPublic &&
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
    _$hash = $jc(_$hash, teacherId.hashCode);
    _$hash = $jc(_$hash, studentId.hashCode);
    _$hash = $jc(_$hash, rating.hashCode);
    _$hash = $jc(_$hash, comment.hashCode);
    _$hash = $jc(_$hash, commentStatus.hashCode);
    _$hash = $jc(_$hash, commentIsPublic.hashCode);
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
    return (newBuiltValueToStringHelper(r'TeacherRatingResponse')
          ..add('id', id)
          ..add('teacherId', teacherId)
          ..add('studentId', studentId)
          ..add('rating', rating)
          ..add('comment', comment)
          ..add('commentStatus', commentStatus)
          ..add('commentIsPublic', commentIsPublic)
          ..add('moderatedBy', moderatedBy)
          ..add('moderatedAt', moderatedAt)
          ..add('moderationReason', moderationReason)
          ..add('createdAt', createdAt)
          ..add('updatedAt', updatedAt))
        .toString();
  }
}

class TeacherRatingResponseBuilder
    implements Builder<TeacherRatingResponse, TeacherRatingResponseBuilder> {
  _$TeacherRatingResponse? _$v;

  String? _id;
  String? get id => _$this._id;
  set id(String? id) => _$this._id = id;

  String? _teacherId;
  String? get teacherId => _$this._teacherId;
  set teacherId(String? teacherId) => _$this._teacherId = teacherId;

  String? _studentId;
  String? get studentId => _$this._studentId;
  set studentId(String? studentId) => _$this._studentId = studentId;

  int? _rating;
  int? get rating => _$this._rating;
  set rating(int? rating) => _$this._rating = rating;

  String? _comment;
  String? get comment => _$this._comment;
  set comment(String? comment) => _$this._comment = comment;

  ModerationStatus? _commentStatus;
  ModerationStatus? get commentStatus => _$this._commentStatus;
  set commentStatus(ModerationStatus? commentStatus) =>
      _$this._commentStatus = commentStatus;

  bool? _commentIsPublic;
  bool? get commentIsPublic => _$this._commentIsPublic;
  set commentIsPublic(bool? commentIsPublic) =>
      _$this._commentIsPublic = commentIsPublic;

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

  TeacherRatingResponseBuilder() {
    TeacherRatingResponse._defaults(this);
  }

  TeacherRatingResponseBuilder get _$this {
    final $v = _$v;
    if ($v != null) {
      _id = $v.id;
      _teacherId = $v.teacherId;
      _studentId = $v.studentId;
      _rating = $v.rating;
      _comment = $v.comment;
      _commentStatus = $v.commentStatus;
      _commentIsPublic = $v.commentIsPublic;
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
  void replace(TeacherRatingResponse other) {
    _$v = other as _$TeacherRatingResponse;
  }

  @override
  void update(void Function(TeacherRatingResponseBuilder)? updates) {
    if (updates != null) updates(this);
  }

  @override
  TeacherRatingResponse build() => _build();

  _$TeacherRatingResponse _build() {
    final _$result = _$v ??
        _$TeacherRatingResponse._(
          id: BuiltValueNullFieldError.checkNotNull(
              id, r'TeacherRatingResponse', 'id'),
          teacherId: BuiltValueNullFieldError.checkNotNull(
              teacherId, r'TeacherRatingResponse', 'teacherId'),
          studentId: BuiltValueNullFieldError.checkNotNull(
              studentId, r'TeacherRatingResponse', 'studentId'),
          rating: BuiltValueNullFieldError.checkNotNull(
              rating, r'TeacherRatingResponse', 'rating'),
          comment: comment,
          commentStatus: commentStatus,
          commentIsPublic: BuiltValueNullFieldError.checkNotNull(
              commentIsPublic, r'TeacherRatingResponse', 'commentIsPublic'),
          moderatedBy: moderatedBy,
          moderatedAt: moderatedAt,
          moderationReason: moderationReason,
          createdAt: BuiltValueNullFieldError.checkNotNull(
              createdAt, r'TeacherRatingResponse', 'createdAt'),
          updatedAt: BuiltValueNullFieldError.checkNotNull(
              updatedAt, r'TeacherRatingResponse', 'updatedAt'),
        );
    replace(_$result);
    return _$result;
  }
}

// ignore_for_file: deprecated_member_use_from_same_package,type=lint
