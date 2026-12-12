# wickline incelemesi ve projeye katkısı

Hazırlanma: 2026-12-12 (İstanbul). Yöntem: yalnız kod ve belge okuma. Kod çalıştırılmadı, borsa ya da veri uç noktalarına bağlantı denenmedi.
- İncelenen sürüm: [keptaduona/wickline](https://github.com/keptaduona/wickline), sürüm 0.1.24, commit `131938adf0bf` (2026-12-10 21:21 UTC). Sığ klon: `/tmp/oss/wickline`.
- Karşılaştırma için okunanlar: [nardew/talipp](https://github.com/nardew/talipp) (`/tmp/oss/talipp`, son commit 2025-09-09) ve [FirazOztrk/kandil](https://github.com/FirazOztrk/kandil) (`/tmp/oss/kandil`; yalnız uç noktaları tarandı).
- Diğer projeler için yalnız GitHub arama meta verisi kullanıldı. Bu oturumda `gh api repos/...` engelliydi; arama API'si ve `git clone` çalıştı.
- Satır numaraları yukarıdaki commit'e aittir.

---

## 0. Kısa sonuç

1. **wickline bir grafik uygulaması, veri sağlayıcısı değil.** Bütün kripto verisini doğrudan global borsaların herkese açık API'lerinden alıyor: Binance, Binance Futures, Coinbase, Bybit ve OKX.
   - Bu borsalar ya bulutta 451 veriyor ya da kullanıcının Mac'inde "connection reset" ile kesiliyor (Binance ve OKX ölçüldü; Bybit global ve Coinbase ölçülmedi).
   - Dolayısıyla **TradingView tarayıcısının yerine geçebilecek yeni ve yasal bir kaynak getirmiyor.**
   - Uygulamadaki "Network proxy" özelliği, CLAUDE.md kural 3 gereği kullanılmamalı.
2. **Asıl değeri gösterge formüllerinde.** `public/js/indicators.js` (1.805 satır), Pine Script'teki `ta.*` tanımlarıyla birebir uyumlu ve bağımlılıksız bir referans. SMA tohumlu EMA/RMA, Wilder RSI ve ATR, popülasyon std'li BB, Pine'daki DMI/ADX aynen var.
   - Lab'ın okuduğu TradingView alanları da bu tanımlarla hesaplanıyor. Bu yüzden wickline formülleri, "TV alanlarından bağımsız kendi gösterge motorumuz" için iyi bir **TV-uyumlu referans**.
   - Testleri yalnız özellik testi; TradingView'a karşı sayısal referans yok.
3. **ATLAS ile TV/Pine arasında beş somut fark var:** RSI-SMA (Cutler), örneklem std'li BB (ddof=1, bantlar %2,6 daha geniş), pandas `ewm` tohumlaması, düz piyasada RSI 0'a karşı 100 ve açık mum.
   - RSI farkı `atlas_bilgi_birikimi.md`'de zaten biliniyor. BB'deki ddof ve düz piyasa uç durumu bu raporda yeni tespit edildi.
4. **Canlı akış tasarımında alınacak birkaç desen var:**
   - Üstel geri çekilmeli yeniden bağlanma (1 s'den başlayıp 15 s'ye kadar) ve ana makine rotasyonu.
   - Yeniden bağlanınca kaçan mumları REST'ten tamamlama.
   - İşlemden kurulan mumu 30 sn'de bir resmi mumla uzlaştırma.
   - Boşluk algılayıp geçmişi baştan yükleme.
   - 429/418'de `Retry-After`'a uyma.
   - Ping'i 20 sn'de bir gönderme.
5. **Pano olarak doğrudan kullanılamaz.** Betikler kum havuzunda çalışıyor ve ağa erişemiyor; dışarıdan veri kaynağı eklemek de yok. Mac'te kripto grafikleri de muhtemelen açılmaz, çünkü kaynak borsalar kesik.
   - Uyarlamak yerine, aynı grafik kütüphanesiyle (TradingView Lightweight Charts, Apache-2.0) lab'ın kendi kayıtlarını gösteren küçük bir yerel sayfa yazmak daha ucuz.
6. **Lisans uygun.** wickline MIT, içine gömülü grafik kütüphanesi Apache-2.0 (atıf şartlı), talipp MIT.
   - Formülleri Python'a uyarlamak sorunsuz; MIT bildirimi korunursa kod kopyalamak da serbest.
   - GPL-3.0 projeler (degenview, OpenPineScript) yalnız referans alınmalı, kodları kopyalanmamalı.

---

## 1. wickline nedir?

- **Tanım:** Ücretsiz ve açık kaynak bir grafik platformu. Electron masaüstü uygulaması olarak ya da statik site (`public/`) olarak çalışıyor. Hesap, API anahtarı ve abonelik istemiyor ([README](https://github.com/keptaduona/wickline/blob/131938adf0bf/README.md)).
- **Durum:** 2026-12-12 itibarıyla 496 yıldız, MIT lisanslı, Node ≥ 22. Tek bakımcı ve onaylayıcı `keptaduona` (README "Code signing policy"). Windows sürümleri henüz imzasız.
- **Bağımlılıklar:** Çalışma zamanında yalnız `electron-updater` ve `undici`. Grafik kütüphanesi `public/vendor/lightweight-charts.mjs` olarak gömülü, derleme adımı yok.
- **Özellikler:**
  - 1-8 grafiklik yerleşim, her zaman dilimi (2m, 45m, 3H…), 100 yerleşik gösterge.
  - JavaScript ile kullanıcı göstergesi ve stratejisi yazma, backtest ("Strategy Tester").
  - Bar replay, kağıt işlem (100.000 $ simüle hesap), fiyat alarmları, çizim araçları, topluluk betik kütüphanesi.
  - Hisse senedi tarayıcısı, ısı haritası, opsiyon zinciri, haber ve takvim.
- **Gizlilik:** Telemetri yok (README "Privacy").

### 1.1 Mimari

```
Electron (desktop/main.mjs) → pencere: http://127.0.0.1:41573
  public/ (statik web uygulaması, derlemesiz ES modülleri)
    datafeed.js            Binance, Binance Futures, Coinbase: REST geçmiş + WebSocket canlı
    crypto-exchanges.js    Bybit, OKX: aynı arayüz (bağdaştırıcı tablosu)
    chart-view.js          tek grafik: işlemden mum kurma, resmi mumla uzlaştırma, göstergeler, çizim
    indicators.js          tüm gösterge matematiği (betiklere `ta` olarak da açık)
    backtest.js            bar bar backtest motoru;  paper.js  kağıt hesap
    script-worker.js       kullanıcı betikleri: Web Worker, ağ/depolama API'leri silinmiş, 3 sn süre sınırı
  server.mjs + lib/        isteğe bağlı yerel sunucu: Yahoo/Nasdaq aktarımı, haber, takvim,
                           indirilmiş geçmiş (data.binance.vision, Alpaca), CoinMarketCap
```

- **Kripto verisinin yolu:** Kripto verisi tarayıcı tarafında, doğrudan borsadan geliyor; sunucu yalnız hisse, haber ve geçmiş arşivi için. Sunucu varsayılan olarak `127.0.0.1`'e bağlanıyor ([server.mjs:39](https://github.com/keptaduona/wickline/blob/131938adf0bf/server.mjs#L39)) ama CORS `*` açık ([server.mjs:1310](https://github.com/keptaduona/wickline/blob/131938adf0bf/server.mjs#L1310)).

---

## 2. Veri kaynakları

### 2.1 Kripto uç noktaları (koddan)

| Kaynak | Uç noktalar | Anahtar | Resmi/belgeli mi | Bizim lab için durum |
|---|---|---|---|---|
| Binance spot | REST: önce `data-api.binance.vision`, sonra `api.binance.com`. WS: önce `data-stream.binance.vision`, sonra `stream.binance.com:9443` ([datafeed.js:86-98](https://github.com/keptaduona/wickline/blob/131938adf0bf/public/js/datafeed.js#L86-L98)). Akışlar: `<sym>@kline_<i>` ve `<sym>@aggTrade`; liste için `<sym>@miniTicker` | Yok | Evet. `*.binance.vision`, Binance'in belgelediği "yalnız piyasa verisi" adresleri (bkz. `veri_kaynaklari_ve_borsalar.md` §3.1) | Bulut: `api.binance.com` 451. Mac: "connection reset". `data-api.binance.vision`'a 451 alınan yerden geçmek kural 3'teki "ayna veya başka yollar" kapsamına girebilir; **önerilmez, karar sahibin.** wickline bu adresi ilk sıraya koyuyor, yani uygulamayı açmak bile bu yolu dener |
| Binance Futures | `fapi.binance.com`, `wss://fstream.binance.com/market` | Yok | Evet | Kapsam dışı (spot araştırması) |
| Coinbase | `api.exchange.coinbase.com`, `wss://ws-feed.exchange.coinbase.com` ([datafeed.js:382-383](https://github.com/keptaduona/wickline/blob/131938adf0bf/public/js/datafeed.js#L382-L383)) | Yok | Evet (Coinbase Exchange herkese açık API) | Farklı borsa, USD pariteleri, Binance top-100 USDT ile birebir eşleşmiyor. Bulutta (ABD) yasal ve erişilebilir olması beklenir **[doğrulanmadı]**, ama bulut süreci tur bitince ölüyor. Mac'te Türk Telekom filtresinin Coinbase'i de kestiği bildirilmişti (Nomad Istanbul) |
| Bybit global | `api.bybit.com`, `api.bytick.com`; WS `stream.bybit.com`, `stream.bytick.com` ([crypto-exchanges.js:49-52](https://github.com/keptaduona/wickline/blob/131938adf0bf/public/js/crypto-exchanges.js#L49-L52)) | Yok | Evet (v5) | README'ye göre ABD'de erişilemiyor. Mac'ten ölçülmedi. **Bybit TR** (`api.bybit.tr`) aynı v5 şemasını kullanıyor, yani bu bağdaştırıcı yalnız ana makine değiştirilerek oraya uyarlanabilir. Ancak GUNLUK'a göre Bybit TR spot'ta yalnız 3 TRY paritesi var, USDT yok; pratik değeri düşük |
| OKX | `www.okx.com`, `aws.okx.com`; WS `ws.okx.com:8443/ws/v5/public` | Yok | Evet (v5) | Mac'te reset (GUNLUK) |
| Binance arşivi | `data.binance.vision/data/spot/monthly/klines/...zip`, ayrıca `.CHECKSUM` ile SHA-256 doğrulaması ([history-sources.mjs:43-50, 143-145](https://github.com/keptaduona/wickline/blob/131938adf0bf/lib/history-sources.mjs#L43-L50)) | Yok | Evet (herkese açık arşiv) | Buluttan erişilebilir (GUNLUK). Yalnız **bir kerelik keşif** için kullanılabilir (kural 2). Sağlama toplamı doğrulama deseni alınmaya değer |
| CoinGecko | `api.coingecko.com/api/v3/coins/markets` (anahtarsız, ısı haritası) | Yok | Belgeli herkese açık API | Top-100 evreninin piyasa değerine göre sıralanması için TV'nin `coin/scan` çağrısının yerine geçebilir. Ücretsiz planın güncel koşulları ve anahtar zorunluluğu **[doğrulanmadı]** |
| CoinMarketCap | `api.coinmarketcap.com/data-api/v3` | Yok | **Hayır.** README de "web sitesinin kullandığı, belgelenmemiş uç nokta" diyor | Kullanılmamalı (TV tarayıcısıyla aynı risk sınıfı) |
| Binance "bapi" | `www.binance.com/bapi/asset/...` ([heatmap-markets.mjs:469](https://github.com/keptaduona/wickline/blob/131938adf0bf/lib/heatmap-markets.mjs#L469)) | Yok | Hayır (iç uç nokta) | Kullanılmamalı |
| Yahoo | `query1/2.finance.yahoo.com`, `streamer.finance.yahoo.com` | Yok | Hayır. README: "unofficial, undocumented" | Kullanılmamalı |

**Kullanım koşulları:** wickline borsaların kullanım koşullarını tartışmıyor. Yalnız Yahoo ve CoinMarketCap için "resmi değil" uyarısı var. Borsa piyasa verisi koşullarının (yeniden dağıtım, ticari kullanım) bu araştırmada okunması mümkün olmadı (ağ yalnız GitHub'a açık) **[doğrulanmadı]**.

**Karşılaştırma:** [kandil](https://github.com/FirazOztrk/kandil) (MIT, Tauri) da aynı Binance uç noktalarını kullanıyor; Türk borsası (BtcTurk, Binance TR, Paribu) desteği yok.

### 2.2 Sonuç: TradingView tarayıcısının yerini alabilir mi?

Hayır, mevcut kısıtlarla alamaz:
- Kaynakların hepsi bulutta (451) ya da Mac'te (reset) erişilemeyen global borsalar.
- Erişilebilen iki kaynak hedef piyasayı temsil etmiyor. `api.binance.me` (Binance TR) yalnız TRY paritesi sunuyor; Bybit TR'de USDT yok.
- wickline'ın sunduğu tek "çözüm" vekil sunucu, o da kural 3 dışında kalıyor.
- Bu, `veri_kaynaklari_ve_borsalar.md`'nin sonucunu değiştirmiyor.

Yine de dolaylı iki katkı var:
1. Bybit v5 bağdaştırıcısı ([crypto-exchanges.js:72-107](https://github.com/keptaduona/wickline/blob/131938adf0bf/public/js/crypto-exchanges.js#L72-L107)), Binance tarzı bağdaştırıcı ve Binance TR'nin Binance-benzeri REST'i için tasarım şablonu olabilir. Bu, Mac'te "erişilebilir, yerli, belgeli" bir kaynağa geçiş günü gelirse işe yarar.
2. Evren sıralaması (piyasa değeri ilk 100) belgeli bir API'den (CoinGecko) alınabilir. Böylece TV'ye bağımlılık bir çağrı azalır; fiyat ve gösterge bağımlılığı sürer.

### 2.3 Canlı akış tasarımı (alınacak desenler)

| Desen | Nerede | Lab'a karşılığı |
|---|---|---|
| Birleşik akış: `kline_<i>` (yaklaşık 2 sn'de bir resmi mum) + `aggTrade` (her işlem) | [datafeed.js:310-369](https://github.com/keptaduona/wickline/blob/131938adf0bf/public/js/datafeed.js#L310-L369) | Yeni kaynakta "resmi mum + işlem" ikilisi, bayat bid/ask sorununun ilacı |
| Yeniden bağlanma: `min(1000·2^n, 15000)` ms, her kopuşta sıradaki ana makine; başarılı açılışta sayaç sıfırlanıyor | aynı yer, satır 358-365 | lab'da kopuşlar `gaps.jsonl` ile izleniyor; aynı üstel geri çekilme stdlib ile kolay |
| Yeniden bağlanınca kaçan mumları REST'ten "tohumlama"; başarısızsa 2 s'den 60 s'ye geri çekilme | satır 318-335 | 8,7 saatlik gece boşluğu gibi durumlarda göstergenin bozulmaması için şart |
| İşlemden mum kurma: işlem zamanını kovaya koy; aynı kovadaysa H/L/C/V güncelle, yeni kovaysa yeni bar; bir bardan eski işlem bayat sayılıp atılıyor | [chart-view.js:2160-2180](https://github.com/keptaduona/wickline/blob/131938adf0bf/public/js/chart-view.js#L2160-L2180) | Kendi mum kurucumuzun çekirdeği (yaklaşık 20 satır) |
| Resmi mumla uzlaştırma: işlemden kurulan kuyruk resmi mumla uyuşmuyorsa resmi kuyruk alınıyor; ilk yeni bar `max(10 gün, 50 bar)`'dan uzaksa geçmiş baştan yükleniyor | [chart-view.js:2182-2215](https://github.com/keptaduona/wickline/blob/131938adf0bf/public/js/chart-view.js#L2182-L2215) | Mumlarımız "kendi kurduğumuz" ile "borsanın resmi" olarak ayrı etiketlenmeli; strateji yalnız ikisinin uzlaştığı mumu kullanmalı |
| Bybit/OKX'te resmi mum 30 sn'de bir REST'ten yeniden çekiliyor; ping 20 sn'de bir | [crypto-exchanges.js:232-270](https://github.com/keptaduona/wickline/blob/131938adf0bf/public/js/crypto-exchanges.js#L232-L270) | Aynı |
| Hız sınırı: 429/418'de `Retry-After` kadar, yoksa 30 s / 120 s o piyasaya hiç istek yok; 400'de diğer ana makine denenmiyor | [datafeed.js:100-126](https://github.com/keptaduona/wickline/blob/131938adf0bf/public/js/datafeed.js#L100-L126) | 418 IP yasağıdır. Lab yeni kaynağa geçerken bu kural baştan konmalı |
| Çok sembollü fiyat listesi: tek WS'te `@miniTicker` akışları; Bybit spot'ta bir abone mesajında en çok 10 konu | datafeed.js:1085-1105, crypto-exchanges.js:86-91 | Top-100 için tek bağlantı ve parça parça abonelik |
| Yerel olmayan zaman dilimleri (10m, 45m) küçük mumlardan UTC ızgarasında, gün başında sıfırlanarak üretiliyor | `timeframes.js` (`aggregateUtc`, `utcBucket`) | 15m/1h/4h'yi 1m'den kendimiz üretebiliriz |

---

## 3. Gösterge kütüphanesi

### 3.1 Kapsam

- **Sayı:** 100 yerleşik gösterge, 9 kategori (liste README'de).
- **Betik API'si:** `ta.*` altında yaklaşık 90 fonksiyon.
- **Kodlama:** Hepsi saf JS ve dizi tabanlı. Her `calc(bars, params)` barlarla 1:1 hizalı dizi döndürüyor; değer olmayan yer NaN. Artımlı değil: her güncellemede tüm dizi yeniden hesaplanıyor.

### 3.2 Çekirdek formüller ve TV/Pine uyumu

| Gösterge | wickline ([indicators.js](https://github.com/keptaduona/wickline/blob/131938adf0bf/public/js/indicators.js)) | Pine/TV ile |
|---|---|---|
| SMA | kayan toplam; NaN görünce pencere sıfırlanıyor (36-47) | aynı |
| EMA | ilk `len` değerin SMA'sıyla tohumlanıyor, α=2/(n+1) (50-65) | aynı (Pine `ta.ema`) |
| RMA | `ema(src, len, 1/len)` (67) | aynı (Pine `ta.rma`) |
| RSI | kazanç ve kayıp için RMA; `al==0 → 100` (217-222) | aynı. TV'nin `RSI\|tf` alanı da Wilder RSI |
| MACD | EMA12 − EMA26, sinyal EMA9 (224-229) | aynı |
| BB | SMA20 ± 2·**popülasyon** std (`sq/len − mean²`) (97-107, 231-234) | aynı (Pine `ta.stdev` varsayılanı sapmalı, yani ddof=0) |
| TR / ATR | ilk barda H−L; ATR = RMA(TR) (253-261) | aynı |
| DMI/ADX | +DM/−DM kuralı, TR ve DM'ler RMA ile; `dx = |p−m|/(p+m veya 1)`; ADX = 100·RMA(dx) (281-297) | Pine `ta.dmi` örneğiyle aynı |

- **Testler:** [test/indicators.test.mjs](https://github.com/keptaduona/wickline/blob/131938adf0bf/test/indicators.test.mjs) yalnız özellik testi yapıyor: düz yükselişte RSI=100, 0-100 aralığı, ATR>0, her göstergenin çalışması.
  - **TradingView'dan alınmış sayısal referans değer yok.** "Doğru" iddiası Pine tanımlarına sadakatten geliyor, ölçülmüş değil.
  - TV'ye karşı doğrulandığını söyleyen proje [OpenPineScript](https://github.com/be-thomas/OpenPineScript) (GPL-3.0; açıklama: "verified against TradingView"). Kodu okunmadı.

### 3.3 ATLAS ile karşılaştırma (`/home/claude/atlas/src/atlas.py`)

| Konu | ATLAS | TV/Pine (= wickline) | Etki |
|---|---|---|---|
| RSI yöntemi | `make_features(rsi_method="sma")` → `_rsi(..., "sma")`: kazanç ve kayıp için 14 barlık **SMA** (Cutler) (6682-6716, 8130). UI açıklaması "Paribu uyumlu" | Wilder (RMA) | Bilinen (`atlas_bilgi_birikimi.md` #3): eşik 75'te farklı anlarda tetiklenir. TV alanıyla sadık ATLAS RSI'ı **elde edilemez**; kendi mumumuzdan hesaplamak gerekir |
| RSI, düz pencere | `rs = up/(down+1e-12)`: kazanç ve kayıp 0 ise RSI = **0** | Pine: `down==0 → 100` | **Yeni.** Düz geçen 14 bar (ince paritede 1m/5m'de olası) ATLAS'ta RSI=0 ("aşırı satım"), TV'de 100 verir. Sadık motorda ATLAS davranışı aynen korunmalı, TV ile karşılaştırmada bu barlar ayrıca etiketlenmeli |
| BB std | `series.rolling(20).std()` → pandas varsayılanı **ddof=1** (örneklem) (9839-9846, 8184-8189) | ddof=0 | **Yeni.** ATLAS bantları her zaman √(20/19) ≈ **1,026 kat** (%2,6) daha geniş. Lab'daki `BB.upper\|15`/`BB.lower\|15` (TV) ATLAS bantlarından dar, yani TV alanıyla kırılım ve dokunuş daha sık tetiklenir. Isınma farkı değil, kalıcı bir fark |
| EMA tohumu | `ewm(span, adjust=False)` ilk değerle tohumlanıyor; `min_periods` yalnız maskeliyor (3239-3240, 9829-9831) | ilk n değerin SMA'sı | Yalnız ısınmada fark var: başlangıçtaki tohum farkı (1−α)^k oranında söner. Bu farkın EMA26'da 100 bar sonra yaklaşık %0,04'ü, EMA200'de 500 bar sonra yaklaşık %0,7'si kalır. Yeterli ısınmadan sonra önemsiz |
| ATR | `tr.ewm(alpha=1/n, adjust=False)`, `min_periods` yok (6718-6721) | RMA, SMA tohumlu | yalnız ısınma |
| DMI/ADX | Wilder α=1/n, `ewm` ilk değer tohumlu, paydaya 1e-12 (6726-6765) | aynı formül, SMA tohumlu | yalnız ısınma. ADX çift yumuşatmalı olduğu için en uzun ısınmayı o ister |
| MACD | `ema(close,12) − ema(close,26)`, sinyal `ema(...,9)`; kapanışa normalize edilip yüzde olarak (8175-8177) | aynı | yalnız ısınma ve ölçek |
| Açık mum | `include_open_candle=True` (repaint) | TV alanları da açık mumla hesaplanıyor | tutarlı |

**Sonuç:** wickline (ve talipp), "TV'nin verdiği sayıyı kendimiz üretelim" amacı için doğru referans. "ATLAS'ın verdiği sayıyı üretelim" amacı için ise referans ATLAS'ın kendisi olmalı. Kendi motorumuz iki ayrı ve açıkça adlandırılmış ailede yazılmalı:
- `tv_uyumlu`: Wilder RSI, ddof=0, SMA tohum.
- `atlas_sadik`: RSI-SMA, ddof=1, `ewm` ilk değer tohumu, `+1e-12` davranışları.

Böylece V25 "Sadık ATLAS" TV alanlarına bağlı kalmadan doğru hesaplanabilir.

### 3.4 Lab'ı TV alanlarından bağımsız kılmak: motor için referans

- **Mum kaynağı asıl darboğaz.** Motor ancak bir OHLCV akışı varsa işe yarar. Yeni kaynak hazır olana kadar geçici yol: TV'nin `open|1, high|1, low|1, close|1, volume|1` alanlarından 1 dk mumları kaydedip 15m/1h/4h'yi `aggregateUtc` mantığıyla kendimiz üretmek.
  - Bu, TV'ye bağımlılığı "gösterge"den "ham mum"a indirir; kaynak değişince yalnız mum katmanı değişir.
  - Kullanım koşulu riski aynen sürer (`veri_kaynaklari_ve_borsalar.md` §4.1).
- **Isınma sorunu (sahibin kararı gerekiyor):**
  - 4h RSI için yaklaşık 150 bar = 25 gün canlı kayıt gerekiyor. ADX(14) için en az 100-150 bar öneriliyor; bu değer önceden sabitlenir, ayarlanmaz.
  - Isınmayı geçmiş mumlarla (ör. `data.binance.vision`) yapmak parametre ayarı değil, yalnız durum başlatma. Yine de kural 2'deki "stratejiler yalnızca canlı akıştan karar verir" ifadesiyle çatışabilir. **Önerilen yorum** (2026-12-12 öğrenen varyant kararına benzer): göstergeler geçmiş mumla yalnız ısıtılır, hiçbir eşik veya parametre geçmişe bakılarak seçilmez. Bu yorum DENEMELER.md'ye yazılmalı.
- **Doğrulama:** TV-uyumlu motor, lab'ın zaten kaydettiği TV alanlarıyla (RSI|15, ADX|60, BB|15…) canlıda karşılaştırılır; sapma dağılımı raporlanır. Bu, hem motorun hem de 1 dk mum kaydının sağlamasıdır. Hiçbir strateji parametresi değişmez.
- **Artımlı tasarım için en iyi model talipp** ([nardew/talipp](https://github.com/nardew/talipp), MIT, 547 yıldız):
  - Saf Python, `requirements.txt` boş, Python ≥ 3.8.
  - `add()` / `update()` / `remove()` / `purge_oldest()` API'si açık mumun (ATLAS'taki repaint) yeniden hesaplanmasına birebir uyuyor (`talipp/indicators/Indicator.py:92-222`).
  - EMA ve ADX'i SMA ile tohumluyor (Pine gibi), BB'de ddof=0. RSI tohumu küçük farklı: ilk `period−1` değişimin ortalaması.
  - 60 gösterge.
  - **Seçenek:** talipp'i `lab/` altına MIT bildirimiyle almak, ya da wickline ve talipp'i referans alarak yaklaşık 300 satırlık kendi `lab/gosterge.py`'mizi yazmak. Lab'ın "saf stdlib, az bağımlılık" ilkesine ikincisi daha uygun.

---

## 4. Strateji, backtest, kağıt işlem ve alarm

- **Backtest** (`backtest.js`, `strategy-tester.js`): Sinyal bar kapanışında okunuyor, bir sonraki barın açılışında doluyor. Stop/TP barın H/L'sine karşı kontrol ediliyor. Aynı barda ikisi birden değerse **önce stop** sayılıyor; boşlukta açılış fiyatından doluyor. Komisyon ve kayma var.
  - **Kural 2 gereği lab'da kullanılmaz.** Strateji araştırmasına katkısı yok.
- **Kağıt işlem** ([paper.js](https://github.com/keptaduona/wickline/blob/131938adf0bf/public/js/paper.js)): Son işlem fiyatına göre dolum yapıyor; bid/ask ve derinlik yok.
  - İki işlem arasında fiyat bir seviyeyi geçmişse limit kendi fiyatından, stop ise sonraki işlemden doluyor (gerçekçi kayma).
  - Replay'de yükselen mum O→L→H→C, düşen mum O→H→L→C yolunu izliyor.
  - Lab'ın B2'sinden daha az gerçekçi: B2 alışta `max(ask, close)` alıyor. Tek alınacak fikir aşağıdaki B3.
- **Alarm:** Yalnız fiyat eşiği (geçme, yukarı geçme, aşağı geçme) ve yalnız uygulama açıkken. Gösterge ve betik alarmları "Roadmap"te. Lab'a katkısı yok.
- **B3 broker fikri** (öneri 4): Lab'ın bilinen sorunu "XLM: zirve %+1,28, başabaş eşiği %+0,25 atlandı, %0,00'dan çıktı". Neden: 10 sn'lik görüntülerde fiyat basamaklı atlıyor. wickline'ın bar içi kuralı bunu kısmen çözebilir:
  - Görüntüler arası dakikanın `high|1`/`low|1` değeri bir stop veya hedef seviyesine değdiyse seviye değmiş sayılır.
  - İkisi birden değdiyse önce stop (temkinli).
  - Stop seviyesinden ya da sonraki fiyattan (hangisi kötüyse) dolum.
  - Bu yeni bir broker (B3) ve yeni kayıtlı varyantlar demek (kural 4); mevcut B1/B2 değişmez.

---

## 5. Görselleştirme: lab için pano olarak kullanılabilir mi?

- **Olduğu gibi: hayır.**
  - Grafik veri kaynakları sabit (`SOURCE:TICKER`); dışarıdan JSON veya CSV yükleme yok. `csv.js` yalnız dışa aktarım yapıyor.
  - Betikler ağ ve depolama erişimi olmayan bir Worker'da çalışıyor (README "How scripts run"); `data/canli/*.jsonl` okunamaz.
  - Mac'te Binance/OKX kesik olduğu için kripto grafikleri büyük olasılıkla boş kalır. Bunun için vekil sunucu ayarı önerilmez.
- **Uyarlama (L emek):** `datafeed.js`'e `LAB:` kaynağı ekleyip `server.mjs`'e `/api/lab/*` yolları açmak gerekir. `chart-view.js` 2.881 satır ve sıkı bağlı; fork bakımı pahalı.
- **Önerilen (M emek):** Aynı grafik kütüphanesiyle (Lightweight Charts v5, Apache-2.0, tek dosya) yerel bir `lab/pano/index.html` ve stdlib `http.server` (yalnız `127.0.0.1`).
  - **Gösterilecekler:**
    - Varyant tablosu: işlem sayısı, kazanan, toplam USDT, ortalama %.
    - Açık pozisyonlar: giriş, anlık % ve stop/hedef çizgileri.
    - Parite başına fiyat çizgisi; veri lab'ın kendi kaydı (`close`, bid/ask).
    - Giriş/çıkış işaretleri (wickline'daki `marker` deseni), boşluklar (`gaps.jsonl`), son sinyaller.
    - `heartbeat.json`'dan tazelik ışığı.
  - Yeni harici veri kaynağı gerekmiyor; rapor kuralı 5'e uygun olarak USDT ve % gösterilir.
  - wickline'dan alınabilecekler: işaret ve fiyat çizgisi kullanımı, çoklu grafik yerleşimi (`layouts.js`, saf ve test edilmiş), lejant tasarımı.
  - Lightweight Charts'ın atıf şartı (grafikteki TradingView logosu ya da bağlantı) korunmalı.

---

## 6. Lisans uyumu

| Bileşen | Lisans | Bizim için |
|---|---|---|
| wickline | MIT ([LICENSE](https://github.com/keptaduona/wickline/blob/131938adf0bf/LICENSE)) | Formülleri ve desenleri uyarlamak serbest. Kod kopyalanırsa telif ve izin bildirimi dosyaya eklenmeli |
| Lightweight Charts (gömülü) | Apache-2.0, atıf şartlı (README "License") | Pano için uygun. LICENSE/NOTICE ve grafik üstü atıf korunmalı |
| talipp | MIT | `lab/` altına alınabilir (bildirimle) |
| kandil | MIT | yalnız referans |
| degenview, OpenPineScript | GPL-3.0 | Kod kopyalanmamalı (tüm lab'ı GPL'e çeker); yalnız davranış referansı |
| quant-order-book | lisans yok | Kod kullanılamaz |

- **Veri ve kullanım koşulları:** Lisans yalnız yazılım için geçerli. Borsa ve sağlayıcıların kullanım koşulları ayrı bir konu; wickline bunları çözmüyor. Ayrıca lab'ın repoda lisans dosyası yok; repo özel kaldıkça sorun yok.

---

## 7. Benzer açık kaynak projeler (GitHub, 2026-12-12)

Yıldız ve tarihler GitHub arama API'sinden alındı. "Okundu" sütunu, kodun bu incelemede okunup okunmadığını gösterir.

| Proje | Yıldız | Lisans | Son push | Dil | Ne | Bize katkı | Okundu |
|---|---|---|---|---|---|---|---|
| [keptaduona/wickline](https://github.com/keptaduona/wickline) | 496 | MIT | 2026-12-10 | JS | Grafik, 100 gösterge, betik, backtest, kağıt işlem | Pine-uyumlu formül referansı, akış desenleri | Evet |
| [tradingview/lightweight-charts](https://github.com/tradingview/lightweight-charts) | 18.263 | Apache-2.0 | 2026-12-11 | TS | Canvas finans grafik kütüphanesi (veri yok) | Pano için kütüphane | Hayır |
| [klinecharts/KLineChart](https://github.com/klinecharts/KLineChart) | 4.384 | Apache-2.0 | 2026-11-16 | TS | Bağımlılıksız mum grafik kütüphanesi, yerleşik göstergeler | Lightweight Charts'a alternatif (atıf logosu şartı yok) **[lisans ayrıntısı doğrulanmadı]** | Hayır |
| [klinecharts/pro](https://github.com/klinecharts/pro) | 360 | Apache-2.0 | 2026-07-26 | TS | KLineChart üstüne hazır grafik arayüzü | — | Hayır |
| [nardew/talipp](https://github.com/nardew/talipp) | 547 | MIT | 2025-09-09 | Python | **Artımlı** gösterge kütüphanesi, 60 gösterge, bağımlılıksız | Kendi motorumuz için en uygun model ya da doğrudan kullanım | Evet |
| [TA-Lib/ta-lib-python](https://github.com/TA-Lib/ta-lib-python) | 12.518 | BSD-2 | 2026-12-05 | Cython | TA-Lib sarmalayıcı | Bağımsız sayısal çapraz kontrol (C kütüphanesi ister; lab'a eklenmez) | Hayır |
| [bukosabino/ta](https://github.com/bukosabino/ta) | 5.282 | MIT | 2026-03-18 | Python | pandas tabanlı TA | ATLAS v88 öncesi bunu kullanıyordu ("ta.trend.ADXIndicator ile aynı sonucu verir") | Hayır |
| [dylanpersonguy/OpenCharts](https://github.com/dylanpersonguy/OpenCharts) | 498 | MIT | 2026-11-28 | TS | Kendi sunucunda çalışan TV alternatifi (Next.js + Lightweight Charts) | wickline'a benzer | Hayır |
| [degenview/degenview](https://github.com/degenview/degenview) | 353 | GPL-3.0 | 2026-12-11 | Rust | Pine destekli TV alternatifi | Yalnız referans (GPL) | Hayır |
| [be-thomas/OpenPineScript](https://github.com/be-thomas/OpenPineScript) | 99 | GPL-3.0 | 2026-12-05 | TS | Pine v1-v6'yı yerelde çalıştırma, "TV'ye karşı doğrulanmış" | Motorumuz için test kehaneti (çıktı değerleri), kod değil | Hayır |
| [margbug01/OpenBar](https://github.com/margbug01/OpenBar) | 181 | MIT | 2026-12-11 | Go | Yerel masaüstü TV alternatifi | — | Hayır |
| [alexrichi/screener-v2](https://github.com/alexrichi/screener-v2) | 9 | MIT | 2026-12-10 | TS | Çok borsalı kripto tarayıcı (Binance, OKX, Bybit, Bitget, Hyperliquid, Coinbase), Pine taramaları | Tarayıcı ve canlı tablo tasarımı; aynı erişim sorunu | Hayır |
| [FirazOztrk/kandil](https://github.com/FirazOztrk/kandil) | 0 | MIT | 2026-12-05 | JS (Tauri) | wickline benzeri, 29 gösterge | Türk borsası desteği yok | Uç noktalar |
| [nssanta/quant-order-book](https://github.com/nssanta/quant-order-book) | 31 | yok | 2026-08-04 | JS | Emir defteri ısı haritası, CVD/Delta (Binance, OKX, Bybit) | Mikro yapı metrikleri fikri; lisanssız | Hayır |

**Karşılaştırma özeti:**
- Grafik uygulamalarının hepsi (wickline, OpenCharts, OpenBar, kandil, screener-v2) aynı global borsalardan veri çekiyor. **Hiçbiri lab'ın veri sorununu çözmüyor.**
- Lab için gerçek değer, kütüphane katmanında: gösterge motoru (talipp; wickline'ın formülleri), grafik kütüphanesi (Lightweight Charts, KLineChart) ve doğrulama kehaneti (OpenPineScript, TA-Lib).

---

## 8. Projeye öneriler (öncelik sırasıyla)

| # | Öneri | Emek | Kurallar |
|---|---|---|---|
| 1 | **ATLAS ↔ TV gösterge fark kataloğunu** `atlas_bilgi_birikimi.md`'ye ekle: BB ddof=1 (%2,6 geniş bant) ve düz pencerede RSI=0. V25 "Sadık ATLAS" tasarımında BB için TV alanı **kullanılmamalı** ya da fark açıkça belgelenmeli | S | Mevcut varyantlar değişmez |
| 2 | **`lab/gosterge.py`**: saf stdlib, artımlı (talipp gibi `ekle/guncelle`) gösterge motoru, iki aile: `tv_uyumlu` (wickline formülleri) ve `atlas_sadik` (atlas.py satırlarıyla birebir). Birim testlerinde elle hesaplanmış küçük örnekler ve Hypothesis özellikleri (RSI 0-100, ddof oranı = √(n/(n−1))) | M | Kural 2: hiçbir parametre ayarlanmaz; yalnız formül |
| 3 | **1 dk mum kaydı ve mum kurucu**: TV'den `open\|1…volume\|1` alanlarını kaydet; 15m/1h/4h'yi UTC ızgarasında kendin üret (wickline `aggregateUtc`/`applyTick` deseni). Ardından canlı **gölge karşılaştırma**: kendi `tv_uyumlu` RSI/ADX/BB değerimiz ile TV alanları arasındaki sapmanın dağılımı. Isınmanın geçmiş mumla yapılıp yapılmayacağı sahibe sorulur ve DENEMELER.md'ye yazılır | M | Kural 2 yorumu sahipte; TV koşul riski sürer |
| 4 | **B3 broker** (yeni kayıtlı varyant seti): görüntüler arasında `high\|1`/`low\|1` bir seviyeye değdiyse dokunuş sayılır; aynı aralıkta stop ve hedef birlikteyse önce stop (wickline backtest ve paper kuralı); dolum stop seviyesi ile sonraki fiyattan kötü olanı | S-M | Kural 4: B1/B2 ve V01-V24 değişmez |
| 5 | **Yerel pano** `lab/pano/`: Lightweight Charts (Apache-2.0, atıf korunur) + `http.server` (127.0.0.1). Varyant tablosu (USDT/%), açık pozisyonlar ve stop/hedef çizgileri, giriş/çıkış işaretleri, boşluklar, tazelik ışığı. Veri yalnız `data/canli/` | M | Harici kaynak yok; kural 5 |
| 6 | **Akış dayanıklılığı kontrol listesi**: üstel geri çekilme (1 s'den 15 s'ye), ana makine rotasyonu, yeniden bağlanınca REST tohumlama, resmi mum uzlaştırma, `Retry-After` ve 418 yasağına saygı, 20 sn ping, `max(10 gün, 50 bar)` boşluk kuralı. İleride erişilebilir ve yasal bir yerli kaynak (ör. Binance TR / Bybit TR kapsamı genişlerse) bağlanırken baştan uygulanır | S (belge) / M (kod) | Kural 3: yalnız doğrudan erişilebilen resmi uç noktalar |
| 7 | **Evren sıralamasını TV'den ayır**: top-100 listesi için belgeli bir piyasa değeri API'si (CoinGecko `/coins/markets`). Önce güncel koşullar ve anahtar şartı okunmalı **[doğrulanmadı]** | S | TV'ye bağımlılık bir çağrı azalır |
| 8 | **Keşif için arşiv indirici** (bir kerelik): `data.binance.vision` aylık veya günlük zip + `.CHECKSUM` SHA-256 doğrulaması (wickline `history-sources.mjs` deseni). Yalnız madde 3'teki motor doğrulaması ve betimleyici keşif için | S | Kural 2: parametre seçimi yok |
| 9 | **Bağımsız çapraz kontrol** (isteğe bağlı): motor çıktısını bir kez TA-Lib ya da OpenPineScript çıktısıyla (Mac'te, lab dışında) karşılaştır. GPL kodu repoya girmez | S | — |
| — | **Yapılmaması gerekenler:** wickline'ın "Network proxy" özelliği ve `data-api.binance.vision` ile 451/reset engelini aşmak (kural 3); backtest ve Strategy Tester ile strateji ayarlamak (kural 2); CoinMarketCap, Yahoo ve Binance `bapi` gibi belgelenmemiş uç noktalar | — | — |
