"""Popülasyon laboratuvarı: milyar boyutlu bildirimsel parametre uzayı, donanım bütçesiyle sınırlı canlı popülasyon,
gölge defterler, uyarlanabilir (ileriye dönük) arama ve çoklu test güvenceleri. Tasarım: POPULASYON.md.

Kural 2 (backtest yok) ve kural 4 (her deneme kayda geçer) için bkz. POPULASYON.md §2.
"""
from lab.populasyon.defter import np as _np

NUMPY_VAR = _np is not None
