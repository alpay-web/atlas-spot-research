#!/bin/bash
# Kısa teşhisi seri konsola yazar (Oracle konsolu > OS Management > Console history). Sır yazmaz.
VERI=/var/lib/atlas/canli
{
  echo "ATLAS_TESHIS $(date -u '+%FT%TZ') surum=$(sudo -u atlas git -C /opt/atlas rev-parse --short HEAD)"
  for u in lab esitle guncelle ms; do
    echo "BIRIM $u: $(systemctl show atlas-$u.service -p ActiveState -p Result -p ExecMainStatus -p NRestarts | tr '\n' ' ')"
  done
  free -m | sed -n 2,3p
  echo "HB $(stat -c %y $VERI/heartbeat.json 2>&1) $(ls $VERI 2>/dev/null | wc -l) dosya"
  for u in esitle lab ms; do journalctl -u atlas-$u.service -n 12 --no-pager -o cat 2>&1 | cut -c1-220 | sed "s/^/LOG $u: /"; done
  tail -n 4 $VERI/errors.jsonl 2>/dev/null | cut -c1-220 | sed 's/^/ERR /'
  tail -n 5 $VERI/guncelle.log 2>/dev/null | sed 's/^/GUN /'
  ls -la /home/atlas/.ssh | cut -c1-60
  cat $VERI/probe_binance.json; tail -n 1 $VERI/ms_deney.jsonl 2>/dev/null | cut -c1-600
  echo "ATLAS_TESHIS_SON"
} > /dev/ttyS0 2>&1
