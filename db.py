"""Veritabanı bağlantısı. Ayarlar config.json dosyasından okunur, koda şifre yazılmaz.

Ortam değişkenleri (DB_SERVER, DB_NAME, DB_USER, DB_PASSWORD) dosyadaki değerlerin
önüne geçer.
"""
import json
import os
from pathlib import Path

CONFIG_PATH = Path(__file__).resolve().parent / "config.json"

VARSAYILAN = {
    "server": "localhost,1433",
    "database": "RestoranRezervasyonDB",
    "username": "",
    "password": "",
}
ORTAM = {
    "server": "DB_SERVER",
    "database": "DB_NAME",
    "username": "DB_USER",
    "password": "DB_PASSWORD",
}


def ayarlari_oku():
    ayarlar = dict(VARSAYILAN)
    if CONFIG_PATH.exists():
        with open(CONFIG_PATH, encoding="utf-8") as dosya:
            ayarlar.update(json.load(dosya))
    for anahtar, degisken in ORTAM.items():
        ayarlar[anahtar] = os.getenv(degisken, ayarlar[anahtar])

    if not ayarlar["username"] or not ayarlar["password"]:
        raise RuntimeError(
            "Veritabanı kullanıcı adı veya şifresi eksik. "
            "config.example.json dosyasını config.json adıyla kopyalayıp doldur."
        )
    return ayarlar


def _kacis(deger):
    """Şifredeki ; veya } gibi karakterler bağlantı metnini bozmasın."""
    return "{" + str(deger).replace("}", "}}") + "}"


def baglanti_metni(ayarlar):
    return (
        "DRIVER={ODBC Driver 18 for SQL Server};"
        f"SERVER={ayarlar['server']};"
        f"DATABASE={ayarlar['database']};"
        f"UID={_kacis(ayarlar['username'])};"
        f"PWD={_kacis(ayarlar['password'])};"
        "TrustServerCertificate=yes;"
    )


def get_connection():
    import pyodbc

    return pyodbc.connect(baglanti_metni(ayarlari_oku()))
