# Kaçan fırsat analisti (`lab/analiz/firsat.py`)

## Ne yapar
Canlı görüntülerden (`snap_*.jsonl.gz`) piyasanın sunduğu, maliyet sonrası kâr fırsatlarını bulur ve laboratuvar
varyantlarının o anlardaki davranışıyla karşılaştırır: "kâr edilebilirdi ama program şöyle davrandı".

1. **Fırsat tespiti:** her parite ve her an t için 15 dk / 1 sa / 4 sa içinde ulaşılabilir en iyi net getiri.
   Alış max(ask, son fiyat), satış min(bid, son fiyat), gidiş-dönüş komisyonu %0,2 (temkinli; bayat kotasyon
   yükselişte kârı küçük gösterir). **Temiz fırsat** = net ≥ %1 ve eşiğe kadar en kötü an ≥ %−0,5; ikincil katman ≥ %0,5.
   Aynı hareketin ardışık başlangıçları tek kayıttır (yeni başlangıç açık kümenin tepesinden önceyse aynı hareket).
2. **Program davranışı:** her fırsat penceresinde her varyant için durum: `girdi` (işlem, gecikme dk, çıkış nedeni),
   `veto` (signals.jsonl'daki neden), `kitap` (koşul doğruydu ama kayıt yok → aynı parite açık / 3 pozisyon limiti /
   15 dk bekleme; trades.jsonl + state.json'dan yeniden kurulur), `kosul` (hangi alt koşul tutmadı, değeriyle).
   Alt koşullar `lab/strategies.py` ile birebir aynı olduğu testte rastgele girdilerle doğrulanır.
3. **Alınan işlemler:** tutarken en iyi an, yakalama oranı, 15 dk / 1 sa / 4 sa tutsaydı karşı-olgusalı, dolum fiyatının
   o anki son fiyata uzaklığı (bayat ask), çıkış nedeni dağılımı, veri boşluğundan etkilenen/etkilenmeyen ayrımı,
   "kâr gördü ama zararla kapandı" listesi, hâlâ açık pozisyonların gerçekleşmemiş durumu.
4. **Kesit:** rejim (BTC değişimi, RSI, oynaklık, yükselen parite oranı), en çok fırsat veren pariteler, giriş koşulu
   doğruyken ileri getiri (taban ile), veto edilen anların ileri getirisi, spread vetosunun yapısal olarak dışladığı pariteler.

## Sınırlar
- **İleri bakış yalnız analizde.** Bu modül hiçbir strateji kararına girmez; `lab/run.py` onu içe aktarmaz.
  Rapordan eşik/parametre seçip stratejiye koymak yasaktır (CLAUDE.md kural 2). Çıktı yalnız hipotez üretir;
  hipotez yeni kayıtlı varyant olarak canlıda ileriye doğru sınanır.
- Eşikler (%1, %0,5, %−0,5, ufuklar) **tanımdır**, ayar değildir; değiştirilirse raporlar karşılaştırılamaz.
- Ardışık anlar bağımlıdır; oranlar istatistiksel test değildir. Veri parçası ufuktan kısaysa pencere kesilir
  ("tam pencereli" sütunu). Dolum ve derinlik TradingView verisiyle sınırlı.
- Saf standart kütüphane; ağ isteği, emir, API anahtarı yok.

## Kullanım
```
python3 -m lab.analiz.firsat <snap_dizini> <trades.jsonl> <signals.jsonl> -o <rapor.md> \
    [--durum state.json] [--bosluk gaps.jsonl] [--son-saat 24] [--esik 1.0] [--ikincil 0.5] [--mae -0.5]
```
Hız: ~15 saatlik veri (≈5.500 görüntü × 93 parite) yaklaşık 1 dakika.

## Mac'te saatlik çalıştırma (öneri)
Laboratuvar `data/canli/` altına yazdığı için, `crontab -e` ile her saat 5 geçe son 24 saati raporla:
```
5 * * * * cd "$HOME/atlas-spot-research" && /usr/bin/python3 -m lab.analiz.firsat data/canli \
  data/canli/trades.jsonl data/canli/signals.jsonl -o data/canli/firsat_son.md \
  --durum data/canli/state.json --bosluk data/canli/gaps.jsonl --son-saat 24 >> data/canli/firsat.log 2>&1
```
(Mac'te cron'a "Tam Disk Erişimi" gerekebilir; alternatif bir launchd plist'i `StartInterval 3600` ile.)
Günlük özet için aynı komut `--son-saat 0` ile günde bir, tarihli dosyaya yazılabilir. Rapor kullanıcıya
USDT ve % ile verilir; bp yalnız kod içindedir.

## Test
`python3 -m pytest -q lab/analiz` ve `ruff check lab/analiz`.
