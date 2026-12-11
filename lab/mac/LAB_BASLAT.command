#!/bin/bash
# ATLAS canlı laboratuvarı (Mac). Gerçek emir yok; yalnızca scanner.tradingview.com okunur.
# Durdurmak için: aynı klasörde run/STOP dosyası oluştur (LAB_DURDUR.command).
cd "$(dirname "$0")/../.."
mkdir -p run data/canli
rm -f run/STOP
PY=$(command -v python3)
if [ -z "$PY" ]; then
  [ -x "$HOME/.local/bin/uv" ] || curl -LsSf https://astral.sh/uv/install.sh | sh
  "$HOME/.local/bin/uv" python install 3.13 && PY=$("$HOME/.local/bin/uv" python find 3.13)
fi
echo "python: $PY" > run/STATUS
"$PY" -m pytest -q lab >/dev/null 2>&1 || true
while [ ! -f run/STOP ]; do
  date -u +"%F %T başladı" >> run/restarts.log
  caffeinate -i "$PY" -m lab.run 10 >> data/canli/run.log 2>&1
  sleep 15
done
