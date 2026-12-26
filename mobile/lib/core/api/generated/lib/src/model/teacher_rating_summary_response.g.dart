// GENERATED CODE - DO NOT MODIFY BY HAND

part of 'teacher_rating_summary_response.dart';

// **************************************************************************
// BuiltValueGenerator
// **************************************************************************

class _$TeacherRatingSummaryResponse extends TeacherRatingSummaryResponse {
  @override
  final String teacherId;
  @override
  final int ratingsCount;
  @override
  final num? averageRating;
  @override
  final num? publicAverageRating;
  @override
  final bool enoughRatings;
  @override
  final int minRatingsCount;
  @override
  final BuiltList<String> approvedComments;
  @override
  final BuiltList<TeacherRatingResponse> ratings;

  factory _$TeacherRatingSummaryResponse(
          [void Function(TeacherRatingSummaryResponseBuilder)? updates]) =>
      (TeacherRatingSummaryResponseBuilder()..update(updates))._build();

  _$TeacherRatingSummaryResponse._(
      {required this.teacherId,
      required this.ratingsCount,
      this.averageRating,
      this.publicAverageRating,
      required this.enoughRatings,
      required this.minRatingsCount,
      required this.approvedComments,
      required this.ratings})
      : super._();
  @override
  TeacherRatingSummaryResponse rebuild(
          void Function(TeacherRatingSummaryResponseBuilder) updates) =>
      (toBuilder()..update(updates)).build();

  @override
  TeacherRatingSummaryResponseBuilder toBuilder() =>
      TeacherRatingSummaryResponseBuilder()..replace(this);

  @override
  bool operator ==(Object other) {
    if (identical(other, this)) return true;
    return other is TeacherRatingSummaryResponse &&
        teacherId == other.teacherId &&
        ratingsCount == other.ratingsCount &&
        averageRating == other.averageRating &&
        publicAverageRating == other.publicAverageRating &&
        enoughRatings == other.enoughRatings &&
        minRatingsCount == other.minRatingsCount &&
        approvedComments == other.approvedComments &&
        ratings == other.ratings;
  }

  @override
  int get hashCode {
    var _$hash = 0;
    _$hash = $jc(_$hash, teacherId.hashCode);
    _$hash = $jc(_$hash, ratingsCount.hashCode);
    _$hash = $jc(_$hash, averageRating.hashCode);
    _$hash = $jc(_$hash, publicAverageRating.hashCode);
    _$hash = $jc(_$hash, enoughRatings.hashCode);
    _$hash = $jc(_$hash, minRatingsCount.hashCode);
    _$hash = $jc(_$hash, approvedComments.hashCode);
    _$hash = $jc(_$hash, ratings.hashCode);
    _$hash = $jf(_$hash);
    return _$hash;
  }

  @override
  String toString() {
    return (newBuiltValueToStringHelper(r'TeacherRatingSummaryResponse')
          ..add('teacherId', teacherId)
          ..add('ratingsCount', ratingsCount)
          ..add('averageRating', averageRating)
          ..add('publicAverageRating', publicAverageRating)
          ..add('enoughRatings', enoughRatings)
          ..add('minRatingsCount', minRatingsCount)
          ..add('approvedComments', approvedComments)
          ..add('ratings', ratings))
        .toString();
  }
}

class TeacherRatingSummaryResponseBuilder
    implements
        Builder<TeacherRatingSummaryResponse,
            TeacherRatingSummaryResponseBuilder> {
  _$TeacherRatingSummaryResponse? _$v;

  String? _teacherId;
  String? get teacherId => _$this._teacherId;
  set teacherId(String? teacherId) => _$this._teacherId = teacherId;

  int? _ratingsCount;
  int? get ratingsCount => _$this._ratingsCount;
  set ratingsCount(int? ratingsCount) => _$this._ratingsCount = ratingsCount;

  num? _averageRating;
  num? get averageRating => _$this._averageRating;
  set averageRating(num? averageRating) =>
      _$this._averageRating = averageRating;

  num? _publicAverageRating;
  num? get publicAverageRating => _$this._publicAverageRating;
  set publicAverageRating(num? publicAverageRating) =>
      _$this._publicAverageRating = publicAverageRating;

  bool? _enoughRatings;
  bool? get enoughRatings => _$this._enoughRatings;
  set enoughRatings(bool? enoughRatings) =>
      _$this._enoughRatings = enoughRatings;

  int? _minRatingsCount;
  int? get minRatingsCount => _$this._minRatingsCount;
  set minRatingsCount(int? minRatingsCount) =>
      _$this._minRatingsCount = minRatingsCount;

  ListBuilder<String>? _approvedComments;
  ListBuilder<String> get approvedComments =>
      _$this._approvedComments ??= ListBuilder<String>();
  set approvedComments(ListBuilder<String>? approvedComments) =>
      _$this._approvedComments = approvedComments;

  ListBuilder<TeacherRatingResponse>? _ratings;
  ListBuilder<TeacherRatingResponse> get ratings =>
      _$this._ratings ??= ListBuilder<TeacherRatingResponse>();
  set ratings(ListBuilder<TeacherRatingResponse>? ratings) =>
      _$this._ratings = ratings;

  TeacherRatingSummaryResponseBuilder() {
    TeacherRatingSummaryResponse._defaults(this);
  }

  TeacherRatingSummaryResponseBuilder get _$this {
    final $v = _$v;
    if ($v != null) {
      _teacherId = $v.teacherId;
      _ratingsCount = $v.ratingsCount;
      _averageRating = $v.averageRating;
      _publicAverageRating = $v.publicAverageRating;
      _enoughRatings = $v.enoughRatings;
      _minRatingsCount = $v.minRatingsCount;
      _approvedComments = $v.approvedComments.toBuilder();
      _ratings = $v.ratings.toBuilder();
      _$v = null;
    }
    return this;
  }

  @override
  void replace(TeacherRatingSummaryResponse other) {
    _$v = other as _$TeacherRatingSummaryResponse;
  }

  @override
  void update(void Function(TeacherRatingSummaryResponseBuilder)? updates) {
    if (updates != null) updates(this);
  }

  @override
  TeacherRatingSummaryResponse build() => _build();

  _$TeacherRatingSummaryResponse _build() {
    _$TeacherRatingSummaryResponse _$result;
    try {
      _$result = _$v ??
          _$TeacherRatingSummaryResponse._(
            teacherId: BuiltValueNullFieldError.checkNotNull(
                teacherId, r'TeacherRatingSummaryResponse', 'teacherId'),
            ratingsCount: BuiltValueNullFieldError.checkNotNull(
                ratingsCount, r'TeacherRatingSummaryResponse', 'ratingsCount'),
            averageRating: averageRating,
            publicAverageRating: publicAverageRating,
            enoughRatings: BuiltValueNullFieldError.checkNotNull(enoughRatings,
                r'TeacherRatingSummaryResponse', 'enoughRatings'),
            minRatingsCount: BuiltValueNullFieldError.checkNotNull(
                minRatingsCount,
                r'TeacherRatingSummaryResponse',
                'minRatingsCount'),
            approvedComments: approvedComments.build(),
            ratings: ratings.build(),
          );
    } catch (_) {
      late String _$failedField;
      try {
        _$failedField = 'approvedComments';
        approvedComments.build();
        _$failedField = 'ratings';
        ratings.build();
      } catch (e) {
        throw BuiltValueNestedFieldError(
            r'TeacherRatingSummaryResponse', _$failedField, e.toString());
      }
      rethrow;
    }
    replace(_$result);
    return _$result;
  }
}

// ignore_for_file: deprecated_member_use_from_same_package,type=lint
