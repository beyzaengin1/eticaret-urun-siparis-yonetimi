import hashlib
from datetime import datetime


class Kullanici:
    ROLLER = ["Yönetici", "Çalışan"]
    YETKI_TANIMLARI = [
        ("urun_duzenle", "Ürün Ekleme ve Güncelleme"),
        ("urun_sil", "Ürün Silme"),
        ("musteri_duzenle", "Müşteri Ekleme ve Güncelleme"),
        ("musteri_sil", "Müşteri Silme"),
        ("siparis_islem", "Sipariş Oluşturma ve Durum Güncelleme"),
        ("siparis_sil", "Sipariş Silme"),
        ("fis_export", "Kargo Fişi Dışa Aktarma (PDF/TXT)"),
        ("rapor_goruntule", "Raporlar ve Analiz Ekranını Görme"),
        ("log_goruntule", "İşlem Geçmişini (Log) Görme"),
    ]

    @staticmethod
    def sifre_hashle(sifre: str) -> str:
        """Şifreyi SHA-256 algoritmasıyla tek yönlü özet (hash) metnine çevirir."""
        return hashlib.sha256(sifre.strip().encode("utf-8")).hexdigest()

    @staticmethod
    def hashli_mi(deger: str) -> bool:
        """Metnin 64 karakterlik geçerli bir SHA-256 özeti olup olmadığını kontrol eder."""
        return len(deger) == 64 and all(c in "0123456789abcdef" for c in deger.lower())

    @classmethod
    def varsayilan_yetkiler(cls, rol: str) -> dict:
        if rol == "Yönetici":
            return {anahtar: True for anahtar, _ in cls.YETKI_TANIMLARI}
        return {
            "urun_duzenle": True,
            "urun_sil": False,
            "musteri_duzenle": True,
            "musteri_sil": False,
            "siparis_islem": True,
            "siparis_sil": False,
            "fis_export": True,
            "rapor_goruntule": False,
            "log_goruntule": False,
        }

    def __init__(
        self,
        kullanici_adi: str,
        ad_soyad: str,
        rol: str,
        sifre: str = "",
        kurtarma_kodu: str = "",
        yetkiler: dict = None,
        kullanici_id=None,
    ):
        self.id = kullanici_id
        self.kullanici_adi = kullanici_adi.strip()
        self.ad_soyad = ad_soyad.strip()
        self.rol = rol
        self.sifre = sifre.strip()
        self.kurtarma_kodu = kurtarma_kodu.strip().upper()

        temel = self.varsayilan_yetkiler(self.rol)
        if isinstance(yetkiler, dict) and self.rol != "Yönetici":
            for anahtar in temel:
                if anahtar in yetkiler:
                    temel[anahtar] = bool(yetkiler[anahtar])
        self.yetkiler = temel

    def yonetici_mi(self) -> bool:
        return self.rol == "Yönetici"

    def yetki_var_mi(self, anahtar: str) -> bool:
        if self.yonetici_mi():
            return True
        return bool(self.yetkiler.get(anahtar, False))

    def yetki_ozeti(self) -> str:
        if self.yonetici_mi():
            return "Tam yetki (Tüm işlemler, raporlar, işlem geçmişi, kullanıcı yönetimi ve yetkilendirme)"
        acik = [ad for anahtar, ad in self.YETKI_TANIMLARI if self.yetkiler.get(anahtar, False)]
        return ", ".join(acik) if acik else "Yalnızca görüntüleme yetkisi"

    def dogrula(self):
        if not self.ad_soyad:
            return False, "Ad soyad boş bırakılamaz."
        if not self.kullanici_adi or len(self.kullanici_adi) < 3 or " " in self.kullanici_adi:
            return False, "Kullanıcı adı boşluksuz ve en az 3 karakter olmalıdır."
        if self.rol not in self.ROLLER:
            return False, "Geçerli bir rol seçilmelidir."
        if len(self.sifre) < 4:
            return False, "Şifre en az 4 karakter olmalıdır."
        if len(self.kurtarma_kodu) < 4:
            return False, "Kurtarma kodu en az 4 karakter olmalıdır."
        return True, ""

    def to_dict(self) -> dict:
        sifre_kayit = self.sifre if self.hashli_mi(self.sifre) else self.sifre_hashle(self.sifre)
        return {
            "kullanici_adi": self.kullanici_adi,
            "ad_soyad": self.ad_soyad,
            "rol": self.rol,
            "sifre": sifre_kayit,
            "kurtarma_kodu": self.kurtarma_kodu,
            "yetkiler": self.yetkiler,
        }


class Urun:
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
    KALEM_DURUMLARI = ["Hazırlanıyor", "Kargoya Verildi", "Teslim Edildi", "İptal Edildi"]
    GECERLI_DURUMLAR = ["Hazırlanıyor", "Kısmi Kargolandı", "Kargoya Verildi", "Teslim Edildi", "İptal Edildi"]

    def __init__(
        self,
        musteri_id: str,
        musteri_ad: str,
        urunler: list,
        durum: str = None,
        tarih: str = None,
        son_islem_yapan: str = "-",
        siparis_id=None,
    ):
        self.id = siparis_id
        self.musteri_id = musteri_id
        self.musteri_ad = musteri_ad
        self.urunler = []
        for item in urunler:
            kalem = dict(item)
            kalem.setdefault("durum", "Hazırlanıyor")
            self.urunler.append(kalem)

        self.durum = durum or self.genel_durum_hesapla(self.urunler)
        self.tarih = tarih or datetime.now().strftime("%Y-%m-%d %H:%M")
        self.son_islem_yapan = son_islem_yapan
        self.toplam_tutar = self.tutar_hesapla()

    @staticmethod
    def genel_durum_hesapla(urunler: list) -> str:
        if not urunler:
            return "Hazırlanıyor"

        durumlar = [u.get("durum", "Hazırlanıyor") for u in urunler]
        if all(d == "İptal Edildi" for d in durumlar):
            return "İptal Edildi"

        aktif = [d for d in durumlar if d != "İptal Edildi"]
        if all(d == "Teslim Edildi" for d in aktif):
            return "Teslim Edildi"
        if all(d == "Kargoya Verildi" for d in aktif):
            return "Kargoya Verildi"
        if all(d == "Hazırlanıyor" for d in aktif):
            return "Hazırlanıyor"
        return "Kısmi Kargolandı"

    def tutar_hesapla(self) -> float:
        return round(
            sum(
                item["adet"] * item["birim_fiyat"]
                for item in self.urunler
                if item.get("durum", "Hazırlanıyor") != "İptal Edildi"
            ),
            2,
        )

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
            "son_islem_yapan": self.son_islem_yapan,
        }