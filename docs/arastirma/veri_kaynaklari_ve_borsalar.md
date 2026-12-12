# Veri kaynakları ve borsalar: Türkiye'den gerçekçi kağıt işlem ve olası gerçek işlem

Hazırlanma: 2026-12-11/12 (İstanbul). Yöntem: yalnızca web araması, resmi belge ve açık kaynak kod okuma.
Hiçbir borsa ya da piyasa verisi uç noktasına bağlantı testi yapılmadı. Engel aşma yöntemi önerilmez (CLAUDE.md kural 3).
Bu belge yatırım tavsiyesi değildir; olgusal durum tespitidir. Hukuki yorum gerektiren noktalar "hukukçuya sorulmalı" diye işaretlendi.

Kaynakların yanındaki tarih, kaynağın kendi yayın/güncelleme tarihidir; "(okundu: …)" kaynağın alındığı tarihtir.
Doğrulanamayan bilgiler **[doğrulanmadı]** diye işaretlendi.

---

## 0. Kısa sonuç

1. **Binance Global Türkiye'de yasaklı değil, ama SPK listesinde de yok.** Binance 2024'te Türkçe arayüzü ve Türkiye'ye pazarlamayı kaldırdı; Kasım 2025'ten beri TRY paritelerinde işlem için Binance TR hesabı istiyor. Binance.com için yayımlanmış bir SPK/mahkeme erişim engeli kararı bulunamadı.
2. **Kullanıcının bağlantı kesilmesi için en güçlü açıklama, internet sağlayıcısı (İSS) düzeyindeki bir filtre.** Bağımsız bir test sayfası, Türk Telekom ev hattında Binance, Coinbase ve Kraken'in 11 Eylül 2026'da açıldığını, 1 Ekim 2026'da açılmadığını ve hattın bu siteleri "Güvenli İnternet" filtre sayfasına yönlendirdiğini bildiriyor. OONI'nin 7 ağdaki son 7 günlük ölçümleri ise "çalışıyor" diyor. Yani engel her hatta değil, hatta/profile bağlı görünüyor. Bu, "eskiden VPN'siz bağlanıyordum, şimdi bağlanamıyorum" gözlemiyle uyumlu. Kesin neden doğrulanmadı.
3. **SPK listesi bir lisans listesi değil.** 10 Aralık 2026 itibarıyla tam faaliyet izni almış bir kripto platformu görünmüyor. 35 alım satım platformu "geçici listede", yani faaliyetine devam ediyor; bunlar arasında Binance TR, BtcTurk, Paribu, OKX TR, Bybit TR, Gate TR, KuCoin TR, MEXC TR, WhiteBIT TR ve Bitlo var.
4. **Binance TR, Binance spot USDT simülasyonu için uygun değil.** 27 Kasım 2025'te dolar-sabit coin paritelerini (BTC/USDT vb.) kaldırdı; artık ağırlıklı olarak TRY paritesi var.
5. **Simülasyon için herkese açık L2 derinlik + işlem akışı + ms zaman damgası** veren ve SPK geçici listesindeki yerel kuruluşlar: Bybit TR (`api.bybit.tr`, `stream.bybit.tr`), OKX TR (`tr.okx.com`; herkese açık WS `ws.okx.com`) ve BtcTurk (`api.btcturk.com`, `ws-feed-pro.btcturk.com`, TRY ağırlıklı). Paribu'nun herkese açık emir defteri API'si yok.
6. **TradingView tarayıcısı (scanner) resmi bir API değil.** TradingView Kullanım Koşulları 12(a) maddesi, yazılı izin olmadan "belgelenmemiş uç noktaları veya gerçek zamanlı veri akışlarını" otomatik araçlarla sorgulamayı açıkça yasaklıyor. Mevcut lab bu açıdan risk taşıyor. Bunu sahibin bilmesi gerekiyor.

---

## 1. Türkiye'de Binance erişimi (2024 → Aralık 2026)

### 1.1 Zaman çizelgesi

