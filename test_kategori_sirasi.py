"""v2.0.7.451 - Kategori sayfasi Trend-Risk puani Ana Sayfa ile ayni (trend_risk_puanlari), siralama kurali."""
import pandas as pd
import portfoy_optimizasyon as P
import uyari_katmani as U

SONUC = []


def ok(kosul, ad):
    SONUC.append(bool(kosul))
    print(("TAMAM " if kosul else "HATA  ") + ad)


satir = []
for i in range(12):
    satir.append({"Ticker": f"H{i:02d}", "Ad": f"H{i}", "Kategori": "BIST", "Son_Fiyat": 10.0 + i, "RSI": 50.0,
                  "Ret1M": 5.0, "Vol": 20.0 + i, "Optima_Skor": 90.0 - i, "SMA60_Alti": i >= 9,
                  "Ret3M": 30.0 - 2 * i, "MA20_Oran": 0.95 if i == 2 else 1.02})
satir.append({"Ticker": "TDB", "Ad": "TDB", "Kategori": "BIST", "Son_Fiyat": 10.0, "RSI": 50, "Ret1M": 5, "Vol": 10,
              "Optima_Skor": 99, "SMA60_Alti": False, "Ret3M": 50, "MA20_Oran": 1.0, "Piyasa_Tedbiri": "KAP DİKKAT"})
df = pd.DataFrame(satir)
df["Piyasa_Tedbiri"] = df["Piyasa_Tedbiri"].fillna("")

puan = P.trend_risk_puanlari(df, "BIST")
ok(set(puan) == {f"H{i:02d}" for i in range(9) if i != 2}, f"yalniz aday havuzundakilerin puani var: {sorted(puan)}")
ok("H02" not in puan and "TDB" not in puan and "H10" not in puan, "SAT, tedbirli ve 60 gun alti puansiz")
ok(max(puan.values()) == 100.0 and puan["H00"] == 100.0, "kategorinin en iyisi 100")

so = P.optimize_portfolio(df, 40000, {"BIST": 1.0}, 4, strateji="trend_risk")
ana = {r["ticker"]: r["tr_puan"] for r in so["secilenler"]}
ok(ana and all(puan[t] == v for t, v in ana.items()), f"Ana Sayfa puanlari kategori sayfasiyla birebir: {ana}")
sira_ana = [r["ticker"] for r in so["secilenler"]]
sira_kat = sorted(puan, key=lambda t: (-puan[t], t))[:4]
ok(sira_ana == sira_kat, f"Ana Sayfa secim sirasi = kategori sayfasinin ilk 4 satiri: {sira_ana} / {sira_kat}")
ok(P.trend_risk_puanlari(df, "TEFAS") == {} and P.trend_risk_puanlari(pd.DataFrame(), "BIST") == {},
   "aday yoksa / bos evren: bos sozluk")
ok(P.trend_risk_puanlari(df.drop(columns=["Ret3M"]), "BIST") == {}, "Ret3M kolonu yoksa (eski CSV) puan yok")

# yas kesintisi metni artik sinyalin skordan geldigini soylemez
m = U.yas_kesinti_aciklama({"Yas_Kademe": 1})
ok(m and "Sinyal etiketi" not in m and "%20" in m, f"yas kesintisi metni: {m[-60:]}")

print(f"\n{sum(SONUC)}/{len(SONUC)} TAMAM")
assert all(SONUC)
