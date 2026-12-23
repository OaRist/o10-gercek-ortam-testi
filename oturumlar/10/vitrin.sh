#!/bin/bash
# Oturum 10 | Vitrin: deponun ilk sayfasını (README.md) platformunuzu anlatan bir sayfaya çevirir.
# Depo kökünde, komut terminalinde: bash oturumlar/10/vitrin.sh
# Üç soru sorar ve cevaplarınızı README.md'ye yazar. Lab'ın eski README'si lab/KURULUM.md dosyasına taşınır.
# Yeniden çalıştırılabilir: önceki cevaplarınızı gösterir, Enter cevabı olduğu gibi bırakır.
cd "$(dirname "$0")/../.." || exit 1
PY=/opt/lab/venv/bin/python
[ -x "${PY}" ] || PY=python3
exec "${PY}" oturumlar/10/vitrin.py
