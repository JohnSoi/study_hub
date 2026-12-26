/// Экран преподавателя: агрегированная аналитика за период.
library;

import 'package:material_ui/material_ui.dart';
import 'package:studyhub_api/studyhub_api.dart' as generated;

import '../../app/app_scope.dart';
import '../../core/api/app_models.dart';
import '../../core/api/date_utils.dart';
import '../../core/ui/async_content.dart';
import '../../core/ui/formatters.dart';
import '../../l10n/app_localizations.dart';
import '../settings/settings_action_button.dart';

/// Показывает нагрузку, посещаемость, рейтинг и начисления преподавателя.
class TeacherAnalyticsPage extends StatefulWidget {
  /// Создаёт экран аналитики преподавателя.
  const TeacherAnalyticsPage({super.key});

  @override
  State<TeacherAnalyticsPage> createState() => _TeacherAnalyticsPageState();
}

class _TeacherAnalyticsPageState extends State<TeacherAnalyticsPage> {
  bool _started = false;
  bool _loading = true;
  Object? _error;
  late DateTime _fromDate;
  late DateTime _toDate;
  CachedResult<generated.TeacherAnalyticsResponse>? _report;

  @override
  void initState() {
    super.initState();
    final DateTime now = DateTime.now();
    _toDate = now;
    _fromDate = now.subtract(const Duration(days: 30));
  }

  @override
  void didChangeDependencies() {
    super.didChangeDependencies();

    if (!_started) {
      _started = true;
      _load();
    }
  }

  Future<void> _load() async {
    final StudyHubScope scope = StudyHubScope.of(context);
    final String? teacherId = scope.session.user?.id;

    if (teacherId == null) {
      setState(() {
        _loading = false;
      });
      return;
    }

    setState(() {
      _loading = true;
      _error = null;
    });

    try {
      final CachedResult<generated.TeacherAnalyticsResponse> result =
          await scope.services.analytics.getTeacherAnalytics(
        teacherId: teacherId,
        from: toApiDate(_fromDate),
        to: toApiDate(_toDate),
      );

      if (!mounted) {
        return;
      }

      setState(() {
        _report = result;
        _loading = false;
      });
    } catch (error) {
      if (mounted) {
        setState(() {
          _error = error;
          _loading = false;
        });
      }
    }
  }

  Future<void> _pickDate({required bool isFrom}) async {
    final DateTime? picked = await showDatePicker(
      context: context,
      initialDate: isFrom ? _fromDate : _toDate,
      firstDate: DateTime(2020),
      lastDate: DateTime(2100),
    );

    if (picked == null || !mounted) {
      return;
    }

    setState(() {
      if (isFrom) {
        _fromDate = picked;
      } else {
        _toDate = picked;
      }
    });
    await _load();
  }

  Widget _metricCard(BuildContext context, String label, String value,
      {String? subtitle}) {
    final ColorScheme colors = Theme.of(context).colorScheme;

    return Card(
      elevation: 0,
      color: colors.surfaceContainerLow,
      child: Padding(
        padding: const EdgeInsets.all(16),
        child: Column(
          crossAxisAlignment: CrossAxisAlignment.start,
          children: [
            Text(
              label,
              style: Theme.of(context)
                  .textTheme
                  .labelMedium
                  ?.copyWith(color: colors.onSurfaceVariant),
            ),
            const SizedBox(height: 6),
            Text(
              value,
              style: Theme.of(context)
                  .textTheme
                  .titleLarge
                  ?.copyWith(fontWeight: FontWeight.w700),
            ),
            if (subtitle != null) ...[
              const SizedBox(height: 4),
              Text(subtitle, style: Theme.of(context).textTheme.bodySmall),
            ],
          ],
        ),
      ),
    );
  }

