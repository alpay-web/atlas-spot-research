# Sunucuya taşıma (Oracle Cloud Always Free)

Amaç: lab'ı Mac yerine 7/24 açık bir sunucuda çalıştırmak (Mac'te çalışma süresi ~%7). Lab yalnız
scanner.tradingview.com'u okur; Binance'e bağlanmaz, emir/anahtar yok. Sunucunun bölgesi bu yüzden lab için önemsiz.
Binance'e yakınlık için bölge seçimi (ör. Tokyo) ayrı bir karardır ve kural 3 kapsamında sahibe aittir.

## Sahibin yapacakları (bir kez)
1. oracle.com/cloud/free → hesap. Parola, telefon doğrulaması ve kart bilgisini sahip girer.
2. **Ana bölge (home region) kalıcıdır.** Ücretsiz sunucular yalnız orada açılır. Frankfurt/Milano/Tokyo'da
   "Out of host capacity" şikâyetleri yaygın; Avrupa'da kapasitesi olan bir bölge seçilir (lab için fark etmez).
3. Boşta-geri-alma riski: 7 günde CPU p95, ağ ve (A1'de) bellek %20'nin altındaysa Oracle sunucuyu geri alabilir;
   lab çok az kaynak kullanır. Önlem olarak hesabın "Pay As You Go"ya yükseltilmesi önerilir (ücretsiz kaynaklar
   ücretsiz kalır; geri alma kuralının PAYG'de uygulanmadığı kurulumdan önce Oracle belgesinden doğrulanacak).
4. Sunucu: Ubuntu 24.04, şekil VM.Standard.A1.Flex 1 OCPU / 6 GB (yoksa VM.Standard.E2.1.Micro yeter).
5. Sunucunun konsolundan (Cloud Shell / SSH) tek komut:
   `curl -fsSL https://raw.githubusercontent.com/alpay-web/atlas-spot-research/main/sunucu/kur.sh | sudo bash`
6. Ekrana yazılan açık anahtarı GitHub → depo → Settings → Deploy keys → Add (Allow write access) ile ekle.

## Sonra (Claude)
- Mac'teki durum dosyaları (state.json, state_ek.json, basit_*) sunucuya taşınır ki açık pozisyonlar ve günlük
  karar geçmişi sürsün; Mac lab'ı control/STOP ile durdurulur (iki lab aynı anda yazmasın).
- Nöbet görevi Mac yerine `canli-veri` dalını okuyacak şekilde güncellenir.
- İlk gün: TradingView'ın veri merkezi IP'sinden gelen isteklere yanıt verip vermediği kontrol edilir.
