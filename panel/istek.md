Bir veri panelinin web sayfasını yazmanı istiyorum. Panel, İstanbul'un toplu ulaşım ve köprü trafiği verisini işleyen bir veri platformunun son halkası. Sayılar her gece kendiliğinden yenileniyor; sayfa aynı kalıyor.

## Panel kimin için

① Panele her sabah bakan kişi:
② İlk bakışta cevabını görmek istediği soru:
③ Bu cevapla vereceği karar:

Sayfanın en üstünde ②'nin cevabı büyük yazıyla dursun. Cevabı veriden sen hesapla. Diğer bölümleri bu kişinin işine yarayacak sırayla diz.

## Veri

Sayılar sayfayla aynı klasördeki veri.json dosyasında. Dosyanın bugünkü hali:

```json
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
