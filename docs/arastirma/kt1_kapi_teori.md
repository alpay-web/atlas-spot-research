# KT1'in BTC kapısı — teorik bedel (PLAN K9)

Yazıldığı tarih: 2026-12-30 09:30 İstanbul (koordinatör, PLAN K9).
**Bu not sonuç verisine bakmadan yazıldı.** KT1'in bütün sayıları sentetik bir rastgele yürüyüşten (`lab/analiz/kapi_teori.py`) ve
cebirden geliyor. Geçmiş fiyat verisi ve canlı işlem sonucu kullanılmadı. Bilinen tek canlı bilgi kapının durumu: 30 Aralık 00:10 UTC'de
kapı kapalıydı (15 aday vardı; GUNLUK 05:28). Bu bir getiri sonucu değil. KT1'in hâlâ hiç pozisyonu olmadı. Bu not V27–V29'un kodunu
ve parametresini değiştirmez (kural 4).

## 1. Kapı ne yapıyor

KT1 (V27) her gün 00:10 UTC'de karar verir. BTC'nin `Perf.1M` (yaklaşık 30 günlük getiri) değeri ≤ 0 ise **yeni giriş açmaz**.
Açık pozisyonlar ise kapıdan etkilenmez. Bu pozisyonlar en az 7 gün tutulur; sonra aday listesinin ilk 10'unda kaldıkça kalır.
KT1-R (V28) her gün KT1'in pozisyon sayısını kopyalar. Bu yüzden kapı KT1-R'yi de kapatır.
KT1b (V29) yalnız BTC ve ETH ile çalışır. Kapı kapalıyken ETH'nin trendi olumlu olsa bile ETH'ye giremez.

Kapı, piyasanın kendisi üzerinde bir zaman serisi momentum kuralıdır (Moskowitz, Ooi ve Pedersen 2012). Bunun arkasında üç fikir var:
- **Piyasa durumu:** Hisselerde momentum kârı neredeyse yalnızca piyasa yükselirken çıkar (Cooper, Gutierrez ve Hameed 2004, *Journal of Finance*, bellekten).
- **Çöküşten kaçınma:** Momentum çöküşleri, düşüş piyasasının ardından gelen sert dönüşlerde olur (Daniel ve Moskowitz 2016, bellekten).
  Bu çöküşler esas olarak uzun-kısa portföyün kısa bacağından gelir. KT1 yalnız uzun pozisyon taşır. Onun için asıl risk, piyasayla birlikte düşen
  yüksek betalı "kazananlar" sepetidir.
- **Kriptoda ön bulgu:** BTC'de 1–4 haftalık zaman serisi momentumu bildirilmiş (Liu ve Tsyvinski 2021, *RFS*; docs/notlar'daki kayıtta
  [doğrulanmadı]).

## 2. Dipten dönüşü kaçırmak: tanım gereği olan kısım

Kapı, BTC'nin fiyatı 30 gün önceki fiyatını geçtiği an açılır: P(t) = P(t−30). Bu yüzden açılış anında BTC dipten tam olarak
**P(t−30) / P(dip)** kadar yükselmiş olur. Başka bir deyişle, kapı her zaman açılıştan 30 gün öncesi ile dip arasındaki düşüşün geri
kazanılmasını kaçırır. Bu bir tahmin değil, kuralın tanımıdır.

Log fiyatta doğrusal bir V ele alalım: düşüş eğimi a, yükseliş eğimi b, L = 30 gün.

| V'nin biçimi | Kapı dipten kaç gün sonra açılır | Dipten kaçırılan log yükseliş |
|---|---|---|
| Simetrik (a = b) | L/2 = 15 gün | dipten önceki 30 günlük düşüşün yarısı |
| Genel | L·a/(a+b) gün | L·a·b/(a+b) |
| Çok sert dönüş (b ≫ a) | birkaç gün | dipten önceki 30 günlük düşüşün **neredeyse tamamı** |

