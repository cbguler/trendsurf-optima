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


# 1) Surekli dusen seri: SMA60 alti, 3A negatif; hacim son 5 gunde yari yariya -> hacim dusuyor (kayit icin)
dusen = seri(np.linspace(200, 120, 90))
hacim_dusen = seri([1000.0] * 85 + [400.0] * 5)
g = S.trend_gostergeleri(dusen, hacim_dusen, bugun=BUGUN)
ok(g["SMA60_Alti"] is True, f"dusen seri SMA60 alti olmali: {g}")
ok(g["Ret3M"] is not None and g["Ret3M"] < 0, f"dusen seri 3A negatif olmali: {g}")
ok(g["Hacim_Dusuyor"] is True, f"hacim dusuyor olmali: {g}")

# 2) Goreli kural: grup ortancasindan kotu -> elenir; grup daha da kotuyse (kriz) -> kalir
ok(S.dusus_trendinde_mi(g["SMA60_Alti"], g["Ret3M"], -10.0) is True, "grup -10, varlik daha kotu -> elenir")
ok(S.dusus_trendinde_mi(g["SMA60_Alti"], g["Ret3M"], -60.0) is False, "krizde piyasadan az dusen kalir")
ok(S.dusus_trendinde_mi(True, 5.0, 12.0) is True, "yukselen piyasada geride kalan + SMA60 alti -> elenir")

# 3) Hacim artik kuralin sarti degil; gosterge yine hesaplanir
hacim_artan = seri([1000.0] * 85 + [2500.0] * 5)
g2 = S.trend_gostergeleri(dusen, hacim_artan, bugun=BUGUN)
ok(g2["Hacim_Dusuyor"] is False, f"hacim artiyor -> False: {g2}")
ok(S.trend_gostergeleri(dusen, None, bugun=BUGUN)["Hacim_Dusuyor"] is None, "hacim yok -> None")
ok(S.trend_gostergeleri(dusen, seri([0.0] * 90), bugun=BUGUN)["Hacim_Dusuyor"] is None, "hep sifir hacim = veri yok")

# 4) Yukselen seri -> elenmez
yuk = seri(np.linspace(100, 160, 90))
g4 = S.trend_gostergeleri(yuk, hacim_dusen, bugun=BUGUN)
ok(g4["SMA60_Alti"] is False and g4["Ret3M"] > 0, f"yukselen seri: {g4}")
ok(S.dusus_trendinde_mi(g4["SMA60_Alti"], g4["Ret3M"], -5.0) is False, "yukselen elenmez")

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

# 10) CSV'den gelen degerler ve bilinmeyenler
ok(S.dusus_trendinde_mi("True", "-3.5", "-1.0") is True, "metin degerler")
ok(S.dusus_trendinde_mi(np.bool_(True), -5.0, -1.0) is True, "numpy bool")
ok(S.dusus_trendinde_mi(True, -5.0, float("nan")) is False, "grup ortancasi bilinmiyor -> uygulanmaz")
ok(S.dusus_trendinde_mi(None, -10, 0) is False, "SMA bilinmiyor")
ok(S.dusus_trendinde_mi(True, None, 0) is False, "Ret3M bilinmiyor")
ok(S.dusus_trendinde_mi(True, -2.0, -2.0) is False, "ortancaya esit kotu sayilmaz")
ok(S.dusus_trendinde_mi(False, -50.0, 0.0) is False, "SMA60 ustu elenmez")


# 11) Optimizer: goreli kural, grup ortancasi TUM evrenden; izleme listesi; eski CSV
def satir(t, kat, alti, r3, skor=75.0, tur=None, ret1m=6.0):
    return {"Ticker": t, "Ad": t, "Kategori": kat, "Tur": tur, "Son_Fiyat": 10.0, "RSI": 50.0, "Ret1M": ret1m,
            "Vol": 30.0, "Optima_Skor": skor, "SMA60_Alti": alti, "Ret3M": r3, "Getiri_Tarihi": "2026-11-27"}


def evren():
    rows = [satir("AAA", "BIST", True, -40.0),      # grubu (ortanca -20) daha kotu + SMA60 alti -> elenir
            satir("BBB", "BIST", True, -10.0),      # piyasadan az dustu -> kalir
            satir("CCC", "BIST", False, -45.0),     # SMA60 ustu -> kalir
            satir("DDD", "BIST", None, None)]       # bilinmiyor -> kalir
    # havuz disi (skor/1A yuzunden) ama grup ortancasina katilan hisseler: ortanca BIST = -20
    rows += [satir(f"X{i}", "BIST", True, -20.0, skor=30.0, ret1m=-3.0) for i in range(5)]
    return pd.DataFrame(rows)


ort = P.trend_grup_ortancalari(evren())
ok(abs(ort[("BIST", "")] - (-20.0)) < 1e-9, f"BIST ortancasi: {ort}")
s1 = P.optimize_portfolio(evren(), 10000, {"BIST": 1.0}, 5, strateji="kuresel")
secilen = {r["ticker"] for r in s1["secilenler"]}
ok(secilen == {"BBB", "CCC", "DDD"}, f"secilenler: {secilen}")
ok(s1["trend_elenen"] == {"BIST": 1}, f"trend_elenen: {s1['trend_elenen']}")
ok("BIST 1" in P.trend_notu(s1) and "ortanca" in P.trend_notu(s1), P.trend_notu(s1))
s2 = P.optimize_portfolio(evren(), 10000, {"BIST": 1.0}, 5, watchlist_mode=True, strateji="kuresel")
ok("AAA" in {r["ticker"] for r in s2["secilenler"]}, "izleme listesinde kullanicinin secimi korunur")
eski = evren().drop(columns=["SMA60_Alti", "Ret3M"])
s3 = P.optimize_portfolio(eski, 10000, {"BIST": 1.0}, 5, strateji="kuresel")
ok(not s3["trend_elenen"], "gosterge kolonu olmayan eski CSV: kural uygulanmaz")

# 12) Fon turu gruplari: hisse fonu hisse fonlariyla, para piyasasi para piyasasiyla; kucuk grup -> kategori
fon = [satir(f"H{i}", "TEFAS", True, -15.0, skor=30.0, tur="Hisse Senedi Fonu") for i in range(5)]
fon += [satir(f"P{i}", "TEFAS", False, 9.0, skor=30.0, tur="Para Piyasasi Fonu") for i in range(5)]
fon += [satir("K1", "TEFAS", True, 1.0, skor=30.0, tur="Kucuk Tur")]
o2 = P.trend_grup_ortancalari(pd.DataFrame(fon))
ok(o2[("TEFAS", "Hisse Senedi Fonu")] == -15.0 and o2[("TEFAS", "Para Piyasasi Fonu")] == 9.0, f"tur ortancalari: {o2}")
ok(("TEFAS", "Kucuk Tur") not in o2, "5'ten az uyeli tur kaydedilmez")
ok(P._trend_ortancasi(o2, "TEFAS", "Kucuk Tur") == o2[("TEFAS", "")], "kucuk tur kategori ortancasina duser")
ok(S.dusus_trendinde_mi(True, -10.0, P._trend_ortancasi(o2, "TEFAS", "Hisse Senedi Fonu")) is False,
   "hisse fonu -10 (grubu -15) kalir")
ok(S.dusus_trendinde_mi(True, 5.0, P._trend_ortancasi(o2, "TEFAS", "Para Piyasasi Fonu")) is True,
   "para piyasasi +5 (grubu +9) ve SMA60 alti -> elenir")

print(f"TAMAM: {_n['ok']} kontrol gecti.")
