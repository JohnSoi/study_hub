/// Экран финансов: абонементы, счета и журнал списаний.
library;

import 'package:material_ui/material_ui.dart';
import 'package:studyhub_api/studyhub_api.dart' as generated;

import '../../app/app_scope.dart';
import '../../core/api/app_models.dart';
import '../../core/ui/async_content.dart';
import '../../core/ui/formatters.dart';
import '../../core/ui/model_labels.dart';
import '../../l10n/app_localizations.dart';
import '../settings/settings_action_button.dart';

/// Показывает финансы студента или выбранного подопечного родителя.
class FinancePage extends StatefulWidget {
  /// Создаёт экран финансов.
  const FinancePage({super.key});

  @override
  State<FinancePage> createState() => _FinancePageState();
}

class _FinancePageState extends State<FinancePage> {
  bool _started = false;
  bool _loading = true;
  Object? _error;
  List<generated.GuardianLinkResponse> _activeWards =
      <generated.GuardianLinkResponse>[];
  String? _selectedStudentId;
  List<generated.SubscriptionResponse> _subscriptions =
      <generated.SubscriptionResponse>[];
  List<generated.InvoiceResponse> _invoices = <generated.InvoiceResponse>[];
  List<generated.LedgerEntryResponse> _ledger =
      <generated.LedgerEntryResponse>[];

  @override
  void didChangeDependencies() {
    super.didChangeDependencies();

    if (!_started) {
      _started = true;
      _initialize();
    }
  }

  String get _role => StudyHubScope.of(context).session.user?.role ?? '';

  Future<void> _initialize() async {
    final StudyHubScope scope = StudyHubScope.of(context);
    final AppUser? user = scope.session.user;

    if (user == null) {
      setState(() => _loading = false);
      return;
    }

    if (_role != 'parent') {
      _selectedStudentId = user.id;
      await _loadFinance();
      return;
    }

    setState(() {
      _loading = true;
      _error = null;
    });

    try {
      final List<generated.GuardianLinkResponse> links =
          await scope.services.guardians.getLinks();

      if (!mounted) {
        return;
      }

      final List<generated.GuardianLinkResponse> active = links
          .where((generated.GuardianLinkResponse link) =>
              guardianLinkStatusWire(link.status) == 'active')
          .toList();
      setState(() {
        _activeWards = active;
        _selectedStudentId = active.isEmpty ? null : active.first.studentId;
      });

      if (active.isEmpty) {
        setState(() => _loading = false);
        return;
      }

      await _loadFinance();
    } catch (error) {
      if (mounted) {
        setState(() {
          _error = error;
          _loading = false;
        });
      }
    }
  }

