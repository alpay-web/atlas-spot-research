"""Yeni varyantlar. Açık: V25, V26 (lab/DENEMELER.md 2026-12-16). V01-V24 lab/strategies.py'de, DEĞİŞMEZ.
Diğerleri numarasız TASLAK'tır (varsayılan kapalı).

Bu dosya yalnız yeni parçaları içerir; strategies.py'deki giriş/çıkış fonksiyonları değiştirilmeden yeniden kullanılır.
Bir varyant kaydedildikten sonra bu dosyadaki davranışı değişmez; değişiklik = yeni varyant (yeni numara).

Ortak koşullar (DENEMELER.md ile aynı): 50 USDT/işlem, en fazla 3 açık pozisyon (H7 hariç), aynı paritede çıkıştan
sonra 15 dk bekleme (Book varsayılanı), komisyon her yönde %0,1. Yeni R0 kontrolleri V08/V09/V17/V18 ile aynı olasılığı
(%0,05/görüntü/parite) kullanır ama kendi rastgele üreticisiyle: eski varyantların rastgele dizisi değişmez.
"""
from dataclasses import dataclass, field

from lab.strategies import _gain_bp, _ok, e3_sinyal_bozulma, g3_geri_cekilme, spread_bp

R0_OLASILIK = 0.0005             # r0_rastgele ile aynı

# ---------------- İ4 tazelik vetosu (deneysel_yontemler.md §1 İ4) ----------------
TAZE_CLOSE_MS = 120_000          # son 120 sn'de close değişmemişse giriş yok
TAZE_KOTASYON_MS = 180_000       # bid/ask 180 sn'den eskiyse giriş yok (B2'nin bekleme süresiyle aynı)


class Tazelik:
    """Parite başına close ve (bid, ask) en son DEĞİŞTİĞİ an. İlk görüntüde değişim anı bilinmez: değişim görülene
    kadar veto (temkinli). Yalnız canlı bellek."""

    def __init__(self):
        self.d = {}   # sym -> [close, close_degisim_ts, bid, ask, kotasyon_degisim_ts]

    def guncelle(self, ts, snaps):
        for sym, s in snaps.items():
            c, b, a = s.get("close"), s.get("bid"), s.get("ask")
            r = self.d.get(sym)
            if r is None:
                self.d[sym] = [c, None, b, a, None]
                continue
            if c is not None and c != r[0]:
                if r[0] is not None:
                    r[1] = ts
                r[0] = c
            if b is not None and a is not None and (b, a) != (r[2], r[3]):
                if r[2] is not None and r[3] is not None:
                    r[4] = ts
                r[2], r[3] = b, a

    def veto(self, sym, ts):
        r = self.d.get(sym)
        if r is None or r[1] is None or ts - r[1] > TAZE_CLOSE_MS:
            return "i4_bayat_close"
        if r[4] is None or ts - r[4] > TAZE_KOTASYON_MS:
            return "i4_bayat_kotasyon"
        return None

    def state(self):
        return {"d": self.d}

    def load(self, st):
        self.d = {k: list(v) for k, v in st.get("d", {}).items()}


# ---------------- H1: fiyat adımına duyarlı spread vetosu ----------------
class AdimBellegi:
    """Paritenin fiyat adımı = canlıda o ana kadar görülen en dar pozitif (ask - bid). Yalnız canlı bellek."""

    def __init__(self):
        self.d = {}

    def guncelle(self, snaps):
        for sym, s in snaps.items():
            b, a = s.get("bid"), s.get("ask")
            if b and a and a > b:
                x = a - b
                if x < self.d.get(sym, float("inf")):
                    self.d[sym] = x

    def state(self):
        return {"d": self.d}

    def load(self, st):
        self.d = dict(st.get("d", {}))


def f1_adim_duyarli(s, ctx, adim):
    """F1' (H1): spread sınırı "%0,05 veya paritenin tek fiyat adımı, hangisi büyükse". BTC şoku ve Asya gecesi F1 ile
    aynı. `adim` bilinmiyorsa F1'in kendisi. 1e-9 bağıl pay yalnız kayan nokta çıkarma gürültüsü içindir."""
    sp = spread_bp(s)
    if sp is None:
        return "spread"
    if sp > 5 and not (adim and s["ask"] - s["bid"] <= adim * (1 + 1e-9)):
        return "spread"
    btc = ctx.get("btc") or {}
    if btc.get("change|5") is not None and btc["change|5"] < -0.3:
        return "btc_sok"
    if ctx["utc_hour"] < 6:
        return "asya_gecesi"
    return None


# ---------------- yeni girişler ----------------
def g4f_filtresiz(s, ctx):
    """H5: G4 eksi 4 sa RSI şartı (15m alt BB altında ve RSI 15m < 30)."""
    if not _ok(s, "close", "BB.lower|15", "RSI|15"):
        return False
    return s["close"] < s["BB.lower|15"] and s["RSI|15"] < 30


