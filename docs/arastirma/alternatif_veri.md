# TradingView dışı analiz kaynakları ve standart dışı yöntemler: kanıt, erişim, lab'a uyarlama

Hazırlanma: 2026-12-12 başladı, 2026-12-15 tamamlandı (İstanbul). Yöntem: web araması, belge okuma, `gh search repos`.
**Hiçbir veri API'sine bağlanılmadı, veri çekilmedi.** Erişilebilirlik bilgileri belgelere dayanır, test edilmedi.
Engel aşma yöntemi önerilmez (CLAUDE.md kural 3). Bu belge yatırım tavsiyesi değildir.

Önceki notları (`docs/notlar/Spot kripto analiz yöntemleri/onchain_turev_duygu.md`, iki rapor, `deneysel_yontemler.md`) tekrar etmez;
onları derinleştirir, günceller ve bazı yerlerde düzeltir. Oradaki bulgulara yalnızca "(önceki not)" diye atıf yapılır.

## Etiketler

Her öneri ve kaynak üç eksende etiketlendi.

- **Kanıt yönü:**
  - **[güçlü]:** Hakemli ya da birden fazla bağımsız çalışma, kısa ufukta (dakika-saat-gün) aynı yönü gösteriyor.
  - **[zayıf]:** Tek çalışma, ön baskı, uygulayıcı raporu, küçük örneklem ya da yalnız uzun ufukta kanıt.
  - **[ters]:** Literatür ya etkisizlik ya da beklenenin tersini gösteriyor.
  - **[yok]:** Kanıt bulunamadı; yalnızca mekanizma ya da anekdot var.
- **Etki türü:** *yön* (getiri öngörüsü), *oynaklık/risk* (hareketin büyüklüğü, çöküş olasılığı), *maliyet* (spread, likidite).
- **Doğrulama:** **[doğrulanmadı]** = bu oturumda birincil kaynaktan okunmadı (arka plan bilgisi ya da yalnız başlık görüldü).

Sahip ilkesi (DENEMELER 2026-12-12 09:01): "Bilgi fikir kaynağıdır, karar değil." Bu yüzden kanıtı [zayıf] ya da [ters] olan ama
mekanizması mantıklı fikirler de ele alındı. §10'da ayrıca listelendiler.

---

## 0. Yönetici özeti

1. **Örüntü önceki notlarla aynı, ama daha net.** Fiyat dışı verilerin çoğu kısa ufukta **yönü değil oynaklığı ve riski** öngörüyor.
   - Balina uyarıları oynaklığı kısa süre artırıyor (Philadelphia Fed 2026).
   - Makro haberlerden yalnızca CPI BTC'yi anlamlı biçimde oynatıyor (NY Fed 2023).
   - Çeyrek saat başları oynaklık ve hacim patlaması getiriyor; yön isabeti %56,6, ama brüt kazanç komisyonun onda biri (Kim & Hansen 2026).
   - Kanıtı en güçlü kullanım: **veto, rejim filtresi ve pozisyon boyutu**. Giriş sinyali olarak kullanım zayıf.
2. **Olay vetolarının kanıtı, yön sinyallerinden daha güçlü.**
   - Binance "Monitoring Tag" alan tokenlar duyurudan saniyeler sonra düşüyor ve bir ay içinde toparlanmıyor (ön baskı, 2026).
   - Token kilit açılışlarının ~%90'ı fiyata olumsuz; düşüş ~30 gün önce başlıyor (Keyrock, uygulayıcı).
   - Bunlar ucuz, nadir tetiklenen ve top-100'de gerçekten görülen olaylar.
3. **En önemli pratik bulgu: lab'ın zaten erişebildiği tek host olan TradingView tarayıcısı, fiyat dışı verilerin bir bölümünü de taşıyor.**
   - Dominans: `CRYPTOCAP:BTC.D`, `USDT.D`, `TOTAL2`.
   - Açık pozisyon (OI): Binance, Bybit, OKX, Deribit ve Hyperliquid için, Crypto Coins Screener'da.
   - Primler için gereken fiyatlar: Coinbase, Upbit KRW.
   - Bunlar yeni host istemiyor. Ama TradingView Kullanım Koşulları 12(a) riskini büyütüyor (bkz. `veri_kaynaklari_ve_borsalar.md` §4.1).
4. **CLAUDE.md kural 1 ("API anahtarı kullanmaz") ile ücretsiz ama anahtarlı servisler çelişiyor.**
   - Çelişen servisler: Coinalyze, CryptoPanic, Santiment, LunarCrush, Whale Alert, Etherscan, CoinMarketCap'in anahtarlı katmanı.
   - Kural 1'in metni borsa emirlerini hedefliyor gibi okunuyor, ama harfiyen okununca bu servisleri de dışlıyor. **Sahibin yorumu gerekir.**
   - Bu belgedeki ilk 5 öneri yalnız **anahtarsız** kaynaklarla kuruldu.
5. **Lab'a ilk eklenecek 5 öneri (§9):**
   - T1 takvim vetosu: CPI/FOMC ve funding saatleri.
   - K1 piyasa genişliği kaskad vetosu: yeni host gerektirmiyor.
   - D1 türev kalabalıklık vetosu: Hyperliquid funding + OI, anahtarsız.
   - O1 olay vetosu: kilit açılışı ve monitoring tag; haftalık elle güncellenen takvim dosyası.
   - S1 korku/açgözlülük rejimi: alternative.me, günlük.
6. **Deneysel 5 fikir (§10):** yuvarlak sayı ve stop avı geri dönüşü, negatif funding sıkışması, Kore (Upbit) primi öncülüğü,
   çeyrek saat akış yönü, Coinbase primi yön filtresi.

---

## 1. Erişim çerçevesi (bağlantı testi yapılmadı)

| Konum | Bilinen durum (GUNLUK + veri_kaynaklari) | Bu belge için anlamı |
|---|---|---|
| Bulut | api.binance.com → 451; scanner.tradingview.com bir süre 403 verdi (claude.ai izni), sonra izin verildi | Yeni her host claude.ai > Ayarlar > Yetenekler ağ izin listesine eklenmeli. ABD IP'si nedeniyle bazı borsalar (Deribit, Bybit) bulutu reddedebilir. **Reddederse zorlanmaz.** |
| Mac (Türkiye) | Global borsalar (Binance, OKX) ve yerli BtcTurk "connection reset"; scanner.tradingview.com ve api.binance.me erişilebilir. Olası İSS filtresi ("Güvenli İnternet") | Borsa olmayan veri servisleri (alternative.me, DefiLlama, CoinMarketCap, Hyperliquid, Deribit) için durum **bilinmiyor**. Sahibin onayıyla tek seferlik salt okunur erişim testi gerekir. Reset gelirse kaynak düşer, aşılmaz. |

**Kural 1 notu (anahtar):** Aşağıdaki tablolarda her kaynak için "anahtar" sütunu var. Anahtar gerektiren kaynaklar, sahip kural 1'i
"yalnız borsa anahtarı yasak" diye yorumlamadıkça kullanılamaz. Kural 6 (sırlar repoya girmez) her durumda geçerli.

---

## 2. Duygu (sentiment)

