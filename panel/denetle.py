"""Yayından önceki dört kontrol. Çalıştıran: bash panel/denetle.sh

1. Gizli bilgi       Depoya giden dosyalarda anahtar ya da parola var mı?
2. Python dosyaları  DAG dosyaları ve betikler hatasız derleniyor mu?
3. dbt modelleri     Modeller kuruluyor ve testleri geçiyor mu? Gold'daki sayı silver'ı tutuyor mu?
4. Panel             Sayfa sayıları veri.json'dan mı okuyor, veri dosyası tam mı?
"""
import json
import os
import re
import shutil
import subprocess
import sys
import tempfile
from pathlib import Path

import duckdb

KOK = Path(__file__).resolve().parents[1]
GITHUB = os.environ.get("GITHUB_ACTIONS") == "true" or not (KOK / ".lab/baglan.sql").exists()
AYLAR = ["Ocak", "Şubat", "Mart", "Nisan", "Mayıs", "Haziran", "Temmuz", "Ağustos", "Eylül", "Ekim", "Kasım", "Aralık"]

# Bilinen anahtar biçimleri. Kural: bulunan değer ekrana yazılmaz, yalnızca dosyası ve satırı yazılır.
KALIPLAR = {
    "Telegram bot anahtarı": r"(?<![0-9:])\d{8,10}:AA[A-Za-z0-9_-]{30,45}(?![\w-])",
    "GitHub anahtarı": r"\bgh[pousr]_[A-Za-z0-9]{36,}|\bgithub_pat_[A-Za-z0-9_]{50,}",
    "AWS anahtarı": r"\b(?:AKIA|ASIA)[0-9A-Z]{16}\b",
    "Google anahtarı": r"\bAIza[0-9A-Za-z_-]{35}\b",
    "AI servisi anahtarı": r"\bsk-[A-Za-z0-9_-]{32,}",
    "özel anahtar": r"-----BEGIN [A-Z ]*PRIVATE KEY-----",
}


def sayi(n):
    return f"{n:,}".replace(",", ".")


def tarih(t):
    return f"{t.day} {AYLAR[t.month - 1]}"


def gizli_bilgi():
    """1. Depodaki ve depoya eklenecek dosyalar taranır; .gitignore'un dışarıda tuttuğu dosyalar depoya gitmez."""
    liste = subprocess.run(["git", "ls-files", "-co", "--exclude-standard"], cwd=KOK, capture_output=True, text=True)
    dosyalar = [d for d in liste.stdout.splitlines() if d]
    lab_gizlileri = []
    ortam = KOK / ".lab/ortam.env"
    if ortam.exists():    # lab'ın kendi anahtarı da aranır; değeri hiçbir yere yazılmaz
        for ad, deger in re.findall(r"^(?:export )?(\w*(?:GIZLI|PAROLA|SIFRE)\w*)=[\"']?([^\"'\s]{12,})", ortam.read_text(), re.M):
            lab_gizlileri.append(deger)
    bulunan = []
    for ad in dosyalar:
        yol = KOK / ad
        if ad.startswith(".lab/"):
            bulunan.append(f"{ad}: lab'ın gizli dosyası depoya eklenmiş")
            continue
        if not yol.is_file() or yol.stat().st_size > 2_000_000:
            continue
        ham = yol.read_bytes()
        if b"\0" in ham[:4096]:
            continue
        for no, satir in enumerate(ham.decode("utf-8", "ignore").splitlines(), 1):
            for tur, kalip in KALIPLAR.items():
                if re.search(kalip, satir):
                    bulunan.append(f"{ad}, {no}. satır: {tur}")
            if any(g in satir for g in lab_gizlileri):
                bulunan.append(f"{ad}, {no}. satır: lab'ın gizli anahtarı")
    if bulunan:
        return False, "depoya giden dosyalarda gizli bilgi var", bulunan[:5] + [
            "Anahtar dosyadan silinir. Gönderildiyse artık gizli değildir: iptal edilir ve yenisi alınır."]
    return True, f"depoya giden {sayi(len(dosyalar))} dosyada anahtar ya da parola yok", []


