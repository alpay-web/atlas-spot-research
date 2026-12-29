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
- [ ] K0 (2026-12-29 öz denetim) Yarım kalan iki ajan işi: (a) 12-15 canlı fırsat analizi hiç teslim edilmedi — lab/analiz/cok_gun.py (commit edilmemiş, 711 satır) incele, test et, tamamla, docs/arastirma/firsat_analizi_<tarih>.md yaz (yeni sunucu verisiyle); (b) lab/populasyon/ commit edilmemiş taslak — KARARLAR madde 4 gereği beklemede: kodu docs/taslak/ altına "beklemede" notuyla taşı ya da sil kararını gerekçelendir.
- [x] K1 (2026-12-16, 12d87ad) Entegrasyon ajanının çıktısını incele (regresyon testi: V01–V24 aynı işlemler), `pytest`/`ruff` temiz → commit. Durum `dağıtıma hazır` olursa aşağıya yaz.
- [x] K2 (2026-12-16) Kırmızı takım + kripto konseyi → lab/KARARLAR.md. Eski: Kırmızı takım raporu (`docs/arastirma/kirmizi_takim_2026-12-15.md`) → savunucu ajan karşı görüş yazsın (`docs/arastirma/savunma_2026-12-15.md`) → ana kararlar `lab/KARARLAR.md`'ye.
- [x] K3 (2026-12-16, c27a2c1) KARARLAR.md madde 3: KT1, KT1-R, KT1b, KT5 + basit kurallar ailesi (`lab/basit/`) incele, entegrasyona ekle (yeni varyant = DENEMELER.md kaydı).
- [ ] K4 (BEKLEMEDE — KARARLAR madde 4) Popülasyon motoru (`lab/populasyon/`) incele; kırmızı takımın çoklu test eleştirisine göre kapsamı daralt/onayla.
- [ ] K5 Canlı fırsat analizi 12-15 raporu → bulguları GUNLUK'a; yeni hipotezler yalnız yeni varyant olarak.
- [ ] K6 Alternatif veri vetoları (T1 takvim, K1 genişlik — anahtarsız, yeni host gerektirmeyenler önce).
- [ ] K7 Haftalık: tüm varyantlar için kabul ölçütü raporu (USDT ve %), rastgele kontrol yüzdeliği.

## Dağıtım (Oracle sunucusu atlas-lab; eskiden Mac)
Yalnız ana sohbetin `dağıtıma hazır` diye işaretlediği sürüm dağıtılır. Dağıtımdan önce Mac'teki `lab/`
`lab_yedek_<tarih>/` olarak kopyalanır; dağıtımdan sonra 3 dk heartbeat ve errors.jsonl kontrolü,
sorun varsa yedeğe dönülür.
- dağıtıldı: 12d87ad 2026-12-16 21:20 (yedek lab_yedek_20261216)

## Sahip kararı bekleyen
- Ücretsiz, salt okunur VERİ anahtarları (Coinalyze, CryptoPanic) kural 1 kapsamında mı?
