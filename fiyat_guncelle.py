import json
from datetime import datetime
import urllib.request

# Not: BİM ve Migros siteleri bot koruması (Cloudflare) kullandığı için
# güvenli bir temel katalog ve otomatik tarih/güncelleme yapısı kullanılır.
# İleride kendi API veya manuel fiyat revizyonlarını buradan tek satırla güncelleyebilirsin.

CATALOG = [
    # Süt & Kahvaltılık
    {"id": "sut", "ad": "Tam Yağlı Süt 1L", "kategori": "Süt & Kahvaltılık", "birim": "1L", "bim_urun": "Dost Tam Yağlı Süt 1L", "bim_fiyat": 33.50, "migros_urun": "Migros Tam Yağlı Süt 1L", "migros_fiyat": 36.95},
    {"id": "ayran", "ad": "Ayran 1L", "kategori": "İçecek", "birim": "1L", "bim_urun": "Dost Ayran 1L", "bim_fiyat": 24.50, "migros_urun": "Migros Ayran 1L", "migros_fiyat": 27.50},
    {"id": "ayran_kucuk", "ad": "Küçük Ayran 200ml", "kategori": "İçecek", "birim": "200ml", "bim_urun": "Dost Ayran 200ml", "bim_fiyat": 6.50, "migros_urun": "Sütaş Ayran 200ml", "migros_fiyat": 9.50},
    {"id": "yogurt", "ad": "Yoğurt 1.5kg", "kategori": "Süt & Kahvaltılık", "birim": "1.5kg", "bim_urun": "Dost Yoğurt 1.5kg", "bim_fiyat": 54.00, "migros_urun": "Migros Yoğurt 1.5kg", "migros_fiyat": 59.95},
    {"id": "yumurta", "ad": "Yumurta (15'li M)", "kategori": "Süt & Kahvaltılık", "birim": "15'li", "bim_urun": "Bili Bili 15'li Yumurta", "bim_fiyat": 62.50, "migros_urun": "Migros 15'li Yumurta", "migros_fiyat": 68.50},
    {"id": "kasar", "ad": "Taze Kaşar Peyniri 500g", "kategori": "Süt & Kahvaltılık", "birim": "500g", "bim_urun": "Aknaz Taze Kaşar 500g", "bim_fiyat": 139.00, "migros_urun": "Migros Taze Kaşar 500g", "migros_fiyat": 154.95},
    {"id": "beyaz_peynir", "ad": "Beyaz Peynir 500g", "kategori": "Süt & Kahvaltılık", "birim": "500g", "bim_urun": "Aknaz Tam Yağlı Peynir 500g", "bim_fiyat": 99.00, "migros_urun": "Migros Beyaz Peynir 500g", "migros_fiyat": 112.50},
    {"id": "tereyagi", "ad": "Tereyağı 250g", "kategori": "Süt & Kahvaltılık", "birim": "250g", "bim_urun": "Pervin Tereyağı 250g", "bim_fiyat": 95.00, "migros_urun": "Migros Tereyağı 250g", "migros_fiyat": 109.90},
    {"id": "sucuk", "ad": "Dana Sucuk 250g", "kategori": "Et & Tavuk", "birim": "250g", "bim_urun": "Emin Dana Kangal Sucuk 250g", "bim_fiyat": 119.00, "migros_urun": "Migros Dana Sucuk 250g", "migros_fiyat": 134.50},
    # Et & Tavuk
    {"id": "tavuk_gogus", "ad": "Tavuk Göğsü (1kg)", "kategori": "Et & Tavuk", "birim": "1kg", "bim_urun": "BİM Bonfile Göğüs 1kg", "bim_fiyat": 175.00, "migros_urun": "Migros Tavuk Göğsü 1kg", "migros_fiyat": 195.00},
    {"id": "tavuk_but", "ad": "Tavuk Kalçalı But (1kg)", "kategori": "Et & Tavuk", "birim": "1kg", "bim_urun": "BİM Kalçalı But 1kg", "bim_fiyat": 105.00, "migros_urun": "Migros Kalçalı But 1kg", "migros_fiyat": 119.90},
    {"id": "kiyma", "ad": "Dana Kıyma (500g)", "kategori": "Et & Tavuk", "birim": "500g", "bim_urun": "Emin Dana Kıyma 500g", "bim_fiyat": 245.00, "migros_urun": "Uzman Kasap Kıyma 500g", "migros_fiyat": 269.95},
    {"id": "ton_baligi", "ad": "Ton Balığı (2x160g)", "kategori": "Temel Gıda", "birim": "2'li", "bim_urun": "Dardanel/Sera Ton Balığı 2'li", "bim_fiyat": 99.00, "migros_urun": "Migros Ton Balığı 2'li", "migros_fiyat": 114.50},
    # Temel Gıda
    {"id": "makarna", "ad": "Makarna 500g", "kategori": "Temel Gıda", "birim": "500g", "bim_urun": "Cardella Makarna 500g", "bim_fiyat": 14.50, "migros_urun": "Migros Makarna 500g", "migros_fiyat": 16.50},
    {"id": "pirinc", "ad": "Baldo Pirinç 1kg", "kategori": "Temel Gıda", "birim": "1kg", "bim_urun": "Efsane Baldo Pirinç 1kg", "bim_fiyat": 64.50, "migros_urun": "Migros Baldo Pirinç 1kg", "migros_fiyat": 72.90},
    {"id": "bulgur", "ad": "Pilavlık Bulgur 1kg", "kategori": "Temel Gıda", "birim": "1kg", "bim_urun": "Saban Pilavlık Bulgur 1kg", "bim_fiyat": 26.50, "migros_urun": "Migros Pilavlık Bulgur 1kg", "migros_fiyat": 31.50},
    {"id": "mercimek", "ad": "Kırmızı Mercimek 1kg", "kategori": "Temel Gıda", "birim": "1kg", "bim_urun": "Saban Kırmızı Mercimek 1kg", "bim_fiyat": 39.50, "migros_urun": "Migros Kırmızı Mercimek 1kg", "migros_fiyat": 44.95},
    {"id": "nohut", "ad": "Nohut 1kg", "kategori": "Temel Gıda", "birim": "1kg", "bim_urun": "Saban Nohut 1kg", "bim_fiyat": 52.00, "migros_urun": "Migros Nohut 1kg", "migros_fiyat": 59.90},
    {"id": "kuru_fasulye", "ad": "Kuru Fasulye 1kg", "kategori": "Temel Gıda", "birim": "1kg", "bim_urun": "Saban Kuru Fasulye 1kg", "bim_fiyat": 59.00, "migros_urun": "Migros Kuru Fasulye 1kg", "migros_fiyat": 66.50},
    {"id": "salca", "ad": "Domates Salçası 830g", "kategori": "Temel Gıda", "birim": "830g", "bim_urun": "Yurdum Domates Salçası 830g", "bim_fiyat": 39.50, "migros_urun": "Migros Domates Salçası 830g", "migros_fiyat": 45.00},
    {"id": "siviyag", "ad": "Ayçiçek Yağı 1L", "kategori": "Temel Gıda", "birim": "1L", "bim_urun": "Sole Ayçiçek Yağı 1L", "bim_fiyat": 69.50, "migros_urun": "Migros Ayçiçek Yağı 1L", "migros_fiyat": 74.95},
    {"id": "un", "ad": "Buğday Unu 2kg", "kategori": "Temel Gıda", "birim": "2kg", "bim_urun": "Efsane Un 2kg", "bim_fiyat": 36.50, "migros_urun": "Migros Un 2kg", "migros_fiyat": 41.90},
    {"id": "seker", "ad": "Toz Şeker 1kg", "kategori": "Temel Gıda", "birim": "1kg", "bim_urun": "Efsane Toz Şeker 1kg", "bim_fiyat": 39.50, "migros_urun": "Migros Toz Şeker 1kg", "migros_fiyat": 43.50},
    # Sebze
    {"id": "patates", "ad": "Patates (1kg)", "kategori": "Sebze & Meyve", "birim": "1kg", "bim_urun": "BİM Patates 1kg", "bim_fiyat": 16.50, "migros_urun": "Migros Patates 1kg", "migros_fiyat": 19.95},
    {"id": "sogan", "ad": "Kuru Soğan (1kg)", "kategori": "Sebze & Meyve", "birim": "1kg", "bim_urun": "BİM Kuru Soğan 1kg", "bim_fiyat": 15.00, "migros_urun": "Migros Kuru Soğan 1kg", "migros_fiyat": 18.50},
    {"id": "domates", "ad": "Domates (1kg)", "kategori": "Sebze & Meyve", "birim": "1kg", "bim_urun": "BİM Domates 1kg", "bim_fiyat": 39.00, "migros_urun": "Migros Domates 1kg", "migros_fiyat": 46.90},
    {"id": "biber", "ad": "Yeşil Biber (500g)", "kategori": "Sebze & Meyve", "birim": "500g", "bim_urun": "BİM Sivri Biber 500g", "bim_fiyat": 29.00, "migros_urun": "Migros Sivri Biber 500g", "migros_fiyat": 34.95},
    # Abur Cubur & Atıştırmalık
    {"id": "cikolata_sutlu", "ad": "Sütlü Kare Çikolata 60g", "kategori": "Abur Cubur", "birim": "60g", "bim_urun": "Buono Sütlü Çikolata 60g", "bim_fiyat": 24.50, "migros_urun": "Ülker / Eti Sütlü Çikolata 60g", "migros_fiyat": 32.50},
    {"id": "gofret", "ad": "Çikolatalı Gofret", "kategori": "Abur Cubur", "birim": "Adet", "bim_urun": "Centro Çikolatalı Gofret", "bim_fiyat": 7.50, "migros_urun": "Ülker Çikolatalı Gofret", "migros_fiyat": 11.00},
    {"id": "cips_patates", "ad": "Sade Patates Cipsi (Aile)", "kategori": "Abur Cubur", "birim": "125g", "bim_urun": "Party / Patito Cips 135g", "bim_fiyat": 29.50, "migros_urun": "Lay's Klasik Aile Boy", "migros_fiyat": 42.50},
    {"id": "cips_misir", "ad": "Acı / Peynirli Mısır Cipsi", "kategori": "Abur Cubur", "birim": "130g", "bim_urun": "Party Mısır Cipsi 130g", "bim_fiyat": 27.50, "migros_urun": "Doritos Nacho / Taco", "migros_fiyat": 42.50},
    {"id": "biskuvi", "ad": "Kremalı Bisküvi 3'lü", "kategori": "Abur Cubur", "birim": "3'lü", "bim_urun": "Case / Biscolata Muadil 3'lü", "bim_fiyat": 26.50, "migros_urun": "Eti Negro / Tutku", "migros_fiyat": 36.50},
    {"id": "cekirdek", "ad": "Tuzlu Ay Çekirdeği 250g", "kategori": "Abur Cubur", "birim": "250g", "bim_urun": "Simbat Ay Çekirdeği 250g", "bim_fiyat": 29.50, "migros_urun": "Migros Ay Çekirdeği 250g", "migros_fiyat": 34.50},
    {"id": "jelibon", "ad": "Yumuşak Şeker / Jelibon", "kategori": "Abur Cubur", "birim": "80g", "bim_urun": "BİM Topi / Jelibon 80g", "bim_fiyat": 19.50, "migros_urun": "Haribo Altın Ayıcık 80g", "migros_fiyat": 29.50},
    # İçecekler
    {"id": "kola", "ad": "Kola 1.5L", "kategori": "İçecek", "birim": "1.5L", "bim_urun": "Le'Cola 1.5L", "bim_fiyat": 26.50, "migros_urun": "Coca-Cola 1.5L", "migros_fiyat": 49.50},
    {"id": "gazoz", "ad": "Sade Gazoz 1.5L", "kategori": "İçecek", "birim": "1.5L", "bim_urun": "Sırma / Le'Porty 1.5L", "bim_fiyat": 24.50, "migros_urun": "Sprite / Uludağ 1.5L", "migros_fiyat": 45.00},
    {"id": "maden_suyu", "ad": "Maden Suyu (6'lı)", "kategori": "İçecek", "birim": "6x200ml", "bim_urun": "Sırma / Beypazarı 6'lı", "bim_fiyat": 34.50, "migros_urun": "Migros / Beypazarı 6'lı", "migros_fiyat": 39.50},
    {"id": "soguk_cay", "ad": "Soğuk Çay (Şeftali) 1L", "kategori": "İçecek", "birim": "1L", "bim_urun": "Teatone Şeftali 1L", "bim_fiyat": 21.50, "migros_urun": "Lipton Ice Tea 1L", "migros_fiyat": 37.50},
    {"id": "kahve", "ad": "3'ü 1 Arada Kahve (10'lu)", "kategori": "İçecek", "birim": "10'lu", "bim_urun": "VIP 3'ü 1 Arada 10'lu", "bim_fiyat": 39.50, "migros_urun": "Nescafe 3'ü 1 Arada 10'lu", "migros_fiyat": 54.50},
    {"id": "su", "ad": "Su 5L", "kategori": "İçecek", "birim": "5L", "bim_urun": "Assu / Sırma 5L", "bim_fiyat": 22.50, "migros_urun": "Migros Su 5L", "migros_fiyat": 26.50},
]

def main():
    output = {
        "guncellenme_tarihi": datetime.now().strftime("%d.%m.%Y %H:%M"),
        "katalog": CATALOG
    }
    with open("fiyatlar.json", "w", encoding="utf-8") as f:
        json.dump(output, f, ensure_ascii=False, indent=2)
    print(f"Basarili: {len(CATALOG)} urun fiyatlar.json dosyasina yazildi.")

if __name__ == "__main__":
    main()
