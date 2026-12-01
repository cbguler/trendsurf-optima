"""v2.0.7.444 - Tek SAT sinyali: fiyat < 0,98 x 20 gunluk ortalama -> SAT; KADEMELI SAT / NET SAT yok."""
import pandas as pd
import scoring as S
import uyari_katmani as U
import portfoy_optimizasyon as P

SONUC = []


def ok(kosul, ad):
    SONUC.append(bool(kosul))
    print(("TAMAM " if kosul else "HATA  ") + ad)


# --- sat_mi ---
ok(S.sat_mi(0.9799) is True, "oran 0,9799 -> SAT")
ok(S.sat_mi(0.98) is False, "oran tam 0,98 -> SAT degil (esik dahil degil)")
ok(S.sat_mi(1.05) is False, "oran 1,05 -> SAT degil")
ok(S.sat_mi(None) is False and S.sat_mi(float("nan")) is False and S.sat_mi("abc") is False, "bilinmeyen oran -> SAT verilmez")
ok(S.sat_mi(0) is False and S.sat_mi(-1) is False, "sifir/negatif oran gecersiz")

# --- get_signal ---
ok(S.get_signal(90, 50, "YUKSELIS", 0.97) == ("SAT", "sig-n"), "yuksek skor olsa da SAT once gelir")
ok(S.get_signal(90, 50, "YUKSELIS", 1.01) == ("GÜÇLÜ AL", "sig-g"), "oran normal: GUCLU AL aynen")
ok(S.get_signal(65, 50, "DUSUS", None) == ("KADEMELİ AL", "sig-k"), "oran yok: KADEMELI AL aynen")
ok(S.get_signal(45, 75, "DUSUS", 1.0)[0] == "TUT İZLE", "eski KADEMELI SAT durumu -> TUT IZLE")
ok(S.get_signal(10, 50, "DUSUS", 1.0)[0] == "TUT İZLE", "eski NET SAT durumu (oran normal) -> TUT IZLE")
ok(S.get_signal(10, 50, "DUSUS", 0.90)[0] == "SAT", "dusuk skor + oran < 0,98 -> SAT")
etiketler = {S.get_signal(s, r, t, o)[0] for s in (0, 30, 45, 65, 85) for r in (20, 50, 80)
             for t in ("YUKSELIS", "DUSUS") for o in (None, 0.9, 1.0)}
ok(etiketler <= {"GÜÇLÜ AL", "KADEMELİ AL", "TUT İZLE", "SAT"}, f"yalniz dort etiket uretilir: {sorted(etiketler)}")

# --- trend_gostergeleri: MA20_Oran ---
idx = pd.date_range("2026-09-01", periods=30, freq="B")
s = pd.Series([100.0] * 29 + [95.0], index=idx)
g = S.trend_gostergeleri(s)
ok(abs(g["MA20_Oran"] - round(95.0 / ((100.0 * 19 + 95.0) / 20), 4)) < 1e-9, f"MA20_Oran hesabi: {g['MA20_Oran']}")
ok(S.trend_gostergeleri(pd.Series([1.0] * 19, index=idx[:19]))["MA20_Oran"] is None, "20 gunden az veri -> None")

# --- satir_ma20_orani / get_signal_row ---
ok(U.satir_ma20_orani(pd.Series({"MA20_Oran": 0.95}), 1.10) == 0.95, "satirdaki oran onceliklidir (tablo = detay)")
ok(U.satir_ma20_orani(pd.Series({"MA20_Oran": None}), 0.96) == 0.96, "satirda yoksa yedek (enrich) kullanilir")
ok(U.satir_ma20_orani(None, None) is None, "ikisi de yok -> None")
ok(U.get_signal_row(pd.Series({"MA20_Oran": 0.95}), 90, 50, "YUKSELIS")[0] == "SAT", "get_signal_row satirdan SAT")
ok(U.get_signal_row(pd.Series({"Piyasa_Tedbiri": "İŞLEME KAPALI", "MA20_Oran": 0.9}), 90, 50, "YUKSELIS")[0] == "İŞLEME KAPALI",
   "tedbir etiketi SAT'tan once gelir")

# --- optimize_portfolio: SAT olan aday havuza alinmaz ---
satirlar = []
for i in range(8):
    satirlar.append({"Ticker": f"H{i}", "Ad": f"H{i}", "Kategori": "BIST", "Son_Fiyat": 10.0, "RSI": 50.0,
                     "Ret1M": 10.0, "Vol": 20.0, "Optima_Skor": 90.0, "SMA60_Alti": False, "Ret3M": 20.0,
                     "MA20_Oran": 0.95 if i < 3 else 1.02})
df = pd.DataFrame(satirlar)
so = P.optimize_portfolio(df, 30000, {"BIST": 1.0}, 10)
secilen = {x["ticker"] for x in so["secilenler"]}
ok(not ({"H0", "H1", "H2"} & secilen), f"SAT olan uc hisse secilmedi: {sorted(secilen)}")
ok(so.get("sat_elenen", {}).get("BIST") == 3, f"sat_elenen sayisi 3: {so.get('sat_elenen')}")
ok("SAT sinyali" in P.trend_notu(so), "not metninde SAT sinyali satiri var")
so2 = P.optimize_portfolio(df.drop(columns=["MA20_Oran"]), 30000, {"BIST": 1.0}, 10)
ok(not so2.get("sat_elenen"), "MA20_Oran kolonu yoksa (eski CSV) kural uygulanmaz")

print(f"\n{sum(SONUC)}/{len(SONUC)} TAMAM")
assert all(SONUC)
