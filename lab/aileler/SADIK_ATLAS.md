# Sadık ATLAS (V25), geç giriş freni (V26) ve deneysel aile

Dosyalar: `sadik_atlas.py` (modül), `test_sadik_atlas.py` (birim + ATLAS kaynağıyla birebir karşılaştırma),
`test_sadik_atlas_ozellik.py` (Hypothesis). Kaynak: `atlas/src/atlas.py` v95.4 (satır numaraları bu dosyaya ait).
Tarih: 2026-12-12. Bu belge entegrasyonu yapmaz; `strategies.py`, `run.py`, `DENEMELER.md` ana oturumda değişir.

## 1. API

```python
from lab.aileler.sadik_atlas import SadikAtlas, Ayarlar, BarDeposu, DENEYSEL, deneysel
st = SadikAtlas(gec_giris_freni=False)            # V25; True -> V26 (skor > 88 ise girme)
st = SadikAtlas(False, Ayarlar(...), depo=ortak)  # deneysel ayar + paylaşılan bar deposu
st.on_snapshot(ts_ms, {sym: alanlar})             # bar deposunu günceller (her görüntü)
st.entry(sym, s, ctx) -> bool                     # ctx["ts"] yeterli
st.exit(p, s, ctx) -> str | None                  # p: lab.broker.Position
st.on_exit(sym, ts, exit_price, pnl, reason=None, cost=50.0)   # pnl: broker'ın net USDT'si
st.state() -> dict ; st.load(dict)                # JSON'a doğrudan yazılır
st.last_reason(sym) -> dict                       # {"ts","karar","kapi","skor","esikler","bilesenler","rsi",...}
```

