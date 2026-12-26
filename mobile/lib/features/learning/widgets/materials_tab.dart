/// Вкладка учебных материалов группы.
library;

import 'package:material_ui/material_ui.dart';
import 'package:studyhub_api/studyhub_api.dart' as generated;

import '../../../app/app_scope.dart';
import '../../../core/api/api_error_messages.dart';
import '../../../core/files/file_saver.dart';
import '../../../core/ui/async_content.dart';
import '../../../core/ui/link_launcher.dart';
import '../../../core/ui/model_labels.dart';
import '../../../l10n/app_localizations.dart';

/// Показывает текстовые, ссылочные и файловые материалы с загрузкой файлов.
class MaterialsTab extends StatefulWidget {
  /// Создаёт вкладку материалов.
  const MaterialsTab({super.key, required this.materials});

  /// Материалы выбранной группы.
  final List<generated.MaterialResponse> materials;

  @override
  State<MaterialsTab> createState() => _MaterialsTabState();
}

class _MaterialsTabState extends State<MaterialsTab> {
  Object? _error;
  String? _downloadingId;

  Future<void> _openLink(String url) async {
    final bool opened = await openExternalUrl(url);

    if (!opened && mounted) {
      setState(() {
        _error = const _LinkOpenFailure();
      });
    }
  }

  Future<void> _download(generated.MaterialResponse material) async {
    final AppLocalizations l10n = AppLocalizations.of(context);
    final StudyHubScope scope = StudyHubScope.of(context);

    setState(() {
      _downloadingId = material.id;
      _error = null;
    });

    try {
      final List<int> bytes =
          await scope.services.learning.downloadMaterial(material.id);
      final String filename = material.originalFilename ?? material.title;
      final String savedPath =
          await saveDownloadedFile(filename: filename, bytes: bytes);

      if (!mounted) {
        return;
      }

      ScaffoldMessenger.of(context).showSnackBar(
        SnackBar(content: Text(l10n.commonDownloaded(savedPath))),
      );
    } catch (error) {
      if (mounted) {
        setState(() {
          _error = error;
        });
      }
    } finally {
      if (mounted) {
        setState(() {
          _downloadingId = null;
        });
      }
    }
  }

  String _errorMessage(AppLocalizations l10n, Object error) {
    if (error is _LinkOpenFailure) {
      return l10n.scheduleLinkOpenError;
    }

    return localizeApiError(l10n, error);
  }

  @override
  Widget build(BuildContext context) {
    final AppLocalizations l10n = AppLocalizations.of(context);
    final ColorScheme colors = Theme.of(context).colorScheme;

    if (widget.materials.isEmpty) {
      return Padding(
        padding: const EdgeInsets.all(24),
        child: Text(
          l10n.learningNoMaterials,
          style: Theme.of(context)
              .textTheme
              .bodyMedium
              ?.copyWith(color: colors.onSurfaceVariant),
        ),
      );
    }

    return ListView(
      padding: const EdgeInsets.all(16),
      children: [
        if (_error != null)
          Padding(
            padding: const EdgeInsets.only(bottom: 12),
            child: InlineMessage(
              key: const Key('materials-error'),
              message: _errorMessage(l10n, _error!),
            ),
          ),
        ...widget.materials.map((generated.MaterialResponse material) {
          final String type = materialTypeWire(material.type);

          return Card(
            elevation: 0,
            color: colors.surfaceContainerLow,
            margin: const EdgeInsets.only(bottom: 10),
            child: Padding(
              padding: const EdgeInsets.all(16),
              child: Column(
                crossAxisAlignment: CrossAxisAlignment.start,
                children: [
                  Row(
                    crossAxisAlignment: CrossAxisAlignment.start,
                    children: [
                      Expanded(
                        child: Text(
                          material.title,
                          style: Theme.of(context)
                              .textTheme
                              .titleMedium
                              ?.copyWith(fontWeight: FontWeight.w700),
                        ),
                      ),
                      const SizedBox(width: 8),
                      Chip(
                        label: Text(localizeMaterialType(l10n, type)),
                        visualDensity: VisualDensity.compact,
                      ),
                    ],
                  ),
                  if (type == 'text' &&
                      material.content != null &&
                      material.content!.isNotEmpty) ...[
                    const SizedBox(height: 8),
                    Text(material.content!),
                  ],
                  if (type == 'link' &&
                      material.content != null &&
                      material.content!.isNotEmpty) ...[
                    const SizedBox(height: 8),
                    SelectableText(material.content!),
                    const SizedBox(height: 8),
                    OutlinedButton.icon(
                      onPressed: () => _openLink(material.content!),
                      icon: const Icon(Icons.open_in_new, size: 18),
                      label: Text(l10n.learningOpenLink),
                    ),
                  ],
                  if (type == 'file') ...[
                    if (material.originalFilename != null) ...[
                      const SizedBox(height: 6),
                      Text(
                        material.originalFilename!,
                        style: Theme.of(context)
                            .textTheme
                            .bodySmall
                            ?.copyWith(color: colors.onSurfaceVariant),
                      ),
                    ],
                    const SizedBox(height: 8),
                    FilledButton.tonalIcon(
                      key: Key('material-download-${material.id}'),
                      onPressed: _downloadingId == null
                          ? () => _download(material)
                          : null,
                      icon: _downloadingId == material.id
                          ? const SizedBox(
                              width: 16,
                              height: 16,
                              child: CircularProgressIndicator(strokeWidth: 2),
                            )
                          : const Icon(Icons.download_outlined),
                      label: Text(l10n.learningDownloadFile),
                    ),
                  ],
                ],
              ),
            ),
          );
        }),
      ],
    );
  }
}

class _LinkOpenFailure implements Exception {
  const _LinkOpenFailure();
}
