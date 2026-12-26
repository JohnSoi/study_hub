// GENERATED CODE - DO NOT MODIFY BY HAND

part of 'student_analytics_response.dart';

// **************************************************************************
// BuiltValueGenerator
// **************************************************************************

class _$StudentAnalyticsResponse extends StudentAnalyticsResponse {
  @override
  final String studentId;
  @override
  final AnalyticsPeriodInfo period;
  @override
  final AttendanceStats attendance;
  @override
  final SubmissionStats submissions;
  @override
  final QuizStats quizzes;
  @override
  final StudentRatingStats ratings;
  @override
  final BuiltList<SubscriptionResponse> subscriptions;
  @override
  final int activeSubscriptionsCount;
  @override
  final int lessonsRemainingTotal;
  @override
  final BuiltList<StudentEnrollmentItem> groupHistory;
  @override
  final int transfersCount;

  factory _$StudentAnalyticsResponse(
          [void Function(StudentAnalyticsResponseBuilder)? updates]) =>
      (StudentAnalyticsResponseBuilder()..update(updates))._build();

  _$StudentAnalyticsResponse._(
      {required this.studentId,
      required this.period,
      required this.attendance,
      required this.submissions,
      required this.quizzes,
      required this.ratings,
      required this.subscriptions,
      required this.activeSubscriptionsCount,
      required this.lessonsRemainingTotal,
      required this.groupHistory,
      required this.transfersCount})
      : super._();
  @override
  StudentAnalyticsResponse rebuild(
          void Function(StudentAnalyticsResponseBuilder) updates) =>
      (toBuilder()..update(updates)).build();

  @override
  StudentAnalyticsResponseBuilder toBuilder() =>
      StudentAnalyticsResponseBuilder()..replace(this);

  @override
  bool operator ==(Object other) {
    if (identical(other, this)) return true;
    return other is StudentAnalyticsResponse &&
        studentId == other.studentId &&
        period == other.period &&
        attendance == other.attendance &&
        submissions == other.submissions &&
        quizzes == other.quizzes &&
        ratings == other.ratings &&
        subscriptions == other.subscriptions &&
        activeSubscriptionsCount == other.activeSubscriptionsCount &&
        lessonsRemainingTotal == other.lessonsRemainingTotal &&
        groupHistory == other.groupHistory &&
        transfersCount == other.transfersCount;
  }

  @override
  int get hashCode {
    var _$hash = 0;
    _$hash = $jc(_$hash, studentId.hashCode);
    _$hash = $jc(_$hash, period.hashCode);
    _$hash = $jc(_$hash, attendance.hashCode);
    _$hash = $jc(_$hash, submissions.hashCode);
    _$hash = $jc(_$hash, quizzes.hashCode);
    _$hash = $jc(_$hash, ratings.hashCode);
    _$hash = $jc(_$hash, subscriptions.hashCode);
    _$hash = $jc(_$hash, activeSubscriptionsCount.hashCode);
    _$hash = $jc(_$hash, lessonsRemainingTotal.hashCode);
    _$hash = $jc(_$hash, groupHistory.hashCode);
    _$hash = $jc(_$hash, transfersCount.hashCode);
    _$hash = $jf(_$hash);
    return _$hash;
  }

  @override
  String toString() {
    return (newBuiltValueToStringHelper(r'StudentAnalyticsResponse')
          ..add('studentId', studentId)
          ..add('period', period)
          ..add('attendance', attendance)
          ..add('submissions', submissions)
          ..add('quizzes', quizzes)
          ..add('ratings', ratings)
          ..add('subscriptions', subscriptions)
          ..add('activeSubscriptionsCount', activeSubscriptionsCount)
          ..add('lessonsRemainingTotal', lessonsRemainingTotal)
          ..add('groupHistory', groupHistory)
          ..add('transfersCount', transfersCount))
        .toString();
  }
}

