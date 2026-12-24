/// Базовый smoke-тест мобильного приложения StudyHub.
import 'package:flutter_test/flutter_test.dart';
import 'package:studyhub_mobile/main.dart';

/// Проверяет отображение названия приложения.
void main() {
  testWidgets('отображает название StudyHub', (WidgetTester tester) async {
    await tester.pumpWidget(const StudyHubApp());
    expect(find.text('StudyHub'), findsOneWidget);
  });
}
