# Günlük

## 2026-12-11
- Repo kuruldu. İki araştırma raporu, notlar, ATLAS incelemesi eklendi.
- Bulut ortamı: api.binance.com 451 (bölge kısıtlaması), stream.binance.com bağlantı reddi. data.binance.vision ve TradingView tarayıcısı erişilebilir.
- TradingView, Binance spot paritelerinde her zaman diliminin anlık mumunu (open/high/low/close|1,5,15,60,240), göstergeleri (EMA, BB, RSI, ADX, MACD, VWAP) ve bid/ask'ı "streaming" modunda veriyor.
- Sahibin kararı: strateji mantığında backtest yok; yalnızca canlı, ileriye dönük test. Geçmiş veri yalnızca bir kerelik keşif.
- Sıradaki: canlı laboratuvar (lab/) — TradingView akışı + kağıt broker + önceden kayıtlı varyantlar.

## 2026-12-11 08:30 (İstanbul)
- Canlı laboratuvar yazıldı: lab/broker.py (kağıt broker, bir sonraki görüntüde dolum), lab/strategies.py (G0-G2, R0, E0-E5, F1), lab/run.py.
- 12 varyant kayda geçti (lab/DENEMELER.md), canlı çalıştırma başladı (10 sn aralık). Çıktılar data/canli/.
- Testler: 17 (birim + Hypothesis), ruff/bandit temiz, sır taraması temiz.
- Repo kullanım haritası: lab/REPO_KULLANIMI.md.
- Açık iş: süreklilik. Bulut arka plan süreci tur bitince ölür; Mac çevrimdışı.

## 2026-12-11 06:06 UTC nöbet
- Lab çalışıyor (93 parite). Kapanan işlem: 1. Açık işlemler yalnız V07/V09 (G1 ve rastgele); ATLAS kapıları (G0) ve G2 sabah saatlerinde hiç tetiklenmedi.
- Kullanıcı: Mac bu akşamdan itibaren açık kalacak → lab/mac/LAB_BASLAT.command ile 7/24 oraya taşınacak.
