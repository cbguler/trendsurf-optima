"""v2.0.7.476: yen kotasyon birimi (kur_birimi). Ag/veritabani yok. Calistir: python3 test_kur_birimi.py"""
import pandas as pd
import kur_birimi as K
S = []
def ok(k, ad): S.append(bool(k)); print(("TAMAM  " if k else "HATA   ") + ad)
ok(abs(K.fiyat("JPYTRY", 31.9) - 0.319) < 1e-9 and K.fiyat("JPYTRY", 0.319) == 0.319 and K.fiyat("JPY", 28.0) == 0.28, "yen: 100 ve 1 birimlik kotasyon ayni sonuca gider")
ok(K.fiyat("USDTRY", 51.47) == 51.47 and K.fiyat("KWDTRY", 166.9) == 166.9 and K.fiyat("JPYTRY", None) is None and K.fiyat("IQDTRY", 0.034) == 0.034, "diger kurlar ve bos deger degismez")
ix = pd.date_range("2026-04-21", periods=4)
c = pd.Series([28.1, 28.2, 0.27, 28.3], index=ix)
n = K.seri("JPYTRY", c)
ok(n.pct_change().abs().max() < 0.06 and K.seri("USDTRY", c) is c and K.seri("JPY", None) is None, "seri: sahte 100 kat sicrama kalmaz")
d = pd.DataFrame({"Open": [28.0, 0.281], "High": [28.4, 0.285], "Low": [27.9, 0.279], "Close": [28.2, 0.282], "Volume": [500, 500]}, index=ix[:2])
o = K.ohlc("JPYTRY", d)
ok((o["High"] >= o["Close"]).all() and abs(o["Open"].iloc[0] - 0.28) < 1e-9 and abs(o["Low"].iloc[1] - 0.279) < 1e-9 and list(o["Volume"]) == [500, 500] and d["Close"].iloc[0] == 28.2, "OHLC: gunun dort fiyati birlikte, hacim ve girdi degismez")
ok(K.ohlc("EURTRY", d) is d and K.ohlc("JPYTRY", pd.DataFrame()).empty, "OHLC: diger kur ve bos tablo")
kod = {p: open(p, encoding="utf-8").read() for p in ("live_data.py", "worker.py", "firsat_radari.py")}
ok("_PER_N_UNITS" not in kod["live_data.py"] and all("kur_birimi" in v for v in kod.values()), "canli fiyat, gece isi ve radar ayni kurali kullanir")
print(f"{sum(S)}/{len(S)} TAMAM"); raise SystemExit(0 if all(S) else 1)
