"""v2.0.7.454 - Maden gosterge serisi: canlidoviz (uzunsa) ya da kendi arsiv; birlestirme yok. Ag yok (sahte fn)."""
import pandas as pd
import maden_arsiv as M
from scoring import trend_gostergeleri

SONUC = []


def ok(kosul, ad):
    SONUC.append(bool(kosul))
    print(("TAMAM " if kosul else "HATA  ") + ad)


gun = pd.bdate_range("2025-12-01", periods=260)
cd_uzun = pd.Series([100.0 + i * 0.1 for i in range(260)], index=gun)
ar = M.bos_arsiv()
for i, d in enumerate(pd.bdate_range("2026-10-12", periods=40)):
    ar["seriler"]["ALTIN_TRY"][d.strftime("%Y-%m-%d")] = 200.0 + i

s, k = M.gosterge_serisi("ALTIN_TRY", ar, canlidoviz_fn=lambda t: cd_uzun)
ok(k == "canlidoviz" and len(s) == 260 and float(s.iloc[-1]) == float(cd_uzun.iloc[-1]), "canlidoviz daha uzun: o kullanilir")
ok(float(s.max()) < 200, "iki kaynak birlestirilmedi (arsiv degerleri seride yok)")
s, k = M.gosterge_serisi("ALTIN_TRY", ar, canlidoviz_fn=lambda t: None)
ok(k == "arsiv" and len(s) == 40, "canlidoviz yok: arsiv")
s, k = M.gosterge_serisi("ALTIN_TRY", ar, canlidoviz_fn=lambda t: cd_uzun.tail(10))
ok(k == "arsiv", "canlidoviz arsivden kisa: arsiv")
ok(M.gosterge_serisi("GUMUS_TRY", M.bos_arsiv(), canlidoviz_fn=lambda t: None) == (None, None), "ikisi de yok: (None, None)")
ok(M.canlidoviz_serisi("AYAR14_ALTIN") is None, "canlidoviz kodu olmayan tur (14 ayar): None, ag cagrisi yok")
ok(set(M.CANLIDOVIZ_KODLARI) == set(M.ARSIV_KEYLERI), "canlidoviz kapsami arsiv kapsamiyla ayni 8 varlik")

g = trend_gostergeleri(cd_uzun)
ok(g["Ret3M"] is not None and g["SMA60_Alti"] is False and g["MA20_Oran"] is not None,
   f"1 yillik seriden 3A getiri / 60 gunluk ortalama / MA20 hesaplanir: {g}")
g2 = trend_gostergeleri(M.seri(ar, "ALTIN_TRY"))
ok(g2["Ret3M"] is None and g2["SMA60_Alti"] is None, "40 noktalik arsivden 3A/SMA60 uydurulmaz (None)")

print(f"\n{sum(SONUC)}/{len(SONUC)} TAMAM")
assert all(SONUC)
