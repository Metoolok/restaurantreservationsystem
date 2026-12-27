import tkinter as tk
from tkinter import ttk, messagebox
from db import get_connection
from utils import telefon_gecerli_mi, log_ekle
from style import (
    BG_COLOR, CARD_COLOR, TEXT_COLOR, PRIMARY_COLOR,
    SUCCESS_COLOR, WARNING_COLOR, center_window,
    create_title, create_small_button, setup_treeview_style
)


class MusteriPenceresi:
    def __init__(self, root):
        self.root = root
        self.root.title("Müşteri Yönetimi")
        center_window(self.root, 850, 560)
        self.root.resizable(False, False)
        self.root.configure(bg=BG_COLOR)

        setup_treeview_style()

        self.secilen_musteri_id = None

        container = tk.Frame(self.root, bg=BG_COLOR)
        container.pack(fill="both", expand=True, padx=20, pady=15)

        create_title(
            container,
            "👥 Müşteri Yönetimi",
            "Müşteri ekleyin, listeleyin ve bilgilerini güncelleyin."
        )

        form_card = tk.Frame(container, bg=CARD_COLOR, highlightbackground="#E5E7EB", highlightthickness=1)
        form_card.pack(fill="x", pady=(0, 12))

        form_inner = tk.Frame(form_card, bg=CARD_COLOR)
        form_inner.pack(padx=15, pady=15)

        label_style = {"bg": CARD_COLOR, "fg": TEXT_COLOR, "font": ("Arial", 9, "bold")}

        tk.Label(form_inner, text="Ad", **label_style).grid(row=0, column=0, sticky="w", padx=6, pady=4)
        self.entry_ad = tk.Entry(form_inner, width=22, font=("Arial", 9))
        self.entry_ad.grid(row=1, column=0, padx=6, pady=4)

        tk.Label(form_inner, text="Soyad", **label_style).grid(row=0, column=1, sticky="w", padx=6, pady=4)
        self.entry_soyad = tk.Entry(form_inner, width=22, font=("Arial", 9))
        self.entry_soyad.grid(row=1, column=1, padx=6, pady=4)

        tk.Label(form_inner, text="Telefon", **label_style).grid(row=0, column=2, sticky="w", padx=6, pady=4)
        self.entry_telefon = tk.Entry(form_inner, width=22, font=("Arial", 9))
        self.entry_telefon.grid(row=1, column=2, padx=6, pady=4)

        tk.Label(form_inner, text="Arama", **label_style).grid(row=2, column=0, sticky="w", padx=6, pady=4)
        self.entry_arama = tk.Entry(form_inner, width=22, font=("Arial", 9))
        self.entry_arama.grid(row=3, column=0, padx=6, pady=4)

        btn_frame = tk.Frame(form_inner, bg=CARD_COLOR)
        btn_frame.grid(row=4, column=0, columnspan=3, pady=(12, 0))

        create_small_button(btn_frame, "Ekle", self.musteri_ekle, bg=SUCCESS_COLOR, width=12).grid(row=0, column=0, padx=5)
        create_small_button(btn_frame, "Güncelle", self.musteri_guncelle, bg=WARNING_COLOR, width=12).grid(row=0, column=1, padx=5)
        create_small_button(btn_frame, "Ara", self.musterileri_listele, bg="#0891B2", width=12).grid(row=0, column=2, padx=5)
        create_small_button(btn_frame, "Temizle", self.form_temizle, bg=PRIMARY_COLOR, width=12).grid(row=0, column=3, padx=5)

        table_card = tk.Frame(container, bg=CARD_COLOR, highlightbackground="#E5E7EB", highlightthickness=1)
        table_card.pack(fill="both", expand=True)

        self.tablo = ttk.Treeview(
            table_card,
            columns=("MusteriID", "Ad", "Soyad", "Telefon", "KayitTarihi"),
            show="headings"
        )

        headings = {
            "MusteriID": "ID",
            "Ad": "Ad",
            "Soyad": "Soyad",
            "Telefon": "Telefon",
            "KayitTarihi": "Kayıt Tarihi"
        }

        widths = {
            "MusteriID": 60,
            "Ad": 130,
            "Soyad": 130,
            "Telefon": 130,
            "KayitTarihi": 180
        }

        for col, text in headings.items():
            self.tablo.heading(col, text=text)
            self.tablo.column(col, width=widths[col], anchor="center")

        self.tablo.pack(padx=12, pady=12, fill="both", expand=True)
        self.tablo.bind("<ButtonRelease-1>", self.tablo_secildi)

        self.musterileri_listele()

    def musterileri_listele(self):
        for item in self.tablo.get_children():
            self.tablo.delete(item)

        arama = self.entry_arama.get().strip() if hasattr(self, "entry_arama") else ""

        try:
            conn = get_connection()
            cursor = conn.cursor()

            if arama == "":
                cursor.execute("""
                    SELECT MusteriID, Ad, Soyad, Telefon, KayitTarihi
                    FROM Musteriler
                    ORDER BY MusteriID DESC
                """)
            else:
                cursor.execute("""
                    SELECT MusteriID, Ad, Soyad, Telefon, KayitTarihi
                    FROM Musteriler
                    WHERE Ad LIKE ?
                       OR Soyad LIKE ?
                       OR Telefon LIKE ?
                    ORDER BY MusteriID DESC
                """, f"%{arama}%", f"%{arama}%", f"%{arama}%")

            for m in cursor.fetchall():
                self.tablo.insert(
                    "",
                    "end",
                    values=(m.MusteriID, m.Ad, m.Soyad, m.Telefon, m.KayitTarihi)
                )

            conn.close()

        except Exception as e:
            messagebox.showerror("Hata", f"Müşteriler listelenemedi:\n{e}")

    def musteri_ekle(self):
        ad = self.entry_ad.get().strip()
        soyad = self.entry_soyad.get().strip()
        telefon = self.entry_telefon.get().strip()

        if ad == "" or soyad == "" or telefon == "":
            messagebox.showwarning("Uyarı", "Ad, soyad ve telefon boş bırakılamaz.")
            return

        if not telefon_gecerli_mi(telefon):
            messagebox.showwarning(
                "Telefon Hatası",
                "Telefon 05 ile başlamalı, 11 haneli olmalı ve sadece rakam içermeli.\nÖrnek: 05551234567"
            )
            return

        try:
            conn = get_connection()
            cursor = conn.cursor()

            cursor.execute("""
                INSERT INTO Musteriler (Ad, Soyad, Telefon)
                VALUES (?, ?, ?)
            """, ad, soyad, telefon)

            conn.commit()
            conn.close()

            log_ekle(
                "Müşteri Ekleme",
                f"{ad} {soyad} isimli müşteri eklendi."
            )

            messagebox.showinfo("Başarılı", "Müşteri eklendi.")
            self.form_temizle()
            self.musterileri_listele()

        except Exception as e:
            messagebox.showerror("Hata", f"Müşteri eklenemedi:\n{e}")

    def musteri_guncelle(self):
        if self.secilen_musteri_id is None:
            messagebox.showwarning("Uyarı", "Lütfen güncellenecek müşteriyi seç.")
            return

        ad = self.entry_ad.get().strip()
        soyad = self.entry_soyad.get().strip()
        telefon = self.entry_telefon.get().strip()

        if ad == "" or soyad == "" or telefon == "":
            messagebox.showwarning("Uyarı", "Boş alan bırakma.")
            return

        if not telefon_gecerli_mi(telefon):
            messagebox.showwarning(
                "Telefon Hatası",
                "Telefon 05 ile başlamalı, 11 haneli olmalı ve sadece rakam içermeli.\nÖrnek: 05551234567"
            )
            return

        try:
            conn = get_connection()
            cursor = conn.cursor()

            cursor.execute("""
                EXEC sp_MusteriGuncelle
                    @MusteriID = ?,
                    @Ad = ?,
                    @Soyad = ?,
                    @Telefon = ?
            """, self.secilen_musteri_id, ad, soyad, telefon)

            conn.commit()
            conn.close()

            log_ekle(
                "Müşteri Güncelleme",
                f"Müşteri ID {self.secilen_musteri_id} güncellendi."
            )

            messagebox.showinfo("Başarılı", "Müşteri güncellendi.")
            self.form_temizle()
            self.musterileri_listele()

        except Exception as e:
            messagebox.showerror("Hata", f"Müşteri güncellenemedi:\n{e}")

    def tablo_secildi(self, event):
        secilen = self.tablo.focus()

        if not secilen:
            return

        degerler = self.tablo.item(secilen, "values")

        if not degerler:
            return

        self.secilen_musteri_id = degerler[0]

        self.entry_ad.delete(0, tk.END)
        self.entry_ad.insert(0, degerler[1])

        self.entry_soyad.delete(0, tk.END)
        self.entry_soyad.insert(0, degerler[2])

        self.entry_telefon.delete(0, tk.END)
        self.entry_telefon.insert(0, degerler[3])

    def form_temizle(self):
        self.secilen_musteri_id = None
        self.entry_ad.delete(0, tk.END)
        self.entry_soyad.delete(0, tk.END)
        self.entry_telefon.delete(0, tk.END)
        self.entry_arama.delete(0, tk.END)