# Milisaniye ölçeğinde işlem: Binance spot'ta hız kimin işine yarar? (2026-12-16 sorusu)

Sahibin sorusu: **"Kriptoda milisaniyelerle işlem yapmamız gerek sanki."**
Bağlam: sahip İstanbul'da, perakende, hesabında şu an para yok, ileride gerçek işleme geçmek istiyor; evden çıkınca internet kapanıyor.

Tür: kaynaklı araştırma notu. Yazım: 2026-12-21 (web okumaları 2026-12-20/21). Dil: Türkçe.
**Kod yazılmadı, borsa API'sine bağlanılmadı, lab'a ya da `DENEMELER.md`'ye dokunulmadı.** Yalnız web araması/okuması ve proje belgeleri
(`CLAUDE.md`, `lab/GUNLUK.md`, `canli_mikro_yapi.md`, `kirmizi_takim_2026-12-15.md`, `kripto_konseyi_2026-12-16.md`).

Kanıt etiketleri (konseyle aynı): **[güçlü]** hakemli ya da birincil kaynak (borsa belgesi) / birden çok bağımsız kaynak aynı yönde;
**[orta]** tek hakemli çalışma, büyük örneklemli uygulayıcı ölçümü; **[zayıf]** anekdot, tek olay, haber; **[doğrulanmadı]** birincil kaynaktan
bu oturumda okunamadı ya da çelişkili; **[hesap]** bu belgede yapılan aritmetik (varsayımı yanında yazılı).

---

## 0. Kısa cevap

**Hayır. Bu proje için milisaniye bir hedef değildir. Milisaniyelik yarışı, borsanın yanında (AWS Tokyo) oturan ve bizim ücretimizin en fazla dörtte birini
ödeyen (maker tarafında hiç ödemeyen, hatta iade alan) kurumlar kazanıyor. Bizim sorunumuz milisaniye değil, 30-120 saniyelik bayat veri ile günlerce süren kesintiler.** Hız yalnız
**uygulama kalitesi** için gerekli: taze kotasyonla dolum, borsada duran stop (OCO) ve kesintide bile çalışan bir sunucu. Bunun için
"saniye altı" yeterli, "milisaniye" gereksiz.

---

## 1. Binance spot'ta gecikme gerçekleri

### 1.1 Eşleştirme motoru nerede?

