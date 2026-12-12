# Deneme kaydı

Kural: bir varyant buraya yazıldıktan sonra parametresi değişmez; değişiklik = yeni varyant.
Sonuçlar toplam deneme sayısına göre düzeltilir (Deflated Sharpe). **Toplam deneme: 24** (R0 kontrolleri dahil).

Ortak koşullar (hepsi için): 50 USDT/işlem, en fazla 3 açık pozisyon, aynı paritede çıkıştan sonra 15 dk bekleme,
emir bir sonraki TradingView görüntüsünün ask/bid fiyatından dolar (~10 sn gecikme), komisyon her yönde %0,1.
Evren: TradingView piyasa değeri top-100 içinde Binance spot USDT paritesi olanlar; sarılmış/sabit/tokenize hisse
varlıkları hariç (WBETH, WBTC, RWUSD, BNSOL, NVDAB, SPCXB, U). Canlı başlangıç: 2026-12-11.

| Varyant | Giriş | Çıkış | Veto F1 | Gerekçe |
|---|---|---|---|---|
| V01 | G0 ATLAS kapıları (TV yaklaşığı) | E0 %1 iz süren | yok | ATLAS'ın bugünkü mantığının referansı |
| V02 | G0 | E2 hızlı (-%2,5 felaket, 30 dk'da +20 bp yoksa çık, 24 s) | yok | "Hızlı karar, kaybı küçült" isteği; sadece çıkış farkı |
| V03 | G0 | E4 sıkılaşan iz + başabaş | yok | E2 + kârı koruma |
| V04 | G0 | E4 | var | Vetoların katkısını V03'e göre ölçmek |
| V05 | G1 erken momentum | E4 | var | ATLAS kapıları geç kalıyor mu? (RSI 75-85 aşırı ısınmış bölge) |
| V06 | G2 BB kırılımı + ADX | E4 | var | Kırılım tipi giriş |
| V07 | G1 | E0 | yok | Erken giriş + ATLAS çıkışı |
| V08 | R0 rastgele | E4 | var | Kontrol: çıkış+veto tek başına ne yapıyor |
| V09 | R0 rastgele | E0 | yok | Kontrol: maliyet tabanı (sıfır sinyal) |
| V10 | G0 | E5 (E4 + BTC şoku çıkışı) | var | BTC küçük altcoinlere ~1 dk önde gidiyor bulgusu |
| V11 | G1 | E5 | var | 〃 |
| V12 | G2 | E5 | var | 〃 |

Veto F1: spread > 5 bp, BTC 5 dk değişim < -%0,3, UTC 00-06 (Asya gecesi, likidite ~%30 düşük).

Değerlendirme (önceden ilan edildi, sonradan değişmez): bir varyant "umut verici" sayılmak için
(1) en az 30 kapanmış işlem, (2) maliyet sonrası ortalama > 0 bp ve rastgele kontrolden (V08/V09) iyi,
(3) 12 denemeye göre düzeltilmiş Sharpe olasılığı > 0,95. Bunlar sağlanmadan gerçek parayla ilgili hiçbir karar yok.

## 2026-12-11 06:55 UTC — B2 dolum modeli seti (V13-V18)

Gerekçe: TradingView bid/ask 10 sn'lik görüntülerin yalnızca %7,1'inde değişiyor (ortalama ~2 dk bayat).
B1 ("bir sonraki görüntü") bu yüzden bayat fiyattan dolum yapabiliyor. B2: karar anındaki kotasyon yenilenmeden
dolum yok (en fazla 180 sn beklenir); alışta max(ask, son fiyat), satışta min(bid, son fiyat) — her zaman temkinli taraf.
V01-V12 değişmeden sürüyor; B1 ile B2 arasındaki fark, dolum modelinin sonuca etkisini ölçer.

| Varyant | Kural kopyası | Dolum |
|---|---|---|
| V13 | V01 (G0, E0, veto yok) | B2 |
| V14 | V04 (G0, E4, veto) | B2 |
| V15 | V05 (G1, E4, veto) | B2 |
| V16 | V11 (G1, E5, veto) | B2 |
| V17 | V09 (R0, E0, veto yok) | B2 |
| V18 | V08 (R0, E4, veto) | B2 |

## 2026-12-11 07:40 UTC — zirve kovalamayan girişler (V19-V22, B2 dolum)

Gerekçe: İlk 33 canlı işlemin hepsi zararda; G0/G1 momentum girişleri yerel zirvelerde doluyor (XLM'de üç kez).
Literatürde kısa vadede kripto için hem momentum devamı hem de kısa vadeli geri dönüş (reversal) bulguları var;
bu set, momentumu kovalamak yerine geri çekilmede ve aşırı satımda girişi ileriye doğru test eder.
Parametreler yuvarlak/standart değerler; bugünkü veriye göre ayarlanmadı.

| Varyant | Giriş | Çıkış | Veto F1 |
|---|---|---|---|
| V19 | G3 geri çekilme: 1h EMA9>EMA21, fiyat 1h EMA21 üstü, 15m RSI 35-48, 5 dk değişim > 0 | E4 | var |
| V20 | G3 | E5 | var |
| V21 | G4 ortalamaya dönüş: fiyat 15m alt BB altında, 15m RSI < 30, 4h RSI ≥ 40 | E6: orta bantta kâr al, -%2,5 stop, 2 saat | var |
| V22 | G4 | E6 | yok |

## 2026-12-11 08:35 UTC — V23 (tasarım hatası düzeltmesi, yeni varyant)

V19/V20, G3 geri çekilme girişini E4/E5 ile eşliyordu. E4'ün "15m EMA9 < EMA21 ise çık" kuralı geri çekilmede
girişte zaten doğru olduğundan pozisyonlar ~2 dk içinde, sinyal değeri ölçülemeden kapanıyor (LTC: %-0,14).
V19/V20 kayıtlı oldukları için değişmeden sürüyor. V23 = G3 + E7 (E4'ün aynısı, 15m EMA çıkışı hariç), veto var, B2 dolum.
Bu bir parametre ayarı değil, mantıksal çelişkinin giderilmesi; yine de deneme sayısına eklendi.

## 2026-12-11 09:15 UTC — V24 (veri kalitesi: taze fiyatla çıkış)

KITE 09:01-09:03 UTC arasında %-2,6 düştü; TradingView bid'i bu sırada bayat kaldı. E5 kararını bid'e baktığı için
çöküşü görmedi, çıkış %-3,57'den oldu. V24 = G1 + E8 (E5'in aynısı, ama karar min(bid, son fiyat) ile), veto var, B2 dolum.
Not: G1 seçimi, en sık tetiklenen giriş olduğu için (yeterli örnek). Seçim etkisi olabilir; değerlendirmede V16 ile eş karşılaştırılacak.

## 2026-12-12 09:00 — Kabul ölçütü (sahip: "Seçtiğimiz yöntemin bir dayanağı olmalı ve birden fazla kez yüksek kâr getirmeli")

Bu tarihten itibaren hiçbir varyant/popülasyon üyesi aşağıdakilerin HEPSİ sağlanmadan "kazanan" sayılmaz ve gerçek parayla ilgili bir öneriye konu olmaz:
1. **Dayanak:** Kuralın, sonuçlardan önce yazılmış bir teorik ya da ampirik gerekçesi olmalı (literatür, piyasa mekanizması, ATLAS bilgi birikimi). Yalnızca "popülasyonda en iyi çıktı" dayanak değildir.
2. **Tekrar:** En az 3 ayrı, örtüşmeyen canlı dönemde (her biri ≥ 3 gün ve ≥ 30 kapanmış işlem) maliyet sonrası pozitif; dönemlerden en az biri adayın seçilmesinden SONRA (ileriye dönük doğrulama).
3. **İstatistik:** Toplam deneme sayısına göre düzeltilmiş Deflated Sharpe olasılığı > 0,95; aynı dönemde rastgele-giriş kontrol popülasyonunun en iyi %5'ini geçmeli.
4. **Rejim:** En az bir yükselen ve bir düşen/yatay piyasa döneminde zarar etmemeli (BTC yönüyle sınıflandırılır).
5. **Uygulanabilirlik:** Sonuç temkinli dolum (B2/B3) ile elde edilmeli; tek bir paritenin/tek bir olayın kârın yarısından fazlasını oluşturmaması.

## 2026-12-12 09:01 — Bilgi ve deney dengesi (sahip ilkesi)
"Tamamen bilgiye dayalı adım atma; deneysel çalış; bilgi yanlış olabilir; fikir için bilgi sahibi ol."
- Literatür ve ATLAS birikimi FİKİR kaynağıdır, karar değil. Kararı ileriye dönük canlı sonuç verir.
- Her deney turunda varyantların bir kısmı bilerek kanıtı zayıf/tartışmalı ya da literatürle ÇELİŞEN fikirlerden seçilir (ör. "stop zararlıdır" bulgusunun tersini, "gece vetosu"nun tersini sınamak).
- Kabul ölçütündeki "dayanak" şartı, mekanizma düzeyinde mantıklı bir gerekçe ile de sağlanır; hakemli kanıt şart değildir. Tekrar ve istatistik şartları değişmez.
