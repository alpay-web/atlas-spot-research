"""Canlı laboratuvar ana döngüsü: python -m lab.run [saniye_arası] [çalışma_saati]

Her turda TradingView'dan top-100 Binance spot görüntüsünü çeker ve lab.motor.Laboratuvar'a verir (bekleyen emirleri
doldurur, çıkışları ve girişleri değerlendirir). Gerçek emir yok; yalnız scanner.tradingview.com okunur.

Dosyalar (data/canli/):
- state.json: defterler + küçük durum, 30 sn'de bir (eski sürümün dosyasıyla uyumlu yüklenir; açık pozisyonlar korunur).
- state_ek.json: Sadık ATLAS bar deposu, X1/X6 öğrenen durum, 1 dk mum defteri; 5 dk'da bir ve çıkışta.
- trades.jsonl, signals.jsonl, gaps.jsonl, errors.jsonl; snap_YYYYMMDD_HH.jsonl.gz (görüntüler);
  mum1m_YYYYMMDD_HH.jsonl.gz (1 dk mumlar); x1_*.jsonl, x6_ornek.jsonl, golge.jsonl (öğrenen/gölge kayıtlar).
- heartbeat.json: son tur zamanı, açık pozisyonlar, döngü süresi (ms), devre dışı varyantlar.
"""
import glob
import gzip
import json
import os
import shutil
import sys
import time
import zlib

from lab import paralel, tarama, yukselen
from lab import tv_recorder as tv
from lab.altyapi.mum import yaz_saatlik
from lab.basit.basit import BasitAile
from lab.motor import Laboratuvar
from lab.strategies import FIELDS

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
OUT = os.environ.get("ATLAS_VERI") or os.path.join(ROOT, "data", "canli")   # sunucuda depo dışı: /var/lib/atlas/canli
GAP_MS = 60_000
AGIR_KAYIT_S = 300
BASIT_TOHUM = 20261216          # DENEMELER 2026-12-16 basit aile kaydı; değişmez
# Sarılmış, sabitlenmiş veya tokenize hisse varlıkları: kendi fiyat hareketi yok ya da farklı seans saati
EXCLUDE = {"BINANCE:WBETHUSDT", "BINANCE:WBTCUSDT", "BINANCE:RWUSDUSDT", "BINANCE:BNSOLUSDT",
           "BINANCE:NVDABUSDT", "BINANCE:SPCXBUSDT", "BINANCE:UUSDT"}


def _oku_json(path):
    if not os.path.exists(path):
        return None
    with open(path) as f:
        return json.load(f)


def _yaz_json(path, obj, **kw):
    tmp = path + ".tmp"
    with open(tmp, "w") as f:
        json.dump(obj, f, **kw)
    os.replace(tmp, path)


def append(name, rows, out=OUT):
    if rows:
        with open(os.path.join(out, name), "a") as f:
            f.writelines(json.dumps(r, ensure_ascii=False) + "\n" for r in rows)


def bosluklari_oku(out=OUT):
    path = os.path.join(out, "gaps.jsonl")
    if not os.path.exists(path):
        return []
    with open(path) as f:
        return [(g["from"], g["to"]) for g in map(json.loads, filter(None, map(str.strip, f)))]


def snap_kayitlari(dosyalar, bitis_ts=None):
    """Kaydedilmiş görüntüler [(ts, snaps)] (dosya adı = zaman sırası)."""
    for yol in sorted(dosyalar, key=os.path.basename):
        try:
            with gzip.open(yol, "rt") as f:
                for satir in f:
                    try:
                        d = json.loads(satir)
                    except json.JSONDecodeError:
                        continue                              # yarım yazılmış son satır
                    if bitis_ts is None or d["ts"] < bitis_ts:
                        yield d["ts"], d["d"]
        except (EOFError, gzip.BadGzipFile, zlib.error):
            continue                                          # yazarken kapanmış dosya: okunabilen kısmı kullan


def kur(out=OUT, tohum=None):
    """Laboratuvarı durum dosyalarından kurar; (lab, tickers) döner."""
    lab = Laboratuvar(int(time.time()) if tohum is None else tohum)
    st = _oku_json(os.path.join(out, "state.json")) or {}
    agir = _oku_json(os.path.join(out, "state_ek.json"))
    lab.yukle(st, agir)
    lab.bosluklar = bosluklari_oku(out)
    for v in filter(None, os.environ.get("ATLAS_EMEKLI", "").split(",")):      # KARARLAR 2026-12-29: yeni işlem açmaz
        lab.devre_disi.setdefault(v, {"ts": int(time.time() * 1000), "neden": "emekli"})
    if not (agir and agir.get("sadik_depo")) and lab.sadik:
        # İlk başlatma: Sadık ATLAS barlarını lab'ın kendi canlı kayıtlarıyla ısıt (yalnız bar; karar yok).
        n = lab.isit_sadik(snap_kayitlari(glob.glob(os.path.join(out, "snap_*.jsonl.gz")), int(time.time() * 1000)))
        append("errors.jsonl", [{"ts": int(time.time() * 1000), "bilgi": f"sadik_isinma {n} goruntu"}], out)
    return lab, st.get("tickers")


