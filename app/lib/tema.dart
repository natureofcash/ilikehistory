import 'package:flutter/material.dart';

/// Uygulama teması — Alternatif 2 görsel kimliği (modern keşif dergisi).
///
/// Palet `docs/tasarim-kimligi-20261227.md` içinde ölçümüyle birlikte durur.
/// Kural: vurgu renkleri (kehribar, sis mavisi) **metin rengi olarak
/// kullanılmaz** — açık zeminde WCAG AA'yı geçmiyor. Metin vurgusu için
/// `mvYosun` (5,58:1) ve `mvKiremit` (4,89:1) var.
const Color mvOrman = Color(0xFF1B3A34); // üst çubuk, birincil düğme, başlık
const Color mvKagit = Color(0xFFF7F2E8); // sayfa zemini
const Color mvYuzey = Color(0xFFFFFDF8); // kart yüzeyi
const Color mvMurekkep = Color(0xFF2B3330); // ana metin
const Color mvMetinSoluk = Color(0xFF55635C); // ikincil metin, 5,66:1
const Color mvKehribar = Color(0xFFE3A23B); // tek ana vurgu: dolgu, ikon, işaret
const Color mvYosun = Color(0xFF2F6B5A); // bağlantı ve metin vurgusu
const Color mvKiremit = Color(0xFFA5522F); // dönem etiketi, uyarı metni
const Color mvSis = Color(0xFF7596A0); // yalnız harita suyu / dekoratif
const Color mvCizgi = Color(0xFFE0D8C8); // ayırıcı ve kenarlık
const Color mvKagitSoluk = Color(0xFFCFC9BA); // koyu zemin üstünde ikincil metin

/// Eski adlar korunuyor: ekranlar bu adları kullanıyor, tek yerde eşleniyor.
/// Yeni kod yukarıdaki adları kullanmalı.
const Color mvLacivert = mvOrman;
const Color mvLacivertAcik = mvYuzey;
const Color mvAltin = mvKehribar;
const Color mvKrem = mvKagit;
const Color mvMetin = mvMurekkep;

/// Başlık fontu (Lora) — hikâye ve ekran başlıkları.
const String mvBaslikFont = 'Lora';

/// Gövde ve arayüz fontu (Inter).
const String mvGovdeFont = 'Inter';

/// Logo fontu (Cormorant Garamond) — yalnız 28 px ve üstünde.
const String mvLogoFont = 'CormorantGaramond';

