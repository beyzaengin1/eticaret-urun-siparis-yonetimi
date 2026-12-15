import re
from datetime import datetime
from bson.objectid import ObjectId
from pymongo import MongoClient
from models import Kullanici, Musteri, Siparis, Urun


class Database:
    def __init__(self, uri="mongodb://localhost:27017/", db_name="eticaret_db"):
        self.client = MongoClient(uri, serverSelectionTimeoutMS=3000)
        self.db = self.client[db_name]
        self.kullanicilar = self.db["kullanicilar"]
        self.islem_kayitlari = self.db["islem_kayitlari"]
        self.urunler = self.db["urunler"]
        self.musteriler = self.db["musteriler"]
        self.siparisler = self.db["siparisler"]

    def baglanti_test(self):
        self.client.admin.command("ping")

    # --- KULLANICI VE GİRİŞ İŞLEMLERİ ---
    def varsayilan_kullanicilari_olustur(self):
        if self.kullanicilar.count_documents({}) == 0:
            varsayilanlar = [
                Kullanici("admin", "Mağaza Müdürü", "Yönetici", "admin123", "YONETICI-2026"),
                Kullanici("personel", "Satış Personeli", "Çalışan", "pers123", "PERS-2026"),
            ]
            self.kullanicilar.insert_many([k.to_dict() for k in varsayilanlar])
            return

        self.kullanicilar.update_one(
            {"kullanici_adi": "admin", "kurtarma_kodu": {"$exists": False}},
            {"$set": {"kurtarma_kodu": "YONETICI-2026"}},
        )
        self.kullanicilar.update_one(
            {"kullanici_adi": "personel", "kurtarma_kodu": {"$exists": False}},
            {"$set": {"kurtarma_kodu": "PERS-2026"}},
        )

        # Eksik yetkileri tamamla ve açık metin kalmış eski şifreleri SHA-256'ya dönüştür
        for doc in self.kullanicilar.find({}):
            guncelleme = {}
            if "yetkiler" not in doc:
                guncelleme["yetkiler"] = Kullanici.varsayilan_yetkiler(doc.get("rol", "Çalışan"))

            kayitli_sifre = str(doc.get("sifre", ""))
            if kayitli_sifre and not Kullanici.hashli_mi(kayitli_sifre):
                guncelleme["sifre"] = Kullanici.sifre_hashle(kayitli_sifre)

            if guncelleme:
                self.kullanicilar.update_one({"_id": doc["_id"]}, {"$set": guncelleme})

    def kullanici_dogrula(self, kullanici_adi: str, sifre: str):
        sifre_hash = Kullanici.sifre_hashle(sifre)
        doc = self.kullanicilar.find_one(
            {"kullanici_adi": kullanici_adi.strip(), "sifre": sifre_hash}
        )
        if not doc:
            return None
        return Kullanici(
            kullanici_adi=doc["kullanici_adi"],
            ad_soyad=doc["ad_soyad"],
            rol=doc["rol"],
            sifre=doc["sifre"],
            kurtarma_kodu=doc.get("kurtarma_kodu", ""),
            yetkiler=doc.get("yetkiler"),
            kullanici_id=str(doc["_id"]),
        )

    def kullanicilari_getir(self, rol: str = None):
        filtre = {"rol": rol} if rol else {}
        return list(self.kullanicilar.find(filtre).sort("ad_soyad", 1))

    def kullanici_getir_id(self, kullanici_id: str):
        return self.kullanicilar.find_one({"_id": ObjectId(kullanici_id)})

    def kullanici_ekle(self, kullanici: Kullanici):
        mevcut = self.kullanicilar.find_one(
            {"kullanici_adi": {"$regex": f"^{re.escape(kullanici.kullanici_adi)}$", "$options": "i"}}
        )
        if mevcut:
            raise ValueError(f"'{kullanici.kullanici_adi}' kullanıcı adı zaten kayıtlı.")
        return str(self.kullanicilar.insert_one(kullanici.to_dict()).inserted_id)

    def yonetici_sayisi(self) -> int:
        return self.kullanicilar.count_documents({"rol": "Yönetici"})

    def kullanici_sil(self, kullanici_id: str):
        self.kullanicilar.delete_one({"_id": ObjectId(kullanici_id)})

    def kullanici_yetki_guncelle(self, kullanici_id: str, yetkiler: dict):
        self.kullanicilar.update_one(
            {"_id": ObjectId(kullanici_id)},
            {"$set": {"yetkiler": yetkiler}},
        )

    def kullanici_sifre_guncelle(self, kullanici_id: str, yeni_sifre: str):
        self.kullanicilar.update_one(
            {"_id": ObjectId(kullanici_id)},
            {"$set": {"sifre": Kullanici.sifre_hashle(yeni_sifre)}},
        )

    def kullanici_sifre_sifirla(self, kullanici_adi: str, kurtarma_kodu: str, yeni_sifre: str):
        doc = self.kullanicilar.find_one(
            {
                "kullanici_adi": kullanici_adi.strip(),
                "kurtarma_kodu": kurtarma_kodu.strip().upper(),
            }
        )
        if not doc:
            return None

        yeni_hash = Kullanici.sifre_hashle(yeni_sifre)
        self.kullanicilar.update_one(
            {"_id": doc["_id"]},
            {"$set": {"sifre": yeni_hash}},
        )
        return Kullanici(
            kullanici_adi=doc["kullanici_adi"],
            ad_soyad=doc["ad_soyad"],
            rol=doc["rol"],
            sifre=yeni_hash,
            kurtarma_kodu=doc.get("kurtarma_kodu", ""),
            yetkiler=doc.get("yetkiler"),
            kullanici_id=str(doc["_id"]),
        )

    # --- İŞLEM GEÇMİŞİ (LOG) ---
    def log_ekle(self, kullanici_ad: str, rol: str, islem_turu: str, detay: str):
        self.islem_kayitlari.insert_one(
            {
                "tarih": datetime.now().strftime("%Y-%m-%d %H:%M:%S"),
                "kullanici": kullanici_ad,
                "rol": rol,
                "islem_turu": islem_turu,
                "detay": detay,
            }
        )

    def loglari_getir(self, arama: str = "", islem_turu: str = "Tümü"):
        filtre = {}
        if islem_turu and islem_turu != "Tümü":
            filtre["islem_turu"] = islem_turu
        if arama.strip():
            regex = {"$regex": arama.strip(), "$options": "i"}
            filtre["$or"] = [{"kullanici": regex}, {"detay": regex}]
        return list(self.islem_kayitlari.find(filtre).sort("tarih", -1).limit(300))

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
        for kalem in siparis.urunler:
            urun_doc = self.urun_getir_id(kalem["urun_id"])
            if not urun_doc or urun_doc["stok"] < kalem["adet"]:
                ad = urun_doc["ad"] if urun_doc else kalem["ad"]
                mevcut = urun_doc["stok"] if urun_doc else 0
                raise ValueError(f"Yetersiz stok: '{ad}' için mevcut stok {mevcut}, istenen {kalem['adet']}.")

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

    def siparis_kalem_durumlari_guncelle(self, siparis_id: str, yeni_kalem_durumlari: list, islem_yapan: str = "-"):
        siparis = self.siparis_getir_id(siparis_id)
        if not siparis:
            return "Hazırlanıyor", False, []

        eski_genel = siparis.get("durum", "Hazırlanıyor")
        urunler = siparis.get("urunler", [])
        yeni_kargolanan_var = False
        iade_edilenler = []

        for idx, kalem in enumerate(urunler):
            eski_durum = kalem.get("durum", eski_genel)
            hedef_durum = yeni_kalem_durumlari[idx] if idx < len(yeni_kalem_durumlari) else eski_durum

            if eski_durum == "İptal Edildi":
                kalem["durum"] = "İptal Edildi"
                continue

            if hedef_durum == "İptal Edildi":
                self.stok_artir(kalem["urun_id"], kalem["adet"])
                iade_edilenler.append(f"{kalem['ad']} ({kalem['adet']} adet)")
            elif hedef_durum == "Kargoya Verildi" and eski_durum != "Kargoya Verildi":
                yeni_kargolanan_var = True

            kalem["durum"] = hedef_durum

        genel_durum = Siparis.genel_durum_hesapla(urunler)
        yeni_toplam = round(
            sum(k["ara_toplam"] for k in urunler if k.get("durum") != "İptal Edildi"),
            2,
        )

        self.siparisler.update_one(
            {"_id": ObjectId(siparis_id)},
            {
                "$set": {
                    "urunler": urunler,
                    "durum": genel_durum,
                    "toplam_tutar": yeni_toplam,
                    "son_islem_yapan": islem_yapan,
                }
            },
        )
        return genel_durum, yeni_kargolanan_var, iade_edilenler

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
                if item.get("durum") == "İptal Edildi":
                    continue
                kat = item.get("kategori", "Diğer")
                kategori_satislari[kat] = kategori_satislari.get(kat, 0) + item.get("ara_toplam", 0)

        return {
            "toplam_ciro": round(toplam_ciro, 2),
            "toplam_siparis": toplam_siparis,
            "toplam_urun": toplam_urun,
            "kritik_stok": kritik_stok,
            "kategori_satislari": kategori_satislari,
        }