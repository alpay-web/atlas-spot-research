#!/bin/bash
# Binance açık piyasa verisine erişim yoklaması (anahtarsız, yalnız okuma; sahip kararı 2026-12-29).
# Erişim reddedilirse zorlanmaz; yalnız sonuç kaydedilir.
# Birimleri güncel tut (idempotent); eski guncelle.sh yalnız bu betiği çağırdığı için geçiş de buradan olur.
if [ "$(id -u)" = 0 ]; then bash /opt/atlas/sunucu/birimler.sh; fi
OUT=/var/lib/atlas/canli/probe_binance.json
r() { curl -s -o /dev/null -w '{"url":"%{url_effective}","kod":"%{http_code}","baglanti_ms":%{time_connect},"ilk_bayt_ms":%{time_starttransfer}}' --max-time 10 "$1"; }
{
  echo '{"zaman":"'"$(date -u '+%FT%TZ')"'","sonuclar":['
  r https://api.binance.com/api/v3/ping; echo ','
  r "https://api.binance.com/api/v3/ticker/bookTicker?symbol=BTCUSDT"; echo ','
  r https://stream.binance.com:9443/stream || echo '{"url":"stream","kod":"0"}'
  echo ']}'
} > "$OUT.tmp" && mv "$OUT.tmp" "$OUT"
chown atlas:atlas "$OUT" 2>/dev/null || true
# Eşitlemeyi hemen dene ve teşhisi konsola yaz
if [ "$(id -u)" = 0 ]; then
  sleep 45
  systemctl start atlas-esitle.service
  bash /opt/atlas/sunucu/teshis.sh || true
fi
