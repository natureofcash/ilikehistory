import 'package:flutter/material.dart';
import 'package:shared_preferences/shared_preferences.dart';

/// Uygulama teması — Alternatif 2 görsel kimliği (modern keşif dergisi).
///
/// Palet `docs/tasarim-kimligi-20261227.md` içinde ölçümüyle birlikte durur.
/// Kural: vurgu renkleri (kehribar, sis mavisi) **açık zeminde metin rengi
/// olarak kullanılmaz** — WCAG AA'yı geçmiyor. Metin vurgusu için `yosun`
/// (5,58:1) ve `kiremit` (4,89:1) var.
///
/// Renkler artık sabit değil: açık ve koyu palet `MvRenkler` uzantısında
/// durur, bileşenler `context.r` ile okur. Böylece gece modu tema değişimiyle
/// gelir, ayrı bir kod yolu açılmaz. Aşağıdaki `mv*` sabitleri açık paletin
/// eşidir; yeni kod `context.r` kullanmalı.

/// Açık palet — gündüz, dış mekân.
const MvRenkler mvAcik = MvRenkler(
  orman: Color(0xFF1B3A34),
  kagit: Color(0xFFF7F2E8),
  yuzey: Color(0xFFFFFDF8),
  murekkep: Color(0xFF2B3330),
  soluk: Color(0xFF55635C),
  kehribar: Color(0xFFE3A23B),
  yosun: Color(0xFF2F6B5A),
  kiremit: Color(0xFFA5522F),
  sis: Color(0xFF7596A0),
  cizgi: Color(0xFFE0D8C8),
  kagitSoluk: Color(0xFFCFC9BA),
  kehribarUstu: Color(0xFF2B3330),
  baslik: Color(0xFF1B3A34),
);

/// Koyu palet — gece, kamera/AR katmanı.
///
/// Ölçüm (zemin `#142E29`, yüzey `#20403A`): kâğıt 12,36:1, soluk 6,92:1,
/// kehribar 6,54:1, yosun açık 6,83:1, kiremit açık 5,50:1.
/// Kehribar dolgunun üstüne orman yazı 6,54:1.
const MvRenkler mvKoyu = MvRenkler(
  orman: Color(0xFF0E211D),
  kagit: Color(0xFF142E29),
  yuzey: Color(0xFF20403A),
  murekkep: Color(0xFFF1EDE2),
  soluk: Color(0xFFB9B3A4),
  kehribar: Color(0xFFE3A23B),
  yosun: Color(0xFF7FBFA8),
  kiremit: Color(0xFFE08A63),
  sis: Color(0xFF8FB0B8),
  cizgi: Color(0xFF2F4F48),
  kagitSoluk: Color(0xFFB9B3A4),
  kehribarUstu: Color(0xFF1B3A34),
  baslik: Color(0xFFF1EDE2),
);

/// Eski sabitler — açık paletin eşi. Ekranlar hâlâ bunları kullanıyor;
/// tema değişince renk değişmediği için yeni kod `context.r` okumalı.
const Color mvOrman = Color(0xFF1B3A34); // üst çubuk, birincil düğme, başlık
const Color mvKagit = Color(0xFFF7F2E8); // sayfa zemini
const Color mvYuzey = Color(0xFFFFFDF8); // kart yüzeyi
const Color mvMurekkep = Color(0xFF2B3330); // ana metin
const Color mvMetinSoluk = Color(0xFF55635C); // ikincil metin, 5,66:1
const Color mvKehribar = Color(0xFFE3A23B); // tek ana vurgu: dolgu, ikon
const Color mvYosun = Color(0xFF2F6B5A); // bağlantı ve metin vurgusu
const Color mvKiremit = Color(0xFFA5522F); // dönem etiketi, uyarı metni
const Color mvSis = Color(0xFF7596A0); // yalnız harita suyu / dekoratif
const Color mvCizgi = Color(0xFFE0D8C8); // ayırıcı ve kenarlık
const Color mvKagitSoluk = Color(0xFFCFC9BA); // koyu zemin üstünde ikincil

/// Eski adlar korunuyor: ekranlar bu adları kullanıyor, tek yerde eşleniyor.
/// Yeni kod yukarıdaki adları kullanmalı.
const Color mvLacivert = mvOrman;
const Color mvLacivertAcik = mvYuzey;
const Color mvAltin = mvKehribar;
const Color mvKrem = mvKagit;
const Color mvMetin = mvMurekkep;

/// Tema renkleri. `ThemeExtension` olduğu için tema değişince bileşenler
/// kendiliğinden yeniden çizilir.
@immutable
class MvRenkler extends ThemeExtension<MvRenkler> {
  const MvRenkler({
    required this.orman,
    required this.kagit,
    required this.yuzey,
    required this.murekkep,
    required this.soluk,
    required this.kehribar,
    required this.yosun,
    required this.kiremit,
    required this.sis,
    required this.cizgi,
    required this.kagitSoluk,
    required this.kehribarUstu,
    required this.baslik,
  });

