# P1 teori notu — her sinyal için mekanizma, literatür ve beklenen işaret

Yazıldığı tarih: 2026-12-30 01:30 İstanbul (koordinatör, PLAN K8).
**Veri gelmeden, sonuca bakmadan yazıldı.** `kesit.jsonl` (sunucu, `canli-veri` dalı) bu yazı sırasında depoya hiç gelmemişti
ve okunmadı. Bu belge P1'in kaydını (lab/DENEMELER.md, 2026-12-29 20:55 UTC) değiştirmez; yalnız her sınamanın teorik beklentisini
önceden mühürler. 28. gün sonuçları en alttaki boş tabloya, bu metne dokunmadan eklenir.

## 1. Ortak çerçeve

**Ne ölçülüyor.** Her gün 00:10 UTC'de top-100 (stabil coinler hariç) Binance USDT paritesi 11 sinyalle sıralanır; en yüksek puanlı
10 parite (yalnız alış, eşit ağırlık) 1 / 3 / 7 gün sonra satılır. Ölçütler: sıra korelasyonu (IC) ve sepetin evrene göre maliyet
sonrası farkı. Literatürdeki sonuçların çoğu **uzun-kısa, tüm coinler (küçükler dahil), haftalık** portföylerden gelir. P1 ise
**yalnız uzun, büyük 100 coin, ilk 10 / evren** ölçer. Bu yüzden literatürdeki büyüklüklerin ancak küçük bir kısmı burada beklenebilir:
- Kısa taraf yok: kazancın yarısı kadarı (kaybedenleri açığa satmak) P1'de yok.
- Küçük coin yok: boyut ve kısa vadeli dönüş etkileri en çok küçük ve likit olmayan coinlerde.
- Yayın sonrası çürüme: hisselerde yayından sonra anomali getirisinin üçte biri ile yarısı kadarı kaybolur (McLean ve Pontiff, 2016,
  *Journal of Finance*, bellekten). Kriptoda bunun daha hızlı olması beklenir.

