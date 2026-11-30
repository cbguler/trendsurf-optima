# -*- coding: utf-8 -*-
"""v2.0.7.441: volatilite puani kategori (TEFAS'ta fon turu) ici ceyreklik sira ile.
Calistir: python test_vol_kategori.py. Ag KULLANILMAZ."""
import os
import sys
import tempfile
import time
import pandas as pd

import scoring as S

_n = {"ok": 0}


def ok(kosul, mesaj):
    if not kosul:
        print("HATA:", mesaj)
        sys.exit(1)
    _n["ok"] += 1


def evren():
    rows = []
    for i, v in enumerate([40, 50, 60, 70, 80, 90, 100, 110]):          # BIST: q = 57.5 / 75 / 92.5
        rows.append({"Ticker": f"B{i}", "Kategori": "BIST", "Son_Fiyat": 10.0, "Vol": v})
    for i, v in enumerate([20, 24, 26, 28, 30]):                          # hisse fonu: q = 24 / 26 / 28
        rows.append({"Ticker": f"H{i}", "Kategori": "TEFAS", "Tur": "Hisse Senedi Fonu", "Son_Fiyat": 1.0,
                     "Vol": v, "Vol_Kaynak": "GERCEK"})
    for i, v in enumerate([1.0, 1.2, 1.4, 1.6, 1.8]):                     # para piyasasi
        rows.append({"Ticker": f"P{i}", "Kategori": "TEFAS", "Tur": "Para Piyasasi Fonu", "Son_Fiyat": 1.0,
                     "Vol": v, "Vol_Kaynak": "GERCEK"})
    rows.append({"Ticker": "K1", "Kategori": "TEFAS", "Tur": "Kucuk Tur", "Son_Fiyat": 1.0, "Vol": 9.0,
                 "Vol_Kaynak": "GERCEK"})
    # dislanmasi gerekenler: risk sinifi tahmini, fiyatsiz, gecmissiz
    rows.append({"Ticker": "R1", "Kategori": "TEFAS", "Tur": "Hisse Senedi Fonu", "Son_Fiyat": 1.0, "Vol": 500.0,
                 "Vol_Kaynak": "RISK_SINIFI"})
    rows.append({"Ticker": "B9", "Kategori": "BIST", "Son_Fiyat": 0.0, "Vol": 900.0})
    rows += [{"Ticker": f"M{i}", "Kategori": "MADEN", "Son_Fiyat": 5.0, "Vol": 25.0, "_gecmis_veri_yok": True}
             for i in range(6)]
    return pd.DataFrame(rows)


e = S.vol_esiklerini_hesapla(evren())
ok(e[("BIST", "")] == (57.5, 75.0, 92.5), f"BIST esikleri (fiyatsiz dislanir): {e[('BIST', '')]}")
ok(e[("TEFAS", "Hisse Senedi Fonu")] == (24.0, 26.0, 28.0), f"hisse fonu (risk sinifi dislanir): {e}")
ok(("TEFAS", "Kucuk Tur") not in e, "5'ten az uyeli tur kaydedilmez")
ok(("MADEN", "") not in e, "gecmissiz maden esik uretmez")
ok(("TEFAS", "") in e, "TEFAS geneli var")

S.vol_esiklerini_ayarla(e)
try:
    ok(S._vol_puani(57.5, "BIST") == 15 and S._vol_puani(57.6, "BIST") == 10, "BIST alt ceyrek siniri dahil")
    ok(S._vol_puani(75, "BIST") == 10 and S._vol_puani(92.5, "BIST") == 5 and S._vol_puani(93, "BIST") == 0, "BIST")
    ok(S._vol_puani(24, "TEFAS", "Hisse Senedi Fonu") == 15, "hisse fonu kendi grubunda en sakin ceyrek")
    ok(S._vol_puani(1.8, "TEFAS", "Para Piyasasi Fonu") == 0, "para piyasasinin en oynagi kendi grubunda 0 puan")
    ok(S._vol_puani(9.0, "TEFAS", "Kucuk Tur") == S._vol_puani(9.0, "TEFAS", "Olmayan Tur"), "kucuk tur -> TEFAS geneli")
    ok(S._vol_puani(25.0, "MADEN") == 10, "esigi olmayan kategori -> eski sabit bantlar (25 -> 10)")
    ok(S._vol_puani(25.0) == 10 and S._vol_puani(19.9) == 15 and S._vol_puani(55) == 0, "kategorisiz: eski bantlar")
    # elma-armut: ayni Vol=26 hisse fonunda orta (10), BIST'te en sakin (15)
    ok(S._vol_puani(26, "TEFAS", "Hisse Senedi Fonu") == 10 and S._vol_puani(26, "BIST") == 15, "grup ici sira")
    # optima_score ve ayrintisi tutarli
    a = S.optima_score(50, 6, 40, kategori="BIST")
    b = S.optima_score_breakdown(50, 6, 40, kategori="BIST")
    ok(abs(a - round(sum(b.values()), 1)) <= 0.2, f"skor {a} / bilesenler {b}")
    ok(a == round((25 + 18 + 15) * 100 / 75, 1), f"BIST Vol 40 artik tam puan: {a}")
    ok(S.optima_score(50, 6, 40) == round((25 + 18 + 5) * 100 / 75, 1), "kategorisiz cagri eski davranis (35-55 -> 5)")
    ok(S._teknik_alt_skor(50, 6, 40, "BIST") == 58, "teknik alt skor")
finally:
    S.vol_esiklerini_ayarla(None)

# CSV'den otomatik okuma + dosya degisince yenileme
with tempfile.TemporaryDirectory() as d:
    yol = os.path.join(d, "u.csv")
    evren().to_csv(yol, index=False)
    os.environ["OPTIMA_EVREN_CSV"] = yol
    try:
        ok(S.vol_esigi("BIST") == (57.5, 75.0, 92.5), "CSV'den okundu")
        df2 = evren()
        df2.loc[df2["Kategori"] == "BIST", "Vol"] = df2.loc[df2["Kategori"] == "BIST", "Vol"] * 2
        time.sleep(0.01)
        df2.to_csv(yol, index=False)
        os.utime(yol, None)
        ok(S.vol_esigi("BIST") == (115.0, 150.0, 185.0), f"dosya degisince yenilendi: {S.vol_esigi('BIST')}")
    finally:
        os.environ.pop("OPTIMA_EVREN_CSV", None)

print(f"TAMAM: {_n['ok']} kontrol gecti.")