Kriptodaki V'ler genellikle serttir; düşüş yavaş, dönüş hızlıdır. Bu yüzden kapı zaman olarak erken açılır, ama yüzde olarak dönüşün büyük
kısmını kaçırır. KT1'in kendi aday kuralı da (coinin 30 günlük getirisi > 0) aynı gecikmeyi coin düzeyinde taşır. Kapı bunun üstüne
piyasa düzeyinde ikinci bir gecikme ekler. Bu ek gecikmenin görüldüğü günler, adayların bulunduğu ama BTC'nin negatif olduğu günlerdir.
30 Aralık bu tür bir gündü: 15 aday vardı, giriş yapılmadı.

Altcoin sepetinin BTC'ye betası 1'den büyükse kaçırılan dönüş betayla kabaca orantılı büyür. Sepetin betası ölçülmedi.

## 3. Sentetik rastgele yürüyüşte sayılar

Model: günlük log getirisi normal dağılır, yıllık oynaklık %60 (BTC mertebesi, yuvarlak). Kapı kapalıyken maruziyet 0, açıkken 1.
Bu, gerçek KT1 maruziyetinin kaba bir hâlidir: gerçekte pozisyonlar 7 gün tutulur, bu yüzden gerçek maruziyet kapıyı daha geç izler.
Simülasyon 400.000 gün sürdü, tohum 20261230. Sürüklenme (drift) sıfırken oranlar oynaklıktan bağımsızdır.

| Ölçü | Sürüklenme 0 | Yıllık +%50 | Yıllık −%33 |
|---|---|---|---|
| Kapının kapalı olduğu günler | %50 | %43 | %58 |
| Kapalı dönem uzunluğu: ortalama / medyan / %90'lık dilim | 12 / 4 / 37 gün | 10 / 3 / 32 gün | 14 / 4 / 44 gün |
| Yılda kapının açılma sayısı | ~15 | ~15 | ~15 |
| Yılda ≥ 14 gün süren kapalı dönem | ~3,9 | ~3,4 | ~4,2 |
| ≥ 14 günlük kapanıştan sonra açılışta BTC dipten yukarıda (medyan) | **%15** | %15 | %15 |
| 28 günlük pencerenin tümüyle kapalı olma olasılığı | **%14** | %10 | %20 |
| 28 günde açık gün sayısı (medyan) | 14 | 18 | 10 |
| Kapılı / sürekli içeride en büyük düşüş oranı, 90 gün (medyan) | 0,72 | 0,83 | 0,61 |
| Bu oranın ≤ 0,5 olma olasılığı, 28 / 90 / 365 gün | **%35 / %29 / %27** | %27 / %21 / %17 | %43 / %39 / %41 |
| Kapı yüzünden kaçan getiri, günlük | ~%0 | %0,048 (yılda ~%19) | −%0,064 (kazanç) |

## 4. Bedel: üç ayrı kalem

**(a) Getiri bedeli.** Fiyat rastgele yürüyüş izliyorsa kapının beklenen getiri bedeli sürüklenme × kapalı gün oranıdır.
Dönüşlerde kaçırılan kazanç ortalamada, düşüşün devam ettiği dönemlerde kaçınılan kayıpla birbirini götürür. Tablodaki "%15 kaçırılan
dönüş" beklenen bir kayıp değildir; dönüş yaşandığında görülen bedeldir. Yükselen piyasada kapı yılda ~%19'a mal olur (250 USDT'de kabaca
48 USDT). Düşen piyasada aynı mertebede kazandırır. Kapının gerçek bir değeri olması için şu koşul gerekir: BTC'nin 30 günlük işareti,
sepetin sonraki günlerdeki getirisini öngörmeli. Yani kapı kapalıyken beklenen getiri < 0 olmalı. Bu, bu projede ölçülmemiş bir varsayımdır.

