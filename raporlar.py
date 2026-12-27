import tkinter as tk
from tkinter import ttk, messagebox
from db import get_connection
from style import (
    BG_COLOR, CARD_COLOR, TEXT_COLOR, MUTED_TEXT,
    PRIMARY_COLOR, SUCCESS_COLOR, WARNING_COLOR, DANGER_COLOR,
    center_window, create_title, create_small_button, setup_treeview_style
)


class RaporlarPenceresi:
    def __init__(self, root):
        self.root = root
        self.root.title("Raporlar")
        center_window(self.root, 1050, 700)
        self.root.resizable(False, False)
        self.root.configure(bg=BG_COLOR)

        setup_treeview_style()

        container = tk.Frame(self.root, bg=BG_COLOR)
        container.pack(fill="both", expand=True, padx=25, pady=20)

        create_title(
            container,
            "📊 Raporlar",
            "Rezervasyon, masa, müşteri ve çalışan verilerini özetleyin."
        )

        stats_frame = tk.Frame(container, bg=BG_COLOR)
        stats_frame.pack(fill="x", pady=(0, 15))

        self.labels = {}

        self.create_card(stats_frame, "toplam_masa", "🪑", "Toplam Masa", SUCCESS_COLOR, 0, 0)
        self.create_card(stats_frame, "bos_masa", "✅", "Boş Masa", SUCCESS_COLOR, 0, 1)
        self.create_card(stats_frame, "dolu_masa", "🔴", "Dolu Masa", DANGER_COLOR, 0, 2)
        self.create_card(stats_frame, "aktif", "📋", "Aktif Rez.", PRIMARY_COLOR, 0, 3)
        self.create_card(stats_frame, "tamamlanan", "✔️", "Tamamlanan", "#7C3AED", 1, 0)
        self.create_card(stats_frame, "iptal", "❌", "İptal", DANGER_COLOR, 1, 1)
        self.create_card(stats_frame, "musteri", "👥", "Müşteri", "#0891B2", 1, 2)
        self.create_card(stats_frame, "calisan", "👨‍🍳", "Aktif Çalışan", WARNING_COLOR, 1, 3)

        for i in range(4):
            stats_frame.columnconfigure(i, weight=1)

        btn_frame = tk.Frame(container, bg=BG_COLOR)
        btn_frame.pack(fill="x", pady=(0, 10))

        create_small_button(
            btn_frame,
            "Raporları Yenile",
            self.raporlari_yukle,
            bg=PRIMARY_COLOR,
            width=18
        ).pack(side="left")

        tables_frame = tk.Frame(container, bg=BG_COLOR)
        tables_frame.pack(fill="both", expand=True)

        left_card = tk.Frame(tables_frame, bg=CARD_COLOR, highlightbackground="#E5E7EB", highlightthickness=1)
        left_card.pack(side="left", fill="both", expand=True, padx=(0, 8))

        right_card = tk.Frame(tables_frame, bg=CARD_COLOR, highlightbackground="#E5E7EB", highlightthickness=1)
        right_card.pack(side="left", fill="both", expand=True, padx=(8, 0))

        tk.Label(
            left_card,
            text="Çalışana Göre Rezervasyon",
            bg=CARD_COLOR,
            fg=TEXT_COLOR,
            font=("Arial", 13, "bold")
        ).pack(anchor="w", padx=15, pady=(12, 0))

        self.tablo_calisan = ttk.Treeview(
            left_card,
            columns=("Calisan", "Gorev", "Sayi"),
            show="headings"
        )
        self.tablo_calisan.heading("Calisan", text="Çalışan")
        self.tablo_calisan.heading("Gorev", text="Görev")
        self.tablo_calisan.heading("Sayi", text="Rez. Sayısı")

        self.tablo_calisan.column("Calisan", width=180, anchor="center")
        self.tablo_calisan.column("Gorev", width=110, anchor="center")
        self.tablo_calisan.column("Sayi", width=90, anchor="center")
        self.tablo_calisan.pack(padx=15, pady=15, fill="both", expand=True)

        tk.Label(
            right_card,
            text="Masa Kullanım Raporu",
            bg=CARD_COLOR,
            fg=TEXT_COLOR,
            font=("Arial", 13, "bold")
        ).pack(anchor="w", padx=15, pady=(12, 0))

        self.tablo_masa = ttk.Treeview(
            right_card,
            columns=("MasaNo", "Kapasite", "Sayi"),
            show="headings"
        )
        self.tablo_masa.heading("MasaNo", text="Masa No")
        self.tablo_masa.heading("Kapasite", text="Kapasite")
        self.tablo_masa.heading("Sayi", text="Kullanım")

        self.tablo_masa.column("MasaNo", width=100, anchor="center")
        self.tablo_masa.column("Kapasite", width=100, anchor="center")
        self.tablo_masa.column("Sayi", width=100, anchor="center")
        self.tablo_masa.pack(padx=15, pady=15, fill="both", expand=True)

        self.raporlari_yukle()

    def create_card(self, parent, key, icon, title, color, row, col):
        card = tk.Frame(parent, bg=CARD_COLOR, highlightbackground="#E5E7EB", highlightthickness=1, height=95)
        card.grid(row=row, column=col, padx=6, pady=6, sticky="nsew")
        card.pack_propagate(False)

        tk.Label(
            card,
            text=f"{icon} {title}",
            bg=CARD_COLOR,
            fg=MUTED_TEXT,
            font=("Arial", 10, "bold")
        ).pack(anchor="w", padx=12, pady=(10, 0))

        value = tk.Label(
            card,
            text="0",
            bg=CARD_COLOR,
            fg=color,
            font=("Arial", 24, "bold")
        )
        value.pack(anchor="w", padx=12, pady=(4, 8))

        self.labels[key] = value

    def raporlari_yukle(self):
        try:
            conn = get_connection()
            cursor = conn.cursor()

            cursor.execute("SELECT * FROM vw_GenelRapor")
            r = cursor.fetchone()

            if r:
                self.labels["toplam_masa"].config(text=str(r.ToplamMasa))
                self.labels["bos_masa"].config(text=str(r.BosMasa))
                self.labels["dolu_masa"].config(text=str(r.DoluMasa))
                self.labels["aktif"].config(text=str(r.AktifRezervasyon))
                self.labels["tamamlanan"].config(text=str(r.TamamlananRezervasyon))
                self.labels["iptal"].config(text=str(r.IptalRezervasyon))
                self.labels["musteri"].config(text=str(r.ToplamMusteri))
                self.labels["calisan"].config(text=str(r.AktifCalisan))

            for item in self.tablo_calisan.get_children():
                self.tablo_calisan.delete(item)

            cursor.execute("""
                SELECT CalisanAdSoyad, Gorev, IlgilendigiRezervasyonSayisi
                FROM vw_CalisanRezervasyonRaporu
                ORDER BY IlgilendigiRezervasyonSayisi DESC
            """)

            for c in cursor.fetchall():
                self.tablo_calisan.insert(
                    "",
                    "end",
                    values=(c.CalisanAdSoyad, c.Gorev, c.IlgilendigiRezervasyonSayisi)
                )

            for item in self.tablo_masa.get_children():
                self.tablo_masa.delete(item)

            cursor.execute("""
                SELECT MasaNo, Kapasite, KullanimSayisi
                FROM vw_MasaKullanimRaporu
                ORDER BY KullanimSayisi DESC, MasaNo ASC
            """)

            for m in cursor.fetchall():
                self.tablo_masa.insert(
                    "",
                    "end",
                    values=(m.MasaNo, m.Kapasite, m.KullanimSayisi)
                )

            conn.close()

        except Exception as e:
            messagebox.showerror("Hata", f"Raporlar yüklenemedi:\n{e}")