def g3g_genislik(s, ctx):
    """H6: G3 + paritelerin çoğunluğu (> %50) 5 dk'da pozitif (ctx["genislik_5"])."""
    g = ctx.get("genislik_5")
    return g is not None and g > 0.5 and g3_geri_cekilme(s, ctx)


# ---------------- yeni çıkışlar ----------------
def e9_basabassiz(p, s, ctx):
    """H2: E4 eksi başabaş. Felaket -%2,5, ilerleme yok, 24 s, 15m EMA sinyal bozulması, sıkılaşan iz aynen."""
    r = e3_sinyal_bozulma(p, s, ctx)
    if r:
        return r
    peak = (p.high / p.entry_price - 1) * 1e4
    age_h = (ctx["ts"] - p.entry_ts) / 3.6e6
    trail_bp = max(60, 200 - 20 * age_h)
    if peak > 0 and (p.high - s["bid"]) / p.entry_price * 1e4 >= trail_bp:
        return "sikilasan_iz"
    return None


def e10_sabit_4sa(p, s, ctx):
    """H3: sabit 4 saat tutma + mevcut -%2,5 felaket stopu (E2'deki gibi bid ile)."""
    if _gain_bp(p, s["bid"]) <= -250:
        return "felaket_stop"
    if ctx["ts"] - p.entry_ts >= 4 * 3_600_000:
        return "sabit_4sa"
    return None


YENI_EXITS = {"E9": e9_basabassiz, "E10": e10_sabit_4sa}
YENI_ENTRIES = {"G4F": g4f_filtresiz, "G3G": g3g_genislik}


# ---------------- B3 seviye fonksiyonları (ALTYAPI.md §4.1; kayıtlı çıkışların fiyat eşikleri) ----------------
def seviye_e0(p, ts):
    """E0: en yüksek fiyattan %1 iz."""
    return p.high * 0.99, None


def seviye_e4(p, ts):
    """E2 felaket + E4 başabaş + sıkılaşan iz (E4/E5/E7/E8 aynı fiyat eşikleri)."""
    e = p.entry_price
    stops = [e * (1 - 250 / 1e4)]
    peak = (p.high / e - 1) * 1e4
    if peak >= 60:
        stops.append(e * (1 + 25 / 1e4))
    if peak > 0:
        trail = max(60, 200 - 20 * (ts - p.entry_ts) / 3.6e6)
        stops.append(p.high - trail * e / 1e4)
    return max(stops), None


SEVIYE = {"E0": seviye_e0, "E4": seviye_e4, "E7": seviye_e4, "E8": seviye_e4}


# ---------------- kayıt ----------------
@dataclass(frozen=True)
class Spec:
    ad: str
    aile: str                     # sadik | ogrenen | hipotez | b3
    giris: str                    # strategies.ENTRIES anahtarı, YENI_ENTRIES, "R0", "SADIK", "X1", "X2", "X2K"
    cikis: str                    # strategies.EXITS, YENI_EXITS, "SADIK", "ACI", "KOL"
    veto: str | None              # "F1", "F1A" (H1) ya da None
    tazelik: bool                 # İ4
    dolum: str                    # B1 | B2 | B2I | B3
    max_open: int = 3
    sadik: dict = field(default_factory=dict)   # Sadık ATLAS Ayarlar farkları
    fren: bool = False            # geç giriş freni (skor > 88 alma)
    giris_isinma: bool = False    # R0 kontrolü: yalnız Sadık ATLAS ısınması tamamlanmış paritede
    kontrol: str = ""
    aciklama: str = ""


# Açık (2026-12-16 kapsam kararı, kırmızı takım E3/§2): yalnız Sadık ATLAS ve onun EŞLEŞTİRİLMİŞ rastgele kontrolü.
# V26 = V25'in aynı çıkışı (ayrı SadikAtlas örneği, aynı Ayarlar: %1 iz süren, skor/panik, Smart Exit), aynı İ4,
# aynı dolum (B2), aynı veto (yok); giriş R0 ve yalnız Sadık ATLAS ısınması tamamlanmış paritede (giris_isinma=True):
# böylece kontrolün pozisyonları V25'inkilerle aynı çıkış/tutma mantığını görür.
_AKTIF = [
    Spec("V25", "sadik", "SADIK", "SADIK", None, True, "B2", kontrol="V26", aciklama="Sadık ATLAS"),
    Spec("V26", "sadik", "R0", "SADIK", None, True, "B2", giris_isinma=True, kontrol="V25",
         aciklama="R0 (ısınmış parite) + V25 çıkışı: eşleştirilmiş kontrol"),
]