  Future<void> _loadFinance() async {
    final StudyHubScope scope = StudyHubScope.of(context);
    final String? studentId = _selectedStudentId;

    if (studentId == null) {
      return;
    }

    setState(() {
      _loading = true;
      _error = null;
    });

    try {
      final List<generated.SubscriptionResponse> subscriptionsFuture =
          await scope.services.billing.getStudentSubscriptions(studentId);
      final List<generated.LedgerEntryResponse> ledgerFuture =
          await scope.services.billing.getStudentLedger(studentId);
      final List<generated.InvoiceResponse> invoicesFuture =
          await scope.services.billing.getInvoices(studentId: studentId);

      if (!mounted) {
        return;
      }

      setState(() {
        _subscriptions = subscriptionsFuture;
        _ledger = ledgerFuture;
        _invoices = invoicesFuture;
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

  Future<void> _selectWard(String? studentId) async {
    if (studentId == null || studentId == _selectedStudentId) {
      return;
    }

    setState(() {
      _selectedStudentId = studentId;
    });
    await _loadFinance();
  }

  Widget _subscriptionsSection(
      BuildContext context, AppLocalizations l10n, String locale) {
    final ColorScheme colors = Theme.of(context).colorScheme;

    if (_subscriptions.isEmpty) {
      return const SizedBox.shrink();
    }

    return Column(
      crossAxisAlignment: CrossAxisAlignment.stretch,
      children: [
        Text(
          l10n.financeSubscriptions,
          style: Theme.of(context)
              .textTheme
              .titleMedium
              ?.copyWith(fontWeight: FontWeight.w700),
        ),
        const SizedBox(height: 8),
        ..._subscriptions.map(
          (generated.SubscriptionResponse subscription) => Card(
            elevation: 0,
            color: colors.surfaceContainerLow,
            margin: const EdgeInsets.only(bottom: 8),
            child: Padding(
              padding: const EdgeInsets.all(14),
              child: Column(
                crossAxisAlignment: CrossAxisAlignment.start,
                children: [
                  Row(
                    children: [
                      Expanded(
                        child: Text(
                          l10n.financeSubscriptionRemaining(
                              '${subscription.lessonsRemaining}'),
                          style: const TextStyle(fontWeight: FontWeight.w600),
                        ),
                      ),
                      Chip(
                        label: Text(
                          localizeSubscriptionStatus(l10n,
                              subscriptionStatusWire(subscription.status)),
                        ),
                      ),
                    ],
                  ),
                  const SizedBox(height: 4),
                  Text(
                    l10n.financeSubscriptionUsed('${subscription.lessonsUsed}',
                        '${subscription.lessonsTotal}'),
                  ),
                  if (subscription.validUntil != null)
                    Text(l10n.financeSubscriptionValidUntil(
                        formatDate(subscription.validUntil!, locale))),
                ],
              ),
            ),
          ),
        ),
        const SizedBox(height: 8),
      ],
    );
  }

  Widget _invoicesSection(
      BuildContext context, AppLocalizations l10n, String locale) {
    final ColorScheme colors = Theme.of(context).colorScheme;

    if (_invoices.isEmpty) {
      return const SizedBox.shrink();
    }

    return Column(
      crossAxisAlignment: CrossAxisAlignment.stretch,
      children: [
        Text(
          l10n.financeInvoices,
          style: Theme.of(context)
              .textTheme
              .titleMedium
              ?.copyWith(fontWeight: FontWeight.w700),
        ),
        const SizedBox(height: 8),
        ..._invoices.map(
          (generated.InvoiceResponse invoice) => Card(
            elevation: 0,
            color: colors.surfaceContainerLow,
            margin: const EdgeInsets.only(bottom: 8),
            child: Padding(
              padding: const EdgeInsets.all(14),
              child: Column(
                crossAxisAlignment: CrossAxisAlignment.start,
                children: [
                  Row(
                    children: [
                      Expanded(
                        child: Text(
                          formatMoney(
                              invoice.amountMinor, invoice.currency, locale),
                          style: Theme.of(context)
                              .textTheme
                              .titleMedium
                              ?.copyWith(fontWeight: FontWeight.w700),
                        ),
                      ),
                      Chip(
                          label: Text(localizeInvoiceStatus(
                              l10n, invoiceStatusWire(invoice.status)))),
                    ],
                  ),
                  if (invoice.paidAmountMinor > 0)
                    Text(
                      l10n.financeInvoicePaidPart(
                        formatMoney(
                            invoice.paidAmountMinor, invoice.currency, locale),
                      ),
                    ),
                  const SizedBox(height: 4),
                  Text(l10n
                      .financeInvoiceDue(formatDate(invoice.dueAt, locale))),
                  Text(l10n.financeInvoiceIssued(
                      formatDate(invoice.issuedAt, locale))),
                ],
              ),
            ),
          ),
        ),
        const SizedBox(height: 8),
      ],
    );
  }

  Widget _ledgerSection(
      BuildContext context, AppLocalizations l10n, String locale) {
    final ColorScheme colors = Theme.of(context).colorScheme;

    if (_ledger.isEmpty) {
      return const SizedBox.shrink();
    }

    return Column(
      crossAxisAlignment: CrossAxisAlignment.stretch,
      children: [
        Text(
          l10n.financeLedger,
          style: Theme.of(context)
              .textTheme
              .titleMedium
              ?.copyWith(fontWeight: FontWeight.w700),
        ),
        const SizedBox(height: 8),
        Card(
          elevation: 0,
          color: colors.surfaceContainerLow,
          child: Column(
            children: _ledger
                .map(
                  (generated.LedgerEntryResponse entry) => ListTile(
                    dense: true,
                    leading: const Icon(Icons.receipt_long_outlined),
                    title: Text(
                        localizeLedgerType(l10n, ledgerTypeWire(entry.type))),
                    subtitle: Text(formatDateTime(entry.createdAt, locale)),
                    trailing: Text(
                      '${entry.lessonsDelta > 0 ? '+' : ''}${entry.lessonsDelta}',
                      style: const TextStyle(fontWeight: FontWeight.w600),
                    ),
                  ),
                )
                .toList(),
          ),
        ),
      ],
    );
  }

  Widget _financeContent(BuildContext context, AppLocalizations l10n) {
    final StudyHubScope scope = StudyHubScope.of(context);
    final String locale = scope.settings.localeCode;

    if (_subscriptions.isEmpty && _invoices.isEmpty && _ledger.isEmpty) {
      return Padding(
        padding: const EdgeInsets.symmetric(vertical: 32),
        child: Text(
          l10n.financeEmpty,
          textAlign: TextAlign.center,
          style: Theme.of(context).textTheme.bodyMedium?.copyWith(
                color: Theme.of(context).colorScheme.onSurfaceVariant,
              ),
        ),
      );
    }

    return Column(
      crossAxisAlignment: CrossAxisAlignment.stretch,
      children: [
        _subscriptionsSection(context, l10n, locale),
        _invoicesSection(context, l10n, locale),
        _ledgerSection(context, l10n, locale),
      ],
    );
  }

  @override
  Widget build(BuildContext context) {
    final AppLocalizations l10n = AppLocalizations.of(context);
    final StudyHubScope scope = StudyHubScope.of(context);

    return Scaffold(
      appBar: AppBar(
        title: Text(l10n.financeTitle),
        actions: [
          SettingsActionButton(settings: scope.settings),
          IconButton(
            key: const Key('finance-refresh'),
            onPressed: _loading ? null : _loadFinance,
            icon: const Icon(Icons.refresh),
            tooltip: l10n.commonRefresh,
          ),
        ],
      ),
      body: SafeArea(
        child: RefreshIndicator(
          onRefresh: _loadFinance,
          child: ListView(
            physics: const AlwaysScrollableScrollPhysics(),
            padding: const EdgeInsets.all(16),
            children: [
              if (_role == 'parent' && _activeWards.isNotEmpty)
                Padding(
                  padding: const EdgeInsets.only(bottom: 12),
                  child: DropdownButton<String>(
                    key: const Key('finance-ward-selector'),
                    value: _selectedStudentId,
                    isExpanded: true,
                    items: _activeWards
                        .map(
                          (generated.GuardianLinkResponse link) =>
                              DropdownMenuItem<String>(
                            value: link.studentId,
                            child: Text(
                                '${l10n.financeWard}: ${link.studentFullName}'),
                          ),
                        )
                        .toList(),
                    onChanged: _selectWard,
                  ),
                ),
              if (_loading &&
                  _subscriptions.isEmpty &&
                  _invoices.isEmpty &&
                  _ledger.isEmpty)
                const Padding(
                  padding: EdgeInsets.symmetric(vertical: 40),
                  child: Center(child: CircularProgressIndicator()),
                )
              else if (_error != null)
                AsyncContent<List<generated.SubscriptionResponse>>(
                  loading: false,
                  error: _error,
                  value: const <generated.SubscriptionResponse>[],
                  onRetry: _role == 'parent' ? _initialize : _loadFinance,
                  builder: (BuildContext context,
                          List<generated.SubscriptionResponse> value) =>
                      const SizedBox.shrink(),
                )
              else if (_role == 'parent' && _activeWards.isEmpty)
                Padding(
                  padding: const EdgeInsets.symmetric(vertical: 32),
                  child: Text(l10n.financeNoWards, textAlign: TextAlign.center),
                )
              else
                _financeContent(context, l10n),
            ],
          ),
        ),
      ),
    );
  }
}
