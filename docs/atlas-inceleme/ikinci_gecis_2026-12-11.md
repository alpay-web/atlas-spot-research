> Bağımsız ikinci geçiş (ayrı oturum, 2026-12-11 akşam). K1-K7 bulgularının tamamı chunk_B/C/F/G ile örtüşüyor; ilk incelemeyi doğrular.

# ATLAS v95.4 inceleme bulguları

Dosya: ATLAS_v95.4_DYNAMIC_ALL.py, 16.646 satır, 829 KB, 223 fonksiyon. Streamlit + Binance REST/WS + XGBoost + SQLite.
Config: atlas_config.json (gerçek API anahtarları içeriyordu, çalışma kopyasında REDACTED).

## Kapsam takibi
- Otomatik (16.646 satırın tamamı): ruff (F,E9,B,PL,S,ARG,RUF,PERF,SIM), bandit, vulture, radon. Çıktılar analysis/.
- Elle okunan satırlar: aşağıda "Okundu" bölümünde aralık aralık.

## Ortam kısıtları
- api.binance.com bulut ortamından HTTP 451 (restricted location). Canlı Binance verisi ancak kullanıcının Mac'inden.
- scanner.tradingview.com erişilebilir (top 100 listesi buradan).

## KRİTİK (para kaybettirebilir)
- K1 [3929-4200 _execute_sl_tp_order] `current_retry_count` ve `MAX_RETRIES` tanımsız (F821). SELL emri geçici bir hatayla
  başarısız olduğunda (ağ, rate limit, -1013 filtre vb.) 4159'da NameError: retry sayacı hiç artmaz, pozisyon CLOSING'de kalır,
  stop-loss satışı tekrar denenmez -> zarar büyüyebilir.
- K2 [3994 + 4194] Hayalet pozisyon yolunda `exec_lock.release()` iki kez çağrılıyor (önce elle, sonra finally) ->
  RuntimeError: release unlocked lock.
- K3 [4034-4043] Kısmi satışta sembol RAM'de yoksa `updated_pos` tanımsız -> NameError.
- K4 [3940-3942] dry_run=True iken SL/TP hiçbir şey yapmıyor (simüle bile etmiyor). Yani ATLAS'ın kendi DRY-RUN modu
  çıkışları ölçmüyor; bu modda "kâr" ölçülemez. Kâğıt üzerinde test için ayrı bir yürütme simülatörü şart.

- K5 [12098-12102 + 6388-6396] Sinyal ile SATIŞTA kayma koruması aktif: fiyat ref'in %slip_block_thr altına düştüyse
  (config: %0,2) SELL ENGELLENİYOR, status OPEN'a geri alınıyor. Yani fiyat hızla düşerken çıkış yapılamıyor; koruma tam ters
  yönde çalışıyor (çıkışlarda kayma engeli olmamalı).
- K6 [11764-11775, 11865-11873] BUY emri dolduktan SONRA "race"/"reservation hijacked" kontrolü başarısız olursa return ediliyor:
  coinler alınmış ama pozisyon kaydı yok -> SL/TP'siz, takip edilmeyen "yetim" pozisyon.
- K7 [6604 + 11718 + 11937-12011] DRY-RUN alım satırı ok="⚪" olduğu için 🟢 sayılmıyor -> DRY-RUN'da pozisyon HİÇ kaydedilmiyor,
  akış "PARTIAL FILL RECOVERY"ye düşüyor ve gerçek API anahtarıyla gerçek cüzdan bakiyesini sorgulayıp, cüzdanda o coin varsa
  RAM'de sahte pozisyon açıyor. Sonuç: ATLAS'ın DRY-RUN modu stratejiyi ölçemez.

## YÜKSEK
- Y1 [4074-4079] PnL ücretsiz hesaplanıyor (Binance spot ~%0,1 alış + %0,1 satış). Raporlanan kâr ~%0,2 şişik.

- Y2 [6345-6364, 6257-6270] Kayma kontrolü emir defterine değil, son işlem fiyatına bakıyor ve 60 sn'ye kadar bayat WS fiyatını
  kabul ediyor. Hızlı coinlerde 60 sn eski fiyatla "kayma yok" denip piyasa emri atılabilir. REST yedeğinde fetch_last_price iki kez
  çağrılıyor ve live = max(last, avg) -> SELL tarafında kontrol yanlı.
- Y3 [6527-6553] BUY quoteOrderQty emri 5xx/timeout alırsa "zombi emir" kontrolü YOK (SELL'de var). Kod hemen quantity ile ikinci BUY
  gönderiyor, aynı clientOrderId ile; ilk emir aslında dolmuşsa (piyasa emri açık kalmaz, ID tekrar kabul edilir) ÇİFT ALIM riski.
- Y4 [6576-6594] DRY-RUN dolumları son fiyattan, spread/derinlik/komisyon/gecikme olmadan. Gerçekçi değil -> simülatör gerekli.
- Y5 [6187-6332] Dinamik kayma: 4 seviye x 5 sn bekleme = girişte 15 sn'ye kadar gecikme; momentum girişlerinde fiyatı kovalar.
- Y6 [6556-6575] Durum sorgusu 18 sn sonra biterse (status NEW/UNKNOWN) satır 🔴 yazılıyor ama emir sonradan dolmuş olabilir.

- Y7 [11286, 11791, 11887] Arka plan thread'inde st.session_state okunuyor (Streamlit'te thread'den erişilemez) -> skor
  hep varsayılan 50, smart sizing ve analytics girişleri yanlış.
- Y8 [11959, 12075] base asset `symbol.replace("USDT","")...` ile çıkarılıyor; base_asset_of() varken tutarsız.
- Y9 Birimler: sl_pct varsayılanı bazı yerlerde 0.03 (oran gibi), config'te 1.0 (yüzde). get_trade_notional/auto_trade
  /D(100) ile yüzde kabul ediyor; dynamic_sltp 0.03 dönerse SL %0,03 olur. Doğrulanacak.

## ORTA / DÜŞÜK
- 63 adet try/except/pass (S110): hatalar sessizce yutuluyor; özellikle emir/DB yollarında tehlikeli. Liste: analysis/ruff.txt
- 39 `random` kullanımının hepsi log örneklemesi (sorun değil).
- 500. satırda return sonrası erişilemeyen kod; 30 kullanılmayan değişken; 3 gereksiz import.

## Okundu (elle)
- 1-60 (başlık/değişiklik notları)
- 3929-4200 (_execute_sl_tp_order)
- 6187-6616 (dynamic_slip_retry_order, _slip_exceeded, place_market_order_and_wait)
- 11251-12209 (get_trade_notional, manual_market_order_for, auto_trade)
