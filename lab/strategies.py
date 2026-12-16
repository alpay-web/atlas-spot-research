"""Giriş sinyalleri, vetolar ve çıkış yığınları. Hepsi yalnızca o anki canlı görüntüye
(TradingView alanları) ve laboratuvarın canlı başladığından beri tuttuğu belleğe bakar. Geçmiş veri yok.

Bir varyant kaydedildikten sonra bu dosyadaki davranışı değiştirilmez; değişiklik yeni varyant demektir.
"""

# TradingView columns requested each poll (order matters: parsed into a dict by name)
FIELDS = ["close", "bid", "ask", "change|5", "change|15", "change|60",
          "EMA9|15", "EMA21|15", "EMA9|60", "EMA21|60",
          "RSI|15", "RSI|60", "RSI|240", "ADX|60", "ADX|15",
          "BB.upper|15", "BB.lower|15", "open|60", "close|60", "volume|15",
          # 2026-12-15: 1 dk mum alanları (mum defteri, B3 dokunuş, X1 hacim özelliği). Ad ile eşlenir;
          # V01-V24 bu alanları okumaz, davranışları değişmez (lab/test_regresyon.py).
          "open|1", "high|1", "low|1", "close|1", "volume|1",
          # 2026-12-16: basit aile (lab/basit): ~1 aylık getiri ve günlük ATR. V01-V26 okumaz.
          "Perf.1M", "ATR"]


def _ok(s, *keys):
    return all(s.get(k) is not None for k in keys)


def spread_bp(s):
    if not _ok(s, "bid", "ask") or s["bid"] <= 0:
        return None
    return (s["ask"] - s["bid"]) / ((s["ask"] + s["bid"]) / 2) * 1e4


# ---------------- entries ----------------
def g0_atlas_tv(s, ctx):
    """ATLAS'ın giriş kapılarının TradingView göstergeleriyle yaklaşığı (birebir aynısı değil):
    RSI 15m 75-85, 1h >= 70, 4h >= 55; 15m ve 1h'te EMA9 > EMA21; 1h ADX >= 25."""
    if not _ok(s, "RSI|15", "RSI|60", "RSI|240", "EMA9|15", "EMA21|15", "EMA9|60", "EMA21|60", "ADX|60"):
        return False
    return (75 <= s["RSI|15"] <= 85 and s["RSI|60"] >= 70 and s["RSI|240"] >= 55
            and s["EMA9|15"] > s["EMA21|15"] and s["EMA9|60"] > s["EMA21|60"] and s["ADX|60"] >= 25)


def g1_erken_momentum(s, ctx):
    """Momentumun erken teyidi: RSI 15m 55-70, 1h 55-75; EMA hizalı; 1h mumu yeşil."""
    if not _ok(s, "RSI|15", "RSI|60", "EMA9|15", "EMA21|15", "EMA9|60", "EMA21|60", "open|60", "close|60"):
        return False
    return (55 <= s["RSI|15"] <= 70 and 55 <= s["RSI|60"] <= 75 and s["EMA9|15"] > s["EMA21|15"]
            and s["EMA9|60"] > s["EMA21|60"] and s["close|60"] > s["open|60"])


def g2_kirilim(s, ctx):
    """15m Bollinger üst bandı kırılımı, güçlü trend (15m ADX > 25) ve 1h RSI > 55."""
    if not _ok(s, "close", "BB.upper|15", "ADX|15", "RSI|60"):
        return False
    return s["close"] > s["BB.upper|15"] and s["ADX|15"] > 25 and s["RSI|60"] > 55


def r0_rastgele(s, ctx):
    """Kontrol: her görüntüde %0,05 olasılıkla rastgele giriş (sinyal değeri yok)."""
    return ctx["rng"].random() < 0.0005


def g3_geri_cekilme(s, ctx):
    """2026-12-11: saatlik yükseliş trendi içinde 15m geri çekilmesinden dönüşte al (zirve kovalamaz).
    1h EMA9 > EMA21, fiyat 1h EMA21 üstünde, 15m RSI 35-48, son 5 dk değişim pozitif."""
    if not _ok(s, "close", "EMA9|60", "EMA21|60", "RSI|15", "change|5"):
        return False
    return (s["EMA9|60"] > s["EMA21|60"] and s["close"] > s["EMA21|60"]
            and 35 <= s["RSI|15"] <= 48 and s["change|5"] > 0)


