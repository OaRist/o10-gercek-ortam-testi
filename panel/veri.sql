-- Panelin verisi. Çalıştıran: bash panel/veri.sh
-- Her görünüm (view) panelin bir parçasıdır ve panel/site/veri.json dosyasına kendi adıyla yazılır.
-- Panele yeni bir bilgi eklemek için bu dosyaya yeni bir görünüm yazmak yeterlidir.

-- ozet: panelin üstündeki sayılar. Tek satır.
CREATE TEMP VIEW ozet AS
SELECT (SELECT sum(yolculuk)::BIGINT FROM lake.gold.yolculuk_gunluk)            AS toplam_yolculuk,
       (SELECT count(DISTINCT line_name) FROM lake.silver.toplu_gece)           AS hat_sayisi,
       (SELECT count(DISTINCT kopru) FROM lake.gold.kopru_rapor)                AS kopru_sayisi,
       (SELECT min(gun)::VARCHAR FROM lake.gold.yolculuk_gunluk)                AS ilk_gun,
       (SELECT max(gun)::VARCHAR FROM lake.gold.yolculuk_gunluk)                AS son_gun;

-- gunluk: her gün için ulaşım türlerinin yolculuğu. 7 satır.
CREATE TEMP VIEW gunluk AS
SELECT gun::VARCHAR AS gun,
       ['Pazar', 'Pazartesi', 'Salı', 'Çarşamba', 'Perşembe', 'Cuma', 'Cumartesi'][dayofweek(gun) + 1] AS gun_adi,
       sum(yolculuk) FILTER (tur = 'Raylı')::BIGINT    AS rayli,
       sum(yolculuk) FILTER (tur = 'Karayolu')::BIGINT AS karayolu,
       sum(yolculuk) FILTER (tur = 'Deniz')::BIGINT    AS deniz
FROM lake.gold.yolculuk_gunluk
GROUP BY ALL ORDER BY gun;

-- saatlik: haftanın toplam yolculuğu, günün saatlerine göre. 24 satır.
CREATE TEMP VIEW saatlik AS
SELECT transition_hour AS saat, sum(number_of_passage)::BIGINT AS yolculuk
FROM lake.silver.toplu_gece
GROUP BY saat ORDER BY saat;

-- hatlar: haftanın en çok kullanılan 10 hattı. 10 satır.
CREATE TEMP VIEW hatlar AS
SELECT line_name AS hat,
       CASE any_value(road_type) WHEN 'RAYLI' THEN 'Raylı' WHEN 'OTOYOL' THEN 'Karayolu' ELSE 'Deniz' END AS tur,
       sum(number_of_passage)::BIGINT AS yolculuk
FROM lake.silver.toplu_gece
GROUP BY hat ORDER BY yolculuk DESC LIMIT 10;

-- kopruler: her köprünün en sakin ve en yoğun saati, saat saat ortalama araç sayısı. 5 satır.
CREATE TEMP VIEW kopruler AS
SELECT kopru,
       arg_min(saat, arac)                     AS en_sakin_saat,
       round(min(arac))::INTEGER               AS en_sakin_arac,
       arg_max(saat, arac)                     AS en_yogun_saat,
       round(max(arac))::INTEGER               AS en_yogun_arac,
       list(round(arac)::INTEGER ORDER BY saat) AS saatlik_arac
FROM (SELECT kopru, saat, avg(ort_arac) AS arac      -- yedi günün aynı saatinin ortalaması
      FROM lake.gold.kopru_rapor
      GROUP BY kopru, saat)
GROUP BY kopru ORDER BY kopru;
