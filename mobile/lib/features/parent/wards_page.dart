/// Экран подопечных и семейных связей родителя/студента.
library;

import 'package:material_ui/material_ui.dart';
import 'package:studyhub_api/studyhub_api.dart' as generated;

import '../../app/app_scope.dart';
import '../../core/api/api_error.dart';
import '../../core/ui/async_content.dart';
import '../../core/ui/formatters.dart';
import '../../core/ui/model_labels.dart';
import '../../l10n/app_localizations.dart';
import '../settings/settings_action_button.dart';

/// Показывает связи с подопечными и позволяет создавать, подтверждать и отзывать их.
class WardsPage extends StatefulWidget {
  /// Создаёт экран подопечных.
  const WardsPage({super.key});

  @override
  State<WardsPage> createState() => _WardsPageState();
}

class _WardsPageState extends State<WardsPage> {
  final TextEditingController _emailController = TextEditingController();

  bool _started = false;
  bool _loading = true;
  bool _submitting = false;
  Object? _error;
  Object? _actionError;
  String? _success;
  String _relation = 'parent';
  List<generated.GuardianLinkResponse> _links =
      <generated.GuardianLinkResponse>[];
  String? _busyLinkId;

  @override
  void didChangeDependencies() {
    super.didChangeDependencies();

    if (!_started) {
      _started = true;
      _load();
    }
  }

  @override
  void dispose() {
    _emailController.dispose();
    super.dispose();
  }

  String get _role => StudyHubScope.of(context).session.user?.role ?? '';

