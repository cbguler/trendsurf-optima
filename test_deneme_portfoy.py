# -*- coding: utf-8 -*-
"""v2.0.7.477: deneme portfoyu motoru, liste hesabi ve ENAG cizgisi (ag/DB gerektirmez). Calistir: python3 test_deneme_portfoy.py"""
import datetime as D
import sys

import numpy as np
import pandas as pd

import deneme_portfoy as dp
import deneme_sinyal as ds

N = [0]


def sy_renk():
    import types
    sys.modules.setdefault("streamlit", types.ModuleType("streamlit"))
    import deneme_sayfa
    return deneme_sayfa.RENK


def ok(c, m):
    if not c:
        print("BASARISIZ:", m)
        sys.exit(1)
    N[0] += 1


yakin = lambda a, b, t=1e-6: abs(a - b) <= t * max(1, abs(b))
VAL = lambda k: 2 if k.startswith("BIST|") else 0

# --- calisma gunu
ok(dp.calisma_gunu(D.datetime(2027, 1, 5, 2, 10)) == "2027-01-04", "02:10 -> onceki gun")
ok(dp.calisma_gunu(D.datetime(2027, 1, 5, 9, 50)) == "2027-01-04", "gecikmis is -> yine onceki gun")
ok(dp.calisma_gunu(D.datetime(2027, 1, 5, 11, 0)) is None, "seans icinde calismaz")
ok(dp.calisma_gunu(D.datetime(2027, 1, 5, 20, 0)) == "2027-01-05", "aksam -> ayni gun")

# --- Trend-Risk: onceki gunun karari, tavan, kategori yeri, valor, masraf
d = dp.yeni_durum("t")
d["emir"] = {"karar": "2027-01-04", "sat": [], "hedef": [{"k": f"BIST|A{i}", "ad": f"A{i}"} for i in range(5)] +
             [{"k": f"TEFAS|F{i}", "ad": f"F{i}"} for i in range(5)]}
f = {h["k"]: {"f": 10.0} for h in d["emir"]["hedef"]}
ok(dp.trend_risk_isle(d, "2027-01-04", f, VAL) == [], "karar gunu islem yapilmaz")
f["BIST|A0"]["tavan"] = True
isl = dp.trend_risk_isle(d, "2027-01-05", f, VAL)
ok(len(isl) == 9 and "BIST|A0" not in d["poz"], "tavandaki hisse alinmaz")
ok(d["emir"] is None, "karar bir kez kullanilir")
bist = [x for x in isl if x["k"].startswith("BIST")]
ok(yakin(dp.toplam(d), 30000 - sum(x["masraf"] for x in isl)), "toplam = 30.000 - masraf")
ok(yakin(bist[0]["masraf"], bist[0]["tutar"] * .002) and isl[-1]["masraf"] == 0, "masraf oranlari")
dp.degerle(d, "2027-01-06", {"BIST|A1": {"f": 11.0}})
ok(yakin(d["poz"]["BIST|A1"]["deger"], bist[0]["tutar"] * 1.1), "fiyat artisi")
d["emir"] = {"karar": "2027-01-06", "sat": ["BIST|A1", "TEFAS|F0"], "hedef": []}
nakit = d["nakit"]
isl = dp.trend_risk_isle(d, "2027-01-07", {"BIST|A1": {"f": 11.0}, "TEFAS|F0": {"f": 10.0}}, VAL)
ok(len(isl) == 2 and len(d["bekleyen"]) == 1 and d["bekleyen"][0][0] == "2027-01-11", "BIST parasi T+2 is gunu (Per -> Pzt)")
ok(yakin(d["nakit"] - nakit, isl[1]["tutar"]), "fon parasi ayni gun (valor 0)")
dp.degerle(d, "2027-01-11", {})
ok(not d["bekleyen"], "valor gunu nakde gecer")
d["emir"] = {"karar": "2027-01-11", "sat": ["BIST|A2"], "hedef": []}
ok(dp.trend_risk_isle(d, "2027-01-12", {"BIST|A2": {"f": 9.0, "taban": True}}, VAL) == [], "tabandaki hisse satilmaz")
d["emir"] = {"karar": "2027-01-12", "sat": [], "hedef": [{"k": "BIST|A2", "ad": ""}, {"k": "BIST|B1", "ad": ""}]}
ok(dp.trend_risk_isle(d, "2027-01-13", {"BIST|B1": {"f": 5.0}, "BIST|A2": {"f": 5.0}}, VAL) == [], "BIST yeri doluysa yeni hisse alinmaz")

