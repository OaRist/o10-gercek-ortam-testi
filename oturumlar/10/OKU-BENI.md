# Oturum 10 | Çalışma Dosyası

Dokuz oturum boyunca bir veri platformu kurduk: veri iki kaynaktan geliyor, bronze, silver ve gold katmanlarından geçiyor ve bütün zincir her gece kendiliğinden çalışıyor. Bugün platformu yayına çıkarıyoruz. Oturumun sonunda herkese açık bir adreste canlı bir paneliniz, her gönderimde çalışan bir denetiminiz, zincir durunca telefonunuza gelen bir uyarınız ve platformu anlatan bir vitrininiz olacak.

Bugünün hikayesi: köprü bakım ekibi gece hangi saatte çalışacağını, ulaşım planlama ekibi haftanın yolculuğunu her sabah telefondan görmek istiyor. Panel herkese açık olacağı için üç soruyu baştan çözüyoruz. Yanlış bir sayı yayına çıkmadan nasıl yakalanır? Anahtarlar nerede durur ve zincir gece durursa kim haberdar olur? Paneli bugün kim, nasıl yapar?

Uygulamayı bitiremezseniz: çözüm slaytından sonra eğitmen çözümü sohbete yapıştırır. Çözümü dosyaya yapıştırıp kaydedin ve sonraki uygulamaya geçin.

## Bugünün Dosyaları

| Yol | İçerik |
|---|---|
| `.github/workflows/yayin.yml` | GitHub'daki yayın hattı: denetim ve yayın |
| `panel/site` | Yayına çıkan klasör: panelin sayfası (`index.html`), verisi (`veri.json`) ve grafik kütüphanesi (`chart.umd.js`) |
| `panel/veri.sh`, `panel/veri.sql` | Gold ve silver tablolarından panelin verisini yazar |
| `panel/istek.md` | AI asistanına verilecek istek |
| `panel/onizle.sh`, `panel/denetle.sh` | Panelin önizlemesi ve yayından önceki dört kontrol |
| `dags/uyari.py`, `dags/u10_2_uyari.py` | Telefona giden uyarı ve Uygulama 2'nin DAG'ı |
| `dags/platform.py` | Platformun bütün zinciri: Uygulama 4 |
| `RUNBOOK.md` | Uyarı gelince ne yapılacağı |
| `gece/dbt/models/gold/yolculuk_gunluk.sql` | Panelin yolculuk tablosu: Uygulama 1 |

## Hazırlık

Komut terminalinde, depo kökünde:

```
make oturum N=10
bash oturumlar/10/hazirlik.sh
```

Hazırlık beş adımda çalışır:

- Lab servislerini sınar; kapalıysa başlatır.
- Gece zincirinin dosyalarını sınar; eksikse Oturum 9 paketini indirir.
- Yedi gecenin tablolarını sınar; eksikse kayıtlı dosyalardan kurar. Geçen oturumu ya da ödevi tamamlamadıysanız da bugün aynı noktadan başlarsınız.
- dbt'nin iki ortamını yazar: üretim ve geliştirme.
- Airflow'un veritabanını kurar ya da günceller.

Son iki satır şöyledir:

```
HAZIR: yedi gecenin tabloları tam (trafik 4.632, toplu ulaşım 93.087 kayıt), dbt'nin iki ortamı ve Airflow kuruldu
Sıradaki adım ikinci terminalde: bash oturumlar/10/airflow.sh
```

Son satırda `EKSİK` görürseniz o satırı sohbete kopyalayın.

Airflow ikinci terminalde açılır. Terminal panelinin sağ üstündeki `+` düğmesine basın ve yazın:

```
bash oturumlar/10/airflow.sh
```