def g4_ortalamaya_donus(s, ctx):
    """2026-12-11: 15m alt Bollinger bandının altında ve RSI 15m < 30 iken al; 4h RSI < 40 ise (çöküş) alma."""
    if not _ok(s, "close", "BB.lower|15", "RSI|15", "RSI|240"):
        return False
    return s["close"] < s["BB.lower|15"] and s["RSI|15"] < 30 and s["RSI|240"] >= 40


ENTRIES = {"G0": g0_atlas_tv, "G1": g1_erken_momentum, "G2": g2_kirilim, "R0": r0_rastgele,
           "G3": g3_geri_cekilme, "G4": g4_ortalamaya_donus}


# ---------------- vetoes (F1) ----------------
def f1_veto(s, ctx):
    """Girmeme sebebi döndürür (None = engel yok)."""
    sp = spread_bp(s)
    if sp is None or sp > 5:
        return "spread"
    btc = ctx.get("btc") or {}
    if btc.get("change|5") is not None and btc["change|5"] < -0.3:
        return "btc_sok"
    if ctx["utc_hour"] < 6:
        return "asya_gecesi"
    return None


# ---------------- exits ----------------
def _gain_bp(p, bid):
    return (bid / p.entry_price - 1) * 1e4


def e0_iz_suren_1(p, s, ctx):
    """ATLAS'ın mevcut çıkışı: en yüksek bid'den %1 iz süren stop."""
    if s["bid"] <= p.high * 0.99:
        return "iz_suren_%1"
    return None


def e2_hizli(p, s, ctx):
    """Felaket stopu -%2,5; 30 dk içinde brüt +20 bp'ye ulaşmadıysa çık; 24 saat sınırı."""
    g = _gain_bp(p, s["bid"])
    age = (ctx["ts"] - p.entry_ts) / 1000
    if g <= -250:
        return "felaket_stop"
    if age >= 1800 and (p.high / p.entry_price - 1) * 1e4 < 20:
        return "ilerleme_yok"
    if age >= 86400:
        return "zaman_siniri"
    return None


def e3_sinyal_bozulma(p, s, ctx):
    r = e2_hizli(p, s, ctx)
    if r:
        return r
    if _ok(s, "EMA9|15", "EMA21|15") and s["EMA9|15"] < s["EMA21|15"]:
        return "sinyal_bozuldu"
    return None


def e4_sikilasan(p, s, ctx):
    """E3 + zamanla sıkılaşan stop + maliyet tamponlu başabaş."""
    r = e3_sinyal_bozulma(p, s, ctx)
    if r:
        return r
    peak = (p.high / p.entry_price - 1) * 1e4
    age_h = (ctx["ts"] - p.entry_ts) / 3.6e6
    trail_bp = max(60, 200 - 20 * age_h)            # 200 bp'den başlar, saatte 20 bp daralır, en dar 60 bp
    if peak >= 60 and _gain_bp(p, s["bid"]) <= 25:  # +60 bp görüldüyse maliyeti koruyan başabaş (~+25 bp)
        return "basabas"
    if peak > 0 and (p.high - s["bid"]) / p.entry_price * 1e4 >= trail_bp:
        return "sikilasan_iz"
    return None


def e5_btc_sok(p, s, ctx):
    r = e4_sikilasan(p, s, ctx)
    if r:
        return r
    btc = ctx.get("btc") or {}
    if p.symbol != "BINANCE:BTCUSDT" and btc.get("change|5") is not None and btc["change|5"] < -0.5:
        return "btc_sok_cikis"
    return None


