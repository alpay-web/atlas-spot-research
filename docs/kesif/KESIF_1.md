# Keşif 1 — bir kerelik, betimleyici (2026-12-11)

Veri: 98 parite, 1 dk kapanışlar, Eylül-Kasım 2026 (data.binance.vision). Hiçbir strateji parametresi buradan türetilmedi (kural 2).
Dönem düşüş eğilimliydi; sonuçlar bu dönemin tarifidir, genelleme değil.

| Pencere | Medyan hareket (mutlak) | Hareketi > %0,30 olan pencere | Yükselen pencere |
|---|---|---|---|
| 5 dk | %0,145 | %20,6 | %45,6 |
| 15 dk | %0,245 | %41,6 | %47,1 |
| 1 saat | %0,477 | %66,7 | %47,3 |
| 4 saat | %0,950 | %82,5 | %47,0 |
| 1 gün | %2,387 | %93,3 | %47,8 |

Okuma:
- Gidiş-dönüş maliyeti yaklaşık %0,20 (komisyon) + spread. 5 dakikalık tipik hareket (%0,145) maliyetin altında: çok kısa vadeli işlem yapısal olarak dezavantajlı.
- Saatlik değişkenlik gün boyu neredeyse düz (günlük ortalamanın 0,96-1,04 katı). F1'deki "Asya gecesi" vetosunun (UTC 00-06) gerekçesi değişkenlik değil, yalnızca likidite/spread iddiası. Bunu canlı spread kayıtlarıyla sınayacağız; V04 ile V03 farkı bunu zaten ölçüyor. Parametre değiştirilmedi.
- Bu dönemde pencerelerin ~%47'si yükseldi: uzun alım yönlü stratejiler dönem başında rüzgarı karşıdan alıyor.
