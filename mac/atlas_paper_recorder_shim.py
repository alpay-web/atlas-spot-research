"""Mac entry point kept under the old name, because the user's running loop (run.sh) restarts
`python -m atlas_paper.recorder .` every 10 s after it exits.

It now runs the live lab (lab.run: TradingView top-100 Binance spot, paper broker, registered variants).
Remote control without a terminal (files are written by Claude through the connected folder):
  control/STOP     present -> idle (no trading), checked every 10 s
  control/RESTART  its modification time changes -> exit, so the loop restarts with the newest code
No API key, no orders: only scanner.tradingview.com is read.
"""
import os
import sys
import threading
import time

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
CTRL = os.path.join(ROOT, "control")
sys.path.insert(0, ROOT)


def _mtime(p):
    try:
        return os.path.getmtime(p)
    except OSError:
        return None


def _watch(start_restart_mtime):
    while True:
        time.sleep(5)
        if _mtime(os.path.join(CTRL, "RESTART")) != start_restart_mtime or os.path.exists(os.path.join(CTRL, "STOP")):
            print(time.strftime("%F %T"), "control: restart/stop requested, exiting", flush=True)
            os._exit(0)


def main():
    os.makedirs(CTRL, exist_ok=True)
    while os.path.exists(os.path.join(CTRL, "STOP")):
        time.sleep(10)
    threading.Thread(target=_watch, args=(_mtime(os.path.join(CTRL, "RESTART")),), daemon=True).start()
    os.chdir(ROOT)
    from lab import run
    print(time.strftime("%F %T"), "lab starting", flush=True)
    run.main(10)


if __name__ == "__main__":
    main()
