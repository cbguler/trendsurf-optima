# -*- coding: utf-8 -*-
"""v2.0.7.442: fon para akisi (pay sayisi degisimi) - durum, puan, ozet, TEFAS skoru. Ag KULLANILMAZ."""
import sys
import pandas as pd

import scoring as S
import portfoy_optimizasyon as P

_n = {"ok": 0}


def ok(kosul, mesaj):
    if not kosul:
        print("HATA:", mesaj)
        sys.exit(1)
    _n["ok"] += 1


# 1) Durum ve puan (bant +-%2, giris +5 / cikis -5)
ok(S.fon_akis_durumu(2.01) == "GIRIS" and S.fon_akis_durumu(2.0) == "NOTR", "ust sinir dahil degil")
ok(S.fon_akis_durumu(-2.01) == "CIKIS" and S.fon_akis_durumu(-2.0) == "NOTR", "alt sinir")
ok(S.fon_akis_durumu(None) is None and S.fon_akis_durumu(float("nan")) is None, "bilinmeyen")
ok(S.fon_akis_puani("GIRIS") == 5 and S.fon_akis_puani("CIKIS") == -5, "puanlar")
ok(S.fon_akis_puani("NOTR") == 0 and S.fon_akis_puani(None) == 0 and S.fon_akis_puani(float("nan")) == 0, "notr/bos")

# 2) Ozet: 21 gunluk seri, pay %10 artis -> GIRIS; net akis = sum(dPay * fiyat)
tar = pd.bdate_range("2026-10-01", periods=25)
pay = [1000.0] * 4 + [1000.0 + 5 * i for i in range(21)]          # son 20 gunde +100 pay (1000 -> 1100)
fiyat = [2.0] * 25
yat = [50] * 4 + [50 + i for i in range(21)]
oz = S.fon_akis_ozeti(tar, pay, fiyat, yat)
ok(oz["Pay_Degisim_20G"] == 10.0 and oz["Fon_Akis"] == "GIRIS", f"ozet: {oz}")
ok(oz["Net_Akis_20G"] == 200.0, f"net akis TL: {oz}")
ok(oz["Yatirimci_Degisim_20G"] == 20, f"yatirimci: {oz}")
ok(S.fon_akis_ozeti(tar[:15], pay[:15], fiyat[:15]) == {}, "21 gunden az -> bos")
ok(S.fon_akis_ozeti(tar, [0.0] * 25, fiyat) == {}, "pay sifir -> bos")
ok(S.fon_akis_ozeti(list(reversed(tar)), list(reversed(pay)), fiyat)["Fon_Akis"] == "GIRIS", "sira karisik da olsa tarihe gore")
cik = S.fon_akis_ozeti(tar, [1000.0] * 4 + [1000.0 - 5 * i for i in range(21)], fiyat)
ok(cik["Fon_Akis"] == "CIKIS" and cik["Net_Akis_20G"] == -200.0, f"cikis: {cik}")

# 3) optima_score: akis normalize skora eklenir, 0-100 sinirli; kategori disi akis yok sayilmaz (verilirse eklenir)
taban = S.optima_score(50, 6, 10)
ok(S.optima_score(50, 6, 10, akis="GIRIS") == round(taban + 5, 1), "giris +5")
ok(S.optima_score(50, 6, 10, akis="CIKIS") == round(taban - 5, 1), "cikis -5")
ok(S.optima_score(50, 35, 10, akis="GIRIS") == 100.0, "ust sinir 100")
ok(S.optima_score(0, -50, 99, akis="CIKIS") == 0.0, "alt sinir 0")
ok(S.akis_degeri({"Kategori": "BIST", "Fon_Akis": "GIRIS"}) is None, "hisse satirinda akis yok")
ok(S.akis_degeri({"Kategori": "TEFAS", "Fon_Akis": "CIKIS"}) == "CIKIS", "fon satiri")

# 4) tefas_skorlari: yalniz fiyatli TEFAS satirlari; akis dahil
df = pd.DataFrame([
    {"Ticker": "A", "Kategori": "TEFAS", "Tur": "X", "Son_Fiyat": 1.0, "RSI": 50, "Ret1M": 6, "Vol": 10, "Fon_Akis": "GIRIS"},
    {"Ticker": "B", "Kategori": "TEFAS", "Tur": "X", "Son_Fiyat": 1.0, "RSI": 50, "Ret1M": 6, "Vol": 10, "Fon_Akis": "CIKIS"},
    {"Ticker": "C", "Kategori": "TEFAS", "Tur": "X", "Son_Fiyat": 0.0, "RSI": 50, "Ret1M": 6, "Vol": 10, "Fon_Akis": None},
    {"Ticker": "D", "Kategori": "BIST", "Son_Fiyat": 5.0, "RSI": 50, "Ret1M": 6, "Vol": 40},
])
S.vol_esiklerini_ayarla({})
try:
    ts = S.tefas_skorlari(df)
    ok(set(ts) == {0, 1}, f"yalniz fiyatli fonlar: {ts}")
    ok(ts[0] - ts[1] == 10.0, f"giris ile cikis farki 10 puan: {ts}")
    # optimizer yedek hesabi (Optima_Skor bos) da akisi kullanir
    r = df.iloc[1].copy()
    ok(P._skor_hesapla(r) == ts[1], "optimizer yedek hesabi ayni skor")
finally:
    S.vol_esiklerini_ayarla(None)

print(f"TAMAM: {_n['ok']} kontrol gecti.")
