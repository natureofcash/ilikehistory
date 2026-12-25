import 'package:flutter/material.dart';

import 'ekranlar/ana_ekran.dart';
import 'tema.dart';

void main() {
  runApp(const ILikeHistoryApp());
}

class ILikeHistoryApp extends StatelessWidget {
  const ILikeHistoryApp({super.key});

  @override
  Widget build(BuildContext context) {
    return MaterialApp(
      title: 'I Like History',
      debugShowCheckedModeBanner: false,
      theme: mvTema(),
      home: const AnaEkran(),
    );
  }
}
