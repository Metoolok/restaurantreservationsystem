import tkinter as tk
from tkinter import ttk, messagebox
from db import get_connection
from style import (
    BG_COLOR, CARD_COLOR, TEXT_COLOR, MUTED_TEXT,
    PRIMARY_COLOR, SUCCESS_COLOR, DANGER_COLOR, center_window,
    create_title, create_small_button, setup_treeview_style
)


class MasaPenceresi:
    def __init__(self, root):
        self.root = root
        self.root.title("Masa Yönetimi")
        center_window(self.root, 1000, 700)
        self.root.resizable(False, False)
        self.root.configure(bg=BG_COLOR)

        setup_treeview_style()

        container = tk.Frame(self.root, bg=BG_COLOR)
        container.pack(fill="both", expand=True, padx=25, pady=20)

        create_title(
            container,
            "🪑 Masa Yönetimi",
            "Masaları kart görünümünde takip edin. Yeşil boş, kırmızı dolu masayı gösterir."
        )

        action_card = tk.Frame(container, bg=CARD_COLOR, highlightbackground="#E5E7EB", highlightthickness=1)
        action_card.pack(fill="x", pady=(0, 15))

        self.lbl_ozet = tk.Label(
            action_card,
            text="Masa özeti yükleniyor...",
            bg=CARD_COLOR,
            fg=TEXT_COLOR,
            font=("Arial", 12, "bold")
        )
        self.lbl_ozet.pack(side="left", padx=18, pady=15)

        create_small_button(
            action_card,
            "Listeyi Yenile",
            self.masalari_listele,
            bg=PRIMARY_COLOR,
            width=16
        ).pack(side="right", padx=18, pady=12)

        self.cards_area = tk.Frame(container, bg=BG_COLOR)
        self.cards_area.pack(fill="x", pady=(0, 15))

        table_card = tk.Frame(container, bg=CARD_COLOR, highlightbackground="#E5E7EB", highlightthickness=1)
        table_card.pack(fill="both", expand=True)

        tk.Label(
            table_card,
            text="Masa Tablosu",
            bg=CARD_COLOR,
            fg=TEXT_COLOR,
            font=("Arial", 13, "bold")
        ).pack(anchor="w", padx=15, pady=(12, 0))

        self.tablo = ttk.Treeview(
            table_card,
            columns=("MasaID", "MasaNo", "Kapasite", "Durum"),
            show="headings"
        )

        self.tablo.heading("MasaID", text="Masa ID")
        self.tablo.heading("MasaNo", text="Masa No")
        self.tablo.heading("Kapasite", text="Kapasite")
        self.tablo.heading("Durum", text="Durum")

        self.tablo.column("MasaID", width=120, anchor="center")
        self.tablo.column("MasaNo", width=160, anchor="center")
        self.tablo.column("Kapasite", width=160, anchor="center")
        self.tablo.column("Durum", width=160, anchor="center")

        self.tablo.pack(padx=15, pady=15, fill="both", expand=True)

        self.masalari_listele()

    def masalari_listele(self):
        for item in self.tablo.get_children():
            self.tablo.delete(item)

        for widget in self.cards_area.winfo_children():
            widget.destroy()

        try:
            conn = get_connection()
            cursor = conn.cursor()

            cursor.execute("""
                SELECT MasaID, MasaNo, Kapasite, Durum
                FROM Masalar
                ORDER BY MasaNo ASC
            """)

            masalar = cursor.fetchall()
            conn.close()

            bos = 0
            dolu = 0

            for index, masa in enumerate(masalar):
                durum = str(masa.Durum)

                if durum.lower() == "bos":
                    bos += 1
                    renk = SUCCESS_COLOR
                    emoji = "✅"
                    durum_text = "Boş"
                else:
                    dolu += 1
                    renk = DANGER_COLOR
                    emoji = "🔴"
                    durum_text = "Dolu"

                row = index // 5
                col = index % 5

                card = tk.Frame(
                    self.cards_area,
                    bg=CARD_COLOR,
                    highlightbackground=renk,
                    highlightthickness=2,
                    width=170,
                    height=95
                )
                card.grid(row=row, column=col, padx=8, pady=8, sticky="nsew")
                card.pack_propagate(False)

                tk.Label(
                    card,
                    text=f"{emoji} Masa {masa.MasaNo}",
                    bg=CARD_COLOR,
                    fg=renk,
                    font=("Arial", 13, "bold")
                ).pack(anchor="w", padx=12, pady=(10, 0))

                tk.Label(
                    card,
                    text=f"Kapasite: {masa.Kapasite}",
                    bg=CARD_COLOR,
                    fg=TEXT_COLOR,
                    font=("Arial", 10)
                ).pack(anchor="w", padx=12, pady=(6, 0))

                tk.Label(
                    card,
                    text=f"Durum: {durum_text}",
                    bg=CARD_COLOR,
                    fg=MUTED_TEXT,
                    font=("Arial", 10)
                ).pack(anchor="w", padx=12, pady=(3, 0))

                self.tablo.insert(
                    "",
                    "end",
                    values=(masa.MasaID, masa.MasaNo, masa.Kapasite, masa.Durum)
                )

            for i in range(5):
                self.cards_area.columnconfigure(i, weight=1)

            self.lbl_ozet.config(
                text=f"Toplam Masa: {len(masalar)}    |    Boş: {bos}    |    Dolu: {dolu}"
            )

        except Exception as e:
            messagebox.showerror("Hata", f"Masalar listelenemedi:\n{e}")