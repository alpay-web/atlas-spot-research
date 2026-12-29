"""Popülasyon laboratuvarı — parametre uzayı (yalnız stdlib).

Bildirimsel uzay (JSON'a çevrilebilir dict) -> her parametre ayrık ızgara -> her üye bir "genom" (ızgara indeksleri).
Uzay büyüklüğü = Σ_aile Π_boyut |ızgara| (varsayılan uzay ~10^12 üye). Canlı değerlendirilen popülasyon ise donanım
bütçesiyle sınırlı (Populasyon.n satır). Satırlar yeniden yazılabilir (uyarlanabilir arama, arama.py).

Örnekleme: Sobol (Joe & Kuo yön sayıları + tohumlu dijital kaydırma) ya da Latin hiperküp; sabit tohum.
Popülasyon kimliği = uzay + n + tohum + örnekleyici + kurallar üzerinden sha256 (kayda geçer, kural 4).

Kural 2: ızgara aralıkları yuvarlak/standart değerlerdir; hiçbiri geçmiş veriye göre ayarlanmadı. Her ailenin
"gerekce" alanı zorunludur (DENEMELER 2026-12-12 09:00 kabul ölçütü, madde 1: dayanak sonuçlardan önce yazılır).
"""
from __future__ import annotations

import copy
import hashlib
import json
import math
import random
from array import array

SURUM = 1

OZELLIKLER = ("rsi15", "rsi60", "rsi240", "adx15", "adx60", "ema15_bp", "ema60_bp", "deg5", "deg15", "deg60",
              "bb_b", "mum60_bp", "ema21_60_uzak_bp", "spread_bp", "deg1g", "perf_h", "sira15", "sira60")
OZ = {k: i for i, k in enumerate(OZELLIKLER)}
F = len(OZELLIKLER)

TIPLER = {"aralik": 0, "skor": 1, "rastgele": 2}
SINYAL_KODLARI = {"yok": 0, "ema15": 1, "ema60": 2}
FIYAT_KODLARI = {"bid": 0, "taze": 1}

CIKIS_ALANLARI = ("felaket_bp", "hedef_bp", "ilerleme_dk", "ilerleme_bp", "zaman_dk", "sinyal", "btc_cikis",
                  "basabas_tetik_bp", "basabas_taban_bp", "iz_bp", "iz_daralma_bp_saat", "iz_taban_bp", "fiyat")
CIKIS_VARSAYILAN = {"felaket_bp": 250, "hedef_bp": 0, "ilerleme_dk": 0, "ilerleme_bp": 0, "zaman_dk": 1440,
                    "sinyal": "yok", "btc_cikis": 0, "basabas_tetik_bp": 0, "basabas_taban_bp": 25, "iz_bp": 0,
                    "iz_daralma_bp_saat": 0, "iz_taban_bp": 60, "fiyat": "bid"}
VETO_ALANLARI = ("spread_max_bp", "btc_veto", "asya")
VETO_VARSAYILAN = {"spread_max_bp": None, "btc_veto": None, "asya": 0}

# Önceden ilan edilen kurallar (kimliğe girer; değişiklik = yeni popülasyon).
VARSAYILAN_KURAL = {
    "kesif_saat": 96, "dogrulama_saat": 72,          # keşif (uyarlanabilir arama) -> dondurma -> doğrulama
    "nesil_saat": 12, "koru_oran": 0.5, "taze_oran": 0.25, "nesil_n0": 10,   # ardışık yarılama / evrimsel seçim
    "min_islem": 30, "aday_sayisi": 20, "q": 0.10,
    "donem_gun": 3, "btc_yatay_yuzde": 2.0, "dsr_esik": 0.95, "kontrol_yuzde": 95,
    "onceki_deneme": 24,                              # DENEMELER.md'deki tekil varyantlar (kayıt anında)
}

_IZ = [{"iz_bp": 0}, {"iz_bp": 60}, {"iz_bp": 100}, {"iz_bp": 150},
       {"iz_bp": 200, "iz_daralma_bp_saat": 20, "iz_taban_bp": 60}, {"iz_bp": 300}]
_ILERLEME = [{"ilerleme_dk": 0}, {"ilerleme_dk": 10, "ilerleme_bp": 10}, {"ilerleme_dk": 30, "ilerleme_bp": 20},
             {"ilerleme_dk": 60, "ilerleme_bp": 40}]
