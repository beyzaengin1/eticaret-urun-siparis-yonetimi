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
