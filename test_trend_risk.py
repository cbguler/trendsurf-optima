"""v2.0.7.445 - Trend-Risk stratejisi (varsayilan) ve "kuresel"de risk agirligina gore yer sayisi."""
import pandas as pd
import portfoy_optimizasyon as P

SONUC = []
ORTA = {"TEFAS": .30, "DOVIZ": .10, "MADEN": .15, "BIST": .35, "KRIPTO": .10}


def ok(kosul, ad):
    SONUC.append(bool(kosul))
    print(("TAMAM " if kosul else "HATA  ") + ad)


def satir(t, kat, ret3m, vol, sma_alti=False, fiyat=10.0, tur=None, skor=50.0, **ek):
    r = {"Ticker": t, "Ad": t, "Kategori": kat, "Son_Fiyat": fiyat, "RSI": 50.0, "Ret1M": 2.0, "Vol": vol,
         "Optima_Skor": skor, "SMA60_Alti": sma_alti, "Ret3M": ret3m, "MA20_Oran": 1.01, "Tur": tur,
         "Getiri_Tarihi": pd.Timestamp.now().strftime("%Y-%m-%d")}
    r.update(ek)
    return r


# --- yer sayilari (en buyuk artik) ---
y = P.yer_sayilari(ORTA, 10)
ok(y == {"TEFAS": 3, "DOVIZ": 1, "MADEN": 1, "BIST": 4, "KRIPTO": 1}, f"Orta 10 varlik: {y}")
yk = P.yer_sayilari({"TEFAS": .15, "DOVIZ": .08, "MADEN": .12, "BIST": .45, "KRIPTO": .20}, 5)
ok(sum(yk.values()) == 5 and yk["BIST"] == 2 and yk["KRIPTO"] == 1, f"Yuksek 5 varlik: {yk}")
ok(sum(P.yer_sayilari(ORTA, 7).values()) == 7, "toplam her zaman max_assets")
ok(P.yer_sayilari({"BIST": 0, "TEFAS": 1.0}, 4) == {"TEFAS": 4}, "agirligi 0 olan kategori yer almaz")

def b_yedek(s):
    return [r["ticker"] for r in s["secilenler"] if r.get("yedek_ppf")]


# --- evren ---
rows = [
    satir("B1", "BIST", 30.0, 30.0), satir("B2", "BIST", 20.0, 10.0), satir("B3", "BIST", 12.0, 40.0),
    satir("B4", "BIST", 8.0, 20.0), satir("B5", "BIST", 50.0, 25.0),
    satir("BDUS", "BIST", 40.0, 10.0, sma_alti=True),          # 60 gunluk ortalamanin altinda -> aday degil
    satir("BNEG", "BIST", -5.0, 10.0),                         # 3 aylik getiri negatif -> aday degil
    satir("BBOS", "BIST", None, 10.0, sma_alti=None),          # gosterge bilinmiyor -> aday degil
    satir("BSAT", "BIST", 60.0, 10.0, MA20_Oran=0.95),         # SAT -> aday degil
    satir("BTED", "BIST", 60.0, 10.0, Piyasa_Tedbiri="İŞLEME KAPALI"),   # tedbirli -> aday degil
    satir("BSIN", "BIST", 60.0, 10.0, Veri_Sinirli=True),      # sinirli veri -> aday degil
    satir("T1", "TEFAS", 10.0, 5.0, tur="Hisse Senedi Şemsiye Fonu"),
    satir("T2", "TEFAS", 9.0, 2.0, tur="Serbest Şemsiye Fonu"),
    satir("T3", "TEFAS", 4.0, 8.0, tur="Hisse Senedi Şemsiye Fonu"),
    satir("T4", "TEFAS", 3.0, 1.0, tur="Değişken Şemsiye Fonu"),
    satir("PP1", "TEFAS", 3.0, 2.0, tur="Para Piyasası Şemsiye Fonu"),     # oran 1,5: TEFAS'in ilk 3'une giremez
    satir("PP2", "TEFAS", 2.8, 2.0, tur="Para Piyasası Şemsiye Fonu"),
    satir("USDTRY", "DOVIZ", 5.0, 6.0, fiyat=42.0),
    satir("EURTRY", "DOVIZ", 3.0, 8.0, fiyat=49.0),
    satir("USDT", "KRIPTO", 6.0, 2.0, fiyat=42.0),              # stabil coin -> aday degil
    satir("PAXG", "KRIPTO", 20.0, 15.0, fiyat=100.0),           # altin tokeni -> aday degil
    satir("SOL", "KRIPTO", 15.0, 60.0, fiyat=100.0),
    satir("ALTIN_TRY", "MADEN", None, 29.0, sma_alti=None, fiyat=5900.0),   # arsiv kisa: gosterge yok
]
df = pd.DataFrame(rows)
s = P.optimize_portfolio(df, 30000, ORTA, 10)
ok(s["strateji"] == "trend_risk", "stratejisiz cagri Trend-Risk kullanir (varsayilan)")
sec = [(r["cat"], r["ticker"]) for r in s["secilenler"]]
tk = {t for _, t in sec}
bist = [t for c, t in sec if c == "BIST"]
ok(set(bist) == {"B1", "B2", "B4", "B5"}, f"BIST'te risk basina getirisi en yuksek 4 hisse (B3 0,30 en dusuk): {sorted(bist)}")
ok(not ({"BDUS", "BNEG", "BBOS", "BSAT", "BTED", "BSIN"} & tk), "uygun olmayanlar (SMA60 alti, eksi getiri, bilinmeyen, SAT, tedbir, sinirli) secilmedi")
tefas = [t for c, t in sec if c == "TEFAS"]
ok(tefas[:3] == ["T2", "T4", "T1"] or set(tefas[:3]) == {"T2", "T4", "T1"}, f"TEFAS kendi 3 yeri (getiri/volatilite sirasi): {tefas}")
ok("PP1" in tefas and b_yedek(s) == ["PP1"], f"maden yerine en iyi para piyasasi fonu PP1: {b_yedek(s)}")
ok(not ({"USDT", "PAXG"} & tk) and "SOL" in tk, "kriptoda stabil coin ve altin tokeni haric, SOL secildi")
ok("USDTRY" in tk and "EURTRY" not in tk, "doviz 1 yer: oran en iyi USDTRY")
ok(s["havuz_sayilari"].get("MADEN") == 0 and "MADEN" in s["elenen"], "gostergesi olmayan maden: aday yok")
ok(s.get("para_piyasasi_yedek") == 1, f"dolmayan maden yeri para piyasasi fonuna: {s.get('para_piyasasi_yedek')}")
ok(len(s["secilenler"]) == 10, f"toplam 10 varlik: {len(s['secilenler'])}")
toplam = sum(r["gercek"] for r in s["secilenler"])
ok(toplam <= 30000 + 0.01 and s["kalan_butce"] >= 0, f"butce asilmadi: {toplam:.2f}")
ok(all(r["gercek"] >= 2900 for r in s["secilenler"]), "her varliga yaklasik esit pay (30.000 / 10)")
b = {r["ticker"]: r for r in s["secilenler"]}
ok(b["B2"]["tr_puan"] == 100.0 and b["B1"]["tr_puan"] is not None, f"Trend-Risk puani kategori icinde (B2 en iyi): {b['B2']['tr_puan']}")
ok(any(r["yedek_ppf"] and r["tr_puan"] is None for r in s["secilenler"]), "para piyasasi yedegi puansiz isaretlenir")
ok(s["secilenler"][-1]["yedek_ppf"], "yedek en sonda siralanir")
ok("Trend-Risk" in P.elenen_notu(s) and "para piyasası" in P.elenen_notu(s), P.elenen_notu(s))
ok("60 günlük" in P.havuz_kosulu(s), "havuz kosulu metni stratejiye gore")
ok(P.yer_ozeti(s).startswith("BIST 4 · TEFAS 3"), P.yer_ozeti(s))

