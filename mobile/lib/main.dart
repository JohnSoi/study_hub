/// Точка входа мобильного приложения StudyHub.
import 'package:flutter/material.dart';

/// Запускает мобильное приложение StudyHub.
void main() {
  runApp(const StudyHubApp());
}

/// Корневой виджет мобильного приложения StudyHub.
class StudyHubApp extends StatelessWidget {
  /// Создаёт корневой виджет приложения.
  const StudyHubApp({super.key});

  @override
  Widget build(BuildContext context) {
    return MaterialApp(
      title: 'StudyHub',
      theme: ThemeData(
        colorScheme: ColorScheme.fromSeed(seedColor: const Color(0xFF2563EB)),
        useMaterial3: true,
      ),
      home: const Scaffold(
        body: Center(
          child: Text('StudyHub'),
        ),
      ),
    );
  }
}
