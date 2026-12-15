import os
import sys
from PyQt5 import uic
from PyQt5.QtCore import Qt
from PyQt5.QtGui import QColor, QFont
from PyQt5.QtWidgets import (
    QApplication,
    QComboBox,
    QDialog,
    QFrame,
    QHBoxLayout,
    QHeaderView,
    QLabel,
    QLineEdit,
    QMainWindow,
    QMessageBox,
    QPushButton,
    QTableWidget,
    QTableWidgetItem,
    QVBoxLayout,
)
from matplotlib.backends.backend_qt5agg import FigureCanvasQTAgg as FigureCanvas
from matplotlib.figure import Figure

from database import Database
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

STIL = """
QMainWindow, QDialog {
    background-color: #f1f5f9;
    font-family: "Segoe UI";
    font-size: 10pt;
    color: #1e293b;
}
#headerFrame {
    background-color: #1e293b;
    border-radius: 8px;
}
#lblAppTitle {
    color: #ffffff;
    font-size: 15pt;
    font-weight: bold;
}
#lblAppSubtitle {
    color: #cbd5e1;
    font-size: 9.5pt;
}
#lblAktifKullanici {
    color: #e2e8f0;
    background-color: #334155;
    border: 1px solid #475569;
    border-radius: 6px;
    padding: 6px 14px;
    font-weight: bold;
    font-size: 9.5pt;
}
QTabWidget::pane {
    border: 1px solid #cbd5e1;
    background: #ffffff;
    border-radius: 8px;
    top: -1px;
}
QTabBar::tab {
    background: #e2e8f0;
    color: #334155;
    padding: 10px 18px;
    min-width: 145px;
    border-top-left-radius: 6px;
    border-top-right-radius: 6px;
    margin-right: 4px;
    font-weight: bold;
}
QTabBar::tab:hover {
    background: #cbd5e1;
}
QTabBar::tab:selected {
    background: #2563eb;
    color: #ffffff;
    font-weight: bold;
}
#ayarMenuFrame {
    background-color: #f8fafc;
    border: 1px solid #e2e8f0;
    border-radius: 8px;
}
#lblAyarMenuBaslik {
    color: #64748b;
    font-size: 8.5pt;
    font-weight: bold;
    padding: 2px 6px 6px 6px;
}
#btnMenuHesap, #btnMenuRapor, #btnMenuLog, #btnMenuKullanici, #btnMenuYetki {
    background-color: transparent;
    color: #334155;
    text-align: left;
    padding: 10px 14px;
    border-radius: 6px;
    font-weight: bold;
}
#btnMenuHesap:hover, #btnMenuRapor:hover, #btnMenuLog:hover, #btnMenuKullanici:hover, #btnMenuYetki:hover {
    background-color: #e2e8f0;
}
#btnMenuHesap:checked, #btnMenuRapor:checked, #btnMenuLog:checked, #btnMenuKullanici:checked, #btnMenuYetki:checked {
    background-color: #2563eb;
    color: #ffffff;
}
#lblHesapEtiket1, #lblHesapEtiket2, #lblHesapEtiket3, #lblHesapEtiket4 {
    color: #64748b;
    font-weight: bold;
}
#lblHesapAd, #lblHesapKadi, #lblHesapRol, #lblHesapYetki {
    color: #0f172a;
    font-weight: 600;
}
#lblYetkiBilgi {
    color: #475569;
    font-size: 9pt;
}
QCheckBox {
    spacing: 8px;
    color: #1e293b;
    font-weight: 500;
}
QGroupBox {
    font-weight: bold;
    color: #334155;
    border: 1px solid #e2e8f0;
    border-radius: 8px;
    margin-top: 10px;
    padding: 14px 12px 12px 12px;
    background-color: #f8fafc;
}
QGroupBox::title {
    subcontrol-origin: margin;
    left: 12px;
    padding: 0 6px;
}
QLineEdit, QComboBox, QSpinBox, QDoubleSpinBox {
    background-color: #ffffff;
    color: #1e293b;
    border: 1px solid #cbd5e1;
    border-radius: 5px;
    padding: 6px 10px;
    min-height: 20px;
}
QComboBox {
    combobox-popup: 0;
}
QComboBox QAbstractItemView {
    background-color: #ffffff;
    color: #1e293b;
    border: 1px solid #cbd5e1;
    selection-background-color: #dbeafe;
    selection-color: #1e3a8a;
    outline: 0;
}
QLineEdit:focus, QComboBox:focus, QSpinBox:focus, QDoubleSpinBox:focus {
    border: 1.5px solid #2563eb;
}
QPushButton {
    background-color: #475569;
    color: #ffffff;
    border: none;
    border-radius: 6px;
    padding: 7px 14px;
    min-height: 22px;
    font-weight: bold;
}
QPushButton:hover {
    background-color: #334155;
}
QPushButton:disabled {
    background-color: #e2e8f0;
    color: #94a3b8;
}
#btnUrunEkle, #btnMusteriEkle, #btnYeniSiparis, #btnDialogKaydet, #btnRaporYenile,
#btnDetayKaydet, #btnLoginGiris, #btnSifreKaydet, #btnSifirlaKaydet, #btnLogYenile,
#btnKullaniciEkle, #btnYetkiKaydet {
    background-color: #2563eb;
}
#btnUrunEkle:hover, #btnMusteriEkle:hover, #btnYeniSiparis:hover, #btnDialogKaydet:hover,
#btnRaporYenile:hover, #btnDetayKaydet:hover, #btnLoginGiris:hover, #btnSifreKaydet:hover,
#btnSifirlaKaydet:hover, #btnLogYenile:hover, #btnKullaniciEkle:hover, #btnYetkiKaydet:hover {
    background-color: #1d4ed8;
}
#btnSifreDegistir {
    background-color: #0284c7;
    padding: 8px 18px;
}
#btnSifreDegistir:hover {
    background-color: #0369a1;
}
#btnSiparisDetay {
    background-color: #7c3aed;
}
#btnSiparisDetay:hover {
    background-color: #6d28d9;
}
#btnUrunSil, #btnMusteriSil, #btnSiparisSil, #btnCikisYap, #btnKullaniciSil {
    background-color: #dc2626;
}
#btnUrunSil:hover, #btnMusteriSil:hover, #btnSiparisSil:hover, #btnCikisYap:hover, #btnKullaniciSil:hover {
    background-color: #b91c1c;
}
#btnCikisYap {
    padding: 8px 18px;
}
#btnUrunSil:disabled, #btnMusteriSil:disabled, #btnSiparisSil:disabled,
#btnUrunEkle:disabled, #btnUrunGuncelle:disabled, #btnMusteriEkle:disabled,
#btnMusteriGuncelle:disabled, #btnYeniSiparis:disabled, #btnSiparisDetay:disabled,
#btnFisExport:disabled {
    background-color: #e2e8f0;
    color: #94a3b8;
}
#btnFisExport, #btnDialogSepeteEkle {
    background-color: #059669;
}
#btnFisExport:hover, #btnDialogSepeteEkle:hover {
    background-color: #047857;
}
#btnUrunTemizle, #btnMusteriTemizle, #btnDialogIptal, #btnDetayKapat,
#btnLoginIptal, #btnSifreIptal, #btnSifirlaIptal, #btnKullaniciTemizle, #btnYetkiVarsayilan {
    background-color: #94a3b8;
}
#btnUrunTemizle:hover, #btnMusteriTemizle:hover, #btnDialogIptal:hover, #btnDetayKapat:hover,
#btnLoginIptal:hover, #btnSifreIptal:hover, #btnSifirlaIptal:hover, #btnKullaniciTemizle:hover,
#btnYetkiVarsayilan:hover {
    background-color: #64748b;
}
#btnSifremiUnuttum {
    background-color: transparent;
    color: #2563eb;
    padding: 4px 2px;
    font-weight: bold;
    text-align: left;
}
#btnSifremiUnuttum:hover {
    background-color: transparent;
    color: #1d4ed8;
    text-decoration: underline;
}
QTableWidget {
    background-color: #ffffff;
    alternate-background-color: #f8fafc;
    gridline-color: #e2e8f0;
    border: 1px solid #cbd5e1;
    border-radius: 6px;
    selection-background-color: #dbeafe;
    selection-color: #1e3a8a;
}
QTableWidget::item {
    padding: 4px 8px;
}
QHeaderView::section {
    background-color: #f1f5f9;
    color: #334155;
    padding: 8px;
    border: none;
    border-bottom: 1px solid #cbd5e1;
    font-weight: bold;
}
#lblSeciliSiparis {
    background-color: #eff6ff;
    color: #1e40af;
    border: 1px solid #bfdbfe;
    border-radius: 5px;
    padding: 6px 10px;
    font-weight: bold;
}
#lblRaporBaslik, #lblLogBaslik, #lblDialogToplam {
    font-size: 12pt;
    font-weight: bold;
    color: #1e293b;
}
#lblLogSayisi {
    color: #64748b;
    font-weight: bold;
}
#cardCiro, #cardSiparis, #cardUrun, #cardKritik {
    background-color: #f8fafc;
    border: 1px solid #e2e8f0;
    border-radius: 8px;
    padding: 8px 12px;
}
#cardCiro { border-left: 5px solid #2563eb; }
#cardSiparis { border-left: 5px solid #059669; }
#cardUrun { border-left: 5px solid #7c3aed; }
#cardKritik { border-left: 5px solid #dc2626; }
#lblCardBaslik1, #lblCardBaslik2, #lblCardBaslik3, #lblCardBaslik4 {
    color: #64748b;
    font-size: 8.5pt;
    font-weight: bold;
}
#lblToplamCiro, #lblToplamSiparis, #lblToplamUrun, #lblKritikStokSayisi {
    color: #0f172a;
    font-size: 16pt;
    font-weight: bold;
}
QStatusBar {
    background-color: #e2e8f0;
    color: #334155;
    font-size: 9pt;
}
"""


