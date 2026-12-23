Bir veri panelinin web sayfasını yazmanı istiyorum. Panel, İstanbul'un toplu ulaşım ve köprü trafiği verisini işleyen bir veri platformunun son halkası. Sayılar her gece kendiliğinden yenileniyor; sayfa aynı kalıyor.

## Panel kimin için

① Panele her sabah bakan kişi: köprü bakım ekibinin gece vardiyası sorumlusu
② İlk bakışta cevabını görmek istediği soru: köprülerde bu gece hangi saatte çalışmalıyız?
③ Bu cevapla vereceği karar: şeridin kapatılacağı saat

Sayfanın en üstünde ②'nin cevabı büyük yazıyla dursun. Cevabı veriden sen hesapla. Diğer bölümleri bu kişinin işine yarayacak sırayla diz.

## Veri

Sayılar sayfayla aynı klasördeki veri.json dosyasında. Dosyanın bugünkü hali:

```json
{
  "guncelleme": "2026-12-23 21:56",
  "ozet": {"toplam_yolculuk": 50432556, "hat_sayisi": 909, "kopru_sayisi": 5, "ilk_gun": "2024-02-05", "son_gun": "2024-02-11"},
  "gunluk": [
    {"gun": "2024-02-05", "gun_adi": "Pazartesi", "rayli": 3124845, "karayolu": 4155211, "deniz": 151171},
    {"gun": "2024-02-06", "gun_adi": "Salı", "rayli": 3276029, "karayolu": 4308742, "deniz": 181155},
    {"gun": "2024-02-07", "gun_adi": "Çarşamba", "rayli": 3280960, "karayolu": 4330159, "deniz": 184685},
    {"gun": "2024-02-08", "gun_adi": "Perşembe", "rayli": 3284561, "karayolu": 4328497, "deniz": 187920},
    {"gun": "2024-02-09", "gun_adi": "Cuma", "rayli": 3426351, "karayolu": 4385889, "deniz": 205248},
    {"gun": "2024-02-10", "gun_adi": "Cumartesi", "rayli": 3040337, "karayolu": 3419577, "deniz": 239329},
    {"gun": "2024-02-11", "gun_adi": "Pazar", "rayli": 2192137, "karayolu": 2527349, "deniz": 202404}
  ],
  "saatlik": [
    {"saat": 0, "yolculuk": 131455},
    {"saat": 1, "yolculuk": 43008},
    {"saat": 2, "yolculuk": 21657},
    {"saat": 3, "yolculuk": 13429},
    {"saat": 4, "yolculuk": 15549},
    {"saat": 5, "yolculuk": 211076},
    {"saat": 6, "yolculuk": 1461254},
    {"saat": 7, "yolculuk": 3750985},
    {"saat": 8, "yolculuk": 4029557},
    {"saat": 9, "yolculuk": 2482116},
    {"saat": 10, "yolculuk": 2056768},
    {"saat": 11, "yolculuk": 2196262},
    {"saat": 12, "yolculuk": 2671517},
    {"saat": 13, "yolculuk": 2851136},
    {"saat": 14, "yolculuk": 3088957},
    {"saat": 15, "yolculuk": 3643525},
    {"saat": 16, "yolculuk": 3917177},
    {"saat": 17, "yolculuk": 4297621},
    {"saat": 18, "yolculuk": 4495899},
    {"saat": 19, "yolculuk": 3445829},
    {"saat": 20, "yolculuk": 2108676},
    {"saat": 21, "yolculuk": 1564313},
    {"saat": 22, "yolculuk": 1278960},
    {"saat": 23, "yolculuk": 655830}
  ],
  "hatlar": [
    {"hat": "34", "tur": "Karayolu", "yolculuk": 4616915},
    {"hat": "MARMARAY", "tur": "Raylı", "yolculuk": 4311626},
    {"hat": "M2", "tur": "Raylı", "yolculuk": 3218158},
    {"hat": "T1", "tur": "Raylı", "yolculuk": 2497735},
    {"hat": "M1", "tur": "Raylı", "yolculuk": 2445891},
    {"hat": "M4", "tur": "Raylı", "yolculuk": 2235544},
    {"hat": "M5", "tur": "Raylı", "yolculuk": 1976512},
    {"hat": "M7", "tur": "Raylı", "yolculuk": 1534635},
    {"hat": "T4", "tur": "Raylı", "yolculuk": 1342626},
    {"hat": "34A", "tur": "Karayolu", "yolculuk": 909026}
  ],
  "kopruler": [
    {"kopru": "15 Temmuz Şehitler Köprüsü", "en_sakin_saat": 3, "en_sakin_arac": 30, "en_yogun_saat": 7, "en_yogun_arac": 232, "saatlik_arac": [115, 69, 51, 30, 35, 85, 191, 232, 173, 156, 143, 147, 146, 146, 143, 135, 140, 178, 167, 148, 147, 161, 137, 118]},
    {"kopru": "Fatih Sultan Mehmet Köprüsü", "en_sakin_saat": 3, "en_sakin_arac": 25, "en_yogun_saat": 18, "en_yogun_arac": 224, "saatlik_arac": [77, 49, 35, 25, 33, 87, 175, 213, 195, 181, 187, 185, 182, 189, 180, 172, 190, 209, 224, 174, 150, 149, 108, 96]},
    {"kopru": "Galata Köprüsü", "en_sakin_saat": 3, "en_sakin_arac": 18, "en_yogun_saat": 11, "en_yogun_arac": 147, "saatlik_arac": [50, 36, 25, 18, 21, 35, 55, 115, 146, 135, 144, 147, 139, 129, 121, 118, 116, 101, 97, 87, 82, 71, 65, 64]},
    {"kopru": "Haliç Köprüsü", "en_sakin_saat": 3, "en_sakin_arac": 46, "en_yogun_saat": 7, "en_yogun_arac": 389, "saatlik_arac": [148, 90, 62, 46, 49, 127, 285, 389, 332, 340, 321, 313, 321, 320, 296, 300, 281, 287, 298, 258, 209, 200, 197, 166]},
    {"kopru": "Yavuz Sultan Selim Köprüsü", "en_sakin_saat": 3, "en_sakin_arac": 71, "en_yogun_saat": 19, "en_yogun_arac": 213, "saatlik_arac": [118, 114, 81, 71, 71, 84, 100, 106, 116, 180, 200, 193, 202, 187, 167, 168, 186, 195, 198, 213, 195, 184, 142, 149]}
  ]
}
```

