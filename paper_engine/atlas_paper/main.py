"""Entry point: python -m atlas_paper.main <out_dir>"""
import asyncio
import copy
import json
import logging
import logging.handlers
import os
import sys
import threading
import time

from .engine import Engine, VariantState
from .marketdata import MarketData, now_ms
from .original_bridge import OriginalAtlas
from .universe import build_universe

HERE = os.path.dirname(os.path.abspath(__file__))


def setup_log(out_dir):
    lg = logging.getLogger("atlas_paper")
    lg.setLevel(logging.INFO)
    h = logging.handlers.RotatingFileHandler(os.path.join(out_dir, "engine.log"), maxBytes=20_000_000, backupCount=5)
    h.setFormatter(logging.Formatter("%(asctime)s %(message)s"))
    lg.addHandler(h)
    lg.addHandler(logging.StreamHandler(sys.stdout))
    return lg.info


def main(out_dir):
    os.makedirs(out_dir, exist_ok=True)
    log = setup_log(out_dir)
    root = os.path.dirname(HERE)
    atlas_path = os.path.join(root, "ATLAS_v95.4.py")
    base_settings = json.load(open(os.path.join(root, "effective_settings.json"), encoding="utf-8"))

    symbols, filters, skipped, source = build_universe(100)
    json.dump({"source": source, "symbols": symbols, "skipped": skipped},
              open(os.path.join(out_dir, "universe.json"), "w"), indent=1)
    log(f"evren ({source}): {len(symbols)} sembol izlenecek, {len(skipped)} atlandı")

    _mark(out_dir, f"mum_verisi_yukleniyor_{len(symbols)}_sembol")
    md = MarketData(symbols)
    md.bootstrap(log)

    variants = []
    for name, overrides in (("orijinal", {}), ("kapanmis_mum", {"bar_sync_mode": True})):
        s = copy.deepcopy(base_settings)
        s.update(overrides)
        v = VariantState(name=name, settings=s)
        variants.append(v)
    engine = Engine(md, filters, variants, out_dir, log=log)
    for v in variants:
        def lookup(sym, v=v):
            p = v.positions.get(sym)
            if not p:
                return None
            return {"symbol": sym, "side": "LONG", "status": "OPEN", "entry_price": float(p.entry_price),
                    "qty": float(p.qty), "tp": p.high_water, "timestamp": p.opened_ms / 1000}
        os.makedirs(os.path.join(out_dir, "original_state", v.name), exist_ok=True)
        cwd = os.getcwd()
        os.chdir(os.path.join(out_dir, "original_state", v.name))   # the original writes its own db/log files here
        v.bridge = OriginalAtlas(atlas_path, v.settings, md.kline_frame, lookup)
        os.chdir(cwd)

    stop = asyncio.Event()
    loop = asyncio.new_event_loop()
    threading.Thread(target=lambda: loop.run_until_complete(md.run(stop)), daemon=True, name="ws").start()

    def every(sec, fn, name):
        def run():
            while not engine.stop.is_set():
                t = time.time()
                try:
                    fn()
                except Exception as e:
                    log(f"{name} hatası: {type(e).__name__}: {e}")
                engine.stop.wait(max(0.0, sec - (time.time() - t)))
        threading.Thread(target=run, daemon=True, name=name).start()

    every(0.02, engine.process_queue, "fills")
    every(10, engine.heartbeat, "heartbeat")
    every(60, md.measure_latency, "latency")
    log("canlı veri bekleniyor...")
    time.sleep(15)
    refresh = int(base_settings.get("refresh_interval_sec", 60))
    every(refresh, engine.evaluate_all, "evaluate")
    log(f"çalışıyor: {len(variants)} varyant, her {refresh} sn'de bir değerlendirme")
    _mark(out_dir, f"CALISIYOR_{len(symbols)}_sembol")
    while True:
        time.sleep(3600)


def _mark(out_dir, name):
    """Status visible from a directory listing alone: one STATUS_* file, replaced on change."""
    import glob
    for f in glob.glob(os.path.join(out_dir, "STATUS_*")):
        os.remove(f)
    open(os.path.join(out_dir, "STATUS_" + "".join(c if c.isalnum() or c in "-_." else "_" for c in name)[:120]), "w").close()


if __name__ == "__main__":
    out = sys.argv[1] if len(sys.argv) > 1 else "./run"
    os.makedirs(out, exist_ok=True)
    try:
        _mark(out, "baslatiliyor")
        main(out)
    except BaseException as e:
        import traceback
        with open(os.path.join(out, "crash.log"), "a") as f:
            f.write(time.strftime("%Y-%m-%d %H:%M:%S ") + traceback.format_exc() + "\n")
        _mark(out, f"HATA_{type(e).__name__}_{str(e)[:80]}")
        raise