class SifreSifirlaDialog(QDialog):
    """Kurtarma kodu doğrulaması ile unutulan şifreyi sıfırlama penceresi."""

    def __init__(self, db: Database, on_kadi: str = "", parent=None):
        super().__init__(parent)
        self.db = db
        self.setWindowTitle("Şifre Sıfırlama")
        self.setFixedSize(410, 380)
        self._arayuz_kur(on_kadi)

    def _arayuz_kur(self, on_kadi: str):
        layout = QVBoxLayout(self)
        layout.setContentsMargins(18, 18, 18, 18)
        layout.setSpacing(12)

        bilgi = QLabel("Şifrenizi sıfırlamak için kullanıcı adınızı ve hesabınıza tanımlı kurtarma kodunu girin.")
        bilgi.setWordWrap(True)
        bilgi.setStyleSheet("color: #334155;")
        layout.addWidget(bilgi)

        kart = QFrame()
        kart.setStyleSheet("background-color: #ffffff; border: 1px solid #cbd5e1; border-radius: 8px;")
        form_layout = QVBoxLayout(kart)
        form_layout.setContentsMargins(14, 14, 14, 14)
        form_layout.setSpacing(6)

        lbl_kadi = QLabel("Kullanıcı Adı:")
        lbl_kadi.setStyleSheet("border: none; font-weight: bold;")
        self.txtKullaniciAdi = QLineEdit()
        self.txtKullaniciAdi.setText(on_kadi)
        self.txtKullaniciAdi.setPlaceholderText("Örn: admin veya personel")

        lbl_kod = QLabel("Kurtarma Kodu:")
        lbl_kod.setStyleSheet("border: none; font-weight: bold;")
        self.txtKurtarmaKodu = QLineEdit()
        self.txtKurtarmaKodu.setPlaceholderText("Hesaba tanımlı kurtarma kodu")

        lbl_yeni = QLabel("Yeni Şifre (en az 4 karakter):")
        lbl_yeni.setStyleSheet("border: none; font-weight: bold;")
        self.txtYeniSifre = QLineEdit()
        self.txtYeniSifre.setEchoMode(QLineEdit.Password)

        lbl_tekrar = QLabel("Yeni Şifre (Tekrar):")
        lbl_tekrar.setStyleSheet("border: none; font-weight: bold;")
        self.txtYeniSifreTekrar = QLineEdit()
        self.txtYeniSifreTekrar.setEchoMode(QLineEdit.Password)

        for widget in (
            lbl_kadi,
            self.txtKullaniciAdi,
            lbl_kod,
            self.txtKurtarmaKodu,
            lbl_yeni,
            self.txtYeniSifre,
            lbl_tekrar,
            self.txtYeniSifreTekrar,
        ):
            form_layout.addWidget(widget)

        layout.addWidget(kart)

        buton_layout = QHBoxLayout()
        buton_layout.addStretch()

        btn_iptal = QPushButton("İptal")
        btn_iptal.setObjectName("btnSifirlaIptal")
        btn_iptal.clicked.connect(self.reject)

        btn_kaydet = QPushButton("Şifreyi Sıfırla")
        btn_kaydet.setObjectName("btnSifirlaKaydet")
        btn_kaydet.setDefault(True)
        btn_kaydet.clicked.connect(self.sifreyi_sifirla)

        buton_layout.addWidget(btn_iptal)
        buton_layout.addWidget(btn_kaydet)
        layout.addLayout(buton_layout)

    def sifreyi_sifirla(self):
        kadi = self.txtKullaniciAdi.text().strip()
        kod = self.txtKurtarmaKodu.text().strip()
        yeni = self.txtYeniSifre.text().strip()
        tekrar = self.txtYeniSifreTekrar.text().strip()

        if not kadi or not kod or not yeni or not tekrar:
            QMessageBox.warning(self, "Eksik Bilgi", "Tüm alanları doldurmalısınız.")
            return

        if len(yeni) < 4:
            QMessageBox.warning(self, "Geçersiz Şifre", "Yeni şifre en az 4 karakter olmalıdır.")
            return

        if yeni != tekrar:
            QMessageBox.warning(self, "Uyuşmazlık", "Yeni şifreler birbiriyle eşleşmiyor.")
            return

        kullanici = self.db.kullanici_sifre_sifirla(kadi, kod, yeni)
        if not kullanici:
            QMessageBox.warning(self, "Doğrulama Hatası", "Kullanıcı adı veya kurtarma kodu hatalı.")
            self.txtKurtarmaKodu.clear()
            self.txtKurtarmaKodu.setFocus()
            return

        self.db.log_ekle(kullanici.ad_soyad, kullanici.rol, "Şifre İşlemi", "Kurtarma kodu ile şifre sıfırlandı.")
        QMessageBox.information(self, "Başarılı", "Şifreniz sıfırlandı. Yeni şifrenizle giriş yapabilirsiniz.")
        self.accept()


