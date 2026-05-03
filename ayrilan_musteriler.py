import tkinter as tk
from tkinter import ttk, messagebox
from db import get_connection
from style import (
    BG_COLOR, CARD_COLOR, TEXT_COLOR, PRIMARY_COLOR,
    center_window, create_title, create_small_button, setup_treeview_style
)


class AyrilanMusterilerPenceresi:
    def __init__(self, root):
        self.root = root
        self.root.title("Ayrılan Müşteriler")
        center_window(self.root, 1050, 650)
        self.root.resizable(False, False)
        self.root.configure(bg=BG_COLOR)

        setup_treeview_style()

        container = tk.Frame(self.root, bg=BG_COLOR)
        container.pack(fill="both", expand=True, padx=25, pady=20)

        create_title(
            container,
            "📦 Ayrılan Müşteriler",
            "Restorandan ayrılan müşterilerin geçmiş kayıtlarını görüntüleyin."
        )

        action_card = tk.Frame(container, bg=CARD_COLOR, highlightbackground="#E5E7EB", highlightthickness=1)
        action_card.pack(fill="x", pady=(0, 15))

        tk.Label(
            action_card,
            text="Bu kayıtlar silinmez, arşiv olarak tutulur.",
            bg=CARD_COLOR,
            fg=TEXT_COLOR,
            font=("Arial", 12, "bold")
        ).pack(side="left", padx=18, pady=15)

        create_small_button(
            action_card,
            "Listeyi Yenile",
            self.ayrilan_musterileri_listele,
            bg=PRIMARY_COLOR,
            width=16
        ).pack(side="right", padx=18, pady=12)

        table_card = tk.Frame(container, bg=CARD_COLOR, highlightbackground="#E5E7EB", highlightthickness=1)
        table_card.pack(fill="both", expand=True)

        self.tablo = ttk.Treeview(
            table_card,
            columns=("AyrilanID", "MusteriID", "MusteriAdSoyad", "Telefon", "MasaNo", "Kapasite", "KisiSayisi", "GelisSaati", "AyrilisSaati"),
            show="headings"
        )

        headings = {
            "AyrilanID": "Ayrılan ID",
            "MusteriID": "Müşteri ID",
            "MusteriAdSoyad": "Müşteri",
            "Telefon": "Telefon",
            "MasaNo": "Masa",
            "Kapasite": "Kapasite",
            "KisiSayisi": "Kişi",
            "GelisSaati": "Geliş Saati",
            "AyrilisSaati": "Ayrılış Saati"
        }

        widths = {
            "AyrilanID": 80,
            "MusteriID": 80,
            "MusteriAdSoyad": 150,
            "Telefon": 120,
            "MasaNo": 70,
            "Kapasite": 80,
            "KisiSayisi": 60,
            "GelisSaati": 160,
            "AyrilisSaati": 160
        }

        for col, text in headings.items():
            self.tablo.heading(col, text=text)
            self.tablo.column(col, width=widths[col], anchor="center")

        self.tablo.pack(padx=15, pady=15, fill="both", expand=True)

        self.ayrilan_musterileri_listele()

    def ayrilan_musterileri_listele(self):
        for item in self.tablo.get_children():
            self.tablo.delete(item)

        try:
            conn = get_connection()
            cursor = conn.cursor()

            cursor.execute("""
                SELECT
                    AyrilanID,
                    MusteriID,
                    MusteriAdSoyad,
                    Telefon,
                    MasaNo,
                    Kapasite,
                    KisiSayisi,
                    GelisSaati,
                    AyrilisSaati
                FROM vw_AyrilanMusteriler
                ORDER BY AyrilanID DESC
            """)

            for k in cursor.fetchall():
                self.tablo.insert(
                    "",
                    "end",
                    values=(
                        k.AyrilanID,
                        k.MusteriID,
                        k.MusteriAdSoyad,
                        k.Telefon,
                        k.MasaNo,
                        k.Kapasite,
                        k.KisiSayisi,
                        k.GelisSaati,
                        k.AyrilisSaati
                    )
                )

            conn.close()

        except Exception as e:
            messagebox.showerror("Hata", f"Ayrılan müşteriler listelenemedi:\n{e}")