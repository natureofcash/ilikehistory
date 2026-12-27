import 'package:flutter/material.dart';

import 'ekranlar/ana_ekran.dart';
import 'tema.dart';

Future<void> main() async {
  WidgetsFlutterBinding.ensureInitialized();
  await mvTemaModuYukle();
  runApp(const ILikeHistoryApp());
}

class ILikeHistoryApp extends StatelessWidget {
  const ILikeHistoryApp({super.key});

  @override
  Widget build(BuildContext context) {
    // Tema modu değişince MaterialApp yeniden kurulur; ekranlar
    // `context.r` okuduğu için renkler kendiliğinden döner.
    return ValueListenableBuilder<ThemeMode>(
      valueListenable: mvTemaModu,
      builder: (context, mod, _) => MaterialApp(
        title: 'I Like History',
        debugShowCheckedModeBanner: false,
        theme: mvTema(),
        darkTheme: mvTema(koyu: true),
        themeMode: mod,
        home: const AnaEkran(),
      ),
    );
  }
}
