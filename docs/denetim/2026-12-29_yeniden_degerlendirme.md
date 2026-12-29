# Baştan sona yeniden değerlendirme (2026-12-29)

Ana hedef: spot kriptoda gerçek, tekrarlanabilir, yüksek kâr. Soru: bugüne kadar yapılanlar bizi oraya götürüyor mu?

## 1. Hüküm
1. **Kısa vadeli 24 varyant bitti.** Boşluksuz 823 işlem, 72 kazanan, -168,05 USDT, ort. %-0,41. En iyisi V21 başabaş (10 işlem, %+0,01); 30+ işlemi olan 10 varyantın hepsi zararda.
2. **Kesintide açık kalan işlemlerin kârı beceri değil.** 243 eşleşen işlem (135 benzersiz olay): bizim seçtiklerimiz net %+0,43, aynı sürelerde
   ortalama coin brüt %+0,54. Fark %-0,10 (± %0,30). +89,91 USDT'nin tamamından fazlası tek bir 16,7 saatlik yükselişten (+109,19 USDT).
3. **1 saatlik sinyaller maliyeti taşımıyor.** 11 sinyal, 23 örtüşmeyen pencere, 93 parite: en iyi sepet farkı %+0,09, gidiş-dönüş maliyet ~%0,28.
   Örneklem küçük; ama maliyeti geçecek büyüklükte bir etki bu veriyle uyumlu değil.
4. **Gün-hafta ufkunda henüz kanıt yok.** KT1 kapısı hep kapalıydı (sıfır işlem). Aynı sürede (16-29 Aralık) BTC/ETH tut %+13,5, sepet %+5,5, E1 %-5,4.
   8 karar günü hüküm vermez; ama kural "BTC 30 günde artı değilse nakit" dediği için dipten dönüşleri tanımı gereği kaçırır.

## 2. Paralellik: doğru ve yanlış biçimi
- Yanlış: aynı piyasada çok varyant. Süreyi kısaltmaz, şans eşiğini yükseltir (gereken |t|: 34 denemede 3,0; 10^9 denemede 6,5).
- Doğru: aynı gün 93 pariteyi birden puanlamak. Net %0,5'lik avantajı tek varyantta görmek ~396 bağımsız işlem; kesitsel IC 0,05'i görmek ~56 gün,
  0,10'u görmek ~14 gün. Bunun için P1 kuruldu (11 sinyal x 3 ufuk, eşik |t| >= 3,2 önceden ilan edildi).

## 3. Bulunan ve düzeltilen hatalar
| Hata | Etki | Durum |
|---|---|---|
| Eşitleme betiği worktree'de `.git`'i klasör sanıyordu | Sunucu ilk gönderimden sonra hiç veri gönderemeyecekti | Düzeltildi, 3 ardışık çalıştırmayla sınandı |
| Sunucu, depodaki Mac durumunu (19:43 UTC) kendi durumu sanarak yükledi | "Temiz başlangıç" bilgisi yanlıştı; iki lab aynı geçmişi sürdürüyordu | Veri depo dışına alındı |
| Güncelleme sağlığı `is-active` ile ölçülüyordu | Restart=always altında bozuk sürüm sağlıklı görünürdü | Heartbeat ile ölçülüyor, bozuk sürüm geri alınıyor |
| Yarım kalan ajan işleri yalnız ana sohbetin diskindeydi | Koordinatör K0'ı yapamazdı | `taslak/yarim-isler` dalında arşivlendi |
| Sahibin e-posta adresi herkese açık günlüğe yazıldı | Gizlilik | Dosyadan silindi; git geçmişinde duruyor |
| V05=V11, V15=V16, V19=V20 aynı işlemler | Deneme sayısı ve toplam zarar şişti | Emekli |

## 4. Sahibe verilen yanlış ya da abartılı bilgiler
- "Her basit kuralın eşleşmiş rastgele kontrolü var": KT1b'nin yok (kıyası KT1 ve BTC/ETH tut).
- "Sunucu 1 çekirdek 6 GB olacak": kurulan 1 GB'lık küçük AMD sunucu (yine Always Free; lab için yeterli görünüyor, izlenecek).
- "100 ms'lik hareket komisyonun onda biri": raporun kendi hesabı kırkta biri.
- Bölge sorusunda "Stockholm'de kapasite şikâyeti az" ve "Osaka ~8 ms" kaynaksızdı.

## 5. Kararlar
- V01-V24 sunucuda emekli (yeni işlem açmaz). V25/V26, basit aile ve P1 sürer. Popülasyon motoru arşivde; P1 onun yerini alır.
- M1 milisaniye ölçümü önceden ilan edilen kuralla 7 gün sürer, sonra konu kanıtla kapanır ya da varyant olur.
- Sıradaki tek soru: P1'in 33 sınamasından biri 28 günde eşiği geçiyor mu?
