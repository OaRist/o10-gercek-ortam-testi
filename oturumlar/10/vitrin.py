"""README.md dosyasını platformun vitrinine çevirir. Çalıştıran: bash oturumlar/10/vitrin.sh"""
import json
import re
import subprocess
import sys
from pathlib import Path

KOK = Path(__file__).resolve().parents[2]
README = KOK / "README.md"
CEVAPLAR = KOK / ".lab/vitrin.json"
SORULAR = [
    ("cumle", "Platformunuz ne işe yarıyor? Tek cümle.",
     "Örnek: İstanbul'un trafik ve toplu ulaşım verisini her gece işleyip köprü bakım ekibinin sorusuna cevap veriyor."),
    ("karar", "Bu platformda verdiğiniz bir karar ve nedeni. Bir iki cümle.",
     "Örnek: Köprü raporunu saate değil silver tablosuna bağladım, çünkü gece geç biterse rapor eksik kurulurdu."),
    ("hata", "Karşılaştığınız bir hata ve çözümü. Bir iki cümle.",
     "Örnek: Panelde yolcu sayısı yolculuk diye görünüyordu; denetimdeki test iki sayının farkını gösterdi."),
]
MIMARI = """```mermaid
flowchart LR
    API["Trafik API'si<br>her gece, sayfa sayfa"] --> B[("Bronze<br>geldiği gibi")]
    P["Toplu ulaşım portalı<br>her gece üç dosya"] --> B
    B --> K{"Kalite<br>sayılar tutuyor mu?"}
    K --> S[("Silver<br>temiz, tekil")]
    S --> G[("Gold<br>köprü raporu,<br>günlük yolculuk")]
    G --> V["veri.json"]
    V --> D{"Denetim<br>GitHub Actions"}
    D --> W["Canlı panel<br>GitHub Pages"]
    K -. "sayı tutmazsa" .-> U["Telegram uyarısı<br>ve runbook"]
```"""

if not (KOK / "panel/site/veri.json").exists():
    print("EKSİK: panelin verisi yok. Önce bash panel/veri.sh çalışır.")
    sys.exit(1)
adres = subprocess.run(["git", "config", "--get", "remote.origin.url"], cwd=KOK, capture_output=True, text=True).stdout
m = re.search(r"github\.com[:/]([^/]+)/(.+?)(?:\.git)?\s*$", adres)
if not m:
    print("EKSİK: deponun GitHub adresi bulunamadı.")
    sys.exit(1)
kullanici, depo = m.groups()

onceki = json.loads(CEVAPLAR.read_text(encoding="utf-8")) if CEVAPLAR.exists() else {}
cevaplar = {}
print("Üç soruya kendi cümlelerinizle cevap verin; her cevaptan sonra Enter.\n")
for no, (ad, soru, ornek) in enumerate(SORULAR, 1):
    print(f"{no}. {soru}")
    print(f"   {'Önceki cevabınız: ' + onceki[ad] + '  (Enter: aynı kalsın)' if ad in onceki else ornek}")
    while True:
        cevap = input("   > ").strip() or onceki.get(ad, "")
        if len(cevap) >= 20:
            break
        print("   Cevap çok kısa; bir cümle yazın.")
    cevaplar[ad] = cevap
    print()
CEVAPLAR.write_text(json.dumps(cevaplar, ensure_ascii=False, indent=2), encoding="utf-8")

ozet = json.loads((KOK / "panel/site/veri.json").read_text(encoding="utf-8"))["ozet"]
toplam = f"{ozet['toplam_yolculuk']:,}".replace(",", ".")
eski = README.read_text(encoding="utf-8") if README.exists() else ""
if re.search(r"^## Ortamın kurulması", eski, re.I | re.M):    # lab'ın README'si silinmez, lab klasörüne taşınır
    (KOK / "lab/KURULUM.md").write_text(eski, encoding="utf-8")

hat = f"https://github.com/{kullanici}/{depo}/actions/workflows/yayin.yml"
akis = "| Akış | Apache Kafka |\n" if (KOK / "akis").is_dir() else ""    # akış uygulamaları depodaysa
README.write_text(f"""# İstanbul Mobilite Veri Platformu

[![Yayın]({hat}/badge.svg)]({hat})

{cevaplar['cumle']}

**Canlı panel:** https://{kullanici.lower()}.github.io/{depo}/

## Neler Var

- Her gece 03.10'da iki kaynağı işleyen bir zincir: trafik API'si ve toplu ulaşım portalı.
- 5-11 Şubat 2024 haftasında {toplam} yolculuk, {ozet['hat_sayisi']} hat ve {ozet['kopru_sayisi']} köprü.
- Kaynağın bildirdiği sayı tutmazsa duran bir kalite adımı; eksik veriyle rapor kurulmuyor.
- Zincir durunca telefona gelen uyarı ve ne yapılacağını yazan bir [runbook](RUNBOOK.md).
- Her gönderimde çalışan bir denetim: gizli bilgi taraması, dbt testleri ve panel kontrolü. Denetim geçmezse panel yayına çıkmıyor.

## Mimari

{MIMARI}

| Katman | Araç |
|---|---|
| Depolama | Apache Iceberg tabloları, Apache Polaris kataloğu |
| İşleme | DuckDB, dbt, Apache Spark |
{akis}| Orkestrasyon | Apache Airflow 3 |
| Denetim ve yayın | GitHub Actions, GitHub Pages |

## Verdiğim Bir Karar

{cevaplar['karar']}

## Karşılaştığım Bir Hata

{cevaplar['hata']}

## Nereden Başlanır

| Dosya | İçerik |
|---|---|
| [dags/platform.py](dags/platform.py) | Gece zincirinin bütünü |
| [gece/dbt/models](gece/dbt/models) | Silver ve gold modelleri |
| [panel](panel) | Panelin verisi, sayfası ve denetimi |
| [.github/workflows/yayin.yml](.github/workflows/yayin.yml) | Denetim ve yayın hattı |
| [lab/KURULUM.md](lab/KURULUM.md) | Ortamın kurulması |

## Veri Ve Lisans

Kaynak: İstanbul Büyükşehir Belediyesi Açık Veri Portalı (data.ibb.gov.tr), İBB Açık Veri Lisansı. Veri eğitim için yeniden düzenlendi.

Bu platform Tech Istanbul Data Engineering Bootcamp'in bitirme projesi olarak kuruldu.
""", encoding="utf-8")
print("HAZIR: README.md yazıldı. Dosyayı VS Code'da açıp sağ tık, Open Preview ile görebilirsiniz.")
print(f"Gönderdikten sonra vitrininiz: https://github.com/{kullanici}/{depo}")