  Widget _reportView(BuildContext context, AppLocalizations l10n,
      generated.TeacherAnalyticsResponse report) {
    final String locale = StudyHubScope.of(context).settings.localeCode;
    final String attendanceRate =
        report.attendance.attendanceRatePercent == null
            ? '—'
            : '${report.attendance.attendanceRatePercent}%';
    final String rating = report.ratingAverage == null
        ? '—'
        : formatAverage(report.ratingAverage, locale);
    final List<String> accruals = report.accrualsByCurrency
        .map((generated.TeacherAccrualSummary item) =>
            formatMoney(item.amountMinor, item.currency, locale))
        .toList();

    return Column(
      crossAxisAlignment: CrossAxisAlignment.stretch,
      children: [
        _metricCard(
          context,
          l10n.teacherAnalyticsLessons,
          '${report.lessonsHeld} / ${report.lessonsTotal}',
        ),
        _metricCard(
          context,
          l10n.teacherAnalyticsHours,
          formatAverage(report.teachingHours, locale),
        ),
        _metricCard(
          context,
          l10n.teacherAnalyticsGroups,
          '${report.activeGroupsTotal}',
        ),
        _metricCard(
          context,
          l10n.teacherAnalyticsAttendance,
          attendanceRate,
        ),
        _metricCard(
          context,
          l10n.teacherAnalyticsRating,
          rating,
          subtitle: l10n.teacherAnalyticsRatingsCount('${report.ratingsCount}'),
        ),
        _metricCard(
          context,
          l10n.teacherAnalyticsAccruals,
          accruals.isEmpty ? l10n.teacherAnalyticsNoData : accruals.join('\n'),
        ),
      ],
    );
  }

  @override
  Widget build(BuildContext context) {
    final AppLocalizations l10n = AppLocalizations.of(context);
    final StudyHubScope scope = StudyHubScope.of(context);
    final CachedResult<generated.TeacherAnalyticsResponse>? report = _report;

    return Scaffold(
      appBar: AppBar(
        title: Text(l10n.teacherAnalyticsTitle),
        actions: [
          SettingsActionButton(settings: scope.settings),
          IconButton(
            key: const Key('teacher-analytics-refresh'),
            onPressed: _loading ? null : _load,
            icon: const Icon(Icons.refresh),
            tooltip: l10n.commonRefresh,
          ),
        ],
      ),
      body: SafeArea(
        child: ListView(
          padding: const EdgeInsets.all(16),
          children: [
            Wrap(
              spacing: 8,
              runSpacing: 8,
              children: [
                OutlinedButton.icon(
                  onPressed: () => _pickDate(isFrom: true),
                  icon: const Icon(Icons.event_outlined),
                  label: Text(
                      '${l10n.commonFrom}: ${formatDate(_fromDate, scope.settings.localeCode)}'),
                ),
                OutlinedButton.icon(
                  onPressed: () => _pickDate(isFrom: false),
                  icon: const Icon(Icons.event_available_outlined),
                  label: Text(
                      '${l10n.commonTo}: ${formatDate(_toDate, scope.settings.localeCode)}'),
                ),
              ],
            ),
            const SizedBox(height: 12),
            if (report?.fromCache == true) const OfflineBanner(),
            if (_loading)
              const Padding(
                padding: EdgeInsets.symmetric(vertical: 40),
                child: Center(child: CircularProgressIndicator()),
              )
            else if (_error != null)
              AsyncContent<List<generated.TeacherAnalyticsResponse>>(
                loading: false,
                error: _error,
                value: const <generated.TeacherAnalyticsResponse>[],
                onRetry: _load,
                builder: (BuildContext context,
                        List<generated.TeacherAnalyticsResponse> value) =>
                    const SizedBox.shrink(),
              )
            else if (report == null)
              Padding(
                padding: const EdgeInsets.symmetric(vertical: 32),
                child: Text(l10n.teacherAnalyticsNoData,
                    textAlign: TextAlign.center),
              )
            else
              _reportView(context, l10n, report.data),
          ],
        ),
      ),
    );
  }
}