def python_dosyalari():
    """2. DAG dosyaları ve panelin betikleri derlenir: yazım hatası olan bir DAG gece hiç çalışmaz."""
    dosyalar = sorted([*KOK.glob("dags/*.py"), *KOK.glob("panel/*.py")])
    for yol in dosyalar:
        try:
            compile(yol.read_text(encoding="utf-8"), str(yol), "exec")
        except SyntaxError as e:
            return False, f"{yol.relative_to(KOK)} derlenmiyor", [f"{e.lineno}. satır: {e.msg}"]
    return True, f"dags ve panel klasörlerindeki {len(dosyalar)} dosya hatasız", []


def dbt_modelleri():
    """3. Gold modeli kurulur, testleri çalışır; sayı tutmuyorsa farkı gün gün yazar."""
    dbt = shutil.which("dbt-core") or shutil.which("dbt")
    komut = [dbt, "--no-use-colors", "build", "--project-dir", "gece/dbt"]
    gecici = None
    if GITHUB:
        gecici = tempfile.mkdtemp()
        db = f"{gecici}/denetim.duckdb"
        b = duckdb.connect(db)
        b.execute("CREATE SCHEMA bronze; CREATE SCHEMA silver; CREATE SCHEMA gold;")
        ornek = KOK / "panel/denetim"
        b.execute(f"CREATE TABLE bronze.toplu_gece AS FROM read_csv('{ornek}/toplu_gece.csv')")
        b.execute(f"CREATE TABLE bronze.trafik_gece AS SELECT * REPLACE (_gece::DATE AS _gece) "
                  f"FROM read_csv('{ornek}/trafik_gece.csv', all_varchar = true)")    # API metin gönderir
        b.close()
        ortam = dict(os.environ, DENETIM_DB=db)
        komut += ["--profiles-dir", "panel/denetim", "--target", "denetim"]
        sema = "gold"
    else:
        ortam = dict(os.environ)
        komut += ["--target", "dev", "--select", "yolculuk_gunluk", "yolculuk_toplami"]
        sema = "dev_gold"
    cikti = subprocess.run(komut, cwd=KOK, capture_output=True, text=True, env=ortam).stdout
    m = re.search(r"Done\. PASS=(\d+) WARN=\d+ ERROR=(\d+)", cikti)
    if m and m.group(2) == "0":
        testler = len(re.findall(r"\[PASS in", cikti))
        yer = "geçici veritabanına, örnek veriyle" if GITHUB else "lake.dev_gold'a, gerçek veriyle"
        return True, f"modeller {yer} kuruldu; {testler} test geçti", []
    if re.search(r"yolculuk_toplami", cikti) and re.search(r"FAIL \d+ yolculuk_toplami", cikti):
        b = duckdb.connect()
        if GITHUB:
            b.execute(f"ATTACH '{db}' AS lake (READ_ONLY)")
        else:
            b.execute((KOK / ".lab/baglan.sql").read_text(encoding="utf-8"))
        farklar = b.execute(f"""
            SELECT gun, g.y, s.y FROM (SELECT gun, sum(yolculuk)::BIGINT y FROM lake.{sema}.yolculuk_gunluk GROUP BY 1) g
            FULL JOIN (SELECT transition_date gun, sum(number_of_passage)::BIGINT y FROM lake.silver.toplu_gece GROUP BY 1) s
            USING (gun) WHERE g.y IS DISTINCT FROM s.y ORDER BY gun""").fetchall()
        b.close()
        satirlar = [f"{tarih(g)}: gold tablosunda {sayi(x or 0)} yolculuk, silver tablosunda {sayi(y or 0)} yolculuk"
                    for g, x, y in farklar]
        return False, "yolculuk_gunluk kuruldu ama yolculuk sayısı silver'ı tutmuyor", satirlar + [
            "Model: gece/dbt/models/gold/yolculuk_gunluk.sql"]
    hata = [s.strip() for s in cikti.splitlines() if re.search(r"Error|FAIL|does not|not found|syntax", s)]
    hata = [re.sub(r"^\d\d:\d\d:\d\d\s+", "", s) for s in hata]
    if not cikti.strip() or "Could not find profile" in cikti or "does not have a target named" in cikti:
        hata = ["dbt'nin bağlantı dosyası eksik: önce bash oturumlar/10/hazirlik.sh"]
    return False, "dbt modeli kuramadı", hata[:4] or ["dbt çıktısı okunamadı"]


