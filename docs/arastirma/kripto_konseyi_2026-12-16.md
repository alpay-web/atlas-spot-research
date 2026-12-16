# Kripto konseyi: hangi ufukta, hangi mekanizmayla? (2026-12-16)

Tür: yapılandırılmış tartışma (beş bakış açısı, üç tur, sonuç). Moderatör: araştırma ajanı. Dil: Türkçe.
Yöntem: proje belgelerinin okunması (CLAUDE.md, `lab/GUNLUK.md` son 4 girdi, `docs/arastirma/` altındaki beş rapor, `lab/DENEMELER.md` başlığı,
`docs/raporlar/Spot kripto analiz yöntemleri.md`), `data/canli/trades.jsonl` üzerinde tek bir betimleyici toplam ve web araması/okuması.
**Kod yazılmadı, hiçbir lab dosyası, varyant ya da `DENEMELER.md` değiştirilmedi.** Aşağıdaki "KT" (konsey testi) taslakları öneridir; lab'a girmeleri için
`DENEMELER.md`'ye yeni varyant olarak yazılmaları ve deneme sayısına (N) eklenmeleri gerekir (kural 4).

Sahip ilkesi geçerli: **bilgi fikir kaynağıdır, karar canlı veride verilir.** Bu belgedeki hiçbir eşik geçmiş veriye göre seçilmedi (kural 2);
hepsi yuvarlak, standart ya da TradingView'ın standart zaman dilimi.

Üyeler: **PY** piyasa yapısı ve akış, **TD** tokenomik ve döngü, **SK** sistematik/kantitatif tüccar, **ŞP** şüpheci, **PP** perakende pratisyen.

Kanıt etiketleri: **[güçlü]** hakemli/birden çok bağımsız çalışma aynı yönde; **[orta]** tek hakemli çalışma ya da büyük örneklemli uygulayıcı
verisi; **[zayıf]** ön baskı, anekdot, istatistik testi olmayan grafik; **[ters]** literatür etkisizlik ya da tersini gösteriyor;
**[doğrulanmadı]** birincil kaynaktan bu oturumda okunamadı ya da çelişkili.

---

## 0. Kısa özet (konseyin hükmü)

1. **Dakika ölçeği kapandı.** Canlı verimizde ölçülen bütün kısa vadeli öngörücü etkiler maliyetin 1/2 ile 1/20'si kadar. TradingView fiyatı
   30-120 sn bayat. Ağ 3 günde iki kez saatlerce (81 saat, 23 saat) kesildi. Beş üyenin beşi de dakika-saat ölçeğinde **giriş** sinyali
   aramayı bırakmaktan yana. Saat ölçeği yalnız **veto** için kalabilir.
2. **Çalışılacak ufuk: gün-hafta.** Kararlar günde bir verilir, tutma süresi 3-14 gün olur. Mekanizma olarak yavaş zaman serisi trendi
   (mutlak momentum) ve "ayı piyasasında nakit" seçilir. Bu, literatürde maliyet sonrası en iyi hayatta kalan ailedir. Arz takvimi ve borsa
   olayları (kilit açılışı, izleme etiketi, yeni listeleme) **dışlama vetosu** olarak eklenir.
3. **Çözülemeyen üç anlaşmazlık** var: (a) trend kanıtı yayın yanlılığından sonra ayakta mı; (b) kaskad sonrası dip alımı mı, kaskadda nakit mi;
   (c) altcoin gerekli mi, yoksa BTC/ETH yeterli mi. Her biri için ucuz, eşli rastgele kontrollü bir canlı test taslağı §5.2'de.
4. **"Çok yüksek getiri" hedefine dürüst cevap:** Perakende, spot, yalnız long ve %0,2+ maliyetle sistematik olarak "çok yüksek" getiri
   sağlayan, düzeltmelerden sağ çıkmış bir yöntem bilinmiyor. Gerçekçi başarı tanımı §5.4'te: önce maliyete yenilmemek, sonra rastgele
   kontrolü ve al-tut sepetini **düşüş derinliğinde** yenmek, en son da bunu birden çok dönemde tekrar etmek.

---

## 1. Ortak zemin: konseye sunulan canlı bulgular

Bu tablo, tartışmanın her turunda başvurulan ortak gerçeklerdir. Kaynaklar proje belgeleri ve canlı kayıtlardır.

