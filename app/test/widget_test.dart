// Uygulama kabuğunun açılış testi.
//
// `flutter create` şablonunun sayaç testi bu projede geçersizdi
// (MyApp/material_ui yok); yerine gerçek giriş widget'ı denenir.

import 'package:flutter/material.dart';
import 'package:flutter_test/flutter_test.dart';

import 'package:ilikehistory/main.dart';

void main() {
  testWidgets('Uygulama açılır ve başlığı gösterir', (WidgetTester tester) async {
    await tester.pumpWidget(const ILikeHistoryApp());
    await tester.pump();

    expect(find.text('I Like History'), findsOneWidget);
    expect(find.text('Geçtiğin her yerin bir hikâyesi var'), findsOneWidget);
  });

  testWidgets('Alt sekmeler görünür', (WidgetTester tester) async {
    await tester.pumpWidget(const ILikeHistoryApp());
    await tester.pump();

    expect(find.byType(NavigationBar), findsOneWidget);
  });
}