- guncelleme: verinin yazıldığı tarih ve saat
- ozet: haftanın toplam yolculuğu, hat sayısı, köprü sayısı, ilk ve son gün
- gunluk: her günün yolculuğu; rayli, karayolu ve deniz ayrı
- saatlik: haftanın toplam yolculuğu, günün 24 saatine göre
- hatlar: en çok kullanılan 10 hat
- kopruler: her köprünün en sakin ve en yoğun saati; saatlik_arac listesinde 0'dan 23'e her saatin ortalama araç sayısı

## Sayfada olacaklar

1. Başlık, haftanın tarihleri ve son güncelleme zamanı
2. ②'nin cevabı
3. Dört gösterge: haftanın yolculuğu, günlük ortalama, en yoğun gün, en yoğun saat
4. Köprülerin 24 saati: her köprü bir satır, her saat bir kutu; araç arttıkça kutu koyulaşsın
5. Günlük yolculuk: ulaşım türlerine göre yığılmış sütun grafik
6. Saatlik yolculuk: çizgi grafik
7. En çok kullanılan 10 hat: yatay çubuk grafik
8. En altta kaynak: "Kaynak: İstanbul Büyükşehir Belediyesi Açık Veri Portalı, İBB Açık Veri Lisansı"

## Kurallar

- Bütün HTML, CSS ve JavaScript tek dosyada olsun: index.html.
- Sayıları fetch("veri.json") ile oku. Dosyadaki hiçbir sayıyı sayfaya elle yazma; yarın sayılar değişecek.
- Grafikleri Chart.js 4 ile çiz. Dosyası aynı klasörde: <script src="chart.umd.js"></script>. Dışarıdan başka dosya, yazı tipi ya da görsel yükleme.
- Bütün yazılar Türkçe olsun. Sayıları Türkçe biçimde göster: 50.432.556 ya da 50,4 milyon.
- Sayfa telefonda tek sütun olsun, yatay kaydırma çıkmasın.
- Açık zemin, okunaklı yazı ve en çok üç grafik rengi kullan.
- veri.json okunamazsa sayfada "Veri okunamadı" yazsın.
- Cevabında yalnızca index.html dosyasını ver, </html> satırına kadar eksiksiz.
