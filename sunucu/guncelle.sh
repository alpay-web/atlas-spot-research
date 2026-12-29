#!/bin/bash
# 10 dakikada bir: origin/uretim ilerlediyse kodu günceller ve lab'ı yeniden başlatır.
# Ana sohbet dağıtımı yalnız "uretim" dalını ileri alarak yapar (main'deki her commit canlıya gitmez).
set -uo pipefail
DIR=/opt/atlas
LOG=$DIR/data/canli/guncelle.log
cd "$DIR" || exit 1
sudo -u atlas git fetch -q origin uretim 2>>"$LOG" || exit 0
YEREL=$(sudo -u atlas git rev-parse HEAD)
UZAK=$(sudo -u atlas git rev-parse origin/uretim)
[ "$YEREL" = "$UZAK" ] && exit 0
ESKI=$YEREL
sudo -u atlas git checkout -q -B uretim origin/uretim
echo "$(date -u '+%F %T') güncellendi $ESKI -> $UZAK" >> "$LOG"
# Yeni betikleri ve birimleri yeniden kur (idempotent)
systemctl restart atlas-lab.service
sleep 60
if ! systemctl is-active -q atlas-lab.service; then
  echo "$(date -u '+%F %T') lab başlamadı, geri dönülüyor $ESKI" >> "$LOG"
  sudo -u atlas git checkout -q "$ESKI"
  systemctl restart atlas-lab.service
fi
[ -f "$DIR/sunucu/binance_yoklama.sh" ] && bash "$DIR/sunucu/binance_yoklama.sh" || true
