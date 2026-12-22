# -*- coding: utf-8 -*-
"""v2.0.7.472: "Grafigi Yorumla" paneli (grafik_panel.py). Calistir: python3 test_grafik_panel.py. Ag/veritabani yok."""
import datetime as dt

import numpy as np
import pandas as pd

import grafik_cizim as C
import grafik_panel as P
import grafik_yorum as Y

_n = {"ok": 0}


def ok(k, m):
    assert k, "BASARISIZ: " + m
    _n["ok"] += 1


def seri(n=400, tohum=1, son="2026-12-18", tz=None, saat=0, taban=100.0, gunler=None):
    r = np.random.default_rng(tohum)
    ix = (gunler if gunler is not None else pd.bdate_range(end=son, periods=n)) + pd.Timedelta(hours=saat)
    n = len(ix)
    c = taban * np.exp(np.cumsum(r.normal(0, .02, n)))
    o = c * (1 + r.normal(0, .006, n))
    return pd.DataFrame({"Open": o, "High": np.maximum(o, c) * 1.007, "Low": np.minimum(o, c) * .993, "Close": c, "Volume": r.integers(1000, 9000, n).astype(float)},
                        index=ix.tz_localize(tz) if tz else ix)


# --- veri hazirlama
h = seri(tz="Europe/Istanbul", saat=9)
t, g = P.veri_hazirla(h, "BIST")
ok(g and t.index.tz is None and t.index[-1].hour == 9 and len(t) == len(h) and {"Open", "Volume"} <= set(t.columns), "BIST: saat dilimi atilir, yerel saat korunur, mumlar gercek")
f = pd.DataFrame({"Close": h["Close"].values}, index=h.index.tz_localize(None))
f["Open"] = f["Close"].shift(1).fillna(f["Close"]); f["High"] = f[["Open", "Close"]].max(axis=1); f["Low"] = f[["Open", "Close"]].min(axis=1)
t, g = P.veri_hazirla(f[["Open", "High", "Low", "Close"]], "TEFAS")
ok(not g and "Open" not in t.columns and (t["High"] == t["Close"]).all() and (t["Low"] == t["Close"]).all(), "TEFAS: onceki kapanistan turetilmis mum taninir, yalniz kapanis kullanilir")
s = P.hesap(f, "TEFAS", None, 180)[3]
ok(s["mum"] is None and s["pivot"] is None and s["ichimoku"] is None and s["hacim"] is None and s["fibonacci"] and s["ma200"], "TEFAS: mum, pivot, Ichimoku, hacim profili uretilmez; Fibonacci ve 200 gunluk ortalama var")
m = P.metin(f, "MTG", "TEFAS", None, 180)
ok("günde tek fiyat yayımlanıyor" in m and "Mum formasyonu |" not in m and "TL" in m, "TEFAS metni nedeni yazar")
gunler = pd.date_range(end="2026-12-18", periods=500)
d = seri(gunler=gunler, taban=40.0)
hs = d.index.dayofweek >= 5
for k in ("Open", "High", "Low"):
    d.loc[hs, k] = d.loc[hs, "Close"]
t, g = P.veri_hazirla(d, "DOVIZ")
ok(g and (t.index.dayofweek < 5).all() and P.hesap(d, "DOVIZ", None, 180)[3]["mum"] is not None, "doviz: hafta sonu sabit satirlari atilir, mum formasyonu hesaplanabilir")
ok((P.veri_hazirla(seri(gunler=gunler), "KRIPTO")[0].index.dayofweek >= 5).any(), "kripto: hafta sonu mumlari kalir")
ok(P.veri_hazirla(None)[0].empty and P.veri_hazirla(pd.DataFrame())[0].empty and "yeterli geçmiş veri" in P.metin(seri(12), "X", "BIST", None, 90), "bos / kisa veri")