**Güç hesabı (28 gün, kayıttaki varsayım: günlük IC'nin sapması ~0,15, eşik |t| ≥ 3,2).**

| Ufuk | Bağımsız gözlem (yaklaşık) | IC'nin standart hatası | Eşiği geçmek için gereken ortalama IC |
|---|---|---|---|
| 1 gün | 28 | 0,028 | ≥ 0,09 |
| 3 gün | ~9 | 0,049 | ≥ 0,16 |
| 7 gün | ~4 | 0,075 | ≥ 0,24 |

Literatürdeki en güçlü kripto sinyallerinin (haftalık momentum, trend) kesitsel IC'si, yayınlanmış uzun-kısa farklardan kabaca tahminle
0,03–0,08 bandındadır (çıkarım, doğrudan ölçüm değil). **Önceden tahmin: 28 günde 33 sınamanın hiçbiri eşiği dürüstçe geçmez.**
P1'in 28 günü bir "sinyal var" testi değil, ancak "büyük bir avantaj yok" testidir. Haftalık ufukta gerçek bir avantajı görmek için
kabaca 6–12 ay gerekir. Bu sınırı şimdiden yazmak, 28. günde "hiçbir şey çıkmadı" sonucunun yanlış okunmasını önler.

**7 günlük ufukta yanlış pozitif riski.** 28 günde 7 günlük ufuk ~22 örtüşen gözlem, ~4 bağımsız gözlem demektir. Newey-West
standart hatası bu kadar küçük örneklemde aşağı yanlıdır; t değeri olduğundan büyük çıkar. Yani 7g'de eşiği geçen bir sonuç, 1g'de
geçenden **daha az** güvenilirdir. Kayıttaki kural zaten "aday canlıda yeni varyant olarak yeniden kanıtlanır" diyor; bu not o
kuralın 7g için özellikle önemli olduğunu önceden söyler.

**Sinyaller bağımsız değil.** 11 sinyal kabaca 5 küme oluşturur:
- (A) kısa-orta momentum: mom_7g, mom_1a, trend_20g ve ters işaretle rsi_ters
- (B) uzun momentum: mom_3a, trend_50g
- (C) "büyük ve sakin coin": dusuk_oynaklik, likidite
- (D) ters_1g
- (E) hacim_artisi

Bilesik, A, B ve C'nin karışımıdır. Bonferroni eşiği (33 sınama) bu yüzden ihtiyatlı tarafta kalır. Ama bir kümede birden fazla sinyalin
geçmesi bağımsız teyit **sayılmaz**. Aynı tek etki birkaç kez görünmüş olur.

**Rejim karışıklığı.** 28 günlük kesit tek bir piyasa rejimidir. C kümesi pratikte "BTC/ETH ve büyükler – altcoinler" bahsidir. Bu
rejimde BTC hâkimiyeti artarsa C kazanır, altcoin sezonunda kaybeder; bu beta/rejim etkisidir, avantaj değil. Momentum da sert
dönüşlerde (momentum çöküşü, Daniel ve Moskowitz 2016, hisseler, bellekten) toplu kaybeder. Tek dönemlik sonuç, KARARLAR 6'daki
"≥3 dönem" kuralı yüzünden zaten karar değildir.

**Ölçüm saatinin yan etkisi (önemli, [doğrulanmadı]).** Görüntü 00:10 UTC'de alınır. TradingView'ın `change` ve `volume` alanları,
kripto günlük mumunda **günün açılışından** beri ölçülür (docs/arastirma/atlas_bilgi_birikimi.md: "günlük değişimi verir, 24 saatlik
kayan değişimi değil"). Bu doğruysa:
- `ters_1g` = −(son ~10 dakikanın getirisi). Bu, adının söylediği 1 günlük dönüş değil, 10 dakikalık bir gürültü ölçüsüdür.
- `hacim_artisi` = (ilk ~10 dakikanın hacmi) / (10 günlük ortalama günlük hacim). Bu da gün içi ilk dakikaların göreli etkinliğidir.
- RSI, SMA20, SMA50 ve ATR, yeni açılmış 10 dakikalık mumu da içerir. Bu küçük ve tüm paritelerde benzer bir sapma yaratır; ATR'yi
  1/14 oranında hafifçe düşürür.

Kayıtlı sinyaller değiştirilmez (kural 4). Alan anlamı veri geldiğinde ilk görüntülerde doğrulanmalıdır (PLAN K10, sonuçlara
bakmadan yalnız alan değerleri). Doğrulanırsa iki sinyalin sonucu "adının ölçtüğü şey" diye raporlanmaz. 1 günlük gerçek dönüş ancak
yeni bir kayıtla (ör. bir önceki günlük görüntünün kapanışından hesap) ölçülebilir.

**IC ile net getiri farkı.** IC kapanış fiyatıyla (brüt) hesaplanır; sepet ise temkinli dolumla (alışta ask, satışta bid) ve %0,1/taraf
komisyonla. Kapanış son işlem fiyatıysa, alış-satış aralığında sıçrama (bid-ask bounce) kısa ufukta **mekanik** bir ters
korelasyon üretir. Bu yüzden ters_1g ve rsi_ters'in 1g IC'si brütte hafif pozitif çıkabilir, ama işlem yapılabilir bir şey değildir.
Karar kuralı sepetin evrene net farkını da istediği için bu tuzak kuralda kapalıdır; yalnız IC'ye bakılırsa açıktır.

**Maliyet çıtası.** Gidiş-dönüş ~%0,28. 1g ufukta sepet her gün döner: avantajın **günde** %0,28'i aşması gerekir. Yayınlanmış
hiçbir kripto kesit sinyali, büyük coinlerde, yalnız uzun ve bu maliyetle bu büyüklükte değildir. **1g ufku için önceden beklenti:
11 sinyalin hepsinde net evrene fark ≤ 0.** 7g ufukta çıta haftada %0,28'dir. Gerçek bir avantajın en olası yeri burasıdır.

## 2. Sinyal sinyal

İşaret: **+** = yüksek puanlı 10 parite evreni yener (IC > 0), **−** = tersi, **0** = ayırt edilemez. Güven: düşük / orta.

### mom_7g — 7 günlük getiri (`Perf.W`)
**Mekanizma:** Kripto fiyatlarına yeni bilgi (dikkat, haber, listeleme, sermaye akışı) yavaş yayılır. Yatırımcı eksik tepki verir ve
"kazananı kovalama" (FOMO) hareketi birkaç hafta sürdürür. **Literatür:** Liu, Tsyvinski ve Wu (2022, *Journal of Finance* 77(2)
1133–1177; NBER w25882 taslağı), haftalık yeniden dengelemede 1, 2, 3 ve 4 haftalık momentumun hepsinin pozitif ve anlamlı olduğunu
bulur (5-1 farkı haftada %2,7 / 3,3 / 4,1 / 2,5). Etki **büyük coinlerde** daha güçlüdür (medyan üstü %4,2, altı %0,6), bu P1 evreni
için iyi bir haber. Karşı kanıt: Grobys ve Sapkota (2019, *Economics Letters* 180, 6–10), 2014–2018'de aylık momentumda anlamlı
kazanç bulmaz. Zaremba ve diğ. (2021, *IRFA* 78) en büyük ve en likit coinlerde **günlük** momentum görür.
**Beklenen işaret:** 3g ve 7g'de **+** (orta güven); 1g'de + ama maliyetin altında. Alan notu: `Perf.W` ile `change|1W` farklı değer
veriyor (lab/basit/BASIT.md); hangi pencere olduğu [doğrulanmadı].

### mom_1a — 1 aylık getiri (`Perf.1M`)
**Mekanizma:** mom_7g ile aynı, biraz daha uzun pencere. **Literatür:** Liu ve diğ.'de 4 haftalık momentum pozitif (haftada %2,5) ama
3 haftalıktan zayıf. 8 haftalık ve daha uzun pencereler anlamsız. **Beklenen işaret:** 7g'de **+** (orta-düşük güven), mom_7g'den
zayıf. Bilesik'in bir bileşeni.

### mom_3a — 3 aylık getiri (`Perf.3M`)
**Mekanizma:** Hisselerde 3–12 aylık momentum güçlüdür (Jegadeesh ve Titman 1993). Kriptoda ufuklar kısalır: haber yayılması hızlı,
balon-çöküş döngüsü kısa. **Literatür:** Liu ve diğ.'de 8 ve 16 haftalık momentum anlamsız (5-1 farkı haftada %0,6 ve %0,4); 50 ve 100
haftada işaret negatife döner (−%0,8, −%1,1; anlamsız). Dobrynskaya'nın kripto momentum ve dönüş çalışması (bellekten, bu çalıştırmada
okunamadı): birkaç haftadan sonra dönüş. **Beklenen işaret:** **0**, hafif − olabilir (düşük güven).

### ters_1g — günlük değişimin tersi (`-change`)
**Mekanizma (adına göre):** Likidite sağlama primi. Satış baskısıyla düşen coin, likidite sağlayana ertesi gün geri öder.
**Literatür:** Zaremba ve diğ. (2021): "dün en az getirenler, en çok getirenleri anlamlı biçimde geçer". Bunun likit olmamaktan
geldiğini söylerler; en büyük coinlerde ise **momentum** vardır. Bianchi, Babiak ve Dickerson (2022, *Journal of Banking & Finance*
142): günlük dönüş getirisi **düşük hacimli**, küçük, oynak, likit olmayan paritelerde yoğunlaşır; değer ağırlıklı ve hacim şoku
yüksek paritelerde ≈ 0 ya da negatiftir. **P1 evreni için beklenen:** büyük coinler → dönüş zayıf ya da tersine (momentum).
**Ölçüm saati nedeniyle asıl beklenti:** sinyal muhtemelen son 10 dakikayı ölçüyor (yukarı bakın). **Beklenen işaret:** **0** (orta
güven). 1g IC'de brütte hafif + (mekanik sıçrama). Net fark ≤ 0.

### trend_20g — kapanış / SMA20 − 1
**Mekanizma:** Fiyatın kendi 20 günlük ortalamasının üstünde olması, momentumun yumuşatılmış bir ölçüsüdür. Tek bir uç günden daha
az etkilenir. Teknik analiz kullanan yatırımcıların öğrenme süreci bu sinyalin kendi kendini kısmen doğrulamasına yol açabilir.
**Literatür:** Fieberg, Liedtke, Poddig, Walker ve Zaremba, "A Trend Factor for the Cross-Section of Cryptocurrency Returns"
(*JFQA*, jfqa.org kabul sürümü; yıl ve cilt bu çalıştırmada doğrulanmadı). 3–200 günlük SMA/fiyat oranları ve başka teknik sinyalleri
elastik ağla birleştirir. Haftalık yüksek-eksi-düşük farkı %3,87 (t = 5,19). Haftalık 3 faktör alfası %2,62. Momentumu anlamsız kılar
ve 4 haftaya kadar sürer. Uyarı: bu, tek bir SMA oranı değil, makine öğrenmesiyle birleştirilmiş 28 sinyaldir; tek oran çok daha
zayıf olur. Detzel ve diğ. (2021, *Financial Management*, bellekten): hareketli ortalama oranları Bitcoin getirisini zaman serisinde
öngörür. **Beklenen işaret:** 3g ve 7g'de **+** (orta güven), mom_7g ve mom_1a ile yüksek korelasyonlu.

### trend_50g — kapanış / SMA50 − 1
**Mekanizma:** trend_20g ile aynı, daha yavaş. ~7 haftalık pencere, Liu ve diğ.'nin anlamsız bulduğu 8 haftalığa yakın.
**Beklenen işaret:** **+**, trend_20g'den zayıf (düşük güven). Bilesik'in bir bileşeni.

### dusuk_oynaklik — −ATR(14) / kapanış
**Mekanizma (hisselerde):** Kaldıraç kısıtı olan yatırımcılar yüksek betalı varlığa fazla ödeme yapar, düşük oynaklık primi doğar
(Frazzini ve Pedersen 2014; Ang ve diğ. 2006). Piyango tercihi de oynak varlığı pahalı yapar. **Kriptoda kanıt çelişkili:**
- Burggraf ve Rudolf (2021, *Finance Research Letters* 40): 1.000 coin, 2013–2019, "anlamlı düşük oynaklık primi yok".
- Zhang ve Li (2020, *Research in International Business and Finance* 54): kendine özgü oynaklık getiriyle **pozitif** ilişkili.
- Leong ve Kwok (2023, *Journal of Empirical Finance* 74; Sydney Üniversitesi duyurusu, yazar eşleşmesi doğrulanmadı): 4.000'den
  fazla coinde düşük oynaklık anomalisi var. En riskli coinler yıllık −%9,4, en az riskliler +%80,6.
- Liu ve diğ.: getiri oynaklığı anlamsız.

**P1'deki gerçek anlamı:** en düşük ATR/fiyat oranı ilk 10'u büyük ölçüde BTC, ETH, BNB, TRX ve sarılı/staking tokenleri
(WBTC, WBETH, BNSOL; evrende olup olmadıkları [doğrulanmadı]) olur. Yani bu sinyal C kümesinin "büyükler – altcoinler" bahsidir.
28 günde sonucu BTC hâkimiyetinin yönü belirler. **Beklenen işaret:** uzun dönemde **0** (düşük güven); 28 günlük sonuç rejimin
işaretini taşır. Sarılı tokenler BTC/ETH'nin kopyası olduğu için sepetin etkin çeşitliliği 10'dan az.

### hacim_artisi — bugünkü hacim / 10 günlük ortalama hacim
**Mekanizma:** Yüksek hacim dikkat çeker, görünürlük artar. Hisselerde "yüksek hacim getiri primi" vardır (Gervais, Kaniel ve
Mingelgrin 2001, bellekten). Hacim şoku bilgi içerdiğini işaret eder; fiyat hareketi kalıcıdır, dönmez. **Literatür:** Bianchi ve
diğ. (2022): hacim şoku yüksek paritelerde dönüş yok; hareket sürüyor. Gecikmeli getiri × hacim etkileşimi öngörü taşıyor. Liu ve
diğ.: düz hacim ve ölçeklenmiş hacim anlamsız. **P1'deki gerçek anlamı:** 00:10'da muhtemelen ilk ~10 dakikanın hacmi (yukarı
bakın). **Beklenen işaret:** **0** (orta güven); işaretsiz bir sinyal, getiri yönü taşımaz, ancak bir yönle birleşince anlam kazanır.

### likidite — 10 günlük ortalama hacim × fiyat (≈ USDT hacmi)
**Mekanizma:** Likit olmayan varlık, alım-satım maliyetinin ve riskinin karşılığı olarak daha yüksek beklenen getiri öder (Amihud
2002). Boyut etkisi de buna yakındır. **Literatür:** Liu ve diğ.: dolar hacmine göre 5-1 farkı **negatif** (haftada −%3,2, en düşük
hacimliler kazanır). Boyut faktörü bunu açıklar (küçük coinler haftada ~%3 fazla). **P1'deki gerçek anlamı:** "en likit 10"
= BTC, ETH, SOL, XRP, BNB, DOGE... yani yine C kümesi. **Beklenen işaret:** uzun dönemde **−** (orta güven, ama etkinin çoğu P1'in
dışındaki küçük coinlerde); 28 günde rejim belirler. Alan notu: TradingView `volume` kripto paritesinde baz birim hacmi; fiyatla
çarpım USDT hacmine yaklaşır [doğrulanmadı].

### rsi_ters — −RSI(14)
**Mekanizma (aşırı satım alımı):** RSI düşükse düşüş "aşırıya kaçmış", dönüş beklenir. Ama 14 günlük RSI, 2–3 haftalık getirinin
sınırlı bir dönüşümüdür. Bu yüzden rsi_ters ≈ −(2 haftalık momentum). **Literatür:** Fieberg ve diğ. (dipnot 6): kriptoda RSI ve başka
salınım göstergeleri **dönüş değil, trend sürmesi** gösterir. Liu ve diğ.'nin 2–3 haftalık momentum bulgusu da aynı yönde.
**Beklenen işaret:** 3g ve 7g'de **−** (orta güven). Yani "aşırı satılanı al" kaybeder; IC'si mom_7g'nin aynadaki görüntüsüdür.
1g'de brütte mekanik bir + görülebilir. Bu sinyal geçerse yön tersine dönmüş demektir ve kayıt gereği yeni bir kayıt gerekir.

### bilesik — mom_1a, trend_50g ve dusuk_oynaklik sıralarının ortalaması
**Mekanizma:** "Sakin yükselen trend" (trendde olan ama oynak olmayan coin). Momentumun çöküş riskini düşük oynaklıkla dengelemek
fikri hisselerde vardır (oynaklığa göre ölçeklenmiş momentum; Barroso ve Santa-Clara 2015, bellekten). **Beklenti:** iki momentum
bileşeni + yönünde, dusuk_oynaklik ≈ 0. Ama dusuk_oynaklik ilk 10'u büyüklere kaydırdığı için momentumun kendisi sulanır.
**Beklenen işaret:** 7g'de zayıf **+** (düşük güven), en iyi momentum sinyalinden daha zayıf. Rejim etkisi C kümesinden gelir.

## 3. Önceden mühürlenmiş tahmin tablosu

| Sinyal | Küme | 1g | 3g | 7g | Güven | Not |
|---|---|---|---|---|---|---|
| mom_7g | A | + (net ≤ 0) | + | + | orta | büyük coinlerde literatürün en güçlü etkisi |
| mom_1a | A | 0 | + | + | orta-düşük | |
| mom_3a | B | 0 | 0 | 0/− | düşük | 8 hafta üstü anlamsız |
| ters_1g | D | 0 (brüt IC hafif +) | 0 | 0 | orta | muhtemelen 10 dk ölçüyor |
| trend_20g | A | 0 | + | + | orta | mom_7g/mom_1a ile aynı küme |
| trend_50g | B | 0 | + | + (zayıf) | düşük | |
| dusuk_oynaklik | C | rejim | rejim | rejim | düşük | büyükler – altcoinler bahsi |
| hacim_artisi | E | 0 | 0 | 0 | orta | muhtemelen ilk 10 dk hacmi |
| likidite | C | rejim | rejim | − (uzun dönem) | orta-düşük | 28 günde rejim |
| rsi_ters | A | 0 (brüt IC hafif +) | − | − | orta | ≈ −momentum |
| bilesik | A+B+C | 0 | + (zayıf) | + (zayıf) | düşük | |

**Genel tahmin (28 gün):** hiçbir sınama üç koşulu birden sağlamaz. 1g'de hiçbir sepet maliyeti aşmaz. A kümesinde işaretler + (rsi_ters
için −) çıkarsa teoriyle tutarlıdır ama kanıt değildir. C kümesinin işareti dönemin BTC hâkimiyeti yönüyle aynı olur. 7g'de eşiği geçen
tek bir sonuç, örneklem küçüklüğü nedeniyle önce yanlış pozitif sayılır.

