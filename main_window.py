import os
from PyQt5 import uic
from PyQt5.QtCore import Qt
from PyQt5.QtGui import QColor, QFont
from PyQt5.QtWidgets import (
    QDialog,
    QHeaderView,
    QLineEdit,
    QMainWindow,
    QMessageBox,
    QTableWidgetItem,
    QVBoxLayout,
)
from matplotlib.backends.backend_qt5agg import FigureCanvasQTAgg as FigureCanvas
from matplotlib.figure import Figure

from database import Database
from dialogs_auth import SifreDegistirDialog
from dialogs_siparis import SiparisDetayDialog, SiparisDialog
from exporter import FisExporter
from models import Kullanici, Musteri, Siparis, Urun

BASE_DIR = os.path.dirname(os.path.abspath(__file__))


KATEGORILER = ["Elektronik", "Giyim", "Ev & Yaşam", "Kitap & Kırtasiye", "Kozmetik", "Spor", "Diğer"]
LOG_TURLERI = [
    "Tümü",
    "Giriş",
    "Çıkış",
    "Şifre İşlemi",
    "Kullanıcı",
    "Yetkilendirme",
    "Ürün",
    "Müşteri",
    "Sipariş",
    "Fiş Export",
]


class MainWindow(QMainWindow):
    def __init__(self, db: Database, aktif_kullanici: Kullanici):
        super().__init__()
        uic.loadUi(os.path.join(BASE_DIR, "ui", "main_window.ui"), self)

        self.db = db
        self.aktif_kullanici = aktif_kullanici
        self.cikis_yapildi = False
        self._cikis_loglandi = False
        self.exporter = FisExporter(os.path.join(BASE_DIR, "exports"))

        self.secili_urun_id = None
        self.secili_musteri_id = None
        self.secili_siparis_id = None
        self.secili_kullanici_id = None

        self.yetki_kutulari = {
            "urun_duzenle": self.chkYetkiUrunDuzenle,
            "urun_sil": self.chkYetkiUrunSil,
            "musteri_duzenle": self.chkYetkiMusteriDuzenle,
            "musteri_sil": self.chkYetkiMusteriSil,
            "siparis_islem": self.chkYetkiSiparisIslem,
            "siparis_sil": self.chkYetkiSiparisSil,
            "fis_export": self.chkYetkiFisExport,
            "rapor_goruntule": self.chkYetkiRapor,
            "log_goruntule": self.chkYetkiLog,
        }

        self._arayuzu_hazirla()
        self._yetkileri_uygula()
        self._grafik_hazirla()
        self._sinyalleri_bagla()
        self._tum_verileri_yukle()
        self.statusBar().showMessage(
            f"Oturum açıldı: {self.aktif_kullanici.ad_soyad} ({self.aktif_kullanici.rol})"
        )

    def _log(self, islem_turu: str, detay: str):
        self.db.log_ekle(self.aktif_kullanici.ad_soyad, self.aktif_kullanici.rol, islem_turu, detay)

    def closeEvent(self, event):
        if not self._cikis_loglandi:
            self._log("Çıkış", f"'{self.aktif_kullanici.kullanici_adi}' oturumu kapatıldı.")
            self._cikis_loglandi = True
        event.accept()

    def _arayuzu_hazirla(self):
        self.lblAktifKullanici.setText(f"{self.aktif_kullanici.ad_soyad} ({self.aktif_kullanici.rol})")

        # Ayarlar -> Hesap ve Oturum bilgileri
        self.lblHesapAd.setText(self.aktif_kullanici.ad_soyad)
        self.lblHesapKadi.setText(self.aktif_kullanici.kullanici_adi)
        self.lblHesapRol.setText(self.aktif_kullanici.rol)
        self.lblHesapYetki.setText(self.aktif_kullanici.yetki_ozeti())

        self.cmbUrunKategori.clear()
        self.cmbUrunKategori.addItems(KATEGORILER)

        self.cmbUrunKategoriFiltre.clear()
        self.cmbUrunKategoriFiltre.addItem("Tümü")
        self.cmbUrunKategoriFiltre.addItems(KATEGORILER)

        self.cmbSiparisDurumFiltre.clear()
        self.cmbSiparisDurumFiltre.addItem("Tümü")
        self.cmbSiparisDurumFiltre.addItems(Siparis.GECERLI_DURUMLAR)

        self.cmbLogTur.clear()
        self.cmbLogTur.addItems(LOG_TURLERI)

        self.cmbYeniKullaniciRol.clear()
        self.cmbYeniKullaniciRol.addItems(Kullanici.ROLLER)
        self.txtYeniKullaniciSifre.setEchoMode(QLineEdit.Password)

        self._tablo_yapilandir(self.tblUrunler, ["ID", "Ürün Adı", "Kategori", "Fiyat (TL)", "Stok"])
        self._tablo_yapilandir(self.tblMusteriler, ["ID", "Ad Soyad", "E-posta", "Telefon", "Şehir", "Adres"])
        self._tablo_yapilandir(
            self.tblSiparisler,
            ["ID", "Sipariş No", "Tarih", "Müşteri", "Ürün Sayısı", "Toplam (TL)", "Durum", "Son İşlem"],
        )
        self._tablo_yapilandir(self.tblKullanicilar, ["ID", "Ad Soyad", "Kullanıcı Adı", "Rol", "Kurtarma Kodu"])
        self._log_tablosu_yapilandir()

    def _yetkileri_uygula(self):
        """Kullanıcının rolüne ve müdürün tanımladığı izinlere göre ekran ve butonları kısıtlar."""
        buton_yetki_eslesmesi = [
            ("urun_duzenle", (self.btnUrunEkle, self.btnUrunGuncelle)),
            ("urun_sil", (self.btnUrunSil,)),
            ("musteri_duzenle", (self.btnMusteriEkle, self.btnMusteriGuncelle)),
            ("musteri_sil", (self.btnMusteriSil,)),
            ("siparis_islem", (self.btnYeniSiparis, self.btnSiparisDetay)),
            ("siparis_sil", (self.btnSiparisSil,)),
            ("fis_export", (self.btnFisExport,)),
        ]

        for anahtar, butonlar in buton_yetki_eslesmesi:
            izinli = self.aktif_kullanici.yetki_var_mi(anahtar)
            for btn in butonlar:
                btn.setEnabled(izinli)
                if not izinli:
                    btn.setToolTip("Bu işlem için yetkiniz bulunmuyor. Yöneticinizle iletişime geçin.")

        self.btnMenuRapor.setVisible(self.aktif_kullanici.yetki_var_mi("rapor_goruntule"))
        self.btnMenuLog.setVisible(self.aktif_kullanici.yetki_var_mi("log_goruntule"))
        self.btnMenuKullanici.setVisible(self.aktif_kullanici.yonetici_mi())
        self.btnMenuYetki.setVisible(self.aktif_kullanici.yonetici_mi())
        self.stackedAyarlar.setCurrentIndex(0)

    def _tablo_yapilandir(self, tablo, basliklar):
        tablo.setColumnCount(len(basliklar))
        tablo.setHorizontalHeaderLabels(basliklar)
        tablo.horizontalHeader().setSectionResizeMode(QHeaderView.Stretch)
        tablo.verticalHeader().setVisible(False)
        tablo.verticalHeader().setDefaultSectionSize(34)
        tablo.setSelectionBehavior(tablo.SelectRows)
        tablo.setSelectionMode(tablo.SingleSelection)
        tablo.setEditTriggers(tablo.NoEditTriggers)
        tablo.setAlternatingRowColors(True)
        tablo.setColumnHidden(0, True)

    def _log_tablosu_yapilandir(self):
        self.tblLoglar.setColumnCount(5)
        self.tblLoglar.setHorizontalHeaderLabels(["Tarih / Saat", "Kullanıcı", "Rol", "İşlem Türü", "Açıklama"])
        header = self.tblLoglar.horizontalHeader()
        header.setSectionResizeMode(0, QHeaderView.ResizeToContents)
        header.setSectionResizeMode(1, QHeaderView.ResizeToContents)
        header.setSectionResizeMode(2, QHeaderView.ResizeToContents)
        header.setSectionResizeMode(3, QHeaderView.ResizeToContents)
        header.setSectionResizeMode(4, QHeaderView.Stretch)
        self.tblLoglar.verticalHeader().setVisible(False)
        self.tblLoglar.verticalHeader().setMinimumSectionSize(34)
        self.tblLoglar.setWordWrap(True)
        self.tblLoglar.setAlternatingRowColors(True)
        self.tblLoglar.setEditTriggers(self.tblLoglar.NoEditTriggers)
        self.tblLoglar.setSelectionBehavior(self.tblLoglar.SelectRows)

    def _grafik_hazirla(self):
        self.figure = Figure(figsize=(6, 4), facecolor="#ffffff")
        self.canvas = FigureCanvas(self.figure)
        layout = QVBoxLayout(self.widgetGrafik)
        layout.setContentsMargins(0, 0, 0, 0)
        layout.addWidget(self.canvas)

    def _sinyalleri_bagla(self):
        # Ayarlar sol kategori menüsü
        self.btnMenuHesap.clicked.connect(lambda: self.ayar_sayfa_degistir(0))
        self.btnMenuRapor.clicked.connect(lambda: self.ayar_sayfa_degistir(1))
        self.btnMenuLog.clicked.connect(lambda: self.ayar_sayfa_degistir(2))
        self.btnMenuKullanici.clicked.connect(lambda: self.ayar_sayfa_degistir(3))
        self.btnMenuYetki.clicked.connect(lambda: self.ayar_sayfa_degistir(4))

        # Ayarlar -> Hesap, Rapor, Log, Kullanıcı Yönetimi ve Yetkilendirme
        self.btnSifreDegistir.clicked.connect(self.sifre_degistir_ac)
        self.btnCikisYap.clicked.connect(self.cikis_yap)
        self.btnRaporYenile.clicked.connect(self.raporlari_yukle)
        self.txtLogAra.textChanged.connect(self.loglari_yukle)
        self.cmbLogTur.currentIndexChanged.connect(self.loglari_yukle)
        self.btnLogYenile.clicked.connect(self.loglari_yukle)
        self.btnKullaniciEkle.clicked.connect(self.kullanici_ekle)
        self.btnKullaniciTemizle.clicked.connect(self.kullanici_form_temizle)
        self.btnKullaniciSil.clicked.connect(self.kullanici_sil)
        self.tblKullanicilar.cellClicked.connect(self.kullanici_secildi)
        self.cmbYetkiKullanici.currentIndexChanged.connect(self.yetki_kullanici_secildi)
        self.btnYetkiVarsayilan.clicked.connect(self.yetki_varsayilana_al)
        self.btnYetkiKaydet.clicked.connect(self.yetkileri_kaydet)

        # Ürün ekranı
        self.btnUrunEkle.clicked.connect(self.urun_ekle)
        self.btnUrunGuncelle.clicked.connect(self.urun_guncelle)
        self.btnUrunSil.clicked.connect(self.urun_sil)
        self.btnUrunTemizle.clicked.connect(self.urun_form_temizle)
        self.txtUrunAra.textChanged.connect(self.urunleri_yukle)
        self.cmbUrunKategoriFiltre.currentIndexChanged.connect(self.urunleri_yukle)
        self.chkKritikStok.stateChanged.connect(self.urunleri_yukle)
        self.tblUrunler.cellClicked.connect(self.urun_secildi)

        # Müşteri ekranı
        self.btnMusteriEkle.clicked.connect(self.musteri_ekle)
        self.btnMusteriGuncelle.clicked.connect(self.musteri_guncelle)
        self.btnMusteriSil.clicked.connect(self.musteri_sil)
        self.btnMusteriTemizle.clicked.connect(self.musteri_form_temizle)
        self.txtMusteriAra.textChanged.connect(self.musterileri_yukle)
        self.tblMusteriler.cellClicked.connect(self.musteri_secildi)

        # Sipariş ekranı
        self.btnYeniSiparis.clicked.connect(self.yeni_siparis_ac)
        self.btnSiparisDetay.clicked.connect(self.secili_siparis_detay_ac)
        self.btnFisExport.clicked.connect(self.secili_siparis_export)
        self.btnSiparisSil.clicked.connect(self.siparis_sil)
        self.txtSiparisAra.textChanged.connect(self.siparisleri_yukle)
        self.cmbSiparisDurumFiltre.currentIndexChanged.connect(self.siparisleri_yukle)
        self.tblSiparisler.cellClicked.connect(self.siparis_secildi)
        self.tblSiparisler.itemSelectionChanged.connect(self.siparis_secildi)

        self.tabWidget.currentChanged.connect(self.sekme_degisti)

    def ayar_sayfa_degistir(self, index: int):
        if index == 1 and not self.aktif_kullanici.yetki_var_mi("rapor_goruntule"):
            return
        if index == 2 and not self.aktif_kullanici.yetki_var_mi("log_goruntule"):
            return
        if index in (3, 4) and not self.aktif_kullanici.yonetici_mi():
            return

        self.stackedAyarlar.setCurrentIndex(index)
        if index == 1:
            self.raporlari_yukle()
        elif index == 2:
            self.loglari_yukle()
        elif index == 3:
            self.kullanicilari_yukle()
        elif index == 4:
            self.yetki_ekranini_yukle()

    def sifre_degistir_ac(self):
        dialog = SifreDegistirDialog(self.db, self.aktif_kullanici, self)
        if dialog.exec_() == QDialog.Accepted:
            self._log("Şifre İşlemi", "Kullanıcı kendi şifresini güncelledi.")
            self.statusBar().showMessage("Şifreniz güncellendi.", 4000)

    def cikis_yap(self):
        onay = QMessageBox.question(
            self, "Çıkış Onayı", "Oturumu kapatıp giriş ekranına dönmek istiyor musunuz?", QMessageBox.Yes | QMessageBox.No
        )
        if onay == QMessageBox.Yes:
            self.cikis_yapildi = True
            self.close()

    def _tum_verileri_yukle(self):
        self.urunleri_yukle()
        self.musterileri_yukle()
        self.siparisleri_yukle()
        if self.aktif_kullanici.yetki_var_mi("rapor_goruntule"):
            self.raporlari_yukle()
        if self.aktif_kullanici.yetki_var_mi("log_goruntule"):
            self.loglari_yukle()
        if self.aktif_kullanici.yonetici_mi():
            self.kullanicilari_yukle()
            self.yetki_ekranini_yukle()

    def sekme_degisti(self, index):
        if index == 3:
            aktif_ayar = self.stackedAyarlar.currentIndex()
            if aktif_ayar == 1 and self.aktif_kullanici.yetki_var_mi("rapor_goruntule"):
                self.raporlari_yukle()
            elif aktif_ayar == 2 and self.aktif_kullanici.yetki_var_mi("log_goruntule"):
                self.loglari_yukle()
            elif aktif_ayar == 3 and self.aktif_kullanici.yonetici_mi():
                self.kullanicilari_yukle()
            elif aktif_ayar == 4 and self.aktif_kullanici.yonetici_mi():
                self.yetki_ekranini_yukle()

    # --- ÜRÜN EKRANI ---
    def urunleri_yukle(self):
        arama = self.txtUrunAra.text()
        kategori = self.cmbUrunKategoriFiltre.currentText()
        sadece_kritik = self.chkKritikStok.isChecked()

        kayitlar = self.db.urunleri_getir(arama, kategori, sadece_kritik)
        self.tblUrunler.clearSelection()
        self.tblUrunler.setRowCount(len(kayitlar))

        for row, u in enumerate(kayitlar):
            degerler = [str(u["_id"]), u["ad"], u["kategori"], f"{u['fiyat']:.2f}", str(u["stok"])]
            kritik = u["stok"] <= 5
            for col, val in enumerate(degerler):
                item = QTableWidgetItem(val)
                if col in (3, 4):
                    item.setTextAlignment(Qt.AlignCenter)
                if kritik:
                    item.setBackground(QColor(254, 226, 226))
                    item.setForeground(QColor(153, 27, 27))
                self.tblUrunler.setItem(row, col, item)

    def urun_secildi(self, row=None, col=None):
        if row is None:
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
        if not self.aktif_kullanici.yetki_var_mi("urun_duzenle"):
            return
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
        self._log("Ürün", f"Ürün eklendi: {urun.ad} ({urun.fiyat:.2f} TL, Stok: {urun.stok})")
        self.urun_form_temizle()
        self.urunleri_yukle()
        self.statusBar().showMessage("Yeni ürün eklendi.", 4000)
        QMessageBox.information(self, "Başarılı", "Ürün başarıyla eklendi.")

    def urun_guncelle(self):
        if not self.aktif_kullanici.yetki_var_mi("urun_duzenle"):
            return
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
        self._log("Ürün", f"Ürün güncellendi: {urun.ad} ({urun.fiyat:.2f} TL, Stok: {urun.stok})")
        self.urun_form_temizle()
        self.urunleri_yukle()
        self.statusBar().showMessage("Ürün bilgileri güncellendi.", 4000)
        QMessageBox.information(self, "Başarılı", "Ürün güncellendi.")

    def urun_sil(self):
        if not self.aktif_kullanici.yetki_var_mi("urun_sil"):
            return
        if not self.secili_urun_id:
            QMessageBox.warning(self, "Uyarı", "Silmek için tablodan bir ürün seçin.")
            return

        urun_ad = self.txtUrunAd.text().strip()
        onay = QMessageBox.question(
            self, "Silme Onayı", "Seçili ürünü silmek istediğinize emin misiniz?", QMessageBox.Yes | QMessageBox.No
        )
        if onay == QMessageBox.Yes:
            self.db.urun_sil(self.secili_urun_id)
            self._log("Ürün", f"Ürün silindi: {urun_ad}")
            self.urun_form_temizle()
            self.urunleri_yukle()
            self.statusBar().showMessage("Ürün silindi.", 4000)

    # --- MÜŞTERİ EKRANI ---
    def musterileri_yukle(self):
        kayitlar = self.db.musterileri_getir(self.txtMusteriAra.text())
        self.tblMusteriler.clearSelection()
        self.tblMusteriler.setRowCount(len(kayitlar))
        for row, m in enumerate(kayitlar):
            degerler = [str(m["_id"]), m["ad_soyad"], m["email"], m["telefon"], m["sehir"], m["adres"]]
            for col, val in enumerate(degerler):
                self.tblMusteriler.setItem(row, col, QTableWidgetItem(val))

    def musteri_secildi(self, row=None, col=None):
        if row is None:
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
        if not self.aktif_kullanici.yetki_var_mi("musteri_duzenle"):
            return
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
        self._log("Müşteri", f"Müşteri eklendi: {musteri.ad_soyad} ({musteri.sehir})")
        self.musteri_form_temizle()
        self.musterileri_yukle()
        self.statusBar().showMessage("Yeni müşteri eklendi.", 4000)
        QMessageBox.information(self, "Başarılı", "Müşteri başarıyla eklendi.")

    def musteri_guncelle(self):
        if not self.aktif_kullanici.yetki_var_mi("musteri_duzenle"):
            return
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
        self._log("Müşteri", f"Müşteri güncellendi: {musteri.ad_soyad}")
        self.musteri_form_temizle()
        self.musterileri_yukle()
        self.statusBar().showMessage("Müşteri bilgileri güncellendi.", 4000)
        QMessageBox.information(self, "Başarılı", "Müşteri bilgileri güncellendi.")

    def musteri_sil(self):
        if not self.aktif_kullanici.yetki_var_mi("musteri_sil"):
            return
        if not self.secili_musteri_id:
            QMessageBox.warning(self, "Uyarı", "Silmek için tablodan bir müşteri seçin.")
            return

        musteri_ad = self.txtMusteriAd.text().strip()
        onay = QMessageBox.question(
            self, "Silme Onayı", "Seçili müşteriyi silmek istediğinize emin misiniz?", QMessageBox.Yes | QMessageBox.No
        )
        if onay == QMessageBox.Yes:
            self.db.musteri_sil(self.secili_musteri_id)
            self._log("Müşteri", f"Müşteri silindi: {musteri_ad}")
            self.musteri_form_temizle()
            self.musterileri_yukle()
            self.statusBar().showMessage("Müşteri silindi.", 4000)

    # --- SİPARİŞ EKRANI ---
    def siparisleri_yukle(self):
        arama = self.txtSiparisAra.text()
        durum = self.cmbSiparisDurumFiltre.currentText()
        kayitlar = self.db.siparisleri_getir(arama, durum)

        durum_renkleri = {
            "Hazırlanıyor": (QColor(254, 243, 199), QColor(146, 64, 14)),
            "Kısmi Kargolandı": (QColor(237, 233, 254), QColor(91, 33, 182)),
            "Kargoya Verildi": (QColor(219, 234, 254), QColor(30, 64, 175)),
            "Teslim Edildi": (QColor(209, 250, 229), QColor(6, 95, 70)),
            "İptal Edildi": (QColor(254, 226, 226), QColor(153, 27, 27)),
        }

        self.tblSiparisler.blockSignals(True)
        self.tblSiparisler.clearSelection()
        self.tblSiparisler.setRowCount(len(kayitlar))
        self.secili_siparis_id = None
        self.lblSeciliSiparis.setText("Seçili Sipariş: Tablodan bir sipariş seçin")

        for row, s in enumerate(kayitlar):
            siparis_no = f"#{str(s['_id'])[-6:].upper()}"
            urun_sayisi = sum(item["adet"] for item in s.get("urunler", []))
            durum_metni = s.get("durum", "-")
            degerler = [
                str(s["_id"]),
                siparis_no,
                s.get("tarih", "-"),
                s.get("musteri_ad", "-"),
                f"{urun_sayisi} adet",
                f"{s.get('toplam_tutar', 0):.2f}",
                durum_metni,
                s.get("son_islem_yapan", "-"),
            ]
            for col, val in enumerate(degerler):
                item = QTableWidgetItem(val)
                if col in (1, 2, 4, 5, 6, 7):
                    item.setTextAlignment(Qt.AlignCenter)
                if col == 6 and durum_metni in durum_renkleri:
                    arka, yazi = durum_renkleri[durum_metni]
                    item.setBackground(arka)
                    item.setForeground(yazi)
                    font = QFont()
                    font.setBold(True)
                    item.setFont(font)
                self.tblSiparisler.setItem(row, col, item)

        self.tblSiparisler.blockSignals(False)

    def siparis_secildi(self, *args):
        secili_satirlar = self.tblSiparisler.selectionModel().selectedRows()
        if not secili_satirlar:
            self.secili_siparis_id = None
            self.lblSeciliSiparis.setText("Seçili Sipariş: Tablodan bir sipariş seçin")
            return

        row = secili_satirlar[0].row()
        self.secili_siparis_id = self.tblSiparisler.item(row, 0).text()
        siparis_no = self.tblSiparisler.item(row, 1).text()
        musteri_ad = self.tblSiparisler.item(row, 3).text()
        mevcut_durum = self.tblSiparisler.item(row, 6).text()

        self.lblSeciliSiparis.setText(f"Seçili Sipariş: {siparis_no}  |  {musteri_ad}  |  Durum: {mevcut_durum}")

    def secili_siparis_detay_ac(self):
        if not self.aktif_kullanici.yetki_var_mi("siparis_islem"):
            return
        if not self.secili_siparis_id:
            QMessageBox.warning(self, "Uyarı", "Durum güncellemek veya detay görmek için tablodan bir sipariş seçin.")
            return
        self._siparis_detay_dialog_ac(self.secili_siparis_id)

    def _siparis_detay_dialog_ac(self, siparis_id: str):
        dialog = SiparisDetayDialog(self.db, siparis_id, self.aktif_kullanici.ad_soyad, self)
        if dialog.exec_() == QDialog.Accepted:
            siparis_no = f"#{str(siparis_id)[-6:].upper()}"
            self._log("Sipariş", f"{siparis_no} ürün durumları güncellendi -> Genel Durum: {dialog.yeni_genel_durum}")

            self.siparisleri_yukle()
            self.urunleri_yukle()

            mesajlar = [f"Genel sipariş durumu '{dialog.yeni_genel_durum}' olarak güncellendi."]
            if dialog.iade_edilenler:
                mesajlar.append("Stoğu iade edilen ürünler:\n• " + "\n• ".join(dialog.iade_edilenler))

            if dialog.yeni_kargolanan_var and self.aktif_kullanici.yetki_var_mi("fis_export"):
                self._fisi_disari_aktar(siparis_id, otomatik=True)
                self.statusBar().showMessage("Ürün kargoya verildi ve güncel fiş oluşturuldu.", 4000)
            else:
                QMessageBox.information(self, "Ürün Durumları Güncellendi", "\n\n".join(mesajlar))
                self.statusBar().showMessage(f"Sipariş güncellendi: {dialog.yeni_genel_durum}", 4000)

    def yeni_siparis_ac(self):
        if not self.aktif_kullanici.yetki_var_mi("siparis_islem"):
            return
        dialog = SiparisDialog(self.db, self.aktif_kullanici.ad_soyad, self)
        if dialog.exec_() == QDialog.Accepted:
            if dialog.olusturulan_ozet:
                self._log("Sipariş", dialog.olusturulan_ozet)
            self.siparisleri_yukle()
            self.urunleri_yukle()
            self.statusBar().showMessage("Yeni sipariş oluşturuldu.", 4000)

    def secili_siparis_export(self):
        if not self.aktif_kullanici.yetki_var_mi("fis_export"):
            return
        if not self.secili_siparis_id:
            QMessageBox.warning(self, "Uyarı", "Fiş dışa aktarmak için tablodan bir sipariş seçin.")
            return
        self._fisi_disari_aktar(self.secili_siparis_id, otomatik=False)
        self.statusBar().showMessage("Fiş PDF ve TXT olarak dışa aktarıldı.", 4000)

    def _fisi_disari_aktar(self, siparis_id: str, otomatik: bool = False):
        siparis_doc = self.db.siparis_getir_id(siparis_id)
        if not siparis_doc:
            return
        musteri_doc = self.db.musteri_getir_id(siparis_doc["musteri_id"]) if siparis_doc.get("musteri_id") else None
        pdf_yol, txt_yol = self.exporter.disari_aktar(siparis_doc, musteri_doc)

        siparis_no = f"#{str(siparis_id)[-6:].upper()}"
        mod = "otomatik" if otomatik else "manuel"
        self._log("Fiş Export", f"{siparis_no} için PDF ve TXT fişi ({mod}) oluşturuldu.")

        baslik = "Kargo Fişi Otomatik Oluşturuldu" if otomatik else "Fiş Dışa Aktarıldı"
        QMessageBox.information(
            self,
            baslik,
            f"Sipariş fişi başarıyla dışa aktarıldı!\n\nPDF: {pdf_yol}\nTXT: {txt_yol}",
        )

    def siparis_sil(self):
        if not self.aktif_kullanici.yetki_var_mi("siparis_sil"):
            return
        if not self.secili_siparis_id:
            QMessageBox.warning(self, "Uyarı", "Silmek için tablodan bir sipariş seçin.")
            return

        siparis_no = f"#{str(self.secili_siparis_id)[-6:].upper()}"
        onay = QMessageBox.question(
            self, "Silme Onayı", "Seçili siparişi silmek istediğinize emin misiniz?", QMessageBox.Yes | QMessageBox.No
        )
        if onay == QMessageBox.Yes:
            self.db.siparis_sil(self.secili_siparis_id)
            self._log("Sipariş", f"{siparis_no} numaralı sipariş silindi.")
            self.secili_siparis_id = None
            self.siparisleri_yukle()
            self.statusBar().showMessage("Sipariş silindi.", 4000)

    # --- AYARLAR -> RAPORLAR VE GRAFİK ---
    def raporlari_yukle(self):
        if not self.aktif_kullanici.yetki_var_mi("rapor_goruntule"):
            return
        ozet = self.db.rapor_ozeti_getir()
        self.lblToplamCiro.setText(f"{ozet['toplam_ciro']:.2f} TL")
        self.lblToplamSiparis.setText(str(ozet["toplam_siparis"]))
        self.lblToplamUrun.setText(str(ozet["toplam_urun"]))
        self.lblKritikStokSayisi.setText(str(ozet["kritik_stok"]))

        self.figure.clear()
        ax = self.figure.add_subplot(111)
        kategori_satis = ozet["kategori_satislari"]

        if kategori_satis:
            kategoriler = list(kategori_satis.keys())
            tutarlar = list(kategori_satis.values())
            bars = ax.bar(kategoriler, tutarlar, color="#2563eb", width=0.5)
            ax.set_ylabel("Satış Tutarı (TL)", color="#334155")
            ax.grid(axis="y", linestyle="--", alpha=0.4)
            ax.set_axisbelow(True)
            ax.spines["top"].set_visible(False)
            ax.spines["right"].set_visible(False)
            ax.tick_params(axis="x", rotation=15)

            for bar in bars:
                yukseklik = bar.get_height()
                ax.text(
                    bar.get_x() + bar.get_width() / 2,
                    yukseklik,
                    f"{yukseklik:.0f} TL",
                    ha="center",
                    va="bottom",
                    fontsize=9,
                    color="#1e293b",
                )
        else:
            ax.text(0.5, 0.5, "Henüz satış verisi bulunmuyor.", ha="center", va="center", fontsize=12, color="#64748b")
            ax.set_axis_off()

        self.figure.tight_layout()
        self.canvas.draw()

    # --- AYARLAR -> İŞLEM GEÇMİŞİ ---
    def loglari_yukle(self):
        if not self.aktif_kullanici.yetki_var_mi("log_goruntule"):
            return
        kayitlar = self.db.loglari_getir(self.txtLogAra.text(), self.cmbLogTur.currentText())
        self.tblLoglar.setRowCount(len(kayitlar))
        self.lblLogSayisi.setText(f"Listelenen kayıt: {len(kayitlar)}")

        tur_renkleri = {
            "Giriş": (QColor(209, 250, 229), QColor(6, 95, 70)),
            "Çıkış": (QColor(226, 232, 240), QColor(51, 65, 85)),
            "Şifre İşlemi": (QColor(254, 243, 199), QColor(146, 64, 14)),
            "Kullanıcı": (QColor(254, 226, 226), QColor(153, 27, 27)),
            "Yetkilendirme": (QColor(224, 231, 255), QColor(55, 48, 163)),
            "Sipariş": (QColor(219, 234, 254), QColor(30, 64, 175)),
            "Fiş Export": (QColor(237, 233, 254), QColor(91, 33, 182)),
        }

        for row, log in enumerate(kayitlar):
            degerler = [
                log.get("tarih", "-"),
                log.get("kullanici", "-"),
                log.get("rol", "-"),
                log.get("islem_turu", "-"),
                log.get("detay", "-"),
            ]
            for col, val in enumerate(degerler):
                item = QTableWidgetItem(val)
                if col in (0, 2, 3):
                    item.setTextAlignment(Qt.AlignCenter)
                if col == 3 and val in tur_renkleri:
                    arka, yazi = tur_renkleri[val]
                    item.setBackground(arka)
                    item.setForeground(yazi)
                    font = QFont()
                    font.setBold(True)
                    item.setFont(font)
                if col == 4:
                    item.setToolTip(val)
                self.tblLoglar.setItem(row, col, item)

        self.tblLoglar.resizeRowsToContents()

    # --- AYARLAR -> KULLANICI YÖNETİMİ ---
    def kullanicilari_yukle(self):
        if not self.aktif_kullanici.yonetici_mi():
            return
        kayitlar = self.db.kullanicilari_getir()
        self.tblKullanicilar.clearSelection()
        self.secili_kullanici_id = None
        self.tblKullanicilar.setRowCount(len(kayitlar))

        for row, k in enumerate(kayitlar):
            degerler = [
                str(k["_id"]),
                k.get("ad_soyad", "-"),
                k.get("kullanici_adi", "-"),
                k.get("rol", "-"),
                k.get("kurtarma_kodu", "-"),
            ]
            for col, val in enumerate(degerler):
                item = QTableWidgetItem(val)
                if col in (2, 3, 4):
                    item.setTextAlignment(Qt.AlignCenter)
                if col == 3:
                    font = QFont()
                    font.setBold(True)
                    item.setFont(font)
                    if val == "Yönetici":
                        item.setBackground(QColor(219, 234, 254))
                        item.setForeground(QColor(30, 64, 175))
                    else:
                        item.setBackground(QColor(226, 232, 240))
                        item.setForeground(QColor(51, 65, 85))
                self.tblKullanicilar.setItem(row, col, item)

    def kullanici_secildi(self, row=None, col=None):
        if row is None:
            row = self.tblKullanicilar.currentRow()
        if row < 0:
            return
        self.secili_kullanici_id = self.tblKullanicilar.item(row, 0).text()

    def kullanici_form_temizle(self):
        self.secili_kullanici_id = None
        self.txtYeniKullaniciAd.clear()
        self.txtYeniKullaniciKadi.clear()
        self.cmbYeniKullaniciRol.setCurrentIndex(0)
        self.txtYeniKullaniciSifre.clear()
        self.txtYeniKullaniciKurtarma.clear()
        self.tblKullanicilar.clearSelection()

    def kullanici_ekle(self):
        if not self.aktif_kullanici.yonetici_mi():
            return

        yeni_kullanici = Kullanici(
            kullanici_adi=self.txtYeniKullaniciKadi.text(),
            ad_soyad=self.txtYeniKullaniciAd.text(),
            rol=self.cmbYeniKullaniciRol.currentText(),
            sifre=self.txtYeniKullaniciSifre.text(),
            kurtarma_kodu=self.txtYeniKullaniciKurtarma.text(),
        )
        gecerli, hata = yeni_kullanici.dogrula()
        if not gecerli:
            QMessageBox.warning(self, "Doğrulama Hatası", hata)
            return

        try:
            self.db.kullanici_ekle(yeni_kullanici)
        except ValueError as e:
            QMessageBox.warning(self, "Kayıt Hatası", str(e))
            return

        self._log(
            "Kullanıcı",
            f"Yeni kullanıcı eklendi: {yeni_kullanici.ad_soyad} ({yeni_kullanici.kullanici_adi} - {yeni_kullanici.rol})",
        )
        self.kullanici_form_temizle()
        self.kullanicilari_yukle()
        self.yetki_ekranini_yukle()
        self.statusBar().showMessage("Yeni kullanıcı hesabı oluşturuldu.", 4000)
        QMessageBox.information(self, "Başarılı", "Kullanıcı başarıyla eklendi.")

    def kullanici_sil(self):
        if not self.aktif_kullanici.yonetici_mi():
            return
        if not self.secili_kullanici_id:
            QMessageBox.warning(self, "Uyarı", "Silmek için tablodan bir kullanıcı seçin.")
            return

        if self.secili_kullanici_id == self.aktif_kullanici.id:
            QMessageBox.warning(self, "İşlem Engellendi", "Şu an oturumu açık olan kendi hesabınızı silemezsiniz.")
            return

        hedef = self.db.kullanici_getir_id(self.secili_kullanici_id)
        if not hedef:
            return

        if hedef.get("rol") == "Yönetici" and self.db.yonetici_sayisi() <= 1:
            QMessageBox.warning(self, "İşlem Engellendi", "Sistemdeki son yönetici hesabı silinemez.")
            return

        onay = QMessageBox.question(
            self,
            "Silme Onayı",
            f"'{hedef['ad_soyad']}' ({hedef['kullanici_adi']}) hesabını silmek istediğinize emin misiniz?",
            QMessageBox.Yes | QMessageBox.No,
        )
        if onay == QMessageBox.Yes:
            self.db.kullanici_sil(self.secili_kullanici_id)
            self._log(
                "Kullanıcı",
                f"Kullanıcı silindi: {hedef['ad_soyad']} ({hedef['kullanici_adi']} - {hedef['rol']})",
            )
            self.kullanicilari_yukle()
            self.yetki_ekranini_yukle()
            self.statusBar().showMessage("Kullanıcı hesabı silindi.", 4000)

    # --- AYARLAR -> KULLANICI YETKİLENDİRME ---
    def yetki_ekranini_yukle(self):
        if not self.aktif_kullanici.yonetici_mi():
            return

        secili_id = self.cmbYetkiKullanici.currentData()
        calisanlar = self.db.kullanicilari_getir(rol="Çalışan")

        self.cmbYetkiKullanici.blockSignals(True)
        self.cmbYetkiKullanici.clear()
        for c in calisanlar:
            self.cmbYetkiKullanici.addItem(f"{c['ad_soyad']} ({c['kullanici_adi']})", str(c["_id"]))
        self.cmbYetkiKullanici.blockSignals(False)

        calisan_var = len(calisanlar) > 0
        self.grpYetkiKutular.setEnabled(calisan_var)
        self.btnYetkiKaydet.setEnabled(calisan_var)
        self.btnYetkiVarsayilan.setEnabled(calisan_var)

        if not calisan_var:
            self.lblYetkiBilgi.setText("Sistemde kayıtlı çalışan hesabı bulunmuyor. Önce 'Kullanıcı Yönetimi'nden çalışan ekleyin.")
            for chk in self.yetki_kutulari.values():
                chk.setChecked(False)
            return

        self.lblYetkiBilgi.setText(
            "Yönetici hesapları her zaman tam yetkiye sahiptir. Aşağıdan bir çalışan seçip izinlerini düzenleyebilirsiniz."
        )
        if secili_id:
            idx = self.cmbYetkiKullanici.findData(secili_id)
            if idx >= 0:
                self.cmbYetkiKullanici.setCurrentIndex(idx)

        self.yetki_kullanici_secildi()

    def yetki_kullanici_secildi(self):
        kullanici_id = self.cmbYetkiKullanici.currentData()
        if not kullanici_id:
            return

        doc = self.db.kullanici_getir_id(kullanici_id)
        if not doc:
            return

        varsayilan = Kullanici.varsayilan_yetkiler("Çalışan")
        kayitli_yetkiler = doc.get("yetkiler") or {}
        for anahtar, chk in self.yetki_kutulari.items():
            chk.setChecked(bool(kayitli_yetkiler.get(anahtar, varsayilan[anahtar])))

    def yetki_varsayilana_al(self):
        varsayilan = Kullanici.varsayilan_yetkiler("Çalışan")
        for anahtar, chk in self.yetki_kutulari.items():
            chk.setChecked(varsayilan[anahtar])

    def yetkileri_kaydet(self):
        if not self.aktif_kullanici.yonetici_mi():
            return

        kullanici_id = self.cmbYetkiKullanici.currentData()
        if not kullanici_id:
            QMessageBox.warning(self, "Uyarı", "Yetkilendirilecek bir çalışan seçin.")
            return

        hedef = self.db.kullanici_getir_id(kullanici_id)
        if not hedef:
            return

        yeni_yetkiler = {anahtar: chk.isChecked() for anahtar, chk in self.yetki_kutulari.items()}
        self.db.kullanici_yetki_guncelle(kullanici_id, yeni_yetkiler)

        acik_sayisi = sum(1 for v in yeni_yetkiler.values() if v)
        self._log(
            "Yetkilendirme",
            f"{hedef['ad_soyad']} ({hedef['kullanici_adi']}) yetkileri güncellendi ({acik_sayisi}/{len(yeni_yetkiler)} izin aktif).",
        )
        self.statusBar().showMessage(f"{hedef['ad_soyad']} için yetkiler kaydedildi.", 4000)
        QMessageBox.information(
            self,
            "Yetkiler Güncellendi",
            f"'{hedef['ad_soyad']}' hesabının yetkileri kaydedildi.\n"
            "Değişiklikler kullanıcının bir sonraki oturum açışında geçerli olacaktır.",
        )
