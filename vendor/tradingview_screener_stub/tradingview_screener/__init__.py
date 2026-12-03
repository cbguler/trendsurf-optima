"""tradingview_screener YER TUTUCUSU - TrendSurf Optima v2.0.7.452 (3 Aralik 2026).

Neden: borsapy (tum surumleri) `tradingview-screener>=3.0.0` paketine bagimli ve borsapy/scanner.py onu ACILISTA
import ediyor. 3 Aralik 2026'da PyPI bu paketi sunmamaya basladi (pypi.org/pypi/tradingview-screener/json -> 404),
Streamlit Cloud "Error installing requirements" verdi.

TrendSurf Optima borsapy'nin yalniz Ticker / FX / Crypto / download / crypto_pairs kisimlarini kullanir; TradingView
taramasini (borsapy.scanner) HIC kullanmaz. Bu paket yalniz import'u karsilar; tarama cagrilirsa acik hata verir.
Gercek paket PyPI'ye donerse requirements.txt'deki satir kaldirilip normal kuruluma donulebilir.
"""
__version__ = "3.0.0+tso"

_MESAJ = ("tradingview-screener yer tutucusu: TradingView taramasi bu kurulumda yok "
          "(TrendSurf Optima bu ozelligi kullanmaz).")


class Query:
    def __init__(self, *args, **kwargs):
        raise RuntimeError(_MESAJ)


class Column:
    def __init__(self, *args, **kwargs):
        raise RuntimeError(_MESAJ)


def col(*args, **kwargs):
    raise RuntimeError(_MESAJ)


And = Or = col
