import os
from PyQt5 import uic
from PyQt5.QtCore import Qt
from PyQt5.QtWidgets import (
    QComboBox,
    QDialog,
    QHBoxLayout,
    QHeaderView,
    QLabel,
    QMessageBox,
    QPushButton,
    QTableWidget,
    QTableWidgetItem,
    QVBoxLayout,
)

from database import Database
from models import Siparis

BASE_DIR = os.path.dirname(os.path.abspath(__file__))


class SiparisDialog(QDialog):
    def __init__(self, db: Database, islem_yapan: str, parent=None):
        super().__init__(parent)
        uic.loadUi(os.path.join(BASE_DIR, "ui", "siparis_dialog.ui"), self)
        self.db = db
        self.islem_yapan = islem_yapan
        self.sepet = []
        self.olusturulan_ozet = ""

        self._tablo_hazirla()
        self._verileri_yukle()
        self._baglantilari_kur()

    def _tablo_hazirla(self):
        self.tblDialogSepet.setColumnCount(4)
        self.tblDialogSepet.setHorizontalHeaderLabels(["Ürün Adı", "Adet", "Birim Fiyat (TL)", "Ara Toplam (TL)"])
        self.tblDialogSepet.horizontalHeader().setSectionResizeMode(QHeaderView.Stretch)
        self.tblDialogSepet.verticalHeader().setVisible(False)
        self.tblDialogSepet.verticalHeader().setDefaultSectionSize(32)
        self.tblDialogSepet.setEditTriggers(self.tblDialogSepet.NoEditTriggers)

    def _verileri_yukle(self):
        self.cmbDialogMusteri.clear()
        for m in self.db.musterileri_getir():
            self.cmbDialogMusteri.addItem(f"{m['ad_soyad']} ({m['sehir']})", str(m["_id"]))

        self.cmbDialogUrun.clear()
        for u in self.db.urunleri_getir():
            etiket = f"{u['ad']} - {u['fiyat']:.2f} TL (Stok: {u['stok']})"
            self.cmbDialogUrun.addItem(etiket, str(u["_id"]))

    def _baglantilari_kur(self):
        self.btnDialogSepeteEkle.clicked.connect(self.sepete_ekle)
        self.btnDialogKaydet.clicked.connect(self.siparisi_kaydet)
        self.btnDialogIptal.clicked.connect(self.reject)

    def sepete_ekle(self):
        if self.cmbDialogUrun.count() == 0:
            QMessageBox.warning(self, "Uyarı", "Sistemde kayıtlı ürün bulunmuyor.")
            return

        urun_id = self.cmbDialogUrun.currentData()
        adet = self.spnDialogAdet.value()
        urun_doc = self.db.urun_getir_id(urun_id)

        if not urun_doc:
            QMessageBox.warning(self, "Hata", "Seçilen ürün bulunamadı.")
            return

        sepetteki_adet = sum(item["adet"] for item in self.sepet if item["urun_id"] == urun_id)
        if sepetteki_adet + adet > urun_doc["stok"]:
            QMessageBox.warning(
                self,
                "Yetersiz Stok",
                f"'{urun_doc['ad']}' için mevcut stok {urun_doc['stok']}.\n"
                f"Sepetteki miktarla birlikte toplam {sepetteki_adet + adet} adet eklenemez.",
            )
            return

        for item in self.sepet:
            if item["urun_id"] == urun_id:
                item["adet"] += adet
                item["ara_toplam"] = round(item["adet"] * item["birim_fiyat"], 2)
                self._sepeti_guncelle()
                return

        self.sepet.append(
            {
                "urun_id": urun_id,
                "ad": urun_doc["ad"],
                "kategori": urun_doc["kategori"],
                "adet": adet,
                "birim_fiyat": float(urun_doc["fiyat"]),
                "ara_toplam": round(adet * float(urun_doc["fiyat"]), 2),
                "durum": "Hazırlanıyor",
            }
        )
        self._sepeti_guncelle()

    def _sepeti_guncelle(self):
        self.tblDialogSepet.setRowCount(len(self.sepet))
        toplam = 0.0
        for row, item in enumerate(self.sepet):
            self.tblDialogSepet.setItem(row, 0, QTableWidgetItem(item["ad"]))
            self.tblDialogSepet.setItem(row, 1, QTableWidgetItem(str(item["adet"])))
            self.tblDialogSepet.setItem(row, 2, QTableWidgetItem(f"{item['birim_fiyat']:.2f}"))
            self.tblDialogSepet.setItem(row, 3, QTableWidgetItem(f"{item['ara_toplam']:.2f}"))
            toplam += item["ara_toplam"]

        self.lblDialogToplam.setText(f"Toplam Tutar: {toplam:.2f} TL")

    def siparisi_kaydet(self):
        if self.cmbDialogMusteri.count() == 0:
            QMessageBox.warning(self, "Uyarı", "Önce en az bir müşteri eklemelisiniz.")
            return

        musteri_id = self.cmbDialogMusteri.currentData()
        musteri_doc = self.db.musteri_getir_id(musteri_id)
        if not musteri_doc:
            QMessageBox.warning(self, "Hata", "Müşteri bilgisi alınamadı.")
            return

        siparis = Siparis(
            musteri_id=musteri_id,
            musteri_ad=musteri_doc["ad_soyad"],
            urunler=self.sepet,
            son_islem_yapan=self.islem_yapan,
        )
        gecerli, hata = siparis.dogrula()
        if not gecerli:
            QMessageBox.warning(self, "Doğrulama Hatası", hata)
            return

        try:
            yeni_id = self.db.siparis_ekle(siparis)
            siparis_no = f"#{yeni_id[-6:].upper()}"
            self.olusturulan_ozet = (
                f"Yeni sipariş oluşturuldu: {siparis_no} ({siparis.musteri_ad}, {siparis.toplam_tutar:.2f} TL)"
            )
            QMessageBox.information(self, "Başarılı", "Sipariş oluşturuldu ve stoklar güncellendi.")
            self.accept()
        except ValueError as e:
            QMessageBox.warning(self, "Stok Hatası", str(e))
        except Exception as e:
            QMessageBox.critical(self, "Hata", f"Sipariş kaydedilirken hata oluştu:\n{e}")


