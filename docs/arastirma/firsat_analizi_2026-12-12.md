# Kaçan fırsat analizi — 2026-12-12 (ilk rapor)

**Soru:** Canlı piyasa, laboratuvarın izlediği saatlerde maliyeti aşan ne kadar kâr fırsatı sundu, ve programlar (V01-V24)
o anlarda ne yaptı? "Kâr edilebilirdi ama program şöyle davrandı."

**Araç:** `lab/analiz/firsat.py` (saf Python; ayrıntı `lab/analiz/FIRSAT.md`). Bu rapordaki tüm tablolar Ek'te,
şu komutla üretildi:

```
python -m lab.analiz.firsat data/canli/mac data/canli/mac/trades.jsonl data/canli/mac/signals.jsonl \
    -o <rapor.md> --durum data/canli/state.json --bosluk data/canli/gaps.jsonl
```

> **İleri bakış uyarısı.** Fırsatlar geleceğe bakılarak bulunur (t anından sonraki fiyatlar). Bu yüzden bu rapor yalnız
> **betimleme ve hipotez üretimi** içindir. Buradaki hiçbir sayıdan eşik veya parametre seçilip stratejiye konmaz;
> bu, ileriye bakış yanlılığı olur ve CLAUDE.md kural 2'ye aykırıdır. Aşağıdaki hipotezler yuvarlak/standart değerlerle
> veya parametresiz değişikliklerle yazılmıştır ve ancak yeni kayıtlı varyant olarak **canlıda ileriye doğru** sınanabilir.

## Veri ve sınırlar

- Görüntü verisi yalnız **~78 dakika**: 12-11 19:14-19:27, 20:00-20:51 ve 12-12 05:33-05:46 UTC (10 sn aralık, 93 parite).
  12-11 19:27-20:00 arasında laboratuvar çalışıyordu (sinyal ve işlem kayıtları var) ama görüntü dosyasında bu aralık yok.
  Tek bir gece, düşük oynaklık, çok küçük örnek: aşağıdakiler **kalıp gözlemidir, kanıt değildir**.
- 1 sa / 4 sa ufukları, veri parçaları kısa olduğu için parça sonunda kesiliyor; bu ufuklardaki sayılar alt sınırdır.
- Fiyat modeli bilinçli olarak kötümser: alış max(ask, son fiyat), satış min(bid, son fiyat), gidiş-dönüş komisyonu %0,2.
  TradingView bid/ask dakikalarca bayat kalabildiği için gerçek fırsatlar burada görünenden biraz büyük olabilir.
- Kapanmış işlemler (`trades.jsonl`, 182 işlem) 12-11 sabahından beri tüm kayıttır; görüntüyle örtüşen kısmı 30 işlem.
  "Fırsat potansiyeli" toplamları aynı anda gerçekleşemeyecek pozisyonları da içerir (her varyant en fazla 3 pozisyon).

## Kısa sonuç

1. **Piyasa bu saatlerde az fırsat verdi.** 15 dk içinde maliyet sonrası ≥ %1 olan temiz fırsat yalnız 2 (KITE),
   1 sa içinde 5 (KITE, SENT, XLM, ZEC). Tüm (parite, an) başlangıçlarının %15'inde 15 dk içinde maliyeti aşan bir an vardı,
   yalnız %0,7'sinde ≥ %0,5. İkincil eşikle (≥ %0,5) birlikte 16 fırsat; 12'sine hiçbir varyant girmedi
   (toplam potansiyel her birine 50 USDT ile ≈ +6,82 USDT, aynı anda alınamayacak kadar çakışık).
2. **Kaçırmanın ana nedeni giriş tanımı.** Varyant×fırsat kararlarının %77'sinde giriş koşulu fırsat penceresi boyunca
   hiç sağlanmadı. Fırsatlar çoğunlukla **düşüşten dönüş** anlarıydı (RSI 15 dk 26-46, RSI 1 sa 10-58); momentum aileleri
   (G0, G1, G2) bu anlarda tanım gereği kapalı, G3 ise 1 sa EMA hizası olmadığı için kapalı.
3. **Spread vetosu yapısal bir dışlama.** F1'in %0,05 spread sınırı, bu veride 93 paritenin **45'ini en dar anında bile**
   dışarıda bırakıyor (fiyat adımı nedeniyle: ör. XLM %0,08, ADA %0,08, KITE %0,11). Veto edilen spread'lerin %60'ı
   paritenin tek fiyat adımı genişliğinde. XLM ve BCH fırsatlarında G1 koşulu doğruydu ama beş G1 varyantı spread ile veto etti.
   Bununla birlikte veto edilen anlar ortalamada girilen anlardan daha iyi değildi (15 dk içinde maliyeti aşan pay %11 vs %19):
   veto kâr kaçırdığına dair genel bir kanıt yok; asıl etkisi **evreni yarıya indirmesi**.
4. **Kapanan işlemlerde sorun çoğunlukla girişten sonra kâr alanı oluşmaması.** Görüntüyle örtüşen 30 işlemin yalnız
   5'inde kayıtlı brüt en iyi an (%0,2'lik) komisyonu aştı. Bu işlemlerde "15 dk tutsaydı" karşı-olgusalı 8 işlemin
   hiçbirinde gerçekleşen çıkıştan iyi değildi: kısa vadede çıkışlar zararı büyütmedi, küçülttü.
5. **Ama kazanan neredeyse yalnız "uzun tutulan" pozisyonlar.** Veri boşluğundan etkilenmeyen 153 kapanmış işlem:
   12 kazanan, toplam −45,09 USDT (ort. %−0,59). Boşluk boyunca açık kalan (çıkış kuralı çalışamayan) 29 işlem: 16 kazanan,
   +12,62 USDT (ort. %+0,87). 05:46 itibarıyla 28 açık pozisyonun 21'i kârda (toplam ≈ +30 USDT; JST ve AVAX %+4-5).
   Rastgele kontrol (R0) pozisyonları da çoğunlukla kârda: bunun önemli kısmı **piyasanın gece yükselmesi**
   (BTC 19:14 → 05:33 ≈ %+1,4), sinyal becerisi değil.
6. **Başabaş kuralı kâr görmüş işlemleri zararda kapatıyor.** Boşluksuz 20 `basabas` çıkışının ortalama kayıtlı brüt en iyi anı
   %+0,88, ortalama sonucu %−0,14. 15 işlem brüt ≥ %0,6 kâr gördükten sonra zararla/başabaşta kapandı
   (XLM 06:23: %+1,28 gördü → %−0,20; SENT 08:10: %+1,05 → %−0,58). Neden: karar bayat bid'e göre verilip dolum
   bir sonraki (çoğu zaman daha düşük) fiyattan oluyor; %+0,25'lik tampon bu basamaklı fiyatı karşılamıyor.
7. **Bayat ask, B2'de bazı girişleri pahalı gösteriyor.** LTC 20:18 (V19/V20/V23): dolum fiyatı o anki son fiyatın
   %1,38 üstünde (ask, daha yüksek eski bir fiyatta bayat kalmış). İşlem %−1,74 ile kapandı; bunun büyük kısmı dolum
   modelinin kötümserliği. Görüntüyle örtüşen 30 işlemden 3'ünde bu fark ≥ %0,25.

## En çarpıcı 10 örnek — "kâr edilebilirdi, program şöyle davrandı"

Getiriler maliyet sonrası, ideal girişte 50 USDT ile; "en kötü an" girişten tepeye kadarki en düşük nokta.

