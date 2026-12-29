# E-Ticaret Ürün ve Sipariş Yönetimi

Görsel Programlama dersi 2026-2027 Güz Dönemi projesi kapsamında Python, PyQt5 ve MongoDB kullanılarak geliştirilmiş masaüstü e-ticaret yönetim uygulamasıdır.

## Temel Özellikler ve Ekranlar
- **Giriş ve Güvenlik:** Yönetici ve Çalışan rolleri için kullanıcı giriş ekranı, şifrelerin veritabanında **SHA-256** algoritmasıyla hash'lenerek saklanması, uygulama içi şifre değiştirme ve kurtarma kodu doğrulamasıyla "Şifremi Unuttum" şifre sıfırlama özelliği.
- **Ürün Yönetimi:** Ürün ekleme, listeleme, güncelleme ve silme (CRUD), ürün adı/kategori bazlı arama ve kritik stok (5 ve altı) renklendirmesi ile filtresi.
- **Müşteri Yönetimi:** Müşteri ekleme, listeleme, düzenleme ve silme (CRUD), e-posta/telefon doğrulaması ve ad soyad, telefon veya şehre göre arama.
- **Sipariş Yönetimi ve Ürün Bazlı Takip:** Ek pencere üzerinden çoklu ürünlü sipariş oluşturma, otomatik stok kontrolü ve stok düşme, müşteri adına ve sipariş durumuna göre arama/filtreleme ile sipariş silme. "Durum Güncelle / Detay" ekranından siparişteki her ürünün durumunu ayrı ayrı güncelleyebilme (*Kısmi Kargolandı* desteği), iptal edilen ürünlerin stoğunu otomatik iade etme (çift iptal korumasıyla) ve siparişte son işlem yapan kullanıcıyı takip etme.
- **PDF ve TXT Kargo Fişi Dışa Aktarma:** Bir siparişteki ürünlerin durumu "Kargoya Verildi" yapıldığında otomatik olarak veya manuel talep edildiğinde ürün bazlı durumları içeren kargo/sipariş fişinin `.pdf` ve `.txt` formatında `exports/` klasörüne kaydedilmesi.
- **Ayarlar Sekmesi (Kategori Bazlı Yönetim Paneli):**
  - **Hesap ve Oturum:** Aktif kullanıcı bilgileri, yetki kapsamı özeti, şifre değiştirme ve çıkış yapma.
  - **Raporlar ve Analiz:** Toplam ciro, aktif sipariş, kayıtlı ürün, kritik stok özet kartları ve Matplotlib ile kategori bazlı satış grafiği *(Yönetici veya ilgili izni verilen kullanıcılar görür)*.
  - **İşlem Geçmişi (Log):** Kullanıcıların giriş-çıkış saatleri ile tüm ürün, müşteri, sipariş, şifre, kullanıcı ve yetkilendirme işlemlerinin arama ve işlem türüne göre filtrelenebilir kaydı *(Yönetici veya ilgili izni verilen kullanıcılar görür)*.
  - **Kullanıcı Yönetimi (Yönetici):** Sisteme birden fazla Yönetici veya Çalışan hesabı ekleme, listeleme ve silme (aynı kullanıcı adını, aktif oturumdaki kendi hesabını ve son yöneticiyi silmeyi engelleme).
  - **Kullanıcı Yetkilendirme (Yönetici):** Her çalışan için 9 ayrı işlem ve ekran iznini (ürün/müşteri/sipariş düzenleme ve silme, fiş dışa aktarma, raporları ve işlem geçmişini görme) tek tek açıp kapatabilme veya varsayılana sıfırlama.

## Örnek Kullanıcı Bilgileri
Uygulama ilk kez çalıştırıldığında veritabanında kullanıcı yoksa otomatik olarak şu iki örnek hesap oluşturulur (şifreler MongoDB'ye SHA-256 özeti olarak kaydedilir):
- **Yönetici (Tam Yetki):** Kullanıcı adı: `admin` | Şifre: `admin123` | Kurtarma Kodu: `YONETICI-2026`
- **Çalışan (Varsayılan Operasyon Yetkisi):** Kullanıcı adı: `personel` | Şifre: `pers123` | Kurtarma Kodu: `PERS-2026` *(Varsayılan olarak silme işlemleri, Raporlar ve İşlem Geçmişi kısıtlıdır; Yönetici tarafından "Kullanıcı Yetkilendirme" ekranından özelleştirilebilir)*

## Proje Dosya Yapısı
- `main.py` : Uygulamanın giriş noktası; tema, veritabanı bağlantı kontrolü ve giriş/ana pencere akışını başlatır
- `main_window.py` : Ana pencere (`MainWindow`), sekmeler, grafik, işlem geçmişi ve yetkilendirme ekranları
- `dialogs_auth.py` : Giriş, şifre sıfırlama ve şifre değiştirme dialog pencereleri
- `dialogs_siparis.py` : Yeni sipariş sepeti ve ürün bazlı durum/detay güncelleme pencereleri
- `styles.py` : PyQt5 arayüz tema ve QSS stil tanımları
- `models.py` : OOP veri modelleri (`Kullanici`, `Urun`, `Musteri`, `Siparis`), doğrulama kuralları, SHA-256 şifre özetleme ve yetki tanımları
- `database.py` : MongoDB bağlantısı, CRUD işlemleri, stok güncelleme, kullanıcı yetkilendirme ve işlem geçmişi kayıtları
- `exporter.py` : ReportLab ile PDF ve TXT sipariş/kargo fişi dışa aktarma modülü
- `ui/` : Qt Designer ile hazırlanmış `.ui` arayüz dosyaları (`main_window.ui`, `siparis_dialog.ui`)
- `exports/` : Dışa aktarılan PDF ve TXT sipariş fişlerinin kaydedildiği klasör
- `requirements.txt` : Proje bağımlılıkları
- `.gitignore` : Önbellek ve geçici çıktı dosyaları için Git hariç tutma kuralları

## Kullanılan Teknolojiler ve Kütüphaneler
- Python 3
- PyQt5 & Qt Designer
- MongoDB & PyMongo
- ReportLab (PDF fiş oluşturma)
- Matplotlib (Kategori bazlı satış grafiği)

## Kurulum ve Çalıştırma
Uygulama ilk kez açıldığında `eticaret_db` veritabanı ve `kullanicilar`, `islem_kayitlari`, `urunler`, `musteriler`, `siparisler` koleksiyonları otomatik oluşturulur; ayrıca bir kurulum veya içe aktarma betiği çalıştırmanız gerekmez.

1. Bilgisayarınızda **MongoDB** servisinin çalıştığından emin olun (`mongodb://localhost:27017/`).
2. Gerekli kütüphaneleri yükleyin:
   ```bash
   pip install -r requirements.txt
   ```
3. Uygulamayı başlatın:
   ```bash
   python main.py
   ```