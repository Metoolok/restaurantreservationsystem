import tkinter as tk
from tkinter import ttk, messagebox
from db import get_connection
from style import (
    BG_COLOR, CARD_COLOR, TEXT_COLOR, PRIMARY_COLOR,
    center_window, create_title, create_small_button, setup_treeview_style
)


class IslemGecmisiPenceresi:
    def __init__(self, root):
        self.root = root
        self.root.title("İşlem Geçmişi")
        center_window(self.root, 900, 560)
        self.root.resizable(False, False)
        self.root.configure(bg=BG_COLOR)

        setup_treeview_style()

        container = tk.Frame(self.root, bg=BG_COLOR)
        container.pack(fill="both", expand=True, padx=20, pady=15)

        create_title(
            container,
            "🕘 İşlem Geçmişi",
            "Sistemde yapılan önemli işlemleri görüntüleyin."
        )

        action_card = tk.Frame(
            container,
            bg=CARD_COLOR,
            highlightbackground="#E5E7EB",
            highlightthickness=1
        )
        action_card.pack(fill="x", pady=(0, 10))

        create_small_button(
            action_card,
            "Listeyi Yenile",
            self.loglari_listele,
            bg=PRIMARY_COLOR,
            width=16
        ).pack(side="right", padx=15, pady=10)

        table_card = tk.Frame(
            container,
            bg=CARD_COLOR,
            highlightbackground="#E5E7EB",
            highlightthickness=1
        )
        table_card.pack(fill="both", expand=True)

        self.tablo = ttk.Treeview(
            table_card,
            columns=("LogID", "KullaniciAdi", "Rol", "IslemTipi", "Aciklama", "IslemTarihi"),
            show="headings"
        )

        headings = {
            "LogID": "ID",
            "KullaniciAdi": "Kullanıcı",
            "Rol": "Rol",
            "IslemTipi": "İşlem",
            "Aciklama": "Açıklama",
            "IslemTarihi": "Tarih"
        }

        widths = {
            "LogID": 50,
            "KullaniciAdi": 110,
            "Rol": 100,
            "IslemTipi": 140,
            "Aciklama": 300,
            "IslemTarihi": 150
        }

        for col, text in headings.items():
            self.tablo.heading(col, text=text)
            self.tablo.column(col, width=widths[col], anchor="center")

        self.tablo.pack(padx=12, pady=12, fill="both", expand=True)

        self.loglari_listele()

    def loglari_listele(self):
        for item in self.tablo.get_children():
            self.tablo.delete(item)

        try:
            conn = get_connection()
            cursor = conn.cursor()

            cursor.execute("""
                SELECT TOP 100
                    LogID,
                    KullaniciAdi,
                    Rol,
                    IslemTipi,
                    Aciklama,
                    IslemTarihi
                FROM vw_IslemLoglari
                ORDER BY LogID DESC
            """)

            for l in cursor.fetchall():
                self.tablo.insert(
                    "",
                    "end",
                    values=(
                        l.LogID,
                        l.KullaniciAdi,
                        l.Rol,
                        l.IslemTipi,
                        l.Aciklama,
                        l.IslemTarihi
                    )
                )

            conn.close()

        except Exception as e:
            messagebox.showerror("Hata", f"İşlem geçmişi yüklenemedi:\n{e}")