# K6 — T1 takvim ve K1 genişlik vetoları: bugünkü yöne göre yeniden kapsam (2026-12-30)

Hizalandığı belgeler: `docs/arastirma/alternatif_veri.md` §9.1–9.2 (kuralların ilk hâli, 12-15), `lab/KARARLAR.md`
2026-12-16 madde 1 (gün-hafta ufku; saat ölçeği yalnız veto ve ölçüm için) ve 2026-12-29 madde 1 (V01–V24 emekli).
Bu belge **sonuç verisine bakmadan** yazıldı. Hesaplar takvimden ve sentetik dağılımlardan geliyor. Kayıtlı görüntülere,
işlemlere, kesit, KT5 ya da Y1 sonuçlarına bakılmadı.

## 1. Sorun: önerinin tabanı emekli oldu
§9, T1 ve K1'i V24 (G1+E8) ile V18 (R0) kopyalarına eklemeyi öneriyordu. 12-29'dan beri V01–V24 yeni işlem açmıyor.
Bugün canlı olan karar alıcılar şunlar:

| Grup | Karar zamanı | T1/K1 bunu nasıl etkiler |
|---|---|---|
| Basit aile (V27–V36: KT1, KT1-R, KT1b, E1, E1-R, E2, E2-K, KT1-A, KT1-A-R) | Günde bir, 00:10 UTC | Aşağıda §2 |
| KT5 ufuk merdiveni | Günlük rastgele giriş, 1 sa / 4 sa / 24 sa / 7 g | Ölçüm; veto anlamsız |
| V25 Sadık ATLAS + V26 eşi | Gün içinde, 10 sn görüntü | §3 |
| Y1, P1, M1 | Ölçüm | Tabakalama için etiket olabilir |

## 2. Günlük ailede T1 tanım gereği boş
- T1 pencereleri UTC'ye çevrildiğinde: CPI 12:00–14:30 (EDT) / 13:00–15:30 (EST). FOMC 17:30–20:00 / 18:30–21:00.
  Funding 23:55–00:05, 07:55–08:05, 15:55–16:05.
- 00:10 UTC bunların hiçbirine düşmüyor. `lab/test_veto.py` bunu 2026-12-01 ile 2027-12-31 arasındaki her gün için sınıyor.
- Yani "KT1 + T1" varyantı KT1 ile **birebir aynı** işlemleri yapar. Bilgi üretmez, ama deneme sayısını artırır (Deflated Sharpe bedeli).
- Tek istisna: lab 00:10'da kapalıysa karar günün ilk görüntüsüne kayar. Bu kararlar zaten `gec` sayılıyor ve kanıt dışı (KARARLAR madde 5).
- T1'i gün düzeyine genişletmek mümkün ("CPI/FOMC gününden önceki kararda yeni giriş yok"). Ama teori buna değer biçmiyor:
  - Yön kanıtı **[zayıf]**. CPI sürprizinin işareti önceden bilinmiyor, beklenen getiri etkisi ≈ 0.
  - Oynaklık katkısı küçük. Alt paritede günlük oynaklık ~%3 ise 7 günlük tutmanın varyansı ~63 (%²). Olay saatinin ek
    %1–1,5'lik hareketi buna 1–2 (%²) ekler, yani ~%2–3. Bu fark 28 günde ölçülemez.
  - Böyle bir varyant **açılmadı**.

## 3. V25'te T1: tetiklenme çok az
- T1 zamanın ~%2,5'ini kapatıyor:
  - funding: 3 × 10 dk/gün = %2,1;
  - CPI: 12 × 90 dk;
  - FOMC: 7 karar × 150 dk.
  - CPI ve FOMC yılda ~35 saat, yani zamanın %0,4'ü.
- V25'in girişleri bu pencerelerde biraz yoğunlaşsa bile (saat başı etkisi), girişlerin ~%2–5'i vetolanır.
- V25 12-16'dan beri kapanmış işlem üretmedi. 28 günde birkaç düzine giriş olsa bile V25 ↔ V25+T1 farkı 0–2 işlemden ibaret
  olur. Gücü yok. **Varyant açılmadı.**
- T1'in asıl iddiası yön değil, oynaklık ve bayat kotasyon. Bu iddia ucuzca ölçülebilir: pencere içi ve dışı mutlak getiri.
  Bunun için §5'teki T1-O tabakalama ölçümü yeterli.

## 4. K1: sıklık bilinmiyor, ölçülmeli
K1 koşulu iki koldan oluşuyor:
- Evrenin yarısı 5 dakikada ≤ −%1. Bu, kaba olarak alt-endeksin 5 dakikalık getirisi ≤ −%1 demek (ortak faktör baskın).
- Ya da BTC 15 dakikada ≤ −%2.

