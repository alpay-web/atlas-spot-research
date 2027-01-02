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

## 2026-12-11 06:45 UTC nöbet
- Mac çevrimdışı. Lab çalışıyor. Varyant özetleri (USDT / %):
  - {'varyant': 'V01', 'islem': 2, 'kazanan': 0, 'toplam_usdt': -1.4301, 'ortalama_yuzde': -1.43}
  - {'varyant': 'V03', 'islem': 1, 'kazanan': 0, 'toplam_usdt': -1.0535, 'ortalama_yuzde': -2.11}
  - {'varyant': 'V04', 'islem': 1, 'kazanan': 0, 'toplam_usdt': -0.0999, 'ortalama_yuzde': -0.2}
  - {'varyant': 'V05', 'islem': 1, 'kazanan': 0, 'toplam_usdt': -0.1099, 'ortalama_yuzde': -0.22}
  - {'varyant': 'V06', 'islem': 1, 'kazanan': 0, 'toplam_usdt': -0.0999, 'ortalama_yuzde': -0.2}
  - {'varyant': 'V07', 'islem': 1, 'kazanan': 0, 'toplam_usdt': -0.1996, 'ortalama_yuzde': -0.4}
  - {'varyant': 'V08', 'islem': 2, 'kazanan': 0, 'toplam_usdt': -0.2147, 'ortalama_yuzde': -0.21}
  - {'varyant': 'V09', 'islem': 1, 'kazanan': 0, 'toplam_usdt': -1.5221, 'ortalama_yuzde': -3.04}
  - {'varyant': 'V10', 'islem': 1, 'kazanan': 0, 'toplam_usdt': -0.0999, 'ortalama_yuzde': -0.2}
  - {'varyant': 'V11', 'islem': 1, 'kazanan': 0, 'toplam_usdt': -0.1099, 'ortalama_yuzde': -0.22}
  - {'varyant': 'V12', 'islem': 1, 'kazanan': 0, 'toplam_usdt': -0.0999, 'ortalama_yuzde': -0.2}
- Gözlem: ATLAS kapıları (G0) XLM'de zirveye yakın girdi (V01 %-1,47, V03 %-2,11). RSI 75-85 bölgesinden geç giriş hipotezi izleniyor; karar için en az 30 işlem.