  Future<void> _load() async {
    final StudyHubScope scope = StudyHubScope.of(context);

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

      setState(() {
        _links = links;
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

  Future<void> _create() async {
    final AppLocalizations l10n = AppLocalizations.of(context);
    final StudyHubScope scope = StudyHubScope.of(context);
    final String email = _emailController.text.trim();

    if (email.isEmpty) {
      setState(() {
        _actionError = const ApiException(code: 'validation_error');
        _success = null;
      });
      return;
    }

    setState(() {
      _submitting = true;
      _actionError = null;
      _success = null;
    });

    try {
      await scope.services.guardians
          .createLink(studentEmail: email, relation: _relation);

      if (!mounted) {
        return;
      }

      _emailController.clear();
      setState(() {
        _success = l10n.wardsRequestSent;
      });
      await _load();
    } catch (error) {
      if (mounted) {
        setState(() {
          _actionError = error;
        });
      }
    } finally {
      if (mounted) {
        setState(() {
          _submitting = false;
        });
      }
    }
  }

  Future<void> _confirm(generated.GuardianLinkResponse link) async {
    final AppLocalizations l10n = AppLocalizations.of(context);
    final StudyHubScope scope = StudyHubScope.of(context);

    setState(() {
      _busyLinkId = link.id;
      _actionError = null;
      _success = null;
    });

    try {
      await scope.services.guardians.confirmLink(link.id);

      if (!mounted) {
        return;
      }

      setState(() {
        _success = l10n.wardsConfirmedSuccess;
      });
      await _load();
    } catch (error) {
      if (mounted) {
        setState(() {
          _actionError = error;
        });
      }
    } finally {
      if (mounted) {
        setState(() {
          _busyLinkId = null;
        });
      }
    }
  }

  Future<void> _revoke(generated.GuardianLinkResponse link) async {
    final AppLocalizations l10n = AppLocalizations.of(context);
    final StudyHubScope scope = StudyHubScope.of(context);

    setState(() {
      _busyLinkId = link.id;
      _actionError = null;
      _success = null;
    });

    try {
      await scope.services.guardians.revokeLink(link.id);

      if (!mounted) {
        return;
      }

      setState(() {
        _success = l10n.wardsRevokedSuccess;
      });
      await _load();
    } catch (error) {
      if (mounted) {
        setState(() {
          _actionError = error;
        });
      }
    } finally {
      if (mounted) {
        setState(() {
          _busyLinkId = null;
        });
      }
    }
  }

  Widget _linkCard(BuildContext context, AppLocalizations l10n,
      generated.GuardianLinkResponse link) {
    final ColorScheme colors = Theme.of(context).colorScheme;
    final String status = guardianLinkStatusWire(link.status);
    final String locale = StudyHubScope.of(context).settings.localeCode;
    final String title = _role == 'student'
        ? '${link.guardianFullName} — ${link.relation}'
        : '${link.studentFullName} (${link.studentId.substring(0, 8)}…)';
    final bool busy = _busyLinkId == link.id;

    return Card(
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
                    title,
                    style: const TextStyle(fontWeight: FontWeight.w600),
                  ),
                ),
                Chip(label: Text(localizeGuardianLinkStatus(l10n, status))),
              ],
            ),
            if (link.confirmedAt != null)
              Padding(
                padding: const EdgeInsets.only(top: 4),
                child: Text(l10n.wardsConfirmedAt(
                    formatDateTime(link.confirmedAt!, locale))),
              ),
            const SizedBox(height: 8),
            Wrap(
              spacing: 8,
              runSpacing: 8,
              children: [
                if (status == 'pending' && _role == 'student')
                  FilledButton(
                    key: Key('wards-confirm-${link.id}'),
                    onPressed: busy || _busyLinkId != null
                        ? null
                        : () => _confirm(link),
                    child: Text(l10n.wardsConfirm),
                  ),
                if (status != 'revoked')
                  OutlinedButton(
                    key: Key('wards-revoke-${link.id}'),
                    onPressed: busy || _busyLinkId != null
                        ? null
                        : () => _revoke(link),
                    child: Text(l10n.wardsRevoke),
                  ),
              ],
            ),
          ],
        ),
      ),
    );
  }

  @override
  Widget build(BuildContext context) {
    final AppLocalizations l10n = AppLocalizations.of(context);
    final StudyHubScope scope = StudyHubScope.of(context);
    final String title =
        _role == 'student' ? l10n.wardsTitleStudent : l10n.wardsTitle;

    return Scaffold(
      appBar: AppBar(
        title: Text(title),
        actions: [
          SettingsActionButton(settings: scope.settings),
          IconButton(
            key: const Key('wards-refresh'),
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
            if (_role == 'parent') ...[
              Card(
                elevation: 0,
                color: Theme.of(context).colorScheme.surfaceContainerLow,
                child: Padding(
                  padding: const EdgeInsets.all(16),
                  child: Column(
                    crossAxisAlignment: CrossAxisAlignment.stretch,
                    children: [
                      Text(
                        l10n.wardsAddTitle,
                        style: Theme.of(context)
                            .textTheme
                            .titleMedium
                            ?.copyWith(fontWeight: FontWeight.w700),
                      ),
                      const SizedBox(height: 10),
                      TextField(
                        key: const Key('wards-email'),
                        controller: _emailController,
                        keyboardType: TextInputType.emailAddress,
                        decoration: InputDecoration(
                          labelText: l10n.wardsEmail,
                          border: const OutlineInputBorder(),
                        ),
                      ),
                      const SizedBox(height: 10),
                      DropdownButton<String>(
                        key: const Key('wards-relation'),
                        value: _relation,
                        isExpanded: true,
                        items: <DropdownMenuItem<String>>[
                          DropdownMenuItem<String>(
                            value: 'parent',
                            child: Text(
                                '${l10n.wardsRelation}: ${l10n.wardsRelationParent}'),
                          ),
                          DropdownMenuItem<String>(
                            value: 'guardian',
                            child: Text(
                                '${l10n.wardsRelation}: ${l10n.wardsRelationGuardian}'),
                          ),
                        ],
                        onChanged: (String? value) {
                          if (value != null) {
                            setState(() => _relation = value);
                          }
                        },
                      ),
                      const SizedBox(height: 10),
                      FilledButton.icon(
                        key: const Key('wards-add'),
                        onPressed: _submitting ? null : _create,
                        icon: _submitting
                            ? const SizedBox(
                                width: 16,
                                height: 16,
                                child:
                                    CircularProgressIndicator(strokeWidth: 2),
                              )
                            : const Icon(Icons.person_add_alt_1_outlined),
                        label: Text(l10n.wardsAdd),
                      ),
                    ],
                  ),
                ),
              ),
              const SizedBox(height: 12),
            ],
            ActionErrorBanner(error: _actionError),
            if (_success != null)
              Padding(
                padding: const EdgeInsets.only(bottom: 12),
                child: InlineMessage(
                  key: const Key('wards-success'),
                  message: _success!,
                  isError: false,
                ),
              ),
            if (_loading && _links.isEmpty)
              const Padding(
                padding: EdgeInsets.symmetric(vertical: 40),
                child: Center(child: CircularProgressIndicator()),
              )
            else if (_error != null)
              AsyncContent<List<generated.GuardianLinkResponse>>(
                loading: false,
                error: _error,
                value: const <generated.GuardianLinkResponse>[],
                onRetry: _load,
                builder: (BuildContext context,
                        List<generated.GuardianLinkResponse> value) =>
                    const SizedBox.shrink(),
              )
            else if (_links.isEmpty)
              Padding(
                padding: const EdgeInsets.symmetric(vertical: 28),
                child: Text(
                  l10n.wardsEmpty,
                  textAlign: TextAlign.center,
                  style: Theme.of(context).textTheme.bodyMedium?.copyWith(
                        color: Theme.of(context).colorScheme.onSurfaceVariant,
                      ),
                ),
              )
            else
              ..._links.map((generated.GuardianLinkResponse link) =>
                  _linkCard(context, l10n, link)),
          ],
        ),
      ),
    );
  }
}
