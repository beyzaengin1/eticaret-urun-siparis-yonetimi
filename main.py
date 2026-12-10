import os
import sys
from PyQt5 import uic
from PyQt5.QtGui import QColor
from PyQt5.QtWidgets import (
    QApplication,
    QDialog,
    QHeaderView,
    QMainWindow,
    QMessageBox,
    QTableWidgetItem,
    QVBoxLayout,
)
from matplotlib.backends.backend_qt5agg import FigureCanvasQTAgg as FigureCanvas
from matplotlib.figure import Figure

from database import Database
from exporter import FisExporter
from models import Musteri, Siparis, Urun

BASE_DIR = os.path.dirname(os.path.abspath(__file__))
KATEGORILER = ["Elektronik", "Giyim", "Ev & Yaşam", "Kitap & Kırtasiye", "Kozmetik", "Spor", "Diğer"]

STIL = """
QMainWindow, QDialog {
    background-color: #f4f6f9;
    font-family: "Segoe UI";
    font-size: 10pt;
}
QTabWidget::pane {
    border: 1px solid #d1d5db;
    background: #ffffff;
    border-radius: 6px;
}
QTabBar::tab {
    background: #e5e7eb;
    color: #374151;
    padding: 8px 16px;
    border-top-left-radius: 6px;
    border-top-right-radius: 6px;
    margin-right: 2px;
}
QTabBar::tab:selected {
    background: #2563eb;
    color: white;
    font-weight: bold;
}
QLineEdit, QComboBox, QSpinBox, QDoubleSpinBox {
    background: #ffffff;
    border: 1px solid #cbd5e1;
    border-radius: 4px;
    padding: 5px 8px;
}
QLineEdit:focus, QComboBox:focus, QSpinBox:focus, QDoubleSpinBox:focus {
    border: 1px solid #2563eb;
}
QPushButton {
    background-color: #475569;
    color: white;
    border: none;
    border-radius: 5px;
    padding: 6px 14px;
    font-weight: bold;
}
QPushButton:hover {
    background-color: #334155;
}
#btnUrunEkle, #btnMusteriEkle, #btnYeniSiparis, #btnDialogKaydet {
    background-color: #2563eb;
}
#btnUrunEkle:hover, #btnMusteriEkle:hover, #btnYeniSiparis:hover, #btnDialogKaydet:hover {
    background-color: #1d4ed8;
}
#btnUrunSil, #btnMusteriSil, #btnSiparisSil {
    background-color: #dc2626;
}
#btnUrunSil:hover, #btnMusteriSil:hover, #btnSiparisSil:hover {
    background-color: #b91c1c;
}
#btnFisExport {
    background-color: #059669;
}
#btnFisExport:hover {
    background-color: #047857;
}
QTableWidget {
    background-color: #ffffff;
    alternate-background-color: #f8fafc;
    gridline-color: #e2e8f0;
    border: 1px solid #cbd5e1;
    border-radius: 4px;
}
QHeaderView::section {
    background-color: #e2e8f0;
    color: #1e293b;
    padding: 6px;
    border: none;
    font-weight: bold;
}
"""


class SiparisDialog(QDialog):
    def __init__(self, db: Database, parent=None):
        super().__init__(parent)
        uic.loadUi(os.path.join(BASE_DIR, "ui", "siparis_dialog.ui"), self)
        self.db = db
        self.sepet = []

        self._tablo_hazirla()
        self._verileri_yukle()
        self._baglantilari_kur()

    def _tablo_hazirla(self):
        self.tblDialogSepet.setColumnCount(4)
        self.tblDialogSepet.setHorizontalHeaderLabels(["Ürün Adı", "Adet", "Birim Fiyat (TL)", "Ara Toplam (TL)"])
        self.tblDialogSepet.horizontalHeader().setSectionResizeMode(QHeaderView.Stretch)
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
        )
        gecerli, hata = siparis.dogrula()
        if not gecerli:
            QMessageBox.warning(self, "Doğrulama Hatası", hata)
            return

        try:
            self.db.siparis_ekle(siparis)
            QMessageBox.information(self, "Başarılı", "Sipariş oluşturuldu ve stoklar güncellendi.")
            self.accept()
        except ValueError as e:
            QMessageBox.warning(self, "Stok Hatası", str(e))
        except Exception as e:
            QMessageBox.critical(self, "Hata", f"Sipariş kaydedilirken hata oluştu:\n{e}")