class SiparisDetayDialog(QDialog):
    """Siparişteki her ürünün durumunu ayrı ayrı güncelleme penceresi."""

    def __init__(self, db: Database, siparis_id: str, islem_yapan: str, parent=None):
        super().__init__(parent)
        self.db = db
        self.siparis_id = siparis_id
        self.islem_yapan = islem_yapan
        self.siparis = self.db.siparis_getir_id(siparis_id)
        self.durum_kutulari = []

        self.yeni_genel_durum = None
        self.yeni_kargolanan_var = False
        self.iade_edilenler = []

        siparis_no = str(siparis_id)[-6:].upper()
        self.setWindowTitle(f"Sipariş Detayı ve Ürün Durumları - #{siparis_no}")
        self.resize(740, 450)
        self._arayuz_kur(siparis_no)

    def _arayuz_kur(self, siparis_no):
        layout = QVBoxLayout(self)
        layout.setSpacing(12)
        layout.setContentsMargins(16, 16, 16, 16)

        musteri = self.db.musteri_getir_id(self.siparis["musteri_id"]) if self.siparis.get("musteri_id") else None
        adres = f"{musteri['adres']} / {musteri['sehir']}" if musteri else "-"
        genel_durum = self.siparis.get("durum", "Hazırlanıyor")
        son_islem = self.siparis.get("son_islem_yapan", "-")

        bilgi_label = QLabel(
            f"<b>Sipariş No:</b> #{siparis_no} &nbsp;&nbsp;|&nbsp;&nbsp; "
            f"<b>Müşteri:</b> {self.siparis.get('musteri_ad', '-')} &nbsp;&nbsp;|&nbsp;&nbsp; "
            f"<b>Tarih:</b> {self.siparis.get('tarih', '-')}<br>"
            f"<b>Teslimat Adresi:</b> {adres} &nbsp;&nbsp;|&nbsp;&nbsp; "
            f"<b>Genel Durum:</b> {genel_durum} &nbsp;&nbsp;|&nbsp;&nbsp; "
            f"<b>Son İşlem:</b> {son_islem}"
        )
        bilgi_label.setStyleSheet(
            "background:#ffffff; border:1px solid #cbd5e1; border-radius:6px; padding:10px; line-height:1.5;"
        )
        layout.addWidget(bilgi_label)

        self.tablo = QTableWidget()
        self.tablo.setColumnCount(5)
        self.tablo.setHorizontalHeaderLabels(["Ürün Adı", "Adet", "Birim Fiyat (TL)", "Ara Toplam (TL)", "Ürün Durumu"])
        self.tablo.horizontalHeader().setSectionResizeMode(QHeaderView.Stretch)
        self.tablo.verticalHeader().setVisible(False)
        self.tablo.verticalHeader().setDefaultSectionSize(38)
        self.tablo.setEditTriggers(self.tablo.NoEditTriggers)

        urunler = self.siparis.get("urunler", [])
        self.tablo.setRowCount(len(urunler))

        for row, u in enumerate(urunler):
            self.tablo.setItem(row, 0, QTableWidgetItem(u["ad"]))

            adet_item = QTableWidgetItem(str(u["adet"]))
            adet_item.setTextAlignment(Qt.AlignCenter)
            self.tablo.setItem(row, 1, adet_item)

            fiyat_item = QTableWidgetItem(f"{u['birim_fiyat']:.2f}")
            fiyat_item.setTextAlignment(Qt.AlignCenter)
            self.tablo.setItem(row, 2, fiyat_item)

            tutar_item = QTableWidgetItem(f"{u['ara_toplam']:.2f}")
            tutar_item.setTextAlignment(Qt.AlignCenter)
            self.tablo.setItem(row, 3, tutar_item)

            cmb = QComboBox()
            cmb.addItems(Siparis.KALEM_DURUMLARI)
            mevcut_kalem_durum = u.get("durum", genel_durum)
            if mevcut_kalem_durum not in Siparis.KALEM_DURUMLARI:
                mevcut_kalem_durum = "Hazırlanıyor"
            cmb.setCurrentText(mevcut_kalem_durum)
            if mevcut_kalem_durum == "İptal Edildi":
                cmb.setEnabled(False)

            self.tablo.setCellWidget(row, 4, cmb)
            self.durum_kutulari.append(cmb)

        layout.addWidget(self.tablo)

        alt_layout = QHBoxLayout()
        toplam_lbl = QLabel(f"Aktif Sipariş Toplamı: {self.siparis.get('toplam_tutar', 0):.2f} TL")
        toplam_lbl.setStyleSheet("font-size:11pt; font-weight:bold;")
        alt_layout.addWidget(toplam_lbl)
        alt_layout.addStretch()

        btn_kapat = QPushButton("Kapat")
        btn_kapat.setObjectName("btnDetayKapat")
        btn_kapat.clicked.connect(self.reject)

        btn_kaydet = QPushButton("Ürün Durumlarını Kaydet")
        btn_kaydet.setObjectName("btnDetayKaydet")
        btn_kaydet.clicked.connect(self.kaydet)

        alt_layout.addWidget(btn_kapat)
        alt_layout.addWidget(btn_kaydet)
        layout.addLayout(alt_layout)

    def kaydet(self):
        yeni_durumlar = [cmb.currentText() for cmb in self.durum_kutulari]
        self.yeni_genel_durum, self.yeni_kargolanan_var, self.iade_edilenler = (
            self.db.siparis_kalem_durumlari_guncelle(self.siparis_id, yeni_durumlar, self.islem_yapan)
        )
        self.accept()