| Tarih | Olay | Kaynak |
|---|---|---|
| 26 Haz 2024 / 2 Tem 2024 | 7518 sayılı Kanun kabul edildi ve Resmî Gazete'de yayımlandı. SPK'ya kripto varlık hizmet sağlayıcıları (KVHS) yetkisi verildi; 6362 SPKn geçici 11. madde ile geçiş süreci başladı. | [fintech.tr – SPK listesi nasıl okunur](https://fintech.tr/analiz/kripto-borsasi-guvenilir-mi-spk-listesi) (kontrol tarihi 10 Ara 2026) |
| 2 Tem 2024 | Binance: Binance.com Türkiye'den kullanılmaya devam edecek. Türkçe dil seçeneği 3 ayda kaldırılacak, Türkiye'ye doğrudan pazarlama durdurulacak. | [Uzmancoin, 2 Tem 2024](https://uzmancoin.com/binance-kapaniyor-mu-son-dakika/); [TradingView Haberler/Muhabbit](https://tr.tradingview.com/news/muhabbit:ea27b9f2fd9e8:0/); [Finance Magnates](https://www.financemagnates.com/cryptocurrency/binance-scales-back-turkish-language-to-be-phased-out-for-compliance/) |
| 12 Ara 2024 | SPK listesinde olmayan ve Türkçe hizmeti sürdüren platformlara erişim engeli (MEXC, HTX, Bitmart, Poloniex, CoinEx vb.). **Binance listede yok.** | [Haberler.com, 12 Şub 2026](https://www.haberler.com/ekonomi/global-kripto-borsalarina-yeni-erisim-engelleri-19559552-haberi/) |
| 28 Haz 2025 | MASAK 29 Sıra No.lu Genel Tebliğ. Stablecoin transferlerine günlük 3.000 $ / aylık 50.000 $ sınırı getirildi; gönderen bilgisi tam ise sınır iki katına çıkıyor. | [fintech.tr](https://fintech.tr/analiz/kripto-borsasi-guvenilir-mi-spk-listesi); [Datawallet, 16 Eki 2026](https://www.datawallet.com/crypto/best-crypto-exchanges-turkey); [Stablecoin Insider, 23 Kas 2026](https://stablecoininsider.org/usdt-to-try/) |
| 4 Tem 2025 | SPK 46 siteye erişim engeli getirdi (SPKn 99/A). Görünen listede Binance, Bybit ve OKX yok. | [Gazete Birlik, 4 Tem 2025](https://www.gazetebirlik.com/ekonomi/kripto-piyasasinda-sert-adim-spk-46-platformu-engelledi/295034) |
| 30 Eki 2025 | Binance Global: TC vatandaşları TRY paritelerinde işlem için Binance TR'de KYC yapmalı. Kısıt yalnız "TRY Spot işlemlerine özel"; duyuruda kesme tarihi 13 Kas 2025, haberde 27 Kas olarak geçiyor. | [CoinTürk, 30 Eki 2025](https://coin-turk.com/uyari-binance-kullanicilari-tr-hesabi-acmak-zorunda-27-kasima-kadar) |
| 27 Kas 2025 | Binance TR, USDT/FDUSD/TUSD karşılığı tüm pariteleri kaldırdı (30-40+ parite; BTC/USDT dahil). Gerekçe: "SPK düzenlemelerine tam uyum". | [Webtekno, 19 Kas 2025](https://www.webtekno.com/binance-tr-turk-lirasi-islem-devri-basliyor-h207198.html); [CoinTürk, 18 Kas 2025](https://coin-turk.com/onemli-gelisme-binance-tr-40tan-fazla-pariteyi-siliyor-artik-dolar-yok); [Bitcoinhaber](https://en.bitcoinhaber.net/binances-new-strategy-in-turkey-a-shift-in-trading-pairs) |
| 5 Mar 2026, 5 Ağu 2026 | SPK yeni erişim engeli süreçleri başlattı. | [fintech.tr](https://fintech.tr/analiz/kripto-borsasi-guvenilir-mi-spk-listesi) |
| 15 Tem 2026 | 53 KVHS (46 platform, 7 saklama kuruluşu) MKK üyeliğini tamamladı. | aynı kaynak |
| 7 Ağu 2026 | SPK geçici listeyi yayımladı: 55 kuruluş. Listede olmak "yetkilendirildiği anlamına gelmez". | [Fintechtime, 7 Ağu 2026](https://fintechtime.com/2026/08/spk-kripto-varlik-hizmet-saglayicilari-gecici-listesini-acikladi/) |
| 11 Eyl → 1 Eki 2026 | Türk Telekom ev hattında Binance, Coinbase ve Kraken 11 Eylül'de açılırken 1 Ekim'de açılmadı; hat "Güvenli İnternet" filtre sayfasına yönlendirdi. Yayımlanmış bir karar bulunamadı. OONI (son 7 gün, 7 ağ, 28 test): Binance "Works". | [Nomad Istanbul – What is blocked in Turkey](https://nomadistanbul.com/kb/what-is-blocked-in-turkey-vpn/) (son güncelleme 7 Ara 2026, OONI tablosu 11 Ara 2026) |
| 7 Eki 2026 | MASAK kararı 11845: transfer eşiği 30.000 TL. | [fintech.tr](https://fintech.tr/analiz/kripto-borsasi-guvenilir-mi-spk-listesi) |
| 29 Eki 2026 | **Binance hack'i**: yaklaşık 6,3 milyar $; Lazarus/TraderTraitor'a atfedildi. Binance tüm işlemleri durdurdu ve çekimleri askıya aldı. Binance TR de kripto çekimlerini geçici olarak durdurdu; TRY işlemleri ve alım satım sürdü. | [Wikipedia – 2026 Binance hack](https://en.wikipedia.org/wiki/2026_Binance_hack) (okundu 7 Ara 2026); [CNBC, 30 Eki 2026](https://www.cnbc.com/2026/10/30/billions-in-crypto-frozen-in-binance-hack-heres-what-happens-next-.html); [Diken, 30 Eki 2026](https://www.diken.com.tr/binance-turkiyede-kripto-cekimlerini-durdurdu/) |
| 26 Kas 2026 | Binance çekim askısının tamamen kalktığını duyurdu. Bölgesel kısıt veya API değişikliğinden söz edilmiyor. | [CoinDesk, 27 Kas 2026](https://www.coindesk.com/markets/2026/11/27/binance-says-its-withdrawal-suspension-is-over-four-weeks-after-a-usd6-3-billion-hack) |
| 23 Eyl 2026 | SPK, Bitexen'e yeni müşteri ve yeni listeleme yasağı getirdi (Kurul kararı 61). | [SPK Faaliyette Bulunanlar Listesi](https://spk.gov.tr/kurumlar/kripto-varlik-hizmet-saglayicilar/faaliyette-bulunanlar-listesi) (okundu 11 Ara 2026) |

### 1.2 Kullanıcının gözlemlerinin yorumu

- **Bulut → api.binance.com HTTP 451:** Binance'in coğrafi kısıt cevabı. Gövde metni: *"Service unavailable from a restricted location according to 'b. Eligibility'"* ([Binance dev forum](https://dev.binance.vision/t/api-error-451-unavailable-for-legal-reasons/13828)). Bulut IP'si ABD'de olduğu için beklenen davranış; Türkiye ile ilgisi yok.
- **Mac (Türkiye) → api.binance.com TLS "connection reset" (errno 54); tarayıcı da açamıyor:** Binance'in kendi coğrafi engeli 451 ya da 403 ile HTTP cevabı döner, TLS sıfırlamaz. TLS el sıkışmasında bağlantının kesilmesi, ağ yolundaki bir filtreye (İSS, kurumsal ağ veya cihazdaki güvenlik yazılımı) daha çok benziyor. Nomad Istanbul'un 1 Ekim 2026 testi, Türk Telekom'un bu borsaları **"Güvenli İnternet" filtre sayfasına** yönlendirdiğini bildiriyor; OONI ise diğer ağlarda erişim görüyor. "Eskiden VPN'siz bağlanıyordum" gözlemi Eylül-Ekim 2026'daki bu değişiklikle zamansal olarak uyumlu. **[doğrulanmadı]**: kullanıcının hattında hangi mekanizmanın çalıştığı.
- **Güvenli İnternet:** BTK'nın aile/çocuk profilli filtre hizmeti. 2021'den beri yeni aboneliklerde **Aile Profili varsayılan olarak seçili geliyor** ve abone bunu müşteri hizmetlerinden veya online işlemlerden değiştirebiliyor ([DonanımHaber, 16 Haz 2021](https://www.donanimhaber.com/yeni-abonelere-guvenli-internet-zorunlu-oldu--134823); [Gazete Vatan, 20 Şub 2020](https://www.gazetevatan.com/bilim-ve-teknoloji/guvenli-internete-gecis-tek-numarada-toplandi-1301636); [BTK usul ve esaslar](https://www.btk.gov.tr/uploads/boarddecisions/guvenli-internet-hizmetine-iliskin-usul-ve-esaslar.pdf)).
  - **Sahip için not:** Bu bir mahkeme veya SPK yasağı değil, abonenin kendi filtre tercihidir. Aboneliğinde böyle bir profil olup olmadığını İSS'sinden öğrenmek sahibin kararıdır. Bu rapor herhangi bir engelin aşılmasını önermez. CLAUDE.md kural 3 ("bölge kısıtlaması aşılmaz") geçerliliğini korur; Binance verisine dönüş, ancak engelin gerçekten kalkmasıyla ve sahibin açık kararıyla değerlendirilmelidir.
- **Hukuki durum:** Binance Global SPK geçici listesinde değil. Türkiye'de yerleşik bir kişinin listede olmayan yabancı bir platformu kullanmasının hukuki sonuçları için **hukukçuya sorulmalı**. Bu rapor yorum yapmaz.

---

## 2. Türkiye'de faaliyetine devam eden borsalar (SPK geçici listesi)

**SPK listesinin anlamı:** "[Faaliyette Bulunanlar Listesi](https://spk.gov.tr/kurumlar/kripto-varlik-hizmet-saglayicilar/faaliyette-bulunanlar-listesi)" geçici bir listedir ve listede yer almak yetkilendirme anlamına gelmez.
- 11 Aralık 2026'da okunduğunda listede 35 alım satım platformu ve 9 saklama başvurusu vardı.
- [fintech.tr](https://fintech.tr/analiz/kripto-borsasi-guvenilir-mi-spk-listesi)'ye göre 10 Aralık 2026 itibarıyla **tam yetki belgesi almış bir platform görünmüyor.**
- Tasfiye listesi ayrı: [Tasfiye Sürecinde Olanlar](https://spk.gov.tr/kurumlar/kripto-varlik-hizmet-saglayicilar/tasfiye-surecinde-olanlar-listesi) (64 kayıt).

Listede adı geçen başlıca platformlar: Binance Turkey, Btcturk, Paribu, OKX TR, Bybit, Gate, Kucoin TR, Mexc, Whitebit, Bitlo, Bitexen (kısıtlı), CoinTR, Garanti BBVA, Stablex, Midas, Bilira, Kuantist ve diğerleri.

### 2.1 Karşılaştırma (yalnızca bulunan verilerle; boş = bulunamadı)

| Platform | USDT karşılığı spot | Coin / parite | Hacim (24 sa) | Komisyon maker/taker (en düşük kademe) | Herkese açık piyasa API'si |
|---|---|---|---|---|---|
| **Binance TR** | **Yok** (27 Kas 2025'ten beri; yalnız TRY) | ~307 TRY paritesi | ~194 M $ ([CMC](https://coinmarketcap.com/exchanges/binance-tr/?type=spot), tarihsiz) | %0,10 / %0,15 ([Coinkolik, 10 Şub 2026](https://www.coinkolik.com/2026-crypto-exchange-fees-in-turkiye)) | Var. [binance.tr/apidocs](https://www.binance.tr/apidocs) (son değişiklik 28 Ağu 2026): REST `www.binance.tr`, type-1 sembollerde derinlik/işlem/mum `api.binance.me`, WS `wss://stream-cloud.binance.tr` (type 1), `wss://stream-tr.2meta.app` (type 3). Derinlik limiti 5…5000; aggTrades; zaman damgaları ms. Ağırlık tabanlı IP limiti, 429/418. |
| **BtcTurk** | Var, sınırlı (en hacimli 50 paritenin 11'i USDT) | 190 coin / 379 parite | ~122 M $ ([CoinGecko](https://www.coingecko.com/en/exchanges/btcturk-kripto)) | %0,12 / %0,20 (Coinkolik); Datawallet %0,10 / %0,18 | Var. REST `https://api.btcturk.com/api/v2` (orderbook, trades, ticker, ohlc), grafik `graph-api.btcturk.com`; WS `ws-feed-pro.btcturk.com` (orderbook/trade/ticker kanalları). Zaman damgaları ms. IP limiti örneği "120 / 1 dk"; WS 15 bağlantı/dk. [docs.btcturk.com](https://docs.btcturk.com/rate-limits), [ccxt](https://docs.ccxt.com/docs/exchanges/btcturk/implicit-api), [Python istemcisi](https://btcturkapi-python.readthedocs.io/en/stable/public_endpoints.html) |
| **Paribu** | TRY ağırlıklı | | | %0,12 / %0,28; piyasa emri taker | **Herkese açık emir defteri yok**; yalnız ticker ([üçüncü taraf açıklaması, resmi değil](https://oanor.com/api/paribu-api/llms.txt)) |
| **OKX TR** | USD-sabit pariteler (OKX TR 30 Eyl 2026'da USDⓢ paritelerini USDC karşılıklarına taşıdı; USDT-USDⓢ kaldı) | TRY ve USD-sabit pariteler | | TRY: %0,10 / %0,22; kripto-kripto: %0,08 / %0,10 ([Euro Weekly News, 2 Eki 2026](https://euroweeklynews.com/2026/10/02/low-fee-crypto-exchanges-in-turkey-in-2026-a-practical-comparison/)) | Var: OKX v5. REST `https://tr.okx.com`; herkese açık WS `wss://ws.okx.com/ws/v5/public` ([tr.okx.com/docs-v5](https://tr.okx.com/docs-v5/en/#overview-demo-trading-services)). Kanallar: `books` (400 kademe, 100 ms), `books5` (5 kademe, 100 ms), `bbo-tbt`, `books50-l2-tbt`, `books-l2-tbt` (tick-by-tick), `trades` ([özet kaynağı](https://cloudquant.github.io/bt_api_py/exchanges/okx/market_data)). tbt kanallarının VIP/giriş şartı **[doğrulanmadı]**. WS: 3 istek/sn/IP. **Demo trading var** ([tr.okx.com/okx-api](https://tr.okx.com/en/okx-api)). Taşıma duyurusu: [OKX TR, 2 Eyl 2026](https://tr.okx.com/en/help/okx-tr-usds-spot-islem-ciftlerini-tasiyacak) |
| **Bybit TR** | Var (TRY ve USDT spot) ([Datawallet](https://www.datawallet.com/crypto/best-crypto-exchanges-turkey)) | | | %0,10 / %0,10 ([EWN](https://euroweeklynews.com/2026/10/02/low-fee-crypto-exchanges-in-turkey-in-2026-a-practical-comparison/)); Datawallet %0,10 / %0,14 | Var: Bybit v5. REST `https://api.bybit.tr`; WS ana makine `stream.bybit.tr` ([entegrasyon rehberi](https://bybit-exchange.github.io/docs/v5/guide), [WS bağlantı](https://bybit-exchange.github.io/docs/v5/ws/connect)). Spot emir defteri: 1 kademe/10 ms, 50/20 ms, 200/100 ms, 1000/200 ms. `ts` ve `cts` (eşleştirme motoru) ms ([orderbook](https://bybit-exchange.github.io/docs/v5/websocket/public/orderbook)). Demo: `api-demo.bybit.com`, herkese açık veri ana ağdan ([demo](https://bybit-exchange.github.io/docs/v5/demo)); TR hesapları için demo **[doğrulanmadı]** |
| **Gate TR** | | 400+ coin (Datawallet) | | %0,10 / %0,10 (kripto pariteleri) | Gate API v4 belgeleri gate.tr altında da yayımlanıyor ([gate.tr WS docs](https://www.gate.tr/docs/developers/apiv4/ws/zh_CN)); TR'ye özel taban adresi **[doğrulanmadı]** |
| Bitlo, KuCoin TR, MEXC TR, WhiteBIT TR, Midas, CoinTR | | Midas: 300+ varlık | | Midas %0,15 düz | API bilgisi bu araştırmada doğrulanmadı |

Notlar:
- **Top-100 kapsaması:** Hiçbir yerli platform için "Binance top-100 USDT paritelerinin kaçını kapsıyor" sorusunun güvenilir bir sayısı bulunamadı. Bunun için borsaların sembol listesi uç noktalarının (ör. `GET /open/v1/common/symbols`, Bybit `instruments-info`) bir kerelik okunması gerekir; bu araştırmada bağlantı kurulmadı.
- **Hacim:** Kaiko'ya göre (Nisan 2026) MASAK lisanslı üç büyük platform günde yaklaşık 3,2 milyar $ TRY paritesi spot hacmi işliyor ([CopyTrade Insider, 27 May 2026](https://www.copytradeinsider.com/blog/best-crypto-exchanges-turkey-2026/)). Yerli likidite TRY tarafında yoğun; USDT pariteleri ikincil.
- **Komisyon:** Kaynaklar arasında fark var ve kademeli. Gerçek işleme geçmeden önce her borsanın kendi ücret sayfasından teyit edilmeli.

---

## 3. Gerçekçi simülasyon için gereken veri

Lab'ın bugünkü veri sorunu (GUNLUK 2026-12-11): TradingView bid/ask görüntülerin yalnızca %7'sinde değişiyor, close %16'sında; derinlik yok, işlem akışı yok. Gerçekçi dolum için asgari ihtiyaç:

| İhtiyaç | Neden | Kaynakta karşılığı |
|---|---|---|
| L1 en iyi bid/ask, ≤100 ms | B1/B2'deki bayat kotasyon sorununu ortadan kaldırır | Bybit spot 1 kademe/10 ms; OKX `bbo-tbt`; Binance `bookTicker` |
| L2 derinlik (≥20 kademe) | Emrin defterde yürüyerek dolması (VWAP), ince paritelerde kayma | Bybit 50/20 ms; OKX `books5`/`books` 100 ms; BtcTurk orderbook; Binance TR depth limit 5…5000 |
| İşlem akışı (trade/aggTrade) ve ms zaman damgası | Limit emrin "fiyatın içinden işlem geçti" koşulu, kuyruk ilerlemesi | Bybit `publicTrade` (`T`); OKX `trades`; Binance TR aggTrades; BtcTurk trade kanalı |
| Eşleştirme motoru zaman damgası | Akış gecikmesini ölçmek (yerel saat − borsa saati) | Bybit `cts`; OKX/Binance olay zaman damgaları |

### 3.1 Testnet, demo ve sandbox ortamları

| Ortam | Piyasa verisi | Gerçeği ne kadar temsil ediyor | Türkiye'den durum |
|---|---|---|---|
| Binance Spot Testnet (`testnet.binance.vision`) | **Bağımsız** emir defteri ve fiyat; yaklaşık ayda bir habersiz sıfırlanıyor | Düşük: likidite ve fiyat gerçek piyasadan bağımsız | binance.vision alan adı. Simülasyon gerçekçiliği için uygun değil ([genel bilgi](https://developers.binance.com/en/docs/products/spot/testnet/general-info)) |
| Binance Demo Mode (`demo-api.binance.com`, `demo-stream.binance.com`) | "Gerçeğe benzer"; Binance'in uyarısı: *"Realistic market data is not equal to 'real' market data"* | Orta-yüksek. Filtreler ve limitler canlıyla "tamamen aynı" ([Demo Mode, son değişiklik 9 Ara 2026](https://developers.binance.com/docs/binance-spot-api-docs/demo-mode/general-info)) | binance.com alan adları; kullanıcının Mac'indeki engel muhtemelen burayı da etkiler. Kural 3 geçerli |
| Bybit Demo (`api-demo.bybit.com`) | Herkese açık veri **ana ağla aynı** (`stream.bybit.com`); hesap izole | Fiyat ve defter gerçek; eşleştirme mantığı belgelenmemiş | Bybit TR hesaplarıyla kullanılabilirliği **[doğrulanmadı]** |
| OKX Demo trading (`x-simulated-trading: 1`, `wspap.okx.com`) | OKX simüle ortamı | Belgede ayrıntı yok | OKX TR sayfası demo anahtarı oluşturmayı anlatıyor ([tr.okx.com/okx-api](https://tr.okx.com/en/okx-api)) |

**Binance "yalnız piyasa verisi" adresleri:** `data-api.binance.vision` (REST) ve `data-stream.binance.vision` (WS) Binance'in kendi belgelediği, anahtar gerektirmeyen piyasa verisi adresleri ([Market Data Only URLs](https://developers.binance.com/docs/binance-spot-api-docs/faqs/market_data_only)). Belgede bölge kısıtına dair bir ifade yok.
- **Uyarı:** Bulut ortamının 451 aldığı bir hizmete başka bir alan adından ulaşmak, CLAUDE.md kural 3'teki "ayna veya başka yollar" kapsamına girebilir. Bu rapor bunu **önermez**; karar sahibindir.

---

## 4. TradingView verisi

### 4.1 scanner.tradingview.com'un durumu
- **Resmi API değil.** TradingView'ın kendi widget SSS'si *"We don't have an API that gives access to data"* ve *"It is not possible to download or export data"* diyor ([Widget veri SSS](https://tr.tradingview.com/widget-docs/faq/data.md), okundu 11 Ara 2026). Açık kaynak sarmalayıcılar (ör. [shner-elmo/TradingView-Screener](https://github.com/shner-elmo/TradingView-Screener)) `/screener` uç noktasını kullanıyor ve kendini "resmi API" diye tanıtıyor, ancak bu TradingView'ın bir beyanı değil.
- **Kullanım Koşulları** ([tradingview.com/policies](https://www.tradingview.com/policies/), okundu 11 Ara 2026; yürürlük tarihi sayfada yok):
  - **Madde 12(a):** Önceden yazılı izin olmadan robot, kazıyıcı veya benzeri otomatik araçlarla içerik ya da piyasa verisi toplamak yasak; buna *"accessing or querying internal or undocumented endpoints or real-time data feeds"* de dahil. İstisnalar yalnızca arama motorları ve resmi TradingView API'leri.
  - **Madde 3:** Piyasa verisi *"licensed for exclusive display-only use"*; yeniden dağıtım yasak; *"we do not permit commercial usage of any of our services or APIs"*.
  - **Madde 12(c):** Verilerle yapay zekâ veya makine öğrenmesi modeli eğitmek ya da test etmek yasak.
  - **Sonuç:** `lab/tv_recorder.py` ve `lab/run.py`'nin 10 sn'lik otomatik sorguları bu maddelerle **çelişiyor gibi görünüyor**. Hesap veya IP engeli riski var; bulutta 11 Aralık'ta görülen 403'ün nedeni ise (GUNLUK'a göre) claude.ai izniydi. Hukuki değerlendirme sahibe aittir.
- **Bid/ask neden bayat?** TradingView bunu belgelemiyor. `update_mode = streaming` yalnızca verinin gecikmesiz (lisans açısından gerçek zamanlı) olduğunu söyler, yenilenme sıklığını değil. Oturum çerezi olmadan borsa verisi `delayed_streaming_900` olarak dönebiliyor; kripto ise çerezsiz de `streaming` ([TradingView-Screener README](https://github.com/shner-elmo/TradingView-Screener)). Lab'ın ölçümü (bid/ask ~2 dk, close 15-60 sn) tarayıcının toplu güncellenen bir anlık görüntü katmanından okunduğunu düşündürüyor. **[doğrulanmadı]**
- **Resmi seçenekler:**
  - **Widget'lar:** Ücretsiz, yalnızca gösterim; kripto verisi gerçek zamanlı; programatik erişim yok.
  - **Lightweight Charts:** Ücretsiz, açık kaynak; veri içermez.
  - **Advanced Charts / Charting Library:** Lisanslı; veri içermez, kendi veri kaynağınızı bağlarsınız. Trading Platform: aracı kurum entegrasyonu ([ürün karşılaştırma](https://in.tradingview.com/charting-library-docs/latest/product-comparison/)).
  - **Kripto verisi:** *"all the cryptocurrency exchanges presented on TradingView provide real-time data"* ([TradingView destek](https://www.tradingview.com/support/solutions/43000471705-how-to-purchase-additional-market-data/)). Ücretli planlar borsa verisi ücretlerini kapsamaz (hisse/vadeli için).
  - Bunların hiçbiri otomatik veri çekme hakkı vermez.

### 4.2 Scanner'da kısa vadeli işe yarayabilecek alanlar (gayriresmi)
Kaynak: [üçüncü taraf alan listesi](https://jmargieh.github.io/tradingview-screener/fields/crypto-fields.html) (3.108 kripto alanı; 2.673'ü zaman dilimi soneki `|1, |5, |15, |60, |240` alıyor). Lab zaten `change|1…|60`, `RSI|15/60/240`, `ADX|60`, `ATR|15/60` ve `Volatility.D` kullanıyor. Ek adaylar:
- **Mum:** `open|1`, `high|1`, `low|1`, `close|1` (1 dk mum içi aralık), `volume|1`, `volume|5`
- **Bant ve osilatör:** `BB.upper|5`, `BB.lower|5`, `Stoch.K|1`, `Stoch.D|1`, `MACD.hist|5`
- **Hacim:** `24h_vol_change`, `24h_vol_to_market_cap`, `Volume 24h in USD` ([TradingView açıklaması](https://tradingview.com:443/support/solutions/43000718736-indicators-volume-24h-in-usd-and-volume-24h-change)). `relative_volume_10d_calc` ve "Relative Volume at Time" ([hesaplama](https://www.tradingview.com/support/solutions/43000635874-how-do-we-calculate-relative-volume-and-relative-volume-at-time)) **[alan adı doğrulanmadı]**.
- **Oynaklık:** `Volatility.W`, `ADR`, `ADRP`
- **Not:** Tam alan adları sarmalayıcıdan sarmalayıcıya değişiyor ve TradingView bunları garanti etmiyor. 4.1'deki koşullar nedeniyle yeni alan eklemek, mevcut riski büyütür.

---

## 5. Açık kaynak kağıt işlem motorları ve dolum modelleri

GitHub verisi `gh search repos` ile 2026-12-11'de alındı. Kod ve belgeler depolardan okundu.

| Proje | Yıldız | Son push | Lisans | Canlı kağıt işlemde dolum nasıl? |
|---|---|---|---|---|
| [hummingbot/hummingbot](https://github.com/hummingbot/hummingbot) | 21.705 | 2026-12-09 | Apache-2.0 | `paper_trade_exchange.pyx`: Canlı borsa defterini `CompositeOrderBook` olarak izler. **Piyasa emri:** `simulate_buy/sell` ile defterde yürür (VWAP); yetersiz derinlikte emir dolmaz. Simüle dolumlar `record_filled_order` ile deftere işlenir, böylece aynı likidite iki kez kullanılmaz. **Limit emir:** (i) karşı tarafın en iyi fiyatı limiti geçince (`c_process_crossed_limit_orders`, her tick), (ii) gelen işlem fiyatı limitin **içinden** geçince (`c_match_trade_to_limit_orders`, katı eşitsizlik). Kuyruk ve gecikme modeli yok. [Belge](https://hummingbot.org/global-configs/paper-trade/) |
| [freqtrade/freqtrade](https://github.com/freqtrade/freqtrade) | 57.841 | 2026-12-10 | GPL-3.0 | `docs/configuration.md` "Considerations for dry-run": Piyasa emri, emir anındaki **defter hacmine göre** dolar, kayma en fazla %5. `get_dry_market_fill_price` 20 kademelik L2'de yürür ve ortalama fiyatı `worst_rate` ile sınırlar. Limit emir, en iyi karşı fiyat limite değince dolar (`_dry_is_price_crossed`). Limiti %1'den fazla aşan emir piyasa emrine çevrilir. Stop fiyatının dolduğu varsayılır. Kuyruk ve gecikme yok. [Belge](https://www.freqtrade.io/en/stable/configuration/) |
| [nautechsystems/nautilus_trader](https://github.com/nautechsystems/nautilus_trader) | 32.208 | 2026-12-11 | LGPL-3.0 | Backtest ve **sandbox** (canlı veri + simüle yürütme, `SandboxExecutionClientConfig`) aynı modelleri kullanır. **Fill model:** L2/L3 defterde yürünür; L1'de `prob_fill_on_limit` (değene limit dolar mı) ve `prob_slippage` (1 tick ters kayma). Hazır modeller: `ThreeTierFillModel`, `SizeAwareFillModel`, `CompetitionAwareFillModel` vb. (sentetik derinlik). `liquidity_consumption=True` ile tüketilen likidite izlenir. **Kuyruk:** `queue_position=True` ile emir kabulünde aynı fiyattaki görünür miktar "öndeki kuyruk" olarak alınır; o fiyattaki işlemler kuyruğu azaltır; sıfırlanınca dolum uygun olur. **Gecikme:** `LatencyModel` (`get_insert/update/delete_latency`, ns); sandbox'ta varış = alım zamanı + gecikme. Kaynak: `docs/concepts/backtesting/fill-models.md`, `trade-execution.md`, `behavioral_models.md` ([belgeler](https://nautilustrader.io/docs/latest/concepts/backtesting/fill-models/)) |
| [nkaz001/hftbacktest](https://github.com/nkaz001/hftbacktest) | 5.218 | 2025-12-23 | MIT | Kayıt tekrarı (replay) tabanlı; canlı bağlayıcısı da var. **Dolum:** Alış limit, `fiyat ≥ en iyi ask` ya da `fiyat > satış işlem fiyatı` ya da (kuyruğun başında ve fiyat = işlem fiyatı) olduğunda dolar. **Kuyruk modelleri:** `RiskAverseQueueModel` (yalnız işlemle ilerler, iptaller kuyruğun sonunda varsayılır); `ProbQueueModel` (`PowerProbQueueFunc`, `LogProbQueueFunc`; f(0)=0, f(1)=1). **Gecikme:** akış gecikmesi, emir giriş gecikmesi, cevap gecikmesi; `ConstantLatency`, `IntpOrderLatency` (canlıda düzenli "dolmayacak emir" göndererek ölçülen gecikmeden). Kaynak: `docs/order_fill.rst`, `docs/latency_models.rst` ([readthedocs](https://hftbacktest.readthedocs.io/en/latest/order_fill.html)) |

### 5.1 `lab/broker.py` (B1/B2) için alınabilecek fikirler
Kural 4 gereği bunlar mevcut B1/B2'yi **değiştirmez**; uygulanırsa yeni broker (B3…) ve yeni kayıtlı varyantlar olur. Kural 2 gereği hiçbir parametre geçmiş veriye göre ayarlanmaz; değerler önceden ve gerekçeyle sabitlenir.

1. **Defterde yürüme (freqtrade/hummingbot):** L2 akışı varsa alışta ask kademelerinde, satışta bid kademelerinde yürüyerek VWAP dolum; üst sınır olarak sabit bir en kötü fiyat. 50 USDT'lik emir çoğu top-100 paritede ilk kademeye sığar, ama ince paritelerde fark yaratır. Ayrıca "50 USDT en iyi seviyeye sığar" varsayımını ölçülebilir hale getirir.
2. **Gecikme modeli (nautilus/hftbacktest):** Karar zamanı + sabit gecikme (ör. ağ + işlem süresi) → dolum, **o andaki** defterden. Gecikme sabiti, canlıda borsanın olay zaman damgası (`cts`/`T`) ile yerel alım saati farkından **ileriye dönük** ölçülerek belirlenir; geçmişe uydurulmaz.
3. **Bayatlık koruması (B2'nin genellemesi):** Kotasyon yaşı = yerel saat − borsa zaman damgası. Yaş bir eşiği aşarsa dolum yok ya da temkinli taraf (B2'deki `max(ask, close)` mantığı). L1 akışı 10-100 ms olduğunda bu kural nadiren devreye girer.
4. **Likidite tüketimi (nautilus `liquidity_consumption`, hummingbot `record_filled_order`):** 24 varyant aynı parite ve aynı anda işlem yaparsa toplam büyüklük defterden düşülmeli. Şu an her varyant aynı en iyi fiyatı bağımsız kullanıyor.
5. **Limit emirli çıkışlar için:** hummingbot/hftbacktest'in "işlem fiyatı limitin **içinden** geçti" koşulu (eşitlikte dolum yok) ve nautilus'un `RiskAverse` kuyruk mantığı. Bunlar en temkinli seçenekler; `prob_fill_on_limit` gibi olasılıklı değerler kalibrasyon gerektirir, bu yüzden kural 2 açısından riskli.
6. **Kesinti modeli:** 29 Ekim 2026 Binance olayında işlemler durdu. Veri kesintisinde açık pozisyonların "ilk yeni fiyattan" kapanması (mevcut `cancel_buys` + boşluk kaydı) doğru yönde. Raporlarda "borsa kesintisi" ayrı etiketlenebilir.
7. **Hazır motor kullanımı:** nautilus_trader sandbox + Bybit/OKX bağdaştırıcısı, lab'ın canlı ileriye dönük kuralıyla uyumlu (backtest değil). Ancak büyük bir bağımlılık ve LGPL lisanslı. Kısa vadede 1-4. maddeleri `broker.py`'ye küçük bir B3 sınıfı olarak eklemek daha az değişiklik gerektirir.

---

## 6. Öneri (olgusal seçenekler; karar sahibin)

### (a) Simülasyon gerçekçiliği için en iyi yasal veri kaynağı

**Seçenek A (önerilen ilk adım): Bybit TR herkese açık piyasa verisi, kullanıcının Mac'inden.**
- **Neden:**
  - SPK geçici listesinde yerli kuruluş; Türkiye'den erişim için tasarlanmış alan adları (`api.bybit.tr`, `stream.bybit.tr`).
  - USDT spot pariteleri var; spot L1 10 ms, L2 50 kademe/20 ms; işlem akışı; eşleştirme motoru zaman damgası (`cts`).
  - Herkese açık veri için anahtar gerekmiyor (kural 1 ve 6 ile uyumlu).
  - Bybit demo hesabında herkese açık veri ana ağla aynı.
- **Dikkat:**
  - (i) TR alan adlarındaki parite listesinin global Bybit ile aynı olup olmadığı ve Binance top-100 kapsaması doğrulanmadı. İlk iş, sembol listesinin bir kerelik okunması olmalı.
  - (ii) Bu, **Binance değil Bybit** simülasyonudur. Fiyatlar top paritelerde çok yakın olsa da mikro yapı farklıdır. Bu yüzden B3 + Bybit verisi ayrı ve yeni kayıtlı bir varyant seti olarak açılmalı (kural 4); Binance sonuçlarıyla aynı tabloda birleştirilmemeli.
  - (iii) Kullanım koşulları okunmalı: [Bybit API sözleşmesi/TR koşulları **[okunmadı]**].
- **Gereken izinler:**
  - Mac'te: ek izin gerekmez (Mac'in ağ erişimi; Türkiye'den yerel kuruluşa bağlantı).
  - Bulutta çalıştırılacaksa claude.ai > Ayarlar > Yetenekler (ağ izin listesi): `api.bybit.tr`, `stream.bybit.tr`.
  - **Uyarı:** Bulut IP'si ABD'de olduğundan Bybit'in ABD IP'lerine erişim politikası nedeniyle bulutta çalışmayabilir. Bu durumda bulutta zorlanmamalı; aksi bölge kısıtını aşmak olur. Çalıştırma yeri Mac olmalı.

**Seçenek B: OKX TR** (`tr.okx.com` REST, `ws.okx.com` herkese açık WS)
- Kanallar: `books5`/`books` 100 ms, `trades`. Demo trading resmi olarak duyurulmuş.
- Dikkat: Herkese açık WS global `ws.okx.com` makinesinde; USD-sabit pariteler Eylül 2026'da USDC'ye taşındı (görüntü adı USDⓢ). USDT paritesi beklentisiyle tam örtüşmeyebilir.
- İzin verilecek hostlar: `tr.okx.com`, `ws.okx.com` (ve demo için `wspap.okx.com`).

**Seçenek C: BtcTurk** (`api.btcturk.com`, `ws-feed-pro.btcturk.com`)
- En köklü yerli borsa, ama USDT paritesi sınırlı ve TRY ağırlıklı. Top-100 USDT simülasyonu için zayıf.

**Seçenek D: TradingView'da kalmak**
- Teknik olarak veri kalitesi yetersiz (bkz. GUNLUK) ve Kullanım Koşulları 12(a) ile çelişki riski var. Sürdürülecekse sahibin bu riski bilerek kabul etmesi gerekir.

**Binance'e dönüş:** Mac'teki bağlantı sorunu muhtemelen hatta özgü bir filtre (bkz. 1.2). Engelin nedeni sahibin İSS'si ile netleşmeden ve sahibin açık kararı olmadan Binance verisine (api/stream/data-api) geçilmemeli. Binance TR ise USDT paritesi sunmadığı için bu araştırmanın amacına uymuyor.

### (b) Gerçek işleme geçilirse: borsa seçenekleri (olgusal karşılaştırma, tavsiye değil)

| Borsa | SPK durumu (Ara 2026) | USDT spot | Taker (giriş kademesi) | Herkese açık L2 + işlem akışı | Demo/test | Önemli not |
|---|---|---|---|---|---|---|
| Binance Global | **Listede değil** | Var (en geniş) | %0,10 (repo varsayımı) | Var (en iyi) | Testnet + Demo Mode | Türkçe/pazarlama 2024'te kaldırıldı; TRY için Binance TR KYC şart; kullanıcının hattında erişim sorunu; hukuki durum için hukukçuya sorulmalı; 29 Eki 2026 güvenlik olayı |
| Binance TR | Geçici listede | **Yok** (27 Kas 2025'ten beri) | %0,15 | Var (`api.binance.me`, `stream-cloud.binance.tr`) | Yok (bulunamadı) | Yalnız TRY pariteleri; Ekim 2026'da kripto çekimleri geçici durdu |
| Bybit TR | Geçici listede (Bybit Kripto Varlık AŞ) | Var | %0,10-0,14 | Var (L1 10 ms, L2 20 ms, `cts`) | Bybit demo (TR için doğrulanmadı) | API taban adresi `api.bybit.tr` |
| OKX TR | Geçici listede | USD-sabit (USDC'ye taşındı, Eyl 2026) | kripto: %0,10; TRY: %0,22 | Var (`books5`, `books`, `trades`) | Demo trading var | Herkese açık WS global makinede |
| BtcTurk | Geçici listede (+ saklama başvurusu) | Sınırlı | %0,18-0,20 | Var (REST + WS) | Bulunamadı | TRY likiditesi yüksek; geçmişte sıcak cüzdan olayı (CoinGecko notu, tarihsiz) |
| Paribu | Geçici listede (+ saklama başvurusu) | TRY ağırlıklı | %0,28 | **Defter API'si yok** | Yok | Otomatik strateji için uygun değil |
| Gate TR | Geçici listede | Bilgi yok | %0,10 | Gate v4 (TR adresi doğrulanmadı) | | |

Genel uyarılar (olgusal):
- Hiçbir platform 10 Aralık 2026 itibarıyla SPK'dan **tam yetki belgesi** almış görünmüyor. Liste değişebilir; işlemden önce [SPK listesi](https://spk.gov.tr/kurumlar/kripto-varlik-hizmet-saglayicilar/faaliyette-bulunanlar-listesi) yeniden kontrol edilmeli.
- MASAK stablecoin transfer sınırları (günlük 3.000 $ / aylık 50.000 $; bazı koşullarda iki katı) USDT ile borsalar arası para hareketini sınırlar.
- Gerçek emir, API anahtarı ve kimlik doğrulamalı uç noktalar bu reponun kapsamı dışındadır (kural 1). Gerçek işleme geçiş ayrı bir karar ve ayrı bir depo gerektirir.

---

### Kaynak notu
Okunan açık kaynak kod: `hummingbot/connector/exchange/paper_trade/paper_trade_exchange.pyx`, `freqtrade/exchange/exchange.py` (`get_dry_market_fill_price`, `_dry_is_price_crossed`), `nautilus_trader/docs/concepts/backtesting/{fill-models,trade-execution,bar-execution}.md`, `docs/concepts/behavioral_models.md`, `hftbacktest/docs/{order_fill,latency_models}.rst`. Depolar 2026-12-11'de seyrek klonla okundu, repoya eklenmedi.
