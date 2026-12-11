# ATLAS spot araştırması (canlı laboratuvar)

Binance spot, TradingView top-100 coin, 50 USDT'lik sanal işlemler. Amaç: maliyetler (komisyon + spread + gecikme) düşüldükten
sonra canlıda gerçekten kâr eden bir sistem bulmak — geriye dönük test olmadan, yalnızca canlı veriyle ileriye doğru.

**Gerçek emir gönderilmez. API anahtarı kullanılmaz.**

## İçerik
| Klasör | Ne var |
|---|---|
| `docs/raporlar/` | "Spot kripto analiz yöntemleri" ve "Hızlı çıkış ve yeni yöntemler" araştırma raporları |
| `docs/notlar/` | Raporların dayandığı ham notlar ve kaynaklar |
| `docs/atlas-inceleme/` | ATLAS v95.4'ün 16.646 satırının 7 parçada satır satır incelemesi + statik analiz (ruff, bandit, vulture, radon) |
| `lab/` | Canlı laboratuvar (TradingView akışı, kağıt broker, stratejiler) |
| `data/canli/` | Canlı kayıtlar |
| `paper_engine/` | Binance emir defteriyle gerçekçi dolum yapan kağıt işlem motoru (ATLAS'ın kendi fonksiyonlarını çalıştırır) |

Kurallar için `CLAUDE.md`, son durum için `lab/GUNLUK.md`.
