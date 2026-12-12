# Backtest gerektirmeyen deneysel yöntemler: kanıt, repolar ve laboratuvara uyarlama

Tarih: 2026-12-11. Kapsam: Binance spot top-100 USDT, yalnız long, 50 USDT/işlem, en çok 3 açık pozisyon, komisyon her yönde %0,1.
Veri: TradingView tarayıcısından 10 sn'lik görüntüler. Emir defteri ve işlem akışı yok, Binance'e doğrudan erişim yok.
Bu belge önceki iki raporun (`docs/raporlar/`) üstüne kurulur. Onlarda işlenen maliyet duvarı, Carver hız limiti, ATLAS-HK çıkış
yığını, veto kanıtları ve DSR/MinBTL konuları burada tekrar edilmez; yalnızca gerektiğinde atıf yapılır.
Kod yazılmadı. Repodaki hiçbir dosya değiştirilmedi. Sözde kodlar yalnızca tasarımı netleştirmek için.

---

## 0. Yönetici özeti

1. **Laboratuvarın asıl sorunu yön sinyali değil, maliyet ve veri tazeliği.** 110 canlı işlemin medyan MFE'si (girişten sonraki en iyi an)
   yalnızca **%0,007**. İşlemlerin yarısı girişten sonra fiyatın lehte hiç anlamlı hareket ettiğini görmedi. Bu yüzden önerilen yöntemlerin
   hepsinin ortak hedefi "yükselir mi" değil, **"maliyeti (%0,2) ve tamponu aşacak bir hareket gelir mi"** sorusu ve cevap hayırsa
   **nakitte beklemek**.
2. **"Backtest yok" kuralı öğrenen yöntemlerle uyumlu kurulabilir.** Bunun yolu prequential (önce tahmin et, sonra öğren) düzen. Her tahmin
   sonucu bilinmeden kaydedilir, etiket ancak ufuk dolunca gelir, model ancak o zaman güncellenir. Öğrenme kuralı ve hiperparametreler
   önceden kaydedilip dondurulur. Geçmiş veriyle ön eğitim (warm start) yapılmaz.
3. **Örnek sayısı darboğazı aşılabilir.** Bunun için her parite için sistematik "aday anları" (ör. 15 dakikada bir) karşı-olgusal olarak
   etiketlenir: "şimdi alsaydım temkinli dolumla 30 dakikada ne olurdu?" Böylece günde 110 işlem yerine binlerce etiketli örnek birikir.
   Bu, önerilen deneylerin altısının da üzerinde çalıştığı **ortak altyapı**.
4. **Gölge defterler tam bilgi sağlıyor.** Bütün varyantların sonucu paralel olarak gözlendiği için sermaye dağıtımı aslında bir "bandit"
   problemi değil, **uzman tavsiyesi (Hedge / üstel ağırlık)** problemi. Bu, keşif maliyeti olmadan öğrenmek demek. "Nakit" kolu
   dahil edilmeli. Şu an bütün kollar negatif olduğu için doğru davranış çoğunlukla nakitte kalmak.
