import 'package:flutter/material.dart';

/// Uygulama teması: koyu lacivert zemin, altın vurgu, yüksek okunabilirlik.
/// Renkler tek yerde; ekranlar sabit hex yazmaz.
const Color mvLacivert = Color(0xFF16233C);
const Color mvLacivertAcik = Color(0xFF1F3050);
const Color mvAltin = Color(0xFFC9A227);
const Color mvKrem = Color(0xFFF6F1E4);
const Color mvMetin = Color(0xFFE8E4DA);
const Color mvMetinSoluk = Color(0xFF9AA6B8);

ThemeData mvTema() {
  final taban = ThemeData.dark(useMaterial3: true);
  return taban.copyWith(
    scaffoldBackgroundColor: mvLacivert,
    colorScheme: taban.colorScheme.copyWith(
      primary: mvAltin,
      secondary: mvAltin,
      surface: mvLacivertAcik,
    ),
    appBarTheme: const AppBarTheme(
      backgroundColor: mvLacivert,
      foregroundColor: mvKrem,
      elevation: 0,
      centerTitle: false,
    ),
    textTheme: taban.textTheme.apply(
      bodyColor: mvMetin,
      displayColor: mvKrem,
    ),
    listTileTheme: const ListTileThemeData(
      iconColor: mvAltin,
      textColor: mvMetin,
    ),
    dividerTheme: const DividerThemeData(color: Color(0xFF2A3A58), thickness: 1),
  );
}

/// Sürümden bağımsız kart: Flutter'ın `cardTheme` tipi sürümler arasında
/// değiştiği için (CardTheme / CardThemeData) tema yerine bu bileşen kullanılır.
class MvKart extends StatelessWidget {
  const MvKart({super.key, required this.child});
  final Widget child;

  @override
  Widget build(BuildContext context) {
    return Card(
      color: mvLacivertAcik,
      elevation: 0,
      margin: EdgeInsets.zero,
      shape: RoundedRectangleBorder(borderRadius: BorderRadius.circular(14)),
      child: child,
    );
  }
}
