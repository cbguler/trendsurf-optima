# -*- coding: utf-8 -*-
"""v2.0.7.440: dusus trendi kurali (scoring.trend_gostergeleri / dusus_trendinde_mi) ve optimizer dislamasi.
Calistir: python test_dusus_trendi.py. Ag KULLANILMAZ."""
import datetime as dt
import sys
import numpy as np
import pandas as pd

import scoring as S
import portfoy_optimizasyon as P

_n = {"ok": 0}


def ok(kosul, mesaj):
    if not kosul:
        print("HATA:", mesaj)
        sys.exit(1)
    _n["ok"] += 1


BUGUN = dt.date(2026, 11, 30)


def seri(degerler, son="2026-11-27", freq="B"):
    idx = pd.bdate_range(end=son, periods=len(degerler)) if freq == "B" else pd.date_range(end=son, periods=len(degerler))
    return pd.Series(degerler, index=idx, dtype=float)


# 1) Surekli dusen seri: SMA60 alti, 3A negatif; hacim son 5 gunde yari yariya -> hacim dusuyor
dusen = seri(np.linspace(200, 120, 90))
hacim_dusen = seri([1000.0] * 85 + [400.0] * 5)
g = S.trend_gostergeleri(dusen, hacim_dusen, bugun=BUGUN)
ok(g["SMA60_Alti"] is True, f"dusen seri SMA60 alti olmali: {g}")
ok(g["Ret3M"] is not None and g["Ret3M"] < 0, f"dusen seri 3A negatif olmali: {g}")
ok(g["Hacim_Dusuyor"] is True, f"hacim dusuyor olmali: {g}")
ok(S.dusus_trendinde_mi(g["SMA60_Alti"], g["Ret3M"], g["Hacim_Dusuyor"]) is True, "uc sart -> dusus trendi")

# 2) Ayni seri, hacim ARTIYOR -> kural uygulanmaz
hacim_artan = seri([1000.0] * 85 + [2500.0] * 5)
g2 = S.trend_gostergeleri(dusen, hacim_artan, bugun=BUGUN)
ok(g2["Hacim_Dusuyor"] is False, f"hacim artiyor -> False: {g2}")
ok(S.dusus_trendinde_mi(g2["SMA60_Alti"], g2["Ret3M"], g2["Hacim_Dusuyor"]) is False, "hacim artarken elenmez")

# 3) Hacim verisi YOK -> iki sart yeterli (Bahri'nin karari)
g3 = S.trend_gostergeleri(dusen, None, bugun=BUGUN)
ok(g3["Hacim_Dusuyor"] is None, "hacim yok -> None")
ok(S.dusus_trendinde_mi(g3["SMA60_Alti"], g3["Ret3M"], g3["Hacim_Dusuyor"]) is True, "hacimsiz: iki sart yeterli")
g3b = S.trend_gostergeleri(dusen, seri([0.0] * 90), bugun=BUGUN)
ok(g3b["Hacim_Dusuyor"] is None, "hep sifir hacim = veri yok")

# 4) Yukselen seri -> elenmez
yuk = seri(np.linspace(100, 160, 90))
g4 = S.trend_gostergeleri(yuk, hacim_dusen, bugun=BUGUN)
ok(g4["SMA60_Alti"] is False and g4["Ret3M"] > 0, f"yukselen seri: {g4}")
ok(S.dusus_trendinde_mi(g4["SMA60_Alti"], g4["Ret3M"], g4["Hacim_Dusuyor"]) is False, "yukselen elenmez")

# 5) Son ay toparlanan ama 3A negatif, fiyat SMA60 ustu -> elenmez (sartlarin hepsi gerekir)
topar = seri(list(np.linspace(300, 100, 70)) + list(np.linspace(100, 190, 20)))
g5 = S.trend_gostergeleri(topar, None, bugun=BUGUN)
ok(g5["Ret3M"] < 0 and g5["SMA60_Alti"] is False, f"toparlanan: {g5}")
ok(S.dusus_trendinde_mi(g5["SMA60_Alti"], g5["Ret3M"], None) is False, "SMA60 ustu elenmez")

# 6) Yetersiz gecmis: 40 bar -> SMA60 None -> kural uygulanmaz
kisa = seri(np.linspace(150, 100, 40))
g6 = S.trend_gostergeleri(kisa, None, bugun=BUGUN)
ok(g6["SMA60_Alti"] is None and g6["Ret3M"] is None, f"kisa seri: {g6}")
ok(S.dusus_trendinde_mi(g6["SMA60_Alti"], g6["Ret3M"], None) is False, "bilinmeyen veri ile elenmez")

