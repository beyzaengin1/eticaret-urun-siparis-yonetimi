import os
from datetime import datetime
from reportlab.lib.pagesizes import A4
from reportlab.pdfbase import pdfmetrics
from reportlab.pdfbase.ttfonts import TTFont
from reportlab.pdfgen import canvas


class FisExporter:
    def __init__(self, export_dir="exports"):
        self.export_dir = export_dir
        os.makedirs(self.export_dir, exist_ok=True)
        self.font_name = self._font_hazirla()

    def _font_hazirla(self):
        arial_path = r"C:\Windows\Fonts\arial.ttf"
        if os.path.exists(arial_path):
            try:
                pdfmetrics.registerFont(TTFont("ArialTR", arial_path))
                return "ArialTR"
            except Exception:
                pass
        return "Helvetica"

    def disari_aktar(self, siparis_doc: dict, musteri_doc: dict = None):
        siparis_no = str(siparis_doc["_id"])[-6:].upper()
        zaman_damgasi = datetime.now().strftime("%Y%m%d_%H%M%S")
        taban_ad = f"siparis_fisi_{siparis_no}_{zaman_damgasi}"

        txt_yol = os.path.join(self.export_dir, f"{taban_ad}.txt")
        pdf_yol = os.path.join(self.export_dir, f"{taban_ad}.pdf")

        self._txt_olustur(txt_yol, siparis_no, siparis_doc, musteri_doc)
        self._pdf_olustur(pdf_yol, siparis_no, siparis_doc, musteri_doc)
        return pdf_yol, txt_yol

    def _txt_olustur(self, dosya_yolu, siparis_no, siparis_doc, musteri_doc):
        genel_durum = siparis_doc.get("durum", "-")
        satirlar = [
            "======================================================",
            "             E-TİCARET KARGO / SİPARİŞ FİŞİ           ",
            "======================================================",
            f"Sipariş No  : #{siparis_no}",
            f"Tarih       : {siparis_doc.get('tarih', '-')}",
            f"Genel Durum : {genel_durum}",
            f"Müşteri     : {siparis_doc.get('musteri_ad', '-')}",
        ]
        if musteri_doc:
            satirlar.append(f"Telefon     : {musteri_doc.get('telefon', '-')}")
            satirlar.append(f"Adres       : {musteri_doc.get('adres', '-')} / {musteri_doc.get('sehir', '-')}")

        satirlar.append("------------------------------------------------------")
        satirlar.append("ÜRÜNLER:")
        for item in siparis_doc.get("urunler", []):
            kalem_durum = item.get("durum", genel_durum)
            satirlar.append(
                f"- {item['ad']} x {item['adet']} adet | {item['ara_toplam']:.2f} TL | Durum: [{kalem_durum}]"
            )
        satirlar.append("------------------------------------------------------")
        satirlar.append(f"AKTİF GENEL TOPLAM: {siparis_doc.get('toplam_tutar', 0):.2f} TL")
        satirlar.append("======================================================")

        with open(dosya_yolu, "w", encoding="utf-8") as f:
            f.write("\n".join(satirlar))

    def _pdf_olustur(self, dosya_yolu, siparis_no, siparis_doc, musteri_doc):
        c = canvas.Canvas(dosya_yolu, pagesize=A4)
        _, yukseklik = A4
        y = yukseklik - 60
        genel_durum = siparis_doc.get("durum", "-")

        c.setFont(self.font_name, 16)
        c.drawString(50, y, "E-TİCARET KARGO VE SİPARİŞ FİŞİ")
        y -= 30

        c.setFont(self.font_name, 11)
        bilgiler = [
            f"Sipariş No: #{siparis_no}",
            f"Sipariş Tarihi: {siparis_doc.get('tarih', '-')}",
            f"Genel Sipariş Durumu: {genel_durum}",
            f"Müşteri: {siparis_doc.get('musteri_ad', '-')}",
        ]
        if musteri_doc:
            bilgiler.append(f"Telefon: {musteri_doc.get('telefon', '-')}")
            bilgiler.append(f"Teslimat Adresi: {musteri_doc.get('adres', '-')} / {musteri_doc.get('sehir', '-')}")

        for bilgi in bilgiler:
            c.drawString(50, y, bilgi)
            y -= 20

        y -= 10
        c.line(50, y, 545, y)
        y -= 22

        c.setFont(self.font_name, 11)
        c.drawString(50, y, "Ürün Adı")
        c.drawString(230, y, "Adet")
        c.drawString(280, y, "Birim Fiyat")
        c.drawString(365, y, "Tutar")
        c.drawString(440, y, "Ürün Durumu")
        y -= 12
        c.line(50, y, 545, y)
        y -= 20

        c.setFont(self.font_name, 10)
        for item in siparis_doc.get("urunler", []):
            kalem_durum = item.get("durum", genel_durum)
            c.drawString(50, y, str(item["ad"])[:28])
            c.drawString(235, y, str(item["adet"]))
            c.drawString(280, y, f"{item['birim_fiyat']:.2f} TL")
            c.drawString(365, y, f"{item['ara_toplam']:.2f} TL")
            c.drawString(440, y, kalem_durum)
            y -= 18

        y -= 10
        c.line(50, y, 545, y)
        y -= 25
        c.setFont(self.font_name, 12)
        c.drawString(310, y, f"AKTİF GENEL TOPLAM: {siparis_doc.get('toplam_tutar', 0):.2f} TL")

        c.save()