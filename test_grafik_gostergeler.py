# -*- coding: utf-8 -*-
"""v2.0.7.460: candle_fig gosterge secenekleri (MA, Bollinger, RSI, MACD). app.py'den yalniz candle_fig ve _CANDLE_LEGEND AST ile yuklenir
(ag/veritabani yok). Calistir: python3 test_grafik_gostergeler.py"""
import ast
import sys

import numpy as np
import pandas as pd
import plotly.graph_objects as go

SONUC = [0, 0]


def ok(k, m):
    SONUC[0 if k else 1] += 1
    print(("TAMAM " if k else "HATA  ") + m)


SRC = open("app.py", encoding="utf-8").read()
TREE = ast.parse(SRC)
parcalar = []
for n in TREE.body:
    if isinstance(n, ast.FunctionDef) and n.name == "candle_fig":
        parcalar.append(ast.get_source_segment(SRC, n))
    elif isinstance(n, ast.Assign) and isinstance(n.targets[0], ast.Name) and n.targets[0].id == "_CANDLE_LEGEND":
        parcalar.append(ast.get_source_segment(SRC, n))
ns = {"pd": pd, "np": np, "go": go, "HAS_PLOTLY": True}
exec("\n\n".join(parcalar), ns)
candle_fig = ns["candle_fig"]

rng = np.random.default_rng(1)
gun = pd.bdate_range(end="2026-12-11", periods=300)
c = 100 * np.exp(np.cumsum(rng.normal(0, .015, len(gun))))
o = c * (1 + rng.normal(0, .004, len(gun)))
h = np.maximum(o, c) * 1.005
l = np.minimum(o, c) * 0.995
hacimli = pd.DataFrame({"Open": o, "High": h, "Low": l, "Close": c, "Volume": rng.integers(1000, 90000, len(gun)).astype(float)}, index=gun)
hacimsiz = hacimli.drop(columns="Volume")


def adlar(f):
    return [t.name for t in f.data]


def yax(f):
    return sorted(k for k in f.layout.to_plotly_json() if k.startswith("yaxis"))


