import tkinter as tk
from tkinter import ttk, messagebox
from db import get_connection
from utils import log_ekle
from style import (
    BG_COLOR, CARD_COLOR, TEXT_COLOR, MUTED_TEXT, PRIMARY_COLOR,
    SUCCESS_COLOR, WARNING_COLOR, DANGER_COLOR,
    center_window, create_title, create_small_button, setup_treeview_style
)


class AktifRezervasyonPenceresi:
    def __init__(self, root):
        self.root = root
        self.root.title("Aktif Rezervasyonlar")
        center_window(self.root, 1000, 650)
        self.root.resizable(False, False)
        self.root.configure(bg=BG_COLOR)

        setup_treeview_style()

        self.secilen_rezervasyon_id = None
        self.calisanlar = {}

        container = tk.Frame(self.root, bg=BG_COLOR)
        container.pack(fill="both", expand=True, padx=20, pady=15)

        create_title(
            container,
            "📋 Aktif Rezervasyonlar",
            "Rezervasyonları arayın, güncelleyin, iptal edin veya müşteri ayrıldı işlemini yapın."
        )

        filter_card = tk.Frame(container, bg=CARD_COLOR, highlightbackground="#E5E7EB", highlightthickness=1)
        filter_card.pack(fill="x", pady=(0, 10))

        tk.Label(
            filter_card,
            text="Arama:",
            bg=CARD_COLOR,
            fg=TEXT_COLOR,
            font=("Arial", 9, "bold")
        ).pack(side="left", padx=(12, 5), pady=10)

        self.entry_arama = tk.Entry(filter_card, width=28, font=("Arial", 9))
        self.entry_arama.pack(side="left", padx=5, pady=10)

        create_small_button(filter_card, "Ara", self.aktif_rezervasyonlari_listele, bg=PRIMARY_COLOR, width=9).pack(side="left", padx=5)
        create_small_button(filter_card, "Temizle", self.arama_temizle, bg="#0891B2", width=9).pack(side="left", padx=5)

        form_card = tk.Frame(container, bg=CARD_COLOR, highlightbackground="#E5E7EB", highlightthickness=1)
        form_card.pack(fill="x", pady=(0, 10))

        form_inner = tk.Frame(form_card, bg=CARD_COLOR)
        form_inner.pack(padx=12, pady=12)

        label_style = {"bg": CARD_COLOR, "fg": TEXT_COLOR, "font": ("Arial", 9, "bold")}

        tk.Label(form_inner, text="Geliş Saati", **label_style).grid(row=0, column=0, sticky="w", padx=6)
        self.entry_gelis_saati = tk.Entry(form_inner, width=22, font=("Arial", 9))
        self.entry_gelis_saati.grid(row=1, column=0, padx=6, pady=4)

        tk.Label(form_inner, text="Kişi Sayısı", **label_style).grid(row=0, column=1, sticky="w", padx=6)
        self.entry_kisi_sayisi = tk.Entry(form_inner, width=16, font=("Arial", 9))
        self.entry_kisi_sayisi.grid(row=1, column=1, padx=6, pady=4)

        tk.Label(form_inner, text="Çalışan", **label_style).grid(row=0, column=2, sticky="w", padx=6)
        self.combo_calisan = ttk.Combobox(form_inner, width=25, state="readonly")
        self.combo_calisan.grid(row=1, column=2, padx=6, pady=4)

        btn_frame = tk.Frame(form_inner, bg=CARD_COLOR)
        btn_frame.grid(row=1, column=3, padx=6, pady=4)

        create_small_button(btn_frame, "Güncelle", self.rezervasyon_guncelle, bg=WARNING_COLOR, width=10).grid(row=0, column=0, padx=3)
        create_small_button(btn_frame, "İptal", self.rezervasyon_iptal, bg=DANGER_COLOR, width=10).grid(row=0, column=1, padx=3)
        create_small_button(btn_frame, "Ayrıldı", self.musteri_ayrildi, bg=SUCCESS_COLOR, width=10).grid(row=0, column=2, padx=3)

        self.lbl_secili = tk.Label(
            form_card,
            text="Seçili rezervasyon yok.",
            bg=CARD_COLOR,
            fg=MUTED_TEXT,
            font=("Arial", 9, "bold")
        )
        self.lbl_secili.pack(anchor="w", padx=15, pady=(0, 10))

        table_card = tk.Frame(container, bg=CARD_COLOR, highlightbackground="#E5E7EB", highlightthickness=1)
        table_card.pack(fill="both", expand=True)

        self.tablo = ttk.Treeview(
            table_card,
            columns=("RezervasyonID", "Musteri", "Telefon", "MasaNo", "Kapasite", "Calisan", "Gorev", "GelisSaati", "KisiSayisi", "Durum"),
            show="headings"
        )

        headings = {
            "RezervasyonID": "ID",
            "Musteri": "Müşteri",
            "Telefon": "Telefon",
            "MasaNo": "Masa",
            "Kapasite": "Kap.",
            "Calisan": "Çalışan",
            "Gorev": "Görev",
            "GelisSaati": "Geliş Saati",
            "KisiSayisi": "Kişi",
            "Durum": "Durum"
        }

        widths = {
            "RezervasyonID": 45,
            "Musteri": 120,
            "Telefon": 105,
            "MasaNo": 55,
            "Kapasite": 55,
            "Calisan": 120,
            "Gorev": 80,
            "GelisSaati": 135,
            "KisiSayisi": 50,
            "Durum": 70
        }

        for col, text in headings.items():
            self.tablo.heading(col, text=text)
            self.tablo.column(col, width=widths[col], anchor="center")

        self.tablo.pack(padx=12, pady=12, fill="both", expand=True)
        self.tablo.bind("<ButtonRelease-1>", self.tablo_secildi)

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

            values = []

            for c in cursor.fetchall():
                gorunen = f"{c.CalisanID} - {c.Ad} {c.Soyad} ({c.Gorev})"
                self.calisanlar[gorunen] = c.CalisanID
                values.append(gorunen)

            self.combo_calisan["values"] = values

            if values:
                self.combo_calisan.current(0)

            conn.close()

        except Exception as e:
            messagebox.showerror("Hata", f"Çalışanlar yüklenemedi:\n{e}")

    def aktif_rezervasyonlari_listele(self):
        for item in self.tablo.get_children():
            self.tablo.delete(item)

        arama = self.entry_arama.get().strip()

        try:
            conn = get_connection()
            cursor = conn.cursor()

            if arama == "":
                cursor.execute("""
                    SELECT 
                        RezervasyonID,
                        MusteriAdSoyad,
                        Telefon,
                        MasaNo,
                        Kapasite,
                        CalisanAdSoyad,
                        Gorev,
                        GelisSaati,
                        KisiSayisi,
                        Durum
                    FROM vw_AktifRezervasyonlar
                    ORDER BY RezervasyonID DESC
                """)
            else:
                cursor.execute("""
                    SELECT 
                        RezervasyonID,
                        MusteriAdSoyad,
                        Telefon,
                        MasaNo,
                        Kapasite,
                        CalisanAdSoyad,
                        Gorev,
                        GelisSaati,
                        KisiSayisi,
                        Durum
                    FROM vw_AktifRezervasyonlar
                    WHERE MusteriAdSoyad LIKE ?
                       OR Telefon LIKE ?
                       OR CAST(MasaNo AS NVARCHAR) LIKE ?
                    ORDER BY RezervasyonID DESC
                """, f"%{arama}%", f"%{arama}%", f"%{arama}%")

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
                        r.Gorev,
                        r.GelisSaati,
                        r.KisiSayisi,
                        r.Durum
                    )
                )

            conn.close()

        except Exception as e:
            messagebox.showerror("Hata", f"Aktif rezervasyonlar listelenemedi:\n{e}")

    def tablo_secildi(self, event):
        secilen = self.tablo.focus()

        if not secilen:
            return

        d = self.tablo.item(secilen, "values")

        if not d:
            return

        self.secilen_rezervasyon_id = d[0]

        self.entry_gelis_saati.delete(0, tk.END)
        self.entry_gelis_saati.insert(0, d[7])

        self.entry_kisi_sayisi.delete(0, tk.END)
        self.entry_kisi_sayisi.insert(0, d[8])

        self.lbl_secili.config(
            text=f"Seçili Rezervasyon ID: {self.secilen_rezervasyon_id} | Müşteri: {d[1]}"
        )

    def rezervasyon_guncelle(self):
        if self.secilen_rezervasyon_id is None:
            messagebox.showwarning("Uyarı", "Güncellenecek rezervasyonu seç.")
            return

        gelis_saati = self.entry_gelis_saati.get().strip()
        kisi_sayisi = self.entry_kisi_sayisi.get().strip()
        secili_calisan = self.combo_calisan.get().strip()
        calisan_id = self.calisanlar.get(secili_calisan)

        if gelis_saati == "" or kisi_sayisi == "":
            messagebox.showwarning("Uyarı", "Geliş saati ve kişi sayısı boş olamaz.")
            return

        try:
            kisi_sayisi = int(kisi_sayisi)

            conn = get_connection()
            cursor = conn.cursor()

            cursor.execute("""
                EXEC sp_RezervasyonGuncelle
                    @RezervasyonID = ?,
                    @GelisSaati = ?,
                    @KisiSayisi = ?,
                    @CalisanID = ?
            """, self.secilen_rezervasyon_id, gelis_saati, kisi_sayisi, calisan_id)

            conn.commit()
            conn.close()

            log_ekle(
                "Rezervasyon Güncelleme",
                f"Rezervasyon ID {self.secilen_rezervasyon_id} güncellendi."
            )

            messagebox.showinfo("Başarılı", "Rezervasyon güncellendi.")
            self.temizle_secim()
            self.aktif_rezervasyonlari_listele()

        except ValueError:
            messagebox.showerror("Hata", "Kişi sayısı sayı olmalı.")
        except Exception as e:
            messagebox.showerror("Hata", f"Rezervasyon güncellenemedi:\n{e}")

    def rezervasyon_iptal(self):
        if self.secilen_rezervasyon_id is None:
            messagebox.showwarning("Uyarı", "İptal edilecek rezervasyonu seç.")
            return

        if not messagebox.askyesno("Onay", "Rezervasyon iptal edilsin mi?"):
            return

        try:
            conn = get_connection()
            cursor = conn.cursor()

            cursor.execute(
                "EXEC sp_RezervasyonIptalEt @RezervasyonID = ?",
                self.secilen_rezervasyon_id
            )

            conn.commit()
            conn.close()

            log_ekle(
                "Rezervasyon İptal",
                f"Rezervasyon ID {self.secilen_rezervasyon_id} iptal edildi."
            )

            messagebox.showinfo("Başarılı", "Rezervasyon iptal edildi.")
            self.temizle_secim()
            self.aktif_rezervasyonlari_listele()

        except Exception as e:
            messagebox.showerror("Hata", f"Rezervasyon iptal edilemedi:\n{e}")

    def musteri_ayrildi(self):
        if self.secilen_rezervasyon_id is None:
            messagebox.showwarning("Uyarı", "Ayrılacak müşterinin rezervasyonunu seç.")
            return

        if not messagebox.askyesno("Onay", "Müşteri ayrıldı olarak işaretlensin mi?"):
            return

        try:
            conn = get_connection()
            cursor = conn.cursor()

            cursor.execute(
                "EXEC sp_MusteriAyrildi @RezervasyonID = ?",
                self.secilen_rezervasyon_id
            )

            conn.commit()
            conn.close()

            log_ekle(
                "Müşteri Ayrıldı",
                f"Rezervasyon ID {self.secilen_rezervasyon_id} tamamlandı ve masa boşaltıldı."
            )

            messagebox.showinfo("Başarılı", "Müşteri ayrıldı. Masa boşaltıldı.")
            self.temizle_secim()
            self.aktif_rezervasyonlari_listele()

        except Exception as e:
            messagebox.showerror("Hata", f"İşlem yapılamadı:\n{e}")

    def arama_temizle(self):
        self.entry_arama.delete(0, tk.END)
        self.aktif_rezervasyonlari_listele()

    def temizle_secim(self):
        self.secilen_rezervasyon_id = None
        self.entry_gelis_saati.delete(0, tk.END)
        self.entry_kisi_sayisi.delete(0, tk.END)
        self.lbl_secili.config(text="Seçili rezervasyon yok.")