# -*- coding: utf-8 -*-
"""
TrendSurf Optima - grafik + "Grafiği Yorumla" paneli (grafik_panel.py)
v2.0.7.472 (22 Aralık 2026, Bahri: "AV'de yaptığımız Grafiği Yorumla bölümündeki değerlendirmelerin aynısını TV'de de görmek istiyorum").
Ana Sayfa, Portföyüm ve kategori sayfaları aynı fonksiyonu (goster) çağırır.
  grafik_yorum.py   temel özet (Almanya sürümündeki de_yorum ile aynı; sayılar eski _grafik_teknik_analiz ile birebir)
  grafik_yontem.py  Fibonacci, harmonik, Gann, dirgen, Elliott, pivot, destek/direnç, trend, formasyon, mum, Bollinger, Ichimoku, hacim profili, kesişim
  grafik_metin.py   yöntem tablosunun metni          grafik_cizim.py  grafiğe çizilen izler
Bu dört dosya Almanya deposundaki de_* dosyalarının kopyasıdır; orada düzeltilen bir hata buraya da taşınmalı.
Yapay zekâ yok: aynı grafik her zaman aynı metni verir (eskiden Gemini anahtarı varsa metni o yazıyordu).
"""
import datetime as dt
from zoneinfo import ZoneInfo

import pandas as pd
import streamlit as st

import grafik_cizim as CZM
import grafik_metin as GMT
import grafik_yontem as GYN
import grafik_yorum as YRM

L = "tr"
BIRIM = "TL"
YALNIZ_KAPANIS = ("Bu varlık için günde tek fiyat yayımlanıyor (gün içi en yüksek ve en düşük yok). Bu yüzden mum formasyonu, pivot ve Ichimoku "
                  "hesaplanmadı; diğer yöntemler günlük fiyatla hesaplandı.")
STIL = """<style>
[class*="st-key-ciz_kutular_"]{display:grid!important;grid-template-columns:repeat(auto-fill,minmax(205px,1fr));grid-auto-rows:1fr;gap:8px!important;}
@media (max-width:640px){[class*="st-key-ciz_kutular_"]{grid-template-columns:1fr 1fr;}}
[class*="st-key-ciz_kutular_"]>div,[class*="st-key-ciz_kutular_"]>div>div,[class*="st-key-ciz_kutular_"] [data-testid="stCheckbox"]{width:100%!important;height:100%;}
[class*="st-key-ciz_kutular_"] [data-testid="stCheckbox"] label{width:100%;height:100%;min-height:46px;box-sizing:border-box;display:flex;align-items:center;margin:0;padding:6px 12px;background:#fff;border:1px solid #c8d6e8;border-radius:6px;cursor:pointer;}
[class*="st-key-ciz_kutular_"] [data-testid="stCheckbox"] label:hover{border-color:#1b2a4a;}
[class*="st-key-ciz_kutular_"] [data-testid="stCheckbox"] label:has(input:checked){background:#e3ecfa;border-color:#1b2a4a;}
</style>"""


def bugun():
    return dt.datetime.now(ZoneInfo("Europe/Istanbul")).date()


def veri_hazirla(hist, kategori=""):
    """TV'nin Open/High/Low/Close(/Volume) geçmişi -> (saat dilimsiz, sıralı, tekil günlü tablo; mumlar gerçek mi).
    TEFAS'ta kaynak günde TEK fiyat verir; app.py mumları önceki kapanıştan TÜRETİR (açılış = önceki kapanış). Türetilmiş mumdan
    formasyon çıkarmak uydurma olur: satırların %90'ından çoğu böyleyse Open atılır, High/Low = Close yapılır."""
    if hist is None or len(hist) == 0 or "Close" not in hist.columns:
        return pd.DataFrame(), False
    ix = pd.DatetimeIndex(hist.index)
    ix = ix.tz_localize(None) if ix.tz is not None else ix           # yerel saat korunur: çizim, mumla aynı saate düşer
    h = pd.DataFrame({k: pd.to_numeric(hist[k], errors="coerce").to_numpy() for k in ("Open", "High", "Low", "Close", "Volume") if k in hist.columns}, index=ix)
    h = h[h["Close"].notna() & (h["Close"] > 0)].sort_index()
    h = h[~h.index.normalize().duplicated(keep="last")]
    gercek = {"Open", "High", "Low"} <= set(h.columns) and len(h) > 1
    if gercek:
        esit = lambda a, b: (a - b).abs() <= 1e-9 * h["Close"]
        oc = h[["Open", "Close"]]
        turetilmis = esit(h["Open"], h["Close"].shift(1)) & esit(h["High"], oc.max(axis=1)) & esit(h["Low"], oc.min(axis=1))
        duz = h["High"] == h["Low"]
        gercek = bool((turetilmis | duz).tail(250).mean() <= 0.90)
        if gercek and str(kategori).upper() != "KRIPTO":
            h = h[~(duz & (h.index.dayofweek >= 5))]                 # döviz/maden: hafta sonu tekrarlanan sabit satırlar
    if not gercek:
        h = h.drop(columns=[k for k in ("Open",) if k in h.columns])
        h["High"] = h["Low"] = h["Close"]
    for k in ("High", "Low"):
        h[k] = h[k].fillna(h["Close"])
    h["Volume"] = h["Volume"].fillna(0.0) if "Volume" in h.columns else 0.0
    return h, gercek