Çağrı sözleşmesi (run.py'deki sıra): her görüntüde `on_snapshot` → broker dolumları ve kapananlar için `on_exit`
→ açık pozisyonlar için `exit` → **her sembol** için `entry`. Pozisyonun açık olduğu, aynı ts'de `exit()` çağrılmış
olmasından anlaşılır (LWM güncellemesi açık pozisyonda durur, ATLAS 4637-4644).

Kovalamama nedeniyle `entry()` sinyal anında `False` döner (`kapi="KOVALAMA_TEYIDI"`), bir sonraki görüntüde
`max(ask, close) <= ref × 1,002` ise `True` döner; değilse `KOVALAMA` ile iptal. Sinyalden 60 sn'den eski teyit
iptal (`BAYAT_SINYAL`, run.py GAP_MS ile aynı).

Bellek: sembol başına ~50 KB JSON (4 TF × 150 bar). 93 sembolde ~5 MB/örnek. Birden çok varyant için **tek
`BarDeposu` paylaşılmalı** (`depo=`); paylaşılan depo `state()`'e girmez, sahibi ayrıca saklar. Aynı görüntüyle tekrar
güncelleme etkisizdir. Hız: 3 sembol × 4 varyant × 12 gün (60 sn adım) sentetik uçtan uca deneme 107 sn.

Gereken TV alanları: `close`, `bid`, `ask`. Hacim için isteğe bağlı `volume|5`, `volume|15` (mevcut), `volume|60`,
`volume|240`. Eksik hacim alanı → o TF'nin hacim bileşeni nötr (bkz. §3).

## 2. Isınma

Her TF'de en az 50 bar (açık bar dahil; ATLAS `min_bars_mode` "Standart (50/50/50)", 10075-10084). Gözlenen ilk bar
eksik olduğu için atılır. Belirleyici olan 4 sa: **49 kapanmış + 1 açık 4 sa bar ≈ 196-200 saat (~8,3 gün)**.
5 dk / 15 dk / 1 sa: 4,2 sa / 12,5 sa / 50 sa. Isınmadan giriş yok (`kapi="ISINMA"`); çıkışta yalnız iz süren stop
çalışır. Kısaltma seçeneği (ana oturumun kararı): laboratuvarın kendi kayıtlarını (`data/canli/snap_*.jsonl.gz`,
2026-12-11'den beri; boşluklu) sırayla `on_snapshot`'a vermek. Bu "kendi canlı kaydı"dır, geçmiş veriyle ayar değildir;
ama o kayıtlarda yalnız `close` ve `volume|15` var.

## 3. Sadakat dökümü

### Birebir (pandas'lı ATLAS kaynağıyla otomatik karşılaştırıldı)
Test, ATLAS fonksiyonlarını `atlas.py`'den AST ile çıkarıp pandas'la çalıştırır ve aynı barlarla karşılaştırır
(120 rastgele senaryoda skor ve eylem birebir; ENTER, EXIT, PANIC, RSI_BLOCK, RSI_OVERBOUGHT, DIV, MOM, VOL kapıları görüldü).

| Kalem | atlas.py |
|---|---|
| SMA-RSI (Cutler), Wilder RSI (deneysel seçenek) | `_rsi` 6682-6716 |
| EMA (adjust=False), `ema` min_periods'lı | 9829, 3239 |
| Bollinger 20/2 (örneklem std) | 9839-9845 |
| DMI/ADX — **9848'deki son tanım** (6726'yı ezer; −DM değiştirilmiş +DM ile karşılaştırılır) | 9848-9881 |
| ATR (OB için) | 6718-6721 |
| TF skor parçaları, MTF skor, 4 sa ADX'e göre ±2 eşik, PANIC/EXIT/ENTER/HOLD karar sırası | 9884-10011, 10199-10436 |
| RSI kapıları 15m [75,95], 1h ≥ 70, 4h ≥ 55; RSI_OVERBOUGHT / RSI_BLOCK | 10315, 10403-10430 |
| DIV (1 sa, 20/20 ortalama, güç ≥ 0,20) | 9237-9301, 10114-10126, 10326 |
| VOL_BLOCK (15 dk, ≥ 1,0× önceki 20 bar ort., kırmızı mum) | 9307-9386, 10340 |
| STM (15 dk, 7 bar, ≤ −%1; yuvarlama dahil) | 9392-9463, 10354 |
| CANDLE v2 (9 ayı formasyonu, tier ≤ 3, güç ≥ 0,5) | 9470-9683 |
| MOM_BLOCK (15m+1h RSI yönü, ≤ −0,5) | 9984-9985, 10274-10277, 10386 |
| MACD 1 sa rising (hist > 0 ve > önceki) | 10090-10112, 11052-11072 |
| Düşük ADX bloğu (5 dk, < 25), rejim BEAR vetosu (5 dk, >50 bar) | 11037-11050, 8221-8284, 14610-14625, 14786-14791 |
| SMC (OB, BOS 4/4, likidite süpürme, lookback 72, min güç 1) | 6803-7163, 14811-14831 |
| Smart Exit otomatik satanlar: RSI climax 97, danger 85 + 5 bar diverjans, BB_BLAST %5 & RSI>90, hacim kliması 5× | 7595-7783, 7490-7551, 15181-15188 |
| LWM durum makinesi (waiting_drop → tracking_lwm → ready_reentry; kaçış %2,5, düşüş %2,5, dönüş %1, skor ≥ 0,50, en fazla 20, min 5 güncelleme, en fazla 10 takip; skor yoksa 50) | 373-713, 722-733, 4621-4677 |
| LWM yalnız SL/TRAILING çıkışında başlar; takipte normal BUY engeli | 4120-4128, 11587-11602 |
| LWM yeniden giriş: 60 sn cooldown + "UI BUY sinyali" (fiilen tek etkili filtre) | 4679-5160 (4958-4969) |
| Cooldown 60 sn (BUY denemesinde ve skor/smart SELL sinyalinde damga; iz süren stopta yok) | 11616-11636, 15490-15502 |
| Kayıp cooldown'u 300/600/900 sn (eşik %0,5/%1) | 1158-1227, 2382-2384 |
| Kill switch: son 20 işlemde en uzun kayıp serisi ≥ 5 → 60 dk; bitişte 5 dk serbest pencere; coin ≥ 3 ardışık → 30 dk | 2517-2692, 2399-2484, 8052-8085 |
| İz süren stop %1 (HWM = giriş, sonra son fiyat) | 4442-4491 |

### Yaklaşık
- Barlar 10 sn'lik görüntülerin `close`'undan; TV `close`'u 15-30 sn bayat. Tepe/dipler kaçabilir; açılış = barda
  ilk görülen fiyat. Boşluklar doldurulmaz. Bar başına en fazla 150 bar tutulur (ATLAS 300; 5 dk'da 8000). EMA26 ve
  Wilder kalıntı ağırlığı 150 barda < 1e-4; SMC'nin BOS durumu daha kısa geçmişle hesaplanır.
- Hacim: TV `volume|tf` alanının bar içindeki son değeri; bar başında TV'nin önceki barın hacmini bayat göstermesi
  mümkün.
- Değerlendirme 60 sn'de bir, sembol bazında (ATLAS'ta tüm watchlist aynı döngüde).
- Kovalamama: ATLAS 4 kademe (%0,05→0,20, 5 sn arayla; 6160-6332). Burada tek kontrol, son kademe (%0,20), sinyalden
  sonraki ilk görüntüde. Dolum B2 broker'da (bir görüntü daha gecikme).
- İz süren stop kararı `min(bid, close)` ile (KITE bayat bid bulgusu); HWM yalnız `close`'tan.
- Kayıp ölçüsü (cooldown + kill switch) net USDT'den yüzde; ATLAS brüt fiyat değişimi.
- LWM yeniden girişinde maks. pozisyon kontrolü broker'da; broker reddederse ATLAS'taki "ready'e geri al" yapılmaz.
- Fused sinyaldeki RSI/DIV/STM tekrar kontrolleri (11074-11137) skor motorundakilerle aynı sonucu verdiği için tekrar edilmedi.

### Bilinçli düzeltmeler (ATLAS hatası)
- Satışta kayma engeli yok (önceki inceleme K5). Ücret broker'da %0,1 + %0,1.
- LWM yeniden girişinde kill switch ve kayıp cooldown'u da uygulanır (ATLAS'ta atlanıyor).
- ATLAS'ın fiilen hiç çalışmayan izleme-thread'i Smart Exit'i ve fail-open LWM filtreleri taşınmadı (zaten etkisiz).

