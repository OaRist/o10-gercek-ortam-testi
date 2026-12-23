-- Oturum 10 | Sıfırlama: panelin üretim ve geliştirme tabloları silinir. hazirlik.sh sifirla çalıştırır.
CREATE SCHEMA IF NOT EXISTS lake.dev_gold;
DROP TABLE IF EXISTS lake.dev_gold.yolculuk_gunluk;
DROP TABLE IF EXISTS lake.gold.yolculuk_gunluk;
SELECT 'TAMAM';