| Kaynak | Ne ölçer | Kısa ufuk kanıtı | API / koşul | Sıklık | Lab rolü |
|---|---|---|---|---|---|
| **alternative.me Crypto Fear & Greed** | BTC odaklı bileşik: volatilite %25, momentum/hacim %25, sosyal %15, anket %15 (askıda), dominans %10, Google Trends %10 (önceki not) | **[zayıf]**, yön. Cavalheiro, Vieira & Thue (*Rev. Behavioral Finance* 2024): F&G, BTC ve ETH getirisini Granger-nedenliyor; aralarında geri besleme var. Ancak veri **haftalık** ve yalnız Tem 2022–Haz 2023 ([IDEAS](https://ideas.repec.org/a/eme/rbfpps/rbf-08-2023-0224.html)). Gün içi kanıt yok. Bileşenlerin yarısı geçmiş fiyattan geliyor, yani mekanik olarak gecikmeli | `api.alternative.me/fng/`, anahtarsız; kaynak gösterilerek ticari kullanım serbest (önceki not) | Günde 1 **[doğrulanmadı]** | **Rejim etiketi ve tabakalı rapor.** Tek varyantta veto (§9 S1). Giriş sinyali değil |
| **CoinMarketCap F&G** | CMC'nin kendi bileşik endeksi (alternatif metodoloji) | **[yok]**: hakemli test bulunamadı | CMC "Keyless Public API": F&G (son değer ve geçmiş), Altcoin Season endeksi, CMC20/100 ve global metrikler **anahtarsız**. IP havuzlu limit, sayı verilmemiş, 429 gelince üstel bekleme ([CMC keyless](https://coinmarketcap.com/api/documentation/pro-api-reference/keyless-public-api)). Koşullar sayfada yok | Belirtilmemiş | alternative.me'nin yedeği. **Altcoin Season için tek anahtarsız kaynak** |
| CoinGecko / Coinglass / Newhedge F&G | Türev ürünler | [yok] | Coinglass ücretli, anahtarlı ([docs](https://docs.coinglass.com/reference/cryptofear-greedindex)); CoinGecko'da global F&G grafik uç noktası var ([docs](https://docs.coingecko.com/reference/global-fear-and-greed-chart.md)), plan koşulu **[doğrulanmadı]** | | Gereksiz tekrar |
| **LunarCrush** | X/Reddit/YouTube sosyal hacim, "Galaxy Score", "AltRank" | **[yok]**: hakemli kısa ufuk testi bulunamadı | Ücretsiz hesap "son derece sınırlı test erişimi" veriyor; tam API ve **her türlü ticari kullanım ücretli plan** istiyor ([LunarCrush destek](https://lunarcrush.com/support/is-there-a-free-version-of-the-api)). Anahtarlı | Dakikalar **[doğrulanmadı]** | Kural 1 ve ücret nedeniyle şimdilik dışarıda |
| **Santiment (SanAPI)** | Sosyal hacim, ağırlıklı duygu, geliştirici etkinliği, zincir üstü | **[zayıf]**: Santiment'in kendi yazıları (uygulayıcı) | Ücretsiz plan: ayda 1.000 çağrı, saatte 500, dakikada 100. Kısıtlı metriklerde 1 yıllık geçmiş var, **son 30 gün gizli** ([Santiment](https://academy.santiment.net/products-and-plans/sanapi-plans)). Anahtarlı. [santiment/sanpy](https://github.com/santiment/sanpy) (MIT) | Saatlik/günlük | 30 günlük gecikme canlı lab'ı fiilen dışlıyor |
| **Google Trends** | Arama ilgisi | **[zayıf]**, yön; haftalık-aylık. Dikkat göstergeleri haftalık ufukta getiriyi öngörüyor (Liu & Tsyvinski RFS 2021, önceki not **[doğrulanmadı]**). Saatlik ufukta kanıt yok | Resmi **Google Trends API (alfa)** Temmuz 2025'te duyuruldu; erken erişim başvuruyla ([Google](https://developers.google.com/search/blog/2025/07/trends-api), [başvuru](https://developers.google.com/search/apis/trends)). Ayrıntı okunamadı **[doğrulanmadı]**. Gayriresmi `pytrends` (3,7k yıldız, son push 2024-08) bakımsız görünüyor | Günlük/haftalık | Lab ufku için uygun değil. Ancak F&G'nin %10'u zaten Trends |
| **Reddit / X / Telegram akışları** | Bahsedilme sayısı, kanal duyuruları | **[zayıf]**. Bilgilendirici "kuruluş" tweet'leri 15 dk içinde getiri artışıyla izleniyor, duygunun kendisinin etkisi yok, algoritma faydası anlamsız (arXiv 2401.00603, önceki not). Telegram pompa kanalları için §7 | X API ücretli; Reddit API ticari kullanımda koşullu **[doğrulanmadı]**; Telegram okuma **kullanıcı hesabıyla kimlik doğrulama** istiyor (kural 1 ile çelişir) | Saniyeler | Şimdilik dışarıda. Bulgunun anlamı: **sayı ve kaynak kalitesi, duygu polaritesinden önemli** |
| **CryptoPanic** | Haber toplayıcı: başlık, coin etiketi, oy tabanlı "bullish/bearish/important" | **[yok]**: hakemli test yok. Haber-LLM kanıtı günlük-aylık ufukta, hisse senedinde (önceki not) | API anahtarlı; plan ve limit sayfası okunamadı ([CryptoPanic API](https://cryptopanic.com/developers/api/about)) **[doğrulanmadı]**. Açık veri kümesi: [soheilrahsaz/cryptoNewsDataset](https://github.com/soheilrahsaz/cryptoNewsDataset) (CC0) | Dakikalar | Olay vetosu (§6) için olası beslem. Kural 1 sorusu |
| **Funding'den türetilen duygu** | Kaldıraçlı long/short dengesi | **[ters]**, yön: ham funding 8 saatlik getiriyi öngörmüyor (BitMEX, önceki not). **[güçlü]**, risk: yüksek carry çöküş riskini öngörüyor (BIS WP 1087, önceki not) | §3 | | Veto (§9 D1) |

**Çıkarım:** "Korku endeksi"nin lab'daki doğru yeri giriş tetiği değil, **sonuçları rejime göre ayırmak**. Endeks günlük ve BTC'ye ait;
1-2 haftalık bir canlı dönemde çoğu zaman 1-3 rejim görülür. Bu yüzden tek başına bir varyantı kazandıramaz da kaybettiremez de.
Değeri "hangi varyant hangi duygu rejiminde ne yaptı" tabakalamasında.

---

## 3. Türev piyasa

| Kaynak | Ne ölçer | Kısa ufuk kanıtı | API / koşul | Sıklık | Lab rolü |
|---|---|---|---|---|---|
| **Funding rate** | Perp ile spot arasındaki prim için ödenen faiz | Yön **[ters]** (BitMEX: ±2σ'da isabet %44-53). Kalabalık/çöküş riski **[güçlü]** (BIS) | Binance fapi bizden erişilemiyor. Anahtarsız alternatifler: **Hyperliquid** `POST api.hyperliquid.xyz/info` `{"type":"metaAndAssetCtxs"}`; her perp için funding, OI, mark/oracle fiyatı, prim ([Hyperliquid docs](https://hyperliquid.gitbook.io/Hyperliquid-docs/for-developers/api/info-endpoint/perpetuals); [QuickNode özeti](https://www.quicknode.com/docs/hyperliquid/info-endpoints/metaAndAssetCtxs)). Hyperliquid funding'i **saatlik** ödüyor **[doğrulanmadı]**. Resmi SDK [hyperliquid-python-sdk](https://github.com/hyperliquid-dex/hyperliquid-python-sdk) (1,9k yıldız, MIT, 2026-12-04) | Anlık (sorgu başına) | **Veto** (§9 D1). Deneysel kontraryen (§10 X2) |
| **Açık pozisyon (OI)** | Açık kaldıraçlı sözleşme miktarı | OI'nin spot getirisini öngördüğüne dair hakemli kanıt **[yok]** (önceki notta da açık). Mekanizma: OI fiyatla birlikte hızla şişerse kırılgan kaldıraç birikir (BIS'in carry/çöküş bulgusuyla uyumlu) | Hyperliquid (yukarıda). **TradingView** OI'yi Binance (Şub 2020'den), Bybit, OKX, Deribit, Bitget, HTX, Kraken, Coinbase ve Hyperliquid için gösteriyor: birleşik ya da tek borsa, **Crypto Coins Screener'da da var** ([TradingView](https://www.tradingview.com/support/solutions/43000762388-understanding-crypto-open-interest/)). Tarayıcı alan adı **[doğrulanmadı]**. Coinalyze: OI, funding, **tahmini funding**, likidasyon, L/S, 1 dk-günlük; ücretsiz, **anahtarlı**, 40 çağrı/dk, gün içi seriler ~1.500-2.000 nokta ([Coinalyze](https://api.coinalyze.net/v1/doc)) | Dakikalık | Veto bileşeni (§9 D1) |
| **Likidasyonlar** | Zorunlu kapanışlar | Kaskadda zorunlu satışların %87,8'i ilk 30 dk'da; **önceden uyarı yok** (önceki rapor). 10 Ekim 2025: >19 milyar $ likidasyonun ~%70'i 40 dakikada (20:50-21:30 UTC); 21:15'te 60 saniyede 3,21 milyar $; SOL anlık %40'tan fazla düştü; Binance'te USDe 0,65 $'a indi ([CoinGecko](https://www.coingecko.com/learn/october-10-crypto-crash-explained)) | Binance `forceOrder` erişilemez; Coinglass ücretli; Coinalyze anahtarlı. **Anahtarsız vekil: fiyatın kendisi** (kesitsel çöküş genişliği) | | **Tepkisel veto** (§9 K1). "Dipten al" kanıtsız: §10'a bile alınmadı, çünkü 10 Ekim'de SOL gibi top-10 varlıklar bile %40 fitil attı |
| **Long/short oranı** | Hesap ya da pozisyon bazında yön dağılımı | **[yok]** | Coinalyze (anahtarlı); Binance fapi (erişilemez) | 5 dk+ | Şimdilik yok |
| **Opsiyon: Deribit DVOL, skew** | 30 günlük örtük oynaklık endeksi (BTC, ETH) | Oynaklık tahmini olarak **[zayıf→güçlü]**: örtük oynaklığın gerçekleşen oynaklığı öngördüğü hisse literatüründe güçlü; kriptoya özgü kısa ufuk testi bu oturumda okunmadı **[doğrulanmadı]**. Yön **[yok]** | `public/get_volatility_index_data` **kimlik doğrulamasız**; çözünürlük 1 sn, 60 sn, 1 sa, 12 sa, 1 gün ([Deribit](https://docs.deribit.com/api-reference/market-data/public-get_volatility_index_data)). Üretim host'u `www.deribit.com`. Deribit bir borsa olduğundan Mac'teki filtreye takılabilir, ABD IP'sine kısıt da olabilir **[doğrulanmadı]** | 1 sn-1 dk | **Boyut ve oynaklık normalizasyonu**: DVOL sıçramasında yeni giriş kısılır. İlk 5'te değil (erişim belirsiz) |
| **Basis (vadeli-spot)** | Carry | Yüksek carry çöküş riski **[güçlü]**, aylık-günlük (BIS) | Hyperliquid `premium` alanı (perp-oracle farkı) yakın bir vekil | | D1'in alternatif girdisi |

**Funding zamanları:** Binance'te 00/08/16 UTC. Kim & Hansen bu pencereleri çıkardığında çeyrek saat etkisi büyük ölçüde sürüyor
([CryptoSlate özeti](https://cryptoslate.com/the-invisible-opening-bell-inside-cryptos-endless-trading-day/)). Yani funding saati,
genel "saat başı" desenini açıklayan ana neden değil. Funding saatinin **spot yönüne** etkisini gösteren hakemli bir kaynak bulunamadı
**[yok]**. §9 T1'de bu saatler yalnızca oynaklık gerekçesiyle, kısa bir pencereyle vetoya alındı.

---

## 4. Zincir üstü (on-chain)

| Kaynak | Ne ölçer | Kısa ufuk kanıtı | API / koşul | Lab rolü |
|---|---|---|---|---|
| **Borsa giriş/çıkışları** (CryptoQuant, Glassnode) | Borsalara net coin ve stablecoin akışı | Borsalara **USDT net girişi** BTC/ETH getirisini 1-6 saatte pozitif öngörüyor; BTC'nin kendi akışı 4 saat dışında etkisiz (arXiv 2411.06327, önceki not) **[zayıf→orta]** | Glassnode'da ücretsiz API yok; CryptoQuant API ücretli **[doğrulanmadı]** (önceki not). Anahtarsız gerçek zamanlı kaynak bulunamadı | Literatürde en iyi aday, ama **erişilebilir bir anahtarsız beslemesi yok**. Rapora açık iş olarak yazıldı |
| **Stablecoin basımı (USDT/USDC mint)** | Tether/Circle'ın arz artırımı | **[ters]**, yön. Lyons & Viswanath-Natraj: Tether arz şoklarının kripto fiyatlarına sonraki 20 günde **anlamlı etkisi yok**; basım, sabitlenme (peg) sapmasına arbitraj tepkisi ([CEPR VoxEU](https://cepr.org/voxeu/columns/stable-coins-dont-inflate-crypto-markets)). CrossTower: basımlar güçlü fiyat hareketini **izliyor** ([Blockworks](https://blockworks.co/news/crosstower-research-tether-mints-follow-strong-price-action)). Karşı görüş: Griffin & Shams 2017 dönemi için Bitfinex/Tether zamanlamasının fiyatı desteklediğini savunuyor ([SSRN](https://papers.ssrn.com/abstract=3195066)); ancak bu bir manipülasyon dönemine özgü | DefiLlama Stablecoins (`stablecoins.llama.fi`, anahtarsız, günlük **[doğrulanmadı]**); Whale Alert ücretli | Sinyal değil. En fazla günlük rejim (§10 dışı) |
| **Balina transferleri (Whale Alert)** | Büyük zincir üstü transferler | **Oynaklık [zayıf→orta]**, yön **[yok]**. Philadelphia Fed WP 26-42 (2015-2025): balina uyarıları BTC oynaklığını **kısa süre** artırıyor (15 dk'da +0,20 → 6-9 saatte +0,33, 24 saatte tersine dönüyor). ETH oynaklığı ise düşüyor. BTC'de küçük yatırımcı balinayı izliyor ([Philly Fed](https://www.philadelphiafed.org/-/media/FRBP/Assets/working-papers/2026/wp26-42.pdf)). Herremans & Low: Whale Alert + CryptoQuant ile **ertesi günün** oynaklık sıçraması F1 0,46 ([arXiv 2211.08281](https://arxiv.org/abs/2211.08281)) | Whale Alert API ücretli; bir kaynak aylık 29,95-699 $ diyor ([dev.to](https://dev.to/deepbluealpha/whale-alert-api-pricing-breakdown-2995-to-699mo-and-the-free-alternatives-most-developers-240h)) **[doğrulanmadı]**. Anahtarlı | Erişim ve kural 1 nedeniyle şimdilik yok. Mekanizma: **boyut/oynaklık**, yön değil |
| **Miner akışları, SOPR, MVRV, NVT** | Döngü değerlemesi | Kısa ufukta **[yok]**; döngü ölçekli (önceki not) | Ücretli | Lab ufku dışında |
| **DefiLlama TVL** | DeFi kilitli değer | Kısa ufukta **[yok]** | Anahtarsız; [DefiLlama/DefiLlama-Adapters](https://github.com/DefiLlama/DefiLlama-Adapters) (1,3k yıldız, 2026-12-11) | Lab ufku dışında |

**Çıkarım:** Zincir üstü verinin kısa vadeli işe yarayan tek parçası (stablecoin borsa girişi) anahtarsız ve gerçek zamanlı biçimde
erişilebilir değil. Bu ailede lab'a ilk turda bir şey eklenmiyor. Bu bilinçli bir "hayır".

---

## 5. Piyasa yapısı

| Ölçü | Ne ölçer | Kısa ufuk kanıtı | Erişim | Lab rolü |
|---|---|---|---|---|
| **BTC dominansı (BTC.D), TOTAL2/TOTAL3** | Sermayenin BTC ile altcoinler arasındaki dağılımı | **[yok]**, kısa ufukta hakemli test bulunamadı (önceki notta da açık). Anlatı düzeyinde yaygın | TradingView `CRYPTOCAP:*`: TradingView'ın kendi hesabı, ilk 125 coin, "son fiyat × dolaşımdaki arz"; `.D` soneki = sembol/TOTAL ([TradingView](https://www.tradingview.com/support/solutions/43000550480-where-do-i-find-crypto-market-capitalization-and-dominance/)). **Mevcut host**; sembolün tarayıcıdaki adı **[doğrulanmadı]** | Rejim etiketi |
| **Stablecoin dominansı (USDT.D)** | Piyasanın "nakitte bekleme" oranı | **[yok]**, hakemli değil. Mekanizma: USDT.D yükselirken ya riskli varlıklar düşüyor ya da stablecoin giriyor. İkisi zıt anlam taşıyor (bkz. Chi vd.: borsaya USDT girişi pozitif). Belirsiz | TradingView `CRYPTOCAP:USDT.D` (formül gereği var olmalı) **[doğrulanmadı]** | Deneysel rejim (ilk 5'te değil) |
| **Altcoin Season endeksi** | İlk 50 coinin kaçının 90 günde BTC'yi geçtiği; eşik 75 ([CMC](https://coinmarketcap.com/charts/altcoin-season-index/)) | **[yok]**: 90 günlük pencere lab ufkuna göre çok yavaş | CMC keyless | Rapor tabakası |
| **Coinbase primi** | ABD (Coinbase USD) ile Binance USDT fiyatı arasındaki fark; ABD talebinin vekili | **[zayıf]**, uygulayıcı. CryptoQuant grafiği ([CryptoQuant](https://cryptoquant.com/asset/btc/chart/market-indicator/coinbase-premium-index)). Bir analizde prim işaret değiştirdikten sonraki getiriler yatay, isabet ~%55 ([CryptoSlate](https://cryptoslate.com/does-thes-kimchi-premium-still-front-run-btc/)) | TradingView `COINBASE:BTCUSD`, `BINANCE:BTCUSDT`, `COINBASE:USDTUSD` (mevcut host). Ya da Coinbase herkese açık REST (anahtarsız; host `api.exchange.coinbase.com` **[doğrulanmadı]**) | §10 X5 |
| **Kimchi (Kore) primi** | Upbit/Bithumb KRW fiyatı ile global fiyat arasındaki fark | Seviyesi **[ters/yok]**: ileri getiriyle korelasyon ~−0,06. İşaret değişimleri (negatiften pozitife) **[zayıf]**: 7 günde ort. +%1,7, %67 isabet; örneklem küçük ve belirtilmemiş ([CryptoSlate](https://cryptoslate.com/does-thes-kimchi-premium-still-front-run-btc/)). Prim, sermaye kontrolüyle sınırlanan arbitrajdan doğuyor ([Makarov & Schoar, NBER w24877](https://www.nber.org/system/files/working_papers/w24877/w24877.pdf)) | TradingView `UPBIT:XXXKRW` + bir USDKRW kuru (mevcut host, alan adları **[doğrulanmadı]**). Upbit herkese açık API anahtarsız (`api.upbit.com` **[doğrulanmadı]**) | §10 X3: **coin bazında** öncülük (BTC seviyesi değil) |
| **Kesitsel dağılım ve korelasyon rejimi** | Top-100 getirilerinin yayılımı; ortalama ikili korelasyon | Kesitsel momentum kanıtı haftalık ufukta (önceki rapor). Çöküşlerde korelasyonun 1'e yaklaşması iyi bilinen bir olgu **[doğrulanmadı]** | **Mevcut veri** (lab'ın kendi akışı) | K1 vetosunun girdisi. Kesitsel rotasyon zaten X5'te (`deneysel_yontemler.md` §7) |

---

## 6. Olay ve takvim

| Olay | Kısa ufuk kanıtı | Erişim | Lab rolü |
|---|---|---|---|
| **Binance Monitoring Tag / delist uyarısı** | **[güçlü mekanizma, zayıf yayın]**. Zhang, Kang & Sun (Research Square ön baskısı): etiketlenen tokenlar duyurudan **saniyeler içinde** düşüyor, ilk gün boyunca düşmeye devam ediyor, **bir ay içinde toparlanmıyor**; aynı dakikada diğer büyük borsalarda da düşüş var. Perp kontratı olan tokenlar ilk dakikada daha çok düşüp ilk günde daha az kaybediyor ([Research Square](https://www.researchsquare.com/article/rs-11588547)). Büyüklük sayısı sayfada yok | Binance duyuru sayfası `www.binance.com`'da: bulutta coğrafi kısıt, Mac'te reset olasılığı yüksek **[doğrulanmadı]**. Yasal alternatif: insanın ya da ajanın haftalık web okuması (haber siteleri, ör. BeInCrypto) | **O1 vetosu**: etiketli paritede 30 gün giriş yok |
| **Listeleme duyurusu** | Kısa vadede pozitif anormal getiri, Coinbase'te daha büyük (AFT 2025). Önce yükseliş, sonra 1-2 haftada ortalamaya dönüş (The TIE, önceki not). Duyuru saniyelerinde fiyatlanıyor (anekdot). Örn. "Binance etkisi %41" ([Yahoo](https://malaysia.news.yahoo.com/binance-effect-means-41-price-173526978.html)) **[doğrulanmadı]** | Aynı erişim sorunu | Top-100 USDT paritelerinin çoğu zaten listeli. Başka borsada listeleme (ör. Coinbase, Upbit) top-100 altcoinleri etkileyebilir: §10 X3 ile ilişkili |
| **Token kilit açılışları** | **[zayıf→orta]**, uygulayıcı ama büyük örneklem. Keyrock: 40 tokende 16.000+ olay, ETH'ye göre normalize; ~%90'ı olumsuz baskı; düşüş ~30 gün önce başlıyor ve son haftada hızlanıyor; ~14 günde dengeleniyor. **Ekip** kilitleri en zararlı, ekosistem kilitleri en az ([Keyrock](https://keyrock.com/from-locked-to-liquidity-what-16000-token-unlocks-teach-us/)). Metodoloji ayrıntısı yok; yazar bir piyasa yapıcı | Tokenomist (eski TokenUnlocks) web sayfası; API ücretli **[doğrulanmadı]**; [tokenomist-ai/tokenomist-cli](https://github.com/tokenomist-ai/tokenomist-cli) (MIT, 2026-11-12). Haftalık elle güncellenen bir takvim dosyası yeterli | **O1 vetosu** |
| **Makro takvim (FOMC, CPI)** | **[zayıf]**, yön; **[orta]**, oynaklık. Benigno & Rosa (NY Fed SR 1052): BTC, incelenen makro haberlerin **yalnız CPI'ya** anlamlı tepki veriyor (%5 düzeyinde, katsayı ~−0,66; 2017-2021 alt örnekleminde anlamsız). FOMC "Path" sürprizi %5'te anlamlı, ama 1 saatlik pencerede anlamsızlaşıyor ([NY Fed](https://www.newyorkfed.org/medialibrary/media/research/staff_reports/sr1052.pdf)). Pencere: yayından 5 dk önce ile 25 dk sonrası | Takvim yılda bir kez resmi sayfalardan (federalreserve.gov, bls.gov) okunup statik dosyaya yazılır; çalışma anında host gerekmez | **T1 vetosu** |
| **ETF akışları** | **[ters]**: fiyatı izliyor (önceki not, DWF Labs) | | Yok |
| **Saat ve gün etkileri** | **[güçlü]**, oynaklık ve hacim; **[zayıf]**, yön. Çeyrek saat başlarının ilk 10 saniyesinde %26 daha fazla işlem ve %26 daha büyük mutlak getiri; en güçlüsü saat başı. Yön isabeti %56,6 ve AUC 0,60, ama brüt ~0,51 bp/işlem (taker ücreti 5 bp). Saat başındaki alış dengesizliği 4-12 saatlik getiriyle ilişkili, ancak pencereler örtüşüyor ([CryptoSlate, Kim & Hansen 2026](https://cryptoslate.com/the-invisible-opening-bell-inside-cryptos-endless-trading-day/)). Asya gecesi likidite ~%30 daha kötü (önceki rapor) | Saat (host gerekmez) | T1 ve §10 X4 |

**LLM ile duyuru sınıflandırma (yerel model, Heretic'li Qwen fikri):**
- **Darboğaz model değil, besleme.** Lab'ın bir duyuru akışı yok; Binance duyuru kaynağı bizden erişilemiyor.
- Sınıflandırma görevi ("listeleme / delist uyarısı / hack / kilit açılışı / alakasız") zararsız bir metin görevi. Ret (refusal) davranışı burada sorun değil, bu yüzden **Heretic (abliteration) gereksiz**. Ağırlık müdahalesi doğruluğu da düşürebilir **[doğrulanmadı, genel gözlem]**.
- Standart küçük bir yerel model (Mac'te) yeterli.
- Canlı kullanımda LLM'in "ileriye bakma" (lookahead) yanlılığı sorun değil; yalnız geçmiş veriyle değerlendirmede sorun.
- **Öneri:** Önce O1'in elle tutulan takvimi. Duyuru sayısı haftada birkaçı geçerse, aynı kategorileri yerel modele etiketletip insan etiketiyle karşılaştırmak (doğruluk ölçümü). Model ancak bundan sonra otomatik kaynağa bağlanır.

---

## 7. Standart dışı yöntemler

| Yöntem | Kanıt | Lab'a uyarlama |
|---|---|---|
| **Pompala-boşalt (pump-and-dump) tespiti** | **[güçlü]**, tespit. ~900 doğrulanmış olayda pompa, başlangıcından **25 saniye** içinde F1 %94,5 ile yakalanıyor ([La Morgia vd., arXiv 2105.00733](https://arxiv.org/abs/2105.00733); veri: [SystemsLab-Sapienza/pump-and-dump-dataset](https://github.com/SystemsLab-Sapienza/pump-and-dump-dataset), MIT). Telegram+defter tabanlı model pompadan ~20 sn önce aday sıralıyor: TOP10 isabeti %74; hedefler 0-60 milyon $ piyasa değerli küçük coinler, KuCoin/Poloniex/MEXC gibi borsalarda ([Bolz vd., arXiv 2412.18848](https://arxiv.org/html/2412.18848v2)) | Top-100 Binance paritelerinin çoğu bu pompaların hedef büyüklüğünün çok üstünde. Yine de **"pompa sonrası giriş yok"** mantığı lab'ın en büyük kayıp kaynağıyla (zirvede giriş: XLM, KITE) örtüşüyor. 5 dk'da +%5 ve `volume|1` ≥ 10 kat olan paritede 60 dk yeni giriş yok vetosu O1/K1 ailesine eklenebilir **[mekanizma; top-100'de kanıt yok]**. **Ters fikir** (pompanın ilk dakikalarına binmek): kanıt [ters], pompalar dakikalar içinde çöküyor. §10'a alınmadı, çünkü 10-60 sn'lik TradingView tazeliğiyle fiziksel olarak yapılamaz |
| **Wash trading / hacim kalitesi** | **[güçlü]**. Düzenlenmemiş borsalarda raporlanan hacmin ortalama %70'inden fazlası sahte. Tespit: ilk basamak dağılımı (Benford), işlem büyüklüğü yuvarlama, kuyruk dağılımı (29 borsa; [Cong vd., NBER w30783 / Management Science 2023](https://nber.org/papers/w30783)) | Binance'in o çalışmadaki sınıfı **[doğrulanmadı]**. Lab'da işlem akışı yok, Benford uygulanamaz. Vekil: TradingView `24h_vol_to_market_cap` uç değerinde (ör. > 1) hacme dayalı sinyaller güvenilmez sayılır. Sınıflandırma ve rapor etiketi; ilk turda kural değil |
| **Sahte emir (spoofing) göstergeleri** | Kriptoya özgü hakemli kısa ufuk işlem kanıtı bulunamadı **[yok]** | L2 derinlik gerektirir; TradingView vermiyor. Bybit TR L2'ye geçilirse (veri kaynakları raporu Seçenek A): büyük, kısa ömürlü, en iyi fiyattan uzak emirlerin iptal oranı. Şimdilik yok |
| **Yuvarlak sayı mıknatısı / fiyat kümelenmesi** | Kümelenme **[güçlü]**: BTC fiyatları yuvarlak sayılarda kümeleniyor ([Urquhart, Economics Letters 2017](https://ideas.repec.org/a/eee/ecolet/v159y2017icp145-148.html)); psikolojik bariyerler ([Financial Innovation 2022](https://ideas.repec.org/a/spr/fininn/v8y2022i1d10.1186_s40854-021-00307-4.html)). İşlem kârı **[zayıf]**. Mekanizma: döviz piyasasında kâr al emirleri yuvarlak sayıda kümelenip fiyatı durduruyor; stop emirleri yuvarlak sayının hemen ötesinde kümelenip kaskad yaratıyor (Osler, JF 2003 / JIMF 2005 **[doğrulanmadı]**) | §10 X1 |
| **Likidite avı (stop hunt)** | Akademik kanıt **[yok]**; uygulayıcı anlatısı (SMC) önceki raporda "plasebodan ayrışmıyor" bulgusuyla zayıf. Mekanizma ise Osler'in stop kaskadıyla aynı | §10 X1 ile birleşik |
| **Piyasa yapıcı ayak izleri** | Saat başlarında yuvarlak büyüklüklü işlemlerin azalması (algoritmik faaliyet izi; Kim & Hansen) | Lab'da işlem akışı yok; yapılamaz |
| **Saatlik mevsimsellik, ilk 5 dakika etkisi** | §6 Kim & Hansen: oynaklık **[güçlü]**, yön **[zayıf]** | T1 ve §10 X4 |
| **Ağ (graph) analizi** | Zincir üstü adres grafı: kısa ufukta işlem kanıtı **[yok]**, düğüm/indeksleyici gerektirir. **Fiyat öncülük ağı** (BTC → küçük alt, ~1 dk; önceki rapor) **[güçlü]**, Granger | Zincir üstü graf yok. Fiyat öncülük ağı zaten E5/V10-12'de var |
| **Ses ve arama trendleri** | §2 Google Trends: haftalık **[zayıf]** | Yok |
| **LLM haber sınıflandırma** | §6 | Önce elle tutulan takvim |

---

## 8. GitHub araçları (`gh search repos`, 2026-12-12 ve 2026-12-15)

| Repo | Yıldız | Son push | Lisans | Ne işe yarar |
|---|---|---|---|---|
| [bmoscon/cryptofeed](https://github.com/bmoscon/cryptofeed) | 3.087 | 2026-12-04 | özel (XFree86 benzeri) | Çok borsalı WS beslem (funding, OI, likidasyon kanalları dahil). Bizim için hedef borsalara erişim yok, ama Bybit TR'ye geçişte kullanılabilir |
| [bmoscon/cryptostore](https://github.com/bmoscon/cryptostore) | 418 | 2026-11-15 | özel | cryptofeed kayıt katmanı |
| [hyperliquid-dex/hyperliquid-python-sdk](https://github.com/hyperliquid-dex/hyperliquid-python-sdk) | 1.931 | 2026-12-04 | MIT | D1 için resmi istemci. `info` sorguları anahtarsız; yalnız okuma kullanılır |
| [tardis-dev/tardis-machine](https://github.com/tardis-dev/tardis-machine) | 314 | 2026-12-08 | MPL-2.0 | Tarihsel tick verisi (ücretli Tardis); yalnız bir kerelik keşif için |
| [SystemsLab-Sapienza/pump-and-dump-dataset](https://github.com/SystemsLab-Sapienza/pump-and-dump-dataset) | 115 | 2021-11-23 | MIT | La Morgia vd. veri kümesi; pompa özelliklerini anlamak için keşif |
| [Bayi-Hu/Pump-and-Dump-Detection-on-Cryptocurrency](https://github.com/Bayi-Hu/Pump-and-Dump-Detection-on-Cryptocurrency) | 63 | 2024-01-02 | — | Telegram tabanlı hedef coin tahmini (araştırma kodu) |
| [santiment/sanpy](https://github.com/santiment/sanpy) | 116 | 2026-11-24 | MIT | Santiment istemcisi (anahtarlı; 30 gün gecikme) |
| [GeneralMills/pytrends](https://github.com/GeneralMills/pytrends) | 3.726 | 2024-08-10 | "other" | Gayriresmi Google Trends; bakımsız görünüyor |
| [DefiLlama/DefiLlama-Adapters](https://github.com/DefiLlama/DefiLlama-Adapters) | 1.282 | 2026-12-11 | — | TVL adaptörleri; kısa ufukta değeri yok |
| [StephanAkkerman/liquidations-chart](https://github.com/StephanAkkerman/liquidations-chart) | 56 | 2026-06-03 | MIT | Likidasyon grafiği (Coinglass/Binance kaynaklı); fikir için |
| [tokenomist-ai/tokenomist-cli](https://github.com/tokenomist-ai/tokenomist-cli) | 25 | 2026-11-12 | MIT | Kilit açılışı takvimi istemcisi (Tokenomist API; anahtar **[doğrulanmadı]**) |
| [kukapay/cryptopanic-mcp-server](https://github.com/kukapay/cryptopanic-mcp-server) | 74 | 2025-12-09 | MIT | CryptoPanic haber akışı (anahtarlı) |
| [soheilrahsaz/cryptoNewsDataset](https://github.com/soheilrahsaz/cryptoNewsDataset) | 78 | 2025-12-04 | CC0 | CryptoPanic haber arşivi; LLM sınıflandırıcıyı **bir kerelik** sınamak için |
| [jmargieh/tradingview-screener](https://github.com/jmargieh/tradingview-screener) | 19 | 2026-04-02 | MIT | TradingView tarayıcı alan listesi (CRYPTOCAP, OI alan adlarını doğrulamak için) |
| [CyberPunkMetalHead/new-listings-trading-bot](https://github.com/CyberPunkMetalHead/new-listings-trading-bot) | 98 | 2025-01-30 | — | Listeleme duyurusu botu; kural 1 nedeniyle **yalnız okuma** (duyuru ayrıştırma fikri) |
| [rogertan1977/fusetrace](https://github.com/rogertan1977/fusetrace) | 3 | 2026-11-14 | MIT | "Likidasyon kaskadı dedektörü"; çok yeni ve küçük, yalnız fikir |

Bulunamayanlar: olgun bir açık kaynak "spoofing dedektörü" ya da "Binance duyuru akışı" aracı yok. Arama sonuçları tek haneli yıldızlı
ya da bakımsız. `gh api repos/...` meta verisi bu oturumda 403 verdi; yıldız sayıları arama sonucundan alındı.

---

## 9. Lab'a ilk eklenecek 5 sinyal/veto

Ortak ilkeler:
- Parametreler **yuvarlak ve teorik**; hiçbiri geçmiş veriye göre ayarlanmadı (kural 2).
- Her biri DENEMELER.md'ye **yeni varyant** olarak yazılır (kural 4).
- Veto, mevcut bir varyantın kopyasına eklenir. Kontrol, aynı giriş ve çıkışın vetosuz hâlidir (**eşli karşılaştırma**).
- Vetolanan her sinyal **gölge defterde** izlenir (karşı-olgusal sonuç). Böylece vetonun neyi kaçırdığı da ölçülür.
- Hepsi yalnız **giriş** kuralı; açık pozisyonların çıkış yığını değişmez.
- Önerilen taban: V24 (G1+E8, taze fiyatla çıkış, B2) ve R0 rastgele kopyası (V18). Böylece "veto sinyalli girişte mi, rastgele girişte mi işe yarıyor" ayrılır.

### 9.1 T1: takvim vetosu (makro + funding saatleri)
- **Kanıt:** oynaklık **[orta]**; yön **[zayıf]**. CPI tek anlamlı makro haber (NY Fed). Saat başları ve 00/08/16 UTC'de oynaklık sıçraması (Kim & Hansen; Hansen, Kim & Kimbrough, önceki rapor).
- **Veri kaynağı:** Statik takvim dosyası. FOMC ve CPI tarihleri yılda bir kez federalreserve.gov ve bls.gov sayfalarından **insan tarafından** okunur.
- **Erişilebilirlik:** Bulut ve Mac'te çalışma anında **host gerekmez**.
- **Önceden yazılacak kural:** Aşağıdaki pencerelerde yeni giriş yok.
  - ABD CPI yayını (08:30 ET): yayından 30 dk önce ile 60 dk sonrası arası.
  - FOMC kararı (14:00 ET): kararın 30 dk öncesi ile 120 dk sonrası arası.
  - Her gün 00:00, 08:00 ve 16:00 UTC'nin ±5 dakikası.
  - ET'den UTC'ye çevirirken yaz saati kod içinde hesaplanır.
- **Gerekçe:** Lab'ın sorunu maliyeti aşmayan rastgele dalgalanmada giriş yapmak ve sonra bayat kotasyonla çıkmak. Bu pencerelerde fiyat sıçrar ve TradingView'ın 15-60 sn'lik tazeliği en kötü hâline gelir. Yani veto, veri kalitesi açısından da savunulabilir.
- **Kontrol:** V24 ↔ V24+T1; V18 ↔ V18+T1.
- **Beklenen sorun:** Ayda 2-3 makro olay ve günde 30 dakika. Tetiklenme az olacağı için sonuç geç netleşir. Gölge defter bunu kısmen telafi eder.

### 9.2 K1: piyasa genişliği kaskad vetosu (likidasyon vekili)
- **Kanıt:** risk **[güçlü]**. Kaskadlarda zorunlu satışın %87,8'i ilk 30 dk'da; 10 Ekim 2025'te likidasyonun ~%70'i 40 dakikada. Kaskadlar önceden tahmin edilemiyor; filtre **tepkisel** olmalı (önceki rapor). Likidasyon akışı yerine fiyattan türetilmesi bir vekil; vekilin kendisi **[doğrulanmadı]**.
- **Veri kaynağı:** Mevcut TradingView akışı (`change|5`, `change|15`).
- **Erişilebilirlik:** Yeni host yok (bulut ve Mac).
- **Önceden yazılacak kural:** Yeni girişler 60 dakika durur, eğer
  - top-100 içinde `change|5 ≤ −%1` olan paritelerin oranı **≥ %50** ise, **ya da**
  - BTC `change|15 ≤ −%2` ise.
  - Her yeni tetik 60 dakikalık sayacı sıfırlar.
- **Gerekçe:** Mevcut E5 BTC şoku yalnız BTC'ye bakıyor ve 5 dk −%0,5 ile çok hassas. K1 "piyasanın yarısı aynı anda düşüyor" koşuluyla kaskadı yakalıyor. KITE çöküşü (GUNLUK 09:01) gibi parite özel düşüşleri hedeflemiyor.
- **Kontrol:** V24 ↔ V24+K1; V18 ↔ V18+K1. Ayrıca tetik anlarında gölge "60 dk sonraki ortalama top-100 getirisi" kaydı.

### 9.3 D1: türev kalabalıklık vetosu (funding + OI)
- **Kanıt:** çöküş riski **[güçlü, ama piyasa düzeyinde ve günlük-aylık ufukta]** (BIS carry). Yön **[ters]** (BitMEX). Coin bazında ve saatlik ufukta uygulama **[doğrulanmadı]**. Bu bir uzatma.
- **Veri kaynağı:** Hyperliquid `info` → `metaAndAssetCtxs`: coin başına `funding`, `openInterest`, `premium`. 60 sn'de bir **tek** toplu sorgu.
- **Erişilebilirlik:**
  - Bulut: `api.hyperliquid.xyz` ağ izin listesine eklenmeli.
  - Mac: durum bilinmiyor. Merkeziyetsiz bir borsa olduğu için İSS filtresinin onu da kesip kesmediği bilinmiyor. Sahip onayıyla tek salt okunur test; reset gelirse kaynak düşer.
  - Hyperliquid'de olmayan paritelerde veto uygulanmaz, "kapsam dışı" diye loglanır. Kapsam oranı ilk gün raporlanır.
  - Yedek: TradingView Crypto Coins Screener OI alanı (mevcut host; alan adı ve TOS riski).
- **Önceden yazılacak kural:** Paritede yeni long giriş yok, eğer
  - (a) saatlik funding **≥ %0,01** ise (8 saatlik eşdeğeri %0,08; bu, yaygın taban değer olan 8 saatte %0,01'in 8 katı), **ya da**
  - (b) OI son 60 dakikada **≥ +%10** **ve** aynı anda `change|60 ≥ +%3` ise.
- **Gerekçe:** Lab'ın en pahalı hataları yerel zirvede yapılan girişler (XLM'de G0 üç kez). Kaldıraçlı kalabalığın fiyatı yukarı ittiği anlar, aynı zamanda tasfiye ile geri dönüşün en olası olduğu anlar.
- **Kontrol:** V24 ↔ V24+D1. **Ters deneysel kol** (yalnız kalabalık anlarda giriş) §10'daki X2 ile birlikte düşünülebilir.

### 9.4 O1: olay vetosu (kilit açılışı + monitoring tag)
- **Kanıt:** Monitoring tag **[güçlü mekanizma, ön baskı]**. Kilit açılışı **[zayıf→orta, uygulayıcı, büyük örneklem]**.
- **Veri kaynağı:** Haftalık güncellenen `lab/takvim/olaylar` dosyası. Alanlar: parite, olay türü, tarih, büyüklük (% dolaşımdaki arz), kaynak linki, ekleyen, ekleme zamanı.
  - Güncellemeyi insan ya da bir araştırma ajanı yapar: Tokenomist web sayfası ve haber siteleri, **yalnız web okuması**.
  - Ekleme zamanı kayda geçer; geriye dönük ekleme yasak (sızıntı önlemi).
- **Erişilebilirlik:** Çalışma anında host gerekmez. Güncelleme için web erişimi (tokenomist.ai, haber siteleri) yeterli; insan tarayıcıdan da yapabilir.
- **Önceden yazılacak kural:** Paritede yeni giriş yok, eğer
  - (a) dolaşımdaki arzın **≥ %1**'i büyüklüğünde bir kilit açılışına **7 gün veya daha az** kalmışsa ya da açılışın üzerinden **2 gün geçmemişse**, **ya da**
  - (b) parite son **30 gün** içinde Monitoring Tag ya da delist uyarısı almışsa.
- **Gerekçe:** Olaylar seyrek ama tek yönlü. Düşüş 30 gün önce başlıyor ve son haftada hızlanıyor (Keyrock); monitoring tag sonrası toparlanma yok. Lab'ın momentum girişleri, düşen bir paritedeki kısa sıçramalara binme riski taşıyor.
- **Kontrol:** V24 ↔ V24+O1. Gölgede vetolanan sinyallerin sonucu.
- **Not:** Tetiklenme ayda belki birkaç parite. Asıl değeri "nadir ama büyük kayıp" kuyruğunu kesmek. Ortalamaya etkisi küçük görünebilir; kuyruk metriği (en kötü %5) ayrıca raporlanmalı.

### 9.5 S1: korku/açgözlülük rejimi (kullanıcının örneği)
- **Kanıt:** **[zayıf]**. Haftalık Granger nedensellik ve tek yıllık örneklem. Gün içi kanıt yok. Bileşenlerin yarısı fiyattan geliyor.
- **Veri kaynağı:** alternative.me F&G, günde bir okuma. Yedek: CMC keyless F&G.
- **Erişilebilirlik:**
  - Bulut: `api.alternative.me` (yedek için `pro-api.coinmarketcap.com` **[doğrulanmadı]**) izin listesine eklenmeli.
  - Mac: durum bilinmiyor. Borsa olmadığı için filtreye takılma olasılığı daha düşük, ama tahmin. Sahip onayıyla test edilir.
- **Önceden yazılacak kural:**
  - F&G **≥ 75** ("aşırı açgözlülük") iken momentum girişleri (G0/G1) yapılmaz.
  - F&G **≤ 25** iken kural yok. Yalnız rapor tabakası.
  - Ek (kural değil): tüm varyantların sonuçları F&G bandına göre tabakalı raporlanır: 0-25, 25-50, 50-75, 75-100.
- **Gerekçe:** Mekanizma, "kalabalık iyimserken momentum girişi geç kalmış girişe dönüşür". Bu, lab'ın gözlenen zirve girişleriyle uyumlu. Kanıt zayıf, ama F&G'nin maliyeti sıfır ve tabakalama tüm deneyler için bedava bir bilgi katmanı.
- **Kontrol:** V24 ↔ V24+S1.
- **Dürüst uyarı:** Endeks günlük. 2 haftalık bir pencerede ≥75 bandı hiç görülmeyebilir. O durumda varyant vetosuz kopyasıyla birebir aynıdır ve bilgi üretmez. Bu, sonuç değil, "test edilemedi" diye raporlanır.

### 9.6 Sahibin izin vermesi gereken host'lar (özet)

| Host | Öneri | Bulut | Mac | Anahtar |
|---|---|---|---|---|
| (yok) | T1, K1, O1 | — | — | — |
| `api.hyperliquid.xyz` | D1 | İzin listesi | Onaylı tek test | Yok |
| `api.alternative.me` | S1 | İzin listesi | Onaylı tek test | Yok |
| `pro-api.coinmarketcap.com` (keyless `/public-api` yolu; host **[doğrulanmadı]**) | S1 yedeği, Altcoin Season | İzin listesi | Onaylı tek test | Yok |
| `scanner.tradingview.com` (mevcut) | CRYPTOCAP, OI, Coinbase ve Upbit fiyatları (§10) | Zaten izinli | Zaten erişilebilir | Yok. **TOS 12(a) riski büyür**, karar sahibin |
| `www.deribit.com` | DVOL (ileride) | İzin listesi (ABD IP kısıtı olabilir) | Borsa; filtreye takılabilir | Yok |
| `api.coinalyze.net`, `cryptopanic.com` | Likidasyon, tahmini funding, haber | — | — | **Var: kural 1 yorumu gerekir** |

---

## 10. Deneysel: kanıtı zayıf ama denemeye değer 5 fikir

Bunlar DENEMELER'in "bilgi ve deney dengesi" ilkesine göre seçildi: mekanizması mantıklı, literatürde zayıf ya da tartışmalı, biri
literatürle çelişiyor. Hepsi gölge defterde ve küçük boyutla, rastgele kontrolle birlikte koşulur. Her biri DSR'deki N sayısını artırır;
bu bedel bilinçli olarak ödeniyor.

### X1: yuvarlak sayı stop avı geri dönüşü
- **Kanıt:** **[zayıf]**. Kümelenme hakemli (Urquhart 2017). Stop kaskadı mekanizması döviz piyasasında hakemli (Osler **[doğrulanmadı]**). Kriptoda işlem kanıtı yok; SMC anlatısı önceki raporda zayıf.
- **Neden denemeye değer:**
  - Lab'ın girişleri fiyat kovalıyor. Bu fikir tam tersine "aşırı uzamış bir fitilin geri dönüşüne" giriyor.
  - Geri dönüşün çok kısa sürede (dakikalar) teyit edilmesi, hızlı karar isteğine uyuyor.
  - Stop mesafesi doğal: fitil dibi.
- **Kural taslağı:**
  - Yuvarlak seviye: paritenin fiyat ölçeğinde ilk iki anlamlı basamağı biten seviye (ör. 0,1200; 2,50; 100).
  - Fiyat son 15 dk içinde seviyenin **%0,3'ten fazla altına** sarkmış ve **5 dk içinde** seviyenin üstüne dönmüşse al.
  - Hedef +%0,8; stop, fitil dibinin %0,2 altı; 60 dk zaman stopu.
- **Ucuz canlı test:** Mevcut akış, `low|1` alanı (wickline/altyapı ajanının 1 dk mum kaydı) ve B3 broker. Yeni host yok. Kontrol: R0 rastgele + aynı çıkış.

### X2: negatif funding sıkışması (literatürle çelişen)
- **Kanıt:** **[ters]**. Ham funding yön vermiyor (BitMEX: kontraryen isabet yazı-tura düzeyinde). K33'ün "kalıcı negatif funding dip işaretidir" görüşü sell-side ve doğrulanmadı.
- **Neden denemeye değer:**
  - Spot'ta yalnız long olabiliyoruz. Negatif funding, kısa pozisyon kalabalığı demek ve sıkışma (short squeeze) mekanizması fiziksel.
  - BitMEX testi BTC'de ve 8 saatlik ufukta. Altcoinlerde ve saatlik ufukta, fiyat yukarı dönmeye başladığı anla birleştirildiğinde test edilmemiş.
  - D1 (kalabalık long vetosu) ile simetrik olduğu için aynı veriyle bedavaya gelir.
- **Kural taslağı:**
  - Hyperliquid saatlik funding **≤ −%0,005** **ve** `change|15 > 0` **ve** `change|60 < 0` ise al.
  - +%1 hedef, −%1 stop, 2 saat.
- **Ucuz canlı test:** D1 ile aynı sorgu. Kontrol: aynı paritelerde funding koşulu olmadan aynı fiyat koşulu (yani funding'in katkısı ayrıştırılır).

### X3: Kore talebi öncülüğü (Upbit KRW primi, coin bazında)
- **Kanıt:** **[zayıf]**. BTC kimchi priminin seviyesi ileri getiriyle ~0 korelasyonlu. İşaret değişimleri küçük ve belirtilmemiş bir örneklemde %67 isabet. Coin bazında kısa ufuk kanıtı yok.
- **Neden denemeye değer:**
  - Kore perakende akışı altcoinlerde ayrı bir talep kaynağı ve sermaye kontrolü arbitrajı yavaşlatıyor (Makarov & Schoar). Yani bilgi bir süre Upbit'te "sıkışıp" kalabilir.
  - Upbit listeleme pompaları yaygın bir anekdot.
  - Lab'ın verisinden tamamen bağımsız bir talep sinyali.
- **Kural taslağı:**
  - Prim = Upbit KRW fiyatı / (Binance USDT fiyatı × USDKRW) − 1.
  - Primi son 15 dk'da **+%1'den fazla açılan** paritede, Binance fiyatı da `change|15 > 0` ise al. 30 dk zaman stopu, −%1 stop.
- **Ucuz canlı test:** TradingView `UPBIT:` sembolleri ve kur (mevcut host; alan ve sembol adları doğrulanmalı; TOS riski) ya da anahtarsız Upbit herkese açık API (Mac erişimi bilinmiyor). Kontrol: rastgele giriş + aynı çıkış.

### X4: çeyrek saat akış yönü
- **Kanıt:** **[zayıf]**. Ön baskı ve brüt kazanç dakikalık ufukta komisyonun onda biri. 4-12 saatlik bulgu örtüşen pencerelerle elde edilmiş.
- **Neden denemeye değer:**
  - Saat başı, algoritmaların toplu iş yaptığı zaman. Bu, yapısal ve tekrarlayan bir olay.
  - Kısa ufuk kârsız, ama yazarların uzun ufuk bulgusu lab'ın tutma süresine (saatler) uyuyor.
  - Hiç veri maliyeti yok.
- **Kural taslağı:**
  - Her saat başı (:00) sonrası ilk tam 1 dakikada `change|1 > +%0,3` **ve** `volume|1 ≥ 3 ×` son 60 dakikanın 1 dk ortalaması olan paritede, :02'de al.
  - 4 saat zaman stopu, −%2 felaket stopu.
- **Ucuz canlı test:** Mevcut alanlar (`volume|1` altyapıya ekleniyor). Kontrol: aynı koşulun saat başı **olmayan** rastgele dakikalardaki kopyası. Bu, "saat başı" etkisini "hacim patlaması" etkisinden ayırır.

### X5: Coinbase primi yön filtresi (ABD seansı)
- **Kanıt:** **[zayıf]**. Uygulayıcı grafikleri; bir analizde işaret değişimi sonrası getiri yatay ve isabet ~%55. Hakemli kısa ufuk testi yok.
- **Neden denemeye değer:**
  - ABD seansında kurumsal spot talebinin en doğrudan vekili.
  - BTC'nin altcoinlere ~1 dk öncülüğü zaten biliniyor; ABD talebi o öncülüğün nedeni olabilir.
  - Mevcut hosttan hesaplanabiliyor.
- **Kural taslağı:**
  - Prim = `COINBASE:BTCUSD` / (`BINANCE:BTCUSDT` × `COINBASE:USDTUSD`) − 1.
  - 30 dk ortalaması **> +%0,05** ise, yalnız 13:30-20:00 UTC arasında momentum girişlerine (G1) izin verilir. Diğer saatlerde ve negatif primde G1 girişi yok.
- **Ucuz canlı test:** Mevcut host (üç sembol). Kontrol: aynı G1 + yalnız saat koşulu (prim koşulu olmadan). Bu, primin katkısını seans etkisinden ayırır.

**Neden bunlar, neden "pompaya bin" değil:** Pompanın ilk dakikalarına binmek de literatürle çelişen bir fikir olurdu. Ancak lab'ın
10-60 saniyelik kotasyon tazeliğinde fiziksel olarak uygulanamaz; test edilen şey veri gecikmesi olur, fikir değil. Bu yüzden listeye alınmadı.

---

## 11. Açık kalanlar ve doğrulanmamış noktalar

- **Kural 1 yorumu** (anahtarlı ücretsiz veri servisleri) sahipte. Bu, Coinalyze (tahmini funding, birleşik likidasyon) ve CryptoPanic'in kullanılıp kullanılamayacağını belirler.
- Mac'ten erişim durumu bilinmiyor: Hyperliquid, alternative.me, CoinMarketCap, Deribit, Upbit, Coinbase herkese açık API. Sahip onayıyla tek salt okunur test gerekir; bu belgede yapılmadı.
- TradingView tarayıcısında CRYPTOCAP, OI ve Upbit/Coinbase sembollerinin **alan ve sembol adları doğrulanmadı**. Eklenmeleri TOS 12(a) riskini büyütür.
- Kısa ufukta (saatlik) şu konularda **hakemli kanıt bulunamadı:** OI, likidasyon sonrası tepki büyüklüğü, BTC.D/USDT.D, Coinbase primi, coin bazında funding.
- alternative.me ve CMC F&G'nin güncelleme sıklığı, CryptoPanic planları ve Google Trends API alfa koşulları birincil kaynaktan okunamadı.
- Monitoring Tag çalışmasının büyüklük rakamları okunamadı (yalnız özet).
- Osler (stop kaskadı), Liu & Tsyvinski (dikkat) ve Griffin & Shams'ın ayrıntıları bu oturumda okunmadı.
- 2026-12-12'deki araştırma, kullanım sınırı nedeniyle 3 gün kesildi. 2026-12-15'te birkaç ek belge okunarak tamamlandı.

## Kaynaklar (bu belgeye özgü, önceki notlardakiler hariç)
- Cavalheiro, Vieira & Thue (2024), F&G Granger: [IDEAS](https://ideas.repec.org/a/eme/rbfpps/rbf-08-2023-0224.html)
- CMC Keyless Public API: [CMC](https://coinmarketcap.com/api/documentation/pro-api-reference/keyless-public-api)
- LunarCrush ücretsiz API: [LunarCrush](https://lunarcrush.com/support/is-there-a-free-version-of-the-api)
- Santiment planları: [Santiment Academy](https://academy.santiment.net/products-and-plans/sanapi-plans)
- Google Trends API (alfa): [Google Search Central](https://developers.google.com/search/blog/2025/07/trends-api)
- Coinalyze API: [api.coinalyze.net/v1/doc](https://api.coinalyze.net/v1/doc)
- Deribit DVOL: [Deribit docs](https://docs.deribit.com/api-reference/market-data/public-get_volatility_index_data)
- Hyperliquid info endpoint: [Hyperliquid docs](https://hyperliquid.gitbook.io/Hyperliquid-docs/for-developers/api/info-endpoint/perpetuals)
- TradingView OI: [TradingView](https://www.tradingview.com/support/solutions/43000762388-understanding-crypto-open-interest/); CRYPTOCAP: [TradingView](https://www.tradingview.com/support/solutions/43000550480-where-do-i-find-crypto-market-capitalization-and-dominance/)
- 10 Ekim 2025 çöküşü: [CoinGecko](https://www.coingecko.com/learn/october-10-crypto-crash-explained)
- Lyons & Viswanath-Natraj, stablecoin arzı: [CEPR VoxEU](https://cepr.org/voxeu/columns/stable-coins-dont-inflate-crypto-markets); CrossTower: [Blockworks](https://blockworks.co/news/crosstower-research-tether-mints-follow-strong-price-action); Griffin & Shams: [SSRN](https://papers.ssrn.com/abstract=3195066)
- Philadelphia Fed WP 26-42, balinalar: [PDF](https://www.philadelphiafed.org/-/media/FRBP/Assets/working-papers/2026/wp26-42.pdf); Herremans & Low: [arXiv 2211.08281](https://arxiv.org/abs/2211.08281)
- Whale Alert fiyatları: [dev.to](https://dev.to/deepbluealpha/whale-alert-api-pricing-breakdown-2995-to-699mo-and-the-free-alternatives-most-developers-240h)
- Coinbase/Kimchi primi: [CryptoSlate](https://cryptoslate.com/does-thes-kimchi-premium-still-front-run-btc/); [CryptoQuant](https://cryptoquant.com/asset/btc/chart/market-indicator/coinbase-premium-index); Makarov & Schoar: [NBER w24877](https://www.nber.org/system/files/working_papers/w24877/w24877.pdf)
- Altcoin Season: [CMC](https://coinmarketcap.com/charts/altcoin-season-index/)
- Monitoring Tag: [Research Square rs-11588547](https://www.researchsquare.com/article/rs-11588547)
- Keyrock kilit açılışları: [Keyrock](https://keyrock.com/from-locked-to-liquidity-what-16000-token-unlocks-teach-us/)
- Benigno & Rosa, Bitcoin–makro: [NY Fed SR 1052](https://www.newyorkfed.org/medialibrary/media/research/staff_reports/sr1052.pdf)
- Kim & Hansen, çeyrek saat etkisi: [CryptoSlate özeti](https://cryptoslate.com/the-invisible-opening-bell-inside-cryptos-endless-trading-day/)
- Pump-and-dump: [La Morgia vd. arXiv 2105.00733](https://arxiv.org/abs/2105.00733); [Bolz vd. arXiv 2412.18848](https://arxiv.org/html/2412.18848v2)
- Wash trading: [Cong vd. NBER w30783](https://nber.org/papers/w30783)
- Fiyat kümelenmesi: [Urquhart 2017](https://ideas.repec.org/a/eee/ecolet/v159y2017icp145-148.html); [Financial Innovation 2022](https://ideas.repec.org/a/spr/fininn/v8y2022i1d10.1186_s40854-021-00307-4.html)
- Listeleme etkisi: [Yahoo/"Binance effect"](https://malaysia.news.yahoo.com/binance-effect-means-41-price-173526978.html)
