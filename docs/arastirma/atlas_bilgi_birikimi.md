# ATLAS v95.4: bilgi birikimi ve G0 sadakat denetimi

Tarih: 2026-12-11. Kaynak: `atlas/src/atlas.py` (16.646 satır) ve `atlas_config.redacted.json` (kullanıcının çalıştırdığı ayarlar).
Yöntem: Kod yalnızca okundu. Hiçbir kod çalıştırılmadı, hiçbir ağ isteği yapılmadı. Satır numaraları `atlas.py` dosyasına aittir.
Önceki hata incelemesi (docs/atlas-inceleme/) burada tekrarlanmıyor. Bu belge mantığa bakıyor: botun hangi piyasa varsayımına dayandığı, bir kuralın neden eklendiği ve bir eşiğin hangi deneyimden geldiği.

Okuma kuralı:
- **[Kod]**: Doğrudan koddan okunan gerçek.
- **[Not]**: Sürüm notunda ya da yorumda yazan gerekçe.
- **[Çıkarım]**: Benim yorumum. Doğrulanmadı.

---

## 0. Kısa özet

1. ATLAS'ın asıl varsayımı şu: **Güçlü ve oturmuş bir trendin içinde 15 dakikalık bir momentum patlaması olursa, fiyat bir süre daha aynı yönde gider.** Bunu bir skor ve bir dizi kapıyla arıyor: Skor ≥ 80 (EMA, RSI, Bollinger, hacim ve ADX'in 15m/1h/4h ağırlıklı karışımı), RSI 15m 75-95 aralığında, RSI 1h ≥ 70, RSI 4h ≥ 55. Ardından beş "öncü blok" ve MACD/ADX/SMC filtreleri geliyor. Çıkış dar tutulmuş: %1 iz süren stop ve "skor 75'e düşerse çık" kuralı.
2. Yazarın kendi notunda (v40.2 TODO, satır 201-218) şu şüphe açıkça yazıyor: "Yüksek skor = geç kalmış olabilirsin." Kullanıcının bugünkü ayarı (skor ≥ 80, RSI 1h ≥ 70) tam bu uyarının işaret ettiği bölge. Laboratuvardaki XLM'de "zirvede giriş" gözlemi, yazarın bu şüphesiyle örtüşüyor.
3. Eşiklerin çoğu **tek coinde (AVAXUSDT), 180 günlük, ücretsiz ve kapanmış barlarla yapılmış bir backtestten** geliyor (v74/v75). Kullanıcı ise canlıda açık mumla (repaint) çalışıyor ve backtest "optimum"undan çok uzak, elle sıkılaştırılmış ayarlar kullanıyor. Sonuç: Eşiklerin kaynağı istatistiksel olarak zayıf. Buna karşılık kullanıcının canlı ayarı, gerçek para deneyiminden gelmiş bir katman taşıyor.
4. G0 (laboratuvardaki yaklaşık) ATLAS'ın yalnız RSI kapılarını ve iki EMA koşulunu taşıyor. **Skor, bloklar, MACD, SMC, LWM yeniden giriş engeli, skor çıkışı ve evren ATLAS'takiyle aynı değil.** En büyük üç açık: (a) Skor ≥ 80 kapısı yok, (b) LWM'nin aynı coine tekrar girişi engellemesi yok, (c) çıkış yalnız %1 iz süren stop; ATLAS'ın "skor ≤ 75" çıkışı ve Smart Exit eksik.
5. Önerilen varyantlar: "Sadık ATLAS" (G5 + E9) ve ATLAS'ın kendi değerleriyle üç deneysel varyant (X1 geç giriş freni, X2 LWM dönüş girişi, X3 tepe çıkışı). Bölüm 5'te.

---

## 1. Kullanıcı ayarıyla ATLAS'ın fiilen çalışan karar yolu

### 1.1 Etkin değerler

Bazı ayarlar `config_to_save` içinde **kaydedilmiyor** (satır 14195-14289). Bu yüzden program her açılışta bu ayarlar için arayüz varsayılanını kullanıyor. Aşağıda bunları "kaydedilmez → varsayılan" diye işaretledim. Kullanıcı oturum içinde elle değiştirmiş olabilir; bunun teyidi Bölüm 6'daki açık sorularda.

