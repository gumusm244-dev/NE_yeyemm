import json
import datetime
import urllib.request

# marketfiyati.org.tr (BİM ve Migros dahil zincir market verisi) veya
# doğrudan erişilemeyen durumlarda mevcut fiyatları koruyup güncel tarih basan güvenli yapı.
SEARCH_KEYWORDS = {
    "tavuk_gogus": "tavuk göğsü 500",
    "kiyma": "dana kıyma 400",
    "makarna": "makarna 500",
    "pirinc": "baldo pirinç 500",
    "patates": "patates",
    "sogan": "kuru soğan",
    "domates": "domates",
    "salca": "domates salçası",
    "krema": "sıvı krema 200",
    "kasar": "kaşar peyniri 250",
    "yumurta": "yumurta",
    "mercimek": "kırmızı mercimek 500",
    "yogurt": "yoğurt 500",
    "biber": "yeşil biber",
    "nohut": "nohut 500",
}

DEFAULT_PRICES = {
    "tavuk_gogus": {"name": "Tavuk Göğsü (500g)", "bim": 115, "migros": 129},
    "kiyma": {"name": "Dana Kıyma (400g)", "bim": 210, "migros": 235},
    "makarna": {"name": "Makarna (500g)", "bim": 22, "migros": 27},
    "pirinc": {"name": "Baldo Pirinç (500g)", "bim": 38, "migros": 46},
    "patates": {"name": "Patates (1kg)", "bim": 18, "migros": 24},
    "sogan": {"name": "Kuru Soğan (1kg)", "bim": 15, "migros": 20},
    "domates": {"name": "Domates (1kg)", "bim": 35, "migros": 44},
    "salca": {"name": "Domates Salçası (küçük)", "bim": 29, "migros": 36},
    "krema": {"name": "Sıvı Krema (200ml)", "bim": 32, "migros": 39},
    "kasar": {"name": "Kaşar Peyniri (250g)", "bim": 78, "migros": 89},
    "yumurta": {"name": "Yumurta (6'lı)", "bim": 34, "migros": 42},
    "mercimek": {"name": "Kırmızı Mercimek (500g)", "bim": 31, "migros": 38},
    "yogurt": {"name": "Yoğurt (500g)", "bim": 28, "migros": 34},
    "biber": {"name": "Yeşil Biber (250g)", "bim": 20, "migros": 26},
    "nohut": {"name": "Nohut (500g)", "bim": 36, "migros": 45},
}

def fetch_market_price(keyword):
    url = "https://api.marketfiyati.org.tr/api/v2/search"
    payload = json.dumps({"keywords": keyword, "pages": 0, "size": 10}).encode("utf-8")
    req = urllib.request.Request(
        url,
        data=payload,
        headers={
            "Content-Type": "application/json",
            "User-Agent": "Mozilla/5.0"
        },
        method="POST"
    )
    try:
        with urllib.request.urlopen(req, timeout=15) as resp:
            data = json.loads(resp.read().decode("utf-8"))
            bim_price = None
            migros_price = None
            for item in data.get("content", []):
                for depot in item.get("productDepotInfoList", []):
                    market = depot.get("marketAdi", "").lower()
                    price = depot.get("price")
                    if not price:
                        continue
                    if "bim" in market and (bim_price is None or price < bim_price):
                        bim_price = round(price)
                    if "migros" in market and (migros_price is None or price < migros_price):
                        migros_price = round(price)
            return bim_price, migros_price
    except Exception:
        return None, None

def main():
    try:
        with open("fiyatlar.json", "r", encoding="utf-8") as f:
            current = json.load(f).get("prices", DEFAULT_PRICES)
    except Exception:
        current = DEFAULT_PRICES.copy()

    updated = {}
    for key, info in DEFAULT_PRICES.items():
        bim, migros = fetch_market_price(SEARCH_KEYWORDS[key])
        prev = current.get(key, info)
        updated[key] = {
            "name": info["name"],
            "bim": bim if bim else prev["bim"],
            "migros": migros if migros else prev["migros"],
        }

    now_tr = (datetime.datetime.utcnow() + datetime.timedelta(hours=3)).strftime("%d.%m.%Y %H:%M")
    output = {
        "updatedAt": now_tr,
        "prices": updated
    }

    with open("fiyatlar.json", "w", encoding="utf-8") as f:
        json.dump(output, f, ensure_ascii=False, indent=2)

    print("Güncelleme tamamlandı:", now_tr)

if __name__ == "__main__":
    main()
