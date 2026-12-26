/// Экран входа в мобильное приложение StudyHub.
library;

import 'package:go_router/go_router.dart';
import 'package:material_ui/material_ui.dart';

import '../../core/api/api_error_messages.dart';
import '../../core/session/auth_session.dart';
import '../../core/settings/app_settings.dart';
import '../../l10n/app_localizations.dart';
import 'auth_scaffold.dart';
import 'auth_validators.dart';

/// Экран входа по email и паролю с обработкой ошибок и истечения сессии.
class LoginPage extends StatefulWidget {
  /// Создаёт экран входа.
  const LoginPage({
    super.key,
    required this.session,
    required this.settings,
  });

  /// Контроллер сессии.
  final AuthSession session;

  /// Настройки интерфейса.
  final AppSettings settings;

  @override
  State<LoginPage> createState() => _LoginPageState();
}

class _LoginPageState extends State<LoginPage> {
  final GlobalKey<FormState> _formKey = GlobalKey<FormState>();
  final TextEditingController _emailController = TextEditingController();
  final TextEditingController _passwordController = TextEditingController();

  bool _submitting = false;
  bool _obscurePassword = true;
  Object? _error;

  @override
  void dispose() {
    _emailController.dispose();
    _passwordController.dispose();
    super.dispose();
  }

  Future<void> _submit() async {
    if (_submitting || !(_formKey.currentState?.validate() ?? false)) {
      return;
    }

    setState(() {
      _submitting = true;
      _error = null;
    });

    try {
      await widget.session.login(
        email: _emailController.text,
        password: _passwordController.text,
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
          _submitting = false;
        });
      }
    }
  }

  void _openRegister() {
    if (_submitting) {
      return;
    }

    context.go('/register');
  }

  @override
  Widget build(BuildContext context) {
    final ColorScheme colors = Theme.of(context).colorScheme;
    final TextTheme textTheme = Theme.of(context).textTheme;

    return AuthScaffold(
      settings: widget.settings,
      child: ListenableBuilder(
        listenable: widget.session,
        builder: (BuildContext context, Widget? child) {
          final AppLocalizations l10n = AppLocalizations.of(context);
          final String? errorText =
              _error == null ? null : localizeApiError(l10n, _error!);

          return Card(
            elevation: 0,
            color: colors.surfaceContainerLow,
            child: Padding(
              padding: const EdgeInsets.all(24),
              child: Form(
                key: _formKey,
                child: Column(
                  crossAxisAlignment: CrossAxisAlignment.stretch,
                  children: [
                    Icon(Icons.school_outlined,
                        size: 48, color: colors.primary),
                    const SizedBox(height: 16),
                    Text(
                      l10n.loginTitle,
                      style: textTheme.headlineSmall
                          ?.copyWith(fontWeight: FontWeight.w700),
                      textAlign: TextAlign.center,
                    ),
                    const SizedBox(height: 8),
                    Text(
                      l10n.loginSubtitle,
                      style: textTheme.bodyMedium
                          ?.copyWith(color: colors.onSurfaceVariant),
                      textAlign: TextAlign.center,
                    ),
                    const SizedBox(height: 24),
                    if (widget.session.sessionExpired) ...[
                      _BannerMessage(
                        key: const Key('session-expired-banner'),
                        message: l10n.sessionExpired,
                        background: colors.errorContainer,
                        foreground: colors.onErrorContainer,
                      ),
                      const SizedBox(height: 12),
                    ],
                    if (errorText != null) ...[
                      _BannerMessage(
                        key: const Key('login-error'),
                        message: errorText,
                        background: colors.errorContainer,
                        foreground: colors.onErrorContainer,
                      ),
                      const SizedBox(height: 12),
                    ],
                    TextFormField(
                      key: const Key('login-email'),
                      controller: _emailController,
                      enabled: !_submitting,
                      keyboardType: TextInputType.emailAddress,
                      textInputAction: TextInputAction.next,
                      autofillHints: const [AutofillHints.email],
                      decoration: InputDecoration(
                        labelText: l10n.emailLabel,
                        hintText: l10n.emailHint,
                        prefixIcon: const Icon(Icons.alternate_email),
                        border: const OutlineInputBorder(),
                      ),
                      validator: (String? value) =>
                          validateEmailField(value, l10n),
                    ),
                    const SizedBox(height: 16),
                    TextFormField(
                      key: const Key('login-password'),
                      controller: _passwordController,
                      enabled: !_submitting,
                      obscureText: _obscurePassword,
                      textInputAction: TextInputAction.done,
                      autofillHints: const [AutofillHints.password],
                      onFieldSubmitted: (_) => _submit(),
                      decoration: InputDecoration(
                        labelText: l10n.passwordLabel,
                        hintText: l10n.passwordHint,
                        prefixIcon: const Icon(Icons.lock_outline),
                        border: const OutlineInputBorder(),
                        suffixIcon: IconButton(
                          key: const Key('login-password-toggle'),
                          tooltip: _obscurePassword
                              ? l10n.showPassword
                              : l10n.hidePassword,
                          icon: Icon(_obscurePassword
                              ? Icons.visibility_outlined
                              : Icons.visibility_off_outlined),
                          onPressed: () {
                            setState(() {
                              _obscurePassword = !_obscurePassword;
                            });
                          },
                        ),
                      ),
                      validator: (String? value) =>
                          validatePasswordField(value, l10n),
                    ),
                    const SizedBox(height: 24),
                    SizedBox(
                      height: 48,
                      child: FilledButton.icon(
                        key: const Key('login-submit'),
                        onPressed: _submitting ? null : _submit,
                        icon: _submitting
                            ? const SizedBox(
                                width: 18,
                                height: 18,
                                child:
                                    CircularProgressIndicator(strokeWidth: 2),
                              )
                            : const Icon(Icons.login),
                        label: Text(
                            _submitting ? l10n.loggingIn : l10n.loginButton),
                      ),
                    ),
                    const SizedBox(height: 12),
                    Wrap(
                      alignment: WrapAlignment.center,
                      crossAxisAlignment: WrapCrossAlignment.center,
                      children: [
                        Text(
                          l10n.registerLinkPrompt,
                          style: textTheme.bodyMedium,
                        ),
                        TextButton(
                          key: const Key('login-register-link'),
                          onPressed: _submitting ? null : _openRegister,
                          child: Text(l10n.registerLink),
                        ),
                      ],
                    ),
                  ],
                ),
              ),
            ),
          );
        },
      ),
    );
  }
}

class _BannerMessage extends StatelessWidget {
  const _BannerMessage({
    super.key,
    required this.message,
    required this.background,
    required this.foreground,
  });

  final String message;
  final Color background;
  final Color foreground;

  @override
  Widget build(BuildContext context) {
    return Container(
      padding: const EdgeInsets.symmetric(horizontal: 12, vertical: 10),
      decoration: BoxDecoration(
        color: background,
        borderRadius: BorderRadius.circular(12),
      ),
      child: Text(
        message,
        style: TextStyle(color: foreground),
      ),
    );
  }
}
