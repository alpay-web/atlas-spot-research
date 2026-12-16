# Canlı mikro yapı haritası: Binance spot top-100, 10 sn - 30 dk (bir kerelik keşif)

Tarih: 2026-12-11 / 12-12 / 12-15. Betimleyici keşif analizidir; buradan **hiçbir strateji parametresi türetilmedi** (CLAUDE.md kural 2).
Önerilen hipotezlerdeki eşikler yuvarlak/standart değerlerdir, bu verideki "en iyi" eşikler değildir.

## Özet

1. **Veri tazeliği en büyük sorun.** TradingView kapanış fiyatı (close) 10 sn'lik görüntülerin ancak %17'sinde değişiyor
   (medyan parite; değişimler arası medyan 40 sn, en yavaş %10'luk dilimde 120 sn+). BTC/ETH tam olarak **30 sn'de bir** güncelleniyor.
   Bid/ask yalnızca %7,7'sinde değişiyor (medyan 100 sn, %10'luk kuyrukta 5,5 dk bayat). Close, gözlemlerin %35'inde bayat bid-ask aralığının dışında.
2. **BTC öncülüğü var ama küçük ve kısa.** Alt sepeti BTC'yi TV verisinde 10-30 sn geriden izliyor; BTC'nin 30 sn hareketi
   alt sepetinin sonraki 1 dk'sıyla korelasyon 0,17 (%95 GA 0,06-0,27), işaret uyumu %58. 3-5 dk ufukta etki sıfırdan ayırt edilemiyor.
   Büyüklük: BTC'nin %0,3'lük hareketi, alt sepetinde sonraki 1 dk'da ancak ~%0,05'lik ek hareket bekletiyor (maliyetin çeyreği).
   Etkinin bir kısmı bayat alt fiyatlarının "yetişmesi" (alt fiyatı ≥60 sn bayat olanlarda eğim 3 kat büyük).