# 7) Kripto: 90 gunluk takvim serisi (bar=gun) -> ilk bar 89 gun once; 5 gun tolerans ile 3A hesaplanir
kr = seri(np.linspace(300, 200, 90), freq="D")
g7 = S.trend_gostergeleri(kr, None, bugun=BUGUN)
ok(g7["Ret3M"] is not None and g7["Ret3M"] < 0, f"kripto 89 gunluk pencere kabul: {g7}")
kr_kisa = seri(np.linspace(300, 200, 80), freq="D")
ok(S.trend_gostergeleri(kr_kisa, None, bugun=BUGUN)["Ret3M"] is None, "80 gunluk seri: 3A hesaplanmaz")

# 8) Tarih indeksi olmayan seri: 3A uydurulmaz
g8 = S.trend_gostergeleri(pd.Series(np.linspace(200, 100, 90)), None, bugun=BUGUN)
ok(g8["Ret3M"] is None and g8["SMA60_Alti"] is True, f"tarihsiz: {g8}")

# 9) Bugunun kismi hacim cubugu dislanir
idx = pd.bdate_range(end="2026-11-30", periods=90)
v_kismi = pd.Series([1000.0] * 89 + [10.0], index=idx)      # bugun gun ortasi: kucuk kismi hacim
ok(S.trend_gostergeleri(pd.Series(np.linspace(200, 120, 90), index=idx), v_kismi, bugun=BUGUN)["Hacim_Dusuyor"] is False,
   "bugunun kismi cubugu hacim dusuyor saydirmamali")

# 10) CSV'den gelen degerler
ok(S.dusus_trendinde_mi("True", "-3.5", "nan") is True, "metin True / NaN hacim")
ok(S.dusus_trendinde_mi(True, -3.5, float("nan")) is True, "NaN hacim = bilinmiyor")
ok(S.dusus_trendinde_mi(np.bool_(True), -1.0, np.bool_(False)) is False, "numpy bool")
ok(S.dusus_trendinde_mi(None, -10, True) is False, "SMA bilinmiyor")
ok(S.dusus_trendinde_mi(True, None, True) is False, "Ret3M bilinmiyor")
ok(S.dusus_trendinde_mi(True, 0.0, True) is False, "Ret3M sifir negatif degil")

# 11) Optimizer: dusus trendindeki aday tabloya alinmaz; izleme listesinde korunur; not metni
def evren():
    satir = lambda t, alti, r3, hd: {"Ticker": t, "Ad": t, "Kategori": "BIST", "Son_Fiyat": 10.0, "RSI": 50.0,
                                    "Ret1M": 6.0, "Vol": 30.0, "Optima_Skor": 75.0,
                                    "SMA60_Alti": alti, "Ret3M": r3, "Hacim_Dusuyor": hd}
    return pd.DataFrame([satir("AAA", True, -12.0, True),     # elenir
                         satir("BBB", True, -12.0, None),     # hacim yok -> elenir
                         satir("CCC", True, -12.0, False),    # hacim artiyor -> kalir
                         satir("DDD", False, -12.0, True),    # SMA60 ustu -> kalir
                         satir("EEE", None, None, None)])     # bilinmiyor -> kalir

s1 = P.optimize_portfolio(evren(), 10000, {"BIST": 1.0}, 5)
secilen = {r["ticker"] for r in s1["secilenler"]}
ok(secilen == {"CCC", "DDD", "EEE"}, f"secilenler: {secilen}")
ok(s1["trend_elenen"] == {"BIST": 2}, f"trend_elenen: {s1['trend_elenen']}")
ok(s1["havuz_sayilari"]["BIST"] == 3, f"havuz: {s1['havuz_sayilari']}")
ok("BIST 2" in P.trend_notu(s1), P.trend_notu(s1))
s2 = P.optimize_portfolio(evren(), 10000, {"BIST": 1.0}, 5, watchlist_mode=True)
ok({r["ticker"] for r in s2["secilenler"]} >= {"AAA", "BBB"}, "izleme listesinde kullanicinin secimi korunur")
ok(P.trend_notu(s2) == "", "izleme listesinde not yok")
eski = evren().drop(columns=["SMA60_Alti", "Ret3M", "Hacim_Dusuyor"])
s3 = P.optimize_portfolio(eski, 10000, {"BIST": 1.0}, 5)
ok(len(s3["secilenler"]) == 5 and not s3["trend_elenen"], "gosterge kolonu olmayan eski CSV: kural uygulanmaz")

print(f"TAMAM: {_n['ok']} kontrol gecti.")
