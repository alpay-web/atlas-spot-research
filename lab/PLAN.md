# PLAN — öncelik kuyruğu ve kullanım bütçesi

Bu dosyayı ana sohbet ve zamanlı koordinatör birlikte kullanır. Koordinatör her çalıştırmada
en üstteki `[ ]` maddeyi alır, bitirince `[x]` yapar ve tarih/commit ekler.

## Bütçe kuralları (kullanım limiti)
- Aynı anda en fazla **3 ağır ajan** (kod yazan / uzun araştırma). Fazlası kuyrukta bekler.
- Koordinatör çalıştırması başına en fazla **1 kuyruk maddesi** ve en fazla 2 alt ajan.
- Kullanım limitine takılırsa: yapılanı commit et, maddeye `(limit — devam: <not>)` yaz, dur. Bir sonraki çalıştırma devam eder.
- Kısa veri çekme/özet işleri ajan açmadan doğrudan yapılır.
- Her çalıştırma sonunda `lab/GUNLUK.md`'ye 3-5 satır.

## Kuyruk (öncelik sırasıyla)
- [x] K8 (2026-12-30, 770a85c) Teori + ampirik: P1'in her sinyali için 1 paragraf mekanizma, literatür kanıtı ve beklenen işaret (docs/arastirma/p1_teori.md); veri gelmeden, sonuca bakmadan yazılır.
- [x] K9 (2026-12-30, 65faa03) KT1'in BTC kapısı dipten dönüşü tanımı gereği kaçırıyor: kapının teorik bedelini yaz; gerekirse kapısız eş varyantı DENEMELER.md'ye ÖNERİ olarak ekle (canlıya ana sohbet alır). → docs/arastirma/kt1_kapi_teori.md; ÖNERİ V35 KT1-A + V36 KT1-A-R DENEMELER.md'de, canlıya alınmayı bekliyor.
- [x] K0 (2026-12-29) Yarım işler: popülasyon motoru ve cok_gun.py `taslak/yarim-isler` dalında arşiv; 12-15 analizi yerine docs/denetim/2026-12-29_yeniden_degerlendirme.md.
- [x] K1 (2026-12-16, 12d87ad) Entegrasyon ajanının çıktısını incele (regresyon testi: V01–V24 aynı işlemler), `pytest`/`ruff` temiz → commit. Durum `dağıtıma hazır` olursa aşağıya yaz.
- [x] K2 (2026-12-16) Kırmızı takım + kripto konseyi → lab/KARARLAR.md. Eski: Kırmızı takım raporu (`docs/arastirma/kirmizi_takim_2026-12-15.md`) → savunucu ajan karşı görüş yazsın (`docs/arastirma/savunma_2026-12-15.md`) → ana kararlar `lab/KARARLAR.md`'ye.
- [x] K3 (2026-12-16, c27a2c1) KARARLAR.md madde 3: KT1, KT1-R, KT1b, KT5 + basit kurallar ailesi (`lab/basit/`) incele, entegrasyona ekle (yeni varyant = DENEMELER.md kaydı).
- [x] K4 (2026-12-29 arşivlendi, yerine P1) Popülasyon motoru (`lab/populasyon/`) incele; kırmızı takımın çoklu test eleştirisine göre kapsamı daralt/onayla.
- [x] K5 (2026-12-29 yeniden değerlendirme raporunda) Canlı fırsat analizi 12-15 raporu → bulguları GUNLUK'a; yeni hipotezler yalnız yeni varyant olarak.
- [x] K6 (2026-12-30, e4f2716) Alternatif veri vetoları (T1 takvim, K1 genişlik — anahtarsız, yeni host gerektirmeyenler önce). → docs/arastirma/k6_vetolar.md: tabanları (V18/V24) emekli; T1 günlük ailede tanım gereği boş, V25'te gücü yok → varyant açılmadı. K1-O/T1-O gölge ölçümü lab/veto.py + lab/takvim/makro.json; ÖNERİ DENEMELER.md 2026-12-30 23:45 UTC.
- [x] K12 (2026-12-31, 6dcce8a) V27–V36 için 3 duyarlılık satırı (bayat / kısa geçmiş / spread > %1) raporlama kodu; varyant davranışı değişmez. 28. gün raporundan önce yeterli.
  → `python3 -m lab.basit.duyarlilik <canli dizini>` (lab/basit/duyarlilik.py + 5 test). Çevrimdışı araç; canlı döngü değişmedi, dağıtım gerekmez.