**Teori neyi yanlışlar:** A kümesinde 3g ve 7g IC'si 28 günde açıkça negatifse (t ≤ −2), kriptoda haftalık momentum bu evrende ve bu
dönemde yoktur. Bu, literatürün yayın sonrası çürüdüğü yönünde bir işarettir ve P1'den sonra momentum ailesine yeni deneme
açılmamasını destekler. Tek dönem karar vermez; KARARLAR 6 (≥3 dönem) geçerlidir.

## 4. Öneriler (ana sohbet için; hiçbiri P1 kaydını değiştirmez)
1. **K10 veri kalitesi:** ilk `kesit.jsonl` görüntülerinde 00:10 UTC'deki `change` ve `volume` değerlerinin gün açılışından mı,
   24 saatten mi ölçüldüğünü doğrula (değer dağılımına bak, IC'ye değil). `Perf.W` penceresini de doğrula.
2. Gücün yetersizliği 28. günden önce bilinmeli. 28. günde "geçen yok" sonucu, "avantaj yok" değil, "28 günde görülecek kadar büyük
   avantaj yok" diye raporlanmalı. Daha uzun bir bakış (ör. 90 ve 180 gün) istenirse, **28. günden önce** yeni bir kayıtla ve çoklu
   bakış düzeltmesiyle (her bakışta eşik yükselir) DENEMELER.md'ye yazılmalı.
3. Sarılı ve staking tokenler (WBTC, WBETH, BNSOL vb.) evrende varsa C kümesi sepetlerini kopyalarla doldurur. Düzeltmesi yeni kayıt
   ister; şimdilik raporda not olarak düşülsün.

## 5. 28. gün sonuçları (boş — veri gelince eklenecek, yukarıdaki metin değiştirilmez)

| Sinyal | Ufuk | Tahmin | Gözlenen IC | t | Evrene fark % | Tutarlı mı |
|---|---|---|---|---|---|---|

## Kaynaklar
- Liu, Tsyvinski ve Wu (2022), Common Risk Factors in Cryptocurrency, *Journal of Finance* 77(2): https://econpapers.repec.org/RePEc:bla:jfinan:v:77:y:2022:i:2:p:1133-1177 ; taslak: https://www.nber.org/papers/w25882.pdf
- Fieberg ve diğ., A Trend Factor for the Cross-Section of Cryptocurrency Returns, *JFQA*: https://jfqa.org/wp-content/uploads/2024/09/24955-trend-factor-cross-section-crypto-returns.pdf
- Bianchi, Babiak ve Dickerson (2022), Trading volume and liquidity provision in cryptocurrency markets, *JBF* 142: https://econpapers.repec.org/RePEc:eee:jbfina:v:142:y:2022:i:c:s0378426622001418 ; çalışma metni: https://www.riksbank.se/globalassets/media/rapporter/working-papers/2022/no.-413-trading-volume-and-liquidity-provision-in-cryptocurreny-markets.pdf
- Zaremba ve diğ. (2021), Up or down? Short-term reversal, momentum, and liquidity effects in cryptocurrency markets, *IRFA* 78: https://ideas.repec.org/a/eee/finana/v78y2021ics1057521921002349.html
- Burggraf ve Rudolf (2021), Cryptocurrencies and the low volatility anomaly, *FRL* 40: https://ideas.repec.org/a/eee/finlet/v40y2021ics154461232030667x.html
- Zhang ve Li (2020), Is idiosyncratic volatility priced in cryptocurrency markets?, *RIBAF* 54: https://ideas.repec.org/a/eee/riibaf/v54y2020ics0275531920301926.html
- Sydney Üniversitesi duyurusu (2023), Leong ve Kwok, *Journal of Empirical Finance*: https://sydney.edu.au/news-opinion/news/2023/11/01/huge-crypto-study-finds-high-risk-doesnt-equal-reward.html
- Grobys ve Sapkota (2019), Cryptocurrencies and momentum, *Economics Letters* 180: https://ideas.repec.org/r/eee/ecolet/v180y2019icp6-10.html
- "Bellekten" işaretli kaynaklar (Jegadeesh ve Titman 1993, McLean ve Pontiff 2016, Daniel ve Moskowitz 2016, Frazzini ve Pedersen 2014,
  Ang ve diğ. 2006, Amihud 2002, Gervais ve diğ. 2001, Barroso ve Santa-Clara 2015, Detzel ve diğ. 2021, Dobrynskaya) bu çalıştırmada
  açılıp okunmadı.

## Ek — K10 veri kalitesi bulguları (2026-12-31, koordinatör; yukarıdaki metin değiştirilmedi)
**Yöntem.** Yalnız alan değerleri. Sinyal sırası, IC, sepet getirisi ve ileri getiri hesaplanmadı, bakılmadı.
- Kaynak: `canli-veri` dalındaki ilk 7 `kesit.jsonl` görüntüsü (29 Ara 21:23 UTC ilk açılış, sonra 30 Ara 00:10, 04:10 … 20:10).
- Her alan için ima edilen referans hesaplandı: `close / (1 + alan/100)`.
- Bu referans BTC, ETH, SOL ve JASMY'de Binance'in herkese açık günlük mum arşiviyle karşılaştırıldı (data.binance.vision, 1d, Eylül–29 Aralık 2026).
  Bu, bir kerelik keşiftir (kural 2; KESIF_1 ile aynı kaynak). Hiçbir parametre buradan seçilmedi.

| Alan | Bulgu (00:10 UTC görüntüsünde anlamı) | Kanıt |
|---|---|---|
| `change` | **Gün açılışından** (önceki günlük kapanıştan) beri değişim. 00:10'da **son ~10 dakikanın getirisi**. | Referans 30 Ara'nın 6 görüntüsünde sabit, 29 Ara kapanışına tam eşit (BTC 48.074,98). Evren medyanı \|change\|: 00:10'da %0,27, 12:10'da %2,67. |
| `volume` | Gün açılışından beri **baz birim** hacmi; 00:10'da ilk ~10 dakika. | 92/93 paritede gün içinde tekdüze artıyor. Hacim / 10g ort. medyanı 00:10'da 0,004, 20:10'da 1,02. 29 Ara 21:23'teki BTC hacmi, o günün tam baz hacminin %89'u (21,4/24 saat ≈ %89). |
| `average_volume_10d_calc` | Bugünkü **yarım mum dahil** son 10 günlük mumun ortalaması (9 tam gün + bugün). 00:10'da tam 10 günlük ortalamanın ~%90'ı. | BTC/ETH/SOL'de "bugün dahil" hesap TV ile %0,01 içinde eşleşiyor. "Dünden geriye 10 gün" hesabı %7–9 sapıyor. |
| `Perf.W` | `close` / **8 günlük mum önceki kapanış** − 1. Yani 7 tam gün + bugünkü kısmi gün. 00:10'da ≈ 7 gün + 10 dk. Adı (mom_7g) doğru. | 30 Ara'da referans 22 Ara kapanışı, 29 Ara'da 21 Ara kapanışı (BTC 48.033,77 ve 45.047,52, tam eşleşme). Gün içinde sabit. |
| `Perf.1M` | 31 günlük mum önceki kapanış: 30 tam gün + kısmi gün. Takvim ayı değil. | 30 Ara → 29 Kas, 29 Ara → 28 Kas kapanışı (3 paritede tam eşleşme). lab/basit/basit.py:33'teki "[doğrulanmadı]" notu böylece çözülür (kod değişmedi). |
| `Perf.3M` | 91 günlük mum önceki kapanış: 90 tam gün + kısmi gün. | 30 Ara → 30 Eyl, 29 Ara → 29 Eyl kapanışı. |
| `SMA20`, `SMA50` | Bugünkü yarım mumun `close`'u dahil. | "Bugün dahil" hesap %0,01 içinde eşleşiyor. |
| `ATR`, `RSI` | Bugünkü yarım mum dahil (Wilder). 00:10'da bugünkü gerçek aralık çok küçük olduğu için ATR, dünkü değerin ≈ 13/14'ü (**~%7 düşük**). | BTC ATR: TV 2.344,09; dün sonu 2.514,79; "bugün dahil" 2.344,09. RSI aynı biçimde eşleşiyor. |

**Sonuçlar (kayıtlar değişmez, kural 4):**
1. Teorideki tahmin doğrulandı: `ters_1g`, 00:10'da **−(son ~10 dakikanın getirisi)**. `hacim_artisi` ise **ilk ~10 dakikanın hacmi / (≈0,9 × 10 günlük ortalama)**.
   28. gün raporunda bu iki sinyal adlarıyla ("1 günlük dönüş", "hacim artışı") yorumlanmaz.
2. Momentum alanları adlarına uygun. `Perf.W` 7 gün + 10 dk, `Perf.1M` 30 gün + 10 dk, `Perf.3M` 90 gün + 10 dk.
3. `dusuk_oynaklik` her paritede yaklaşık aynı oranda (~1/14) küçülür. Sıralama büyük ölçüde korunur. İlk 10 dakikada sert hareket eden parite biraz daha oynak görünür.
   Aynı etki E2 oynaklık hedefinde de var (lab/basit/basit.py, ATR 00:10'da): ağırlık, adının söylediğinden ~%7 yüksek olabilir (üst sınır 1). Not olarak düşülür. Değişiklik ancak yeni varyantla yapılır.
4. **Gün devri gecikmesi (yeni bulgu).** 30 Ara 00:10'da 93 paritenin 1'i (JASMY) TV'de hâlâ **önceki günün mumundaydı**.
   - `close` 29 Ara kapanışıydı (0,00255).
   - `change` 29 Ara'nın tam günlük değişimiydi (%−3,77).
   - `volume` 29 Ara'nın tam günlük hacmiydi (75,2 milyon). Hacim / 10g ort. oranı 1,10 idi; evren medyanı 0,004.
   - 04:10'da normale döndü.
   - Böyle bir parite, `hacim_artisi` sıralamasında **kendiliğinden 1. sıraya** çıkar. `ters_1g`'de de yalnız o parite gerçek 1 günlük değişimle sıralanır.
   - Tek bir 00:10 görüntüsünde görüldü. Sıklığı henüz bilinmiyor.
5. **Kopya yok.** Evrende WBTC, WBETH, BNSOL, başka sarılı/staking token veya sabit coin yok.
   - Hiçbir parite BTC/ETH/BNB/SOL/TRX'in `Perf.W`/`1M`/`3M` değerlerini 1,5 puan içinde izlemiyor.
   - Ancak en düşük ATR/fiyat oranlı ilk 4 paritenin hepsi TRON ailesinden (SUN %1,30, TRX %1,39, JST %3,22, BTTC %4,04). Bu yüzden `dusuk_oynaklik` sepetinin etkin çeşitliliği yine 10'dan az olabilir.
6. **Eksik alan:** MON ve PREDICT'te `SMA50` yok (yeni listeleme). Bu iki parite trend_50g ve bilesik sinyallerine girmiyor; o sinyallerde evren 91.
7. **Kotasyon:** 651 parite-görüntüsünün 3'ünde bid > ask (INJ 04:10; BTC ve ETH 16:10). Bid ve ask ayrı anlarda güncelleniyor.
   - `close`, görüntülerin %29–51'inde [bid, ask] aralığının dışında.
   - Medyan aralık %0,07.
   - B2 temkinli dolum (alışta ask, satışta bid) çapraz kotasyonda tek bir işlemde maliyeti eksik sayabilir. Etkisi küçük.
8. **Likidite kuyruğu:** en ince 4 parite (SUN, GNO, DCR, JASMY) günde ≤ 0,17 milyon USDT işlem görüyor. 10 paritelik sepetlerin kâğıt dolumu bunlarda gerçekçi değil (KARARLAR "kâra yaklaştırıyor mu" sorusu).

**Öneri (ana sohbet; P1 kaydını değiştirmez, sınama eklemez):** 4. maddedeki gün devri sorunu için 28. gün raporuna bir **duyarlılık satırı** eklensin. Kural, sonuçtan önce burada yazılıyor:
- Bir parite o gün için "gün devri yok" sayılır, eğer 00:10 görüntüsündeki `volume`, aynı paritenin bir önceki görüntüsündeki `volume`'dan büyük veya ona eşitse. Yeni gün mumunda hacim sıfırdan başlar; bu tanımda eşik yoktur.
- O gün o parite `hacim_artisi` ve `ters_1g` sıralamalarından çıkarılır.
- Karar yine kayıtlı (filtresiz) tanımla verilir. Filtreli hâl yalnız bilgi amaçlı ayrı bir satırdır.
- Sıklık her 00:10'da sayılıp GUNLUK'a yazılabilir.
