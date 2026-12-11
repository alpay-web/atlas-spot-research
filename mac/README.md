# Mac'te 7/24 çalışma (2026-12-11 akşamından itibaren)

- Klasör: `~/Desktop/atlas-paper` (Claude bağlı klasör olarak okur/yazar).
- Sahip `run.sh`'yi bir kez başlattı; döngü her çıkışta `python -m atlas_paper.recorder .` modülünü 10 sn sonra yeniden çalıştırır.
- `atlas_paper/recorder.py` artık yalnızca bir başlatıcı (`atlas_paper_recorder_shim.py`): `lab.run` canlı laboratuvarını çalıştırır.
- Terminal gerekmeden uzaktan kontrol: `control/STOP` varsa bekler; `control/RESTART` değişince yeni kodla yeniden başlar.
- Mac'ten api.binance.com'a TLS bağlantısı kesiliyor (errno 54); aşılmaz. Veri kaynağı TradingView tarayıcısı (Mac'ten erişilebilir).
- Python: /Library/Frameworks/Python.framework 3.13, `.venv` içinde.
