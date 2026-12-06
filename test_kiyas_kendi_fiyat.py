"""v2.0.7.466/467: Getiri Kiyaslamasi - faiz seviye serisi ve tek grafikte hover'daki kendi deger metni."""
import ast, datetime as dt
import numpy as np
import pandas as pd

_n = [0]


def ok(k, m):
    assert k, "BASARISIZ: " + m
    _n[0] += 1


_src = open("app.py", encoding="utf-8").read()
_ist = {"_kiyas_hover_metni", "_faiz_seviye_serisi", "fmt_tr"}
_mod = ast.Module(body=[n for n in ast.parse(_src).body if isinstance(n, ast.FunctionDef) and n.name in _ist],
                  type_ignores=[])
NS = {"pd": pd, "np": np}
exec(compile(_mod, "app_parca", "exec"), NS)
IDX = pd.date_range("2026-04-01", "2026-12-05", freq="D")


def test_faiz_once_olculmeyen_gunler_bos():
    v = NS["_faiz_seviye_serisi"]([(dt.date(2026, 10, 11), 44.0), (dt.date(2026, 11, 20), 43.0)], IDX)
    s = v["seri"]
    ok(s.loc[:"2026-10-10"].isna().all(), "ilk kayittan once oran yok (NaN)")
    ok(s.loc["2026-10-11"] == 44.0 and s.loc["2026-11-19"] == 44.0 and s.iloc[-1] == 43.0, "kayitli oran ileri tasinir")
    ok("11.10.2026" in v["not"] and v["birim"] == "yıllık %", f"not: {v['not']}")


def test_faiz_baslangictan_onceki_kayit():
    v = NS["_faiz_seviye_serisi"]([(dt.date(2026, 3, 31), 46.0), (dt.date(2026, 7, 1), 42.0)], IDX)
    ok(v["seri"].iloc[0] == 46.0 and v["not"] == "", "baslangictan onceki son kayit ilk gune tasinir")


def test_hover_kendi_degeri():
    yuzde = pd.Series(np.zeros(len(IDX)), index=IDX)
    b = {"seri": pd.Series(np.linspace(12938, 10922, len(IDX)), index=IDX), "birim": "puan", "ondalik": 0}
    m = NS["_kiyas_hover_metni"](yuzde, b)
    ok(m[0] == " - 12.938 puan" and m[-1] == " - 10.922 puan", f"BIST hover: {m[0]!r} {m[-1]!r}")
    f = NS["_faiz_seviye_serisi"]([(dt.date(2026, 10, 11), 44.0)], IDX)
    mf = NS["_kiyas_hover_metni"](yuzde, f)
    ok("ölçülmedi" in mf[0] and mf[-1] == " - 44,00 yıllık %", f"faiz hover: {mf[0]!r} {mf[-1]!r}")
    ok(NS["_kiyas_hover_metni"](yuzde, None) == [""] * len(IDX), "seviye yoksa bos")


if __name__ == "__main__":
    for _ad, _f in list(globals().items()):
        if _ad.startswith("test_") and callable(_f):
            _f()
    print(f"test_kiyas_kendi_fiyat: {_n[0]}/{_n[0]} OK")
