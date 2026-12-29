#!/bin/bash
# 10 dakikada bir: origin/uretim ilerlediyse kodu günceller, lab'ı yeniden başlatır, sağlığını heartbeat'ten ölçer.
# Sağlıksızsa eski sürüme döner ve bozuk sürümü bir daha denemez.
set -uo pipefail
DIR=/opt/atlas
VERI=/var/lib/atlas/canli
LOG=$VERI/guncelle.log
KARA=/var/lib/atlas/bozuk_surum
g() { sudo -u atlas git -C "$DIR" "$@"; }
yaz() { echo "$(date -u '+%F %T') $*" >> "$LOG"; }
saglikli() {                                   # en çok 5 dk: yeniden başlatmadan SONRA yazılmış heartbeat
  local bas; bas=$(date +%s); systemctl restart atlas-lab.service
  for _ in $(seq 1 30); do
    sleep 10
    [ "$(stat -c %Y "$VERI/heartbeat.json" 2>/dev/null || echo 0)" -gt "$bas" ] && return 0
  done
  return 1
}
g fetch -q origin uretim 2>>"$LOG" || { yaz "fetch başarısız"; exit 0; }
YEREL=$(g rev-parse HEAD); UZAK=$(g rev-parse FETCH_HEAD)
[ "$YEREL" = "$UZAK" ] && exit 0
[ "$(cat "$KARA" 2>/dev/null)" = "$UZAK" ] && exit 0
g reset -q --hard "$UZAK" || { yaz "reset başarısız $UZAK"; exit 1; }
bash "$DIR/sunucu/birimler.sh" >> "$LOG" 2>&1
if saglikli; then
  yaz "güncellendi $YEREL -> $UZAK"
else
  yaz "SAĞLIKSIZ $UZAK, geri dönülüyor $YEREL"; echo "$UZAK" > "$KARA"
  g reset -q --hard "$YEREL"; systemctl restart atlas-lab.service
fi
bash "$DIR/sunucu/binance_yoklama.sh" || true
