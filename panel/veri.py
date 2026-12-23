"""Panelin veri dosyası: üretim tabloları -> panel/site/veri.json. Çalıştıran: bash panel/veri.sh"""
import json
import os
import re
import subprocess
import sys
from datetime import datetime
from pathlib import Path
from zoneinfo import ZoneInfo

import duckdb

KOK = Path(__file__).resolve().parents[1]
HEDEF = KOK / "panel/site/veri.json"
ISTEK = KOK / "panel/istek.md"


def sayi(n):
    return f"{n:,}".replace(",", ".")


# 1. Üretim tablosu: model üretim hedefiyle kurulur ve testleri çalışır
print("1/2 Üretim tablosu: lake.gold.yolculuk_gunluk")
dbt = subprocess.run(["dbt-core", "build", "--project-dir", "gece/dbt", "--select", "yolculuk_gunluk",
                      "yolculuk_toplami"], cwd=KOK, capture_output=True, text=True)
if dbt.returncode != 0:
    print("HATA: tablo kurulamadı ya da testi geçmedi. Nedeni denetim yazar: bash panel/denetle.sh")
    sys.exit(1)

# 2. Görünümler JSON dosyasına
print("2/2 Panelin verisi: panel/site/veri.json")
b = duckdb.connect()
b.execute((KOK / ".lab/baglan.sql").read_text(encoding="utf-8"))
b.execute((KOK / "panel/veri.sql").read_text(encoding="utf-8"))
gorunumler = [g for (g,) in b.execute("SELECT view_name FROM duckdb_views() WHERE temporary AND NOT internal "
                                      "ORDER BY view_oid").fetchall()]
veri = {"guncelleme": datetime.now(ZoneInfo("Europe/Istanbul")).strftime("%Y-%m-%d %H:%M")}
for ad in gorunumler:
    sorgu = b.execute(f'SELECT * FROM "{ad}"')
    kolonlar = [k[0] for k in sorgu.description]
    satirlar = [dict(zip(kolonlar, s)) for s in sorgu.fetchall()]
    veri[ad] = satirlar[0] if ad == "ozet" else satirlar
b.close()

parcalar = []
for ad, deger in veri.items():
    if isinstance(deger, list):    # her satır kendi satırında: dosya gözle okunabilsin
        ic = ",\n".join("    " + json.dumps(s, ensure_ascii=False) for s in deger)
        parcalar.append(f'  "{ad}": [\n{ic}\n  ]')
    else:
        parcalar.append(f'  "{ad}": {json.dumps(deger, ensure_ascii=False)}')
metin = "{\n" + ",\n".join(parcalar) + "\n}\n"
HEDEF.write_text(metin, encoding="utf-8")
if ISTEK.exists() and "AIRFLOW_CTX_DAG_ID" not in os.environ:    # AI asistanına verilecek isteğin veri bölümü de yenilenir
    ISTEK.write_text(re.sub(r"```json\n.*?```", lambda _: f"```json\n{metin}```", ISTEK.read_text(encoding="utf-8"),
                            flags=re.S), encoding="utf-8")

o, k = veri["ozet"], veri["kopruler"]
saat = max(veri["saatlik"], key=lambda s: s["yolculuk"])
halic = next(x for x in k if x["kopru"].startswith("Haliç"))
boyut = f"{HEDEF.stat().st_size / 1024:.1f}".replace(".", ",")
print(f"\nYazıldı: panel/site/veri.json, {boyut} KB. Bölümler: {', '.join(gorunumler)}")
print("Aynı veri panel/istek.md dosyasındaki isteğe de eklendi.\n")
print("Panelde aranacak üç sayı:")
print(f"  Haftanın toplam yolculuğu         {sayi(o['toplam_yolculuk'])}")
print(f"  En yoğun saat                     {saat['saat']:02d}.00, {sayi(saat['yolculuk'])} yolculuk")
print(f"  Haliç Köprüsü'nün en sakin saati  {halic['en_sakin_saat']:02d}.00, ortalama {halic['en_sakin_arac']} araç")