ThemeData mvTema() {
  final taban = ThemeData.light(useMaterial3: true);
  final metin = taban.textTheme.apply(
    fontFamily: mvGovdeFont,
    bodyColor: mvMurekkep,
    displayColor: mvOrman,
  );
  return taban.copyWith(
    scaffoldBackgroundColor: mvKagit,
    colorScheme: taban.colorScheme.copyWith(
      primary: mvOrman,
      onPrimary: mvKagit,
      secondary: mvKehribar,
      onSecondary: mvMurekkep,
      surface: mvYuzey,
      onSurface: mvMurekkep,
      error: mvKiremit,
      onError: mvKagit,
      outline: mvCizgi,
    ),
    appBarTheme: const AppBarTheme(
      backgroundColor: mvOrman,
      foregroundColor: mvKagit,
      elevation: 0,
      centerTitle: false,
      titleTextStyle: TextStyle(
        fontFamily: mvBaslikFont,
        fontSize: 18,
        fontWeight: FontWeight.w600,
        color: mvKagit,
      ),
    ),
    textTheme: metin.copyWith(
      // Başlıklar Lora; gövde Inter olarak kalır.
      titleLarge: metin.titleLarge?.copyWith(
          fontFamily: mvBaslikFont, fontWeight: FontWeight.w600),
      titleMedium: metin.titleMedium?.copyWith(
          fontFamily: mvBaslikFont, fontWeight: FontWeight.w600),
      headlineSmall: metin.headlineSmall?.copyWith(
          fontFamily: mvBaslikFont, fontWeight: FontWeight.w600),
    ),
    listTileTheme: const ListTileThemeData(
      iconColor: mvYosun,
      textColor: mvMurekkep,
    ),
    dividerTheme: const DividerThemeData(color: mvCizgi, thickness: 1),
    sliderTheme: taban.sliderTheme.copyWith(
      activeTrackColor: mvOrman,
      thumbColor: mvOrman,
      inactiveTrackColor: mvCizgi,
    ),
    chipTheme: taban.chipTheme.copyWith(
      backgroundColor: mvYuzey,
      selectedColor: mvKehribar,
      side: const BorderSide(color: mvCizgi),
      labelStyle: const TextStyle(
          fontFamily: mvGovdeFont, fontSize: 12, color: mvMurekkep),
      secondaryLabelStyle: const TextStyle(
          fontFamily: mvGovdeFont,
          fontSize: 12,
          fontWeight: FontWeight.w600,
          color: mvMurekkep),
      checkmarkColor: mvMurekkep,
    ),
    navigationBarTheme: NavigationBarThemeData(
      backgroundColor: mvYuzey,
      indicatorColor: mvKehribar,
      surfaceTintColor: Colors.transparent,
      labelTextStyle: WidgetStateProperty.all(
        const TextStyle(
            fontFamily: mvGovdeFont,
            fontSize: 11,
            fontWeight: FontWeight.w600,
            color: mvMurekkep),
      ),
      iconTheme: WidgetStateProperty.resolveWith(
        (durumlar) => IconThemeData(
          color: durumlar.contains(WidgetState.selected)
              ? mvMurekkep
              : mvMetinSoluk,
        ),
      ),
    ),
    textButtonTheme: TextButtonThemeData(
      style: TextButton.styleFrom(
        foregroundColor: mvYosun,
        textStyle: const TextStyle(
            fontFamily: mvGovdeFont, fontWeight: FontWeight.w600),
      ),
    ),
    filledButtonTheme: FilledButtonThemeData(
      style: FilledButton.styleFrom(
        backgroundColor: mvOrman,
        foregroundColor: mvKagit,
        textStyle: const TextStyle(
            fontFamily: mvGovdeFont, fontWeight: FontWeight.w600),
      ),
    ),
  );
}

/// Sürümden bağımsız kart: Flutter'ın `cardTheme` tipi sürümler arasında
/// değiştiği için (CardTheme / CardThemeData) tema yerine bu bileşen kullanılır.
class MvKart extends StatelessWidget {
  const MvKart({super.key, required this.child});
  final Widget child;

  @override
  Widget build(BuildContext context) {
    return Container(
      decoration: BoxDecoration(
        color: mvYuzey,
        borderRadius: BorderRadius.circular(14),
        border: Border.all(color: mvCizgi),
      ),
      clipBehavior: Clip.antiAlias,
      child: child,
    );
  }
}

/// Kart başlığı: ikon + Lora başlık + sağda ikincil bilgi.
class MvKartBasligi extends StatelessWidget {
  const MvKartBasligi({
    super.key,
    required this.ikon,
    required this.baslik,
    this.sag,
  });

  final IconData ikon;
  final String baslik;
  final String? sag;

  @override
  Widget build(BuildContext context) {
    return Row(
      children: [
        Icon(ikon, size: 18, color: mvYosun),
        const SizedBox(width: 8),
        Expanded(
          child: Text(
            baslik,
            overflow: TextOverflow.ellipsis,
            style: const TextStyle(
              fontFamily: mvBaslikFont,
              fontSize: 14,
              fontWeight: FontWeight.w600,
              color: mvOrman,
            ),
          ),
        ),
        if (sag != null)
          Text(sag!,
              style: const TextStyle(fontSize: 11, color: mvMetinSoluk)),
      ],
    );
  }
}
