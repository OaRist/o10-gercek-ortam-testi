#!/bin/bash
# Panel | veri: üretim tablolarından panelin veri dosyasını yazar. Depo kökünde: bash panel/veri.sh
# 1. dbt yolculuk_gunluk tablosunu üretime (lake.gold) kurar ve testlerini çalıştırır. Test geçmezse durur.
# 2. panel/veri.sql dosyasındaki görünümleri panel/site/veri.json dosyasına yazar.
set -uo pipefail
cd "$(dirname "$0")/.." || exit 1
PY=/opt/lab/venv/bin/python
[ -x "${PY}" ] || PY=python3
exec "${PY}" panel/veri.py
