import tkinter as tk
from datetime import datetime
from tkinter import ttk, messagebox
from db import get_connection
from utils import telefon_gecerli_mi, log_ekle
from style import (
    BG_COLOR, CARD_COLOR, TEXT_COLOR, MUTED_TEXT,
    PRIMARY_COLOR, SUCCESS_COLOR, WARNING_COLOR,
    center_window, create_title, create_small_button, setup_treeview_style
)


class RezervasyonPenceresi:
    def __init__(self, root):
        self.root = root
        self.root.title("Rezervasyon Yap")
        center_window(self.root, 950, 620)
        self.root.resizable(False, False)
        self.root.configure(bg=BG_COLOR)

        setup_treeview_style()

        self.calisanlar = {}

        container = tk.Frame(self.root, bg=BG_COLOR)
        container.pack(fill="both", expand=True, padx=20, pady=15)

        create_title(
            container,
            "➕ Rezervasyon Yap",
            "Müşteri bilgilerini girin, sistem uygun masayı otomatik seçsin."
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

        tk.Label(form_inner, text="Kişi Sayısı", **label_style).grid(row=2, column=0, sticky="w", padx=6, pady=4)
        self.entry_kisi_sayisi = tk.Entry(form_inner, width=22, font=("Arial", 9))
        self.entry_kisi_sayisi.grid(row=3, column=0, padx=6, pady=4)

        tk.Label(form_inner, text="Geliş Saati", **label_style).grid(row=2, column=1, sticky="w", padx=6, pady=4)
        self.entry_gelis_saati = tk.Entry(form_inner, width=22, font=("Arial", 9))
        self.entry_gelis_saati.grid(row=3, column=1, padx=6, pady=4)
        self.entry_gelis_saati.insert(0, datetime.now().strftime("%Y-%m-%d %H:%M:00"))

        tk.Label(form_inner, text="Çalışan", **label_style).grid(row=2, column=2, sticky="w", padx=6, pady=4)
        self.combo_calisan = ttk.Combobox(form_inner, width=20, state="readonly")
        self.combo_calisan.grid(row=3, column=2, padx=6, pady=4)

        btn_frame = tk.Frame(form_inner, bg=CARD_COLOR)
        btn_frame.grid(row=4, column=0, columnspan=3, pady=(12, 0))

        create_small_button(btn_frame, "Uygun Masa Bul", self.uygun_masa_bul, bg=WARNING_COLOR, width=16).grid(row=0, column=0, padx=5)
        create_small_button(btn_frame, "Rezervasyon Yap", self.rezervasyon_yap, bg=SUCCESS_COLOR, width=16).grid(row=0, column=1, padx=5)
        create_small_button(btn_frame, "Temizle", self.form_temizle, bg=PRIMARY_COLOR, width=16).grid(row=0, column=2, padx=5)

        self.lbl_masa_bilgi = tk.Label(
            form_card,
            text="Uygun masa bilgisi burada görünecek.",
            bg=CARD_COLOR,
            fg=MUTED_TEXT,
            font=("Arial", 10, "bold")
        )
        self.lbl_masa_bilgi.pack(pady=(0, 12))

        table_card = tk.Frame(container, bg=CARD_COLOR, highlightbackground="#E5E7EB", highlightthickness=1)
        table_card.pack(fill="both", expand=True)

        tk.Label(
            table_card,
            text="Aktif Rezervasyonlar",
            bg=CARD_COLOR,
            fg=TEXT_COLOR,
            font=("Arial", 12, "bold")
        ).pack(anchor="w", padx=12, pady=(10, 0))

        self.tablo = ttk.Treeview(
            table_card,
            columns=("RezervasyonID", "Musteri", "Telefon", "MasaNo", "Kapasite", "Calisan", "GelisSaati", "KisiSayisi", "Durum"),
            show="headings"
        )

        headings = {
            "RezervasyonID": "ID",
            "Musteri": "Müşteri",
            "Telefon": "Telefon",
            "MasaNo": "Masa",
            "Kapasite": "Kapasite",
            "Calisan": "Çalışan",
            "GelisSaati": "Geliş Saati",
            "KisiSayisi": "Kişi",
            "Durum": "Durum"
        }

        widths = {
            "RezervasyonID": 45,
            "Musteri": 120,
            "Telefon": 105,
            "MasaNo": 60,
            "Kapasite": 70,
            "Calisan": 120,
            "GelisSaati": 140,
            "KisiSayisi": 55,
            "Durum": 70
        }

        for col, text in headings.items():
            self.tablo.heading(col, text=text)
            self.tablo.column(col, width=widths[col], anchor="center")

        self.tablo.pack(padx=12, pady=12, fill="both", expand=True)

        self.calisanlari_yukle()
        self.aktif_rezervasyonlari_listele()

    def calisanlari_yukle(self):
        try:
            conn = get_connection()
            cursor = conn.cursor()

            cursor.execute("""
                SELECT CalisanID, Ad, Soyad, Gorev
                FROM Calisanlar
                WHERE Durum = 'Aktif'
                ORDER BY CalisanID ASC
            """)

            combo_values = []

            for c in cursor.fetchall():
                gorunen = f"{c.CalisanID} - {c.Ad} {c.Soyad} ({c.Gorev})"
                self.calisanlar[gorunen] = c.CalisanID
                combo_values.append(gorunen)

            self.combo_calisan["values"] = combo_values

            if combo_values:
                self.combo_calisan.current(0)

            conn.close()

        except Exception as e:
            messagebox.showerror("Hata", f"Çalışanlar yüklenemedi:\n{e}")

    def uygun_masa_bul(self):
        kisi_sayisi = self.entry_kisi_sayisi.get().strip()

        if kisi_sayisi == "":
            messagebox.showwarning("Uyarı", "Kişi sayısı gir.")
            return

        try:
            kisi_sayisi = int(kisi_sayisi)

            if kisi_sayisi <= 0:
                messagebox.showwarning("Uyarı", "Kişi sayısı 1 veya daha büyük olmalı.")
                return

            conn = get_connection()
            cursor = conn.cursor()

            cursor.execute("EXEC sp_UygunMasaBul @KisiSayisi = ?", kisi_sayisi)

            masa = cursor.fetchone()
            conn.close()

            if masa:
                self.lbl_masa_bilgi.config(
                    text=f"✅ Uygun Masa: Masa No {masa.MasaNo} | Kapasite: {masa.Kapasite} | Durum: {masa.Durum}",
                    fg=SUCCESS_COLOR
                )
            else:
                self.lbl_masa_bilgi.config(
                    text="❌ Uygun boş masa bulunamadı.",
                    fg="#DC2626"
                )

        except ValueError:
            messagebox.showerror("Hata", "Kişi sayısı sayı olmalı.")
        except Exception as e:
            messagebox.showerror("Hata", f"Uygun masa bulunamadı:\n{e}")

    def rezervasyon_yap(self):
        ad = self.entry_ad.get().strip()
        soyad = self.entry_soyad.get().strip()
        telefon = self.entry_telefon.get().strip()
        kisi_sayisi = self.entry_kisi_sayisi.get().strip()
        gelis_saati = self.entry_gelis_saati.get().strip()
        secili_calisan = self.combo_calisan.get().strip()

        if ad == "" or soyad == "" or telefon == "" or kisi_sayisi == "" or gelis_saati == "":
            messagebox.showwarning("Uyarı", "Tüm müşteri ve rezervasyon alanlarını doldur.")
            return

        if not telefon_gecerli_mi(telefon):
            messagebox.showwarning(
                "Telefon Hatası",
                "Telefon 05 ile başlamalı, 11 haneli olmalı ve sadece rakam içermeli.\nÖrnek: 05551234567"
            )
            return

        try:
            kisi_sayisi = int(kisi_sayisi)

            if kisi_sayisi <= 0:
                messagebox.showwarning("Uyarı", "Kişi sayısı 1 veya daha büyük olmalı.")
                return

            calisan_id = self.calisanlar.get(secili_calisan)

            conn = get_connection()
            cursor = conn.cursor()

            cursor.execute("""
                EXEC sp_RezervasyonEkle
                    @Ad = ?,
                    @Soyad = ?,
                    @Telefon = ?,
                    @GelisSaati = ?,
                    @KisiSayisi = ?,
                    @CalisanID = ?
            """, ad, soyad, telefon, gelis_saati, kisi_sayisi, calisan_id)

            conn.commit()
            conn.close()

            log_ekle(
                "Rezervasyon Ekleme",
                f"{ad} {soyad} için {kisi_sayisi} kişilik rezervasyon oluşturuldu."
            )

            messagebox.showinfo("Başarılı", "Rezervasyon oluşturuldu.")
            self.form_temizle()
            self.aktif_rezervasyonlari_listele()

        except ValueError:
            messagebox.showerror("Hata", "Kişi sayısı sayı olmalı.")
        except Exception as e:
            messagebox.showerror("Hata", f"Rezervasyon oluşturulamadı:\n{e}")

    def aktif_rezervasyonlari_listele(self):
        for item in self.tablo.get_children():
            self.tablo.delete(item)

        try:
            conn = get_connection()
            cursor = conn.cursor()

            cursor.execute("""
                SELECT 
                    RezervasyonID,
                    MusteriAdSoyad,
                    Telefon,
                    MasaNo,
                    Kapasite,
                    CalisanAdSoyad,
                    GelisSaati,
                    KisiSayisi,
                    Durum
                FROM vw_AktifRezervasyonlar
                ORDER BY RezervasyonID DESC
            """)

            for r in cursor.fetchall():
                self.tablo.insert(
                    "",
                    "end",
                    values=(
                        r.RezervasyonID,
                        r.MusteriAdSoyad,
                        r.Telefon,
                        r.MasaNo,
                        r.Kapasite,
                        r.CalisanAdSoyad,
                        r.GelisSaati,
                        r.KisiSayisi,
                        r.Durum
                    )
                )

            conn.close()

        except Exception as e:
            messagebox.showerror("Hata", f"Aktif rezervasyonlar listelenemedi:\n{e}")

    def form_temizle(self):
        self.entry_ad.delete(0, tk.END)
        self.entry_soyad.delete(0, tk.END)
        self.entry_telefon.delete(0, tk.END)
        self.entry_kisi_sayisi.delete(0, tk.END)
        self.entry_gelis_saati.delete(0, tk.END)
        self.entry_gelis_saati.insert(0, datetime.now().strftime("%Y-%m-%d %H:%M:00"))
        self.lbl_masa_bilgi.config(
            text="Uygun masa bilgisi burada görünecek.",
            fg=MUTED_TEXT
        )

        if self.combo_calisan["values"]:
            self.combo_calisan.current(0)