# varsayilan = eski gorunum
f = candle_fig(hacimli, "T")
ok(adlar(f) == ["T", "MA20", "MA50", "Hacim"] and yax(f) == ["yaxis", "yaxis2"] and f.layout.height == 490, "varsayilan: mum + MA20 + MA50 + hacim, iki panel, yukseklik 490")
f = candle_fig(hacimsiz, "T")
ok(adlar(f) == ["T", "MA20", "MA50"] and yax(f) == ["yaxis"] and f.layout.height == 390, "hacimsiz varsayilan: tek panel, yukseklik 390")
# gostergeler
f = candle_fig(hacimli, "T", gostergeler={"ma": False})
ok(adlar(f) == ["T", "Hacim"], "MA kapali")
f = candle_fig(hacimli, "T", gostergeler={"boll": True})
ok(sorted(n for n in adlar(f) if n.startswith("Bollinger")) == ["Bollinger alt", "Bollinger üst"], "Bollinger: ust ve alt bant ayri adla (imlec kutusunda ayirt edilir)")
f = candle_fig(hacimli, "T", gostergeler={"boll": True, "rsi": True, "macd": True})
hv = {t.name: t.hovertemplate for t in f.data if t.name not in ("T", "Hacim")}
ok(all(h and "<extra>" + n + "</extra>" in h and "|" in h for n, h in hv.items()) and {"MA20", "MA50", "Bollinger üst", "Bollinger alt", "RSI (14)", "MACD", "MACD sinyal", "MACD histogram"} <= set(hv), "imlec kutusu: her gosterge cizgisinde ad + deger + kisa aciklama")
ok("20 günlük ortalama + 2 standart sapma" in hv["Bollinger üst"] and "20 günlük ortalama - 2 standart sapma" in hv["Bollinger alt"], "imlec kutusu: Bollinger ust/alt aciklamalari")
f = candle_fig(hacimli, "T", gostergeler={"rsi": True})
ok(yax(f) == ["yaxis", "yaxis2", "yaxis3"] and tuple(f.layout.yaxis3.range) == (0, 100) and list(f.layout.meta["sabit_y"]) == ["yaxis3"], "RSI paneli: 3. eksen 0-100 ve sabit isaretli")
rsi = next(t for t in f.data if t.name == "RSI (14)")
ok(float(np.nanmin(rsi.y)) >= 0 and float(np.nanmax(rsi.y)) <= 100, "RSI degerleri 0-100")
f = candle_fig(hacimli, "T", gostergeler={"rsi": True, "macd": True})
ok(yax(f) == ["yaxis", "yaxis2", "yaxis3", "yaxis4"] and f.layout.height == 490 + 260, "RSI + MACD: dort panel, yukseklik 750")
ok(f.layout.xaxis4.showticklabels is True and f.layout.xaxis.showticklabels is False and f.layout.xaxis3.showticklabels is False, "yalniz en alt panelde tarih etiketi")
# hacimsiz varlikta RSI: panel 2
f = candle_fig(hacimsiz, "T", gostergeler={"rsi": True})
ok(yax(f) == ["yaxis", "yaxis2"] and list(f.layout.meta["sabit_y"]) == ["yaxis2"], "hacimsiz + RSI: RSI ikinci panelde, sabit eksen yaxis2")
# kisa gecmis
kisa = hacimli.iloc[-10:]
f = candle_fig(kisa, "T", gostergeler={"rsi": True, "macd": True})
ok(f is not None and yax(f) == ["yaxis", "yaxis2"], "10 satirlik gecmiste RSI/MACD paneli eklenmez")
# TEFAS para akisi paneli
akis = hacimsiz.copy()
akis["Net_Akis"] = rng.normal(0, 1e6, len(akis))
f = candle_fig(akis, "T", gostergeler={"macd": True})
ok(any(t.name == "Para akışı" for t in f.data) and yax(f) == ["yaxis", "yaxis2", "yaxis3"], "para akisi paneli korunur, MACD ucuncu panel")
# OHLC yoksa cizgi grafigi, gostergeler yok sayilir
cizgi = pd.DataFrame({"Close": c}, index=gun)
f = candle_fig(cizgi, "T", gostergeler={"rsi": True, "macd": True, "boll": True})
ok(f is not None and adlar(f) == ["T"], "OHLC yoksa cizgi grafigi, gosterge yok")
for _f in (candle_fig(hacimli, "T"), candle_fig(hacimsiz, "T"), candle_fig(hacimli, "T", gostergeler={"rsi": True, "macd": True})):
    ok(_f.layout.hovermode == "x unified" and _f.layout.xaxis.hoverformat == "%d.%m.%Y", "birlesik imlec kutusu (x unified), gg.aa.yyyy")
ok(candle_fig(hacimli, "T").layout.xaxis.rangebreaks[0].bounds == ("sat", "mon"), "hafta sonu islem yoksa eksen hafta sonunu atlar")
_g7 = pd.date_range(end="2026-12-11", periods=300)
_k7 = hacimli.set_axis(_g7)
ok(not candle_fig(_k7, "T").layout.xaxis.rangebreaks, "kripto: hafta sonu mumlari gorunur")
_d7 = _k7.copy()
for _k in ("Open", "High", "Low"):
    _d7.loc[_g7.dayofweek >= 5, _k] = _d7.loc[_g7.dayofweek >= 5, "Close"]
ok(len(candle_fig(_d7, "T").layout.xaxis.rangebreaks) == 1, "doviz/maden: hafta sonu tekrar satirlari atlanir")
print("\n%d/%d TAMAM" % (SONUC[0], sum(SONUC)))
sys.exit(1 if SONUC[1] else 0)