### Veri kalitesi bulgusu (06:50 UTC)
- TradingView tarayıcısında bid/ask, 10 sn'lik görüntülerin yalnızca %7,1'inde değişiyor (ortalama ~2 dk bayat); son fiyat (close) %16,2'sinde değişiyor (~1 dk).
- Sonuç: "bir sonraki görüntüde dolum" aslında 1-2 dk eski kotasyondan dolum olabiliyor; hızlı çıkışlar (başabaş) fiyat basamaklı atladığı için hedefini kaçırıyor (XLM: zirve %+1,28, başabaş eşiği %+0,25 atlandı, %0,00'dan çıktı → %-0,20).
- Mevcut 12 varyantın kuralı değişmiyor (kayıtlı). Plan: B2 broker (karar sonrası kotasyon gerçekten yenilenince dolum; alışta max(ask, close), satışta min(bid, close)) ile ayrı, yeni kayıtlı varyant seti. Mac'te Binance herkese açık akışı açılırsa saniyelik kotasyona geçiş araştırılacak.

## 2026-12-11 07:27 UTC nöbet
- Mac çevrimdışı. B2 seti (V13-V18) eklendi ve çalışıyor (18 varyant).
- Toplam 33 kapanan işlem, 0 kazanan, -12.29 USDT.
  - V01: 2 işlem, 0 kazanan, -1.43 USDT (ort. %-1.43)
  - V02: 1 işlem, 0 kazanan, -1.57 USDT (ort. %-3.14)
  - V03: 2 işlem, 0 kazanan, -1.67 USDT (ort. %-1.67)
  - V04: 1 işlem, 0 kazanan, -0.10 USDT (ort. %-0.20)
  - V05: 3 işlem, 0 kazanan, -0.62 USDT (ort. %-0.41)
  - V06: 1 işlem, 0 kazanan, -0.10 USDT (ort. %-0.20)
  - V07: 1 işlem, 0 kazanan, -0.20 USDT (ort. %-0.40)
  - V08: 8 işlem, 0 kazanan, -0.87 USDT (ort. %-0.22)
  - V09: 1 işlem, 0 kazanan, -1.52 USDT (ort. %-3.04)
  - V10: 1 işlem, 0 kazanan, -0.10 USDT (ort. %-0.20)
  - V11: 3 işlem, 0 kazanan, -0.62 USDT (ort. %-0.41)
  - V12: 1 işlem, 0 kazanan, -0.10 USDT (ort. %-0.20)
  - V13: 1 işlem, 0 kazanan, -0.70 USDT (ort. %-1.40)
  - V15: 2 işlem, 0 kazanan, -0.98 USDT (ort. %-0.98)
  - V16: 2 işlem, 0 kazanan, -0.98 USDT (ort. %-0.98)
  - V18: 3 işlem, 0 kazanan, -0.73 USDT (ort. %-0.48)
- Gözlem: G0 (ATLAS kapıları) XLM'e üç kez yerel zirvede girdi, her seferinde yaklaşık %-1,2 ile %-1,4 kayıp. Rastgele+E4 (V08/V18) sinyal bozulmasıyla dakikalar içinde çıkıyor: kayıp neredeyse yalnız komisyon (%-0,2).

## 2026-12-11 08:08 UTC nöbet
- Mac çevrimdışı. V19-V22 (geri çekilme, ortalamaya dönüş; B2) eklendi; 22 varyant çalışıyor.
- Toplam 65 kapanan işlem, 2 kazanan, -22.11 USDT.
  - V01: 2 işlem, 0 kazanan, -1.43 USDT (ort. %-1.43)
  - V02: 1 işlem, 0 kazanan, -1.57 USDT (ort. %-3.14)
  - V03: 2 işlem, 0 kazanan, -1.67 USDT (ort. %-1.67)
  - V04: 1 işlem, 0 kazanan, -0.10 USDT (ort. %-0.20)
  - V05: 7 işlem, 0 kazanan, -1.53 USDT (ort. %-0.44)
  - V06: 1 işlem, 0 kazanan, -0.10 USDT (ort. %-0.20)
  - V07: 4 işlem, 0 kazanan, -1.61 USDT (ort. %-0.80)
  - V08: 11 işlem, 0 kazanan, -1.26 USDT (ort. %-0.23)
  - V09: 5 işlem, 0 kazanan, -4.14 USDT (ort. %-1.66)
  - V10: 1 işlem, 0 kazanan, -0.10 USDT (ort. %-0.20)
  - V11: 7 işlem, 0 kazanan, -1.53 USDT (ort. %-0.44)
  - V12: 1 işlem, 0 kazanan, -0.10 USDT (ort. %-0.20)
  - V13: 1 işlem, 0 kazanan, -0.70 USDT (ort. %-1.40)
  - V15: 5 işlem, 1 kazanan, -1.13 USDT (ort. %-0.45)
  - V16: 5 işlem, 1 kazanan, -1.13 USDT (ort. %-0.45)
  - V17: 2 işlem, 0 kazanan, -1.82 USDT (ort. %-1.82)
  - V18: 7 işlem, 0 kazanan, -1.38 USDT (ort. %-0.39)
  - V19: 1 işlem, 0 kazanan, -0.41 USDT (ort. %-0.83)
  - V20: 1 işlem, 0 kazanan, -0.41 USDT (ort. %-0.83)

## 2026-12-11 08:49 UTC nöbet
- Mac çevrimdışı. V23 eklendi (G3+E7; V19/V20 uyumsuzluğu). 23 varyant.
- Toplam 87 kapanan işlem, 4 kazanan, -25.27 USDT.
  - V01: 2 işlem, 0 kazanan, -1.43 USDT (ort. %-1.43)
  - V02: 1 işlem, 0 kazanan, -1.57 USDT (ort. %-3.14)
  - V03: 2 işlem, 0 kazanan, -1.67 USDT (ort. %-1.67)
  - V04: 1 işlem, 0 kazanan, -0.10 USDT (ort. %-0.20)
  - V05: 11 işlem, 1 kazanan, -1.94 USDT (ort. %-0.35)
  - V06: 1 işlem, 0 kazanan, -0.10 USDT (ort. %-0.20)
  - V07: 5 işlem, 0 kazanan, -1.98 USDT (ort. %-0.79)
  - V08: 13 işlem, 0 kazanan, -1.53 USDT (ort. %-0.24)
  - V09: 5 işlem, 0 kazanan, -4.14 USDT (ort. %-1.66)
  - V10: 1 işlem, 0 kazanan, -0.10 USDT (ort. %-0.20)
  - V11: 11 işlem, 1 kazanan, -1.94 USDT (ort. %-0.35)
  - V12: 1 işlem, 0 kazanan, -0.10 USDT (ort. %-0.20)
  - V13: 1 işlem, 0 kazanan, -0.70 USDT (ort. %-1.40)
  - V15: 6 işlem, 1 kazanan, -1.44 USDT (ort. %-0.48)
  - V16: 6 işlem, 1 kazanan, -1.44 USDT (ort. %-0.48)
  - V17: 2 işlem, 0 kazanan, -1.82 USDT (ort. %-1.82)
  - V18: 12 işlem, 0 kazanan, -2.22 USDT (ort. %-0.37)
  - V19: 3 işlem, 0 kazanan, -0.52 USDT (ort. %-0.35)
  - V20: 3 işlem, 0 kazanan, -0.52 USDT (ort. %-0.35)
- B1/B2 eş kural karşılaştırması (keşif): V01/V13: B1 ort. %-1.43 (2), B2 ort. %-1.40 (1); V05/V15: B1 ort. %-0.35 (11), B2 ort. %-0.48 (6); V11/V16: B1 ort. %-0.35 (11), B2 ort. %-0.48 (6); V09/V17: B1 ort. %-1.66 (5), B2 ort. %-1.82 (2); V08/V18: B1 ort. %-0.24 (13), B2 ort. %-0.37 (12)

### KITE çöküşü (09:01-09:03 UTC) — gerçek hareket, model hatası değil
- Son fiyat 0,1178 → 0,1147'ye ~1 dk içinde düştü (%-2,6); TradingView bid/ask bu sırada 0,1178'de bayat kaldı.
- V15/V16 çıkışı B2 ile yenilenen kotasyondan (0,1146) doldu: %-3,57. Kayıtlı en kötü an (%-0,67) yalnız bid'e bakıyor, bu yüzden düşüşü göremedi.
- Ders: çıkış kuralları bayat bid'e baktığı için çöküşte geç kalıyor. Kayıtlı varyantlar değişmez; ileride çıkış kararlarını
  min(bid, son fiyat) ile veren bir çıkış ailesi yeni varyant olarak düşünülebilir (gerekçe: veri kalitesi, parametre ayarı değil).

## 2026-12-11 09:31 UTC nöbet
- Mac çevrimdışı. V24 eklendi (G1+E8 taze fiyatla çıkış). 24 varyant.
- Toplam 110 kapanan işlem, 9 kazanan, -32.19 USDT.
  - V01: 2 işlem, 0 kazanan, -1.43 USDT (ort. %-1.43)
  - V02: 1 işlem, 0 kazanan, -1.57 USDT (ort. %-3.14)
  - V03: 2 işlem, 0 kazanan, -1.67 USDT (ort. %-1.67)
  - V04: 1 işlem, 0 kazanan, -0.10 USDT (ort. %-0.20)
  - V05: 13 işlem, 2 kazanan, -2.52 USDT (ort. %-0.39)
  - V06: 3 işlem, 1 kazanan, -0.29 USDT (ort. %-0.19)
  - V07: 6 işlem, 0 kazanan, -2.46 USDT (ort. %-0.82)
  - V08: 16 işlem, 0 kazanan, -1.85 USDT (ort. %-0.23)
  - V09: 5 işlem, 0 kazanan, -4.14 USDT (ort. %-1.66)
  - V10: 1 işlem, 0 kazanan, -0.10 USDT (ort. %-0.20)
  - V11: 13 işlem, 2 kazanan, -2.52 USDT (ort. %-0.39)
  - V12: 3 işlem, 1 kazanan, -0.29 USDT (ort. %-0.19)
  - V13: 1 işlem, 0 kazanan, -0.70 USDT (ort. %-1.40)
  - V15: 7 işlem, 1 kazanan, -3.23 USDT (ort. %-0.92)
  - V16: 7 işlem, 1 kazanan, -3.23 USDT (ort. %-0.92)
  - V17: 3 işlem, 1 kazanan, -1.79 USDT (ort. %-1.19)
  - V18: 16 işlem, 0 kazanan, -2.96 USDT (ort. %-0.37)
  - V19: 5 işlem, 0 kazanan, -0.67 USDT (ort. %-0.27)
  - V20: 5 işlem, 0 kazanan, -0.67 USDT (ort. %-0.27)
- B1/B2 eş kural: V01/V13: B1 %-1.43 (2), B2 %-1.40 (1); V05/V15: B1 %-0.39 (13), B2 %-0.92 (7); V11/V16: B1 %-0.39 (13), B2 %-0.92 (7); V09/V17: B1 %-1.66 (5), B2 %-1.19 (3); V08/V18: B1 %-0.23 (16), B2 %-0.37 (16)

## 2026-12-11 16:30 (İstanbul)
- Canlı laboratuvar 09:22 UTC'de durdu: bulut ağı scanner.tradingview.com'a 403 veriyor (izin kalkmış). Aşılmadı. Mac bağlantısı ücretsiz planda kapalı (bilgisayar araçları ücretli plan istiyor).
- Çözüm yolları: TradingView iznini yeniden vermek (claude.ai > Ayarlar > Yetenekler) ya da ücretli plan + Mac.
- Bu arada keşif 1 yapıldı: docs/kesif/KESIF_1.md. Canlı veri toplanamadığı için yeni varyant eklenmedi.

## 2026-12-11 22:15 (İstanbul) — Mac'e taşındı
- Yeni oturum. Mac bağlı (bilgisayar araçları açık). Lab Mac'te çalışıyor: 93 parite, 10 sn aralık, 19:14 UTC'de yeniden başladı.
- 09:22-19:14 UTC arası 9,8 saatlik boşluk gaps.jsonl'a yazıldı; boşlukta açık kalan pozisyonlar boşluk sonrası ilk fiyattan kapandı
  (6 işlem, ör. V16/V24 BIANRENSHENG %-2,5/%-2,8). Raporlarda "boşluktan etkilenen" olarak ayrı gösterilecek; varyant kuralları değişmedi.
- Mac'ten api.binance.com TLS reset (errno 54), Mac'in tarayıcısı da açamadı. Aşılmadı (kural 3). TradingView Mac'ten erişilebilir.
- TradingView bid/ask bu akşam da bayat (12 ölçümde hiç değişmedi), close ~15-30 sn'de bir güncelleniyor: önceki bulgu doğrulandı.
- ATLAS için bağımsız ikinci inceleme geçişi eklendi (docs/atlas-inceleme/ikinci_gecis_2026-12-11.md); bulgular ilk incelemeyle örtüşüyor.
- Kurulum notu: mac/README.md. Sıradaki: saatlik nöbet (Mac'ten veri çek, rapor, günlük, push).

## 2026-12-11 22:30 (İstanbul) — deneysel araştırma turu başladı
- Kullanıcı: "boş boş izleme; ajanları kullan, araştır, deneysel çalış, programı geliştir; doğrudan kod yazma".
- 4 paralel araştırma ajanı başlatıldı (çıktılar docs/arastirma/):
  1. canli_mikro_yapi.md — top-100 canlı gözlem: tazelik, BTC öncülüğü, kısa vadeli devam/geri dönüş, maliyeti aşan hareket oranı (betimleyici, parametre uydurma yok).
  2. deneysel_yontemler.md — backtest gerektirmeyen yöntemler: çevrimiçi öğrenme (River/VW), bandit sermaye dağıtımı, changepoint (BOCPD), kesitsel/lead-lag, Hawkes/olay, conformal stop; GitHub repoları.
  3. atlas_bilgi_birikimi.md — ATLAS'ın aylarca biriken mantığı (sürüm notları dahil) ve G0 yaklaşığının sadakat denetimi; "sadık ATLAS" varyantı önerisi.
  4. veri_kaynaklari_ve_borsalar.md — daha gerçekçi dolum için yasal veri kaynakları; Türkiye'den yasal borsa seçenekleri; açık kaynak kağıt motorlarının dolum modelleri.
- Sonraki: ajan çıktılarının sentezi → yeni varyantlar önce DENEMELER.md'ye yazılır → TDD ile uygulanır → bağımsız inceleme → Mac'e dağıtım. Mevcut 24 varyant değişmeden sürüyor.

## 2026-12-12 08:40 (İstanbul)
- Gece internet koptu (kullanıcı doğruladı): 20:51-05:33 UTC arası 8,7 saatlik boşluk (gaps.jsonl). Lab süreç olarak ayakta kaldı, ağ gelince devam etti.
- Saatlik nöbet zinciri 23:16'da kullanım sınırı nedeniyle koptu. Yerine tekrarlayan zamanlı görev kuruldu: "ATLAS lab nöbeti (2 saatte bir)", her 2 saatte :35'te, Mac'e bağlı, yalnızca izleme/raporlama.
- Durum (182 işlem): boşluksuz 153 işlem, 12 kazanan, -45,09 USDT, işlem başı ort. %-0,59. Gece boşluğunda açık kalan 27 işlem +14,75 USDT
  (ort. %+1,09; piyasa gece yükseldi). Betimleyici not: hızlı çıkışlar kazananları erken kesiyor olabilir (deneysel_yontemler.md: medyan MFE %0,007,
  "sinyal bozuldu" çıkışı medyan 1,7 dk). Bu bir hipotez; kayıtlı varyantlar değişmedi.
- Raporlar: docs/arastirma/atlas_bilgi_birikimi.md (G0 sadakat açıkları: skor≥80 kapısı yok, LWM yok, skor/Smart Exit çıkışı yok),
  docs/arastirma/deneysel_yontemler.md (X1-X6). Mikro yapı ve veri kaynakları ajanları kullanım sınırı sonrası devam ediyor.
- KARAR (sahip "sen karar ver" dedi): öğrenen varyantlar (X1 çevrimiçi meta-filtre, X2 bandit dağıtıcı, X6 conformal stop) için kural 2 yorumu:
  öğrenme kuralı ve hiperparametreler önceden DENEMELER.md'ye yazılır; model ağırlıkları yalnızca canlı akıştan ve etiket ufku dolduktan sonra
  güncellenir; geçmiş veriyle ön eğitim yok. Bu "backtest yok" kuralıyla uyumlu kabul edildi.
- ATLAS ayarları (bar aralığı, Bar Sync, RSI15m tavanı, tarayıcı modu): sahip hatırlamıyor → ATLAS varsayılanları (5 dk, kapalı, 95, "En Çok Yükselenler").
- Sıradaki uygulama sırası (TDD, her biri önce DENEMELER'e yazılarak): (1) ortak altyapı: veri tazeliği vetosu + gölge çıkış katmanı +
  volume|1 alanı; (2) V25 Sadık ATLAS + V26 geç giriş freni; (3) X4 CUSUM olay girişi + zaman stopu, X5 kesitsel rotasyon;
  (4) X3 BOCPD gölge çıkış; (5) X1/X2/X6 öğrenen katman.

## 2026-12-12 08:50 (İstanbul) — veri kaynağı bulguları, uygulama ajanları
- veri_kaynaklari_ve_borsalar.md: TradingView Kullanım Koşulları 12(a) belgelenmemiş uç noktaların izinsiz otomatik sorgulanmasını yasaklıyor → mevcut lab için uyum riski, sahibe soruldu.
- Mac erişim testi (control/probe_venues.py, salt okunur): Bybit TR erişilebilir (RTT ~140 ms, WS 101) ama spot'ta yalnız 3 TRY paritesi, USDT yok;
  OKX global "connection reset" (Binance gibi). Hatta global borsaları kesen bir filtre olası (rapor: Türk Telekom "Güvenli İnternet", doğrulanmadı).
- BtcTurk / Binance TR TRY erişim testi otomatik mod tarafından engellendi (yetkisiz erişim); sahibin onayı bekleniyor.
- Uygulama ajanları başladı (lab/aileler/): sadik_atlas.py (V25/V26), ogrenen.py (X1/X2/X6, saf Python). Entegrasyon ve DENEMELER kaydı ana oturumda.

## 2026-12-12 08:50 (İstanbul) — erişim testi 2, yeni ajanlar
- Sahip onayıyla TR erişim testi: BtcTurk "connection reset" (yerli borsa da kesiliyor), www.binance.tr reset; api.binance.me (Binance TR, BTCTRY 20 kademe) ERİŞİLEBİLİR.
  Global ve yerli borsaların toptan kesilmesi hatta bir içerik filtresi (ör. "Güvenli İnternet" profili) olabileceğini düşündürüyor; sahibe bildirildi, aşılmadı.
- Sahip: TradingView yeni kaynak hazır olana dek sürsün (koşul riski sahipte).
- Yeni ajanlar: kaçan fırsat analisti (lab/analiz/firsat.py + docs/arastirma/firsat_analizi_2026-12-12.md), wickline incelemesi (docs/arastirma/wickline_incelemesi.md).
- Sahip ilkesi: araştırma hiç durmaz; program geliştirmede ajanlar kullanılır; "kâr edilebilirdi ama program şöyle davrandı" analizleri sürekli.

## 2026-12-12 09:00 (İstanbul) — wickline incelemesi
- docs/arastirma/wickline_incelemesi.md: wickline (MIT) veri sağlayıcı değil; kaynakları (Binance/Coinbase/Bybit/OKX) bizden erişilemiyor. Değeri: Pine uyumlu indicators.js;
  ATLAS-TV farkları: BB ddof=1 (~%2,6 geniş, kalıcı), düz 14 barda RSI 0 vs 100. Öneri: lab/gosterge.py (tv_uyumlu + atlas_sadik), 1 dk mum kaydı, B3 broker (high|1/low|1 dokunuşu, önce stop), yerel pano.
- KARAR: göstergeleri geçmiş mumla ISITMAK kural 2'yi ihlal etmez (gösterge değerini hesaplamak parametre ayarı değil; TradingView de aynısını yapıyor). Parametre ayarı yine yasak.
- Yeni geliştirme ajanı: lab/altyapi/ (gösterge motoru, 1 dk mum kaydı, B3 broker).

## 2026-12-12 09:05 (İstanbul) — öğrenen katman hazır (entegre değil)
- lab/aileler/ogrenen.py: OnlineLogit, BarrierLabeler (±%0,6 / 30 dk, sızıntısız), MetaFiltre X1 (p̂≥0,70, 2.000 etiket ısınma), ThompsonHedge X2 (nakit kollu), ACIStop X6 (α=0,10, γ=0,005). 48 test geçti (doğrulandı), ruff temiz.
- KARARLAR (sahip "sen karar ver"): ajanın netleştirdiği sabitler (OGRENEN.md §6) önceden kayda geçmiş sayılır ve sabitlenir; veri boşluğundan etkilenen işlemler X2 ödül akışından çıkarılır (veri kalitesi gerekçesi);
  X1 için ctx["symbol"] eklenecek; volume|1 FIELDS'e ve İ4 tazelik vetosu ortak altyapıya altyapı ajanı çıktısıyla birlikte eklenecek.
- Yeni ajan: popülasyon motoru (lab/populasyon/): on binlerce parametre kombinasyonu gölge defterlerde, keşif/doğrulama ayrımı, Deflated Sharpe + FDR + rastgele kontrol popülasyonu.

## 2026-12-12 09:20 (İstanbul) — Sadık ATLAS modülü hazır (entegre değil)
- lab/aileler/sadik_atlas.py: V25 (ATLAS değerleri) / V26 (skor>88 alma) + deneysel XA-XF; ATLAS fonksiyonlarıyla 120 senaryoda skor ve eylem birebir. lab/aileler toplam 84 test geçti (doğrulandı), ruff temiz.
- ATLAS koddan yeni bulgular: SMC Order Block hiç tetiklenmiyor; coin kill switch fiilen kalıcı (30 dk dolunca hemen yeniden tetikleniyor); LWM yeniden girişi sonrası takip normal girişi engellemeye devam ediyor.
- 4 saatlik barlarda 50 bar ısınma ≈ 8,3 gün. KARAR (09:00 ısıtma kararıyla tutarlı): lab'ın kendi canlı snap kayıtlarıyla ısıtılacak; ayrıca daha hızlı başlamak için deneysel varyantlar ısınmayı beklemeden yalnız 5m/15m/1h bileşenleriyle değil, aynen ATLAS gibi çalışacak — erken başlayamayan kısım beklenir, uydurulmaz.

## 2026-12-15 20:55 (İstanbul) — 3 günlük aradan dönüş
- Mac 12-12 08:30 UTC → 12-15 17:35 UTC (81 saat) çevrimdışı/uykuda; lab ağ gelince devam etti. Zamanlı nöbet ilk çalıştırmada kullanım sınırına takıldı, sonra "cihaz yok" diye askıya alındı; yeniden açıldı (her 2 saatte :35).
- 12-12'de kullanım sınırına takılan 5 ajan devam ettirildi (altyapı, fırsat analisti, popülasyon motoru — sahip isteğiyle "çok basit kurallar" ailesi eklendi —, alternatif veri, canlı mikro yapı).
- Durum (322 işlem): boşluksuz 212 işlem, 13 kazanan, -54,08 USDT, ort. %-0,51. Boşluktan etkilenen 110 işlem -30,01 USDT.
- Dikkat çeken: rastgele kontrol V08 (R0+E4) 30 işlemde 0 kazanan, ort. %-0,25 (≈ maliyet); bilgi tabanlı girişlerin çoğu rastgele kontrolden KÖTÜ (V15/V16 %-0,78, V05/V11 %-0,47).
  Yorum (hipotez): E4 çıkış yığını bayat TV verisiyle her girişi küçük zararla kapatıyor; mevcut girişlerin rastgeleye üstünlüğü yok. Kayıtlı varyantlar değişmedi.

## 2026-12-15 21:05 (İstanbul) — düzeltme ve yeni ajanlar
- Düzeltme: 81 saatlik boşluk uyku değil AĞ kesintisi. errors.jsonl: 4.514 TLS el sıkışma zaman aşımı (son 12-14 03:53 UTC), 1.825 DNS hatası (son 12-15 17:39), 44 bağlantı reddi. Mac açıkmış; TradingView'a ulaşılamamış.
- Commit: lab/analiz (fırsat analisti), lab/altyapi (gösterge/mum/B3; tüm lab 199 test), docs/arastirma/alternatif_veri.md.
- Başlatılan ajanlar: entegrasyon (Sadık ATLAS, öğrenen katman, H1–H7, B3 eşleri, rastgele kontroller), basit kurallar ailesi (lab/basit/), canlı fırsat analizi (7 saatlik görüntü, 3 gün).
- Sahip kararı bekleyen: anahtarlı ama ücretsiz VERİ servisleri (Coinalyze, CryptoPanic vb.) kural 1 kapsamında mı?

## 2026-12-16 20:57 (İstanbul) nöbet
- Lab durumu: ÇALIŞIYOR; heartbeat 12 sn (17:56:34 UTC), 93 parite, 15 açık pozisyon (7 farklı coin). Yeniden başlatma yapılmadı (gerek yoktu).
- Boşluk: 12-15 18:36 → 12-16 17:50 UTC, yaklaşık 23,2 saat veri yok (arada yalnız 02:52-02:53 UTC'de ~50 sn veri). Neden ağ/DNS: errors.jsonl'de saatte ~360 kez "nodename nor servname";
  her 10 sn'de hata yazıldığı için Mac ve lab bu sürede ayaktaydı. 17:50:57 UTC'den beri veri akıyor. Önceki kısa boşluk: 12-15 18:15-18:25 UTC (10 dk).
- Son nöbetten beri kapanan: 45 işlem, 17 kazanan, -4,12 USDT, ort. %-0,18. Bunun boşluksuzu yalnız 6 işlem (3 kazanan, -0,03 USDT, ort. %-0,01); boşluktan etkilenen 39 işlem (14 kazanan, -4,09 USDT, ort. %-0,21).
- Toplam: 367 işlem, 73 kazanan, -88,21 USDT, ort. %-0,48. Boşluksuz 218 işlem, 16 kazanan, -54,11 USDT, ort. %-0,50. Boşluktan etkilenen 149 işlem, 57 kazanan, -34,10 USDT, ort. %-0,46.
- Varyant başına boşluksuz (işlem / kazanan / USDT / ort. %):

| Varyant | İşlem | Kazanan | USDT | Ort. % |
|---|---|---|---|---|
| V01 | 2 | 0 | -1,43 | -1,43 |
| V02 | 1 | 0 | -1,57 | -3,14 |
| V03 | 2 | 0 | -1,67 | -1,67 |
| V04 | 1 | 0 | -0,10 | -0,20 |
| V05 | 19 | 3 | -4,25 | -0,45 |
| V06 | 5 | 1 | -0,52 | -0,21 |
| V07 | 7 | 0 | -2,95 | -0,84 |
| V08 | 30 | 0 | -3,74 | -0,25 |
| V09 | 4 | 0 | -2,62 | -1,31 |
| V10 | 1 | 0 | -0,10 | -0,20 |
| V11 | 19 | 3 | -4,25 | -0,45 |
| V12 | 5 | 1 | -0,52 | -0,21 |
| V13 | 1 | 0 | -0,70 | -1,40 |
| V15 | 13 | 1 | -5,10 | -0,78 |
| V16 | 13 | 1 | -5,10 | -0,78 |
| V17 | 3 | 1 | -1,79 | -1,19 |
| V18 | 28 | 1 | -5,26 | -0,38 |
| V19 | 25 | 1 | -4,27 | -0,34 |
| V20 | 25 | 1 | -4,27 | -0,34 |
| V21 | 0 | - | - | - |
| V22 | 1 | 1 | +0,05 | +0,10 |
| V23 | 7 | 1 | -2,12 | -0,61 |
| V24 | 6 | 0 | -1,85 | -0,62 |

- Dikkat çeken: en büyük iki sonuç da boşluk sırasında açık kalan pozisyonlardan: V17 KAIA +9,27 USDT (%+18,54), V07 NEAR -4,71 USDT (%-9,41; iz süren %1 stop veri yokken çalışamadı). Strateji kanıtı sayılmaz.
  30+ boşluksuz işleme ulaşan tek varyant rastgele kontrol V08, o da negatif.

## 2026-12-16 — altyapı entegrasyonu (kodlandı, dağıtılmadı)
- Kapsam (kırmızı takım 12-15 sonrası): önce altyapı; yeni varyant en aza. Ayrıntı: lab/ENTEGRASYON.md.
- Bağlandı: FIELDS +1 dk alanlar, lab/motor.py (G/Ç'siz çekirdek), mum defteri + gölge gösterge karşılaştırması, ctx["symbol"],
  varyant başına istisna yakalama + devre dışı bırakma, state_ek.json, heartbeat döngü süresi, replay ve benchmark.
- Kayda girenler: V25 Sadık ATLAS, V26 eşleştirilmiş kontrol (R0 + V25'in aynı çıkışı, aynı İ4/B2). Toplam deneme 26.
  H1-H7, X1/X2/X6, XA-XF, B3 eşleri kodda numarasız TASLAK, kapalı.
- V01-V24 değişmedi: regresyon testi eski run.py döngüsünün kopyasıyla birebir aynı işlem/sinyal/defter durumu.
- Sıradaki: sahip incelemesi → Mac'e dağıtım (ENTEGRASYON.md adımları) → ilk 10 dk heartbeat kontrolü.

## 2026-12-16 21:25 (İstanbul) — Mac'e dağıtım (12d87ad)
- Yedek: Mac'te lab_yedek_20261216/ (+ state.json.yedek). Yeni lab kopyalandı, control/RESTART ile yeniden başlatıldı.
- İlk kontrol (2,5 dk): heartbeat taze, 93 parite, döngü medyan 14 ms / max 30 ms, devre dışı varyant yok, bileşen hatası yok.
  Sadık ATLAS 1.853 kayıtlı görüntüyle ısındı (boşluklu; V25 4 sa TF için ~8 gün bekleyecek). 26 varyant açık.
- Sahip notu: evde olmadığında internet kapalı oluyor (normal). Çalışma süresi bu yüzden düşük; gün ufkundaki kurallar için önemli kısıt.
- Yeni ajan: milisaniye ölçeğinde işlem araştırması (sahip sorusu).

## 2026-12-16 21:35 (İstanbul) — basit aile canlıda (c27a2c1)
- V27–V34 (KT1, KT1-R, KT1b, KT5, E1, E1-R, E2, E2-K) DENEMELER'e yazıldı (tohum 20261216), run.py'ye ayrı defterlerle bağlandı; 243 test.
- Mac: yedek lab_yedek_20261216b, yeniden başlatıldı; döngü max 18 ms, hata yok. İlk günlük karar (18,3 sa gecikmeli):
  KT1/KT1b kapı KAPALI (BTC 30 g getirisi negatif) → nakit. E1 (ters, deneysel) WLFI, KITE, ZRO, FF, VIRTUAL aldı.
- Toplam kayıtlı deneme: 34.

## 2026-12-16 21:42 (İstanbul) nöbet
- Lab durumu: ÇALIŞIYOR; heartbeat 9 sn (18:42:33 UTC), 93 parite, döngü medyan 16 ms, devre dışı varyant ve bileşen hatası yok. V01–V24'te 25 açık pozisyon (14 farklı coin).
  Nöbet yeniden başlatma yapmadı. run.log'daki 21:20 ve 21:27 yeniden başlatmaları ana sohbetin iki dağıtımı.
- Boşluk: önceki nöbetten beri yeni boşluk kaydı yok (son boşluk 17:50 UTC'de bitti). 18:00 ve 18:29 UTC'de birer "Connection reset" hatası; veri akışı sürdü.
- Son nöbetten beri kapanan (yaklaşık 45 dk): 21 işlem, 1 kazanan, -3,96 USDT, ort. %-0,38. Boşluksuz 20 işlem, 0 kazanan, -4,24 USDT, ort. %-0,42; boşluktan etkilenen 1 işlem (V07 JST, +0,28 USDT, %+0,56).
- Toplam: 388 işlem, 74 kazanan, -92,17 USDT, ort. %-0,48. Boşluksuz 238 işlem, 16 kazanan, -58,35 USDT, ort. %-0,49. Boşluktan etkilenen 150 işlem, 58 kazanan, -33,82 USDT, ort. %-0,45.
- Varyant başına boşluksuz (işlem / kazanan / USDT / ort. %):

| Varyant | İşlem | Kazanan | USDT | Ort. % | Bu nöbette yeni |
|---|---|---|---|---|---|
| V01 | 2 | 0 | -1,43 | -1,43 | 0 |
| V02 | 1 | 0 | -1,57 | -3,14 | 0 |
| V03 | 2 | 0 | -1,67 | -1,67 | 0 |
| V04 | 1 | 0 | -0,10 | -0,20 | 0 |
| V05 | 21 | 3 | -4,55 | -0,43 | 2 |
| V06 | 6 | 1 | -0,62 | -0,21 | 1 |
| V07 | 8 | 0 | -3,41 | -0,85 | 1 |
| V08 | 32 | 0 | -3,93 | -0,25 | 2 |
| V09 | 4 | 0 | -2,62 | -1,31 | 0 |
| V10 | 1 | 0 | -0,10 | -0,20 | 0 |
| V11 | 21 | 3 | -4,55 | -0,43 | 2 |
| V12 | 6 | 1 | -0,62 | -0,21 | 1 |
| V13 | 1 | 0 | -0,70 | -1,40 | 0 |
| V15 | 15 | 1 | -5,81 | -0,77 | 2 |
| V16 | 15 | 1 | -5,81 | -0,77 | 2 |
| V17 | 3 | 1 | -1,79 | -1,19 | 0 |
| V18 | 31 | 1 | -5,59 | -0,36 | 3 |
| V19 | 26 | 1 | -4,44 | -0,34 | 1 |
| V20 | 26 | 1 | -4,44 | -0,34 | 1 |
| V21 | 0 | - | - | - | 0 |
| V22 | 1 | 1 | +0,05 | +0,10 | 0 |
| V23 | 7 | 1 | -2,12 | -0,61 | 0 |
| V24 | 8 | 0 | -2,56 | -0,64 | 2 |

- V14, V25 ve V26'da kapanmış işlem yok. Basit aile (V27–V34) ayrı defterde: E1 ve E1-R 5'er, E2 ve E2-K 2'şer pozisyon açtı; KT1, KT1-R, KT1b nakitte. Yukarıdaki sayılara dahil değil.
- Dikkat çeken: boşluksuz 20 yeni işlemin hiçbiri kazanmadı. Bunlar 20 bağımsız gözlem değil: V05/V11, V06/V12, V15/V16 ve V19/V20 boşluksuz toplamları birebir aynı.
  30+ boşluksuz işlemi olan varyantlar V08 (rastgele kontrol) ve ilk kez V18; ikisi de negatif.
- Not (değiştirilmedi): DENEMELER.md 4. satırı hâlâ "Toplam deneme: 26" diyor, 137. satırı doğru sayıyı (34) veriyor. Deflated Sharpe düzeltmesi 34 ile yapılmalı.

## 2026-12-18 01:36 (İstanbul) nöbet
- Lab durumu: ÇALIŞIYOR; heartbeat 13 sn (22:35:30 UTC), 93 parite, döngü medyan 20 ms / max 121 ms, devre dışı varyant ve bileşen hatası yok. V01–V24'te 38 açık pozisyon (17 farklı coin). Nöbet yeniden başlatma yapmadı.
- Boşluk (önceki nöbetten beri 4 yeni kayıt, hepsi ağ/DNS hatası; Mac çevrimdışı): 16 Aralık 20:00–20:03 UTC (3 dk), 20:29 → 17 Aralık 05:09 UTC (8,7 saat), 05:23 → 22:03 UTC (16,7 saat), 22:03–22:06 UTC (3 dk). Aradaki yaklaşık 28 saatin yalnız 2,5 saati kadarında veri var. Veri 22:06 UTC'den beri kesintisiz.
- Son nöbetten beri kapanan: 114 işlem, 39 kazanan, +87,29 USDT, ort. %+1,53. Boşluksuz 76 işlem, 14 kazanan, -1,24 USDT, ort. %-0,03; boşluktan etkilenen 38 işlem, 25 kazanan, +88,53 USDT, ort. %+4,66.
- Toplam: 502 işlem, 113 kazanan, -4,88 USDT, ort. %-0,02. Boşluksuz 314 işlem, 30 kazanan, -59,59 USDT, ort. %-0,38. Boşluktan etkilenen 188 işlem, 83 kazanan, +54,71 USDT, ort. %+0,58.
- Varyant başına boşluksuz (işlem / kazanan / USDT / ort. %):

| Varyant | İşlem | Kazanan | USDT | Ort. % | Bu nöbette yeni |
|---|---|---|---|---|---|
| V01 | 2 | 0 | -1,43 | -1,43 | 0 |
| V02 | 1 | 0 | -1,57 | -3,14 | 0 |
| V03 | 2 | 0 | -1,67 | -1,67 | 0 |
| V04 | 1 | 0 | -0,10 | -0,20 | 0 |
| V05 | 26 | 4 | -3,97 | -0,31 | 5 |
| V06 | 9 | 1 | -1,10 | -0,24 | 3 |
| V07 | 9 | 1 | -2,39 | -0,53 | 1 |
| V08 | 36 | 0 | -4,39 | -0,24 | 4 |
| V09 | 5 | 1 | -1,99 | -0,79 | 1 |
| V10 | 1 | 0 | -0,10 | -0,20 | 0 |
| V11 | 26 | 4 | -3,97 | -0,31 | 5 |
| V12 | 9 | 1 | -1,10 | -0,24 | 3 |
| V13 | 1 | 0 | -0,70 | -1,40 | 0 |
| V15 | 19 | 3 | -5,44 | -0,57 | 4 |
| V16 | 19 | 3 | -5,44 | -0,57 | 4 |
| V17 | 5 | 3 | -0,61 | -0,25 | 2 |
| V18 | 34 | 1 | -7,03 | -0,41 | 3 |
| V19 | 42 | 1 | -6,96 | -0,33 | 16 |
| V20 | 42 | 1 | -6,96 | -0,33 | 16 |
| V21 | 1 | 1 | +0,36 | +0,73 | 1 |
| V22 | 3 | 3 | +1,40 | +0,94 | 2 |
| V23 | 8 | 1 | -2,23 | -0,56 | 1 |
| V24 | 13 | 1 | -2,21 | -0,34 | 5 |

- V14, V25 ve V26'da kapanmış işlem yok.
- Dikkat çeken: +87,29 USDT strateji kanıtı DEĞİL. +87,55 USDT'si, 16,7 saatlik boşluğu açık pozisyonla geçirip veri 22:03–22:06 UTC'de dönünce kapanan 21 işlemden. Bu sürede stop ve süre sınırı çalışamadı; piyasa yükseldiği için sonuç kârlı çıktı.
  En büyükleri: V07 ENA +8,27 USDT (%+16,53), V15/V16/V24 RAY +7,16 USDT (%+14,33; aynı işlem üç defterde).
- Veri döndükten sonra açılıp kapanan 24 işlemin hiçbiri kazanmadı (-3,91 USDT).
- 30+ boşluksuz işlemi olan varyantlar V08 (rastgele kontrol), V18, V19, V20; dördü de negatif. Boşluksuz ortalaması pozitif olan V21 (1 işlem) ve V22 (3 işlem) sonuç çıkarmak için çok az.
  Yeni 76 boşluksuz işlem 47 farklı işleme denk geliyor; V05/V11, V06/V12, V15/V16 ve V19/V20 boşluksuz toplamları birebir aynı.
- Basit aile (V27–V34, ayrı defter, yukarıdaki sayılara dahil değil): 17 Aralık günlük kararı kesinti yüzünden 05:09 UTC'de (300 dk gecikmeli) verildi, pozisyon değişmedi. O andaki açılıştan beri getiri: E1 %+0,47, E1-R (rastgele eş) %+3,68, E2 ve E2-K %+2,13; KT1, KT1-R, KT1b nakitte.
  Karşılaştırma: ALTUT-SEPET %+4,09, ALTUT-BTCETH %+5,44.

## 2026-12-18 03:35 (İstanbul) nöbet
- Lab durumu: ÇALIŞIYOR; heartbeat 27 sn (00:35:13 UTC), 93 parite, döngü medyan 22 ms / max 34 ms, ağ 347 ms, devre dışı varyant ve bileşen hatası yok. V01–V24'te 21 açık pozisyon (17 farklı coin). Nöbet yeniden başlatma yapmadı; run.log'da 16 Aralık 21:28'den beri yeniden başlama yok.
- Boşluk: önceki nöbetten beri YENİ BOŞLUK YOK. errors.jsonl'deki son hata 17 Aralık 22:06 UTC (ağ zaman aşımı, önceki nöbette kayıtlı). Veri 22:06 UTC'den beri kesintisiz (yaklaşık 2,5 saat).
- Son nöbetten beri kapanan: 166 işlem, 9 kazanan, -29,02 USDT, ort. %-0,35. Boşluksuz 160 işlem, 3 kazanan, -48,42 USDT, ort. %-0,61; boşluktan etkilenen 6 işlem, 6 kazanan, +19,40 USDT, ort. %+6,47.
- Toplam: 668 işlem, 122 kazanan, -33,90 USDT, ort. %-0,10. Boşluksuz 474 işlem, 33 kazanan, -108,01 USDT, ort. %-0,46. Boşluktan etkilenen 194 işlem, 89 kazanan, +74,11 USDT, ort. %+0,76.
- Varyant başına boşluksuz (işlem / kazanan / USDT / ort. %):

| Varyant | İşlem | Kazanan | USDT | Ort. % | Bu nöbette yeni |
|---|---|---|---|---|---|
| V01 | 2 | 0 | -1,43 | -1,43 | 0 |
| V02 | 1 | 0 | -1,57 | -3,14 | 0 |
| V03 | 2 | 0 | -1,67 | -1,67 | 0 |
| V04 | 1 | 0 | -0,10 | -0,20 | 0 |
| V05 | 33 | 4 | -7,09 | -0,43 | 7 |
| V06 | 11 | 1 | -2,94 | -0,54 | 2 |
| V07 | 13 | 1 | -3,70 | -0,57 | 4 |
| V08 | 46 | 0 | -6,35 | -0,28 | 10 |
| V09 | 9 | 1 | -4,57 | -1,02 | 4 |
| V10 | 1 | 0 | -0,10 | -0,20 | 0 |
| V11 | 33 | 4 | -6,89 | -0,42 | 7 |
| V12 | 11 | 1 | -2,94 | -0,54 | 2 |
| V13 | 1 | 0 | -0,70 | -1,40 | 0 |
| V15 | 26 | 3 | -8,02 | -0,62 | 7 |
| V16 | 26 | 3 | -7,77 | -0,60 | 7 |
| V17 | 7 | 3 | -1,43 | -0,41 | 2 |
| V18 | 44 | 2 | -9,59 | -0,44 | 10 |
| V19 | 82 | 2 | -13,87 | -0,34 | 40 |
| V20 | 82 | 2 | -13,87 | -0,34 | 40 |
| V21 | 2 | 1 | -1,18 | -1,18 | 1 |
| V22 | 4 | 3 | -0,14 | -0,07 | 1 |
| V23 | 17 | 1 | -7,56 | -0,89 | 9 |
| V24 | 20 | 1 | -4,54 | -0,45 | 7 |

- V14, V25 ve V26'da kapanmış işlem yok.
- Dikkat çeken: Bu nöbetin kaybı -29,02 USDT (eşik -10 USDT aşıldı; kullanıcıya bildirildi). Kesintisiz veriyle açılıp kapanan 160 işlemden yalnız 3'ü kazandı.
  Kapanış nedenleri: sinyal_bozuldu 97, ilerleme_yok 35, iz_suren_%1 10, sikilasan_iz 7, basabas 6, btc_sok_cikis 3, felaket_stop 2 (V21 ve V22 INJ, %-3,08).
  V19/V20 bu nöbette 40'ar işlem yaptı (ortalama tutma yaklaşık 4 dk, çoğu sinyal_bozuldu); ikisinin sonucu birebir aynı (-6,91 USDT bu nöbette). 160 boşluksuz kayıt 98 farklı işleme denk geliyor (V05/V11, V15/V16/V24, V19/V20 aynı işlemleri paylaşıyor).
- Kazançlı 6 işlemin hepsi 16,7 saatlik boşluğu açık pozisyonla geçirmiş eski pozisyonlar: V09 SKY +9,11 USDT (%+18,23), V17 ARB +3,66 (%+7,31), V17 GRT +3,04 (%+6,07), V01/V13 LINK +1,63/+1,62, V07 BTC +0,35. Strateji kanıtı değil.
- 30+ boşluksuz işlemi olan varyantlar V05, V08 (rastgele kontrol), V11, V18, V19, V20; altısı da negatif. Boşluksuz ortalaması pozitif varyant kalmadı (V22 4 işlemde %-0,07'ye düştü).
- Basit aile (V27–V34, ayrı defter, yukarıdaki sayılara dahil değil): 18 Aralık günlük kararı verildi (son_gun 20805); E1, E1-R, E2, E2-K pozisyonları 16 Aralık girişli, değişmedi. Giriş fiyatından beri brüt (ücretsiz, son fiyatla): E1 %+5,28, E1-R (rastgele eş) %+5,76, E2 ve E2-K %+7,83. KT1, KT1-R, KT1b nakitte. KT5 bugünün 1. anında RENDER aldı, diğer 3 an bekliyor.
  Karşılaştırma (ilk görüntüden beri, ücret dahil): ALTUT-SEPET %+7,74, ALTUT-BTCETH %+7,92.

## 2026-12-18 05:35 (İstanbul) nöbet
- Lab durumu: ÇALIŞIYOR; heartbeat 4 sn (02:35:36 UTC), 93 parite, 26 varyant, döngü medyan 21,5 ms / max 39,5 ms, ağ 465 ms, devre dışı varyant ve bileşen hatası yok. V01–V24'te 14 açık pozisyon (V02 1, V07 3, V09 3, V17 3, V22 3, V23 1). Nöbet yeniden başlatma yapmadı; run.log'da 16 Aralık 21:28'den beri yeniden başlama yok.
- Boşluk: önceki nöbetten beri YENİ BOŞLUK YOK (gaps.jsonl hâlâ 14 kayıt, sonuncusu 17 Aralık 22:06 UTC). errors.jsonl'de 17 Aralık 22:06 UTC'den beri yeni hata yok. Veri yaklaşık 4,5 saattir kesintisiz.
- Son nöbetten beri kapanan: 21 işlem, 10 kazanan, +0,04 USDT, ort. %+0,00. Hepsi boşluksuz; boşluktan etkilenen yeni işlem yok.
- Toplam: 689 işlem, 132 kazanan, -33,86 USDT, ort. %-0,10. Boşluksuz 495 işlem, 43 kazanan, -107,97 USDT, ort. %-0,44. Boşluktan etkilenen 194 işlem, 89 kazanan, +74,11 USDT, ort. %+0,76.
- Varyant başına boşluksuz (işlem / kazanan / USDT / ort. %):

| Varyant | İşlem | Kazanan | USDT | Ort. % | Bu nöbette yeni |
|---|---|---|---|---|---|
| V01 | 2 | 0 | -1,43 | -1,43 | 0 |
| V02 | 1 | 0 | -1,57 | -3,14 | 0 |
| V03 | 2 | 0 | -1,67 | -1,67 | 0 |
| V04 | 1 | 0 | -0,10 | -0,20 | 0 |
| V05 | 33 | 4 | -7,09 | -0,43 | 0 |
| V06 | 11 | 1 | -2,94 | -0,54 | 0 |
| V07 | 20 | 1 | -6,28 | -0,63 | 7 |
| V08 | 46 | 0 | -6,35 | -0,28 | 0 |
| V09 | 10 | 1 | -4,65 | -0,93 | 1 |
| V10 | 1 | 0 | -0,10 | -0,20 | 0 |
| V11 | 33 | 4 | -6,89 | -0,42 | 0 |
| V12 | 11 | 1 | -2,94 | -0,54 | 0 |
| V13 | 1 | 0 | -0,70 | -1,40 | 0 |
| V15 | 26 | 3 | -8,02 | -0,62 | 0 |
| V16 | 26 | 3 | -7,77 | -0,60 | 0 |
| V17 | 10 | 6 | -0,12 | -0,02 | 3 |
| V18 | 44 | 2 | -9,59 | -0,44 | 0 |
| V19 | 83 | 3 | -13,64 | -0,33 | 1 |
| V20 | 83 | 3 | -13,64 | -0,33 | 1 |
| V21 | 5 | 3 | -0,72 | -0,29 | 3 |
| V22 | 7 | 4 | +0,01 | +0,00 | 3 |
| V23 | 19 | 3 | -7,25 | -0,76 | 2 |
| V24 | 20 | 1 | -4,54 | -0,45 | 0 |

- V14, V25 ve V26'da kapanmış işlem yok.
- Dikkat çeken: Sakin nöbet; önceki nöbetteki hızlı "sinyal_bozuldu" çıkışları (V19/V20 40'ar işlem) bu aralıkta durdu, V19/V20 yalnız 1'er işlem yaptı. 21 kayıt 18 farklı işleme denk geliyor.
  Kapanış nedenleri: iz_suren_%1 11, zaman_siniri 6, sikilasan_iz 4. Uzun tutulan (2 saat civarı) işlemler çoğunlukla kazandı: V17 ADA +0,76 USDT (%+1,53), V21/V22 BTC +0,51'er (%+1,02). V07 7 işlemin 7'sini kaybetti (-2,58 USDT; hepsi iz_suren_%1, 20–47 dk).
  Hiçbir eşik aşılmadı (kayıp yok, veri kesintisi yok). 30+ boşluksuz işlemi olan V05, V08 (rastgele kontrol), V11, V18, V19, V20'nin hepsi hâlâ negatif. V22 7 işlemde %+0,00 ile başabaş; sonuç çıkarmak için çok az.
- Basit aile (V27–V34, ayrı defter, yukarıdaki sayılara dahil değil): pozisyonlar değişmedi (son_gun 20805). Yatırılan tutar üzerinden giriş fiyatından beri brüt (son fiyatla): E1 %+5,13, E1-R (rastgele eş) %+4,50, E2 ve E2-K %+5,72 (yalnız BTC/ETH lotları; 60,29 USDT nakit ayrı). KT1, KT1-R, KT1b nakitte. ALTUT karşılaştırması bu nöbette hesaplanmadı.

## 2026-12-18 07:35 (İstanbul) nöbet
- Lab durumu: ÇALIŞIYOR; heartbeat 4 sn (04:35:40 UTC), 93 parite, 26 varyant, döngü medyan 21,3 ms / max 34,1 ms, ağ 516 ms, devre dışı varyant ve bileşen hatası yok. V01–V24'te 11 açık pozisyon (V02 1, V07 3, V09 3, V17 2, V23 1). Nöbet yeniden başlatma yapmadı; run.log'da 16 Aralık 21:28'den beri yeniden başlama yok.
- Boşluk: önceki nöbetten beri YENİ BOŞLUK YOK (gaps.jsonl hâlâ 14 kayıt, sonuncusu 17 Aralık 22:06 UTC). errors.jsonl'de 17 Aralık 22:06 UTC'den beri yeni hata yok. Veri yaklaşık 6,5 saattir kesintisiz.
- Son nöbetten beri kapanan: 11 işlem (11 farklı işlem), 4 kazanan, -1,75 USDT, ort. %-0,32. Hepsi boşluksuz; boşluktan etkilenen yeni işlem yok.
- Toplam: 700 işlem, 136 kazanan, -35,61 USDT, ort. %-0,10. Boşluksuz 506 işlem, 47 kazanan, -109,72 USDT, ort. %-0,43. Boşluktan etkilenen 194 işlem, 89 kazanan, +74,11 USDT, ort. %+0,76.
- Varyant başına boşluksuz (işlem / kazanan / USDT / ort. %):

| Varyant | İşlem | Kazanan | USDT | Ort. % | Bu nöbette yeni |
|---|---|---|---|---|---|
| V01 | 2 | 0 | -1,43 | -1,43 | 0 |
| V02 | 1 | 0 | -1,57 | -3,14 | 0 |
| V03 | 2 | 0 | -1,67 | -1,67 | 0 |
| V04 | 1 | 0 | -0,10 | -0,20 | 0 |
| V05 | 33 | 4 | -7,09 | -0,43 | 0 |
| V06 | 11 | 1 | -2,94 | -0,54 | 0 |
| V07 | 24 | 1 | -8,49 | -0,71 | 4 |
| V08 | 46 | 0 | -6,35 | -0,28 | 0 |
| V09 | 11 | 2 | -4,33 | -0,79 | 1 |
| V10 | 1 | 0 | -0,10 | -0,20 | 0 |
| V11 | 33 | 4 | -6,89 | -0,42 | 0 |
| V12 | 11 | 1 | -2,94 | -0,54 | 0 |
| V13 | 1 | 0 | -0,70 | -1,40 | 0 |
| V15 | 26 | 3 | -8,02 | -0,62 | 0 |
| V16 | 26 | 3 | -7,77 | -0,60 | 0 |
| V17 | 13 | 7 | -0,23 | -0,03 | 3 |
| V18 | 44 | 2 | -9,59 | -0,44 | 0 |
| V19 | 83 | 3 | -13,64 | -0,33 | 0 |
| V20 | 83 | 3 | -13,64 | -0,33 | 0 |
| V21 | 5 | 3 | -0,72 | -0,29 | 0 |
| V22 | 10 | 6 | +0,27 | +0,05 | 3 |
| V23 | 19 | 3 | -7,25 | -0,76 | 0 |
| V24 | 20 | 1 | -4,54 | -0,45 | 0 |

- V14, V25 ve V26'da kapanmış işlem yok.
- Dikkat çeken: Sakin nöbet, hiçbir eşik aşılmadı. Kapanış nedenleri: iz_suren_%1 8, zaman_siniri 3.
  V07 yine 4'te 4 kaybetti (WLD, FF, STX, NIGHT; toplam -2,21 USDT, 20–44 dk tutma); V07 son 11 boşluksuz işleminin 11'ini kaybetti, boşluksuz 24 işlemde 1 kazanan.
  V22'nin 3 zaman_siniri çıkışı (≈2 saat): GRAM +0,37 (%+0,73), BTC +0,13 (%+0,26), CFX -0,24 (%-0,48). V22 boşluksuz 10 işlemde %+0,05 ile tek pozitif varyant; 30 işlem eşiğinin çok altında, sonuç çıkarmak için erken.
  30+ boşluksuz işlemi olan V05, V08 (rastgele kontrol), V11, V18, V19, V20'nin hepsi hâlâ negatif.
- Basit aile (V27–V34, ayrı defter, yukarıdaki sayılara dahil değil): E1/E2 pozisyonları değişmedi (son_gun 20805). Yatırılan tutar üzerinden giriş fiyatından beri brüt (son fiyatla): E1 %+5,51, E1-R (rastgele eş) %+5,15, E2 ve E2-K %+6,18 (yalnız BTC/ETH lotları; 60,29 USDT nakit ayrı). KT1, KT1-R, KT1b nakitte. KT5 bugünün 2. anında (02:26 UTC) QNT aldı; açıkta RENDER ve QNT, kalan 2 an bekliyor.

## 2026-12-21 21:35 (İstanbul) nöbet
- Lab durumu: ÇALIŞIYOR, ama 85 saatlik ağ kesintisinden yeni çıktı (aşağıda). Heartbeat 20 sn (18:35:26 UTC), 93 parite, 26 varyant, döngü medyan 21,5 ms / max 566 ms, devre dışı varyant ve bileşen hatası yok. Ağ süresi ilk kontrolde 5,7 sn idi, 18:37 UTC'de 0,7 sn'ye indi (normal). V01–V24'te 12 açık pozisyon (V05 1, V07 2, V08 1, V09 3, V11 1, V17 3, V22 1). Nöbet yeniden başlatma yapmadı; run.log'da 16 Aralık 21:28'den beri yeniden başlama yok.
- Boşluk: 2 YENİ BOŞLUK (gaps.jsonl 16 kayıt):
  - 18 Aralık 04:59–05:10 UTC, 11 dk.
  - 18 Aralık 05:12 – 21 Aralık 18:21 UTC, 85 saat 9 dk (İstanbul 18 Aralık 08:12 – 21 Aralık 21:21). Şimdiye kadarki en uzun boşluk.
  Hatalar DNS/ağ kaynaklı ("nodename nor servname provided", 110 kayıt; 4 zaman aşımı). Kesinti boyunca hatalar çoğunlukla saatte bir, kısa kümeler hâlinde geldi; bu, Mac'in uykuda olup ara ara kısa süre uyanmasıyla uyumlu (çıkarım, doğrulanmadı). 18 Aralık 07:35 ile bu nöbet arasında günlükte nöbet kaydı da yok.
- Son nöbetten beri kapanan: 12 işlem, 3 kazanan, -3,45 USDT, ort. %-0,57. Boşluksuz 5 işlem, 1 kazanan, +0,98 USDT, ort. %+0,39; boşluktan etkilenen 7 işlem, 2 kazanan, -4,44 USDT, ort. %-1,27.
- Toplam: 712 işlem, 139 kazanan, -39,06 USDT, ort. %-0,11. Boşluksuz 511 işlem, 48 kazanan, -108,73 USDT, ort. %-0,43. Boşluktan etkilenen 201 işlem, 91 kazanan, +69,68 USDT, ort. %+0,69.
- Varyant başına boşluksuz (işlem / kazanan / USDT / ort. %):

| Varyant | İşlem | Kazanan | USDT | Ort. % | Bu nöbette yeni |
|---|---|---|---|---|---|
| V01 | 2 | 0 | -1,43 | -1,43 | 0 |
| V02 | 1 | 0 | -1,57 | -3,14 | 0 |
| V03 | 2 | 0 | -1,67 | -1,67 | 0 |
| V04 | 1 | 0 | -0,10 | -0,20 | 0 |
| V05 | 33 | 4 | -7,09 | -0,43 | 0 |
| V06 | 11 | 1 | -2,94 | -0,54 | 0 |
| V07 | 24 | 1 | -8,49 | -0,71 | 0 |
| V08 | 47 | 0 | -6,45 | -0,27 | 1 |
| V09 | 11 | 2 | -4,33 | -0,79 | 0 |
| V10 | 1 | 0 | -0,10 | -0,20 | 0 |
| V11 | 33 | 4 | -6,89 | -0,42 | 0 |
| V12 | 11 | 1 | -2,94 | -0,54 | 0 |
| V13 | 1 | 0 | -0,70 | -1,40 | 0 |
| V15 | 27 | 3 | -8,04 | -0,60 | 1 |
| V16 | 27 | 3 | -7,79 | -0,58 | 1 |
| V17 | 13 | 7 | -0,23 | -0,03 | 0 |
| V18 | 44 | 2 | -9,59 | -0,44 | 0 |
| V19 | 83 | 3 | -13,64 | -0,33 | 0 |
| V20 | 83 | 3 | -13,64 | -0,33 | 0 |
| V21 | 5 | 3 | -0,72 | -0,29 | 0 |
| V22 | 10 | 6 | +0,27 | +0,05 | 0 |
| V23 | 20 | 4 | -6,04 | -0,60 | 1 |
| V24 | 21 | 1 | -4,61 | -0,44 | 1 |

- V14, V25 ve V26'da kapanmış işlem yok.
- Dikkat çeken: Üç pozisyon 85 saatlik boşluğu açık geçirdi ve veri dönünce zararla kapandı: V17 TIA -3,17 USDT (%-6,35), V09 GRAM -2,35 (%-4,71), V17 APT -0,20 (%-0,40). Stop ve süre sınırı bu sürede çalışamadı; strateji sonucu sayılmaz.
  Boşluğu açık geçiren üç pozisyon daha hâlâ açık: V07 TRX, V09 SOL, V17 PENDLE. Kapandıklarında "boşluktan etkilenen" sayılacaklar.
  Veri döndükten sonra açılıp kapanan 4 işlemin hiçbiri kazanmadı (-0,22 USDT); üçü aynı SKY girişi (V15, V16, V24).
  Nöbet kaybı -10 USDT eşiğinin altında. 30+ boşluksuz işlemi olan V05, V08 (rastgele kontrol), V11, V18, V19, V20'nin hepsi hâlâ negatif. Kesinti nedeniyle kullanıcıya bildirim gönderildi.
- Basit aile (V27–V34, ayrı defter, yukarıdaki sayılara dahil değil): Kesinti yüzünden 2 günlük karar kaçtı; 21 Aralık kararı 18:21 UTC'de, yaklaşık 18 saat gecikmeyle verildi (son_gun 20808). E1 ve E1-R pozisyonları değişmedi, E2 ve E2-K hedefleri güncellendi; KT1, KT1-R, KT1b nakitte. O kayıttaki, başlangıçtan beri getiri: E1 %+4,37, E1-R (rastgele eş) %+1,76, E2 ve E2-K %+3,24. Karşılaştırma: ALTUT-SEPET %+5,46, ALTUT-BTCETH %+8,27.
  KT5: RENDER ve QNT'nin 24 saatlik, QNT'nin 4 saatlik ölçümü kesinti yüzünden geç kapandı ("gec" işaretli; net RENDER %-4,47, QNT %+0,08); süreleri tutmadığı için değerlendirmede ayrı tutulmalı.

## 2026-12-21 23:35 (İstanbul) nöbet
- Lab durumu: ÇALIŞIYOR. Heartbeat 25 sn (20:35:12 UTC), 93 parite, 26 varyant, döngü medyan 21,7 ms / p95 24,4 ms / max 47,1 ms, ağ süresi 0,54 sn (normal). Devre dışı varyant ve bileşen hatası yok. V01–V24'te 11 açık pozisyon (V07 2, V09 1, V15 1, V17 1, V18 1, V21 2, V22 3). Nöbet yeniden başlatma yapmadı; run.log'da 16 Aralık 21:28'den beri yeniden başlama yok.
- Boşluk: YENİ BOŞLUK YOK (gaps.jsonl hâlâ 16 kayıt). errors.jsonl'e 18:21 UTC'den (85 saatlik kesintinin sonu) beri yeni hata yazılmadı.
- Son nöbetten beri kapanan: 66 işlem, 2 kazanan, -15,47 USDT, ort. %-0,47. Boşluksuz 64 işlem, 0 kazanan, -16,60 USDT, ort. %-0,52; boşluktan etkilenen 2 işlem, 2 kazanan, +1,12 USDT, ort. %+1,12 (V09 SOL +0,99 / %+1,99, V17 PENDLE +0,13 / %+0,26; ikisi de 85 saatlik boşluğu açık geçirmişti).
- Toplam: 778 işlem, 141 kazanan, -54,53 USDT, ort. %-0,14. Boşluksuz 575 işlem, 48 kazanan, -125,33 USDT, ort. %-0,44. Boşluktan etkilenen 203 işlem, 93 kazanan, +70,80 USDT, ort. %+0,70.
- Varyant başına boşluksuz (işlem / kazanan / USDT / ort. %):

| Varyant | İşlem | Kazanan | USDT | Ort. % | Bu nöbette yeni |
|---|---|---|---|---|---|
| V01 | 2 | 0 | -1,43 | -1,43 | 0 |
| V02 | 1 | 0 | -1,57 | -3,14 | 0 |
| V03 | 2 | 0 | -1,67 | -1,67 | 0 |
| V04 | 1 | 0 | -0,10 | -0,20 | 0 |
| V05 | 38 | 4 | -8,73 | -0,46 | 5 |
| V06 | 11 | 1 | -2,94 | -0,54 | 0 |
| V07 | 27 | 1 | -10,31 | -0,76 | 3 |
| V08 | 64 | 0 | -8,59 | -0,27 | 17 |
| V09 | 12 | 2 | -5,06 | -0,84 | 1 |
| V10 | 1 | 0 | -0,10 | -0,20 | 0 |
| V11 | 38 | 4 | -8,53 | -0,45 | 5 |
| V12 | 11 | 1 | -2,94 | -0,54 | 0 |
| V13 | 1 | 0 | -0,70 | -1,40 | 0 |
| V15 | 30 | 3 | -9,48 | -0,63 | 3 |
| V16 | 31 | 3 | -9,50 | -0,61 | 4 |
| V17 | 14 | 7 | -0,79 | -0,11 | 1 |
| V18 | 56 | 2 | -11,47 | -0,41 | 12 |
| V19 | 86 | 3 | -14,05 | -0,33 | 3 |
| V20 | 86 | 3 | -14,05 | -0,33 | 3 |
| V21 | 5 | 3 | -0,72 | -0,29 | 0 |
| V22 | 11 | 6 | +0,26 | +0,05 | 1 |
| V23 | 22 | 4 | -6,54 | -0,59 | 2 |
| V24 | 25 | 1 | -6,32 | -0,51 | 4 |

- V14, V25 ve V26'da kapanmış işlem yok.
- Dikkat çeken: **Nöbet kaybı -15,47 USDT, -10 USDT eşiğini aştı → kullanıcıya bildirim gönderildi.** Veri dönüşünden (18:21 UTC) sonraki 2 saatte 64 boşluksuz işlemin hiçbiri kazanmadı.
  Kaybın yarısından fazlası tek paritede: SKY 14 işlem, -8,11 USDT. Aynı SKY girişleri V05, V07, V11, V15, V16, V24'te eşzamanlı açılıp kapandı (aileler arası yüksek korelasyon); son tur "sikilasan_iz" ile %-1,84 / %-2,20 kapandı. İkinci yoğunluk BIANRENSHENG: 10 işlem, -1,48 USDT.
  V08 (rastgele kontrol) 17, V18 12 işlem açtı; çoğu "sinyal_bozuldu" ile 0–2 dk içinde kapandı (34 işlem, -4,42 USDT) — kısa ömürlü giriş-çıkış maliyeti.
  Çıkış nedenlerine göre: sinyal_bozuldu 34 / -4,42; ilerleme_yok 15 / -3,53; sikilasan_iz 5 / -4,96; iz_suren_%1 7 / -1,99; btc_sok_cikis 2 / -0,55.
  Boşluğu açık geçirenlerden V09 SOL ve V17 PENDLE kapandı (boşluktan etkilenen sayıldı); V07 TRX hâlâ açık.
  30+ boşluksuz işlemi olan V05, V08, V11, V15, V16, V18, V19, V20'nin hepsi negatif; pozitif ortalama eşiğini geçen varyant yok (V22 +%0,05 ama 11 işlem).
- Basit aile (V27–V34): basit_gunluk.jsonl 18:21 UTC'den beri değişmedi; yeni günlük karar yok.

## 2026-12-22 01:35 (İstanbul) nöbet
- Lab durumu: ÇALIŞIYOR. Heartbeat 23 sn (22:35:15 UTC), 93 parite, 26 varyant, döngü medyan 21,9 ms / p95 24,0 ms / max 26,6 ms, ağ süresi 0,42 sn (normal). Devre dışı varyant ve bileşen hatası yok. V01–V24'te 20 açık pozisyon (V05 1, V07 3, V09 3, V11 1, V15 1, V16 1, V17 3, V18 1, V21 3, V22 2, V24 1). Nöbet yeniden başlatma yapmadı; run.log'da 16 Aralık 21:28'den beri yeniden başlama yok.
- Boşluk: YENİ BOŞLUK YOK (gaps.jsonl hâlâ 16 kayıt). errors.jsonl'e 21 Aralık 18:21 UTC'den beri yeni hata yazılmadı.
- Son nöbetten beri kapanan (20:37–22:35 UTC): 46 işlem, 5 kazanan, -4,84 USDT, ort. %-0,21. Hepsi boşluksuz; boşluktan etkilenen yeni işlem yok.
- Toplam: 824 işlem, 146 kazanan, -59,36 USDT, ort. %-0,14. Boşluksuz 621 işlem, 53 kazanan, -130,17 USDT, ort. %-0,42. Boşluktan etkilenen 203 işlem, 93 kazanan, +70,80 USDT, ort. %+0,70.
- Varyant başına boşluksuz (işlem / kazanan / USDT / ort. %):

| Varyant | İşlem | Kazanan | USDT | Ort. % | Bu nöbette yeni |
|---|---|---|---|---|---|
| V01 | 2 | 0 | -1,43 | -1,43 | 0 |
| V02 | 1 | 0 | -1,57 | -3,14 | 0 |
| V03 | 2 | 0 | -1,67 | -1,67 | 0 |
| V04 | 1 | 0 | -0,10 | -0,20 | 0 |
| V05 | 40 | 4 | -8,94 | -0,45 | 2 |
| V06 | 12 | 1 | -3,11 | -0,52 | 1 |
| V07 | 27 | 1 | -10,31 | -0,76 | 0 |
| V08 | 74 | 0 | -9,81 | -0,27 | 10 |
| V09 | 13 | 2 | -5,90 | -0,91 | 1 |
| V10 | 1 | 0 | -0,10 | -0,20 | 0 |
| V11 | 40 | 4 | -8,75 | -0,44 | 2 |
| V12 | 12 | 1 | -3,11 | -0,52 | 1 |
| V13 | 1 | 0 | -0,70 | -1,40 | 0 |
| V15 | 34 | 3 | -9,87 | -0,58 | 4 |
| V16 | 34 | 3 | -9,69 | -0,57 | 3 |
| V17 | 14 | 7 | -0,79 | -0,11 | 0 |
| V18 | 69 | 3 | -12,70 | -0,37 | 13 |
| V19 | 86 | 3 | -14,05 | -0,33 | 0 |
| V20 | 86 | 3 | -14,05 | -0,33 | 0 |
| V21 | 7 | 5 | +0,33 | +0,09 | 2 |
| V22 | 15 | 8 | -0,81 | -0,11 | 4 |
| V23 | 22 | 4 | -6,54 | -0,59 | 0 |
| V24 | 28 | 1 | -6,51 | -0,46 | 3 |

- V14, V25 ve V26'da kapanmış işlem yok.
- Dikkat çeken: Önceki nöbete göre kayıp yavaşladı (-15,47 → -4,84 USDT); eşik aşılmadı, bildirim yok.
  Kazanan 5 işlemin 4'ü V21/V22 "orta_bant" çıkışı (+1,91 USDT; DOGE, INJ, TAO). V22 aynı nöbette iki "zaman_siniri" kaybı verdi: BTTC -1,35 USDT (%-2,69), AERO -0,59 (%-1,17), ikisi de ~2 saat tutuldu; V22 bu nedenle %+0,05'ten %-0,11'e döndü. V21 7 işlemde %+0,09 (örneklem çok küçük).
  V08 (rastgele kontrol) 10, V18 13 işlem; çoğu yine "sinyal_bozuldu"/"ilerleme_yok" ile kısa sürede kapandı. Çıkış nedenleri: sinyal_bozuldu 22 / -2,22; ilerleme_yok 15 / -1,41; zaman_siniri 2 / -1,93; orta_bant 4 / +1,91; basabas 2 / -0,33; iz_suren_%1 1 / -0,84 (V09 DCR).
  En sık parite FIL (7), JST (6), BIANRENSHENG (5). V07 TRX (85 saatlik boşluğu açık geçiren son pozisyon) hâlâ açık.
  30+ boşluksuz işlemi olan V05, V08, V11, V15, V16, V18, V19, V20'nin hepsi negatif; pozitif ortalama eşiğini geçen varyant yok.
- Basit aile (V27–V34): basit_gunluk.jsonl 21 Aralık 18:21 UTC'den beri değişmedi; yeni günlük karar yok.

## 2026-12-22 03:35 (İstanbul) nöbet
- Lab durumu: ÇALIŞIYOR. Heartbeat 25 sn (00:35:08 UTC), 93 parite, 26 varyant, döngü medyan 22,0 ms / p95 24,2 ms / max 30,9 ms, ağ süresi 0,57 sn (normal). Devre dışı varyant ve bileşen hatası yok. V01–V24'te 33 açık pozisyon (V01 1, V02 1, V03 1, V05 2, V06 2, V07 3, V08 1, V09 3, V11 2, V12 2, V13 1, V15 3, V16 3, V17 3, V18 1, V22 1, V24 3); BIANRENSHENG 11 varyantta aynı anda açık (seyrek işlem yapan V01, V02, V03, V13 dahil), FIL ve JST 6’şar varyantta. Nöbet yeniden başlatma yapmadı; run.log'da 16 Aralık 21:28'den beri yeniden başlama yok.
- Boşluk: YENİ BOŞLUK YOK (gaps.jsonl hâlâ 16 kayıt). errors.jsonl'e 21 Aralık 18:21 UTC'den beri yeni hata yazılmadı.
- Son nöbetten beri kapanan (22:35–00:27 UTC): 37 işlem, 7 kazanan, -3,83 USDT, ort. %-0,21. 36'sı boşluksuz; 1'i boşluktan etkilenen (V07 TRX, aşağıda).
- Toplam: 861 işlem, 153 kazanan, -63,20 USDT, ort. %-0,15. Boşluksuz 657 işlem, 60 kazanan, -133,63 USDT, ort. %-0,41. Boşluktan etkilenen 204 işlem, 93 kazanan, +70,43 USDT, ort. %+0,69.
- Varyant başına boşluksuz (işlem / kazanan / USDT / ort. %):

| Varyant | İşlem | Kazanan | USDT | Ort. % | Bu nöbette yeni |
|---|---|---|---|---|---|
| V01 | 2 | 0 | -1,43 | -1,43 | 0 |
| V02 | 1 | 0 | -1,57 | -3,14 | 0 |
| V03 | 2 | 0 | -1,67 | -1,67 | 0 |
| V04 | 1 | 0 | -0,10 | -0,20 | 0 |
| V05 | 43 | 4 | -9,12 | -0,42 | 3 |
| V06 | 12 | 1 | -3,11 | -0,52 | 0 |
| V07 | 27 | 1 | -10,31 | -0,76 | 0 |
| V08 | 81 | 0 | -10,70 | -0,26 | 7 |
| V09 | 17 | 3 | -7,25 | -0,85 | 4 |
| V10 | 1 | 0 | -0,10 | -0,20 | 0 |
| V11 | 43 | 4 | -8,93 | -0,42 | 3 |
| V12 | 12 | 1 | -3,11 | -0,52 | 0 |
| V13 | 1 | 0 | -0,70 | -1,40 | 0 |
| V15 | 36 | 3 | -10,01 | -0,56 | 2 |
| V16 | 36 | 3 | -9,83 | -0,55 | 2 |
| V17 | 17 | 9 | -0,69 | -0,08 | 3 |
| V18 | 74 | 5 | -12,85 | -0,35 | 5 |
| V19 | 86 | 3 | -14,05 | -0,33 | 0 |
| V20 | 86 | 3 | -14,05 | -0,33 | 0 |
| V21 | 10 | 6 | +0,05 | +0,01 | 3 |
| V22 | 17 | 9 | -0,92 | -0,11 | 2 |
| V23 | 22 | 4 | -6,54 | -0,59 | 0 |
| V24 | 30 | 1 | -6,65 | -0,44 | 2 |

- V14, V25 ve V26'da kapanmış işlem yok.
- Dikkat çeken: Kayıp yavaşlamaya devam etti (-15,47 → -4,84 → -3,83 USDT); eşik aşılmadı, bildirim yok.
  **V07 TRX kapandı:** 85 saatlik boşluğu açık geçiren son pozisyon ~150 saat tutulduktan sonra "iz_suren_%1" ile -0,37 USDT (%-0,74) kapandı; boşluktan etkilenen sayıldı. Artık boşluğu açık geçiren pozisyon kalmadı.
  En büyük kayıplar: V17 JASMY -0,86 (%-1,71, 5,5 saat), V09 KITE -0,77 (%-1,54), V09 SKY -0,46. En büyük kazanç V17 INJ +0,68 (%+1,36); V17 bu nöbette 3 işlemde 2 kazançla %-0,11'den %-0,08'e çıktı.
  Çıkış nedenleri: ilerleme_yok 15 / -1,40 (hiç kazanan yok); iz_suren_%1 8 / -1,61; sinyal_bozuldu 5 / -0,69; zaman_siniri 5 / -0,39; basabas 3 / 0,00; sikilasan_iz 1 / +0,26 (V18 FIL).
  En sık parite FIL (8), JST (5), SKY (4), TRX (3).
  30+ boşluksuz işlemi olan V05, V08, V11, V15, V16, V18, V19, V20, V24'ün hepsi negatif (V24 bu nöbette 30'a ulaştı, %-0,44); pozitif ortalama eşiğini geçen varyant yok. V21 10 işlemde %+0,01'e geriledi.
- Basit aile (V27–V34, ayrı defter, yukarıdaki sayılara dahil değil): 22 Aralık günlük kararı zamanında verildi (00:10 UTC, gecikme 0,1 dk, son_gun 20809, kaçan gün yok). Giriş/çıkış yok; KT1 kapısı kapalı (14 aday), KT1, KT1-R, KT1b nakitte. Başlangıçtan beri getiri: E1 %+3,39, E1-R (rastgele eş) %+1,48, E2 ve E2-K %+3,42. Karşılaştırma: ALTUT-SEPET %+5,42, ALTUT-BTCETH %+8,73.

## 2026-12-22 05:35 (İstanbul) nöbet
- Lab durumu: ÇALIŞIYOR. Heartbeat 17 sn (02:35:22 UTC), 93 parite, 26 varyant, döngü medyan 22,9 ms / p95 25,5 ms / max 42,1 ms, ağ süresi 0,41 sn (normal). Devre dışı varyant ve bileşen hatası yok. V01–V24'te 21 açık pozisyon (V02 1, V05 1, V07 3, V09 3, V11 1, V15 2, V16 2, V17 3, V18 1, V22 2, V24 2); JST 6, FIL 4 varyantta açık. V02 BIANRENSHENG'i hâlâ tutuyor. Nöbet yeniden başlatma yapmadı; run.log'da 16 Aralık 21:28'den beri yeniden başlama yok.
- Boşluk: YENİ BOŞLUK YOK (gaps.jsonl hâlâ 16 kayıt). errors.jsonl'e son nöbetten beri 1 hata yazıldı: 22 Aralık 01:48 UTC (04:48 İstanbul) tek seferlik "Connection reset by peer"; ardışık değil, boşluk oluşturmadı.
- Son nöbetten beri kapanan (00:50–02:25 UTC): 19 işlem, 11 kazanan, +24,30 USDT, ort. %+2,56. Hepsi boşluksuz.
- Toplam: 880 işlem, 164 kazanan, -38,90 USDT, ort. %-0,09. Boşluksuz 676 işlem, 71 kazanan, -109,33 USDT, ort. %-0,32. Boşluktan etkilenen 204 işlem, 93 kazanan, +70,43 USDT, ort. %+0,69 (değişmedi).
- Varyant başına boşluksuz (işlem / kazanan / USDT / ort. %):

| Varyant | İşlem | Kazanan | USDT | Ort. % | Bu nöbette yeni |
|---|---|---|---|---|---|
| V01 | 3 | 1 | +0,81 | +0,54 | 1 |
| V02 | 1 | 0 | -1,57 | -3,14 | 0 |
| V03 | 3 | 1 | +0,58 | +0,38 | 1 |
| V04 | 1 | 0 | -0,10 | -0,20 | 0 |
| V05 | 44 | 5 | -5,92 | -0,27 | 1 |
| V06 | 14 | 1 | -4,54 | -0,65 | 2 |
| V07 | 29 | 2 | -7,34 | -0,51 | 2 |
| V08 | 82 | 1 | -7,89 | -0,19 | 1 |
| V09 | 19 | 4 | -6,78 | -0,71 | 2 |
| V10 | 1 | 0 | -0,10 | -0,20 | 0 |
| V11 | 44 | 5 | -5,72 | -0,26 | 1 |
| V12 | 14 | 1 | -4,54 | -0,65 | 2 |
| V13 | 2 | 1 | +1,53 | +1,53 | 1 |
| V15 | 37 | 4 | -6,75 | -0,36 | 1 |
| V16 | 37 | 4 | -6,57 | -0,36 | 1 |
| V17 | 18 | 9 | -1,22 | -0,14 | 1 |
| V18 | 74 | 5 | -12,85 | -0,35 | 0 |
| V19 | 86 | 3 | -14,05 | -0,33 | 0 |
| V20 | 86 | 3 | -14,05 | -0,33 | 0 |
| V21 | 10 | 6 | +0,05 | +0,01 | 0 |
| V22 | 18 | 9 | -2,27 | -0,25 | 1 |
| V23 | 22 | 4 | -6,54 | -0,59 | 0 |
| V24 | 31 | 2 | -3,50 | -0,23 | 1 |

- V14, V25 ve V26'da kapanmış işlem yok.
- Dikkat çeken: **BIANRENSHENG kümesi.** 10 varyant (V01, V03, V05, V07, V08, V11, V13, V15, V16, V24) aynı pariteyi aynı yükselişte kapattı: toplam +28,69 USDT, işlem başı %+4,5 ile %+6,5, 2,2–6,6 saat tutuldu ("sikilasan_iz" 7, "iz_suren_%1" 3). Nöbetin tüm kârı bu tek olaydan; geri kalan 9 işlem -4,39 USDT. Bu tek bir parite hareketi olduğundan varyantlar arası bağımsız kanıt sayılmaz; V08 (rastgele kontrol) de aynı işlemden %+5,63 aldı.
  Diğerleri: V09 ONDO +1,11 (%+2,23, 40 dk); kayıplar V22 BTTC -1,35 (%-2,69, "zaman_siniri", 2 saat), V06/V12 WLD -0,85'er (%-1,70), V09 DOT -0,64, V06/V12 FIL -0,58'er, V17 NEAR -0,54. "ilerleme_yok" ve "sinyal_bozuldu" çıkışı bu nöbette hiç yok.
  Çıkış nedenleri: sikilasan_iz 11 / +18,28; iz_suren_%1 7 / +7,37; zaman_siniri 1 / -1,35.
  30+ boşluksuz işlemi olan V05, V08, V11, V15, V16, V18, V19, V20, V24'ün hepsi hâlâ negatif (en iyisi V08 %-0,19, V24 %-0,23); pozitif ortalama eşiğini geçen varyant yok. Nöbet kârlı olduğu için kayıp eşiği de aşılmadı; bildirim yok.
- Basit aile (V27–V34, ayrı defter): basit_gunluk.jsonl son kaydı 22 Aralık 00:10 UTC kararı (önceki nöbette yazıldı); yeni karar beklenmiyor, sonraki 23 Aralık 00:10 UTC.

## 2026-12-22 20:56 (İstanbul) nöbet
- Lab durumu: ÇALIŞIYOR (toparlandı). Heartbeat 25 sn (17:56:19 UTC), 93 parite, 26 varyant, döngü medyan 24,3 ms / p95 44,3 ms / max 330 ms, ağ süresi 0,50 sn. Devre dışı varyant ve bileşen hatası yok. V01–V24'te 21 açık pozisyon (V02 1, V05 2, V07 3, V09 3, V11 2, V15 2, V16 2, V17 3, V23 1, V24 2); JST ve ALGO 6'şar varyantta açık, V02 BIANRENSHENG'i hâlâ tutuyor. Nöbet yeniden başlatma yapmadı (heartbeat taze); run.log'da 16 Aralık 21:28'den beri yeniden başlama yok.
- Not: 05:35 nöbetinden sonraki planlı nöbetler kayda geçmedi; bu nöbet 16:35 UTC yerine 17:56 UTC'de çalıştı.
- Boşluk: **4 YENİ BOŞLUK** (gaps.jsonl 16 → 20 kayıt), hepsi DNS/ağ kaynaklı:
  - 22 Ara 03:55–04:39 UTC (06:55–07:39 İst.), 44 dk, 1 alış iptal; errors.jsonl'de ~260 ardışık "nodename nor servname" (DNS) hatası.
  - **22 Ara 05:03–17:13 UTC (08:03–20:13 İst.), 12 saat 10 dk.** Bu arada saatte yalnızca 1–2 DNS hatası yazılmış; 10 sn'lik döngüde beklenen ~4.400 hata yok → Mac büyük olasılıkla uykudaydı (süreç askıda, ara ara uyanıp ağ bulamadı).
  - 17:18–17:26 UTC (7 dk) ve 17:35–17:43 UTC (8 dk, 1 alış iptal): uyanmadan hemen sonra ağ dalgalandı (DNS, SSL el sıkışma zaman aşımı, "Connection refused"). 17:43:54 UTC'den beri hatasız.
- Son nöbetten beri kapanan (02:28–17:53 UTC): **35 işlem, 3 kazanan, -18,34 USDT, ort. %-1,05.** Bunun 22'si boşluktan etkilenen: 3 kazanan, -15,48 USDT, ort. %-1,41. Boşluksuz 13 işlem: 0 kazanan, -2,86 USDT, ort. %-0,44.
- Toplam: 915 işlem, 167 kazanan, -57,23 USDT, ort. %-0,13. Boşluksuz 689 işlem, 71 kazanan, -112,19 USDT, ort. %-0,33. Boşluktan etkilenen 226 işlem, 96 kazanan, +54,96 USDT, ort. %+0,49.
- Varyant başına boşluksuz (işlem / kazanan / USDT / ort. %):

| Varyant | İşlem | Kazanan | USDT | Ort. % | Bu nöbette yeni |
|---|---|---|---|---|---|
| V01 | 4 | 1 | +0,75 | +0,38 | 1 |
| V02 | 1 | 0 | -1,57 | -3,14 | 0 |
| V03 | 4 | 1 | +0,51 | +0,26 | 1 |
| V04 | 1 | 0 | -0,10 | -0,20 | 0 |
| V05 | 44 | 5 | -5,92 | -0,27 | 0 |
| V06 | 14 | 1 | -4,54 | -0,65 | 0 |
| V07 | 30 | 2 | -7,65 | -0,51 | 1 |
| V08 | 85 | 1 | -8,24 | -0,19 | 3 |
| V09 | 19 | 4 | -6,78 | -0,71 | 0 |
| V10 | 1 | 0 | -0,10 | -0,20 | 0 |
| V11 | 44 | 5 | -5,72 | -0,26 | 0 |
| V12 | 14 | 1 | -4,54 | -0,65 | 0 |
| V13 | 3 | 1 | +1,50 | +1,00 | 1 |
| V15 | 37 | 4 | -6,75 | -0,36 | 0 |
| V16 | 37 | 4 | -6,57 | -0,36 | 0 |
| V17 | 18 | 9 | -1,22 | -0,14 | 0 |
| V18 | 77 | 5 | -13,27 | -0,34 | 3 |
| V19 | 87 | 3 | -14,18 | -0,33 | 1 |
| V20 | 87 | 3 | -14,18 | -0,33 | 1 |
| V21 | 10 | 6 | +0,05 | +0,01 | 0 |
| V22 | 19 | 9 | -3,62 | -0,38 | 1 |
| V23 | 22 | 4 | -6,54 | -0,59 | 0 |
| V24 | 31 | 2 | -3,50 | -0,23 | 0 |

- V14, V25 ve V26'da kapanmış işlem yok.
- Dikkat çeken: **Nöbet kaybı -18,34 USDT, -10 USDT eşiğini aştı → bildirim gönderildi.** Kaybın -15,48 USDT'si boşluklardan:
  - 44 dk'lık sabah boşluğu: 03:28–03:40 UTC'de açılan BIANRENSHENG ve BCH pozisyonları (V01, V02, V03, V13) veri dönünce 04:39'da toplu kapandı: 7 işlem -7,00 USDT (%-1,56 ile %-2,86). FIL (V15, V16, V24) -0,55'er (%-1,09).
  - 12 saatlik boşluğu açık geçiren 7 pozisyon veri dönünce 17:13'te kapandı: V09 PENGU -1,22 (%-2,44), V18 AAVE -1,22 (%-2,44), V07 FET -1,15 (%-2,29), V17 BTC -0,65, V09 XLM -0,64, V07 PENDLE -0,21; V22 BTTC 17:16'da "zaman_siniri" -1,35 (%-2,69). V09 NEXO 17:26'da +0,20 ile kapandı.
  - Boşluksuz tarafta sorun yok: 13 işlemin 9'u uyanış sonrası 17:16–17:53'te V08/V18/V19/V20'nin 10 sn–3 dk'lık "sinyal_bozuldu" çıkışları (-0,11 ile -0,16 arası); en büyüğü V22 BTTC -1,35 (02:28–03:16, boşluktan önce).
  Çıkış nedenleri: iz_suren_%1 15 / -8,54; sinyal_bozuldu 12 / -3,90; zaman_siniri 4 / -3,02; ilerleme_yok 2 / -1,71; basabas 2 / -1,16.
  30+ boşluksuz işlemi olan V05, V07 (bu nöbette 30'a ulaştı, %-0,51), V08, V11, V15, V16, V18, V19, V20, V24'ün hepsi negatif; pozitif ortalama eşiğini geçen varyant yok.
  **Öneri (ana sohbet için):** Mac'in uykuya geçmesi lab'ın en büyük kesinti kaynağı olmaya devam ediyor (12–15 Ara 81 saat, 18–21 Ara 85 saat, 22 Ara 12 saat). `caffeinate -i` ya da Enerji ayarlarında "ekran kapalıyken uyumayı engelle" açılmalı. Nöbet bunu kendisi değiştirmedi.
- Basit aile (V27–V34, ayrı defter): son karar 22 Aralık 00:10 UTC (gecikme 0,1 dk); sonraki 23 Aralık 00:10 UTC. basit_kesinti.jsonl yeni 4 boşluğu kaydetti, iptal alış yok.

## 2026-12-23 02:32 (İstanbul) nöbet
- Lab durumu: ÇALIŞIYOR. Heartbeat 33 sn (22 Ara 23:32:09 UTC), 93 parite, 26 varyant, döngü medyan 26,4 ms / p95 34,4 ms / max 112 ms, ağ süresi 1,73 sn. Devre dışı varyant ve bileşen hatası yok. V01–V24'te 47 açık pozisyon (QNT 7 varyantta, SENT 8 varyantta, ONDO/STRK V15/V16/V24'te). Nöbet yeniden başlatma yapmadı (heartbeat taze); run.log'da 16 Aralık 21:28'den beri yeniden başlama yok. 23:xx UTC'de 3 "Connection reset" ve 1 zaman aşımı hatası var, boşluk oluşturmadı.
- Not: Bu nöbet 22:35 UTC yerine 23:32 UTC'de çalıştı; 17:56 UTC nöbetiyle arasındaki planlı nöbetler kayda geçmedi (kesinti canlıyken yakalanmadı).
- Boşluk: **4 YENİ BOŞLUK** (gaps.jsonl 20 → 24 kayıt), hepsi DNS ("nodename nor servname") kaynaklı:
  - 22 Ara 18:17–18:47 UTC (21:17–21:47 İst.), 30 dk; 18:48–18:50 (2 dk); 19:08–19:10 (2 dk).
  - **22 Ara 19:19–22:55 UTC (22:19–01:55 İst.), 3 saat 36 dk.** Bu sefer uyku değil: errors.jsonl'de saatte 360 DNS hatası (her 10 sn'de bir) → Mac uyanık, süreç çalışıyor ama internet/DNS yoktu. İptal alış yok.
- Son nöbetten beri kapanan (18:01–23:30 UTC): **76 işlem, 21 kazanan, +6,69 USDT, ort. %+0,18.** Bunun 28'i boşluktan etkilenen: 21 kazanan, +28,43 USDT, ort. %+2,03. Boşluksuz 48 işlem: 0 kazanan, -21,74 USDT, ort. %-0,91.
- Toplam: 991 işlem, 188 kazanan, -50,55 USDT, ort. %-0,10. Boşluksuz 737 işlem, 71 kazanan, -133,93 USDT, ort. %-0,36. Boşluktan etkilenen 254 işlem, 117 kazanan, +83,38 USDT, ort. %+0,66.
- Varyant başına boşluksuz (işlem / kazanan / USDT / ort. %):

| Varyant | İşlem | Kazanan | USDT | Ort. % | Bu nöbette yeni |
|---|---|---|---|---|---|
| V01 | 7 | 1 | -0,91 | -0,26 | 3 |
| V02 | 3 | 0 | -2,91 | -1,94 | 2 |
| V03 | 7 | 1 | -2,00 | -0,57 | 3 |
| V04 | 4 | 0 | -2,61 | -1,31 | 3 |
| V05 | 45 | 5 | -5,98 | -0,27 | 1 |
| V06 | 17 | 1 | -6,07 | -0,71 | 3 |
| V07 | 30 | 2 | -7,65 | -0,51 | 0 |
| V08 | 93 | 1 | -9,08 | -0,20 | 8 |
| V09 | 20 | 4 | -7,39 | -0,74 | 1 |
| V10 | 4 | 0 | -2,61 | -1,31 | 3 |
| V11 | 45 | 5 | -5,78 | -0,26 | 1 |
| V12 | 17 | 1 | -6,07 | -0,71 | 3 |
| V13 | 6 | 1 | -0,28 | -0,09 | 3 |
| V14 | 3 | 0 | -2,62 | -1,74 | 3 |
| V15 | 39 | 4 | -7,15 | -0,37 | 2 |
| V16 | 39 | 4 | -6,97 | -0,36 | 2 |
| V17 | 19 | 9 | -1,73 | -0,18 | 1 |
| V18 | 80 | 5 | -13,62 | -0,34 | 3 |
| V19 | 87 | 3 | -14,18 | -0,33 | 0 |
| V20 | 87 | 3 | -14,18 | -0,33 | 0 |
| V21 | 10 | 6 | +0,05 | +0,01 | 0 |
| V22 | 19 | 9 | -3,62 | -0,38 | 0 |
| V23 | 23 | 4 | -6,67 | -0,58 | 1 |
| V24 | 33 | 2 | -3,89 | -0,24 | 2 |

- V25 ve V26'da kapanmış işlem yok; V14 ilk işlemlerini kapattı (3, hepsi kayıp).
- Dikkat çeken: **Veri dönüşündeki ilk döngü girişleri.** 22:55:48 UTC'de veri dönünce 10–180 sn içinde açılan 28 boşluksuz pozisyonun hepsi kaybetti: -14,28 USDT, ort. %-1,02 (G0/G1/G2 girişleri; XRP ve SOL 9 varyantta, DOGE, NIGHT, JST, STRK, PUMP). Çoğu "ilerleme_yok" (30 dk) ve "iz_suren_%1" ile 23:11–23:29'da kapandı. Bu girişler teknik olarak boşluğun dışında olduğu için boşluksuz sayıldı; ama 3,6 saatlik veri kesintisinin hemen ardından gelen tek bir sıçramaya verilen tepki. Boşluksuz nöbet kaybının (-21,74) üçte ikisi bu kümeden. Ayrıca V03/V04/V10/V14 ZEC 23:26'da açıp 4 dk'da kapattı: 4 × ~-1,17 USDT (%-2,35).
  - Boşluğu açık geçiren pozisyonlar bu sefer kazandırdı: MON (V05/V11/V15/V16/V24, +1,72'şer, %+3,44), JST (aynı 5 varyant, 21 Ara'dan beri açık, +1,67–1,72, %+3,34–3,44), V09 TRUMP +2,69 (%+5,38), V07 ALGO +2,62 (%+5,24), V09 BCH +2,59, V09 ICP +2,48, V17 SHIB +1,81. Bunlar boşluktan etkilenen sayıldı; kanıt değeri yok.
  - Çıkış nedenleri: ilerleme_yok 18 / -10,70; sikilasan_iz 14 / +12,34; iz_suren_%1 15 / +8,28; basabas 17 / -0,69; sinyal_bozuldu 11 / -1,19; zaman_siniri 1 / -1,35 (V22 BTTC, %-2,69, yine).
  - 30+ boşluksuz işlemi olan V05, V07, V08, V11, V15, V16, V18, V19, V20, V24'ün hepsi negatif (en iyisi V08 %-0,20, V24 %-0,24); pozitif ortalama eşiği geçilmedi. Nöbet toplamı +6,69 USDT, kayıp eşiği aşılmadı; lab şu an veri alıyor → bildirim yok.
  - **Öneri (ana sohbet için):** (1) Uzun boşluktan sonra ilk birkaç döngüde yeni girişi bekletmek (ısınma) bir sonraki varyant kuşağı için değerlendirilebilir — kayıtlı varyantlar değiştirilmeden, yeni varyant olarak. (2) Bu kesinti uyku değil ağ kaynaklıydı; Mac'in Wi-Fi/DNS bağlantısı da kontrol edilmeli. Nöbet bunları kendisi değiştirmedi.
- Basit aile (V27–V34, ayrı defter): son karar 22 Aralık 00:10 UTC; sonraki 23 Aralık 00:10 UTC (henüz gelmedi). basit_kesinti.jsonl yeni boşlukları kaydetti, iptal alış yok.

## 2026-12-29 22:45 (İstanbul) nöbet
- Lab durumu: ÇALIŞIYOR (az önce toparlandı). Heartbeat 3 sn (19:42:33 UTC), 93 parite, 26 varyant, döngü medyan 26,2 ms / p95 32,7 ms / max 357 ms, ağ süresi 0,29 sn. Devre dışı varyant ve bileşen hatası yok. 7 açık pozisyon: V01 TRX, V07 JST/MON/ALGO, V09 SUN, V13 TRX, V17 BTTC. Veri 19:39:03 UTC'de döndü, son DNS hatası 19:38:53 UTC. Nöbet yeniden başlatma yapmadı (heartbeat taze); run.log'da 16 Aralık 21:28'den beri yeniden başlama yok.
- Not: 23 Ara 02:32 nöbetinden sonraki planlı nöbetler (6,8 gün) kayda geçmedi; bu nöbet 18:35 UTC yerine 19:42 UTC'de çalıştı. Ana sohbet bugün sunucu kurulumu (systemd, Oracle rehberi) ekledi; lab hâlâ Mac'te çalışıyor.
- Boşluk: **2 YENİ, ÇOK UZUN BOŞLUK** (gaps.jsonl 24 → 26 kayıt):
  - **23 Ara 00:26 – 28 Ara 18:32 UTC (03:26 İst. – 21:32 İst.), 138,1 saat (5,8 gün).**
  - 28 Ara 18:32:33–18:32:44 arasında yalnızca 11 sn veri geldi, ardından **28 Ara 18:32 – 29 Ara 19:39 UTC, 25,1 saat** daha boşluk.
  - errors.jsonl: 23 Ara'da 1.130 DNS ("nodename nor servname") hatası (≈3 saat kesintisiz ağ yok), 24–29 Ara arası günde yalnızca 24–54 hata → Mac büyük olasılıkla ağ koptuktan sonra uykuya geçti ve günlerce uyudu. İptal alış yok (basit ailede 1).
  - Lab toplamda 22 Ara 22:55'ten bu yana yalnızca ~1,5 saat veri aldı.
- Son nöbetten beri kapanan (22 Ara 23:36 – 29 Ara 19:41 UTC): **79 işlem, 13 kazanan, -29,26 USDT, ort. %-0,74.** Boşluksuz 55 işlem: 1 kazanan, -29,29 USDT, ort. %-1,07. Boşluktan etkilenen 24 işlem: 12 kazanan, +0,03 USDT, ort. %0,00.
- Toplam: 1.070 işlem, 201 kazanan, -79,81 USDT, ort. %-0,15. Boşluksuz 792 işlem, 72 kazanan, -163,22 USDT, ort. %-0,41. Boşluktan etkilenen 278 işlem, 129 kazanan, +83,41 USDT, ort. %+0,60.
- Varyant başına boşluksuz (işlem / kazanan / USDT / ort. %):

| Varyant | İşlem | Kazanan | USDT | Ort. % | Bu nöbette yeni |
|---|---|---|---|---|---|
| V01 | 12 | 1 | -3,17 | -0,53 | 5 |
| V02 | 5 | 0 | -4,61 | -1,84 | 2 |
| V03 | 12 | 2 | -4,76 | -0,79 | 5 |
| V04 | 7 | 0 | -3,87 | -1,10 | 3 |
| V05 | 47 | 5 | -7,79 | -0,33 | 2 |
| V06 | 18 | 1 | -6,53 | -0,73 | 1 |
| V07 | 32 | 2 | -8,44 | -0,53 | 2 |
| V08 | 97 | 1 | -10,69 | -0,22 | 4 |
| V09 | 23 | 4 | -8,90 | -0,77 | 3 |
| V10 | 7 | 0 | -3,87 | -1,10 | 3 |
| V11 | 48 | 5 | -7,84 | -0,33 | 3 |
| V12 | 18 | 1 | -6,53 | -0,73 | 1 |
| V13 | 11 | 1 | -2,67 | -0,49 | 5 |
| V14 | 6 | 0 | -3,95 | -1,32 | 3 |
| V15 | 41 | 4 | -8,81 | -0,43 | 2 |
| V16 | 42 | 4 | -8,90 | -0,42 | 3 |
| V17 | 21 | 9 | -2,61 | -0,25 | 2 |
| V18 | 83 | 5 | -14,83 | -0,36 | 3 |
| V19 | 87 | 3 | -14,18 | -0,33 | 0 |
| V20 | 87 | 3 | -14,18 | -0,33 | 0 |
| V21 | 10 | 6 | +0,05 | +0,01 | 0 |
| V22 | 19 | 9 | -3,62 | -0,38 | 0 |
| V23 | 23 | 4 | -6,67 | -0,58 | 0 |
| V24 | 36 | 2 | -5,83 | -0,32 | 3 |

- V25 ve V26'da kapanmış işlem yok.
- Dikkat çeken: **Nöbet kaybı -29,26 USDT, -10 USDT eşiğini aştı → bildirim gönderildi.**
  - Boşluksuz kaybın neredeyse tamamı (54 işlem, -29,19 USDT) önceki nöbette işaret edilen kümenin devamı: 22 Ara 22:55'te 3,6 saatlik boşluktan dönüşün ardından 22:55–00:12 UTC'de açılan girişler 23:36–00:25 UTC'de kapandı; 1 kazanan (V03 TRUMP +0,10). Öne çıkanlar: ONDO 5 varyantta -0,97/-1,03 (%-1,94/-2,07, sikilasan_iz), DOGE V03/V04/V10/V14 -0,83/-0,86 (%-1,67/-1,73), QNT 8 varyantta -0,35 ile -0,65, ZEC felaket_stop V02 -1,35 (%-2,70) ve V03 -1,46 (%-2,93). Kalan tek boşluksuz işlem bugün 19:41'de V08 SOL -0,10 (%-0,20, 10 sn sinyal_bozuldu).
  - Boşluktan etkilenen 24 işlem başa baş (+0,03), ama dağılım geniş: V17 KAIA -5,05 (%-10,09), V17 PEPE -3,61 (%-7,22), V09 LTC -3,25 (%-6,51), V02 TRUMP -2,26 (%-4,52, felaket_stop), V07 WLD -1,97 (%-3,94); karşı tarafta 28 Ara'daki 11 sn'lik veri penceresinde açılıp 25 saatlik boşluğu açık geçiren JST (V05/V11/V15/V16/V24) +2,42/+2,51 (%+4,84/+5,02, zaman_siniri). Kanıt değeri yok.
  - Çıkış nedenleri: iz_suren_%1 24 / -18,98; sikilasan_iz 12 / -9,80; ilerleme_yok 21 / -8,84; felaket_stop 3 / -5,07; zaman_siniri 10 / +13,89; btc_sok_cikis 4 / -0,37; basabas 4 / +0,02; sinyal_bozuldu 1 / -0,10.
  - 30+ boşluksuz işlemi olan V05, V07, V08, V11, V15, V16, V18, V19, V20, V24'ün hepsi negatif (en iyisi V08 %-0,22); pozitif ortalama eşiği geçilmedi.
  - **Öneri (ana sohbet için):** (1) Mac uykusu + ağ kesintisi lab'ı bu hafta neredeyse tamamen durdurdu (7 günde ~1,5 saat veri); sunucuya taşıma ya da `caffeinate -i` öncelikli. (2) Uzun boşluk sonrası ilk girişler iki nöbettir sistematik kaybettiriyor (boşluksuz 82 işlemde -43,5 USDT civarı); ısınma kuralı yeni varyant olarak değerlendirilebilir. Nöbet hiçbir şeyi değiştirmedi.
- Basit aile (V27–V34, ayrı defter): son karar 29 Ara 19:39 UTC, 1.169 dk gecikmeli (veri dönünce); kaçan gün 0. basit_kesinti.jsonl iki uzun boşluğu kaydetti, 1 alış iptal.

## 2026-12-29 23:20 (İstanbul) — Oracle Cloud'a taşıma
- Oracle Always Free hesabı (alpayatlas, ana bölge Stockholm). Sunucu atlas-lab: VM.Standard.E2.1.Micro (Always Free), Ubuntu 24.04, ephemeral genel IP.
  cloud-init sunucu/kur.sh'yi çalıştırır: lab systemd hizmeti (Restart=always), saatlik `canli-veri` dalı eşitlemesi (deploy key, yalnız bu depo).
- Hesap hep ücretsiz: yükseltme yok, yalnız Always Free kaynak, 1 USD bütçe uyarısı.
- Sunucuda lab TAZE başlıyor (Mac'teki açık kağıt pozisyonları taşınmadı; V25 Sadık ATLAS ~8 gün yeniden ısınır). Mac lab'ı doğrulamaya kadar yedek.
- Zamanlanmış görevler: "ATLAS bulut nöbeti" (2 saatte bir, :27 UTC, Mac gerektirmez), "ATLAS geliştirme koordinatörü" (01:17/09:17/23:17 İstanbul, sahip onayıyla).
- Açık: ilk eşitleme 21:07 UTC'de doğrulanacak; TradingView'ın veri merkezi IP'sine yanıtı görülecek.

## 2026-12-29 23:27 (İstanbul) bulut nöbeti
- İlk bulut nöbeti. `canli-veri` dalı **henüz yok** (uzak dallar: main, uretim). Sunucudan hiç eşitleme gelmedi; heartbeat, işlem ve hata dosyaları okunamadı → bu nöbette özet yok.
- Beklenen durum: kur.sh son değişikliği 20:26 UTC'de main'e girdi; sunucu kurulumu sürüyor, ilk eşitleme en erken 21:07 UTC (sonra saat başı :07). Alarm sayılmadı, bildirim yok.
- Sonraki nöbet (22:27 UTC) dalı yine bulamazsa: kurulum/eşitleme (deploy key, esitle.sh, systemd zamanlayıcı) kontrol edilmeli; 3 saat dolunca bildirim.
- Nöbet hiçbir şeyi değiştirmedi.

## 2026-12-29 23:35 (İstanbul) nöbet
- Lab durumu (Mac): ÇALIŞIYOR. Heartbeat 6 sn (20:35:24 UTC), 93 parite, 26 varyant, döngü medyan 25,1 ms / p95 42,2 ms / max 680 ms, ağ süresi 0,60 sn. Devre dışı varyant ve bileşen hatası yok. run.log'da 16 Ara 21:28'den beri yeniden başlama yok; nöbet yeniden başlatma yapmadı. errors.jsonl'deki son kayıt hâlâ 19:38:53 UTC DNS hatası, o zamandan beri yeni hata yok.
- 32 açık kağıt pozisyon (14 varyantta): V01 TRX; V05/V11 ALGO, LUNC, JST; V07 JST, TRX, SUN; V09 SUN, LTC, AVAX; V13 TRX; V15/V16/V24 ALGO, TRX, LUNC; V17 BTTC, DASH, ETHFI; V18 STRK; V19/V20 JST; V23 JST, NIGHT, DASH.
- Boşluk: yeni yok (gaps.jsonl 26 kayıt, son boşluk 29 Ara 19:39 UTC'de kapandı). İptal edilen alış yok.
- Son nöbetten beri kapanan (19:45–20:35 UTC): **31 işlem, 1 kazanan, +1,67 USDT, ort. %+0,11.** Boşluksuz 30 işlem: 0 kazanan, -4,26 USDT, ort. %-0,28. Boşluktan etkilenen 1 işlem: V07 MON +5,93 USDT (%+11,87, iz_suren_%1). Bu işlem 23 Ara 00:24'te açılmıştı ve 6,8 günlük boşluğu açık pozisyonla geçirdi; kanıt değeri yok.
- Toplam: 1.101 işlem, 202 kazanan, -78,14 USDT, ort. %-0,14. Boşluksuz 823 işlem, 72 kazanan, -168,05 USDT, ort. %-0,41. Boşluktan etkilenen 278 işlem, 130 kazanan, +89,91 USDT, ort. %+0,65.
- Varyant başına boşluksuz (işlem / kazanan / USDT / ort. %; son sütun bu nöbette kapanan tüm işlemler):

| Varyant | İşlem | Kazanan | USDT | Ort. % | Bu nöbette yeni |
|---|---|---|---|---|---|
| V01 | 12 | 1 | -3,17 | -0,53 | 0 |
| V02 | 5 | 0 | -4,61 | -1,84 | 0 |
| V03 | 12 | 2 | -4,76 | -0,79 | 0 |
| V04 | 7 | 0 | -3,87 | -1,10 | 0 |
| V05 | 49 | 5 | -7,91 | -0,32 | 2 |
| V06 | 18 | 1 | -6,53 | -0,73 | 0 |
| V07 | 33 | 2 | -8,98 | -0,54 | 2 (1'i boşluklu) |
| V08 | 102 | 1 | -11,35 | -0,22 | 5 |
| V09 | 23 | 4 | -8,90 | -0,77 | 0 |
| V10 | 7 | 0 | -3,87 | -1,10 | 0 |
| V11 | 50 | 5 | -7,96 | -0,32 | 2 |
| V12 | 18 | 1 | -6,53 | -0,73 | 0 |
| V13 | 11 | 1 | -2,67 | -0,49 | 0 |
| V14 | 6 | 0 | -3,95 | -1,32 | 0 |
| V15 | 43 | 4 | -9,02 | -0,42 | 2 |
| V16 | 44 | 4 | -9,10 | -0,41 | 2 |
| V17 | 21 | 9 | -2,61 | -0,25 | 0 |
| V18 | 88 | 5 | -15,99 | -0,36 | 4 |
| V19 | 92 | 3 | -15,00 | -0,33 | 5 |
| V20 | 92 | 3 | -15,00 | -0,33 | 5 |
| V21 | 10 | 6 | +0,05 | +0,01 | 0 |
| V22 | 19 | 9 | -3,62 | -0,38 | 0 |
| V23 | 23 | 4 | -6,67 | -0,58 | 0 |
| V24 | 38 | 2 | -6,03 | -0,32 | 2 |

- V25 ve V26'da kapanmış işlem yok.
- Dikkat çeken:
  - Boşluksuz 30 yeni işlemin 19'u `sinyal_bozuldu` çıkışı: 10–60 sn içinde kapandı, tanesi -0,11 ile -0,21 USDT arası (%-0,22 ile %-0,41), toplam -2,88 USDT. Bunlar V08, V18, V19 ve V20'de; bir çıkış bir giriş maliyetini tam olarak kaybettiriyor. V19 ile V20 bu nöbette de birebir aynı işlemleri yaptı (DASH, FIL, NIGHT).
  - Diğer çıkışlar: ilerleme_yok 5 / -0,66 (TRX, V05/V11/V15/V16/V24); basabas 5 / -0,19 (WIF); iz_suren_%1 1 / -0,54 (V07 ALGO %-1,08).
  - 30+ boşluksuz işlemi olan V05, V07, V08, V11, V15, V16, V18, V19, V20 ve V24'ün hepsi negatif (en iyisi V08 %-0,22). Pozitif ortalama eşiği geçilmedi.
  - Bildirim eşiklerinin hiçbiri tetiklenmedi: veri akıyor, nöbet sonucu +1,67 USDT, pozitif varyant yok.
- Nöbet hiçbir şeyi değiştirmedi; data/canli/ altına trades, gaps, state ve heartbeat dosyaları kopyalandı.

## 2026-12-30 01:35 (İstanbul) — koordinatör: K8 P1 teori notu
- docs/arastirma/p1_teori.md: 11 sinyalin mekanizması, literatür (Liu-Tsyvinski-Wu 2022, Fieberg ve diğ. CTREND, Bianchi ve diğ. 2022, Zaremba ve diğ. 2021, oynaklık üzerine çelişkili 3 çalışma) ve önceden mühürlenmiş işaret tablosu. kesit.jsonl okunmadı (canli-veri dalı hâlâ yok).
- Güç hesabı: 28 günde eşiği geçmek için ortalama IC 1g ≥ 0,09, 3g ≥ 0,16, 7g ≥ 0,24 gerekiyor; literatürdeki IC'ler ~0,03–0,08. Önceden tahmin: 28 günde hiçbir sınama geçmez; 7g'de geçen tek sonuç küçük örneklemli Newey-West yüzünden önce yanlış pozitif sayılmalı.
- Alan riski [doğrulanmadı]: 00:10 UTC'de TV `change` ve `volume` gün açılışından ölçülüyorsa ters_1g ≈ son 10 dk, hacim_artisi ≈ ilk 10 dk hacmi ölçer. Kayıt değişmedi; doğrulama PLAN K10'a eklendi. Sıradaki: K9.

## 2026-12-30 01:27 (İstanbul) bulut nöbeti
- `canli-veri` dalı **hâlâ yok** (uzak dallar: main, uretim, taslak/yarim-isler). Sunucudan eşitleme gelmedi; heartbeat, işlem, boşluk, hata ve basit aile dosyaları okunamadı → bu nöbette de özet yok, yeni kapanan işlem sayılamadı.
- Süre: ilk beklenen eşitleme 21:07 UTC idi, şimdi 22:27 UTC (~1 sa 20 dk gecikme). 3 saat eşiği dolmadı; bildirim yok. `uretim` dalı 21:17 UTC'de ilerledi (teşhis + güncelleme sonrası hemen eşitleme), yani sunucu tarafı hâlâ kuruluyor/düzeltiliyor olabilir.
- Olası neden [doğrulanmadı]: deploy key GitHub'a eklenmemiş ya da yazma izni verilmemiş olabilir (sunucu/README.md adım 6). Bulut ortamından depo anahtar listesi okunamıyor (vekil 403), sunucuya erişim yok.
- Sonraki nöbet (00:27 UTC) dalı yine bulamazsa 3 saat aşılmış sayılır → bildirim gönderilir.
- Nöbet hiçbir şeyi değiştirmedi.

## 2026-12-30 01:35 (İstanbul) nöbet
- Lab durumu (Mac): ÇALIŞIYOR. Heartbeat 13 sn (22:35:28 UTC), 93 parite, 26 varyant, döngü medyan 25,8 ms / p95 30,2 ms / max 99 ms, ağ süresi 0,73 sn. Devre dışı varyant ve bileşen hatası yok. run.log'da 16 Ara 21:28'den beri yeniden başlama yok; nöbet yeniden başlatma yapmadı. errors.jsonl'deki son kayıt hâlâ 29 Ara 19:38:53 UTC DNS hatası.
- 42 açık kağıt pozisyon (21 varyantta). WIF 9 varyantta açık (V01, V02, V04, V06, V10, V12, V13, V14, V24); NEAR 7 varyantta (V05, V08, V11, V15, V16, V18, V24).
- Boşluk: yeni yok (gaps.jsonl 26 kayıt, son boşluk 29 Ara 19:39 UTC'de kapandı). İptal edilen alış yok.
- Son nöbetten beri kapanan (20:37–22:35 UTC): **73 işlem, 12 kazanan, -8,73 USDT, ort. %-0,24.** Hepsi boşluksuz.
- Toplam: 1.174 işlem, 214 kazanan, -86,87 USDT, ort. %-0,15. Boşluksuz 895 işlem, 84 kazanan, -176,22 USDT, ort. %-0,39. Boşluktan etkilenen 279 işlem, 130 kazanan, +89,35 USDT, ort. %+0,64 (sınır dahil kesişim; önceki nöbette 278 görünen sayı sınır yorumundan, yeni işlemlerden değil).
- Varyant başına boşluksuz (işlem / kazanan / USDT / ort. %; son sütun bu nöbette kapanan):

| Varyant | İşlem | Kazanan | USDT | Ort. % | Bu nöbette yeni |
|---|---|---|---|---|---|
| V01 | 13 | 1 | -3,40 | -0,52 | 1 |
| V02 | 5 | 0 | -4,61 | -1,84 | 0 |
| V03 | 13 | 2 | -4,82 | -0,74 | 1 |
| V04 | 7 | 0 | -3,87 | -1,10 | 0 |
| V05 | 52 | 7 | -7,98 | -0,31 | 3 |
| V06 | 20 | 1 | -6,64 | -0,66 | 2 |
| V07 | 33 | 2 | -8,98 | -0,54 | 0 |
| V08 | 116 | 1 | -13,20 | -0,23 | 14 |
| V09 | 23 | 4 | -8,90 | -0,77 | 0 |
| V10 | 7 | 0 | -3,87 | -1,10 | 0 |
| V11 | 53 | 7 | -8,03 | -0,30 | 3 |
| V12 | 20 | 1 | -6,64 | -0,66 | 2 |
| V13 | 11 | 1 | -2,67 | -0,49 | 0 |
| V14 | 6 | 0 | -3,95 | -1,32 | 0 |
| V15 | 47 | 6 | -9,12 | -0,39 | 4 |
| V16 | 48 | 6 | -9,21 | -0,38 | 4 |
| V17 | 23 | 10 | -2,67 | -0,23 | 2 |
| V18 | 99 | 5 | -17,81 | -0,36 | 12 |
| V19 | 102 | 3 | -16,43 | -0,32 | 10 |
| V20 | 102 | 3 | -16,43 | -0,32 | 10 |
| V21 | 10 | 6 | +0,05 | +0,01 | 0 |
| V22 | 19 | 9 | -3,62 | -0,38 | 0 |
| V23 | 24 | 5 | -6,63 | -0,55 | 1 |
| V24 | 42 | 4 | -6,79 | -0,32 | 4 |

- V25 ve V26'da kapanmış işlem yok.
- Dikkat çeken:
  - `sinyal_bozuldu` yine baskın: 73 yeni işlemin 42'si, toplam -5,88 USDT (nöbet kaybının %67'si). Tümü V08 (13), V18 (11), V19 (9), V20 (9); dakikalar içinde kapanıp giriş/çıkış maliyetini kaybettiriyor. V08 artık 116 işlemde yalnızca 1 kazanan.
  - V19 ile V20 bu nöbette de birebir aynı 10 işlemi yaptı; iki varyant pratikte tek deneme. Deflated Sharpe'ta deneme sayısı yorumlanırken dikkate alınmalı.
  - Diğer çıkışlar: basabas 25 / -0,56; iz_suren_%1 3 / -0,28; sikilasan_iz 2 / -1,73 (V18 STRK %-1,84, V24 ALGO %-1,61, nöbetin en büyük iki kaybı); ilerleme_yok 1 / -0,28.
  - 30+ boşluksuz işlemi olan 10 varyantın (V05, V07, V08, V11, V15, V16, V18, V19, V20, V24) hepsi negatif; en iyisi V08 %-0,23. Pozitif ortalama eşiği geçilmedi.
  - Bildirim eşiklerinin hiçbiri tetiklenmedi: veri akıyor, nöbet sonucu -8,73 USDT (-10 USDT kayıp eşiğine ulaşmadı), pozitif varyant yok.
- Nöbet hiçbir şeyi değiştirmedi; data/canli/ altına trades, gaps, state ve heartbeat dosyaları kopyalandı.

## 2026-12-30 03:27 (İstanbul) bulut nöbeti
- `canli-veri` dalı **hâlâ yok** (git ls-remote ve GitHub API: yalnız main, uretim, taslak/yarim-isler). İlk beklenen eşitleme 21:07 UTC idi, şimdi 00:27 UTC → **~3 sa 20 dk gecikme, 3 saat eşiği aşıldı → sahibe bildirim gönderildi.**
- Heartbeat, işlem, boşluk, hata ve basit aile dosyaları sunucudan okunamadı → sunucu lab'ı için özet ve yeni işlem sayısı yok. Mac lab'ının son özeti 01:35 nöbetinde (22:35 UTC; 1.174 işlem, -86,87 USDT).
- `uretim` dalının son commit'i 21:17 UTC (00:17 İstanbul); o zamandan beri sunucu tarafında görünür ilerleme yok. esitle.sh doğru dala (`canli-veri`, orphan) push etmeye çalışıyor; dal oluşmadığına göre push başarısız ya da esitle birimi hiç çalışmıyor.
- Olası neden [doğrulanmadı]: deploy key eklenmemiş/yazma izni yok (sunucu/README.md adım 6) ya da atlas-esitle zamanlayıcısı etkin değil. Teşhis: Oracle konsolu → Console history'de `ATLAS_TESHIS` satırları (`BIRIM esitle`, `LOG esitle`). Bulut ortamından deploy key listesi okunamıyor (vekil 403).
- Nöbet hiçbir şeyi değiştirmedi.

## 2026-12-30 03:35 (İstanbul) nöbet
- Lab durumu (Mac): ÇALIŞIYOR. Heartbeat 21 sn (00:35:11 UTC), 93 parite, 26 varyant, döngü medyan 25,9 ms / p95 28,9 ms / max 37 ms, ağ süresi 0,48 sn. Devre dışı varyant ve bileşen hatası yok. run.log'da 16 Ara 21:28'den beri yeniden başlama yok; nöbet yeniden başlatma yapmadı. errors.jsonl'deki son kayıt hâlâ 29 Ara 19:38:53 UTC DNS hatası.
- 35 açık kağıt pozisyon (20 varyantta). NEAR 6 varyantta (V01, V02, V03, V08, V13, V18), NIGHT 5'te (V05, V11, V15, V16, V24), TRX 4'te (V01, V07, V13, V22). Önceki nöbetteki WIF yığılması çözüldü (yalnız V02'de açık).
- Boşluk: yeni yok (gaps.jsonl 26 kayıt, son boşluk 29 Ara 19:39 UTC'de kapandı). İptal edilen alış yok.
- Son nöbetten beri kapanan (22:35–00:31 UTC): **52 işlem, 16 kazanan, -0,67 USDT, ort. %-0,03.** Bunlardan 1'i boşluktan etkilenen (V07 JST, giriş 23 Ara, +4,28 USDT); boşluksuz 51 işlem, 15 kazanan, -4,95 USDT.
- Toplam: 1.226 işlem, 230 kazanan, -87,54 USDT, ort. %-0,14. Boşluksuz 946 işlem, 99 kazanan, -181,18 USDT, ort. %-0,38. Boşluktan etkilenen 280 işlem, 131 kazanan, +93,63 USDT, ort. %+0,67 (sınır dahil kesişim).
- Varyant başına boşluksuz (işlem / kazanan / USDT / ort. %; son sütun bu nöbette kapanan, boşluklu dahil):

| Varyant | İşlem | Kazanan | USDT | Ort. % | Bu nöbette yeni |
|---|---|---|---|---|---|
| V01 | 14 | 2 | -3,33 | -0,48 | 1 |
| V02 | 5 | 0 | -4,61 | -1,84 | 0 |
| V03 | 14 | 3 | -4,80 | -0,69 | 1 |
| V04 | 8 | 0 | -4,01 | -1,00 | 1 |
| V05 | 55 | 9 | -8,74 | -0,32 | 3 |
| V06 | 21 | 1 | -6,78 | -0,65 | 1 |
| V07 | 33 | 2 | -8,98 | -0,54 | 1 |
| V08 | 121 | 1 | -13,95 | -0,23 | 5 |
| V09 | 24 | 4 | -9,05 | -0,75 | 1 |
| V10 | 8 | 0 | -4,01 | -1,00 | 1 |
| V11 | 56 | 9 | -8,79 | -0,31 | 3 |
| V12 | 21 | 1 | -6,78 | -0,65 | 1 |
| V13 | 13 | 2 | -2,75 | -0,42 | 2 |
| V14 | 7 | 0 | -4,09 | -1,17 | 1 |
| V15 | 52 | 7 | -10,42 | -0,40 | 5 |
| V16 | 53 | 7 | -10,50 | -0,40 | 5 |
| V17 | 24 | 11 | -1,87 | -0,16 | 1 |
| V18 | 102 | 5 | -19,06 | -0,37 | 3 |
| V19 | 105 | 3 | -16,76 | -0,32 | 3 |
| V20 | 105 | 3 | -16,76 | -0,32 | 3 |
| V21 | 10 | 6 | +0,05 | +0,01 | 0 |
| V22 | 19 | 9 | -3,62 | -0,38 | 0 |
| V23 | 28 | 7 | -5,94 | -0,42 | 4 |
| V24 | 48 | 7 | -5,62 | -0,23 | 6 |

- V25 ve V26'da kapanmış işlem yok.
- Dikkat çeken:
  - Sakin nöbet: kayıp önceki nöbetin (-8,73) çok altında. `sinyal_bozuldu` geriledi: 10 işlem / -1,36 USDT (önceki nöbette 42 / -5,88).
  - Çıkışlar: basabas 17 / -0,60; ilerleme_yok 12 / -2,74 (nöbetin en büyük kayıp kalemi); sikilasan_iz 7 / -0,89; iz_suren_%1 6 / +4,92 (bunun +4,28'i boşluktan etkilenen V07 JST, %+8,57).
  - En büyük kayıplar: MON `sikilasan_iz` V05, V11, V15, V16'da aynı işlem, her biri -0,77 USDT (%-1,54). En iyi boşluksuzlar: V24 WIF +1,82 (%+3,64), V23 STRK +1,15 (%+2,30).
  - V19 ile V20 yine birebir aynı 3 işlemi yaptı (pratikte tek deneme; Deflated Sharpe'ta dikkate alınmalı). V05/V11/V15/V16 de MON'da aynı işlemi paylaştı.
  - 30+ boşluksuz işlemi olan 10 varyantın (V05, V07, V08, V11, V15, V16, V18, V19, V20, V24) hepsi negatif; en iyileri V08 ve V24 %-0,23. Pozitif ortalama eşiği geçilmedi.
  - Bildirim eşiklerinin hiçbiri tetiklenmedi: veri akıyor, nöbet sonucu -0,67 USDT, pozitif varyant yok.
- Nöbet hiçbir şeyi değiştirmedi; data/canli/ altına trades, gaps, state ve heartbeat dosyaları kopyalandı.

## 2026-12-30 04:55 (İstanbul) — sunucu doğrulandı, Mac laboratuvarı durduruldu
- atlas-lab: 4,5 saattir hatasız; TradingView ve Binance açık verisi (HTTP 200) erişilebilir; veri akış gecikmesi ortanca ~137 ms; döngü 17 ms; bellek 263/952 MB.
- canli-veri dalı geliyor. Eşitleme 21:07-01:07 arası SSH ayarı yüzünden gidememişti (çalıştırmalar yerelde kayıtlıydı, kayıp yok).
- Mac lab'ı control/STOP ile durdu (01:49 UTC). Mac'teki eski nöbet görevi artık gereksiz; heartbeat eskimesi NORMAL, lab'ı yeniden başlatma.
- V01-V24 sunucuda 21:23 UTC'den beri emekli; önceki yarım saatten kalan açık kağıt pozisyonlar donuk, rapora alınmaz.
- P1 ilk günlük kesit 00:10 UTC'de zamanında alındı (93 parite). M1 sürüm 2 dağıtıldı; ilk sürüm 2 verisi bir sonraki :25'te.

## 2026-12-30 05:28 (İstanbul) bulut nöbeti
- Sağlık: atlas-lab ÇALIŞIYOR. `canli-veri` son commit 02:07 UTC (~23 dk önce), heartbeat 02:06:49 UTC; 93 parite, döngü medyan 15,2 ms / p95 19,4 ms, ağ 0,35 sn. Eşitleme 00:07, 01:07, 01:47, 01:58, 02:07'de geldi; düzenli.
- Hatalar: errors_son200.jsonl'de hata yok (tek satır bilgi: `sadik_isinma 139 goruntu`). TradingView engeli belirtisi yok. probe_binance: ping ve bookTicker HTTP 200.
- Boşluk: gaps.jsonl dalda yok → kayıtlı boşluk yok.
- İşlemler (sunucu): 16 işlem, 0 kazanan, -2,27 USDT, ort. %-0,28; hepsi boşluksuz, tümü 20:53–21:20 UTC arasında (V01-V24 21:23 UTC'de emekli edilmeden önce). Bu nöbette (00:35 UTC'den beri) **yeni kapanan işlem: 0.** Çıkışlar: sinyal_bozuldu 10 / -1,77; iz_suren_%1 1 / -0,45 (V17 AERO); basabas 5 / -0,05.
- Varyant başına (işlem / USDT / ort. %): V18 4 / -0,72 / -0,36; V19 2 / -0,28 / -0,28; V20 2 / -0,28 / -0,28 (V19 ile yine birebir aynı); V08 1 / -0,49 / -0,99; V17 1 / -0,45 / -0,91; V05, V11, V15, V16, V24 aynı ZEC işlemi, her biri -0,01 / -0,01; V23 1 / -0,01 / -0,03. V25-V26'da kapanmış işlem yok. Emekli varyantlardaki 22 donuk açık pozisyon rapora alınmadı.
- Basit aile (00:10 UTC günlük kaydı): KT1 kapısı KAPALI (15 aday, hedef 0) → KT1, KT1-R, KT1b pozisyonsuz, getiri %0. E1 kapısı açık: E1 250,89 USDT (+0,89 USDT, %+0,36), E1-R 251,27 (+1,27, %+0,51), E2 ve E2-K (BTC+ETH) 100,19 (+0,19, %+0,19). Karşılaştırma: ALTUT-SEPET %+0,59, ALTUT-BTCETH %+0,23 (tek gün; yorum yok).
- M1 (ms_deney): son kayıt 01:25 UTC (sürüm 1); sürüm 2'nin ilk kaydı 02:25 UTC'de alınacak, 03:07 eşitlemesiyle gelmeli.
- Bildirim eşiklerinin hiçbiri tetiklenmedi. Nöbet hiçbir şeyi değiştirmedi.

## 2026-12-30 07:27 (İstanbul) bulut nöbeti
- Sağlık: atlas-lab ÇALIŞIYOR. `canli-veri` son commit 04:07 UTC (~20 dk önce), heartbeat 04:06:49 UTC; 93 parite, döngü medyan 16,4 ms / p95 21,0 ms, ağ 0,17 sn. Eşitleme 03:07 ve 04:07'de düzenli geldi. Bileşen hatası yok.
- Hatalar: errors_son200.jsonl'de yeni hata yok (tek satır bilgi: `sadik_isinma 139 goruntu`). TradingView engeli belirtisi yok. probe_binance (01:57 UTC): ping ve bookTicker HTTP 200.
- Boşluk: gaps.jsonl dalda yok → kayıtlı boşluk yok.
- İşlemler: değişmedi — 16 işlem, 0 kazanan, -2,27 USDT, ort. %-0,28; hepsi boşluksuz ve emeklilik (21:23 UTC) öncesi. **Bu nöbette yeni kapanan işlem: 0.** Varyant başına tablo önceki nöbetle aynı.
- Basit aile (00:10 UTC günlük kaydı, yeni kayıt yok): KT1 kapısı KAPALI (15 aday) → KT1, KT1-R, KT1b pozisyonsuz, %0. E1 250,89 USDT (%+0,36), E1-R 251,27 (%+0,51), E2/E2-K 100,19 (%+0,19). Bir sonraki günlük kayıt 31 Ara 00:10 UTC.
- M1 (ms_deney): sürüm 2 kayıtları geldi (02:25 ve 03:25 UTC); veri gecikmesi ortanca ~141 ms.
- Bildirim eşiklerinin hiçbiri tetiklenmedi. Nöbet hiçbir şeyi değiştirmedi.

## 2026-12-30 09:27 (İstanbul) bulut nöbeti
- Sağlık: atlas-lab ÇALIŞIYOR. `canli-veri` son commit 06:07 UTC (~20 dk önce), heartbeat 06:06:49 UTC; 93 parite, döngü medyan 16,5 ms / p95 20,8 ms, ağ 0,27 sn. Eşitleme 05:07 ve 06:07'de düzenli geldi. Bileşen hatası yok.
- Hatalar: errors_son200.jsonl'de yeni hata yok (tek satır bilgi: `sadik_isinma 139 goruntu`). TradingView engeli belirtisi yok. probe_binance (01:57 UTC): ping ve bookTicker HTTP 200.
- Boşluk: gaps.jsonl dalda yok → kayıtlı boşluk yok.
- İşlemler: değişmedi — 16 işlem, 0 kazanan, -2,27 USDT, ort. %-0,28; hepsi boşluksuz ve emeklilik (21:23 UTC) öncesi. **Bu nöbette yeni kapanan işlem: 0.** V25-V26'da hâlâ kapanmış işlem yok.
- Basit aile (00:10 UTC günlük kaydı, yeni kayıt yok): KT1 kapısı KAPALI (15 aday) → KT1, KT1-R, KT1b pozisyonsuz, %0. E1 250,89 USDT (%+0,36), E1-R 251,27 (%+0,51), E2/E2-K 100,19 (%+0,19).
- basit_kt5.jsonl ilk kaydı geldi: ARB, 1 saat ufuk, brüt %-0,32, net %-0,73 (tek kayıt; yorum yok). kesit.jsonl 3 kayıt, M1 sürüm 2 kayıtları sürüyor (son 05:25 UTC, veri gecikmesi ortanca ~144 ms).
- Bildirim eşiklerinin hiçbiri tetiklenmedi. Nöbet hiçbir şeyi değiştirmedi.

## 2026-12-30 09:35 (İstanbul) koordinatör — K9 KT1 kapısının teorik bedeli
- docs/arastirma/kt1_kapi_teori.md yazıldı. Hesaplar yalnız sentetik rastgele yürüyüşten (lab/analiz/kapi_teori.py + test); geçmiş veriye ve sonuçlara bakılmadı.
- Tanım gereği: kapı açıldığında BTC dipten tam P(t−30)/P(dip) kadar yükselmiş olur. ≥ 14 gün süren kapanışlardan sonra bu medyan ~%15. Sert V'de 30 günlük düşüşün neredeyse tamamı kaçırılır.
- En büyük bedel bilgi kaybı: kapı günlerin ~%50'sinde kapalı. O günlerde KT1 ve KT1-R ikisi de boş kalıyor; 28 günlük pencere %14–20 olasılıkla hiç giriş görmüyor. Kapının değeri hiçbir yerde ölçülmüyor. Ölçüt (2), "düşüş ≤ ALTUT'un yarısı", becerisiz de %27–35 olasılıkla geçiliyor (okuma notu eklendi; ölçüt değişmedi).
- ÖNERİ: V35 KT1-A (kapısız) + V36 KT1-A-R, DENEMELER.md'de (canlı değil; deneme sayısı canlıya alınınca 67 → 69). Ana sohbet uygularsa uygulama notu orada. Bu çalıştırmada canlıya giden kod yok.

## 2026-12-30 11:27 (İstanbul) bulut nöbeti
- Sağlık: atlas-lab ÇALIŞIYOR. `canli-veri` son commit 08:07 UTC (~20 dk önce), heartbeat 08:06:49 UTC; 93 parite, döngü medyan 16,3 ms / p95 19,6 ms, ağ 0,17 sn. Eşitleme 07:07 ve 08:07'de düzenli geldi. Bileşen hatası yok.
- Hatalar: 1 yeni hata — 06:31:17 UTC `URLError: Temporary failure in name resolution` (DNS, tek seferlik; sonrasında heartbeat ve kayıtlar normal). TradingView engeli (403/429) belirtisi yok. gaps.jsonl dalda yok → kayıtlı boşluk yok.
- İşlemler: değişmedi — 16 işlem, 0 kazanan, -2,27 USDT, ort. %-0,28; hepsi boşluksuz ve emeklilik öncesi. **Bu nöbette yeni kapanan işlem: 0.**
- Basit aile (00:10 UTC günlük kaydı, yeni kayıt yok): KT1 kapısı KAPALI (15 aday) → KT1, KT1-R, KT1b pozisyonsuz, %0. E1 250,89 USDT (%+0,36), E1-R 251,27 (%+0,51), E2/E2-K 100,19 (%+0,19).
- basit_kt5.jsonl 2. kayıt: ARB 4 saat ufuk, brüt %+0,85, net %+0,54 (tek giriş; yorum yok). M1 sürüm 2 sürüyor (son 07:25 UTC, veri gecikmesi ortanca ~140 ms).
- Bildirim eşiklerinin hiçbiri tetiklenmedi. Nöbet hiçbir şeyi değiştirmedi.

## 2026-12-30 13:00 (İstanbul) — V35/V36 ve Y1 canlıya gönderildi
- V35 KT1-A (BTC kapısız) + V36 rastgele kontrol: sahip onayı; ilk karar 31 Aralık 00:10 UTC. V27-V34 eski kodla 60 günlük sentetik akışta birebir aynı.
- Y1: tüm Binance USDT paritelerinde en çok yükselen/düşen 10, saatlik ölçüm (yukselen.jsonl, canli-veri dalında). Toplam sınama 75.

## 2026-12-30 13:27 (İstanbul) bulut nöbeti
- Sağlık: atlas-lab ÇALIŞIYOR. `canli-veri` son commit 10:07 UTC (~20 dk önce), heartbeat 10:06:49 UTC; 93 parite, 26 varyant yüklü, döngü medyan 16,1 ms / p95 27,5 ms, ağ 0,20 sn. Eşitleme 09:07, 09:54 (V35/V36 + Y1 dağıtımı, guncelle.log 09:53:59) ve 10:07'de geldi.
- Hatalar: yeni hata yok (son kayıt hâlâ 06:31 UTC tek seferlik DNS hatası). TradingView engeli (403/429) belirtisi yok. probe_binance (09:54 UTC): ping ve bookTicker HTTP 200. gaps.jsonl dalda yok → kayıtlı boşluk yok.
- İşlemler: değişmedi — 16 işlem, 0 kazanan, -2,27 USDT, ort. %-0,28; hepsi boşluksuz ve emeklilik öncesi. **Bu nöbette yeni kapanan işlem: 0.** V25-V26'da hâlâ kapanmış işlem yok.
- Basit aile (00:10 UTC günlük kaydı, yeni kayıt yok): KT1 kapısı KAPALI (15 aday) → KT1, KT1-R, KT1b pozisyonsuz, %0. E1 250,89 USDT (%+0,36), E1-R 251,27 (%+0,51), E2/E2-K 100,19 (%+0,19). V35/V36 ilk karar 31 Ara 00:10 UTC.
- basit_kt5.jsonl 4 kayıt (2 yeni, 1 saat ufuk): BNB brüt %+0,17 / net %-0,07; ZEC brüt %-0,26 / net %-0,57 (yorum yok). yukselen.jsonl (Y1) henüz dalda yok; dağıtım 09:54'te, ilk ölçümün sonraki eşitlemelerde gelmesi beklenir. M1 sürüm 2 sürüyor (son 09:25 UTC, veri gecikmesi ortanca ~143 ms).
- Bildirim eşiklerinin hiçbiri tetiklenmedi. Nöbet hiçbir şeyi değiştirmedi.

## 2026-12-30 15:27 (İstanbul) bulut nöbeti
- Sağlık: atlas-lab ÇALIŞIYOR. `canli-veri` son commit 12:07 UTC (~20 dk önce), heartbeat 12:06:49 UTC; 93 parite, 26 varyant yüklü, döngü medyan 16,9 ms / p95 22,0 ms, ağ 0,15 sn. Eşitleme 11:07 ve 12:07'de düzenli geldi. Bileşen hatası yok.
- Hatalar: yeni hata yok (son kayıt hâlâ 06:31 UTC tek seferlik DNS hatası). TradingView engeli (403/429) belirtisi yok. gaps.jsonl dalda yok → kayıtlı boşluk yok.
- İşlemler: değişmedi — 16 işlem, 0 kazanan, -2,27 USDT, ort. %-0,28; hepsi boşluksuz ve emeklilik öncesi. **Bu nöbette yeni kapanan işlem: 0.**
- Basit aile (00:10 UTC günlük kaydı, yeni kayıt yok): KT1 kapısı KAPALI (15 aday) → KT1, KT1-R, KT1b pozisyonsuz, %0. E1 250,89 USDT (%+0,36), E1-R 251,27 (%+0,51), E2/E2-K 100,19 (%+0,19). V35/V36 ilk karar 31 Ara 00:10 UTC.
- Y1 (yukselen.jsonl) ilk ölçüm geldi (1 saat ufuk, 129 parite): evren brüt %+0,44 / net %+0,09; en çok yükselen 10 brüt %-0,13; en çok düşen 10 brüt %-0,25 (tek ölçüm; yorum yok). basit_kt5 4 kayıt (yeni yok), kesit 4 kayıt, M1 sürüm 2 sürüyor (son 11:25 UTC, veri gecikmesi ortanca ~144 ms).
- Bildirim eşiklerinin hiçbiri tetiklenmedi. Nöbet hiçbir şeyi değiştirmedi.

## 2026-12-30 17:27 (İstanbul) bulut nöbeti
- Sağlık: atlas-lab ÇALIŞIYOR. `canli-veri` son commit 14:07 UTC (~20 dk önce), heartbeat 14:06:49 UTC; 93 parite, 26 varyant yüklü, döngü medyan 17,4 ms / p95 23,4 ms, ağ 0,12 sn. Eşitleme 13:07 ve 14:07'de düzenli geldi. Bileşen hatası yok.
- Hatalar: yeni hata yok (son kayıt hâlâ 06:31 UTC tek seferlik DNS hatası). TradingView engeli (403/429) belirtisi yok. gaps.jsonl dalda yok → kayıtlı boşluk yok.
- İşlemler: değişmedi — 16 işlem, 0 kazanan, -2,27 USDT, ort. %-0,28; hepsi boşluksuz ve emeklilik öncesi. **Bu nöbette yeni kapanan işlem: 0.**
- Basit aile (00:10 UTC günlük kaydı, yeni kayıt yok): KT1 kapısı KAPALI (15 aday) → KT1, KT1-R, KT1b pozisyonsuz, %0. E1 250,89 USDT (%+0,36), E1-R 251,27 (%+0,51), E2/E2-K 100,19 (%+0,19). V35/V36 ilk karar 31 Ara 00:10 UTC.
- basit_kt5 6 kayıt (2 yeni, 4 saat ufuk): BNB brüt %+0,33 / net %+0,13; ZEC brüt %-0,78 / net %-1,00. Y1 3 ölçüm (2 yeni, 1 saat): yükselen 10 brüt %-0,44 ve %-2,63; düşen 10 brüt %+1,19 ve %-0,66; evren brüt %+0,06 ve %-0,18 (yorum yok). M1 sürüm 2 sürüyor (son 13:25 UTC, veri gecikmesi ortanca ~143 ms).
- Bildirim eşiklerinin hiçbiri tetiklenmedi. Nöbet hiçbir şeyi değiştirmedi.

## 2026-12-30 19:27 (İstanbul) bulut nöbeti
- Sağlık: atlas-lab ÇALIŞIYOR. `canli-veri` son commit 16:07 UTC (~20 dk önce), heartbeat 16:06:49 UTC; 93 parite, 26 varyant yüklü, döngü medyan 18,4 ms / p95 25,6 ms, ağ 0,18 sn. Eşitleme 15:07 ve 16:07'de düzenli geldi. Bileşen hatası yok.
- Hatalar: yeni hata yok (son kayıt hâlâ 06:31 UTC tek seferlik DNS hatası). TradingView engeli (403/429) belirtisi yok. gaps.jsonl dalda yok → kayıtlı boşluk yok.
- İşlemler: değişmedi — 16 işlem, 0 kazanan, -2,27 USDT, ort. %-0,28; hepsi boşluksuz ve emeklilik öncesi. **Bu nöbette yeni kapanan işlem: 0.**
- Basit aile (00:10 UTC günlük kaydı, yeni kayıt yok): KT1 kapısı KAPALI → KT1, KT1-R, KT1b pozisyonsuz, %0. E1 %+0,36, E1-R %+0,51, E2/E2-K %+0,19. V35/V36 ilk karar 31 Ara 00:10 UTC.
- basit_kt5 6 kayıt (yeni yok). Y1 7 ölçüm (4 yeni): 1 saat — yükselen 10 brüt %-0,74 ve %-1,32, düşen 10 %+0,16 ve %+0,08, evren %+0,43 ve %-0,52; 4 saat — yükselen 10 %-0,95 ve %-2,47, düşen 10 %+0,23 ve %+0,59, evren %+0,88 ve %-0,04 (yorum yok). kesit 5 kayıt, M1 sürüm 2 sürüyor (son 15:25 UTC, veri gecikmesi ortanca ~145 ms).
- Bildirim eşiklerinin hiçbiri tetiklenmedi. Nöbet hiçbir şeyi değiştirmedi.

## 2026-12-30 21:27 (İstanbul) bulut nöbeti
- Sağlık: atlas-lab ÇALIŞIYOR. `canli-veri` son commit 18:07 UTC (~20 dk önce), heartbeat 18:06:49 UTC; 93 parite, 26 varyant yüklü, döngü medyan 18,4 ms / p95 26,6 ms, ağ 0,15 sn. Eşitleme 17:07 ve 18:07'de düzenli geldi. Bileşen hatası yok.
- Hatalar: yeni hata yok (son kayıt hâlâ 06:31 UTC tek seferlik DNS hatası). TradingView engeli (403/429) belirtisi yok. gaps.jsonl dalda yok → kayıtlı boşluk yok.
- İşlemler: değişmedi — 16 işlem, 0 kazanan, -2,27 USDT, ort. %-0,28; hepsi boşluksuz ve emeklilik öncesi. **Bu nöbette yeni kapanan işlem: 0.**
- Basit aile (00:10 UTC günlük kaydı, yeni kayıt yok): KT1 kapısı KAPALI → KT1, KT1-R, KT1b pozisyonsuz, %0. E1 %+0,36, E1-R %+0,51, E2/E2-K %+0,19. V35/V36 ilk karar 31 Ara 00:10 UTC.
- basit_kt5 7 kayıt (1 yeni): VIRTUAL 1 saat brüt %-0,91 / net %-1,30. Y1 11 ölçüm (4 yeni): 1 saat — yükselen 10 brüt %+0,95 ve %+0,82, düşen 10 %-0,05 ve %-0,22, evren %-0,62 ve %-0,27; 4 saat — yükselen 10 %-0,59 ve %+2,32, düşen 10 %-0,64 ve %-0,25, evren %-0,70 ve %-0,83 (yorum yok). kesit 6 kayıt, M1 sürüm 2 sürüyor (son 17:25 UTC, veri gecikmesi ortanca ~143 ms).
- Bildirim eşiklerinin hiçbiri tetiklenmedi. Nöbet hiçbir şeyi değiştirmedi.

## 2026-12-30 23:27 (İstanbul) bulut nöbeti
- Sağlık: atlas-lab ÇALIŞIYOR. `canli-veri` son commit 20:07 UTC (~20 dk önce), heartbeat 20:06:49 UTC; 93 parite, 26 varyant yüklü, döngü medyan 18,5 ms / p95 23,3 ms, ağ 0,37 sn (önceki nöbetlerden yüksek, tek ölçüm). Eşitleme 19:07 ve 20:07'de düzenli geldi. Bileşen hatası yok.
- Hatalar: yeni hata yok (son kayıt hâlâ 06:31 UTC tek seferlik DNS hatası). TradingView engeli (403/429) belirtisi yok. gaps.jsonl dalda yok → kayıtlı boşluk yok.
- İşlemler: değişmedi — 16 işlem, 0 kazanan, -2,27 USDT, ort. %-0,28; hepsi boşluksuz ve emeklilik öncesi. **Bu nöbette yeni kapanan işlem: 0.**
- Basit aile (00:10 UTC günlük kaydı, yeni kayıt yok): KT1 kapısı KAPALI → KT1, KT1-R, KT1b pozisyonsuz, %0. E1 %+0,36, E1-R %+0,51, E2/E2-K %+0,19. V35/V36 ilk karar 31 Ara 00:10 UTC.
- basit_kt5 8 kayıt (1 yeni): VIRTUAL 4 saat brüt %-4,44 / net %-4,69. Y1 15 ölçüm (4 yeni): 1 saat — yükselen 10 brüt %-0,08 ve %-1,18, düşen 10 %+0,50 ve %-1,20, evren %-0,60 ve %-0,56; 4 saat — yükselen 10 %+1,21 ve %+2,21, düşen 10 %+0,25 ve %-0,60, evren %-1,85 ve %-1,92 (yorum yok). kesit 6 kayıt (yeni yok), M1 sürüm 2 sürüyor (son 19:25 UTC, veri gecikmesi ortanca ~134 ms).
- Bildirim eşiklerinin hiçbiri tetiklenmedi. Nöbet hiçbir şeyi değiştirmedi.

## 2026-12-31 02:45 (İstanbul) koordinatör — K6 T1/K1 vetoları
- docs/arastirma/k6_vetolar.md yazıldı. Hiçbir sonuç verisine bakılmadı. §9'un önerdiği tabanlar (V18/V24) 12-29'dan beri emekli.
- T1'in günlük ailede etkisi tanım gereği yok: 00:10 UTC hiçbir CPI/FOMC/funding penceresine düşmüyor (2027'nin her günü için test edildi). V25'te gücü yok: girişlerin ~%2–5'i vetolanır. Bu yüzden T1 varyantı açılmadı.
- K1'in sıklığı teoride günde 0,3–3,5 bölüm, işareti belirsiz (kaskad mı, KT3 geri dönüşü mü). Strateji yerine K1-O/T1-O gölge ölçümü ÖNERİ olarak yazıldı (DENEMELER 23:45 UTC, çalışınca sınama 75 → 78).
- Kod: lab/veto.py + test, lab/takvim/makro.json (FOMC 2027 ve CPI tarihleri resmi sayfalardan). Canlı döngü değişmedi. PLAN'da "dağıtıma hazır" satırı var: sunucuda haftalık `python3 -m lab.veto /var/lib/atlas/canli` çalıştırılacak.

## 2026-12-31 01:30 (İstanbul) koordinatör — K10 veri kalitesi
- K7 haftalık (pazartesi) olduğu için atlandı; K10 yapıldı. Yalnız alan değerlerine bakıldı, IC ve getiri hesaplanmadı. Alanlar data.binance.vision günlük mumlarıyla bir kerelik karşılaştırıldı (BTC/ETH/SOL/JASMY).
- Doğrulandı: `change` ve `volume` gün açılışından ölçülüyor; 00:10'da ters_1g = −(son ~10 dk getirisi), hacim_artisi = ilk ~10 dk hacmi. Perf.W = 7 gün + kısmi gün, Perf.1M = 30 gün, Perf.3M = 90 gün (adlarına uygun).
- ATR, RSI, SMA ve 10g ortalama hacim bugünkü yarım mumu içeriyor. 00:10'da ATR ~%7 düşük; E2 ağırlığı buna göre biraz yüksek (not, kod değişmedi).
- Yeni bulgu: 30 Ara 00:10'da JASMY TV'de hâlâ önceki günün mumundaydı (1/93). Böyle bir parite hacim_artisi'nde kendiliğinden 1. sıraya çıkıyor. 28. gün raporu için eşiksiz bir duyarlılık satırı önerildi (p1_teori.md Ek). Evrende sarılı/staking token veya sabit coin yok.
- Kod değişmedi; dağıtım gerekmez.

## 2026-12-31 01:27 (İstanbul) bulut nöbeti
- Sağlık: atlas-lab ÇALIŞIYOR. `canli-veri` son commit 22:07 UTC (~20 dk önce), heartbeat 22:06:50 UTC; 93 parite, 26 varyant yüklü, döngü medyan 18,8 ms / p95 22,8 ms, ağ 0,25 sn. Eşitleme 21:07 ve 22:07'de düzenli geldi. Bileşen hatası yok.
- Hatalar: yeni hata yok (son kayıt hâlâ 06:31 UTC tek seferlik DNS hatası). TradingView engeli (403/429) belirtisi yok. gaps.jsonl dalda yok → kayıtlı boşluk yok.
- İşlemler: değişmedi — 16 işlem, 0 kazanan, -2,27 USDT, ort. %-0,28; hepsi boşluksuz ve emeklilik öncesi. **Bu nöbette yeni kapanan işlem: 0.**
- Basit aile (00:10 UTC 30 Ara günlük kaydı, yeni kayıt yok): KT1 kapısı KAPALI → KT1, KT1-R, KT1b pozisyonsuz, %0. E1 %+0,36, E1-R %+0,51, E2/E2-K %+0,19. Sonraki günlük karar (V35/V36 ilk karar dahil) 31 Ara 00:10 UTC.
- basit_kt5 8 kayıt (yeni yok). Y1 19 ölçüm (4 yeni): 1 saat — yükselen 10 brüt %+0,62 ve %-0,06, düşen 10 %-0,82 ve %-1,14, evren %+0,27 ve %-0,22; 4 saat — yükselen 10 %-1,17 ve %-4,97, düşen 10 %-1,80 ve %-2,60, evren %-1,31 ve %-1,36 (yorum yok). kesit 7 kayıt (1 yeni), M1 sürüm 2 sürüyor (son 21:25 UTC, veri gecikmesi ortanca ~140 ms).
- Bildirim eşiklerinin hiçbiri tetiklenmedi. Nöbet hiçbir şeyi değiştirmedi.

## 2026-12-31 03:27 (İstanbul) bulut nöbeti
- Sağlık: atlas-lab ÇALIŞIYOR. `canli-veri` son commit 00:07 UTC (~20 dk önce), heartbeat 00:06:50 UTC; 93 parite, 26 varyant yüklü, döngü medyan 18,8 ms / p95 26,3 ms, ağ 0,40 sn (son nöbetlerin en yükseği, tek ölçüm). Eşitleme 23:07 ve 00:07'de düzenli geldi. Bileşen hatası yok.
- Hatalar: yeni hata yok (son kayıt hâlâ 30 Ara 06:31 UTC tek seferlik DNS hatası). TradingView engeli (403/429) belirtisi yok. gaps.jsonl dalda yok → kayıtlı boşluk yok.
- İşlemler: değişmedi — 16 işlem, 0 kazanan, -2,27 USDT, ort. %-0,28; hepsi boşluksuz ve emeklilik öncesi. **Bu nöbette yeni kapanan işlem: 0.**
- Basit aile: 00:07 eşitlemesi 00:10 UTC kararından önce olduğu için 31 Ara günlük kaydı (V35/V36 ilk karar dahil) henüz dalda yok; son kayıt 30 Ara: KT1 kapısı KAPALI → KT1, KT1-R, KT1b pozisyonsuz, %0. E1 %+0,36, E1-R %+0,51, E2/E2-K %+0,19. 31 Ara kaydı 01:07 UTC eşitlemesinde gelmeli.
- basit_kt5 8 kayıt (yeni yok). Y1 23 ölçüm (4 yeni): 1 saat — yükselen 10 brüt %+0,37 ve %-0,75, düşen 10 %+1,76 ve %-0,16, evren %+1,74 ve %-0,29; 4 saat — yükselen 10 %-3,17 ve %0,00, düşen 10 %-1,85 ve %-0,57, evren %+1,01 ve %+1,50 (yorum yok). kesit 7 kayıt (yeni yok), M1 sürüm 2 sürüyor (son 23:25 UTC, veri gecikmesi ortanca ~133 ms).
- Bildirim eşiklerinin hiçbiri tetiklenmedi. Nöbet hiçbir şeyi değiştirmedi.

## 2026-12-31 05:27 (İstanbul) bulut nöbeti
- Sağlık: atlas-lab ÇALIŞIYOR. `canli-veri` son commit 02:07 UTC (~20 dk önce), heartbeat 02:06:50 UTC; 93 parite, 26 varyant yüklü, döngü medyan 18,9 ms / p95 24,3 ms, ağ 0,17 sn. Eşitleme 01:07 ve 02:07'de düzenli geldi. Bileşen hatası yok.
- Hatalar: yeni hata yok (son kayıt hâlâ 30 Ara 06:31 UTC tek seferlik DNS hatası). TradingView engeli (403/429) belirtisi yok. gaps.jsonl dalda yok → kayıtlı boşluk yok.
- İşlemler: değişmedi — 16 işlem, 0 kazanan, -2,27 USDT, ort. %-0,28; hepsi boşluksuz ve emeklilik öncesi. **Bu nöbette yeni kapanan işlem: 0.**
- Basit aile — 31 Ara 00:10 UTC günlük kaydı geldi (gecikme 0 dk, kaçan gün 0): KT1 kapısı KAPALI (18 aday) → KT1, KT1-R, KT1b pozisyonsuz, %0. E1 262,31 USDT (%+4,92), E1-R 255,61 (%+2,24), E2/E2-K 102,30 (%+2,30); gölgeler ALTUT-SEPET %+3,74, ALTUT-BTCETH %+4,04.
- V35 KT1-A ilk karar (kapısız): 5 giriş — PREDICT, STRK, ALGO, BIANRENSHENG, BTTC (250 USDT, tamamı dolu). V36 KT1-A-R: BEAMX, PREDICT, ENS, BNB, CFX. 02:06 UTC son fiyatla brüt gösterge KT1-A 251,94 (%+0,78), KT1-A-R 252,29 (%+0,92); tek gün, yorum yok.
- basit_kt5 9 kayıt (1 yeni): UNI 1 saat brüt %-1,35 / net %-1,54. Y1 27 ölçüm (4 yeni): 1 saat — yükselen 10 brüt %+0,85 ve %-0,92, düşen 10 %-0,76 ve %+1,01, evren %+0,42 ve %+1,91; 4 saat — yükselen 10 %+0,04 ve %-0,70, düşen 10 %+0,06 ve %+2,11, evren %+1,60 ve %+3,78 (yorum yok). kesit 8 kayıt (1 yeni), M1 sürüm 2 sürüyor (son 01:25 UTC, veri gecikmesi ortanca ~138 ms).
- Bildirim eşiklerinin hiçbiri tetiklenmedi. Nöbet hiçbir şeyi değiştirmedi.

## 2026-12-31 07:27 (İstanbul) bulut nöbeti
- Sağlık: atlas-lab ÇALIŞIYOR. `canli-veri` son commit 04:07 UTC (~20 dk önce), heartbeat 04:06:50 UTC; 93 parite, 26 varyant yüklü, döngü medyan 18,9 ms / p95 25,4 ms, ağ 0,17 sn. Eşitleme 03:07 ve 04:07'de düzenli geldi. Bileşen hatası yok.
- Hatalar: yeni hata yok (son kayıt hâlâ 30 Ara 06:31 UTC tek seferlik DNS hatası). TradingView engeli (403/429) belirtisi yok. gaps.jsonl dalda yok → kayıtlı boşluk yok.
- İşlemler: değişmedi — 16 işlem, 0 kazanan, -2,27 USDT, ort. %-0,28; hepsi boşluksuz ve emeklilik öncesi. **Bu nöbette yeni kapanan işlem: 0.**
- Basit aile (31 Ara 00:10 UTC günlük kaydı, yeni kayıt yok): KT1 kapısı KAPALI → KT1, KT1-R, KT1b pozisyonsuz, %0. E1 %+4,92, E1-R %+2,24, E2/E2-K %+2,30 (kayıt değeri). V35/V36 brüt gösterge 04:06 UTC son fiyatla: KT1-A 255,55 USDT (%+2,22; STRK %+14,5 taşıyor), KT1-A-R 254,49 (%+1,80); tek gün, yorum yok.
- basit_kt5 10 kayıt (1 yeni): ARB 24 saat brüt %+6,55 / net %+6,23. Y1 31 ölçüm (4 yeni): 1 saat — yükselen 10 brüt %-0,99 ve %-0,99, düşen 10 %-0,40 ve %+0,36, evren %-0,57 ve %+0,12; 4 saat — yükselen 10 %+0,09 ve %+0,76, düşen 10 %-0,04 ve %+0,11, evren %+1,50 ve %+2,00 (yorum yok). kesit 8 kayıt (yeni yok), M1 sürüm 2 sürüyor (son 03:25 UTC, veri gecikmesi ortanca ~135 ms).
- Bildirim eşiklerinin hiçbiri tetiklenmedi. Nöbet hiçbir şeyi değiştirmedi.

## 2026-12-31 09:40 (İstanbul) koordinatör — K11 veri kalitesi denetçisi
- Kuyrukta yalnız K7 kaldı, o da pazartesi işi. Koordinatör K11'i ekleyip yaptı. Kod: `lab/analiz/veri_kalitesi.py` + 9 test. Yalnız yapıya bakıyor, getiri ya da IC hesaplamıyor. pytest 278 geçti, ruff temiz. Commit 527d212.
- İlk denetim (canli-veri 31 Ara 06:07 UTC): boşluk, tekrar, bozuk satır, donmuş fiyat ve kopya yok. KT5/Y1 ufuk süreleri doğru. Başlatma gecikmeleri (29 Ara) beklenen durum.
- Yeni bulgu: 31 Ara 00:10'da SUN'un günlük mumu devrilmemişti (gün devri bayatlığı 2/186 parite-gün). PREDICT ve MON kısa geçmişli: Perf.1M = Perf.3M = listelenmeden beri getiri, PREDICT ~20 günlük. BTTC'de fiyat adımı spread'i %2,53, WLFI'da ~%1,5. KT1-A ilk kararda PREDICT ve BTTC'yi aldı. Varyant kodu değişmedi.
- 28. gün raporu için 3 duyarlılık satırı ÖNERİSİ docs/arastirma/veri_kalitesi.md'de: bayat, kısa geçmiş ve spread > %1 olanlar çıkarılmış. Bunlar raporlama satırıdır, varyant değildir. Canlı döngü değişmedi, dağıtım gerekmez. PLAN'daki eski "V35/V36 bekleyen" satırı "canlıda" diye düzeltildi.

## 2026-12-31 09:27 (İstanbul) bulut nöbeti
- Sağlık: atlas-lab ÇALIŞIYOR. `canli-veri` son commit 06:07 UTC (~20 dk önce), heartbeat 06:06:50 UTC; 93 parite, 26 varyant yüklü, döngü medyan 19,0 ms / p95 22,6 ms, ağ 0,28 sn. Eşitleme 05:07 ve 06:07'de düzenli geldi. Bileşen hatası yok.
- Hatalar: yeni hata yok (son kayıt hâlâ 30 Ara 06:31 UTC tek seferlik DNS hatası). TradingView engeli (403/429) belirtisi yok. gaps.jsonl dalda yok → kayıtlı boşluk yok.
- İşlemler: değişmedi — 16 işlem, 0 kazanan, -2,27 USDT, ort. %-0,28; hepsi boşluksuz ve emeklilik öncesi. **Bu nöbette yeni kapanan işlem: 0.**
- Basit aile (31 Ara 00:10 UTC günlük kaydı, yeni kayıt yok): KT1 kapısı KAPALI → KT1, KT1-R, KT1b pozisyonsuz, %0. E1 %+4,92, E1-R %+2,24, E2/E2-K %+2,30 (kayıt değeri). V35/V36 brüt gösterge 06:06 UTC son fiyatla: KT1-A 254,21 USDT (%+1,68; STRK %+12,7), KT1-A-R 253,33 (%+1,33); tek gün, yorum yok.
- basit_kt5 12 kayıt (2 yeni): UNI 4 saat brüt %-1,03 / net %-1,41; SOL 1 saat brüt %+0,18 / net %-0,07. Y1 35 ölçüm (4 yeni): 1 saat — yükselen 10 brüt %+2,84 ve %-0,42, düşen 10 %+0,40 ve %-0,96, evren %+0,50 ve %-0,07; 4 saat — yükselen 10 %+3,80 ve %+1,86, düşen 10 %+0,90 ve %-1,58, evren %+2,10 ve %-0,05 (yorum yok). kesit 9 kayıt (1 yeni), M1 sürüm 2 sürüyor (son 05:25 UTC, veri gecikmesi ortanca ~142 ms).
- Bildirim eşiklerinin hiçbiri tetiklenmedi. Nöbet hiçbir şeyi değiştirmedi.

## 2026-12-31 11:27 (İstanbul) bulut nöbeti
- Sağlık: atlas-lab ÇALIŞIYOR. `canli-veri` son commit 08:07 UTC (~20 dk önce), heartbeat 08:06:50 UTC; 93 parite, 26 varyant yüklü, döngü medyan 19,1 ms / p95 24,5 ms, ağ 0,18 sn. Eşitleme 07:07 ve 08:07'de düzenli geldi. Bileşen hatası yok.
- Hatalar: yeni hata yok (son kayıt hâlâ 30 Ara 06:31 UTC tek seferlik DNS hatası). TradingView engeli (403/429) belirtisi yok. gaps.jsonl dalda yok → kayıtlı boşluk yok.
- İşlemler: değişmedi — 16 işlem, 0 kazanan, -2,27 USDT, ort. %-0,28; hepsi boşluksuz ve emeklilik öncesi. **Bu nöbette yeni kapanan işlem: 0.**
- Basit aile (31 Ara 00:10 UTC günlük kaydı, yeni kayıt yok): KT1 kapısı KAPALI → KT1, KT1-R, KT1b pozisyonsuz, %0. E1 %+4,92, E1-R %+2,24, E2/E2-K %+2,30 (kayıt değeri). V35/V36 brüt gösterge 08:06 UTC son fiyatla: KT1-A 250,66 USDT (%+0,26; STRK %+10,5, diğer dördü %-0,7 ile %-3,0 arası), KT1-A-R 252,24 (%+0,90); tek gün, yorum yok.
- basit_kt5 12 kayıt (yeni yok). Y1 39 ölçüm (4 yeni): 1 saat — yükselen 10 brüt %+1,20 ve %-3,67, düşen 10 %-0,35 ve %-2,21, evren %-0,26 ve %-0,74; 4 saat — yükselen 10 %+2,07 ve %+1,59, düşen 10 %-1,21 ve %-2,59, evren %+0,21 ve %-0,61 (yorum yok). kesit 9 kayıt (yeni yok), M1 sürüm 2 sürüyor (son 07:25 UTC, veri gecikmesi ortanca ~141 ms).
- Bildirim eşiklerinin hiçbiri tetiklenmedi. Nöbet hiçbir şeyi değiştirmedi.

## 2026-12-31 13:27 (İstanbul) bulut nöbeti
- Sağlık: atlas-lab ÇALIŞIYOR. `canli-veri` son commit 10:07 UTC (~20 dk önce), heartbeat 10:06:50 UTC; 93 parite, 26 varyant yüklü, döngü medyan 18,9 ms / p95 26,2 ms, ağ 0,18 sn. Eşitleme 09:07 ve 10:07'de düzenli geldi. Bileşen hatası yok.
- Hatalar: yeni hata yok (son kayıt hâlâ 30 Ara 06:31 UTC tek seferlik DNS hatası). TradingView engeli (403/429) belirtisi yok. gaps.jsonl dalda yok → kayıtlı boşluk yok.
- İşlemler: değişmedi — 16 işlem, 0 kazanan, -2,27 USDT, ort. %-0,28; hepsi boşluksuz ve emeklilik öncesi. **Bu nöbette yeni kapanan işlem: 0.**
- Basit aile (31 Ara 00:10 UTC günlük kaydı, yeni kayıt yok): KT1 kapısı KAPALI → KT1, KT1-R, KT1b pozisyonsuz, %0. E1 %+4,92, E1-R %+2,24, E2/E2-K %+2,30 (kayıt değeri). V35/V36 brüt gösterge 10:06 UTC son fiyatla: KT1-A 250,16 USDT (%+0,06; STRK %+7,1, diğerleri %-3,1 ile %0 arası), KT1-A-R 250,95 (%+0,38); tek gün, yorum yok.
- basit_kt5 15 kayıt (3 yeni): BNB 24 saat brüt %+3,24 / net %+3,03; ZEC 24 saat brüt %+9,94 / net %+9,71; SOL 4 saat brüt %-0,39 / net %-0,59. Y1 43 ölçüm (4 yeni): 1 saat — yükselen 10 brüt %-0,15 ve %-1,43, düşen 10 %+0,03 ve %-0,39, evren %-0,15 ve %-0,39; 4 saat — yükselen 10 %-0,51 ve %-3,05, düşen 10 %-4,44 ve %-4,32, evren %-1,19 ve %-1,40 (yorum yok). kesit 10 kayıt (1 yeni, 08:10 UTC), M1 sürüm 2 sürüyor (son 09:25 UTC, veri gecikmesi ortanca ~143 ms).
- Bildirim eşiklerinin hiçbiri tetiklenmedi. Nöbet hiçbir şeyi değiştirmedi.

## 2026-12-31 14:00 (İstanbul) — öneriler uygulandı
- K6 K1/T1 vetoları haftalık gölge ölçüm oldu (sınama 78). P1 raporuna 3 duyarlılık satırı eklendi. V27-V36 için aynı satırlar 28. gün raporundan önce yapılacak (PLAN K12).
- Düzeltme: yazarken kapanıp yarım kalan snap_*.gz dosyası lab açılışını çökertebiliyordu; artık okunabilen kısmı kullanılıyor.

## 2026-12-31 14:35 (İstanbul) — Y2 tarama karşılaştırması
- ATLAS'ın 3 tarama modu + TradingView yükselenler sayfası saatlik ölçülüyor (tarama.jsonl, :40 UTC, Binance gerçek zamanlı fiyat). Toplam sınama 90.
- Erişim reddi (403/418/451) görülürse ölçüm kendini kapatır ve errors.jsonl'e yazar.

## 2026-12-31 15:27 (İstanbul) bulut nöbeti
- Sağlık: atlas-lab ÇALIŞIYOR. `canli-veri` son commit 12:07 UTC (~20 dk önce), heartbeat 12:06:51 UTC; 93 parite, 26 varyant yüklü, döngü medyan 17,4 ms / p95 21,7 ms, ağ 0,21 sn. Eşitleme 11:07, 11:22 (güncelleme sonrası) ve 12:07'de geldi; sunucu kodu 10:41 ve 11:22 UTC'de güncellendi, atlas-veto.timer kuruldu. Bileşen hatası yok.
- Hatalar: yeni hata yok (son kayıt hâlâ 30 Ara 06:31 UTC tek seferlik DNS hatası). TradingView engeli (403/429) belirtisi yok. gaps.jsonl dalda yok → kayıtlı boşluk yok. Y2 tarama.jsonl eşitleme listesinde (sunucu/esitle.sh) ama 12:07 eşitlemesinde dalda yok; Y2 commit'i 11:16 UTC, sunucu güncellemesi 11:22 UTC (31dbc34, main geçmişinde görünmüyor). 11:40 ölçümü ya yapılmadı ya da kod henüz dağıtılmadı — sonraki nöbette tekrar bakılmalı.
- İşlemler: değişmedi — 16 işlem, 0 kazanan, -2,27 USDT, ort. %-0,28; hepsi boşluksuz ve emeklilik öncesi. **Bu nöbette yeni kapanan işlem: 0.**
- Basit aile (31 Ara 00:10 UTC günlük kaydı, yeni kayıt yok): KT1 kapısı KAPALI → KT1, KT1-R, KT1b pozisyonsuz, %0. E1 %+4,92, E1-R %+2,24, E2/E2-K %+2,30 (kayıt değeri). V35/V36 brüt gösterge 12:06 UTC son fiyatla: KT1-A 252,48 USDT (%+0,99; STRK %+12,2, diğerleri %-3,1 ile %0 arası), KT1-A-R 250,43 (%+0,17); tek gün, yorum yok.
- basit_kt5 15 kayıt (yeni yok). Y1 49 ölçüm (6 yeni, ilk iki 24 saatlik ölçüm dahil): 1 saat — yükselen 10 brüt %-0,39 ve %-0,96, düşen 10 %+1,40 ve %-1,17, evren %+0,26 ve %-0,06; 4 saat — yükselen 10 %-3,08 ve %-2,88, düşen 10 %-1,94 ve %-0,51, evren %-0,89 ve %-0,35; 24 saat — yükselen 10 %-2,61 ve %+0,26, düşen 10 %-3,24 ve %-3,69, evren %+0,65 ve %+0,21 (yorum yok). kesit 10 kayıt (yeni yok), M1 sürüm 2 sürüyor (son 11:25 UTC, veri gecikmesi ortanca ~139 ms).
- Bildirim eşiklerinin hiçbiri tetiklenmedi. Nöbet hiçbir şeyi değiştirmedi.

## 2026-12-31 17:27 (İstanbul) bulut nöbeti
- Sağlık: atlas-lab ÇALIŞIYOR. `canli-veri` son commit 14:07 UTC (~20 dk önce), heartbeat 14:06:51 UTC; 93 parite, 26 varyant yüklü, döngü medyan 18,2 ms / p95 22,0 ms, ağ 0,17 sn. Eşitleme 13:07 ve 14:07'de düzenli geldi. Sunucu kodu son güncelleme 11:22 UTC (yeni güncelleme yok). Bileşen hatası yok.
- Hatalar: yeni hata yok (son kayıt hâlâ 30 Ara 06:31 UTC tek seferlik DNS hatası). TradingView engeli (403/429) belirtisi yok. gaps.jsonl dalda yok → kayıtlı boşluk yok.
- Önceki nöbetin açık sorusu kapandı: Y2 tarama.jsonl artık dalda, 2 ölçüm (giriş 11:41 ve 12:41 UTC, 1 saat). Brüt: atlas_yukselen %-2,25 ve %+0,99, atlas_dengeli %-1,15 ve %+0,76, atlas_volatil %-1,11 ve %+1,74, tv_sayfa %-1,99 ve %+0,78, evren %+0,17 ve %-0,11 (yorum yok).
- İşlemler: değişmedi — 16 işlem, 0 kazanan, -2,27 USDT, ort. %-0,28; hepsi boşluksuz ve emeklilik öncesi. **Bu nöbette yeni kapanan işlem: 0.**
- Basit aile (31 Ara 00:10 UTC günlük kaydı, yeni kayıt yok): KT1 kapısı KAPALI → KT1, KT1-R, KT1b pozisyonsuz, %0. E1 %+4,92, E1-R %+2,24, E2/E2-K %+2,30 (kayıt değeri). V35/V36 brüt gösterge 14:06 UTC son fiyatla: KT1-A 250,51 USDT (%+0,20; STRK %+13,4, diğerleri %-3,9 ile %-2,5 arası), KT1-A-R 249,35 (%-0,26); tek gün, yorum yok.
- basit_kt5 15 kayıt (yeni yok). Y1 55 ölçüm (6 yeni): 1 saat — yükselen 10 brüt %-1,34 ve %-0,53, düşen 10 %-1,68 ve %-0,97, evren %-0,35 ve %+0,14; 4 saat — yükselen 10 %-3,67 ve %-2,58, düşen 10 %-1,51 ve %-1,00, evren %-0,54 ve %0,00; 24 saat — yükselen 10 %-0,39 ve %+2,02, düşen 10 %-4,49 ve %-4,12, evren %-0,07 ve %+0,21 (yorum yok). kesit 11 kayıt (1 yeni, 12:10 UTC), M1 sürüm 2 sürüyor (son 13:25 UTC, veri gecikmesi ortanca ~139 ms).
- Bildirim eşiklerinin hiçbiri tetiklenmedi. Nöbet hiçbir şeyi değiştirmedi.

## 2026-12-31 19:27 (İstanbul) bulut nöbeti
- Sağlık: atlas-lab ÇALIŞIYOR. `canli-veri` son commit 16:07 UTC (~20 dk önce), heartbeat 16:06:51 UTC; 93 parite, 26 varyant yüklü, döngü medyan 18,2 ms / p95 23,1 ms, ağ 0,13 sn. Eşitleme 15:07 ve 16:07'de düzenli geldi. Sunucu kodu son güncelleme 11:22 UTC (yeni yok). Bileşen hatası yok.
- Hatalar: yeni hata yok (son kayıt hâlâ 30 Ara 06:31 UTC tek seferlik DNS hatası). TradingView engeli (403/429) belirtisi yok. gaps.jsonl dalda yok → kayıtlı boşluk yok.
- İşlemler: değişmedi — 16 işlem, 0 kazanan, -2,27 USDT, ort. %-0,28; hepsi boşluksuz ve emeklilik öncesi. **Bu nöbette yeni kapanan işlem: 0.**
- Basit aile (31 Ara 00:10 UTC günlük kaydı, yeni kayıt yok): KT1 kapısı KAPALI → KT1, KT1-R, KT1b pozisyonsuz, %0. E1 %+4,92, E1-R %+2,24, E2/E2-K %+2,30 (kayıt değeri). V35/V36 brüt gösterge 16:06 UTC son fiyatla: KT1-A 243,71 USDT (%-2,52; STRK %+4,6, diğer dördü %-6,0 ile %-2,5 arası), KT1-A-R 244,21 (%-2,32); tek gün, yorum yok.
- basit_kt5 16 kayıt (1 yeni): VIRTUAL 24 saat brüt %-5,18 / net %-5,53. Y1 61 ölçüm (6 yeni): 1 saat — yükselen 10 brüt %-0,31 ve %-2,16, düşen 10 %+1,18 ve %+0,27, evren %-0,06 ve %-1,54; 4 saat — yükselen 10 %-1,63 ve %-3,62, düşen 10 %-2,15 ve %-2,19, evren %-0,28 ve %-1,78; 24 saat — yükselen 10 %+2,21 ve %-0,39, düşen 10 %-3,67 ve %-4,62, evren %-0,27 ve %-1,26 (yorum yok).
- Y2 tarama 5 ölçüm (3 yeni). Brüt, 1 saat (giriş 13:41 / 14:41 UTC): atlas_yukselen %-1,16 / %-2,29, atlas_dengeli %-0,91 / %-2,56, atlas_volatil %-1,02 / %-2,55, tv_sayfa %-1,47 / %-1,45, evren %-0,37 / %-1,54. İlk 4 saat ölçümü (giriş 11:41 UTC): atlas_yukselen %-4,92, atlas_dengeli %-3,87, atlas_volatil %-2,76, tv_sayfa %-3,70, evren %-1,92 (yorum yok).
- kesit 11 kayıt (yeni yok), M1 sürüm 2 sürüyor (son 15:25 UTC, veri gecikmesi ortanca ~137 ms).
- Bildirim eşiklerinin hiçbiri tetiklenmedi. Nöbet hiçbir şeyi değiştirmedi.

## 2026-12-31 21:27 (İstanbul) bulut nöbeti
- Sağlık: atlas-lab ÇALIŞIYOR. `canli-veri` son commit 18:07 UTC (~20 dk önce), heartbeat 18:06:51 UTC; 93 parite, 26 varyant yüklü, döngü medyan 18,4 ms / p95 27,4 ms, ağ 0,14 sn. Eşitleme 17:07 ve 18:07'de düzenli geldi. Sunucu kodu son güncelleme 11:22 UTC (yeni yok). Bileşen hatası yok.
- Hatalar: yeni hata yok (son kayıt hâlâ 30 Ara 06:31 UTC tek seferlik DNS hatası). TradingView engeli (403/429) belirtisi yok. gaps.jsonl dalda yok → kayıtlı boşluk yok.
- İşlemler: değişmedi — 16 işlem, 0 kazanan, -2,27 USDT, ort. %-0,28; hepsi boşluksuz ve emeklilik öncesi. **Bu nöbette yeni kapanan işlem: 0.**
- Basit aile (31 Ara 00:10 UTC günlük kaydı, yeni kayıt yok): KT1 kapısı KAPALI → KT1, KT1-R, KT1b pozisyonsuz, %0. E1 %+4,92, E1-R %+2,24, E2/E2-K %+2,30 (kayıt değeri). V35/V36 brüt gösterge 18:06 UTC son fiyatla: KT1-A 243,38 USDT (%-2,65; STRK %+2,1, diğer dördü %-6,6 ile %-2,3 arası), KT1-A-R 243,48 (%-2,61); tek gün, yorum yok.
- basit_kt5 16 kayıt (yeni yok). Y1 67 ölçüm (6 yeni): 1 saat — yükselen 10 brüt %-0,10 ve %-0,34, düşen 10 %+1,53 ve %-0,03, evren %-0,94 ve %-0,51; 4 saat — yükselen 10 %-3,37 ve %-2,60, düşen 10 %+0,50 ve %+2,36, evren %-2,37 ve %-2,96; 24 saat — yükselen 10 %-1,40 ve %-4,41, düşen 10 %-3,68 ve %-1,79, evren %-1,63 ve %-1,82 (yorum yok).
- Y2 tarama 9 ölçüm (4 yeni). Brüt, 1 saat (giriş 15:41 / 16:41 UTC): atlas_yukselen %-2,00 / %-0,01, atlas_dengeli %-1,32 / %+0,50, atlas_volatil %+0,06 / %-0,23, tv_sayfa %-2,00 / %-0,44, evren %-0,64 / %-0,31. 4 saat (giriş 12:41 / 13:41 UTC): atlas_yukselen %-4,08 / %-5,79, atlas_dengeli %-4,03 / %-4,98, atlas_volatil %-2,26 / %-4,16, tv_sayfa %-3,04 / %-2,92, evren %-2,65 / %-2,85 (yorum yok).
- kesit 12 kayıt (1 yeni, 16:10 UTC), M1 sürüm 2 sürüyor (son 17:25 UTC, veri gecikmesi ortanca ~143 ms).
- Bildirim eşiklerinin hiçbiri tetiklenmedi. Nöbet hiçbir şeyi değiştirmedi.

## 2026-12-31 23:25 (İstanbul) koordinatör — K12 V27–V36 duyarlılık satırları
- `python3 -m lab.basit.duyarlilik <canli dizini>`: V27–V36 için ana sonuç + 3 önceden ilan edilmiş çıkarma (bayat / kısa geçmiş / spread > %1). Tanımlar P1 ile aynı fonksiyondan. Birim giriş lotu; strateji yeniden çalıştırılmaz, bayraklı dilimin kârı/zararı çıkarılır. KT5'te bayat satırı yok (günlük alan okumaz). Yalnız raporlama, varyant kodu değişmedi; dağıtım gerekmez.
- pytest 295 geçti (5 test yeni), ruff temiz. Commit 6dcce8a. Ana toplamlar state.json defter değerleriyle birebir tuttu (doğrulama).
- Veri kalitesi notu (canli-veri 20:07 UTC): bayraklı dilim yalnız V35/V36'da — KT1-A'da PREDICT (kısa geçmiş) ve BTTC (spread), KT1-A-R'de PREDICT. E1/E1-R/E2/E2-K'nın 29 Ara girişleri ilk kesitten önce olduğu için "kesitsiz" sayılıyor (14 dilim). Sonuçlara yorum yok; ilk değerlendirme 28. günde.
- Kuyrukta yalnız K7 (pazartesi) kaldı.

## 2026-12-31 23:27 (İstanbul) bulut nöbeti
- Sağlık: atlas-lab ÇALIŞIYOR. `canli-veri` son commit 20:07 UTC (~20 dk önce), heartbeat 20:06:51 UTC; 93 parite, 26 varyant yüklü, döngü medyan 18,3 ms / p95 22,9 ms, ağ 0,20 sn. Eşitleme 19:07 ve 20:07'de düzenli geldi. Sunucu kodu son güncelleme 11:22 UTC (yeni yok). Bileşen hatası yok.
- Hatalar: yeni hata yok (son kayıt hâlâ 30 Ara 06:31 UTC tek seferlik DNS hatası). TradingView engeli (403/429) belirtisi yok. gaps.jsonl dalda yok → kayıtlı boşluk yok.
- İşlemler: değişmedi — 16 işlem, 0 kazanan, -2,27 USDT, ort. %-0,28; hepsi boşluksuz ve emeklilik öncesi. **Bu nöbette yeni kapanan işlem: 0.**
- Basit aile (31 Ara 00:10 UTC günlük kaydı, yeni kayıt yok; sonraki 1 Oca 00:10 UTC): KT1 kapısı KAPALI → KT1, KT1-R, KT1b pozisyonsuz, %0. E1 %+4,92, E1-R %+2,24, E2/E2-K %+2,30 (kayıt değeri). V35/V36 brüt gösterge 20:06 UTC son fiyatla: KT1-A 244,71 USDT (%-2,12; STRK %+1,9, diğer dördü %-4,7 ile %-1,5 arası), KT1-A-R 243,57 (%-2,57); tek gün, yorum yok.
- basit_kt5 16 kayıt (yeni yok). Y1 73 ölçüm (6 yeni): 1 saat (giriş 17:21 / 18:21 UTC) — yükselen 10 brüt %-0,61 / %-0,51, düşen 10 %+0,44 / %+0,90, evren %+0,02 / %+0,09; 4 saat (14:21 / 15:21) — yükselen 10 %-3,30 / %-1,67, düşen 10 %+1,01 / %+3,41, evren %-2,91 / %-1,26; 24 saat (18:21 / 19:21, 30 Ara giriş) — yükselen 10 %-4,20 / %-0,54, düşen 10 %-3,95 / %-1,97, evren %-1,25 / %-0,41 (yorum yok).
- Y2 tarama 13 ölçüm (4 yeni). Brüt, 1 saat (giriş 17:41 / 18:41 UTC): atlas_yukselen %+0,17 / %-3,99, atlas_dengeli %+0,83 / %-1,64, atlas_volatil %+0,07 / %-1,24, tv_sayfa %+0,07 / %-2,97, evren %+0,19 / %-0,11. 4 saat (14:41 / 15:41): atlas_yukselen %-4,67 / %-4,59, atlas_dengeli %-4,02 / %-2,70, atlas_volatil %-2,56 / %-1,48, tv_sayfa %-2,30 / %-4,59, evren %-2,31 / %-0,83 (yorum yok).
- kesit 12 kayıt (yeni yok), M1 sürüm 2 sürüyor (son 19:25 UTC, veri gecikmesi ortanca ~139 ms). k1_golge boş (haftalık ölçüm henüz çalışmadı).
- Bildirim eşiklerinin hiçbiri tetiklenmedi. Nöbet hiçbir şeyi değiştirmedi.

## 2027-01-01 01:30 (İstanbul) koordinatör — K13 V27–V36 değerlendirme aracı
- Kuyrukta yalnız K7 (pazartesi) vardı; koordinatör K13'ü ekledi ve yaptı: `python3 -m lab.basit.degerlendirme <canli dizini>`. DENEMELER 2026-12-16 18:45 ve 2026-12-30 06:35'teki ölçütleri mekanik uygular (KT1−KT1-R haftalık eşli fark + %90 GA, en büyük düşüş ALTUT'a göre, M = 1.000 rastgele popülasyon yüzdeliği, DSR N = 90, dönem/rejim/tek parite payı, KT5 |brüt|/%0,27, E2−E2-K, V35 kapı açık/kapalı günleri). Şimdiye kadar bu ölçütlerin kodu yoktu; 28. gün raporu artık elle yorumlanmadan bununla yazılır.
- Belirtilmemiş boşluklar (günlük getiri tanımı, blok bootstrap, DSR varyansı V = 1/T, dönem bölme) DENEMELER 2027-01-01'e sonuçlara bakılmadan yazıldı; sınama sayısı değişmedi.
- pytest 309 geçti (14 yeni), ruff temiz. Commit 6fb53fd. Çevrimdışı araç; canlı döngü değişmedi, dağıtım gerekmez. canli-veri 22:07 UTC ile duman testi: 3 karar günü, çıktı "ARA BAKIŞ — KARAR DEĞİL"; yorum yok.
- Ortam notu: bulut kabında `hypothesis` yoktu (4 test modülü toplanamadı); pip ile kuruldu, depo değişmedi.

## 2027-01-01 01:27 (İstanbul) bulut nöbeti
- Sağlık: atlas-lab ÇALIŞIYOR. `canli-veri` son commit 22:07 UTC (~20 dk önce), heartbeat 22:06:51 UTC; 93 parite, 26 varyant yüklü, döngü medyan 18,6 ms / p95 25,8 ms, ağ 0,17 sn. Eşitleme 21:07 ve 22:07'de düzenli geldi. Sunucu kodu son güncelleme 11:22 UTC (yeni yok). Bileşen hatası yok.
- Hatalar: yeni hata yok (son kayıt hâlâ 30 Ara 06:31 UTC tek seferlik DNS hatası). TradingView engeli (403/429) belirtisi yok. gaps.jsonl dalda yok → kayıtlı boşluk yok.
- İşlemler: değişmedi — 16 işlem, 0 kazanan, -2,27 USDT, ort. %-0,28; hepsi boşluksuz ve emeklilik öncesi. **Bu nöbette yeni kapanan işlem: 0.**
- Basit aile (31 Ara 00:10 UTC günlük kaydı, yeni kayıt yok; sonraki 1 Oca 00:10 UTC): KT1 kapısı KAPALI → KT1, KT1-R, KT1b pozisyonsuz, %0. E1 %+4,92, E1-R %+2,24, E2/E2-K %+2,30 (kayıt değeri). V35/V36 brüt gösterge 22:06 UTC son fiyatla: KT1-A 245,97 USDT (%-1,61; STRK %+4,9, diğer dördü %-4,5 ile %-1,8 arası), KT1-A-R 244,78 (%-2,09); tek gün, yorum yok.
- basit_kt5 17 kayıt (1 yeni): QNT 1 saat brüt %-0,53 / net %-0,87. Y1 79 ölçüm (6 yeni): 1 saat (giriş 19:21 / 20:21 UTC) — yükselen 10 brüt %-1,47 / %-1,78, düşen 10 %+0,45 / %+0,01, evren %-0,02 / %+0,16; 4 saat (16:21 / 17:21) — yükselen 10 %-2,71 / %-3,70, düşen 10 %+1,49 / %+1,85, evren %-0,42 / %+0,29; 24 saat (30 Ara 20:21 / 21:21 giriş) — yükselen 10 %-1,89 / %-2,44, düşen 10 %-0,77 / %-1,38, evren %-0,71 / %-0,14 (yorum yok).
- Y2 tarama 17 ölçüm (4 yeni). Brüt, 1 saat (giriş 19:41 / 20:41 UTC): atlas_yukselen %-1,01 / %-1,89, atlas_dengeli %+0,38 / %-0,81, atlas_volatil %+0,60 / %-0,50, tv_sayfa %-0,17 / %-0,72, evren %+0,14 / %+0,36. 4 saat (16:41 / 17:41): atlas_yukselen %-2,14 / %-3,43, atlas_dengeli %+0,03 / %-1,27, atlas_volatil %-0,82 / %-1,08, tv_sayfa %-2,35 / %-3,28, evren %-0,03 / %+0,64 (yorum yok).
- kesit 13 kayıt (1 yeni, 20:10 UTC), M1 sürüm 2 sürüyor (son 21:25 UTC, veri gecikmesi ortanca ~142 ms). k1_golge boş.
- Bildirim eşiklerinin hiçbiri tetiklenmedi. Nöbet hiçbir şeyi değiştirmedi.

## 2027-01-01 03:27 (İstanbul) bulut nöbeti
- Sağlık: atlas-lab ÇALIŞIYOR. `canli-veri` son commit 00:07 UTC (~20 dk önce), heartbeat 00:06:51 UTC; 93 parite, 26 varyant yüklü, döngü medyan 18,6 ms / p95 23,6 ms, ağ 0,15 sn. Eşitleme 23:07 ve 00:07'de düzenli geldi. Sunucu kodu son güncelleme 11:22 UTC (yeni yok). Bileşen hatası yok.
- Hatalar: yeni hata yok (son kayıt hâlâ 30 Ara 06:31 UTC tek seferlik DNS hatası). TradingView engeli (403/429) belirtisi yok. gaps.jsonl dalda yok → kayıtlı boşluk yok.
- İşlemler: değişmedi — 16 işlem, 0 kazanan, -2,27 USDT, ort. %-0,28; hepsi boşluksuz ve emeklilik öncesi. **Bu nöbette yeni kapanan işlem: 0.**
- Basit aile (31 Ara 00:10 UTC günlük kaydı; 1 Oca 00:10 UTC kaydı heartbeat'ten sonra yazıldığı için henüz dalda yok, 01:07 eşitlemesinde gelmeli): KT1 kapısı KAPALI → KT1, KT1-R, KT1b pozisyonsuz, %0. E1 %+4,92, E1-R %+2,24, E2/E2-K %+2,30 (kayıt değeri). V35/V36 brüt gösterge 00:06 UTC son fiyatla: KT1-A 245,37 USDT (%-1,85; STRK %+5,4, diğer dördü %-4,9 ile %-2,5 arası), KT1-A-R 245,63 (%-1,75); tek gün, yorum yok.
- basit_kt5 19 kayıt (2 yeni): BCH 1 saat brüt %-0,87 / net %-1,12; QNT 4 saat brüt %+0,49 / net %+0,10. Y1 85 ölçüm (6 yeni): 1 saat (giriş 21:21 / 22:21 UTC) — yükselen 10 brüt %-2,09 / %+0,06, düşen 10 %+0,46 / %-0,08, evren %+0,40 / %-0,36; 4 saat (18:21 / 19:21) — yükselen 10 %-2,77 / %-2,37, düşen 10 %+3,33 / %+2,30, evren %+0,85 / %+0,37; 24 saat (30 Ara 22:21 / 23:21 giriş) — yükselen 10 %-1,82 / %+0,01, düşen 10 %-2,51 / %-2,68, evren %-1,35 / %-1,42 (yorum yok).
- Y2 tarama 21 ölçüm (4 yeni). Brüt, 1 saat (giriş 21:41 / 22:41 UTC): atlas_yukselen %+0,15 / %+0,16, atlas_dengeli %+0,33 / %+0,24, atlas_volatil %+0,38 / %-0,07, tv_sayfa %-0,14 / %-0,11, evren %+0,22 / %-0,31. 4 saat (18:41 / 19:41): atlas_yukselen %-2,69 / %-2,37, atlas_dengeli %-1,88 / %-0,56, atlas_volatil %-0,91 / %-0,15, tv_sayfa %-3,22 / %-0,71, evren %+0,68 / %+0,40 (yorum yok).
- kesit 13 kayıt (yeni yok), M1 sürüm 2 sürüyor (son 23:25 UTC, veri gecikmesi ortanca ~143 ms). k1_golge boş.
- Bildirim eşiklerinin hiçbiri tetiklenmedi. Nöbet hiçbir şeyi değiştirmedi.

## 2027-01-01 05:27 (İstanbul) bulut nöbeti
- Sağlık: atlas-lab ÇALIŞIYOR. `canli-veri` son commit 02:07 UTC (~20 dk önce), heartbeat 02:06:51 UTC; 93 parite, 26 varyant yüklü, döngü medyan 18,8 ms / p95 24,5 ms, ağ 0,14 sn. Eşitleme 01:07 ve 02:07'de düzenli geldi. Sunucu kodu son güncelleme 31 Ara 11:22 UTC (yeni yok). Bileşen hatası yok.
- Hatalar: yeni hata yok (son kayıt hâlâ 30 Ara 06:31 UTC tek seferlik DNS hatası). TradingView engeli (403/429) belirtisi yok. gaps.jsonl dalda yok → kayıtlı boşluk yok.
- İşlemler: değişmedi — 16 işlem, 0 kazanan, -2,27 USDT, ort. %-0,28; hepsi boşluksuz ve emeklilik öncesi. **Bu nöbette yeni kapanan işlem: 0.**
- Basit aile — 1 Oca 00:10 UTC günlük kaydı geldi (gecikme 0, kaçan gün 0): KT1 kapısı KAPALI (14 aday) → KT1, KT1-R, KT1b pozisyonsuz, %0. E1 ve KT1-A kapısı açık; bugün giriş/çıkış yok. Kayıt değerleri: E1 253,26 USDT (%+1,31), E1-R %+0,24, E2/E2-K %+2,00, KT1-A 245,98 USDT (%-1,61), KT1-A-R 245,83 (%-1,67); ALTUT-SEPET %+1,61, ALTUT-BTCETH %+3,54 (yorum yok).
- basit_kt5 20 kayıt (1 yeni): UNI 24 saat brüt %-4,71 / net %-4,94. Y1 91 ölçüm (6 yeni): 1 saat (giriş 23:21 / 00:21 UTC) — yükselen 10 brüt %+1,81 / %-0,24, düşen 10 %-0,31 / %-0,38, evren %+0,23 / %-0,32; 4 saat (20:21 / 21:21) — yükselen 10 %-2,15 / %-1,30, düşen 10 %+1,61 / %-0,54, evren %+0,41 / %-0,12; 24 saat (31 Ara 00:21 / 01:21 giriş) — yükselen 10 %-1,35 / %-7,20, düşen 10 %-2,23 / %-3,95, evren %-1,76 / %-4,06 (yorum yok).
- Y2 tarama 25 ölçüm (4 yeni). Brüt, 1 saat (giriş 23:41 / 00:41 UTC): atlas_yukselen %+1,86 / %-2,33, atlas_dengeli %+2,02 / %-2,36, atlas_volatil %+2,39 / %-1,93, tv_sayfa %-1,08 / %-1,23, evren %+0,14 / %-0,18. 4 saat (20:41 / 21:41): atlas_yukselen %-3,09 / %+1,94, atlas_dengeli %-2,54 / %+0,28, atlas_volatil %-1,39 / %+1,20, tv_sayfa %-1,87 / %-0,73, evren %+0,39 / %-0,12 (yorum yok).
- kesit 14 kayıt (1 yeni, 00:10 UTC), M1 sürüm 2 sürüyor (son 01:25 UTC, veri gecikmesi ortanca ~138 ms). k1_golge boş.
- Bildirim eşiklerinin hiçbiri tetiklenmedi. Nöbet hiçbir şeyi değiştirmedi.

## 2027-01-01 07:27 (İstanbul) bulut nöbeti
- Sağlık: atlas-lab ÇALIŞIYOR. `canli-veri` son commit 04:07 UTC (~20 dk önce), heartbeat 04:06:51 UTC; 93 parite, 26 varyant yüklü, döngü medyan 18,9 ms / p95 25,8 ms, ağ 0,12 sn. Eşitleme 03:07 ve 04:07'de düzenli geldi. Sunucu kodu son güncelleme 31 Ara 11:22 UTC (yeni yok). Bileşen hatası yok.
- Hatalar: yeni hata yok (son kayıt hâlâ 30 Ara 06:31 UTC tek seferlik DNS hatası). TradingView engeli (403/429) belirtisi yok. gaps.jsonl dalda yok → kayıtlı boşluk yok.
- İşlemler: değişmedi — 16 işlem, 0 kazanan, -2,27 USDT, ort. %-0,28; hepsi boşluksuz ve emeklilik öncesi. **Bu nöbette yeni kapanan işlem: 0.**
- Basit aile: yeni günlük kayıt yok (son 1 Oca 00:10 UTC; sonraki 2 Oca 00:10 UTC). KT1 kapısı KAPALI → KT1, KT1-R, KT1b pozisyonsuz, %0. Kayıt değerleri önceki nöbetle aynı: E1 %+1,31, E1-R %+0,24, E2/E2-K %+2,00, KT1-A %-1,61, KT1-A-R %-1,67.
- basit_kt5 21 kayıt (1 yeni): BCH 4 saat brüt %-1,03 / net %-1,28. Y1 97 ölçüm (6 yeni): 1 saat (giriş 01:21 / 02:21 UTC) — yükselen 10 brüt %+0,19 / %-0,33, düşen 10 %+0,09 / %+1,37, evren %+0,06 / %+0,30; 4 saat (22:21 / 23:21) — yükselen 10 %+1,70 / %+2,03, düşen 10 %-0,73 / %+0,19, evren %-0,38 / %+0,24; 24 saat (31 Ara 02:21 / 03:21 giriş) — yükselen 10 %-7,31 / %-6,15, düşen 10 %-2,60 / %-1,77, evren %-3,37 / %-3,23 (yorum yok).
- Y2 tarama 29 ölçüm (4 yeni). Brüt, 1 saat (giriş 01:41 / 02:41 UTC): atlas_yukselen %+1,44 / %+1,53, atlas_dengeli %+1,80 / %+1,65, atlas_volatil %+1,82 / %+1,29, tv_sayfa %+0,43 / %+0,47, evren %+0,50 / %+0,08. 4 saat (22:41 / 23:41): atlas_yukselen %+2,66 / %+4,00, atlas_dengeli %+0,27 / %+3,41, atlas_volatil %+0,61 / %+1,65, tv_sayfa %-0,77 / %-0,12, evren %+0,14 / %+0,57 (yorum yok).
- kesit 14 kayıt (yeni yok), M1 sürüm 2 sürüyor (son 03:25 UTC, veri gecikmesi ortanca ~138 ms). k1_golge boş.
- Bildirim eşiklerinin hiçbiri tetiklenmedi. Nöbet hiçbir şeyi değiştirmedi.

## 2027-01-01 09:40 (İstanbul) koordinatör — K14 M1 karar aracı
- Kuyrukta yalnız K7 (pazartesi) vardı; koordinatör K14'ü ekledi ve yaptı: `python3 -m lab.analiz.m1_karar <canli dizini>`. M1'in 7 gün kuralı (kahin maliyeti aşan oran < %5 → ufuk kapanır; 250 ms gecikmeli brüt − (%0,20 + spread) günler arası t ≥ 3 → varyant adayı, yoksa konu kapanır) şimdiye kadar kodda yoktu; karar günü 6 Oca, K7'den önce.
- Belirtilmemiş boşluklar (pencere = sürüm 2'nin ilk UTC günü + 6 gün, gün içi n ağırlığı, spread tanımı, en az 5 gün, 12 sınama yalnız aday çıkarsa) DENEMELER 2027-01-01 09:30'a kod yazılmadan önce commit edildi (ca66c2f); eşikler değişmedi.
- pytest 321 geçti (12 yeni), ruff temiz. Commit 1425c88. Çevrimdışı araç; canlı döngü değişmedi, dağıtım gerekmez. canli-veri 06:07 UTC ile duman testi: "ARA BAKIŞ — KARAR DEĞİL", 3 geçerli gün; sonuçlara yorum yok.
- M1 veri kalitesi: 51 başarılı koşu, 1 hata (30 Ara 06:31 DNS), 30 Ara 21 + 1, 31 Ara 24/24, 5 parite tam, veri gecikmesi ortanca 140 ms. Ortam: bulut kabına `hypothesis` yeniden kuruldu, depo değişmedi.

## 2027-01-01 09:27 (İstanbul) bulut nöbeti
- Sağlık: atlas-lab ÇALIŞIYOR. `canli-veri` son commit 06:07 UTC (~20 dk önce), heartbeat 06:06:51 UTC; 93 parite, 26 varyant yüklü, döngü medyan 19,1 ms / p95 23,0 ms, ağ 0,17 sn. Eşitleme 05:07 ve 06:07'de düzenli geldi. Sunucu kodu son güncelleme 31 Ara 11:22 UTC (yeni yok). Bileşen hatası yok.
- Hatalar: yeni hata yok (son kayıt hâlâ 30 Ara 06:31 UTC tek seferlik DNS hatası). TradingView engeli (403/429) belirtisi yok. gaps.jsonl dalda yok → kayıtlı boşluk yok.
- İşlemler: değişmedi — 16 işlem, 0 kazanan, -2,27 USDT, ort. %-0,28; hepsi boşluksuz ve emeklilik öncesi. **Bu nöbette yeni kapanan işlem: 0.**
- Basit aile: yeni günlük kayıt yok (son 1 Oca 00:10 UTC; sonraki 2 Oca 00:10 UTC). KT1 kapısı KAPALI → KT1, KT1-R, KT1b pozisyonsuz, %0. Kayıt değerleri aynı: E1 %+1,31, E1-R %+0,24, E2/E2-K %+2,00, KT1-A %-1,61, KT1-A-R %-1,67.
- basit_kt5 22 kayıt (1 yeni): SOL 24 saat brüt %-2,09 / net %-2,32. Y1 103 ölçüm (6 yeni): 1 saat (giriş 03:21 / 04:21 UTC) — yükselen 10 brüt %+0,91 / %-0,58, düşen 10 %-0,23 / %-0,67, evren %+0,12 / %-0,22; 4 saat (00:21 / 01:21) — yükselen 10 %+1,18 / %+0,21, düşen 10 %+0,09 / %+0,80, evren %+0,12 / %+0,24; 24 saat (31 Ara 04:21 / 05:21 giriş) — yükselen 10 %-7,66 / %-8,19, düşen 10 %+1,07 / %+1,25, evren %-3,61 / %-3,71 (yorum yok).
- Y2 tarama 33 ölçüm (4 yeni). Brüt, 1 saat (giriş 03:41 / 04:41 UTC): atlas_yukselen %-1,75 / %-1,52, atlas_dengeli %-1,51 / %-0,73, atlas_volatil %-1,80 / %-0,98, tv_sayfa %-0,04 / %-0,65, evren %-0,34 / %+0,10. 4 saat (00:41 / 01:41): atlas_yukselen %-0,69 / %+0,05, atlas_dengeli %-0,50 / %+1,21, atlas_volatil %-1,46 / %+0,50, tv_sayfa %+0,38 / %+0,15, evren %+0,11 / %+0,33 (yorum yok).
- kesit 15 kayıt (1 yeni, 04:10 UTC), M1 sürüm 2 sürüyor (57 koşu, son 05:25 UTC, veri gecikmesi ortanca ~137 ms). k1_golge boş.
- Bildirim eşiklerinin hiçbiri tetiklenmedi. Nöbet hiçbir şeyi değiştirmedi.

## 2027-01-01 11:27 (İstanbul) bulut nöbeti
- Sağlık: atlas-lab ÇALIŞIYOR. `canli-veri` son commit 08:07 UTC (~20 dk önce), heartbeat 08:06:51 UTC; 93 parite, 26 varyant yüklü, döngü medyan 19,3 ms / p95 24,8 ms, ağ 0,17 sn. Eşitleme 07:07 ve 08:07'de düzenli geldi. Sunucu kodu son güncelleme 31 Ara 11:22 UTC (yeni yok). Bileşen hatası yok.
- Hatalar: yeni hata yok (son kayıt hâlâ 30 Ara 06:31 UTC tek seferlik DNS hatası). TradingView engeli (403/429) belirtisi yok. gaps.jsonl dalda yok → kayıtlı boşluk yok.
- İşlemler: değişmedi — 16 işlem, 0 kazanan, -2,27 USDT, ort. %-0,28; hepsi boşluksuz ve emeklilik öncesi. **Bu nöbette yeni kapanan işlem: 0.**
- Basit aile: yeni günlük kayıt yok (son 1 Oca 00:10 UTC; sonraki 2 Oca 00:10 UTC). KT1 kapısı KAPALI → KT1, KT1-R, KT1b pozisyonsuz, %0. Kayıt değerleri aynı: E1 %+1,31, E1-R %+0,24, E2/E2-K %+2,00, KT1-A %-1,61, KT1-A-R %-1,67.
- basit_kt5 22 kayıt (yeni yok). Y1 109 ölçüm (6 yeni): 1 saat (giriş 05:21 / 06:21 UTC) — yükselen 10 brüt %-2,43 / %+1,46, düşen 10 %+0,20 / %-0,03, evren %0,00 / %+0,64; 4 saat (02:21 / 03:21) — yükselen 10 %-2,05 / %+0,35, düşen 10 %+0,61 / %-0,51, evren %+0,20 / %+0,57; 24 saat (31 Ara 06:21 / 07:21 giriş) — yükselen 10 %-9,53 / %-8,57, düşen 10 %+1,00 / %+5,01, evren %-3,41 / %-2,23 (yorum yok).
- Y2 tarama 37 ölçüm (4 yeni). Brüt, 1 saat (giriş 05:41 / 06:41 UTC): atlas_yukselen %+2,22 / %+0,40, atlas_dengeli %-0,04 / %-0,07, atlas_volatil %+0,25 / %-0,70, tv_sayfa %+0,02 / %+0,50, evren %+0,48 / %+0,07. 4 saat (02:41 / 03:41): atlas_yukselen %-1,97 / %-3,06, atlas_dengeli %-0,66 / %-1,96, atlas_volatil %-0,92 / %-2,83, tv_sayfa %-0,85 / %-0,03, evren %+0,23 / %+0,28 (yorum yok).
- kesit 15 kayıt (yeni yok), M1 sürüm 2 sürüyor (58 başarılı koşu + 1 hata, son 07:25 UTC, veri gecikmesi ortanca ~140 ms). k1_golge boş.
- Bildirim eşiklerinin hiçbiri tetiklenmedi. Nöbet hiçbir şeyi değiştirmedi.

## 2027-01-01 13:00 (İstanbul) — Veri denetimi (sahip sordu: "veriyi doğru biriktiriyor musun")
- Canlı daldaki kayıtlar tarandı: P1, Y1, Y2, KT5'te eksik/tekrar saat ve bozuk satır yok; M1'de 1 eksik saat (30 Ara 06 UTC). Küçük kusurlar: 2 parite-günde gün devri gecikmesi (JASMY, SUN), 6 ters kotasyon.
- Eklendi (ölçüm/strateji mantığı değişmedi): `fiyat_kontrol.jsonl` (saatlik; TradingView son fiyatı ile Binance orta fiyatı farkı: n, ortanca, p95, en kötü 3) ve heartbeat'te `disk_bos_gb`. Nöbet: disk_bos_gb < 5 ya da ortanca fark > %0,1 ise bildir.

## 2027-01-01 13:27 (İstanbul) bulut nöbeti
- Sağlık: atlas-lab ÇALIŞIYOR. `canli-veri` son commit 10:07 UTC (~20 dk önce), heartbeat 10:06:48 UTC; 93 parite, 26 varyant yüklü, döngü medyan 17,1 ms / p95 30,7 ms, ağ 0,13 sn, **disk boş 43,77 GB** (eşik 5 GB). Eşitleme 09:07, 10:01 (ara) ve 10:07'de geldi. Sunucu kodu 10:00:57 UTC'de güncellendi (guncelle.log: 31dbc34 → 51a4a35; bu kimlik origin/main'de yok — ana dal ucu d453a1e, kontrol edilmeli). Bileşen hatası yok.
- `fiyat_kontrol.jsonl` henüz dalda yok (güncelleme 10:00'da geldi; ilk saatlik kayıt sonraki eşitlemede bekleniyor). Fark eşiği bu nöbette sınanamadı.
- Hatalar: yeni hata yok (son kayıt hâlâ 30 Ara 06:31 UTC tek seferlik DNS hatası). TradingView engeli (403/429) belirtisi yok. gaps.jsonl dalda yok → kayıtlı boşluk yok. probe_binance 10:00 UTC: REST 200.
- İşlemler: değişmedi — 16 işlem, 0 kazanan, -2,27 USDT, ort. %-0,28; hepsi boşluksuz ve emeklilik öncesi. **Bu nöbette yeni kapanan işlem: 0.**
- Basit aile: yeni günlük kayıt yok (son 1 Oca 00:10 UTC). KT1 kapısı KAPALI → KT1, KT1-R, KT1b pozisyonsuz, %0. Kayıt değerleri aynı: E1 %+1,31, E1-R %+0,24, E2/E2-K %+2,00, KT1-A %-1,61, KT1-A-R %-1,67.
- basit_kt5 22 kayıt (yeni yok). Y1 115 ölçüm (6 yeni): 1 saat (giriş 07:21 / 08:21 UTC) — yükselen 10 brüt %-1,32 / %+0,85, düşen 10 %-1,07 / %+0,58, evren %-0,28 / %-0,03; 4 saat (04:21 / 05:21) — yükselen 10 %-2,27 / %-0,32, düşen 10 %-1,07 / %-0,63, evren %+0,23 / %+0,44; 24 saat (31 Ara 08:21 / 09:21 giriş) — yükselen 10 %-9,02 / %-7,60, düşen 10 %+2,77 / %+5,63, evren %-2,23 / %-1,90 (yorum yok).
- Y2 tarama 41 ölçüm (4 yeni). Brüt, 1 saat (giriş 07:41 / 08:41 UTC): atlas_yukselen %-1,39 / %+0,39, atlas_dengeli %-0,70 / %+1,88, atlas_volatil %+0,13 / %+0,85, tv_sayfa %-0,38 / %-0,10, evren %-0,23 / %+0,04. 4 saat (04:41 / 05:41): atlas_yukselen %-1,75 / %+3,03, atlas_dengeli %-0,61 / %+0,83, atlas_volatil %-1,09 / %+0,90, tv_sayfa %-0,88 / %-0,18, evren %+0,38 / %+0,37 (yorum yok).
- kesit 16 kayıt (1 yeni, 08:10 UTC), M1 sürüm 2 sürüyor (60 başarılı koşu + 1 hata, son 09:25 UTC, veri gecikmesi ortanca ~138 ms). k1_golge boş.
- Bildirim eşiklerinin hiçbiri tetiklenmedi. Nöbet hiçbir şeyi değiştirmedi.

## 2027-01-01 15:27 (İstanbul) bulut nöbeti
- Sağlık: atlas-lab ÇALIŞIYOR. `canli-veri` son commit 12:07 UTC (~20 dk önce), heartbeat 12:06:48 UTC; 93 parite, 26 varyant yüklü, döngü medyan 18,5 ms / p95 22,3 ms, ağ 0,17 sn, disk boş 43,75 GB (eşik 5 GB). Eşitleme 11:07 ve 12:07'de düzenli geldi. Bileşen hatası yok.
- Önceki nöbetin açık sorusu çözüldü: sunucudaki 51a4a35 `uretim` dalının ucu ("Dağıtım: fiyat karşılaştırması ve disk izleme"); d453a1e ile kod farkı yok (yalnız docs/ ve data/ dosyaları dağıtım dalında yok). Yeni sunucu güncellemesi yok.
- `fiyat_kontrol.jsonl` geldi (2 kayıt, 10:00 / 11:00 UTC): 92 parite, TradingView–Binance fark ortancası %0,044 ve %0,036 (eşik %0,1), p95 ~%0,20; en kötü BTTC %1,27, WLFI %0,75, BONK %0,26 (iki kayıtta aynı — kalıcı kaynak farkı olabilir, yorum yok).
- Hatalar: yeni hata yok (son kayıt hâlâ 30 Ara 06:31 UTC tek seferlik DNS hatası). TradingView engeli (403/429) belirtisi yok. gaps.jsonl dalda yok → kayıtlı boşluk yok.
- İşlemler: değişmedi — 16 işlem, 0 kazanan, -2,27 USDT, ort. %-0,28; hepsi boşluksuz ve emeklilik öncesi. **Bu nöbette yeni kapanan işlem: 0.**
- Basit aile: yeni günlük kayıt yok (son 1 Oca 00:10 UTC; sonraki 2 Oca 00:10 UTC). KT1 kapısı KAPALI → KT1, KT1-R, KT1b pozisyonsuz, %0. Kayıt değerleri aynı: E1 %+1,31, E1-R %+0,24, E2/E2-K %+2,00, KT1-A %-1,61, KT1-A-R %-1,67.
- basit_kt5 23 kayıt (1 yeni): JASMY 1 saat brüt %+0,39 / net %-0,58. Y1 121 ölçüm (6 yeni): 1 saat (giriş 09:21 / 10:21 UTC) — yükselen 10 brüt %+2,71 / %-1,83, düşen 10 %-1,20 / %+1,00, evren %+0,36 / %+0,47; 4 saat (06:21 / 07:21) — yükselen 10 %+3,73 / %+0,89, düşen 10 %-1,36 / %-1,08, evren %+0,72 / %+0,53; 24 saat (31 Ara 10:21 / 11:21 giriş) — yükselen 10 %-9,06 / %-7,11, düşen 10 %+1,03 / %+0,23, evren %-2,07 / %-1,55 (yorum yok).
- Y2 tarama 46 ölçüm (5 yeni; ilk 24 saat ölçümü geldi). Brüt, 1 saat (giriş 09:41 / 10:41 UTC): atlas_yukselen %+2,46 / %-0,50, atlas_dengeli %+3,67 / %-0,79, atlas_volatil %-0,35 / %-0,84, tv_sayfa %-0,36 / %-0,43, evren %+0,31 / %+0,15. 4 saat (06:41 / 07:41): atlas_yukselen %+3,40 / %+0,78, atlas_dengeli %+5,12 / %+3,59, atlas_volatil %-0,92 / %+0,66, tv_sayfa %-0,66 / %-1,24, evren %+0,17 / %+0,27. 24 saat (31 Ara 11:41): atlas_yukselen %-8,23, atlas_dengeli %-6,92, atlas_volatil %-1,96, tv_sayfa %-6,85, evren %-1,24 (yorum yok).
- kesit 16 kayıt (yeni yok), M1 sürüm 2 sürüyor (62 başarılı koşu + 1 hata, son 11:25 UTC, veri gecikmesi ortanca ~134 ms). k1_golge boş.
- Bildirim eşiklerinin hiçbiri tetiklenmedi. Nöbet hiçbir şeyi değiştirmedi.

## 2027-01-01 17:27 (İstanbul) bulut nöbeti
- Sağlık: atlas-lab ÇALIŞIYOR. `canli-veri` son commit 14:07 UTC (~20 dk önce), heartbeat 14:06:48 UTC; 93 parite, 26 varyant yüklü, döngü medyan 18,9 ms / p95 23,4 ms, ağ 0,22 sn, disk boş 43,73 GB (eşik 5 GB). Eşitleme 13:07 ve 14:07'de düzenli geldi. Yeni sunucu güncellemesi yok (son 10:00:57 UTC, 51a4a35). Bileşen hatası yok.
- `fiyat_kontrol.jsonl` 4 kayıt (2 yeni, 12:00 / 13:00 UTC): 92 parite, fark ortancası %0,045 ve %0,049 (eşik %0,1), p95 %0,24–0,26; en kötü BTTC %1,27 ve WLFI %0,75–0,76 sürüyor, üçüncü sırada SENT %0,28 / APT %0,42 (yorum yok).
- Hatalar: yeni hata yok (son kayıt hâlâ 30 Ara 06:31 UTC tek seferlik DNS hatası). TradingView engeli (403/429) belirtisi yok. gaps.jsonl dalda yok → kayıtlı boşluk yok.
- İşlemler: değişmedi — 16 işlem, 0 kazanan, -2,27 USDT, ort. %-0,28; hepsi boşluksuz ve emeklilik öncesi. **Bu nöbette yeni kapanan işlem: 0.**
- Basit aile: yeni günlük kayıt yok (son 1 Oca 00:10 UTC; sonraki 2 Oca 00:10 UTC). KT1 kapısı KAPALI → KT1, KT1-R, KT1b pozisyonsuz, %0. Kayıt değerleri aynı: E1 %+1,31, E1-R %+0,24, E2/E2-K %+2,00, KT1-A %-1,61, KT1-A-R %-1,67.
- basit_kt5 23 kayıt (yeni yok). Y1 127 ölçüm (6 yeni): 1 saat (giriş 11:21 / 12:21 UTC) — yükselen 10 brüt %-0,43 / %-1,16, düşen 10 %+0,11 / %+0,23, evren %-0,14 / %+0,18; 4 saat (08:21 / 09:21) — yükselen 10 %+0,21 / %-0,70, düşen 10 %+0,37 / %-0,13, evren %+0,57 / %+0,85; 24 saat (31 Ara 12:21 / 13:21 giriş) — yükselen 10 %-5,80 / %-4,77, düşen 10 %+2,94 / %+3,41, evren %-1,28 / %-1,24 (yorum yok).
- Y2 tarama 52 ölçüm (6 yeni). Brüt, 1 saat (giriş 11:41 / 12:41 UTC): atlas_yukselen %-2,14 / %-3,66, atlas_dengeli %-1,40 / %-2,04, atlas_volatil %-1,49 / %-2,04, tv_sayfa %-0,64 / %-0,44, evren %-0,02 / %+0,19. 4 saat (08:41 / 09:41): atlas_yukselen %+0,13 / %-3,07, atlas_dengeli %+3,06 / %-0,98, atlas_volatil %+0,43 / %-2,04, tv_sayfa %-1,07 / %-0,68, evren %+0,50 / %+0,72. 24 saat (31 Ara 12:41 / 13:41): atlas_yukselen %-7,51 / %-7,20, atlas_dengeli %-5,90 / %-6,24, atlas_volatil %-1,06 / %-4,00, tv_sayfa %-5,61 / %-4,64, evren %-1,37 / %-1,00 (yorum yok).
- kesit 17 kayıt (1 yeni, 12:10 UTC), M1 sürüm 2 sürüyor (64 başarılı koşu + 1 hata, son 13:25 UTC, veri gecikmesi ortanca ~140 ms). k1_golge boş.
- Bildirim eşiklerinin hiçbiri tetiklenmedi. Nöbet hiçbir şeyi değiştirmedi.

## 2027-01-01 19:27 (İstanbul) bulut nöbeti
- Sağlık: atlas-lab ÇALIŞIYOR. `canli-veri` son commit 16:07 UTC (~20 dk önce), heartbeat 16:06:48 UTC; 93 parite, 26 varyant yüklü, döngü medyan 19,1 ms / p95 25,3 ms, ağ 0,20 sn, disk boş 43,72 GB (eşik 5 GB). Eşitleme 15:07 ve 16:07'de düzenli geldi. Yeni sunucu güncellemesi yok (son 10:00:57 UTC, 51a4a35). Bileşen hatası yok.
- `fiyat_kontrol.jsonl` 6 kayıt (2 yeni, 14:00 / 15:00 UTC): 92 parite, fark ortancası %0,082 ve %0,033 (eşik %0,1), p95 %0,25–0,26; en kötü BTTC %1,27 ve WLFI %0,75 sürüyor, üçüncü sırada PYTH %0,29 / SENT %0,42 (yorum yok).
- Hatalar: yeni hata yok (son kayıt hâlâ 30 Ara 06:31 UTC tek seferlik DNS hatası). TradingView engeli (403/429) belirtisi yok. gaps.jsonl dalda yok → kayıtlı boşluk yok.
- İşlemler: değişmedi — 16 işlem, 0 kazanan, -2,27 USDT, ort. %-0,28; hepsi boşluksuz ve emeklilik öncesi. **Bu nöbette yeni kapanan işlem: 0.**
- Basit aile: yeni günlük kayıt yok (son 1 Oca 00:10 UTC; sonraki 2 Oca 00:10 UTC). KT1 kapısı KAPALI → KT1, KT1-R, KT1b pozisyonsuz, %0. Kayıt değerleri aynı: E1 %+1,31, E1-R %+0,24, E2/E2-K %+2,00, KT1-A %-1,61, KT1-A-R %-1,67.
- basit_kt5 25 kayıt (2 yeni): JASMY 4 saat brüt %+0,39 / net %-0,58 (1 saatlik kayıtla aynı değer — düşük fiyatlı paritede aynı fiyat adımı olabilir, izlenecek), TIA 1 saat brüt %-1,88 / net %-2,15. Y1 133 ölçüm (6 yeni): 1 saat (giriş 13:21 / 14:21 UTC) — yükselen 10 brüt %-2,77 / %-2,89, düşen 10 %+0,09 / %+0,06, evren %-0,22 / %-0,45; 4 saat (10:21 / 11:21) — yükselen 10 %-4,80 / %-4,82, düşen 10 %+1,78 / %-0,56, evren %+0,31 / %-0,56; 24 saat (31 Ara 14:21 / 15:21 giriş) — yükselen 10 %-4,78 / %-4,32, düşen 10 %+1,20 / %+2,88, evren %-1,34 / %-0,08 (yorum yok).
- Y2 tarama 58 ölçüm (6 yeni). Brüt, 1 saat (giriş 13:41 / 14:41 UTC): atlas_yukselen %-0,53 / %-1,95, atlas_dengeli %-1,27 / %-0,57, atlas_volatil %-1,27 / %-0,57, tv_sayfa %-0,27 / %-0,75, evren %-0,67 / %-0,02. 4 saat (10:41 / 11:41): atlas_yukselen %-6,85 / %-8,63, atlas_dengeli %-5,01 / %-5,03, atlas_volatil %-2,97 / %-5,17, tv_sayfa %-0,59 / %-1,84, evren %-0,36 / %-0,52. 24 saat (31 Ara 14:41 / 15:41): atlas_yukselen %-6,69 / %-4,70, atlas_dengeli %-6,63 / %-3,47, atlas_volatil %-4,00 / %-1,77, tv_sayfa %-3,93 / %-4,70, evren %-1,39 / %+0,25 (yorum yok).
- kesit 17 kayıt (yeni yok), M1 sürüm 2 sürüyor (66 başarılı koşu + 1 hata, son 15:25 UTC, veri gecikmesi ortanca ~142 ms). k1_golge boş.
- Bildirim eşiklerinin hiçbiri tetiklenmedi. Nöbet hiçbir şeyi değiştirmedi.

## 2027-01-01 21:27 (İstanbul) bulut nöbeti
- Sağlık: atlas-lab ÇALIŞIYOR. `canli-veri` son commit 18:07 UTC (~20 dk önce), heartbeat 18:06:48 UTC; 93 parite, 26 varyant yüklü, döngü medyan 19,0 ms / p95 23,8 ms, ağ 0,37 sn (öncekilerden yüksek, eşik yok), disk boş 43,70 GB (eşik 5 GB). Eşitleme 17:07 ve 18:07'de düzenli geldi. Yeni sunucu güncellemesi yok (son 10:00:57 UTC, 51a4a35). Bileşen hatası yok.
- `fiyat_kontrol.jsonl` 8 kayıt (2 yeni, 16:41 / 17:41 UTC): 92 parite, fark ortancası %0,039 ve %0,039 (eşik %0,1), p95 %0,20–0,26; en kötü BTTC %1,27 ve WLFI %0,75 sürüyor, üçüncü sırada PYTH %0,56 / BONK %0,26 (yorum yok).
- Hatalar: yeni hata yok (son kayıt hâlâ 30 Ara 06:31 UTC tek seferlik DNS hatası). TradingView engeli (403/429) belirtisi yok. gaps.jsonl dalda yok → kayıtlı boşluk yok.
- İşlemler: değişmedi — 16 işlem, 0 kazanan, -2,27 USDT, ort. %-0,28; hepsi boşluksuz ve emeklilik öncesi. **Bu nöbette yeni kapanan işlem: 0.**
- Basit aile: yeni günlük kayıt yok (son 1 Oca 00:10 UTC; sonraki 2 Oca 00:10 UTC). KT1 kapısı KAPALI → KT1, KT1-R, KT1b pozisyonsuz, %0. Kayıt değerleri aynı: E1 %+1,31, E1-R %+0,24, E2/E2-K %+2,00, KT1-A %-1,61, KT1-A-R %-1,67.
- basit_kt5 27 kayıt (2 yeni): LTC 1 saat brüt %+0,85 / net %+0,65, TIA 4 saat brüt %-2,74 / net %-2,93. Y1 139 ölçüm (6 yeni): 1 saat (giriş 15:21 / 16:21 UTC) — yükselen 10 brüt %-0,29 / %-0,75, düşen 10 %+0,37 / %+0,08, evren %+0,26 / %+0,41; 4 saat (12:21 / 13:21) — yükselen 10 %-5,27 / %-3,90, düşen 10 %+0,47 / %+0,80, evren %-0,14 / %+0,06; 24 saat (31 Ara 16:21 / 17:21 giriş) — yükselen 10 %-4,01 / %-2,01, düşen 10 %+1,44 / %+3,71, evren %+1,07 / %+2,02 (yorum yok).
- Y2 tarama 64 ölçüm (6 yeni). Brüt, 1 saat (giriş 15:41 / 16:41 UTC): atlas_yukselen %-1,63 / %+0,88, atlas_dengeli %-1,65 / %+1,40, atlas_volatil %+0,26 / %+1,00, tv_sayfa %+1,37 / %+0,43, evren %+0,19 / %+0,44. 4 saat (12:41 / 13:41): atlas_yukselen %-5,94 / %-1,11, atlas_dengeli %-3,59 / %-0,13, atlas_volatil %-3,59 / %-0,13, tv_sayfa %+0,67 / %+1,97, evren %-0,22 / %+0,03. 24 saat (31 Ara 16:41 / 17:41): atlas_yukselen %-1,36 / %-1,77, atlas_dengeli %+0,91 / %+1,36, atlas_volatil %-1,15 / %-0,30, tv_sayfa %-0,75 / %-2,50, evren %+1,16 / %+1,94 (yorum yok).
- kesit 18 kayıt (1 yeni, 16:10 UTC), M1 sürüm 2 sürüyor (68 başarılı koşu + 1 hata, son 17:25 UTC, veri gecikmesi ortanca ~145 ms). k1_golge boş.
- Bildirim eşiklerinin hiçbiri tetiklenmedi. Nöbet hiçbir şeyi değiştirmedi.

## 2027-01-01 23:40 (İstanbul) koordinatör — K15 fiyat_kontrol ve fiyat adımı denetimi
- Kuyrukta yalnız pazartesi K7 vardı; K15 eklendi ve yapıldı (d5ca2db). `python3 -m lab.analiz.veri_kalitesi` artık fiyat_kontrol.jsonl (süreklilik, ortanca > %0,1, kalıcı aykırıların yarım spread ile açıklanması) ve "fiyat adımı kısıtlı" pariteleri yazar; +3 test, pytest 325 geçti, ruff temiz.
- Bulgu: BTTC %1,27 / WLFI %0,75 / BONK %0,26 kalıcı farkı = kesitteki en dar spread'in yarısı (TV close son işlem, bid ya da ask'ta). Veri hatası değil; kâğıt dolumlar temkinli taraftan olduğu için sonuca iyimserlik katmıyor. SENT/PYTH/APT/QNT tekil aşımları TV bayatlığıyla uyumlu.
- 8 parite fiyat adımı kısıtlı (en dar spread > %0,2): BTTC, WLFI, BONK, JASMY, ENS, SHIB, PEPE, ETC. JASMY KT5 1 sa = 4 sa brüt (%+0,39) tek fiyat adımı; hata değil. Ayrıntı docs/arastirma/veri_kalitesi.md "Ek — K15".
- Canlı kod değişmedi; dağıtım gerekmez. Sıradaki: K7 (pazartesi 4 Oca, 28 gün öncesi yalnız veri kalitesi), M1 kararı 6 Oca.

## 2027-01-01 23:27 (İstanbul) bulut nöbeti
- Sağlık: atlas-lab ÇALIŞIYOR. `canli-veri` son commit 20:07 UTC (~20 dk önce), heartbeat 20:06:48 UTC; 93 parite, 26 varyant yüklü, döngü medyan 19,3 ms / p95 23,8 ms, ağ 0,13 sn (önceki nöbetteki 0,37 sn'den geri indi), disk boş 43,68 GB (eşik 5 GB). Eşitleme 19:07 ve 20:07'de düzenli geldi. Yeni sunucu güncellemesi yok (son 10:00:57 UTC, 51a4a35). Bileşen hatası yok.
- `fiyat_kontrol.jsonl` 10 kayıt (2 yeni, 18:41 / 19:41 UTC): 92 parite, fark ortancası %0,038 ve %0,039 (eşik %0,1), p95 %0,20–0,24; en kötü BTTC %1,27 ve WLFI %0,76 sürüyor (K15: yarım spread, veri hatası değil), üçüncü sırada BONK %0,26 / QNT %0,33.
- Hatalar: yeni hata yok (son kayıt hâlâ 30 Ara 06:31 UTC tek seferlik DNS hatası). TradingView engeli (403/429) belirtisi yok. gaps.jsonl dalda yok → kayıtlı boşluk yok.
- İşlemler: değişmedi — 16 işlem, 0 kazanan, -2,27 USDT, ort. %-0,28; hepsi boşluksuz ve emeklilik öncesi. **Bu nöbette yeni kapanan işlem: 0.**
- Basit aile: yeni günlük kayıt yok (son 1 Oca 00:10 UTC; sonraki 2 Oca 00:10 UTC). KT1 kapısı KAPALI → KT1, KT1-R, KT1b pozisyonsuz, %0. Kayıt değerleri aynı: E1 %+1,31, E1-R %+0,24, E2/E2-K %+2,00, KT1-A %-1,61, KT1-A-R %-1,67.
- basit_kt5 29 kayıt (2 yeni): LTC 4 saat brüt %+1,18 / net %+0,95, QNT 24 saat brüt %+10,55 / net %+10,17. Y1 145 ölçüm (6 yeni): 1 saat (giriş 17:21 / 18:21 UTC) — yükselen 10 brüt %-0,00 / %+0,72, düşen 10 %+0,19 / %-0,08, evren %-0,53 / %-0,03; 4 saat (14:21 / 15:21) — yükselen 10 %+0,24 / %+1,64, düşen 10 %+1,29 / %-0,03, evren %-0,30 / %+0,00; 24 saat (31 Ara 18:21 / 19:21 giriş) — yükselen 10 %-2,98 / %-2,63, düşen 10 %+3,77 / %+2,12, evren %+1,35 / %+1,15 (yorum yok).
- Y2 tarama 70 ölçüm (6 yeni). Brüt, 1 saat (giriş 17:41 / 18:41 UTC): atlas_yukselen %-0,16 / %+1,49, atlas_dengeli %-1,09 / %+0,91, atlas_volatil %-0,20 / %+1,25, tv_sayfa %-2,18 / %-0,13, evren %-0,58 / %+0,07. 4 saat (14:41 / 15:41): atlas_yukselen %+0,34 / %+1,38, atlas_dengeli %+1,59 / %+1,18, atlas_volatil %+1,59 / %+3,01, tv_sayfa %+0,84 / %+0,57, evren %+0,10 / %+0,11. 24 saat (31 Ara 18:41 / 19:41): atlas_yukselen %-2,62 / %-1,70, atlas_dengeli %-1,05 / %+0,55, atlas_volatil %-0,87 / %+0,76, tv_sayfa %-3,08 / %+0,07, evren %+1,12 / %+1,19 (yorum yok).
- kesit 18 kayıt (yeni yok), M1 sürüm 2 sürüyor (70 başarılı koşu + 1 hata, son 19:25 UTC, veri gecikmesi ortanca ~140 ms). k1_golge boş.
- Bildirim eşiklerinin hiçbiri tetiklenmedi. Nöbet hiçbir şeyi değiştirmedi.

## 2027-01-02 01:30 (İstanbul) koordinatör — K16 V25/V26 değerlendirme aracı ve K7 provası
- Kuyrukta yalnız pazartesi K7 vardı; K7'nin "V25/V26 raporu" kısmı için araç yoktu (lab/rapor.py yalnız toplam yazar). K16 eklendi ve yapıldı (24dea37): `python3 -m lab.analiz.v25_degerlendirme <canli dizini>` — 2026-12-12 kabul ölçütü + V25 − V26 "ayrışma" (Welch %90 GA, işlem başı), tutma-saati başı, çıkış nedenleri, dönem/DSR/V26 popülasyonu/rejim/pay, kesinti dışlama. Uygulama ayrıntıları DENEMELER 2027-01-02 01:30'da, hiç işlem yokken yazıldı. +7 test, pytest 332 geçti, ruff temiz.
- Sunucuda V25/V26 işlemi 0: beklenen durum. İlk başlatmada yalnız 139 görüntüyle ısındı (29 Ara 21:33 UTC); 50 × 4 sa bar şartıyla tahmini ısınma **7 Oca 00:00 UTC**. V25'in 28 günlük değerlendirmesi fiilen o tarihten sonra birikir.
- K7 provası (canli-veri 22:07 UTC): paralel, yukselen, tarama, basit.degerlendirme, basit.duyarlilik, veri_kalitesi, m1_karar — 7'si de hatasız çalıştı; sonuçlara yorum yok.
- Not: heartbeat'te emekli V05/V07/V09/V11/V15–V18/V24'ün emeklilik öncesi açılmış pozisyonları "açık" görünmeye devam ediyor (29 Ara'dan beri kapanmadı); emekli defter, sonuçlara girmez — ana sohbetin bilgisine.
- Canlı kod değişmedi; dağıtım gerekmez. Sıradaki: K7 (pazartesi 4 Oca), M1 kararı 6 Oca.

## 2027-01-02 01:27 (İstanbul) bulut nöbeti
- Sağlık: atlas-lab ÇALIŞIYOR. `canli-veri` son commit 22:07 UTC (~20 dk önce), heartbeat 22:06:48 UTC; 93 parite, 26 varyant yüklü, döngü medyan 19,4 ms / p95 26,5 ms, ağ 0,22 sn, disk boş 43,67 GB (eşik 5 GB). Eşitleme 21:07 ve 22:07'de düzenli geldi. Yeni sunucu güncellemesi yok (son 10:00:57 UTC, 51a4a35). Bileşen hatası yok.
- `fiyat_kontrol.jsonl` 12 kayıt (2 yeni, 20:41 / 21:41 UTC): 92 parite, fark ortancası %0,039 ve %0,065 (eşik %0,1), p95 %0,19–0,27; en kötü BTTC %1,27 ve WLFI %0,76–0,78 sürüyor (K15: yarım spread), üçüncü sırada BONK %0,26 / JASMY %0,39 (JASMY K15'te fiyat adımı kısıtlı listesinde).
- Hatalar: yeni hata yok (son kayıt hâlâ 30 Ara 06:31 UTC tek seferlik DNS hatası). TradingView engeli (403/429) belirtisi yok. gaps.jsonl dalda yok → kayıtlı boşluk yok.
- İşlemler: değişmedi — 16 işlem, 0 kazanan, -2,27 USDT, ort. %-0,28; hepsi boşluksuz ve emeklilik öncesi. **Bu nöbette yeni kapanan işlem: 0.** V25/V26 ısınmada (tahmini 7 Oca 00:00 UTC).
- Basit aile: yeni günlük kayıt yok (son 1 Oca 00:10 UTC; sonraki 2 Oca 00:10 UTC). KT1 kapısı KAPALI → KT1, KT1-R, KT1b pozisyonsuz, %0. Kayıt değerleri aynı: E1 %+1,31, E1-R %+0,24, E2/E2-K %+2,00, KT1-A %-1,61, KT1-A-R %-1,67.
- basit_kt5 29 kayıt (yeni yok). Y1 151 ölçüm (6 yeni): 1 saat (giriş 19:21 / 20:21 UTC) — yükselen 10 brüt %+0,70 / %-1,93, düşen 10 %+0,26 / %-1,49, evren %-0,03 / %-2,11; 4 saat (16:21 / 17:21) — yükselen 10 %-1,22 / %-1,27, düşen 10 %+0,44 / %-1,22, evren %-0,23 / %-2,67; 24 saat (31 Ara 20:21 / 21:21 giriş) — yükselen 10 %-1,98 / %-3,74, düşen 10 %+1,85 / %-3,18, evren %+1,09 / %-1,33 (yorum yok).
- Y2 tarama 76 ölçüm (6 yeni). Brüt, 1 saat (giriş 19:41 / 20:41 UTC): atlas_yukselen %+2,54 / %-3,90, atlas_dengeli %+2,07 / %-3,76, atlas_volatil %+2,08 / %-3,77, tv_sayfa %-0,46 / %-2,12, evren %-0,22 / %-2,04. 4 saat (16:41 / 17:41): atlas_yukselen %+4,36 / %+0,07, atlas_dengeli %+3,67 / %-1,34, atlas_volatil %+4,44 / %-0,71, tv_sayfa %-2,02 / %-5,43, evren %-0,29 / %-2,71. 24 saat (31 Ara 20:41 / 21:41): atlas_yukselen %-3,44 / %-1,30, atlas_dengeli %-0,20 / %-0,56, atlas_volatil %-0,39 / %-1,62, tv_sayfa %-0,76 / %-2,30, evren %+0,77 / %-1,60 (yorum yok; son saatte evren geneli ~%-2 düştü).
- kesit 19 kayıt (1 yeni, 20:10 UTC), M1 sürüm 2 sürüyor (72 başarılı koşu + 1 hata, son 21:25 UTC, veri gecikmesi ortanca ~140 ms). k1_golge boş.
- Bildirim eşiklerinin hiçbiri tetiklenmedi. Nöbet hiçbir şeyi değiştirmedi.

## 2027-01-02 03:27 (İstanbul) bulut nöbeti
- Sağlık: atlas-lab ÇALIŞIYOR. `canli-veri` son commit 00:07 UTC (~20 dk önce), heartbeat 00:06:48 UTC; 93 parite, 26 varyant yüklü, döngü medyan 19,4 ms / p95 25,2 ms, ağ 0,33 sn, disk boş 43,65 GB (eşik 5 GB). Eşitleme 23:07 ve 00:07'de düzenli geldi. Yeni sunucu güncellemesi yok (son 1 Oca 10:00:57 UTC, 51a4a35). Bileşen hatası yok.
- `fiyat_kontrol.jsonl` 14 kayıt (2 yeni, 22:41 / 23:41 UTC): 92 parite, fark ortancası %0,055 ve %0,046 (eşik %0,1), p95 %0,20–0,25; en kötü BTTC %1,27 ve WLFI %0,78–0,79 sürüyor (K15: yarım spread), üçüncü sırada JASMY %0,58 / GNO %0,35.
- Hatalar: yeni hata yok (son kayıt hâlâ 30 Ara 06:31 UTC tek seferlik DNS hatası). TradingView engeli (403/429) belirtisi yok. gaps.jsonl dalda yok → kayıtlı boşluk yok.
- İşlemler: değişmedi — 16 işlem, 0 kazanan, -2,27 USDT, ort. %-0,28; hepsi boşluksuz ve emeklilik öncesi. **Bu nöbette yeni kapanan işlem: 0.** V25/V26 ısınmada (tahmini 7 Oca 00:00 UTC).
- Basit aile: 2 Oca günlük kaydı henüz dalda yok (00:10 UTC'de yazılır, 00:07 eşitlemesinden sonra; 01:07'de gelmeli). Son kayıt (1 Oca) değerleri aynı: KT1 kapısı KAPALI → KT1, KT1-R, KT1b pozisyonsuz, %0; E1 %+1,31, E1-R %+0,24, E2/E2-K %+2,00, KT1-A %-1,61, KT1-A-R %-1,67.
- basit_kt5 31 kayıt (2 yeni): BCH 24 saat brüt %-2,22 / net %-2,52, LTC 1 saat brüt %-0,78 / net %-1,13. Y1 157 ölçüm (6 yeni): 1 saat (giriş 21:21 / 22:21 UTC) — yükselen 10 brüt %-0,41 / %-0,48, düşen 10 %+0,15 / %-1,31, evren %+0,07 / %-1,38; 4 saat (18:21 / 19:21) — yükselen 10 %-1,42 / %-2,08, düşen 10 %-1,42 / %-2,99, evren %-2,07 / %-3,34; 24 saat (31 Ara 22:21 / 23:21 giriş) — yükselen 10 %+0,07 / %-1,64, düşen 10 %-2,45 / %-4,55, evren %-1,61 / %-2,71 (yorum yok).
- Y2 tarama 82 ölçüm (6 yeni). Brüt, 1 saat (giriş 21:41 / 22:41 UTC): atlas_yukselen %-0,25 / %-0,58, atlas_dengeli %-0,49 / %-0,82, atlas_volatil %-0,60 / %-0,96, tv_sayfa %-0,70 / %-0,26, evren %-0,05 / %-1,10. 4 saat (18:41 / 19:41): atlas_yukselen %+0,42 / %-2,02, atlas_dengeli %-0,96 / %-3,21, atlas_volatil %-1,09 / %-3,24, tv_sayfa %-3,49 / %-3,96, evren %-2,20 / %-3,33. 24 saat (31 Ara 22:41 / 23:41): atlas_yukselen %-0,92 / %-1,78, atlas_dengeli %-1,26 / %-0,49, atlas_volatil %-2,94 / %-4,07, tv_sayfa %-2,44 / %-4,41, evren %-1,86 / %-2,70 (yorum yok; piyasa geneli düşüş sürüyor).
- kesit 19 kayıt (yeni yok), M1 sürüm 2 sürüyor (74 başarılı koşu + 1 hata, son 23:25 UTC, veri gecikmesi ortanca ~137 ms). k1_golge boş.
- Bildirim eşiklerinin hiçbiri tetiklenmedi. Nöbet hiçbir şeyi değiştirmedi.

## 2027-01-02 05:27 (İstanbul) bulut nöbeti
- Sağlık: atlas-lab ÇALIŞIYOR. `canli-veri` son commit 02:07 UTC (~20 dk önce), heartbeat 02:06:49 UTC; 93 parite, 26 varyant yüklü, döngü medyan 20,0 ms / p95 28,0 ms, ağ 0,15 sn, disk boş 43,63 GB. Eşitleme düzenli. Yeni sunucu güncellemesi yok (son 1 Oca 10:00:57 UTC, 51a4a35). Bileşen hatası yok.
- `fiyat_kontrol.jsonl` 16 kayıt (2 yeni, 00:41 / 01:41 UTC): fark ortancası %0,08 ve %0,038 (eşik %0,1), p95 %0,22–0,26; en kötü BTTC %1,27, WLFI %0,80–0,81 (K15), üçüncü BONK %0,28 / SHIB %0,52.
- Hatalar: yeni hata yok (son hâlâ 30 Ara 06:31 UTC tek DNS hatası). TradingView engeli belirtisi yok. gaps.jsonl yok → kayıtlı boşluk yok.
- İşlemler: değişmedi — 16 işlem, 0 kazanan, -2,27 USDT, ort. %-0,28; hepsi boşluksuz, emeklilik öncesi. **Yeni kapanan işlem: 0.** V25/V26 ısınmada (tahmini 7 Oca 00:00 UTC).
- Basit aile: 2 Oca günlük kaydı geldi (00:10 UTC, gecikme 0,1 dk, kaçan gün 0). KT1 kapısı KAPALI (11 aday) → KT1, KT1-R, KT1b pozisyonsuz, %0. E1 ve KT1-A kapıları açık, bugün giriş/çıkış yok. Birikimli getiri (1 Oca → 2 Oca): E1 %+1,31 → %-1,65, E1-R %+0,24 → %-3,45, E2/E2-K %+2,00 → %-0,37, KT1-A %-1,61 → %-4,40, KT1-A-R %-1,67 → %-3,40; al-tut sepet %-1,41, BTC/ETH %-0,74 (yorum yok; piyasa geneli düşüş).
- basit_kt5 32 kayıt (1 yeni: LTC 4 saat brüt %-2,36 / net %-2,66). Y1 163 ölçüm, Y2 tarama 88 ölçüm (6'şar yeni; son 1 saatlik: Y1 evren brüt %-0,66, Y2 evren brüt %+0,57; yorum yok).
- kesit 20 kayıt (1 yeni, 2 Oca 00:10 UTC), M1 sürüm 2 sürüyor (76 başarılı koşu + 1 hata, son 01:25 UTC). k1_golge boş.
- Bildirim eşiklerinin hiçbiri tetiklenmedi. Nöbet hiçbir şeyi değiştirmedi.

## 2027-01-02 07:27 (İstanbul) bulut nöbeti
- Sağlık: atlas-lab ÇALIŞIYOR. `canli-veri` son commit 04:07 UTC (~20 dk önce), heartbeat 04:06:49 UTC; 93 parite, 26 varyant yüklü, döngü medyan 19,9 ms / p95 25,4 ms, ağ 0,20 sn, disk boş 43,62 GB. Eşitleme 03:07 ve 04:07'de düzenli geldi. Yeni sunucu güncellemesi yok (son 1 Oca 10:00:57 UTC, 51a4a35). Bileşen hatası yok.
- `fiyat_kontrol.jsonl` 18 kayıt (2 yeni, 02:41 / 03:41 UTC): fark ortancası %0,038 ve %0,047 (eşik %0,1), p95 %0,20; en kötü BTTC %1,27, WLFI %0,80 (K15), üçüncü GNO %0,30 / BONK %0,28.
- Hatalar: yeni hata yok (son hâlâ 30 Ara 06:31 UTC tek DNS hatası). TradingView engeli belirtisi yok. gaps.jsonl yok → kayıtlı boşluk yok.
- İşlemler: değişmedi — 16 işlem, 0 kazanan, -2,27 USDT, ort. %-0,28; hepsi boşluksuz, emeklilik öncesi. **Yeni kapanan işlem: 0.** V25/V26 ısınmada (tahmini 7 Oca 00:00 UTC).
- Basit aile: yeni günlük kayıt yok (son 2 Oca 00:10 UTC). KT1 kapısı KAPALI → KT1, KT1-R, KT1b pozisyonsuz, %0. Değerler aynı: E1 %-1,65, E1-R %-3,45, E2/E2-K %-0,37, KT1-A %-4,40, KT1-A-R %-3,40.
- basit_kt5 32 kayıt (yeni yok). Y1 169 ölçüm, Y2 tarama 94 ölçüm (6'şar yeni; son 1 saatlik: Y1 evren brüt %-0,63, Y2 evren brüt %-0,23; yorum yok).
- kesit 20 kayıt (yeni yok), M1 sürüm 2 sürüyor (78 başarılı koşu + 1 hata, son 03:25 UTC, veri gecikmesi ortanca ~139 ms). k1_golge boş.
- Bildirim eşiklerinin hiçbiri tetiklenmedi. Nöbet hiçbir şeyi değiştirmedi.

## 2027-01-02 09:27 (İstanbul) bulut nöbeti
- Sağlık: atlas-lab ÇALIŞIYOR. `canli-veri` son commit 06:07 UTC (~20 dk önce), heartbeat 06:06:49 UTC; 93 parite, 26 varyant yüklü, döngü medyan 19,9 ms / p95 24,2 ms, ağ 0,17 sn, disk boş 43,59 GB. Eşitleme 05:07 ve 06:07'de düzenli geldi. Yeni sunucu güncellemesi yok (son 1 Oca 10:00:57 UTC, 51a4a35).
- `fiyat_kontrol.jsonl` 20 kayıt (2 yeni, 04:41 / 05:41 UTC): fark ortancası %0,036 ve %0,040 (eşik %0,1), p95 %0,20; en kötü BTTC %1,27, WLFI %0,80–0,81 (K15), üçüncü BONK %0,28.
- Hatalar: errors_son200'de yeni hata yok (son hâlâ 30 Ara 06:31 UTC tek DNS hatası). TradingView engeli (403/429) belirtisi yok. gaps.jsonl yok → kayıtlı boşluk yok.
- M1 (ms_deney): 81 koşu, 79 başarılı + 2 hata; **yeni hata 05:25 UTC `WebSocketConnectionClosedException` (Binance akışı bağlantısı koptu; ağ sınıfı, tek sefer, TradingView değil)**. 04:25 koşusu başarılı (veri gecikmesi ortanca ~134 ms). 06:25 koşusunun başarılı olup olmadığı sonraki nöbette görülecek.
- İşlemler: değişmedi — 16 işlem, 0 kazanan, -2,27 USDT, ort. %-0,28; hepsi boşluksuz, emeklilik öncesi. **Yeni kapanan işlem: 0.** V25/V26 ısınmada (tahmini 7 Oca 00:00 UTC).
- Basit aile: yeni günlük kayıt yok (son 2 Oca 00:10 UTC). KT1 kapısı KAPALI → KT1, KT1-R, KT1b pozisyonsuz, %0. Değerler aynı: E1 %-1,65, E1-R %-3,45, E2/E2-K %-0,37, KT1-A %-4,40, KT1-A-R %-3,40.
- basit_kt5 33 kayıt (1 yeni: FIL 1 saat brüt %-0,61 / net %-0,83). Y1 175 ölçüm, Y2 tarama 100 ölçüm (6'şar yeni; son 1 saatlik: Y1 evren brüt %+0,04, Y2 evren brüt %-0,27; yorum yok).
- kesit 21 kayıt (1 yeni, 04:10 UTC). k1_golge boş.
- Bildirim eşiklerinin hiçbiri tetiklenmedi. Nöbet hiçbir şeyi değiştirmedi.

## 2027-01-02 12:30 (İstanbul) koordinatör — K17 basit aile karar sağlaması
- Kuyrukta yalnız pazartesi K7 vardı; 28. gün değerlendirmesinden önce en değerli veri kalitesi adımı olarak K17 eklendi ve yapıldı (1cbdf49): `python3 -m lab.analiz.basit_saglama <canli dizini>` — her basit_gunluk kaydı aynı ts'li kesit görüntüsüyle ilan metninden bağımsız yeniden hesaplanır (aday, kapı, felaket/trend_bitti, giriş, hedef_n), KT1-R/E1-R/KT1-A-R tohum 20261216 ile yeniden oynatılır, pozisyon sürekliliği, E2 ağırlıkları, değerleme. +8 test (gerçek BasitAile simülasyonu temiz; kurcalanmış giriş/dolum/tohum/değer/E2 yakalanıyor). pytest 340 geçti, ruff temiz.
- Sonuç (canli-veri be95896, 29 Ara → 2 Oca, 5 karar günü): **139 kontrol uyumlu, 0 UYUŞMAZLIK**, 0 sınırda; 1 doğrulanamadı (29 Ara'da kesit henüz yoktu). Program kuralı ilan edildiği gibi uyguluyor; getiriye bakılmadı.
- Not: basit_trades.jsonl henüz oluşmadı çünkü hiçbir basit lot kapanmadı (eşitleme listesinde var); çıkış en erken 5 Oca (E1, 7 gün asgari tutma) ve 7 Oca (KT1-A) mümkün, sağlama o zaman felaket/trend_bitti'yi de gerçek çıkışla sınar. Ortama `hypothesis` kurmak gerekti (4 test dosyası için; kod sorunu değil).
- Canlı kod değişmedi; dağıtım gerekmez. K7 komut listesine sağlama eklendi. Sıradaki: K7 (pazartesi 4 Oca), M1 kararı 6 Oca.

## 2027-01-02 11:27 (İstanbul) bulut nöbeti
- Sağlık: atlas-lab ÇALIŞIYOR. `canli-veri` son commit 08:07 UTC (~20 dk önce), heartbeat 08:06:49 UTC; 93 parite, 26 varyant yüklü, döngü medyan 20,1 ms / p95 25,8 ms, ağ 0,37 sn, disk boş 43,58 GB. Eşitleme 07:07 ve 08:07'de düzenli geldi. Yeni sunucu güncellemesi yok (son 1 Oca 10:00:57 UTC, 51a4a35).
- `fiyat_kontrol.jsonl` 22 kayıt (2 yeni, 06:41 / 07:41 UTC): fark ortancası %0,079 ve %0,041 (eşik %0,1), p95 %0,28 / %0,22; en kötü BTTC %1,27, WLFI %0,80 (K15), üçüncü VET %0,70 / GNO %0,29.
- Hatalar: errors_son200'de yeni hata yok (son hâlâ 30 Ara 06:31 UTC tek DNS hatası). TradingView engeli belirtisi yok. gaps.jsonl yok → kayıtlı boşluk yok.
- M1 (ms_deney): 83 koşu, 81 başarılı + 2 hata; 06:25 ve 07:25 koşuları başarılı (05:25 kopması tek sefer kaldı; veri gecikmesi ortanca ~139 ms).
- İşlemler: değişmedi — 16 işlem, 0 kazanan, -2,27 USDT, ort. %-0,28; hepsi boşluksuz, emeklilik öncesi. **Yeni kapanan işlem: 0.** V25/V26 ısınmada (tahmini 7 Oca 00:00 UTC).
- Basit aile: yeni günlük kayıt yok (son 2 Oca 00:10 UTC). KT1 kapısı KAPALI → KT1, KT1-R, KT1b pozisyonsuz, %0. Değerler aynı: E1 %-1,65, E1-R %-3,45, E2/E2-K %-0,37, KT1-A %-4,40, KT1-A-R %-3,40.
- basit_kt5 34 kayıt (1 yeni: FIL 4 saat brüt %-2,00 / net %-2,20). Y1 181 ölçüm, Y2 tarama 106 ölçüm (6'şar yeni; yorum yok). kesit 21 kayıt (yeni yok). k1_golge boş.
- Bildirim eşiklerinin hiçbiri tetiklenmedi. Nöbet hiçbir şeyi değiştirmedi.

## 2027-01-02 13:27 (İstanbul) bulut nöbeti
- Sağlık: atlas-lab ÇALIŞIYOR. `canli-veri` son commit 10:07 UTC (~20 dk önce), heartbeat 10:06:49 UTC; 93 parite, 26 varyant yüklü, döngü medyan 20,3 ms / p95 24,7 ms, ağ 0,18 sn, disk boş 43,56 GB. Eşitleme 09:07 ve 10:07'de düzenli geldi. Yeni sunucu güncellemesi yok (son 1 Oca 10:00:57 UTC, 51a4a35). Bileşen hatası yok.
- `fiyat_kontrol.jsonl` 24 kayıt (2 yeni, 08:41 / 09:41 UTC): fark ortancası %0,087 ve %0,041 (eşik %0,1), p95 %0,28 / %0,27; en kötü BTTC %1,27, WLFI %0,80–0,81 (K15), üçüncü GNO %0,74 / NEXO %0,31.
- Hatalar: errors_son200'de yeni hata yok (son hâlâ 30 Ara 06:31 UTC tek DNS hatası). TradingView engeli belirtisi yok. gaps.jsonl yok → kayıtlı boşluk yok.
- M1 (ms_deney): 85 koşu, 83 başarılı + 2 hata (yeni hata yok); 08:25 ve 09:25 koşuları başarılı (veri gecikmesi ortanca ~134 ms).
- İşlemler: değişmedi — 16 işlem, 0 kazanan, -2,27 USDT, ort. %-0,28; hepsi boşluksuz, emeklilik öncesi. **Yeni kapanan işlem: 0.** V25/V26 ısınmada (tahmini 7 Oca 00:00 UTC).
- Basit aile: yeni günlük kayıt yok (son 2 Oca 00:10 UTC). KT1 kapısı KAPALI → KT1, KT1-R, KT1b pozisyonsuz, %0. Değerler aynı: E1 %-1,65, E1-R %-3,45, E2/E2-K %-0,37, KT1-A %-4,40, KT1-A-R %-3,40.
- basit_kt5 34 kayıt (yeni yok). Y1 187 ölçüm, Y2 tarama 112 ölçüm (6'şar yeni; son 1 saatlik: Y1 evren brüt %+0,42, Y2 evren brüt %+0,24; yorum yok). kesit 22 kayıt (1 yeni, 08:10 UTC). k1_golge boş.
- Bildirim eşiklerinin hiçbiri tetiklenmedi. Nöbet hiçbir şeyi değiştirmedi.

## 2027-01-02 15:27 (İstanbul) bulut nöbeti
- Sağlık: atlas-lab ÇALIŞIYOR. `canli-veri` son commit 12:07 UTC (~20 dk önce), heartbeat 12:06:49 UTC; 93 parite, 26 varyant yüklü, döngü medyan 20,0 ms / p95 24,3 ms, ağ 0,49 sn (önceki nöbetlerden yüksek ama sınır içinde), disk boş 43,54 GB. Eşitleme 11:07 ve 12:07'de düzenli geldi. Yeni sunucu güncellemesi yok (son 1 Oca 10:00:57 UTC, 51a4a35). Bileşen hatası yok.
- `fiyat_kontrol.jsonl` 26 kayıt (2 yeni, 10:41 / 11:41 UTC): fark ortancası %0,031 ve %0,048 (eşik %0,1), p95 %0,25 / %0,20; en kötü BTTC %1,27, WLFI %0,80 (K15), üçüncü BONK %0,28.
- Hatalar: errors_son200'de yeni hata yok (son hâlâ 30 Ara 06:31 UTC tek DNS hatası). TradingView engeli belirtisi yok. gaps.jsonl yok → kayıtlı boşluk yok.
- M1 (ms_deney): 87 koşu, 85 başarılı + 2 hata (yeni hata yok); 10:25 ve 11:25 koşuları başarılı (veri gecikmesi ortanca ~134–137 ms).
- İşlemler: değişmedi — 16 işlem, 0 kazanan, -2,27 USDT, ort. %-0,28; hepsi boşluksuz, emeklilik öncesi. **Yeni kapanan işlem: 0.** V25/V26 ısınmada (tahmini 7 Oca 00:00 UTC).
- Basit aile: yeni günlük kayıt yok (son 2 Oca 00:10 UTC). KT1 kapısı KAPALI → KT1, KT1-R, KT1b pozisyonsuz, %0. Değerler aynı: E1 %-1,65, E1-R %-3,45, E2/E2-K %-0,37, KT1-A %-4,40, KT1-A-R %-3,40.
- basit_kt5 36 kayıt (2 yeni: JASMY 24 saat brüt %-3,86 / net %-4,42; VET 1 saat brüt %+0,24 / net %-0,12). Y1 193 ölçüm, Y2 tarama 118 ölçüm (6'şar yeni; son 1 saatlik: Y1 evren brüt %+0,33, Y2 evren brüt %-0,15; yorum yok). kesit 22 kayıt (yeni yok). k1_golge boş.
- Bildirim eşiklerinin hiçbiri tetiklenmedi. Nöbet hiçbir şeyi değiştirmedi.

## 2027-01-02 17:27 (İstanbul) bulut nöbeti
- Sağlık: atlas-lab ÇALIŞIYOR. `canli-veri` son commit 14:07 UTC (~20 dk önce), heartbeat 14:06:49 UTC; 93 parite, 26 varyant yüklü, döngü medyan 20,1 ms / p95 25,8 ms, ağ 0,13 sn, disk boş 43,53 GB. Eşitleme 13:07 ve 14:07'de düzenli geldi. Yeni sunucu güncellemesi yok (son 1 Oca 10:00:57 UTC, 51a4a35). Bileşen hatası yok.
- `fiyat_kontrol.jsonl` 28 kayıt (2 yeni, 12:41 / 13:41 UTC): fark ortancası %0,041 ve %0,064 (eşik %0,1), p95 %0,20 / %0,29; en kötü BTTC %1,27, WLFI %0,80 (K15), üçüncü BONK %0,28 / JASMY %0,60.
- Hatalar: errors_son200'de yeni hata yok (son hâlâ 30 Ara 06:31 UTC tek DNS hatası). TradingView engeli belirtisi yok. gaps.jsonl yok → kayıtlı boşluk yok.
- M1 (ms_deney): 89 koşu, 87 başarılı + 2 hata (yeni hata yok); 12:25 ve 13:25 koşuları başarılı (veri gecikmesi ortanca ~145 / 139 ms).
- İşlemler: değişmedi — 16 işlem, 0 kazanan, -2,27 USDT, ort. %-0,28; hepsi boşluksuz, emeklilik öncesi. **Yeni kapanan işlem: 0.** V25/V26 ısınmada (tahmini 7 Oca 00:00 UTC).
- Basit aile: yeni günlük kayıt yok (son 2 Oca 00:10 UTC). KT1 kapısı KAPALI → KT1, KT1-R, KT1b pozisyonsuz, %0. Değerler aynı: E1 %-1,65, E1-R %-3,45, E2/E2-K %-0,37, KT1-A %-4,40, KT1-A-R %-3,40.
- basit_kt5 38 kayıt (2 yeni: TIA 24 saat brüt %-11,37 / net %-11,58 — bugüne kadarki en büyük tek ölçüm kaybı; VET 4 saat brüt %-0,41 / net %-0,66). Y1 199 ölçüm, Y2 tarama 124 ölçüm (6'şar yeni; son 1 saatlik: Y1 evren brüt %-0,24, Y2 evren brüt %+0,21; yorum yok). kesit 23 kayıt (1 yeni, 12:10 UTC). k1_golge boş.
- Bildirim eşiklerinin hiçbiri tetiklenmedi. Nöbet hiçbir şeyi değiştirmedi.

## 2027-01-02 19:27 (İstanbul) bulut nöbeti
- Sağlık: atlas-lab ÇALIŞIYOR. `canli-veri` son commit 16:07 UTC (~20 dk önce), heartbeat 16:06:49 UTC; 93 parite, 26 varyant yüklü, döngü medyan 20,0 ms / p95 24,9 ms, ağ 0,17 sn, disk boş 43,51 GB. Eşitleme 15:07 ve 16:07'de düzenli geldi. Yeni sunucu güncellemesi yok (son 1 Oca 10:00:57 UTC, 51a4a35). Bileşen hatası yok.
- `fiyat_kontrol.jsonl` 30 kayıt (2 yeni, 14:41 / 15:41 UTC): fark ortancası %0,053 ve %0,048 (eşik %0,1), p95 %0,20; en kötü BTTC %1,27, WLFI %0,80–0,81 (K15), üçüncü BONK %0,28.
- Hatalar: errors_son200'de yeni hata yok (son hâlâ 30 Ara 06:31 UTC tek DNS hatası). TradingView engeli belirtisi yok. gaps.jsonl yok → kayıtlı boşluk yok.
- M1 (ms_deney): 91 koşu, 89 başarılı + 2 hata (yeni hata yok); 14:25 ve 15:25 koşuları başarılı (veri gecikmesi ortanca ~142 / 136 ms).
- İşlemler: değişmedi — 16 işlem, 0 kazanan, -2,27 USDT, ort. %-0,28; hepsi boşluksuz, emeklilik öncesi. **Yeni kapanan işlem: 0.** V25/V26 ısınmada (tahmini 7 Oca 00:00 UTC).
- Basit aile: yeni günlük kayıt yok (son 2 Oca 00:10 UTC). KT1 kapısı KAPALI → KT1, KT1-R, KT1b pozisyonsuz, %0. Değerler aynı: E1 %-1,65, E1-R %-3,45, E2/E2-K %-0,37, KT1-A %-4,40, KT1-A-R %-3,40.
- basit_kt5 39 kayıt (1 yeni: LTC 24 saat brüt %-2,68 / net %-2,97). Y1 205 ölçüm, Y2 tarama 130 ölçüm (6'şar yeni; son 1 saatlik: Y1 evren brüt %-0,08, Y2 evren brüt %-1,21; yorum yok). kesit 23 kayıt (yeni yok). k1_golge boş.
- Bildirim eşiklerinin hiçbiri tetiklenmedi. Nöbet hiçbir şeyi değiştirmedi.