class MainWindow(QMainWindow):
    def __init__(self):
        super().__init__()
        uic.loadUi(os.path.join(BASE_DIR, "ui", "main_window.ui"), self)

        self.db = Database()
        self.exporter = FisExporter(os.path.join(BASE_DIR, "exports"))

        self.secili_urun_id = None
        self.secili_musteri_id = None
        self.secili_siparis_id = None

        self._baglanti_kontrol()
        self._arayuzu_hazirla()
        self._grafik_hazirla()
        self._sinyalleri_bagla()
        self._tum_verileri_yukle()
        self.statusBar().showMessage("Uygulama hazır.")

    def _baglanti_kontrol(self):
        try:
            self.db.baglanti_test()
        except Exception as e:
            QMessageBox.critical(
                self,
                "Veritabanı Hatası",
                "MongoDB sunucusuna bağlanılamadı!\n"
                "Lütfen MongoDB servisinin çalıştığından emin olun.\n\n"
                f"Detay: {e}",
            )
            sys.exit(1)

    def _arayuzu_hazirla(self):
        self.cmbUrunKategori.clear()
        self.cmbUrunKategori.addItems(KATEGORILER)

        self.cmbUrunKategoriFiltre.clear()
        self.cmbUrunKategoriFiltre.addItem("Tümü")
        self.cmbUrunKategoriFiltre.addItems(KATEGORILER)

        self.cmbSiparisDurumGuncelle.clear()
        self.cmbSiparisDurumGuncelle.addItems(Siparis.GECERLI_DURUMLAR)

        self.cmbSiparisDurumFiltre.clear()
        self.cmbSiparisDurumFiltre.addItem("Tümü")
        self.cmbSiparisDurumFiltre.addItems(Siparis.GECERLI_DURUMLAR)

        self._tablo_yapilandir(self.tblUrunler, ["ID", "Ürün Adı", "Kategori", "Fiyat (TL)", "Stok"])
        self._tablo_yapilandir(self.tblMusteriler, ["ID", "Ad Soyad", "E-posta", "Telefon", "Şehir", "Adres"])
        self._tablo_yapilandir(self.tblSiparisler, ["ID", "Tarih", "Müşteri", "Ürün Sayısı", "Toplam (TL)", "Durum"])

    def _tablo_yapilandir(self, tablo, basliklar):
        tablo.setColumnCount(len(basliklar))
        tablo.setHorizontalHeaderLabels(basliklar)
        tablo.horizontalHeader().setSectionResizeMode(QHeaderView.Stretch)
        tablo.setSelectionBehavior(tablo.SelectRows)
        tablo.setSelectionMode(tablo.SingleSelection)
        tablo.setEditTriggers(tablo.NoEditTriggers)
        tablo.setAlternatingRowColors(True)
        tablo.setColumnHidden(0, True)  # MongoDB _id sütununu gizle

    def _grafik_hazirla(self):
        self.figure = Figure(figsize=(6, 4))
        self.canvas = FigureCanvas(self.figure)
        layout = QVBoxLayout(self.widgetGrafik)
        layout.addWidget(self.canvas)

    def _sinyalleri_bagla(self):
        # Ürün ekranı
        self.btnUrunEkle.clicked.connect(self.urun_ekle)
        self.btnUrunGuncelle.clicked.connect(self.urun_guncelle)
        self.btnUrunSil.clicked.connect(self.urun_sil)
        self.btnUrunTemizle.clicked.connect(self.urun_form_temizle)
        self.txtUrunAra.textChanged.connect(self.urunleri_yukle)
        self.cmbUrunKategoriFiltre.currentIndexChanged.connect(self.urunleri_yukle)
        self.chkKritikStok.stateChanged.connect(self.urunleri_yukle)
        self.tblUrunler.itemSelectionChanged.connect(self.urun_secildi)

        # Müşteri ekranı
        self.btnMusteriEkle.clicked.connect(self.musteri_ekle)
        self.btnMusteriGuncelle.clicked.connect(self.musteri_guncelle)
        self.btnMusteriSil.clicked.connect(self.musteri_sil)
        self.btnMusteriTemizle.clicked.connect(self.musteri_form_temizle)
        self.txtMusteriAra.textChanged.connect(self.musterileri_yukle)
        self.tblMusteriler.itemSelectionChanged.connect(self.musteri_secildi)

        # Sipariş ekranı
        self.btnYeniSiparis.clicked.connect(self.yeni_siparis_ac)
        self.btnDurumGuncelle.clicked.connect(self.siparis_durum_guncelle)
        self.btnFisExport.clicked.connect(self.secili_siparis_export)
        self.btnSiparisSil.clicked.connect(self.siparis_sil)
        self.txtSiparisAra.textChanged.connect(self.siparisleri_yukle)
        self.cmbSiparisDurumFiltre.currentIndexChanged.connect(self.siparisleri_yukle)
        self.tblSiparisler.itemSelectionChanged.connect(self.siparis_secildi)
        self.tblSiparisler.cellDoubleClicked.connect(self.siparis_detay_goster)

        # Raporlar ekranı
        self.btnRaporYenile.clicked.connect(self.raporlari_yukle)
        self.tabWidget.currentChanged.connect(self.sekme_degisti)

    def _tum_verileri_yukle(self):
        self.urunleri_yukle()
        self.musterileri_yukle()
        self.siparisleri_yukle()
        self.raporlari_yukle()

    def sekme_degisti(self, index):
        if index == 3:
            self.raporlari_yukle()

    # --- ÜRÜN EKRANI ---
    def urunleri_yukle(self):
        arama = self.txtUrunAra.text()
        kategori = self.cmbUrunKategoriFiltre.currentText()
        sadece_kritik = self.chkKritikStok.isChecked()

        kayitlar = self.db.urunleri_getir(arama, kategori, sadece_kritik)
        self.tblUrunler.setRowCount(len(kayitlar))

        for row, u in enumerate(kayitlar):
            degerler = [str(u["_id"]), u["ad"], u["kategori"], f"{u['fiyat']:.2f}", str(u["stok"])]
            kritik = u["stok"] <= 5  # stok 5 ve altındaysa satırı kırmızı vurgula
            for col, val in enumerate(degerler):
                item = QTableWidgetItem(val)
                if kritik:
                    item.setBackground(QColor(255, 220, 220))
                self.tblUrunler.setItem(row, col, item)

    def urun_secildi(self):
        row = self.tblUrunler.currentRow()
        if row < 0:
            return
        self.secili_urun_id = self.tblUrunler.item(row, 0).text()
        self.txtUrunAd.setText(self.tblUrunler.item(row, 1).text())
        self.cmbUrunKategori.setCurrentText(self.tblUrunler.item(row, 2).text())
        self.spnUrunFiyat.setValue(float(self.tblUrunler.item(row, 3).text()))
        self.spnUrunStok.setValue(int(self.tblUrunler.item(row, 4).text()))

    def urun_form_temizle(self):
        self.secili_urun_id = None
        self.txtUrunAd.clear()
        self.cmbUrunKategori.setCurrentIndex(0)
        self.spnUrunFiyat.setValue(0.0)
        self.spnUrunStok.setValue(0)
        self.tblUrunler.clearSelection()

    def urun_ekle(self):
        urun = Urun(
            ad=self.txtUrunAd.text(),
            kategori=self.cmbUrunKategori.currentText(),
            fiyat=self.spnUrunFiyat.value(),
            stok=self.spnUrunStok.value(),
        )
        gecerli, hata = urun.dogrula()
        if not gecerli:
            QMessageBox.warning(self, "Doğrulama Hatası", hata)
            return

        self.db.urun_ekle(urun)
        self.urun_form_temizle()
        self.urunleri_yukle()
        self.statusBar().showMessage("Yeni ürün eklendi.", 4000)
        QMessageBox.information(self, "Başarılı", "Ürün başarıyla eklendi.")

    def urun_guncelle(self):
        if not self.secili_urun_id:
            QMessageBox.warning(self, "Uyarı", "Güncellemek için tablodan bir ürün seçin.")
            return

        urun = Urun(
            ad=self.txtUrunAd.text(),
            kategori=self.cmbUrunKategori.currentText(),
            fiyat=self.spnUrunFiyat.value(),
            stok=self.spnUrunStok.value(),
            urun_id=self.secili_urun_id,
        )
        gecerli, hata = urun.dogrula()
        if not gecerli:
            QMessageBox.warning(self, "Doğrulama Hatası", hata)
            return

        self.db.urun_guncelle(self.secili_urun_id, urun)
        self.urun_form_temizle()
        self.urunleri_yukle()
        self.statusBar().showMessage("Ürün bilgileri güncellendi.", 4000)
        QMessageBox.information(self, "Başarılı", "Ürün güncellendi.")

    def urun_sil(self):
        if not self.secili_urun_id:
            QMessageBox.warning(self, "Uyarı", "Silmek için tablodan bir ürün seçin.")
            return

        onay = QMessageBox.question(
            self, "Silme Onayı", "Seçili ürünü silmek istediğinize emin misiniz?", QMessageBox.Yes | QMessageBox.No
        )
        if onay == QMessageBox.Yes:
            self.db.urun_sil(self.secili_urun_id)
            self.urun_form_temizle()
            self.urunleri_yukle()
            self.statusBar().showMessage("Ürün silindi.", 4000)

    # --- MÜŞTERİ EKRANI ---
    def musterileri_yukle(self):
        kayitlar = self.db.musterileri_getir(self.txtMusteriAra.text())
        self.tblMusteriler.setRowCount(len(kayitlar))
        for row, m in enumerate(kayitlar):
            degerler = [str(m["_id"]), m["ad_soyad"], m["email"], m["telefon"], m["sehir"], m["adres"]]
            for col, val in enumerate(degerler):
                self.tblMusteriler.setItem(row, col, QTableWidgetItem(val))

    def musteri_secildi(self):
        row = self.tblMusteriler.currentRow()
        if row < 0:
            return
        self.secili_musteri_id = self.tblMusteriler.item(row, 0).text()
        self.txtMusteriAd.setText(self.tblMusteriler.item(row, 1).text())
        self.txtMusteriEmail.setText(self.tblMusteriler.item(row, 2).text())
        self.txtMusteriTelefon.setText(self.tblMusteriler.item(row, 3).text())
        self.txtMusteriSehir.setText(self.tblMusteriler.item(row, 4).text())
        self.txtMusteriAdres.setText(self.tblMusteriler.item(row, 5).text())

    def musteri_form_temizle(self):
        self.secili_musteri_id = None
        self.txtMusteriAd.clear()
        self.txtMusteriEmail.clear()
        self.txtMusteriTelefon.clear()
        self.txtMusteriSehir.clear()
        self.txtMusteriAdres.clear()
        self.tblMusteriler.clearSelection()

    def musteri_ekle(self):
        musteri = Musteri(
            ad_soyad=self.txtMusteriAd.text(),
            email=self.txtMusteriEmail.text(),
            telefon=self.txtMusteriTelefon.text(),
            sehir=self.txtMusteriSehir.text(),
            adres=self.txtMusteriAdres.text(),
        )
        gecerli, hata = musteri.dogrula()
        if not gecerli:
            QMessageBox.warning(self, "Doğrulama Hatası", hata)
            return

        self.db.musteri_ekle(musteri)
        self.musteri_form_temizle()
        self.musterileri_yukle()
        self.statusBar().showMessage("Yeni müşteri eklendi.", 4000)
        QMessageBox.information(self, "Başarılı", "Müşteri başarıyla eklendi.")

    def musteri_guncelle(self):
        if not self.secili_musteri_id:
            QMessageBox.warning(self, "Uyarı", "Güncellemek için tablodan bir müşteri seçin.")
            return

        musteri = Musteri(
            ad_soyad=self.txtMusteriAd.text(),
            email=self.txtMusteriEmail.text(),
            telefon=self.txtMusteriTelefon.text(),
            sehir=self.txtMusteriSehir.text(),
            adres=self.txtMusteriAdres.text(),
            musteri_id=self.secili_musteri_id,
        )
        gecerli, hata = musteri.dogrula()
        if not gecerli:
            QMessageBox.warning(self, "Doğrulama Hatası", hata)
            return

        self.db.musteri_guncelle(self.secili_musteri_id, musteri)
        self.musteri_form_temizle()
        self.musterileri_yukle()
        self.statusBar().showMessage("Müşteri bilgileri güncellendi.", 4000)
        QMessageBox.information(self, "Başarılı", "Müşteri bilgileri güncellendi.")

    def musteri_sil(self):
        if not self.secili_musteri_id:
            QMessageBox.warning(self, "Uyarı", "Silmek için tablodan bir müşteri seçin.")
            return

        onay = QMessageBox.question(
            self, "Silme Onayı", "Seçili müşteriyi silmek istediğinize emin misiniz?", QMessageBox.Yes | QMessageBox.No
        )
        if onay == QMessageBox.Yes:
            self.db.musteri_sil(self.secili_musteri_id)
            self.musteri_form_temizle()
            self.musterileri_yukle()
            self.statusBar().showMessage("Müşteri silindi.", 4000)

    # --- SİPARİŞ EKRANI ---
    def siparisleri_yukle(self):
        arama = self.txtSiparisAra.text()
        durum = self.cmbSiparisDurumFiltre.currentText()
        kayitlar = self.db.siparisleri_getir(arama, durum)

        self.tblSiparisler.setRowCount(len(kayitlar))
        for row, s in enumerate(kayitlar):
            urun_sayisi = sum(item["adet"] for item in s.get("urunler", []))
            degerler = [
                str(s["_id"]),
                s.get("tarih", "-"),
                s.get("musteri_ad", "-"),
                f"{urun_sayisi} adet",
                f"{s.get('toplam_tutar', 0):.2f}",
                s.get("durum", "-"),
            ]
            for col, val in enumerate(degerler):
                self.tblSiparisler.setItem(row, col, QTableWidgetItem(val))

    def siparis_secildi(self):
        row = self.tblSiparisler.currentRow()
        if row < 0:
            return
        self.secili_siparis_id = self.tblSiparisler.item(row, 0).text()
        mevcut_durum = self.tblSiparisler.item(row, 5).text()
        self.cmbSiparisDurumGuncelle.setCurrentText(mevcut_durum)

    def siparis_detay_goster(self, row, col):
        siparis_id = self.tblSiparisler.item(row, 0).text()
        s = self.db.siparis_getir_id(siparis_id)
        if not s:
            return

        musteri = self.db.musteri_getir_id(s["musteri_id"])
        adres = f"{musteri['adres']} / {musteri['sehir']}" if musteri else "-"

        urun_satirlari = [
            f"• {u['ad']} x {u['adet']} adet ({u['ara_toplam']:.2f} TL)"
            for u in s.get("urunler", [])
        ]

        mesaj = (
            f"Müşteri: {s.get('musteri_ad', '-')}\n"
            f"Tarih: {s.get('tarih', '-')}\n"
            f"Durum: {s.get('durum', '-')}\n"
            f"Adres: {adres}\n\n"
            f"Ürünler:\n" + "\n".join(urun_satirlari) +
            f"\n\nToplam Tutar: {s.get('toplam_tutar', 0):.2f} TL"
        )
        QMessageBox.information(self, "Sipariş Detayı", mesaj)

    def yeni_siparis_ac(self):
        dialog = SiparisDialog(self.db, self)
        if dialog.exec_() == QDialog.Accepted:
            self.siparisleri_yukle()
            self.urunleri_yukle()
            self.raporlari_yukle()
            self.statusBar().showMessage("Yeni sipariş oluşturuldu.", 4000)

    def siparis_durum_guncelle(self):
        if not self.secili_siparis_id:
            QMessageBox.warning(self, "Uyarı", "Durumunu güncellemek için bir sipariş seçin.")
            return

        yeni_durum = self.cmbSiparisDurumGuncelle.currentText()
        iade_edildi = self.db.siparis_durum_guncelle(self.secili_siparis_id, yeni_durum)
        self.siparisleri_yukle()
        self.urunleri_yukle()
        self.raporlari_yukle()

        # Sipariş kargoya verildiği an otomatik PDF ve TXT fiş oluştur
        if yeni_durum == "Kargoya Verildi":
            self._fisi_disari_aktar(self.secili_siparis_id, otomatik=True)
            self.statusBar().showMessage("Sipariş kargoya verildi ve fiş oluşturuldu.", 4000)
        elif iade_edildi:
            QMessageBox.information(self, "Stok İadesi", "Sipariş iptal edildi ve ürün stokları geri eklendi.")
            self.statusBar().showMessage("Sipariş iptal edildi, stoklar iade edildi.", 4000)
        else:
            QMessageBox.information(self, "Başarılı", f"Sipariş durumu '{yeni_durum}' olarak güncellendi.")
            self.statusBar().showMessage(f"Sipariş durumu güncellendi: {yeni_durum}", 4000)

    def secili_siparis_export(self):
        if not self.secili_siparis_id:
            QMessageBox.warning(self, "Uyarı", "Fiş dışa aktarmak için bir sipariş seçin.")
            return
        self._fisi_disari_aktar(self.secili_siparis_id, otomatik=False)
        self.statusBar().showMessage("Fiş PDF ve TXT olarak dışa aktarıldı.", 4000)

    def _fisi_disari_aktar(self, siparis_id: str, otomatik: bool = False):
        siparis_doc = self.db.siparis_getir_id(siparis_id)
        if not siparis_doc:
            return
        musteri_doc = self.db.musteri_getir_id(siparis_doc["musteri_id"])
        pdf_yol, txt_yol = self.exporter.disari_aktar(siparis_doc, musteri_doc)

        baslik = "Kargo Fişi Otomatik Oluşturuldu" if otomatik else "Fiş Dışa Aktarıldı"
        QMessageBox.information(
            self,
            baslik,
            f"Sipariş fişi başarıyla dışa aktarıldı!\n\nPDF: {pdf_yol}\nTXT: {txt_yol}",
        )

    def siparis_sil(self):
        if not self.secili_siparis_id:
            QMessageBox.warning(self, "Uyarı", "Silmek için bir sipariş seçin.")
            return

        onay = QMessageBox.question(
            self, "Silme Onayı", "Seçili siparişi silmek istediğinize emin misiniz?", QMessageBox.Yes | QMessageBox.No
        )
        if onay == QMessageBox.Yes:
            self.db.siparis_sil(self.secili_siparis_id)
            self.secili_siparis_id = None
            self.siparisleri_yukle()
            self.raporlari_yukle()
            self.statusBar().showMessage("Sipariş silindi.", 4000)

    # --- RAPORLAR VE GRAFİK ---
    def raporlari_yukle(self):
        ozet = self.db.rapor_ozeti_getir()
        self.lblToplamCiro.setText(f"Toplam Ciro: {ozet['toplam_ciro']:.2f} TL")
        self.lblToplamSiparis.setText(f"Toplam Sipariş: {ozet['toplam_siparis']}")
        self.lblToplamUrun.setText(f"Toplam Ürün: {ozet['toplam_urun']}")
        self.lblKritikStokSayisi.setText(f"Kritik Stoklu Ürün: {ozet['kritik_stok']}")

        self.figure.clear()
        ax = self.figure.add_subplot(111)
        kategori_satis = ozet["kategori_satislari"]

        if kategori_satis:
            kategoriler = list(kategori_satis.keys())
            tutarlar = list(kategori_satis.values())
            ax.bar(kategoriler, tutarlar, color="#2563eb")
            ax.set_title("Kategori Bazlı Satış Tutarı (TL)")
            ax.set_ylabel("Tutar (TL)")
            ax.tick_params(axis="x", rotation=20)
        else:
            ax.text(0.5, 0.5, "Henüz satış verisi bulunmuyor.", ha="center", va="center", fontsize=12)
            ax.set_axis_off()

        self.figure.tight_layout()
        self.canvas.draw()


if __name__ == "__main__":
    app = QApplication(sys.argv)
    app.setStyleSheet(STIL)
    pencere = MainWindow()
    pencere.show()
    sys.exit(app.exec_())