# --- bolunme ve temettu: duzeltilmis seri
p = dp.yeni_durum("u")
dp._al(p, "2027-01-05", "BIST|X", "X", 100.0, 10, [], "")
dp.degerle(p, "2027-01-06", {"BIST|X": {"f": 104.0, "duz": {"2027-01-04": (98.0, 98.0)}}})
ok(yakin(p["poz"]["BIST|X"]["deger"], 1040), "Is Yatirim gunu henuz yok: ham fiyat")
dp.degerle(p, "2027-01-07", {"BIST|X": {"f": 52.0, "duz": {"2027-01-05": (50.0, 100.0), "2027-01-06": (52.0, 104.0), "2027-01-07": (52.0, 52.0)}}})
ok(yakin(p["poz"]["BIST|X"]["deger"], 1040), "%100 bedelsiz deger degistirmez")
dp.degerle(p, "2027-01-08", {})
ok(yakin(p["poz"]["BIST|X"]["deger"], 1040), "fiyat yoksa deger ayni kalir")

# --- 3 aylik liste
u = dp.yeni_durum("u")
s = {"donem": "2027-01", "gun": "2026-12-31", "liste": [{"ticker": f"H{i}"} for i in range(20)]}
f = {f"BIST|H{i}": {"f": 10.0} for i in range(20)}
f["BIST|H3"]["tavan"] = True
ok(dp.ucuz_yukselen_isle(u, "2026-12-31", f, s) == [], "sinyal gunu islem yok")
isl = dp.ucuz_yukselen_isle(u, "2027-01-04", f, s)
ok(len(u["poz"]) == 10 and "BIST|H3" not in u["poz"] and "BIST|H10" in u["poz"], "tavandaki atlanir, siradaki alinir")
ok(max(p["deger"] for p in u["poz"].values()) - min(p["deger"] for p in u["poz"].values()) < 1e-6, "esit pay")
ok(u["nakit"] >= 0 and u["nakit"] < 150, "nakit eksiye dusmez")
ok(dp.ucuz_yukselen_isle(u, "2027-01-05", f, s) == [], "ayni donemde ikinci islem yok")
s2 = {"donem": "2027-04", "gun": "2027-03-31", "liste": [{"ticker": f"H{i}"} for i in range(1, 11)] + [{"ticker": "H12"}]}
f = {k: {"f": 12.0} for k in f}
f["BIST|H0"] = {"f": 8.0, "taban": True}
dp.degerle(u, "2027-04-01", f)
T = dp.toplam(u)
isl = dp.ucuz_yukselen_isle(u, "2027-04-01", f, s2)
ok(u["kalan"] == ["BIST|H0"] and "BIST|H0" in u["poz"], "tabandaki hisse bekler")
ok("BIST|H3" in u["poz"] and u["nakit"] >= -1e-6, "yeni giren alindi, nakit eksi degil")
ok(yakin(dp.toplam(u), T - sum(x["masraf"] for x in isl)), "yenilemede deger yalniz masraf kadar azalir")
dp.ucuz_yukselen_isle(u, "2027-04-02", {"BIST|H0": {"f": 8.0}}, s2)
ok("BIST|H0" not in u["poz"] and u["kalan"] == [], "ertesi gun satilir")

# --- kiyaslar: hepsi ayni gun 30.000 TL'den baslar; eksik fiyatla deneme baslamaz (v2.0.7.480: AFA dahil)
_kf, dp.trend_risk_karari = {"v": 1.0}, lambda d, gun, df: d.update(emir={"karar": gun, "sat": [], "hedef": []})
_ham = lambda df, gun: {**{a: 10.0 * _kf["v"] for a in dp.FIYAT_KIYAS}, "ppf": {}}
_is = lambda gun, durum, ham=_ham: dp.gunu_isle(gun, None, durum, None, True, fiyat_f=lambda *a: {}, kiyas_f=ham, valor_gun=VAL)
_d = _is("2026-12-31", {})[0]
try:
    _is("2027-01-04", __import__("copy").deepcopy(_d), lambda df, gun: {**_ham(df, gun), dp.AMERIKA_AD: None})
    ok(False, "eksik kiyas fiyatiyla baslamamali")
