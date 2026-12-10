from bson.objectid import ObjectId
from pymongo import MongoClient
from models import Urun, Musteri, Siparis


class Database:
    def __init__(self, uri="mongodb://localhost:27017/", db_name="eticaret_db"):
        self.client = MongoClient(uri, serverSelectionTimeoutMS=3000)
        self.db = self.client[db_name]
        self.urunler = self.db["urunler"]
        self.musteriler = self.db["musteriler"]
        self.siparisler = self.db["siparisler"]

    def baglanti_test(self):
        self.client.admin.command("ping")

    # --- ÜRÜN İŞLEMLERİ ---
    def urun_ekle(self, urun: Urun):
        return str(self.urunler.insert_one(urun.to_dict()).inserted_id)

    def urunleri_getir(self, arama: str = "", kategori: str = "Tümü", sadece_kritik: bool = False):
        filtre = {}
        if arama.strip():
            filtre["ad"] = {"$regex": arama.strip(), "$options": "i"}
        if kategori and kategori != "Tümü":
            filtre["kategori"] = kategori
        if sadece_kritik:
            filtre["stok"] = {"$lte": 5}
        return list(self.urunler.find(filtre).sort("ad", 1))

    def urun_getir_id(self, urun_id: str):
        return self.urunler.find_one({"_id": ObjectId(urun_id)})

    def urun_guncelle(self, urun_id: str, urun: Urun):
        self.urunler.update_one({"_id": ObjectId(urun_id)}, {"$set": urun.to_dict()})

    def urun_sil(self, urun_id: str):
        self.urunler.delete_one({"_id": ObjectId(urun_id)})

    def stok_dus(self, urun_id: str, adet: int):
        self.urunler.update_one({"_id": ObjectId(urun_id)}, {"$inc": {"stok": -int(adet)}})

    def stok_artir(self, urun_id: str, adet: int):
        self.urunler.update_one({"_id": ObjectId(urun_id)}, {"$inc": {"stok": int(adet)}})

    # --- MÜŞTERİ İŞLEMLERİ ---
    def musteri_ekle(self, musteri: Musteri):
        return str(self.musteriler.insert_one(musteri.to_dict()).inserted_id)

    def musterileri_getir(self, arama: str = ""):
        filtre = {}
        if arama.strip():
            regex = {"$regex": arama.strip(), "$options": "i"}
            filtre = {"$or": [{"ad_soyad": regex}, {"telefon": regex}, {"sehir": regex}]}
        return list(self.musteriler.find(filtre).sort("ad_soyad", 1))

    def musteri_getir_id(self, musteri_id: str):
        return self.musteriler.find_one({"_id": ObjectId(musteri_id)})

    def musteri_guncelle(self, musteri_id: str, musteri: Musteri):
        self.musteriler.update_one({"_id": ObjectId(musteri_id)}, {"$set": musteri.to_dict()})

    def musteri_sil(self, musteri_id: str):
        self.musteriler.delete_one({"_id": ObjectId(musteri_id)})

    # --- SİPARİŞ İŞLEMLERİ ---
    def siparis_ekle(self, siparis: Siparis):
        # Siparişi kaydetmeden önce her ürünün stoğu yeterli mi kontrol et
        for kalem in siparis.urunler:
            urun_doc = self.urun_getir_id(kalem["urun_id"])
            if not urun_doc or urun_doc["stok"] < kalem["adet"]:
                ad = urun_doc["ad"] if urun_doc else kalem["ad"]
                mevcut = urun_doc["stok"] if urun_doc else 0
                raise ValueError(f"Yetersiz stok: '{ad}' için mevcut stok {mevcut}, istenen {kalem['adet']}.")

        # Stokları düş ve siparişi veritabanına ekle
        for kalem in siparis.urunler:
            self.stok_dus(kalem["urun_id"], kalem["adet"])

        return str(self.siparisler.insert_one(siparis.to_dict()).inserted_id)

    def siparisleri_getir(self, arama: str = "", durum: str = "Tümü"):
        filtre = {}
        if arama.strip():
            filtre["musteri_ad"] = {"$regex": arama.strip(), "$options": "i"}
        if durum and durum != "Tümü":
            filtre["durum"] = durum
        return list(self.siparisler.find(filtre).sort("tarih", -1))

    def siparis_getir_id(self, siparis_id: str):
        return self.siparisler.find_one({"_id": ObjectId(siparis_id)})

    def siparis_durum_guncelle(self, siparis_id: str, yeni_durum: str):
        siparis = self.siparis_getir_id(siparis_id)
        stok_iade_edildi = False

        # Daha önce iptal edilmemiş bir sipariş iptal edilirse stokları geri ekle
        if siparis and siparis.get("durum") != "İptal Edildi" and yeni_durum == "İptal Edildi":
            for kalem in siparis.get("urunler", []):
                self.stok_artir(kalem["urun_id"], kalem["adet"])
            stok_iade_edildi = True

        self.siparisler.update_one({"_id": ObjectId(siparis_id)}, {"$set": {"durum": yeni_durum}})
        return stok_iade_edildi

    def siparis_sil(self, siparis_id: str):
        self.siparisler.delete_one({"_id": ObjectId(siparis_id)})

    # --- RAPORLAMA ---
    def rapor_ozeti_getir(self):
        tum_siparisler = list(self.siparisler.find({"durum": {"$ne": "İptal Edildi"}}))
        toplam_ciro = sum(s.get("toplam_tutar", 0) for s in tum_siparisler)
        toplam_siparis = len(tum_siparisler)
        toplam_urun = self.urunler.count_documents({})
        kritik_stok = self.urunler.count_documents({"stok": {"$lte": 5}})

        kategori_satislari = {}
        for s in tum_siparisler:
            for item in s.get("urunler", []):
                kat = item.get("kategori", "Diğer")
                kategori_satislari[kat] = kategori_satislari.get(kat, 0) + item.get("ara_toplam", 0)

        return {
            "toplam_ciro": round(toplam_ciro, 2),
            "toplam_siparis": toplam_siparis,
            "toplam_urun": toplam_urun,
            "kritik_stok": kritik_stok,
            "kategori_satislari": kategori_satislari,
        }