import tkinter as tk
from tkinter import ttk, messagebox
from db import get_connection
from style import (
    BG_COLOR, CARD_COLOR, TEXT_COLOR, PRIMARY_COLOR,
    SUCCESS_COLOR, WARNING_COLOR, DANGER_COLOR,
    center_window, create_title, create_small_button, setup_treeview_style
)


class CalisanPenceresi:
    def __init__(self, root):
        self.root = root
        self.root.title("Çalışan Yönetimi")
        center_window(self.root, 1050, 700)
        self.root.resizable(False, False)
        self.root.configure(bg=BG_COLOR)

        setup_treeview_style()

        self.secilen_calisan_id = None

        container = tk.Frame(self.root, bg=BG_COLOR)
        container.pack(fill="both", expand=True, padx=25, pady=20)

        create_title(
            container,
            "👨‍🍳 Çalışan Yönetimi",
            "Çalışan ekleyin, güncelleyin ve pasif hale getirin."
        )

        form_card = tk.Frame(container, bg=CARD_COLOR, highlightbackground="#E5E7EB", highlightthickness=1)
        form_card.pack(fill="x", pady=(0, 15))

        form_inner = tk.Frame(form_card, bg=CARD_COLOR)
        form_inner.pack(padx=18, pady=18)

        label_style = {"bg": CARD_COLOR, "fg": TEXT_COLOR, "font": ("Arial", 10, "bold")}

        tk.Label(form_inner, text="Ad", **label_style).grid(row=0, column=0, sticky="w", padx=8, pady=5)
        self.entry_ad = tk.Entry(form_inner, width=22, font=("Arial", 10))
        self.entry_ad.grid(row=1, column=0, padx=8, pady=5)

        tk.Label(form_inner, text="Soyad", **label_style).grid(row=0, column=1, sticky="w", padx=8, pady=5)
        self.entry_soyad = tk.Entry(form_inner, width=22, font=("Arial", 10))
        self.entry_soyad.grid(row=1, column=1, padx=8, pady=5)

        tk.Label(form_inner, text="Telefon", **label_style).grid(row=0, column=2, sticky="w", padx=8, pady=5)
        self.entry_telefon = tk.Entry(form_inner, width=22, font=("Arial", 10))
        self.entry_telefon.grid(row=1, column=2, padx=8, pady=5)

        tk.Label(form_inner, text="Görev", **label_style).grid(row=0, column=3, sticky="w", padx=8, pady=5)
        self.combo_gorev = ttk.Combobox(
            form_inner,
            values=["Garson", "Sef", "Temizlikci", "Bulasikci"],
            width=20,
            state="readonly"
        )
        self.combo_gorev.grid(row=1, column=3, padx=8, pady=5)

        tk.Label(form_inner, text="Maaş", **label_style).grid(row=2, column=0, sticky="w", padx=8, pady=5)
        self.entry_maas = tk.Entry(form_inner, width=22, font=("Arial", 10))
        self.entry_maas.grid(row=3, column=0, padx=8, pady=5)

        tk.Label(form_inner, text="Durum", **label_style).grid(row=2, column=1, sticky="w", padx=8, pady=5)
        self.combo_durum = ttk.Combobox(
            form_inner,
            values=["Aktif", "Pasif"],
            width=20,
            state="readonly"
        )
        self.combo_durum.grid(row=3, column=1, padx=8, pady=5)
        self.combo_durum.set("Aktif")

        btn_frame = tk.Frame(form_inner, bg=CARD_COLOR)
        btn_frame.grid(row=4, column=0, columnspan=4, pady=(15, 0))

        create_small_button(btn_frame, "Ekle", self.calisan_ekle, bg=SUCCESS_COLOR, width=13).grid(row=0, column=0, padx=5)
        create_small_button(btn_frame, "Güncelle", self.calisan_guncelle, bg=WARNING_COLOR, width=13).grid(row=0, column=1, padx=5)
        create_small_button(btn_frame, "Pasif Yap", self.calisan_pasif_yap, bg=DANGER_COLOR, width=13).grid(row=0, column=2, padx=5)
        create_small_button(btn_frame, "Temizle", self.form_temizle, bg=PRIMARY_COLOR, width=13).grid(row=0, column=3, padx=5)
        create_small_button(btn_frame, "Liste Yenile", self.calisanlari_listele, bg="#0891B2", width=13).grid(row=0, column=4, padx=5)

        table_card = tk.Frame(container, bg=CARD_COLOR, highlightbackground="#E5E7EB", highlightthickness=1)
        table_card.pack(fill="both", expand=True)

        self.tablo = ttk.Treeview(
            table_card,
            columns=("CalisanID", "Ad", "Soyad", "Telefon", "Gorev", "Maas", "Durum"),
            show="headings"
        )

        headings = {
            "CalisanID": "ID",
            "Ad": "Ad",
            "Soyad": "Soyad",
            "Telefon": "Telefon",
            "Gorev": "Görev",
            "Maas": "Maaş",
            "Durum": "Durum"
        }

        widths = {
            "CalisanID": 60,
            "Ad": 130,
            "Soyad": 130,
            "Telefon": 140,
            "Gorev": 120,
            "Maas": 110,
            "Durum": 100
        }

        for col, text in headings.items():
            self.tablo.heading(col, text=text)
            self.tablo.column(col, width=widths[col], anchor="center")

        self.tablo.pack(padx=15, pady=15, fill="both", expand=True)
        self.tablo.bind("<ButtonRelease-1>", self.tablo_secildi)

        self.calisanlari_listele()

    def calisanlari_listele(self):
        for item in self.tablo.get_children():
            self.tablo.delete(item)

        try:
            conn = get_connection()
            cursor = conn.cursor()

            cursor.execute("""
                SELECT CalisanID, Ad, Soyad, Telefon, Gorev, Maas, Durum
                FROM Calisanlar
                ORDER BY CalisanID ASC
            """)

            for c in cursor.fetchall():
                self.tablo.insert(
                    "",
                    "end",
                    values=(c.CalisanID, c.Ad, c.Soyad, c.Telefon, c.Gorev, c.Maas, c.Durum)
                )

            conn.close()

        except Exception as e:
            messagebox.showerror("Hata", f"Çalışanlar listelenemedi:\n{e}")

    def calisan_ekle(self):
        ad = self.entry_ad.get().strip()
        soyad = self.entry_soyad.get().strip()
        telefon = self.entry_telefon.get().strip()
        gorev = self.combo_gorev.get().strip()
        maas = self.entry_maas.get().strip()

        if ad == "" or soyad == "" or gorev == "" or maas == "":
            messagebox.showwarning("Uyarı", "Ad, soyad, görev ve maaş boş bırakılamaz.")
            return

        try:
            maas = float(maas)

            conn = get_connection()
            cursor = conn.cursor()

            cursor.execute("""
                EXEC sp_CalisanEkle
                    @Ad = ?,
                    @Soyad = ?,
                    @Telefon = ?,
                    @Gorev = ?,
                    @Maas = ?
            """, ad, soyad, telefon, gorev, maas)

            conn.commit()
            conn.close()

            messagebox.showinfo("Başarılı", "Çalışan eklendi.")
            self.form_temizle()
            self.calisanlari_listele()

        except ValueError:
            messagebox.showerror("Hata", "Maaş sayısal olmalı.")
        except Exception as e:
            messagebox.showerror("Hata", f"Çalışan eklenemedi:\n{e}")

    def calisan_guncelle(self):
        if self.secilen_calisan_id is None:
            messagebox.showwarning("Uyarı", "Lütfen güncellenecek çalışanı seç.")
            return

        ad = self.entry_ad.get().strip()
        soyad = self.entry_soyad.get().strip()
        telefon = self.entry_telefon.get().strip()
        gorev = self.combo_gorev.get().strip()
        maas = self.entry_maas.get().strip()
        durum = self.combo_durum.get().strip()

        if ad == "" or soyad == "" or gorev == "" or maas == "" or durum == "":
            messagebox.showwarning("Uyarı", "Boş alan bırakma.")
            return

        try:
            maas = float(maas)

            conn = get_connection()
            cursor = conn.cursor()

            cursor.execute("""
                EXEC sp_CalisanGuncelle
                    @CalisanID = ?,
                    @Ad = ?,
                    @Soyad = ?,
                    @Telefon = ?,
                    @Gorev = ?,
                    @Maas = ?,
                    @Durum = ?
            """, self.secilen_calisan_id, ad, soyad, telefon, gorev, maas, durum)

            conn.commit()
            conn.close()

            messagebox.showinfo("Başarılı", "Çalışan güncellendi.")
            self.form_temizle()
            self.calisanlari_listele()

        except ValueError:
            messagebox.showerror("Hata", "Maaş sayısal olmalı.")
        except Exception as e:
            messagebox.showerror("Hata", f"Çalışan güncellenemedi:\n{e}")

    def calisan_pasif_yap(self):
        if self.secilen_calisan_id is None:
            messagebox.showwarning("Uyarı", "Lütfen pasif yapılacak çalışanı seç.")
            return

        cevap = messagebox.askyesno("Onay", "Seçili çalışan pasif yapılsın mı?")

        if not cevap:
            return

        try:
            conn = get_connection()
            cursor = conn.cursor()

            cursor.execute("EXEC sp_CalisanPasifYap @CalisanID = ?", self.secilen_calisan_id)

            conn.commit()
            conn.close()

            messagebox.showinfo("Başarılı", "Çalışan pasif yapıldı.")
            self.form_temizle()
            self.calisanlari_listele()

        except Exception as e:
            messagebox.showerror("Hata", f"Çalışan pasif yapılamadı:\n{e}")

    def tablo_secildi(self, event):
        secilen = self.tablo.focus()

        if not secilen:
            return

        degerler = self.tablo.item(secilen, "values")

        if not degerler:
            return

        self.secilen_calisan_id = degerler[0]

        self.entry_ad.delete(0, tk.END)
        self.entry_ad.insert(0, degerler[1])

        self.entry_soyad.delete(0, tk.END)
        self.entry_soyad.insert(0, degerler[2])

        self.entry_telefon.delete(0, tk.END)
        self.entry_telefon.insert(0, degerler[3])

        self.combo_gorev.set(degerler[4])

        self.entry_maas.delete(0, tk.END)
        self.entry_maas.insert(0, degerler[5])

        self.combo_durum.set(degerler[6])

    def form_temizle(self):
        self.secilen_calisan_id = None
        self.entry_ad.delete(0, tk.END)
        self.entry_soyad.delete(0, tk.END)
        self.entry_telefon.delete(0, tk.END)
        self.combo_gorev.set("")
        self.entry_maas.delete(0, tk.END)
        self.combo_durum.set("Aktif")