| Ayar | Değer | Kaynak |
|---|---|---|
| Sinyal modu | Score Engine (MTF) | config |
| Bar aralığı (`interval_select`) | **5dk** | kaydedilmez → UI varsayılanı (12539). Düşük ADX, rejim, SMC ve Smart Exit bu TF'yi kullanır |
| Bar Sync | **kapalı** | kaydedilmez → varsayılan False (12579) |
| Açık mumu dahil et | açık | config `include_open_candle: true` |
| RSI yöntemi | **SMA** (Cutler RSI, TV'deki Wilder RSI değil) | config `rsi_method: sma` |
| TF ağırlıkları 15m/1h/4h | 0.30 / 0.40 / 0.30 | config |
| Skor enter / exit / hold / panic | 80 / 75 / 60 / 50 | config (hold karar mantığında kullanılmıyor) |
| RSI 15m min / **max** | 75 / **95** | min config; max kaydedilmez → varsayılan 95 (12661) |
| RSI 1h min / 4h min | 70 / 55 | config |
| Momentum filtresi | açık | config |
| Diverjans | açık, lookback 20, eşik %20 | kaydedilmez → varsayılan (12723, 12731) |
| Hacim patlaması | açık, eşik **1.0x**, lookback 20 | kaydedilmez → varsayılan (12754) |
| STM | açık, lookback 7, eşik %1 | kaydedilmez → varsayılan (12785, 12793) |
| Mum formasyonu | v2, tier ≤ 3, güç ≥ 0.5 | kaydedilmez → varsayılan (12816-12846) |
| Rejim filtresi / düşük ADX bloğu / ADX eşiği | açık / açık / 25 | config |
| MACD rising | açık | config |
| SMC filtresi, min güç | açık, 1 | config |
| Confluence | config'te açık, ama **Score Engine modunda otomatik kapalı** (14672-14673) | kod |
| SL/TP modu | İz süren stop %1, sabit TP yok | config |
| Smart Exit | açık + otomatik; climax 97, danger 85, warning 90, BB %5, hacim 5x otomatik | config |
| FLAG_EXIT | kapalı | config |
| LWM | açık; SELL sonrası kapalı; dönüş eşiği %1, min düşüş %2.5, skor min 0.50, maks 20, kaçış %2.5, filtreler açık | config |
| Cooldown / kayıp cooldown | 60 s / 300-600-900 s (eşikler %0.5 ve %1) | config |
| Kill switch | açık; üst üste 5 kayıp → 60 dk; coin bazında 3 kayıp → 30 dk (2549-2550) | config + kod |
| Maks. pozisyon / tutar | 3 / 50 USDT | UI varsayılanı / config |
| Dinamik kayma | açık; alışta %0.05→0.10→0.15→0.20, 5 s arayla (6160-6301) | kod varsayılanı |
| Tarayıcı | açık; ilk 7 parite, ≥ 500k USDT hacim, ≥ 1000 işlem, 240 dk'da bir; mod **"En Çok Yükselenler"** | config + kaydedilmez → varsayılan (13289) |
| UI döngüsü | 60 s (`refresh_interval_sec`) | config |

### 1.2 Karar akışı (BUY)

```
Tarayıcı (4 saatte bir): son 24 saatte en çok yükselen 7 USDT paritesi → watchlist
Her 60 s, watchlist'teki her sembol için:
  atlas_score_mtf (10014): 15m/1h/4h kline (açık mum dahil), SMA-RSI
    SKOR ≥ 80±2 (4h ADX'e göre)  VE  RSI15m∈[75,95], RSI1h≥70, RSI4h≥55
    → sırayla bloklar: DIV(1h) → VOL(15m) → STM(15m) → CANDLE v2(1h) → MOM(15m+1h)
    → hiçbiri tetiklenmezse ENTER
  fused_signal (10943): ENTER ise
    düşük ADX (grafik TF, 5m) < 25 → iptal
    MACD 1h hist ≤ 0 veya düşüyor → iptal
    RSI kapıları ve DIV/STM tekrar
  UI döngüsü (14785-14891, eski şelale): rejim BEAR (5m) → iptal; SMC (5m) BUY değil → iptal
  auto_trade (11470): kill switch → LWM takibinde mi? → cooldown 60 s → kayıp cooldown → maks 3 pozisyon
    → dinamik kayma (fiyat 15 s içinde ref'in %0.2'sinden fazla kaçtıysa alma)
```

### 1.3 Çıkış akışı (SELL)

- **İz süren stop %1** (4442-4491): Kontrol, son işlem fiyatı (WS kline close) üzerinden yapılıyor. HWM (en yüksek fiyat) girişte giriş fiyatı olarak başlıyor; stop = HWM × 0.99. WS her tikte kontrol eder (500 ms kısıtlı), izleme thread'i her 5 s'de bir.
- **Skor çıkışı**: Skor ≤ 75±2 → EXIT. Skor ≤ 50 ve 15m `vol_boost` ≥ 0.6 → PANIC (10301-10309). Her 60 s'de kontrol edilir, cooldown uygulanmaz (15490-15502).
- **Smart Exit** (7595): UI döngüsünde `df_live` ile, yani grafik TF'si (5m) üzerinde çalışır. Yalnız CRITICAL/HIGH aciliyet ve `HARD_EXIT` eylemi otomatik satar (15181-15188).
  - Not: İzleme thread'indeki Smart Exit (5368-5411) `_KLINE_CACHE["data"].get(symbol)` ile veri arıyor. Önbellek anahtarı `exchange_symbol_interval_limit_intrabar` biçiminde (3396, 3438). Bu yüzden arama hep `None` dönüyor ve **bu yol fiilen hiç çalışmıyor** [Kod].
- **LWM**: Bir pozisyon iz süren stopla ya da SL ile kapandıktan sonra takip başlar (4120-4128). Takip süresince aynı coine normal BUY **engellenir** (11598-11600).

---

## 2. Mekanizma mekanizma bilgi birikimi

Her bölümdeki başlıklar: **Ne yapıyor / Hipotez / Gerekçe ve deneyim / Kullanıcı değeri / Literatür ve zayıf yan / Canlı test ve TV ile hesaplanabilirlik.**
TV kısaltmaları:
- **TV✓**: TradingView alanlarından doğrudan hesaplanabilir.
- **TV+**: Ek TV alanı gerekiyor.
- **Bellek**: Laboratuvarın kendi canlı kayıtlarından kurulan bar geçmişi gerekiyor. Bu kural 2'ye uygundur: İleriye dönük, kendi kaydı.

### 2.1 Evren: tarayıcı ("en çok yükselenler")
- **Ne yapıyor** [Kod 3708-3861]: Binance 24 saatlik ticker'dan USDT paritelerini alır. Stabil coinleri ve kaldıraçlı tokenları çıkarır. Hacim ≥ 500k USDT ve ≥ 1000 işlem şartı arar. 24 saatte -%15'ten fazla düşenleri atar. "En Çok Yükselenler" modunda yalnız 24 saatlik değişime göre sıralayıp ilk 7'yi alır. Bu işlem 240 dk'da bir tekrarlanır.
- **Hipotez**: Gün içi momentum devam eder; günün kazananları kısa vadede kazanmayı sürdürür. Kullanıcının watchlist'i (NOM, ZKC, AUCTION, DUSK, GPS, AXL, G) bunun somut hali: küçük hacimli, yüksek oynaklıklı altcoinler.
- **Gerekçe** [Not]: "Dengeli" mod sonradan eklenmiş (volatilite + momentum + likidite). Kayıtlı varsayılan ise hâlâ "En Çok Yükselenler". Çapraz kesit sıralamasında -%15 eşiği "pump & dump riski" diye açıklanıyor (3823).
- **Kullanıcı değeri**: top 7, 500k, 240 dk.
- **Literatür ve zayıf yan**: Çapraz kesit ve zaman serisi momentumu kripto için haftalık ufukta belgelenmiş (Liu ve Tsyvinski, 2021, RFS; genel çerçeve Moskowitz, Ooi ve Pedersen, 2012). Gün içi ve 1 günlük ufukta ise bulgular karışık: Hem devam hem kısa vadeli geri dönüş raporlanıyor (Wen ve ark., 2022; hisselerde kısa vadeli geri dönüş için Lehmann, 1990 ve Jegadeesh, 1990). Küçük hacimli "günün kazananları" pompala-boşalt (pump-and-dump) desenine çok açık (Kamps ve Kleinberg, 2018). Bu evrende zirveden giriş riski yapısal olarak yüksek. Ayrıca evren 4 saatte bir değişiyor: Bir coin listeden düşünce skor çıkışı artık hesaplanmıyor (döngü yalnız watchlist'te çalışıyor, 14537), pozisyonu yalnız iz süren stop koruyor.
- **Canlı test**: Laboratuvarın evreni piyasa değerine göre ilk 100 coin; ATLAS'ınki ise günün kazananları. Sadık test için ayrı bir evren gerekir.
  - TV+: TV'nin "change" alanı günlük değişimi verir, 24 saatlik kayan değişimi değil. Bellekte 24 saatlik kayıt biriktikten sonra kayan pencere değişimi hesaplanabilir.
  - Hacim için "Value.Traded" (TV'de varlığı doğrulanmalı). "≥ 1000 işlem" filtresinin TV karşılığı yok.

### 2.2 Score Engine: bileşenler ve ağırlıklar
- **Ne yapıyor** [Kod 9884-10011, 10199-10247]: Her TF için (15m/1h/4h) aşağıdaki normalize parçaları hesaplar (0-1 arası, `_clamp`):
  - `trend_tf = 0.6·clamp((uzaklık%(close,EMA21)+3)/6) + 0.4·clamp((fark%(EMA9,EMA21)+2)/4)`
  - `rsi_bull = clamp((RSI−30)/40)`, `rsi_overheat = clamp((RSI−70)/15)`
  - `bb_tf = 0.7·clamp(bb_pos) + 0.3·clamp((bb_pos−0.5)/0.5)`, burada `bb_pos=(close−alt)/(üst−alt)` (BB 20, 2σ)
  - `vol_boost = clamp(0.3 + 0.7·clamp((hacim/SMA20(hacim) − 0.5)/1.5))`. SMA20 içinde açık bar da var.
  - `reg_tf = 0.7·clamp((ADX−15)/30) + 0.3·clamp((DI+ − DI−)/40 + 0.5)` (Wilder 14)
  - Toplamlar (`w` = TF ağırlığı): `TREND = Σw·trend_tf`, `MOM = Σw·rsi_bull`, `BB = Σw·bb_tf`, `REG = Σw·reg_tf`
  - `VOL = 0.6·vol_boost15m + 0.4·vol_boost1h` (4h kullanılmıyor)
  - `RISK = 0.65·(0.5·oh15 + 0.3·oh1h + 0.2·oh4h) + 0.35·clamp((50−RSI4h)/10)`
  - **SKOR = round(100·clamp(0.28·TREND + 0.22·MOM + 0.15·BB + 0.12·VOL + 0.23·REG − 0.15·RISK))**
- **Hipotez**: "Her şey aynı yönü gösteriyorsa trend sağlam." Fiyat EMA21 üstünde ve EMA'lar açılıyor; RSI yukarıda; fiyat Bollinger'ın üst yarısında, yani bantta yürüyor; hacim ortalamanın üstünde; ADX yüksek ve DI+ baskın. Aşırı ısınmaya (RSI > 70) ceza var. 4h RSI 50'nin altındaysa da ceza var.
- **Gerekçe** [Not]:
  - v53: İkili (0/1) parçalar yumuşak gradyana çevrilmiş ("Eski: 0 veya 1 (çok sert)", 9949-9952). DI farkının negatif bilgisi kaybolmasın diye `di_bias` eklenmiş (9978-9981).
  - ADX aralığı 20-45'ten 15-45'e genişletilmiş (9975).
  - TF ağırlıkları v74'te "Backtest optimal" 0.25/0.40/0.35 olarak işaretlenmiş (10015). fused_signal'daki yedek varsayılan ise 0.50/0.30/0.20 (10987-10989). Arayüz belgesindeki ağırlık tablosu (16437-16444: TREND %25, MOM %20 ...) koddaki değerlerle **uyuşmuyor**. Belge eski kalmış.
- **Kullanıcı değeri**: 0.30 / 0.40 / 0.30. 1h en ağır TF. Belgedeki not da bunu destekliyor: "RSI 1h min 65 = En önemli parametre" (16471).
- **Örnek hesap** [Çıkarım; tipik bir 15m patlamasında elle hesap]:
  - Girdiler: Fiyat EMA21'in %2 üstünde, RSI 15m/1h/4h 80/72/55, ADX 35/30/25, 15m hacim 2x.
  - Sonuç: TREND ≈ 0.73, MOM ≈ 0.89, BB ≈ 0.87, VOL ≈ 0.85, REG ≈ 0.57, RISK ≈ 0.24, **SKOR ≈ 73**.
  - Yorum: Skor ≥ 80 için REG (üç TF'de yüksek ADX) ve TREND (fiyat EMA21'in ≥ %3 üstünde) neredeyse tavanda olmalı. Yani **skor ≥ 80, "oturmuş, olgun trend" seçiyor**. Bu, RSI kapılarından bağımsız ve çok güçlü bir süzgeç. G0'da hiç yok.
- **Literatür ve zayıf yan**: Çok göstergeli birleşik skorlar pratikte yaygın. Ancak göstergeler büyük ölçüde aynı bilgiyi taşıyor (EMA uzaklığı, RSI ve BB konumu, son N barın getirisinin dönüşümleri). Bu yüzden "uyum" bağımsız teyit değil, aynı sinyalin tekrar sayılması. Teknik kural araştırmasında veri madenciliği uyarısı geçerli (Sullivan, Timmermann ve White, 1999). Ağırlıklar (0.28/0.22/...) belgelenmiş bir optimizasyondan gelmiyor, elle seçilmiş görünüyor [Çıkarım].
- **Canlı test**: TV✓ çoğunlukla: EMA9/EMA21|TF, BB.upper/lower|TF, ADX/ADX+DI/ADX-DI|TF (TV+ 240 TF alanları), RSI|TF (Wilder).
  - Fark 1: ATLAS SMA-RSI kullanıyor. Bellekte 15 kapanmış bar gerekir; 4h için bu 60 saat eder.
  - Fark 2: Hacim SMA20 bellekten gelir (15m için 5 saat, 1h için 20 saat).
  - Skorun bileşenleri her girişte kaydedilmeli. ATLAS da bunu `trade_analytics` ile yapıyordu (v40.2).

### 2.3 Enter / exit / panic / hold eşikleri ve 4h ADX ile dinamik eşik
- **Ne yapıyor** [Kod 10257-10265, 10301-10309]:
  - 4h ADX > 35 ise giriş eşiği −2, çıkış eşiği +2 (78/77). 4h ADX ≤ 25 ise giriş +2, çıkış −2 (82/73).
  - Skor ≤ panik (50) ve 15m vol_boost ≥ 0.6 → PANIC_EXIT. Skor ≤ çıkış eşiği → EXIT.
  - `hold_floor` (60) yalnız döndürülen değerde var; karar mantığında kullanılmıyor.
- **Hipotez**: Güçlü trend rejiminde girişi kolaylaştır, çıkışı hızlandır. Zayıf trendde girişi zorlaştır. Çıkış skor histerezisiyle yapılıyor: girişte 80, çıkışta 75.
- **Gerekçe** [Not]: v93'te RSI çıkış koşulları skor motorundan çıkarılmış: "Action sadece SCORE'a göre belirlenir (Backtest ile uyumlu)" (10292-10294). `exit_rsi_15m_max` ve `exit_rsi_1h_max` hâlâ ayar olarak var ama etkisiz.
- **Kullanıcı değeri**: 80/75/60/50. Kod varsayılanları 50/60/35 (v74). Kullanıcı girişi 30 puan sıkılaştırmış.
- **Zayıf yan**: Histerezis yalnız 5 puan; 4h ADX > 35 iken 1 puan. Açık mumla 15m parçaları dakikadan dakikaya oynuyor. Bu yüzden skor çıkışı, ilk 15m geri çekilmede tetiklenip tekrar giriş ve çıkış (churn) üretebilir [Çıkarım]. Ayrıca her çıkış ücret ödetir.
- **Canlı test**: TV✓ (skor 2.2'deki gibi hesaplanırsa), ADX|240 TV+. Çıkış yığınında "skor ≤ 75" ayrı bir tetikleyici olarak kaydedilmeli. Böylece katkısı ölçülebilir.

### 2.4 RSI kapıları, RSI yöntemi ve açık mum
- **Ne yapıyor** [Kod 10315, 10403-10406, 11074-11105]: ENTER için RSI15m ∈ [min, max], RSI1h ≥ min, RSI4h ≥ min. RSI15m > max ise `RSI_OVERBOUGHT_BLOCK` uygulanır. Aynı kontrol fused_signal'da ikinci kez yapılır.
- **Hipotez**: "Momentum patlaması anında gir." 15m RSI ≥ 75 aşırı alım değil, güç işareti sayılıyor. 1h ≥ 70 ve 4h ≥ 55 ise patlamanın üst TF trendiyle aynı yönde olmasını şart koşuyor.
- **Gerekçe ve deneyim** [Not]:
  - v29: 15m min eklendi (önce 40, sonra "BACKTEST UYUMLU: 35").
  - v53.52: Aşırı alımda girişi engellemek için 15m max eklendi (başlangıçta 75).
  - v76.1: "75→85 (daha az OVERBOUGHT engeli)" (10021). UI'da "BACKTEST UYUMLU: 95" (12661).
  - Yani tavan üç kez gevşetilmiş: 75 → 85 → 95. Backtest, aşırı alım bloğunun fırsat kaçırdığını göstermiş olabilir [Çıkarım].
  - Taban ise ters yönde gitmiş: Kod varsayılanı 35 iken kullanıcı 75 seçmiş. Kullanıcı canlıda "gevşek giriş"ten zarar görüp girişi patlama anına daraltmış olabilir [Çıkarım].
- **Kullanıcı değeri**: 15m 75-95, 1h 70, 4h 55.
- **Yöntem farkı** [Kod 6682-6716]: `rsi_method: sma`, yani kazanç ve kayıplar 14 barlık basit ortalamayla hesaplanıyor (Cutler RSI). TradingView ve Wilder ise üstel (RMA) ortalama kullanıyor. SMA-RSI'nin belleği 14 barla sınırlı. Bu yüzden ani patlamada daha uç değerlere çıkıyor ve büyük bir bar pencereden düştüğünde sıçrıyor (drop-off etkisi). **Eşik 75'te iki yöntem farklı anlarda tetiklenir.** UI açıklaması "sma: Paribu uyumlu" diyor (12601). Kullanıcı RSI'yı Paribu ekranıyla eşleştirmek için seçmiş [Not].
- **Açık mum** [Kod 10041-10069]: Bar Sync kapalı ve `include_open_candle` açık olduğunda RSI, EMA ve BB açık barla hesaplanıyor. **Repaint**: Bar ortasında 75'i geçen RSI, bar kapanışında 70'e dönebilir. Backtest (v93 "Bar Sync = backtest uyumlu") kapanmış barla yapılmış. Yani **backtestte bulunan eşikler canlıdaki açık mum davranışına taşınmıyor**. Yazar bunu fark etmiş: v93/v94 Bar Sync'i "Entry ve FLAG_EXIT aynı veriyi kullanır" diye eklemiş (10044-10046). Ancak arayüzde varsayılanı kapalı.
- **Literatür ve zayıf yan**: RSI ve MACD kurallarının getirisi piyasaya ve döneme göre değişiyor (Chong ve Ng, 2008). RSI > 70 için hem devam hem geri dönüş yorumu var. Önceden kayıtlı bir canlı test olmadan hangisinin geçerli olduğu bilinemez. 1h ≥ 70 ve 15m ≥ 75 kesişimi nadir ve geç bir durum. v40.2 notu bu riski adıyla anıyor (bkz. 2.22).
- **Canlı test**: TV✓ (Wilder RSI|15/60/240; TV'nin göstergeleri de açık mumla hesaplanıyor, yani ATLAS'ın açık mum ayarıyla tutarlı). Sadık yöntem için SMA-RSI bellekten hesaplanmalı. Pratik öneri: İki RSI da her görüntüde kaydedilsin, böylece ikisinin ayrıştığı anlar ölçülebilir.

### 2.5 MOM_BLOCK (momentum yönü)
- **Ne yapıyor** [Kod 9984-9985, 10274-10277, 10386]: `dir_tf = sign(RSI[-1] − RSI[-3])` (açık bar dahil, yani "2 bar öncesine göre"). `aligned = (dir15m + dir1h)/2`. aligned ≤ −0.5 ise blok. Pratikte 15m ve 1h RSI'nın **ikisi de** 2 bar öncesinden düşükse blok devreye girer.
- **Hipotez**: Yavaşlayan momentuma girme.
- **Gerekçe** [Not]:
  - v25: "Walk-Forward ile doğrulanmış" (10268).
  - v27: "Filter OFF = +16% iyileşme (AVAX 180 gün)" (289).
  - v53.48: 4h "çok yavaş" bulunup çıkarılmış; 15m+1h kombinasyonuna geçilmiş.
  - v75: Tekrar AÇIK (67).
  - Aynı filtre farklı backtest aşamalarında açılıp kapanmış. Bu, etkisinin gürültü düzeyinde olduğunu düşündürüyor [Çıkarım].
- **Kullanıcı değeri**: açık.
- **Zayıf yan**: RSI15m ≥ 75 iken 15m RSI'nın 2 barda düşmesi, patlamanın zaten sönmeye başladığı anlamına gelir. Bu açıdan filtre mantıklı. Ama yalnız yönün işaretine bakıyor; büyüklüğü yok.
- **Canlı test**: TV+/Bellek. `RSI[1]|15` alanı TV'de olabilir (doğrulanmalı). 2 bar öncesi bellekten alınır: Her 15m ve 1h bar kapanışında RSI değeri kaydedilir.

### 2.6 DIV_BLOCK (1h ayı diverjansı)
- **Ne yapıyor** [Kod 9237-9301, 10114-10126, 10326]:
  - 1h kapanışlarında son 20 barın ortalaması, önceki 20 barın ortalamasıyla karşılaştırılır.
  - Fiyat ortalaması > %+1 ve RSI ortalaması < −3 puan ise güç = min(1, |ΔRSI|/15).
  - Güç ≥ 0.20, yani ΔRSI ≤ −3 ise blok.
- **Hipotez**: "Benzin bitiyor." Fiyat yükselirken momentum zayıflıyorsa ikinci dalga yorgundur.
- **Gerekçe** [Not]: v45 "öncü göstergeler" setinin parçası. Etkisi gölge işlemlerle (shadow trading) ölçülmek istenmiş. Başlıktaki tabloda örnek "DIV_BLOCK %75 doğruluk" var (112-117); bu temsilî bir örnek, gerçek sonuç değil. v91.1/v94: Giriş ve FLAG_EXIT aynı 1h verisini kullansın diye hizalanmış.
- **Kullanıcı değeri**: lookback 20, eşik %20.
- **Literatür ve zayıf yan**: Klasik diverjans tepe ve dip pivotlarıyla tanımlanır. Buradaki ise ortalamaların karşılaştırması, yani yumuşatılmış bir "momentum kayması". Diverjansın tahmin gücüne dair hakemli kanıt zayıf. Ayrıca 40 barlık (yaklaşık 2 gün) bir pencere, bir 15m patlamasının anlık kararı için yavaş.
- **Canlı test**: Bellek. ATLAS 50 adet 1h bar istiyor (`lookback*2+10`, 10121), yani yaklaşık 50 saat ısınma. Belleğe 1h kapanışları ve SMA-RSI yazılır.

### 2.7 VOL_BLOCK (satış baskısı) ve hacim kliması (çıkış)
- **Ne yapıyor**:
  - Giriş [Kod 9307-9386, 10340]: 15m son bar (açık bar) hacmi, önceki 20 barın ortalamasının ≥ 1.0 katıysa ve bar kırmızıysa (close < open) blok.
  - Çıkış [Kod 7490-7551, 7766-7783]: Son barın tepesi > BB üst × 1.01 ve hacim ≥ 5 × SMA20 ise "buying climax". Otomatik ayarda HIGH aciliyet ve HARD_EXIT.
- **Hipotez**: Yüksek hacimli kırmızı mum = büyük oyuncu satıyor; girme. Bant dışına taşan aşırı hacim = son alıcılar girdi, tepe yakın; çık.
- **Gerekçe** [Not]: Girişteki eşik arayüz açıklamasında 2.0x deniyor (16500), oysa varsayılan 1.0x. Yani her ortalama üstü kırmızı mum blok sayılıyor. Kliması tarafında kullanıcı 3x'ten 5x'e çıkmış; muhtemelen klima çıkışı kazananları erken kesiyordu [Çıkarım].
- **Literatür ve zayıf yan**: Yüksek hacimli günleri yüksek getiri izliyor ("high-volume return premium", Gervais, Kaniel ve Mingelgrin, 2001). Bu bulgu hacmin yönden bağımsız bilgi taşıdığını gösteriyor. Aşırı tepki ve geri dönüş (De Bondt ve Thaler, 1985) klima fikrinin dayanağı olabilir, ama gün içi ölçekte doğrudan kanıt değil.
  - Açık barda hacim bar başında küçüktür. Bu yüzden VOL_BLOCK barın ilk dakikalarında neredeyse hiç tetiklenmez, son dakikalarda tetiklenir. Kararın sonucu barın hangi saniyesinde verildiğine bağlı.
- **Canlı test**: TV+ (open|15, volume|15) ve Bellek (20 × 15m hacim, 5 saat). Klima için 5m bar, BB ve hacim geçmişi bellekten alınır; TV'nin BB.upper|5 alanı da kullanılabilir.

### 2.8 STM_BLOCK (kısa vadeli momentum)
- **Ne yapıyor** [Kod 9392-9463, 10354, 11124-11137]: 15m'de kapanış ile 7 bar önceki kapanış arasındaki değişim ≤ −%1 ise blok. Kontrol fused_signal'da tekrar yapılıyor; ikinci kontroldeki işaret karmaşası sonucu değiştirmiyor.
- **Hipotez**: RSI(14) yavaş kalıyor; son 7 bar düşüyorsa düşen bıçağı tutma.
- **Gerekçe** [Not]: v45. Başlıkta "STM_BLOCK %55 doğruluk → eşiği gevşet" örneği var (132-133).
- **Zayıf yan**: Kullanıcının kapılarıyla birlikte **fiilen etkisiz**. RSI15m ≥ 75 iken son 105 dakikada −%1 düşüş neredeyse imkânsız [Çıkarım].
- **Canlı test**: Bellek (7 × 15m kapanış). Ucuz bir kontrol; sadık varyantta tutulur.

### 2.9 CANDLE_BLOCK v2 ("blocked" mantığı)
- **Ne yapıyor** [Kod 9470-9683, 10152-10177, 10368]:
  - 1h son 5 mumda (açık mum dahil) dokuz ayı formasyonu aranır, öncelik sırasıyla. Tier 1: üç kara karga, akşam yıldızı, hacimli ayı yutan. Tier 2: mezar taşı doji, kara bulut, hacimli kayan yıldız. Tier 3: ayı harami, asılı adam, tepede doji, hacimsiz kayan yıldız.
  - Bulunan formasyonun tier ≤ min_tier (3) ve güç ≥ 0.5 olması gerekir. Bu şart sağlanırsa `blocked=True` ve giriş HOLD'a çevrilir.
  - Boğa formasyonları da tespit ediliyor ama girişte yalnız bilgi amaçlı.
- **Hipotez**: Ayı dönüş mumu varken alma.
- **Gerekçe** [Not]: v74: "Backtest v36'dan alındı - 9 pattern, tier sistemi, volume confirmation" (9466-9468). v1 yalnız iki formasyona bakıyordu.
- **Kullanıcı değeri**: v2, tier 3, güç 0.5. Fiilen kayan yıldız, ayı yutan, akşam yıldızı ve üç kara karga her zaman blok sayılıyor. Harami ve asılı adam ancak oranlar yüksekse blok oluyor. Tepede doji ise yalnız hacim teyidiyle bloklanıyor.
- **Literatür ve zayıf yan**: Mum formasyonlarının ABD hisselerinde değer yaratmadığı raporlanmış (Marshall, Young ve Rose, 2006). Lo, Mamaysky ve Wang (2000) bazı formasyonlarda istatistiksel bilgi buluyor ama etki küçük.
  - Açık 1h mumda formasyon bar içinde oluşup kaybolabilir (repaint). Örneğin bir kayan yıldız ancak bar kapanınca kesinleşir.
- **Canlı test**: TV+ (open|60, high|60, low|60, close|60, volume|60) ve Bellek (son 4 kapanmış 1h mum ve 20 bar hacim, 20 saat).

### 2.10 MACD rising (1h)
- **Ne yapıyor** [Kod 10090-10112, 11052-11072]:
  - 1h MACD(12,26,9) histogramı fiyata bölünüp baz puana çevrilir.
  - Hist > 0 ve hist > önceki bar hist olmalı; değilse BUY iptal.
  - Açık mumla "önceki bar" son kapanmış bar oluyor. Yani canlı ve kısmi bar ile kapanmış bar karşılaştırılıyor.
- **Hipotez**: Momentum hem pozitif hem hızlanıyor olmalı.
- **Gerekçe** [Not]: v36: "AVAX +8% WR, MEME +4% WR" (273, 13073). v80.1: Düşük fiyatlı coinlerde (PEPE, BONK) hist ≈ 0 göründüğü için bp ölçeğine geçilmiş (10091, 10107).
- **Kullanıcı değeri**: açık.
- **Literatür ve zayıf yan**: Chong ve Ng (2008) MACD kurallarının bazı piyasalarda işe yaradığını rapor ediyor; sonuçlar döneme bağlı. "Kazanma oranında +%8" tek coin backtestinden geliyor ve ücret içermiyor. Kazanma oranı ölçütü de çıkışa bağlı olduğundan yanıltıcı olabilir.
- **Canlı test**: TV+ (MACD.macd|60, MACD.signal|60; parametreler ATLAS'la aynı 12/26/9). Önceki 1h bar hist bellekten (1 saat).

### 2.11 ADX ve rejim filtresi
- **Ne yapıyor**:
  - Düşük ADX bloğu [Kod 11037-11050]: Grafik TF'de (`df_live`, varsayılan 5m) ADX < 25 ise BUY iptal.
  - Rejim [Kod 8221-8284, 14786-14791]: Aynı TF'de ADX > 25 ve EMA8 < EMA21 ve DI− > DI+ ise "bear" sayılır ve BUY iptal edilir. Confluence Score Engine modunda kapalı olduğu için bu kontrol "eski şelale" yolunda çalışıyor.
- **Hipotez**: Trend yoksa (ADX düşükse) momentum girişi çalışmaz. Yerel ayı rejiminde alma.
- **Gerekçe** [Not]:
  - v32: Eklendi.
  - v35: "Low ADX Block 1h ADX kullanıyor (Watchlist ile tutarlı)" (277).
  - v53.46: "Seçilen bar aralığındaki ADX kullan (UI ile tutarlı)" (11038).
  - Yani TF ikinci kez değişmiş ve bugünkü davranış "grafik TF'si". UI uyarısı: "⚠️ Bar Aralığı verisini kullanır!" (13064). v52'de eşik 30'dan 25'e indirilmiş ("daha fazla trend tespiti").
- **Kullanıcı değeri**: açık, 25. TF: 5m (Bölüm 6'da teyit edilecek).
- **Literatür ve zayıf yan**: ADX Wilder'ın (1978) trend gücü ölçüsü. Filtre olarak kullanımı pratikte yaygın, akademik kanıtı sınırlı. Trend filtresinin TF'si kullanıcının grafiğine bağlı olunca aynı ayar farklı davranışlar üretir. Bu, tekrarlanabilirlik açısından zayıf bir nokta.
- **Canlı test**: TV✓/TV+ (ADX|5, ADX+DI|5, ADX-DI|5). EMA8 TV'de yok; 5m kapanışlarından bellekte hesaplanır (yaklaşık 2 saat ısınma).

### 2.12 SMC (Order Block, BOS, likidite süpürme)
- **Ne yapıyor** [Kod 6803-7163, 14811-14831]: Grafik TF'de (5m) şu üç kontrolden en az biri (min güç 1) BUY vermeli, aksi halde BUY iptal:
  - (a) Fiyat, son 72 bar içinde oluşmuş ve henüz test edilmemiş bir boğa order block'unun içinde.
  - (b) Son 72 bardaki en taze yapı kırılımı (BOS veya ChoCH) boğa yönünde. Swing noktaları 4 sol ve 4 sağ bar ile bulunuyor.
  - (c) Teyitli bir alt süpürme var: Süpürmeden sonraki 3 kapanış swing seviyesinin üstünde.
- **Hipotez**: "Kurumsal" talep bölgeleri ve yapı kırılımlarıyla uyumlu alım.
- **Gerekçe** [Not]: v51'de 5m için ayarlanmış: "5m için 4/4 swing", "72 bar = 6 saat", OB yaşı 100 bar = 8 saat (7085, 7108, 7112). UI notu: "Backtest 1h kullanır" (13102). Yani canlıdaki TF ile backtestteki TF farklı.
- **Zayıf yan** [Çıkarım]: Yükselen bir trendde son BOS neredeyse her zaman boğa yönündedir. Bu yüzden SMC filtresi momentum girişinde nadiren engel olur ve büyük ölçüde "son 6 saatte yükseliş yapısı var" demeye indirgenir. SMC/ICT kavramları uygulayıcı kökenli; hakemli kanıtı yok. En yakın akademik karşılık, emirlerin ve stopların yuvarlak ya da destek seviyelerinde kümelendiğini gösteren Osler (2003). "Likidite süpürmesi" bu kümelenmenin tetiklenmesine benziyor.
- **Canlı test**: Bellek. 5m OHLC barları TV'nin open/high/low/close|5 alanlarından kurulur (TV+). ATLAS en az 50 bar istiyor; OB yaşı 100 bar olduğundan yaklaşık 100-150 bar (8-12 saat) ısınma önerilir.

### 2.13 Dinamik kayma ("kovalamama")
- **Ne yapıyor** [Kod 6187-6332]: BUY'da referans fiyat sinyal anındaki WS fiyatı.
  - Canlı fiyat ref × (1 + %0.05) altındaysa hemen alır.
  - Değilse 5 s bekleyip eşiği %0.10'a çıkarır, sonra %0.15 ve %0.20.
  - Dört seviye de aşılırsa alım yapılmaz.
- **Hipotez**: Sinyalden sonra fiyat kaçıyorsa (dikey mum) kovalama. Bu aynı zamanda örtük bir "zirve sonrası alma" freni.
- **Gerekçe** [Not]: v76.1: "Backtest'te +185% vs +5% (%0.05 sabit)" (6153, 13423). Bu fark inandırıcı değil. Muhtemelen sabit %0.05'lik eşik, backtestte işlemlerin çoğunu engellemiş [Çıkarım].
- **Zayıf yan**: SELL tarafında da kayma engeli var. Önceki incelemenin K5 bulgusuna göre bu, düşüşte çıkışı engelliyor; sadık varyantta kaldırılacak. Alışta 15 s'lik gecikme ise girişi daha yüksek bir fiyata kaydırabilir.
- **Canlı test**: TV close'u 15-30 s'de bir yenileniyor. Yaklaşık uygulama: Sinyal anındaki close = ref; sonraki 15 s içinde yenilenen ilk kotasyonda ask (B2) ≤ ref × 1.002 ise doldur, değilse alımı iptal et. Kademeli 5 s mantığını 10 s'lik görüntüyle birebir taşımak mümkün değil.

### 2.14 İz süren stop %1
- **Ne yapıyor** [Kod 11724-11738, 4442-4491]: Giriş anında stop = giriş × 0.99, HWM = giriş. Fiyat HWM'yi geçtikçe stop = HWM × 0.99 olarak yukarı taşınır. Fiyat ≤ stop olunca kapanır. Sonrasında LWM takibi başlar (4120).
- **Hipotez**: Momentum devam ederse kâr koşsun, dönerse küçük kayıpla çık.
- **Gerekçe** [Not]: Coin preset'leri (1048-1072, "walk-forward") ATR × 2.5-3.5 stop ve %5-12 TP öneriyor. Kullanıcı bunları kapatıp %1 iz süren stop seçmiş. Bu, backtest sonucundan çok daha dar bir stop.
- **Kullanıcı değeri**: %1, sabit TP yok, ATR kapalı.
- **Literatür ve zayıf yan**: Stop kuralları getiri serisinde momentum (pozitif otokorelasyon) varsa değer katar; rastgele yürüyüşte maliyet ekler (Kaminski ve Lo, 2014). Küçük coinlerde 15m gürültüsü çoğu zaman %1'den büyüktür. Bu yüzden %1 stop sık tetiklenir; buna %0.2 ücret ve kayma eklenir.
- **Canlı test**: TV✓. Laboratuvarın E0'ı bunun karşılığı. Tek fark: E0 bid'e bakıyor, ATLAS son işlem fiyatına.

### 2.15 Skor çıkışı (EXIT ve PANIC)
Bkz. 2.3. Çıkış yığınında ATLAS'ın asıl "sinyal bozuldu" çıkışı bu. Laboratuvarda karşılığı yok (E3/E4'teki 15m EMA kesişimi farklı bir kural).

### 2.16 Smart Exit (tepe çıkışı)
- **Ne yapıyor** [Kod 7595-7837], grafik TF'de (5m), SMA-RSI14 ile. Kullanıcının ayarıyla otomatik satan tetikleyiciler:
  1. RSI > 97 → RSI_CLIMAX (CRITICAL).
  2. RSI > 85 ve close ≥ 0.998 × (son 5 barın en yüksek tepesi) ve RSI < (son 5 barın en yüksek RSI'sı − 2) → "tepede diverjans" (HIGH).
  3. Bar tepesi, BB üst bandını %5'ten fazla aşmış ve RSI > 90 (warning eşiği) → BB_BLAST (HIGH).
  4. Hacim kliması: tepe > BB üst × 1.01 ve hacim ≥ 5 × SMA20 → HIGH (yalnız önceki tetikleyiciler çalışmadıysa).
  - Supply zone (LOW) ve detaylı diverjans (MEDIUM) otomatik satmıyor.
  - Kullanıcı ayarında warning (90) > danger (85) olduğu için "warning bandı" boş. Warning eşiğinin tek etkisi BB_BLAST'teki RSI koşulu.
- **Hipotez**: Tepeyi gösteren dört işaret var: dikey yükselişte RSI uçta, fiyat yeni tepedeyken momentumun ilk zayıflaması, banttan taşma ve aşırı hacim.
- **Gerekçe** [Not]: v12.1 "kademeli RSI", ardından v16 hacim klimasında otomatik satış seçeneği. Kod varsayılanları 85/80/70, BB %2, hacim 3x. Kullanıcı hepsini yükseltmiş (97/85/90, %5, 5x). Bu, Smart Exit'in kazananları erken kestiği deneyimini düşündürüyor [Çıkarım]. Kodda "15dk/1s grafikte RSI 85+ = Buying Climax, %90 dönüş gelir" yazıyor (7662). Bu iddia kaynaksız.
- **Literatür ve zayıf yan**: Aşırı tepki ve geri dönüş (De Bondt ve Thaler, 1985; kısa vadede Lehmann, 1990) genel dayanak olabilir. Eşikler ise elle konmuş. 5m TF'si ve SMA-RSI ile 97 eşiği çok nadir tetiklenir.
- **Canlı test**: Bellek (5m bar, ≥ 50 bar, yaklaşık 4 saat). TV'nin RSI|5 alanı Wilder RSI olduğundan sadık değil. Her tetikleyici ayrı etiketle kaydedilmeli.

### 2.17 FLAG_EXIT (kullanıcıda kapalı)
- **Ne yapıyor** [Kod 9058-9231]: "Gaz pedalı" mantığı. Giriş koşulları (skor, RSI, MACD, DIV, STM) artık sağlanmıyorsa çık.
- **Hipotez**: Pozisyonu yalnız giriş gerekçesi geçerliyken tut.
- **Kullanıcı değeri**: kapalı. Kullanıcı açmamış, muhtemelen çok sık çıkış ürettiği için [Çıkarım].
- **Not**: Laboratuvardaki E3 "sinyal bozuldu" çıkışı bu fikrin basit bir karşılığı. Sadık varyanta dahil edilmedi.

### 2.18 LWM yeniden giriş (Low Water Mark)
- **Ne yapıyor** [Kod 373-713, 4621-5237, 11587-11602]. Kullanıcı ayarıyla akış:
  1. İz süren stop ya da SL ile çıkışta, o anki skor/100 ≥ 0.50 ise takip başlar (`waiting_drop`).
  2. **Takip süresince aynı coine normal BUY engellenir** (11598-11600).
  3. Fiyat ≥ çıkış × 1.025 olursa "tren kaçtı" denip takip durur ve normal girişler serbest kalır. Skor < 50 olursa da takip durur.
  4. Fiyat ≤ çıkış × 0.975 olursa (min düşüş %2.5) `tracking_lwm` durumuna geçilir ve dip (LWM) izlenir.
  5. Fiyat ≥ LWM × 1.01 ve skor ≥ 0.50 olursa `ready_reentry` durumuna geçilir.
  6. Filtreler (`lwm_use_filters`) uygulanır, sonra 50 USDT alım yapılır. Pozisyon başına en fazla 20 yeniden giriş.
- **Filtrelerin fiili durumu** [Kod]: Rejim, ADX, MACD, SMC, boğa diverjansı, alış baskısı, STM ve boğa mumu filtrelerinin hepsi `_KLINE_CACHE["data"].get(symbol)` ile veri arıyor (4756, 4775, 4796, ...). Önbellek anahtarı uyuşmadığı için veri hep `None` dönüyor ve her filtre "KLINE verisi yok, ... atlandı" diye **geçiyor** (önceki inceleme C: "fail-open"). Fiilen etkili olan tek filtre "UI BUY sinyali" (4958-4969): Watchlist'te o an "BUY" görünmeli.
  - Sonuç: LWM yeniden girişi = "çıkıştan sonra en az %2.5 düşüş + dipten %1 dönüş + o anda tam bir ATLAS giriş sinyali".
- **Hipotez**: Stop sonrası trend hâlâ sağlamsa, daha ucuzdan geri gir ("tasarruf", 4996). Daha önemlisi, **stop yiyen coine aynı yükselişte tekrar zirveden girme**: Normal BUY engeli bu işi görüyor.
- **Gerekçe ve deneyim** [Not]:
  - v40.3: LWM kaynaklı pozisyonlarda min düşüş atlanıyordu; "fiyat SL'den sadece %1 yukarıda bile olsa re-entry yapılıyordu!" Bu yüzden düşüş beklemek zorunlu hale getirilmiş (234-240).
  - v38: Normal BUY sonrası takibin durdurulması.
  - v90: "Sinyal SELL olmamalı".
  - v95: UI BUY filtresi.
  - v95.3: Yeniden giriş hiç yapılamıyordu; durum geri alma hatası düzeltilmiş (29-38).
  - v75 "optimum" değerleri 0.7 / 0.5 / 0.20 / 15 / 3.0 ve filtreler KAPALI. Kullanıcının değerleri 1.0 / 2.5 / 0.50 / 20 / 2.5 ve filtreler AÇIK. Kullanıcı yeniden girişi belirgin biçimde zorlaştırmış; muhtemelen yeniden girişler düşen bıçak yakalıyordu [Çıkarım].
- **Literatür ve zayıf yan**: "Stop sonrası yeniden giriş" stop kuralının fırsat maliyetini azaltmaya çalışır. Kaminski ve Lo (2014) çerçevesinde değeri getirilerdeki otokorelasyona bağlı. Kısa vadeli geri dönüş (Lehmann, 1990) "%2.5 düşüş sonrası %1 dönüş" fikrini destekleyebilir, ama ücret ve kaymadan sonra etki küçük.
  - "Tren kaçtı" kuralı (+%2.5'te takibi bırakıp normal girişi serbest bırakmak) daha yüksek fiyattan girişe izin veriyor; kendi içinde çelişkili.
- **Canlı test**: TV✓. Durum makinesi yalnız fiyat ve skor kullanıyor. Kural 2'ye uygun: Yalnız canlı akıştan, ileriye doğru çalışıyor.

### 2.19 Cooldown ve kayıp cooldown'u
- **Ne yapıyor** [Kod 1158-1227, 2382-2384, 15508-15521, 11604-11624]:
  - Aynı sembolde son alım ya da satımdan sonra 60 s boyunca BUY yok.
  - Kapanan işlem kayıptaysa (ücretsiz brüt PnL ile): kayıp ≤ %0.5 → 300 s, %0.5-1 → 600 s, > %1 → 900 s.
  - SELL'lere hiçbir cooldown uygulanmıyor (v10.4).
- **Hipotez**: Kayıptan hemen sonra aynı coine "intikam" girişi yapma; oynaklık kümelenir.
- **Gerekçe** [Not]: v53.49. v10.1 ve v10.4'te "EXIT sinyalleri COOLDOWN'dan muaf" kuralı, bir kez pozisyonun açık kalmasıyla öğrenilmiş (15358-15360).
- **Literatür ve zayıf yan**: Oynaklık kümelenmesi (Engle, 1982) bir dayanak olabilir. Ancak kayıp büyüklüğüne göre ölçeklenen bekleme süresinin kanıtı yok; bu daha çok davranışsal bir koruma. Ölçüm brüt yapıldığı için %0.4'lük brüt kayıp aslında %0.6'lık net kayıp, ama "küçük" sınıfına düşüyor.
- **Canlı test**: TV✓. Laboratuvarda sabit 15 dk cooldown var. Kaybın %1'i aştığı durumda iki kural eşit; diğer durumlarda farklılar.

### 2.20 Kill switch
- **Ne yapıyor** [Kod 2517-2692]:
  - Son 20 işlemde en uzun kayıp serisi ≥ 5 ise 60 dk genel duraklama. Bitişte 5 dk "duraklama sonrası serbest" penceresi var.
  - Coin bazında son işlemler üst üste 3 kayıpsa 30 dk o coin duraklatılır.
  - Yalnız normal BUY'ı kontrol ediyor; LWM yeniden girişini kontrol etmiyor (önceki inceleme C).
- **Hipotez**: Strateji rejime uymuyorsa zararı sınırla.
- **Gerekçe** [Not]: v17 ve v53.52 ("sonsuz döngü fix", 2575-2612). Genel kontrolde `max_consecutive_loss` "son 20 işlemdeki en uzun seri" olarak ölçülüyor. Seri bir kez 5'e ulaşınca, bu işlemler son 20'nin dışına çıkana kadar her 65 dakikada bir yeniden duraklatıyor [Çıkarım].
- **Literatür**: Düşüş (drawdown) kontrolü (Grossman ve Zhou, 1993) çerçevesinde makul bir koruma. Ancak getiriyi artırmaz, yalnız riski kısar.
- **Canlı test**: TV✓. Laboratuvarda yok; sadık varyantta olmalı.

### 2.21 Gölge işlem (shadow trading): yöntemsel bilgi birikimi
- **Ne yapıyor** [Kod 87-166, 8625-9025]: Bir blok tetiklendiğinde "girseydik" kaydı açılır (giriş, SL, TP). Sonra SL'ye mi TP'ye mi önce değdiği izlenir (48 saat zaman aşımı). Böylece her bloğun "doğruluğu" ölçülür. Başlıktaki kural: Doğruluk < %50 olan blok gevşetilmeli.
- **Değer**: Bu, ATLAS'ın **en olgun yöntemsel fikri**: Bir filtrenin marjinal değerini kaçırılan fırsatla ölçmek.
- **Zayıf yan**: Ücret ve kayma yok. "Doğruluk" çıkış parametrelerine bağlı. Eşikleri doğruluğa göre ayarlamak çoklu test ve aşırı uyum üretir.
- **Laboratuvara aktarım**: Her blok için karşı-olgusal (counterfactual) kayıt tutulsun; çıkış kuralı önceden sabitlensin, ücret dahil edilsin. Bu kayıt **karar vermez**, yalnız ölçer. Sonuçlar bir filtreyi değiştirmek için kullanılırsa her değişiklik yeni varyant ve yeni deneme sayılır (kural 4).

### 2.22 v40.2 TODO: yazarın kendi "geç giriş" şüphesi
Kodun başındaki not (satır 201-218), kısa alıntı:
> "Score 91 → Trend ZATEN olgun, geri çekilme riski yüksek ... Tüm indikatörler aynı anda uyumluysa → GEÇ KALMIŞ olabilirsin!"

Notta önerilen seçenekler:
- **B**: Skor > 88 ise işlem açma.
- **C**: Skor ≥ 85 ve RSI_1h ≥ 70 ise işlem açma.
- **A**: Skor bandına göre SL/TP (65-74 → SL %2.5 / TP %8; 75-84 → %2.0 / %6; 85+ → %1.5 / %3).

Veri toplama planı: "En az 1 hafta (~50-100 trade), ideal 1 ay". Kullanıcının bugünkü ayarı (skor ≥ 80, RSI1h ≥ 70, RSI15m ≥ 75) bu uyarının tam içinde.
Bu seçenekler ATLAS'ın kendi değerleriyle (88, 85, 70) test edilebilir; X1 varyantı buradan geliyor.

---

## 3. Parametrelerin kökeni ve aşırı uyum riski

| Bulgu | Kanıt | Sonuç |
|---|---|---|
| "Optimum"ların çoğu tek coinde ve 180 günde bulunmuş | v75 başlığı: AVAXUSDT 180 gün, getiri +%274 → +%335, WR %83.1, PF 30.96 (55-76) | PF 30 gerçekçi değil. Ücretsiz (önceki inceleme Y1), kapanmış barla ve örneklem içinde yapılmış. Deflated Sharpe ve PBO açısından ağır aşırı uyum riski (Bailey ve López de Prado, 2014; Bailey ve ark., 2017) |
| Aynı filtre aşamalar arasında açılıp kapanmış | Momentum filtresi: v27'de "OFF = +%16", v75'te AÇIK | Etki gürültü düzeyinde. Aşamalı arama, çoklu test sayısını büyütüyor (Harvey, Liu ve Zhu, 2016) |
| Kayma ayarı inanılmaz fark üretmiş | "+%185 vs +%5" (6153) | Backtestin emir ve kayma modeli güvenilir değil |
| Backtest ile canlı arasında veri farkı var | Backtest kapanmış bar (Bar Sync, "backtest uyumlu"), canlı açık mum; SMC backtestte 1h, canlıda 5m (13102) | Eşikler aynı göstergeyi ölçmüyor. Taşınabilirlik yok |
| Kullanıcının canlı ayarı backtest optimumundan çok uzak | enter 50 → 80; RSI15m 35 → 75; RSI4h 35 → 55; LWM 0.7/0.5/0.2 → 1.0/2.5/0.5 ve filtreler açık; Smart Exit eşikleri yükseltilmiş; ATR stop kapalı, %1 iz süren stop | Canlıda elle yapılmış ve belgelenmemiş bir ikinci ayar katmanı var. Bu deneyim değerli, ama kaç denemeyle bulunduğu bilinmiyor. Deneme sayısı bilinmediği için düzeltme yapılamaz |
| Belgeler kodla uyuşmuyor | UI'daki skor ağırlıkları tablosu (16437-16444) ve eşik tablosu (≥ 80 ENTER, ≤ 40 EXIT) koddan farklı | Kullanıcının kafasındaki model ile çalışan kod ayrışmış olabilir |
| Ayarların bir kısmı kaydedilmiyor | interval, bar_sync, RSI 15m max, öncü gösterge eşikleri, tarayıcı modu | Her yeniden başlatmada sessizce varsayılana dönüyor. Kullanıcının "deneyimi" bazen farklı ayarlarla yaşanmış olabilir |

**Değerlendirme**: Değerli olan sayılar değil, **sorulmuş sorular**: geç giriş şüphesi, kovalamama, stop sonrası tekrar girmeme, tepe işaretleri, filtrelerin gölge işlemle ölçülmesi. Laboratuvar bu soruları önceden kayıtlı, ücretli ve ileriye dönük bir düzenle yeniden sorabilir.

---

## 4. G0 sadakat denetimi

G0 (`lab/strategies.py` 25-31): RSI15m 75-85, RSI1h ≥ 70, RSI4h ≥ 55, EMA9 > EMA21 (15m ve 1h), ADX1h ≥ 25. Çıkış V01'de E0 (%1 iz süren stop, bid üzerinden).

| # | ATLAS (kullanıcı ayarıyla) | G0 / V01 | Durum | Etki |
|---|---|---|---|---|
| 1 | Evren: günün en çok yükselen 7 USDT paritesi (≥ 500k, ≥ 1000 işlem, 4 saatte bir) | Piyasa değerine göre ilk 100 (93 parite) | **Farklı** | Yüksek. Oynaklık, likidite ve pompala-boşalt profili tamamen başka |
| 2 | Skor ≥ 80 (4h ADX'e göre ±2) | Yok | **Eksik** | **Çok yüksek.** Skor ≥ 80 olgun trend istiyor (2.2'deki örnekte tipik patlama 73'te kalıyor). G0 muhtemelen ATLAS'tan çok daha sık tetikleniyor |
| 3 | RSI yöntemi SMA (Cutler) | TV Wilder RSI | **Yanlış yaklaşık** | Yüksek. Eşik 75'te farklı anlar seçiliyor |
| 4 | RSI15m tavanı 95 | 85 | **Yanlış** | Orta. G0, 85-95 arasındaki ATLAS girişlerini kaçırıyor |
| 5 | RSI1h ≥ 70, RSI4h ≥ 55 | Aynı (yöntem hariç) | Uygun | – |
| 6 | Açık mum dahil | TV göstergeleri de açık mumla | Uygun | – |
| 7 | EMA9 > EMA21 zorunlu kapı değil; skorun TREND parçasında sürekli ağırlık | 15m ve 1h'de zorunlu kapı | **Farklı** | Düşük-orta |
| 8 | Düşük ADX: grafik TF (varsayılan 5m) ≥ 25; rejim BEAR vetosu (aynı TF) | ADX 1h ≥ 25 | **Yanlış TF** | Orta |
| 9 | MACD 1h rising | Yok | Eksik | Orta. Patlama anında genelde geçer [Çıkarım] |
| 10 | DIV / VOL / STM / CANDLE / MOM blokları | Yok | Eksik | Orta. STM fiilen etkisiz. MOM, VOL ve CANDLE bazı tepe girişlerini engelleyebilir |
| 11 | SMC BUY (5m) | Yok | Eksik | Düşük-orta. Yükselişte çoğunlukla geçer |
| 12 | Dinamik kayma: fiyat 15 s'de > %0.2 kaçarsa alma | B1/B2 her durumda doldurur | Eksik | Orta. Dikey mumda tam tepeden dolumu önleyen tek ATLAS bileşeni |
| 13 | Karar sıklığı 60 s (UI döngüsü) | 10 s | Farklı | Düşük-orta. G0 eşiği ilk aştığı anda giriyor |
| 14 | Cooldown: 60 s + kayıp ölçekli 300/600/900 s | Sabit 15 dk | Farklı | Düşük. Kayıp > %1 iken eşit |
| 15 | **LWM: stop sonrası aynı coine normal BUY engeli** | Yok | **Eksik** | **Çok yüksek** (tekrar girişler) |
| 16 | Kill switch (genel 5 kayıp / coin 3 kayıp) | Yok | Eksik | Orta |
| 17 | İz süren stop %1 (son fiyat üzerinden) | E0: %1, bid üzerinden | Yakın | Düşük. Bid bayatlığı E0'ı geciktiriyor (KITE bulgusu) |
| 18 | **Skor ≤ 75±2 çıkışı, PANIC** | Yok | **Eksik** | **Yüksek.** ATLAS'ın asıl "sinyal bozuldu" çıkışı |
| 19 | Smart Exit (5m tepe tetikleyicileri) | Yok | Eksik | Düşük. Eşikler çok uç, nadir tetiklenir |
| 20 | Ücret yok (hata) | Ücret %0.1 + %0.1 | **Düzeltilmiş** | – (doğru olan laboratuvarınki) |
| 21 | SELL'de kayma engeli (hata) | Yok | **Düzeltilmiş** | – |
| 22 | 50 USDT, maks. 3 pozisyon | Aynı | Uygun | – |
| 23 | Spread, BTC şoku ve Asya gecesi vetoları yok | V04/V10'da F1 var | ATLAS dışı ek | V01/V03/V13 sadık; V04/V10 sadık değil |

**Hüküm**: G0, "ATLAS'ın RSI kapılarının TV yaklaşığı" olarak doğru etiketlenmiş. "ATLAS" adına ise **sadık değil**. V01-V04, V10, V13 ve V14'ün sonuçları ATLAS hakkında değil, "RSI 75+ patlama girişi" hipotezi hakkında bilgi veriyor. Bu da değerli bir bilgi: Yazarın v40.2 şüphesini doğrudan test ediyor.

### 4.1 XLM'de üç kez zirvede giriş gerçek ATLAS'ta da olur muydu?

1. **Evren**: XLM ancak o gün Binance USDT pariteleri arasında 24 saatlik değişimde ilk 7'ye girdiyse ATLAS'ın listesine girerdi. Büyük piyasa değerli bir coin için bu düşük olasılık [Çıkarım].
2. **İlk giriş** (XLM listede olsaydı): Büyük olasılıkla **evet**. ATLAS'ın ek filtrelerinin hepsi momentumu teyit eden türden; patlamanın tepesinde genellikle geçerler.
   - MACD hist açık mumla yükseliyor.
   - MOM: RSI'lar yükseliyor.
   - SMC: son BOS boğa yönünde.
   - Rejim: ADX yüksek, EMA'lar hizalı.
   - Belirsiz olanlar: (a) Skor ≥ 80 olur muydu? Laboratuvar skoru hesaplamadığı için bilinmiyor. (b) Dinamik kayma: Fiyat hâlâ tırmanıyorsa alım iptal olabilirdi.
   - Yani **"zirvede giriş" ATLAS'ın hipotezinin doğal bir sonucu**, G0'ın bir kusuru değil.
3. **İkinci ve üçüncü giriş**: Büyük olasılıkla **hayır**.
   - İlk kayıp iz süren stopla kapandıysa ve o anki skor ≥ 50 ise (girişte ≥ 80'di) LWM takibi başlar ve XLM'e normal BUY engellenir.
   - Engelin kalkması için iki yol var: Fiyatın çıkıştan %2.5 yukarı çıkması ("tren kaçtı") ya da skorun 50'nin altına düşüp sonra tekrar ≥ 80 ve tüm kapılara dönmesi.
   - Bir başka yol, LWM yeniden girişi: önce %2.5 düşüş, sonra dipten %1 dönüş ve aynı anda tam bir giriş sinyali.
   - Buna ek olarak %1'i aşan kayıpta 900 s kayıp cooldown'u var (laboratuvardaki 15 dk ile aynı).
   - Ancak ilk çıkış **skor ≤ 75** ile olsaydı LWM başlamaz (`lwm_sell_enabled: false`). O durumda 60 s ve kayıp cooldown'u sonrasında yeniden giriş mümkün olurdu. Yani ATLAS da tekrar giriş-çıkış yapabilirdi, ama farklı bir yoldan.
   - Coin kill switch'i ancak 3 ardışık XLM kaybından sonra, dördüncü girişi durdurur.
4. **Sonuç**: G0'ın aynı coinde art arda üç tepe girişi büyük ölçüde **LWM engelinin eksikliğinden** kaynaklanıyor. İlk tepe girişi ise ATLAS'ta da beklenir.

---

## 5. Önerilen varyantlar

İlkeler:
- Parametreler yalnız ATLAS'ın kendi değerleri (kullanıcı ayarı; yoksa ATLAS kod varsayılanı). Kaynak her satırda belirtiliyor.
- Hatalar düzeltiliyor: Ücret %0.1 + %0.1 sayılıyor, SELL'de kayma engeli yok, kâğıt broker gerçekçi dolum yapıyor (B2).
- Kayıtlı varyantlar değişmiyor. Bunlar **yeni** varyant; DENEMELER.md'ye tarih ve gerekçeyle eklenmeli. Deneme sayısı 24'ten 28'e çıkar.
- Bellekten hesaplanan her girdi için önceden ilan edilen kural: **Girdi ısınmadan o sembolde işlem yok** (yedek değer yok).
- Kuralda geçmiş veriyle ayar yok. Isınma yalnız laboratuvarın kendi canlı kaydından yapılıyor.

### 5.1 Gereken TV alanları ve bellek

Mevcut FIELDS listesine eklenecekler (TV'de varlığı tek tek doğrulanmalı):
`EMA9|240, EMA21|240, BB.upper|60, BB.lower|60, BB.upper|240, BB.lower|240, ADX|240, ADX+DI|15, ADX-DI|15, ADX+DI|60, ADX-DI|60, ADX+DI|240, ADX-DI|240, MACD.macd|60, MACD.signal|60, volume|60, open|15, high|15, low|15, high|60, low|60, open|5, high|5, low|5, close|5, volume|5, ADX|5, ADX+DI|5, ADX-DI|5`

Evren varyantı için ek olarak: `change` (günlük) ve `Value.Traded`.

Bellek (laboratuvar kaydedicisi): TF ∈ {5m, 15m, 1h, 4h} için her görüntüde açık barın OHLCV'si izlenir. Bar zamanı (UTC tabanı) değişince son görülen değerler kapanmış bar olarak saklanır. Hesaplananlar: SMA-RSI14, hacim SMA20, EMA8 (5m), 1h MACD hist geçmişi, 15m/1h RSI geçmişi.

Isınma süreleri:

| Girdi | Gereken | Yaklaşık süre |
|---|---|---|
| SMA-RSI 15m / 1h / 4h | 15 bar | 3.75 s / 15 s / 60 s |
| Hacim SMA20 15m / 1h | 20 bar | 5 s / 20 s |
| DIV (1h) | 50 bar | ~50 s |
| CANDLE v2 (1h) | 5 mum + 20 hacim | ~20 s |
| SMC (5m) | ≥ 100 bar | ~8-12 s |
| Smart Exit (5m) | ≥ 50 bar | ~4 s |

En uzun ısınma 60 saat (4h SMA-RSI). Mac'te 7/24 çalışırsa yaklaşık 2.5 gün.

Not: 10 s'lik görüntüden kurulan bar, son saniyelerdeki tepe ve dibi kaçırabilir; TV close'u da 15-30 s bayat. Bu yaklaşık, raporda belirtilmeli.

### 5.2 G5 + E9: "Sadık ATLAS" (V25)

**Değerlendirme sıklığı**: 60 s (ATLAS UI döngüsü). İz süren stop her görüntüde (10 s) kontrol edilir.

**G5 giriş** (hepsi sağlanmalı):
1. SKOR (2.2'deki formül; RSI = SMA-RSI; ağırlıklar 0.30/0.40/0.30) ≥ eşik. Eşik: ADX|240 > 35 ise 78, ≤ 25 ise 82, diğer durumlarda 80.
2. RSI15m ∈ [75, 95], RSI1h ≥ 70, RSI4h ≥ 55 (SMA-RSI, açık bar dahil).
3. DIV yok: 1h son 20 kapanış ortalaması önceki 20'ye göre > %+1 VE RSI ortalaması farkı ≤ −3 ise blok.
4. VOL yok: 15m açık bar kırmızı (close < open|15) VE volume|15 ≥ önceki 20 kapanmış 15m barın ortalama hacmi ise blok.
5. STM yok: close / (7 bar önceki 15m kapanış) − 1 ≤ −%1 ise blok.
6. CANDLE v2 yok: 1h son 5 mumda (açık mum dahil) tier ≤ 3 ve güç ≥ 0.5 bir ayı formasyonu varsa blok. Formasyon kuralları 9536-9615'teki gibi birebir; hacim teyidi 1.5 × son 20 bar ortalaması.
7. MOM yok: sign(RSI15m − RSI15m 2 bar önce) ve sign(RSI1h − RSI1h 2 bar önce) ortalaması ≤ −0.5 ise blok.
8. ADX|5 ≥ 25 VE rejim BEAR değil. BEAR tanımı: ADX|5 > 25 ve EMA8(5m) < EMA21(5m) ve ADX-DI|5 > ADX+DI|5.
9. MACD: hist1h = MACD.macd|60 − MACD.signal|60 > 0 VE hist1h > son kapanmış 1h barın hist değeri.
10. SMC(5m, lookback 72, OB yaşı 100, swing 4/4, min güç 1) = BUY.
11. Yönetim kapıları:
    - Kill switch: son 20 işlemde ≥ 5'lik kayıp serisi → 60 dk dur; coin 3 ardışık kayıp → 30 dk dur.
    - LWM takibinde değil (bkz. E9).
    - Aynı sembolde son işlemden ≥ 60 s geçmiş.
    - Kayıp cooldown'u: net kayıp ≤ %0.5 → 300 s, %0.5-1 → 600 s, > %1 → 900 s.
    - Açık pozisyon < 3; aynı sembolde pozisyon yok.
12. Dolum, kovalamama dahil: ref = sinyal anındaki close. 15 s içinde yenilenen ilk kotasyonda max(ask, close) ≤ ref × 1.002 ise B2 dolumu yapılır, değilse alım iptal. Tek seviyeli bir yaklaşım: ATLAS'ın son seviyesi %0.20.

**E9 çıkış** (ilk tetiklenen kazanır; SELL'de kayma engeli yok; B2 dolum):
1. İz süren stop %1: HWM = girişten bu yana en yüksek fiyat (başlangıç = giriş). Fiyat ≤ HWM × 0.99 ise çık. Fiyat = son fiyat (close). Bid bayatlığı bulgusu (KITE) nedeniyle karar min(bid, close) ile verilir; bu bir veri kalitesi düzeltmesi, ATLAS'ın ruhuna uygun.
2. Skor çıkışı (60 s'de bir): SKOR ≤ 75 (ADX|240 > 35 ise 77, ≤ 25 ise 73). PANIC (SKOR ≤ 50 ve vol_boost15m ≥ 0.6) aynı eyleme düşer; ayrı etiketle kaydedilir.
3. Smart Exit (5m, SMA-RSI): RSI > 97; ya da RSI > 85 ve close ≥ 0.998 × max(high, son 5 bar) ve RSI < max(RSI, son 5) − 2; ya da high > BBüst(5m) × 1.05 ve RSI > 90; ya da high > BBüst × 1.01 ve hacim ≥ 5 × SMA20.
4. Sabit TP yok, zaman sınırı yok. ATLAS'ta bu ikisi yok; laboratuvar raporlarında açık kalma süresi ayrıca izlenir.
5. LWM (çıkış 1 ile kapanınca başlar, ATLAS 4120): skor/100 ≥ 0.50 ise takip.
   - Takipte normal G5 girişi engelli.
   - Fiyat ≥ çıkış × 1.025 → takip biter. Skor < 50 → takip biter.
   - Fiyat ≤ çıkış × 0.975 → dip izlenir. Fiyat ≥ dip × 1.01 ve skor ≥ 50 ve o anda G5 madde 1-10 sağlanıyorsa yeniden giriş (ATLAS'ın fiilen etkili tek filtresi UI BUY).
   - Yeniden girişte de kill switch ve cooldown uygulanır. Bu ATLAS'ta yok, bir hata düzeltmesi.
   - Sembol başına en fazla 20 yeniden giriş.

Beklenen davranış [Çıkarım]: Çok seyrek tetiklenir (skor ≥ 80 artı çok sayıda kapı). En az 30 işlem şartı haftalar sürebilir. Bu yüzden ATLAS evreniyle (5.5) paralel çalıştırılması önerilir.

### 5.3 Deneysel varyantlar (ATLAS'ın en güçlü fikirlerinden)

| Varyant | Kural | ATLAS kaynağı | Soru |
|---|---|---|---|
| **V26 = X1 "geç giriş freni"** | G5 + "SKOR > 88 ise girme" (v40.2 Seçenek B); çıkış E9 | Satır 214-215, değer 88 | Yazarın kendi şüphesi: En yüksek skorlu girişler mi kaybettiriyor? V25 ile eş karşılaştırma |
| **V27 = X2 "LWM dönüş girişi"** | Bağımsız giriş: Bir G1 (laboratuvarın en sık tetiklenen girişi) pozisyonu iz süren ya da sıkılaşan stopla kapanınca LWM makinesi başlar: %2.5 düşüş → dip → dipten %1 dönüş ve SKOR ≥ 50 → al. Fiyat çıkış × 1.025'i aşarsa ya da skor < 50 olursa takip biter. Ek filtre yok (v75'in "LWM Filtreler KAPALI" ayarı). Çıkış E8 | Eşikler kullanıcının (1.0 / 2.5 / 0.50 / 2.5); filtreler v75'in kapalı ayarı (satır 75) | "Stop sonrası düşüşten dönüşte al" (kısa vadeli geri dönüş) ücret sonrası pozitif mi? Kontrol: aynı tetikleme anlarında R0 |
| **V28 = X3 "tepe çıkışı"** | G1 + çıkış: %1 iz süren stop (min(bid, close)) + Smart Exit tetikleyicileri (5.2-E9 madde 3) + skor ≤ 75 çıkışı. Skor bellek ısınınca hesaplanır; ısınana kadar G1 bu sembolde girmez | Smart Exit 97/85/90/%5/5x; skor çıkışı 75 | ATLAS'ın çıkış yığını, daha sık tetiklenen bir girişte E0'a (V07) ve E8'e (V24) göre değer katıyor mu? |

Not: X2 ve X3'te giriş olarak G1'in seçilmesi örneklem sayısı içindir. V24'teki gibi bir seçim etkisi olabilir; raporlarda belirtilmeli.
"Skor bandına göre SL/TP" (v40.2 Seçenek A) bu sette yok. Üç ayrı SL/TP çifti, üç ek serbestlik derecesi demek; ayrı bir karar gerektiriyor.

### 5.4 Ölçüm (varyant değil): gölge kaydı
V25'te her blok (DIV, VOL, STM, CANDLE, MOM, ADX, rejim, MACD, SMC, kovalamama, LWM, kill switch, cooldown) için, blok olmasaydı açılacak işlemin karşı-olgusal kaydı tutulsun.
- Çıkış önceden sabit: E9; ücret dahil.
- Amaç: ATLAS'ın shadow trading fikrini ücretli ve önceden kayıtlı biçimde uygulamak.
- Bu kayıt **karar değiştirmek için kullanılırsa** her değişiklik yeni varyant ve deneme sayısına eklenir.

### 5.5 Evren notu
ATLAS'a gerçekten sadık bir test için V25'in ikinci kopyası ATLAS evreninde çalışmalı: günlük değişime göre ilk 7 USDT paritesi, Value.Traded ≥ 500k, 240 dk'da bir yenileme. Buna V25-U denebilir.
- Kaydedicinin bu sembolleri de izlemesi gerekir. Evren değiştikçe yeni sembollerin ısınma süresi uzar.
- Ayrı deneme sayılır (toplam 29).
- Yapılamazsa V25 "ATLAS mantığı, laboratuvar evreni" diye raporlanmalı.

### 5.6 Değerlendirme
Mevcut önceden ilan edilmiş ölçütler geçerli: en az 30 kapanmış işlem, maliyet sonrası ortalama > 0, rastgele kontrolden (V08/V09) iyi olmak, deneme sayısına göre düzeltilmiş Sharpe olasılığı > 0.95.
Ek eş karşılaştırmalar:
- V25 ↔ V13 (G0 + E0, B2): Sadakat farkının etkisi.
- V26 ↔ V25: Geç giriş freni.
- V28 ↔ V24 / V07: Çıkış yığını.
- V27 ↔ R0: Dönüş girişi.

Raporlar USDT ve % ile verilir.

---

## 6. Açık sorular (kullanıcıya)
1. ATLAS'ı hangi "Bar Aralığı" ile çalıştırıyordun (5dk / 15dk / 1s)? Bu ayar kaydedilmiyor; varsayılan 5dk. Düşük ADX, rejim, SMC ve Smart Exit bu TF'yi kullanıyor.
2. "Bar Sync Mode" açık mıydı? (Kaydedilmiyor; açıksa kapanmış bar kullanılır ve repaint olmaz.)
3. "RSI 15m Max" (varsayılan 95), tarayıcı modu (varsayılan "En Çok Yükselenler") ve öncü gösterge eşikleri oturumda değiştirildi mi?
4. Canlıda en çok hangi çıkış görülüyordu: iz süren stop mu, skor EXIT mi, Smart Exit mi? (trade_analytics tablosu varsa `exit_reason` dağılımı bunu gösterir.)
5. Enter 50 → 80 ve RSI15m 35 → 75 değişikliklerini hangi deneyim tetikledi? Bu cevaplar kaç deneme yapıldığını tahmin etmeye ve deneme sayısını düzeltmeye yarar.

---

## Kaynakça (literatür)
- Bailey, D. H. ve López de Prado, M. (2014). The Deflated Sharpe Ratio. *Journal of Portfolio Management*.
- Bailey, D. H., Borwein, J., López de Prado, M. ve Zhu, Q. J. (2017). The Probability of Backtest Overfitting. *Journal of Computational Finance*.
- Chong, T. T.-L. ve Ng, W.-K. (2008). Technical analysis and the London stock exchange: testing the MACD and RSI rules using the FT30. *Applied Economics Letters*.
- De Bondt, W. ve Thaler, R. (1985). Does the Stock Market Overreact? *Journal of Finance*.
- Engle, R. (1982). Autoregressive Conditional Heteroscedasticity. *Econometrica*.
- Gervais, S., Kaniel, R. ve Mingelgrin, D. (2001). The High-Volume Return Premium. *Journal of Finance*.
- Grossman, S. ve Zhou, Z. (1993). Optimal Investment Strategies for Controlling Drawdowns. *Mathematical Finance*.
- Harvey, C. R., Liu, Y. ve Zhu, H. (2016). ... and the Cross-Section of Expected Returns. *Review of Financial Studies*.
- Jegadeesh, N. (1990). Evidence of Predictable Behavior of Security Returns. *Journal of Finance*.
- Kaminski, K. ve Lo, A. W. (2014). When do stop-loss rules stop losses? *Journal of Financial Markets*.
- Kamps, J. ve Kleinberg, B. (2018). To the moon: defining and detecting cryptocurrency pump-and-dumps. *Crime Science*.
- Lehmann, B. (1990). Fads, Martingales, and Market Efficiency. *Quarterly Journal of Economics*.
- Liu, Y. ve Tsyvinski, A. (2021). Risks and Returns of Cryptocurrency. *Review of Financial Studies*.
- Lo, A. W., Mamaysky, H. ve Wang, J. (2000). Foundations of Technical Analysis. *Journal of Finance*.
- Marshall, B. R., Young, M. R. ve Rose, L. C. (2006). Candlestick technical trading strategies: Can they create value for investors? *Journal of Banking & Finance*.
- Moskowitz, T., Ooi, Y. H. ve Pedersen, L. H. (2012). Time Series Momentum. *Journal of Financial Economics*.
- Osler, C. L. (2003). Currency Orders and Exchange Rate Dynamics: An Explanation for the Predictive Success of Technical Analysis. *Journal of Finance*.
- Sullivan, R., Timmermann, A. ve White, H. (1999). Data-Snooping, Technical Trading Rule Performance, and the Bootstrap. *Journal of Finance*.
- Wen, Z., Bouri, E., Xu, Y. ve Zhao, Y. (2022). Intraday return predictability in the cryptocurrency markets: Momentum, reversal, or both. *North American Journal of Economics and Finance*.
- Wilder, J. W. (1978). *New Concepts in Technical Trading Systems*.

(Künyeler bellekten yazıldı. Bu oturumda web ile doğrulanmadı; yayın ayrıntıları kontrol edilmeli.)