except RuntimeError as e:
    ok(dp.AMERIKA_AD in str(e), "eksik kiyas fiyatinda deneme baslamaz, ertesi calismada yeniden denenir")
_d, _v, _ = _is("2027-01-04", _d)
ok(all(yakin(_v[a], 30000) for a in dp.KIYASLAR), "butun kiyaslar ilk gun 30.000 TL")
_kf["v"] = 1.1
_, _v, _ = _is("2027-01-05", _d)
ok(yakin(_v[dp.AMERIKA_AD], 33000) and set(dp.FIYAT_KIYAS) < set(dp.KIYASLAR), "Amerika hisse fonu fiyatiyla ilerler")

# --- v2.0.7.483: Ucu Esit (TMG + TTA + para piyasasi)
_eski = __import__("copy").deepcopy(_is("2026-12-31", {})[0]); _eski.pop("uc_esit")      # 31 Aralik'ta kaydedilen gercek durumda yok
_kf["v"] = 1.0
_uf = {"TEFAS|TMG": {"f": 1.4424}, "TEFAS|TTA": {"f": .5565}}
_ui = lambda gun, durum, f: dp.gunu_isle(gun, None, durum, None, True, fiyat_f=lambda *a: f, kiyas_f=_ham, valor_gun=lambda k: 3 if k.endswith("TMG") else 1)
_d, _v, _isl = _ui("2027-01-04", _eski, _uf)
_u = _d["uc_esit"]
ok(len(_isl["uc_esit"]) == 2 and all(abs(p["deger"] - 10000) < 2 for p in _u["poz"].values()) and abs(_u["nakit"] - 10000) < 4 and yakin(_v[dp.ADLAR["uc_esit"]], 30000), "ilk islem gunu: ucte bir TMG, ucte bir TTA, ucte bir nakit; ilk gun 30.000 TL")
_f2 = {"TEFAS|TMG": {"f": 1.4424 * 1.2}, "TEFAS|TTA": {"f": .5565 * .9}}
_d, _v, _isl = _ui("2027-06-01", _d, _f2)
ok(_isl["uc_esit"] == [] and abs(_v[dp.ADLAR["uc_esit"]] - 31000) < 3, "yil icinde islem yok, deger fon fiyatlariyla degisir")
_d, _v, _isl = _ui("2028-01-03", _d, _f2)
_u = _d["uc_esit"]
ok([x["islem"] for x in _isl["uc_esit"]] == ["SAT", "AL"] and all(abs(p["deger"] - 31000 / 3) < 3 for p in _u["poz"].values()) and _u["nakit"] >= 0 and len(_u["bekleyen"]) == 1 and abs(dp.toplam(_u) - 31000) < 3, "yeni yilin ilk islem gunu esitlenir; satis parasi valorde bekler, toplam degismez")
_d2, _v2, _isl2 = _ui("2027-01-04", __import__("copy").deepcopy(_is("2026-12-31", {})[0]), {"TEFAS|TMG": {"f": 1.0}})
ok(_isl2["uc_esit"] == [] and _d2["uc_esit"]["son_donem"] is None and yakin(_v2[dp.ADLAR["uc_esit"]], 30000), "bir fonun fiyati yoksa alim ertesi gune kalir")
_d2, _, _isl2 = _ui("2027-01-05", _d2, _uf)
ok(len(_isl2["uc_esit"]) == 2 and set(dp.ADLAR.values()) <= set(sy_renk()), "ertesi gun alinir; her portfoyun rengi var")

# --- para piyasasi carpani
ok(yakin(dp.ppf_carpani({c: 1.0 for c in "abcdef"}, {**{c: 1.001 for c in "abcde"}, "f": 9.0}), 1.001), "aykiri fon atilir")
ok(dp.ppf_carpani({}, {"a": 1.0}) == 1.0, "ilk gun carpani 1")