class LoginDialog(QDialog):
    """Yönetici ve Çalışan rollerini ayıran giriş penceresi."""

    def __init__(self, db: Database, parent=None):
        super().__init__(parent)
        self.db = db
        self.aktif_kullanici = None

        self.setWindowTitle("Sistem Girişi - E-Ticaret Yönetim")
        self.setFixedSize(430, 325)
        self._arayuz_kur()

    def _arayuz_kur(self):
        ana_layout = QVBoxLayout(self)
        ana_layout.setContentsMargins(20, 20, 20, 20)
        ana_layout.setSpacing(14)

        ust_kart = QFrame()
        ust_kart.setStyleSheet("background-color: #1e293b; border-radius: 8px;")
        ust_layout = QVBoxLayout(ust_kart)
        ust_layout.setContentsMargins(16, 14, 16, 14)

        baslik = QLabel("E-Ticaret Yönetim Paneli")
        baslik.setStyleSheet("color: #ffffff; font-size: 14pt; font-weight: bold;")
        alt_baslik = QLabel("Devam etmek için kullanıcı bilgilerinizi girin")
        alt_baslik.setStyleSheet("color: #cbd5e1; font-size: 9pt;")
        ust_layout.addWidget(baslik)
        ust_layout.addWidget(alt_baslik)
        ana_layout.addWidget(ust_kart)

        form_kart = QFrame()
        form_kart.setStyleSheet("background-color: #ffffff; border: 1px solid #cbd5e1; border-radius: 8px;")
        form_layout = QVBoxLayout(form_kart)
        form_layout.setContentsMargins(16, 14, 16, 14)
        form_layout.setSpacing(8)

        lbl_kadi = QLabel("Kullanıcı Adı:")
        lbl_kadi.setStyleSheet("border: none; font-weight: bold;")
        self.txtKullaniciAdi = QLineEdit()
        self.txtKullaniciAdi.setPlaceholderText("Kullanıcı adınızı girin")

        lbl_sifre = QLabel("Şifre:")
        lbl_sifre.setStyleSheet("border: none; font-weight: bold;")
        self.txtSifre = QLineEdit()
        self.txtSifre.setPlaceholderText("Şifrenizi girin")
        self.txtSifre.setEchoMode(QLineEdit.Password)

        form_layout.addWidget(lbl_kadi)
        form_layout.addWidget(self.txtKullaniciAdi)
        form_layout.addWidget(lbl_sifre)
        form_layout.addWidget(self.txtSifre)
        ana_layout.addWidget(form_kart)

        buton_layout = QHBoxLayout()

        btn_unuttum = QPushButton("Şifremi Unuttum")
        btn_unuttum.setObjectName("btnSifremiUnuttum")
        btn_unuttum.setCursor(Qt.PointingHandCursor)
        btn_unuttum.clicked.connect(self.sifremi_unuttum_ac)

        btn_iptal = QPushButton("Kapat")
        btn_iptal.setObjectName("btnLoginIptal")
        btn_iptal.clicked.connect(self.reject)

        btn_giris = QPushButton("Giriş Yap")
        btn_giris.setObjectName("btnLoginGiris")
        btn_giris.setDefault(True)
        btn_giris.clicked.connect(self.giris_kontrol)

        buton_layout.addWidget(btn_unuttum)
        buton_layout.addStretch()
        buton_layout.addWidget(btn_iptal)
        buton_layout.addWidget(btn_giris)
        ana_layout.addLayout(buton_layout)

    def sifremi_unuttum_ac(self):
        dialog = SifreSifirlaDialog(self.db, self.txtKullaniciAdi.text().strip(), self)
        if dialog.exec_() == QDialog.Accepted:
            self.txtSifre.clear()
            self.txtSifre.setFocus()

    def giris_kontrol(self):
        kadi = self.txtKullaniciAdi.text().strip()
        sifre = self.txtSifre.text().strip()

        if not kadi or not sifre:
            QMessageBox.warning(self, "Eksik Bilgi", "Kullanıcı adı ve şifre boş bırakılamaz.")
            return

        kullanici = self.db.kullanici_dogrula(kadi, sifre)
        if not kullanici:
            QMessageBox.warning(self, "Giriş Başarısız", "Kullanıcı adı veya şifre hatalı.")
            self.txtSifre.clear()
            self.txtSifre.setFocus()
            return

        self.db.log_ekle(
            kullanici.ad_soyad,
            kullanici.rol,
            "Giriş",
            f"'{kullanici.kullanici_adi}' hesabı ile oturum açıldı.",
        )
        self.aktif_kullanici = kullanici
        self.accept()


