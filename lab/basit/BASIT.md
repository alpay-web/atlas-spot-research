# lab/basit — basit kurallar ailesi (günde bir karar, gün-hafta tutma)

Durum: 2026-12-16. Kod ve testler hazır. Entegre değil, `DENEMELER.md`'ye yazılmadı. Kod `lab/basit/basit.py` (saf stdlib),
testler `lab/basit/test_basit.py` (21 test, `python3 -m pytest -q lab/basit`). `ruff check lab/basit` temiz.
Hizalandığı karar: `lab/KARARLAR.md` 2026-12-16 madde 3 ve `docs/arastirma/kripto_konseyi_2026-12-16.md` §5.2. Öncelik KT1, KT1-R,
KT1b ve KT5'te. Gerekçeli iki ek kural var: E1 ve E2.

Sahibin isteği "çok basit bir yöntemle çok yüksek getiri" idi. Buna açık cevap şu: **literatürde bunu düzeltmelerden sonra sistematik olarak
veren basit bir kural yok.** Kriptodaki büyük getiriler boğa evrelerinde piyasada bulunmaktan (beta) geldi. Basit kuralların yapabileceği,
betayı seçici taşımaktır: yükselişte içeride, düşüşte nakitte. Yüksek getiri ancak bunun sonucu olarak, sonraki bir boğa evresinde gelebilir.
Aşağıdaki kurallar bunu en az serbestlik derecesiyle ölçmek için kuruldu.

## 1. Kurallar

Ortak koşullar: her giriş 50 USDT'lik bir dilim. B2 dolum: kotasyon yenilenmeden ya da 180 sn dolmadan dolum yok; alış max(ask, son fiyat),
satış min(bid, son fiyat). Komisyon her yönde %0,1. Karar her UTC gününde 00:10'dan sonraki ilk görüntüde bir kez verilir. Gün içi stop yok.
Evren lab'ınki: 93 parite, `run.py` EXCLUDE uygulanmış.

| Ad | Tek cümle tanım | Parametreler (yuvarlak, sabit) | Dayanak ve kanıt | Beklenen tutma | Eşli kontrol |
|---|---|---|---|---|---|
| **KT1** mutlak trend | 30 günlük getirisi > 0 olan paritelerden en güçlü 5'ini tut; BTC'nin 30 günlüğü ≤ 0 ise yeni giriş yok; 7 gün sonra aday ve ilk 10 içinde kalan kalır, kalmayan çıkar; günlük bakışta -%20 felaket çıkışı | 30 g, K=5, H=10, 7 g, -%20 (konsey tablosu) | Zaman serisi momentumu [orta] (§2) | 7-21 gün | KT1-R |
| **KT1-R** | Her karar günü KT1'in tuttuğu SAYIDA pozisyon; seçim evrenden rastgele; aynı 7 gün asgari tutma ve felaket kuralı; fazlalık 7 günü dolmuşlar arasından rastgele çıkar | KT1'inkiler + tohum | Kontrol | KT1 ile aynı | — |
| **KT1b** | KT1'in aynısı, evren yalnız BTC ve ETH (2 dilim) | KT1 ile aynı | Zaman serisi momentumu, büyük paritelerde [orta]; "alt evreni gerekli mi" sorusu | Haftalar-aylar | KT1 ile eşli fark ve BTC/ETH al-tut. Rastgele kontrol yok: 2 paritelik evrende anlamsız |
| **KT5** ufuk merdiveni | Günde 4 rastgele anda rastgele bir parite; her girişe 1 sa / 4 sa / 24 sa / 7 g sabit çıkış; stop yok | 4/gün, 4 ufuk | Ölçüm aracı, sinyal değil: maliyet ufukla gürültü içinde kayboluyor mu? | 1 sa-7 g | Kendi içinde eşli (aynı giriş, dört çıkış) |
| **E1** ters trend (deneysel) | KT1'in aynısı ama ters: 30 günlük getirisi < 0 olanlardan en kötü 5'i; piyasa kapısı yok | KT1 ile aynı | **[zayıf/ters]**. Trend literatürüne aykırı. Dobrynskaya'nın "4-6 haftada geri dönüş" bulgusu lehine | 7-21 gün | E1-R (KT1-R'nin aynı mekanizması) |
| **E2** oynaklık hedefli BTC/ETH (deneysel) | BTC ve ETH'ye 50 USDT × min(1, %3 / (günlük ATR14 / fiyat)); haftanın ilk karar gününde yeniden ayarla; 5 USDT altı fark için emir yok | hedef %3/gün ATR | Oynaklık hedefleme [orta, tek kaynak] | Sürekli | E2-K: aynı takvimde, E2'nin o güne kadarki ortalama ağırlığıyla sabit ağırlık |
| ALTUT-SEPET | 93 paritenin eşit ağırlıklı al-tut sepeti (gölge, işlem yok) | — | Pasif kıyas (KARARLAR kademe 2) | — | — |
| ALTUT-BTCETH | BTC/ETH 50/50 al-tut (gölge) | — | KT1b ve E2 için pasif kıyas | — | — |