### Hesaplanamayan / atlanan (nötr)
- Hacim alanı olmayan TF: `vol_ratio = 1,0` (vol_boost ≈ 0,533), VOL_BLOCK yok, hacimli mum teyidi yok, hacim
  kliması yok, PANIC etiketi yok (eylem yine EXIT). `last_reason()["hacim_notr"]` hangi TF'nin nötr olduğunu gösterir.
- Evren (günün en çok yükselen 7 paritesi, 240 dk). Laboratuvar evreni kullanılır → sonuç "ATLAS mantığı,
  laboratuvar evreni" diye raporlanmalı.
- Smart Exit'in otomatik satmayan LOW/MEDIUM dalları (supply zone, detaylı diverjans, warning bandı — kullanıcı
  ayarında warning 90 > danger 85 olduğu için boş). Otomatik satış kararına etkileri yok.
- FLAG_EXIT (kullanıcıda kapalı), trade_analytics, gölge işlemler.

### Koddan çıkan bulgular (doğrulandı)
1. **SMC Order Block'u hiç tetiklenmez**: fiyat OB içindeyse açık bar OB'ye dokunmuştur ve yaş ≤ 72 < 100 olduğundan
   "mitigated" sayılır. SMC fiilen yalnız BOS/süpürme.
2. **Coin kill switch fiilen kalıcıdır**: 30 dk dolunca seri değişmediği için hemen yeniden tetiklenir; o coinde
   normal giriş bir daha açılmaz (ATLAS'ta yalnız LWM bunu atlar; burada o da engelli).
3. LWM yeniden girişinden sonra takip `waiting_drop`'ta sürer; o pozisyon skor çıkışıyla kapansa bile takip normal
   girişi engellemeye devam eder.

## 4. Varyant kayıt taslakları (DENEMELER.md için)

> **2026-12-16 notu:** Kayda yalnız V25 girdi. "V26" numarası eşleştirilmiş rastgele kontrole (R0 + V25'in aynı çıkışı)
> verildi; aşağıdaki geç giriş freni ve §5 deneysel ayarlar numarasız, kapalı taslaktır (`lab/yeni_varyantlar.py`, `lab/ENTEGRASYON.md`).

**V25 — Sadık ATLAS** (2026-12-12). Giriş/çıkış: `SadikAtlas(gec_giris_freni=False)`, varsayılan `Ayarlar()`,
B2 broker, maks. 3 pozisyon, 50 USDT. ATLAS v95.4 Score Engine karar yolu sahibin config'iyle (enter 80 / exit 75 /
panic 50; RSI 15m 75-95, 1h ≥ 70, 4h ≥ 55; ağırlıklar 0,30/0,40/0,30; SMA-RSI; açık mum; 5 dk grafik TF; DIV/VOL/STM/
CANDLE/MOM; düşük ADX + rejim; MACD rising; SMC; kovalamama %0,2; %1 iz süren stop; skor ≤ 75 / panik ≤ 50 çıkışı;
Smart Exit 97/85/90/%5/5×; LWM 2,5/1,0/0,50/20/2,5; cooldown 60 sn + 300/600/900 sn; kill switch 5 → 60 dk, coin
3 → 30 dk). Isınma 50 bar/TF (~8,3 gün). Gerekçe: G0'ın sadakat açıkları (atlas_bilgi_birikimi.md §4: skor kapısı,
LWM, skor çıkışı yok). Karşılaştırma: V13 (G0+E0, B2).