`HAZIR: Airflow arayüzü ...` satırındaki bağlantıya Ctrl tuşu basılıyken tıklayın (Mac'te Cmd). Arayüzün Dag'ler sayfasında `platform` ve `u10_2_uyari` görünür. Airflow terminali oturum boyunca açık kalır; bu terminale komut yazılmaz.

Bugün tarayıcıda bir sekme daha açık kalır: GitHub'daki deponuz. Adresi `https://github.com/<kullanıcı-adınız>/istanbul-mobilite-veri-platformu`. Sayfada deponun adının yanında `Public` yazmalı. Ücretsiz hesapta canlı panel yalnızca Public bir depodan yayımlanır.

## Blok 1 | Yayına Hazırlık

Amaç: her gönderimde kendiliğinden çalışan bir denetim kurmak; denetimi geçmeyen hiçbir değişikliği yayına çıkarmamak.

- Ortam: platformun aynı kodla kurulmuş, birbirinden ayrı kopyaları. Bugün üç ortam var:

| Ortam | Nerede | Veri | Kim görür |
|---|---|---|---|
| Geliştirme | Codespace'iniz, `lake.dev_gold` | Gerçek veri | Yalnızca siz |
| Denetim | GitHub'ın geçici makinesi | Pakette duran örnek veri | Sonucu deponuzun Actions sayfasında |
| Üretim | `lake.gold` ve canlı panel | Gerçek veri | Herkes |

- dbt'de ortam: `--target dev` yazılırsa gold modelleri `lake.dev_gold`'a, yazılmazsa `lake.gold`'a kurulur. Ayrımı `gece/dbt/models/gold/gold.yml` dosyasındaki `schema` satırı yapar. Bozuk bir deneme `dev_gold`'da kalır; panel `gold`'u okur.
- CI (sürekli entegrasyon): her gönderimde kodun kendiliğinden denetlenmesi.
- CD (sürekli yayın): denetimi geçen sürümün kendiliğinden yayına çıkması.
- GitHub Actions: GitHub'ın bu işi yapan parçası. Deponuzdaki `.github/workflows/yayin.yml` dosyasını okur. Dosyada iki iş var: `denetim` ve `yayin`. `needs: denetim` satırı yüzünden denetim geçmezse yayın hiç başlamaz.
- GitHub Pages: depodaki bir klasörü web sayfası olarak yayımlayan ücretsiz hizmet. Panelinizin adresi: `https://<kullanıcı-adınız>.github.io/istanbul-mobilite-veri-platformu/`

Denetimin dört kontrolü (`bash panel/denetle.sh`):

| Kontrol | Sorduğu |
|---|---|
| Gizli bilgi | Depoya giden dosyalarda anahtar ya da parola var mı? |
| Python dosyaları | DAG dosyaları ve betikler hatasız derleniyor mu? |
| dbt modelleri | Modeller kuruluyor ve testleri geçiyor mu? Gold'daki sayı silver'ı tutuyor mu? |
| Panel | Sayfa sayıları veri dosyasından mı okuyor? |

**Uygulama 1: Denetim Kırmızı (20 Dakika)**

Dosya: `gece/dbt/models/gold/yolculuk_gunluk.sql`. Panelin yolculuk tablosunu kuran bu modeli bir AI asistanı yazdı. Model hata vermeden çalışıyor ama sayısı yanlış. Nedenini denetimden okuyup düzelteceksiniz.

- GitHub'daki deponuzda Settings sekmesini açın. Soldaki menüden Pages'e girin. Build and deployment başlığının altındaki Source kutusunda "Deploy from a branch" yazar; kutuya tıklayıp GitHub Actions'ı seçin. Seçim kendiliğinden kaydedilir.
- Komut terminalinde bugünün dosyalarını gönderin:

```
git add -A
git commit -m "Oturum 10: yayın hattı"
git push
```

- Deponuzda Actions sekmesini açın. "Oturum 10: yayın hattı" satırına tıklayın. İki iş görünür: `denetim` bir dakika kadar sonra kırmızı biter, `yayin` atlanır.
- `denetim` işine tıklayın ve kırmızı işaretli Denetim adımını açın. HATA satırı hangi kontrolün geçmediğini yazar.
- Aynı denetimi Codespace'te gerçek veriyle çalıştırın:

```
bash panel/denetle.sh
```

- HATA satırının altında yedi günün iki sayısı var. Model dosyasını açın, silver tablosunun iki sayı kolonunu anlatan yorumu okuyun ve yanlış kolonu doğrusuyla değiştirin. Dosyayı kaydedin (Ctrl+S).
- Denetimi yeniden çalıştırın. Dört satır da TAMAM yazınca düzeltmeyi gönderin:

```
git add -A
git commit -m "Günlük yolculuk: yolculuk sayısı doğru kolondan"
git push
```

- Actions sayfasında yeni çalıştırma yeşil biter: önce `denetim`, sonra `yayin`. Panelin adresini açın; yer tutucu sayfa görünür. Paneli üçüncü blokta yapacağız.

Sohbete: 5 Şubat'ın iki sayısı.

İleri görev: `lake.dev_gold.yolculuk_gunluk` ile `lake.gold.yolculuk_gunluk` tablolarını düşünün. Düzeltmeden önce denetimi çalıştırdığınızda hangi tabloya yanlış sayı yazıldı? Panel bu tabloyu okuyor mu?

## Blok 2 | Gizli Bilgi Ve İzleme

Amaç: anahtarları koddan ayrı tutmak ve zincir gece durursa telefona ne yapılacağını söyleyen bir mesaj göndermek.

- Gizli bilgi: bir kapıyı açan her değer. Parola, API anahtarı, bot anahtarı, veritabanı bağlantısı.
- Depoya giden anahtar artık gizli değildir. Satırı silip yeniden göndermek yetmez: eski hali deponun geçmişinde durur ve herkese açık depolar otomatik olarak taranır. Doğru sıra: anahtar iptal edilir, yenisi alınır, yenisi koddan ayrı bir yere konur.
- Bugünkü yer: `.lab/uyari.env`. `.gitignore` dosyası `.lab` klasörünü deponun dışında tutar; `git add -A` bu klasörü eklemez.
- Kod anahtarı dosyadan okur: `dags/uyari.py` içindeki `ayar()` fonksiyonu.
- `on_failure_callback`: Airflow'un, bir görevin son denemesi de başarısız olunca çağırdığı fonksiyon. İlk hatada değil, deneme hakkı bitince çalışır.
- İyi bir uyarı üç soruyu cevaplar: ne durdu, neden durdu, ne yapılacak?
- Runbook: uyarı gelince izlenecek adımların yazılı hali. `RUNBOOK.md` dosyasındaki tablo; uyarı mesajı tablonun hangi satırına bakılacağını söyler.

**Uygulama 2: Gece 03.12, Telefon Titredi (20 Dakika)**

Dosya: `dags/u10_2_uyari.py`. DAG, API'nin 4. sayfayı vermediği 12 Şubat gecesini çalıştırır.

Telegram botu:

- Telegram'da `@BotFather` hesabını arayın (adının yanında mavi onay işareti vardır) ve Başlat'a basın.
- `/newbot` yazın. BotFather önce botun görünen adını sorar, örneğin `Platform Uyarı`. Sonra kullanıcı adını sorar: İngilizce harf, rakam ve alt çizgiden oluşur, `bot` ile biter, örneğin `ayse_platform_bot`. Ad alınmışsa başka bir ad yazın.
- BotFather'ın mesajındaki anahtarı kopyalayın. Anahtar rakamlarla başlar, ortasında iki nokta üst üste vardır. Anahtarı kimseyle paylaşmayın, ekran görüntüsünü sohbete atmayın.
- Komut terminalinde kurulumu çalıştırın:

```
bash oturumlar/10/uyari_kur.sh
```

- `Anahtar:` satırında anahtarı yapıştırın ve Enter'a basın. Yapıştırdığınız anahtar ekranda görünmez.
- Komut botunuzun bağlantısını yazar. Botunuzu Telegram'da açın, Başlat'a basın ve bir mesaj yazın, örneğin `merhaba`. Bir bot, kendisine yazmayan birine mesaj gönderemez.
- Telefonunuza "Uyarı kanalı kuruldu" mesajı gelir.

Telegram kullanmıyorsanız `Anahtar:` satırında bir şey yazmadan Enter'a basın. Uyarılar `.lab/uyarilar.log` dosyasına yazılır; son uyarı `tail -8 .lab/uyarilar.log` ile okunur.

Uyarı:

- `dags/u10_2_uyari.py` dosyasında ① yorumunun altına, `default_args` sözlüğüne bir satır ekleyin: anahtar `"on_failure_callback"`, değer `uyari_gonder`. Satır üstündeki satırlarla aynı girintide başlar ve virgülle biter. Dosyayı kaydedin.
- 15 saniye bekleyin. Arayüzde `u10_2_uyari` DAG'ını açın; Tetikle, Tek Çalıştırma, Tetikle.
- `sayfa_indir` görevinin bir örneği üç kez denenir. Bir dakika içinde telefonunuza mesaj gelir.
- Mesajdaki satır numarasıyla `RUNBOOK.md` dosyasını açın ve yazan işi yapın: çalıştırmayı açın, sağdaki Temizle düğmesine (dönen ok simgesi) basın, Sadece başarısız görevleri temizle'yi seçin, Onayla.
- Gece yeşil biter. Yalnızca 4. sayfa yeniden iner.

Sohbete: mesajdaki `Hata:` satırı.

İleri görev: `dags/uyari.py` dosyasındaki `RUNBOOK` listesine bakın. `kalite` görevi "Eksik veriyle devam edilmez" yazıp dursaydı mesaj hangi satırı gösterirdi? O satırda yapılmaması istenen iş nedir?

## Blok 3 | Platformun Paneli

Amaç: gold tablolardaki veriyi ücretsiz bir AI asistanıyla canlı bir panele dönüştürmek ve AI'ın yazdığı sayfanın doğru olduğunu kanıtlamak.

- Statik site: sunucusu olmayan web sayfası. Tarayıcı dosyaları indirir ve sayfayı kendisi çizer. Bu yüzden ücretsiz yayımlanır ve gece Codespace kapalıyken de açık kalır.
- Sayfa veritabanına bağlanmaz. Verinin yolu: gold ve silver tabloları → `panel/veri.sql` → `panel/site/veri.json` → `panel/site/index.html` → tarayıcı.
- `veri.json`: panelin veri dosyası, 3,7 KB. Beş bölümü var: `ozet`, `gunluk`, `saatlik`, `hatlar`, `kopruler`. Her bölüm `panel/veri.sql` dosyasındaki aynı adlı görünümden gelir.
- Bir web sayfasının üç dili: HTML sayfada ne olduğunu, CSS nasıl göründüğünü, JavaScript ne yaptığını yazar. Panelde JavaScript `fetch("veri.json")` ile veriyi okur ve grafikleri Chart.js kütüphanesiyle çizer.
- Sayfadaki hiçbir sayı elle yazılmaz. Gece zinciri `veri.json`'u yeniler, sayfa aynı kalır, panel yeni sayıları gösterir.
- AI asistanına verilen istek dört şey söyler: panel kimin için, veri neye benziyor, sayfada ne olacak, hangi kurallara uyulacak. İstek `panel/istek.md` dosyasında; yalnızca ilk üç satırı siz dolduruyorsunuz.

**Uygulama 3: Platformun Paneli (20 Dakika)**

- Panelin verisini üretim tablolarından yazın:

```
bash panel/veri.sh
```

Komut son üç satırda panelde arayacağınız üç sayıyı yazar:

```
Panelde aranacak üç sayı:
  Haftanın toplam yolculuğu         50.432.556
  En yoğun saat                     18.00, 4.495.899 yolculuk
  Haliç Köprüsü'nün en sakin saati  03.00, ortalama 46 araç
```

- `panel/istek.md` dosyasını açın ve ilk üç satırı doldurun: ① panele her sabah kim bakıyor, ② ilk bakışta hangi sorunun cevabını görmek istiyor, ③ bu cevapla hangi kararı verecek. Panelin en üstünde ②'nin cevabı duracak.
- Dosyanın tamamını seçip (Ctrl+A) kopyalayın (Ctrl+C) ve ücretsiz bir AI asistanına yapıştırın: ChatGPT, Gemini ya da Claude.
- Asistanın verdiği sayfanın tamamını kopyalayın. `panel/site/index.html` dosyasını açın, içindekileri silin (Ctrl+A, Delete), sayfayı yapıştırın ve kaydedin (Ctrl+S).
- Önizlemeyi açın:

```
bash panel/onizle.sh
```

- Bağlantıya Ctrl tuşu basılıyken tıklayın. Üç sayıyı panelde bulup terminaldekiyle karşılaştırın. Tutmayan ya da bozuk görünen bir yer varsa asistana ne gördüğünüzü yazın, yeni sayfayı aynı dosyaya yapıştırın, kaydedin ve sekmeyi F5 ile yenileyin.
- Denetleyin ve gönderin:

```
bash panel/denetle.sh
git add -A
git commit -m "Panel: ilk sürüm"
git push
```

- Actions yeşil bitince paneliniz adresinde canlı. Adresi telefonunuzda da açın.

Asistanın sayfası açılmazsa ya da ücretsiz mesaj hakkınız biterse hazır örnekle devam edin ve sayfayı oturumdan sonra kendi isteğinizle yenileyin:

```
cp oturumlar/10/ornek_panel.html panel/site/index.html
```

Sohbete: canlı panelinizin adresi.

İleri görev: `panel/veri.sql` dosyasındaki `hatlar` görünümünde yalnızca raylı hatların ilk 10'unu getirecek koşulu düşünün. Panel bu değişikliği görmek için ne ister: yeni bir sayfa mı, yeni bir `veri.json` mu?

## Blok 4 | Bitirme Projesi

Amaç: platformu uçtan uca tek bir zincirde çalıştırmak, depoyu platformun vitrinine çevirmek ve bitirme projesini teslim etmek.

- `dags/platform.py`: iki kaynağı yan yana işleyen zincir. `trafik` kolu köprü raporunu, `toplu` kolu günlük yolculuğu kurar. İki kol da bitince panelin verisi yazılır, denetlenir ve depoya gönderilir; GitHub paneli yeniler.
- `TaskGroup`: bir kolun görevlerini Grafik'te tek kutuda toplar. Kutunun köşesindeki `+ 6 Görev` yazısına tıklanınca kutu açılır.
- Vitrin: deponuzun ilk sayfası olan `README.md`. Platformun ne işe yaradığını, panelin adresini, mimarisini, verdiğiniz bir kararı ve çözdüğünüz bir hatayı anlatır. Lab'ın kurulum metni `lab/KURULUM.md` dosyasına taşınır.

**Uygulama 4: Uçtan Uca (20 Dakika)**

- `dags/platform.py` dosyasının sonunda, ① yorumunun altına iki kolu panele bağlayan satırı yazın: `kopru` ve `yolculuk` bitince `panel_verisi`, ardından `denetim`, ardından `yayin`. Satır dört boşlukla başlar. Dosyayı kaydedin.
- Arayüzde `platform` DAG'ını açın. Grafik'te iki kutudan çıkan oklar `panel_verisi` görevine gider.
- Tetikle, Geriye Dönük Çalıştırma: Başlangıç `2024/02/11`, Bitiş `2024/02/11`. Saatler kendiliğinden gelir. Kutuların altında `1 çalıştırma tetiklenecek.` yazar. Geriye Dönük Çalıştır düğmesine basın.
- Zincir bir iki dakikada biter ve telefonunuza "PANEL GÜNCELLENDİ" mesajı gelir. Actions yeşil bitince canlı panelde son güncelleme saati değişir.
- Vitrini yazın. Komut üç soru sorar; cevapları kendi cümlelerinizle yazın:

```
bash oturumlar/10/vitrin.sh
```

- Gönderin ve bitirme projesini sınayın:

```
git add -A
git commit -m "Vitrin"
git push
make odev-kontrol N=10
```

Kontrol altı adımı sınar: Denetim, Uyarı, Platform, Vitrin, Depo ve Canlı panel. Altı satırda da TAMAM yazınca son satır kanıt kodunu verir. Oturumda bitiremezseniz proje belgesindeki adımlarla sonra tamamlarsınız.

Sohbete: "yayında" ya da kontrolün HATA satırı.

İleri görev: Uygulama 1'in düzeltmesi yapılmasaydı bu zincir hangi görevde dururdu? Canlı panel yanlış sayıyı gösterir miydi?

## Bitirme Projesinin Teslimi

Bitirme projesi sertifikanın şartıdır. Teslim edilen iki şey var:

- Kanıt kodu: `make odev-kontrol N=10` komutunun son satırı. Bir metin ya da Word dosyasına yazılır ve Airtable formundaki kanıt kodu alanına yüklenir.
- Deponuzun adresi: formun Çalışma Bağlantısı alanına yazılır. Kanıt kodu bu alana yazılmaz.

Form bir kez gönderilir. Adımların ayrıntısı ve kontrolün hata mesajları bitirme projesi belgesinde.

## Sık Görülen Hatalar

| Görülen | Nedeni | Ne yapılır |
|---|---|---|
| Settings sekmesi görünmüyor | Depo sizin hesabınızda değil: şablon depo ya da başkasının deposu açık | Adres satırında kendi kullanıcı adınız olmalı |
| Pages sayfasında "Upgrade or make this repository public" | Depo Private | Settings, General sayfasının en altında Change visibility ile depo Public yapılır |
| Actions sekmesinde yeşil bir düğme ve "Workflows aren't being run on this forked repository" | Depo şablondan değil, fork ile oluşturulmuş | Yeşil düğmeye basılır; sonra küçük bir değişiklik gönderilir ya da Yayın sayfasında Run workflow'a basılır |
| `yayin` kırmızı: "Ensure GitHub Pages has been enabled" | Pages ayarında Source seçilmemiş | Settings, Pages, Source: GitHub Actions; ardından Actions sayfasında çalıştırma açılıp Re-run all jobs |
| `git push`: `rejected ... fetch first` | GitHub'da Codespace'te olmayan bir gönderim var | `git pull --rebase`, ardından `git push` |
| Panelin adresi 404 veriyor | İlk yayından sonra adresin açılması bir iki dakika sürebilir | Actions'ta `yayin` yeşilse beklenir ve sayfa yenilenir |
| Panel eski sayfayı gösteriyor | Tarayıcı eski dosyayı saklamış | Ctrl+F5 (Mac'te Cmd+Shift+R) |
| `uyari_kur.sh`: "Telegram bu anahtarı tanımadı" | Anahtar eksik kopyalandı | BotFather'ın mesajından baştan sona kopyalanır ve komut yeniden çalışır |
| `uyari_kur.sh`: "Üç dakikada mesaj gelmedi" | Bota mesaj yazılmadı | Botunuzda Başlat'a basılır, bir mesaj yazılır ve komut yeniden çalışır |
| Zincir durdu ama mesaj gelmedi | ① satırı kaydedilmedi ya da Airflow dosyayı henüz okumadı | Ctrl+S; 15 saniye beklenir, DAG yeniden tetiklenir |
| `NameError: name 'uyari_gonder' is not defined` | Dosyanın başındaki `from uyari import uyari_gonder` satırı silindi | Satır geri yazılır |
| Önizlemede "Veri okunamadı" | `panel/veri.sh` çalışmadı | `bash panel/veri.sh`, ardından F5 |
| Denetim: "sayfa yarım: </html> satırı yok" | Asistanın cevabı eksik kopyalandı ya da asistan yarıda kesti | Asistana "kaldığın yerden devam et" yazılır; parçalar birleştirilir ya da tek dosya olarak yeniden istenir |
| Denetim: "sayfa dışarıdan dosya yüklüyor" | Asistan grafik kütüphanesini internetten çağırdı | Asistana "Chart.js için yalnızca aynı klasördeki chart.umd.js dosyasını kullan" yazılır |
| `platform`: `yolculuk` görevi kırmızı, mesajda "dbt testi geçmedi: yolculuk_toplami" | Uygulama 1'in düzeltmesi yapılmadı | Model düzeltilir, çalıştırma Sadece başarısız görevleri temizle ile tamamlanır |
| `platform`: `yayin` görevi kırmızı, "depoya gönderilemedi" | Codespace'te GitHub'a gönderim izni yok ya da GitHub'da yeni bir gönderim var | Komut terminalinde `git push` çalıştırılır; görev temizlenir |
| `Seçilen kriterlere uygun çalıştırma bulunamadı.` | 11 Şubat gecesi bu DAG'da daha önce açıldı | O çalıştırma açılıp Temizle ile yeniden çalıştırılır |
| `Terminated` ya da `Killed` | Codespace'in 8 GB belleği doldu | Fazladan açılan terminaller kapatılır; Airflow terminalinde Ctrl+C, sonra `bash oturumlar/10/airflow.sh` |

Baştan almak için: Airflow terminalinde Ctrl+C ile Airflow kapatılır, komut terminalinde `bash oturumlar/10/hazirlik.sh sifirla` çalışır. Komut panelin tablolarını ve verisini, uyarı kayıtlarını ve Airflow'un geçmişini siler; yazdığınız dosyalara, sayfanıza ve uyarı anahtarınıza dokunmaz.

## Kapanış

Airflow terminalinde Ctrl+C'ye basın; terminal `Airflow kapandı.` yazar. Codespace'i durdurun: github.com/codespaces sayfasında Codespace'in yanındaki `...` menüsünden "Stop codespace". Canlı paneliniz ve vitrininiz GitHub'da kalır; Codespace kapalıyken de açılır.