| # | Bulgu | Kaynak |
|---|---|---|
| C1 | 367 kapanmış işlem: 73 kazanan, toplam **-88,21 USDT**, ortalama %-0,48. Boşluksuz 218 işlemde 16 kazanan, -54,11 USDT. | GUNLUK 2026-12-16 |
| C2 | Bu 367 işlemin dökümü (her işlem 50 USDT): dolum fiyatları arasındaki hareket **-51,63 USDT** (bayat ve temkinli dolum, spread ve piyasa düşüşü dahil). Komisyon yaklaşık **-36,7 USDT**. Yani zararın ~%42'si yalnız komisyon. Medyan tutma süresi **30 dk**. | `data/canli/trades.jsonl`, bu belge için tek toplam |
| C3 | Rastgele kontrol V08: 30 boşluksuz işlem, **0 kazanan**, ortalama %-0,25 (≈ maliyet). Bilgiye dayalı girişlerin çoğu rastgeleden **kötü**: V15/V16 %-0,78, V05/V11 %-0,45. | GUNLUK 2026-12-15/16 |
| C4 | Öngörücü etkiler küçük. BTC öncülüğü 1 dk'da ~%0,05. Kesitsel 5 dk geri dönüş ±%0,07-0,09. Göstergeler %0,11'den küçük. Gidiş-dönüş maliyeti ≈ %0,27 (%0,2 komisyon + spread). | `canli_mikro_yapi.md` §0, §5 |
| C5 | Veri bayat. TV close, 10 sn'lik görüntülerin yalnız %17'sinde değişiyor. Alt'larda değişim ~60 sn'de bir, BTC/ETH'de 30 sn'de bir. Bid/ask medyan 100 sn bayat. | `canli_mikro_yapi.md` §2a |
| C6 | Altyapı kırılgan. 12-12 → 12-15 arasında 81 saat, 12-15 → 12-16 arasında ~23,2 saat ağ/DNS kesintisi oldu. BtcTurk ve binance.tr "connection reset" verdi, api.binance.me erişilebilir. Hipotez: bir içerik filtresi. | GUNLUK 12-12, 12-15, 12-16 |
| C7 | En büyük iki sonuç, boşluk sırasında açık kalan (çıkış kuralı çalışamayan) pozisyonlardan geldi: KAIA +9,27 USDT, NEAR -4,71 USDT. Kaçan fırsat analizinde de kâr "uzun tutulan" pozisyonlardan geldi. Ama rastgele kontroller de kârdaydı (piyasa sürüklenmesi). | GUNLUK 12-16; `firsat_analizi` madde 5-6 |
| C8 | Fırsatlar çoğunlukla **ortak piyasa dönüşleriydi** (20:25-20:30'da 6 parite birlikte). Parite özgü değildi. | `firsat_analizi` §örnekler |
| C9 | Rejim: canlı oturumların üçünde dördünde BTC düştü (düşük oynaklık, düşüş eğilimi). Dışarıda BTC, Ekim 2025 zirvesinden ~%62-68 aşağıda ve "tarihin en uzun ayı piyasası"nda (bkz. P-kaynaklar). | `canli_mikro_yapi.md` §2d; [Crypto Briefing, 2026-12-08](https://cryptobriefing.com/bitcoin-longest-bear-market-history/) |

---

## 2. Tur 1: tezler

Her üye en güçlü iki tezini, kaynak ve kanıt etiketiyle birlikte, projenin canlı bulgularına bağlayarak sundu.

### 2.1 Piyasa yapısı ve akış uzmanı (PY)

**Tez PY-1: Kripto fiyatı kaldıraç döngüsüyle hareket ediyor. Kaskadın kendisi tahmin edilemez, ama kaskad sonrası aşırı tepki spot alıcı için
fırsat, kaskad sırasında nakit kalmak ise zorunlu.**
- 10-11 Ekim 2025'te 19 milyar doların üzerinde kaldıraçlı pozisyon zorla kapatıldı. 1,6 milyonu aşkın trader tasfiye edildi. BTC %14,5 düştü,
  SOL kısa süre için değerinin %40'ından fazlasını kaybetti. Zaman çizelgesinde **60 saniyede 3,21 milyar dolar** tasfiye var
  ([CoinGecko](https://www.coingecko.com/learn/october-10-crypto-crash-explained)). **[güçlü]** (olayın kendisi, büyüklüğü)
- Daha önceki not: kaskadlarda zorunlu satışın %87,8'i ilk 30 dakikada gerçekleşiyor (önceki rapor, `alternatif_veri.md` §9.2). **[orta]**
- "Kaskad sonrası tepki alımı kârlı" iddiası ise **[zayıf]**. Elimde maliyet sonrası, ileriye dönük, hakemli bir test yok. Mekanizma: zorunlu
  satıcı fiyata bakmaz, fiyatı adil değerin altına iter.
- Projeye bağlantı: C8. Bizim de gördüğümüz fırsatlar piyasa çapında dönüşlerdi. K1 genişlik kaskad vetosu (`alternatif_veri.md` §9.2)
  yeni host istemiyor.

**Tez PY-2: Binance'e özgü olaylar seyrek ama tek yönlü. Bunlar yön sinyali değil, kesin dışlama kuralıdır.**
- İzleme etiketi (Monitoring Tag) alan tokenlar duyurudan **saniyeler içinde düşüyor**, düşüş ilk gün boyunca sürüyor ve **sonraki bir ayda
  toparlanmıyor**. Aynı dakikada öteki büyük borsalarda da düşüş görülüyor
  ([Zhang, Kang & Sun, Research Square ön baskı](https://www.researchsquare.com/article/rs-11588547)). **[orta]** (ön baskı; olay sayısı ve
  büyüklük özetten okunamadı **[doğrulanmadı]**)
- Binance'in 2025'te spot'ta listelediği 92 token, ilk gün kapanışından alınıp Mart 2026'ya kadar tutulsaydı, sepet **yaklaşık %71** kaybetmiş
  olurdu ([AMBCrypto/Messari](https://ambcrypto.com/messari-data-shows-binances-2025-listings-down-71-on-average/)). **[orta]**
  (uygulayıcı verisi, tek yıl, sepet düzeyinde)
- Projeye bağlantı: 93 paritelik evrenimizde yeni listelenmiş ve yüksek oynaklıklı tokenlar var (ör. KITE, SENT; `firsat_analizi`).
  O1 olay vetosunun (`alternatif_veri.md` §9.4) çalışma anında host gerektirmemesi bir avantaj.

### 2.2 Tokenomik ve döngü uzmanı (TD)

**Tez TD-1: Arz takvimi en öngörülebilir satış baskısıdır.**
- Keyrock, 40 tokendaki 16.000'den fazla kilit açılışını inceledi. Açılışların **%90'ı** büyüklüğü ve türü ne olursa olsun negatif fiyat baskısı
  yaratıyor. Etki çoğu zaman **açılıştan 30 gün önce** başlıyor ve fiyat açılıştan sonra **~14 gün içinde** dengeleniyor. Ekip açılışları en sert
  düşüşü (-%25) getiriyor. Ekosistem açılışları ise ortalama **+%1,18** ile tek pozitif kategori
  ([Keyrock](https://keyrock.com/from-locked-to-liquidity-what-16000-token-unlocks-teach-us/)). **[orta]** (uygulayıcı; örneklem büyük ama
  40 token; kontrol grubu ve istatistik testi sayfada yok)
- Projeye bağlantı: Lab'ın momentum girişleri, arz baskısı altındaki bir tokenın kısa sıçramasına binebilir. O1 vetosu bunu doğrudan keser.

**Tez TD-2: Döngü ve hakimiyet rejimi, altcoin evrenini seçmekten daha önemli. Şu anki rejim "BTC hakimiyeti + ayı".**
- Galaxy'ye göre 4 yıllık döngü sürüyor ama genliği küçülüyor. Geçmiş düşüşler -%85, -%84 ve -%77. Her zirveden **12-13 ay** sonra dip gelmiş.
  Ekim 2025 zirvesine göre "ayı dibi penceresi kabaca 2026 sonunda açılıyor". Temel senaryo 40-46 bin dolar
  ([Galaxy Research, 2026-06-12](https://www.galaxy.com/insights/research/bitcoin-four-year-cycle-where-is-the-bottom)). **[zayıf]**
  (n = 3-4 döngü; yazar BTC sahibi olduğunu ve bunun tahmin olmadığını belirtiyor)
- 8 Aralık 2026 itibarıyla gün içi dipler 40.800-41.310 dolar ([Crypto Briefing](https://cryptobriefing.com/bitcoin-longest-bear-market-history/)).
  Bu, Galaxy'nin temel senaryo aralığında. **[doğrulanmadı]** (anlık fiyat; bugünkü değer canlı TV akışından okunmalı)
- Altcoin rotasyonu zayıfladı. CryptoQuant'tan Ki Young Ju, BTC'den altcoinlere rotasyonun "temelde ortadan kalktığını" söylüyor. Piyasa değeri
  1 milyar doları aşan altcoin sayısı 2021'de ~106 iken Haziran 2026'da ~50. İlk 10 altcoin, BTC ve stablecoin dışı piyasanın ~%80,5'i
  ([Cointelegraph, 2026-06-20](https://cointelegraph.com/news/bitcoin-rotations-into-altcoins-collapses-have-altseasons-disappeared)). **[orta]**
- Projeye bağlantı: C9. Canlı oturumlarda alt medyanı BTC'den kötüydü (oturum 4: 9 yükselen, 75 düşen).

### 2.3 Sistematik/kantitatif tüccar (SK)

**Tez SK-1: Maliyet sonrası hayatta kalan tek aile, yavaş trend ve zaman serisi momentumu. Avantajın çoğu da düşüşten kaçınmaktan geliyor.**
- Han, Kang ve Ryu'nun uzun-yalnız zamanlama kuralı 28 günlük geriye bakış ve 5 günlük tutmayla çalışıyor. %0,15 maliyet sonrası **Sharpe 1,51**,
  piyasa **0,85**. Yazarlar "ayı piyasasında zaman serisi momentumu neredeyse yok" diyor ve %0,15'i gerçek maliyetin alt sınırı sayıyor
  ([Han vd.](https://acfr.aut.ac.nz/__data/assets/pdf_file/0009/918729/Time_Series_and_Cross_Sectional_Momentum_in_the_Cryptocurrency_Market_with_IA.pdf);
  önceki rapor). **[orta-güçlü]**
- Liu ve Tsyvinski: kripto getirileri "güçlü bir zaman serisi momentum etkisi" ve yatırımcı ilgisi vekilleriyle öngörülebiliyor
  ([NBER w24877](https://nber.org/papers/w24877)). **[güçlü]** (hakemli; ufuk sayfada okunamadı, önceki notlara göre günlük-haftalık
  **[doğrulanmadı]**)
- 14.919 kuralı veri madenciliği düzeltmesiyle sınayan günlük çalışmada BTC için başabaş maliyeti ~%0,57-0,66 (önceki rapor, Hudson & Urquhart).
  Bu, bizim %0,27'mizin 2 katından fazla. **[orta]**
- Projeye bağlantı: C2 ve C4. 30 dk medyan tutmada maliyet her şeyi yiyor. Günlük ufukta tipik hareket maliyetin katlarıdır (bkz. §3.3'teki itiraz).

**Tez SK-2: Boyut ve devir, sinyal kadar önemli. Oynaklık hedefleme ve histerezis, beklenen getiriyi değil düşüş derinliğini iyileştiriyor.**
- Oynaklığa ölçeklenmiş boyutlandırma, TSMOM-1M'nin düşüşünü -%34,8'den -%16,1'e indiriyor. Aynı çalışmada Sharpe, maliyet 0'dan %0,12'ye
  çıkınca 2,87'den 1,62'ye düşüyor (önceki rapor, arXiv 2602.11708; perpetual verisi, hayatta kalma yanlılığı ele alınmamış). **[zayıf-orta]**
- Projeye bağlantı: C2'deki 36,7 USDT komisyon. Devri yarıya indirmek, hiçbir sinyal bulmadan zararı ~18 USDT azaltırdı. **[hesap]**

### 2.4 Şüpheci (ŞP)

**Tez ŞP-1: Bizim verimiz zaten konuştu. Bilgi tabanlı girişler rastgeleyi geçemiyor.**
- C1, C3, C4. 367 işlemde ortalama %-0,48. Rastgele kontrol maliyet kadar kaybediyor. "Akıllı" girişlerin çoğu rastgeleden kötü. 42 dilimlik
  gösterge taramasında %5 düzeyinde ~2 sahte anlamlı sonuç bekleniyordu (`canli_mikro_yapi.md` §2e). **[güçlü]** (kendi verimiz; ama kısa ve tek rejim)
- Perakende kısa vadeli işlemin genel kanıtı ağır. Brezilya'da kısa vadeli işlem yapan 1.551 bireyden yalnız **%1,1**'i bir yılda asgari ücretten
  fazla net kazandı ([ZME Science, Chague vd. özetine dayanarak](https://zmescience.com/science/news-science/day-traders-earn-less-minimum-wage-052352)).
  **[orta]** (hisse vadelisi, kripto değil; ikincil kaynak)

**Tez ŞP-2: Literatürdeki "kâr eden" kriptoya özgü bulgular, düzeltmeden sonra eriyor. Yayın yanlılığı kural; istisna değil.**
- Önceki raporun en güçlü dayanağı olan CTREND faktörü (haftalık, top-100'de anlamlı) 2026'da yeniden incelendi. Gelecek bilgisinin
  kullanımı düzeltilince Sharpe 2,08'den 1,48'e düşüyor. **Kapsamlı düzeltmede haftalık ortalama %0,05, Sharpe 0,01 ve alfa "artık anlamlı değil".**
  Momentum ile kıyaslandığında üstünlüğü de kayboluyor ([Pang & Wang, arXiv 2611.01951](https://arxiv.org/pdf/2611.01951)). **[ters]**
  (CTREND için)
- Hudson & Urquhart'ta kuralların bir kısmı düzeltmeden sağ çıkıyor, ama 2018 örneklem dışı döneminde **her iki BTC serisi de negatif**
  (önceki rapor). **[ters]** (örneklem dışı)
- 4 yıllık döngü: 2009'dan beri yalnız ~4 tekrar var. Bu kadar azla rastlantı ile gerçek desen ayırt edilemez. Yarılanmalar önceden biliniyor,
  fiyatlanmış olmalı. Pencere seçimi çoklu test üretir ([Protos](https://protos.com/basic-statistical-flaws-of-bitcoins-four-year-price-cycle)).
  **[ters]** (bir işlem kuralı olarak döngü için)
- MinBTL: gerçek Sharpe 1 ise %95 güven için ~2,7 yıllık günlük getiri gerekiyor (önceki rapor). Bu lab'ın zaman ölçeğinin çok ötesinde.

### 2.5 Perakende pratisyen (PP, Türkiye, küçük hesap)

**Tez PP-1: Türkiye'den çalışan küçük bir hesap için gerçek kısıt altyapı. Saatlik izleme gerektiren hiçbir şey güvenilir biçimde uygulanamaz.**
- C6: üç günde 104 saatten fazla veri yok. Kesinti sırasında açık pozisyonun stopu çalışmadı (NEAR -%9,41, C7).
  Gerçek parada bu kontrolsüz risk demek. **[güçlü]** (kendi kayıtlarımız)
- Günde bir kez bakılan bir sistem, 23 saatlik bir kesintiyi bir "geç karar" olarak atlatır. Dakikalık bir sistem ise aynı kesintide kör kalır.

**Tez PP-2: Maliyet, vergi ve zaman, getiriyi sessizce yer. En ucuz iyileştirme, daha az işlemdir.**
- Komisyon: BNB'siz gidiş-dönüş %0,20, BNB ile %0,15. VIP seviyeleri küçük hesap için erişilemez (önceki rapor, Binance ücret tablosu).
  50 USDT'lik bir işlemde gidiş-dönüş maliyeti spread dahil ~0,135 USDT. 367 işlemde ~49 USDT eder. **[hesap]**
- Vergi: Mart 2026'da TBMM Plan ve Bütçe Komisyonu'nda kabul edilen teklif, kripto satış/transfer tutarı üzerinden bir **işlem vergisi** ve
  SPK'ya tabi platformlarda kazançtan **%10 tevkifat** öngörüyor. İşlem vergisi oranı kaynaklar arasında çelişkili: bir kaynak "on binde 3"
  ([Para Dergi](https://www.paradergi.com.tr/finans/2026/03/16/kripto-varliklara-islem-vergisi)), öteki "binde 3" diyor
  ([Karar](https://www.karar.com/ekonomi-haberleri/meclisten-kripto-duzenlemesi-yeni-vergi-sistemi-basliyor-2037715)).
  **[doğrulanmadı]**: oran, Genel Kurul'dan geçip geçmediği, yürürlük tarihi ve yurt dışı platformlardaki işlemlere nasıl uygulanacağı.
  Binde 3 doğruysa her satış maliyete ~%0,3 ekler ve gidiş-dönüş maliyeti iki katına çıkar. Bu, dakika ölçeğini tümüyle öldürür.
- Asgari emir tutarı parite başına `NOTIONAL` filtresiyle belirleniyor; belgelerdeki örnek 10 ([Binance API filtreleri](https://developers.binance.com/docs/binance-spot-api-docs/filters)).
  50 USDT'lik dilim bunun üstünde. Ama 5 pariteye bölünmüş 100 USDT'lik bir hesap bazı paritelerde sınıra takılabilir. **[doğrulanmadı]** (parite parite değer)
- Psikoloji ve zaman: 15 açık pozisyonu, 93 pariteyi ve saatlik nöbetleri izlemek, bir çalışan için sürdürülebilir değil. Haftalık ritim sürdürülebilir.
  **[zayıf]** (deneyim, ölçüm değil)

---

## 3. Tur 2: itirazlar

Her üye, en az iki başka üyenin tezine somut itiraz etti.

### 3.1 Şüpheci → PY-1, TD-1, SK-1

- **PY-1'e (kaskad sonrası alım):** "Kaskadın dibini 30-120 sn bayat fiyatla mı yakalayacaksın? C5'e göre bid/ask 100 sn bayat. 10 Ekim'deki
  60 saniyelik 3,21 milyar dolarlık dalgada TV görüntüsü dibi göstermez. Kağıt üzerinde göreceğin 'dip dolumu' ölçüm hatasıdır.
  `canli_mikro_yapi.md` §2b'deki uyarının aynısı. Ayrıca örnek yok: 133 dakikada |BTC 60 sn| ≥ %0,3 olan **sıfır** olay var."
- **TD-1'e (kilit açılışları):** "Keyrock'un %90'ı kontrol grubuna göre mi? 2022-2025 genel olarak altcoinlerin düştüğü bir dönem. Açılışı
  olmayan tokenlar da düştüyse %90 bilgi taşımaz. Sayfada eşleşmiş kontrol yok. Ayrıca bilinen bir takvim etkisinin arbitrajla kapanması gerekir.
  Kapanmamışsa açığa satış maliyeti yüzünden kapanmıyordur, ki spot alıcı olarak biz o tarafta değiliz."
- **SK-1'e (yavaş trend):** "Dayanağın Han vd. ve CTREND'di. CTREND düzeltmede çöktü (Pang & Wang). Han vd. aynı dönemin, aynı yayın
  ortamının ürünü. 'Ayı piyasasında TSMOM yok' cümlesi de şunu söylüyor: şu anki rejimde stratejin ya nakitte oturacak ya da yanlış
  sinyallerle zarar edecek. Bu ölçülemez bir şey değil mi? Haftalık ufukta 3 ayda bağımsız gözlem sayın ~12 hafta. Hiçbir şey kanıtlanmaz."

### 3.2 Kantitatif tüccar → ŞP-1, TD-2, PY-2

- **ŞP-1'e:** "Kendi verimiz yalnız **30 dk medyan tutma** ve %0,27 maliyetli işlemler hakkında konuşuyor. Bu, 'perakende için avantaj yok'
  demek değil, 'bu ufukta avantaj yok' demek. Literatürün de söylediği bu. C7'de uzun tutulanlar kazandı. Bunun piyasa sürüklenmesi olduğunu
  kabul ediyorum, ama ufuk sorusunu bizim verimiz henüz hiç sınamadı."
- **TD-2'ye (döngü):** "Döngüyü kural olarak kodlarsan n = 4'e parametre uydurursun. Trend filtresi aynı işi döngüye inanmadan yapar: fiyat
  30 günde düşüyorsa nakit, yükseliyorsa içeride. Dip 'geç 2026'da' gelirse filtre onu birkaç hafta gecikmeyle yakalar. Gelmezse nakitte
  beklersin. Galaxy'nin tarihine bahse girmeye gerek yok."
- **PY-2'ye (listeleme):** "%71'lik sepet kaybı listeleme etkisi mi, yoksa 2025-2026 ayı piyasası mı? Aynı dönemde BTC de ~%60 düştü
  (C9). BTC'ye göre fark verilmemiş. Veto olarak ucuz, ona itirazım yok. Ama 'tek yönlü' demek için piyasaya göre artık getiri gerekir."

### 3.3 Piyasa yapısı uzmanı → SK-1, ŞP-2, PP-1

- **SK-1'e:** "Günlük-haftalık trend, kriptoda en büyük hareketlerin olduğu anları (kaskadlar, kısa sıkışmalar) kaçırır ve en kötü yerde,
  gecikmeyle çıkar. 10 Ekim'de 30 günlük trend büyük olasılıkla 'içeride' diyordu **[doğrulanmadı]**: BTC 122 binden 104 bine bir gecede indi, SOL kısa süre için %40'tan fazla düştü.
  Günde bir bakan sistem bunu tümüyle yer. Kaminski-Lo'ya göre stop'lar yalnız momentum rejiminde değer katıyor. O zaman en azından kaskad
  için bir saatlik kesici gerekir."
- **ŞP-2'ye:** "Akış, yayın yanlılığına tabi bir 'faktör' değil, bir mekanizma. Zorunlu satış fiziksel. CTREND'in çöküşü 28 göstergeli bir
  elastic-net'in çöküşü. Basit ve mekanik bir 'kaskadda alma' vetosu bundan etkilenmez."
- **PP-1'e:** "Altyapı kısıtı gerçek. Ama bu, saatlik vetoyu da bırak demek değil. Veto başarısız olursa (ağ yoksa) varsayılan durum
  'giriş yok' olur. Bu da güvenli taraf."

### 3.4 Tokenomik uzmanı → ŞP-2, SK-1

- **ŞP-2'ye (döngü):** "n = 4 doğru. Ama döngü bir tahmin kuralı değil, bir **risk bütçesi** bilgisi. -%60'ın üstündeki her önceki düşüşten
  sonra 12-24 ayda yeni zirve geldi **[doğrulanmadı; n = 3]**. Bunu koda yazmayı kimse önermiyor. Ama 'bu ayı piyasasında nakitte çürüyoruz' kaygısına karşı, bu bilgi
  sabır gerekçesidir."
- **SK-1'e:** "Eşit ağırlıklı bir alt evreninde trend sinyali, arz enflasyonunu fark etmez. Yıllık %20-50 arz genişleyen bir token, fiyatı yatay
  görünürken piyasa değerini sürekli yeni alıcıya satıyordur **[doğrulanmadı; oranlar örnek]**. 30 günlük getiri bunu yakalar ama geç yakalar.
  Kilit takvimi önceden bilinir; trend filtresine eklenmesi gerekir."

### 3.5 Perakende pratisyen → SK-2, PY-1, TD-1

- **SK-2'ye (oynaklık hedefleme):** "50 USDT'lik pozisyonu oynaklığa göre 12 USDT'ye indirirsen bazı paritelerde asgari emir tutarının altına
  düşersin. Küçük hesapta boyut ayarı kaba olmak zorunda: ya tam dilim, ya yarım dilim, ya hiç."
- **PY-1'e:** "Kaskad gecesi saat 23:00'te (TR) ekran başında olmam gerekiyor. Ağ o sırada kesik olabilir (C6). Kurallı olsa bile otomasyon
  olmadan uygulanmaz. Otomasyon ise gerçek emir demek; bu proje kapsamında yok (kural 1)."
- **TD-1'e:** "Kilit takvimini kim güncelleyecek? Tokenomist'i haftada bir elle okumak 93 parite için yarım saat iş. Değerli, ama
  bir disiplin gerektiriyor. Kaçırılan bir hafta vetoyu sessizce boşa çıkarır. Dosyada 'son güncelleme' tarihi zorunlu olmalı."

---

## 4. Tur 3: savunma, uzlaşma ve ayrışma haritası

### 4.1 Savunmalar (kısa)

- **SK (Şüpheciye):** "CTREND itirazını kabul ediyorum. Bu yüzden önerim CTREND değil, en basit kural: mutlak 30 günlük getiri > 0 ise
  içeride, değilse nakit. Parametre ailesi geniş ve 'herhangi bir makul pencere' çalışıyorsa sonuç parametreye duyarlı değildir.
  'Kanıtlanamaz' itirazına cevabım şu: amaç 3 ayda kanıt değil, rastgele kontrole göre **eşli fark** ölçmek. 93 paritede günlük kesitsel
  gözlem, haftalık zaman serisinden çok daha hızlı birikir. Ama bunlar bağımlıdır, bu da kabul."
- **PY (SK'ye ve PP'ye):** "Kaskad dip alımını gerçek emir olmadan, bayat veriyle sınamanın dürüst yolu şu: tetikten **60 dk sonra** alım yapmak.
  O zaman 30-120 sn'lik bayatlık sonucu değiştirmez. Dibi yakalama iddiasından vazgeçiyorum, 'aşırı tepkinin sonraki 24 saatte kısmen
  dönmesi' iddiasında kalıyorum."
- **TD (Şüpheciye):** "Keyrock'ta kontrol grubu yok, kabul. Bu yüzden önerim vetoyu kullanmadan önce **gölge olay çalışması**: açılışı olan
  pariteleri, aynı pencerede açılışı olmayan rastgele paritelerle karşılaştırmak. İşlem yok, maliyet yok, N'e etkisi minimal."
- **ŞP (herkese):** "Şunu kabul ediyorum: bizim verimiz yalnız dakika-saat ufku hakkında hüküm veriyor. Gün-hafta ufku hakkında
  hükmü canlı veri verecek, ben değil. Ama başarı tanımını şimdi yazalım ki sonra kaydırılmasın."
- **PP (herkese):** "Hangi mekanizma seçilirse seçilsin, günde bir karar ve kesinti sırasında 'varsayılan nakit' kuralı olmadan gerçek paraya
  geçiş konuşulmasın."

### 4.2 Harita

| Konu | PY | TD | SK | ŞP | PP | Durum |
|---|---|---|---|---|---|---|
| Dakika-saat ölçeğinde giriş sinyali aramak | Hayır | Hayır | Hayır | Hayır | Hayır | **Uzlaşma** |
| Gün-hafta ufku, düşük devir | Evet (kesiciyle) | Evet | Evet | Sınanmalı | Evet | **Uzlaşma** (ŞP: hüküm canlıda) |
| Ayı rejiminde nakit varsayılan | Evet | Evet | Evet | Evet | Evet | **Uzlaşma** |
| Olay vetoları (kilit açılışı, izleme etiketi, yeni listeleme) | Evet | Evet | Nötr | Önce gölge çalışma | Evet (bakım şartıyla) | **Uzlaşma** (gölge çalışmayla) |
| Kaskad: dip alımı mı, nakit mi | Dip alımı (60 dk sonra) | Nötr | Nakit (trend zaten çıkar) | Nakit | Nakit | **Ayrışma** → KT3 |
| Trend kanıtı yayın yanlılığından sağ çıktı mı | Nötr | Evet | Basit kuralda evet | Hayır | Nötr | **Ayrışma** → KT1 |
| Altcoin evreni gerekli mi | Evet | Hayır, BTC/ETH ağırlıklı | Kesitsel çeşitlilik ister | Bilinmez | Az parite | **Ayrışma** → KT1b |
| 4 yıllık döngüyü kural olarak kodlamak | Hayır | Bilgi olarak, kural olarak değil | Hayır | Hayır | Hayır | **Uzlaşma** (kodlanmaz) |
| Seans (Asya/ABD) etkisi | Zayıf | — | Zayıf | Kanıt yok | İlgili | Düşük öncelik → KT4 |

Seans etkisi üzerine not: Bulunan tek kaynak, ABD ve Avrupa seanslarının Asya'dan daha iyi olduğunu gösteren, **istatistik testi olmayan**
bir 2021 blog grafiği ([bobekryant](https://bobekryant.github.io/time-of-day.html)). **[zayıf]**. Mevcut F1 vetosundaki "UTC 00-06 Asya gecesi"
kuralı da bu yüzden sınanmamış bir varsayım.

---

## 5. Sonuç

### 5.1 (a) Konseyin uzlaştığı 5 nokta

1. **Dakika-saat ufkunda giriş sinyali aramak bu veri kaynağıyla sona ermeli.** Ölçülen etkiler (%0,01-0,10) maliyetin (%0,27) çok altında.
   Veri 30-120 sn bayat. Zararın ~%42'si yalnız komisyon (C2). Bu ufukta yeni giriş varyantı eklemek, deneme sayısını (N) şişirip
   Deflated Sharpe'ı herkes için kötüleştirir.
2. **Zarar edilmeyecek ilk yer, işlem sayısıdır.** Önerilen her yeni mekanizma devri bugünün en az onda birine indirmeli. Medyan tutma 30 dk'dan
   en az 3 güne çıkmalı.
3. **Ayı/zayıf rejimde varsayılan durum nakit (USDT).** Bunu söyleyen tek kural da en basit olanı: mutlak trend. Döngü inancı kodlanmaz.
   Trend filtresi döngü dönerse onu gecikmeyle yakalar.
4. **Fiyat dışı bilginin en iyi kullanımı veto ve dışlamadır, yön değil.** Kilit açılışı, izleme etiketi/delist, yeni listeleme ve piyasa genişliği
   kaskadı bu sınıfta. Hepsi önce gölgede, kontrol grubuyla ölçülür.
5. **Altyapı kuralı:** Veri gelmiyorsa yeni giriş yoktur ve günlük karar bir sonraki taze veriye ertelenir. Kesinti, stratejinin değil ölçümün
   sorunu olarak raporlanır. Kesintide açık kalan pozisyonların sonucu (C7 gibi) strateji kanıtı sayılmaz.

### 5.2 (b) Çözülemeyen anlaşmazlıklar ve canlı ayırt edici testler (yeni varyant taslakları)

Ortak koşullar (bütün KT taslakları):
- 50 USDT dilim, temkinli dolum (B2/B3), komisyon her yönde %0,1.
- **Backtest yok.** Göstergeler, TradingView'ın kendi hesapladığı alanlardan okunur (geçmiş mumla ısıtma kararı, GUNLUK 12-12 09:00).
- Parametreler yuvarlak ve standarttır: 30 gün ≈ TV "1 ay" performansı, 7 gün = 1 hafta, 60 dk, 24 saat, %50 = çoğunluk.
- Her taslağın **eşli rastgele kontrolü** var: aynı anda, aynı sayıda, aynı çıkış takvimiyle rastgele seçilmiş pariteler.
- **Veri tazelik kuralı:** Karar anında son 10 dk'da görüntü yoksa karar ertelenir, ertelenen karar loglanır.
- Kayıt: her biri `DENEMELER.md`'ye eklenme tarihiyle yazılır ve N'e eklenir. Yaklaşık +8 deneme (KT1, KT1-R, KT1b, KT2 gölge, KT3, KT3-R,
  KT5 ×1 merdiven). KT4 isteğe bağlıdır.
- **TV alan adları** (`Perf.1M`, `Perf.W`, günlük SMA vb.) canlıda bir kez sorgulanıp doğrulanmalı. Bu belgede **[doğrulanmadı]**.

| Kod | Ayırt ettiği anlaşmazlık | Kural taslağı | Kontrol (eşli) | Karar ölçütü (önceden ilan) | Beklenen süre |
|---|---|---|---|---|---|
| **KT1** Yavaş mutlak trend | SK ↔ ŞP: trend yayın yanlılığından sağ çıktı mı? | Her gün 00:10 UTC'de tek karar. Aday: 30 günlük getirisi > 0 olan pariteler. Bunlardan 30 günlük getiriye göre ilk 5'i eşit ağırlıkla tut. **Piyasa kapısı:** BTC'nin 30 günlük getirisi ≤ 0 ise yeni giriş yok. En az 7 gün tut. 7. günden sonra her gün: aday kalıp ilk 10 içindeyse kal, değilse çık (histerezis). Gün içi stop yok, yalnız günlük bakışta -%20 felaket çıkışı. | **KT1-R:** aynı gün, aynı sayıda (piyasa kapısı açıkken) rastgele parite, aynı tutma/çıkış takvimi. **Pasif kıyas:** 93 paritenin eşit ağırlıklı al-tut sepeti (gölge, işlem yok) ve nakit (0). | Önceden: (1) KT1 − KT1-R haftalık eşli farkın ortalaması > 0; (2) en büyük düşüş ≤ al-tut sepetinin yarısı; (3) DENEMELER kabul ölçütü (3 dönem, DSR > 0,95). (1)'in %90 GA'sı tümüyle < 0 ise "trend bu evrende yok" hükmü. | Piyasa kapısı ayı rejiminde kapalı kalabilir. O süre "nakitte doğru durdu mu" (al-tut sepetine göre) ölçülür. Asıl hüküm 6-12 ay. |
| **KT1b** Yalnız BTC/ETH trendi | TD ↔ SK/PY: altcoin evreni gerekli mi? | KT1'in aynısı, evren yalnız BTC ve ETH (her biri 50 USDT). | KT1 (alt dahil) ve BTC/ETH al-tut | KT1 − KT1b eşli farkı. Fark ≤ 0 ise "alt evreni yalnız maliyet ve risk ekliyor". | KT1 ile aynı |
| **KT2** Arz/olay gölge çalışması (işlem yok) | TD/PY ↔ ŞP: kilit açılışı ve izleme etiketi, piyasaya göre artık getiri üretiyor mu? | Haftalık güncellenen olay dosyası: dolaşımdaki arzın ≥ %1'i büyüklüğünde kilit açılışları, izleme etiketi/delist uyarıları, son 90 gündeki yeni listelemeler. Olay, **gerçekleşmeden en az 7 gün önce** zaman damgasıyla kaydedilir (sızıntı önlemi). Her olay için paritenin, 93 paritelik eşit ağırlıklı sepete göre getirisi T-7 gün → T+14 gün penceresinde kaydedilir. | Her olay için aynı pencerede olaysız 3 rastgele parite | Önceden ilan edilen yön: negatif artık getiri. ≥ 20 olaydan sonra ortalama artık getirinin %90 GA'sı < 0 ise O1 vetosu lab'a varyant olarak girer. Değilse girmez. | 2-4 ay (top-100'de ayda birkaç olay **[doğrulanmadı]**) |
| **KT3** Kaskad: dip alımı mı, nakit mi | PY ↔ ŞP/SK/PP | Tetik K1: lab evreninde `change|5 ≤ -%1` olan parite oranı ≥ %50 **ya da** BTC `change|15 ≤ -%2`. Tetikten **60 dk sonra** BTC, ETH ve lab evrenindeki 3 büyük likit parite (önceden sabit liste) alınır, **24 saat** tutulur. Gün içi stop yok. | **KT3-R:** aynı sepet, aynı haftada rastgele seçilmiş 3 tetiksiz anda alınıp 24 saat tutulur. **Gölge:** tetik anından 60 dk ve 24 saat sonra 93 paritenin ortalama getirisi (K1 vetosunun kaçırdığı/kurtardığı). | KT3 − KT3-R eşli farkı > 0 → PY haklı (aşırı tepki dönüyor). < 0 → nakit haklı. Ayrıca gölge: tetikten sonraki 60 dk getirisi < 0 ise K1 vetosu değer taşıyor. | Nadir olay. ≥ 10 tetik için muhtemelen aylar. Tetik sayısı az kalırsa "test edilemedi" diye raporlanır. |
| **KT4** Seans (isteğe bağlı, düşük öncelik) | PP/PY ↔ ŞP: Asya gecesi vetosu ve ABD seansı iddiası | Her gün iki rastgele giriş: biri 01:00-07:00 UTC, biri 14:00-20:00 UTC aralığında. Rastgele parite, **8 saat** sabit tutma. | İki kol birbirinin kontrolü (aynı gün, aynı çıkış) | Asya − ABD eşli farkı. F1'deki "UTC 00-06" vetosunun dayanağı sınanmış olur. | 2-3 ay |
| **KT5** Ufuk merdiveni (ölçüm aracı) | ŞP ↔ SK: maliyet/hareket oranı ufukla gerçekten düzeliyor mu? | Aynı rastgele girişler (günde 4, rastgele parite ve zaman). Her giriş için dört gölge çıkış: **1 saat, 4 saat, 24 saat, 7 gün** sabit tutma. Stop yok. | Kendi içinde eşli (aynı giriş, dört çıkış) | Her ufuk için: \|brüt hareket\| medyanının maliyete (%0,27) oranı ve net ortalama. Sinyal aramaz, yalnız "hangi ufukta maliyet gürültü içinde kaybolur"u ölçer. `canli_mikro_yapi.md` H6 ve `firsat_analizi` H3 ile birleştirilmesi önerilir. | 2-4 hafta (7 günlük kol için daha uzun) |

Notlar:
- KT1'in piyasa kapısı, şu anki rejimde (C9) muhtemelen kapalı başlar. Bu bir **kusur değil**, sınanan hipotezin kendisidir: "ayıda nakit" kararı
  pasif sepete göre ne kurtardı? Konsey bunu önceden kabul etti. Kapı haftalarca kapalı kalırsa KT1-R de işlem yapmaz. Bu sürede yalnız
  KT1 nakit ile al-tut sepeti kıyaslanır.
- KT3'teki "3 büyük likit parite" listesi, kayıt anında lab evreninden hacme göre seçilip **dondurulur**. Sonradan değiştirilmez.
- KT2 bir strateji değil, bir ölçümdür. Ancak sonucu bir vetonun lab'a girip girmeyeceğine karar verdiği için deneme sayısına bir kez eklenmesi önerilir.

### 5.3 (c) Hangi zaman ufku?

**Karar: günlük karar, 3-14 gün tutma (gün-hafta).** Saat ölçeği yalnız veto (KT3 gölgesi, K1) ve ölçüm (KT5) için kullanılır.
Dakika ölçeği yalnız veri kalitesi ölçümü içindir; yeni giriş sinyali önerilmez.

Gerekçe:
- **Maliyet/hareket oranı.** 5 dk'da tipik hareket maliyetin yarısından az (%0,115'e karşı %0,27). 1 saatte medyan mutlak hareket ~%0,48
  (`deneysel_yontemler.md` §1, keşif 1). Günlük ve haftalık ufukta literatürdeki başabaş maliyetler %0,57-1,48 düzeyinde (SK-1). Yani maliyet
  orada gürültünün küçük bir kesridir. KT5 bunu bizim evrenimizde, rastgele girişlerle doğrudan ölçecek.
- **Veri bayatlığı.** 30-120 sn'lik gecikme, günlük kararda önemsizdir.
- **Altyapı.** 23-81 saatlik kesintiler günlük sistemde bir iki "ertelenmiş karar" olur. Dakikalık sistemde kontrolsüz risk olur (C6, C7).
- **Kanıt.** Maliyet sonrası hayatta kalan tek aile (trend/TSMOM) bu ufukta. Düzeltmeden sonra bile en basit hâli dışında hiçbir şey güvenilir değil (ŞP-2).
- **Bedel (Şüphecinin şerhi).** Gün-hafta ufkunda istatistiksel hüküm aylar, gerçek güven yıllar sürer (MinBTL). Lab'ın bugünkü
  "birkaç günde sonuç" ritmi bu ufukla uyumsuzdur. Sahip, hızlı geri bildirim beklentisini bu ufka göre ayarlamalıdır.

### 5.4 (d) "Çok yüksek getiri" hedefine konseyin dürüst cevabı

**Kısa cevap:** Konsey, bu veri kaynağı ve kurallarla (spot, yalnız long, perakende maliyeti, bayat veri, gerçek emir yok) "çok yüksek"
getiriyi **sistematik ve tekrarlanabilir** biçimde üretecek, kanıtı düzeltmelerden sağ çıkmış bir mekanizma bilmiyor. Bu hedef için
oy birliği var: hiçbir üye "evet, şu yöntem bunu verir" demedi.

Ayrıntı:
- Kriptoda tarihsel olarak "çok yüksek" getiriler, boğa evrelerinde piyasada bulunmaktan (beta) geldi, bir tüccar becerisinden değil.
  Aynı beta, şimdi zirveden ~%62-68 düşüş demek (C9). Yöntemin yapabileceği şey betayı **seçici** taşımaktır: yükseliş rejiminde içeride,
  düşüşte nakitte olmak. Literatürdeki avantajın çoğu da buradan, yani düşüşten kaçınmaktan geliyor (SK-1).
- En iyi yayımlanmış uzun-yalnız trend sonucu, maliyet sonrası Sharpe ~1,5 civarında ve örneklem içinde (Han vd.). Düzeltmeye dayanmayan
  daha parlak sonuçlar (CTREND) düzeltmede çöktü. Gerçek Sharpe 1 olsa bile bunu %95 güvenle şanstan ayırmak ~2,7 yıl sürer.
- **Hesap örneği (varsayımsal, tahmin değil):** 1.000 USDT'lik bir hesap, yıllık oynaklığı %40 olan bir trend portföyünde gerçek Sharpe 1 ile
  çalışsaydı, beklenen yıllık getiri ~%40 (≈ +400 USDT) ve bir standart sapmalık aralık kabaca 0 ile +800 USDT arası olurdu. Kötü bir yılda zarar
  da mümkündür. %40 oynaklık bir varsayımdır **[doğrulanmadı]**. Bu, iyi senaryodur. Gerçek Sharpe 0,5 ise beklenti yarıya iner, belirsizlik aynı kalır.
- Sıklığı artırarak getiriyi büyütmek, bizim verimizde tersine çalıştı (C1, C2). Kaldıraç kapsam dışı ve kural 1'in ruhuna aykırı.

**Gerçekçi başarı tanımı** (önceden yazılır, sonradan kaydırılmaz):

| Kademe | Ölçüt | Ne zaman bakılır |
|---|---|---|
| 0. Zarar etmeyi bırakmak | Yeni ufuktaki kollarda işlem başına ortalama net sonuç ≥ maliyetin -1 katı (yani "maliyet kadar kayıp"tan iyi). Toplam devir bugünün ≤ 1/10'u. | 1. ay |
| 1. Rastgeleyi yenmek | KT1 − KT1-R eşli farkı > 0 ve %90 GA'nın alt ucu -%0,5/hafta'dan iyi | 3. ay |
| 2. Pasifi düşüşte yenmek | KT1'in en büyük düşüşü, eşit ağırlıklı al-tut sepetinin en büyük düşüşünün ≤ yarısı; nakitte geçen süre loglanmış | 3-6. ay |
| 3. Tekrar | `DENEMELER.md` kabul ölçütü: 3 örtüşmeyen dönem, en az bir yükselen ve bir düşen rejim, DSR > 0,95 | 6-12+ ay |
| 4. Gerçek para konuşması | Yalnız 3. kademeden sonra. O zaman da küçük boyutla, günlük karar, "kesintide nakit" kuralıyla. Vergi durumu netleştikten sonra. | — |

Bu tabloda "çok yüksek getiri" yok. Konseyin görüşü şu: önce 0-2. kademeler gelir. Bir yöntem 3. kademeyi geçerse, sonraki boğa evresinde
yüksek getiri, yöntemin piyasada bulunmasının **sonucu** olarak gelebilir. Hedef olarak kovalanırsa sonuç C1-C2'deki tabloya döner.

---

## 6. Açık sorular (sahibe)

1. Gün-hafta ufkuna geçiş, mevcut dakika ölçekli varyantların (V01-V24) sürmesini engellemez. Ama yeni dakika ölçekli varyant eklenmemesi
   önerilir. Onay?
2. KT1/KT1b/KT1-R/KT3/KT3-R/KT5 için `DENEMELER.md` kaydı ve deneme sayısının (N) yaklaşık 8 artması kabul mü? (DENEMELER başlığında N = 24; sonradan eklenen aile varyantları da sayılmalı.)
3. KT2 için olay dosyasını haftalık kim güncelleyecek: insan mı, zamanlanmış bir araştırma ajanı mı (yalnız web okuması)?
4. Vergi: işlem vergisi oranı (binde 3 mi, on binde 3 mü), yürürlük durumu ve yurt dışı platformlara uygulanışı **[doğrulanmadı]**.
   Gerçek para kararından önce bir mali müşavirle teyit edilmesi önerilir.

---

## Kaynaklar (bu belgeye özgü)

- [CoinGecko: October 10 crypto crash explained](https://www.coingecko.com/learn/october-10-crypto-crash-explained)
- [Zhang, Kang & Sun: Exchange warnings and crypto prices: Evidence from monitoring tags (Research Square ön baskı)](https://www.researchsquare.com/article/rs-11588547)
- [AMBCrypto: Messari data shows Binance's 2025 listings down 71%](https://ambcrypto.com/messari-data-shows-binances-2025-listings-down-71-on-average/)
- [Keyrock: From Locked to Liquidity: What 16,000+ Token Unlocks Teach Us](https://keyrock.com/from-locked-to-liquidity-what-16000-token-unlocks-teach-us/)
- [Galaxy Research: Bitcoin four-year cycle, where is the bottom (2026-06-12)](https://www.galaxy.com/insights/research/bitcoin-four-year-cycle-where-is-the-bottom)
- [Crypto Briefing: Bitcoin's bear market becomes the longest in its history (2026-12-08)](https://cryptobriefing.com/bitcoin-longest-bear-market-history/)
- [Cointelegraph: Bitcoin rotations into altcoins collapses (2026-06-20)](https://cointelegraph.com/news/bitcoin-rotations-into-altcoins-collapses-have-altseasons-disappeared)
- [Protos: Basic statistical flaws of bitcoin's four-year price cycle](https://protos.com/basic-statistical-flaws-of-bitcoins-four-year-price-cycle)
- [Liu & Tsyvinski: Risks and Returns of Cryptocurrency (NBER w24877)](https://nber.org/papers/w24877)
- [Han, Kang & Ryu: Time Series and Cross Sectional Momentum in the Cryptocurrency Market](https://acfr.aut.ac.nz/__data/assets/pdf_file/0009/918729/Time_Series_and_Cross_Sectional_Momentum_in_the_Cryptocurrency_Market_with_IA.pdf)
- [Pang & Wang: The Cryptocurrency Trend Factor Revisited (arXiv 2611.01951)](https://arxiv.org/pdf/2611.01951)
- [Return and Volatility Forecasting Using On-Chain Flows (arXiv 2411.06327)](https://arxiv.org/abs/2411.06327): borsalara USDT net girişi BTC/ETH getirisini 1-6 saatte pozitif öngörüyor (2017-2023). Örneklem dışı olup olmadığı özette yok **[doğrulanmadı]**. Bu, lab için erişilebilir bir veri değil, yalnız PY'nin arka planı.
- [ZME Science: Brezilya'da kısa vadeli işlem yapanlar çalışması](https://zmescience.com/science/news-science/day-traders-earn-less-minimum-wage-052352)
- [bobekryant: Bitcoin time of day (2021 blog, istatistik testi yok)](https://bobekryant.github.io/time-of-day.html)
- [Para Dergi: Kripto varlıklara işlem vergisi (2026-03-16)](https://www.paradergi.com.tr/finans/2026/03/16/kripto-varliklara-islem-vergisi)
- [Karar: Meclis'ten kripto düzenlemesi (2026-03-24)](https://www.karar.com/ekonomi-haberleri/meclisten-kripto-duzenlemesi-yeni-vergi-sistemi-basliyor-2037715)
- [Binance Spot API: Filters](https://developers.binance.com/docs/binance-spot-api-docs/filters)
- Önceki proje belgeleri: `docs/raporlar/Spot kripto analiz yöntemleri.md` (Han vd., Hudson & Urquhart, Kaminski & Lo, MinBTL, arXiv 2602.11708),
  `docs/arastirma/canli_mikro_yapi.md`, `alternatif_veri.md`, `deneysel_yontemler.md`, `firsat_analizi_2026-12-12.md`, `atlas_bilgi_birikimi.md`.
