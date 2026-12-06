"""v2.0.7.466-468: Getiri Kiyaslamasi yardimcilari - faiz seviye serisi, hover metni, AYLIK degisim tablosu."""
import ast, datetime as dt, types
import numpy as np
import pandas as pd

_n = [0]


def ok(k, m):
    assert k, "BASARISIZ: " + m
    _n[0] += 1


_src = open("app.py", encoding="utf-8").read()
_ist = {"_kiyas_hover_metni", "_faiz_seviye_serisi", "fmt_tr", "fmt_tr_isaretli", "_aylik_degisim_tablosu",
        "_kiyas_aylik_ciz"}
_govde = [n for n in ast.parse(_src).body
          if (isinstance(n, ast.FunctionDef) and n.name in _ist)
          or (isinstance(n, ast.Assign) and any(getattr(t, "id", "") in ("_TR_AY_KISA", "_TR_AY_UZUN", "_AYLIK_SIRA")
                                                for t in n.targets))]
_figs, _tablolar, _caps = [], [], []
NS = {"pd": pd, "np": np, "st": types.SimpleNamespace(plotly_chart=lambda f, **k: _figs.append(f),
                                                      dataframe=lambda d, **k: _tablolar.append(d),
                                                      caption=lambda c: _caps.append(c))}
exec(compile(ast.Module(body=_govde, type_ignores=[]), "app_parca", "exec"), NS)
IDX = pd.date_range("2026-04-01", "2026-12-05", freq="D")


def test_faiz_once_olculmeyen_gunler_bos():
    v = NS["_faiz_seviye_serisi"]([(dt.date(2026, 10, 11), 44.0), (dt.date(2026, 11, 20), 43.0)], IDX)
    s = v["seri"]
    ok(s.loc[:"2026-10-10"].isna().all(), "ilk kayittan once oran yok (NaN)")
    ok(s.loc["2026-10-11"] == 44.0 and s.iloc[-1] == 43.0, "kayitli oran ileri tasinir")


def test_hover_kendi_degeri():
    yuzde = pd.Series(np.zeros(len(IDX)), index=IDX)
    b = {"seri": pd.Series(np.linspace(12938, 10922, len(IDX)), index=IDX), "birim": "puan", "ondalik": 0}
    m = NS["_kiyas_hover_metni"](yuzde, b)
    ok(m[0] == " - 12.938 puan" and m[-1] == " - 10.922 puan", f"BIST hover: {m[0]!r} {m[-1]!r}")


