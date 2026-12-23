# Deneme yardımcısı: komut çıktısını /tmp/gunluk altına yazar ve test deposunun "gunluk" dalına gönderir.
GK=/tmp/gunluk
if [ ! -d "$GK/.git" ]; then
    rm -rf "$GK"; mkdir -p "$GK"
    git -C "$GK" init -q -b gunluk
    git -C "$GK" remote add origin "$(git config --get remote.origin.url)"
    git -C "$GK" config user.name "$(git config user.name)"; git -C "$GK" config user.email "$(git config user.email)"
fi
yolla() { git -C "$GK" add -A && git -C "$GK" commit -qm "${1:-gunluk}" ; git -C "$GK" push -q -f origin gunluk && echo "[günlük gönderildi: ${1:-}]"; }
kayit() { local ad="$1"; shift; local bas=$SECONDS; "$@" 2>&1 | tee "$GK/$ad.txt"; echo "[$ad: çıkış ${PIPESTATUS[0]}, $((SECONDS-bas)) sn]" | tee -a "$GK/$ad.txt"; yolla "$ad"; }
