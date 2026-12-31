# Veri kalitesi denetimi (PLAN K11)

Araç: `python3 -m lab.analiz.veri_kalitesi <canli dizini>` (lab/analiz/veri_kalitesi.py). Araç yalnız kayıtların yapısına
bakar: sayım, zaman, eksik alan ve tutarlılık. Getiri, IC ya da kazanan hesaplamaz. K7'nin 28 günden önceki haftalık raporu
"yalnız veri kalitesi" olduğu için bu aracın çıktısıyla yazılır. Eşikler veri kalitesi eşikleridir, strateji parametresi değildir.
Modülün başında yazılıdırlar.

## 2026-12-31 — ilk denetim (canli-veri 977bf3a, 31 Ara 06:07 UTC)
Kapsam: kesit 9 kayıt (29 Ara 20:10 – 31 Ara 04:10 UTC, 93 parite, 2 günlük dilim), basit_gunluk 3 gün, basit_kt5 12 kayıt,
yukselen 35 kayıt. Hiçbir dosyada bozuk satır, eksik ya da tekrar eden dilim/gün/saat yok. KT5 ve Y1 ufuk süreleri doğru
(sapma > 15 dk yok). Y1'de evren her saat ≥ 40, gruplar tam 10.

**Bilinen ve beklenen (hata değil):**
- İlk kesit 73,5 dk geç, basit_gunluk 29 Ara (gün 20816) kararı 1243,7 dk geç. İkisi de sunucunun 29 Ara akşamı başlatılmasından.
  Sonraki bütün kayıtlar ≤ 0,2 dk.
- KT1-A ve KT1-A-R defterleri 31 Ara'dan önce yok, çünkü V35/V36 o gün canlıya alındı. Araç bunu saymıyor (defter kayda girdikten sonraki eksikliği sayar).

**Bulgular:**
1. **Gün devri bayatlığı 2/186 parite-gün (%1,1).** JASMY 30 Ara (K10'da bulunmuştu) ve **SUN 31 Ara (yeni)**. 00:10 UTC'de
   SUN'un hacmi 20:10'dakinden büyüktü (3,97 milyon > 3,38 milyon). Yani TradingView hâlâ önceki günün mumunu veriyordu. Bir
   sonraki 04:10 kesitinde hacim geriledi, yani mum geç devrildi. Bu durumda P1'in `ters_1g` ve `hacim_artisi` sinyalleri o
   parite için önceki günün değerini kullanıyor. K10'un önerdiği duyarlılık satırını (bayat pariteler çıkarılarak) araç artık
   kendiliğinden işaretliyor.
2. **Kısa geçmiş: PREDICT ve MON.** Bu iki paritede Perf.1M ile Perf.3M birebir aynı. TradingView pencereyi dolduramadığı için
   ikisini de listelenmeden bu yana getiriden hesaplıyor. PREDICT'te SMA20 29 Ara'da boştu, 31 Ara'da doldu. Yani parite ~20
   günlük ve "30 g getirisi" %+146 aslında yaklaşık 20 günün getirisi. MON'da SMA50 boş (< 50 gün).
   Sonuçları:
   - KT1/KT1-A'nın "30 g getirisi > 0" sıralamasına ve P1 `mom_1a`/`mom_3a`'ya genç pariteler kısa pencereyle giriyor.
     V35 KT1-A 31 Ara'daki ilk kararında PREDICT'i aldı; rastgele eş KT1-A-R de aldı.
   - P1 `trend_50g` ve `bilesik` bu pariteleri tanım gereği dışarıda bırakıyor (SMA50 yok).
   - Varyant kodu değişmez. Aşağıdaki öneri yalnız raporlamaya ilişkin.
3. **Fiyat adımından gelen geniş spread: BTTC %2,53, WLFI ~%1,5 (9 kesitin hepsinde).** Evrende spread ortancası %0,067,
   90. yüzdelik %0,21. BTTC'nin fiyatı 0,0000004 USDT, yani tek fiyat adımı spread'in %2,5'i ediyor. B2 dolum bu bedeli doğru
   ödüyor: alış ask'tan, satış bid'den. Bir BTTC gidiş-dönüşü komisyonla ~%2,7 tutuyor, bu da evren ortalamasının ~10 katı.
   V35 KT1-A ilk kararda BTTC'yi de aldı. Bu bir veri hatası değil, gerçek bir maliyet. Sonuç raporlarında varyant başına
   "spread > %1 paritelere giden dilim" sayısı ayrıca gösterilmeli (aşağıdaki öneri).
4. **Ters kotasyon 4/837 görüntü (1–4 baz puan, INJ/BTC/ETH/ZEC).** Bid ve ask ayrı anlarda güncelleniyor. B2 alışta max(ask, close),
   satışta min(bid, close) aldığı için etki en fazla ~%0,04. Maliyetin (~%0,27) yanında küçük, işlem gerekmez.
5. SMA50 18, SMA20 1 eksik değer. Hepsi bu iki genç paritede. Başka eksik alan, aralık dışı değer, donmuş fiyat ya da kopya
   parite yok. Evren 9 kesit boyunca sabit 93 parite: giren ya da çıkan yok.

**Öneri (raporlama; sonuç verisine bakılmadan yazıldı, varyant değil, deneme sayısını artırmaz):** 28. gün raporlarında
(P1, V27–V36) ana sonucun yanına önceden ilan edilmiş üç duyarlılık satırı eklenir:
- (a) o günün gün devri bayat pariteleri çıkarılmış (K10 önerisi);
- (b) kısa geçmişli pariteler (Perf.1M = Perf.3M) çıkarılmış;
- (c) karar anında spread'i > %1 olan pariteler çıkarılmış.

Bu satırlar karar kuralının yerine geçmez. Karar kuralları DENEMELER.md'deki gibi kalır. Ana sonuç ile duyarlılık satırı
arasında büyük fark varsa, sonuç o pariteler için ayrıca raporlanır. Bu fark yeni bir varyant ancak DENEMELER.md'ye önceden
yazılarak açılabilir.

**Uygulama (2026-12-31, PLAN K12):** P1 satırları `python -m lab.paralel kesit.jsonl` raporunda. V27–V36 satırları
`python3 -m lab.basit.duyarlilik <canli dizini>` (lab/basit/duyarlilik.py). Günlük defterlerde birim giriş lotudur ("dilim").
Bayraklar lotun giriş günündeki 00:10 kesitinden okunur. "X hariç" = bayraklı dilimlerin kârı/zararı çıkarılmış toplam,
sermayeye oranla; strateji yeniden çalıştırılmaz. KT5'te birim giriştir, bayraklar girişin 4 saatlik kesitinden okunur.
KT5 günlük alan okumadığı için bayat satırı yoktur. Kesiti olmayan giriş günleri (29 Ara, sunucu başlangıcı) ayrı sayılır.
Tanımlar P1 ile aynı fonksiyondan gelir (`lab.paralel.duyarlilik_kumeleri`).
