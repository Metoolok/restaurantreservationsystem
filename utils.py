from db import get_connection
from session import get_user


def telefon_gecerli_mi(telefon):
    telefon = telefon.strip()

    if not telefon.isdigit():
        return False

    if len(telefon) != 11:
        return False

    if not telefon.startswith("05"):
        return False

    return True


def log_ekle(islem_tipi, aciklama):
    try:
        user = get_user()

        kullanici_adi = user.get("kullanici_adi") or "Bilinmiyor"
        rol = user.get("rol") or "Bilinmiyor"

        conn = get_connection()
        cursor = conn.cursor()

        cursor.execute("""
            EXEC sp_LogEkle
                @KullaniciAdi = ?,
                @Rol = ?,
                @IslemTipi = ?,
                @Aciklama = ?
        """, kullanici_adi, rol, islem_tipi, aciklama)

        conn.commit()
        conn.close()

    except Exception as e:
        print("Log eklenemedi:", e)