_BASABAS = [{"basabas_tetik_bp": 0}, {"basabas_tetik_bp": 40, "basabas_taban_bp": 15},
            {"basabas_tetik_bp": 60, "basabas_taban_bp": 25}, {"basabas_tetik_bp": 100, "basabas_taban_bp": 40}]
_BASIT_CIKIS = {"zaman_dk": {"secim": [60, 240, 720, 1440, 4320]}, "felaket_bp": 1000}

VARSAYILAN_UZAY = {
    "surum": SURUM,
    "aileler": {
        "G0": {"pay": 0.13, "gerekce": "ATLAS v95.4 giriş kapılarının TradingView yaklaşığı (V01 ailesi); "
               "ATLAS bilgi birikimi: çok zaman dilimli momentum hizası.",
               "parametreler": {"rsi15_alt": {"sayi": [65, 80, 1]}, "rsi15_gen": {"secim": [5, 10, 15]},
                                "rsi60_alt": {"sayi": [55, 75, 1]}, "rsi240_alt": {"sayi": [45, 60, 1]},
                                "adx60_alt": {"sayi": [15, 35, 1]}},
               "kosullar": [["rsi15", ">=", "rsi15_alt"], ["rsi15", "<=", "rsi15_alt+rsi15_gen"],
                            ["rsi60", ">=", "rsi60_alt"], ["rsi240", ">=", "rsi240_alt"],
                            ["ema15_bp", ">", 0], ["ema60_bp", ">", 0], ["adx60", ">=", "adx60_alt"]]},
        "G1": {"pay": 0.13, "gerekce": "Momentumun erken teyidi (V05 ailesi): aşırı ısınmadan önce giriş; "
               "zirve kovalama gözlemi (GUNLUK 2026-12-11).",
               "parametreler": {"rsi15_alt": {"sayi": [50, 65, 1]}, "rsi15_gen": {"secim": [10, 15, 20]},
                                "rsi60_alt": {"sayi": [50, 60, 1]}, "rsi60_gen": {"secim": [10, 15, 20, 25]}},
               "kosullar": [["rsi15", ">=", "rsi15_alt"], ["rsi15", "<=", "rsi15_alt+rsi15_gen"],
                            ["rsi60", ">=", "rsi60_alt"], ["rsi60", "<=", "rsi60_alt+rsi60_gen"],
                            ["ema15_bp", ">", 0], ["ema60_bp", ">", 0], ["mum60_bp", ">", 0]]},
        "G2": {"pay": 0.12, "gerekce": "Volatilite kırılımı (Bollinger üst bant + trend gücü), V06 ailesi.",
               "parametreler": {"bb_alt": {"sayi": [0.9, 1.2, 0.02]}, "adx15_alt": {"sayi": [15, 35, 1]},
                                "rsi60_alt": {"sayi": [45, 65, 1]}},
               "kosullar": [["bb_b", ">=", "bb_alt"], ["adx15", ">=", "adx15_alt"], ["rsi60", ">=", "rsi60_alt"]]},
        "G3": {"pay": 0.12, "gerekce": "Trend içi geri çekilmeden dönüş (V19/V23 ailesi); kısa vadeli geri dönüş "
               "literatürü + zirve kovalamama.",
               "parametreler": {"rsi15_alt": {"sayi": [30, 45, 1]}, "rsi15_gen": {"secim": [5, 10, 15]},
                                "deg5_alt": {"sayi": [0.0, 0.3, 0.02]}},
               "kosullar": [["ema60_bp", ">", 0], ["ema21_60_uzak_bp", ">", 0], ["rsi15", ">=", "rsi15_alt"],
                            ["rsi15", "<=", "rsi15_alt+rsi15_gen"], ["deg5", ">", "deg5_alt"]]},
        "G4": {"pay": 0.12, "gerekce": "Ortalamaya dönüş (V21 ailesi): alt bant altı + aşırı satım, 4s çöküş filtresi.",
               "parametreler": {"bb_ust": {"sayi": [-0.2, 0.1, 0.02]}, "rsi15_ust": {"sayi": [20, 35, 1]},
                                "rsi240_alt": {"sayi": [30, 50, 1]}},
               "kosullar": [["bb_b", "<=", "bb_ust"], ["rsi15", "<=", "rsi15_ust"], ["rsi240", ">=", "rsi240_alt"]]},
        "S": {"pay": 0.10, "tip": "skor", "gerekce": "Kesitsel çok-özellikli skor (z-puan toplamı); işaretler "
              "momentum/geri dönüş ikilemini her iki yönde de sınar (bilinçli olarak çelişen fikirler, DENEMELER 09:01).",
              "parametreler": {"w_deg5": {"secim": [-1, 0, 1]}, "w_deg15": {"secim": [-1, 0, 1]},
                               "w_deg60": {"secim": [-1, 0, 1]}, "w_rsi15": {"secim": [-1, 0, 1]},
                               "w_ema15": {"secim": [-1, 0, 1]}, "w_bb": {"secim": [-1, 0, 1]},
                               "esik": {"sayi": [1.0, 4.0, 0.25]}},
              "agirliklar": {"deg5": "w_deg5", "deg15": "w_deg15", "deg60": "w_deg60", "rsi15": "w_rsi15",
                             "ema15_bp": "w_ema15", "bb_b": "w_bb"}, "esik": "esik"},
        "B1": {"pay": 0.04, "basit": True, "gerekce": "Çok basit kural: günlük trend (24 s değişim > e) + zaman çıkışı. "
               "Zaman serisi momentumu (Moskowitz-Ooi-Pedersen 2012; kriptoda Liu-Tsyvinski 2021).",
               "parametreler": {"e": {"secim": [0, 1, 2, 3, 5]}}, "kosullar": [["deg1g", ">", "e"]],
               "cikis": _BASIT_CIKIS, "veto": {}},
        "B2": {"pay": 0.04, "basit": True, "gerekce": "Çok basit kural: haftalık trend (7 g performans > e) + zaman "
               "çıkışı. Haftalık kripto momentumu (Liu-Tsyvinski 2021).",
               "parametreler": {"e": {"secim": [0, 2, 5, 10]}}, "kosullar": [["perf_h", ">", "e"]],
               "cikis": _BASIT_CIKIS, "veto": {}},
        "B3": {"pay": 0.04, "basit": True, "gerekce": "Çok basit kural: kesitsel momentum sıralaması (1 s değişimde "
               "en üst dilim) + zaman çıkışı (Jegadeesh-Titman tipi kesitsel momentum).",
               "parametreler": {"q": {"secim": [0.8, 0.9, 0.95]}}, "kosullar": [["sira60", ">=", "q"]],
               "cikis": _BASIT_CIKIS, "veto": {}},
        "B4": {"pay": 0.04, "basit": True, "gerekce": "Çok basit kural: kesitsel kısa vadeli geri dönüş (1 s'te en alt "
               "dilim) + zaman çıkışı. B3'ün karşıtı; bilerek çelişen fikir.",
               "parametreler": {"q": {"secim": [0.05, 0.1, 0.2]}}, "kosullar": [["sira60", "<=", "q"]],
               "cikis": _BASIT_CIKIS, "veto": {}},
        "R": {"pay": 0.12, "tip": "rastgele", "kontrol": True, "gerekce": "Kontrol: rastgele giriş (sinyal değeri yok); "
              "çıkış/veto uzayı diğerleriyle aynı. Kabul ölçütü 3'ün karşılaştırma popülasyonu.",
              "parametreler": {"olasilik": {"log": [1e-4, 2e-3, 8]}}, "olasilik": "olasilik"},
    },
    "cikis": {"felaket_bp": {"secim": [150, 250, 400]}, "iz": {"secim": _IZ},
              "zaman_dk": {"secim": [30, 60, 120, 240, 720, 1440]}, "ilerleme": {"secim": _ILERLEME},
              "basabas": {"secim": _BASABAS}, "hedef_bp": {"secim": [0, 50, 100, 200, 400]},
              "sinyal": {"secim": ["yok", "ema15", "ema60"]}, "btc_cikis": {"secim": [0, 0.5]},
              "fiyat": {"secim": ["bid", "taze"]}},
    "veto": {"spread_max_bp": {"secim": [None, 5, 10, 20]}, "btc_veto": {"secim": [None, -0.3, -0.5]},
             "asya": {"secim": [0, 1]}},
}


