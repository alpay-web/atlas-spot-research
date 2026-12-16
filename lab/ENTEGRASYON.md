# Entegrasyon — 2026-12-16

Kapsam (koordinatör kararı, kırmızı takım 2026-12-15'e dayanarak): **önce altyapı**. Yeni varyantlardan yalnız
V25 (Sadık ATLAS) ve onun eşleştirilmiş rastgele kontrolü V26 açık. Diğer bütün yeni varyantlar kodda hazır,
numarasız TASLAK olarak **kapalı**.

## Ne bağlandı

| Parça | Nerede | Not |
|---|---|---|
| 1 dk alanlar | `lab/strategies.py` FIELDS sonuna `open|1, high|1, low|1, close|1, volume|1` | strategies.py'deki tek değişiklik; ad ile eşlenir |
| Laboratuvar çekirdeği | `lab/motor.py` (`Laboratuvar.adim_isle`) | G/Ç yok; run.py ağ+dosya, replay.py kuru çalıştırma |
| V01-V24 | `motor._eski_varyantlar` | eski run.py döngüsü aynen + `ctx["symbol"]` + istisna yakalama |
| MumDefteri + GostergeSeti | `motor._ortak` → `mum1m_YYYYMMDD_HH.jsonl.gz`; durum `state_ek.json["mum"]` | karar vermez; 15 dk'da bir `golge.jsonl` (TV alanı ↔ motor) |
| BookB3 / BookB2Iptal | `lab/altyapi/broker_b3.py`, `lab/altyapi/broker_b2i.py` | yalnız TASLAK B3/H4 varyantlarında kullanılır |
| İ4 tazelik vetosu | `lab/yeni_varyantlar.py` `Tazelik` | V25/V26'da açık; H/B3 taslaklarında yalnız gölge (`signals.jsonl` "i4") |
| Sadık ATLAS | `lab/aileler/sadik_atlas.py` | ortak `BarDeposu`; ilk başlatmada `data/canli/snap_*.jsonl.gz` ile ısınır (yalnız bar). Davranışı değiştirmeyen önbellek eklendi (`BarDeposu.parcalar`), testli |
| Çökme dayanıklılığı | varyant başına `try/except` → `errors.jsonl` (`variant`, `err`, `tb`) + `devre_disi`; bileşen hatası bağımlılarını kapatır; tur düzeyinde son savunma | `state.json["devre_disi"]` kalıcı: yeniden açmak için kaydı silin |
| Durum | `state.json` (30 sn: defterler + küçük durum, `surum: 2`), `state_ek.json` (5 dk + çıkış: bar deposu, X1/X6, mum defteri) | eski `state.json` (ts/tickers/books) aynen yüklenir, açık pozisyonlar korunur (testli) |
| Heartbeat | `heartbeat.json`: `dongu` {son, medyan, p95, max ms, son 360 tur}, `ag_ms`, `varyant`, `devre_disi`, `bilesen_hata` | |

## Açık varyantlar (26)
V01-V24 (değişmedi) + **V25** Sadık ATLAS + **V26** R0 (ısınmış parite) + V25'in aynı çıkışı. Ayrıntı: `lab/DENEMELER.md` 2026-12-16.
Not: SADIK_ATLAS.md taslağında "V26" geç giriş freniydi; o kayda girmedi, artık `T_FREN` taslağıdır.

## Kapalı taslaklar (`lab/yeni_varyantlar.py` `TASLAK`, `Laboratuvar(..., taslak=True)`)
`T_FREN`, `T_XA`-`T_XF` (Sadık deneysel); `T_X1`/`T_X1K`, `T_X2`/`T_X2K`, `T_X6`/`T_X6K` (öğrenen + kontroller);
`T_H1`-`T_H7`, `T_H3K` (fırsat hipotezleri, her biri eşine göre tek değişiklik); `T_B3_V13/V14/V15/V23/V24/V18`.
Açmadan önce: DENEMELER.md'ye tarih + gerekçe + numara; numara verilince ad değişir. Regresyon testi taslaklar açıkken de
V01-V24'ün değişmediğini doğrular. X6 için "bütün girişlerde gölge çıkış" katmanı ve X2 Hedge sürümü yazılmadı.

## Doğrulama
- `python3 -m pytest -q lab` → 220 test geçti (yaklaşık 33 sn). `lab/test_regresyon.py`: eski döngü kopyasıyla birebir
  (sentetik 900 tur × 24 parite, taslaklar dahil açık; ayrıca kayıtlı canlı görüntüde). Bozma denemesi (yeni R0'lar eski
  rng'yi kullansın) testi düşürdü.
- `ruff check lab`: bu işin dosyaları temiz. Kalan uyarılar başka ajanların yazmakta olduğu `lab/populasyon/` ve
  `lab/analiz/cok_gun.py` dosyalarında. `lab/broker.py` için yalnız stil kuralları `pyproject.toml`'da yok sayıldı
  (dondurulmuş dosyaya dokunulmadı).
- Kuru çalıştırma `python3 -m lab.replay` (çıktı geçici klasöre, data/canli'ye dokunmaz): `data/canli/mac` 464 görüntü
  0 hata; taslaklar açıkken de 0 hata; 1 dk alanlı `ajan_mikro` kaydı 383 görüntü 0 hata.
- Döngü süresi (`python3 -m lab.benchmark`, 93 parite, Sadık ısınmış, 60 sn'de bir bütün paritelerin skoru aynı turda):
  bu makinede varsayılan max ~180 ms, taslaklarla max ~400 ms. Ölçüt 2000 ms.

## Mac'e dağıtım
1. Lab'ı durdur (`lab/mac/LAB_DURDUR.command`), `state.json`'ı yedekle.
2. Kodu çek. Ek paket yok (stdlib; Python 3.13).
3. `python3 -m pytest -q lab` ve `python3 -m lab.benchmark` → `max_ms` 2000'in altında olmalı (Intel Mac'te birkaç kat
   yavaş olabilir; aşarsa önce taslakların kapalı olduğunu kontrol et).
4. `lab/mac/LAB_BASLAT.command`. İlk başlatmada Sadık ATLAS bar deposu mevcut `snap_*.jsonl.gz` dosyalarından ısınır
   (bir kez, dosya sayısına göre ~1 dk sürebilir; `errors.jsonl`'a `"bilgi": "sadik_isinma N goruntu"` yazılır).
5. İlk 10 dk: `heartbeat.json` → `dongu.max_ms`, `devre_disi` boş, `bilesen_hata` boş; `mum1m_*.jsonl.gz` oluşuyor.
6. Geri dönüş: eski koda dönülürse yeni `state.json` eski run.py ile de yüklenir (fazla anahtarlar yok sayılır;
   V25/V26 defterleri kullanılmaz).

## Bilinen riskler
- İstek +5 sütun; TV alanlardan birini döndürmezse satır uzunluğu tutmaz ve o parite o turda atlanır (eski davranış).
- V25 ilk 8 gün pratikte işlem yapmaz (4 sa ısınması); kendi kayıtlarla ısınma boşlukludur (Mac 81 saat çevrimdışıydı),
  boşluk sonrası ilk bar boşluğun hareketini taşır.
- V26 işlem hızı V25'ten çok farklı olacak (rastgele girişler). Karşılaştırma işlem başı / tutma saati başı yapılmalı.
- `state_ek.json` birkaç MB (bar deposu ~5 MB); 5 dk'da bir yazılır. Çökmede en fazla 5 dk'lık bar/mum durumu kaybolur
  (defterler 30 sn'de bir yazılır; Sadık iz stopu HWM'yi giriş fiyatından yeniden kurar).
- Devre dışı kalan varyantın açık pozisyonları donar (kapatılmaz); heartbeat'te görünür.
- `signals.jsonl` büyümesi: V25/V26 yalnız emir/veto anında yazar; İ4 vetoları V26'da her rastgele tetikte bir satır.
