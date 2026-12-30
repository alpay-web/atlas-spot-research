from lab.analiz.kapi_teori import donemler, en_buyuk_dusus, kacan_yukselis, kapi, simule, v_yolu


def test_simetrik_v_kapi_dipten_15_gun_sonra_acilir():
    x = v_yolu(40, 40, 1.0, 1.0)
    g = kapi(x)
    acilis = next(t for t in range(41, len(g)) if g[t] == 1)
    assert acilis == 40 + 16                      # 2k - 30 > 0 -> k = 16 (sürekli zamanda 15)
    assert kacan_yukselis(x, g) == [16.0]         # dipten açılışa kadar kaçan yükseliş


def test_sert_v_daha_erken_acilir_ama_kacan_buyur():
    x = v_yolu(40, 40, 1.0, 3.0)
    g = kapi(x)
    acilis = next(t for t in range(41, len(g)) if g[t] == 1)
    assert acilis == 40 + 8                        # 4k - 30 > 0
    assert kacan_yukselis(x, g) == [24.0]          # ~30ab/(a+b) = 22,5


def test_yardimcilar():
    assert donemler([None, 0, 0, 1, 0, 1, 1], 0) == [(1, 3), (4, 5)]
    assert en_buyuk_dusus([0, 2, -1, 3, 1]) == 3


def test_suruklenmesiz_kapi_yarim_zaman_kapali():
    o = simule(gun=40_000, ufuklar=(90,))
    assert 0.4 < o["kapali_oran"] < 0.6
    assert 0.5 < o["dd_oran"][90]["medyan"] < 0.95
