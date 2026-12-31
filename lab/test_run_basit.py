"""run.py basit aile bağlantısı: durum kaydı/yükleme ve hata yalıtımı."""
import json

from lab import run


def test_basit_durum_kaydedilir_ve_yuklenir(tmp_path):
    t = ["BINANCE:BTCUSDT", "BINANCE:ETHUSDT"]
    a = run.basit_kur(t, out=str(tmp_path))
    snaps = {s: {"close": 100.0, "bid": 99.9, "ask": 100.1, "Perf.1M": 5.0, "ATR": 3.0} for s in t}
    run.basit_isle(a, 1_797_000_000_000, snaps, out=str(tmp_path))
    st = {"basit": a.durum()}
    (tmp_path / "state.json").write_text(json.dumps(st))
    b = run.basit_kur(t, out=str(tmp_path))
    assert b.durum() == a.durum()


def test_basit_hata_lab_i_dusurmez(tmp_path):
    class Bozuk:
        def gozle(self, ts, snaps):
            raise ValueError("x")
    run.basit_isle(Bozuk(), 1, {}, out=str(tmp_path))
    assert "basit: ValueError" in (tmp_path / "errors.jsonl").read_text()


def test_emekli_varyant_islem_acmaz(tmp_path, monkeypatch):
    monkeypatch.setenv("ATLAS_EMEKLI", "V01,V08,")
    lab, _ = run.kur(out=str(tmp_path), tohum=1)
    assert set(lab.devre_disi) == {"V01", "V08"}
    snaps = {f"BINANCE:S{i}USDT": {"close": 100.0, "bid": 99.99, "ask": 100.01} for i in range(400)}
    for i in range(30):
        run.isle(lab, 1_797_000_000_000 + i * 10_000, 1_797_000_000 + i * 10, snaps, out=str(tmp_path))
    assert not lab.books["V08"].positions and not lab.books["V08"].pending


def test_yarim_kalmis_gzip_acilisi_dusurmez(tmp_path):
    import gzip
    for ad, n in (("snap_20260101_00.jsonl.gz", 3), ("snap_20260101_01.jsonl.gz", 2)):
        ham = b"".join(gzip.compress((json.dumps({"ts": i, "d": {}}) + "\n").encode()) for i in range(n))
        (tmp_path / ad).write_bytes(ham[:-12] if n == 3 else ham)        # ilk dosyanın son parçası kesik
    assert len(list(run.snap_kayitlari(tmp_path.glob("*.gz")))) >= 4
