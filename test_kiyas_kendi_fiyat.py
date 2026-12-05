"""v2.0.7.466: Getiri Kiyaslamasi 'kendi fiyatlari' - faiz seviye serisi ve kucuk grafik basliklari."""
import ast, datetime as dt, types
import numpy as np
import pandas as pd

_n = [0]


def ok(k, m):
    assert k, "BASARISIZ: " + m
    _n[0] += 1


_src = open("app.py", encoding="utf-8").read()
_ist = {"_kiyas_kendi_fiyatlari_ciz", "_faiz_seviye_serisi", "fmt_tr", "fmt_tr_isaretli"}
_mod = ast.Module(body=[n for n in ast.parse(_src).body if isinstance(n, ast.FunctionDef) and n.name in _ist],
                  type_ignores=[])
_figs, _caps = [], []
NS = {"pd": pd, "np": np, "st": types.SimpleNamespace(plotly_chart=lambda f, **k: _figs.append(f),
                                                      caption=lambda c: _caps.append(c))}
exec(compile(_mod, "app_parca", "exec"), NS)
IDX = pd.date_range("2026-04-01", "2026-12-05", freq="D")


def test_faiz_once_olculmeyen_gunler_bos():
    v = NS["_faiz_seviye_serisi"]([(dt.date(2026, 10, 11), 44.0), (dt.date(2026, 11, 20), 43.0)], IDX)
    s = v["seri"]
    ok(s.loc[:"2026-10-10"].isna().all(), "ilk kayittan once oran cizilmez (sabit varsayim yok)")
    ok(s.loc["2026-10-11"] == 44.0 and s.loc["2026-11-19"] == 44.0 and s.iloc[-1] == 43.0, "kayitli oran ileri tasinir")
    ok("11.10.2026" in v["not"] and v["birim"] == "yıllık %", f"not: {v['not']}")


def test_faiz_baslangictan_onceki_kayit():
    v = NS["_faiz_seviye_serisi"]([(dt.date(2026, 3, 31), 46.0), (dt.date(2026, 7, 1), 42.0)], IDX)
    ok(v["seri"].iloc[0] == 46.0 and v["not"] == "", "baslangictan onceki son kayit ilk gune tasinir")


def test_basliklar_kendi_degeri():
    _figs.clear()
    seviye = {"BIST 100": {"seri": pd.Series(np.linspace(12448, 13259, len(IDX)), index=IDX), "birim": "puan",
                           "ondalik": 0, "not": ""},
              "Altın": {"seri": pd.Series(np.linspace(6802, 5270, len(IDX)), index=IDX), "birim": "TL/gram",
                        "ondalik": 2, "not": ""}}
    NS["_kiyas_kendi_fiyatlari_ciz"](seviye, {}, {}, dt.date(2026, 4, 1))
    b = [a.text for a in _figs[0].layout.annotations]
    ok("12.448" in b[0] and "13.259" in b[0] and "01.04.2026" in b[0], f"BIST baslik: {b[0]}")
    ok("6.802,00" in b[1] and "5.270,00" in b[1], f"altin baslik: {b[1]}")


if __name__ == "__main__":
    for _ad, _f in list(globals().items()):
        if _ad.startswith("test_") and callable(_f):
            _f()
    print(f"test_kiyas_kendi_fiyat: {_n[0]}/{_n[0]} OK")
