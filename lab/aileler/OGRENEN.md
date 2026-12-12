# Öğrenen katman: X1, X2, X6 (`lab/aileler/ogrenen.py`)

Tarih: 2026-12-12. Durum: modül ve testler hazır, **laboratuvara henüz takılmadı** (entegrasyonu ana oturum yapacak).
Tasarım kaynağı: `docs/arastirma/deneysel_yontemler.md` §2–§5, §9.1, §13. Karar: `lab/GUNLUK.md` 2026-12-12 08:40.

Saf Python (yalnız stdlib). Ağ isteği yok, emir yok, API anahtarı yok, diske yazmaz. Kalıcılık `state()` / `load()` ile
çağırana bırakılır (JSON'a doğrudan yazılabilir).

Test: `cd /home/claude/atlas-spot-research && python3 -m pytest -q lab/aileler/test_ogrenen.py` (48 test; Hypothesis kuruluysa
3 özellik testi de koşar) · `ruff check lab/aileler/ogrenen.py`.

---

## 1. Kural 2 ile uyum

GUNLUK'taki KARAR'ın kod karşılığı:

| Güvence | Kodda nerede | Test |
|---|---|---|
| Öğrenme kuralı, hiperparametreler, özellik listesi ve etiket tanımı önceden donmuş | Modül başındaki `X1_*`, `X2_*`, `X6_*` sabitleri ve `OZELLIKLER` | `test_registered_hyperparameters_match_research_doc` |
| Önce tahmin, sonra öğren (prequential) | `MetaFiltre.tur`: tahmin (`p`, `p_taban`) aday eklenirken kaydedilir. Etiket gelince yalnız `learn` çağrılır, tahmin yeniden hesaplanmaz | `test_metafiltre_prediction_is_recorded_before_label_and_not_recomputed` |
| Etiket ufku dolmadan güncelleme yok | `BarrierLabeler.gozle` kaydı **yalnız** `ts ≥ t0 + ufuk` olunca döndürür. Bariyere 1. dakikada dokunulsa bile bekler | `test_labeler_no_release_before_horizon_even_if_barrier_touched`, `test_metafiltre_learns_only_after_horizon_prequential_order` |
| Gelecek fiyat sızmaz | Yol yalnız `t0 < ts ≤ t0 + ufuk` görüntülerinden kurulur. Aday anının kendi fiyatı, geri giden zaman ve ufuk dışı fiyat yok sayılır | `test_labeler_ignores_prices_at_candidate_time_and_after_horizon` |
| Geçmiş veriyle ön eğitim yok | Hiçbir sınıf dosya ya da geçmiş veri okumaz. Bütün durum sıfırdan, canlı `tur()` çağrılarıyla birikir | `test_module_uses_only_stdlib_and_no_network`, `test_no_files_written_by_module` |
| Yeniden başlatmada kaldığı yerden devam | `state()/load()` gidiş-dönüşü. Ayarlar da state içinde saklanır | `*_state_roundtrip` testleri |

Bir varyant kayda geçtikten sonra sabitlerden biri değişirse bu **yeni varyant** olur ve N'ye +1 eklenir.

---

## 2. Ortak parça: `BarrierLabeler` (CF-etiketleyici, §3)

- `ekle(ts, symbol, x, entry_px=None, seen=(bid, ask), meta)`: aday anını kaydeder. Özellik ve meta kopyalanır.
- **Giriş (temkinli, B2 ile aynı):** t0'dan *sonraki* ilk görüntüde max(ask, close). `seen` verilmişse kotasyon yenilenene
  ya da 180 sn dolana kadar beklenir. Ufuk dolana kadar dolmayan aday düşer (`dusen` sayacı).
- **Yol (temkinli çıkış):** min(bid, close). Dolum görüntüsü de yola dahildir; bu yüzden MAE spread'i içerir ve her zaman ≤ 0'dır.
- **Etiket `y`:** Önce +%0,6'ya dokunursa 1, önce −%0,6'ya dokunursa 0. İkisi de olmazsa ufuktaki net getiri
  (`(1−0,001)² · çıkış/giriş − 1`) > 0 ise 1, değilse 0.
- **Ek alanlar:** `r` (ufuktaki net getiri), `mae` ve `mfe` (ufuk içinde en kötü ve en iyi an, 0 ile kırpılmış), `neden`
  (ust/alt/sure), `dokunma_ts`.

## 3. X1: `MetaFiltre` (çevrimiçi "maliyeti aşar mı" filtresi)

**Aday akışı (modelin tek öğrenme kaynağı):** Her parite için 15 dakikalık dilimde bir aday oluşturulur (`ts // 15 dk` değişince).
Her aday için önce `p = model.predict_proba(x)` ve taban oran kaydedilir, sonra aday etiket kuyruğuna girer. Etiket hazır
olunca `model.learn(x, y)` çağrılır ve prequential metrikler güncellenir: log-loss ile Brier, model ve taban için ayrı ayrı.

**Özellik listesi (`OZELLIKLER`, 19 adet, sıra sabit):**

| # | Ad | Tanım (TV alanı / canlı bellek) |
|---|---|---|
| 1-3 | `change_5`, `change_15`, `change_60` | TV `change|5/15/60` (%) |
| 4-6 | `rsi_15`, `rsi_60`, `rsi_240` | TV `RSI|15/60/240` |
| 7-8 | `adx_15`, `adx_60` | TV `ADX|15/60` |
| 9-10 | `ema_fark_15`, `ema_fark_60` | (EMA9 − EMA21) / close, 15 dk ve 1 s |
| 11 | `bb_yuzde_b` | (close − BB.lower|15) / (BB.upper|15 − BB.lower|15) |
| 12 | `spread_yuzde` | (ask − bid) / orta × 100 |
| 13 | `hacim_log_oran` | log(`volume|1` / paritenin tamamlanmış dakika hacimlerinin EWMean'i), yarı ömür 60 dk |
| 14-15 | `btc_change_5`, `btc_change_15` | `ctx["btc"]` içindeki `change|5/15` |
| 16 | `kesit_sira_60` | Paritenin bu turdaki `change|60` yüzdelik sırası (0 en zayıf, 1 en güçlü) |
| 17-18 | `saat_sin`, `saat_cos` | UTC saati, 24 saatlik döngü |
| 19 | `tazelik_sn` | Paritenin close'u en son değiştiğinden beri geçen saniye (canlı bellek) |

Eksik ya da NaN özellik nötr kabul edilir (standartlaştırılmış değeri 0) ve standartlaştırıcıyı güncellemez.

**Model (`OnlineLogit`):** River `StandardScaler | LogisticRegression(SGD(0,01), l2=0,001)` eşdeğeri, saf Python. Çevrimiçi
ortalama ve varyans Welford yöntemiyle (ddof=0) hesaplanır. L2 yalnız ağırlıklara uygulanır. `optimizer="adagrad"` seçeneği de var,
ama kayıtlı birincil yöntem SGD. AdaGrad kullanılırsa ayrı varyant olur.

**Karar (`karar(sym, s, ctx)` / `giris(s, ctx)`):**
- Isınma: model 2.000 etiketli aday görene kadar her sinyal reddedilir (`dal="isinma"`). Bu sürede işlem açılmaz, yalnız gölge kayıt tutulur.
- Isınma bittikten sonra p̂ ≥ 0,70 ise `kabul`, değilse `ret`. Tam eşikteki değer (p̂ = 0,70) kabul edilir.
- **Her üç dal da gölgede** aynı bariyer ve ufukla etiketlenir (`golge` kuyruğu). Sonuçlar `tur()` çıktısındaki `golge` listesinde
  gelir. Bu kayıtlar **modeli eğitmez**, yalnızca kabul ve ret kümelerinin eşli karşılaştırması için kullanılır.
- Aynı parite için açık bir gölge kaydı varken ikinci kayıt açılmaz. G1 her 10 sn'de yeniden tetiklendiği için bu gerekli.

## 4. X2: `ThompsonHedge` (nakit kollu meta-dağıtıcı)

- **Kollar:** varyant adları ve sabit `NAKIT` kolu (θ = 0). Bilinmeyen bir kol ilk ödülünde ya da ilk kararında otomatik eklenir.
- **Ödül:** gölge defterde kapanan işlemin net getirisi (%). `islem_guncelle(trade)`, `trades.jsonl` satırındaki `pnl_bp` değerini
  yüzdeye çevirir (bp yalnız kod içinde kalır).
- **thompson (kayıtlı birincil yöntem, §13):** Normal-Normal model, gözlem gürültüsü bilinen kabul edilir. Önsel N(0, 0,5²),
  gürültü std 1. Kolun her yeni gözleminde eski bilgiye 0,99 indirim uygulanır (etkin bellek ~100 işlem).
  Posterior: kesinlik = 1/0,25 + n/1, ortalama = s / kesinlik.
  `karar(kol)`: bütün kollar için θ örneklenir. Sinyal veren kolun θ'sı en büyükse **ve** > 0 ise True döner.
  Raporda Normal model önerildiği için Beta-Bernoulli kullanılmadı.
- **hedge (ayrı varyant olur):** w_i ∝ exp(1 · indirimli toplam getiri_i). Nakit kolunun toplamı 0'dır.
  `karar(kol)`: kolun indirimli toplamı en büyükse ve > 0 ise True döner (eşdeğeri: ağırlığı en büyük ve nakitten büyük).
- `allocate(n_ornek=1000)`: nakit dahil ağırlıklar, toplamı 1. Thompson'da P(kol en iyi) Monte Carlo ile tahmin edilir, Hedge'de
  softmax kullanılır. Raporlama içindir; meta-defterin kararı `karar()` ile verilir.
- `rng` dışarıdan verilebilir (deterministik test). rng durumu `state()`'e yazılmaz.

## 5. X6: `ACIStop` (uyarlanabilir conformal stop ve iz aktivasyonu)

- **Canlı dağılım (`tur`):** Her parite için 15 dakikada bir aday açılır ve giriş anındaki σ ile oynaklık dilimi kaydedilir.
  60 dk ufuk dolunca MAE_z = mae60/σ ve MFE_z = mfe60/σ, ilgili dilimin canlı örneklemine eklenir.
- **σ (`VolTakip`):** 1 dakikalık seyreltilmiş close serisi kullanılır (her dakikanın son görüntüsü). Log getirilerin EW ortalama ve
  varyansı 60 dk yarı ömürle hesaplanır. σ = EW std × √60. Dilim, σ'nın kesitsel tersilidir (0 düşük, 1 orta, 2 yüksek oynaklık).
- **Seviyeler (dilimde ≥ 200 örnek varsa):**
  - L = MAE_z'nin α_t alt yüzdeliği, yani ⌊α_t(n+1)⌋. en küçük değer. α_t ≤ 0 ise örneklem minimumu (en geniş sonlu stop),
    α_t ≥ 1 ise maksimumu alınır.
  - Stop = giriş × (1 + L·σ).
  - İz aktivasyonu = giriş × (1 + medyan(MFE_z)·σ).
  - İz mesafesi = |L|·σ/2.
- **Yedek (ısınma, σ yok ya da dilim < 200):** stop %−2,5, aktivasyon %+0,8, iz mesafesi %1,25 (aynı formülle stop/2).
- **ACI:** pozisyon kapanınca `kapanis(p, ctx)` çağrılır: err = 1{taze fiyat stopa dokundu}, α_{t+1} = α_t + 0,005·(0,10 − err).
  α yalnız conformal seviyeli planlarda güncellenir; yedek planlar hedef kapsamayı ölçmez.
- **`exit(p, s, ctx)`:** laboratuvarın çıkış arayüzüne uyar. Plan ilk çağrıda donar. Kontrol sırası:
  1. Taze fiyat min(bid, close) stopa dokunursa `aci_stop`.
  2. Tepe aktivasyonu geçtikten sonra fiyat tepeden iz mesafesi kadar düşerse `aci_iz`.
  3. E8'den aynen kalan parçalar: `ilerleme_yok` (30 dk ve tepe < +20 bp), `zaman_siniri` (24 s), `btc_sok_cikis` (BTC change|5 < −0,5).

  E8'in felaket stopu, başabaş, sıkılaşan iz ve 15 dk EMA çıkışı X6'da **yoktur** (rapor: "değişen yalnızca fiyat stopu ve kâr
  koruma geometrisi").
- Planlar `varyant|sembol|giriş_ts|giriş_fiyatı` anahtarıyla tutulur. Gölge çıkış katmanında her varyantın planı ayrıdır
  (`ctx["varyant"]`).

---

## 6. DENEMELER.md için kayıt metni (taslak)

> **2026-12-1x — Öğrenen varyantlar (X1, X2, X6), kural 2 yorumu ile (sahip kararı 2026-12-12 08:40).**
> Kaydedilen: öğrenme algoritması, hiperparametreler, özellik listesi, etiket tanımı (`lab/aileler/ogrenen.py` sabitleri).
> Bunlar sonradan değişmez. Model ağırlıkları yalnız canlı akıştan, her tahmin kaydedildikten ve etiketin ufku dolduktan sonra
> güncellenir. Geçmiş veriyle ön eğitim yapılmaz. Durum state dosyasına yazılır ve yeniden başlatmada kaldığı yerden devam eder.
>
> | Varyant | Giriş | Çıkış | Öğrenme | Sabitler |
> |---|---|---|---|---|
> | X1 | G1 **ve** p̂(y30=1) ≥ 0,70 | E8 | `OnlineLogit` (standartlaştırma + lojistik, SGD 0,01, L2 0,001); 19 özellik (OGRENEN.md §3) | Bariyer ±%0,6; ufuk 30 dk; temkinli dolum (alış max(ask, close), çıkış min(bid, close)); 15 dk'da bir parite başına aday; ısınma 2.000 etiketli aday (yalnız gölge); taban oran = Laplace düzeltmeli kümülatif oran |
> | X2 | Herhangi bir kolun sinyali; θ_kol en büyük ve > 0 | Kolun kendi çıkışı | İndirimli Gauss-Thompson; tam bilgi (bütün kollar gölge defterlerden) | Önsel ort. 0, std %0,5; gürültü std %1; indirim 0,99/işlem; nakit θ = 0 |
> | X6 | G1 (bağımsız defter) + bütün girişlerde gölge çıkış | ACI stop/iz + E8'in ilerleme-yok, 24 s, BTC şoku | ACI | α = 0,10; γ = 0,005; dilim başına ısınma 200; yedek stop %−2,5, aktivasyon %0,8, iz %1,25; MAE/MFE ufku 60 dk; 3 σ-tersil dilimi; σ: 1 dk EW std (yarı ömür 60 dk) × √60, ≥ 60 getiri |
>
> Kontroller: X1 → V24 (filtresiz G1 + E8); X2 → "ilk gelen alır" eşit ağırlıklı meta-defter + nakit; X6 → V24 ve her girişin
> kendi çıkışı. Hedge sürümü (w ∝ exp(η·indirimli toplam), η = 1) eklenirse ayrı varyanttır.

**Rapora göre netleştirilen ya da eklenen sabitler (sahip onayına sunulur, geçmiş veriye bakılarak seçilmedi):**
1. **Taban oran modeli:** Rapor "EW ortalama" diyor ama yarı ömür vermiyor. Yeni bir hiperparametre eklememek için Laplace düzeltmeli
   kümülatif oran (k+1)/(n+2) kullanıldı.
2. **σ tanımı (X6):** Raporda yarı ömür verilmemiş. §6'daki CUSUM için verilen 60 dk kullanıldı. σ ancak bir yarı ömür boyunca
   (60 adet 1 dk getiri) birikince tanımlı sayılır.
3. **`volume|1` EWMean (X1):** X4'teki "60 dk EWMean" ile aynı. Tamamlanmış dakikaların son `volume|1` değeri kullanılır.
4. **Yedek iz mesafesi %1,25:** Raporun "mesafe = stop/2" formülü yedek stopa (%2,5) uygulandı.
5. **Kuantil uç kuralı (α_t ∉ (0,1)):** örneklem min/maks. Gibbs & Candès'te bu durumda aralık sonsuz olur; sonsuz stop yerine
   en geniş sonlu değer seçildi.
6. **ACI güncellemesi yalnız conformal planlarda;** yedek planlar α'yı oynatmaz.
7. **Gölge sinyal tekilleştirmesi (X1):** aynı paritede aynı anda en çok bir açık gölge kaydı.
8. **Hedge karar kuralı:** Raporda tanımlı değil. Thompson kuralının deterministik karşılığı alındı (en büyük ağırlık ve > nakit).
9. `Z_SINIR = 1e6`: standartlaştırılmış değer için yalnızca sayısal taşma koruması. Gerçek veride etkisi yok.

---

## 7. Entegrasyon: `lab/run.py` için gereken kancalar (ana oturum yapacak)

1. **Yükleme ve durum:**
   - Örnekler oluşturulur: `mf = MetaFiltre()`, `th = ThompsonHedge(list(VARIANTS), rng=rng)`, `aci = ACIStop()`.
   - `state.json` içine `"ogrenen": {"x1": mf.state(), "x2": th.state(), "x6": aci.state()}` eklenir. `load_state` / `save_state`
     bu alanı okuyup yazar. Model durumu en az saatte bir diske yazılmalı (KARAR metni). X6 örneklemleri zamanla büyür
     (dilim başına günde ~3.000 sayı); JSON boyutu izlenmeli.
2. **Tur başı (`snaps` kurulduktan hemen sonra, girişlerden önce):**
   `mf.tur(ts, snaps, ctx)` ve `aci.tur(ts, snaps, ctx)` çağrılır. Dönen `ogrenilen`, `golge` ve X6 sonuçları yeni jsonl dosyalarına
   eklenir (ör. `x1_tahmin.jsonl`, `x1_golge.jsonl`, `x6_ornek.jsonl`). Veri kesintisinde (GAP) etiketleyiciler kendiliğinden
   davranır: dolmayan aday düşer. Kesinti sonrası ilk fiyat ufuk içindeyse yol ona göre işlenir.
3. **X1 girişi:** run.py giriş fonksiyonunu `ENTRIES[g](s, ctx)` diye çağırıyor ve `s` içinde sembol yok. İki seçenek var:
   (a) döngüde `ctx["symbol"] = sym` atanır ve `ENTRIES["G1X1"] = mf.giris` kaydedilir; (b) X1 varyantı için özel dal:
   `if g1(s, ctx): k = mf.karar(sym, s, ctx)` ve yalnız `k["kabul"]` ise `b.order(...)`. `signals.jsonl` içine `p` ve `dal` yazılmalı.
   `mf.karar` aynı turda `mf.tur` çağrıldıktan sonra çağrılmalıdır (özellik belleği o turun görüntüsüyle güncel olmalı).
4. **İ4 tazelik vetosu** bu modülde yok. Ortak altyapı adımında (GUNLUK sırası 1) giriş öncesine eklenmeli; X1, X6 ve X2 meta-defteri
   aynı vetoyu kullanmalı.
5. **`volume|1`:** `FIELDS` listesine eklenene kadar `hacim_log_oran` hep eksik (nötr) kalır. Alan, X1 kaydından **önce**
   eklenmeli. Sonradan eklenirse özellik tanımı değişmiş sayılır ve bu yeni varyant olur.
6. **X2 meta-defter:**
   - `closed` listesindeki her işlem için `th.islem_guncelle(t)` çağrılır. Meta-defterin ve kontrol defterlerinin kendi işlemleri
     ödül olarak verilmez.
   - Giriş döngüsünde herhangi bir varyantın sinyali geldiğinde, meta-defterde slot boşsa `th.karar(varyant)` True ise
     meta-defter (ayrı `BookB2("X2")`) emri alır. Çıkış, kolun kendi çıkış yığınıyla yapılır; bunun için pozisyonun hangi
     koldan geldiği `Position.reason` alanına yazılabilir.
   - Kontrol olarak aynı akışta "ilk gelen alır" defteri tutulur.
   - **Açık karar:** boşluktan etkilenen işlemler (gaps.jsonl) ödül akışından çıkarılsın mı? Önerim: çıkarılsın; gerekçe veri
     kalitesi, parametre ayarı değil.
7. **X6 gölge çıkış katmanı:**
   - Her varyantın her açık pozisyonu için `aci.exit(p, s, {**ctx, "varyant": name})` çağrılır, sonuç gölge olarak kaydedilir.
   - Gölge X6 çıkışı tetiklendiğinde o gölge pozisyon için `aci.kapanis(p, ctx)` bir kez çağrılır. Gölgenin gerçek defterden
     bağımsız sürmesi için ayrı bir gölge pozisyon kopyası gerekir; bu, ortak altyapıdaki "gölge çıkış katmanı" ile birlikte yapılmalı.
   - Bağımsız X6 defteri (G1 + `aci.exit`): `EXITS["X6"] = aci.exit` gibi kaydedilir, ama ctx'e `"varyant"` konmalı.
     Pozisyon kapanınca (`closed` içinde) `aci.kapanis(Position(...), ctx)` çağrılmalı; anahtar için symbol, entry_ts ve
     entry_price yeterli.
   - Raporlama için `aci.kapsama()` kullanılır; hedef stopa dokunma oranı ~%10.
8. **Rapor:** X1 için prequential log-loss (`mf.metrik`, model ve taban) ile kabul/ret gölge sonuçları; X2 için `th.allocate()`;
   X6 için `aci.kapsama()`. Kullanıcıya USDT ve % ile verilir.

## 8. Bilinen sınırlar

- Etiket yolu bayat TV kotasyonuyla kurulur (close ~40 sn, bid/ask ~100 sn). Bu yüzden bariyer dokunuşları ~1 dk gecikmeli
  görülür. Bu bütün deneyler için ortak bir kısıttır.
- 15 dakikalık adaylar zaman içinde örtüşür (30 dk ufuk) ve kesitte BTC'ye bağımlıdır. Prequential metrikler değerlendirilirken
  saatlik küme bootstrap'ı kullanılmalı (§12).
- X6'nın canlı örneklemi pencere kullanmaz, bütün canlı geçmişi tutar. Pencere eklenirse bu yeni varyant olur. Rejim kaymasına karşı
  uyumu ACI'nin α_t'si sağlar; test, kayma altında gerçekleşen dokunma oranının ~%10'a yakınsadığını gösteriyor.
- Thompson örneklemesi rastgeledir. Laboratuvarın `rng`'si verilirse tekrar üretilebilir, ama rng durumu state'e yazılmaz.