# ---------------------------------------------------------------- ızgara
def izgara(spec):
    """Parametre tanımı -> olası değerler listesi. Sabit değer -> None (boyut değil)."""
    if isinstance(spec, dict) and len(spec) == 1:
        (k, v), = spec.items()
        if k == "secim":
            return list(v)
        if k == "sayi":
            a, b, adim = v
            n = int(math.floor((b - a) / adim + 1e-9)) + 1
            return [round(a + i * adim, 10) for i in range(n)]
        if k == "log":
            a, b, n = v
            return [a * (b / a) ** (i / (n - 1)) for i in range(n)]
    return None


# ---------------------------------------------------------------- Sobol / LHS
# Joe & Kuo (2008) new-joe-kuo-6.21201, boyut 2..21: (s derece, a katsayı, m_1..m_s)
_JOE_KUO = ((1, 0, (1,)), (2, 1, (1, 3)), (3, 1, (1, 3, 1)), (3, 2, (1, 1, 1)), (4, 1, (1, 1, 3, 3)),
            (4, 4, (1, 3, 5, 13)), (5, 2, (1, 1, 5, 5, 17)), (5, 4, (1, 1, 5, 5, 5)), (5, 7, (1, 1, 7, 11, 19)),
            (5, 11, (1, 1, 5, 1, 1)), (5, 13, (1, 1, 1, 3, 11)), (5, 14, (1, 3, 5, 5, 31)),
            (6, 1, (1, 3, 3, 9, 7, 49)), (6, 13, (1, 1, 1, 15, 21, 21)), (6, 16, (1, 3, 1, 13, 27, 49)),
            (6, 19, (1, 1, 1, 15, 7, 5)), (6, 22, (1, 3, 1, 15, 13, 25)), (6, 25, (1, 1, 5, 5, 19, 61)),
            (7, 1, (1, 3, 7, 11, 23, 15, 103)), (7, 4, (1, 3, 7, 13, 13, 15, 69)))