| # | Parite, saat (UTC) | Ne vardı | Program ne yaptı |
|---|---|---|---|
| 1 | KITE, 12-12 05:37 | 2 dk'da %−3,8 düşüş sonrası V dönüşü: 15 dk içinde **%+1,70 (+0,85 USDT)**, tepe 05:39, en kötü an %−0,27 | Dip alımı ailesi G4 (V21/V22): RSI 15 dk 26 ✓ ama fiyat 15 dk alt bandın altında görünmüyordu ve 4 sa RSI 22 (<40 "çöküşte alma" filtresi) → girmedi. Saat 06 UTC öncesi, V21'de Asya gecesi vetosu da devredeydi. Momentum aileleri tanım gereği kapalı. |
| 2 | KITE, 12-11 20:25 | Yavaş toparlanma: 1 sa içinde **%+1,33 (+0,66 USDT)**, en kötü an %−0,11 | Tüm momentum aileleri: RSI 15 dk 30, RSI 1 sa 20 → koşul yok. G3: 1 sa EMA hizasız. Rastgele V18 tam bu anda tetiklendi ama spread vetosu (KITE'nin en dar spread'i %0,11 → yapısal dışlama). |
| 3 | SENT, 12-11 20:02 | 1 sa içinde **%+1,26 (+0,63 USDT)**, en kötü an %−0,08 | V19/V20/V23 (G3 geri çekilme) 19:48'de **girmişti**; brüt %+0,63'e çıktı, başabaş kuralı 20:10'da **%+0,08** ile kapattı. Fiyat 20:39'a kadar yükselmeye devam etti. G1: 1 sa mumu kırmızı, RSI 15 dk 46 → koşul yok. |
| 4 | XLM, 12-11 20:04 | 1 sa içinde **%+1,04 (+0,52 USDT)**, en kötü an %−0,17 | G1 koşulu **doğruydu**: V05/V11/V15/V16/V24 **spread vetosu** (XLM'nin en dar spread'i %0,08). Vetosuz V07: **3 pozisyon limiti dolu** (JST sabah 07:27'den beri açık, GRAM, MORPHO). |
| 5 | ZEC, 12-11 20:27 | 1 sa içinde **%+1,02 (+0,51 USDT)**, en kötü an %−0,02 | Hiçbir ailenin koşulu yok (RSI 15 dk 42, 1 sa 35: düşüş trendinden dönüş). |
| 6 | ENA, 12-11 20:28 | 15 dk içinde %+0,85 (+0,43 USDT) | Koşul yok (RSI 1 sa 46, EMA'lar hizasız). |
| 7 | STRK, 12-11 20:30 | 15 dk içinde %+0,83 (+0,41 USDT), en kötü an %−0,03 | Koşul yok. |
| 8 | LTC, 12-11 20:39 | 15 dk içinde %+0,79 (+0,40 USDT) | V19/V20/V23 **20:18'de erken girmişti**, bayat ask yüzünden dolum son fiyatın %1,38 üstünde; 30 dk "ilerleme yok" kuralıyla 20:49'da **%−1,74** ile çıktı — toparlanmanın tepesinde. |
| 9 | UNI, 12-11 20:27 | 15 dk içinde %+0,66 (+0,33 USDT), en kötü an %0,00 | Koşul yok. |
| 10 | BCH, 12-11 20:27 | 15 dk içinde %+0,65 (+0,33 USDT) | G1 koşulu **doğruydu**: G1 varyantları spread vetosu; V07 limit dolu; rastgele V08 tetiklendi, o da spread vetosu. |

Not: 5-10 numaralı fırsatların hepsi 20:25-20:30 arasında başlıyor. BTC 20:19-20:28 arasında dipte yatay, 20:31'de
paritelerin %83'ünün 5 dk değişimi pozitif (piyasa geneli dönüş). Yani fırsatların çoğu parite özgü değil, **ortak bir
piyasa dönüşü**; ideal giriş anı da bu dönüş görünür olmadan önceydi (ileri bakış).

## Varyant bazında: kaçırılan ve yakalanan (16 fırsat, A + B)

| Aile | Varyantlar | Girdi | Veto | Limit | Koşul yok | Yorum |
|---|---|---|---|---|---|---|
| G0 ATLAS kapıları | V01-V04, V10, V13, V14 | 0 | 0 | 0 | 16 | RSI 15 dk 75-85 bandı bu dönüşlerde hiç oluşmadı (en yakın anda ort. 4,4 alt koşul eksik). |
| G1 erken momentum | V05, V11, V15, V16, V24 | 1 | 2 | 0 | 13 | İki fırsatta koşul doğruydu, spread vetosu engelledi. Girilen tek fırsat (zaten açık pozisyon) −0,33 USDT. |
| G1 vetosuz | V07 | 0 | 0 | 3 | 13 | Üç fırsatta koşul doğruydu ama 3 yuvanın biri sabahtan beri JST ile dolu. |
| G2 kırılım | V06, V12 | 0 | 0 | 0 | 16 | Fiyat hiçbir fırsatta 15 dk üst bandı aşmadı. |
| G3 geri çekilme | V19, V20, V23 | 2 | 0 | 0 | 14 | SENT (başabaşla %+0,08) ve LTC (erken giriş, %−1,74): fırsatların ikisini de gördü, ikisinde de kârı alamadı. |
| G4 ortalamaya dönüş | V21, V22 | 0 | 0 | 0 | 16 | En yakın dip alımı adayı (KITE 05:37) 4 sa RSI filtresine takıldı. |
| R0 rastgele | V08, V09, V17, V18 | 1 | 2 | — | — | Kontrol; iki tetiklenme spread vetosuna takıldı. |

## Tekrar eden davranış kalıpları

1. **Dönüşlere kör giriş seti.** Beş giriş ailesinden üçü (G0, G1, G2) yükselen momentum ister; fırsatlar ise düşüşten dönüşte
   oluştu. G3 (geri çekilme) ve G4 (aşırı satım) dönüş yakalamak için tasarlandı ama ilki "1 sa trend yukarı" şartı,
   ikincisi "4 sa RSI ≥ 40" filtresi yüzünden genel düşüş sonrası dönüşlerde kapalı kalıyor.
2. **Giriş koşulu doğruyken piyasa tabandan iyi değil.** 15 dk ileri bakışta maliyeti aşan pay: G1 %8 (2012 an),
   G2 %9, taban %15; G3 %24 (590 an), G0 %23 (73 an, tek parite). G1'in "15 dk sonunda" ortalaması (%−0,35) tabanla aynı (%−0,36).
   Bağımlı gözlemler, tek gece: test değil, izleme notu.
3. **Spread vetosu evreni yarıya indiriyor**, yüksek oynaklıklı düşük fiyatlı paritelerin çoğunu (KITE, ENA, XLM, ADA,
   BONK, PEPE...) kalıcı olarak dışarıda bırakıyor. Veto edilen anlar ortalamada daha iyi değildi; bu bir "kâr kaçırma"
   değil, "fırsat evreni seçimi" sorunu.
4. **Pozisyon limiti, uzun yaşayan pozisyonlarla doluyor.** V07'de JST 22 saattir açık (E0 iz süren stop, zaman sınırı yok);
   akşam iki fırsat bu yüzden kaçtı. Aynı JST pozisyonu şimdi %+5: limit "kötü" değil, sadece yuvalar uzun tutulanlara gidiyor.
5. **Başabaş ve iz süren çıkışlar basamaklı fiyatta kayıyor.** Brüt %+0,6-1,3 görüp zararla kapanan 15 işlemin 10'u `basabas`,
   5'i `iz_suren_%1`. Karar bayat bid'le, dolum sonraki basamaktan.
6. **Kâr, gözlenmeyen sürelerde tutulan pozisyonlardan geldi.** Boşluk boyunca açık kalanlar ve hâlâ açık olanlar kârda;
   sık kontrol edilen kısa işlemler zararda. Rastgele kontroller de kârda olduğundan bunun bir kısmı gece piyasa yükselişi.
7. **Dolum modeli kötümserliği bazı sonuçları şişiriyor** (LTC: dolum son fiyatın %1,38 üstünde). Bu bir strateji değil,
   ölçüm sorunu.

## İleriye dönük test edilecek hipotezler

Her biri, eklenirse `lab/DENEMELER.md`'ye yeni varyant olarak tarih ve gerekçeyle yazılmalı; mevcut varyantlar değişmez.
Parametreler bu analizden **seçilmedi**: ya parametresiz (bir filtreyi kaldırma / bir kuralı çıkarma), ya da önceden kabul
gören yuvarlak değerler. Değerlendirme mevcut ölçüte bağlı: ≥ 30 işlem, maliyet sonrası ortalama > 0 ve rastgele kontrolden
iyi, deneme sayısına göre düzeltilmiş Sharpe (Deflated Sharpe) > 0,95. Her eklenen varyant deneme sayısını artırır.

| # | Hipotez | Önerilen kayıtlı varyant (parametre) | Kontrol / karşılaştırma | Öncelik |
|---|---|---|---|---|
| H1 | F1 spread vetosu, fiyat adımı nedeniyle evreni daraltıyor; adım duyarlı veto, sonucu kötüleştirmeden daha çok işlem verir. | G1 + E5 + F1' (spread sınırı: **"%0,05 veya paritenin tek fiyat adımı, hangisi büyükse"**; adım, canlıda o ana kadar görülen en dar pozitif spread). Parametre yeni değil, mevcut %0,05 korunuyor. | V16 (aynı G1+E5, eski F1) ve V07 (vetosuz) ile eş zamanlı | Yüksek |
| H2 | Başabaş kuralı basamaklı/bayat fiyatta zararla kapatıyor; kuralı çıkarmak ortalama sonucu iyileştirir. | G1 + **E4 eksi başabaş** (yalnız felaket stopu, ilerleme yok, 24 s, sıkılaşan iz). Parametresiz. | V15 (G1+E4) | Yüksek |
| H3 | Kısa vadeli çıkışlar, sinyalin olası değerini ölçmeden pozisyonu kesiyor; sabit süre tutmak daha iyi. | G1 + **sabit 4 sa tutma** (+ mevcut −%2,5 felaket stopu); ve aynı çıkışla **R0 + 4 sa** (piyasa sürüklenmesi kontrolü). 4 sa = TradingView'ın standart zaman dilimi. | Eş R0 kontrolü zorunlu; fark sinyal-kontrol arasında ölçülür | Yüksek |
| H4 | B2'nin bayat ask'tan dolumu sonuçları sistematik kötüleştiriyor. | Dolum modeli **B3**: kotasyon yenilenmeden dolum yok, 180 sn içinde yenilenmezse emir **iptal** (B2 gibi bayat fiyattan dolum değil). Mevcut 180 sn korunuyor. | Aynı kuralın B2 eşi (V15/V16) | Orta (ölçüm) |
| H5 | G4'ün 4 sa RSI filtresi, genel düşüş sonrası dönüşleri tümden dışlıyor. | **G4 filtresiz** (alt bant altı + RSI 15 dk < 30; 4 sa RSI şartı yok) + E6. Parametresiz (bir şart kaldırılıyor). | V21 (filtreli) | Orta |
| H6 | Fırsatların çoğu ortak piyasa dönüşü; geri çekilme girişi piyasa genişliği teyidiyle daha isabetli olur. | G3 + E7 + **"paritelerin çoğunluğu (> %50) 5 dk'da pozitif"** şartı. %50 = çoğunluk, ayarlanmış değer değil. | V23 (G3+E7) | Düşük (tek gözlem) |
| H7 | Uzun yaşayan pozisyonlar 3 yuvayı tıkıyor. | Mevcut kuralları koruyan, yalnız **max_open = 5** olan G1+E0 kopyası (5 = yuvarlak). | V07 | Düşük |

Uyarı: H3 ve kalıp 6, en çok "gece tutulan pozisyonlar kazandı" gözlemine dayanıyor; bu dönemin piyasa yükselişi
rastgele kontrolde de görüldü. H3 yalnız eş rastgele kontrolle birlikte anlamlıdır.

## Sonraki adımlar

- Mac'te `lab.analiz.firsat` saatlik çalıştırılsın (`lab/analiz/FIRSAT.md`); 1 sa / 4 sa ufukları ancak kesintisiz
  birkaç saatlik veriyle tam ölçülür.
- 19:27-20:00 arası görüntü kaydının neden eksik olduğu kontrol edilsin (laboratuvar çalışıyordu).
- Hipotezlerden hangilerinin ekleneceği sahibin kararı; eklenmeden önce DENEMELER.md'ye yazılmalı.

---

# Ek: otomatik rapor çıktısı


Üretildi: 2026-12-12 06:01 UTC. Veri: 464 görüntü (10 sn), 12-11 19:14 – 12-12 05:46 UTC.

Tanımlar: temkinli alış max(ask, son fiyat), satış min(bid, son fiyat); gidiş-dönüş komisyonu %0,2 düşülür. **Temiz fırsat (A)** = maliyet sonrası ≥ %1,00 ve eşiğe ulaşana kadar en kötü an ≥ %-0,50. **İkincil (B)** = aynı tanım, eşik %0,50 (15 dk). Aynı hareketin ardışık başlangıçları tek kayıttır. Pozisyon 50 USDT.

> **Uyarı (ileri bakış):** fırsatlar geleceğe bakılarak bulunur. Bu rapor yalnız betimleme ve hipotez üretimi içindir; buradan eşik/parametre seçip stratejiye koymak ileri bakış yanlılığıdır ve yasaktır.

### 1. Piyasa kesiti ve rejim

| Parça (UTC) | Süre | BTC değişim | BTC RSI 1s (başta) | Parite başına medyan fiyat aralığı | Yükselen parite oranı |
|---|---|---|---|---|---|
| 12-11 19:14 – 19:27 | 13 dk | %-0,45 | 48 | %0,64 | %6,5 |
| 12-11 20:00 – 20:51 | 52 dk | %-0,17 | 45 | %0,73 | %44,1 |
| 12-12 05:33 – 05:46 | 13 dk | %+0,21 | 57 | %0,28 | %44,1 |

| Ufuk | (Parite, an) başlangıcı | Maliyeti aşan pay | ≥ %0,5 pay | Temiz fırsat A (küme) | Tam pencereli |
|---|---|---|---|---|---|
| 15 dk | 42873 | %15,0 | %0,7 | 2 | 1 |
| 1 sa | 42873 | %26,0 | %3,7 | 5 | 0 |
| 4 sa | 42873 | %26,0 | %3,7 | 5 | 0 |

Not: veri parçaları ufuktan kısaysa pencere parçanın sonunda kesilir ("tam pencereli" sütunu); bu ufuklardaki sayılar alt sınırdır.

### 2. En çok fırsat veren pariteler (A + B)

| Parite | Fırsat | En iyi | Toplam potansiyel (50 USDT) |
|---|---|---|---|
| KITEUSDT | 2 | %+1,70 | +1,51 USDT |
| SENTUSDT | 1 | %+1,26 | +0,63 USDT |
| XLMUSDT | 1 | %+1,04 | +0,52 USDT |
| ZECUSDT | 1 | %+1,02 | +0,51 USDT |
| ENAUSDT | 1 | %+0,85 | +0,43 USDT |
| STRKUSDT | 1 | %+0,83 | +0,41 USDT |
| LTCUSDT | 1 | %+0,79 | +0,40 USDT |
| UNIUSDT | 1 | %+0,66 | +0,33 USDT |
| BCHUSDT | 1 | %+0,65 | +0,33 USDT |
| BIANRENSHENGUSDT | 1 | %+0,64 | +0,32 USDT |
| BEAMXUSDT | 1 | %+0,63 | +0,31 USDT |
| NIGHTUSDT | 1 | %+0,61 | +0,30 USDT |
| MONUSDT | 1 | %+0,56 | +0,28 USDT |
| INJUSDT | 1 | %+0,54 | +0,27 USDT |
| ICPUSDT | 1 | %+0,53 | +0,27 USDT |

### 3. En çarpıcı örnekler (en fazla 10)

**1. KITEUSDT — 12-12 05:37 UTC [A, 15 dk]:** ideal girişte maliyet sonrası %+1,70 (+0,85 USDT) vardı; tepe 05:39, yol üstündeki en kötü an %-0,27. Program: V01,V02,V03,V04,V10,V13,V14 → koşul yok: RSI15 75-85 (26), RSI60>=70 (10), RSI240>=55 (22), EMA15 hizali, EMA60 hizali; V05,V07,V11,V15,V16,V24 → koşul yok: RSI15 55-70 (26), RSI60 55-75 (10), EMA15 hizali, EMA60 hizali, 1s mum yesil; V06,V12 → koşul yok: close>BB.ust15, RSI60>55 (10); V08,V09,V17,V18 → rastgele giriş tetiklenmedi; V19,V20,V23 → koşul yok: EMA60 hizali, close>EMA21_60, RSI15 35-48 (26), 5dk degisim>0; V21,V22 → koşul yok: close<BB.alt15, RSI240>=40 (22).

**2. KITEUSDT — 12-11 20:25 UTC [A, 1 sa]:** ideal girişte maliyet sonrası %+1,33 (+0,66 USDT) vardı; tepe 20:51, yol üstündeki en kötü an %-0,11. Program: V01,V02,V03,V04,V10,V13,V14 → koşul yok: RSI15 75-85 (30), RSI60>=70 (20), RSI240>=55 (33), EMA15 hizali, EMA60 hizali; V05,V07,V11,V15,V16,V24 → koşul yok: RSI15 55-70 (30), RSI60 55-75 (20), EMA15 hizali, EMA60 hizali, 1s mum yesil; V06,V12 → koşul yok: close>BB.ust15, RSI60>55 (20); V08,V09,V17 → rastgele giriş tetiklenmedi; V18 → koşul doğruydu, veto: spread; V19,V20,V23 → koşul yok: EMA60 hizali, close>EMA21_60, RSI15 35-48 (30), 5dk degisim>0; V21,V22 → koşul yok: close<BB.alt15, RSI15<30 (30), RSI240>=40 (33).

**3. SENTUSDT — 12-11 20:02 UTC [A, 1 sa]:** ideal girişte maliyet sonrası %+1,26 (+0,63 USDT) vardı; tepe 20:39, yol üstündeki en kötü an %-0,08. Program: V01,V02,V03,V04,V10,V13,V14 → koşul yok: RSI15 75-85 (46), RSI60>=70 (58); V05,V07,V11,V15,V16,V24 → koşul yok: RSI15 55-70 (46), 1s mum yesil; V06,V12 → koşul yok: close>BB.ust15; V08,V09,V17,V18 → rastgele giriş tetiklenmedi; V19,V20,V23 → girdi (-14 dk), çıkış basabas, sonuç %+0,08; V21,V22 → koşul yok: close<BB.alt15, RSI15<30 (46).

**4. XLMUSDT — 12-11 20:04 UTC [A, 1 sa]:** ideal girişte maliyet sonrası %+1,04 (+0,52 USDT) vardı; tepe 20:50, yol üstündeki en kötü an %-0,17. Program: V01,V02,V03,V04,V10,V13,V14 → koşul yok: RSI15 75-85 (49), RSI60>=70 (52), RSI240>=55 (52), ADX60>=25 (21); V05,V11,V15,V16,V24 → koşul doğruydu, veto: spread; V06,V12 → koşul yok: close>BB.ust15, RSI60>55 (52); V07 → koşul doğruydu, kitap engeli: limit_dolu; V08,V09,V17,V18 → rastgele giriş tetiklenmedi; V19,V20,V23 → koşul yok: RSI15 35-48 (49), 5dk degisim>0; V21,V22 → koşul yok: close<BB.alt15, RSI15<30 (49).

**5. ZECUSDT — 12-11 20:27 UTC [A, 1 sa]:** ideal girişte maliyet sonrası %+1,02 (+0,51 USDT) vardı; tepe 20:50, yol üstündeki en kötü an %-0,02. Program: V01,V02,V03,V04,V10,V13,V14 → koşul yok: RSI15 75-85 (42), RSI60>=70 (35), RSI240>=55 (36), EMA15 hizali, EMA60 hizali; V05,V07,V11,V15,V16,V24 → koşul yok: RSI15 55-70 (42), RSI60 55-75 (35), EMA15 hizali, EMA60 hizali; V06,V12 → koşul yok: close>BB.ust15, ADX15>25 (17), RSI60>55 (35); V08,V09,V17,V18 → rastgele giriş tetiklenmedi; V19,V20,V23 → koşul yok: EMA60 hizali, close>EMA21_60, 5dk degisim>0; V21,V22 → koşul yok: close<BB.alt15, RSI15<30 (42), RSI240>=40 (36).

**6. ENAUSDT — 12-11 20:28 UTC [B, 15 dk]:** ideal girişte maliyet sonrası %+0,85 (+0,43 USDT) vardı; tepe 20:42, yol üstündeki en kötü an %-0,11. Program: V01,V02,V03,V04,V10,V13,V14 → koşul yok: RSI15 75-85 (43), RSI60>=70 (46), RSI240>=55 (47), EMA15 hizali, EMA60 hizali, ADX60>=25 (12); V05,V07,V11,V15,V16,V24 → koşul yok: RSI15 55-70 (43), RSI60 55-75 (46), EMA15 hizali, EMA60 hizali, 1s mum yesil; V06,V12 → koşul yok: close>BB.ust15, ADX15>25 (22), RSI60>55 (46); V08,V09,V17,V18 → rastgele giriş tetiklenmedi; V19,V20,V23 → koşul yok: EMA60 hizali, close>EMA21_60, 5dk degisim>0; V21,V22 → koşul yok: RSI15<30 (43).

**7. STRKUSDT — 12-11 20:30 UTC [B, 15 dk]:** ideal girişte maliyet sonrası %+0,83 (+0,41 USDT) vardı; tepe 20:34, yol üstündeki en kötü an %-0,03. Program: V01,V02,V03,V04,V10,V13,V14 → koşul yok: RSI15 75-85 (42), RSI60>=70 (42), RSI240>=55 (41), EMA15 hizali, EMA60 hizali, ADX60>=25 (11); V05,V07,V11,V15,V16,V24 → koşul yok: RSI15 55-70 (42), RSI60 55-75 (42), EMA15 hizali, EMA60 hizali, 1s mum yesil; V06,V12 → koşul yok: close>BB.ust15, ADX15>25 (13), RSI60>55 (42); V08,V09,V17,V18 → rastgele giriş tetiklenmedi; V19,V20,V23 → koşul yok: EMA60 hizali, close>EMA21_60; V21,V22 → koşul yok: close<BB.alt15, RSI15<30 (42).

**8. LTCUSDT — 12-11 20:39 UTC [B, 15 dk]:** ideal girişte maliyet sonrası %+0,79 (+0,40 USDT) vardı; tepe 20:49, yol üstündeki en kötü an %-0,05. Program: V01,V02,V03,V04,V10,V13,V14 → koşul yok: RSI15 75-85 (42), RSI60>=70 (55); V05,V07,V11,V15,V16,V24 → koşul yok: RSI15 55-70 (42), 1s mum yesil; V06,V12 → koşul yok: close>BB.ust15; V08,V09,V17,V18 → rastgele giriş tetiklenmedi; V19,V20,V23 → girdi (-21 dk), çıkış ilerleme_yok, sonuç %-1,74; V21,V22 → koşul yok: close<BB.alt15, RSI15<30 (42).

**9. UNIUSDT — 12-11 20:27 UTC [B, 15 dk]:** ideal girişte maliyet sonrası %+0,66 (+0,33 USDT) vardı; tepe 20:42, yol üstündeki en kötü an %+0,00. Program: V01,V02,V03,V04,V10,V13,V14 → koşul yok: RSI15 75-85 (34), RSI60>=70 (41), RSI240>=55 (38), EMA15 hizali, EMA60 hizali, ADX60>=25 (21); V05,V07,V11,V15,V16,V24 → koşul yok: RSI15 55-70 (34), RSI60 55-75 (41), EMA15 hizali, EMA60 hizali, 1s mum yesil; V06,V12 → koşul yok: close>BB.ust15, ADX15>25 (18), RSI60>55 (41); V08,V09,V17,V18 → rastgele giriş tetiklenmedi; V19,V20,V23 → koşul yok: EMA60 hizali, close>EMA21_60, RSI15 35-48 (34), 5dk degisim>0; V21,V22 → koşul yok: RSI15<30 (34), RSI240>=40 (38).

**10. BCHUSDT — 12-11 20:27 UTC [B, 15 dk]:** ideal girişte maliyet sonrası %+0,65 (+0,33 USDT) vardı; tepe 20:42, yol üstündeki en kötü an %-0,05. Program: V01,V02,V03,V04,V10,V13,V14 → koşul yok: RSI15 75-85 (52), RSI60>=70 (57), RSI240>=55 (53), ADX60>=25 (24); V05,V08,V11,V15,V16,V24 → koşul doğruydu, veto: spread; V06,V12 → koşul yok: close>BB.ust15; V07 → koşul doğruydu, kitap engeli: limit_dolu; V09,V17,V18 → rastgele giriş tetiklenmedi; V19,V20,V23 → koşul yok: RSI15 35-48 (52); V21,V22 → koşul yok: close<BB.alt15, RSI15<30 (52).

### 4. Varyant bazında: kaçırılan ve yakalanan

#### Temiz fırsatlar (A, 5 adet)

| Varyant | Giriş/Çıkış/Veto | Fırsat | Girdi | Veto | Kitap engeli | Koşul yok | Rastgele | Fırsat potansiyeli | Girilenlerde gerçekleşen |
|---|---|---|---|---|---|---|---|---|---|
| V01 | G0/E0/yok | 5 | 0 | 0 | 0 | 5 | 0 | +3,17 USDT | — |
| V02 | G0/E2/yok | 5 | 0 | 0 | 0 | 5 | 0 | +3,17 USDT | — |
| V03 | G0/E4/yok | 5 | 0 | 0 | 0 | 5 | 0 | +3,17 USDT | — |
| V04 | G0/E4/var | 5 | 0 | 0 | 0 | 5 | 0 | +3,17 USDT | — |
| V05 | G1/E4/var | 5 | 0 | 1 | 0 | 4 | 0 | +3,17 USDT | — |
| V06 | G2/E4/var | 5 | 0 | 0 | 0 | 5 | 0 | +3,17 USDT | — |
| V07 | G1/E0/yok | 5 | 0 | 0 | 1 | 4 | 0 | +3,17 USDT | — |
| V08 | R0/E4/var | 5 | 0 | 0 | 0 | 0 | 5 | +3,17 USDT | — |
| V09 | R0/E0/yok | 5 | 0 | 0 | 0 | 0 | 5 | +3,17 USDT | — |
| V10 | G0/E5/var | 5 | 0 | 0 | 0 | 5 | 0 | +3,17 USDT | — |
| V11 | G1/E5/var | 5 | 0 | 1 | 0 | 4 | 0 | +3,17 USDT | — |
| V12 | G2/E5/var | 5 | 0 | 0 | 0 | 5 | 0 | +3,17 USDT | — |
| V13 | G0/E0/yok | 5 | 0 | 0 | 0 | 5 | 0 | +3,17 USDT | — |
| V14 | G0/E4/var | 5 | 0 | 0 | 0 | 5 | 0 | +3,17 USDT | — |
| V15 | G1/E4/var | 5 | 0 | 1 | 0 | 4 | 0 | +3,17 USDT | — |
| V16 | G1/E5/var | 5 | 0 | 1 | 0 | 4 | 0 | +3,17 USDT | — |
| V17 | R0/E0/yok | 5 | 0 | 0 | 0 | 0 | 5 | +3,17 USDT | — |
| V18 | R0/E4/var | 5 | 0 | 1 | 0 | 0 | 4 | +3,17 USDT | — |
| V19 | G3/E4/var | 5 | 1 | 0 | 0 | 4 | 0 | +3,17 USDT | +0,04 USDT |
| V20 | G3/E5/var | 5 | 1 | 0 | 0 | 4 | 0 | +3,17 USDT | +0,04 USDT |
| V21 | G4/E6/var | 5 | 0 | 0 | 0 | 5 | 0 | +3,17 USDT | — |
| V22 | G4/E6/yok | 5 | 0 | 0 | 0 | 5 | 0 | +3,17 USDT | — |
| V23 | G3/E7/var | 5 | 1 | 0 | 0 | 4 | 0 | +3,17 USDT | +0,04 USDT |
| V24 | G1/E8/var | 5 | 0 | 1 | 0 | 4 | 0 | +3,17 USDT | — |

#### Tüm fırsatlar (A + B, 16 adet)

| Varyant | Giriş/Çıkış/Veto | Fırsat | Girdi | Veto | Kitap engeli | Koşul yok | Rastgele | Fırsat potansiyeli | Girilenlerde gerçekleşen |
|---|---|---|---|---|---|---|---|---|---|
| V01 | G0/E0/yok | 16 | 0 | 0 | 0 | 16 | 0 | +6,82 USDT | — |
| V02 | G0/E2/yok | 16 | 0 | 0 | 0 | 16 | 0 | +6,82 USDT | — |
| V03 | G0/E4/yok | 16 | 0 | 0 | 0 | 16 | 0 | +6,82 USDT | — |
| V04 | G0/E4/var | 16 | 0 | 0 | 0 | 16 | 0 | +6,82 USDT | — |
| V05 | G1/E4/var | 16 | 1 | 2 | 0 | 13 | 0 | +6,82 USDT | -0,33 USDT |
| V06 | G2/E4/var | 16 | 0 | 0 | 0 | 16 | 0 | +6,82 USDT | — |
| V07 | G1/E0/yok | 16 | 0 | 0 | 3 | 13 | 0 | +6,82 USDT | — |
| V08 | R0/E4/var | 16 | 0 | 1 | 0 | 0 | 15 | +6,82 USDT | — |
| V09 | R0/E0/yok | 16 | 1 | 0 | 0 | 0 | 15 | +6,82 USDT | -0,88 USDT |
| V10 | G0/E5/var | 16 | 0 | 0 | 0 | 16 | 0 | +6,82 USDT | — |
| V11 | G1/E5/var | 16 | 1 | 2 | 0 | 13 | 0 | +6,82 USDT | -0,33 USDT |
| V12 | G2/E5/var | 16 | 0 | 0 | 0 | 16 | 0 | +6,82 USDT | — |
| V13 | G0/E0/yok | 16 | 0 | 0 | 0 | 16 | 0 | +6,82 USDT | — |
| V14 | G0/E4/var | 16 | 0 | 0 | 0 | 16 | 0 | +6,82 USDT | — |
| V15 | G1/E4/var | 16 | 1 | 2 | 0 | 13 | 0 | +6,82 USDT | -0,33 USDT |
| V16 | G1/E5/var | 16 | 1 | 2 | 0 | 13 | 0 | +6,82 USDT | -0,33 USDT |
| V17 | R0/E0/yok | 16 | 0 | 0 | 0 | 0 | 16 | +6,82 USDT | — |
| V18 | R0/E4/var | 16 | 0 | 1 | 0 | 0 | 15 | +6,82 USDT | — |
| V19 | G3/E4/var | 16 | 2 | 0 | 0 | 14 | 0 | +6,82 USDT | -0,83 USDT |
| V20 | G3/E5/var | 16 | 2 | 0 | 0 | 14 | 0 | +6,82 USDT | -0,83 USDT |
| V21 | G4/E6/var | 16 | 0 | 0 | 0 | 16 | 0 | +6,82 USDT | — |
| V22 | G4/E6/yok | 16 | 0 | 0 | 0 | 16 | 0 | +6,82 USDT | — |
| V23 | G3/E7/var | 16 | 2 | 0 | 0 | 14 | 0 | +6,82 USDT | -0,83 USDT |
| V24 | G1/E8/var | 16 | 1 | 2 | 0 | 13 | 0 | +6,82 USDT | -0,33 USDT |

#### Neden girmedi? (giriş ailesi bazında, fırsat penceresinde en sık başarısız alt koşul)

- G0: RSI15 75-85 (16) — pencerede en yakın an ortalama 4,4 alt koşul eksik
- G1: RSI15 55-70 (11), RSI60 55-75 (2) — pencerede en yakın an ortalama 3,4 alt koşul eksik
- G2: close>BB.ust15 (15), ADX15>25 (1) — pencerede en yakın an ortalama 2,2 alt koşul eksik
- G3: EMA60 hizali (11), RSI15 35-48 (3) — pencerede en yakın an ortalama 2,1 alt koşul eksik
- G4: close<BB.alt15 (14), RSI15<30 (2) — pencerede en yakın an ortalama 2,2 alt koşul eksik
- Veto nedenleri (varyant×fırsat): {'spread': 12}
- Kitap engelleri (varyant×fırsat): {'limit_dolu': 3}

### 5. Giriş koşulu doğruyken piyasa ne yaptı? (15 dk ileri bakış, betimleme)

| Giriş | (Parite, an) | Parite | Ort. ulaşılabilir en iyi | Maliyeti aşan pay | ≥ %0,5 pay | 15 dk sonunda ort. (tam pencere) |
|---|---|---|---|---|---|---|
| G0 | 73 | 1 | %-0,11 | %23,3 | %0,0 | — |
| G1 | 2012 | 34 | %-0,23 | %8,3 | %0,0 | %-0,35 |
| G2 | 191 | 5 | %-0,19 | %8,9 | %0,0 | — |
| G3 | 590 | 14 | %-0,16 | %23,9 | %2,7 | %-0,46 |
| G4 | 22 | 1 | %-0,14 | %0,0 | %0,0 | — |
| Tüm anlar (taban) | 42873 | 93 | %-0,24 | %15,0 | %0,7 | %-0,36 |

Not: aynı paritenin ardışık anları birbirine bağımlıdır; bu tablo istatistiksel test değildir.

### 6. Veto edilen sinyaller kâr kaçırdı mı? (15 dk ileri bakış)

| Karar | Benzersiz (parite, an) | Ölçülebilen | Ort. ulaşılabilir en iyi | Maliyeti aşan pay | ≥ %0,5 pay | Medyan spread | Tek fiyat adımı payı |
|---|---|---|---|---|---|---|---|
| spread | 2597 | 1765 | %-0,23 | %11,2 | %0,0 | %0,09 | %60,3 |
| asya_gecesi | 494 | 489 | %-0,19 | %3,5 | %0,0 | %0,02 | %84,0 |
| girdi | 41 | 32 | %-0,20 | %18,8 | %0,0 | %0,03 | %73,2 |

F1 spread sınırı (%0,05) en dar anında bile aşılan, yani yapısal olarak hiç girilemeyen parite: 45 / 93: BTTCUSDT (%2,74), WLFIUSDT (%1,48), BONKUSDT (%0,52), KAIAUSDT (%0,43), IOTAUSDT (%0,39), JASMYUSDT (%0,36), ENSUSDT (%0,36), SHIBUSDT (%0,31), PEPEUSDT (%0,27), RUNEUSDT (%0,22), ETCUSDT (%0,22), DCRUSDT (%0,21), NEXOUSDT (%0,18), DOTUSDT (%0,18), OPUSDT (%0,16), ZROUSDT (%0,15), IMXUSDT (%0,14), TRUMPUSDT (%0,13), GRAMUSDT (%0,13), FETUSDT (%0,11), KITEUSDT (%0,11), PENDLEUSDT (%0,11), ATOMUSDT (%0,10), ENAUSDT (%0,10), ALGOUSDT (%0,10), ARBUSDT (%0,10), RENDERUSDT (%0,09), WIFUSDT (%0,09), THETAUSDT (%0,08), XLMUSDT (%0,08), ADAUSDT (%0,08), CRVUSDT (%0,08), SUNUSDT (%0,08), MORPHOUSDT (%0,08), CAKEUSDT (%0,07), FLOKIUSDT (%0,07), GRTUSDT (%0,07), TAOUSDT (%0,07), ICPUSDT (%0,07), BCHUSDT (%0,05), LDOUSDT (%0,05), JUPUSDT (%0,05), XTZUSDT (%0,05), ARUSDT (%0,05), STXUSDT (%0,05).

"Tek fiyat adımı payı": spread, paritenin bu veride görülen en dar spread'inin 1,5 katından küçük — yani veto edilen spread çoğunlukla paritenin yapısal (fiyat adımı kaynaklı) asgari spread'i.

### 7. Alınan işlemler: ne kadarını yakaladı, çıkış olmasaydı ne olurdu

#### Tüm kapanmış işlemler (görüntü verisinden bağımsız)

| Grup | İşlem | Kazanan | Toplam | Ort. sonuç |
|---|---|---|---|---|
| Veri boşluğundan etkilenmeyen | 153 | 12 | -45,09 USDT | %-0,59 |
| Veri boşluğu boyunca açık kalan | 29 | 16 | +12,62 USDT | %+0,87 |

| Çıkış nedeni (boşluksuz) | İşlem | Kazanan | Ort. sonuç | Ort. kayıtlı brüt MFE |
|---|---|---|---|---|
| sinyal_bozuldu | 63 | 2 | %-0,47 | %+0,00 |
| ilerleme_yok | 51 | 0 | %-0,66 | %+0,01 |
| basabas | 20 | 9 | %-0,14 | %+0,88 |
| iz_suren_%1 | 17 | 1 | %-1,12 | %+0,31 |
| sikilasan_iz | 1 | 0 | %-2,11 | %+0,08 |
| felaket_stop | 1 | 0 | %-3,14 | %+0,48 |

**Kâr gördü ama zararla/başabaşta kapandı** (brüt MFE ≥ %0,60, sonuç ≤ 0; boşluksuz): 15 işlem.

| Varyant | Parite | Giriş (UTC) | Kayıtlı brüt MFE | Sonuç | Çıkış nedeni |
|---|---|---|---|---|---|
| V04 | XLMUSDT | 12-11 06:23 | %+1,28 | %-0,20 | basabas |
| V06 | XLMUSDT | 12-11 06:24 | %+1,28 | %-0,20 | basabas |
| V10 | XLMUSDT | 12-11 06:23 | %+1,28 | %-0,20 | basabas |
| V12 | XLMUSDT | 12-11 06:24 | %+1,28 | %-0,20 | basabas |
| V05 | SENTUSDT | 12-11 08:10 | %+1,05 | %-0,58 | basabas |
| V11 | SENTUSDT | 12-11 08:10 | %+1,05 | %-0,58 | basabas |
| V07 | ALGOUSDT | 12-11 05:23 | %+1,00 | %-0,40 | iz_suren_%1 |
| V07 | SENTUSDT | 12-11 07:59 | %+0,88 | %-0,74 | iz_suren_%1 |
| V05 | KITEUSDT | 12-11 08:05 | %+0,85 | %-0,28 | basabas |
| V11 | KITEUSDT | 12-11 08:05 | %+0,85 | %-0,28 | basabas |
| V05 | ALGOUSDT | 12-11 07:40 | %+0,79 | %-0,00 | basabas |
| V11 | ALGOUSDT | 12-11 07:40 | %+0,79 | %-0,00 | basabas |
| V07 | ALGOUSDT | 12-11 07:35 | %+0,79 | %-0,79 | iz_suren_%1 |
| V09 | ALGOUSDT | 12-11 07:34 | %+0,69 | %-0,89 | iz_suren_%1 |
| V18 | SENTUSDT | 12-11 08:17 | %+0,67 | %-0,82 | basabas |

#### Görüntü verisiyle örtüşen işlemler

Görüntü verisiyle örtüşen kapanmış işlem: 30 (diğerleri veri kapsamı dışında). "Tutarken en iyi": giriş fiyatından, tutulan süre içinde (veri varsa) temkinli satışla ulaşılabilecek en iyi net sonuç. "Kayıtlı brüt MFE": laboratuvarın bid ile tuttuğu en yüksek an (komisyonsuz).

| Varyant | Parite | Giriş (UTC) | Süre | Çıkış nedeni | Sonuç | Giriş dolumu − son fiyat | Tutarken en iyi | Kayıtlı brüt MFE | Yakalama | 15 dk tutsa | 1 sa tutsa | 4 sa tutsa | Not |
|---|---|---|---|---|---|---|---|---|---|---|---|---|---|
| V05 | AVAXUSDT | 12-11 19:14 | 30 dk | ilerleme_yok | %-0,53 | %+0,05 | %-0,25 | %-0,02 | — | — | — | — | çıkış veri dışında |
| V07 | XLMUSDT | 12-11 19:14 | 44 dk | iz_suren_%1 | %-1,34 | %+0,08 | %-0,28 | %-0,08 | — | — | — | — | çıkış veri dışında |
| V11 | AVAXUSDT | 12-11 19:14 | 30 dk | ilerleme_yok | %-0,53 | %+0,05 | %-0,25 | %-0,02 | — | — | — | — | çıkış veri dışında |
| V24 | AVAXUSDT | 12-11 19:15 | 30 dk | ilerleme_yok | %-0,53 | %+0,02 | %-0,22 | %+0,00 | — | — | — | — | çıkış veri dışında |
| V24 | POLUSDT | 12-11 19:15 | 31 dk | ilerleme_yok | %-0,17 | %+0,00 | %-0,17 | %+0,03 | — | — | — | — | çıkış veri dışında |
| V18 | LTCUSDT | 12-11 19:16 | 30 dk | ilerleme_yok | %-1,24 | %-0,20 | %-0,22 | %-0,02 | — | — | — | — | çıkış veri dışında |
| V15 | AVAXUSDT | 12-11 19:16 | 30 dk | ilerleme_yok | %-0,34 | %+0,00 | %-0,24 | %-0,04 | — | — | — | — | çıkış veri dışında |
| V16 | AVAXUSDT | 12-11 19:16 | 30 dk | ilerleme_yok | %-0,34 | %+0,00 | %-0,24 | %-0,04 | — | — | — | — | çıkış veri dışında |
| V05 | POLUSDT | 12-11 19:18 | 30 dk | ilerleme_yok | %-0,22 | %+0,02 | %-0,25 | %-0,02 | — | — | — | — | çıkış veri dışında |
| V11 | POLUSDT | 12-11 19:18 | 30 dk | ilerleme_yok | %-0,22 | %+0,02 | %-0,25 | %-0,02 | — | — | — | — | çıkış veri dışında |
| V15 | POLUSDT | 12-11 19:19 | 31 dk | ilerleme_yok | %-0,41 | %+0,00 | %-0,26 | %+0,02 | — | — | — | — | çıkış veri dışında |
| V16 | POLUSDT | 12-11 19:19 | 31 dk | ilerleme_yok | %-0,41 | %+0,00 | %-0,26 | %+0,02 | — | — | — | — | çıkış veri dışında |
| V07 | BCHUSDT | 12-11 19:19 | 34 dk | iz_suren_%1 | %-0,83 | %+0,00 | %+0,06 | %+0,58 | — | — | — | — | çıkış veri dışında |
| V08 | XRPUSDT | 12-11 19:24 | 0 dk | sinyal_bozuldu | %-0,24 | %+0,05 | %-0,25 | %-0,04 | — | — | — | — |  |
| V07 | MORPHOUSDT | 12-11 20:01 | 573 dk | iz_suren_%1 | %-1,80 | %+0,00 | %+0,18 | %+0,38 | — | %-0,50 | — | — | boşluk, çıkış veri dışında |
| V09 | MONUSDT | 12-11 20:04 | 570 dk | iz_suren_%1 | %-1,76 | %+0,02 | %+0,08 | %+0,29 | — | %-1,06 | — | — | boşluk, çıkış veri dışında |
| V08 | BNBUSDT | 12-11 20:05 | 30 dk | ilerleme_yok | %-0,16 | %-0,00 | %-0,13 | %+0,07 | — | %-0,34 | — | — |  |
| V19 | PYTHUSDT | 12-11 20:07 | 25 dk | sinyal_bozuldu | %-0,39 | %+0,00 | %-0,34 | %-0,15 | — | %-0,59 | — | — |  |
| V20 | PYTHUSDT | 12-11 20:07 | 25 dk | sinyal_bozuldu | %-0,39 | %+0,00 | %-0,34 | %-0,15 | — | %-0,59 | — | — |  |
| V23 | PYTHUSDT | 12-11 20:07 | 31 dk | ilerleme_yok | %-0,39 | %+0,00 | %-0,34 | %-0,15 | — | %-0,59 | — | — |  |
| V19 | LTCUSDT | 12-11 20:18 | 30 dk | ilerleme_yok | %-1,74 | %+1,38 | %-1,43 | %-0,03 | — | %-2,22 | — | — |  |
| V20 | LTCUSDT | 12-11 20:18 | 30 dk | ilerleme_yok | %-1,74 | %+1,38 | %-1,43 | %-0,03 | — | %-2,22 | — | — |  |
| V23 | LTCUSDT | 12-11 20:18 | 30 dk | ilerleme_yok | %-1,74 | %+1,38 | %-1,43 | %-0,03 | — | %-2,22 | — | — |  |
| V05 | BEAMXUSDT | 12-11 20:36 | 537 dk | sinyal_bozuldu | %-1,48 | %+0,00 | %+0,06 | %+0,26 | — | %-0,63 | — | — | boşluk, çıkış veri dışında |
| V08 | HBARUSDT | 12-11 20:36 | 0 dk | sinyal_bozuldu | %-0,22 | %-0,09 | %-0,22 | %-0,02 | — | %-0,29 | — | — |  |
| V11 | BEAMXUSDT | 12-11 20:36 | 537 dk | sinyal_bozuldu | %-1,48 | %+0,00 | %+0,06 | %+0,26 | — | %-0,63 | — | — | boşluk, çıkış veri dışında |
| V08 | TRXUSDT | 12-11 20:37 | 0 dk | sinyal_bozuldu | %-0,20 | %+0,00 | %-0,20 | %-0,04 | — | — | — | — |  |
| V18 | HBARUSDT | 12-11 20:44 | 2 dk | sinyal_bozuldu | %-0,18 | %+0,02 | %-0,18 | %-0,02 | — | — | — | — |  |
| V19 | PYTHUSDT | 12-11 20:49 | 2 dk | sinyal_bozuldu | %-0,42 | %+0,05 | %-0,30 | %-0,10 | — | — | — | — |  |
| V20 | PYTHUSDT | 12-11 20:49 | 2 dk | sinyal_bozuldu | %-0,42 | %+0,05 | %-0,30 | %-0,10 | — | — | — | — |  |

#### Çıkış nedeni dağılımı (boşluktan etkilenenler hariç)

| Çıkış nedeni | İşlem | Ort. sonuç | Ort. kayıtlı brüt MFE | Ort. 15 dk tutsa | 15 dk tutmak daha iyi |
|---|---|---|---|---|---|
| ilerleme_yok | 16 | %-0,67 | %-0,02 | %-1,52 | 0/5 |
| sinyal_bozuldu | 8 | %-0,31 | %-0,08 | %-0,49 | 0/3 |
| iz_suren_%1 | 2 | %-1,09 | %+0,25 | — | 0/0 |

#### Hâlâ açık pozisyonlar (gerçekleşmemiş; state.json + son görüntü)

Kapanmış işlemler yanlı bir örnektir: uzun tutulan kazananlar henüz kapanmadı. Anlık sonuç 12-12 05:46 UTC görüntüsünden, temkinli satış fiyatıyla ve komisyon düşülerek.

| Varyant | Parite | Giriş (UTC) | Tepe (brüt) | Dip (brüt) | Anlık net | Anlık (50 USDT) |
|---|---|---|---|---|---|---|
| V07 | JSTUSDT | 12-11 07:27 | %+4,95 | %-0,04 | %+5,06 | +2,53 USDT |
| V06 | JSTUSDT | 12-11 07:39 | %+4,62 | %-0,36 | %+4,73 | +2,36 USDT |
| V12 | JSTUSDT | 12-11 07:39 | %+4,62 | %-0,36 | %+4,73 | +2,36 USDT |
| V05 | JSTUSDT | 12-11 08:38 | %+4,56 | %-0,02 | %+4,66 | +2,33 USDT |
| V11 | JSTUSDT | 12-11 08:38 | %+4,56 | %-0,02 | %+4,66 | +2,33 USDT |
| V15 | JSTUSDT | 12-11 09:03 | %+4,28 | %-0,07 | %+4,39 | +2,19 USDT |
| V16 | JSTUSDT | 12-11 09:03 | %+4,28 | %-0,07 | %+4,39 | +2,19 USDT |
| V24 | JSTUSDT | 12-11 09:12 | %+4,16 | %-0,05 | %+4,27 | +2,13 USDT |
| V19 | AVAXUSDT | 12-11 20:20 | %+4,83 | %-0,09 | %+4,21 | +2,10 USDT |
| V20 | AVAXUSDT | 12-11 20:20 | %+4,83 | %-0,09 | %+4,21 | +2,10 USDT |
| V23 | AVAXUSDT | 12-11 20:20 | %+4,83 | %-0,09 | %+4,21 | +2,10 USDT |
| V18 | AVAXUSDT | 12-11 19:21 | %+4,44 | %-0,46 | %+3,82 | +1,91 USDT |
| V09 | JSTUSDT | 12-11 20:03 | %+2,26 | %-0,20 | %+2,37 | +1,19 USDT |
| V09 | ADAUSDT | 12-11 08:00 | %+1,94 | %-0,16 | %+1,73 | +0,87 USDT |
| V17 | KAIAUSDT | 12-11 07:55 | %+1,75 | %-0,44 | %+1,11 | +0,55 USDT |
| V08 | SKYUSDT | 12-11 20:13 | %+1,37 | %-0,02 | %+0,94 | +0,47 USDT |
| V08 | WLDUSDT | 12-11 19:22 | %+0,64 | %-0,99 | %+0,44 | +0,22 USDT |
| V07 | XLMUSDT | 12-12 05:33 | %-0,08 | %-0,08 | %+0,20 | +0,10 USDT |
| V01 | JSTUSDT | 12-12 05:33 | %-0,05 | %-0,05 | %+0,06 | +0,03 USDT |
| V02 | JSTUSDT | 12-12 05:33 | %-0,05 | %-0,05 | %+0,06 | +0,03 USDT |
| V03 | JSTUSDT | 12-12 05:33 | %-0,05 | %-0,05 | %+0,06 | +0,03 USDT |
| V18 | FILUSDT | 12-11 20:27 | %+0,43 | %-0,13 | %-0,25 | -0,13 USDT |
| V07 | XRPUSDT | 12-12 05:33 | %-0,01 | %-0,03 | %-0,28 | -0,14 USDT |
| V17 | SUNUSDT | 12-11 06:54 | %-0,08 | %-0,38 | %-0,35 | -0,18 USDT |
| V17 | FILUSDT | 12-11 19:31 | %+0,28 | %-0,65 | %-0,78 | -0,39 USDT |
| V15 | BEAMXUSDT | 12-11 20:38 | %+0,20 | %-1,34 | %-1,36 | -0,68 USDT |
| V16 | BEAMXUSDT | 12-11 20:38 | %+0,20 | %-1,34 | %-1,36 | -0,68 USDT |
| V24 | BEAMXUSDT | 12-11 20:38 | %+0,20 | %-1,34 | %-1,36 | -0,68 USDT |

### 8. Kâr edilebilirdi ama program şöyle davrandı — otomatik çıkarımlar

- 16 fırsatın 12'ine hiçbir varyant girmedi; toplam potansiyel (her birine 50 USDT) +6,82 USDT.
- Varyant×fırsat kararlarının %77,1'inde giriş koşulu fırsat penceresi boyunca hiç sağlanmadı: kaçırmanın ana nedeni veto ya da limit değil, giriş tanımı.
- Fırsata girilen 12 varyant-durumunda giriş, ideal başlangıca göre ortalama -22,2 dk (eksi = fırsattan önce girip pozisyonda bekliyordu).
- G0 koşulu doğruyken maliyeti aşan pay %23,3 (taban %15,0; 73 an, 1 parite).
- G1 koşulu doğruyken maliyeti aşan pay %8,3 (taban %15,0; 2012 an, 34 parite).
- G2 koşulu doğruyken maliyeti aşan pay %8,9 (taban %15,0; 191 an, 5 parite).
- G3 koşulu doğruyken maliyeti aşan pay %23,9 (taban %15,0; 590 an, 14 parite).
- G4 koşulu doğruyken maliyeti aşan pay %0,0 (taban %15,0; 22 an, 1 parite).
- Spread vetosu 2597 benzersiz (parite, an) engelledi; medyan spread %0,09, %60'i tek fiyat adımı genişliğinde. Bu anların %11,2'inde 15 dk içinde maliyeti aşan an vardı.
- Alınan 8 işlemin 0'inde yalnızca 15 dk tutmak, gerçekleşen çıkıştan daha iyi olurdu (karşı-olgusal; tek dönem).
- Veriyle örtüşen 30 işlemin yalnız 5'inde kayıtlı brüt MFE gidiş-dönüş komisyonunu (%0,2) aştı: kapanan işlemlerde sorun çoğunlukla çıkış değil, girişten sonra kâr alanı oluşmaması.
- Veriyle örtüşen 30 işlemin 3'inde giriş dolumu o anki son fiyatın en az %0,25 üstünde (bayat ask); bu işlemlerin ortalama sonucu %-1,74.
- Buna karşılık 28 açık pozisyonun 21'i şu an kârda (toplam +30,16 USDT); kapanmış işlem istatistikleri kazananları henüz içermiyor.

