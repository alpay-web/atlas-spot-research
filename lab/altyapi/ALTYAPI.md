# lab/altyapi — gösterge motoru, 1 dk mum kaydı, B3 broker

Saf Python stdlib (Mac'te ek paket gerekmez; Python ≥ 3.10). Testler: `python3 -m pytest -q lab/altyapi`
(Hypothesis gerekir; pandas varsa ATLAS satır sadakati testi de koşar, yoksa atlanır). `ruff check lab/altyapi` temiz.
Kaynak: `docs/arastirma/wickline_incelemesi.md` öneri 2-4; GUNLUK 2026-12-12 09:00 KARAR (geçmiş mumla ısıtmak serbest,
parametre ayarı yasak). Bu klasör mevcut hiçbir dosyayı değiştirmez; entegrasyon ana oturumun işidir.

## 1. `gosterge.py` — artımlı göstergeler

İki aile, ayrı adlarla:

| | `tv_uyumlu` (Pine `ta.*`) | `atlas_sadik` (atlas.py satırları) |
|---|---|---|
| EMA | SMA tohumlu, α=2/(n+1) | `ewm(span, adjust=False)` ilk değer tohumlu; `min_periods` yalnız maske (3239-3240 maskeli, 9829-9831 maskesiz) |
| RSI | Wilder (RMA), kayıp 0 → 100 | `_rsi` 6682-6716, varsayılan `"sma"` (+ `"wilder"`, `"ema"`); `up/(down+1e-12)` → düz pencerede **0** |
| BB | ddof=0 | ddof=1 (9839-9846) → bant genişliği oranı tam √(n/(n−1)) (n=20: ×1,026) |
| ATR | RMA(TR), ilk barda H−L | `tr.ewm(alpha=1/n)`, maskesiz, ilk bardan değer (6718-6721) |
| DMI/ADX | Pine `ta.dmi` örneği (`ta.tr` ilk barda na; TR ortalaması 0 ise DI önceki değerde) | `surum="9848"` (tf skoru, varsayılan): −DM koşulu süzülmüş +DM ile kıyaslanır, yani up == dn > 0 iken −DM = dn. `surum="6726"` (make_features) ham up ile kıyaslar. Paydalarda +1e-12 |
| MACD | 12/26/9 SMA tohumlu | 8175-8177 (`ema` 3239, maskeli); ham değer döner (ATLAS özniteliği `(macd−signal)/close·100`) |

`atlas_sadik.SMA` = `tv_uyumlu.SMA`. `make_features`'teki `fillna(50)` uygulanmaz: ısınmada değer `None`.

API (talipp esinli):
```python
from lab.altyapi.gosterge import tv_uyumlu, atlas_sadik, GostergeSeti
r = tv_uyumlu.RSI(14); r.add(101.2)      # yeni bar -> değer | None
r.update(101.5)                          # son (açık) barı yeniden hesapla; istenildiği kadar çağrılabilir
r.deger, r.n; d = r.durum(); r.yukle(d)  # JSON'a yazılabilir durum
d = tv_uyumlu.DMI(14).add(mum)           # mum: .high/.low/.close nesnesi, sözlük ya da (h, l, c) demeti -> (+DI, -DI, ADX)
bb = atlas_sadik.BB(20, 2).add(x)        # (orta, üst, alt)
s = GostergeSeti("tv" | "atlas"); s.ekle(mum); s.guncelle(mum); s.degerler()
# -> {"EMA9","EMA21","RSI","ADX","ADX+DI","ADX-DI","BB.basis","BB.upper","BB.lower","ATR","MACD.macd","MACD.signal"}
```
Doğrulama: elle hesaplanmış örnekler; Pine `ta.dmi` ve MACD için bağımsız toplu hesapla eşitlik; atlas ailesi pandas ile
ATLAS kodunun kopyasına karşı (1e-7); Hypothesis: RSI 0-100, BB oranı, `update` = son girdiyle `add`, JSON gidiş-dönüş.
**TradingView'dan alınmış sayısal referans değer yok**: TV uyumu canlı gölge karşılaştırmayla ölçülmeli (§4.3).

## 2. `mum.py` — 1 dk mum kaydı ve üst zaman dilimleri

- `ALANLAR_1M = ["open|1","high|1","low|1","close|1","volume|1"]`; `gozlem_al(snap)` eksik/tutarsız satırı (h<l, kapanış
  aralık dışı, negatif hacim) `None` yapar.
- `MumKurucu(tolerans_ms=60_000, gecikme_ms=30_000).gozle(ts, o,h,l,c,v) -> [kapanan Mum]`. Kurallar (modül başı):
  yinelenen görüntü atılır; aynı açılışlı küçülen görüntü aynı dakikadaysa `bayat`; aynı açılışlı büyüyen görüntü dakika
  bitiminden 30 sn içinde gelirse önceki mumun gecikmeli güncellemesi; kapanmış mumun eski hali `bayat`; aksi halde yeni mum.
  Saat dakikasından farklı başlangıca itilen mum `belirsiz=True`. Açık mum 60 sn yeni görüntü gelmezse zaman aşımıyla kapanır.
  `sayac` = {yinelenen, bayat, zaman_asimi}. Bilinen sınır: OHLCV'si bir öncekiyle birebir aynı düz mum (işlem yok) ayırt edilemez.
- `Mum(t, o, h, l, c, v, n, belirsiz)`: `t` UTC ms başlangıç; `n` 1 dk'da gözlem sayısı, üst dilimde içerdiği 1 dk sayısı
  (`n < dk` = eksik dakika).
- `Toplayici(dk).ekle(mum_1m) -> [kapanan]`, `.kismi(acik_1m)` açık (repaint) mum. UTC ızgarası (4h: 00/04/08… UTC).
- `MumDefteri(tfs=(5,15,60,240), aileler=("tv","atlas"))`:
  - `gozle(ts, snaps) -> [(sembol, tf_dk, Mum)]` (tf_dk=1 dahil kapanan mumlar),
  - `alanlar(sym, "tv"|"atlas")` → TV adlarıyla `{"RSI|15", "EMA9|60", "BB.upper|15", "ADX|60", "close|60", ...}` (açık mum dahil),
  - `acik(sym, tf)`, `isit(sym, gecmis_1m_mumlar)`, `durum()`/`yukle()` (JSON).
- `yaz_saatlik(dizin, [(sym, Mum)])` → `mum1m_YYYYMMDD_HH.jsonl.gz` (mumun başlangıç saatine göre, ekleme kipi);
  `oku_saatlik(yol)`.

Isınma notu: 4h RSI14 ~15 bar (60 saat), ADX14 tv ~28 bar ister; canlı kayıtla dolana kadar değerler `None` döner.
Geçmiş mumla ısıtma (`isit`) yalnız durum başlatmadır; hangi kaynaktan yapılacağı kural 3'e uymalı (451/reset aşılmaz).

## 3. `broker_b3.py` — B3 dolum modeli

`BookB3(BookB2)`, `Book` arayüzüyle aynı (`order`, `on_snapshot`, `cancel_buys`, `state`, `load`). Ek alanlar:
`seviye_fn(pozisyon, ts) -> (stop | None, hedef | None)` ve `son_mum` (durumda saklanır).
Kotasyon demeti `(bid, ask, close, high|1, low|1, open|1)`; son üçü yoksa B2 ile birebir aynı davranır.

- Aralık uçları: mum değiştiyse (açılış değişti / high düştü / low yükseldi) tüm high|1/low|1; aynı mumdaysa yalnız yeni uç.
  Girişten önceki uçlar sayılmaz (taban giriş görüntüsünde alınır).
- Stop: dip ≤ stop → dolum `min(stop, dip)`. Hedef: tepe ≥ hedef → dolum `min(hedef, bid, close)`. İkisi birden → önce stop.
- Dokunuş bekleyen SATIŞ'ın önüne geçer. İşlem kaydına `dokunus=True`, `seviye` eklenir; `exit_reason` `dokunus_stop|dokunus_hedef`.
- Kontrolden sonra `p.high/p.low`'a aralığın yeni uçları katılır (`UC_GUNCELLE = True`): iz süren stoplar dakika içi zirveden
  hesaplanır, MFE/MAE işlem fiyatı uçlarını içerir. B1/B2'de yalnız bid izlenir; raporda bu fark belirtilmeli.
- Seviyeler pozisyonun görüntü ÖNCESİ durumuyla hesaplanır (aralıkta tepe ve dibin sırası bilinmiyor; temkinli).

## 4. Entegrasyon (ana oturum; bu ajan dokunmadı)

### 4.1 `strategies.py`
- `FIELDS` sonuna ekle (sıra önemli değil, ad ile eşleniyor): `"open|1", "high|1", "low|1", "close|1", "volume|1"`.
  Bu, mevcut varyantların davranışını değiştirmez (yalnız yeni sütun). İstek boyutu +5 sütun.
- B3 için seviye fonksiyonları (çıkış kuralının fiyat eşiklerinin aynısı; zaman ve sinyal tabanlı koşullar kuralda kalır):
  ```python
  def seviye_e0(p, ts):                       # E0: en yüksek bid'den %1 iz
      return p.high * 0.99, None
  def seviye_e4(p, ts):                       # E2 felaket + E4 başabaş + sıkılaşan iz (E5/E7/E8 aynı fiyat eşikleri)
      e = p.entry_price
      stops = [e * (1 - 250 / 1e4)]
      peak = (p.high / e - 1) * 1e4
      if peak >= 60:
          stops.append(e * (1 + 25 / 1e4))
      if peak > 0:
          trail = max(60, 200 - 20 * (ts - p.entry_ts) / 3.6e6)
          stops.append(p.high - trail * e / 1e4)
      return max(stops), None
  ```
  E6'nın hedefi (15m orta bant) görüntüye bağlı olduğundan `seviye_fn` kapanışla değil, son görüntünün `BB|15` değeriyle
  kurulmalı (ör. run.py bir sözlükte sembol başına son orta bandı tutar).
- `BROKER(name)` → `"B3"` dönecek bir `B3_SET` ve varyant → seviye fonksiyonu eşlemesi.

### 4.2 `run.py`
```python
from lab.altyapi.broker_b3 import BookB3
from lab.altyapi.mum import MumDefteri, yaz_saatlik
books = {n: (BookB3(n, seviye_fn=SEVIYE[n]) if BROKER(n) == "B3" else BookB2(n) if BROKER(n) == "B2" else Book(n)) ...}
quotes = {s: (v.get("bid"), v.get("ask"), v.get("close"), v.get("high|1"), v.get("low|1"), v.get("open|1"))
          for s, v in snaps.items()}         # B1/B2 yalnız ilk 2-3 alanı kullanır; geriye uyumlu
defter = MumDefteri()                         # başta: data/canli/mum_state.json varsa defter.yukle(json.load(...))
kapanan = defter.gozle(ts, snaps)
yaz_saatlik(OUT, [(s, m) for s, tf, m in kapanan if tf == 1])     # data/canli/mum1m_YYYYMMDD_HH.jsonl.gz
# save_state ile birlikte: json.dump(defter.durum(), open(OUT + "/mum_state.json.tmp", "w")); os.replace(...)
```
- Gölge karşılaştırma (karar vermez, yalnız kayıt): her N dakikada `defter.alanlar(sym, "tv")` ile TV'nin `RSI|15`, `RSI|60`,
  `ADX|60`, `BB.upper|15`, `EMA9|15` alanları arasındaki fark `data/canli/golge.jsonl`'a yazılır; ısınmamış değerler (`None`)
  ve `belirsiz`/`n < dk` mumlar ayrı etiketlenir. Bu, motorun ve mum kaydının sağlamasıdır; hiçbir parametre değişmez.
- `gaps.jsonl` boşluklarından sonra defterin göstergeleri eksik dakikalarla sürer (`n < dk`); raporda belirtilmeli.

### 4.3 Sadık ATLAS (V25/V26) için
`defter.alanlar(sym, "atlas")` ATLAS formülleriyle (RSI-SMA, BB ddof=1, DMI 9848) 15m/1h/4h değer verir; TV alanlarının
yerine kullanılabilir. ATLAS'ın tf skoru `min_bars=50` ister: yeterli bar yoksa ATLAS gibi "değer yok" sayılmalı.

## 5. DENEMELER.md için B3 kayıt taslağı (numaralar entegrasyonda verilir)

> ## 2026-12-1x HH:MM UTC — B3 dolum modeli (veri kalitesi, yeni varyant seti)
> Görüntüler ~10 sn aralıklı; fiyat basamaklı atlıyor ve bid ~2 dk bayat kalabiliyor (XLM: zirve %+1,28 görüldü,
> başabaş eşiği %+0,25 atlandı, %0,00'dan çıktı). B3 = B2 + görüntüler arasında dakikanın `high|1`/`low|1` değeri bir
> stop/hedef seviyesine değdiyse dokunuş; ikisi birden değdiyse önce stop; dolum seviyenin kendisi değil temkinli taraf
> (stop: min(seviye, dip); hedef: min(seviye, bid, son fiyat)); komisyon %0,1. Pozisyon zirvesi dakika içi tepeyi de içerir.
> Seviyeler kayıtlı çıkışların fiyat eşikleridir (E0: zirve −%1; E4/E5/E7/E8: felaket −%2,5, başabaş +%0,25, sıkılaşan iz);
> yeni eşik yok, hiçbir parametre veriye göre seçilmedi. Kaynak: wickline incelemesi öneri 4.
> Yeni varyantlar (kurallar aynen, yalnız dolum B3): Vaa = V13 (G0+E0), Vbb = V14 (G0+E4, veto), Vcc = V15 (G1+E4, veto),
> Vdd = V23 (G3+E7, veto), Vee = V24 (G1+E8, veto), Vff = V18 (R0+E4, veto; rastgele kontrol).
> Değerlendirme: B2/B3 eş kural karşılaştırması; B3 sonuçları B2'den kötü çıkarsa model daha temkinli demektir, kural değişmez.
> Deneme sayısı +6.

Alan eklemesi (`FIELDS` +5) varyant değildir ama kayda geçmeli: "2026-12-1x: 1 dk mum alanları kaydediliyor (mum1m_*.jsonl.gz),
gösterge motoru gölge modda; hiçbir varyantın kararı değişmedi."
