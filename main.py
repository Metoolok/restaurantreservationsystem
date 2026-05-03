import tkinter as tk

from db import get_connection
from session import get_user

from login import LoginPenceresi
from masa import MasaPenceresi
from calisan import CalisanPenceresi
from musteri import MusteriPenceresi
from rezervasyon import RezervasyonPenceresi
from aktif_rezervasyonlar import AktifRezervasyonPenceresi
from ayrilan_musteriler import AyrilanMusterilerPenceresi
from raporlar import RaporlarPenceresi
from islem_gecmisi import IslemGecmisiPenceresi
from tema_ayarları import TemaAyarlariPenceresi
from sifre_değistir import SifreDegistirPenceresi

from style import (
    BG_COLOR,
    SIDEBAR_COLOR,
    CARD_COLOR,
    PRIMARY_COLOR,
    SUCCESS_COLOR,
    WARNING_COLOR,
    DANGER_COLOR,
    TEXT_COLOR,
    MUTED_TEXT,
    center_window,
    create_button,
    setup_treeview_style
)


class AnaMenu:
    def __init__(self, pencere):
        self.pencere = pencere
        self.pencere.title("Restoran Rezervasyon Sistemi")
        center_window(self.pencere, 1000, 650)
        self.pencere.resizable(False, False)
        self.pencere.configure(bg=BG_COLOR)

        setup_treeview_style()

        self.stats_labels = {}

        self.arayuzu_olustur()
        self.istatistikleri_yukle()

    def masa_penceresi_ac(self):
        yeni_pencere = tk.Toplevel()
        MasaPenceresi(yeni_pencere)

    def calisan_penceresi_ac(self):
        yeni_pencere = tk.Toplevel()
        CalisanPenceresi(yeni_pencere)

    def musteri_penceresi_ac(self):
        yeni_pencere = tk.Toplevel()
        MusteriPenceresi(yeni_pencere)

    def rezervasyon_penceresi_ac(self):
        yeni_pencere = tk.Toplevel()
        RezervasyonPenceresi(yeni_pencere)

    def aktif_rezervasyon_penceresi_ac(self):
        yeni_pencere = tk.Toplevel()
        AktifRezervasyonPenceresi(yeni_pencere)

    def ayrilan_musteriler_penceresi_ac(self):
        yeni_pencere = tk.Toplevel()
        AyrilanMusterilerPenceresi(yeni_pencere)

    def raporlar_penceresi_ac(self):
        yeni_pencere = tk.Toplevel()
        RaporlarPenceresi(yeni_pencere)

    def islem_gecmisi_penceresi_ac(self):
        yeni_pencere = tk.Toplevel()
        IslemGecmisiPenceresi(yeni_pencere)

    def tema_ayarlari_penceresi_ac(self):
        yeni_pencere = tk.Toplevel()
        TemaAyarlariPenceresi(yeni_pencere)

    def sifre_degistir_penceresi_ac(self):
        yeni_pencere = tk.Toplevel()
        SifreDegistirPenceresi(yeni_pencere)

    def arayuzu_olustur(self):
        user = get_user()
        rol = user.get("rol")
        kullanici_adi = user.get("kullanici_adi")

        sidebar = tk.Frame(self.pencere, bg=SIDEBAR_COLOR, width=245)
        sidebar.pack(side="left", fill="y")
        sidebar.pack_propagate(False)

        tk.Label(
            sidebar,
            text="🍽️",
            bg=SIDEBAR_COLOR,
            fg="white",
            font=("Arial", 30)
        ).pack(pady=(15, 2))

        tk.Label(
            sidebar,
            text="Restoran\nRezervasyon",
            bg=SIDEBAR_COLOR,
            fg="white",
            font=("Arial", 16, "bold"),
            justify="center"
        ).pack(pady=(0, 4))

        tk.Label(
            sidebar,
            text="MSSQL Yönetim Sistemi",
            bg=SIDEBAR_COLOR,
            fg="#D1D5DB",
            font=("Arial", 9)
        ).pack(pady=(0, 7))

        tk.Label(
            sidebar,
            text=f"Kullanıcı: {kullanici_adi}\nRol: {rol}",
            bg=SIDEBAR_COLOR,
            fg="#D1D5DB",
            font=("Arial", 9),
            justify="center"
        ).pack(pady=(0, 8))

        if rol in ["Admin", "Resepsiyon"]:
            create_button(
                sidebar,
                "➕ Rezervasyon Yap",
                self.rezervasyon_penceresi_ac,
                bg=PRIMARY_COLOR,
                width=22
            ).pack(pady=3)

        if rol in ["Admin", "Resepsiyon", "Garson", "Yonetici"]:
            create_button(
                sidebar,
                "📋 Aktif Rezervasyonlar",
                self.aktif_rezervasyon_penceresi_ac,
                bg="#4F46E5",
                width=22
            ).pack(pady=3)

        if rol in ["Admin", "Yonetici"]:
            create_button(
                sidebar,
                "📦 Ayrılan Müşteriler",
                self.ayrilan_musteriler_penceresi_ac,
                bg="#7C3AED",
                width=22
            ).pack(pady=3)

        if rol in ["Admin", "Resepsiyon", "Garson", "Yonetici"]:
            create_button(
                sidebar,
                "🪑 Masa Yönetimi",
                self.masa_penceresi_ac,
                bg=SUCCESS_COLOR,
                width=22
            ).pack(pady=3)

        if rol in ["Admin", "Yonetici"]:
            create_button(
                sidebar,
                "👨‍🍳 Çalışan Yönetimi",
                self.calisan_penceresi_ac,
                bg=WARNING_COLOR,
                width=22
            ).pack(pady=3)

        if rol in ["Admin", "Resepsiyon", "Yonetici"]:
            create_button(
                sidebar,
                "👥 Müşteri Yönetimi",
                self.musteri_penceresi_ac,
                bg="#0891B2",
                width=22
            ).pack(pady=3)

        if rol in ["Admin", "Yonetici"]:
            create_button(
                sidebar,
                "📊 Raporlar",
                self.raporlar_penceresi_ac,
                bg="#9333EA",
                width=22
            ).pack(pady=3)

        if rol in ["Admin", "Yonetici"]:
            create_button(
                sidebar,
                "🕘 İşlem Geçmişi",
                self.islem_gecmisi_penceresi_ac,
                bg="#6B7280",
                width=22
            ).pack(pady=3)

        create_button(
            sidebar,
            "🔐 Şifre Değiştir",
            self.sifre_degistir_penceresi_ac,
            bg="#475569",
            width=22
        ).pack(pady=3)

        create_button(
            sidebar,
            "🎨 Tema Ayarları",
            self.tema_ayarlari_penceresi_ac,
            bg="#0F766E",
            width=22
        ).pack(pady=3)

        create_button(
            sidebar,
            "🔄 İstatistik Yenile",
            self.istatistikleri_yukle,
            bg="#374151",
            width=22
        ).pack(pady=3)

        create_button(
            sidebar,
            "🚪 Çıkış",
            self.pencere.destroy,
            bg=DANGER_COLOR,
            width=22
        ).pack(side="bottom", pady=12)

        content = tk.Frame(self.pencere, bg=BG_COLOR)
        content.pack(side="left", fill="both", expand=True, padx=25, pady=20)

        tk.Label(
            content,
            text="Restoran Yönetim Paneli",
            bg=BG_COLOR,
            fg=TEXT_COLOR,
            font=("Arial", 24, "bold")
        ).pack(anchor="w", pady=(0, 4))

        tk.Label(
            content,
            text="Masa, müşteri, çalışan ve rezervasyon süreçlerini MSSQL üzerinden takip edin.",
            bg=BG_COLOR,
            fg=MUTED_TEXT,
            font=("Arial", 10)
        ).pack(anchor="w", pady=(0, 15))

        stats_frame = tk.Frame(content, bg=BG_COLOR)
        stats_frame.pack(fill="x", pady=(0, 15))

        self.create_stat_card(stats_frame, "toplam_masa", "🪑", "Toplam Masa", SUCCESS_COLOR, 0, 0)
        self.create_stat_card(stats_frame, "bos_masa", "✅", "Boş Masa", SUCCESS_COLOR, 0, 1)
        self.create_stat_card(stats_frame, "dolu_masa", "🔴", "Dolu Masa", DANGER_COLOR, 0, 2)
        self.create_stat_card(stats_frame, "aktif_rezervasyon", "📋", "Aktif Rez.", PRIMARY_COLOR, 1, 0)
        self.create_stat_card(stats_frame, "toplam_musteri", "👥", "Müşteri", "#0891B2", 1, 1)
        self.create_stat_card(stats_frame, "aktif_calisan", "👨‍🍳", "Aktif Çalışan", WARNING_COLOR, 1, 2)

        for i in range(3):
            stats_frame.columnconfigure(i, weight=1)

        info_card = tk.Frame(
            content,
            bg=CARD_COLOR,
            highlightbackground="#E5E7EB",
            highlightthickness=1
        )
        info_card.pack(fill="both", expand=True)

        tk.Label(
            info_card,
            text="MAVİ DÖNER BİR DÜNYA MARKASı",
            bg=CARD_COLOR,
            fg=TEXT_COLOR,
            font=("Arial", 16, "bold")
        ).pack(anchor="w", padx=18, pady=(18, 8))

        summary_text = (

        )

        tk.Label(
            info_card,
            text=summary_text,
            bg=CARD_COLOR,
            fg=MUTED_TEXT,
            font=("Arial", 10),
            justify="left"
        ).pack(anchor="w", padx=18, pady=(0, 15))

        tk.Label(
            info_card,
            text="",
            bg=CARD_COLOR,
            fg=TEXT_COLOR,
            font=("Arial", 10, "bold")
        ).pack(anchor="w", padx=18, pady=(0, 15))

    def create_stat_card(self, parent, key, icon, title, color, row, col):
        card = tk.Frame(
            parent,
            bg=CARD_COLOR,
            highlightbackground="#E5E7EB",
            highlightthickness=1,
            width=210,
            height=92
        )
        card.grid(row=row, column=col, padx=6, pady=6, sticky="nsew")
        card.pack_propagate(False)

        tk.Label(
            card,
            text=f"{icon} {title}",
            bg=CARD_COLOR,
            fg=MUTED_TEXT,
            font=("Arial", 9, "bold")
        ).pack(anchor="w", padx=12, pady=(10, 0))

        value_label = tk.Label(
            card,
            text="0",
            bg=CARD_COLOR,
            fg=color,
            font=("Arial", 22, "bold")
        )
        value_label.pack(anchor="w", padx=12, pady=(4, 8))

        self.stats_labels[key] = value_label

    def istatistikleri_yukle(self):
        try:
            conn = get_connection()
            cursor = conn.cursor()

            cursor.execute("SELECT COUNT(*) FROM Masalar")
            toplam_masa = cursor.fetchone()[0]

            cursor.execute("SELECT COUNT(*) FROM Masalar WHERE Durum = 'Bos'")
            bos_masa = cursor.fetchone()[0]

            cursor.execute("SELECT COUNT(*) FROM Masalar WHERE Durum = 'Dolu'")
            dolu_masa = cursor.fetchone()[0]

            cursor.execute("SELECT COUNT(*) FROM Rezervasyonlar WHERE Durum = 'Aktif'")
            aktif_rezervasyon = cursor.fetchone()[0]

            cursor.execute("SELECT COUNT(*) FROM Musteriler")
            toplam_musteri = cursor.fetchone()[0]

            cursor.execute("SELECT COUNT(*) FROM Calisanlar WHERE Durum = 'Aktif'")
            aktif_calisan = cursor.fetchone()[0]

            conn.close()

            self.stats_labels["toplam_masa"].config(text=str(toplam_masa))
            self.stats_labels["bos_masa"].config(text=str(bos_masa))
            self.stats_labels["dolu_masa"].config(text=str(dolu_masa))
            self.stats_labels["aktif_rezervasyon"].config(text=str(aktif_rezervasyon))
            self.stats_labels["toplam_musteri"].config(text=str(toplam_musteri))
            self.stats_labels["aktif_calisan"].config(text=str(aktif_calisan))

        except Exception as e:
            print("İstatistikler yüklenemedi:", e)


def uygulamayi_ac():
    ana = tk.Tk()
    AnaMenu(ana)
    ana.mainloop()


def main():
    login_root = tk.Tk()
    LoginPenceresi(login_root, uygulamayi_ac)
    login_root.mainloop()


if __name__ == "__main__":
    main()