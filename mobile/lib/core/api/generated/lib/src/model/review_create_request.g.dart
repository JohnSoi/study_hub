// GENERATED CODE - DO NOT MODIFY BY HAND

part of 'review_create_request.dart';

// **************************************************************************
// BuiltValueGenerator
// **************************************************************************

class _$ReviewCreateRequest extends ReviewCreateRequest {
  @override
  final int rating;
  @override
  final String text;

  factory _$ReviewCreateRequest(
          [void Function(ReviewCreateRequestBuilder)? updates]) =>
      (ReviewCreateRequestBuilder()..update(updates))._build();

  _$ReviewCreateRequest._({required this.rating, required this.text})
      : super._();
  @override
  ReviewCreateRequest rebuild(
          void Function(ReviewCreateRequestBuilder) updates) =>
      (toBuilder()..update(updates)).build();

  @override
  ReviewCreateRequestBuilder toBuilder() =>
      ReviewCreateRequestBuilder()..replace(this);

  @override
  bool operator ==(Object other) {
    if (identical(other, this)) return true;
    return other is ReviewCreateRequest &&
        rating == other.rating &&
        text == other.text;
  }

  @override
  int get hashCode {
    var _$hash = 0;
    _$hash = $jc(_$hash, rating.hashCode);
    _$hash = $jc(_$hash, text.hashCode);
    _$hash = $jf(_$hash);
    return _$hash;
  }

  @override
  String toString() {
    return (newBuiltValueToStringHelper(r'ReviewCreateRequest')
          ..add('rating', rating)
          ..add('text', text))
        .toString();
  }
}

class ReviewCreateRequestBuilder
    implements Builder<ReviewCreateRequest, ReviewCreateRequestBuilder> {
  _$ReviewCreateRequest? _$v;

  int? _rating;
  int? get rating => _$this._rating;
  set rating(int? rating) => _$this._rating = rating;

  String? _text;
  String? get text => _$this._text;
  set text(String? text) => _$this._text = text;

  ReviewCreateRequestBuilder() {
    ReviewCreateRequest._defaults(this);
  }

  ReviewCreateRequestBuilder get _$this {
    final $v = _$v;
    if ($v != null) {
      _rating = $v.rating;
      _text = $v.text;
      _$v = null;
    }
    return this;
  }

  @override
  void replace(ReviewCreateRequest other) {
    _$v = other as _$ReviewCreateRequest;
  }

  @override
  void update(void Function(ReviewCreateRequestBuilder)? updates) {
    if (updates != null) updates(this);
  }

  @override
  ReviewCreateRequest build() => _build();

  _$ReviewCreateRequest _build() {
    final _$result = _$v ??
        _$ReviewCreateRequest._(
          rating: BuiltValueNullFieldError.checkNotNull(
              rating, r'ReviewCreateRequest', 'rating'),
          text: BuiltValueNullFieldError.checkNotNull(
              text, r'ReviewCreateRequest', 'text'),
        );
    replace(_$result);
    return _$result;
  }
}

// ignore_for_file: deprecated_member_use_from_same_package,type=lint
