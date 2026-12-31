# KARARLAR

## ANA HEDEF (sahip, 2026-12-29) — her ajan önce bunu okur
Binance spot kriptoda **gerçek, tekrarlanabilir ve yüksek kâr** getiren bir uygulama. Her çalışma şu soruya hizmet eder:
"Bu, maliyetler ve kayma sonrası kâra bizi yaklaştırıyor mu?" Kademeler (madde 6) kâra giden yoldur, hedefin yerine geçmez.
Şans eseri kâr kanıt sayılmaz (rastgele kontrol, deneme sayısı düzeltmesi, ≥3 dönem); ama kanıtlanmış bir avantaj bulunduğunda
hedef onu büyütmektir (sermaye, pozisyon boyutu, daha çok parite/rejim).

## 2026-12-16 — Kırmızı takım + kripto konseyi sonrası yön
Dayanak: docs/arastirma/canli_mikro_yapi.md, kirmizi_takim_2026-12-15.md, kripto_konseyi_2026-12-16.md.

1. **Ufuk:** Dakika ve saat ölçeğinde yeni giriş sinyali eklenmez. Ölçülen kısa vadeli etkiler %0,01–0,10, maliyet ~%0,27; TV verisi 30–120 sn bayat.
   Ana yön: günde bir karar, 3–14 gün tutma. Saat ölçeği yalnız veto ve ölçüm için.
2. **Mevcut V01–V24:** Kayıtlı oldukları için çalışmaya devam eder (değiştirilmez); yeni kısa vadeli eşleri açılmaz.
3. **Açılacak (entegrasyonda DENEMELER.md'ye önceden yazılarak):**
   - KT1 mutlak trend (30 günlük getiri > 0 ise içeride, değilse USDT), günlük karar; eşli rastgele kontrol KT1-R; al-tut sepeti referansı.
   - KT1b aynı kural yalnız BTC/ETH.
   - KT5 ufuk merdiveni (aynı rastgele girişe 1 sa / 4 sa / 24 sa / 7 gün sabit çıkış) — maliyet ve ufuk ölçümü.
   - Sadık ATLAS V25 + aynı çıkışlı rastgele eşi (sahibin kendi yöntemini ölçmek için).
4. **Beklemede:** popülasyon motoru (çoklu test yükü), öğrenen katman, H1–H7, XA–XF, B3 eşleri — kodda kapalı bayrakla. KT2 (olay gölge çalışması) ve KT3 (kaskad sonrası alım) ikinci tur.
5. **Kural:** Veri yoksa giriş yok; kesinti sırasında açık kalan pozisyonların sonucu strateji kanıtı sayılmaz.
6. **Başarı kademeleri:** (1) zarar etmeyi bırakmak → (2) eşli rastgeleyi yenmek → (3) düşüş derinliğinde al-tut sepetini yenmek → (4) kabul ölçütüyle 3 dönem tekrar → (5) ancak sonra gerçek para konuşması (vergi durumu mali müşavirle teyit).
7. **Ajan bütçesi:** Aynı anda en fazla 2–3 ağır ajan.

### Sahip kararı bekleyen
- Ücretsiz salt okunur veri anahtarları (kural 1 kapsamı).
- Küçük gerçek emirle kayma ölçümü (kural 1 istisnası).
- Binance erişimi yasal bir ülkede sunucu (kural 3 kapsamı).
- Yeni başarı tanımı ve tek seferlik mühürlü geçmiş veri elemesi (kural 2).
- Mac internet kesintileri (çalışma süresi ~%7).

## 2026-12-21 — Vergi
Sahip: "Türkiye'de kriptoda vergi yok; spot alıp satacağız." Kontrol (web, 12-21): kriptoya özel vergi yürürlükte değil.
2 Mart 2026 teklifi (on binde 3 işlem vergisi + SPK'lı platformlarda %10 stopaj) bir kaynağa göre 27 Mart 2026'da geri çekildi.
Karar: maliyet modelinde vergi yok. Düzenleme çıkarsa on binde 3 maliyete eklenir (komisyonun ~%30'u kadar). Gerçek paraya geçerken yeniden kontrol.

## 2026-12-29 23:21 — Kural 3 yorumu: sunucudan Binance açık piyasa verisi (sahip izni)
Sahip izin verdi: Oracle sunucusu (İsveç, Stockholm) Binance'in herkese açık, anahtarsız piyasa verisini (WebSocket bookTicker/aggTrade/depth, REST market uçları) OKUYABİLİR.
Sınırlar: vekil sunucu, VPN, ayna yok; API anahtarı yok; emir yok; erişim reddedilirse (451/403) zorlanmaz, yalnız kaydedilir.
Hukuk notu: Binance global Türkiye'de SPK listesinde değil; gerçek paraya geçiş ayrı bir karar.
Amaç: (1) milisaniye–saniye ölçeğinde kâğıt deney ve gecikme/kotasyon ömrü ölçümü (rastgele kontrollü), (2) TradingView'ın 30–120 sn bayat verisi yerine gerçek zamanlı fiyat.

## 2026-12-29 23:55 — Baştan sona yeniden değerlendirme (docs/denetim/2026-12-29_yeniden_degerlendirme.md)
1. V01–V24 sunucuda EMEKLİ (12-16 madde 2'nin yerine geçer): yeni işlem açmazlar, raporlarda tek satır "emekli" yazılır. Kod değişmedi.
2. Paralellik = parite sayısı, varyant sayısı değil. Ana araç P1 (lab/paralel.py). Popülasyon motoru `taslak/yarim-isler` dalında arşivlendi.
3. M1 milisaniye ölçümü sunucuda; karar kuralı DENEMELER.md'de.
4. Sunucu verisi depo dışında (/var/lib/atlas/canli). Depodaki data/canli/ Mac laboratuvarının geçmişidir; sunucu sonuçlarıyla toplanmaz.
5. Dağıtım: ana sohbet `uretim` dalını ilerletir; sunucu 10 dk'da bir çeker, sağlıksızsa geri döner. Koordinatör `uretim`e yazmaz.
6. Teori + ampirik: her deneyin teorik beklentisi ve karar kuralı veri gelmeden DENEMELER.md'ye yazılır.

## 2026-12-31 — Acele yok (sahip: "acele etme, doğru verilerle doğru aksiyonlar al")
Karar tarihleri DENEMELER.md'deki gibidir ve öne çekilmez. Tek günlük sonuçlarla varyant eklenmez, çıkarılmaz ya da değiştirilmez.
28 gün dolmadan yeni varyant yalnız sahip isterse açılır; o zamana kadar iş: veri kalitesi, hata düzeltme, teori.
