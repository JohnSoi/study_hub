// GENERATED CODE - DO NOT MODIFY BY HAND

part of 'teacher_rating_upsert_request.dart';

// **************************************************************************
// BuiltValueGenerator
// **************************************************************************

class _$TeacherRatingUpsertRequest extends TeacherRatingUpsertRequest {
  @override
  final int rating;
  @override
  final String? comment;

  factory _$TeacherRatingUpsertRequest(
          [void Function(TeacherRatingUpsertRequestBuilder)? updates]) =>
      (TeacherRatingUpsertRequestBuilder()..update(updates))._build();

  _$TeacherRatingUpsertRequest._({required this.rating, this.comment})
      : super._();
  @override
  TeacherRatingUpsertRequest rebuild(
          void Function(TeacherRatingUpsertRequestBuilder) updates) =>
      (toBuilder()..update(updates)).build();

  @override
  TeacherRatingUpsertRequestBuilder toBuilder() =>
      TeacherRatingUpsertRequestBuilder()..replace(this);

  @override
  bool operator ==(Object other) {
    if (identical(other, this)) return true;
    return other is TeacherRatingUpsertRequest &&
        rating == other.rating &&
        comment == other.comment;
  }

  @override
  int get hashCode {
    var _$hash = 0;
    _$hash = $jc(_$hash, rating.hashCode);
    _$hash = $jc(_$hash, comment.hashCode);
    _$hash = $jf(_$hash);
    return _$hash;
  }

  @override
  String toString() {
    return (newBuiltValueToStringHelper(r'TeacherRatingUpsertRequest')
          ..add('rating', rating)
          ..add('comment', comment))
        .toString();
  }
}

class TeacherRatingUpsertRequestBuilder
    implements
        Builder<TeacherRatingUpsertRequest, TeacherRatingUpsertRequestBuilder> {
  _$TeacherRatingUpsertRequest? _$v;

  int? _rating;
  int? get rating => _$this._rating;
  set rating(int? rating) => _$this._rating = rating;

  String? _comment;
  String? get comment => _$this._comment;
  set comment(String? comment) => _$this._comment = comment;

  TeacherRatingUpsertRequestBuilder() {
    TeacherRatingUpsertRequest._defaults(this);
  }

  TeacherRatingUpsertRequestBuilder get _$this {
    final $v = _$v;
    if ($v != null) {
      _rating = $v.rating;
      _comment = $v.comment;
      _$v = null;
    }
    return this;
  }

  @override
  void replace(TeacherRatingUpsertRequest other) {
    _$v = other as _$TeacherRatingUpsertRequest;
  }

  @override
  void update(void Function(TeacherRatingUpsertRequestBuilder)? updates) {
    if (updates != null) updates(this);
  }

  @override
  TeacherRatingUpsertRequest build() => _build();

  _$TeacherRatingUpsertRequest _build() {
    final _$result = _$v ??
        _$TeacherRatingUpsertRequest._(
          rating: BuiltValueNullFieldError.checkNotNull(
              rating, r'TeacherRatingUpsertRequest', 'rating'),
          comment: comment,
        );
    replace(_$result);
    return _$result;
  }
}

// ignore_for_file: deprecated_member_use_from_same_package,type=lint
