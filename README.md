# İstanbul Mobilite Veri Platformu

[![Yayın](https://github.com/OaRist/o10-gercek-ortam-testi/actions/workflows/yayin.yml/badge.svg)](https://github.com/OaRist/o10-gercek-ortam-testi/actions/workflows/yayin.yml)

İstanbul'un trafik ve toplu ulaşım verisini her gece işleyip köprü bakım ekibine gece çalışması için en sakin saati söyleyen veri platformu.

**Canlı panel:** https://oarist.github.io/o10-gercek-ortam-testi/

## Neler Var

- Her gece 03.10'da iki kaynağı işleyen bir zincir: trafik API'si ve toplu ulaşım portalı.
- 5-11 Şubat 2024 haftasında 50.432.556 yolculuk, 909 hat ve 5 köprü.
- Kaynağın bildirdiği sayı tutmazsa duran bir kalite adımı; eksik veriyle rapor kurulmuyor.
- Zincir durunca telefona gelen uyarı ve ne yapılacağını yazan bir [runbook](RUNBOOK.md).
- Her gönderimde çalışan bir denetim: gizli bilgi taraması, dbt testleri ve panel kontrolü. Denetim geçmezse panel yayına çıkmıyor.

## Mimari

```mermaid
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
```

| Katman | Araç |
|---|---|
| Depolama | Apache Iceberg tabloları, Apache Polaris kataloğu |
| İşleme | DuckDB, dbt, Apache Spark |
| Orkestrasyon | Apache Airflow 3 |
| Denetim ve yayın | GitHub Actions, GitHub Pages |

## Verdiğim Bir Karar

Köprü raporunu bir saate değil, okuduğu tabloların hazır olmasına bağladım: gece geç biterse rapor eksik veriyle kurulmuyor.

## Karşılaştığım Bir Hata

Panelin yolculuk tablosu yolcu sayısını topluyordu ve hata vermeden çalışıyordu. Denetimdeki test silver ile gold arasındaki farkı gösterdi; doğru kolonla düzelttim.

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