**V26 — Geç giriş freni** (2026-12-12). V25 + "SKOR > 88 ise girme" (ATLAS v40.2 TODO Seçenek B, satır 214-215;
değer yazarın). Fren LWM yeniden girişine de uygulanır. Gerekçe: yazarın kendi "yüksek skor = geç kalmış" şüphesi.
Karşılaştırma: V25 ile eş.

## 5. Deneysel varyant önerileri (sahibin 2026-12-12 yönlendirmesi: "oranlara bağlı olmak zorunda değil")

Hepsi `DENEYSEL[...]` içinde hazır (`deneysel(ad)`); kayda alınacaklara ana oturum karar verir, kayıttan sonra
değiştirilmez. Değerler yuvarlak ya da teorik; geçmiş veriye bakılmadı. Her biri V25'le eş karşılaştırılır.

| Ad | Ayarlar | Gerekçe | Soru |
|---|---|---|---|
| **XA erken giriş** | giriş 65, çıkış 60, RSI kapıları kapalı | ATLAS skor ≥ 80 + RSI ≥ 75 "olgun trend" seçiyor (bilgi birikimi §2.2: tipik patlama 73'te kalıyor). 65 = 50 (nötr) ile 80 arasının ortası; 60 = ATLAS'ın kendi `hold_floor`'u; 5 puanlık histerezis ATLAS'takiyle aynı. Diğer bloklar aynen | Trendin başında girmek, zirve girişinden (G0/V13) iyi mi? |
| **XB yalnız skor** | RSI kapıları kapalı, 80/75 aynı | RSI skorun MOM ve RISK parçalarında zaten var; kapılar aynı bilgiyi ikinci kez sayıyor ve 15m ≥ 75 en geç anı seçiyor | RSI kapılarının marjinal değeri (V25 ile tek fark) |
| **XC skor + zaman** | iz süren stop yok, zaman stopu 240 dk | %1 sabit stop küçük coinlerde 15 dk gürültüsünün altında (Kaminski ve Lo, 2014: stop ancak momentum varken değer katar). Çıkışı sinyalin kendisi (skor ≤ 75, panik, Smart Exit) ve bir 4 sa bar (en yavaş TF'nin bir barı) sınırı yönetir | Gürültü stopu yerine sinyal bozulması + zaman |
| **XD LWM fırsatı** | XA + `lwm_ui_sinyal=False` | ATLAS v75 "optimum" ayarındaki "LWM filtreler kapalı" (satır 75): stop sonrası %2,5 düşüş + dipten %1 dönüş + skor ≥ 50 yeterli. Kısa vadeli geri dönüş literatürü (Lehmann, 1990; Jegadeesh, 1990). XA tabanı daha çok stop, dolayısıyla daha çok LWM fırsatı üretir | Stop sonrası dönüş alımı ücret sonrası pozitif mi? (XA ile eş) |
| **XE oynaklık ölçekli** (yeni yöntem) | RSI kapıları kapalı; giriş ek şartı `mom_z ≥ 2`; iz süren yerine 3×ATR14(15m) Chandelier stop | Ayrıntı §6.1-6.2. 2 = yaklaşık %97,7 tek yönlü normal eşik; 3×ATR Chandelier'in klasik değeri (LeBeau) | Oynaklığa normalize giriş ve stop, sabit eşiklerden iyi mi? |
| **XF Wilder RSI** (ölçüm) | `rsi_yontemi="wilder"` | ATLAS SMA-RSI'yı Paribu uyumu için seçmiş; TV ve literatür Wilder. Tek fark RSI yöntemi | Eşik 75'te yöntem farkı sonucu değiştiriyor mu? |

Uyarılar: Her ek varyant deneme sayısını artırır (Deflated Sharpe düzeltmesi). XA/XD aynı tabanı paylaştığı için
birbirine bağımlıdır. XC'de felaket stopu yoktur; panik çıkışı ve 60 sn'lik skor kontrolü tek korumadır — bilinçli
seçim, risk raporda izlenmeli.

## 6. ATLAS yöntem eleştirisi ve yeni yöntemler

Ölçüt: kanıt (hakemli literatür), teori (neden çalışmalı), bu laboratuvarda ölçülebilirlik. Künyeler bellekten
yazıldı, bu oturumda web ile doğrulanmadı (bilgi birikimi belgesindeki kaynakçayla aynı).

| Mekanizma | Hüküm | Neden | Önerilen yeni yöntem | Durum |
|---|---|---|---|---|
| Skor motoru (TREND/MOM/BB/VOL/REG−RISK) | **Zayıf-orta** | Parçalar büyük ölçüde aynı bilgi (fiyatın yakın ortalamaya uzaklığı); ağırlıklar belgesiz ve elle; `clamp` doygunluğu nedeniyle ≥ 80 yalnız olgun trendde. Uyum ≠ bağımsız teyit (Sullivan, Timmermann, White 1999 veri madenciliği uyarısı) | Tek, yorumlanabilir istatistik: oynaklığa normalize zaman serisi momentumu `z = ln(P_t/P_{t-12}) / (σ·√12)` (Moskowitz, Ooi, Pedersen 2012; kripto için Liu ve Tsyvinski 2021) | `mom_z`, XE'de; testli |
| RSI kapıları 15m ≥ 75 / 1h ≥ 70 | **Zayıf** | "Aşırı alımda al": RSI > 70 için hem devam hem dönüş bulguları var (Chong ve Ng 2008); en geç anı seçiyor; açık mumda repaint; SMA-RSI ile TV RSI'sı farklı anlarda tetikler | Kapıları kaldır (XB) ya da z-momentum (XE); yöntem farkını ölç (XF) | XB, XE, XF |
| 4 sa ADX'e göre ±2 eşik | Etkisiz | 1-2 puan, açık mum gürültüsünün altında | Değişiklik önerilmiyor | – |
| %1 sabit iz süren stop | **Zayıf** | Oynaklıktan bağımsız; küçük coinlerde 15 dk gürültüsü > %1; stop değeri getiri otokorelasyonuna bağlı (Kaminski ve Lo 2014) | Oynaklığa ölçekli Chandelier stop: HWM − 3×ATR14 (Wilder 1978 ATR; LeBeau). Alternatif: stop yok, sinyal bozulması + zaman sınırı (XC) | `atr_stop_kat`, XE; XC |
| Skor ≤ 75 çıkışı (5 puan histerezis) | Orta | Fikir doğru (çıkış = giriş gerekçesinin bozulması) ama dar histerezis + açık mum → giriş-çıkış dalgalanması | Aynı kural, daha geniş bant (XA: 65/60 aynı 5 puan, ama skorun doymamış bölgesinde) | XA |
| LWM normal giriş engeli | **Sağlam (davranışsal koruma)** | Stop yiyen coine aynı yükselişte tekrar zirveden girmeyi engelliyor; laboratuvarda G0'ın XLM üçlü kaybının karşılığı | Korunur | V25 |
| LWM yeniden giriş (%2,5 düşüş + %1 dönüş) | Zayıf-orta | Eşikler elle; ATLAS'ta filtreler fail-open; takip yeniden girişten sonra da sürüyor. Kısa vadeli geri dönüş teorik dayanak olabilir (Lehmann 1990) ama ücret sonrası küçük | Bağımsız "dönüş alımı" olarak test (XD) | XD |
| Smart Exit (RSI 97/85, BB %5, hacim 5×) | Zayıf | Aşırı tepki teorisi (De Bondt ve Thaler 1985) genel dayanak; eşikler elle ve çok uç, SMA-RSI ile 97 nadir | Varyant değil; tetiklenme kaydı (`last_reason`) üzerinden ölçülür | V25'te ölçüm |
| SMC (OB/BOS/süpürme) | **Zayıf** | Hakemli kanıt yok (en yakını Osler 2003, emir kümelenmesi); OB kodda hiç tetiklenmiyor (§3 bulgu 1); yükselişte son BOS hep boğa → büyük ölçüde gereksiz | Kaldırılması önerilir; önce V25'te `SMC_BLOCK` kaç sinyali kesiyor ölçülsün | Ölçüm |
| Mum formasyonları (CANDLE v2) | **Zayıf** | ABD hisselerinde değer yaratmadığı raporlandı (Marshall, Young, Rose 2006); etkisi küçük (Lo, Mamaysky, Wang 2000); açık 1 sa mumda repaint | Kaldırılması ya da yalnız kapanmış mumla kullanılması | Ölçüm (`CANDLE_v2_BLOCK` sayısı) |
| DIV (ortalama farkı diverjansı) | Zayıf | 40 saatlik pencere 15 dk kararı için yavaş; klasik diverjans değil | Ölçüm | – |
| VOL_BLOCK (1,0×) | Zayıf | Her ortalama üstü kırmızı mum blok; açık barda hacim saniyeye bağlı; yüksek hacim daha çok pozitif getiriyle ilişkili (Gervais, Kaniel, Mingelgrin 2001) | Ölçüm; hacim alanı eklenince anlamlı | – |
| STM | Etkisiz | RSI15m ≥ 75 iken 105 dk'da −%1 neredeyse imkânsız | – | – |
| MACD rising | Zayıf | Momentumun tekrarı; tek coin backtestinden "+%8 WR" | Ölçüm | – |
| Kovalamama | **Sağlam** | Dikey mumda tepeden dolumu ve maliyet sıçramasını önler; maliyet bilinçli | Korunur | V25 |
| Kayıp cooldown'u | Orta | Oynaklık kümelenmesi (Engle 1982) dayanak olabilir; ölçeklemenin kanıtı yok | Korunur | V25 |
| Kill switch | Orta (risk kontrolü) | Getiri artırmaz, düşüşü sınırlar (Grossman ve Zhou 1993); coin düzeyi fiilen kalıcı (§3 bulgu 2) | Korunur; kalıcılık raporda belirtilir | V25 |
| Eşiklerin kaynağı (tek coin, 180 gün, ücretsiz, kapanmış bar backtesti) | **Zayıf yöntem** | Örneklem içi, çoklu deneme düzeltmesi yok (Bailey ve López de Prado 2014; Harvey, Liu, Zhu 2016); canlıda açık mum | Önceden kayıtlı, ücretli, ileriye dönük canlı test + Deflated Sharpe (laboratuvarın kendi yöntemi) | Laboratuvar |

### 6.1 Yeni yöntem: oynaklığa normalize momentum kapısı (`mom_z`, `Ayarlar.mom_z_min`)
1 sa kapanışlarından son 12 saatlik log getiri, son 48 saatlik log getirilerin örneklem std'si × √12'ye bölünür.
Teori: momentum sinyali oynaklıkla ölçeklenmezse yüksek oynaklıklı coinler sinyale hâkim olur; z-skoru coinler
arası karşılaştırılabilir ve "trend" ile "gürültü"yü ayırır. Eşik 2,0 (≈ %2,3 tek yönlü olasılık; ayarlanmadı).
12/48 saat: günün yarısı / iki gün; ATLAS'ın 1 sa DIV penceresiyle (2×20) aynı mertebe. Isınma 49 × 1 sa bar
(4 sa ısınmasının içinde kalır).

### 6.2 Yeni yöntem: Chandelier iz süren stop (`Ayarlar.atr_stop_kat`)
Stop = girişten beri en yüksek kapanış − k × ATR14 (15 dk, Wilder). k = 3 klasik değer. Teori: stop mesafesi coinin
kendi gürültüsüne ölçeklenir; sakin coinde dar, oynak coinde geniş. Karar fiyatı yine `min(bid, close)`. Çıkış etiketi
`ATR_IZ_SUREN`; LWM takibini başlatır (iz süren stop sayılır).

### 6.3 Ölçüm önerisi (varyant değil)
`last_reason()` her değerlendirmede hangi kapının kestiğini (`kapi`) ve skor bileşenlerini verir. Ana oturum bunu
`signals.jsonl`'a yazarsa SMC, CANDLE, DIV, MACD, VOL bloklarının kaç sinyali kestiği ve kesilen sinyallerin
sonraki getirisi ATLAS'ın "gölge işlem" fikriyle ücretli biçimde ölçülebilir. Bu kayıt karar değiştirmek için
kullanılırsa her değişiklik yeni varyanttır.

## 7. Test

`cd /home/claude/atlas-spot-research && python3 -m pytest -q lab/aileler/test_sadik_atlas.py lab/aileler/test_sadik_atlas_ozellik.py`
→ 36 test (stdlib ortamında ATLAS karşılaştırma testleri ve özellik testleri atlanır). `ruff check lab/aileler` temiz.
Karşılaştırma testleri `ATLAS_PY` ortam değişkeniyle başka bir `atlas.py` yolu alabilir.