# pahali aday: payina dusen tutardan pahaliysa siradaki aday
d2 = pd.DataFrame([satir("PAHALI", "BIST", 50.0, 10.0, fiyat=5000.0), satir("UCUZ", "BIST", 10.0, 10.0)])
s2 = P.optimize_portfolio(d2, 10000, {"BIST": 1.0}, 4)
ok({r["ticker"] for r in s2["secilenler"]} == {"UCUZ"}, f"2.500 TL paya sigmayan hisse atlandi: {[r['ticker'] for r in s2['secilenler']]}")

# izleme listesi modu: lot yok
s3 = P.optimize_portfolio(df, 0, ORTA, 10, watchlist_mode=True)
ok(s3["secilenler"] and all(r["lot"] == 0 for r in s3["secilenler"]), "izleme listesi modunda lot yok")

# --- "kuresel": yer sayisi risk agirligini izler ---
kr = []
for i in range(8):
    kr.append(satir(f"F{i}", "TEFAS", 5.0, 5.0, skor=95.0 - i, tur="Değişken Şemsiye Fonu"))
for i in range(5):
    kr.append(satir(f"H{i}", "BIST", 5.0, 20.0, skor=70.0 - i))
dk = pd.DataFrame(kr)
sk = P.optimize_portfolio(dk, 30000, {"TEFAS": .5, "BIST": .5}, 6, strateji="kuresel")
kats = [r["cat"] for r in sk["secilenler"]]
ok(kats.count("BIST") == 3 and kats.count("TEFAS") == 3, f"kuresel: skoru dusuk olsa da BIST payi kadar yer alir: {kats}")
sk2 = P.optimize_portfolio(dk[dk.Kategori == "TEFAS"].append(dk.iloc[[8]]) if hasattr(dk, "append") else
                           pd.concat([dk[dk.Kategori == "TEFAS"], dk.iloc[[8]]]), 30000, {"TEFAS": .5, "BIST": .5}, 6,
                           strateji="kuresel")
k2 = [r["cat"] for r in sk2["secilenler"]]
ok(k2.count("BIST") == 1 and k2.count("TEFAS") == 5, f"kuresel: adayi az olan kategorinin bos yeri en yuksek skorlulara: {k2}")

print(f"\n{sum(SONUC)}/{len(SONUC)} TAMAM")
assert all(SONUC)