def hesap(hist, kategori, zoom, gun):
    """Görünen aralık (yakınlaştırılmışsa o, değilse seçili dönem) için (tüm geçmiş, dilim, takvim günü, yöntemler, mumlar gerçek mi)."""
    tum, gercek = veri_hazirla(hist, kategori)
    bas = bit = None
    if zoom and zoom.get("baslangic") and zoom.get("bitis"):
        bas, bit = zoom["baslangic"], f"{zoom['bitis']} 23:59:59"
    dilim, g = YRM.dilimle(tum, bas, bit, gun)
    try:
        s = GYN.hesapla(tum, dilim, bugun(), g)
    except Exception as e:
        print(f"[grafik] yontem hatasi: {type(e).__name__}: {e}", flush=True)
        s = None
    return tum, dilim, g, s, gercek


def bicim(tum, kategori):
    """(fiyat biçimi, sayı biçimi, sabit ondalık): fon ve dövizde 100 TL altı fiyatlar 4 hane."""
    ond = 4 if str(kategori).upper() in ("TEFAS", "DOVIZ") and len(tum) and float(tum["Close"].iloc[-1]) < 100 else None
    return YRM.bicimci(L, ond), (lambda v, o: YRM._sayi(float(v), L, o)), ond


def hacim_duzelt(t, dilim):
    """Bugünün hacmi gün bitmeden eksiktir (canlı eklenen satırda 0): oran, tamamlanmış son günle hesaplanır."""
    if t.get("hacim_var") and len(dilim) > 21 and dilim.index[-1].date() >= bugun():
        v = dilim["Volume"].iloc[:-1]
        ort = float(v.tail(20).mean())
        t["hacim_guncel_ort20_orani"] = float(v.iloc[-1]) / ort if ort > 0 else None
    return t


def metin(hist, ticker, kategori, zoom, gun):
    """Grafiği Yorumla metni (Markdown)."""
    tum, dilim, g, s, gercek = hesap(hist, kategori, zoom, gun)
    f, sayi, ond = bicim(tum, kategori)
    t = YRM.analiz(dilim)
    ek = ""
    if t:
        t["donem_gun_sayisi"] = g
        t = hacim_duzelt(t, dilim)
        try:
            ek = GMT.bolum(s, L, f, sayi, lambda d: YRM.tarih_uzun(d, L), BIRIM)
            if ek and not gercek:
                ek = YALNIZ_KAPANIS + "\n\n" + ek
        except Exception as e:
            print(f"[grafik] yontem metni hatasi: {type(e).__name__}: {e}", flush=True)
    return YRM.yorum(t, ticker, L, BIRIM, ond, ek)


def _acik(key):
    return f"_grafik_yorum_ac_{key}"


def izler(hist, kategori, key, zoom, gun):
    """Grafiği Yorumla açıksa seçili yöntemlerin izleri; kapalıysa boş (grafik sade kalır)."""
    if not st.session_state.get(_acik(key)):
        return []
    try:
        tum, _d, _g, s, _m = hesap(hist, kategori, zoom, gun)
        f, sayi, _o = bicim(tum, kategori)
        iz, bos = CZM.izler(s, tum, st.session_state.get("_ciz_sec", list(CZM.VARSAYILAN)), L, f, GMT.yuzde_bicim(L, sayi))
        st.session_state["_ciz_bos"] = bos
        return iz
    except Exception as e:
        print(f"[grafik] cizim hatasi: {type(e).__name__}: {e}", flush=True)
        return []


def cizim_secimi(key):
    """Çizilecek yöntemler: eşit boyutlu, onay kutulu düğmeler. Seçim _ciz_sec'te tutulur ve diğer varlıklarda da geçerlidir."""
    kutu = lambda k: f"czk_{k}_{key}"
    ayarla = lambda liste: st.session_state.update(_ciz_sec=list(liste))
    secim = st.session_state.setdefault("_ciz_sec", list(CZM.VARSAYILAN))
    st.markdown(STIL, unsafe_allow_html=True)
    with st.container(horizontal=True, vertical_alignment="center"):
        st.markdown("**Grafiğe çizilecek yöntemler**", width="content")
        st.button("Tümünü seç", key=f"czh_{key}", on_click=ayarla, args=(CZM.YONTEMLER,))
        st.button("Temizle", key=f"czt_{key}", on_click=ayarla, args=((),))
    with st.container(key=f"ciz_kutular_{key}"):
        for k in CZM.YONTEMLER:
            st.session_state[kutu(k)] = k in secim
            st.checkbox(CZM.ad(k, L), key=kutu(k), on_change=lambda: ayarla(k_ for k_ in CZM.YONTEMLER if st.session_state.get(kutu(k_))))
    return secim


def goster(grafik, hist, ticker, kategori, key, varsayilan_gun=90):
    """grafik: app.render_candle_interactive. Grafiği çizer; altında "Grafiği Yorumla" düğmesi, açıksa çizim seçimi ve metin."""
    _fig, zoom = grafik(hist, ticker, key=key, varsayilan_gun=varsayilan_gun, cizim=lambda z: izler(hist, kategori, key, z, varsayilan_gun))
    ac = _acik(key)
    # on_click: durum, grafik çizilmeden ÖNCE değişir; çizimler aynı çalışmada grafiğe girer
    st.button("Grafiği Yorumla", key=f"grafik_yorum_btn_{key}", on_click=lambda: st.session_state.update({ac: not st.session_state.get(ac, False)}))
    if not st.session_state.get(ac):
        return
    secim = cizim_secimi(key)
    bos = [k for k in st.session_state.get("_ciz_bos", []) if k in secim]
    if bos:
        st.caption(f"Bu aralıkta çizilecek sonucu olmayanlar: {', '.join(CZM.ad(k, L) for k in bos)}.")
    with st.spinner("Grafik analiz ediliyor..."):
        st.markdown(metin(hist, ticker, kategori, zoom, varsayilan_gun))
