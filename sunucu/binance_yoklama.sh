#!/bin/bash
# Binance açık piyasa verisine erişim yoklaması (anahtarsız, yalnız okuma; sahip kararı 2026-12-29).
# Erişim reddedilirse zorlanmaz; yalnız sonuç kaydedilir.
OUT=/opt/atlas/data/canli/probe_binance.json
r() { curl -s -o /dev/null -w '{"url":"%{url_effective}","kod":%{http_code},"baglanti_ms":%{time_connect},"ilk_bayt_ms":%{time_starttransfer}}' --max-time 10 "$1"; }
{
  echo '{"zaman":"'"$(date -u '+%FT%TZ')"'","sonuclar":['
  r https://api.binance.com/api/v3/ping; echo ','
  r "https://api.binance.com/api/v3/ticker/bookTicker?symbol=BTCUSDT"; echo ','
  r https://stream.binance.com:9443/stream || echo '{"url":"stream","kod":0}'
  echo ']}'
} > "$OUT.tmp" && mv "$OUT.tmp" "$OUT"
chown atlas:atlas "$OUT" 2>/dev/null || true