def e6_orta_bant(p, s, ctx):
    """2026-12-11, ortalamaya dönüş çıkışı: 15m Bollinger orta bandına ulaşınca kâr al;
    felaket stopu -%2,5; 2 saat sınırı."""
    g = _gain_bp(p, s["bid"])
    if g <= -250:
        return "felaket_stop"
    if _ok(s, "BB.upper|15", "BB.lower|15") and s["bid"] >= (s["BB.upper|15"] + s["BB.lower|15"]) / 2:
        return "orta_bant"
    if ctx["ts"] - p.entry_ts >= 7_200_000:
        return "zaman_siniri"
    return None


def e7_geri_cekilme_cikisi(p, s, ctx):
    """2026-12-11: E4'ün aynısı ama 15m EMA kesişim çıkışı yok (geri çekilme girişinde bu koşul girişte zaten
    doğru olduğundan pozisyon hemen kapanıyordu). Felaket stopu, ilerleme yok, 24 s, başabaş, sıkılaşan iz."""
    r = e2_hizli(p, s, ctx)
    if r:
        return r
    peak = (p.high / p.entry_price - 1) * 1e4
    age_h = (ctx["ts"] - p.entry_ts) / 3.6e6
    trail_bp = max(60, 200 - 20 * age_h)
    if peak >= 60 and _gain_bp(p, s["bid"]) <= 25:
        return "basabas"
    if peak > 0 and (p.high - s["bid"]) / p.entry_price * 1e4 >= trail_bp:
        return "sikilasan_iz"
    return None


def e8_taze_fiyat(p, s, ctx):
    """2026-12-11: E5'in aynısı, ama kararı min(bid, son fiyat) ile verir. TradingView bid'i ~2 dk bayat
    kalabildiği için E5 çöküşleri geç görüyordu (KITE: en kötü an %-0,67 görünürken çıkış %-3,57)."""
    px = s["bid"] if not s.get("close") else min(s["bid"], s["close"])
    return e5_btc_sok(p, {**s, "bid": px}, ctx)


EXITS = {"E0": e0_iz_suren_1, "E2": e2_hizli, "E3": e3_sinyal_bozulma, "E4": e4_sikilasan, "E5": e5_btc_sok,
         "E6": e6_orta_bant, "E7": e7_geri_cekilme_cikisi,
         "E8": e8_taze_fiyat}

# Önceden kayıtlı varyantlar (2026-12-11). Değiştirmeyin; yenisini ekleyin.
VARIANTS = {
    "V01": ("G0", "E0", False), "V02": ("G0", "E2", False), "V03": ("G0", "E4", False),
    "V04": ("G0", "E4", True), "V05": ("G1", "E4", True), "V06": ("G2", "E4", True),
    "V07": ("G1", "E0", False), "V08": ("R0", "E4", True), "V09": ("R0", "E0", False),
    "V10": ("G0", "E5", True), "V11": ("G1", "E5", True), "V12": ("G2", "E5", True),
    # 2026-12-11 06:55 UTC: B2 dolum modeliyle yeni set (bayat kotasyon bulgusu).
    # Kurallar sırasıyla V01/V04/V05/V11/V09/V08 ile aynı; yalnızca dolum modeli farklı.
    "V13": ("G0", "E0", False), "V14": ("G0", "E4", True), "V15": ("G1", "E4", True),
    "V16": ("G1", "E5", True), "V17": ("R0", "E0", False), "V18": ("R0", "E4", True),
    # 2026-12-11 07:40 UTC: zirve kovalamayan girişler (G3 geri çekilme, G4 ortalamaya dönüş), B2 dolum.
    "V19": ("G3", "E4", True), "V20": ("G3", "E5", True), "V21": ("G4", "E6", True), "V22": ("G4", "E6", False),
    # 2026-12-11 08:35 UTC: V19/V20'deki giriş-çıkış uyumsuzluğu için (E4'ün 15m EMA çıkışı geri çekilmeyle çelişiyor).
    "V23": ("G3", "E7", True),
    # 2026-12-11 09:15 UTC: bayat bid yüzünden geç kalan çıkışlar (KITE). G1: en sık tetiklenen giriş.
    "V24": ("G1", "E8", True),
}
B2_SET = {"V13", "V14", "V15", "V16", "V17", "V18", "V19", "V20", "V21", "V22", "V23", "V24"}


def BROKER(name):
    return "B2" if name in B2_SET else "B1"