def panel():
    """4. Panelin veri dosyası ve sayfası."""
    veri_yolu, sayfa_yolu = KOK / "panel/site/veri.json", KOK / "panel/site/index.html"
    if not sayfa_yolu.exists():
        return False, "panel/site/index.html yok", []
    sayfa = sayfa_yolu.read_text(encoding="utf-8")
    if not veri_yolu.exists():
        return True, "panel verisi henüz yok; yer tutucu sayfa yayımlanır", []
    try:
        v = json.loads(veri_yolu.read_text(encoding="utf-8"))
        toplam = sum(g["rayli"] + g["karayolu"] + g["deniz"] for g in v["gunluk"])
        if toplam != v["ozet"]["toplam_yolculuk"] or len(v["saatlik"]) != 24 or len(v["kopruler"]) != 5:
            return False, "veri.json eksik ya da kendi içinde tutmuyor", ["Yeniden yazılır: bash panel/veri.sh"]
    except (ValueError, KeyError, TypeError) as e:
        return False, "veri.json okunamıyor", [f"{type(e).__name__}: {e}", "Yeniden yazılır: bash panel/veri.sh"]
    if "yer-tutucu" in sayfa:
        return True, f"veri.json tam ({sayi(toplam)} yolculuk); sayfa henüz yer tutucu", []
    sorunlar = []
    if "veri.json" not in sayfa:
        sorunlar.append("sayfa veri.json dosyasını okumuyor; sayılar sayfaya elle yazılmış olabilir")
    if re.search(rf"{toplam}|{re.escape(sayi(toplam))}", sayfa):
        sorunlar.append("toplam yolculuk sayısı sayfanın içine elle yazılmış; yeni gecede değişmez")
    dis = re.findall(r"<(?:script|link|img|iframe)[^>]+(?:src|href)\s*=\s*[\"'](?:https?:)?//([^/\"']+)", sayfa, re.I)
    if dis:
        sorunlar.append(f"sayfa dışarıdan dosya yüklüyor: {', '.join(sorted(set(dis)))}")
    if "charset" not in sayfa[:2048].lower():
        sorunlar.append("sayfanın başında <meta charset=\"utf-8\"> satırı yok; Türkçe harfler bozuk görünebilir")
    if not re.search(r"</html>\s*$", sayfa, re.I):
        sorunlar.append("sayfa yarım: </html> satırı yok, AI asistanının cevabı eksik kopyalanmış olabilir")
    if sorunlar:
        return False, "sayfa yayına hazır değil", sorunlar
    return True, f"sayfa sayıları veri.json'dan okuyor; toplam {sayi(toplam)} yolculuk", []


def main():
    os.chdir(KOK)
    ortam = "denetim ortamı (GitHub'ın makinesi, örnek veri)" if GITHUB else "geliştirme ortamı (lake.dev_gold, gerçek veri)"
    print(f"Denetim · {ortam}\n", flush=True)
    adimlar = [("Gizli bilgi", gizli_bilgi), ("Python dosyaları", python_dosyalari), ("dbt modelleri", dbt_modelleri),
               ("Panel", panel)]
    hepsi = True
    for no, (ad, islem) in enumerate(adimlar, 1):
        tamam, ozet, ayrinti = islem()
        print(f"{no}/4 {ad:<17}{'TAMAM' if tamam else 'HATA':<7}{ozet}", flush=True)
        for satir in ayrinti:
            print(f"{'':28}{satir}", flush=True)
        hepsi = hepsi and tamam
    print()
    if not hepsi:
        print("Denetim geçmedi: panel yayına çıkmaz. HATA satırının altı ne arayacağınızı söyler.")
        sys.exit(1)
    print("Denetim geçti.")


if __name__ == "__main__":
    main()