# --- metin ve bicim
m = P.metin(h, "THYAO", "BIST", None, 180)
ok(all(x in m for x in ("THYAO 180 Günlük Grafik Analizi", "Kritik Seviyeler ve Fiyat Hedefleri", "Grafik Yöntemleriyle Değerlendirme", "| Fibonacci |", "Kesişim (konfluans)", "28 varlık")) and "{" not in m and "EUR" not in m, "BIST metni: ozet + yontem tablosu + kesisim + not")
ok(m == P.metin(h, "THYAO", "BIST", None, 180), "ayni grafik ayni metni verir")
z = {"baslangic": "2026-03-02", "bitis": "2026-06-30", "gun": 120}
_t, dl, gun, _s, _g = P.hesap(h, "BIST", z, 90)
ok(str(dl.index[0].date()) == "2026-03-02" and str(dl.index[-1].date()) == "2026-06-30" and gun == 120, "yakinlastirilan aralik: son gun dahil")
ok(P.bicim(P.veri_hazirla(f, "TEFAS")[0].assign(Close=1.668877), "TEFAS")[0](1.668877) == "1,6689" and P.bicim(P.veri_hazirla(h, "BIST")[0], "BIST")[0](335.75) == "335,75", "fon ve dovizde 4 hane, BIST'te 2 hane")
P.bugun = lambda: dt.date(2026, 12, 18)
b = h.copy(); b.iloc[-1, b.columns.get_loc("Volume")] = 0.0
tum, dl, *_ = P.hesap(b, "BIST", None, 180)
x = P.hacim_duzelt(Y.analiz(dl), dl)["hacim_guncel_ort20_orani"]
v = dl["Volume"].iloc[:-1]
ok(abs(x - v.iloc[-1] / v.tail(20).mean()) < 1e-9 and x > 0 and Y.analiz(dl)["hacim_guncel_ort20_orani"] == 0, "bugunun eksik hacmi yerine tamamlanmis son gun")
mm = P.hesap(b, "BIST", None, 180)[3]["mum"]
ok(mm["tarih"].date() < dt.date(2026, 12, 18), "bugunun mumu formasyon sayilmaz")

# --- app.py baglantisi ve ekran
app = open("app.py", encoding="utf-8").read()
ok(app.count("_GP.goster(render_candle_interactive,") == 3 and "_grafik_yorumu_uret" not in app and "_grafik_teknik_analiz" not in app, "uc sayfa ayni paneli kullanir, eski fonksiyonlar kalkti")
ok("cizim_json=_json_cz.dumps(_katman)" in app and "katmanGuncelle(metin)" in app, "cizim ayri katman olarak bilesene gider")
from streamlit.testing.v1 import AppTest
kod = '''
import numpy as np, pandas as pd, streamlit as st
import grafik_panel as P
r = np.random.default_rng(1); c = 100 * np.exp(np.cumsum(r.normal(0, .02, 400))); o = c * (1 + r.normal(0, .006, 400))
h = pd.DataFrame({"Open": o, "High": np.maximum(o, c) * 1.007, "Low": np.minimum(o, c) * .993, "Close": c, "Volume": 5000.0}, index=pd.bdate_range(end="2026-12-18", periods=400))
def grafik(hist, ticker, key, varsayilan_gun, cizim):
    st.session_state["izler"] = cizim(None)
    return None, None
P.goster(grafik, h, "THYAO", "BIST", key="cat_THYAO", varsayilan_gun=180)
'''
a = AppTest.from_string(kod, default_timeout=60).run()
ad = lambda: {z["legendgroup"] for z in a.session_state["izler"]} - {"etiket"}
ok(not a.exception and a.session_state["izler"] == [] and len(a.checkbox) == 0, "kapaliyken cizim ve secim yok")
a.button(key="grafik_yorum_btn_cat_THYAO").click().run()
ok(not a.exception and ad() and ad() <= set(C.VARSAYILAN) and len(a.checkbox) == 15 and any("Grafik Yöntemleriyle" in x.value for x in a.markdown), "tek tikla metin ve cizim birlikte gelir")
a.checkbox(key="czk_gann_cat_THYAO").check().run()
ok("gann" in ad(), "kutu isaretlenince ayni calismada cizilir")
a.button(key="czt_cat_THYAO").click().run()
ok(a.session_state["izler"] == [] and not any(c.value for c in a.checkbox), "Temizle")
a.button(key="czh_cat_THYAO").click().run()
ok(len(ad()) >= 8 and all(c.value for c in a.checkbox), "Tumunu sec")
a.button(key="grafik_yorum_btn_cat_THYAO").click().run()
ok(a.session_state["izler"] == [] and not a.exception, "tekrar basinca grafik sade")
print(f"test_grafik_panel: {_n['ok']}/{_n['ok']} OK")