  final Color orman;
  final Color kagit;
  final Color yuzey;
  final Color murekkep;
  final Color soluk;
  final Color kehribar;
  final Color yosun;
  final Color kiremit;
  final Color sis;
  final Color cizgi;
  final Color kagitSoluk;

  /// Kehribar dolgunun üstüne gelen yazı.
  final Color kehribarUstu;

  /// Bölüm ve kart başlığı. Açık temada orman, koyu temada kâğıt:
  /// orman koyu zeminde okunmaz, o yüzden ayrı alan.
  final Color baslik;

  @override
  MvRenkler copyWith({
    Color? orman,
    Color? kagit,
    Color? yuzey,
    Color? murekkep,
    Color? soluk,
    Color? kehribar,
    Color? yosun,
    Color? kiremit,
    Color? sis,
    Color? cizgi,
    Color? kagitSoluk,
    Color? kehribarUstu,
    Color? baslik,
  }) {
    return MvRenkler(
      orman: orman ?? this.orman,
      kagit: kagit ?? this.kagit,
      yuzey: yuzey ?? this.yuzey,
      murekkep: murekkep ?? this.murekkep,
      soluk: soluk ?? this.soluk,
      kehribar: kehribar ?? this.kehribar,
      yosun: yosun ?? this.yosun,
      kiremit: kiremit ?? this.kiremit,
      sis: sis ?? this.sis,
      cizgi: cizgi ?? this.cizgi,
      kagitSoluk: kagitSoluk ?? this.kagitSoluk,
      kehribarUstu: kehribarUstu ?? this.kehribarUstu,
      baslik: baslik ?? this.baslik,
    );
  }

  @override
  MvRenkler lerp(ThemeExtension<MvRenkler>? other, double t) {
    if (other is! MvRenkler) return this;
    return MvRenkler(
      orman: Color.lerp(orman, other.orman, t)!,
      kagit: Color.lerp(kagit, other.kagit, t)!,
      yuzey: Color.lerp(yuzey, other.yuzey, t)!,
      murekkep: Color.lerp(murekkep, other.murekkep, t)!,
      soluk: Color.lerp(soluk, other.soluk, t)!,
      kehribar: Color.lerp(kehribar, other.kehribar, t)!,
      yosun: Color.lerp(yosun, other.yosun, t)!,
      kiremit: Color.lerp(kiremit, other.kiremit, t)!,
      sis: Color.lerp(sis, other.sis, t)!,
      cizgi: Color.lerp(cizgi, other.cizgi, t)!,
      kagitSoluk: Color.lerp(kagitSoluk, other.kagitSoluk, t)!,
      kehribarUstu: Color.lerp(kehribarUstu, other.kehribarUstu, t)!,
      baslik: Color.lerp(baslik, other.baslik, t)!,
    );
  }
}

/// Bileşenler renkleri buradan okur: `context.r.soluk`.
extension MvRenkErisimi on BuildContext {
  MvRenkler get r => Theme.of(this).extension<MvRenkler>() ?? mvAcik;
}

/// Seçili tema modu. `main.dart` bunu dinler, Profil sekmesi değiştirir.
final ValueNotifier<ThemeMode> mvTemaModu =
    ValueNotifier<ThemeMode>(ThemeMode.light);

const String _temaAnahtari = 'tema_modu_v1';

/// Kayıtlı tema modunu okur; kayıt yoksa açık tema.
///
/// Web'de `?tema=koyu` / `?tema=acik` adres parametresi kaydı ezer; ekran
/// görüntüsü ve paylaşılan bağlantı için gerekli.
Future<void> mvTemaModuYukle() async {
  try {
    final p = await SharedPreferences.getInstance();
    mvTemaModu.value =
        p.getString(_temaAnahtari) == 'koyu' ? ThemeMode.dark : ThemeMode.light;
  } catch (_) {
    // Tercih okunamazsa açık tema kalır; uygulama açılmamazlık etmez.
  }
  final istenen = Uri.base.queryParameters['tema'];
  if (istenen == 'koyu' || istenen == 'dark') {
    mvTemaModu.value = ThemeMode.dark;
  } else if (istenen == 'acik' || istenen == 'light') {
    mvTemaModu.value = ThemeMode.light;
  }
}

/// Tema modunu değiştirir ve kaydeder.
Future<void> mvTemaModuAyarla(ThemeMode mod) async {
  mvTemaModu.value = mod;
  try {
    final p = await SharedPreferences.getInstance();
    await p.setString(_temaAnahtari, mod == ThemeMode.dark ? 'koyu' : 'acik');
  } catch (_) {
    // Kaydedilemezse oturum boyunca seçim geçerli kalır.
  }
}

/// Başlık fontu (Lora) — hikâye ve ekran başlıkları.
const String mvBaslikFont = 'Lora';

/// Gövde ve arayüz fontu (Inter).
const String mvGovdeFont = 'Inter';

/// Logo fontu (Cormorant Garamond) — yalnız 22 px ve üstünde.
const String mvLogoFont = 'CormorantGaramond';

