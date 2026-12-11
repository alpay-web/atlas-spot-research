#!/bin/bash
# ATLAS paper recorder: live Binance public data, latency + execution probes. No API keys, no orders.
cd "$(dirname "$0")" || exit 1
if [ ! -d .venv ]; then
  python3 -m venv .venv || { echo "python3 bulunamadı"; exit 1; }
fi
.venv/bin/python -m pip install -q --upgrade pip websocket-client certifi
export SSL_CERT_FILE="$(.venv/bin/python -m certifi)"
if pgrep -f "atlas_paper.recorder" >/dev/null; then echo "Zaten çalışıyor."; exit 0; fi
nohup caffeinate -ims bash -c '
  while true; do
    .venv/bin/python -m atlas_paper.recorder . >> run.log 2>&1
    echo "$(date "+%F %T") recorder çıktı (kod $?), 10 sn sonra yeniden başlıyor" >> run.log
    sleep 10
  done' >/dev/null 2>&1 &
sleep 8
tail -5 run.log
echo "Başladı. Durum: $(pwd)/status.json  |  Durdurmak için: ./stop.sh"