def kaydet(lab, tickers, out=OUT, agir=False, aile=None):
    st = lab.durum()
    if aile is not None:
        st["basit"] = aile.durum()
    st["ts"] = lab.last_ts
    st["tickers"] = tickers
    _yaz_json(os.path.join(out, "state.json"), st)
    if agir:
        _yaz_json(os.path.join(out, "state_ek.json"), lab.agir_durum())


def basit_kur(tickers, out=OUT):
    aile = BasitAile(tickers, tohum=BASIT_TOHUM)
    d = (_oku_json(os.path.join(out, "state.json")) or {}).get("basit")
    if d:
        aile.yukle(d)
    return aile


def basit_isle(aile, ts, snaps, out=OUT):
    """Basit aile (günlük karar) ayrı defterlerde; hatası ana lab'ı etkilemez."""
    try:
        o = aile.gozle(ts, snaps)
        append("basit_trades.jsonl", o["islemler"], out)
        append("basit_kt5.jsonl", o["kt5"], out)
        if o["gunluk"]:
            append("basit_gunluk.jsonl", [o["gunluk"]], out)
        if o["kesinti"]:
            append("basit_kesinti.jsonl", [o["kesinti"]], out)
    except Exception as e:  # noqa: BLE001
        append("errors.jsonl", [{"ts": ts, "err": f"basit: {type(e).__name__}: {e}"[:300]}], out)


def paralel_isle(kay, ts, tickers, out=OUT):
    """P1 paralel ölçüm kaydı: 4 saatte bir ayrı istek. Hatası ana lab'ı etkilemez."""
    def cek():
        data = tv.post(tv.SCAN_CRYPTO, {"symbols": {"tickers": tickers}, "columns": paralel.ALANLAR})["data"]
        return {r["s"]: dict(zip(paralel.ALANLAR, r["d"], strict=True)) for r in data}
    try:
        satir = kay.gozle(ts, cek)
        append("kesit.jsonl", [satir] if satir else [], out)
    except Exception as e:  # noqa: BLE001
        append("errors.jsonl", [{"ts": ts, "err": f"paralel: {type(e).__name__}: {e}"[:300]}], out)


def yukselen_isle(olcer, ts, out=OUT):
    """Y1: tüm Binance USDT pariteleri, saatte iki ayrı istek. Hatası ana lab'ı etkilemez."""
    def cek():
        data = tv.post(tv.SCAN_CRYPTO, yukselen.SORGU)["data"]
        return {r["s"]: dict(zip(yukselen.ALANLAR, r["d"], strict=True)) for r in data}
    try:
        once = olcer.son
        append("yukselen.jsonl", olcer.gozle(ts, cek), out)
        if olcer.son != once:
            yol = os.path.join(out, "yukselen_durum.json")
            with open(yol + ".tmp", "w") as f:
                json.dump(olcer.durum(), f)
            os.replace(yol + ".tmp", yol)
    except Exception as e:  # noqa: BLE001
        append("errors.jsonl", [{"ts": ts, "err": f"yukselen: {type(e).__name__}: {e}"[:300]}], out)


def tarama_isle(olcer, ts, out=OUT, snaps=None):
    """Y2: ATLAS tarama modları + TradingView sayfası, Binance gerçek zamanlı fiyatla. Erişim reddinde (403/418/451) kapanır."""
    try:
        once, son = olcer.son, {}

        def cek():
            son["v"] = tarama.cek(karar := olcer.karar_asamasi())
            son["karar"] = karar
            return son["v"]
        append("tarama.jsonl", olcer.gozle(ts, cek), out)
        if snaps and son and not son["karar"] and (k := tarama.fiyat_farki(snaps, son["v"])):
            append("fiyat_kontrol.jsonl", [{"ts": ts, **k}], out)
        if olcer.son != once:
            yol = os.path.join(out, "tarama_durum.json")
            with open(yol + ".tmp", "w") as f:
                json.dump(olcer.durum(), f)
            os.replace(yol + ".tmp", yol)
    except Exception as e:  # noqa: BLE001
        if getattr(e, "code", None) in (403, 418, 451):
            olcer.kapali = True                                # reddi zorlama (KARARLAR 2026-12-29)
        append("errors.jsonl", [{"ts": ts, "err": f"tarama: {type(e).__name__}: {e}"[:300]}], out)