- [x] K13 (2027-01-01, 6fb53fd; kuyruk boştu, K7 pazartesiye kadar beklediği için koordinatör ekledi) Basit aile V27–V36 önceden ilan edilmiş değerlendirme aracı: DENEMELER 2026-12-16 18:45 ve 2026-12-30 06:35'teki ölçütlerin mekanik uygulaması (eşli farklar + %90 GA, en büyük düşüş, rastgele popülasyon yüzdeliği, DSR, dönem/rejim/yoğunlaşma, KT5 oranı, V35 kapı açık/kapalı ayrımı). 28. gün raporu elle değil bu araçla yazılır; uygulama ayrıntıları DENEMELER 2027-01-01'de, sonuçlara bakılmadan.
  → `python3 -m lab.basit.degerlendirme <canli dizini>` (lab/basit/degerlendirme.py + 14 test). Çevrimdışı araç; canlı döngü değişmedi, dağıtım gerekmez.
- [x] K14 (2027-01-01, 1425c88; kuyrukta yalnız pazartesi K7 vardı, koordinatör ekledi) M1 milisaniye ölçümü önceden ilan edilmiş karar aracı: DENEMELER 2026-12-29 21:00 ve 2026-12-30 01:55'teki 7 gün kuralının mekanik uygulaması (kahin maliyeti aşan oran < %5 → ufuk kapanır; 250 ms gecikmeli brüt − (%0,20 + spread) günler arası t ≥ 3 → varyant adayı; yoksa konu kapanır) + M1 veri kalitesi (günlük koşu, hata, gecikme). Karar 6 Ocak'ta (K7'den önce); uygulama ayrıntıları DENEMELER 2027-01-01 09:30'da, sonuçlara bakılmadan.
  → `python3 -m lab.analiz.m1_karar <canli dizini>` (lab/analiz/m1_karar.py + 12 test). Çevrimdışı araç; canlı döngü değişmedi, dağıtım gerekmez. Karar günü 6 Oca 00:00 UTC sonrası ilk koordinatör/ana sohbet çalıştırır; "konu kapanır" çıkarsa sunucudaki saatlik M1 işini durdurmak ana sohbetin dağıtım kararıdır.
- [x] K15 (2027-01-01, d5ca2db; K7 pazartesiye kadar beklediği için koordinatör ekledi) Veri kalitesi: `fiyat_kontrol.jsonl` (1 Oca'da eklendi, K11 kapsamında değil) denetçiye girsin — saatlik süreklilik, ortanca > %0,1 sayısı, kalıcı aykırılar (BTTC %1,27 / WLFI %0,75 her kayıtta) kesitteki en dar spread'in yarısıyla açıklanıyor mu; ayrıca "fiyat adımı kısıtlı" pariteler (görülen en dar spread > gidiş-dönüş komisyonu %0,2; JASMY KT5'te 1 sa ve 4 sa brüt aynı çıktı). Getiriye bakılmaz; canlı kod değişmez.
  → docs/arastirma/veri_kalitesi.md "Ek — K15": 10/10 saat kayıt, ortanca ≤ %0,082; BTTC/WLFI/BONK farkı = yarım spread (TV close son işlem; veri hatası değil); 8 fiyat adımı kısıtlı parite; JASMY KT5 aynılığı tek fiyat adımı. `python3 -m lab.analiz.veri_kalitesi` (+3 test). Çevrimdışı araç; dağıtım gerekmez.
- [x] K16 (2027-01-02, 24dea37; K7 pazartesiye kadar beklediği için koordinatör ekledi) V25/V26 önceden ilan edilmiş değerlendirme aracı: K7'deki "V25/V26 raporu" için araç yoktu (lab/rapor.py yalnız toplam yazar, dizin almaz). DENEMELER 2026-12-12 kabul ölçütü + 2026-12-16 V25/V26 kaydının mekanik uygulaması (işlem başı / tutma-saati başı, çıkış nedenleri, V25 − V26 Welch %90 GA "ayrışma", dönemler, DSR, V26 iadeli örneklem popülasyonu, rejim, parite/işlem payı, kesinti dışlama) + ısınma tahmini. Uygulama ayrıntıları DENEMELER 2027-01-02 01:30'da, sunucuda hiç V25/V26 işlemi yokken.
  → `python3 -m lab.analiz.v25_degerlendirme <canli dizini>` (lab/analiz/v25_degerlendirme.py + 7 test). Çevrimdışı araç; canlı döngü değişmedi, dağıtım gerekmez. K7 provası: 7 K7 komutu canli-veri 22:07 UTC ile hatasız çalıştı.
- [x] K17 (2027-01-02, 1cbdf49; K7 pazartesiye kadar beklediği için koordinatör ekledi) Basit aile karar sağlaması: sunucudaki program V27–V36 kuralını ilan edildiği gibi mi uyguluyor? Her basit_gunluk kaydı aynı ts'li kesit görüntüsüyle ilandan bağımsız yeniden hesaplanır (aday, kapı, çıkış, giriş, hedef_n), rastgele eşler tohumla yeniden oynatılır, pozisyon sürekliliği, E2 ağırlıkları, değerleme. Getiriye bakılmaz; canlı kod değişmez.
  → `python3 -m lab.analiz.basit_saglama <canli dizini>` (lab/analiz/basit_saglama.py + 8 test). canli-veri be95896: 139 uyumlu, 0 uyuşmazlık (docs/arastirma/veri_kalitesi.md "Ek — K17"). Çevrimdışı araç; dağıtım gerekmez.
- [ ] K7 Haftalık (pazartesi): `python -m lab.paralel kesit.jsonl` (canli-veri dalı) + `python -m lab.yukselen yukselen.jsonl` + `python -m lab.tarama tarama.jsonl` + basit aile (`python3 -m lab.basit.degerlendirme data/canli` önceden ilan edilmiş ölçütler, K13; `python3 -m lab.basit.duyarlilik data/canli` duyarlılık satırları) + V25/V26 raporu (`python3 -m lab.analiz.v25_degerlendirme data/canli`, K16); karar sağlaması (`python3 -m lab.analiz.basit_saglama data/canli`, K17; uyuşmazlık varsa önce o); 28 günden önce yalnız veri kalitesi (`python3 -m lab.analiz.veri_kalitesi data/canli`, K11).
- [x] K10 (2026-12-31, 0575986) Veri kalitesi (K8'den): `canli-veri` gelince ilk kesit.jsonl görüntülerinde 00:10 UTC'deki `change`/`volume` gün açılışından mı 24 saatten mi, `Perf.W` penceresi ne, evrende WBTC/WBETH/BNSOL gibi kopyalar var mı — yalnız alan değerlerine bakılır, IC'ye/sonuca bakılmaz. Bulgu docs/arastirma/p1_teori.md'nin altına eklenir.
  → p1_teori.md "Ek — K10": `change`/`volume` gün açılışından (00:10'da ~10 dk); Perf.W = 7 gün + kısmi gün (8 mum önceki kapanış), 1M = 30 g, 3M = 90 g; ATR/RSI/SMA/ort10g bugünkü yarım mum dahil; kopya token yok; 00:10'da gün devri gecikmesi 1/93 (JASMY). Duyarlılık satırı ÖNERİSİ orada.
- [x] K11 (2026-12-31, 527d212; kuyruk boştu, K7 pazartesiye kadar beklediği için koordinatör ekledi) Veri kalitesi denetçisi: `python3 -m lab.analiz.veri_kalitesi <canli dizini>` — kesit/basit_gunluk/basit_kt5/yukselen için yapısal kontroller (boşluk, gecikme, eksik alan, gün devri bayatlığı, kısa geçmiş, spread, ters kotasyon, donmuş fiyat, kopya, evren değişimi, ufuk süresi). Getiri/IC'ye bakmaz. K7'nin 28 gün öncesi "yalnız veri kalitesi" kısmı bununla yazılır.
  → docs/arastirma/veri_kalitesi.md: gün devri bayat 2/186 (JASMY 30 Ara, SUN 31 Ara); PREDICT/MON kısa geçmiş (Perf.1M = Perf.3M = listelenmeden beri); BTTC %2,5 / WLFI %1,5 fiyat adımı spread'i (KT1-A ilk kararda PREDICT ve BTTC aldı). 28. gün raporu için 3 duyarlılık satırı ÖNERİSİ orada.

## Dağıtım (Oracle sunucusu atlas-lab; eskiden Mac)
Ana sohbet `uretim` dalını ilerletir; sunucu 10 dk içinde çeker, heartbeat gelmezse eski sürüme döner. Koordinatör `uretim`e yazmaz.
- dağıtıldı: 12d87ad 2026-12-16 21:20 (yedek lab_yedek_20261216)
- dağıtıldı: K6 vetolar (haftalık atlas-veto.timer), P1 duyarlılık satırları, yarım gzip düzeltmesi (2026-12-31).
- dağıtıma hazır: (yok)
- V35 KT1-A + V36 KT1-A-R: canlıda (DENEMELER.md 2026-12-30 06:35 UTC "CANLI"; ilk karar 31 Ara 00:10 UTC). Bekleyen yok.
- K14 1425c88 (lab/analiz/m1_karar.py): çevrimdışı araç, dağıtım gerekmez.
- K11 527d212 (lab/analiz/veri_kalitesi.py): çevrimdışı araç, canlı döngü değişmedi; dağıtım gerekmez (canli-veri dalında buluttan çalışır).

## Sahip kararı bekleyen
- Ücretsiz, salt okunur VERİ anahtarları (Coinalyze, CryptoPanic) kural 1 kapsamında mı?