3. **Kesitsel olarak kısa vadeli geri dönüş (reversal), devam değil.** Son 5 dk'da en çok yükselen %10 sonraki 5 dk'da piyasaya göre
   %-0,07, en çok düşen %10 ise %+0,09 (her ikisinin GA'sı sıfırı dışlıyor; 3 oturumun üçünde de aynı yön).
   Ama etki geniş spreadli paritelerde en büyük (alış-satış sıçraması izi) ve **maliyet sonrası uzun pozisyon her dilimde negatif**
   (en iyi dilim: en çok düşenleri almak, 5 dk sonra ortalama %-0,30, 15 dk sonra %-0,32).
4. **Maliyet duvarı aşılmıyor.** Bir anda 93 paritenin medyan ~%11'i 5 dk'da maliyeti (%0,2 + spread) aşan bir hareket yapıyor;
   15 dk'da ~%43-47. Ama yön önceden bilinmiyor ve ölçülen tüm öngörücü etkiler %0,01-0,10 büyüklüğünde: maliyetin 1/2 ile 1/20'si.
5. **Göstergeler geri dönüş yönünde, zayıf.** RSI|15 ≥ 70, BB üst bandına yakınlık (konum ≥ 0,8) ve ADX|15 ≥ 40 sonraki 15 dk'da
   piyasaya göre negatif (%-0,07 ile %-0,11); RSI 30-40 pozitif (%+0,07). EMA9/21 kesişimleri hiçbir şey söylemiyor.
   Bu, G0/G1 momentum girişlerinin (RSI 75-85) yerel zirvelerde dolmasıyla (GUNLUK.md) tutarlı.

## 1. Veri ve yöntem

| Oturum | Zaman (UTC) | Süre | Kaynak | BTC değişim | BTC saatlik oynaklık* |
|---|---|---|---|---|---|
| 1 | 2026-12-11 19:14-19:48 | 34 dk | Mac (13 dk) + ajan (18 dk) | %-0,31 | %0,59 |
| 2 | 2026-12-11 20:00-20:51 | 52 dk | Mac | %-0,17 | %0,45 |
| 3 | 2026-12-12 05:33-06:11 | 38 dk | ajan (+ Mac örtüşmesi) | %+0,06 | %0,37 |
| 4 | 2026-12-15 17:51-17:59 | 9 dk | ajan | %-0,26 | %0,55 |

\* 1 dk getirilerin standart sapması x √60.

- **Toplam 786 görüntü** (ajan 381 ≈ 63,5 dk, Mac 405 ≈ 67,5 dk), ~133 dk canlı veri, **93 parite** (lab'ın evreni, `data/canli/state.json`).
  Aynı ana denk gelen Mac/ajan görüntüleri (5 sn içinde) tekilleştirildi. Görüntü aralığı medyan 10,0 sn.
- Kaynak: yalnızca `POST scanner.tradingview.com/crypto/scan` (halka açık; emir/anahtar/kimlik doğrulama yok), 10 sn aralık.
- Gece 2026-12-11 20:51 - 12-12 05:33 arası Mac'in interneti koptu; bu aralıkta veri yok. Oturumlar arası getiriler hesaplanmadı.
- Yöntem: görüntüler 10 sn'lik ızgaraya as-of hizalandı (15 sn'den eski görüntü kullanılmadı). Getiriler TV **close** üzerinden.
  Maliyet: komisyon gidiş-dönüş %0,2 + spread (= yarım spread x 2; paritenin medyan spread'i).
- **Belirsizlik:** zaman blokları (5 dk veya 15 dk) yeniden örneklenen bootstrap (400 tekrar), %95 güven aralığı (GA).
  Bu, kesitsel korelasyonu (bütün paritelerin aynı anda düşmesi) ve örtüşen ileri pencereleri hesaba katar. Göstergelerde
  "piyasaya göre" getiri = paritenin getirisi - o andaki 93 paritenin ortalaması (piyasa yönünü ayıklamak için).
- Kod: `data/canli/ajan_mikro/kod/kaydedici.py`, `analiz.py`, `saglamlik.py`. Ham sonuç: `data/canli/ajan_mikro/sonuclar.json`, `saglamlik.json`.

## 2. Bulgular

### a. Tazelik

| Alan | 10 sn'de değişme oranı (medyan parite) | Parite p10-p90 | Ortalama %95 GA | BTC | Değişimler arası (medyan / p90) |
|---|---|---|---|---|---|
| close | %16,9 | %4,6 - %26,9 | %14,9 - %18,1 | %32,7 | 40 sn / 120 sn |
| bid | %7,7 | %1,8 - %9,5 | %6,2 - %7,3 | %10,1 | 100 sn / 320 sn |
| ask | %7,7 | %1,7 - %9,4 | %6,1 - %7,3 | %10,1 | 100 sn / 330 sn |
| close\|1 (1 dk mum) | %17,3 | %4,0 - %29,4 | %15,4 - %19,1 | %32,4 | 40 sn / 119 sn |
| RSI\|15 | %17,8 | %4,8 - %29,2 | %15,8 - %19,5 | %32,9 | 40 sn / 119 sn |

(72 540 ardışık görüntü çifti; 12 003 close değişimi.)

- **BTC/ETH 30 sn ritminde.** BTC görüntülerin %32,7'sinde değişiyor = her 30 sn'de bir. İlk oturumda faz sabitti
  (:00 ve :30 görüntülerinde BTC hiç değişmedi, :10+:20 ve :40+:50 toplamı ~%100); oturumlar arasında faz kayıyor.
  Sonuç: **TV'de BTC'nin 10 sn'lik getirisi anlamsız**; en küçük anlamlı pencere 30 sn.
- **Alt'lar ortalama ~60 sn'de bir** tazeleniyor; yavaş %10'luk dilim 2-4 dk'da bir.
- Güncellemeler toplu değil: BTC değiştiğinde aynı görüntüde alt'ların %19,3'ü, değişmediğinde %15,2'si değişiyor.
  Görüntülerin yalnız %2,4'ünde hiçbir parite değişmiyor.
- **Bid/ask - close uyumsuzluğu:** close, gözlemlerin %35,1'inde (bayat) bid-ask aralığının dışında; |close - orta fiyat| medyan %0,05, p90 %0,20.
  Yani bid/ask'tan dolum, gerçek piyasaya göre tipik olarak %0,05, kötü durumda %0,2 hatalı.
- `close|1` alanı close'dan gözlemlerin %22,9'unda farklı (medyan fark %0,04): 1 dk mum alanları close ile aynı anda güncellenmiyor.
- Spread (paritenin medyanı): medyan parite %0,074, en geniş %10 ≥ %0,30. Taze kotasyon anlarında medyan %0,058.

### b. BTC öncülüğü

Gecikmeli korelasyon, BTC getirisi ile alt sepeti (BTC/ETH hariç, eş ağırlık) getirisi (pozitif gecikme = BTC önde):

| Çözünürlük | -30 sn | 0 | +10 sn | +20 sn | +30 sn | +60 sn | +120 sn |
|---|---|---|---|---|---|---|---|
| 10 sn | 0,01 | 0,29 | **0,31** | 0,20 | 0,06 | 0,03 | -0,03 |
| 30 sn çubuk | 0,16 | **0,53** | | | 0,25 | 0,04 | 0,00 |
| 60 sn çubuk | | **0,66** | | | | 0,15 | -0,10 |

Okuma: TV verisinde alt sepeti BTC'yi 10-30 sn geriden izliyor; 60 sn sonra iz yok denecek kadar küçük.

Tahmin (BTC geçmiş pencere → alt sepeti sonraki pencere); n = zaman noktası:

| BTC geçmiş | Alt ileri | n | Korelasyon (%95 GA) | Eğim | İşaret uyumu (%95 GA) | Havuz: alt taze / alt ≥60 sn bayat (eğim) |
|---|---|---|---|---|---|---|
| 30 sn | 1 dk | 745 | 0,17 (0,06 - 0,27) | 0,18 | %58 (%53 - %64) | 0,06 / 0,17 |
| 30 sn | 3 dk | 690 | 0,02 (-0,10 - 0,11) | 0,04 | %49 (%43 - %56) | -0,13 / 0,06 |
| 30 sn | 5 dk | 642 | 0,07 (-0,05 - 0,17) | 0,19 | %52 (%46 - %58) | 0,07 / 0,15 |
| 60 sn | 1 dk | 730 | 0,10 (-0,05 - 0,23) | 0,08 | %54 (%48 - %60) | 0,01 / 0,13 |
| 60 sn | 3 dk | 675 | -0,02 (-0,22 - 0,13) | -0,03 | %47 (%40 - %53) | -0,16 / 0,09 |
| 60 sn | 5 dk | 627 | 0,08 (-0,09 - 0,21) | 0,15 | %49 (%42 - %56) | 0,06 / 0,21 |

- Tek parite düzeyinde (havuz, n ≈ 55 000-67 000 parite x zaman) korelasyon yalnız 0,01-0,09.
- **Bayatlık payı:** alt'ın close'u ≥60 sn bayatken eğim, tazeyken olandan 2-3 kat büyük (30 sn → 1 dk: 0,17'ye karşı 0,06).
  Öncülüğün önemli kısmı gerçek bir ekonomik gecikme değil, TV'nin alt fiyatını geç tazelemesi olabilir. Gerçek Binance fiyatı
  muhtemelen çoktan hareket etmiştir; bu "öngörü" ile kağıt üzerinde kâr, ancak dolum da bayat fiyattan yapılırsa görünür (yanıltıcı).
- **Şoklar** (önceden sabitlenmiş yuvarlak eşikler; olaylar arası en az 5 dk; ~133 dk):
  - |BTC 30 sn| ≥ %0,1: 9 olay. Aynı pencerede alt sepeti BTC hareketinin yalnız ~1/3'ü kadar hareket etti (%0,02-0,06).
    BTC yönünde sonraki 1 dk: 8 geçerli olayın 7'sinde aynı yön, ortalama ek hareket ~%0,04; 5 dk'da ortalama ~%0,04 (bir olay -%0,17).
  - |BTC 30 sn| ≥ %0,2: **1 olay** (11 Aralık 19:20:50, BTC 30 sn'de %-0,24). Alt sepeti o anda yalnız %-0,04 düşmüştü;
    sonra 1 dk'da %-0,14, 3 dk'da %-0,19, 5 dk'da %-0,27 düştü (alt'ların %74-86'sı aynı yönde), BTC ise yatay kaldı.
  - |BTC 60 sn| ≥ %0,3: **0 olay.** Bu akşam/sabah büyük BTC şoku yoktu; şok sonrası davranış için örnek yetersiz.

### c. Kısa vadeli devam mı, geri dönüş mü (kesitsel dilimler)

Her dakika 93 parite geçmiş getiriye göre sıralandı; en üst %10, orta %20 (40-60. yüzdelik) ve en alt %10.

| Geçmiş → ileri | Dilim | n (zaman) | Geçmiş medyan | İleri medyan | İleri ort. (%95 GA) | Piyasaya göre ort. (%95 GA) | Maliyet sonrası uzun ort. / medyan | Maliyeti aşan |
|---|---|---|---|---|---|---|---|---|
| 5 dk → 5 dk | üst %10 | 885 (89) | %+0,27 | %-0,01 | %-0,07 (-0,12; -0,03) | **%-0,07 (-0,09; -0,05)** | %-0,45 / %-0,37 | %8 |
| 5 dk → 5 dk | orta | 1643 (89) | %0,00 | %0,00 | %0,00 (-0,04; 0,03) | %0,00 (-0,01; 0,01) | %-0,35 / %-0,30 | %6 |
| 5 dk → 5 dk | alt %10 | 793 (89) | %-0,37 | %+0,02 | %+0,08 (0,03; 0,14) | **%+0,09 (0,07; 0,11)** | %-0,30 / %-0,25 | %15 |
| 5 dk → 15 dk | üst %10 | 653 (66) | %+0,26 | %-0,04 | %-0,11 (-0,27; 0,00) | %-0,08 (-0,11; -0,05) | %-0,50 / %-0,40 | %14 |
| 5 dk → 15 dk | alt %10 | 586 (66) | %-0,38 | %0,00 | %+0,07 (-0,11; 0,20) | %+0,10 (0,04; 0,17) | %-0,32 / %-0,28 | %23 |
| 1 dk → 5 dk | üst %10 | 1000 (105) | %+0,16 | %-0,04 | %-0,07 (-0,12; -0,02) | %-0,06 (-0,07; -0,05) | %-0,40 / %-0,36 | %8 |
| 1 dk → 5 dk | alt %10 | 930 (105) | %-0,18 | %0,00 | %+0,05 (-0,01; 0,10) | %+0,06 (0,05; 0,07) | %-0,29 / %-0,27 | %13 |
| 1 dk → 15 dk | üst %10 | 737 (78) | %+0,15 | %-0,09 | %-0,11 (-0,24; 0,01) | %-0,06 (-0,07; -0,05) | %-0,44 / %-0,40 | %15 |
| 1 dk → 15 dk | alt %10 | 690 (78) | %-0,19 | %0,00 | %-0,01 (-0,16; 0,13) | %+0,05 (0,01; 0,08) | %-0,35 / %-0,31 | %20 |

Dağılım (5 dk → 5 dk, ham ileri getiri p10-p90): üst %10 %-0,40 ile %+0,26; alt %10 %-0,28 ile %+0,47.

Sağlamlık (`saglamlik.json`, 5 dk → 5 dk, piyasaya göre ort.):

| | Dar spread (medyan %0,025) | Orta (%0,074) | Geniş (%0,184) | Oturum 1 | Oturum 2 | Oturum 3 |
|---|---|---|---|---|---|---|
| üst %10 | %-0,05 | %-0,04 | %-0,11 | %-0,04 | %-0,08 | %-0,07 |
| alt %10 | %+0,05 | %+0,06 | %+0,12 | %+0,07 | %+0,08 | %+0,11 |

- Geri dönüş üç oturumda da aynı yönde, ama büyüklüğü spread ile birlikte artıyor: close son işlem fiyatı olduğundan,
  alışta/satışta işlem görmesi arasındaki sıçrama (bid-ask bounce) mekanik bir geri dönüş üretir. Dar spreadli paritelerde
  kalan etki ~%0,05 (spread'in ~2 katı), yani tamamen sıçrama değil; ama maliyetin (%0,2+) çok altında.
- Spot'ta açığa satış yok: kullanılabilir taraf yalnız "en çok düşeni al". Bu dilim bile maliyet sonrası ortalama %-0,30,
  işlemlerin yalnız %15'i (5 dk) / %23'ü (15 dk) maliyeti aşıyor.
- En net kullanım bir **veto**: son 1-5 dk'da kesitsel olarak en çok yükselen dilime giriş, maliyetten önce bile ortalama %-0,07 başlıyor.

### d. Kesitsel dağılım ve rejim

| Pencere | Gözlem | Medyan mutlak hareket | p90 | > %0,30 oran | Maliyeti aşan oran | Yükselen oran | Anlık maliyeti aşan parite oranı (medyan; min-maks) |
|---|---|---|---|---|---|---|---|
| 5 dk (örtüşmeyen) | 1953 | %0,115 | %0,384 | %16,9 | %16,8 | %37,6 | %10,8 (%5,4 - %62,4) |
| 15 dk (örtüşmeyen) | 279 | %0,262 | %0,572 | %43,4 | %43,4 | %34,1 | %47,3 (%31,2 - %51,6) |

- Keşif 1'deki Eylül-Kasım 2026 değerleriyle (5 dk medyan %0,145, %0,30 üstü %20,6; 15 dk %0,245 / %41,6) aynı mertebe:
  5 dk'da biraz daha sakin, 15 dk'da benzer. Tipik 5 dk hareketi maliyetin (≈%0,27) yarısından az.
- Bir anda 93 paritenin medyan ~10'u 5 dk'da maliyeti aşan hareket yapıyor; bu sayı sakin anda 5'e iniyor, BTC'nin hareketli olduğu
  anlarda 58'e çıkıyor (%62,4). Hareketlerin yönü ise ağırlıkla aşağı: yükselen pencere oranı %34-38 (dönem düşüşte).
- Kesitsel dağılım (5 dk getirilerin pariteler arası std'si): medyan %0,22 (min %0,12, maks %0,42).
- Piyasa yönü: BTC dört oturumun üçünde düştü (%-0,31, %-0,17, %+0,06, %-0,26); ETH aynı. Alt'ların medyanı
  oturum 1'de %-0,22 (21 yükselen / 60 düşen), oturum 2'de %0,00 (42/42), oturum 3'te %-0,15 (26/54), oturum 4'te %-0,22 (9/75).
  BTC saatlik oynaklık tahmini %0,37-0,59, 15 dk'lık dilimlerde aralık %0,13-0,53. Düşük oynaklık, düşüş eğilimli rejim.
- Tek tek parite hareketleri büyük olabiliyor (ör. KITE oturum 3'te %-3,4, SKY %+1,5; LTC oturum 2'de %-2,4) ama bunlar kesitsel kuyruk.

### e. Göstergeler ve sonraki getiri

Her dakika her parite için TV alanı okundu; "piyasaya göre" = parite getirisi - 93 parite ortalaması. n = parite x zaman gözlemi
(zaman noktası 110 (5 dk) / 81 (15 dk)). Ham getiriler dönemin düşüşünü içerir; asıl karşılaştırma piyasaya göre sütunu.

| Gösterge / dilim | n (15 dk) | Parite | Ham ort. 15 dk | Piyasaya göre 15 dk (%95 GA) | Piyasaya göre 5 dk (%95 GA) | 15 dk'da > %0,2 oranı |
|---|---|---|---|---|---|---|
| RSI\|15 < 30 | 39 | 5 | %-0,37 | %-0,22 (-0,33; -0,13) | %+0,08 (-0,29; 0,48) | %44 |
| RSI\|15 30-40 | 729 | 36 | %+0,07 | **%+0,07 (0,01; 0,15)** | %+0,01 (-0,02; 0,03) | %33 |
| RSI\|15 40-50 | 3295 | 87 | %+0,01 | %+0,02 (0,00; 0,03) | %+0,01 (0,01; 0,02) | %27 |
| RSI\|15 50-60 | 2637 | 88 | %-0,12 | %-0,03 (-0,05; 0,00) | %-0,01 (-0,03; 0,00) | %17 |
| RSI\|15 60-70 | 694 | 49 | %-0,18 | %-0,02 (-0,10; 0,02) | %-0,02 (-0,06; 0,00) | %7 |
| RSI\|15 ≥ 70 | 116 | 10 | %-0,27 | **%-0,09 (-0,37; 0,00)** | %-0,02 (-0,11; 0,00) | %10 |
| RSI\|60 30-40 | 558 | 17 | %+0,11 | %+0,10 (0,04; 0,23) | %+0,03 (0,01; 0,06) | %35 |
| RSI\|60 60-70 | 424 | 20 | %-0,21 | %-0,09 (-0,17; -0,03) | %-0,04 (-0,07; 0,00) | %15 |
| ADX\|15 < 25 (birleşik dilimler) | ~5900 | 80 | %-0,02 - -0,06 | %-0,00 - +0,01 | ~0 | %19-26 |
| ADX\|15 25-40 | 1073 | 38 | %-0,06 | %+0,03 (0,01; 0,06) | %+0,01 (0,00; 0,03) | %20 |
| ADX\|15 ≥ 40 | 577 | 18 | %-0,21 | **%-0,11 (-0,26; -0,01)** | %-0,03 (-0,08; 0,02) | %13 |
| BB konumu < 0 (alt bant altı) | 200 | 21 | %+0,02 | %+0,03 (-0,04; 0,12) | %+0,02 (-0,02; 0,06) | %36 |
| BB konumu 0-0,2 | 1074 | 53 | %+0,03 | %+0,04 (0,00; 0,11) | %+0,02 (-0,01; 0,04) | %29 |
| BB konumu 0,5-0,8 | 2923 | 91 | %-0,13 | %-0,02 (-0,04; 0,01) | %-0,01 (-0,02; 0,00) | %14 |
| BB konumu 0,8-1,0 | 489 | 47 | %-0,24 | %-0,07 (-0,21; 0,02) | **%-0,04 (-0,07; -0,01)** | %7 |
| BB konumu ≥ 1 (üst bant üstü) | 83 | 9 | %-0,13 | %+0,01 (-0,62; 0,42) | %-0,08 (-0,38; 0,04) | %24 |
| EMA9 > EMA21 (durum) | 4974 | 88 | %-0,09 | %-0,01 (-0,03; 0,00) | %0,00 (-0,01; 0,00) | %19 |
| EMA9 < EMA21 (durum) | 2559 | 69 | %+0,01 | %+0,02 (0,00; 0,05) | %+0,01 (-0,01; 0,02) | %28 |
| Yukarı kesişim (son 60 sn) | 33 olay | 26 | %-0,06 | %-0,03 (-0,11; 0,03) | %+0,01 (-0,03; 0,05) | %24 |
| Aşağı kesişim (son 60 sn) | 68 olay | 43 | %-0,03 | %+0,01 (-0,03; 0,03) | %0,00 (-0,02; 0,03) | %21 |

- Desen tutarlı biçimde **geri dönüş yönünde**: aşırı alım / bant üstü / güçlü trend (ADX ≥ 40) sonraki 15 dk'da piyasaya göre zayıf;
  RSI 30-40 güçlü. Hiçbir dilimin etkisi %0,11'i geçmiyor; maliyet %0,2+spread.
- Uçlardaki dilimler (RSI < 30, ≥ 70; BB ≥ 1) az sayıda pariteden (5-10) geliyor: tek parite olayına dayalı, güvenilmez.
- 21 dilim x 2 ufuk = 42 karşılaştırma yapıldı; %5 düzeyinde ~2 sahte "anlamlı" sonuç beklenir. Tek başına bir dilim kanıt değildir.
- EMA9/21 kesişimi (15 dk) ne 5 ne 15 dk ufukta bir şey söylüyor (33 ve 68 olay).

## 3. Sınırlamalar

- **Kısa ve tek rejimli örnek:** ~133 dk, 4 oturum, düşük oynaklıklı ve düşüş eğilimli bir dönem; büyük BTC şoku yok (≥%0,3/60 sn: 0 olay).
  Bulgular bu saatlerin tarifidir, genelleme değildir.
- **Fiyat kaynağı TradingView:** close son işlem fiyatı (sıçrama içerir), 30-120 sn bayat olabilir; bid/ask dakikalarca bayat.
  Ölçülen "öngörü"nün bir kısmı TV gecikmesinin ürünü olabilir; gerçek Binance fiyatı ile doğrulanamadı (bölge kısıtlaması aşılmadı).
- Spread'ler bayat kotasyonlardan; gerçek anlık spread farklı olabilir. Gecikme (karar→dolum) maliyeti bu analizde yok.
- Örtüşen ileri pencereler ve kesitsel bağımlılık blok bootstrap ile kısmen ele alındı; blok sayısı az (15 dk blokla ~9-10 blok)
  olduğundan GA'lar iyimser olabilir.
- Çoklu karşılaştırma düzeltmesi yapılmadı; bu yüzden hiçbir bulgu "kanıt" değil, ileriye dönük test adayıdır.
- Mac görüntüleri farklı alan kümesine sahip (1 dk mum alanları yok); tazelik ölçümü `close|1` için yalnız ajan verisinden.

## 4. İleriye dönük test edilebilir hipotezler

Eşikler yuvarlak/standart değerlerdir; bu verideki en iyi eşik aranmadı. Her biri lab'a eklenirse `lab/DENEMELER.md`'ye
yeni varyant olarak yazılmalı ve deneme sayısına eklenmelidir (bu rapor DENEMELER.md'yi değiştirmedi). Önceden ilan edilen
değerlendirme ölçütleri (≥30 işlem, maliyet sonrası > 0, rastgele kontrolden iyi, Deflated Sharpe > 0,95) aynen geçerlidir.

| # | Hipotez | Dayanak | Test biçimi | Beklenen sonuç (sıfır hipotezi) |
|---|---|---|---|---|
| H1 | **Taze fiyat şartı:** "Parite close'u son 60 sn içinde değişmemişse ne giriş ne çıkış kararı ver; dolumu kotasyon yenilenince yap." | a, b (bayatlık; öncülüğün bayatlık payı) | Mevcut bir varyantın eşi + bu şart; gölge defterle karşılaştırma | Fark yok |
| H2 | **Kesitsel aşırı ısınma vetosu:** "Giriş anında paritenin son 5 dk getirisi 93 parite içinde en üst %10'luk dilimdeyse girme." | c (üst %10: piyasaya göre %-0,07, GA sıfırı dışlıyor) | G1 girişine veto eklenmiş yeni varyant; vetolanan sinyaller gölge olarak izlenir | Vetolanan ve geçen girişlerin 15 dk getirisi aynı |
| H3 | **RSI aşırı alım vetosu (standart 70):** "RSI\|15 ≥ 70 ise girme." | e (RSI ≥ 70: %-0,09); GUNLUK'taki G0 zirve girişleri | G0/G1 + veto, eş karşılaştırma | Fark yok |
| H4 | **BTC şoku çıkışı / girişi durdurma:** "BTC son 60 sn'de %-0,3'ten fazla düştüyse yeni alt alımı yapma, açık alt pozisyonlarından bir sonraki taze fiyatta çık." | b (alt'lar BTC şokunu 1-5 dk gecikmeyle izledi; tek olay) | E5'in ya da yeni bir çıkışın gölge kaydı; nadir olay, uzun süre gerekir | Çıkılan pozisyonların sonraki 5 dk getirisi sıfır |
| H5 | **Kesitsel geri dönüş, uzun taraf:** "Her 15 dk'da son 5 dk'nın en çok düşen %10'undan, spread ≤ %0,05 olanları al, 15 dk tut." | c (alt %10: piyasaya göre %+0,10) | Yeni varyant + rastgele kontrol | Bu veriye göre maliyet sonrası **negatif** beklenir (ort. %-0,32); yalnız rapordaki sonucun ileriye dönük doğrulaması için |
| H6 | **Ufuk hipotezi:** "15 dk'nın altındaki tutma süreleri maliyeti karşılamaz; en kısa tutma süresi 1 saat olan çıkış ailesi, aynı girişle, 15 dk'lık çıkıştan daha az zarar eder." | d (5 dk tipik hareket maliyetin yarısı; tüm öngörücü etkiler %0,01-0,10) | Aynı giriş, iki çıkış (15 dk / 1 saat), gölge defter | Fark yok |
| H7 | **Güçlü trend sonu (standart ADX 40):** "ADX\|15 ≥ 40 iken yeni giriş yapma." | e (ADX ≥ 40: %-0,11, 18 pariteden) | Veto olarak, H2/H3 ile aynı çerçevede | Fark yok |

Not: H2, H3 ve H7 aynı geri dönüş olgusunu farklı gözlüklerle ölçüyor; hepsini ayrı varyant yapmak deneme sayısını şişirir.
Önce tek bir veto (H2, en geniş örneğe dayanan) önerilir. H1 bir veri kalitesi düzeltmesidir; diğer bütün testlerin güvenilirliği ona bağlıdır.

## 5. Sonuç

Bu saatlerde 10 sn - 15 dk ölçeğinde ölçülebilen bütün öngörücü etkiler (BTC öncülüğü, kesitsel geri dönüş, göstergeler)
gerçek ama küçük: %0,01-0,10. Gidiş-dönüş maliyeti (%0,2 + spread ≈ %0,27) bunların 3-20 katı. TradingView verisinin 30-120 sn'lik
bayatlığı, bu ölçekteki herhangi bir "kazancın" dolum modelinin ürünü olma riskini artırıyor. Kısa vadede en savunulabilir kullanım
yön tahmini değil, **kötü girişi engelleyen vetolar** (kesitsel/RSI aşırı ısınma, BTC şoku) ve **daha uzun tutma süresi**dir.