class StudentAnalyticsResponseBuilder
    implements
        Builder<StudentAnalyticsResponse, StudentAnalyticsResponseBuilder> {
  _$StudentAnalyticsResponse? _$v;

  String? _studentId;
  String? get studentId => _$this._studentId;
  set studentId(String? studentId) => _$this._studentId = studentId;

  AnalyticsPeriodInfoBuilder? _period;
  AnalyticsPeriodInfoBuilder get period =>
      _$this._period ??= AnalyticsPeriodInfoBuilder();
  set period(AnalyticsPeriodInfoBuilder? period) => _$this._period = period;

  AttendanceStatsBuilder? _attendance;
  AttendanceStatsBuilder get attendance =>
      _$this._attendance ??= AttendanceStatsBuilder();
  set attendance(AttendanceStatsBuilder? attendance) =>
      _$this._attendance = attendance;

  SubmissionStatsBuilder? _submissions;
  SubmissionStatsBuilder get submissions =>
      _$this._submissions ??= SubmissionStatsBuilder();
  set submissions(SubmissionStatsBuilder? submissions) =>
      _$this._submissions = submissions;

  QuizStatsBuilder? _quizzes;
  QuizStatsBuilder get quizzes => _$this._quizzes ??= QuizStatsBuilder();
  set quizzes(QuizStatsBuilder? quizzes) => _$this._quizzes = quizzes;

  StudentRatingStatsBuilder? _ratings;
  StudentRatingStatsBuilder get ratings =>
      _$this._ratings ??= StudentRatingStatsBuilder();
  set ratings(StudentRatingStatsBuilder? ratings) => _$this._ratings = ratings;

  ListBuilder<SubscriptionResponse>? _subscriptions;
  ListBuilder<SubscriptionResponse> get subscriptions =>
      _$this._subscriptions ??= ListBuilder<SubscriptionResponse>();
  set subscriptions(ListBuilder<SubscriptionResponse>? subscriptions) =>
      _$this._subscriptions = subscriptions;

  int? _activeSubscriptionsCount;
  int? get activeSubscriptionsCount => _$this._activeSubscriptionsCount;
  set activeSubscriptionsCount(int? activeSubscriptionsCount) =>
      _$this._activeSubscriptionsCount = activeSubscriptionsCount;

  int? _lessonsRemainingTotal;
  int? get lessonsRemainingTotal => _$this._lessonsRemainingTotal;
  set lessonsRemainingTotal(int? lessonsRemainingTotal) =>
      _$this._lessonsRemainingTotal = lessonsRemainingTotal;

  ListBuilder<StudentEnrollmentItem>? _groupHistory;
  ListBuilder<StudentEnrollmentItem> get groupHistory =>
      _$this._groupHistory ??= ListBuilder<StudentEnrollmentItem>();
  set groupHistory(ListBuilder<StudentEnrollmentItem>? groupHistory) =>
      _$this._groupHistory = groupHistory;

  int? _transfersCount;
  int? get transfersCount => _$this._transfersCount;
  set transfersCount(int? transfersCount) =>
      _$this._transfersCount = transfersCount;

  StudentAnalyticsResponseBuilder() {
    StudentAnalyticsResponse._defaults(this);
  }

  StudentAnalyticsResponseBuilder get _$this {
    final $v = _$v;
    if ($v != null) {
      _studentId = $v.studentId;
      _period = $v.period.toBuilder();
      _attendance = $v.attendance.toBuilder();
      _submissions = $v.submissions.toBuilder();
      _quizzes = $v.quizzes.toBuilder();
      _ratings = $v.ratings.toBuilder();
      _subscriptions = $v.subscriptions.toBuilder();
      _activeSubscriptionsCount = $v.activeSubscriptionsCount;
      _lessonsRemainingTotal = $v.lessonsRemainingTotal;
      _groupHistory = $v.groupHistory.toBuilder();
      _transfersCount = $v.transfersCount;
      _$v = null;
    }
    return this;
  }

  @override
  void replace(StudentAnalyticsResponse other) {
    _$v = other as _$StudentAnalyticsResponse;
  }

  @override
  void update(void Function(StudentAnalyticsResponseBuilder)? updates) {
    if (updates != null) updates(this);
  }

  @override
  StudentAnalyticsResponse build() => _build();

  _$StudentAnalyticsResponse _build() {
    _$StudentAnalyticsResponse _$result;
    try {
      _$result = _$v ??
          _$StudentAnalyticsResponse._(
            studentId: BuiltValueNullFieldError.checkNotNull(
                studentId, r'StudentAnalyticsResponse', 'studentId'),
            period: period.build(),
            attendance: attendance.build(),
            submissions: submissions.build(),
            quizzes: quizzes.build(),
            ratings: ratings.build(),
            subscriptions: subscriptions.build(),
            activeSubscriptionsCount: BuiltValueNullFieldError.checkNotNull(
                activeSubscriptionsCount,
                r'StudentAnalyticsResponse',
                'activeSubscriptionsCount'),
            lessonsRemainingTotal: BuiltValueNullFieldError.checkNotNull(
                lessonsRemainingTotal,
                r'StudentAnalyticsResponse',
                'lessonsRemainingTotal'),
            groupHistory: groupHistory.build(),
            transfersCount: BuiltValueNullFieldError.checkNotNull(
                transfersCount, r'StudentAnalyticsResponse', 'transfersCount'),
          );
    } catch (_) {
      late String _$failedField;
      try {
        _$failedField = 'period';
        period.build();
        _$failedField = 'attendance';
        attendance.build();
        _$failedField = 'submissions';
        submissions.build();
        _$failedField = 'quizzes';
        quizzes.build();
        _$failedField = 'ratings';
        ratings.build();
        _$failedField = 'subscriptions';
        subscriptions.build();

        _$failedField = 'groupHistory';
        groupHistory.build();
      } catch (e) {
        throw BuiltValueNestedFieldError(
            r'StudentAnalyticsResponse', _$failedField, e.toString());
      }
      rethrow;
    }
    replace(_$result);
    return _$result;
  }
}

// ignore_for_file: deprecated_member_use_from_same_package,type=lint
