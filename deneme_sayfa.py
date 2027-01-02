# -*- coding: utf-8 -*-
"""v2.0.7.477 - "Deneme Portföyleri" sayfası (yalnız yönetici). Yalnız okur; hesap gece işinde (deneme_portfoy.py)."""
import datetime

import pandas as pd
import streamlit as st

import deneme_portfoy as dp

RENK = {dp.ADLAR["trend_risk"]: "#1d4ed8", dp.ADLAR["ucuz_yukselen"]: "#c2410c", dp.ADLAR["uc_esit"]: "#111827", "Para piyasası fonu": "#0f766e",
        "Gram altın": "#a16207", "BIST 100": "#6b7280", "Dolar": "#7c3aed", dp.AMERIKA_AD: "#db2777", "ENAG enflasyonu": "#b91c1c"}
AY = ("Ocak", "Şubat", "Mart", "Nisan", "Mayıs", "Haziran", "Temmuz", "Ağustos", "Eylül", "Ekim", "Kasım", "Aralık")


def enag_serisi(oranlar, baz_gun, son_gun):
    """Açıklanan aylarla 30.000 TL'nin enflasyona göre karşılığı: [(tarih, tutar)] ve son ayın adı. Açıklanmamış ay yazılmaz."""
    bas, son = pd.Timestamp(baz_gun), pd.Timestamp(son_gun)
    o, v, ad = [(bas, dp.BASLANGIC_TL)], dp.BASLANGIC_TL, None
    ay = bas.to_period("M")
    while ay.end_time.normalize() <= son and str(ay) in (oranlar or {}):
        v *= 1 + float(oranlar[str(ay)]) / 100
        o.append((ay.end_time.normalize(), v))
        ad = f"{AY[ay.month - 1]} {ay.year}"
        ay += 1
    return o, ad


def ozet(seri):
    """(son değer, getiri %, en büyük düşüş %)"""
    s = pd.Series(seri, dtype=float).dropna()
    return s.iloc[-1], (s.iloc[-1] / dp.BASLANGIC_TL - 1) * 100, (s / s.cummax().clip(lower=dp.BASLANGIC_TL) - 1).min() * 100