BIT = 32


def ilkel_mi(s, a):
    """x^s + a_1 x^{s-1} + ... + a_{s-1} x + 1 (a_{s-1} = a'nın en düşük biti) GF(2) üzerinde ilkel mi?"""
    poly = (1 << s) | (a << 1) | 1
    donem = (1 << s) - 1
    x = 1
    for k in range(1, donem + 1):
        x <<= 1
        if (x >> s) & 1:
            x ^= poly
        if x == 1:
            return k == donem
    return False


def _yon_sayilari(d):
    tablo = list(_JOE_KUO)
    if d - 1 > len(tablo):          # tablo dışı boyutlar: sıradaki ilkel polinomlar + tohumlu tek m_i
        rng = random.Random(20261212)
        kullanilan = {(s, a) for s, a, _ in tablo}
        s = 7
        while d - 1 > len(tablo):
            for a in range(1 << (s - 1)):
                if (s, a) not in kullanilan and ilkel_mi(s, a) and d - 1 > len(tablo):
                    tablo.append((s, a, tuple(rng.randrange(1 << k) | 1 for k in range(1, s + 1))))
            s += 1
    V = [[1 << (BIT - k) for k in range(1, BIT + 1)]]
    for s, a, m in tablo[:d - 1]:
        v = [0] * (BIT + 1)
        for k in range(1, min(s, BIT) + 1):
            v[k] = m[k - 1] << (BIT - k)
        for k in range(s + 1, BIT + 1):
            x = v[k - s] ^ (v[k - s] >> s)
            for j in range(1, s):
                if (a >> (s - 1 - j)) & 1:
                    x ^= v[k - j]
            v[k] = x
        V.append(v[1:])
    return V


class Sobol:
    """Gray kodlu Sobol akışı + tohumlu dijital kaydırma (XOR). Durumu kaydedilebilir (devam edebilir)."""

    def __init__(self, d, tohum, i=0, x=None):
        self.d = d
        self.V = _yon_sayilari(d)
        rng = random.Random(tohum)
        self.kaydir = [rng.getrandbits(BIT) for _ in range(d)]
        self.i = 0
        self.x = [0] * d
        if x is not None:
            self.i, self.x = i, list(x)

    def sonraki(self, n):
        out = []
        for _ in range(n):
            out.append([(self.x[j] ^ self.kaydir[j]) / 2.0 ** BIT for j in range(self.d)])
            c = (~self.i & (self.i + 1)).bit_length() - 1
            for j in range(self.d):
                self.x[j] ^= self.V[j][c]
            self.i += 1
        return out

    def durum(self):
        return {"i": self.i, "x": self.x}