| İddia | Kaynak | Etiket |
|---|---|---|
| Binance'in hacmi Tokyo'da toplanıyor; "Binance in Tokyo, Bybit in Singapore, Coinbase in the US, Deribit in London". Tokyo bu yüzden kripto işlem merkezi. | [AWS for Industries blogu (Avelacom)](https://aws.amazon.com/blogs/industries/ultra-low-latency-cross-region-crypto-trading-with-avelacom-and-aws/) | [orta] (AWS'nin kendi yazısı, Binance'in açıklaması değil) |
| Binance'in WebSocket API'si ve FIX'i "doğrudan AWS Tokyo'ya" gidiyor. | [Glassnode Latency Monitor, yöntem sayfası](https://latency.glassnode.com/cex/about) | [orta] (bağımsız ölçüm sağlayıcısı) |
| "Binance fiilen her zaman Tokyo'dan cevap veriyor." TCP bağlantısı yakın bir uç noktada (edge) kuruluyor ama veri Asya'dan geliyor. | [CCXT blogu, 2026-07-16 ölçümü](https://docs.ccxt.com/blog/how-far-is-your-exchange) | [orta] |
| Hakemli bir deneyde araştırmacılar Binance'e "AWS Tokyo'da ortak konumlu (co-located) bir sunucu" kiralayarak bağlandı. | [Albers, Cucuringu, Howison, Shestopaloff (2025), Quantitative Finance 25(6)](https://ora.ox.ac.uk/objects/uuid:cdab1de2-7576-42e2-abae-ab12371eba76) §3.1.3 | [orta] |
| Binance resmi belgelerinde motorun konumu yazılı değil; erişilebilir zone (kullanılabilirlik bölgesi) bilgisi bulunamadı. | — | [doğrulanmadı] |

Sonuç: **Eşleştirme motoru AWS Tokyo (ap-northeast-1) bölgesinde** — dört bağımsız kaynak aynı yönde, ama Binance'in kendi beyanı yok. Genel kabul [orta-güçlü].
Not: "AWS Japan" diye bilinen, yapay zekâyla üretilmiş bir blogdaki (lzwjava) gecikme tablosu kendi içinde çelişkili (Almanya 0,7 ms ≈ Tokyo), kullanılmadı.

### 1.2 Gecikme sayıları (nereden, ne ölçülmüş)

| Yol | Değer | Ne ölçülmüş | Kaynak | Etiket |
|---|---|---|---|---|
| Tokyo içinde, ortak konumlu sonda → Binance WebSocket | ≈ 0,7 ms | WS ping gidiş-dönüş (genel örnek; emir değil) | [Glassnode](https://latency.glassnode.com/cex/about) | [orta] |
| Tokyo içinde, FIX | ≈ 4,6 ms | FIX gidiş-dönüş; fark sunucu tarafı ayrıştırma. FIX emir girişi **VIP şartı** istiyor. | [Glassnode](https://latency.glassnode.com/cex/about) | [orta] |
| AWS Tokyo ortak konum → borsa, mesaj gönderimi | ort. ~2 ms, sd ~1 ms | Albers vd. §5.1 (borsa ayrımı yapılmamış) | [Albers vd. 2025](https://ora.ox.ac.uk/objects/uuid:cdab1de2-7576-42e2-abae-ab12371eba76/files/rs4655j600) | [orta] |
| Tokyo → Binance REST (emir defteri okuma) | 8 ms (medyan TTFB) | İlk bayta kadar süre | [CCXT](https://docs.ccxt.com/blog/how-far-is-your-exchange) | [orta] |
| Hong Kong / Singapur | 58 / 73 ms | aynı | CCXT | [orta] |
| Londra / Frankfurt | 229 / 230 ms | aynı | CCXT | [orta] |
| New York | HTTP 451 (engelli) | — | CCXT | [güçlü] (bizim bulut ortamımızla aynı 451) |
| İstanbul → Tokyo (genel internet, ICMP ping) | çoğu ölçüm 262-282 ms; en iyi 252 ms; **sıçramalarda 1.457 ms** (17.12.2026) | 30 pinglik saatlik koşular | [WonderNetwork İstanbul-Tokyo](https://wondernetwork.com/pings/Istanbul/Tokyo) | [orta] |
| İstanbul evinden Binance REST/WS | **ölçülmedi.** Frankfurt'un 230 ms'sine yakın ya da üstünde beklenir (İstanbul-Tokyo ping'i ≥ 252 ms). | çıkarım | — | [doğrulanmadı] |
| Binance emir onayı (ACK) süresi | Kamuya açık, kaynaklı bir sayı **bulunamadı**. Albers vd. "gecikme istatistikleri istek üzerine" diyor. | — | — | [doğrulanmadı] |

Bölgeler arası özel hatlar bile ışık hızıyla sınırlı: Tokyo→Singapur 65-68 ms, Tokyo→Frankfurt 137 ms (özel hat) / 224 ms (VPC eşlemesi),
P50, 28.04.2026 ölçümü ([AWS/Avelacom](https://aws.amazon.com/blogs/industries/ultra-low-latency-cross-region-crypto-trading-with-avelacom-and-aws/)) [orta].
**İstanbul'dan Tokyo'ya en iyi ihtimalle ~250 ms; bu, Tokyo'daki bir botun gecikmesinin 30-300 katı.** [hesap]

### 1.3 Kotasyon güncelleme hızları (resmi belge)

| Akış | Güncelleme | Kaynak | Etiket |
|---|---|---|---|
| `@trade`, `@aggTrade`, `@bookTicker` (JSON) | "Real-time" (her değişimde) | [Binance Spot WebSocket Streams](https://developers.binance.com/docs/binance-spot-api-docs/web-socket-streams) | [güçlü] |
| `@depth` (fark), `@depth{5,10,20}` (kısmi) | 1000 ms ya da **100 ms** | aynı | [güçlü] |
| `@kline_1s` / diğer mumlar | 1000 ms / 2000 ms | aynı | [güçlü] |
| SBE (ikili) akış: `@bestBidAsk` | gerçek zamanlı, yük altında eski olayları atabilir | [Binance SBE Market Data Streams](https://developers.binance.com/docs/binance-spot-api-docs/sbe-market-data-streams) | [güçlü] |
| SBE `@depth` (fark) / `@depth20` | **10 ms** / 50 ms | aynı | [güçlü] |
| SBE erişim şartı | **API anahtarı (Ed25519) zorunlu** → kural 1 gereği bizim için kapalı | aynı | [güçlü] |

Karşılaştırma (kendi ölçümümüz, `canli_mikro_yapi.md` §2a): TradingView'da close medyan **40 sn**'de bir, BTC/ETH tam **30 sn**'de bir,
bid/ask medyan **100 sn**'de bir (p90 320-330 sn) değişiyor. Yani bugünkü verimiz, Binance'in herkese açık en yavaş akışından (1000 ms derinlik)
bile **30-100 kat**, bookTicker'dan ise binlerce kat yavaş. [güçlü] (kendi ölçümümüz + resmi belge)

### 1.4 Hız limitleri ve zaman damgası

| Kural | Değer | Kaynak | Etiket |
|---|---|---|---|
| İstek ağırlığı | 6.000 / dakika (IP başına) | [Binance API SSS](https://www.binance.com/en/support/faq/360004492232); [WS API rate limits](https://developers.binance.com/docs/binance-spot-api-docs/websocket-api/rate-limits) | [güçlü] |
| Emir sayısı | SSS: 100 / 10 sn ve 200.000 / 24 sa. WS API örnek yanıtında 50 / 10 sn ve 160.000 / gün. **Güncel değer `exchangeInfo`'dan okunmalı.** | aynı | [güçlü] (değerler belgeler arasında farklı) |
| Aşım | HTTP 429; sürerse otomatik IP yasağı (418), 2 dk'dan 3 güne | [REST limits](https://developers.binance.com/docs/binance-spot-api-docs/rest-api/limits) | [güçlü] |
| WS bağlantıları | 5 mesaj/sn, bağlantı başına ≤ 1024 akış, IP başına 5 dk'da 300 bağlantı, bağlantı **en fazla 24 saat**, sunucu 20 sn'de bir ping | [SBE akış belgesi](https://developers.binance.com/docs/binance-spot-api-docs/sbe-market-data-streams) (JSON akışında da benzer olduğu varsayılır [doğrulanmadı]) | [güçlü] |
| Zaman damgası | İmzalı istekte `timestamp` sunucu saatinden en fazla 1 sn ileride olabilir; `recvWindow` varsayılan 5.000 ms, en fazla 60.000 ms | [REST limits](https://developers.binance.com/docs/binance-spot-api-docs/rest-api/limits) | [güçlü] |

Okuma: Perakende bir bot için limitler bol (günde birkaç yüz emir bile limitin binde biri). Saat senkronu için **sıradan NTP/chrony
yeterli**; Binance'in istediği tolerans saniye düzeyinde, milisaniye değil. [hesap]

---

## 2. Milisaniye ölçeğinde kâr kimin?

### 2.1 Ücret merdiveni: kurumla perakende arasındaki 10-100 kat fark

Binance spot VIP tablosu ([CoinPerps derlemesi](https://www.coinperps.com/learn/binance-vip-program), Binance ücret sayfasıyla uyumlu olduğu
varsayıldı [orta]):

| Seviye | 30 günlük spot hacmi | Maker | Taker | BNB ile (−%25) taker |
|---|---|---|---|---|
| Regular | — | **%0,100** | **%0,100** | %0,075 |
| VIP 1 | 1 milyon $ (+5 BNB) | %0,090 | %0,100 | %0,075 |
| VIP 3 | 20 milyon $ | %0,040 | %0,060 | %0,045 |
| VIP 5 | 150 milyon $ | %0,025 | %0,031 | — |
| VIP 9 | 4 milyar $ | %0,011 | %0,023 | — |

- **VIP merdiveninde spot maker iadesi (rebate) yok** ([CoinPerps](https://www.coinperps.com/learn/binance-vip-program)) [orta].
- Negatif maker ücreti yalnız **Spot Likidite Sağlayıcı Programı**'nda: haftalık maker hacminin %0,15'i → −%0,004, %0,50'si → −%0,006,
  %1'i → −%0,008. Kademe 1 (%0,05 pay ya da haftalık 25 milyon $) ücret %0. Elle başvuru bile 30 günde 20 milyon $ işlem hacmi istiyor
  ([Binance duyurusu, 2024-09-09](https://www.binance.com/en/support/announcement/6311b67d26804bf48c5d62f5beb91202)) [güçlü].
- 2025'te açılan altcoin programı (Altcoin LiquidityBoost) 0,5-1 bp iade veriyor, yine 30 günde > 20 milyon $ hacim şartıyla
  ([The Block, 2025-06-04](https://www.theblock.co/news/markets/2025-06-04-binance-altcoin-spot-liquidity-program-356887)) [orta].
- Binance'in "düşük gecikmeli API" hizmeti (özel IP beyaz listesi, ayrı uç noktalar) yalnız **vadeli** likidite programı üyelerine açık;
  spot için böyle bir hizmet bu belgede yok ([Binance SSS](https://www.binance.com/en/support/faq/detail/7df7f3838c3b49e692d175374c3a3283)) [güçlü].

**[hesap]** VIP 1'e (1 milyon $/30 gün) 50 USDT'lik işlemlerle ulaşmak ayda **20.000 işlem** demek; bu hacimde %0,1 ücretle ödenen komisyon
**~1.000 $/ay**. Ücret indirimi, hacmi "satın alarak" kazanılmıyor.

**[hesap]** Bir kurum (VIP 9 + likidite programı) bir gidiş-dönüşte kabaca −%0,016 (iki maker dolumu, iadeyle) ile +%0,046 (iki taker) arası öder;
perakende %0,15-0,20 öder. Fark **~4 kat (taker) ile sonsuz (iade alan maker)** arası. Milisaniye yarışında kenar 0,1-1 bp düzeyinde olduğundan (aşağıda), bu ücret farkı
tek başına oyunu bitirir.

### 2.2 Gecikme yarışları (latency races) literatürü

| Bulgu | Kaynak | Etiket |
|---|---|---|
| Çok yüksek frekansta fiyatlar arasındaki korelasyon "tamamen çöküyor"; bu "bariz mekanik arbitraj fırsatları" yaratıyor ve hız için "bitmeyen, toplumsal açıdan israf olan bir silahlanma yarışı"na yol açıyor. | [Budish, Cramton, Shim (2015), QJE 130(4)](https://econpapers.repec.org/RePEc:oup:qjecon:v:130:y:2015:i:4:p:1547-1621) | [güçlü] |
| LSE hisse verisi: ortalama yarış **79 mikrosaniye**; yarışlar günlük hacmin ~%20'si; likiditeye "vergi" ~**0,53 bp**; dünya hisse piyasalarında yılda ~5 milyar $. Kâr ağırlıkla ilk altı HFT firmasında. | [Aquilina, Budish, O'Neill — NBER Digest 2021/10](https://www.nber.org/digest-202110/race-exploit-stock-price-differences-between-exchanges); [NBER w29011](https://www.nber.org/papers/w29011) | [güçlü] (hisse senedi; kripto değil) |
| Bybit ve Binance'te milyonlarca gerçek piyasa emriyle canlı deney: beklenen ve gerçekleşen dolum arasındaki fark oynaklık, **gecikme** ve defter likiditesiyle güçlü ilişkili. **Kârlı olacak emirler sistematik olarak daha kötü doluyor** (ters seçim). Pazarlanabilir limit emirde asıl maliyet "hemen dolamama" olasılığı. Örnek: 2 bp kazandıracak bir emirde Binance'te ~0,3 bp kayma. | [Albers vd. (2025)](https://ideas.repec.org/a/taf/quantf/v25y2025i6p919-947.html) | [orta] (tek hakemli çalışma; araştırmacılar AWS Tokyo'da ortak konumluydu) |
| Bitcoin borsaları arasında gecikmeli izleme **15 saniyeye kadar**; ama arbitraj yalnız en düşük ücret ve orta fiyattan dolum varsayımıyla kârlı görünüyor; ücret, kayma ve likidite asıl engel. | [Schei (2019), CBS yüksek lisans tezi](https://research-api.cbs.dk/ws/portalfiles/portal/59795067/612646_High_Frequency_Lead_Lag_Relationships_in_The_Bitcoin_Market.pdf) | [zayıf] (tez; 2019 verisi) |
| Kurumsallaşma: Wintermute'un tezgâh üstü (OTC) spot hacminin %72'si kurumsal (2026 ilk yarı, 2025 ikinci yarıda %61). | [Northeast Times, 2026-07-31](https://northeasttimes.com/2026/07/31/wall-street-now-drives-most-crypto-trading-reshaping-the-market/) | [zayıf] (tek masa; Binance emir defteri payı değil) |
| Binance spot emir defterinde Wintermute, Jump vb. firmaların payı | Kaynaklı bir sayı bulunamadı | [doğrulanmadı] |

Mekanizma (Glosten-Milgrom / Budish çerçevesi): Kotasyon veren taraf (maker), fiyat başka yerde değiştiğinde kotasyonunu geri çekmekte
**yavaş kalırsa**, daha hızlı biri o bayat kotasyonu "avlar" (sniping). Maker bu riski spread'e ekler. Dolayısıyla kısa vadeli piyasa yapıcılığın
kârı = spread + iade − ters seçim − ücret; ve ters seçim, **göreli** gecikmeyle belirlenir: ikinci en hızlı olmak, en yavaş olmakla aynıdır.

Kuyruk önceliği: Merkezi limit emir defterinde aynı fiyattaki emirler zaman sırasıyla dolar (fiyat-zaman önceliği). Binance belgelerinde bunun
açık ifadesini bu oturumda okumadım [doğrulanmadı], ama standart kuraldır. Fiyat adımı büyük paritelerde (XLM, ADA: bir adım %0,08; KITE %0,11;
`firsat_analizi`, kırmızı takım E4) en iyi fiyatta uzun kuyruk oluşur ve kuyruğun başı **tamamen hız yarışıdır**.

### 2.3 Gecikme kademelerine göre perakende bot: nerede rekabet eder, nerede kesin kaybeder?

Varsayım: Regular hesap (%0,1, BNB ile %0,075), yalnız spot, yalnız long, 50-1.000 USDT. Kurum: Tokyo'da < 1-2 ms, VIP/likidite programı ücreti.

| Strateji | 10 ms (Tokyo VPS) | 100 ms (Asya VPS) | 1 sn (ev, iyi gün) | 10 sn | Gerekçe |
|---|---|---|---|---|---|
| Piyasa yapıcılığı (kotasyon verme, spread toplama) | **Kaybeder** | Kaybeder | Kaybeder | Kaybeder | Her dolumda %0,1 ödersin; kurum ~%0 öder ya da iade alır. Ters seçim göreli gecikmeyle: 10 ms bile ortak konumlu 1 ms'ye göre "yavaş". [güçlü mekanizma + hesap] |
| Bayat kotasyon avcılığı, borsalar arası / vadeli-spot gecikme arbitrajı | **Kaybeder** | Kaybeder | Kaybeder | Kaybeder | Yarış mikrosaniye-milisaniye; kenar < 1 bp (LSE: 0,53 bp); taker ücreti 10 bp. [güçlü] |
| Haber / listeleme duyurusu tepkisi | Kaybeder (çoğunlukla) | Kaybeder | Kaybeder | Kaybeder | Aynı saniyede alan cüzdanlar, duyurudan önce alanlar (§4.3). [zayıf-orta] |
| Dakika ölçeğinde momentum / geri dönüş (bizim V01-V24) | Kaybeder (maliyet) | Kaybeder | Kaybeder | Kaybeder | Sorun hız değil: ölçülen etkiler %0,01-0,10, maliyet %0,27 (`canli_mikro_yapi.md`). Hız bunu düzeltmez. [güçlü, kendi verimiz] |
| Saat ölçeğinde kurallar (veto, kaskad sonrası 60 dk) | Rekabet edebilir | Edebilir | Edebilir | Edebilir | Gecikme, hareketin yanında önemsiz (§3). Kâr kanıtı ayrıca yok. |
| Gün-hafta ufku (KT1 trend, konsey kararı) | Gereksiz hız | Gereksiz | **Yeterli** | **Yeterli** | 250 ms ya da 10 sn gecikme günlük hareketin ~binde biri. [hesap] |
| Uygulama kalitesi (taze fiyatla dolum, borsada stop) | Biraz daha iyi | Yeterli | Yeterli | Sınırda | §4. Fark yaratan hız değil **süreklilik** (sunucu ayakta mı). |

---

## 3. Maliyet duvarı: milisaniyede fiyat ne kadar oynar?

**[hesap]** Rastgele yürüyüş varsayımıyla hareketin standart sapması σ(t) = σ_1sa × √(t / 3600 sn). σ_1sa için kendi ölçtüğümüz BTC saatlik
oynaklığının ortası %0,5 alındı (`canli_mikro_yapi.md` §1: %0,37-0,59). Alt'lar kabaca 1,5-2 kat. Çok kısa aralıklarda fiyat adımı ve
alış-satış sıçraması bu tahmini bozar (gerçek dağılım "ya sıfır ya bir adım"dır); büyüklük mertebesi için yeterli.

| Gecikme / ufuk | Tipik hareket (σ), BTC | Tek yön taker ücretine (%0,1) oranı | Gidiş-dönüşe (%0,2) oranı |
|---|---|---|---|
| 10 ms | %0,0008 (0,08 bp) | 1/120 | 1/240 |
| 100 ms | %0,0026 (0,26 bp) | 1/38 | 1/76 |
| 250 ms (İstanbul→Tokyo) | %0,0042 (0,42 bp) | 1/24 | 1/48 |
| 1 sn | %0,0083 (0,83 bp) | 1/12 | 1/24 |
| 10 sn | %0,026 | 1/4 | 1/8 |
| 100 sn (TV bid/ask bayatlığı) | %0,083 | 0,8 | 0,4 |
| 1 saat | %0,5 | 5 | 2,5 |
| 1 gün (√24) | ~%2,4 | 24 | 12 |

Kendi ölçümlerimizle karşılaştırma:
- Ölçülen medyan mutlak hareket (TV close): 1 dk 3 bp, 5 dk 10 bp, 15 dk 18 bp, 60 dk 38 bp (kırmızı takım E2); 93 paritede 5 dk medyan %0,115,
  15 dk %0,262 (`canli_mikro_yapi.md` §2d). Gidiş-dönüş maliyet ≈ %0,27 (komisyon %0,2 + spread). **15 dakikalık tipik hareket bile maliyetin
  altında.** Milisaniye ölçeğinde hareket maliyetin **yüzde biri** mertebesinde. [güçlü, kendi verimiz + hesap]
- Ölçülen bütün öngörücü etkiler %0,01-0,10 (BTC öncülüğü 1 dk'da ~%0,05). Bunların hiçbiri hızlanınca maliyeti geçecek büyüklükte değil; tersine,
  öncülüğün bir kısmı TV'nin bayatlığından geliyor (`canli_mikro_yapi.md` §2b) — gerçek akışla büyük olasılıkla **küçülür**.
- Sonuç: Perakende ücretiyle, işlem başına kenar en az %0,15-0,27 olmalı. Bu büyüklükte hareket ancak **saatler-günler** ölçeğinde tipik.
  Milisaniye, maliyet duvarının en yüksek olduğu ölçektir.

Ek maliyet (belirsiz): TBMM'de görüşülen kripto **işlem vergisi** (binde 3 mü on binde 3 mü, yürürlük, yurt dışı platform uygulaması
[doğrulanmadı], konsey §2.5). Binde 3 doğruysa her satışa ~%0,3 eklenir; bu, yüksek frekansı tümüyle kapatır.

---

## 4. Perakendenin hızdan gerçekten fayda gördüğü dar alanlar

### 4.1 Bayat fiyattan dolmamak (kayma azaltma) — EVET, ama gereken hız "saniye", milisaniye değil

- Bugünkü sorun: TV bid/ask medyan 100 sn bayat, close %35 oranında bayat bid-ask aralığının dışında (`canli_mikro_yapi.md` §2a);
  aynı kuralın iki dolum modeli arasında ortalama **-14 bp** fark (kırmızı takım E4).
- **[hesap]** §3 tablosuna göre 100 sn bayatlık ~%0,08 (8 bp) σ'lık dolum hatası taşır. Evden bookTicker (≈ 250 ms) bunu ~0,4 bp'ye, Tokyo
  VPS (≈ 2-10 ms) ~0,1 bp'ye indirir. **Kazancın %95'inden fazlası "TV → herhangi bir gerçek zamanlı akış" adımında; "ev → Tokyo" adımı
  kalan ~0,3 bp.**
- Albers vd.: ortak konumlu bir bot bile kârlı emirlerde ters seçime uğruyor (2 bp'lik emirde ~0,3 bp) [orta]. Bu, Tokyo'nun bile bedava
  olmadığını, ama bu kaymanın bizim ölçtüğümüz 14 bp'lik model belirsizliğinin çok altında kaldığını gösteriyor.
- Pratik: piyasa emri yerine **sınırlı pazarlanabilir limit emir** (ör. en iyi fiyat + en fazla 1-2 adım) kaymayı sınırlar; bedeli dolamama
  olasılığıdır (Albers vd.'nin ana bulgusu) [orta].

### 4.2 Stop emirlerinin borsada tutulması (OCO) — EVET, ve hızdan çok daha önemli

- Binance spot şu emir tiplerini destekliyor: `STOP_LOSS`, `STOP_LOSS_LIMIT`, `TAKE_PROFIT(_LIMIT)`, `LIMIT_MAKER`; emir listeleri **OCO**
  (biri dolarsa öteki iptal), OTO, OTOCO (giriş dolunca OCO otomatik kurulur) ([Binance trading endpoints](https://developers.binance.com/docs/binance-spot-api-docs/rest-api/trading-endpoints)) [güçlü].
- İz süren (trailing) stop: `trailingDelta` baz puan cinsinden, `STOP_LOSS(_LIMIT)` ve `TAKE_PROFIT(_LIMIT)` ile ve OCO'nun koşullu bacağında
  kullanılabiliyor ([Trailing Stop SSS](https://developers.binance.com/docs/binance-spot-api-docs/faqs/trailing-stop-faq)) [güçlü].
  Tetiğin borsa tarafında izlendiği belgede açıkça yazmıyor; borsada açık emir olarak durduğu için öyle kabul edilir [orta].
- **Bizim kanıtımız:** NEAR %-9,41 (-4,71 USDT), çünkü %1 iz süren stop ağ kesintisinde çalışamadı (GUNLUK 12-16; konsey C7). Borsada duran
  bir stop bu olayı ev internetinden bağımsız hâle getirirdi. [güçlü, kendi kaydımız]
- Sınır: `STOP_LOSS` (piyasa) kaskadda kötü fiyattan dolar; `STOP_LOSS_LIMIT` hiç dolmayabilir. 10 Ekim 2025'te 60 saniyede 3,21 milyar $
  tasfiye oldu (konsey PY-1, [CoinGecko](https://www.coingecko.com/learn/october-10-crypto-crash-explained)). Borsada stop, "ev botu" stopundan
  iyidir ama kaskadda garanti değildir. [orta]

### 4.3 Olay tepkisi (listeleme duyurusu) — HAYIR, pratikte kurumlara ve içeriden bilgisi olanlara kaybediliyor

| Kanıt | Kaynak | Etiket |
|---|---|---|
| Bir cüzdan, Binance'in MOODENG vadeli kontrat listeleme duyurusuyla **aynı saniyede** Solana DEX'inde 1.300 SOL'luk alım yaptı, ~2 dk sonra 809 SOL (~140 bin $) kârla sattı; bir gün önce GOAT'ta benzeri. Bot mu içeriden bilgi mi, belirsiz. | [Finbold, 2024-10-25 (Lookonchain'e dayanarak)](https://finbold.com/insider-trading-trader-buys-memecoins-in-the-same-second-of-binance-listings/) | [zayıf] (zincir üstü analist; tek olay) |
| Bir cüzdan GNS'yi Binance listelemesinden ~30 dk önce 208 bin $'a aldı, listeleme sonrası %51 yükselişte 107 bin $ kârla sattı; aynı cüzdan daha önce tekrarlı "listeleme öncesi alım" iddialarında anılmış. | [Decrypt (Lookonchain)](https://decrypt.co/121651) | [zayıf] |
| 1.844 listeleme: hareketin çoğu **duyuru öncesi penceresinde**; "listeleme, duyurudan daha az katalizör"; fiyat listelemeden kısa süre sonra yatay/negatif, iki haftada büyük ölçüde geri döner. Yazar, önceden bilgi sızıntısı/ön alım sorusunu açıkça soruyor. | [The Tie, 2026](https://www.thetie.io/insights/what-does-an-exchange-listing-actually-deliver-in-2026) | [orta] (uygulayıcı, büyük örneklem) |
| Binance duyurudan ~4 saat sonra listeliyor; bu sürede DEX fiyatları yükseliyor, sonra CEX'te satılıyor (CZ'nin kendi ifadesi). | [Cointelegraph Magazine](https://cointelegraph.com/magazine/binance-cz-cexs-immediately-list-dexs-concerns) | [zayıf] (röportaj/açıklama) |
| 2025 Binance spot listelemeleri, ilk gün kapanışından tutulsaydı sepet ~%71 kayıp. | [AMBCrypto/Messari](https://ambcrypto.com/messari-data-shows-binances-2025-listings-down-71-on-average/) (konsey PY-2) | [orta] |

Okuma: (1) Duyuru tepkisinin ilk saniyesi bot/içeriden bilgi yarışıdır; İstanbul'dan 250 ms gecikmeli, duyuru sayfasını izleyen bir perakende
bot en iyi ihtimalle onların sattığı fiyattan alır. (2) Kalan ufuklarda (gün-hafta) listelemenin beklenen getirisi negatif. Hız burada
**bir avantaj değil, ters seçimin hızlandırılmış hâlidir.** Konseyin kararı (yeni listelemeyi dışlama vetosu, KT2 gölge çalışması) tutarlı.

### 4.4 Maker emirleriyle ücret düşürme — Regular hesapta ÜCRET DÜŞMÜYOR

- Regular seviyede **maker = taker = %0,1** (BNB ile ikisi de %0,075) ([CoinPerps](https://www.coinperps.com/learn/binance-vip-program)) [orta].
  Yani maker emir komisyonu azaltmaz; yalnız **spread'i geçmeme** kazancı sağlar.
- **[hesap]** Kazanç ≤ yarım spread. Dar spreadli paritelerde (medyan %0,025, `canli_mikro_yapi.md` §2c) bu ~1 bp; orta paritelerde ~3-4 bp.
  Bedeli: dolamama ve ters seçim (fiyat aleyhine gidince dolarsın, lehine gidince kaçırırsın; Albers vd.). `LIMIT_MAKER` (post-only) emir,
  taker olacaksa reddedilir ([Binance](https://developers.binance.com/docs/binance-spot-api-docs/rest-api/trading-endpoints)) [güçlü].
- Gün ufkunda giriş acil değilse, "en iyi alış fiyatına post-only, N dakika dolmazsa pazarlanabilir limit" kuralı makul bir uygulama
  iyileştirmesidir. Bu, saniye ölçeğinde yönetilir; milisaniye kuyruk yarışına girmez. [hesap, sınanmadı]

---

## 5. Altyapı, maliyet ve hukuki çerçeve (yalnız bilgi)

### 5.1 Sunucu maliyeti

| Seçenek | Fiyat | Not | Etiket |
|---|---|---|---|
| AWS Lightsail (Linux) | 5 $/ay (0,5 GB), 7 $/ay (1 GB), 12 $/ay (2 GB); yalnız IPv6 ile 3,5 $'dan | Sayfada Tokyo için ayrı fiyat yok; aynı olduğu varsayıldı | [AWS Lightsail fiyatları](https://aws.amazon.com/lightsail/pricing/) [orta] / Tokyo fiyatı [doğrulanmadı] |
| Vultr en ucuz bulut sunucu | 2,5 $/ay (1 vCPU, 0,5 GB) | Sayfada konum listesi okunamadı | [Vultr fiyatları](https://www.vultr.com/pricing/) [orta] / Tokyo [doğrulanmadı] |
| Gerçek ortak konum (aynı AZ, FIX, VIP) | — | FIX emir girişi VIP ister (Glassnode); düşük gecikme hizmeti yalnız vadeli LP'lere | [orta] |

- WebSocket istemcisi: Python `websockets`/`aiohttp` ya da Binance'in resmi bağlayıcısı yeterli; 24 sa'te bir kopma, 20 sn ping/pong ve
  yeniden bağlanma mantığı zorunlu (§1.4). Gün ufkunda REST bile yeterli.
- Saat: NTP/chrony; tolerans saniye düzeyinde (§1.4).
- **[hesap]** Aylık 5-12 $'lık bir sunucu, Regular ücretle **~5-12 bin USDT'lik** işlem hacminin komisyonuna eşit (%0,1). 1.000 USDT'lik bir
  hesapta gün ufkunda ayda ~10 gidiş-dönüş yapan bir strateji ~20 USDT komisyon öder; sunucu bunun %25-60'ı kadar ek sabit maliyet. Küçük hesapta
  altyapı maliyeti göz ardı edilemez, ama milisaniye için değil **süreklilik** için ödenmeye değer.

### 5.2 Türkiye'den erişim ve yasal çerçeve (bilgi; engel aşma önerisi değildir — CLAUDE.md kural 3)

| Olgu | Kaynak | Etiket |
|---|---|---|
| Türkiye'de kripto varlık hizmet sağlayıcısı kurmak/işletmek **SPK izni** gerektiriyor (6362 s. SPKn md. 35/B); Türkiye'yi hedefleyen yurt dışı platform (Türkçe site, yerel pazarlama vb.) izinsiz faaliyet sayılabilir, SPK erişim engeli isteyebilir (md. 99/A). | [Av. Bilal Alyar, 2026-12-11](https://bilalalyar.av.tr/binance-turkiye-yasal-durum-rehber/) | [orta] (hukuk bürosu yazısı; kanun metni bu oturumda okunmadı) |
| SPK'nın "faaliyette bulunanlar" **geçici listesinde** "Binance Turkey Kripto Varlık Alım Satım Platformu AŞ" (eski adı BN Teknoloji AŞ) var; Binance global yok. Liste "izinli olduğu anlamına gelmez" notunu taşıyor. | [SPK listesi](https://spk.gov.tr/kurumlar/kripto-varlik-hizmet-saglayicilar/faaliyette-bulunanlar-listesi) (2026-12-21 okuması) | [güçlü] |
| Temmuz 2024'te düzenleme yürürlüğe girince Binance TR, Türkçe dil seçeneğini 3 ayda kaldıracağını ve Türk kullanıcılara doğrudan pazarlamayı durduracağını, Binance'in Türkiye'den "bazı hizmet güncellemeleriyle" erişilebilir kalacağını açıkladı. | [Paratic, 2024-07-02](https://paratic.com/binanceden-duzenleme-aciklamasi-turkce-dil-secenegi-kaldiriliyor/) | [orta] |
| SPK Aralık 2024'te izinsiz platformlara (MEXC, Bitmart, CoinEx, BitMEX, Poloniex, HTX vb.) erişim engeli başlattı; Binance global bu haberde yok. | [Habertürk, 2024-12-13](https://www.haberturk.com/kripto-para-borsalarina-erisim-engeli-3746358-ekonomi) | [orta] |
| Sahibin Mac'inden: Binance global, OKX ve hatta BtcTurk "connection reset"; Binance TR'nin `api.binance.me` uç noktası erişilebilir (BTCTRY 20 kademe). Bir içerik filtresi şüphesi var, aşılmadı. | `lab/GUNLUK.md` 12-12 | [güçlü] (kendi testimiz) / sebep [doğrulanmadı] |
| Bulut ortamımızdan api.binance.com 451 (bölge kısıtı). | GUNLUK 12-11 | [güçlü] |
| 7518 sayılı Kanun'un numarası ve yürürlük tarihi (2 Temmuz 2024 olarak bilinir) | birincil kaynaktan okunmadı | [doğrulanmadı] |

Bu proje için anlamı (karar sahibin):
- Bir Türkiye sakininin Binance global'i Tokyo'daki bir sunucudan kullanması **hukuki bir sorudur**; teknik olarak Tokyo'dan erişim açık
  (Glassnode, CCXT, Albers vd. Tokyo'dan bağlanıyor). Kırmızı takım Soru 2'deki "kısıtsız ülkede kendi sunucumuz kural 3'e girer mi"
  sorusu hâlâ açık; bu belge cevap vermiyor. Gerçek paraya geçmeden önce **hukuk + mali müşavir** görüşü (vergi dahil) önerilir.
- SPK listesindeki Binance TR'nin API'si ve emir defteri derinliği/ücretleri ayrı bir araştırma konusu; eşleştirme motorunun yeri ve
  gecikmesi [doğrulanmadı].

---

## 6. Bu projeye sonuç

### 6.1 Milisaniye hedef mi?

**Hayır.** Gerekçe, kanıt sırasıyla:
1. **Maliyet duvarı** [güçlü + hesap]: 100 ms'deki tipik hareket tek yön ücretin ~1/40'ı; ölçtüğümüz bütün kısa vadeli etkiler maliyetin 1/2-1/20'si.
2. **Ücret asimetrisi** [güçlü]: Regular %0,1 / maker iadesi yok; kurumlar ~%0 ya da iade. Milisaniye kenarları (< 1 bp) bu farkın onda biri bile değil.
3. **Göreli gecikme** [güçlü mekanizma]: Yarışı ikinci gelen kaybeder. Tokyo VPS'te 10 ms bile, aynı AZ'deki 1 ms'lik ortak konumlu firmaya
   göre yavaş; FIX ve düşük gecikme hizmetleri VIP/LP şartlı.
4. **Kendi verimiz** [güçlü]: 367 işlemde ortalama %-0,48, zararın ~%42'si komisyon; rastgele kontrol maliyet kadar kaybediyor. Hız bu tabloyu
   değiştirmez; daha az işlem ve daha uzun ufuk değiştirir (konsey §5.1).

### 6.2 Hız neye lazım? Uygulama kalitesine

| Gereken | Hedef | Neden |
|---|---|---|
| Taze fiyat | saniye altı (bookTicker/aggTrade); TV'nin 30-120 sn'si kabul edilemez | Dolum hatasının ~%95'i burada (§4.1) |
| Borsada stop/OCO/OTOCO | her açık pozisyonda | Kesintide korumayı borsaya devretmek (§4.2) |
| Sınırlı pazarlanabilir limit / post-only giriş | emir başına | Kaymayı sınırlar; Regular'da ücret düşürmez (§4.4) |
| Süreklilik | ≥ %99 çalışma | Gün ufkunda asıl risk kesinti, gecikme değil |
| Saat senkronu | NTP | Binance toleransı saniye (§1.4) |

### 6.3 Sahibin notu: "gerçek işlemde internet sorunu olmaz"

Kayıtlar bunun tersini söylüyor [güçlü, kendi verimiz]:
- Lab'ın çalışma süresi ~%7: 81 saat ve 23 saat kesinti; 4.521 TLS zaman aşımı, 1.825 DNS hatası (kırmızı takım E1).
- Sahibin kendi notu: "evde olmadığında internet kapalı oluyor" (GUNLUK 12-16 21:25).
- Ev hattında Binance global, OKX ve BtcTurk "connection reset" (GUNLUK 12-12) — gerçek işlem botu bu hatta **hiç** çalışmayabilir.
- İstanbul-Tokyo yolunda bile ping ara ara 250 ms'den ~1,5 sn'ye sıçrıyor ([WonderNetwork](https://wondernetwork.com/pings/Istanbul/Tokyo)).
- Binance WebSocket bağlantıları en fazla 24 saat yaşıyor; her bot yeniden bağlanmayı zaten ele almak zorunda (§1.4).

**Öneri: bot evde değil, sürekli açık bir sunucuda çalışmalı.** Gün ufkunda sunucunun yeri (Tokyo / Frankfurt / İstanbul) gecikme için
önemsiz (250 ms'deki tipik hareket, günlük hareketin ~1/500'ü [hesap]); önemli olan (a) sürekli açık olması, (b) yasal erişimin netliği, (c) her pozisyonun
borsada stop/OCO ile korunması, (d) veri gelmezse "yeni giriş yok" varsayılanı (konsey §5.1 madde 5). Tokyo ancak yasal olarak uygunsa ve
saniye altı uygulama hedefleniyorsa küçük bir ek kazanç sağlar (~0,3 bp/emir, §4.1). Konum kararı kural 3 ve hukuk görüşüne bağlı; sahibe aittir.

---

## 7. Ucuz canlı ölçüm önerileri (gerçek emir yok, API anahtarı yok, engel aşma yok)

Her biri bir **veri kalitesi ölçümüdür**, strateji değildir; parametre ayarlanmaz (kural 2). Lab'a girerse `DENEMELER.md`'de "ölçüm" olarak
not edilmesi yeterli olabilir (deneme sayısına etkisi sahibin kararı).

| # | Ölçüm | Nasıl | Ne öğreniriz | Maliyet |
|---|---|---|---|---|
| M1 | **TV gecikmesinin gerçek Binance'e göre ölçümü** | Kaydedilmiş TV görüntülerinin (zaman damgalı close) aynı günün `data.binance.vision` aggTrades dosyasıyla (ms zaman damgalı işlemler) karşılaştırılması: her TV close değerinin Binance'te en son ne zaman işlem gördüğü → "TV yaşı" dağılımı. Bir kerelik keşif. | TV'nin 30-120 sn bayatlığının ne kadarı TV'nin kendi gecikmesi, ne kadarı 10 sn çekim aralığı; B1/B2 dolum modellerinden hangisinin gerçeğe yakın olduğu; BTC öncülüğünün ne kadarının bayatlık olduğu (`canli_mikro_yapi.md` §2b sorusu). | Sıfır (bulutta erişilebilir, GUNLUK 12-11) |
| M2 | **Kâğıt broker'da gerçek fiyatla geriye dönük dolum denetimi** | Kapanmış kâğıt işlemlerin giriş/çıkış anları için aynı dosyadan gerçek son işlem fiyatı ve ±1 sn aralığı → kâğıt dolum ile gerçek fiyat farkı (bp). Strateji kuralı değişmez. | Kırmızı takım E4'teki ±15-30 bp ölçüm hatasının gerçek değeri. | Sıfır |
| M3 | **Ağ sürekliliği ve RTT günlüğü (Mac)** | Mac'te 1 dk'da bir TV tarayıcısına ve `api.binance.me` herkese açık uç noktasına (sahip onayıyla, kimliksiz) bağlantı süresi + başarı/başarısızlık kaydı. | Gerçek "çalışma süresi" ve gecikme dağılımı; filtre/kesinti saatleri. Asıl darboğazın ölçüsü. | Sıfır |
| M4 | **Binance TR herkese açık kotasyon tazeliği** | `api.binance.me` herkese açık bookTicker/derinlik (varsa USDT paritesi) 1 sn aralıkla, Mac'ten. TV bid/ask ile aynı anlarda karşılaştırma. | Yasal ve erişilebilir bir kaynağın TV'den ne kadar taze olduğu; Binance TR fiyatının global'e yakınlığı. | Sıfır; sahip onayı gerekir (önceki TR testi onay istedi) |
| M5 | **Gelecekte erişim olursa: bookTicker kotasyon ömrü** | Herkese açık `@bookTicker` (anahtarsız) ile en iyi alış/satışın değişmeden kaldığı süre dağılımı; ayrıca "Δt sonra orta fiyat değişimi" eğrisi (Δt = 0,1 / 0,25 / 1 / 10 sn). | §3 tablosunun gerçek veriyle hâli: 250 ms gecikmenin (ev) ve 10 ms'nin (Tokyo) bp cinsinden maliyeti. Milisaniye sorusuna kesin cevap. | Yasal erişime bağlı (kural 3) |
| M6 | **Gölge emir defteri simülasyonu (M5 ile)** | Karar anında "şu an gönderseydim" ile "250 ms / 2 sn / 30 sn sonra dolsaydı" fiyatları, hiç emir göndermeden. | Gecikme kademesi başına uygulama maliyeti; konum (ev/Tokyo) kararının sayısal dayanağı. | M5 ile aynı |

Öncelik: **M1 ve M2** (bugün, sıfır maliyet, en büyük belirsizliği — dolum modelini — doğrudan ölçer), sonra **M3** (sürekliliği ölçer).
M5-M6 ancak yasal gerçek zamanlı erişim varsa.

---

## 8. Açık sorular ve doğrulanamayanlar

1. Binance spot emir onay (ACK) süresi için kaynaklı bir sayı bulunamadı [doğrulanmadı]. Ölçmek API anahtarı ister (kural 1) → şimdilik ölçülemez.
2. Binance spot emir defterinde kurumsal piyasa yapıcıların payı [doğrulanmadı].
3. Fiyat-zaman önceliğinin Binance belgesindeki ifadesi bu oturumda okunmadı [doğrulanmadı] (standart kural).
4. Lightsail/Vultr Tokyo fiyatının genel fiyatla aynı olduğu varsayıldı [doğrulanmadı].
5. İşlem vergisi oranı ve yurt dışı platformlara uygulanışı [doğrulanmadı] (konsey §6 madde 4).
6. Sahibe: Bot sunucusunun yeri (kural 3 yorumu, kırmızı takım Soru 2) ve gerçek paradan önce hukuk/vergi görüşü.

---

## 9. Özet

1. Binance'in eşleştirme motoru AWS Tokyo'da (dört bağımsız kaynak; Binance'in kendi beyanı yok) [orta-güçlü].
2. Tokyo içinden gecikme ~1-8 ms; Londra/Frankfurt ~230 ms; İstanbul-Tokyo ping'i 252-282 ms, sıçramalarda ~1,5 sn.
3. Resmi akışlar: bookTicker/trade gerçek zamanlı, derinlik 100 ms; TV verimiz 30-120 sn bayat (30-1000+ kat yavaş).
4. Regular ücret maker = taker = %0,1 (BNB %0,075); maker iadesi yalnız haftalık maker hacminin ≥%0,15'ini yapanlara; kurumla ücret farkı ≥4 kat.
5. Gecikme yarışları mikrosaniye ölçeğinde, kenar < 1 bp (LSE: 79 µs, 0,53 bp); kazananlar birkaç HFT firması [güçlü].
6. Binance/Bybit canlı deneyi: kârlı olacak emirler sistematik olarak kötü doluyor (ters seçim) [orta].
7. 100 ms'deki tipik BTC hareketi ~0,26 bp = tek yön ücretin ~1/40'ı; milisaniye, maliyet duvarının en yüksek olduğu ölçek [hesap].
8. Kendi verimizde 15 dk'lık tipik hareket bile maliyetin altında; tüm etkiler %0,01-0,10 [güçlü].
9. Perakende her milisaniye stratejisinde (piyasa yapıcılığı, gecikme arbitrajı, duyuru avı) kesin kaybeder.
10. Listeleme duyurusu: aynı saniyede alan cüzdanlar ve duyuru öncesi alım kanıtı; sonrası ortalamada negatif [zayıf-orta].
11. Hızın gerçek faydası: bayat fiyattan dolmamak — kazancın %95'i "TV → herhangi gerçek zamanlı akış" adımında, "ev → Tokyo" yalnız ~0,3 bp.
12. Borsada duran OCO/OTOCO/iz süren stop, kesintide korumayı sağlar (NEAR %-9,41 dersi); Regular'da maker emir ücret düşürmez.
13. "Gerçek işlemde internet sorunu olmaz" notu kayıtlarla çelişiyor (%7 çalışma, 81+23 sa kesinti, filtre şüphesi): bot sürekli açık sunucuda olmalı; yeri hukuki karar.
14. Ucuz ölçüm: TV kayıtlarını `data.binance.vision` ms damgalı işlemleriyle karşılaştırıp TV gecikmesini ve kâğıt dolum hatasını ölçmek (M1-M2).

**Tek cümle:** Milisaniyelik yarışı, bizden 4 kat ile sonsuz kat ucuz işlem yapan ve borsanın yanında, Tokyo'da oturan kurumlar kazanır. Bizim için doğru
hedef hız değil; saniye altı taze fiyat, borsada duran stoplar ve kesintisiz bir sunucuyla gün ölçeğinde az işlem yapmaktır.
