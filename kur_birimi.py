# -*- coding: utf-8 -*-
"""v2.0.7.476 - Doviz fiyatini '1 birim yabanci para' olcegine cevirir (tek kaynak; streamlit/borsapy gerektirmez).

canlidoviz Japon yenini genellikle 100 yen, BAZI GUNLER 1 yen uzerinden verir (2026-04-23: 0,27; ertesi gun 28,3). Sabit
100'e bolmek o gunleri 100 kat dusuk gosteriyor, hic bolmemek (gece worker'i, radar) sahte %9.900 getiri uretebiliyordu.
Kural: deger esikten buyukse 100 birimlik kotasyondur, 100'e bolunur; degilse zaten 1 birimliktir, dokunulmaz.
Esik (3 TL): 1 yen ~0,3 TL, 100 yen ~30 TL (2023'te 14); iki olcegin tam ortasinda, her iki yone ~10 kat pay var."""
CARPAN = {"JPYTRY": (100.0, 3.0)}          # ticker: (kotasyon birimi, esik)


def _ayar(ticker):
    t = str(ticker or "").upper()
    return CARPAN.get(t if t.endswith("TRY") else t + "TRY")


def fiyat(ticker, v):
    """Tek fiyat -> 1 birimlik fiyat. None aynen doner."""
    a = _ayar(ticker)
    if v is None or a is None:
        return v if v is None else float(v)
    v = float(v)
    return v / a[0] if v > a[1] else v


def seri(ticker, s):
    """Kapanis serisi (pandas) -> her gun kendi birimine gore 1 birimlik fiyat."""
    a = _ayar(ticker)
    return s if s is None or a is None else s.where(~(s > a[1]), s / a[0])


def ohlc(ticker, df):
    """Open/High/Low/Close tablosu: gunun birimi Close'dan belirlenir, dort fiyat birlikte cevrilir. Hacme dokunulmaz."""
    a = _ayar(ticker)
    if a is None or df is None or len(df) == 0 or "Close" not in df.columns:
        return df
    df = df.copy()
    kol = [c for c in ("Open", "High", "Low", "Close") if c in df.columns]
    df[kol] = df[kol].astype(float)
    m = df["Close"] > a[1]
    df.loc[m, kol] = df.loc[m, kol] / a[0]
    return df