def lhs(n, d, tohum):
    rng = random.Random(tohum)
    sut = []
    for _ in range(d):
        perm = list(range(n))
        rng.shuffle(perm)
        sut.append([(perm[i] + rng.random()) / n for i in range(n)])
    return [[sut[j][i] for j in range(d)] for i in range(n)]


def alt_tohum(tohum, ad):
    return int(hashlib.sha256(f"{tohum}:{ad}".encode()).hexdigest()[:16], 16)


# ---------------------------------------------------------------- aile şablonu
class Aile:
    """Bir giriş ailesinin derlenmiş şablonu: boyutlar (ad, değerler), koşullar, çıkış/veto boyutları."""

    def __init__(self, ad, spec, uzay):
        if not str(spec.get("gerekce", "")).strip():
            raise ValueError(f"{ad}: 'gerekce' zorunlu (kabul ölçütü 1: dayanak sonuçlardan önce yazılır)")
        self.ad = ad
        self.spec = spec
        self.gerekce = spec["gerekce"]
        self.tip = TIPLER[spec.get("tip", "aralik")]
        self.kontrol = bool(spec.get("kontrol", False))
        self.basit = bool(spec.get("basit", False))
        self.pay = float(spec["pay"])
        self.boyutlar = []      # (grup, ad, değerler)
        self.sabitler = {}      # (grup, ad) -> değer
        for grup, kaynak in (("g", spec.get("parametreler", {})), ("c", spec.get("cikis", uzay.get("cikis", {}))),
                             ("v", spec.get("veto", uzay.get("veto", {})))):
            for k, s in kaynak.items():
                g = izgara(s)
                if g is None:
                    self.sabitler[(grup, k)] = s
                else:
                    self.boyutlar.append((grup, k, g))
        self.D = len(self.boyutlar)
        self.boy = [len(b[2]) for b in self.boyutlar]
        for (f, _op, _o) in spec.get("kosullar", []):
            if f not in OZ:
                raise ValueError(f"{ad}: bilinmeyen özellik {f}")
        self.aktif = sorted({OZ[f] for f, _, _ in spec.get("kosullar", [])})
        self.aktif_w = [OZ[f] for f in OZELLIKLER if f in spec.get("agirliklar", {})]

    def buyukluk(self):
        return math.prod(self.boy) if self.boy else 1

    def birim_to_genom(self, u):
        return tuple(min(int(u[j] * self.boy[j]), self.boy[j] - 1) for j in range(self.D))

    def coz(self, genom):
        """genom -> (giriş param dict, çıkış dict, veto dict) okunur değerler."""
        g, c, v = {}, dict(CIKIS_VARSAYILAN), dict(VETO_VARSAYILAN)
        hedef = {"g": g, "c": c, "v": v}
        for (grup, k), val in self.sabitler.items():
            _yerlestir(hedef[grup], k, val)
        for (grup, k, degerler), i in zip(self.boyutlar, genom, strict=True):
            _yerlestir(hedef[grup], k, degerler[i])
        return g, c, v

    def satir(self, genom):
        """Motorun kullandığı sayısal satır: lo[F], hi[F], w[F], esik, olasilik, çıkış ve veto sütunları."""
        g, c, v = self.coz(genom)
        lo = [-math.inf] * F
        hi = [math.inf] * F
        for f, op, opd in self.spec.get("kosullar", []):
            x = _deger(opd, g)
            i = OZ[f]
            if op == ">=":
                lo[i] = max(lo[i], x)
            elif op == ">":
                lo[i] = max(lo[i], math.nextafter(x, math.inf))
            elif op == "<=":
                hi[i] = min(hi[i], x)
            elif op == "<":
                hi[i] = min(hi[i], math.nextafter(x, -math.inf))
            else:
                raise ValueError(op)
        w = [0.0] * F
        for f, opd in self.spec.get("agirliklar", {}).items():
            w[OZ[f]] = float(_deger(opd, g))
        esik = float(_deger(self.spec["esik"], g)) if "esik" in self.spec else 0.0
        olas = float(_deger(self.spec["olasilik"], g)) if "olasilik" in self.spec else 0.0
        cik = [float(SINYAL_KODLARI[c[k]]) if k == "sinyal" else float(FIYAT_KODLARI[c[k]]) if k == "fiyat"
               else float(c[k]) for k in CIKIS_ALANLARI]
        vet = [math.inf if v["spread_max_bp"] is None else float(v["spread_max_bp"]),
               -math.inf if v["btc_veto"] is None else float(v["btc_veto"]), float(v["asya"])]
        return lo, hi, w, esik, olas, cik, vet


