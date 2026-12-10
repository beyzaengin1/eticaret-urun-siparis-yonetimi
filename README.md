# E-Ticaret Ürün ve Sipariş Yönetimi

Görsel Programlama dersi 2026-2027 Güz Dönemi projesi kapsamında Python, PyQt5 ve MongoDB kullanılarak geliştirilmiş masaüstü e-ticaret yönetim uygulamasıdır.

## Temel Özellikler
- **Ürün Yönetimi:** Ürün ekleme, listeleme, güncelleme, silme (CRUD), kategori ve arama filtresi, kritik stok (≤ 5) uyarısı.
- **Müşteri Yönetimi:** Müşteri kayıtları, e-posta/telefon doğrulama ve ad/telefon/şehir bazlı arama.
- **Sipariş Yönetimi:** Ek dialog üzerinden çoklu ürünlü sipariş oluşturma, otomatik stok kontrolü ve stok düşme, sipariş durumu takibi.
- **Raporlama ve Analiz:** Toplam ciro, sipariş sayısı, kritik stok özeti ve kategori bazlı satış grafiği (Matplotlib).
- **Gelişmiş Özellik (PDF/TXT Dışa Aktarma):** Sipariş durumu "Kargoya Verildi" olarak güncellendiğinde veya manuel talep edildiğinde kargo/sipariş fişinin otomatik olarak `.pdf` ve `.txt` formatında `exports/` klasörüne kaydedilmesi.

## Kullanılan Teknolojiler ve Kütüphaneler
- Python 3
- PyQt5 & Qt Designer
- MongoDB & PyMongo
- ReportLab (PDF fiş oluşturma)
- Matplotlib (Grafik görselleştirme)

## Kurulum ve Çalıştırma
1. Bilgisayarınızda **MongoDB** servisinin çalıştığından emin olun (`localhost:27017`).
2. Gerekli kütüphaneleri yükleyin:
   ```bash
   pip install -r requirements.txt