"""v2.0.7.457 - Getiri kiyaslamasi bazi: ilk alis gunune kadarki SON kapanis (tatil/hafta sonu ve kisa periyot)."""
import ast
import pandas as pd

SONUC = []


def ok(kosul, ad):
    SONUC.append(bool(kosul))
    print(("TAMAM " if kosul else "HATA  ") + ad)


def _fonksiyonlar():
    src = open("app.py", encoding="utf-8").read()
    ns = {"pd": pd}
    secilen = [n for n in ast.parse(src).body
               if (isinstance(n, ast.FunctionDef) and n.name in ("_kiyas_periyodu", "_kiyas_seri_hizala"))
               or (isinstance(n, ast.Assign) and getattr(n.targets[0], "id", "") == "KIYAS_BAZ_TAMPON_GUN")]
    exec(compile(ast.Module(secilen, []), "app.py", "exec"), ns)
    return ns


ns = _fonksiyonlar()
per, hizala = ns["_kiyas_periyodu"], ns["_kiyas_seri_hizala"]

# Gercek BIST 100 kapanislari (Yahoo XU100.IS / borsapy, 3 Aralik 2026 kontrol): 29 Ekim tatil
xu = pd.Series({"2026-10-27": 11200.0, "2026-10-28": 11165.44, "2026-10-30": 10759.6, "2026-11-13": 11842.8,
                "2026-12-03": 10888.2})
xu.index = pd.to_datetime(xu.index)
gun = pd.date_range("2026-10-29", "2026-12-03", freq="D")
s = hizala(xu, gun)
getiri = (s / s.iloc[0] - 1) * 100
ok(s.iloc[0] == 11165.44, f"29 Ekim (tatil) bazi 28 Ekim kapanisi: {s.iloc[0]}")
ok(abs(getiri.iloc[-1] - (10888.2 / 11165.44 - 1) * 100) < 1e-9 and round(getiri.iloc[-1], 2) == -2.48,
   f"3 Aralik BIST 100: %{getiri.iloc[-1]:.2f} (eski hatali +%1,20)")
eski = (10888.2 / 10759.6 - 1) * 100
ok(round(eski, 2) == 1.2, "eski hatali bazin (30 Ekim) urettigi +%1,20 dogrulandi (karsilastirma)")
ok(s.loc["2026-11-01"] == 10759.6, "hafta sonu gunleri onceki kapanisla doldurulur (ileriye dogru)")

# Seri baslangictan sonra basliyorsa (yeni varlik) son care bfill
yeni = pd.Series({"2026-11-05": 5.0, "2026-11-06": 6.0}); yeni.index = pd.to_datetime(yeni.index)
ok(hizala(yeni, gun).iloc[0] == 5.0, "daha once verisi olmayan varlik: ilk kapanis (son care)")

# tz'li ve saatli indeks (canlidoviz/BtcTurk) normalize edilir
tz = pd.Series([1.0, 2.0], index=pd.DatetimeIndex(["2026-10-28 21:00", "2026-10-30 21:00"], tz="UTC"))
ok(hizala(tz, gun).iloc[0] == 1.0, "tz'li saatli indeks: 28 Ekim kapanisi baz")

# Periyot tamponu: 35 gunluk portfoy artik 3 aylik veri ister (eski '1mo' baslangici kapsamiyordu)
ok(per(35) == "3mo" and per(15) == "1mo" and per(80) == "3mo" and per(86) == "6mo" and per(2000) == "5y",
   f"periyot tamponlu: 35->{per(35)}, 15->{per(15)}, 86->{per(86)}")

print(f"\n{sum(SONUC)}/{len(SONUC)} TAMAM")
assert all(SONUC)