# TASLAK (kayıtsız, numarasız, varsayılan KAPALI): Laboratuvar(..., taslak=True) ile açılır. Açılmadan önce
# DENEMELER.md'ye tarih + gerekçe + numara ile yazılmalı (kural 4); numara verilince ad değişir = yeni varyant.
_TASLAK = [
    Spec("T_FREN", "sadik", "SADIK", "SADIK", None, True, "B2", fren=True, aciklama="V25 + skor>88 alma"),
    Spec("T_XA", "sadik", "SADIK", "SADIK", None, True, "B2",
         sadik={"giris_esigi": 65, "cikis_esigi": 60, "rsi_kapilari": False}, aciklama="XA erken giriş"),
    Spec("T_XB", "sadik", "SADIK", "SADIK", None, True, "B2", sadik={"rsi_kapilari": False}, aciklama="XB yalnız skor"),
    Spec("T_XC", "sadik", "SADIK", "SADIK", None, True, "B2", sadik={"iz_suren_pct": None, "zaman_stopu_dk": 240},
         aciklama="XC skor + zaman"),
    Spec("T_XD", "sadik", "SADIK", "SADIK", None, True, "B2",
         sadik={"giris_esigi": 65, "cikis_esigi": 60, "rsi_kapilari": False, "lwm_ui_sinyal": False},
         aciklama="XD LWM fırsatı"),
    Spec("T_XE", "sadik", "SADIK", "SADIK", None, True, "B2",
         sadik={"rsi_kapilari": False, "mom_z_min": 2.0, "iz_suren_pct": None, "atr_stop_kat": 3.0},
         aciklama="XE oynaklık ölçekli"),
    Spec("T_XF", "sadik", "SADIK", "SADIK", None, True, "B2", sadik={"rsi_yontemi": "wilder"}, aciklama="XF Wilder"),
    # Öğrenen katman (OGRENEN.md §6). F1 + İ4, B2.
    Spec("T_X1", "ogrenen", "X1", "E8", "F1", True, "B2", kontrol="V24, T_X1K", aciklama="X1 G1 ∧ p̂≥0,70 + E8"),
    Spec("T_X1K", "ogrenen", "R0", "E8", "F1", True, "B2", kontrol="T_X1", aciklama="R0 + E8"),
    Spec("T_X2", "ogrenen", "X2", "KOL", None, True, "B2", kontrol="T_X2K", aciklama="X2 Thompson meta-defter"),
    Spec("T_X2K", "ogrenen", "X2K", "KOL", None, True, "B2", kontrol="T_X2", aciklama="İlk gelen alır"),
    Spec("T_X6", "ogrenen", "G1", "ACI", "F1", True, "B2", kontrol="V24, T_X6K", aciklama="X6 G1 + ACI stop"),
    Spec("T_X6K", "ogrenen", "R0", "ACI", "F1", True, "B2", kontrol="T_X6", aciklama="R0 + ACI"),
    # Fırsat analizi H1-H7: eşine göre tek değişiklik; İ4 yok (signals.jsonl'da gölge "i4" alanı).
    Spec("T_H1", "hipotez", "G1", "E5", "F1A", False, "B2", kontrol="V16", aciklama="H1 adım duyarlı spread"),
    Spec("T_H2", "hipotez", "G1", "E9", "F1", False, "B2", kontrol="V15", aciklama="H2 başabaşsız E4"),
    Spec("T_H3", "hipotez", "G1", "E10", "F1", False, "B2", kontrol="T_H3K", aciklama="H3 sabit 4 sa"),
    Spec("T_H3K", "hipotez", "R0", "E10", "F1", False, "B2", kontrol="T_H3", aciklama="H3 R0 kontrolü"),
    Spec("T_H4", "hipotez", "G1", "E4", "F1", False, "B2I", kontrol="V15", aciklama="H4 iptalli B2"),
    Spec("T_H5", "hipotez", "G4F", "E6", "F1", False, "B2", kontrol="V21", aciklama="H5 filtresiz G4"),
    Spec("T_H6", "hipotez", "G3G", "E7", "F1", False, "B2", kontrol="V23", aciklama="H6 genişlik teyidi"),
    Spec("T_H7", "hipotez", "G1", "E0", None, False, "B1", max_open=5, kontrol="V07", aciklama="H7 5 yuva"),
    # B3 eşleri (ALTYAPI.md §5): kural aynen, yalnız dolum B3.
    Spec("T_B3_V13", "b3", "G0", "E0", None, False, "B3", kontrol="V13"),
    Spec("T_B3_V14", "b3", "G0", "E4", "F1", False, "B3", kontrol="V14"),
    Spec("T_B3_V15", "b3", "G1", "E4", "F1", False, "B3", kontrol="V15"),
    Spec("T_B3_V23", "b3", "G3", "E7", "F1", False, "B3", kontrol="V23"),
    Spec("T_B3_V24", "b3", "G1", "E8", "F1", False, "B3", kontrol="V24"),
    Spec("T_B3_V18", "b3", "R0", "E4", "F1", False, "B3", kontrol="V18"),
]
YENI = {s.ad: s for s in _AKTIF}
TASLAK = {s.ad: s for s in _TASLAK}
