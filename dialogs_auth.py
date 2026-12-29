from PyQt5.QtCore import Qt
from PyQt5.QtWidgets import (
    QDialog,
    QFrame,
    QHBoxLayout,
    QLabel,
    QLineEdit,
    QMessageBox,
    QPushButton,
    QVBoxLayout,
)

from database import Database
from models import Kullanici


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