Sentetik sıklık hesabı (geçmiş veri yok). Alt-endeksin 5 dk oynaklığı σ olsun; değeri **[doğrulanmadı]**. Birim varyanslı Student-t dağılımıyla:

| 5 dk σ | Normal dağılım | t (ν = 4) | t (ν = 3) |
|---|---|---|---|
| %0,2 | ~0 / gün | 0,30 pencere / gün | 0,47 / gün |
| %0,3 | 0,12 / gün | 1,3 / gün | 1,5 / gün |
| %0,4 | 1,8 / gün | 3,5 / gün | 3,3 / gün |

Bu tablodan çıkanlar:
- Kalın kuyruk varsayımı altında K1 "nadir kaskad" filtresi olmayabilir. Günde bir ya da daha fazla bölüm üretebilir.
  Bu da 60 dakikalık sayaçla zamanın %4–15'ini kapatmak demek.
- Oynaklık kümelendiği için bölümler kümelenir ve gerçek bölüm sayısı tablodakinden az olur.
- Yani eşik, §9.2'nin amaçladığı olaya ("piyasanın yarısı aynı anda çöküyor") gerçekten denk düşüyor mu, bilinmiyor.
  Bunu veriden **seçmek** kural 2'ye aykırı olurdu. **Ölçmek** ise serbest.

Mekanizmanın işareti de belirsiz:
- Kaskad sürerse veto kaybı önler (§9.2 gerekçesi).
- Zorunlu satış bitince fiyat geri dönerse veto en iyi girişi kaçırır. Bu, KARARLAR madde 4'teki KT3 "kaskad sonrası alım" hipotezi.

İki yön de aynı ölçümle sınanabilir: tetikten sonra evren ne yapıyor? Bu yüzden K1 de önce ölçüm.

## 5. Karar: iki gölge ölçüm, strateji varyantı yok
Kod: `lab/veto.py` + `lab/test_veto.py`. Takvim: `lab/takvim/makro.json` (resmi sayfalardan, 2026-12-30'da okundu).
Hiçbir varyant bu modülü çağırmıyor. Canlı döngü değişmedi.

- **K1-O:** Sunucudaki kayıtlı görüntüler (`snap_*.jsonl.gz`, 10 sn) çevrimdışı taranır.
  - Bölüm: K1 sayacı kapalıyken gelen ilk tetik.
  - Her bölüm için 60 dk / 4 sa / 24 sa sonraki eşit ağırlıklı evren getirisi ölçülür.
  - Kıyas: aynı ufukta, her UTC saatinin vetosuz ilk görüntüsü.
  - Bir gün tek gözlem sayılır (örtüşen pencereler).
  - Hedef zamandan sonraki 5 dakika içinde görüntü yoksa o ölçüm yapılmaz (kesinti; KARARLAR madde 5).
- **T1-O:** Aynı taban örnekleri ve bölümler `t1` etiketi taşıyor. Y1, KT5 ve V25/V26 kayıtları da zaman damgasından etiketlenebilir.
  Bu yalnız tanımlayıcı bir tabaka; karar kuralı DENEMELER.md'de.

Önceden yazılan karar kuralı ve sınama sayısı: `lab/DENEMELER.md` 2026-12-30 23:45 UTC.

## 6. Bilinen sınırlar
- TradingView `change|5` alanı 30–120 sn bayat olabilir. Bu yüzden K1 tetikleri gerçek kaskadın başından gecikmeli görülür.
  Ölçüm bunu içerir, çünkü lab da aynı veriyle karar verirdi.
- Evren 93 parite (piyasa değeri top-100, sarılmış varlıklar hariç). Sonuç bu evren için geçerli.
- Takvim "revised tentative". Fed tarihi değiştirirse yeni satır, ekleme zamanıyla birlikte yazılır. Eski satır silinmez, `iptal` işaretlenir.
- İlk K1-O sonucu en erken 28 gün sonra yorumlanır. O zamana kadar yalnız bölüm sayısı (sıklık) raporlanabilir. Sıklık sonuç değildir,
  eşik yine değiştirilmez.

Kaynaklar: [FOMC 2027 takvimi (basın bülteni)](https://www.federalreserve.gov/newsevents/pressreleases/monetary20261112a.htm),
[FOMC takvimleri](https://www.federalreserve.gov/monetarypolicy/fomccalendars.htm),
[BLS CPI yayın takvimi](https://www.bls.gov/schedule/news_release/cpi.htm).
