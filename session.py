aktif_kullanici = {
    "kullanici_adi": None,
    "rol": None
}


def set_user(kullanici_adi, rol):
    aktif_kullanici["kullanici_adi"] = kullanici_adi
    aktif_kullanici["rol"] = rol


def get_user():
    return aktif_kullanici