**Neden yalnız E1 ve E2?**
- **E1**, DENEMELER 2026-12-12 09:01 ilkesine göre bilerek çelişen fikir. Pratik bir değeri de var. Bugün KT1'in kapısı kapalı (§6) ve
  haftalarca kapalı kalabilir. O sürede seçim mekanizmasını (eşli rastgele, B2, günlük karar) gerçek işlemle çalıştıran tek kural E1.
- **E2** seçim değil **boyut** eksenini sınar. Konseyin SK-2 itirazı (asgari emir tutarı) burada 5 USDT eşiğiyle karşılanıyor. BTC/ETH'de
  ağırlık bugün ~0,40, yani tek dilim 20 USDT; sınırın üstünde.
- **Eklenmeyenler** (deneme sayısını şişirmemek için): BTC > SMA50 (KT1b ile örtüşüyor), kesitsel 1 haftalık momentum (CTREND ve kesitsel
  momentum düzeltmede zayıfladı), BTC < SMA200 "ayı dibi" (E1 aynı ters fikri daha genel sınıyor). `lab/populasyon/uzay.py` içindeki
  B1-B4 "basit" aileleri ayrı: saat-gün ölçeğinde, zaman çıkışlı. Bu aile onları kopyalamıyor.

## 2. Kanıt (fikir kaynağı, karar değil)

Etiketler: [güçlü] / [orta] / [zayıf] / [ters]. Hepsi geçmiş örneklem. Yayın yanlılığı, survivorship ve maliyet aşağıda.