**(b) Bilgi bedeli (bu projede en büyük kalem).** Kapı kapalıyken KT1 ve KT1-R ikisi de boştur. Eşli fark sıfır olur ve bilgi taşımaz.
Rastgele yürüyüşte günlerin yarısı böyle geçer. 28 günlük bir pencere %14–20 olasılıkla hiç giriş görmez. KT1 − KT1-R için önceden
ilan edilen ölçütün (madde 1) gücü, aynı takvim süresinde kabaca yarıya düşer. Aynı kesinliğe ulaşmak için yaklaşık iki kat süre gerekir.
Bunun ötesinde mevcut tasarım **kapının değerini hiç ölçmüyor**. KT1-R de kapılı olduğu için KT1 − KT1-R yalnız kapı açıkken yapılan
seçimi ölçer. Kapının katkısı yalnız ALTUT-SEPET'e karşı görünür, orada da seçimin etkisiyle karışır.

**(c) Değerlendirme yanılgısı.** Önceden ilan edilen ölçüt (2) "KT1'in en büyük düşüşü ≤ ALTUT-SEPET'inkinin yarısı" şeklindedir.
Kapı, sırf günlerin yarısında nakitte kaldığı için düşüşü kısaltır. Rastgele yürüyüşte, yani hiçbir beceri yokken, bu ölçüt beta 1'de
**%27–35** olasılıkla geçilir; düşen piyasada %40'ın üstünde. Ölçüt değiştirilmez. Okuma notu: ölçüt (2)'nin geçilmesi tek başına
beceri kanıtı sayılmaz. Ancak aynı maruziyetteki kontrole (KT1-R) göre de geçerse bilgi taşır.

## 5. Sonuç ve öneri

Kapı için önceden yazılabilecek beklenti şudur. Kapı getiri ortalamasını değil, sonuçların dağılımını değiştirir. Düşen piyasada kayıpları,
dönüşlerde kazancı keser. Rastgele yürüyüşte net beklenen etkisi sıfırdır. Asıl bedeli bilgi kaybıdır: deney günlerin yaklaşık yarısında
veri üretmez. KARARLAR 6'daki ilk kademeler ("eşli rastgeleyi yenmek") için gereken süre bu yüzden kabaca iki katına çıkar.

**Öneri:** Kapısız bir eş varyant ve onun eşli rastgele kontrolü eklenmeli (lab/DENEMELER.md, 2026-12-30 ÖNERİ: V35 KT1-A, V36 KT1-A-R).
Böylece:
1. KT1 − KT1-A farkı kapının değerini aynı günlerde, eşli olarak ölçer. Bu fark şu an hiçbir yerde ölçülmüyor.
2. KT1-A − KT1-A-R farkı her gün veri üretir. Kapı kapalı günlerin alt kümesi, "düşen piyasada momentum" sorusunun doğrudan testidir.
   Cooper ve arkadaşlarının (2004) bulgusuna göre bu alt kümede fark ≈ 0 ya da negatif beklenir.

KT1b için kapısız eş **önerilmedi**. BTC/ETH ikilisinde kapısız KT1b, her coin için ayrı ayrı zaman serisi momentumudur. Bu ayrı bir fikir.
Deneme sayısını büyütmemek için şimdilik açılmıyor.

Önerinin bedeli: deneme sayısı +2 (67 → 69). Deflated Sharpe eşiği buna göre biraz yükselir. Kapı şu an kapalı olduğundan V35 ve V36'nın
ilk haftaları kapalı kapı rejiminde geçebilir. Bu dönemde düşüş sürerse KT1-A'nın KT1'den kötü olması beklenir. Bu bir dönemlik sonuç,
karar sayılmaz (≥ 3 dönem kuralı).

## Kaynaklar (hepsi bellekten; bu oturumda okunmadı)
- Moskowitz, Ooi ve Pedersen (2012), Time Series Momentum, *Journal of Financial Economics*.
- Cooper, Gutierrez ve Hameed (2004), Market States and Momentum, *Journal of Finance*.
- Daniel ve Moskowitz (2016), Momentum Crashes, *Journal of Financial Economics*.
- Liu ve Tsyvinski (2021), Risks and Returns of Cryptocurrency, *Review of Financial Studies* (docs/notlar/…/onchain_turev_duygu.md, [doğrulanmadı]).
- Hesap: `python3 -m lab.analiz.kapi_teori` (sentetik veri; testler lab/analiz/test_kapi_teori.py).
