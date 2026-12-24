bulgu(async () => {
  const hat = (await yukle("hat_detay"))["500T"];
  const haftaIci = hat.s[0];
  const sabah = haftaIci[7];
  const aksam = haftaIci[18];
  const oglen = ortalama(haftaIci.slice(12, 15));
  const vurgulu = haftaIci.map((n, i) => (
    i === 7 || i === 18 ? n : null
  ));

  return {
    baslik: "500T'de öğlen de yoğunluk sürüyor",
    metin: [
      `Olağan bir hafta içi 500T'de sabah 07.00'de ${okunur(sabah)}, akşam 18.00'de ${okunur(aksam)} yolculuk yapılıyor. Bu iki saat yoğunluğun belirginleştiği zamanlar.`,
      `Öğlen 12.00 ile 14.00 arasında da saatte ortalama ${okunur(oglen)} yolculuk yapılıyor. Yani sabah ve akşam arasındaki saatlerde de hat boşalmıyor. Bu durum, gün ortasında da yolculuk ihtiyacının sürmesinden kaynaklanıyor olabilir.`
    ],
    cizgi: {
      etiketler: SAATLER.map(saat),
      birim: "yolculuk",
      seriler: [
        {
          ad: "Olağan hafta içi",
          veri: haftaIci,
          renk: RENK.karayolu
        },
        {
          ad: "Sabah ve akşam yoğunluğu",
          veri: vurgulu,
          renk: RENK.rayli
        }
      ]
    },
    not: "Ocak-Mart 2024, 500T hattının olağan hafta içi saatlik yolculuk verileri."
  };
});
