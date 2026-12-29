# atlas-spot-research — çalışma kuralları

Bu repo, Binance spot top-100 USDT paritelerinde canlı veriyle kağıt üzerinde işlem (paper trading) araştırmasıdır.
Sahibi: alpay-web. Dil: Türkçe.

## Değişmez kurallar
1. **Gerçek emir yok.** Hiçbir kod borsaya emir göndermez, API anahtarı kullanmaz, kimlik doğrulamalı uç noktaya gitmez.
2. **Strateji mantığında geriye dönük test (backtest) yok.** Stratejiler yalnızca canlı akıştan, ileriye doğru karar verir.
   Geçmiş veri yalnızca bir kerelik keşif analizi için kullanılabilir; hiçbir parametre geçmiş veriye göre ayarlanmaz.
3. **Bölge kısıtlaması aşılmaz.** Bulut ortamından api.binance.com 451 döndürür; vekil sunucu, ayna veya başka yollarla aşılmaz.
   Canlı veri kaynağı: TradingView tarayıcısı (scanner.tradingview.com, Binance spot pariteleri, "streaming").
   Sahip kararı 2026-12-29 (lab/KARARLAR.md): Oracle sunucusu (İsveç) Binance açık piyasa verisini anahtarsız okuyabilir; vekil/VPN/ayna yine yasak.
4. **Her deneme kayda geçer.** `lab/DENEMELER.md` içine her yeni varyant, eklendiği tarih ve gerekçesiyle yazılır;
   sonuçlar deneme sayısına göre düzeltilir (Deflated Sharpe). Bir varyant eklendikten sonra parametresi değiştirilmez;
   değişiklik = yeni varyant.
5. Raporlar kullanıcıya USDT ve yüzde (%) ile verilir; baz puan (bp) yalnızca kod içinde kalır.
6. Sırlar (API anahtarı, token) repoya asla girmez.

## Yapı
- `lab/` canlı laboratuvar: TradingView akışı, kağıt broker, stratejiler, çıkış yığınları.
- `data/canli/` canlı kayıtlar (saatlik, gzip).
- `docs/raporlar/` araştırma raporları; `docs/notlar/` ham araştırma notları; `docs/atlas-inceleme/` sahibin ATLAS v95.4 kodunun satır satır incelemesi.
- `paper_engine/` Binance doğrudan veriyle çalışan ilk kağıt işlem motoru (Binance erişimi olan bir makinede çalışır; ATLAS'ın orijinal fonksiyonlarını aynen çalıştırır).

## Devam ederken
`lab/GUNLUK.md` en son durumu, açık işleri ve sonraki adımları içerir. Önce onu oku.