def _sonraki_yenileme(bugun):
    y, m = bugun.year, ((bugun.month - 1) // 3 + 1) * 3 + 1
    return f"{AY[0]} {y + 1}" if m > 12 else f"{AY[m - 1]} {y}"


def _grafik(P, enag, fmt):
    import plotly.graph_objects as go
    fig = go.Figure()
    for ad in P.columns:
        kalin = ad in dp.ADLAR.values()
        fig.add_trace(go.Scatter(x=P.index, y=P[ad], mode="lines+markers" if len(P) < 15 else "lines", name=ad,
                                 connectgaps=True, line=dict(color=RENK.get(ad, "#374151"), width=4 if kalin else 2),
                                 text=[fmt(v, 0) for v in P[ad]],
                                 hovertemplate="<b>" + ad + "</b><br>%{x|%d.%m.%Y}<br>%{text} TL<extra></extra>"))
    if len(enag) > 1:
        fig.add_trace(go.Scatter(x=[t for t, _ in enag], y=[v for _, v in enag], mode="lines+markers", name="ENAG enflasyonu",
                                 line=dict(color=RENK["ENAG enflasyonu"], width=3, dash="dash"),
                                 text=[fmt(v, 0) for _, v in enag],
                                 hovertemplate="<b>ENAG enflasyonu</b><br>%{x|%d.%m.%Y}<br>%{text} TL<extra></extra>"))
    fig.update_layout(template="plotly_white", height=460, margin=dict(l=10, r=10, t=10, b=10), hovermode="closest",
                      legend=dict(orientation="h", yanchor="bottom", y=1.02, xanchor="left", x=0),
                      yaxis=dict(title="TL", tickformat=",.0f"), xaxis=dict(tickformat="%d.%m.%Y", nticks=8),
                      plot_bgcolor="white", paper_bgcolor="white", font=dict(size=13), separators=",.")
    st.plotly_chart(fig, use_container_width=True)


def _saga(df, sutunlar):
    renk = lambda v: "text-align:right;" + ("color:#1b8a4a;font-weight:600;" if str(v).startswith("+") else
                                            "color:#c0392b;font-weight:600;" if str(v).startswith("-") else "")
    s = df.style
    return (s.map if hasattr(s, "map") else s.applymap)(renk, subset=[c for c in sutunlar if c in df.columns])


def _sag(*sutunlar):
    """Sayılar metin olarak biçimlendiği için sağa yaslama sütun ayarından verilir."""
    return {c: st.column_config.TextColumn(c, alignment="right") for c in sutunlar}


def _portfoy(ad, d, fmt, isa, nakit_adi="Boştaki nakit"):
    st.subheader(dp.ADLAR[ad])
    if d["poz"]:
        L = []
        for k, p in sorted(d["poz"].items(), key=lambda x: -x[1]["deger"]):
            kat, tic = k.split("|", 1)
            L.append({"Kategori": kat, "Ticker": tic, "Ad": p["ad"], "Alış": pd.Timestamp(p["alis"]).strftime("%d.%m.%Y"),
                      "Fiyat": fmt(p["f"], 4 if p["f"] < 10 else 2), "Değer (TL)": fmt(p["deger"], 0),
                      "K/Z %": isa((p["deger"] / p["maliyet"] - 1) * 100, 1, yuzde=True)})
        t = pd.DataFrame(L)
        st.dataframe(_saga(t, ["Fiyat", "Değer (TL)", "K/Z %"]), hide_index=True, width="stretch",
                     height=38 + 35 * len(t), column_config=_sag("Fiyat", "Değer (TL)", "K/Z %"))
    bek = sum(b for _, b in d["bekleyen"])
    st.caption(f"{nakit_adi}: {fmt(d['nakit'], 0)} TL (para piyasası fonu getirisiyle işler)"
               + (f"; hesaba geçmeyi bekleyen satış parası: {fmt(bek, 0)} TL." if bek > .5 else "."))


def kayitlari_oku():
    """(durum, sinyal, günlük değerler). v2.0.7.478: güncelleme uygulama açıkken gelince init_db eski db.py ile çalışmış
    sayılabiliyor ve deneme_* tabloları oluşmuyor; okuma hata verirse tablolar burada oluşturulup bir kez daha okunur."""
    oku = lambda: (dp.durum_oku(), dp.sinyal_oku(), dp.gunler_oku())
    try:
        return oku()
    except Exception as e:
        print(f"[deneme-sayfa] ilk okuma hatasi, tablolar hazirlaniyor: {type(e).__name__}: {str(e)[:120]}", flush=True)
        dp.tablolari_hazirla()
        return oku()


def render(fmt, isa):
    st.title("Deneme Portföyleri")
    st.caption("Gerçek para yok. Üç kural, ayrı ayrı 30.000 TL'yle ileriye dönük izlenir. Kararlar bir önceki günün kapanışıyla verilir, "
               "işlem ertesi işlem gününün kapanış fiyatından yazılır; geçmişe dönük kayıt yapılmaz.")
    try:
        durum, sinyal, kayit = kayitlari_oku()
    except Exception as e:
        st.warning("Deneme portföyü kayıtları şu anda okunamıyor.")
        print(f"[deneme-sayfa] okuma hatasi: {type(e).__name__}: {e}", flush=True)
        return
    if not kayit:
        st.info("Deneme 31 Aralık 2026 kapanışındaki listelerle başlar. İlk alımlar 2027'nin ilk işlem gününün kapanış "
                "fiyatından yazılır ve ertesi sabah burada görünür.")
        return
    P = pd.DataFrame(kayit, columns=["t", "ad", "v"]).pivot(index="t", columns="ad", values="v")
    P.index = pd.to_datetime(P.index)
    P = P[[a for a in list(dp.ADLAR.values()) + list(dp.KIYASLAR) if a in P.columns]]
    try:
        from db import enag_oranlari_getir
        oranlar = enag_oranlari_getir()
    except Exception:
        oranlar = {}
    enag, enag_ay = enag_serisi(oranlar, P.index[0], P.index[-1])
    L = []
    for ad in P.columns:
        v, g, dus = ozet(P[ad])
        L.append({"": ad, "Değer (TL)": fmt(v, 0), "Getiri": isa(g, 1, yuzde=True), "En büyük düşüş": isa(dus, 1, yuzde=True)})
    if enag_ay:
        L.append({"": f"ENAG enflasyonu ({enag_ay} sonuna kadar)", "Değer (TL)": fmt(enag[-1][1], 0),
                  "Getiri": isa((enag[-1][1] / dp.BASLANGIC_TL - 1) * 100, 1, yuzde=True), "En büyük düşüş": ""})
    st.markdown(f"**{P.index[0]:%d.%m.%Y} - {P.index[-1]:%d.%m.%Y}** ({len(P)} işlem günü)")
    st.dataframe(_saga(pd.DataFrame(L), ["Değer (TL)", "Getiri", "En büyük düşüş"]), hide_index=True, width="stretch",
                 column_config=_sag("Değer (TL)", "Getiri", "En büyük düşüş"))
    _grafik(P, enag, fmt)
    st.caption("Amerika hisse fonu (AFA), TEFAS'ta alınabilen gerçek bir fondur: hiç seçim yapmadan elde tutulsaydı ne olurdu, onu "
               "gösterir. ENAG çizgisi yalnız açıklanan aylarla ilerler. Alım satım masrafları düşülmüştür (hisse ve kripto %0,2, döviz "
               "%0,5, maden %1); vergi hesaba katılmaz. İlk aylardaki farklar şansa bağlı olabilir, karar için en az bir yıl gerekir.")
    st.divider()
    _portfoy("trend_risk", durum["trend_risk"], fmt, isa)
    st.divider()
    _portfoy("ucuz_yukselen", durum["ucuz_yukselen"], fmt, isa)
    bugun = (datetime.datetime.utcnow() + datetime.timedelta(hours=3)).date()
    st.caption(f"Liste 3 ayda bir yenilenir; sıradaki yenileme: {_sonraki_yenileme(bugun)}."
               + (f" Son liste {pd.Timestamp(sinyal['gun']):%d.%m.%Y} kapanışıyla, {fmt((sinyal['bilgi'] or {}).get('evren'), 0)} "
                  "hisse sıralanarak çıkarıldı." if sinyal else ""))
    if durum.get("uc_esit"):
        st.divider()
        _portfoy("uc_esit", durum["uc_esit"], fmt, isa, nakit_adi="Para piyasası payı")
        st.caption("Üçte bir dünya hisse fonu (TMG), üçte bir altın fonu (TTA), üçte bir para piyasası. Seçim yapılmaz, yıl içinde işlem olmaz; "
                   "paylar her yılın ilk işlem gününde yeniden eşitlenir.")
    with st.expander("Bütün işlemler"):
        r = dp.islemler_oku()
        if not r:
            st.caption("Henüz işlem yok.")
        else:
            t = pd.DataFrame([{"Tarih": pd.Timestamp(x["tarih"]).strftime("%d.%m.%Y"), "Portföy": dp.ADLAR.get(x["portfoy"], x["portfoy"]),
                               "İşlem": x["islem"], "Ticker": x["ticker"], "Adet": fmt(x["adet"], 0 if x["adet"] >= 1 else 4),
                               "Fiyat": fmt(x["fiyat"], 4 if x["fiyat"] < 10 else 2), "Tutar (TL)": fmt(x["tutar"], 0),
                               "K/Z (TL)": "" if x["kar_zarar"] is None else isa(x["kar_zarar"], 0), "Neden": x["neden"]} for x in r])
            st.dataframe(_saga(t, ["Adet", "Fiyat", "Tutar (TL)", "K/Z (TL)"]), hide_index=True, width="stretch",
                         column_config=_sag("Adet", "Fiyat", "Tutar (TL)", "K/Z (TL)"))
