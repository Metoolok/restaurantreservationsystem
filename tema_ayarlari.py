import json
import tkinter as tk
from tkinter import ttk, messagebox
from style import THEME_PATH, tema_oku, BG_COLOR, CARD_COLOR, TEXT_COLOR, PRIMARY_COLOR, center_window, create_title, create_small_button


class TemaAyarlariPenceresi:
    def __init__(self, root):
        self.root = root
        self.root.title("Tema Ayarları")
        center_window(self.root, 420, 300)
        self.root.resizable(False, False)
        self.root.configure(bg=BG_COLOR)

        container = tk.Frame(self.root, bg=BG_COLOR)
        container.pack(fill="both", expand=True, padx=20, pady=15)

        create_title(
            container,
            "🎨 Tema Ayarları",
            "Uygulama renk temasını seçin."
        )

        card = tk.Frame(
            container,
            bg=CARD_COLOR,
            highlightbackground="#E5E7EB",
            highlightthickness=1
        )
        card.pack(fill="both", expand=True, pady=10)

        tk.Label(
            card,
            text="Tema Seç",
            bg=CARD_COLOR,
            fg=TEXT_COLOR,
            font=("Arial", 11, "bold")
        ).pack(anchor="w", padx=20, pady=(20, 5))

        self.combo_tema = ttk.Combobox(
            card,
            values=["Mavi", "Yesil", "Mor", "Koyu"],
            state="readonly",
            width=25
        )
        self.combo_tema.pack(anchor="w", padx=20, pady=5)
        self.combo_tema.set(tema_oku())

        create_small_button(
            card,
            "Temayı Kaydet",
            self.temayi_kaydet,
            bg=PRIMARY_COLOR,
            width=18
        ).pack(anchor="w", padx=20, pady=20)

    def temayi_kaydet(self):
        tema = self.combo_tema.get()

        try:
            with open(THEME_PATH, "w", encoding="utf-8") as file:
                json.dump({"tema": tema}, file, ensure_ascii=False, indent=4)

            messagebox.showinfo(
                "Başarılı",
                "Tema kaydedildi. Tam uygulanması için programı kapatıp tekrar aç."
            )

        except Exception as e:
            messagebox.showerror("Hata", f"Tema kaydedilemedi:\n{e}")