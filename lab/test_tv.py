import pytest

from lab import tv_recorder as tv


def test_post_refuses_any_other_host():
    with pytest.raises(ValueError):
        tv.post("https://api.binance.com/api/v3/order", {})


def test_post_builds_request_for_allowed_host(monkeypatch):
    seen = {}

    class R:
        def __enter__(self): return self
        def __exit__(self, *a): return False
        def read(self): return b'{"data": []}'

    def fake(req, timeout):
        seen["url"] = req.full_url
        return R()

    monkeypatch.setattr(tv.urllib.request, "urlopen", fake)
    assert tv.post(tv.SCAN_CRYPTO, {"x": 1}) == {"data": []}
    assert seen["url"] == tv.SCAN_CRYPTO
