import tkinter as tk
from tkinter import messagebox
from db import get_connection
from session import set_user
from style import (
    BG_COLOR, CARD_COLOR, PRIMARY_COLOR, TEXT_COLOR, MUTED_TEXT,
    center_window, create_button
)


class LoginPenceresi:
    def __init__(self, root, basarili_callback):
        self.root = root
        self.basarili_callback = basarili_callback

        self.root.title("Giriş Yap")
        center_window(self.root, 400, 390)
        self.root.resizable(False, False)
        self.root.configure(bg=BG_COLOR)

        card = tk.Frame(
            self.root,
            bg=CARD_COLOR,
            highlightbackground="#E5E7EB",
            highlightthickness=1
        )
        card.pack(fill="both", expand=True, padx=30, pady=30)

        tk.Label(
            card,
            text="🍽️",
            bg=CARD_COLOR,
            fg=PRIMARY_COLOR,
            font=("Arial", 36)
        ).pack(pady=(20, 5))

        tk.Label(
            card,
            text="Restoran Rezervasyon",
            bg=CARD_COLOR,
            fg=TEXT_COLOR,
            font=("Arial", 18, "bold")
        ).pack()

        tk.Label(
            card,
            text="Yönetim paneline giriş yap",
            bg=CARD_COLOR,
            fg=MUTED_TEXT,
            font=("Arial", 10)
        ).pack(pady=(5, 18))

        tk.Label(
            card,
            text="Kullanıcı Adı",
            bg=CARD_COLOR,
            fg=TEXT_COLOR,
            font=("Arial", 10, "bold")
        ).pack(anchor="w", padx=40)

        self.entry_kullanici = tk.Entry(card, width=28, font=("Arial", 10))
        self.entry_kullanici.pack(pady=(5, 10))
        self.entry_kullanici.insert(0, "admin")

        tk.Label(
            card,
            text="Şifre",
            bg=CARD_COLOR,
            fg=TEXT_COLOR,
            font=("Arial", 10, "bold")
        ).pack(anchor="w", padx=40)

        self.entry_sifre = tk.Entry(card, width=28, show="*", font=("Arial", 10))
        self.entry_sifre.pack(pady=(5, 16))
        self.entry_sifre.insert(0, "1234")

        create_button(
            card,
            "Giriş Yap",
            self.giris_yap,
            bg=PRIMARY_COLOR,
            width=18
        ).pack()

        self.root.bind("<Return>", lambda event: self.giris_yap())

    def giris_yap(self):
        kullanici = self.entry_kullanici.get().strip()
        sifre = self.entry_sifre.get().strip()

        if kullanici == "" or sifre == "":
            messagebox.showwarning("Uyarı", "Kullanıcı adı ve şifre boş bırakılamaz.")
            return

        try:
            conn = get_connection()
            cursor = conn.cursor()

            cursor.execute("""
                SELECT KullaniciAdi, Rol
                FROM Kullanicilar
                WHERE KullaniciAdi = ?
                  AND Sifre = ?
                  AND Durum = 'Aktif'
            """, kullanici, sifre)

            sonuc = cursor.fetchone()
            conn.close()

            if sonuc:
                set_user(sonuc.KullaniciAdi, sonuc.Rol)
                self.root.destroy()
                self.basarili_callback()
            else:
                messagebox.showerror("Hata", "Kullanıcı adı veya şifre yanlış.")

        except Exception as e:
            messagebox.showerror("Hata", f"Giriş yapılamadı:\n{e}")