def test_aylik_degisim():
    # kapanis: 31.03=100, 30.04=110, 29.05=99, Haziran yok -> Haziran None
    kap = pd.Series([95.0, 100.0, 105.0, 110.0, 99.0, 99.5],
                    index=pd.to_datetime(["2026-03-27", "2026-03-31", "2026-04-15", "2026-04-30", "2026-05-29",
                                          "2026-07-14"]))
    c = pd.Series(np.nan, index=pd.date_range("2026-04-01", "2026-07-15"))
    c.loc["2026-04-30"] = 2.0
    c.loc["2026-05-31"] = 4.04
    c = c.ffill().fillna(0.0)
    t = NS["_aylik_degisim_tablosu"](
        {"Repo": c, "Portföyünüz": c}, {"BIST 100": kap},
        {"BIST 100": {"birim": "puan", "ondalik": 0}},
        {"2026-04": 5.07, "2026-05": 2.16}, dt.date(2026, 4, 1), pd.Timestamp("2026-07-15"))
    ok([str(a) for a in t["aylar"]] == ["2026-04", "2026-05", "2026-06", "2026-07"], f"aylar {t['aylar']}")
    b = t["oran"]["BIST 100"]
    ok(abs(b[0] - 10.0) < 1e-9 and abs(b[1] + 10.0) < 1e-9, f"BIST Nisan +10 (31.03 bazli), Mayis -10: {b}")
    ok(b[2] is None and abs(b[3] - (99.5 / 99 - 1) * 100) < 1e-9, f"Haziran veri yok, Temmuz Mayis sonuna gore: {b}")
    ok("31.03.2026: 100 -> 30.04.2026: 110 puan" == t["metin"]["BIST 100"][0], t["metin"]["BIST 100"][0])
    e = t["oran"]["ENAG Enflasyon"]
    ok(e[:2] == [5.07, 2.16] and e[2] is None, f"ENAG Nisan baslangic degeri 5,07: {e}")
    r = t["oran"]["Repo"]
    ok(abs(r[0] - 2.0) < 1e-9 and abs(r[1] - 2.04) < 1e-6 and abs(r[2]) < 1e-9, f"faiz: basit birikim farki: {r}")
    p_ = t["oran"]["Portföyünüz"]
    ok(abs(p_[1] - 2.0) < 1e-6, f"portfoy: bilesik oran: {p_}")
    ok(t["son_kismi"] is True, "15 Temmuz ay ici")
    sv = NS["_faiz_seviye_serisi"]([(dt.date(2026, 5, 10), 44.0)], pd.date_range("2026-04-01", "2026-07-15"))
    t2 = NS["_aylik_degisim_tablosu"]({"Repo": c}, {}, {"Repo": sv}, {}, dt.date(2026, 4, 1), pd.Timestamp("2026-07-15"))
    ok(t2["varsayim"]["Repo"] == [True, True, False, False] and "VARSAYIM" in t2["metin"]["Repo"][0],
       f"ilk kayittan (10.05) onceki aylar varsayim: {t2['varsayim']}")
    NS["_kiyas_aylik_ciz"](t, {}, {})
    ok(len(_figs) == 1 and list(_tablolar[0].columns)[:2] == ["Portföyünüz", "BIST 100"], "grafik + tablo")
    ok(_tablolar[0].index[-1] == "Tem 2026 (15 güne kadar)" and _tablolar[0].iloc[0]["ENAG Enflasyon"] == "+5,07%",
       f"tablo: {_tablolar[0].iloc[0].to_dict()} {_tablolar[0].index[-1]}")


def test_pozisyon_sirasi_ve_aciklama():
    """v2.0.7.469: Pozisyon Bazli grafik - kendi sirasi (ticker'lar + ENAG), gunluk ffill'li kapanis, kendi aciklamasi."""
    gun = pd.date_range("2026-09-30", "2026-12-05")
    btc = pd.Series(np.linspace(4000000, 2300000, len(gun)), index=gun)
    t = NS["_aylik_degisim_tablosu"]({}, {"BTC": btc}, {"BTC": {"birim": "TL", "ondalik": 2}},
                                     {"2026-10": 2.68, "2026-11": 1.74}, dt.date(2026, 10, 29),
                                     pd.Timestamp("2026-12-05"), sira=["BTC", "ENAG Enflasyon"])
    ok(list(t["oran"]) == ["BTC", "ENAG Enflasyon"] and len(t["aylar"]) == 3, f"sira/aylar: {list(t['oran'])}")
    b = t["oran"]["BTC"]
    ok(abs(b[0] - (btc["2026-10-31"] / btc["2026-09-30"] - 1) * 100) < 1e-9, "Ekim: 30.09 bazli tam ay")
    ok(t["oran"]["ENAG Enflasyon"] == [2.68, 1.74, None], "ENAG Ekim/Kasim, Aralik yok")
    _caps.clear()
    NS["_kiyas_aylik_ciz"](t, {}, {}, aciklama="POZ")
    ok(_caps[-1].startswith("POZ") and "Portföyünüz" not in _caps[-1], "kendi aciklamasi")


if __name__ == "__main__":
    for _ad, _f in list(globals().items()):
        if _ad.startswith("test_") and callable(_f):
            _f()
    print(f"test_kiyas_kendi_fiyat: {_n[0]}/{_n[0]} OK")
