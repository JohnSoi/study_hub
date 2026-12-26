/// Универсальные виджеты состояний загрузки, ошибок и офлайн-кэша.
library;

import 'package:material_ui/material_ui.dart';

import '../../l10n/app_localizations.dart';
import '../api/api_error_messages.dart';

/// Отображает загрузку, ошибку с повтором, пустое состояние или содержимое.
class AsyncContent<T> extends StatelessWidget {
  /// Создаёт виджет асинхронного содержимого.
  const AsyncContent({
    super.key,
    required this.loading,
    required this.error,
    required this.value,
    required this.onRetry,
    required this.builder,
    this.fromCache = false,
    this.emptyMessage,
    this.isEmpty,
  });

  /// Признак активной загрузки.
  final bool loading;

  /// Ошибка загрузки или `null`.
  final Object? error;

  /// Загруженное значение или `null`.
  final T? value;

  /// Колбэк повтора загрузки.
  final VoidCallback onRetry;

  /// Построитель содержимого при наличии данных.
  final Widget Function(BuildContext context, T value) builder;

  /// Признак показа баннера офлайн-кэша.
  final bool fromCache;

  /// Сообщение пустого состояния или `null`.
  final String? emptyMessage;

  /// Дополнительный предикат пустоты значения.
  final bool Function(T value)? isEmpty;

  @override
  Widget build(BuildContext context) {
    final AppLocalizations l10n = AppLocalizations.of(context);

    if (loading) {
      return Padding(
        padding: const EdgeInsets.symmetric(vertical: 40),
        child: Center(
          child: Column(
            mainAxisSize: MainAxisSize.min,
            children: [
              const CircularProgressIndicator(),
              const SizedBox(height: 12),
              Text(l10n.loading, style: Theme.of(context).textTheme.bodyMedium),
            ],
          ),
        ),
      );
    }

    if (error != null) {
      return _ErrorState(
          message: localizeApiError(l10n, error!), onRetry: onRetry);
    }

    if (value == null) {
      return const SizedBox.shrink();
    }

    final T resolved = value as T;

    if (emptyMessage != null && (isEmpty?.call(resolved) ?? false)) {
      return Column(
        crossAxisAlignment: CrossAxisAlignment.stretch,
        children: [
          if (fromCache) _OfflineBanner(l10n: l10n),
          Padding(
            padding: const EdgeInsets.symmetric(vertical: 28),
            child: Text(
              emptyMessage!,
              textAlign: TextAlign.center,
              style: Theme.of(context).textTheme.bodyMedium?.copyWith(
                    color: Theme.of(context).colorScheme.onSurfaceVariant,
                  ),
            ),
          ),
        ],
      );
    }

    return Column(
      crossAxisAlignment: CrossAxisAlignment.stretch,
      children: [
        if (fromCache) _OfflineBanner(l10n: l10n),
        builder(context, resolved),
      ],
    );
  }
}

/// Баннер о том, что показаны сохранённые офлайн-данные.
class OfflineBanner extends StatelessWidget {
  /// Создаёт баннер офлайн-режима.
  const OfflineBanner({super.key});

  @override
  Widget build(BuildContext context) {
    return _OfflineBanner(l10n: AppLocalizations.of(context));
  }
}

class _OfflineBanner extends StatelessWidget {
  const _OfflineBanner({required this.l10n});

  final AppLocalizations l10n;

  @override
  Widget build(BuildContext context) {
    final ColorScheme colors = Theme.of(context).colorScheme;

    return Container(
      key: const Key('offline-banner'),
      margin: const EdgeInsets.only(bottom: 12),
      padding: const EdgeInsets.symmetric(horizontal: 12, vertical: 10),
      decoration: BoxDecoration(
        color: colors.tertiaryContainer,
        borderRadius: BorderRadius.circular(12),
      ),
      child: Row(
        children: [
          Icon(Icons.cloud_off_outlined,
              size: 18, color: colors.onTertiaryContainer),
          const SizedBox(width: 8),
          Expanded(
            child: Text(
              l10n.offlineCacheNotice,
              style: TextStyle(color: colors.onTertiaryContainer),
            ),
          ),
        ],
      ),
    );
  }
}

class _ErrorState extends StatelessWidget {
  const _ErrorState({required this.message, required this.onRetry});

  final String message;
  final VoidCallback onRetry;

  @override
  Widget build(BuildContext context) {
    final ColorScheme colors = Theme.of(context).colorScheme;

    return Container(
      key: const Key('error-state'),
      padding: const EdgeInsets.all(16),
      decoration: BoxDecoration(
        color: colors.errorContainer,
        borderRadius: BorderRadius.circular(16),
      ),
      child: Column(
        children: [
          Icon(Icons.error_outline, color: colors.onErrorContainer),
          const SizedBox(height: 8),
          Text(
            message,
            textAlign: TextAlign.center,
            style: TextStyle(color: colors.onErrorContainer),
          ),
          const SizedBox(height: 12),
          OutlinedButton.icon(
            onPressed: onRetry,
            icon: const Icon(Icons.refresh),
            label: Text(AppLocalizations.of(context).retry),
          ),
        ],
      ),
    );
  }
}

/// Показывает необязательное сообщение об ошибке действия.
class InlineMessage extends StatelessWidget {
  /// Создаёт сообщение об ошибке.
  const InlineMessage({
    super.key,
    required this.message,
    this.isError = true,
  });

  /// Текст сообщения.
  final String message;

  /// Признак ошибки (`true`) или успеха (`false`).
  final bool isError;

  @override
  Widget build(BuildContext context) {
    final ColorScheme colors = Theme.of(context).colorScheme;
    final Color background =
        isError ? colors.errorContainer : colors.primaryContainer;
    final Color foreground =
        isError ? colors.onErrorContainer : colors.onPrimaryContainer;

    return Container(
      padding: const EdgeInsets.symmetric(horizontal: 12, vertical: 10),
      decoration: BoxDecoration(
        color: background,
        borderRadius: BorderRadius.circular(12),
      ),
      child: Text(message, style: TextStyle(color: foreground)),
    );
  }
}

/// Показывает необязательную ошибку действия в виде локализованного баннера.
class ActionErrorBanner extends StatelessWidget {
  /// Создаёт баннер ошибки действия.
  const ActionErrorBanner({super.key, required this.error});

  /// Ошибка действия или `null`.
  final Object? error;

  @override
  Widget build(BuildContext context) {
    if (error == null) {
      return const SizedBox.shrink();
    }

    return Padding(
      padding: const EdgeInsets.only(bottom: 12),
      child: InlineMessage(
        key: const Key('action-error'),
        message: localizeApiError(AppLocalizations.of(context), error!),
      ),
    );
  }
}