class SifreDegistirDialog(QDialog):
    """Aktif kullanıcının kendi şifresini değiştirdiği pencere."""

    def __init__(self, db: Database, aktif_kullanici: Kullanici, parent=None):
        super().__init__(parent)
        self.db = db
        self.aktif_kullanici = aktif_kullanici

        self.setWindowTitle("Şifre Değiştir")
        self.setFixedSize(400, 315)
        self._arayuz_kur()

    def _arayuz_kur(self):
        layout = QVBoxLayout(self)
        layout.setContentsMargins(18, 18, 18, 18)
        layout.setSpacing(12)

        bilgi = QLabel(f"Hesap: <b>{self.aktif_kullanici.ad_soyad}</b> ({self.aktif_kullanici.kullanici_adi})")
        bilgi.setStyleSheet("color: #334155;")
        layout.addWidget(bilgi)

        kart = QFrame()
        kart.setStyleSheet("background-color: #ffffff; border: 1px solid #cbd5e1; border-radius: 8px;")
        form_layout = QVBoxLayout(kart)
        form_layout.setContentsMargins(14, 14, 14, 14)
        form_layout.setSpacing(6)

        lbl_mevcut = QLabel("Mevcut Şifre:")
        lbl_mevcut.setStyleSheet("border: none; font-weight: bold;")
        self.txtMevcutSifre = QLineEdit()
        self.txtMevcutSifre.setEchoMode(QLineEdit.Password)

        lbl_yeni = QLabel("Yeni Şifre (en az 4 karakter):")
        lbl_yeni.setStyleSheet("border: none; font-weight: bold;")
        self.txtYeniSifre = QLineEdit()
        self.txtYeniSifre.setEchoMode(QLineEdit.Password)

        lbl_tekrar = QLabel("Yeni Şifre (Tekrar):")
        lbl_tekrar.setStyleSheet("border: none; font-weight: bold;")
        self.txtYeniSifreTekrar = QLineEdit()
        self.txtYeniSifreTekrar.setEchoMode(QLineEdit.Password)

        form_layout.addWidget(lbl_mevcut)
        form_layout.addWidget(self.txtMevcutSifre)
        form_layout.addWidget(lbl_yeni)
        form_layout.addWidget(self.txtYeniSifre)
        form_layout.addWidget(lbl_tekrar)
        form_layout.addWidget(self.txtYeniSifreTekrar)
        layout.addWidget(kart)

        buton_layout = QHBoxLayout()
        buton_layout.addStretch()

        btn_iptal = QPushButton("İptal")
        btn_iptal.setObjectName("btnSifreIptal")
        btn_iptal.clicked.connect(self.reject)

        btn_kaydet = QPushButton("Şifreyi Güncelle")
        btn_kaydet.setObjectName("btnSifreKaydet")
        btn_kaydet.setDefault(True)
        btn_kaydet.clicked.connect(self.sifreyi_kaydet)

        buton_layout.addWidget(btn_iptal)
        buton_layout.addWidget(btn_kaydet)
        layout.addLayout(buton_layout)