5. **Önerilen ilk 6 deney** (ayrıntılar §10'da): X1 çevrimiçi "maliyeti aşar mı" meta-filtresi; X2 nakit kollu Hedge/Thompson meta-dağıtıcı;
   X3 BOCPD kırılım çıkışı (bilgi stopu); X4 CUSUM olay girişi + hızlı zaman stopu; X5 BTC'den arındırılmış kesitsel rotasyon;
   X6 uyarlanabilir conformal (ACI) stop/hedef. Çıkış deneyleri (X3, X6), bütün varyantların bütün girişleri üzerinde gölge çıkış olarak
   **eşli** ölçülür. Örnek sayısını en hızlı biriktiren yol bu.

---

## 1. Başlangıç noktası: canlı kayıtların söyledikleri (betimleyici, parametre türetilmedi)

Kaynak: `data/canli/trades.jsonl` (110 kapanmış işlem, 24 varyant) ve `data/canli/ajan_mikro/sonuclar.json` (tazelik ölçümü).
Bu sayılar yalnızca tasarım ilkelerini gerekçelendirmek için. Hiçbir eşik bunlara göre seçilmedi.

| Gözlem | Değer | Tasarım sonucu |
|---|---|---|
| İşlem başı net getiri | ortalama %-0,59, medyan %-0,27; 9/110 kazanan | Yön tahmini değil, işlem yapmama kararı değerli |
| MFE (en iyi an) | medyan %0,007, p90 %0,85 | Çoğu giriş "hiç başlamayan" işlem. Giriş öncesi filtre çıkıştan önemli |
| "Sinyal bozuldu" çıkışı (E3/E4/E5) | 53 işlem, ort. %-0,49, ort. MFE %0,02, **medyan süre 1,7 dk** | Oluşmakta olan 15 dk mumun EMA9/21'i titreşiyor. Bilgi stopu kalıcılık şartı istiyor |
| "Başabaş" çıkışı | 17 işlem, ort. MFE %0,92 ama ort. sonuç %-0,18 | Tetik (+%0,25) ile dolum arasında ~%0,4 kayıp: bayat fiyatta dar fiyat eşikleri çalışmıyor |
| MFE ≥ %0,40 görmüş 30 işlem | ortalama sonuç %-0,62 | Kazananlar kârı geri veriyor; kâr alma mantığı fiyat tazeliğine bağlı |
| %1 iz süren (E0) | 17 işlem, ort. %-1,24 | Önceki raporun "en büyük şüpheli" tespitiyle tutarlı |
| Fiyat tazeliği | close medyan ~40 sn'de, bid/ask ~100 sn'de bir değişiyor (p90 ~140 sn / ~300 sn) | Etkin çözünürlük 10 sn değil, **~1 dk**. Karar ufku ≥ 15 dk olmalı |
| Keşif 1 (geçmiş, bir kerelik) | 5 dk medyan mutlak hareket %0,145; 15 dk %0,245; 1 s %0,477 | 5 dk ufukta tipik hareket maliyetin altında |

**Tasarım ilkeleri (bütün yöntemler için):**

- **İ1, hedef maliyet aşımı.** Öğrenme hedefi, temkinli dolumla (alış max(ask, close), satış min(bid, close)) ufuk içinde
  "+üst bariyere alt bariyerden önce dokunur mu" etiketi (üçlü bariyer). Ham yön değil.
- **İ2, ufuk ve çözünürlük.** Özellikler 1 dakikalık seyreltilmiş seriden (her dakika başındaki son görüntü) hesaplanır.
  Etiket ufku 30 dk (giriş) ve 60 dk (çıkış analizi). 10 sn'lik tekrarlanan değerler bağımsız gözlem sayılmaz.
- **İ3, fiyat eşikleri geniş, zaman ve bilgi eşikleri sıkı.** Bayat fiyatta %0,3'ten dar fiyat tetikleri güvenilmez (başabaş bulgusu).
  Hızlı kayıp kesme, fiyat yerine **zaman** ve **bilgi** üzerinden yapılır.
- **İ4, veri tazeliği vetosu (ortak, yeni deneylerin hepsinde).** Son 120 sn'de close değişmemişse ya da bid/ask 180 sn'den eskiyse
  giriş yok. Bu bir parametre ayarı değil, B2 dolum modelinin gerekçesiyle aynı veri kalitesi kuralı.
- **İ5, nakit bir seçenek.** Her öğrenen yöntemin "hiçbir şey yapma" kolu ya da eşiği var. Beklenen değer pozitif değilse işlem yok.

---

## 2. "Backtest yok" kuralı ile öğrenen yöntemler nasıl uzlaşır

Kural 2 şunu söylüyor: stratejiler yalnızca canlı akıştan, ileriye doğru karar verir ve hiçbir parametre geçmiş veriye göre ayarlanmaz.
Öğrenen bir model ağırlıklarını gözlemlerle günceller. Bunun kurala uyması için aşağıdaki düzen öneriliyor. **Sahibin onayı gerekir**,
çünkü kuralın yorumunu genişletiyor. Önerilen ek kural metni:

> "Öğrenen varyantta kaydedilen şey, öğrenme algoritması, hiperparametreleri, özellik listesi ve etiket tanımıdır. Bunlar sonradan
> değişmez. Model ağırlıkları yalnızca canlı akıştan, her tahmin kaydedildikten ve etiketi ufuk dolarak kesinleştikten sonra güncellenir.
> Geçmiş veriyle ön eğitim yapılmaz. Model durumu saatlik olarak diske yazılır, yeniden başlatmada kaldığı yerden devam eder."

Bu düzenin üç güvencesi var:

1. **Her tahmin örneklem dışı.** Prequential değerlendirmede ("interleaved test-then-train") her örnek önce test, sonra eğitim için kullanılır.
   Bu yüzden toplam performans kaydı tamamen ileriye dönük ([Gama vd. 2013, "On evaluating stream learning algorithms"](https://link.springer.com/article/10.1007/s10994-012-5320-9);
   [River, JMLR 2021](https://jmlr.org/papers/v22/20-1380.html)).
2. **Sızıntı yok.** t anındaki özellikler yalnızca t anındaki görüntüden ve t'ye kadar tutulan bellekten gelir. t için etiket en erken t+h'de
   oluşur. Model güncellemesi t+h'den önce yapılamaz (gecikmeli etiket kuyruğu).
3. **Deneme sayısı dürüst kalır.** Bir öğrenme kuralı = bir deneme (N'ye +1). Hiperparametre değişikliği = yeni varyant. Bandit/Hedge
   meta-yöntemleri de tek deneme sayılır, ancak kollarının her biri zaten kayıtlı deneme olarak N'de duruyor.

Gecikmeli etiket kuyruğu (sözde kod):

```
her dakika başında (t):
    x_t = ozellikler(goruntu_t, bellek)          # yalnız t'ye kadar
    p_t = model.predict_proba_one(x_t)          # once tahmin
    kayit.yaz(t, parite, x_t, p_t)               # tahmin, sonuc bilinmeden diske
    kuyruk.ekle(t, parite, x_t, giris_fiyati_temkinli(t))
    for (s, parite, x_s, g) in kuyruk.ufku_dolanlar(t):   # s + 30 dk <= t
        y_s = ucluu_bariyer_etiketi(g, fiyat_yolu[s..s+30dk])
        model.learn_one(x_s, y_s)                 # ancak simdi ogren
        metrik.update(y_s, p_s)                  # prequential log-loss / Brier
```

---

## 3. Ortak altyapı: aday akışı ve karşı-olgusal etiketleyici ("CF-etiketleyici")

Önerilen deneylerin altısı da bu tek bileşene dayanıyor. Uygulama maliyeti: **M** (bir modül + iki jsonl dosyası).

- **Aday anları:** Her parite için 15 dakikada bir sistematik örnek (93 parite × 4/saat = saatte ~370 aday, günde ~8.900). Ayrıca her
  varyantın her giriş sinyali (o anda defter dolu olsa bile) ayrı bir "sinyal adayı" olarak işaretlenir.
- **Temkinli giriş fiyatı:** t'den sonra kotasyon ilk yenilendiğinde max(ask, close). Bu, B2 kuralıyla aynı.
- **Etiketler (sabit, yuvarlak):**
  - `y30`: 30 dk içinde temkinli çıkış fiyatı (min(bid, close)) giriş × 1,006'ya, giriş × 0,994'e dokunmadan önce dokunursa 1. Önce alt
    bariyere dokunursa 0. Süre dolarsa, net getiri (komisyon %0,2 sonrası) > 0 ise 1, değilse 0.
  - `r30`: 30. dakikadaki net getiri (%, komisyon sonrası). Regresyon ve beklenen değer için.
  - `mae60`, `mfe60`: 60 dk içindeki en kötü ve en iyi an (%), ve bunların σ'ya bölünmüş hâli (X6 için).
- **±%0,6 neden:** Yuvarlak bir sayı. Keşif 1'in 30 dk tipik hareketinin (~%0,35) iki katına yakın, net olarak üst bariyer +%0,4, alt bariyer
  -%0,8 ediyor. Zaman aşımını yok sayarsak başabaş isabet olasılığı 0,8/1,2 = **0,67**. Bu eşik geçmiş veriye göre ayarlanmadı.
- **Bağımlılık uyarısı:** Adaylar zaman içinde (30 dk ufuk, 15 dk adım) ve kesitte (BTC ortak faktörü) bağımlı. Bu yüzden değerlendirmede
  "etkin örnek" sayısı saat başına bir küme sayılır. Model özelliklerine BTC değişimi de eklenir.

---

## 4. Aile 1: Çevrimiçi öğrenme (prequential sınıflandırıcı / regresör)

**Ne:** Akıştan tek tek örnek alıp her örnekte güncellenen modeller: online lojistik regresyon (SGD), Hoeffding ağaçları, Adaptive
Random Forest (ARF). Kavram kayması (concept drift) dedektörleriyle (ADWIN, Page-Hinkley) birlikte, piyasa rejimi değişince eski bilgiyi
unutabilirler.

**Kanıt düzeyi: hakemli yöntem, finansal faydası zayıf.**
- Saniyelik SPY verisinde 40 Hoeffding ağaçlı ARF + ADWIN (RCARF) prequential hatası ~%34,75, düz ARF ~%34,80. Yazarlar farkın "küçük"
  olduğunu ve al-tut'u tutarlı yenemeyeceklerini açıkça söylüyor; ticaret testi yok ([Suárez-Cetrulo vd., Entropy 2019](https://pmc.ncbi.nlm.nih.gov/articles/PMC7514129/)).
- Binance USDT spot 15 dk mumlarında kısa vadeli geri dönüş gerçek (ortalama örneklem dışı AUC ~0,531) ama kazanç işlem başına en fazla
  ~%0,013. 183 paritenin hiçbiri %0,05'lik maker maliyetini bile geçmiyor ([arXiv 2608.21888](https://arxiv.org/pdf/2608.21888)).
  Sonuç: **yön tahmin eden online model kriptoda maliyeti geçmez.** Model maliyeti aşan hareketin olasılığını tahmin etmeli ve çoğu
  zaman "işlem yapma" demeli.
- Meta-etiketlemenin (birincil sinyal + "bu sinyal kârlı mı" sınıflandırıcısı) en çok basit birincil modellerde işe yaradığı uygulayıcı
  görüşü önceki raporda işlendi. Bizim G0–G4 sinyallerimiz tam bu tür basit sinyaller.

**Maliyet sonrası çalışma ihtimali:** Bağımsız sinyal olarak düşük. **Veto/filtre olarak orta.** Asıl değeri, kötü girişlerin büyük
kısmını (medyan MFE %0,007) eleyerek işlem sayısını ve komisyonu düşürmek.

**Repolar** (yıldız / son push / lisans, 2026-12-11 GitHub API):

| Repo | Yıldız | Son push | Lisans | Neden |
|---|---|---|---|---|
| [online-ml/river](https://github.com/online-ml/river) | 6.179 | 2026-12-11 | BSD-3 | Saf Python, `learn_one/predict_one`. Aynı pakette `drift.ADWIN`, `bandit.ThompsonSampling/Exp3/LinUCBDisjoint`, `conf.RegressionJackknife`, `stats.EWMean/EWVar/EWCov/Quantile`, `evaluate.progressive_val_score` var. Laboratuvara tek bağımlılıkla en çok parçayı veriyor ([API](https://riverml.xyz/latest/api/overview/)) |
| [VowpalWabbit/vowpal_wabbit](https://github.com/VowpalWabbit/vowpal_wabbit) | 8.750 | 2026-10-15 | BSD-3 (GitHub "NOASSERTION" gösteriyor) | Çok hızlı online öğrenme ve `--cb_explore_adf` bağlamsal bandit. 93 parite × dakikalık akış için River yeterli; VW ancak özellik sayısı çok büyürse |
| [scikit-multiflow/scikit-multiflow](https://github.com/scikit-multiflow/scikit-multiflow) | 801 | 2023-11-02 | BSD-3 | Bakımı durdu, River'a birleşti. `creme` de 2020'de River'a birleşti. Yalnız referans |

**Uyarlama tasarımı (X1):**
- **Girdiler** (hepsi TV alanlarından ve canlı bellekten, ölçeksiz hâle getirilmiş): `change|5`, `change|15`, `change|60`; `RSI|15/60/240`;
  `ADX|15/60`; (EMA9−EMA21)/close (15 dk ve 1 s); BB konumu %b = (close−alt)/(üst−alt); spread %; `volume|1`'in parite bazında
  EWMean'e oranı (log); BTC `change|5/15`; kesitsel sıra: paritenin `change|60` yüzdelik sırası; UTC saati (sin/cos); son close güncellemesinden
  beri geçen saniye (tazelik).
- **Model:** `preprocessing.StandardScaler | linear_model.LogisticRegression(optimizer=SGD(0.01), l2=0.001)`. Yuvarlak, kütüphane varsayılanlarına
  yakın. Kalibrasyon için ayrıca prequential Brier skoru izlenir. İkinci aday olarak `forest.ARFClassifier(n_models=10)` **ayrı varyant**
  olur; ilk turda önerilmiyor (N bütçesi).
- **Karar kuralı:** Bir G-sinyali (ilk deneyde G1, en sık tetiklenen giriş) geldiğinde p̂(y30=1) ≥ **0,70** ise gir, değilse reddet ve
  reddi gölge işlem olarak kaydet. 0,70 = başabaş 0,67 + küçük tampon.
- **Isınma:** Model ilk **2.000 etiketli aday** (~6 saat) boyunca yalnız gölge modda çalışır, işlem açmaz. Isınma süresi önceden kayıtlı.
- **Değerlendirme:** (a) Prequential log-loss, "sabit taban oran" modelinden (aday akışında y30=1 oranının EW ortalaması) düşük mü?
  Bu ilk 2–3 günde cevaplanır. Model taban oranı yenemiyorsa filtre işe yaramıyor demektir. (b) İşlem tarafı: kabul edilen ve reddedilen
  G1 sinyallerinin gölge sonuçları eşli karşılaştırılır. ≥50 kabul + ≥50 ret gerekiyor.
- **Aşırı uyum riski ve önlem:** Risk özellik listesinin ve eşiğin "sonradan" değiştirilmesi. Önlem: liste ve eşik kayıtta donar. Değişiklik
  yeni varyanttır. Modelin kendisi tanım gereği her tahmini örneklem dışı yapar.

**Uygulama maliyeti:** M (CF-etiketleyici dahil). **Beklenen fayda:** yüksek (en çok zararı eleyebilecek kol).

---

## 5. Aile 2: Bandit / uzman tavsiyesi ile sermaye dağıtımı

**Ne:** Birden çok strateji (kol) arasında, gözlenen performansa göre sermayeyi canlı dağıtmak. Thompson sampling her kol için bir
posterior tutar ve örnekleyerek seçer. UCB iyimser üst sınırı seçer. EXP3 düşmanca (adversarial) ortamda bile pişmanlık garantisi verir.
İndirimli (discounted) ya da kayan pencereli sürümler durağan olmayan ortam için.

**Kanıt düzeyi: hakemli yöntem, finans uygulaması zayıf ve maliyetsiz.**
- Beş klasik portföy stratejisini kol sayan Thompson sampling (PBTS) çoğu veri setinde en iyi Sharpe'ı ve en düşük düşüşü verdi
  (FF25: 22,60 vs eşit ağırlık 20,02). Ancak günlük ETF ve S&P 500 verisinde kaybetti, yazarlar "yeterince sağlam değil" diyor.
  **İşlem maliyeti modellenmedi** ([arXiv 1911.05309](https://arxiv.org/pdf/1911.05309); benzer fikir: [Portfolio Blending via Thompson Sampling, IJCAI 2016](https://ijcai.org/proceedings/2016/283)).
- Durağan olmayan bandit teorisi, EXP3 tipi düşmanca algoritmalarla indirimli/pencereli algoritmalar arasındaki köprüyü kuruyor
  ([arXiv 2201.01628](https://arxiv.org/pdf/2201.01628)).
- **Kritik gözlem (bu rapora ait):** Bizim laboratuvarda bütün varyantlar gölge defterlerde paralel çalışıyor. Her kolun sonucu, seçilmese
  de gözleniyor. Bu **tam bilgi** ortamı. Doğru araç bandit değil, Hedge / üstel ağırlıklandırma. Keşfe para ödemek gerekmiyor.
  Bandit teorisi ancak gerçek sermayede (tek defter) anlam kazanır.
- **Sınır:** Bandit ya da Hedge kenar yaratmaz. Bütün kollar negatifse en az kaybettireni seçer. Bu yüzden **"nakit" kolu (getiri 0)**
  zorunlu. Bugünkü verilerle (bütün kollar negatif) beklenen davranış çoğunlukla nakitte kalmak. Bu, "kayıpları minimize et" isteğinin
  en ucuz karşılığı.

**Maliyet sonrası çalışma ihtimali:** Kâr üretme ihtimali, kollardan en az birinin pozitif olmasına bağlı. **Kayıp azaltma** ihtimali yüksek.

**Repolar:**

| Repo | Yıldız | Son push | Lisans | Neden |
|---|---|---|---|---|
| [online-ml/river](https://github.com/online-ml/river) (`river.bandit`) | 6.179 | 2026-12-11 | BSD-3 | `ThompsonSampling`, `UCB`, `BayesUCB`, `Exp3`, `EpsilonGreedy`, `LinUCBDisjoint`. Ek bağımlılık yok |
| [david-cortes/contextualbandits](https://github.com/david-cortes/contextualbandits) | 845 | 2026-12-11 | BSD-2 | Bağlamsal bandit için en zengin Python uygulaması; çevrimdışı politika değerlendirme araçları var |
| [SMPyBandits/SMPyBandits](https://github.com/SMPyBandits/SMPyBandits) | 427 | 2026-06-19 | MIT | Durağan olmayan politikalar (indirimli Thompson, kayan pencere UCB) referans uygulamaları |
| [fidelity/mabwiser](https://github.com/fidelity/mabwiser) | 301 | 2024-09-05 | Apache-2.0 | Temiz API, bağlamsal politikalar ([IEEE ICTAI 2019](https://ieeexplore.ieee.org/document/8995418)). Son push 2024; bakım yavaş |

**Uyarlama tasarımı (X2, "meta-defter"):**
- **Kollar:** Çalışan bütün varyantlar (V01–V24 ve yeni X'ler) + **nakit**. Her kolun gerçekleşen işlemleri kendi gölge defterinden okunur.
- **Ödül:** İşlem başı net getiri (%). Kol başına posterior: Normal, önsel ortalama 0, önsel std %0,5. Gözlem gürültüsü std %1
  (yuvarlak). Her yeni gözlemde eski bilgiye 0,99 indirim (etkin bellek ~100 işlem).
- **Karar kuralı:** Meta-defterde slot boşken herhangi bir kol sinyal verdiğinde, bütün kollar için θ örneklenir (nakit için θ=0).
  Sinyal veren kolun θ'sı en büyükse **ve** > 0 ise meta-defter o sinyali alır. Çıkış, kolun kendi çıkış yığınıdır.
- **Neden Thompson ve Hedge birlikte:** Tam bilgi olduğundan Hedge yeterli. Thompson'ın örneklemesi ise az veride tek bir kola erken
  kilitlenmeyi önlüyor. Alternatif: Hedge ağırlıkları w_i ∝ exp(η · indirimli toplam getiri_i), η = 1 (% başına). Hangisi seçilirse kayda
  o yazılır, diğeri ayrı varyant olur.
- **Bağlamlı sürüm (ikinci tur):** Bağlam = BTC 1 s trend işareti ve kesitsel dağılım (dispersion) üçlü dilim. `LinUCBDisjoint` ya da
  dilim başına ayrı posterior. Hisse senedi kanıtına göre yüksek dağılım sonraki momentum primini **düşürüyor**
  ([Stivers & Sun, JFQA 2010](https://ideas.repec.org/a/cup/jfinqa/v45y2010i04p987-1014_00.html)). Bu bağlamın neden anlamlı olabileceğini
  gösteriyor ama kriptoda doğrulanmadı.
- **Kaç işlemden sonra:** Meta-defterin değeri günlük net USDT farkıyla ölçülür. En az **4 hafta** ve meta-defterde ≥30 işlem gerekiyor.
- **Aşırı uyum riski:** Düşük. Öğrenme tamamen ileriye dönük ve hiperparametre sayısı 3 (önsel, gürültü, indirim). Tuzak: indirim
  faktörünü sonradan "daha iyi" bir değere çekmek. Bu yeni varyanttır.

**Uygulama maliyeti:** S (mevcut `trades.jsonl` akışını okuyan bir meta-defter). **Beklenen fayda:** orta-yüksek (kayıp tarafında kesin).

---

## 6. Aile 3: Rejim ve kırılım tespiti (BOCPD, CUSUM, ADWIN)

**Ne:**
- **BOCPD** (Bayesian Online Changepoint Detection): Her adımda "son kırılımdan beri geçen süre"nin (run length) posterior dağılımını
  özyinelemeli günceller. Yeni bir rejimin başladığını olasılıkla söyler ([Adams & MacKay 2007](https://arxiv.org/abs/0710.3742)).
- **CUSUM:** Normalize getirilerin birikimli toplamı bir eşiği aşınca "olay" üretir. Klasik istatistiksel süreç kontrolü. López de Prado
  bunu olay tabanlı örnekleme filtresi olarak kullanıyor (AFML).
- **ADWIN:** Uyarlanabilir pencereyle akışın ortalamasındaki kaymayı garantili yanlış alarm oranıyla tespit eder
  ([Bifet & Gavaldà, SDM 2007](https://researchportal.ip-paris.fr/en/publications/learning-from-time-changing-data-with-adaptive-windowing/)).

**Kanıt düzeyi: hakemli; finansta en güçlü örnek vadeli işlemlerde.**
- Bir derin momentum ağına çevrimiçi kırılım modülü eklemek, 1995–2020 boyunca Sharpe'ı yaklaşık **üçte bir**, 2015–2020'de yaklaşık
  **üçte iki** artırdı ([Wood, Roberts & Zohren 2021, "Slow Momentum with Fast Reversion"](https://arxiv.org/abs/2105.13727)). Veri günlük
  vadeli işlemler, kripto değil. Ama tezi tam istediğimiz şey: momentum içinde **hızlı dönüşü erken yakalamak**.
- Kripto için doğrudan, maliyet sonrası, gün içi bir BOCPD-çıkış çalışması bulunamadı. Bu, laboratuvarın özgün katkı alanı.

**Maliyet sonrası çalışma ihtimali:** Çıkış tetikleyicisi olarak orta. Çıkış komisyonu zaten taahhüt edildiği için (önceki rapor) erken çıkış
ek komisyon getirmez; risk yalnızca "kesilen kazanan". Giriş filtresi olarak (CUSUM olayı) düşük-orta.

**Repolar:**

| Repo | Yıldız | Son push | Lisans | Neden |
|---|---|---|---|---|
| [hildensia/bayesian_changepoint_detection](https://github.com/hildensia/bayesian_changepoint_detection) | 788 | 2026-12-08 | MIT | Hem çevrimiçi (Adams-MacKay) hem çevrimdışı BOCPD; en çok kullanılan Python uygulaması |
| [gwgundersen/bocd](https://github.com/gwgundersen/bocd) | 113 | 2023-09-03 | BSD-3 | ~100 satırlık okunur uygulama; kendi O(R) sürümümüzü yazmak için şablon |
| [kieranjwood/slow-momentum-fast-reversion](https://github.com/kieranjwood/slow-momentum-fast-reversion) | 280 | 2026-03-19 | MIT | Wood vd. makalesinin kodu; kırılım skorunun özellik olarak kullanımı |
| [deepcharles/ruptures](https://github.com/deepcharles/ruptures) | 2.136 | 2026-10-06 | BSD-2 | Çevrimdışı. Yalnızca keşif için, canlı karar için değil |
| [IFCA-Advanced-Computing/frouros](https://github.com/IFCA-Advanced-Computing/frouros) | 263 | 2026-12-02 | BSD-3 | Kavram kayması dedektörleri (CUSUM, Page-Hinkley, ADWIN); River'a alternatif |

**Uyarlama tasarımı:**
- **X3, BOCPD kırılım çıkışı ("bilgi stopu").** Her açık pozisyon için paritenin 1 dk log-getirileri (close'tan; değişmeyen close = 0 getiri)
  BOCPD'ye verilir. Model Normal (bilinmeyen ortalama ve varyans, Normal-Gamma önsel: μ0=0, κ0=1, α0=1, β0 = paritenin EW 1 dk varyansı).
  Tehlike oranı H = 1/60 (beklenen rejim süresi 60 dk). Run length 240'ta kesilir.
  **Çıkış kuralı:** Pozisyon yaşı ≥ 5 dk **ve** P(run length ≤ 5) > 0,5 **ve** yeni rejimin posterior ortalaması < 0 ise kapanışta çık.
  Bu kural E8'in "15 dk EMA9<EMA21" sinyal-bozulma çıkışının **yerine** geçer. O çıkış canlıda medyan 1,7 dk'da titreşerek
  tetikleniyor. Diğer E8 parçaları (felaket stopu, ilerleme yok, BTC şoku, taze fiyat) aynı kalır.
- **CUSUM olay filtresi (X4'ün girişi).** z_t = 1 dk getiri / EW std (60 dk yarı ömür). S⁺ = max(0, S⁺ + z_t − k), k = 0,5. S⁺ > h = 4
  olunca "yukarı olay" ve S⁺ = 0. (k = 0,5σ ve h = 4–5σ istatistiksel süreç kontrolünün standart değerleri.)
- **ADWIN kendi performansımızda (kill-switch).** Her varyantın işlem başı net getiri akışına `river.drift.ADWIN(delta=0.002)` (kütüphane
  varsayılanı) uygulanır. Ortalamada aşağı yönlü kayma tespit edilirse varyant 24 saat yeni giriş açmaz, gölgede izlenmeye devam eder.
  Bu, X2'nin nakit koluyla örtüşüyor. İlk turda ayrı deney olarak önerilmiyor, X2'ye teşhis olarak eklenebilir.
- **Kaç işlemden sonra:** X3 gölge çıkış olarak **bütün varyantların bütün girişlerinde** eşli çalıştırılırsa (§10), 50 eşli işlem bugünkü
  hızla (günde ~100–200 giriş) 1 günde birikir. Karar için ≥100 eşli işlem.
- **Aşırı uyum riski:** Tehlike oranı ve tetik eşiği sonradan oynanırsa yüksek. Önlem: H = 1/60 ve 0,5 sabit.

**Uygulama maliyeti:** S-M. **Beklenen fayda:** orta-yüksek (canlıda en sık çıkış nedenini doğrudan hedefliyor).

---

## 7. Aile 4: Kesitsel yöntemler

**Ne:** Paritelerin birbirine göre durumuna bakan kurallar. Göreli güç sıralaması ve rotasyonu; BTC'nin etkisinden arındırılmış "artık"
momentum; BTC'den altcoinlere gecikmeli yayılma (lead-lag); spot-only istatistiksel arbitraj; kesitsel dağılım rejimi.

**Kanıt düzeyi: kesitsel faktörler hakemli ve güçlü, ama günlük/haftalık ufukta; gün içi kanıt maliyet karşısında zayıf.**
- Kripto getirilerinin kesiti piyasa, büyüklük ve momentum faktörleriyle açıklanıyor ([Liu, Tsyvinski & Wu](https://cowles.yale.edu/sites/default/files/2022-10/LiuTsyvinskiWu2019%20COMMON%20RISK%20FACTORS.pdf)).
  Zaman serisi ve kesitsel momentum için kanıt önceki raporda (Han vd., CTREND).
- Günlük kısa vadeli geri dönüş düşük hacimli küçük paritelerde toplanıyor ve **Binance'te ücretler sonrası eşit ağırlıklı net getiri negatif**
  (~%-0,21/gün) ([Riksbank WP 413](https://www.riksbank.se/globalassets/media/rapporter/working-papers/2022/no.-413-trading-volume-and-liquidity-provision-in-cryptocurreny-markets.pdf)).
- 15 dk geri dönüş maliyeti geçmiyor ([arXiv 2608.21888](https://arxiv.org/pdf/2608.21888)).
- Bitcoin'de ilk yarım saatin getirisi son yarım saati öngörüyor (örneklem dışı R² %1,09). Ama kaldıraçsız başabaş maliyet yalnız
  **%0,03–0,10** ([Bitcoin intraday time-series momentum](https://centaur.reading.ac.uk/100181)). Bizim %0,2 maliyetimizin altında.
- BTC→altcoin ~1 dk öncülüğü gerçek ama makaledeki strateji %0,02 komisyona dayanıyor (önceki rapor, Kurihara & Matsumoto). Bizim
  verimizde close ~40 sn'de bir güncellendiği için 1 dk lead-lag'i yakalamak zaten mümkün değil. **Yalnızca veto olarak** (F1'de var).
- Hisse kanıtı: yüksek kesitsel dağılım sonraki momentum primini düşürüyor ([Stivers & Sun 2010](https://ideas.repec.org/a/cup/jfinqa/v45y2010i04p987-1014_00.html)).
- Spot-only istatistiksel arbitraj: eşli işlemin kısa bacağı olmadan yalnız "geride kalan bacağı al" yapılabilir. Bu, yarım ve kanıtsız bir
  ortalamaya dönüş stratejisi. Önceki raporun hükmü geçerli.

**Maliyet sonrası çalışma ihtimali:** Saatlik ya da daha yavaş, histerezisli (düşük devirli) bir rotasyonda **orta**. Dakikalık lead-lag ve
stat-arb için **düşük**.

**Repolar:**

| Repo | Yıldız | Son push | Lisans | Neden |
|---|---|---|---|---|
| [online-ml/river](https://github.com/online-ml/river) (`stats.EWCov`, `stats.EWVar`) | 6.179 | 2026-12-11 | BSD-3 | BTC betasını canlı, özyinelemeli tahmin etmek için yeterli |
| [philipperemy/lead-lag](https://github.com/philipperemy/lead-lag) | 142 | 2025-04-01 | MIT | Hayashi-Yoshida tahmincisi: **eşzamansız** gözlemlerden lead-lag. Bizim bayat close yapımıza uygun; teşhis için |
| [Marigold/universal-portfolios](https://github.com/Marigold/universal-portfolios) | 869 | 2026-12-10 | GitHub "NOASSERTION" | Çevrimiçi portföy seçimi (OLMAR, PAMR, CORN vb.); her adımda yeniden dengeleme, yüksek devir. Yalnızca fikir kaynağı |
| [hudson-and-thames/arbitragelab](https://github.com/hudson-and-thames/arbitragelab) | 716 | 2024-05-19 | BSD-3 | Eşli işlem/kointegrasyon; kısa bacak gerektirdiği için yalnız referans |

**Uyarlama tasarımı (X5, "artık momentum rotasyonu"):**
- **Girdiler:** Her parite için 1 dk getirilerden `EWCov(r_i, r_BTC)` ve `EWVar(r_BTC)` ile β_i (yarı ömür 1 gün; ısınma 6 saat).
  σ_i = EW std(1 dk getiri) × √60. Saatlik getiri: `change|60`.
- **Skor:** s_i = (change|60_i − β_i · change|60_BTC) / σ_i. Yani BTC'den bağımsız, volatiliteye göre normalize saatlik güç.
- **Karar kuralı:** Her saat başı +2 dk'da (ilk 10 sn kaçınılır), en yüksek skorlu 3 parite s > 1 ise hedef portföy. Piyasa filtresi:
  paritelerin yarısından fazlasında `change|60` > 0 değilse yeni giriş yok. **Histerezis:** Elde tutulan parite sıralamada ilk 10'dan düşmedikçe
  ya da s < 0 olmadıkça satılmaz. En az tutma 60 dk, en fazla 6 saat. Felaket stopu %-3 (taze fiyatla).
- **Neden histerezis:** Devir maliyeti öldürüyor. "İlk 3'e gir, ilk 10'dan düşünce çık" kuralı sıralamadaki gürültülü yer değişimlerinde işlem
  üretmez. 3 ve 10 yuvarlak, ayarlanmadı.
- **Kaç işlemden sonra:** Saatte en fazla birkaç işlem; ≥60 işlem ~1–2 hafta.
- **Aşırı uyum riski:** "Top-k", eşik ve histerezis bandı üç serbestlik derecesi. Önlem: sabit; ham momentum kontrolüyle eşli.

**Uygulama maliyeti:** M (portföy düzeyi karar; mevcut "sinyal → defter" akışından farklı bir çağrı düzeni). **Beklenen fayda:** orta.
Kanıtın en sağlam olduğu aileye (momentum) en yakın deney bu.

---

## 8. Aile 5: Olay ve sıçrama yöntemleri

**Ne:** Fiyat ve hacim olaylarının kümelenmesini modelleyip olaydan sonra hızlı girip hızlı çıkmak ya da olay sırasında uzak durmak.
Hawkes süreci, her olayın kısa süreliğine yeni olay olasılığını artırdığı ("kendini uyaran") bir nokta süreci.

**Kanıt düzeyi: kümelenme hakemli ve güçlü; yönlü işlem kanıtı zayıf ya da ters.**
- BitMEX BTC'de Hawkes dallanma oranı ~**0,8**: orta fiyat değişimlerinin yaklaşık %80'i içsel (önceki hareketlerin tetiklediği).
  En iyi geriye bakış penceresi ~60 dk ([Mark, Sila & Weber, EJoF 2022](https://infoscience.epfl.ch/record/278329/files/Mark-Sila-Weber-EJoF-2022.pdf)).
  Yani hareketler kümeleniyor. Bu, **oynaklık ve risk** için güçlü bir bilgi, yön için değil.
- Anormal hacim, ertesi gün **daha düşük** getiri öngörüyor (en yüksek ve en düşük beşte birlik dilim farkı günde ~%-0,50). Etki, Binance coin
  için marjin işlemi açınca **kayboluyor** ([Garfinkel vd.](https://biz.uiowa.edu/faculty/jgarfinkel/pubs/crypto_divop.pdf)). Top-100'ün
  çoğu marjinli, yani "hacim patlamasını kovala" fikrini destekleyen bir kanıt yok. Varsa yön ters.
- Bitcoin gün içi momentum yalnızca yüksek hacimli ve yüksek oynaklıklı günlerde anlamlı ([Reading](https://centaur.reading.ac.uk/100181)).
  Bu, "olay + hacim" koşullu girişin en iyi destek noktası, ama maliyet sorunu aynı.
- Tek günlük aşırı tepki sonrası BTC/ETH/LTC'de sonuçlar karışık; bazıları rastgele işlemden ayrışmıyor; maliyet yok
  ([Brunel](https://www.brunel.ac.uk/economics-finance-and-accounting/research/pdf/1917-Oct-GMC-Momentum-effect-in-the-Cryptocurrency-Market-after-One-day-Abnormal-Returns.pdf)).
- Likidasyon kaskadı: zorunlu satışların %87,8'i ilk 30 dk'da (önceki rapor). **Dipten tepki alımının büyüklüğüne dair kaynak yok.**
  Ayrıca bizde likidasyon akışı yok; ancak fiyattan tahmin edilebilir.

**Maliyet sonrası çalışma ihtimali:** "Kırılım + hızlı zaman stopu" için düşük-orta (kanıt anekdot + çıkarım). Kaskad tepki alımı için belirsiz.
Hawkes yoğunluğunun **veto** olarak kullanımı için orta.

**Repolar:**

| Repo | Yıldız | Son push | Lisans | Neden |
|---|---|---|---|---|
| [X-DataInitiative/tick](https://github.com/X-DataInitiative/tick) | 651 | 2026-11-10 | BSD-3 | Hawkes kestirimi için en olgun Python/C++ kütüphanesi. Yalnızca keşif analizinde parametre *ölçmek* için; canlı kural sabit parametreli |
| [slinderman/pyhawkes](https://github.com/slinderman/pyhawkes) | 251 | 2023-08-18 | MIT | Bayesçi çok değişkenli Hawkes; araştırma kodu |
| [stefanoviana/crypto-pump-scanner](https://github.com/stefanoviana/crypto-pump-scanner) | 18 | 2026-04-27 | MIT | Gerçek zamanlı pompa tarayıcısı. Anekdot düzeyi, yalnız tasarım fikri |

Not: Sabit parametreli üstel çekirdekli Hawkes yoğunluğu, kütüphane gerektirmeden O(1) özyinelemeyle hesaplanır:
λ(t) = μ + Σ α·e^{−β(t − tᵢ)} → her adımda λ ← μ + (λ − μ)·e^{−βΔt} + α·[olay].

**Uyarlama tasarımı:**
- **X4, CUSUM olay girişi + hızlı zaman stopu ("kırılım, ama tez çabuk sınanır").**
  - Giriş: CUSUM yukarı olayı (§6, k=0,5, h=4) **ve** `volume|1` paritenin 60 dk EWMean'inin ≥ 3 katı **ve** F1 vetosu temiz **ve** İ4 tazelik.
  - Çıkış: 10 dk içinde MFE < +%0,4 ise çık ("tez çabuk sınanır"). MFE ≥ %0,8 olduysa tepeden %0,6 iz süren (taze fiyatla). Felaket stopu
    %-2,5. En fazla 2 saat.
  - Neden: Canlıda işlemlerin yarısı hiç başlamıyor (medyan MFE %0,007). Olay tabanlı giriş "fiyat zaten hızla hareket ediyor" koşulunu
    zorunlu kılıyor. Zaman stopu da hareket devam etmezse ucuzdan çıkıyor. Hız gereksinimi "kayıpları minimize eden hızlı karar"
    isteğinin en doğrudan karşılığı.
  - Kontrol: aynı çıkış yığınıyla **rastgele giriş** (yeni R0 kopyası). Ayrıca X4 olaylarında gölge "giriş yapmadan izle" (olay sonrası 30 dk
    getiri) kaydı.
- **Yedek H1, Hawkes satış kümesi vetosu ve tepki alımı (ilk 6'da değil).** Olay = |1 dk getiri| > 3σ. Aşağı olaylar için λ_aşağı (μ = 0,
  α = 1, β = 1/10 dk). λ_aşağı > 2 iken yeni giriş yok. Tepki alımı: λ_aşağı zirvesinin yarısına indiğinde ve fiyat 60 dk EMA'nın 3σ
  altındaysa gir, 60 dk zaman stopu, hedef BB orta bandı. Rebound büyüklüğü kanıtı olmadığı için ilk turda değil.

**Uygulama maliyeti:** X4 için S. **Beklenen fayda:** orta (yeni bir giriş ailesi, rastgele kontrolle hızla ayrışıp ayrışmadığı görülür).

---

## 9. Aile 6: Uyarlanabilir risk

### 9.1 Conformal prediction ile stop ve hedef

**Ne:** Bir modelin hata dağılımından, dağılım varsayımı olmadan, istenen kapsama oranında (%90 gibi) bir tahmin aralığı üretmek.
Uyarlanabilir sürüm (ACI) zaman serisinde dağılım kayarken bile uzun vadede hedef kapsamayı korur.

**Kanıt düzeyi: hakemli yöntem (NeurIPS 2021); finansta yalnızca oynaklık tahmini örneği.**
ACI kuralı α_{t+1} = α_t + γ(α − err_t). Burada err_t, gerçekleşen değer aralığın dışındaysa 1. Makale γ = 0,005 kullanıyor ve hisse
oynaklığı (GARCH) ile seçim gecesi verisinde sınıyor ([Gibbs & Candès, NeurIPS 2021](https://papers.nips.cc/paper_files/paper/2021/file/0d441de75945e5acbc865406fc9a2559-Paper.pdf)).
Kripto stop yerleşiminde maliyet sonrası test bulunamadı.

**Repolar:**

| Repo | Yıldız | Son push | Lisans | Neden |
|---|---|---|---|---|
| [scikit-learn-contrib/MAPIE](https://github.com/scikit-learn-contrib/MAPIE) | 1.718 | 2026-12-09 | BSD-3 | Zaman serisi için ACI/EnbPI sürümleri; olgun |
| [salesforce/online_conformal](https://github.com/salesforce/online_conformal) | 116 | 2025-05-01 | Apache-2.0 | Çevrimiçi conformal yöntemlerinin (ACI, SAOCP vb.) referans uygulamaları |
| [henrikbostrom/crepes](https://github.com/henrikbostrom/crepes) | 588 | 2026-07-08 | BSD-3 | Basit, bağımlılığı az; Mondrian (koşullu, dilimli) conformal |
| [aangelopoulos/conformal-time-series](https://github.com/aangelopoulos/conformal-time-series) | 152 | 2023-11-30 | MIT | Zaman serisi conformal yöntemlerinin karşılaştırmalı kodu |

ACI tek satırlık bir güncelleme. Canlı kural için kütüphane gerekmez, River'ın `stats.Quantile`'ı yeterli.

**Uyarlama tasarımı (X6, "conformal stop/hedef"):**
- **Girdi:** CF-etiketleyicinin `mae60/σ` ve `mfe60/σ` akışı (σ = giriş anındaki 1 dk EW std × √60). Mondrian dilimleme: 3 oynaklık dilimi
  (σ'nın kesitsel tersile göre).
- **Stop:** Giriş anında, aynı dilimdeki geçmiş canlı adaylarda MAE_z'nin α_t-alt yüzdeliği L. Stop = giriş × (1 + L·σ). α başlangıcı 0,10.
  Her kapanan işlemde err = 1{fiyat stopa dokundu}, γ = 0,005 ile ACI güncellemesi.
- **Hedef / iz aktivasyonu:** MFE_z'nin medyanı M. Fiyat giriş × (1 + M·σ)'ya ulaşınca iz süren başlar, mesafe = |L|·σ / 2.
- **Kalan parçalar:** E8'in zaman sınırı, ilerleme-yok ve BTC şoku çıkışı aynı kalır. Değişen yalnızca fiyat stopu ve kâr koruma geometrisi.
- **"Backtest yok" uyumu:** Dağılımlar yalnız canlı aday akışından, ileriye doğru birikir. Isınma: dilim başına ≥200 aday olmadan sabit
  yedek değerler (stop %-2,5, iz aktivasyonu %0,8) kullanılır.
- **Kaç işlemden sonra:** Gölge çıkış olarak bütün girişlerde çalışınca ≥100 eşli işlem; dilim bazında ≥30.
- **Aşırı uyum riski:** Düşük (kural dağılımdan gelir, elle seçilen tek şey α=0,10 ve γ=0,005, ikisi de kaynakta standart).

### 9.2 Çevrimiçi Kelly / volatilite hedefleme

- **Kanıt:** Bitcoin'i %30 hedef oynaklığa ölçeklemek, yarı ömürden bağımsız olarak Sharpe'a yaklaşık **0,4** ekledi (2012–2024)
  ([Man Group](https://www.man.com/insights/crypto-too-hot-to-handle)). Tam Kelly aşırı agresif; kesirli Kelly büyümeyi biraz feda edip
  düşüş riskini çok azaltıyor ([MacLean, Thorp & Ziemba](https://www.stat.berkeley.edu/~aldous/157/Papers/Good_Bad_Kelly.pdf)).
- **Bizdeki sınır:** Kural 50 USDT/işlem. Bu yüzden yalnızca **aşağı** ölçekleme mümkün: boyut = 50 × min(1, σ_ref / σ_t), σ_ref =
  evrenin medyan σ'sı. Kelly kesri X2'nin posteriorundan: f = 0,25 × μ̂/σ̂², [0, 1] aralığına kırpılmış (50 USDT'ye çarpan). Bugün μ̂ < 0
  olduğundan f = 0: Kelly'nin söylediği de "işlem yapma".
- **Öneri:** İlk 6'da ayrı deney değil. X2 doğrulanırsa meta-defterin boyut kuralı olarak ikinci turda.

### 9.3 MAE/MFE'den canlı öğrenen çıkış ve "bilgi stopu"

- X6 bunun dağılım tabanlı hâli. Daha ileri sürüm: "k. dakikada MFE < q ise nihai kazanma olasılığı nedir" sorusunu CF-etiketleyici
  verisinden çevrimiçi lojistik regresyonla öğrenmek. İkinci tur.
- **Bilgi stopu:** Fiyat yerine "giriş tezinin geçerliliği" bozulunca çıkmak. Canlıdaki EMA tabanlı sürüm (E3/E4/E5) titreşiyor (medyan
  1,7 dk). Önerilen iki sağlam sürüm: (a) X3'ün BOCPD kırılım çıkışı, (b) X1 modelinin p̂'si girişteki değerinin yarısına düşerse çık. (b)
  X1 doğrulanınca ikinci turda.

### 9.4 Hızlı reddetme vetoları

Önceki rapordaki veto yığınına (spread, saat, BTC şoku, kaskad, maliyet kapısı) bu çalışmadan iki ekleme:
- **Tazelik vetosu (İ4):** bayat kotasyonla giriş yok. Ortak altyapıya konur.
- **Model vetosu:** X1'in p̂ < 0,70 reddi. Reddedilen her sinyal gölgede izlenir, yani vetonun kendisi de ölçülür.

**Uygulama maliyeti:** X6 için M (CF-etiketleyici hazırsa S). **Beklenen fayda:** orta. "ATR 2x3 çok klasik" eleştirisine en doğrudan cevap.

---

## 10. Aile 7: Diğer deneysel yönler

### 10.1 Genetik / evrimsel varyant üretimi (yalnız ileriye dönük değerlendirme)

- **Kanıt:** S&P 500'de genetik algoritmayla bulunan kurallar %0,25 tek yön maliyetle 10 test döneminin 9'unda al-tut'un gerisinde kaldı
  (yılda ~%-2,05). Kurallar yalnızca düşük oynaklıklı günlerde piyasada kalmayı öğrendi ([Allen & Karjalainen, JFE 1999](https://www.cs.montana.edu/courses/spring2007/536/materials/Lopez/genetic.pdf)).
  Kanıt düzeyi: hakemli, **olumsuz**.
- **Bizdeki sorun:** Her yeni mutant N'ye +1 ekler. Evrim N'yi hızla patlatır ve DSR eşiği aşılamaz hâle gelir.
- **Uygulanabilir sürüm ("canlı turnuva"):** Haftada en fazla 4 mutant. Ebeveynler yalnız gölge performansa göre seçilir. Mutantlar yalnız
  **sonraki** haftanın verisinde değerlendirilir. Terfi için önceden kayıtlı eşik. N bütçesi: ayda en fazla 16 deneme. İlk turda önerilmiyor.
- **Repolar:** [DEAP/deap](https://github.com/DEAP/deap) (6.469, 2026-04-17, LGPL-3.0; genetik programlama dahil);
  [ahmedfgad/GeneticAlgorithmPython (PyGAD)](https://github.com/ahmedfgad/GeneticAlgorithmPython) (2.236, 2026-11-23, BSD-3);
  [facebookresearch/nevergrad](https://github.com/facebookresearch/nevergrad) (4.239, 2026-12-02, MIT; türevsiz optimizasyon, gürültülü amaç).

### 10.2 LLM / haber duygusu sinyalleri

- **Kanıt:** ChatGPT'nin WSJ manşet etiketleri **aylık** hisse getirisini örneklem dışı R² %1,17 ile öngörüyor; DeepSeek öngörmüyor
  ([arXiv 2502.10008](https://arxiv.org/html/2502.10008v1)). Günlük hisse getirisi için benzer bulgu
  ([Lopez-Lira & Tang](https://arxiv.org/pdf/2304.07619v6)). LLM tahminlerinde ileriye bakma (lookahead) yanlılığı ciddi bir risk
  ([arXiv 2512.23847](https://arxiv.org/pdf/2512.23847)). Kripto üretim kaydında LLM ajanlarının yön avantajı yok (önceki rapor, arXiv 2609.05663).
- **Bizdeki sorun:** Haber akışı yok; dakikalık ufukta haberin fiyata yansıması saniyeler. Kanıt aylık/günlük ufukta.
- **Öneri:** İlk turda yok. En fazla **günlük rejim bayrağı** olarak ileride (ör. "bugün büyük olumsuz haber var → yeni giriş yarım"), o da ayrı varyant.
- **Repolar:** [AI4Finance-Foundation/FinGPT](https://github.com/AI4Finance-Foundation/FinGPT) (21.796, 2026-12-10, MIT);
  [ProsusAI/finBERT](https://github.com/ProsusAI/finBERT) (2.305, 2026-10-12, Apache-2.0);
  [TauricResearch/TradingAgents](https://github.com/TauricResearch/TradingAgents) (126.089, 2026-12-08, Apache-2.0; yalnız araştırma).

### 10.3 Topluluk (ensemble) oylaması

- **Kanıt:** Çok göstergeyi birleştiren CTREND haftalık ve kesitsel ufukta çalışıyor, ağırlıkları öğreniyor (önceki rapor). Sabit eşikli oylamanın
  gün içi kriptoda kanıtı yok.
- **Sorun:** Negatif beklentili sinyallerin oylaması negatif kalır. Oylama yalnızca sinyaller arasındaki gürültü bağımsızsa işe yarar; G0–G2
  aynı RSI/EMA ailesinden ve yüksek korelasyonlu.
- **Öneri:** Ayrı deney değil. X1'in lojistik modeli zaten G-sinyallerinin girdilerini **öğrenilmiş ağırlıklı** bir topluluk olarak birleştiriyor.
  X2 de varyantlar arası öğrenilmiş bir topluluk.

### 10.4 "Ters ATLAS" (sinyalin tersi / gecikmeli hâli)

- **Mantık hatası uyarısı:** Spot long-only'de sinyalin tersi (açığa satış) yapılamaz. Tersine çevirmek yalnızca brüt kaybı maliyetten büyük
  sinyallerde işe yarar. G0'ın canlı ortalaması %-1,4 civarında, ama örnek sayısı 5 (V01, V03, V13) ve anlamsız.
- **Uygulanabilir sürümler:**
  (a) **Gecikmeli ATLAS:** G0 tetiklendikten sonraki 60 dk içinde fiyat 15 dk EMA21'e geri çekilir ve `change|5` > 0 olursa al.
  Tez: G0 "aşırı ısınma" yakalıyor, giriş soğumadan sonra yapılmalı. G3'e benziyor ama G0'a koşullu.
  (b) **ATLAS sonrası kaçınma:** G0 tetiklenen paritede 60 dk giriş yasağı. Bu, diğer varyantlara veto olarak teşhis edilebilir.
- **Öneri:** (a) yedek deney (ilk 6'nın dışında, maliyet S). (b) gölge teşhis olarak ücretsiz eklenebilir.

---

## 11. Karşılaştırmalı özet

| # | Yöntem | Kanıt düzeyi | Maliyet sonrası ihtimal (bizde) | Uygulama | Beklenen fayda sırası |
|---|---|---|---|---|---|
| 1 | Çevrimiçi "maliyeti aşar mı" meta-filtresi (X1) | Hakemli yöntem; kripto yön tahmini olumsuz, filtre olarak çıkarım | Orta (kayıp azaltma) | M | 1 |
| 2 | Nakit kollu Hedge/Thompson meta-dağıtıcı (X2) | Hakemli yöntem; finans uygulaması maliyetsiz | Kayıp azaltmada yüksek, kârda kollara bağlı | S | 2 |
| 3 | BOCPD kırılım çıkışı (X3) | Hakemli (vadeli işlemde Sharpe +1/3) | Orta | S-M | 3 |
| 4 | Conformal (ACI) stop/hedef (X6) | Hakemli yöntem; finansta oynaklık örneği | Orta | M | 4 |
| 5 | Artık momentum rotasyonu (X5) | Hakemli faktör kanıtı (günlük/haftalık) | Orta | M | 5 |
| 6 | CUSUM olay girişi + hızlı zaman stopu (X4) | Süreç kontrolü hakemli; ticari kanıt çıkarım/anekdot | Düşük-orta | S | 6 |
| 7 | Hawkes satış kümesi vetosu / tepki alımı (H1) | Kümelenme hakemli; tepki büyüklüğü kanıtsız | Veto orta, alım belirsiz | S | yedek |
| 8 | Gecikmeli ATLAS | Kanıt yok (canlı gözlem) | Belirsiz | S | yedek |
| 9 | Volatilite hedefli / kesirli Kelly boyut | Hakemli + uygulayıcı (Sharpe +0,4 BTC) | Orta, ama 50 USDT tavanı sınırlıyor | S | ikinci tur |
| 10 | Bağlamsal bandit (dağılım/trend bağlamı) | Hakemli yöntem | Belirsiz | M | ikinci tur |
| 11 | Canlı genetik turnuva | Hakemli, olumsuz | Düşük; N'yi patlatıyor | L | ertele |
| 12 | LLM/haber duygusu | Hisse aylık/günlük olumlu; kripto ajan olumsuz | Düşük (veri yok, ufuk uyumsuz) | L | ertele |
| 13 | BTC→alt lead-lag işlem sinyali | Hakemli, ama %0,02 komisyon varsayımı | Çok düşük (bayat close) | S | yalnız veto |

---

## 12. Değerlendirme protokolü (bütün deneyler için)

1. **Kayıt:** Her X deneyi `lab/DENEMELER.md`'ye V25+ koduyla, tarihi, gerekçesi ve **bütün sabitleriyle** yazılır. Toplam deneme 24 → 30.
   Yeni kontrol kopyaları da sayılır (X4 rastgele kontrolü, X5 ham momentum kontrolü → 32). Öğrenen deneyler için §2'deki kural metni
   sahip onayıyla eklenir.
2. **Eşleme:**
   - **Çıkış deneyleri (X3, X6):** Bir "gölge çıkış katmanı" olarak **bütün varyantların bütün girişlerinde** çalışır. Her giriş için
     (kendi çıkışı, X3 çıkışı, X6 çıkışı) üçlüsü aynı fiyat yolunda hesaplanır. Fark işlem bazında eşli.
     Ek olarak birer bağımsız defter (G1 + X3 çıkışı, G1 + X6 çıkışı) yol bağımlılığını (soğuma, slot) ölçer. Kontrol: V24 (G1 + E8).
   - **Veto/filtre deneyi (X1):** Aynı G1 sinyal akışında kabul edilen ve reddedilen sinyallerin gölge sonuçları. Kontrol: V24
     (filtresiz G1 + E8).
   - **Giriş deneyleri (X4, X5):** Aynı çıkış yığınını kullanan rastgele/ham kontrol, aynı zaman diliminde.
   - **Meta-deney (X2):** Aynı sinyal akışında "ilk gelen alır" eşit ağırlıklı meta-defter ve nakit (0). Günlük net USDT farkı eşli.
3. **İstatistik:** Eşli farkların ortalaması ve saatlik küme bootstrap'ı ile %90 güven aralığı. Karar için (a) eşli fark aralığı > 0,
   (b) kendi net ortalaması > 0, (c) DSR > 0,95 (güncel N ile). Bunlar gerçek para için önceki raporun eşikleriyle aynı.
   Bu turun amacı gerçek para kararı değil, eleme.
4. **Erken durdurma (yalnız zarar tarafı):** ≥50 işlemden sonra eşli farkın %90 aralığının üst ucu < 0 ise deney "kaybeden" olarak işaretlenir,
   gölgede sürer ama X2'nin kol listesinde ağırlığı kendiliğinden düşer. Parametresi değiştirilmez.
5. **Teşhis metrikleri:** Kesilen kazanan / kurtarılan kayıp (önceki rapor), prequential log-loss (X1), BOCPD tetik başına ortalama
   kaçınılan kayıp (X3), ACI gerçekleşen kapsama oranı (X6 için hedef ~%90), devir (X5).

---

## 13. Önerilen ilk 6 deney

Ortak koşullar: 50 USDT/işlem, en çok 3 açık pozisyon, komisyon her yönde %0,1, B2 dolum, F1 vetosu, **İ4 tazelik vetosu**, çıkış kararları
taze fiyatla (min(bid, close)). Sıralama beklenen fayda / uygulama maliyetine göre.

| Deney | Giriş | Çıkış | Öğrenme / uyarlama mekanizması | Gerekçe | Kontrol ve eşli karşılaştırma planı |
|---|---|---|---|---|---|
| **X1** Çevrimiçi meta-filtre | G1 sinyali **ve** p̂(y30=1) ≥ 0,70 | E8 | River `StandardScaler → LogisticRegression(SGD 0,01, l2 0,001)`. CF-etiketleyicinin 15 dk'lık aday akışından prequential öğrenme; etiket ±%0,6 / 30 dk üçlü bariyer, temkinli dolum. Isınma 2.000 aday (yalnız gölge). Geçmişle ön eğitim yok | Canlıda medyan MFE %0,007: kayıpların ana kaynağı "hiç başlamayan" girişler. Yön tahmini kriptoda maliyeti geçmiyor, ama "maliyeti aşar mı" filtresi işlem sayısını ve komisyonu kesebilir | Kontrol **V24** (G1 + E8, filtresiz). Aynı G1 sinyallerinde kabul ve ret kümelerinin gölge sonuçları eşli. Ön kontrol: 2–3 günde log-loss < taban oran modeli. Karar: ≥50 kabul + ≥50 ret |
| **X2** Nakit kollu meta-dağıtıcı | Herhangi bir kolun sinyali, θ_kol en büyük ve > 0 ise | Kolun kendi çıkışı | İndirimli Gauss-Thompson (önsel ort. 0, std %0,5; gürültü std %1; indirim 0,99/işlem). Tam bilgi: bütün kollar gölge defterlerden güncellenir. Nakit kolu θ = 0 | Bütün kollar şu an negatif; bandit/Hedge kenar yaratmaz ama kaybedenlere sermaye vermeyi hızla keser ve pozitife dönen kolu yakalar. "Kayıpları minimize et" isteğinin en ucuz karşılığı | Kontrol: aynı sinyal akışında **"ilk gelen alır" eşit ağırlıklı meta-defter** ve **nakit** (0 USDT). Günlük net USDT farkı eşli. Karar: ≥4 hafta ve ≥30 meta-işlem |
| **X3** BOCPD kırılım çıkışı | G1 (bağımsız defter) + bütün varyantların girişleri (gölge çıkış) | E8; ama 15 dk EMA sinyal-bozulma çıkışı yerine: yaş ≥ 5 dk ve P(run ≤ 5) > 0,5 ve yeni rejim ortalaması < 0 → çık | BOCPD (Normal-Gamma, H = 1/60, 1 dk getiriler), parite başına canlı güncellenen posterior; önsel varyans canlı EW varyanstan | Canlıda en sık çıkış "sinyal bozuldu": medyan 1,7 dk, ort. %-0,49. EMA titreşiyor. Kırılım modülü vadeli işlemlerde Sharpe'ı ~1/3 artırdı. Çıkış komisyonu zaten ödenecek, erken çıkış ek komisyon getirmez | Kontrol **V24** ve her girişin **kendi çıkışı**. Aynı giriş ve aynı fiyat yolunda işlem bazında eşli fark; kesilen kazanan / kurtarılan kayıp. Karar: ≥100 eşli işlem (~1–2 gün) |
| **X4** CUSUM olay girişi + hızlı zaman stopu | CUSUM yukarı olayı (z = 1 dk getiri/EW σ; k = 0,5; h = 4) ve `volume|1` ≥ 3 × 60 dk EWMean, F1 + İ4 temiz | 10 dk'da MFE < %0,4 → çık; MFE ≥ %0,8 sonrası tepeden %0,6 iz; felaket %-2,5; en fazla 2 saat | Eşik normalizasyonu canlı EW σ ile (rejime kendiliğinden uyum); CUSUM durumu canlı birikir | "Hareket zaten başladıysa gir, devam etmezse ucuzdan çık": hızlı karar + küçük kayıp isteğini doğrudan sınar. Kümelenme kanıtı (Hawkes dallanma ~0,8) hareketlerin kısa süre devam etme eğilimini destekliyor | Kontrol: **aynı çıkış yığınıyla rastgele giriş** (yeni R0 kopyası, eşit işlem hızı). Ek gölge: X4 olaylarından sonra 30 dk getiri (girişsiz). Karar: ≥60 işlem |
| **X5** BTC'den arındırılmış kesitsel rotasyon | Saat başı +2 dk: s = (change\|60 − β·change\|60_BTC)/σ; ilk 3 ve s > 1; paritelerin yarısından fazlası yükselişte değilse giriş yok | İlk 10'dan düşünce ya da s < 0; en az 60 dk, en fazla 6 saat; felaket %-3 | β ve σ canlı `EWCov`/`EWVar` (yarı ömür 1 gün, ısınma 6 saat); sıralama her saat canlı | Literatürde maliyet sonrası hayatta kalan aile momentum; gün içi gürültüyü azaltmak için BTC faktörü çıkarılıyor; histerezis devri düşürüyor | Kontrol: **aynı kuralla ham momentum** (β'sız s = change\|60/σ) ve **saatlik rastgele 3 parite**. Aynı saatlerde eşli. Karar: ≥60 işlem (~1–2 hafta) |
| **X6** Conformal (ACI) stop/hedef | G1 (bağımsız defter) + bütün varyantların girişleri (gölge çıkış) | Stop: aynı oynaklık dilimindeki canlı adayların MAE/σ'sının α_t-yüzdeliği; iz aktivasyonu MFE/σ medyanında, mesafe stop/2; E8'in zaman, ilerleme-yok ve BTC şoku çıkışları aynı | ACI: α_{t+1} = α_t + 0,005·(0,10 − err_t); dağılımlar CF-etiketleyiciden canlı birikir; dilim başına <200 aday iken sabit yedek (%-2,5 / %0,8) | "ATR 2x3 çok klasik" eleştirisine cevap: stop mesafesi gelenekten değil, canlı dağılımdan ve hedef kapsama oranından. Başabaş bulgusu (ort. MFE %0,92 → sonuç %-0,18) dar sabit eşiklerin bayat fiyatta çalışmadığını gösteriyor | Kontrol **V24** ve her girişin **kendi çıkışı**, X3 ile aynı eşli düzen. Ayrıca gerçekleşen kapsama ~%90 mı? Karar: ≥100 eşli işlem, dilim başına ≥30 |

**Yedekler (ilk 6 sonuç verince ya da biri erken elenirse):** H1 Hawkes satış kümesi vetosu/tepki alımı, gecikmeli ATLAS, X1'in ARF sürümü,
volatilite hedefli boyut (X2'ye bağlı), bağlamsal X2.

**Uygulama sırası önerisi:** (1) CF-etiketleyici + İ4 tazelik vetosu + gölge çıkış katmanı (ortak altyapı) → (2) X3, X6 (gölge çıkış; en hızlı
veri) → (3) X2 (mevcut trades akışı üzerinde) → (4) X4 → (5) X1 (ısınma süresi gerektiği için altyapı biter bitmez başlatılmalı, karar
gölgede birikir) → (6) X5.

---

## 14. Açık sorular ve riskler

- **Sahip onayı gerekiyor:** §2'deki "öğrenen varyant" kural metni. Onaysız X1, X2, X6 başlatılmamalı.
- **TV alanları:** X4 ve X5 `volume|1`, ve 1 dk close serisi için `lab/strategies.py` FIELDS listesine alan eklenmesini gerektirir (mevcut liste
  `volume|15` içeriyor). Yeni alan eklemek mevcut varyantların kurallarını değiştirmez, ama kayıt formatını değiştirir; ayrı oturumda yapılmalı.
- **Kesitsel bağımlılık:** Altcoinler BTC ile birlikte hareket ettiği için eşli farklar saat içinde korelasyonlu. Bootstrap saatlik kümelerle yapılmalı.
- **Bayat fiyat:** Bütün çıkış kuralları ~1 dk gecikmeyle çalışıyor. Hiçbir deney bunu aşamaz; yalnızca X3/X6 fiyat eşiklerini genişleterek
  daha az duyarlı hâle gelir.
- **Deneme bütçesi:** N 24'ten ~32'ye çıkıyor. Önceki rapordaki MinBTL uyarısı geçerli: canlı birkaç haftada 32 denemeden çıkacak en iyi sonuç,
  DSR'den geçmeden kanıt sayılmaz.

## Kaynaklar (bu rapora özgü)

- Gama, Sebastião, Rodrigues, [On evaluating stream learning algorithms](https://link.springer.com/article/10.1007/s10994-012-5320-9), Machine Learning 2013.
- Montiel vd., [River: machine learning for streaming data in Python](https://jmlr.org/papers/v22/20-1380.html), JMLR 2021; [River API](https://riverml.xyz/latest/api/overview/).
- Suárez-Cetrulo, Cervantes, Quintana, [Incremental Market Behavior Classification in Presence of Recurring Concepts](https://pmc.ncbi.nlm.nih.gov/articles/PMC7514129/), Entropy 2019.
- [Short-horizon mean reversion in cryptocurrency markets](https://arxiv.org/pdf/2608.21888), arXiv 2608.21888.
- [Adaptive Portfolio by Solving Multi-armed Bandit via Thompson Sampling](https://arxiv.org/pdf/1911.05309); [Portfolio Blending via Thompson Sampling, IJCAI 2016](https://ijcai.org/proceedings/2016/283); [Bridging Adversarial and Nonstationary Multi-armed Bandit](https://arxiv.org/pdf/2201.01628); [MABWiser, ICTAI 2019](https://ieeexplore.ieee.org/document/8995418).
- Adams & MacKay, [Bayesian Online Changepoint Detection](https://arxiv.org/abs/0710.3742); Wood, Roberts, Zohren, [Slow Momentum with Fast Reversion](https://arxiv.org/abs/2105.13727); Bifet & Gavaldà, [ADWIN](https://researchportal.ip-paris.fr/en/publications/learning-from-time-changing-data-with-adaptive-windowing/).
- Liu, Tsyvinski, Wu, [Common Risk Factors in Cryptocurrency](https://cowles.yale.edu/sites/default/files/2022-10/LiuTsyvinskiWu2019%20COMMON%20RISK%20FACTORS.pdf); [Riksbank WP 413](https://www.riksbank.se/globalassets/media/rapporter/working-papers/2022/no.-413-trading-volume-and-liquidity-provision-in-cryptocurreny-markets.pdf); [Bitcoin intraday time-series momentum](https://centaur.reading.ac.uk/100181); Stivers & Sun, [JFQA 2010](https://ideas.repec.org/a/cup/jfinqa/v45y2010i04p987-1014_00.html).
- Mark, Sila, Weber, [Hawkes reflexivity in Bitcoin](https://infoscience.epfl.ch/record/278329/files/Mark-Sila-Weber-EJoF-2022.pdf); [Abnormal volume and crypto returns](https://biz.uiowa.edu/faculty/jgarfinkel/pubs/crypto_divop.pdf); [Brunel overreaction study](https://www.brunel.ac.uk/economics-finance-and-accounting/research/pdf/1917-Oct-GMC-Momentum-effect-in-the-Cryptocurrency-Market-after-One-day-Abnormal-Returns.pdf).
- Gibbs & Candès, [Adaptive Conformal Inference Under Distribution Shift](https://papers.nips.cc/paper_files/paper/2021/file/0d441de75945e5acbc865406fc9a2559-Paper.pdf); [Man Group, Crypto: too hot to handle](https://www.man.com/insights/crypto-too-hot-to-handle); MacLean, Thorp, Ziemba, [Good and bad properties of the Kelly criterion](https://www.stat.berkeley.edu/~aldous/157/Papers/Good_Bad_Kelly.pdf).
- Allen & Karjalainen, [Using genetic algorithms to find technical trading rules](https://www.cs.montana.edu/courses/spring2007/536/materials/Lopez/genetic.pdf); [ChatGPT and DeepSeek](https://arxiv.org/html/2502.10008v1); [Lopez-Lira & Tang](https://arxiv.org/pdf/2304.07619v6); [Detecting Lookahead Bias in LLM Forecasts](https://arxiv.org/pdf/2512.23847).
- Yıldız, son push ve lisans bilgileri: GitHub REST arama API'si, 2026-12-11. "Son push" = depoya son kod gönderimi.