ThemeData mvTema({bool koyu = false}) {
  final r = koyu ? mvKoyu : mvAcik;
  final taban =
      koyu ? ThemeData.dark(useMaterial3: true) : ThemeData.light(useMaterial3: true);
  final metin = taban.textTheme.apply(
    fontFamily: mvGovdeFont,
    bodyColor: r.murekkep,
    displayColor: koyu ? r.kagit : r.orman,
  );
  return taban.copyWith(
    extensions: <ThemeExtension<dynamic>>[r],
    scaffoldBackgroundColor: r.kagit,
    colorScheme: taban.colorScheme.copyWith(
      brightness: koyu ? Brightness.dark : Brightness.light,
      primary: koyu ? r.kehribar : r.orman,
      onPrimary: koyu ? r.kehribarUstu : r.kagit,
      secondary: r.kehribar,
      onSecondary: r.kehribarUstu,
      surface: r.yuzey,
      onSurface: r.murekkep,
      error: r.kiremit,
      onError: r.kagit,
      outline: r.cizgi,
    ),
    appBarTheme: AppBarTheme(
      backgroundColor: r.orman,
      // Üst çubuk iki temada da koyu orman; yazı da iki temada açık kalmalı.
      // `r.kagit` koyu temada koyu olduğu için burada açık palet sabiti kullanılır.
      foregroundColor: mvAcik.kagit,
      elevation: 0,
      centerTitle: false,
      titleTextStyle: TextStyle(
        fontFamily: mvBaslikFont,
        fontSize: 18,
        fontWeight: FontWeight.w600,
        color: mvAcik.kagit,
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
    listTileTheme: ListTileThemeData(
      iconColor: r.yosun,
      textColor: r.murekkep,
    ),
    dividerTheme: DividerThemeData(color: r.cizgi, thickness: 1),
    sliderTheme: taban.sliderTheme.copyWith(
      activeTrackColor: koyu ? r.kehribar : r.orman,
      thumbColor: koyu ? r.kehribar : r.orman,
      inactiveTrackColor: r.cizgi,
    ),
    chipTheme: taban.chipTheme.copyWith(
      backgroundColor: r.yuzey,
      selectedColor: r.kehribar,
      side: BorderSide(color: r.cizgi),
      labelStyle: TextStyle(
          fontFamily: mvGovdeFont, fontSize: 12, color: r.murekkep),
      secondaryLabelStyle: TextStyle(
          fontFamily: mvGovdeFont,
          fontSize: 12,
          fontWeight: FontWeight.w600,
          color: r.kehribarUstu),
      checkmarkColor: r.kehribarUstu,
    ),
    navigationBarTheme: NavigationBarThemeData(
      backgroundColor: r.yuzey,
      indicatorColor: r.kehribar,
      surfaceTintColor: Colors.transparent,
      labelTextStyle: WidgetStateProperty.all(
        TextStyle(
            fontFamily: mvGovdeFont,
            fontSize: 11,
            fontWeight: FontWeight.w600,
            color: r.murekkep),
      ),
      iconTheme: WidgetStateProperty.resolveWith(
        (durumlar) => IconThemeData(
          color: durumlar.contains(WidgetState.selected)
              ? r.kehribarUstu
              : r.soluk,
        ),
      ),
    ),
    textButtonTheme: TextButtonThemeData(
      style: TextButton.styleFrom(
        foregroundColor: r.yosun,
        textStyle: const TextStyle(
            fontFamily: mvGovdeFont, fontWeight: FontWeight.w600),
      ),
    ),
    filledButtonTheme: FilledButtonThemeData(
      style: FilledButton.styleFrom(
        backgroundColor: koyu ? r.kehribar : r.orman,
        foregroundColor: koyu ? r.kehribarUstu : r.kagit,
        textStyle: const TextStyle(
            fontFamily: mvGovdeFont, fontWeight: FontWeight.w600),
      ),
    ),
    switchTheme: SwitchThemeData(
      thumbColor: WidgetStateProperty.resolveWith(
        (d) => d.contains(WidgetState.selected) ? r.kehribar : r.soluk,
      ),
      trackColor: WidgetStateProperty.resolveWith(
        (d) => d.contains(WidgetState.selected)
            ? r.kehribar.withValues(alpha: 0.45)
            : r.cizgi,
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
    final r = context.r;
    return Container(
      decoration: BoxDecoration(
        color: r.yuzey,
        borderRadius: BorderRadius.circular(14),
        border: Border.all(color: r.cizgi),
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
    final r = context.r;
    return Row(
      children: [
        Icon(ikon, size: 18, color: r.yosun),
        const SizedBox(width: 8),
        Expanded(
          child: Text(
            baslik,
            overflow: TextOverflow.ellipsis,
            style: TextStyle(
              fontFamily: mvBaslikFont,
              fontSize: 14,
              fontWeight: FontWeight.w600,
              color: r.baslik,
            ),
          ),
        ),
        if (sag != null)
          Text(sag!, style: TextStyle(fontSize: 11, color: r.soluk)),
      ],
    );
  }
}