def sifreyi_kaydet(self):
        mevcut = self.txtMevcutSifre.text().strip()
        yeni = self.txtYeniSifre.text().strip()
        tekrar = self.txtYeniSifreTekrar.text().strip()

        if not mevcut or not yeni or not tekrar:
            QMessageBox.warning(self, "Eksik Bilgi", "Tüm şifre alanlarını doldurmalısınız.")
            return

        if Kullanici.sifre_hashle(mevcut) != self.aktif_kullanici.sifre:
            QMessageBox.warning(self, "Hata", "Mevcut şifrenizi yanlış girdiniz.")
            self.txtMevcutSifre.clear()
            self.txtMevcutSifre.setFocus()
            return

        if len(yeni) < 4:
            QMessageBox.warning(self, "Geçersiz Şifre", "Yeni şifre en az 4 karakter olmalıdır.")
            return

        if yeni != tekrar:
            QMessageBox.warning(self, "Uyuşmazlık", "Yeni şifre ve tekrar alanı birbiriyle eşleşmiyor.")
            return

        if yeni == mevcut:
            QMessageBox.warning(self, "Uyarı", "Yeni şifre mevcut şifrenizle aynı olamaz.")
            return

        self.db.kullanici_sifre_guncelle(self.aktif_kullanici.id, yeni)
        self.aktif_kullanici.sifre = Kullanici.sifre_hashle(yeni)
        QMessageBox.information(self, "Başarılı", "Şifreniz başarıyla güncellendi.")
        self.accept() 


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


def main():
    app = QApplication(sys.argv)
    app.setStyle("Fusion")
    app.setStyleSheet(STIL)

    db = Database()
    try:
        db.baglanti_test()
        db.varsayilan_kullanicilari_olustur()
    except Exception as e:
        QMessageBox.critical(
            None,
            "Veritabanı Hatası",
            "MongoDB sunucusuna bağlanılamadı!\n"
            "Lütfen MongoDB servisinin çalıştığından emin olun.\n\n"
            f"Detay: {e}",
        )
        sys.exit(1)

    while True:
        login = LoginDialog(db)
        if login.exec_() != QDialog.Accepted:
            break

        pencere = MainWindow(db, login.aktif_kullanici)
        pencere.show()
        app.exec_()

        cikis_yapildi = pencere.cikis_yapildi
        pencere.deleteLater()
        if not cikis_yapildi:
            break


if __name__ == "__main__":
    main()