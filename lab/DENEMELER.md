# Deneme kaydı

Kural: bir varyant buraya yazıldıktan sonra parametresi değişmez; değişiklik = yeni varyant.
Sonuçlar toplam deneme sayısına göre düzeltilir (Deflated Sharpe). **Toplam deneme: 26** (R0 kontrolleri dahil; 2026-12-16'da V25, V26 eklendi).

Ortak koşullar (hepsi için): 50 USDT/işlem, en fazla 3 açık pozisyon, aynı paritede çıkıştan sonra 15 dk bekleme,
emir bir sonraki TradingView görüntüsünün ask/bid fiyatından dolar (~10 sn gecikme), komisyon her yönde %0,1.
Evren: TradingView piyasa değeri top-100 içinde Binance spot USDT paritesi olanlar; sarılmış/sabit/tokenize hisse
varlıkları hariç (WBETH, WBTC, RWUSD, BNSOL, NVDAB, SPCXB, U). Canlı başlangıç: 2026-12-11.

| Varyant | Giriş | Çıkış | Veto F1 | Gerekçe |
|---|---|---|---|---|
| V01 | G0 ATLAS kapıları (TV yaklaşığı) | E0 %1 iz süren | yok | ATLAS'ın bugünkü mantığının referansı |
| V02 | G0 | E2 hızlı (-%2,5 felaket, 30 dk'da +20 bp yoksa çık, 24 s) | yok | "Hızlı karar, kaybı küçült" isteği; sadece çıkış farkı |
| V03 | G0 | E4 sıkılaşan iz + başabaş | yok | E2 + kârı koruma |
| V04 | G0 | E4 | var | Vetoların katkısını V03'e göre ölçmek |
| V05 | G1 erken momentum | E4 | var | ATLAS kapıları geç kalıyor mu? (RSI 75-85 aşırı ısınmış bölge) |
| V06 | G2 BB kırılımı + ADX | E4 | var | Kırılım tipi giriş |
| V07 | G1 | E0 | yok | Erken giriş + ATLAS çıkışı |
| V08 | R0 rastgele | E4 | var | Kontrol: çıkış+veto tek başına ne yapıyor |
| V09 | R0 rastgele | E0 | yok | Kontrol: maliyet tabanı (sıfır sinyal) |
| V10 | G0 | E5 (E4 + BTC şoku çıkışı) | var | BTC küçük altcoinlere ~1 dk önde gidiyor bulgusu |
| V11 | G1 | E5 | var | 〃 |
| V12 | G2 | E5 | var | 〃 |

Veto F1: spread > 5 bp, BTC 5 dk değişim < -%0,3, UTC 00-06 (Asya gecesi, likidite ~%30 düşük).

Değerlendirme (önceden ilan edildi, sonradan değişmez): bir varyant "umut verici" sayılmak için
(1) en az 30 kapanmış işlem, (2) maliyet sonrası ortalama > 0 bp ve rastgele kontrolden (V08/V09) iyi,
(3) 12 denemeye göre düzeltilmiş Sharpe olasılığı > 0,95. Bunlar sağlanmadan gerçek parayla ilgili hiçbir karar yok.

## 2026-12-11 06:55 UTC — B2 dolum modeli seti (V13-V18)

Gerekçe: TradingView bid/ask 10 sn'lik görüntülerin yalnızca %7,1'inde değişiyor (ortalama ~2 dk bayat).
B1 ("bir sonraki görüntü") bu yüzden bayat fiyattan dolum yapabiliyor. B2: karar anındaki kotasyon yenilenmeden
dolum yok (en fazla 180 sn beklenir); alışta max(ask, son fiyat), satışta min(bid, son fiyat) — her zaman temkinli taraf.
V01-V12 değişmeden sürüyor; B1 ile B2 arasındaki fark, dolum modelinin sonuca etkisini ölçer.

| Varyant | Kural kopyası | Dolum |
|---|---|---|
| V13 | V01 (G0, E0, veto yok) | B2 |
| V14 | V04 (G0, E4, veto) | B2 |
| V15 | V05 (G1, E4, veto) | B2 |
| V16 | V11 (G1, E5, veto) | B2 |
| V17 | V09 (R0, E0, veto yok) | B2 |
| V18 | V08 (R0, E4, veto) | B2 |

## 2026-12-11 07:40 UTC — zirve kovalamayan girişler (V19-V22, B2 dolum)

Gerekçe: İlk 33 canlı işlemin hepsi zararda; G0/G1 momentum girişleri yerel zirvelerde doluyor (XLM'de üç kez).
Literatürde kısa vadede kripto için hem momentum devamı hem de kısa vadeli geri dönüş (reversal) bulguları var;
bu set, momentumu kovalamak yerine geri çekilmede ve aşırı satımda girişi ileriye doğru test eder.
Parametreler yuvarlak/standart değerler; bugünkü veriye göre ayarlanmadı.

| Varyant | Giriş | Çıkış | Veto F1 |
|---|---|---|---|
| V19 | G3 geri çekilme: 1h EMA9>EMA21, fiyat 1h EMA21 üstü, 15m RSI 35-48, 5 dk değişim > 0 | E4 | var |
| V20 | G3 | E5 | var |
| V21 | G4 ortalamaya dönüş: fiyat 15m alt BB altında, 15m RSI < 30, 4h RSI ≥ 40 | E6: orta bantta kâr al, -%2,5 stop, 2 saat | var |
| V22 | G4 | E6 | yok |

## 2026-12-11 08:35 UTC — V23 (tasarım hatası düzeltmesi, yeni varyant)

V19/V20, G3 geri çekilme girişini E4/E5 ile eşliyordu. E4'ün "15m EMA9 < EMA21 ise çık" kuralı geri çekilmede
girişte zaten doğru olduğundan pozisyonlar ~2 dk içinde, sinyal değeri ölçülemeden kapanıyor (LTC: %-0,14).
V19/V20 kayıtlı oldukları için değişmeden sürüyor. V23 = G3 + E7 (E4'ün aynısı, 15m EMA çıkışı hariç), veto var, B2 dolum.
Bu bir parametre ayarı değil, mantıksal çelişkinin giderilmesi; yine de deneme sayısına eklendi.

## 2026-12-11 09:15 UTC — V24 (veri kalitesi: taze fiyatla çıkış)

KITE 09:01-09:03 UTC arasında %-2,6 düştü; TradingView bid'i bu sırada bayat kaldı. E5 kararını bid'e baktığı için
çöküşü görmedi, çıkış %-3,57'den oldu. V24 = G1 + E8 (E5'in aynısı, ama karar min(bid, son fiyat) ile), veto var, B2 dolum.
Not: G1 seçimi, en sık tetiklenen giriş olduğu için (yeterli örnek). Seçim etkisi olabilir; değerlendirmede V16 ile eş karşılaştırılacak.

## 2026-12-12 09:00 — Kabul ölçütü (sahip: "Seçtiğimiz yöntemin bir dayanağı olmalı ve birden fazla kez yüksek kâr getirmeli")

Bu tarihten itibaren hiçbir varyant/popülasyon üyesi aşağıdakilerin HEPSİ sağlanmadan "kazanan" sayılmaz ve gerçek parayla ilgili bir öneriye konu olmaz:
1. **Dayanak:** Kuralın, sonuçlardan önce yazılmış bir teorik ya da ampirik gerekçesi olmalı (literatür, piyasa mekanizması, ATLAS bilgi birikimi). Yalnızca "popülasyonda en iyi çıktı" dayanak değildir.
2. **Tekrar:** En az 3 ayrı, örtüşmeyen canlı dönemde (her biri ≥ 3 gün ve ≥ 30 kapanmış işlem) maliyet sonrası pozitif; dönemlerden en az biri adayın seçilmesinden SONRA (ileriye dönük doğrulama).
3. **İstatistik:** Toplam deneme sayısına göre düzeltilmiş Deflated Sharpe olasılığı > 0,95; aynı dönemde rastgele-giriş kontrol popülasyonunun en iyi %5'ini geçmeli.
4. **Rejim:** En az bir yükselen ve bir düşen/yatay piyasa döneminde zarar etmemeli (BTC yönüyle sınıflandırılır).
5. **Uygulanabilirlik:** Sonuç temkinli dolum (B2/B3) ile elde edilmeli; tek bir paritenin/tek bir olayın kârın yarısından fazlasını oluşturmaması.

## 2026-12-12 09:01 — Bilgi ve deney dengesi (sahip ilkesi)
"Tamamen bilgiye dayalı adım atma; deneysel çalış; bilgi yanlış olabilir; fikir için bilgi sahibi ol."
- Literatür ve ATLAS birikimi FİKİR kaynağıdır, karar değil. Kararı ileriye dönük canlı sonuç verir.
- Her deney turunda varyantların bir kısmı bilerek kanıtı zayıf/tartışmalı ya da literatürle ÇELİŞEN fikirlerden seçilir (ör. "stop zararlıdır" bulgusunun tersini, "gece vetosu"nun tersini sınamak).
- Kabul ölçütündeki "dayanak" şartı, mekanizma düzeyinde mantıklı bir gerekçe ile de sağlanır; hakemli kanıt şart değildir. Tekrar ve istatistik şartları değişmez.

## 2026-12-16 — Altyapı (varyant değil) ve Sadık ATLAS + eşleştirilmiş rastgele kontrol (V25, V26)

**Altyapı (hiçbir V01-V24 kararını değiştirmez; `lab/test_regresyon.py` eski run.py döngüsünün kopyasıyla birebir
aynı işlem/sinyal/defter durumu üretildiğini sentetik ve kayıtlı canlı görüntülerde doğrular):**
`FIELDS`'e `open|1, high|1, low|1, close|1, volume|1` eklendi (ad ile eşlenir); 1 dk mumlar `mum1m_*.jsonl.gz`'ye, mum
defteri ve gösterge motoru gölge modda (`golge.jsonl`, karar vermez); `ctx["symbol"]`; varyant başına istisna yakalama;
heartbeat'te döngü süresi. B3 dokunuş broker'ı ve öğrenen/hipotez varyantları kodda numarasız TASLAK olarak hazır ve
KAPALI (kırmızı takım 2026-12-15 §2: önce çalışma süresi ve veri; yeni aile eklenmez). Açılırlarsa önce buraya yazılır.

**Ortak koşullar (V25, V26):** 50 USDT/işlem, en fazla 3 açık pozisyon, aynı paritede çıkıştan sonra 15 dk bekleme
(broker), komisyon her yönde %0,1, **B2 dolum**, F1 vetosu **yok** (ATLAS'ta yok), **İ4 tazelik vetosu var** (son 120 sn'de
close değişmemişse ya da bid/ask 180 sn'den eskiyse giriş yok; ilk görüntüde değişim bilinmediği için veto).
Laboratuvar evreni (top-100, aynı hariç tutulanlar) — sonuç "ATLAS mantığı, laboratuvar evreni" diye raporlanır.

| Varyant | Giriş | Çıkış ve tutma | Gerekçe / dayanak | Karşılaştırma |
|---|---|---|---|---|
| V25 | Sadık ATLAS (`lab/aileler/sadik_atlas.py`, `SadikAtlas(False, Ayarlar())`): ATLAS v95.4 Score Engine MTF skoru ≥ 80 (4 sa ADX'e göre ±2), RSI 15m 75-95 / 1h ≥ 70 / 4h ≥ 55 (SMA-RSI), DIV/VOL/STM/CANDLE/MOM blokları, düşük ADX (5 dk < 25), MACD 1 sa yükselen, rejim BEAR vetosu, SMC; kovalamama %0,2 (sinyalden sonraki görüntüde teyit); cooldown 60 sn + kayıp cooldown 300/600/900 sn (%0,5/%1); kill switch 5 kayıp → 60 dk, coin 3 → 30 dk; LWM (2,5/1,0/0,50/20/2,5, UI sinyali şart). Isınma her TF'de 50 bar (4 sa ≈ 8,3 gün) | Aynı modül: %1 iz süren stop (`min(bid, close)` ile, HWM close'tan), skor ≤ 75 çıkışı, panik ≤ 50, Smart Exit (RSI 97 / 85+diverjans / BB %5 & RSI>90 / hacim 5×); zaman sınırı yok. Değerlendirme 60 sn | G0 yaklaşığının sadakat açıkları (atlas_bilgi_birikimi.md §4); ATLAS'ı tek başına ve uzun ufukta, ücretli ve ileriye dönük değerlendirmek (kırmızı takım E4 düzeltmesi). Bütün değerler ATLAS/sahibin config'i (SADIK_ATLAS.md §3-4); geçmiş veriye bakılmadı | V26 (eşleştirilmiş kontrol); bilgi için V13 |
| V26 | **R0 rastgele** (%0,05 olasılık/görüntü/parite, V08 ile aynı oran, kendi rastgele üreticisi) **ve** parite Sadık ATLAS ısınmasını tamamlamış (`isindi`) | **V25 ile aynı**: ayrı bir `SadikAtlas(False, Ayarlar())` örneğinin `exit()`'i (aynı bar deposu, aynı ayarlar, aynı %1 iz/skor/panik/Smart Exit, aynı 60 sn değerlendirme); aynı B2 dolum, aynı İ4, aynı (yok) F1 | Kırmızı takım E3: V08 bir maliyet ölçeridir (E4'ün EMA çıkışı rastgele girişlerin yarısını 12 sn'de kapatıyor). Doğru kontrol aynı çıkış yığını, aynı veto, aynı tutma mantığına sahip, yalnız girişi rastgele olandır. Isınma şartı, kontrolün pozisyonlarının V25'inkilerle aynı çıkış rejimini (skor çıkışı açık) görmesi içindir; parametre değildir | V25 ile eş: işlem başı ortalama, tutma süresine göre normalize getiri, çıkış nedeni dağılımı |

Değerlendirme (önceden ilan): 2026-12-12 kabul ölçütü aynen; V25 yalnız V26'dan (aynı dönem, eş) ayrışırsa "bilgi taşıyor"
sayılır. V26'nın işlem hızı V25'ten farklı olacaktır; karşılaştırma işlem başı ve tutma-saati başı yapılır. Isınma
laboratuvarın kendi canlı görüntü kayıtlarıyla (`snap_*.jsonl.gz`, yalnız bar kurulur, karar verilmez; GUNLUK 12-12 09:20
KARARI) ilk başlatmada yapılır; kayıtlarda yalnız `close` ve `volume|15` var, boşluklar doldurulmaz.

## 2026-12-16 18:45 UTC — basit kurallar ailesi (KARARLAR 2026-12-16 madde 3; günde bir karar, gün-hafta tutma)
Gerekçe: Kısa vadeli 24 varyant rastgele girişten kötü. Maliyet ~%0,27, ölçülen kısa vadeli etkiler %0,01-0,10. Konsey: günde bir karar,
3-14 gün tutma. Parametreler konsey tablosundan, yuvarlak; hiçbir veriye bakılarak seçilmedi. Ortak: 50 USDT dilim, B2 dolum, komisyon %0,1/taraf,
karar 00:10 UTC'den sonraki ilk görüntüde, gün içi stop yok, veri yoksa giriş yok, kaçan karar günü olan işlemler kanıt dışı.
Alanlar: `Perf.1M` (30 g getiri vekili), `ATR` (günlük). Kod: lab/basit/basit.py.

| Varyant | Kural | Kontrol / kıyas |
|---|---|---|
| V27 KT1 | 30 g getirisi > 0 olanlardan ilk 5; BTC 30 g ≤ 0 ise yeni giriş yok; ≥ 7 g tut; sonra aday + ilk 10 ise kal; -%20 felaket; 250 USDT | KT1-R, ALTUT-SEPET (gölge), nakit |
| V28 KT1-R | Her gün KT1'in pozisyon sayısı kadar rastgele parite; aynı 7 g ve felaket; fazlalık 7 günü dolmuşlardan rastgele çıkar | kontrol |
| V29 KT1b | KT1, evren yalnız BTC/ETH; 100 USDT | KT1 ile eşli fark, ALTUT-BTCETH |
| V30 KT5 | Günde 4 rastgele an ve parite; 1 sa / 4 sa / 24 sa / 7 g sabit çıkış; stop yok (ölçüm, tek deneme sayılır) | kendi içinde eşli |
| V31 E1 (deneysel, ters) | KT1'in tersi: 30 g getirisi < 0 olanlardan en kötü 5; kapı yok | E1-R |
| V32 E1-R | KT1-R mekanizması, E1'in pozisyon sayısıyla | kontrol |
| V33 E2 (deneysel) | BTC, ETH: 50 × min(1, %3 / (ATR/fiyat)) USDT; haftalık ayar; 5 USDT altı emir yok | E2-K |
| V34 E2-K | Aynı takvimde E2'nin o güne kadarki ortalama ağırlığıyla sabit ağırlık | kontrol |

Önceden ilan edilen değerlendirme: (1) KT1 − KT1-R haftalık eşli fark ve %90 GA. %90 GA tümüyle < 0 ise "trend bu evrende yok".
(2) KT1 en büyük düşüşü ≤ ALTUT-SEPET'inkinin yarısı. (3) Rastgele popülasyona göre yüzdelik ≥ 0,95 (M = 1.000, günlük kapanışlar,
7 günlük blok bootstrap GA). (4) Kabul ölçütü (3 dönem, DSR > 0,95). KT1b için KT1 − KT1b farkı. KT5 için her ufukta
|brüt hareket| medyanının %0,27'ye oranı ve net ortalama. E2 için E2 − E2-K günlük getiri farkı ve en büyük düşüş.
Deneme sayısı +8 (ALTUT gölgeleri seçime konu olmadığından sayılmaz).

Rastgele tohum: 20261216 (lab/run.py BASIT_TOHUM). Defterler V01–V26'dan ayrı (basit_trades.jsonl, basit_kt5.jsonl, basit_gunluk.jsonl). Toplam kayıtlı deneme: 34.

## 2026-12-29 20:55 UTC — P1 paralel kesitsel ölçüm (sahip isteği: "paralel çalışan bir yapı")
**Teorik gerekçe.** Tek varyantta net %0,5'lik avantajı (işlem başı oynaklık ~%4) görmek ~396 bağımsız işlem ister. Aynı gün 93 parite birden
sıralanınca günlük IC'nin sapması ~0,15; IC 0,05'i görmek ~56 gün, 0,10'u görmek ~14 gün. Paralellik parite sayısında işe yarar; VARYANT sayısında
yaramaz (aynı piyasayı paylaşırlar, gereken |t| 34 denemede 3,0'dan 10^9 denemede 6,5'e çıkar).
**Kod:** lab/paralel.py. 4 saatte bir ayrı görüntü (kesit.jsonl); emir ve pozisyon yok. Sınama yalnız günlük 00:10 UTC dilimleriyle.
**Önceden ilan edilen sinyaller (yüksek puan = al):** mom_7g (Perf.W), mom_1a (Perf.1M), mom_3a (Perf.3M), ters_1g (-change), trend_20g ve
trend_50g (close/SMA-1), dusuk_oynaklik (-ATR/close), hacim_artisi (hacim/10g ort.), likidite (10g ort. hacim x fiyat), rsi_ters (-RSI),
bilesik (mom_1a, trend_50g, dusuk_oynaklik sıralarının ortalaması). Ufuklar: 1, 3, 7 gün. Sepet: en yüksek puanlı 10 parite, B2 dolum, %0,1/taraf.
**Karar kuralı:** 33 sınama; |t| (Newey-West) >= 3,2 VE sepetin evrene net farkı > 0 VE rastgele yüzdelik >= 0,99 -> gerçek varyant adayı (KT biçiminde
yeni deneme, canlıda yeniden kanıtlanır). İlk bakış 28 günlük kesitte; ara bakışlar karar değil, yalnız veri kalitesi kontrolüdür.
Yön tersine dönerse (|t| büyük ama negatif) yeni kayıt gerekir. Toplam sınama: 34 + 33 = 67.
**Keşif (bir kerelik, 11-29 Aralık kayıtları, 23 örtüşmeyen 1 saatlik pencere):** 11 sinyalin hiçbiri rastgeleden ayrılmadı (en büyük |t| 2,1; en iyi
sepet farkı +%0,09, gidiş-dönüş maliyeti ~%0,28). P1 ufukları bu bakıştan önce, KARARLAR 2026-12-16'daki gün-hafta kararından alındı.

## 2026-12-29 21:00 UTC — M1 milisaniye ölçümü (sahip isteği ve izni; ölçüm, varyant değil)
**Teorik beklenti (önceden yazıldı):** 100 ms'de tipik BTC hareketi ~0,3 bp, gidiş-dönüş maliyet >= 20 bp. Beklenen sonuç: yön hep bilinse bile (kahin)
1 sn altında maliyet neredeyse hiç aşılmaz; defter dengesi gibi sinyaller gerçek ama maliyetin çok altında; 250 ms gecikme bunların çoğunu yer.
**Ölçüm:** lab/ms_deney.py, sunucuda saatte 10 dk, 5 büyük parite, bookTicker + aggTrade (anahtarsız). Sinyaller: defter dengesi |0,8|, 1 sn işlem akışı
|0,8|, BTC 1 sn > 2 bp öncülüğü, rastgele. Ufuk: 0,1 / 1 / 10 / 60 sn. Gecikme: 0 / 10 / 100 / 250 / 1000 ms.
**Karar kuralı (7 gün sonra):** Bir ufukta kahin için maliyeti aşan oran < %5 ise o ufuk kalıcı olarak kapanır. Bir sinyalin 250 ms gecikmeli brüt kazancı
20 bp + spread'i aşarsa (günler arası t >= 3) ayrı varyant olarak kaydedilir. Aşmazsa milisaniye konusu kapanır.

## 2026-12-30 01:55 UTC — M1 sürüm 2 (ölçüm hatası düzeltmesi)
Sürüm 1 fiyatı da 100 ms'de bir örnekliyordu; 100 ms ufku ve 10/100 ms gecikme sonuçları bu yüzden yapay olarak sıfırdı ve GEÇERSİZ sayılır.
1 sn ve üstü ufuklar etkilenmedi. Sürüm 2 her fiyat değişimini saklar ("surum": 2). Karar kuralı aynı; 7 gün sürüm 2'den başlar.
Sürüm 1'in geçerli kısmı (5 x 10 dk): defter dengesi brüt 1 sn'de %0,004, 10 sn'de %0,011, 60 sn'de %0,012; maliyet en az %0,20.
Yön hep bilinse bile 60 sn'de 225 pencerenin hiçbiri maliyeti aşmadı.

## 2026-12-30 06:35 UTC — V35 KT1-A kapısız eş, V36 KT1-A-R (PLAN K9)
**CANLI: 2026-12-30, sahip onayıyla; ilk karar 31 Aralık 00:10 UTC. Toplam sınama 67 → 69.** Aşağıdaki metin canlıdan önce yazıldı ve değişmedi.
Durum: **ÖNERİ.** Canlıya ana sohbet alır. Canlıya alındığı an bu başlığa "canlı: <commit>, <tarih>" yazılır; deneme sayısı o an artar.
Gerekçe: docs/arastirma/kt1_kapi_teori.md. Mevcut tasarımda KT1-R de kapılı; bu yüzden kapının değeri hiç ölçülmüyor.
Kapı kapalıyken (rastgele yürüyüşte günlerin ~%50'si) KT1 ve KT1-R ikisi de boş ve veri üretmiyor. Ölçüt (2) kapı sayesinde
becerisiz de %27–35 olasılıkla geçilir. Öneri sonuç verisine bakmadan yazıldı. Bilinen tek canlı bilgi: 30 Aralık 00:10 UTC'de kapı kapalıydı.

| Varyant | Kural | Kontrol / kıyas |
|---|---|---|
| V35 KT1-A | V27 KT1'in aynısı, **BTC kapısı yok** (`kt1_karar(..., kapi=None)`): 30 g getirisi > 0 olanlardan ilk 5; ≥ 7 g tut; sonra aday + ilk 10 ise kal; -%20 felaket; 5 dilim × 50 = 250 USDT | KT1 (eşli fark = kapının değeri), KT1-A-R |
| V36 KT1-A-R | V28 mekanizması, KT1-A'nın pozisyon sayısıyla; rastgele üretici `f"{tohum}:{g}:KT1-A-R"` (mevcut akışları bozmaz) | kontrol |

Önceden ilan edilen değerlendirme:
(1) KT1 − KT1-A günlük eşli fark ve %90 GA. Bu fark kapının değeridir. Kapı açık ve kapalı günler için ayrı ayrı raporlanır.
Teorik beklenti: rastgele yürüyüşte ortalama 0 ve işareti dönemdeki BTC eğilimini izler. "Kapı değer katıyor" denebilmesi için
≥ 3 dönemde fark > 0 olmalı ve fark tek bir rejimden gelmemeli.
(2) KT1-A − KT1-A-R, V27/V28 ölçütü (1) ile aynı. Kapalı kapı günleri alt kümesi = düşen piyasada momentum. Bu alt kümede ≈ 0 ya da < 0 beklenir.
(3) En büyük düşüş karşılaştırması aynı maruziyetteki eşle yapılır (KT1-A ile KT1-A-R). ALTUT-SEPET yalnız bilgi içindir.
(4) Kabul ölçütü (3 dönem, DSR > 0,95) aynen.
Uygulama notu (ana sohbet için): `DEFTERLER`'e "KT1-A": 5 ve "KT1-A-R": 5 eklenir. `_karar` içinde
`rapor["KT1-A"] = self._kt_cifti("KT1-A", ts, g, snaps, ters=False, kapi=None)` çağrılır. Durum yükleme, eski state'te bulunmayan defterleri boş başlatmalı.
V27–V34'ün kodu ve rastgele akışları değişmez. Deneme sayısı canlıya alınınca 67 → 69.

## 2026-12-30 09:55 UTC — Y1 "En çok yükselenler" ölçümü (sahip sorusu; ölçüm, varyant değil)
**Boşluk:** Lab yalnız piyasa değerine göre 93 pariteyi izliyordu; 09:46 UTC'de Binance'te en çok yükselen 20 USDT paritesinin yalnız 5'i bu evrendeydi.
ATLAS'ın asıl kaynağı bu liste olduğu için ayrıca ölçülmeli. V25 de yalnız 93 parite içinde çalışır; bu sınırı değişmez.
**Teorik beklenti (veriden önce):** Büyük günlük sıçramalardan sonra kısa vadede geri çekilme ve geniş spread beklenir; 1-4 saatte net getirinin
piyasanın altında, 24 saatte belirsiz olması beklenir. En çok düşenlerde sıçrama olabilir ama maliyeti aşması beklenmez.
**Ölçüm:** lab/yukselen.py. Saatte bir (:20 UTC) tüm Binance USDT spot; 24 sa USD hacmi >= 1 milyon, sabit coin hariç. Gruplar: 24 saatte en çok yükselen 10
ve en çok düşen 10. Karardan >= 60 sn sonraki fiyatla B2 dolum, %0,1/taraf. Ufuk 1, 4, 24 saat. Kıyas: aynı eşiği geçen tüm pariteler.
**Karar kuralı:** 6 sınama; bir günün saatleri tek gözlem sayılır. 28 gün sonunda |t| >= 2,6 VE net getiri > 0 VE piyasaya fark > 0 ise kâğıt varyant olarak
kaydedilir ve canlıda yeniden kanıtlanır. Net getiri anlamlı negatifse (t <= -2,6) "yükselenlere girme" vetosu adayı olur. Toplam sınama 69 → 75.
**Bilinen sınır:** TradingView kotasyonu gecikmeli; hızlı hareket eden coinlerde gerçek dolum daha kötü olabilir. Delist olan parite ölçümden düşer.

## 2026-12-30 23:45 UTC — K1-O ve T1-O gölge ölçümleri (PLAN K6; ölçüm, varyant değil)
**Çalışıyor: 2026-12-31, sahip onayıyla; haftalık (pazartesi 02:40 UTC). Toplam sınama 75 → 78.** Aşağıdaki metin önceden yazıldı ve değişmedi.
Durum: **ÖNERİ.** Çalıştırılabilmesi için `lab/veto.py`'nin sunucuya gitmesi gerekir. Canlı döngü değişmedi, kodu ana sohbet dağıtır.
İlk çalıştırma anında başlığa "çalıştı: <commit>, <tarih>" yazılır ve sınama sayısı o an artar.
Gerekçe: docs/arastirma/k6_vetolar.md.
- §9.1 T1 günlük aileye uygulanırsa tanım gereği boş kalır: 00:10 UTC hiçbir pencereye düşmüyor.
- V25'te T1'in gücü yok: girişlerin ~%2–5'i vetolanır.
- K1'in sıklığı ve işareti teoride belirsiz.
- Bu yüzden T1 ve K1 için strateji varyantı açılmadı. Kurallar alternatif_veri.md §9.1–9.2'deki gibi aynen kodlandı.
**Teorik beklenti (veriden önce):**
- K1 bölüm sayısı günde 0,3–3,5 arası olabilir (kalın kuyruk). 60 dk sonraki evren getirisinin işareti belirsiz: kaskad
  sürerse tabandan düşük, zorunlu satış biterse tabandan yüksek.
- T1 pencerelerinde 60 dk mutlak evren getirisinin pencere dışından büyük olması beklenir (oynaklık [orta]). Yön farkı beklenmez.
**Ölçüm:** `python3 -m lab.veto <veri dizini>`.
- Bölüm başından sonraki 60 / 240 / 1440 dk eşit ağırlıklı evren getirisi.
- Kıyas: aynı ufukta, her UTC saatinin vetosuz ilk görüntüsü.
- Bir UTC günü tek gözlem (gün kümeli Welch t).
- Kesintide ölçüm yok.
**Karar kuralı (≥ 28 gün ve ≥ 20 bölüm-günü sonra; erken bakışta yalnız bölüm sayısı raporlanır):**
- (a) Bir ufukta t ≤ −2,6 ise, K1 "yeni giriş yok" vetosu V25 ve KT1 ailesine yeni varyant olarak önceden yazılır.
  Eşik ve süre aynı kalır; eşli kontrol vetosuz hâlidir.
- (b) Bir ufukta t ≥ +2,6 ve bölüm getirisi > %0,28 (gidiş-dönüş maliyeti) ise, KT3 "kaskad sonrası alım" adayı olur.
  Bu da yeni varyant olarak, rastgele eşiyle yazılır.
- (c) Aksi hâlde K1 kapanır ("bu evrende ve bu eşikte bilgi taşımıyor").
- Eşik bölüm sayısına bakılarak değiştirilmez.
- T1-O yalnız tanımlayıcıdır: pencere içi/dışı mutlak getiri oranı raporlanır. Oran ≥ 1,5 olsa bile V25'te ≥ 30 vetolanacak giriş birikmeden T1 varyantı açılmaz.
**Sınama sayısı:** K1-O 3 ufuk = 3 sınama. T1-O getiri sınaması değil, sayılmaz. Çalıştırılınca toplam 75 → 78.

## 2026-12-31 11:35 UTC — Y2 tarama karşılaştırması (sahip isteği; ölçüm, varyant değil)
**Soru:** ATLAS'ın kendi taraması ve sahibin gönderdiği TradingView "En çok yükselenler" sayfası, piyasa ortalamasından iyi coin buluyor mu?
**Teorik beklenti (veriden önce):** Dört tarama da son 24 saatin sıçramasını ya da oynaklığını seçer; 1-4 saatte maliyet sonrası piyasanın altında kalmaları
beklenir. Seçilenler büyük ölçüde örtüşür, bu yüzden 12 sınama bağımsız değildir (düzeltme yine 12 üzerinden, temkinli). Yalnız günlük değişimle seçim,
hareketin ne zaman başladığını bilmez; iyi çıkarsa bu momentumun sürdüğü anlamına gelir.
**Ölçüm:** lab/tarama.py. Saatte bir (:40 UTC). Gruplar (7'şer coin): atlas_yukselen, atlas_dengeli, atlas_volatil (atlas.py 3708-3861 formülleri, 24 sa hacim
>= 500.000 USDT, >= 1.000 işlem, > -%15; pandas kopyasıyla birebir sınandı) ve tv_sayfa (piyasa değeri ilk 500, 24 sa değişim, Binance'te işlem gören).
Binance gerçek zamanlı alış-satış fiyatı, karardan >= 60 sn sonra dolum, %0,1/taraf. Ufuk 1, 4, 24 saat. Kıyas: eşiği geçen tüm pariteler.
**ATLAS'tan farklar:** ATLAS 4 saatte bir tarar ve listeye doğrudan girmez, skorunu bekler; burada yalnız TARAMANIN değeri ölçülür. TRADING durumu süzgeci
yerine >= 1.000 işlem şartı var.
**Karar kuralı:** 12 sınama, bir günün saatleri tek gözlem. 28 gün sonunda |t| >= 2,9 VE net > 0 VE piyasaya fark > 0 olan tarama, V25'in evreni olarak yeni
varyanta (eşli rastgele kontrolle) yazılır. Hiçbiri geçmezse "yükselen" taraması giriş kaynağı olarak bırakılır. Toplam sınama 78 → 90.

## 2027-01-01 01:30 İstanbul — V27–V36 değerlendirme uygulama ayrıntıları (PLAN K13; varyant değil, sınama sayısı değişmez)
Önceden ilan edilen ölçütler (2026-12-16 18:45, 2026-12-30 06:35) aynen; aşağıdakiler yalnız belirtilmemiş boşlukları doldurur.
Sonuçlara bakılarak seçilmedi (3 karar günü, KT1/KT1-A defterleri boş). Kod: `python3 -m lab.basit.degerlendirme <canli dizini>`.
- Günlük getiri = ardışık karar kayıtları arası defter değeri farkı / sermaye; kaçan karar günlü aralık eşli farklardan çıkar.
- Haftalık = ISO haftasının son kaydı. Haftalık eşli fark GA'sı normal yaklaşım (basit.eslesik_fark); günlük eşli farklarınki
  7 günlük dairesel blok bootstrap (M = 1.000, tohum 20261216), n < 14 ise GA verilmez.
- Rastgele popülasyon (V27 (3)): 00:10 UTC kesit kapanışları, KT1'in günlük pozisyon sayısı, basit.rastgele_populasyon; KT1'in
  kendi yolu aynı kapanışlarla yeniden muhasebelenir (basit.yol_getirisi), defter değeriyle değil.
- DSR: günlük SR; N = bu dosyadaki son "Toplam sınama … → N" (bugün 90); denemeler arası SR varyansı V = 1/T (yetenek yok varsayımı).
- Dönem: kesinti etkili olmayan kapanmış işlemler çıkış sırasıyla, ≥ 3 gün ve ≥ 30 işlem dolunca kapanır (açgözlü, örtüşmesiz);
  rejim = dönemde BTC 00:10 kapanış değişimi; yoğunlaşma = en büyük tek parite kârı / toplam kâr (kapanan + açık dilimler).

## 2027-01-01 09:30 İstanbul — M1 karar kuralı uygulama ayrıntıları (PLAN K14; varyant değil, eşikler ve sınama sayısı değişmez)
Önceden ilan edilen kural (2026-12-29 21:00, 2026-12-30 01:55) aynen; aşağıdakiler yalnız belirtilmemiş boşlukları doldurur.
Sonuçlara bakılmadan, yalnız kayıt biçimi görülerek yazıldı. Kod: `python3 -m lab.analiz.m1_karar <canli dizini>`.
- Pencere: sürüm 2'nin ilk başarılı kaydının UTC günü + 6 gün (bugünkü veride 30 Ara – 5 Oca, 7 UTC günü). Karar 6 Oca 00:00 UTC'den sonra;
  öncesinde çıktı "ARA BAKIŞ — KARAR DEĞİL". Pencereden sonraki kayıtlar karara girmez, yalnız sayılır. Sürüm 1 ve hata satırları karara girmez.
- Kahin: ufuk başına maliyeti aşan oran tüm pencere koşularında n ağırlıklı havuzlanır (her koşunun kendi örtüşmeyen pencereleri).
  Oran < %5 → ufuk kalıcı kapanır.
- Sinyal (denge, akis, btc_oncu; rastgele yalnız kontrol, aday olamaz), her ufukta `@250ms` kolu:
  günlük brüt = o günün koşularının n ağırlıklı ortalaması; günlük spread = koşu başına sinyalin işlem gördüğü paritelerin (btc_oncu'da
  BTC hariç 4 parite) medyan spread'lerinin ortalaması, aynı n ağırlığıyla. Günlük fazla = günlük brüt − (%0,20 + günlük spread).
  Günler arası t = ortalama fazla / (sapma / √gün). Aday: ortalama fazla > 0 VE t ≥ 3. n < 5 olan koşu kolu (ort_bp yok) atlanır.
- En az 5 geçerli gün (≥ 1 başarılı koşu) yoksa sonuç "YETERSİZ VERİ"; kural öne çekilmez ve eşik değişmez, ana sohbete bildirilir.
- Hiçbir sinyal aday değilse "milisaniye konusu kapanır"; sunucudaki saatlik M1 işinin durdurulması ana sohbetin dağıtım kararıdır.
- Sınama sayısı: M1 bugünkü toplam 90'a dahil değildi; bu kayıt saymayı değiştirmez. Aday çıkarsa varyant kaydında 3 sinyal × 4 ufuk = 12
  sınama o kayıtla eklenir.
- Raporda tüm gecikmeler (0/10/100/250/1000 ms) bilgi olarak %, karar sütunu yalnız 250 ms.

## 2027-01-02 01:30 İstanbul — V25/V26 değerlendirme uygulama ayrıntıları (PLAN K16; varyant değil, sınama sayısı değişmez)
Önceden ilan edilen ölçütler (2026-12-12 09:00 kabul ölçütü, 2026-12-16 V25/V26 kaydı) aynen; aşağıdakiler yalnız belirtilmemiş
boşlukları doldurur. Sunucuda henüz hiç V25/V26 işlemi yok (ısınma sürüyor); sonuçlara bakılmadan yazıldı.
Kod: `python3 -m lab.analiz.v25_degerlendirme <canli dizini>`.
- İşlem getirisi = pnl / cost (ücret ve B2 dolum dahil net). Kesintiyle örtüşen işlemler (gaps.jsonl, motor._bosluktan_etkilendi ile aynı
  tanım) hiçbir ölçüte girmez, yalnız sayılır (KARARLAR 2026-12-16 madde 5).
- "V25, V26'dan ayrışır": işlem başı net getiri farkı V25 − V26 için Welch %90 GA sıfırı içermez (her iki kolda n ≥ 30).
  Tutma-saati başı getiri = Σpnl / Σ(cost × tutma saati); bilgi satırı, GA yok.
- Kabul (2): dönemler K13'teki açgözlü bölme (≥ 3 gün ve ≥ 30 kesintisiz kapanmış işlem, örtüşmesiz); V25 2026-12-16'da kaydedildiği
  için sunucu dönemlerinin hepsi "seçimden sonra" sayılır.
- Kabul (3): DSR işlem başı SR ile (T = işlem sayısı), N = DENEMELER'deki son "Toplam sınama … → N", V = 1/T.
  Rastgele-giriş kontrol popülasyonu = V26'nın kesintisiz işlemlerinden V25'in işlem sayısı kadar iadeli örneklem, M = 1.000,
  tohum 20261216; V25 ortalaması popülasyonun 95. yüzdeliğinden büyük olmalı.
- Kabul (4): rejim = dönemin ilk ve son UTC gününün 00:10 kesit BTC kapanış değişimi (> 0 yükselen, ≤ 0 düşen/yatay).
- Kabul (5): en büyük tek parite kârı / toplam kâr ≤ %50 ve en büyük tek işlem kârı / toplam kâr ≤ %50 (yalnız toplam > 0 ise).
- Ara bakış: sunucu başlangıcından (kesit.jsonl ilk kaydı) 28 gün dolmadan çıktı "ARA BAKIŞ — KARAR DEĞİL" (KARARLAR 2026-12-31).
- Isınma tahmini (bilgi): sadik_isinma kaydının zamanı + 4 sa dilim hizası ile 50. 4 saatlik barın açılışı; tahmin, karar değil.