def isle(lab, ts, t0, snaps, out=OUT):
    """Bir görüntüyü işler ve çıktıları dosyalara yazar."""
    r = lab.adim_isle(ts, snaps, time.gmtime(t0).tm_hour)
    if r["bosluk"]:
        append("gaps.jsonl", [r["bosluk"]], out)
    append("trades.jsonl", r["kapanan"], out)
    append("signals.jsonl", r["sinyaller"], out)
    append("errors.jsonl", r["hatalar"], out)
    for ad, rows in r["ek"].items():
        append(ad, rows, out)
    if r["mum1m"]:
        yaz_saatlik(out, r["mum1m"])
    return r


def heartbeat(lab, ts, t0, nsym, ag_ms, out=OUT):
    hb = {"ts": ts, "time_utc": time.strftime("%Y-%m-%d %H:%M:%S", time.gmtime(t0)), "symbols": nsym,
          "open": {n: list(b.positions) for n, b in lab.books.items() if b.positions},
          "dongu": lab.sure_ozeti(), "ag_ms": round(ag_ms, 1), "varyant": len(lab.books),
          "disk_bos_gb": round(shutil.disk_usage(out).free / 1e9, 2),
          "devre_disi": lab.devre_disi, "bilesen_hata": sorted(lab.bilesen_hata),
          "x1": {"ogrenilen": lab.mf.model.n_ogrenilen, "sayac": lab.mf.sayac}, "x6": lab.aci.kapsama()}
    _yaz_json(os.path.join(out, "heartbeat.json"), hb, indent=1)


def main(every=10.0, hours=0.0):
    os.makedirs(OUT, exist_ok=True)
    lab, tickers = kur()
    if not tickers:
        tickers, _ = tv.universe()
    tickers = [t for t in tickers if t not in EXCLUDE]
    aile = basit_kur(tickers)
    onceki = paralel.oku(os.path.join(OUT, "kesit.jsonl"))
    kay = paralel.Kaydedici(onceki[-1]["dilim"] if onceki else None)
    olcer = yukselen.Olcer(yukselen.durum_oku(os.path.join(OUT, "yukselen_durum.json")))
    tarayici = (tarama.Tarayici(yukselen.durum_oku(os.path.join(OUT, "tarama_durum.json")))
                if os.environ.get("ATLAS_BINANCE") == "1" else None)          # yalnız sunucu (kural 3)
    end = time.time() + hours * 3600 if hours else float("inf")
    last_save = last_agir = time.time()
    while time.time() < end:
        t0 = time.time()
        try:
            data = tv.post(tv.SCAN_CRYPTO, {"symbols": {"tickers": tickers}, "columns": FIELDS})["data"]
        except Exception as e:  # noqa: BLE001 - ağ hataları çeşitli; kaydedilir, döngü sürer
            append("errors.jsonl", [{"ts": int(t0 * 1000), "err": f"{type(e).__name__}: {e}"[:300]}])
            time.sleep(every)
            continue
        ag_ms = (time.time() - t0) * 1000
        ts = int(t0 * 1000)
        snaps = {r["s"]: dict(zip(FIELDS, r["d"], strict=True)) for r in data if len(r["d"]) == len(FIELDS)}
        try:
            isle(lab, ts, t0, snaps)
            basit_isle(aile, ts, snaps)
            paralel_isle(kay, ts, tickers)
            yukselen_isle(olcer, ts)
            if tarayici:
                tarama_isle(tarayici, ts, snaps=snaps)
            with gzip.open(os.path.join(OUT, time.strftime("snap_%Y%m%d_%H.jsonl.gz", time.gmtime(t0))), "at") as f:
                f.write(json.dumps({"ts": ts, "d": snaps}) + "\n")
            if t0 - last_save > 30:
                agir = t0 - last_agir > AGIR_KAYIT_S
                kaydet(lab, tickers, agir=agir, aile=aile)
                heartbeat(lab, ts, t0, len(snaps), ag_ms)
                last_save = t0
                if agir:
                    last_agir = t0
        except Exception as e:  # noqa: BLE001 - tur düzeyinde son savunma; lab düşmez
            append("errors.jsonl", [{"ts": ts, "err": f"tur: {type(e).__name__}: {e}"[:300]}])
        time.sleep(max(0.5, every - (time.time() - t0)))
    kaydet(lab, tickers, agir=True, aile=aile)


if __name__ == "__main__":
    a = sys.argv[1:]
    main(float(a[0]) if a else 10.0, float(a[1]) if len(a) > 1 else 0.0)
