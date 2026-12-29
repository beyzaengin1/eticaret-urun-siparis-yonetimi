import sys
from PyQt5.QtWidgets import QApplication, QDialog, QMessageBox

from database import Database
from dialogs_auth import LoginDialog
from main_window import MainWindow
from styles import STIL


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
