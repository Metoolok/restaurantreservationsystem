import tkinter as tk
from tkinter import messagebox

from db import get_connection
from session import get_user
from utils import log_ekle

from style import (
    BG_COLOR,
    CARD_COLOR,
    TEXT_COLOR,
    MUTED_TEXT,
    PRIMARY_COLOR,
    SUCCESS_COLOR,
    DANGER_COLOR,
    center_window,
    create_title,
    create_small_button
)


class SifreDegistirPenceresi:
    def __init__(self, root):
        self.root = root
        self.root.title("Şifre Değiştir")
        center_window(self.root, 420, 370)
        self.root.resizable(False, False)
        self.root.configure(bg=BG_COLOR)

        self.user = get_user()

        container = tk.Frame(self.root, bg=BG_COLOR)
        container.pack(fill="both", expand=True, padx=20, pady=15)

        create_title(
            container,
            "🔐 Şifre Değiştir",
            "Giriş yapan kullanıcının şifresini güncelleyin."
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
            text=f"Kullanıcı: {self.user.get('kullanici_adi')}",
            bg=CARD_COLOR,
            fg=TEXT_COLOR,
            font=("Arial", 11, "bold")
        ).pack(anchor="w", padx=25, pady=(20, 10))

        tk.Label(
            card,
            text="Eski Şifre",
            bg=CARD_COLOR,
            fg=TEXT_COLOR,
            font=("Arial", 10, "bold")
        ).pack(anchor="w", padx=25)

        self.entry_eski = tk.Entry(card, width=30, show="*", font=("Arial", 10))
        self.entry_eski.pack(anchor="w", padx=25, pady=(4, 10))

        tk.Label(
            card,
            text="Yeni Şifre",
            bg=CARD_COLOR,
            fg=TEXT_COLOR,
            font=("Arial", 10, "bold")
        ).pack(anchor="w", padx=25)

        self.entry_yeni = tk.Entry(card, width=30, show="*", font=("Arial", 10))
        self.entry_yeni.pack(anchor="w", padx=25, pady=(4, 10))

        tk.Label(
            card,
            text="Yeni Şifre Tekrar",
            bg=CARD_COLOR,
            fg=TEXT_COLOR,
            font=("Arial", 10, "bold")
        ).pack(anchor="w", padx=25)

        self.entry_yeni_tekrar = tk.Entry(card, width=30, show="*", font=("Arial", 10))
        self.entry_yeni_tekrar.pack(anchor="w", padx=25, pady=(4, 15))

        btn_frame = tk.Frame(card, bg=CARD_COLOR)
        btn_frame.pack(anchor="w", padx=25)

        create_small_button(
            btn_frame,
            "Şifreyi Değiştir",
            self.sifre_degistir,
            bg=SUCCESS_COLOR,
            width=18
        ).grid(row=0, column=0, padx=(0, 8))

        create_small_button(
            btn_frame,
            "Kapat",
            self.root.destroy,
            bg=DANGER_COLOR,
            width=10
        ).grid(row=0, column=1)

        self.root.bind("<Return>", lambda event: self.sifre_degistir())

    def sifre_degistir(self):
        kullanici_adi = self.user.get("kullanici_adi")

        eski_sifre = self.entry_eski.get().strip()
        yeni_sifre = self.entry_yeni.get().strip()
        yeni_sifre_tekrar = self.entry_yeni_tekrar.get().strip()

        if eski_sifre == "" or yeni_sifre == "" or yeni_sifre_tekrar == "":
            messagebox.showwarning("Uyarı", "Tüm alanları doldur.")
            return

        if yeni_sifre != yeni_sifre_tekrar:
            messagebox.showwarning("Uyarı", "Yeni şifreler aynı değil.")
            return

        if len(yeni_sifre) < 4:
            messagebox.showwarning("Uyarı", "Yeni şifre en az 4 karakter olmalı.")
            return

        if eski_sifre == yeni_sifre:
            messagebox.showwarning("Uyarı", "Yeni şifre eski şifreyle aynı olamaz.")
            return

        try:
            conn = get_connection()
            cursor = conn.cursor()

            cursor.execute("""
                EXEC sp_SifreDegistir
                    @KullaniciAdi = ?,
                    @EskiSifre = ?,
                    @YeniSifre = ?
            """, kullanici_adi, eski_sifre, yeni_sifre)

            conn.commit()
            conn.close()

            log_ekle(
                "Şifre Değiştirme",
                f"{kullanici_adi} kullanıcısı şifresini değiştirdi."
            )

            messagebox.showinfo("Başarılı", "Şifre başarıyla değiştirildi.")
            self.root.destroy()

        except Exception as e:
            messagebox.showerror("Hata", f"Şifre değiştirilemedi:\n{e}")