# --- sinyal donemi ve son 12 ay
ok(ds.sinyal_donemi(D.date(2027, 1, 1)) == ("2027-01", D.date(2026, 12, 31)), "ocak donemi")
ok(ds.sinyal_donemi(D.date(2027, 4, 2)) == ("2027-04", D.date(2027, 3, 31)), "nisan donemi")
ok(ds.sinyal_donemi(D.date(2027, 2, 1)) is None and ds.sinyal_donemi(D.date(2026, 10, 1)) is None, "donem disi")
ok(ds.ceyrekler(D.date(2026, 12, 31), 3) == [(2026, 12), (2026, 9), (2026, 6)], "ceyrekler yil sonu")
ok(ds.ceyrekler(D.date(2027, 3, 31), 2) == [(2027, 3), (2026, 12)], "ceyrekler mart sonu")
z = {(2026, 9): {"3Z": 30., "3DF": 40., "4C": 5., "2O": 100., "2AA": 10., "2BA": 20.}, (2025, 12): {"3Z": 50., "3DF": 60., "4C": 9.},
     (2025, 9): {"3Z": 35., "3DF": 41., "4C": 4.}}
o = ds.oniki_aylik("XI_29", z, (2026, 9))
ok((o["T3Z"], o["T3DF"], o["T4C"], o["borc"]) == (45., 59., 10., 30.), "son 12 ay")
o = ds.oniki_aylik("UFRS", z, (2026, 9))
ok(o["T3Z"] == 45. and np.isnan(o["T3DF"]) and np.isnan(o["borc"]), "bankada yalniz net kar ve ozkaynak")

# --- ENAG cizgisi: yalniz aciklanan tam aylar
import types  # noqa: E402
sys.modules.setdefault("streamlit", types.ModuleType("streamlit"))
import deneme_sayfa as sy  # noqa: E402
ok(set(dp.KIYASLAR) <= set(sy.RENK), "her kiyasin rengi var")
o, ay = sy.enag_serisi({"2027-01": 5.0, "2027-02": 3.0}, "2027-01-04", "2027-02-20")
ok(len(o) == 2 and yakin(o[-1][1], 31500) and ay == "Ocak 2027", "bitmemis ay yazilmaz")
o, ay = sy.enag_serisi({"2027-01": 5.0}, "2027-01-04", "2027-03-20")
ok(len(o) == 2, "aciklanmamis ay yazilmaz")
v, g, dus = sy.ozet([30000, 33000, 29700])
ok(yakin(g, -1) and yakin(dus, -10), "getiri ve en buyuk dusus")
ok(sy._sonraki_yenileme(D.date(2027, 1, 5)) == "Nisan 2027" and sy._sonraki_yenileme(D.date(2027, 11, 5)) == "Ocak 2028", "sonraki yenileme")

# --- v2.0.7.478: tablo yoksa sayfa olusturup yeniden okur; veritabani yoksa hata yukari cikar
say = {"hazir": 0}


def _oku_sahte():
    if not say["hazir"]:
        raise RuntimeError("relation does not exist")
    return {}


dp.durum_oku, dp.sinyal_oku, dp.gunler_oku = _oku_sahte, lambda: None, lambda: []
dp.tablolari_hazirla = lambda: say.update(hazir=say["hazir"] + 1)
ok(sy.kayitlari_oku() == ({}, None, []) and say["hazir"] == 1, "eksik tablo sayfada olusturulur")
ok(sy.kayitlari_oku() == ({}, None, []) and say["hazir"] == 1, "tablo varken yeniden hazirlanmaz")
dp.tablolari_hazirla, say["hazir"] = lambda: None, 0
try:
    sy.kayitlari_oku()
    ok(False, "hata yutulmamali")
except RuntimeError:
    ok(True, "")


# --- borsa acik mi: iki kaynak (v2.0.7.482)
def _patla(): raise RuntimeError("kaynak yok")


G = ["2027-01-04", "2027-01-05"]
ok(dp.borsa_acik_mi("2027-01-04", (_patla, lambda: G)) is True, "birinci kaynak cevap vermese de ikinci gunu iceriyorsa acik")
ok(dp.borsa_acik_mi("2027-01-01", (lambda: G, lambda: G)) is False, "iki kaynak da cevap verip icermiyorsa kapali")
ok(dp.borsa_acik_mi("2027-01-02", (_patla, _patla)) is False, "hafta sonu kaynaga sorulmaz")
for kay in ((_patla, _patla), (_patla, lambda: ["2026-12-31"]), (lambda: [], lambda: ["2026-12-31"])):
    try:
        dp.borsa_acik_mi("2027-01-04", kay)
        ok(False, "dogrulanamayan gun kapali sayilmamali")
    except RuntimeError:
        ok(True, "")
print(f"test_deneme_portfoy: {N[0]} kontrol gecti")
