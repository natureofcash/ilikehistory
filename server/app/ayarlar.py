"""Uygulama ayarları. Ortam değişkenleri ya da server/.env dosyasından okunur."""

from functools import lru_cache

from pydantic_settings import BaseSettings, SettingsConfigDict


class Ayarlar(BaseSettings):
    model_config = SettingsConfigDict(
        env_file=".env",
        env_file_encoding="utf-8",
        env_prefix="ILH_",
        extra="ignore",
    )

    # Veritabanı
    db_host: str = "127.0.0.1"
    db_port: int = 5433
    db_adi: str = "ilikehistory"
    db_kullanici: str = "postgres"
    db_sifre: str = ""
    db_havuz_boyu: int = 5

    # API
    api_basligi: str = "I Like History API"
    api_surumu: str = "0.1.0"
    varsayilan_limit: int = 50
    en_yuksek_limit: int = 500
    varsayilan_yaricap_m: int = 1000
    en_yuksek_yaricap_m: int = 100_000

    # Paylaşım (E6/E7): bağlantılar bu tabanlara göre kurulur
    web_taban: str = "http://127.0.0.1:58049"
    api_taban: str = "http://127.0.0.1:8099"

    # Medya yükleme
    yukleme_dizini: str = "yuklemeler"
    en_yuksek_dosya_mb: int = 25

    # Yönetim paneli (HTML). Saha sunucusunda kapatılır: panelde kimlik
    # doğrulama yok, uçlar localhost varsayımıyla yazıldı.
    yonetim: bool = True

    @property
    def dsn(self) -> str:
        parola = f":{self.db_sifre}" if self.db_sifre else ""
        return (
            f"postgresql://{self.db_kullanici}{parola}"
            f"@{self.db_host}:{self.db_port}/{self.db_adi}"
        )


@lru_cache
def ayarlar() -> Ayarlar:
    return Ayarlar()
