from datetime import datetime


class Urun:
    """E-ticaret ürün varlığını ve stok kurallarını temsil eder."""

    def __init__(self, ad: str, kategori: str, fiyat: float, stok: int, urun_id=None):
        self.id = urun_id
        self.ad = ad.strip()
        self.kategori = kategori.strip()
        self.fiyat = float(fiyat)
        self.stok = int(stok)

    def dogrula(self):
        if not self.ad:
            return False, "Ürün adı boş bırakılamaz."
        if not self.kategori:
            return False, "Kategori seçilmelidir."
        if self.fiyat <= 0:
            return False, "Ürün fiyatı 0'dan büyük olmalıdır."
        if self.stok < 0:
            return False, "Stok miktarı negatif olamaz."
        return True, ""

    def stok_yeterli_mi(self, adet: int) -> bool:
        return self.stok >= adet

    def kritik_stokta_mi(self, esik: int = 5) -> bool:
        return self.stok <= esik

    def to_dict(self) -> dict:
        return {
            "ad": self.ad,
            "kategori": self.kategori,
            "fiyat": self.fiyat,
            "stok": self.stok,
        }


class Musteri:
    """Müşteri varlığını ve iletişim doğrulamasını temsil eder."""

    def __init__(self, ad_soyad: str, email: str, telefon: str, sehir: str, adres: str, musteri_id=None):
        self.id = musteri_id
        self.ad_soyad = ad_soyad.strip()
        self.email = email.strip()
        self.telefon = telefon.strip()
        self.sehir = sehir.strip()
        self.adres = adres.strip()

    def dogrula(self):
        if not self.ad_soyad:
            return False, "Müşteri ad soyad bilgisi boş bırakılamaz."
        if not self.email or "@" not in self.email or "." not in self.email:
            return False, "Geçerli bir e-posta adresi giriniz."
        if not self.telefon or len(self.telefon) < 10:
            return False, "Geçerli bir telefon numarası giriniz (en az 10 karakter)."
        if not self.sehir:
            return False, "Şehir bilgisi boş bırakılamaz."
        if not self.adres:
            return False, "Adres bilgisi boş bırakılamaz."
        return True, ""

    def to_dict(self) -> dict:
        return {
            "ad_soyad": self.ad_soyad,
            "email": self.email,
            "telefon": self.telefon,
            "sehir": self.sehir,
            "adres": self.adres,
        }


class Siparis:
    """Sipariş varlığını, tutar hesabını ve durum yönetimini temsil eder."""

    GECERLI_DURUMLAR = ["Hazırlanıyor", "Kargoya Verildi", "Teslim Edildi", "İptal Edildi"]

    def __init__(self, musteri_id: str, musteri_ad: str, urunler: list, durum: str = "Hazırlanıyor", tarih: str = None, siparis_id=None):
        self.id = siparis_id
        self.musteri_id = musteri_id
        self.musteri_ad = musteri_ad
        self.urunler = urunler  # [{"urun_id": ..., "ad": ..., "kategori": ..., "adet": ..., "birim_fiyat": ..., "ara_toplam": ...}]
        self.durum = durum
        self.tarih = tarih or datetime.now().strftime("%Y-%m-%d %H:%M")
        self.toplam_tutar = self.tutar_hesapla()

    def tutar_hesapla(self) -> float:
        return round(sum(item["adet"] * item["birim_fiyat"] for item in self.urunler), 2)

    def dogrula(self):
        if not self.musteri_id:
            return False, "Bir müşteri seçilmelidir."
        if not self.urunler:
            return False, "Siparişte en az bir ürün bulunmalıdır."
        if self.durum not in self.GECERLI_DURUMLAR:
            return False, "Geçersiz sipariş durumu."
        return True, ""

    def to_dict(self) -> dict:
        return {
            "musteri_id": self.musteri_id,
            "musteri_ad": self.musteri_ad,
            "urunler": self.urunler,
            "toplam_tutar": self.toplam_tutar,
            "durum": self.durum,
            "tarih": self.tarih,
        }