| Bulgu | Etiket | Kaynak |
|---|---|---|
| BTC'de haftalık zaman serisi momentumu: bir haftalık getiride 1 sd artış, sonraki hafta ~%3,16 daha yüksek getiri | [orta] (tek varlık, örneklem içi, maliyetsiz) | [Liu & Tsyvinski, Risks and Returns of Cryptocurrency (VoxEU özeti)](https://cepr.org/voxeu/columns/risks-and-returns-cryptocurrencies) |
| Fiyatın hareketli ortalamaya oranı günlük BTC getirisini örneklem içi ve dışında öngörüyor | [orta] | [Detzel vd. 2021, Financial Management](https://ideas.repec.org/a/bla/finmgt/v50y2021i1p107-137.html) |
| BTC'de 20 günlük SMA kuralı: brüt Sharpe 1,68, %0,5 sürtünmeyle 1,25 (2016-2023, yazarlar örneklemi kısa buluyor) | [orta] | [CXO özeti](https://cxoadvisory.com/technical-trading/applying-simple-trend-following-rules-to-cryptocurrencies) |
| Donchian topluluğu + oynaklık hedefi, BTC ve en likit 20 parite: net Sharpe > 1,5, BTC'ye karşı yıllık alfa %10,8; survivorship'siz veri | [orta] (tek çalışma, yazarlar ticari bir grup, çok pencereli topluluk) | [Zarattini, Pagani, Barbon 2025](https://abarbon.com/papers/catching-crypto-trends), [CXO](https://www.cxoadvisory.com/technical-trading/crypto-asset-trend-following-strategies/) |
| Zaman serisi momentumu kesitsel momentumdan iyi: yıllık %31,96. Kesitsel momentumun en büyük düşüşü %55, kriptolar arası korelasyon yüksek | [zayıf] (küçük dergi, maliyet belirsiz) | [BATP karşılaştırmalı çalışma](https://www.journals.vu.lt/BATP/en/article/view/44540) |
| TSMOM spot ETF öncesi/sonrası: Sharpe 0,82 → 1,22, fark anlamsız (p = 0,58); boğada al-tutun gerisinde | [zayıf] (Zenodo, hakemsiz) | [Zenodo 19671502](https://zenodo.org/records/19671502) |
| Kesitsel momentum en güçlü 2 haftalık sıralama/tutmada; 4-6 haftadan sonra geri dönüş başlıyor | [orta]. E1'in dayanağı; KT1'in 30 günlük penceresine karşı bir uyarı | [Dobrynskaya (HSE)](https://www.hse.ru/en/news/research/559533243.html) |
| 143 kriptoda (2014-2018) anlamlı momentum getirisi yok | [ters] | [Grobys & Sapkota 2019](https://ideas.repec.org/a/eee/ecolet/v180y2019icp6-10.html) |
| Survivorship/delisting düzeltmesinde momentum ile getiri arasında pozitif ilişki yok. Eşit ağırlıklı portföylerde yıllık survivorship yanlılığı **%62**, değer ağırlıklıda %0,93 | [ters] (momentum için) | [Liebi vd. 2022, "Survivorship and Delisting Bias in Cryptocurrency Markets"](https://diffform.netlify.app/publication/2022_liebi_survivorship) |
| CTREND (haftalık kesitsel trend faktörü) tam düzeltmede çöktü: haftalık ortalama %0,05, Sharpe 0,01, alfa anlamsız. Top-100'de brüt %1,00/hafta, en düşük maliyetle net **-%0,87/hafta**. Momentuma üstünlüğü kayboluyor | **[ters]** (CTREND için). Önceki raporlarda "güçlü" sayılan dayanak düşürüldü | [Pang & Wang, arXiv 2611.01951](https://arxiv.org/abs/2611.01951); özgün iddia [Fieberg vd., JFQA 2025](https://www.cambridge.org/core/services/aop-cambridge-core/content/view/S0022109024000747) |
| Günlük kısa vadeli geri dönüş likit olmayan paritelerde var. En büyük ve likit paritelerde ise tersine "günlük momentum" görülüyor | [orta] (E1'e karşı, büyük paritelerde) | [Zaremba vd. 2021](https://ideas.repec.org/a/eee/finana/v78y2021ics1057521921002349.html) |
| BTC'yi %30 hedef oynaklığa ölçeklemek Sharpe'a ~0,4 ekledi (2012-2024) | [orta] (tek kaynak, yönetici blogu) | [Man Group](https://www.man.com/insights/crypto-too-hot-to-handle) |

**Neden abartılı olabilir:**
1. **Yayın yanlılığı ve düzeltme:** En parlak sonuç (CTREND) düzeltmede çöktü. Hudson & Urquhart'ta da örneklem dışı BTC dönemi negatifti
   (konsey belgesi ŞP-2). Pencere ve kural seçimi çoklu test üretir; yayımlanan, işe yarayan kısımdır.
2. **Survivorship:** Eşit ağırlıklı kripto portföylerinde yanlılık yılda %62'ye kadar çıkıyor. Bizim canlı evrenimiz bugünün top-100'ü, ama
   ileriye dönük çalıştığı için gelecekte batan pariteler de sonuca girecek. Bu bir avantaj; tarihsel sonuçlarda bu yok.
3. **Maliyet:** Çalışmaların çoğu %0,1-0,5 sürtünme varsayıyor. Bizim ölçtüğümüz gidiş-dönüş maliyet ~%0,27, B2 ile daha temkinli.
   Günlük kararlı, ≥ 7 gün tutan kurallarda maliyet getirinin küçük bir kesri. Asıl risk bu değil, sinyalin olmaması.
4. **Rejim:** Trend kurallarının avantajı büyük ölçüde düşüşten kaçınmaktan geliyor. Boğa piyasasında al-tutun gerisinde kalıyorlar.
   Kısa bir canlı dönem tek bir rejimi görür.

## 3. TradingView alanları

Hepsi zaman dilimi soneksiz, yani günlük. Kaynak: 2026-12-15 18:00 UTC'de `scanner.tradingview.com/crypto/scan`'e 3 salt okunur sorgu.
BTC, ETH, SOL ve XRP'de sayı döndü. 2026-12-16'da 93 paritelik evrenin hepsinde `Perf.1M` doluydu.

| Alan | Durum | Not |
|---|---|---|
| `Perf.1M` | **sayı döndü** (kullanılıyor) | Son ~1 ay. `change|1M`'den farklı (ay mumunun başından ölçer): BTC -%29,6 ve -%24,2. 30 gün mü, 4 hafta mı: **[doğrulanmadı]** |
| `ATR` | **sayı döndü** (E2) | Günlük ATR (TV varsayılanı 14) **[uzunluk doğrulanmadı]**. Oluşan günlük mumu içerebilir |
| `Perf.W`, `Perf.3M`, `Perf.6M`, `Perf.Y`, `Perf.YTD`, `Perf.5D` | sayı döndü (kullanılmıyor) | `Perf.W` (-%4,7) ile `change|1W` (-%5,1) ve `Perf.5D` (-%10,4) farklı: anlamı **[doğrulanmadı]** |
| `SMA10/20/30/50/100/200`, `EMA20/50/100/200`, `RSI`, `ADX`, `BB.upper/lower`, `Mom`, `ROC`, `High.1M`, `Low.1M`, `High.All` | sayı döndü (kullanılmıyor) | Oluşan günlük mumu içerip içermediği **[doğrulanmadı]** |
| `Volatility.D/W/M` | sayı döndü (kullanılmıyor) | `Volatility.D` = bugünün (yüksek−düşük)/düşük ile tutarlı. W/M **[anlamı doğrulanmadı]** |
| `market_cap_calc`, `Perf.1W`, `close|1D`, `SMA50|1D`, `Value.Traded`, `24h_vol_change` | crypto/scan'de **null** | `market_cap_calc` yalnız coin/scan'de var (`tv_recorder.universe`) |

Isınma gerekmez: her kural tek bir görüntüdeki günlük alanlarla karar veriyor. Kural 2 bakımından geçmiş veri hiç kullanılmıyor.
Konsey belgesi ve `veri_kaynaklari_ve_borsalar.md` §4.1'deki TradingView kullanım koşulları riski burada da geçerli. İki yeni sütun
(`Perf.1M`, `ATR`) riski değiştirmez, çünkü sorgu sayısı aynı kalır.

## 4. Sanal sermaye önerisi

- **Dilim başına sabit 50 USDT; her defterin sermayesi dilim sayısı × 50.** KT1, KT1-R, E1 ve E1-R için 250 USDT; KT1b, E2 ve E2-K için
  100 USDT. Boşta kalan dilim USDT'de durur (getiri 0).
- **Bileşik büyüme yok:** zarardan sonra da giriş 50 USDT. Nakit muhasebede eksiye düşebilir; bu borç değil, kolaylıktır. Getiri =
  toplam kâr/zarar / sermaye.
- **Gerekçe:**
  1. Lab'ın 50 USDT/işlem birimiyle aynı ölçekte; işlem başı % sonuçlar V01-V24 ile karşılaştırılabilir.
  2. Lab'ın "en fazla 3 pozisyon" kuralı K=5'lik bir sepeti bozar. Aileye ayrı defter gerekir.
  3. Eşli kontrolde dilimler bire bir eşleşir; fark yalnız seçimden gelir.
  4. 50 USDT, Binance asgari emrinin (5 USDT) çok üstünde. Top-100'de en iyi kademeye sığması beklenir **[doğrulanmadı, parite parite]**.
  5. Bileşiksiz muhasebe, popülasyon simülasyonuyla (§7) aynı birimi kullanır.

## 5. Entegrasyon (ana oturum; bu ajan `strategies.py` ve `run.py`'ye dokunmadı)

```python
# strategies.py: FIELDS'e "Perf.1M", "ATR" ekle (ada göre eşleniyor; mevcut varyantların davranışı değişmez)
from lab.basit.basit import BasitAile
aile = BasitAile(tickers, tohum=<DENEMELER'e yazılan sabit>)      # durum: st.get("basit") varsa aile.yukle(...)
olay = aile.gozle(ts, snaps)                                      # her görüntüde bir kez
append("basit_trades.jsonl", olay["islemler"]); append("basit_kt5.jsonl", olay["kt5"])
if olay["gunluk"]: append("basit_gunluk.jsonl", [olay["gunluk"]])  # günlük değer ve getiri serisi (istatistik bunu kullanır)
# save_state: "basit": aile.durum()
```
- `BasitAile` 60 sn'den uzun görüntü boşluğunda bekleyen alışları iptal eder (KARARLAR madde 5: veri yoksa giriş yok).
- Hiç görüntü gelmeyen karar günleri açık pozisyonlara `kacan_karar` olarak işlenir. Böyle işlemler `kesinti_etkili=True` ile kanıt dışı
  raporlanır. Gün içindeki kısa kesintiler günlük kuralı etkilemez: kural gün içine bakmaz. KT5'te ise vadesinden
  max(5 dk, ufkun %2'si) fazla geç kapanan kollar `gec=True` olur ve dışlanır.
- Mevcut döngüye hızlı bağlamak için `g_mutlak_trend` ve `e_mutlak_trend` `ENTRIES`/`EXITS` imzasında hazır. `ctx["basit_karar"]`
  bayrağı yalnız günün karar görüntüsünde True olmalı (`KararSaati` ile). Evren BTC/ETH ve `max_open ≥ 2` olursa KT1b ile aynı davranır.
  Resmi KT1/KT1b uygulaması yine de `BasitAile`.

## 6. Bugünkü durum (duman testi, 2026-12-16, tek görüntü)

- 93 paritenin yalnız **7'sinde** 30 günlük getiri pozitif. BTC -%34,7, ETH -%28,1.
- **KT1 ve KT1b kapısı kapalı:** ikisi de nakitte başlayacak, KT1-R de işlem yapmayacak. Konseyin önceden kabul ettiği gibi bu süre
  "nakitte doğru durdu mu" sorusunun ölçümüdür; karşılaştırma ALTUT-SEPET'e göre yapılır.
- **E1 bugün 5 pariteye girerdi:** WLFI -%87, KITE -%60, ZRO -%56, FF -%53, XPL -%49. Uyarı: E1 batmakta olan paritelere yoğunlaşabilir;
  -%20 felaket çıkışı tek koruma. Bu, kuralın sınadığı riskin kendisidir.
- E2 ağırlıkları BTC 0,40, ETH 0,39 (≈ 20 USDT).

## 7. Ne kadar sürede "şans değil" denebilir (kaba hesap) ve alternatif çerçeve

**İşlem sayısıyla (kabul ölçütü: 3 dönem × ≥ 30 işlem):**

| Kural | Yeni işlem hızı (varsayım) | 30 işlem | Kabul ölçütü (≥ 90 işlem, 3 dönem) |
|---|---|---|---|
| KT1 | Kapı açıkken 5 dilim / ort. 10-14 g tutma ≈ haftada 2,5-3,5 | **9-12 hafta açık kapı** | ~6-9 ay açık kapı. Kapı kapalıyken saat işlemez |
| KT1b | Ayda ~1-2 | 1,5-2,5 yıl | Pratikte ulaşılamaz. Değerlendirme getiri serisiyle |
| E1 | KT1 gibi, kapısız | 9-12 hafta | ~6-9 ay |
| E2 | İşlem sayısı anlamsız (ayar) | — | Getiri serisiyle |
| KT5 | Ufuk başına günde 4 | Lab sürekli açıksa ~8 gün | **Mac çalışma süresi ~%7 sürerse 30 kol için ~3-4 ay** (girişlerin %93'ü kaçar) |

**İstatistikle:**
- Sharpe ile: t ≈ SR × √yıl. Gerçek Sharpe 1 olsa bile tek yönlü %95 için (1,645)² ≈ **2,7 yıl** gerekir. Konsey hesabıyla aynı.
- Eşli farkla (KT1 − KT1-R, haftalık). Varsayım **[doğrulanmadı]**: alt paritelerde haftalık oynaklık ~%15, varyansın ~%70'i ortak
  piyasa bileşeni. Parite başına özgün oynaklık ≈ %8,2; 5'li sepette ≈ %3,7; iki bağımsız sepetin farkında ≈ **%5,2/hafta**.
  Gerçek fark %1/hafta olsa (yıllık ~%50; çok iyimser) gereken hafta (1,645 × 5,2 / 1)² ≈ **73 hafta**. Fark %0,5/hafta ise ~290 hafta.
  **Dürüst sonuç: hiçbir basit kural birkaç ayda "şans değil" diye kanıtlanamaz.** Birkaç ayda yalnız "açıkça kötü" ya da
  "maliyete yenilmiyor" denebilir (KARARLAR kademe 0-1).

**Önerilen alternatif çerçeve (önceden ilan edilmeli):**
1. **Rastgele kontrol popülasyonuna göre yüzdelik:** Lab'ın ileriye dönük kaydettiği günlük kapanışlarla `rastgele_populasyon()` çalıştırılır.
   M = 1.000 rastgele yol, KT1-R'nin kuralıyla: aynı günlük pozisyon sayısı, aynı asgari tutma ve felaket, rastgele seçim.
   KT1'in kendi yolu aynı muhasebeyle (`yol_getirisi`) hesaplanır; sonuç popülasyondaki yüzdeliğidir (`yuzdelik`).
   Tek bir KT1-R çekilişinin kendi gürültüsünü ortadan kaldırır: farkın sd'si %5,2'den ~%3,7'ye iner, gereken süre yaklaşık yarıya düşer.
   Bu bir parametre ayarı değildir; yalnız şans dağılımının ileriye dönük veriyle kurulmasıdır.
   Ölçüt: yüzdelik ≥ 0,95. Bu, kabul ölçütü madde 3'ün "rastgele popülasyonun en iyi %5'i" şartıyla aynıdır.
2. **Günlük getiri serisi ama haftalık blok bootstrap:** Günlük seri gözlem sayısını artırır, ama 7-21 günlük örtüşen tutmalar yüzünden
   günler bağımsız değildir. GA'lar 7 günlük bloklarla bootstrap edilmeli. Aksi halde güven sahte biçimde yükselir.
3. **Ardışık test:** Önceden yazılmış bir SPRT ya da "her zaman geçerli" güven aralığı, her hafta bakmaya (peeking) izin verir.
   Yalnız "açıkça kötü" durumda erken durdurur. "Kazanan" hükmü yine kabul ölçütüne bağlıdır.
4. **Kademeler (KARARLAR madde 6):** 3. ayda kademe 1, yani KT1 − KT1-R %90 GA alt ucu > -%0,5/hafta. Bu, yukarıdaki hesaba göre
   ulaşılabilir bir eşik. "Şans değil" hükmü (kademe 3) ise 6-12+ ay sonrasıdır.
5. **Deflated Sharpe:** Bu aile toplam N'i +8 artırır (§8). DSR eşiği buna göre yükselir.

## 8. `DENEMELER.md` taslak satırları (numarasız; numara ve tohum entegrasyonda verilir)

> ## 2026-12-1x HH:MM UTC — basit kurallar ailesi (KARARLAR 2026-12-16 madde 3; günde bir karar, gün-hafta tutma)
> Gerekçe: Kısa vadeli 24 varyant rastgele girişten kötü. Maliyet ~%0,27, ölçülen kısa vadeli etkiler %0,01-0,10. Konsey: günde bir karar,
> 3-14 gün tutma. Parametreler konsey tablosundan, yuvarlak; hiçbir veriye bakılarak seçilmedi. Ortak: 50 USDT dilim, B2 dolum, komisyon %0,1/taraf,
> karar 00:10 UTC'den sonraki ilk görüntüde, gün içi stop yok, veri yoksa giriş yok, kaçan karar günü olan işlemler kanıt dışı.
> Alanlar: `Perf.1M` (30 g getiri vekili), `ATR` (günlük). Kod: lab/basit/basit.py.
>
> | Varyant | Kural | Kontrol / kıyas |
> |---|---|---|
> | Vxx KT1 | 30 g getirisi > 0 olanlardan ilk 5; BTC 30 g ≤ 0 ise yeni giriş yok; ≥ 7 g tut; sonra aday + ilk 10 ise kal; -%20 felaket; 250 USDT | KT1-R, ALTUT-SEPET (gölge), nakit |
> | Vxx KT1-R | Her gün KT1'in pozisyon sayısı kadar rastgele parite; aynı 7 g ve felaket; fazlalık 7 günü dolmuşlardan rastgele çıkar | kontrol |
> | Vxx KT1b | KT1, evren yalnız BTC/ETH; 100 USDT | KT1 ile eşli fark, ALTUT-BTCETH |
> | Vxx KT5 | Günde 4 rastgele an ve parite; 1 sa / 4 sa / 24 sa / 7 g sabit çıkış; stop yok (ölçüm, tek deneme sayılır) | kendi içinde eşli |
> | Vxx E1 (deneysel, ters) | KT1'in tersi: 30 g getirisi < 0 olanlardan en kötü 5; kapı yok | E1-R |
> | Vxx E1-R | KT1-R mekanizması, E1'in pozisyon sayısıyla | kontrol |
> | Vxx E2 (deneysel) | BTC, ETH: 50 × min(1, %3 / (ATR/fiyat)) USDT; haftalık ayar; 5 USDT altı emir yok | E2-K |
> | Vxx E2-K | Aynı takvimde E2'nin o güne kadarki ortalama ağırlığıyla sabit ağırlık | kontrol |
>
> Önceden ilan edilen değerlendirme: (1) KT1 − KT1-R haftalık eşli fark ve %90 GA. %90 GA tümüyle < 0 ise "trend bu evrende yok".
> (2) KT1 en büyük düşüşü ≤ ALTUT-SEPET'inkinin yarısı. (3) Rastgele popülasyona göre yüzdelik ≥ 0,95 (M = 1.000, günlük kapanışlar,
> 7 günlük blok bootstrap GA). (4) Kabul ölçütü (3 dönem, DSR > 0,95). KT1b için KT1 − KT1b farkı. KT5 için her ufukta
> |brüt hareket| medyanının %0,27'ye oranı ve net ortalama. E2 için E2 − E2-K günlük getiri farkı ve en büyük düşüş.
> Deneme sayısı +8 (ALTUT gölgeleri seçime konu olmadığından sayılmaz).

## 9. Açık noktalar

- Karar saati 00:10 UTC, F1'deki "Asya gecesi" (likidite ~%30 düşük) aralığına düşüyor. B2 temkinli dolum bunu kısmen karşılar.
  Bilinçli seçim: günlük mum tam kapanmış olur, ve dolum maliyeti tutma süresine göre küçüktür.
- Mac'in çevrimdışı kaldığı günlerde karar alınamaz (`kacan_karar`). Çalışma süresi ~%7 sürerse KT1'in işlemlerinin çoğu "kesinti etkili"
  olur. Bu aile en az günde bir görüntü ister; sürekli bağlantı istemez.
- `Perf.1M`'in tam penceresi (30 gün mü, 4 hafta mı) doğrulanmadı. Kural "~1 aylık getiri" olarak tanımlı kalır; alan değişirse yeni varyant olur.