def _yerlestir(d, k, val):
    if isinstance(val, dict):
        d.update(val)
    else:
        d[k] = val


def _deger(opd, g):
    if isinstance(opd, (int, float)):
        return float(opd)
    return float(sum(g[p.strip()] for p in str(opd).split("+")))


def uye_anahtari(aile_idx, genom):
    """Üye kimliği (64 bit): ziyaret kümesi ve kayıtlar için. Çakışma olasılığı 10^6 üyede ~10^-8."""
    h = hashlib.blake2b(repr((aile_idx, tuple(genom))).encode(), digest_size=8).digest()
    return int.from_bytes(h, "little")


# ---------------------------------------------------------------- popülasyon
class Populasyon:
    """Canlı değerlendirilen n satır. Aile blokları bitişik ve sabit; satırlar arama sırasında yeniden yazılabilir.
    Sütunlar array('d') -> numpy motoru np.frombuffer ile kopyasız görür."""

    def __init__(self, n, tohum=1, uzay=None, ornekleyici="sobol", kural=None):
        self.uzay = copy.deepcopy(uzay or VARSAYILAN_UZAY)
        self.kural = dict(VARSAYILAN_KURAL, **(kural or {}))
        self.n, self.tohum, self.ornekleyici = int(n), int(tohum), ornekleyici
        self.aileler = [Aile(ad, s, self.uzay) for ad, s in self.uzay["aileler"].items()]
        self.kimlik = "POP-" + hashlib.sha256(json.dumps(
            {"uzay": self.uzay, "n": self.n, "tohum": self.tohum, "ornekleyici": ornekleyici, "kural": self.kural,
             "surum": SURUM}, sort_keys=True, default=str).encode()).hexdigest()[:12]
        say = _paylastir(self.n, [a.pay for a in self.aileler])
        fazla = 0
        for i, a in enumerate(self.aileler):      # küçük uzaylı (basit) aileler: satır sayısı ≤ uzay büyüklüğü
            if say[i] > a.buyukluk():
                fazla += say[i] - a.buyukluk()
                say[i] = a.buyukluk()
        if fazla:
            en = max((i for i, a in enumerate(self.aileler) if not a.kontrol), key=lambda i: self.aileler[i].buyukluk())
            say[en] += fazla
        self.bloklar = []
        bas = 0
        for s in say:
            self.bloklar.append((bas, bas + s))
            bas += s
        self.Dmax = max(a.D for a in self.aileler)
        n = self.n
        self.lo = array("d", [0.0]) * (n * F)
        self.hi = array("d", [0.0]) * (n * F)
        self.w = array("d", [0.0]) * (n * F)
        self.esik = array("d", [0.0]) * n
        self.olas = array("d", [0.0]) * n
        self.cik = {k: array("d", [0.0]) * n for k in CIKIS_ALANLARI}
        self.vet = {k: array("d", [0.0]) * n for k in VETO_ALANLARI}
        self.aile = array("b", [0]) * n
        self.tip = array("b", [0]) * n
        self.kontrol = array("b", [0]) * n
        self.genom = array("h", [0]) * (n * max(self.Dmax, 1))
        self.uye = array("Q", [0]) * n
        self.dogum = array("q", [0]) * n            # doğum zamanı (ms); 0 = başlangıç
        self.ziyaret = set()                         # uzayda değerlendirilen her üye (deneme sayısına girer)
        self._akis = {}
        for ai, (a, (b0, b1)) in enumerate(zip(self.aileler, self.bloklar, strict=True)):
            for i, gen in enumerate(self.yeni_genomlar(ai, b1 - b0)):
                self.yaz(b0 + i, ai, gen)

    # --- örnekleme
    def yeni_genomlar(self, ai, k):
        """Ailenin örnekleme akışından k yeni (daha önce ziyaret edilmemiş) genom."""
        a = self.aileler[ai]
        if a.D == 0:
            return [()] * k
        out, gor = [], set()
        deneme = 0
        while len(out) < k and deneme < 50 * k + 100:
            if self.ornekleyici == "sobol":
                ak = self._akis.get(ai) or Sobol(a.D, alt_tohum(self.tohum, a.ad))
                self._akis[ai] = ak
                birim = ak.sonraki(k - len(out))
            else:
                birim = lhs(k - len(out), a.D, alt_tohum(self.tohum, f"{a.ad}:{len(self.ziyaret)}:{deneme}"))
            for u in birim:
                g = a.birim_to_genom(u)
                if g not in gor and uye_anahtari(ai, g) not in self.ziyaret:
                    out.append(g)
                    gor.add(g)
            deneme += len(birim)
        while len(out) < k:                 # küçük uzay tükendi: tekrar (ziyaret sayısı artmaz)
            out.append(out[len(out) % max(1, len(out))] if out else a.birim_to_genom([0.5] * a.D))
        return out

    def yaz(self, i, ai, genom, ts=0):
        a = self.aileler[ai]
        lo, hi, w, esik, olas, cik, vet = a.satir(genom)
        self.lo[i * F:(i + 1) * F] = array("d", lo)
        self.hi[i * F:(i + 1) * F] = array("d", hi)
        self.w[i * F:(i + 1) * F] = array("d", w)
        self.esik[i], self.olas[i] = esik, olas
        for k, x in zip(CIKIS_ALANLARI, cik, strict=True):
            self.cik[k][i] = x
        for k, x in zip(VETO_ALANLARI, vet, strict=True):
            self.vet[k][i] = x
        self.aile[i], self.tip[i], self.kontrol[i] = ai, a.tip, int(a.kontrol)
        D = max(self.Dmax, 1)
        gen = list(genom) + [0] * (D - len(genom))
        self.genom[i * D:(i + 1) * D] = array("h", gen)
        key = uye_anahtari(ai, genom)
        self.uye[i] = key
        self.dogum[i] = ts
        self.ziyaret.add(key)

    def genom_al(self, i):
        a = self.aileler[self.aile[i]]
        D = max(self.Dmax, 1)
        return tuple(self.genom[i * D:i * D + a.D])

    def parametreler(self, i):
        a = self.aileler[self.aile[i]]
        g, c, v = a.coz(self.genom_al(i))
        return {"aile": a.ad, "basit": a.basit, "kontrol": a.kontrol, "giris": g, "cikis": c, "veto": v,
                "uye": f"{self.uye[i]:016x}"}

    # --- bilgi
    def uzay_buyuklugu(self):
        return sum(a.buyukluk() for a in self.aileler)

    def kayit_metni(self):
        """DENEMELER.md'ye eklenecek kayıt metni (taslak)."""
        satirlar = [f"## Popülasyon {self.kimlik} (n={self.n}, tohum={self.tohum}, örnekleyici={self.ornekleyici})",
                    "", f"Uzay büyüklüğü: {self.uzay_buyuklugu():.3e} üye. Kurallar: "
                    + json.dumps(self.kural, ensure_ascii=False), "",
                    "| Aile | Pay | Satır | Uzay | Basit | Kontrol | Gerekçe |", "|---|---|---|---|---|---|---|"]
        for a, (b0, b1) in zip(self.aileler, self.bloklar, strict=True):
            satirlar.append(f"| {a.ad} | {a.pay:.2f} | {b1 - b0} | {a.buyukluk():.2e} | {'evet' if a.basit else ''} | "
                            f"{'evet' if a.kontrol else ''} | {a.gerekce} |")
        return "\n".join(satirlar)

    def durum(self):
        return {"kimlik": self.kimlik, "akis": {str(k): v.durum() for k, v in self._akis.items()}}

    def akis_yukle(self, st):
        for k, v in st.get("akis", {}).items():
            a = self.aileler[int(k)]
            self._akis[int(k)] = Sobol(a.D, alt_tohum(self.tohum, a.ad), v["i"], v["x"])


def _paylastir(n, paylar):
    """En büyük kalan yöntemiyle n satırı paylara böl (her aileye en az 1)."""
    toplam = sum(paylar)
    ham = [n * p / toplam for p in paylar]
    say = [max(1, int(h)) for h in ham]
    kalan = n - sum(say)
    sira = sorted(range(len(paylar)), key=lambda i: -(ham[i] - int(ham[i])))
    i = 0
    while kalan > 0:
        say[sira[i % len(sira)]] += 1
        kalan -= 1
        i += 1
    while kalan < 0:
        j = max(range(len(say)), key=lambda i: say[i])
        say[j] -= 1
        kalan += 1
    return say
