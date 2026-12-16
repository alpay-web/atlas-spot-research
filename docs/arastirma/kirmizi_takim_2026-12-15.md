# Kırmızı takım incelemesi: atlas-spot-research (2026-12-15, 12-16 güncellemesiyle)

Yazan: projeyi daha önce görmemiş bağımsız eleştirmen. Görev: projeyi yöntem, veri, istatistik ve hedef düzeyinde
yıkmaya çalışmak. Kod ve kayıtlar salt okundu; bu dosya dışında hiçbir şey değiştirilmedi.

Okunanlar: CLAUDE.md, lab/GUNLUK.md (12-16 20:57 nöbetine kadar), lab/DENEMELER.md, lab/strategies.py, lab/run.py,
lab/broker.py, lab/tv_recorder.py, lab/populasyon/*.py (arama, uzay, istatistik başlıkları), docs/arastirma/*.md,
docs/atlas-inceleme/ikinci_gecis_2026-12-11.md, lab/aileler/*.md, lab/altyapi/ALTYAPI.md, lab/analiz/FIRSAT.md.
Veri: /home/claude/canli_veri/ (trades.jsonl 322 işlem, gaps.jsonl, 7 saatlik snap dosyası = 1.492 görüntü,
signals.jsonl 38.673 satır, errors.jsonl 6.463 satır). Hesap betikleri bu incelemede yazıldı ve tekrarlanabilir
(yöntem her maddede tarif edildi). Rakamlar 322 işlemlik dosyadandır; GUNLUK 12-16 nöbeti (367 işlem, boşluksuz 218,
ort. %-0,50) aynı tabloyu verir.

---

## 0. Tek cümlelik hüküm

Bu proje şu anki haliyle **kâr getiren bir sistem bulamaz; bulduğunu sanırsa da büyük olasılıkla yanılır.** Sebep strateji
fikirleri değil: (a) ölçüm aracı (bayat, 30 sn kuantize TV verisi + kâğıt dolum) beklenen avantajdan daha büyük hata
üretiyor, (b) çalışma süresi %7 olduğu için kabul ölçütüne aylarca ulaşılamıyor, (c) varyant ve popülasyon enflasyonu
çoklu test eşiğini ulaşılamaz yere taşıyor, (d) hedef ("çok yüksek getiri", parası olmayan bir hesapla) gerçekçi değil.

---

## 1. En ciddi 10 eleştiri (önem sırasıyla)

### E1. Lab neredeyse hiç çalışmıyor: 108 saatte 8,4 saat veri (%7,7). 12-16 itibarıyla ~133 saatte ~9,5 saat (~%7).

**İddia.** Projenin kanıt üretme hızı sıfıra yakın; asıl darboğaz strateji değil, ağ ve süreklilik.

**Kanıt.**
- gaps.jsonl: 9,87 sa (12-11 09:22→19:14, bulut 403), 8,7 sa (gece ağ), 0,67 sa, **81,1 sa** (12-12 08:30→12-15 17:35).
  GUNLUK 12-16: bir **23,2 saatlik** kesinti daha (12-15 18:36→12-16 17:50). İlk işlemden state.json'a kadar 108,8 saatin
  100,4 saati boşluk → canlı veri **8,4 saat (%7,7)**; 12-16 kesintisiyle oran yine ~%7.
- errors.jsonl: 4.521 TLS el sıkışma zaman aşımı, 1.825 DNS hatası ("nodename nor servname"), 69 vekil 403, 44 bağlantı reddi.
  Lab süreci ayakta, ağ değil. GUNLUK 12-08:50 notu: Türk ISS'inde global borsaları ve BtcTurk'ü bile kesen bir filtre şüphesi.
- Boşluksuz işlemlerin günlere dağılımı: 12-11: 153, 12-12: 55, 12-15: 4. Yani "5 günlük deney" fiilen **iki sabah**.
- Snap verisi: 1.492 görüntü ≈ 4,1 saat; en uzun kesintisiz parça 97 dk. "Kaçan fırsat" raporu ~78 dk, mikro yapı raporu ~133 dk veriye dayanıyor.

**Sonuç.** Her stratejik tartışma (öğrenen katman, popülasyon, yeni aileler) şu an üzerinde sonuç üretilemeyecek bir
altyapıya inşa ediliyor. Boşlukta açık kalan pozisyonlar (110→149 işlem) gürültüyü daha da artırıyor: en büyük iki sonuç
(V17 KAIA %+18,5, V07 NEAR %-9,4) tam olarak çıkış kuralı çalışamayan boşluk işlemleri.

**Düzeltme.** Yeni varyant/aile ekleme **dondurulsun**; tek hedef 14 gün boyunca ≥%95 çalışma süresi. Somut: ağ kesintisi
için otomatik bildirim (heartbeat > 5 dk ise sahibe uyarı), Mac'in uyku/ağ ayarları, kesinti sırasında açık pozisyonların
"bilinmez" olarak kapatılıp istatistikten tamamen çıkarılması (şu an "ilk yeni fiyattan" kapanıyor: run.py `cancel_buys`
yalnız alışları iptal ediyor, satışlar ve açık pozisyonlar sürüyor). Bölge kısıtını aşmadan yapılabilecek tek ciddi
iyileştirme: sahibin kontrolündeki, kısıtsız bir ülkede yasal olarak çalışan küçük bir sunucu — bu "vekil ile aşma" değil,
ama kural 3 yorumu sahibe ait (Soru 2).

### E2. Veri kaynağı, test edilen ufukta fiziksel olarak avantaj taşıyamaz

**İddia.** TV tarayıcısıyla 30 dakikanın altındaki kararlar ağırlıkla gürültü + maliyettir; 5 dakikanın altı anlamsız.

**Kanıt (bu incelemede 1.492 görüntüden ölçüldü; canli_mikro_yapi.md ile uyumlu).**

| Alan | 10 sn'de değişme oranı | Güncellemeler arası medyan | p90 |
|---|---|---|---|
| close | %15,7 | 40 sn (BTC/ETH tam 30 sn) | 110 sn |
| bid / ask | %6,6 / %6,5 | 100 sn | 210-220 sn |
| RSI\|15, EMA9\|15, change\|5 | ~%17 | 40 sn | 100-110 sn |

- close, bayat bid-ask aralığının **dışında: gözlemlerin %32,5'i**; ask<bid (çapraz kotasyon) 1.644 kez. En yavaş
  pariteler (SHIB, SUN, IOTA) bid'i 9-12 dk'da bir güncelliyor.
- Hareket büyüklüğü (close, |log getiri| medyanı): 30 sn **0 bp** (%56 sıfır), 1 dk 3 bp, 5 dk 10 bp, 15 dk 18 bp,
  30 dk 24 bp, 60 dk 38 bp. Gidiş-dönüş maliyet = %0,2 komisyon + spread (59/93 paritenin medyan TV spread'i > 5 bp).
  Yani **15 dakikalık tipik hareket bile maliyetin altında**; 60 dk'da hareketlerin ancak %72'si 20 bp'yi geçiyor (yönsüz).
- Bilginin yaşı: close 30 sn'lik basamakla geliyor + 10 sn çekim → ortalama ~20-25 sn gecikme (TV'nin kendi gecikmesi hariç,
  ölçülemedi). Gecikme hatasının oynaklık cinsinden payı ≈ √(25 sn / ufuk): 5 dk ufukta ~%29, 30 dk'da ~%12, 4 sa'te ~%4.
- canli_mikro_yapi.md: ölçülen tüm öngörücü etkiler %0,01-0,10 (maliyetin 1/2-1/20'si); BTC öncülüğü 1 dk'da ~%0,05.

**Sonuç.** Mevcut varyantların tutma süresi medyanı **14 dk**, işlemlerin %41'i 5 dk'nın altında kapanıyor (87/212),
%15'i 1 dk'nın altında. Bu ufukta veri ne sinyal ne de dolum için güvenilir. Dakika ölçeğindeki her fikir (BTC öncülüğü,
CUSUM olay girişi, çeyrek saat akış, yuvarlak sayı stop avı) bu veriyle **ölçülemez**, sadece maliyet ödenir.

**Düzeltme.** Asgari karar ufku 1 saat, tercihen 4 sa-günlük. Çıkış kuralları "dakika içinde sinyal bozuldu" türünden
arındırılmış ailelere geçilsin. Dakika altı bir fikir ancak gerçek borsa akışı (yasal erişimle) mümkün olunca test edilsin.

### E3. "Bilgi tabanlı girişler rastgeleden kötü" sonucu yanlış kurulmuş bir kontrole dayanıyor

**İddia.** V08 rastgele kontrol değil, **maliyet ölçeri**dir; karşılaştırma elmayla armut.

**Kanıt.** V08 = R0 + E4. E4'ün "15m EMA9<EMA21 → çık" kuralı rastgele girişlerin yarısında girişte zaten doğru.
Boşluksuz 30 V08 işleminin **25'i `sinyal_bozuldu` ile çıkmış, medyan tutma 0,2 dk (12 sn, bir görüntü)**; ort. %-0,25 =
%0,2 komisyon + spread. V18 (aynısı B2) medyan 1,7 dk = B2'nin kotasyon yenilenmesini beklemesi (100 sn). Bilgi tabanlı
V05/V11 ise medyan 30 dk tutuyor (`ilerleme_yok`). Daha uzun tutulan pozisyonun daha çok kaybetmesi "bilgi değersiz"
demek değil, sadece "30 dk'lık getiri negatif ve gürültülü" demek. Aynı çıkışlı rastgele kontrol (V09 R0+E0) %-1,31 ile
G0/G1 kadar kötü (4 işlem).

**Sonuç.** GUNLUK 12-15 20:55'teki yorum ("mevcut girişlerin rastgeleye üstünlüğü yok") doğru olabilir ama veri bunu
göstermiyor; veri hiçbir şey göstermiyor. Popülasyon motorunun "rastgele popülasyonun üst %5'i" ölçütü de, rastgele üyeler
farklı çıkış/tutma dağılımına sahipse aynı hatayı ölçekli tekrarlar.

**Düzeltme.** Her aday için **eşleştirilmiş** kontrol: aynı çıkış yığını, aynı veto, aynı saat dağılımı, giriş anı ve
paritesi rastgele (ya da adayın giriş anlarında rastgele başka parite). Karşılaştırma tutma süresine göre normalize edilsin.

### E4. Ölçüm hatası, aranan avantajdan büyük: dolum modeli sonucu ~15-30 bp oynatıyor

**İddia.** Kâğıt sonuçların gerçek hesaba taşınma yanlılığı, aranan kenarın (10-20 bp) mertebesinde ya da üstünde;
işaretini bile bilmiyoruz.

**Kanıt.**
- Aynı kural, iki dolum modeli: V05 (B1) ort. %-0,47 (18 işlem), V15 (B2) %-0,79 (13 işlem); aynı sinyalden doğan eşleşen
  13 çiftte B2-B1 farkı ort. **-14 bp** (medyan -4). B2 giriş kayması p90 18 bp, çıkış kayması ort. 8 bp / p90 27 bp;
  B1'de kayma her zaman 0 (bayat kotasyondan dolum — gerçekçi değil).
- firsat_analizi: LTC'de B2 dolumu son fiyatın %1,38 üstünde (bayat ask). B2 kötümser, B1 iyimser; gerçek hangisine
  yakın bilinmiyor, çünkü **gerçek emir defteri hiç görülmedi** (broker.py başlık notu: "50 USDT'lik emir en iyi seviyeye
  sığar" varsayımı).
- Gerçek hesapta olup kâğıtta olmayanlar: (1) Binance LOT_SIZE / stepSize yuvarlaması — 50 USDT'lik alışta adet aşağı
  yuvarlanır, satışta komisyon coin'den kesildiyse bakiye "toz" kalır; (2) NOTIONAL alt sınırı (genelde 5 USDT, sorun değil
  ama kısmi satışta olur); (3) piyasa emrinin gerçekten defterin üstüne vurması: düşük fiyatlı paritelerde tek fiyat adımı
  8-11 bp (XLM, ADA %0,08, KITE %0,11 — firsat_analizi); (4) API gecikmesi + ATLAS'ın kendi "dinamik kayma" döngüsü
  (inceleme Y5: girişte 15 sn'ye kadar); (5) BNB ile %25 komisyon indirimi kâğıtta yok (lehte, ~5 bp/gidiş-dönüş).
- Kanıtlanamayan ama kritik: B3 (high|1/low|1 dokunuşu) da TV'nin bayat 1 dk mumlarından besleniyor; dolum gerçekçiliğini
  artırmaz, sadece başka bir varsayım ekler.

**Sonuç.** Kâğıt sonuç "+%0,10/işlem" çıksa bile gerçek hesapta beklenen aralık kabaca -%0,2…+%0,2. Bu veriyle
pozitif bir kâğıt sonuç kabul için yeterli değil, negatif sonuç da reddetmek için tam yeterli değil.

**Düzeltme.** (a) Ufku büyüt (E2): 4 saatlik tutuşta 15-30 bp ölçüm hatası sinyalin küçük bir parçası olur. (b) Gerçeğe
geçmeden önce **küçük gerçek emirlerle dolum kalibrasyonu** (sahibin kararı; kural 1 değişikliği gerektirir — Soru 1):
örn. 20 işlemlik, 10-15 USDT'lik, sinyalden bağımsız "kayma ölçüm" seti. Para yoksa, en azından Binance TR (api.binance.me,
erişilebilir) herkese açık derinlik verisiyle — kimlik doğrulamasız, yasal — paralel kotasyon kaydı.

### E5. Kabul ölçütü bu hızla matematiksel olarak ulaşılamaz; popülasyon motoru bunu daha da kötüleştiriyor

**İddia.** Kabul ölçütü (≥3 dönem × ≥3 gün × ≥30 işlem, DSR>0,95, rastgele popülasyonun üst %5'i, iki rejim) dürüst;
ama mevcut çalışma süresi ve deneme sayısıyla hiçbir aday aylarca bu ölçüte ulaşamaz.

**Kanıt (hesap).** Boşluksuz 212 işlemde işlem başı sd ≈ 59 bp (30 dk tutuşlarda 50-95 bp). DSR>0,95 için gereken
işlem sayısı (normal yaklaşım, SR0 = beklenen maksimumun Bailey-López de Prado formülü, denemeler arası SR varyansı 1/n):

| Gerçek avantaj / sd | M=1 | M=24 | M=100 | M=10^4 | M=10^6 | M=10^9 | M=10^12 |
|---|---|---|---|---|---|---|---|
| 10 bp / 60 bp (SR 0,17) | ~100 | ~500 | ~640 | ~1.100 | ~1.550 | ~2.180 | ~2.780 |
| 20 bp / 60 bp (SR 0,33) | ~26 | ~120 | ~160 | ~290 | ~390 | ~550 | ~700 |

- Hız: en sık işlem yapan bilgi tabanlı varyant (V05) 8,4 canlı saatte 18 işlem ≈ 2/saat (3 pozisyon limiti ve 15 dk
  bekleme tavanı ~6/saat). %100 çalışmada ≈ 50/gün; **gözlenen %7 çalışmada ≈ 3-4/gün**.
- Ölçütün kendisi: 3 dönem × 3 gün = en az 9 takvim günü kesintisiz veri, artı seçim sonrası bir dönem, artı yükselen ve
  düşen rejim. %100 çalışmayla en iyi ihtimalle 3-6 hafta; %7 çalışmayla **4-8 ay**. Gerçekçi bir 10 bp kenar için
  (M=24 bile) ~500 işlem → %100 çalışmayla ~10 gün, %7 ile ~5 ay — tek varyant için.
- Bağımsızlık abartılıyor: 212 işlem yalnız **136 benzersiz (parite, giriş anı)** olayından ve 44 pariteden geliyor;
  V05=V11, V15=V16, V19=V20 **tamamen aynı işlem dizisi** (E5'in BTC şoku çıkışı hiç tetiklenmemiş). Fırsatların çoğu
  ortak piyasa dönüşleri (firsat_analizi: 5-10 numaralı fırsatlar aynı 5 dk'da). Etkin n, ham n'nin kabaca yarısı.
- Popülasyon motoru: lab/populasyon/uzay.py "varsayılan uzay ~10^12 üye"; arama.py her nesilde yalnız o neslin canlı
  verisiyle Σr/√(n+n0) puanlayıp en iyileri tutuyor, kalanı budayıp komşu mutantlar ekliyor; "ziyaret edilen her üye deneme
  sayısına girer". Sonuç ikili kıskaç: (i) deneme sayısı dürüst sayılırsa (M→10^5-10^6), eşik ~1.500 işleme çıkar →
  hiçbir üye geçemez; (ii) "etkin deneme" kümelemesiyle M küçültülürse, nesil başına birkaç işlemle yapılan seçim tamamen
  gürültü seçer (sd 60 bp, n=5 → ortalamanın standart hatası 27 bp, aranan kenarın üstünde) ve seçilen üyeler regresyonla
  geri döner. Evrimsel arama, sinyal/gürültü oranının ~0,1 olduğu yerde **gürültüyü optimize eder**.

**Sonuç.** "Milyar parametre" fikri burada yararsız değil **zararlı**: veri bant genişliği (saatte ~2 bağımsız olay/
strateji) sabitken uzayı büyütmek yalnızca çoklu test cezasını büyütür. 10^9 üyeli uzayı keşfetmek için ~10^9 × 30 işlem
gerekir; elde olan toplam ~10^2.

**Düzeltme.** Popülasyon motoru dondurulsun ya da en fazla **5-10 önceden yazılmış, mekanizmaya dayalı** adayla sınırlansın.
Aktif deneme sayısı üst sınırı yazılsın (örn. aynı anda ≤ 8 varyant, toplam ≤ 30). Kopya varyantlar (V11, V16, V20)
istatistikte tek deneme sayılsın.

### E6. Hedef gerçekçi değil ve kabul ölçütüyle çelişiyor

**İddia.** "Çok yüksek getiri" + "parası olmayan perakende hesap" + "Binance spot top-100" + "kısa vade" kombinasyonu için
ne literatür ne bu lab'ın kendi verisi bir dayanak sunuyor.

**Kanıt.**
- Bu lab: boşluksuz 218 işlem, 16 kazanan (%7), ort. %-0,50, toplam -54 USDT. 30+ işleme ulaşan tek varyant rastgele kontrol.
- Literatür (bilinen, hakemli): Barber, Lee, Liu, Odean (2014, "The cross-section of speculator skill", Tayvan gün içi
  işlemcileri): yıldan yıla öngörülebilir biçimde kârlı kalanlar %1'in altında. Chague, De-Losso, Giovannetti (2019,
  Brezilya vadeli gün içi işlemcileri): 300+ gün devam edenlerin %97'si zararda. Kripto tarafında belgelenen kalıcı
  faktörler (Liu & Tsyvinski 2021, Liu-Tsyvinski-Wu 2022: momentum, boyut) **haftalık-aylık** ufukta; dakika-saat ufkundaki
  etkiler projenin kendi mikro yapı raporunda maliyetin 1/2-1/20'si.
- Kâr ölçeği: 50 USDT/işlem ile %0,2'lik (zaten iyimser) kenar ve günde 20 işlem = 2 USDT/gün. Sermaye olmadan "gerçek kâr"
  anlamlı bir tutara ulaşamaz; kaldıraçsız spotta yüksek getiri ancak yüksek risk (yoğunlaşma, düşük likit coin) ile gelir.
- Çelişki: kabul ölçütü (DENEMELER 12-12 09:00) "birden fazla kez yüksek kâr" istiyor; DSR şartı ise yüksek *risk-ayarlı*
  getiri istiyor. Kısa vadede yüksek ham getiri tipik olarak yüksek oynaklıktır ve DSR'de cezalandırılır.

**Düzeltme (daha gerçekçi başarı tanımı).** "12 ay içinde, maliyet ve gerçekçi dolum sonrası, BTC'yi al-tut'a ve eşit
ağırlıklı top-20 sepetine karşı **daha düşük en büyük düşüşle benzer ya da daha iyi getiri** veren, haftada ≤ 10 işlem
yapan, en fazla 3-5 parametreli bir kural." Kısa vadeli ara hedef: "6 haftada, bir kuralın maliyet sonrası rastgele
eşleştirilmiş kontrolden ayrıştığını ya da ayrışmadığını DSR ile söyleyebilmek." Başarısızlığı erken ve ucuz öğrenmek
de başarıdır.

### E7. Varyant enflasyonu ve süreç: deneyin kendisi değişiyor, veri birikmiyor

**İddia.** Proje ölçmekten çok inşa ediyor; tasarım ölçüm hızından ~100 kat hızlı ilerliyor.

**Kanıt.**
- 12-11 tek gününde 24 varyant, ilk 33 işlemden (hepsi zararda) sonra V13-V18, 65 işlemden sonra V19-V22, sonra V23, V24.
  Her "düzeltme" küçük örneklemden yapılan **sonuç-güdümlü** seçim (V24'ün kendi notu: "Seçim etkisi olabilir").
  Kural 4 parametre değişikliğini yasaklıyor ama "kötü giden varyantın yanına tamir edilmiş kardeş eklemek" fiilen aynı
  aşırı uyum kanalı — yalnız deneme sayısına yansıması kalıyor, o da DENEMELER'de "24"te donmuş.
- Bekleyen: Sadık ATLAS + XA-XF, öğrenen katman X1/X2/X6, H1-H7, B3 eşleri, basit kurallar ailesi, alternatif veri
  vetoları (T1, K1, D1, O1, S1) ve deneysel X1-X5, popülasyon motoru (10^12 uzay). Toplam onlarca yeni deneme, ~10 saatlik
  veri üzerine.
- Ajan çokluğu: 12-11/12-12'de 4 araştırma + 2 uygulama + 2 analiz + popülasyon + entegrasyon + basit kurallar ajanı;
  birkaçı kullanım sınırında kesilip devam ettirildi. Belgeler toplam ~5.000 satır; canlı veri ~10 saat.
- Öğrenen katman X1 "2.000 etiket ısınma" istiyor (OGRENEN.md). %7 çalışmayla bu etiketler aylarca gelmez; Sadık ATLAS'ın
  4 sa göstergeleri 8,3 gün ısınma istiyor (GUNLUK 12-12 09:20) — 81 + 23 saatlik kesintilerle ısınma sürekli sıfırlanır.
- Lab'da yalnız 24 varyant çalışıyor; ama kod tabanı entegre edilmemiş 200+ testli modüllerle büyüyor (aileler, altyapı,
  populasyon). Entegrasyon riski ve çalışan lab'ı bozma riski artıyor; her yeniden başlatma state.json'a bağlı.

**Sonuç.** Odak kaybı. Varyant sayısı arttıkça (E5) eşik büyür, veri bölünür (her varyantın kendi 3 pozisyonu var;
pozisyon limiti varyant başına), dolayısıyla hiçbir şey sonuçlanmaz.

**Düzeltme.** WIP sınırı: aynı anda en fazla 1 entegrasyon, 1 analiz. Yeni varyant yalnız iki şartla: (1) mevcutlardan
biri kapanır (emekliye ayrılır), (2) 1 saatten uzun ufukta, mekanizması yazılı. DENEMELER'deki deneme sayacı her eklemede
güncellensin (şu an "24" ve popülasyon ayrı sayıyor).

### E8. Çıkış yığınları kendi kendini sabote ediyor; maliyet tamponu bayat veriyle tutarsız

**İddia.** Kayıpların önemli kısmı giriş değil, bayat veriye bağlanmış çıkış mekaniği.

**Kanıt.**
- Boşluksuz çıkış nedenleri: `sinyal_bozuldu` 102, `ilerleme_yok` 70, `basabas` 20, `iz_suren_%1` 17. Yani %81'i ya
  dakikalar içinde ya da tam 30 dk'da zorla.
- `basabas` (E4): "+60 bp görüldüyse +25 bp'ye düşünce çık" — ama +60 bp'yi gördüğü an bayat bid, dolum bir sonraki daha
  düşük fiyattan. firsat_analizi: 20 basabas çıkışının ort. en iyi anı %+0,88, ort. sonucu %-0,14.
- E0 (%1 iz süren) en yüksek **bayat bid**'e göre; bid 100 sn'de bir değiştiği için tepe hem geç hem eksik görülüyor;
  V07 7 işlemde 0 kazanan, ort. %-0,84.
- `ilerleme_yok` (30 dk'da +20 bp tepe yoksa çık): 30 dk'lık tipik hareket 24 bp; kural, hareketin yarısını rastgele keser.
- Mikro yapı raporu: RSI|15≥70 sonrası 15 dk negatif → G0/G1 momentum girişleri yerel tepede dolup, sonra kısa ufuklu
  çıkışla kesin zarara çevriliyor.

**Sonuç.** Ölçülen şey "giriş sinyali" değil "giriş + bayat veriye bağlı ani çıkış" bileşiği. Hiçbir giriş değerlendirilemez.

**Düzeltme.** Tek ve basit bir sabit çıkış (örn. 4 sa ya da 24 sa zaman çıkışı + geniş felaket stopu) tüm girişlerde ortak
kullanılsın; böylece girişlerin bilgisi ayrıştırılabilir. Çıkış optimizasyonu, giriş avantajı kanıtlandıktan sonra.

### E9. ATLAS'ın geçmiş "başarısı" ölçülmemiş; bu lab da ATLAS'ı test etmiyor

**İddia.** ATLAS'ın sahibine verdiği güvenin dayanağı yok; lab'ın G0'ı da ATLAS değil.

**Kanıt.**
- ikinci_gecis K4: dry_run=True iken SL/TP hiç simüle edilmiyor; K7: DRY-RUN alımları kaydedilmiyor, gerçek API anahtarıyla
  cüzdana bakıp sahte pozisyon açıyor → **ATLAS'ın DRY-RUN modu stratejiyi ölçemez**. Y1: PnL komisyonsuz (~%0,2/işlem
  şişik). Y7: arka plan thread'inde skor hep 50 → skor tabanlı kapılar/boyutlandırma fiilen çalışmıyor.
  K1/K5/K6: SELL retry NameError, düşüşte satışı engelleyen kayma koruması, yetim pozisyon. Bunlar canlı hesapta zararı
  büyüten hatalar.
- Sonuç: ATLAS'ın canlı ya da kâğıt kaydında görülen her kâr, komisyonsuz hesap ve çalışmayan skor nedeniyle en az
  %0,2/işlem iyimser; gerçek zararlar da hatalı çıkış yolları yüzünden muhtemelen büyütülmüş.
- Lab'daki G0 bir **yaklaşık** (atlas_bilgi_birikimi §4: skor≥80 kapısı, LWM, skor/Smart Exit çıkışı yok) ve boşluksuz
  yalnız 8 işlem yaptı (V01-V04, V10, V13). Lab sonuçları ATLAS hakkında hiçbir şey söylemiyor; ATLAS hataları da lab
  sonuçlarını açıklamıyor (lab ATLAS kodunu çalıştırmıyor). ATLAS hataları yalnızca **sahibin önceki deneyimini**
  açıklar: komisyonsuz PnL + engellenen düşüş satışları, "bot kazanıyor gibi görünüp hesap eriyor" deneyimini üretir.

**Düzeltme.** ATLAS için ayrı ve net karar: ya K1-K7, Y1, Y7 düzeltilip (gerçek emir koduna dokunmadan, yalnız kâğıt
simülatörle) Sadık ATLAS tek başına ve uzun ufukta değerlendirilir, ya da ATLAS bir "fikir kaynağı" olarak arşivlenir.
İkisini birden yürütmek (yaklaşık G0 + sadık V25 + XA-XF) aynı hipotezi 8+ kez test etmek demek.

### E10. Kural 2'nin bu uygulaması, korumak istediği şeyi korumadan ilerlemeyi durduruyor

**İddia.** Backtest yasağı aşırı uyumu önlemiyor (aşırı uyum şu an canlı veride, varyant ekleme ve fırsat analizinden
geliyor), ama elemeyi aylara yayıyor.

**Kanıt.**
- Aşırı uyum kanalları zaten açık: (1) ilk 33 zararlı işleme bakıp V19-V24 tasarlandı; (2) "kaçan fırsat" analizi geleceğe
  bakarak hipotez üretiyor (kendisi uyarıyor, doğru) ve bu hipotezler aynı ~78 dk'lık tek gecenin veriyle şekilleniyor;
  (3) popülasyon motoru canlı veride seçim yapıyor. Yani yasak, kanalı kapatmadı; sadece veri miktarını küçülttü.
- Maliyet: data.binance.vision (erişilebilir, GUNLUK 12-11) yıllarca 1 dk mum veriyor. Saat-gün ufkundaki bir kuralı
  kaba ama dürüst biçimde elemek dakikalar sürer; canlıda aynı eleme (E5) aylar.
- Önemli: 1 dk mum geçmişi TV'nin bayatlığı sorununu da taşımaz; tersine, saat ufkunda TV'den daha doğrudur.

**Sonuç.** Kural, amacın (aşırı uyum yok) aracı olarak etkisiz, maliyeti çok yüksek.

**Önerilen dürüst alternatif (kuralı çiğnemeden; karar sahibindir).** "Önceden kayıtlı, tek seferlik, dondurulmuş
dışarıda-tutma (holdout) elemesi":
1. Aday listesi (≤ 10 kural, parametreleri yuvarlak/literatür değerleri) DENEMELER.md'ye tarih ve hash ile yazılır.
2. Değerlendirme dönemi önceden seçilir ve mühürlenir (örn. 2024-01 → 2025-12, 1 sa barlar, sabit maliyet %0,1+spread
   vekili + 1 bar gecikme). Sonuçlara bakılmadan önce geçme ölçütü yazılır (örn. maliyet sonrası > 0 ve eşleştirilmiş
   rastgele kontrolün üst %5'i).
3. Değerlendirme **bir kez** koşulur; hiçbir parametre değiştirilmez; sonuç ne olursa kayda geçer.
4. Geçen adaylar yalnızca **eleme** sonucudur; "kazanan" sayılmaz. Kabul ölçütü yine canlıda ileriye dönük uygulanır.
   Geçemeyenler canlıya hiç alınmaz → canlı lab'ın kıt bant genişliği 2-3 adaya ayrılır.
5. Mühürlü dönem bir daha kullanılmaz (yeni aday listesi için yeni, daha sonraki dönem).
Bu, parametre ayarı içermez (kural 2'nin özü korunur), ama "hiç çalışmayan" fikirleri aylarca canlıda beklemeden eler.
Kural metni "strateji mantığında backtest yok" der; bu öneri bir değişiklik gerektirir, uygulanmadan önce sahip onayı şart.

---

## 2. Durdurulması gerekenler

1. **Yeni varyant/aile ekleme** (Sadık ATLAS deneysel XA-XF, H1-H7, alternatif veri vetoları, deneysel X1-X5) — çalışma
   süresi ≥%95'e çıkana ve mevcut lab 14 gün kesintisiz veri toplayana kadar.
2. **Popülasyon motoru (10^12 uzay) ve evrimsel arama** — veri bant genişliği bunu desteklemiyor; çoklu test cezasını
   büyütüp gürültüyü seçer (E5).
3. **Öğrenen katmanın (X1/X2/X6) entegrasyonu** — 2.000 etiket ısınması %7 çalışmayla aylar; ısınma sırasında yalnız
   karmaşıklık ve hata riski ekler.
4. **Dakika ufuklu hipotezler** (BTC öncülüğü, CUSUM olay girişi, çeyrek saat akış, stop avı) — veri bunları ölçemez (E2).
5. **Kopya varyantların ayrı raporlanması** (V11=V05, V16=V15, V20=V19): tek satır, tek deneme.
6. **"Bilgi tabanlı girişler rastgeleden kötü" ifadesinin** sonuç gibi yazılması (E3) — kontrol eşleşmiyor.
7. **Paralel ajan sayısı**: aynı anda ≤ 2. Her ajan çıktısı belge değil, ölçülebilir bir lab değişikliği ya da karar olmalı.

## 3. Devam etmeye değer olanlar

1. **Kural 1 (gerçek emir yok), kural 3 (bölge kısıtı aşılmaz), kural 6 (sır yok)** — doğru ve korunmalı.
2. **Önceden kayıt + deneme sayısı + DSR + kabul ölçütü** — yöntemsel olarak sağlam; sorun ölçüt değil, ölçüte veri
   yetiştirememek. Ölçüt korunmalı, sadece eşleştirilmiş kontrol ve etkin n ile düzeltilmeli.
3. **Veri kalitesi ölçümleri** (bid/ask 100 sn, close 30 sn, %32 aralık dışı) ve **canli_mikro_yapi.md** — projenin en değerli
   çıktısı: kısa vadenin maliyet duvarını dürüstçe gösteriyor. Sonucu ciddiye alınmalı.
4. **Kaçan fırsat analisti**'nin ileri bakış uyarıları ve "hipotez, kanıt değil" disiplini.
5. **ATLAS kod incelemesi** (K1-K7, Y1, Y7) — sahip ATLAS'ı gerçek parayla yeniden çalıştırmayı düşünürse en yüksek
   değerli iş bu hataların düzeltilmesidir; para kaybını doğrudan önler.
6. **Basit kurallar ailesi** — ama yalnız saat-gün ufkunda, ≤ 5 kural, ortak sabit çıkışla (E8).
7. **Altyapıdan:** 1 dk mum kaydı (lab'ın kendi verisinden) ve gösterge motoru, TV göstergelerinin bayatlığından bağımsız
   olmak için yararlı; B3 ise dolum gerçekçiliği iddiasıyla değil, yalnızca bir duyarlılık analizi olarak.

## 4. Sahibe 3 net soru

1. **Gerçek dolum kalibrasyonu:** Kâğıt sonuçların gerçeğe taşınma hatası (±15-30 bp) aradığımız avantajdan büyük.
   Hesaba para geldiğinde, stratejiden bağımsız, toplam ≤ 100 USDT'lik **küçük gerçek emirlerle kayma ölçümü** için kural 1'e
   istisna verir misiniz — yoksa proje kâğıtta kalmaya ve bu belirsizliği kabul etmeye mi karar veriyor?
2. **Altyapı:** %7 çalışma süresiyle hiçbir sonuç aylarca gelmez. Mac + ev interneti yerine, Binance'in hizmet verdiği ve
   yasal olarak erişilebilen bir ülkede sizin adınıza kiralanmış küçük bir sunucu kural 3'ün "vekil/ayna ile aşma" yasağına
   girer mi? Girmiyorsa onaylıyor musunuz; giriyorsa önceliğimiz Mac'in 14 gün kesintisiz çalışması mı?
3. **Hedef ve kural 2:** "Çok yüksek getiri" yerine "12 ayda BTC al-tut'tan daha düşük düşüşle benzer getiri, haftada ≤ 10
   işlem" başarı tanımını kabul ediyor musunuz; ve bu tanım altında, önceden kayıtlı **tek seferlik dondurulmuş geçmiş
   veri elemesine** (E10) izin veriyor musunuz (yalnız eleme için; kabul yine canlıda)?

---

## Ek: hesap yöntemi (tekrar için)

- Boşluk: gaps.jsonl'de > 60 sn kayıtlar; işlem [giriş, çıkış] bir boşlukla kesişiyorsa "boşluktan etkilenen".
  322 → 212 boşluksuz / 110 etkilenen (GUNLUK ile aynı); boşluksuz ort. -51 bp, medyan -32 bp, sd 59 bp, 13 kazanan.
- Brüt (komisyonsuz, exit/entry-1) boşluksuz ort. -31 bp; 13 işlem brüt tam 0 (bayat fiyat, aynı fiyattan gir-çık).
- Tazelik: ardışık görüntülerde (≤ 60 sn arayla) alan değeri değişti mi; değişimler arası süreler.
- Ufuk getirileri: close, kesintisiz parçalar içinde 3 görüntü adımla örneklenmiş |log getiri|.
- DSR tablosu: PSR(SR, n) > 0,95 ve SR0 = [(1-γ)Φ⁻¹(1-1/M) + γΦ⁻¹(1-1/(Me))]/√n, γ = 0,5772; çarpıklık/basıklık ihmal
  (gerçekte kalın kuyruk → gereken n daha büyük).
- B1/B2 eşleştirme: aynı parite, giriş zamanı farkı < 4 dk olan ilk eş.
