"""
TrendSurf Optima — E-posta Rapor Modülü (emailer.py)
"""
import smtplib, json, os, base64
from email.mime.multipart import MIMEMultipart
from email.mime.text import MIMEText
from datetime import datetime
try:
    from zoneinfo import ZoneInfo
    _TR_TZ = ZoneInfo("Europe/Istanbul")
except Exception:
    _TR_TZ = None  # Python < 3.9 fallback (degerlerimiz hep 3.12+)


def _tr_now():
    """Turkiye saatiyle (TRT, UTC+3) anlik datetime.

    Onceki davranis: bare datetime.now() Ubuntu container'da UTC donuyordu,
    mail subject ve body'sinde UTC saati basiliyordu. v1.9.0'dan itibaren
    her zaman TRT.
    """
    if _TR_TZ is not None:
        return datetime.now(_TR_TZ)
    # Python <3.9 fallback (gercekte ortamimiz 3.12, asla buraya dusmemeli)
    from datetime import timezone, timedelta
    return datetime.now(timezone(timedelta(hours=3)))


import pandas as pd
from scoring import optima_score as _scoring_optima_score
from scoring import akis_degeri as _akis_degeri

CFG_FILE = "email_config.json"
CSV_PATH = "optimized_universe.csv"

_EMAIL_WIDTH = 900

RISK_W = {
    "Çok Düşük": {"TEFAS": .60, "DOVIZ": .20, "MADEN": .10, "BIST": .08, "KRIPTO": .02},
    "Düşük":     {"TEFAS": .45, "DOVIZ": .15, "MADEN": .15, "BIST": .20, "KRIPTO": .05},
    "Orta":      {"TEFAS": .30, "DOVIZ": .10, "MADEN": .15, "BIST": .35, "KRIPTO": .10},
    "Yüksek":    {"TEFAS": .15, "DOVIZ": .08, "MADEN": .12, "BIST": .45, "KRIPTO": .20},
    "Çok Yüksek":{"TEFAS": .05, "DOVIZ": .05, "MADEN": .10, "BIST": .50, "KRIPTO": .30},
}

# Sütun genişlikleri (px) — toplam ~860px (28px padding her iki taraf)
_COL_W = {
    "kat":    "65",   # Kategori
    "tkr":    "58",   # Ticker
    "ad":     "175",  # Ad (uzun isimler kırpılır)
    "skor":   "42",   # Skor
    "fiyat":  "72",   # Fiyat
    "lot":    "52",   # Lot / Adet
    "tutar":  "82",   # Tutar / Toplam
    "sinyal": "95",   # Sinyal / K/Z
}


def _tr_num(v, dec: int = 2) -> str:
    """Turk sayi formati: 1234.56 -> '1.234,56' (binlik nokta, ondalik virgul).

    v1.9.5: Turkiye standart formati. Tum sayi formatlama buradan gecmeli.

    Args:
        v: numeric value (int, float, str)
        dec: number of decimals (default 2)

    Returns:
        Turk format string. Hatali input -> empty string.
    """
    if v is None:
        return ""
    try:
        f = float(v)
    except (TypeError, ValueError):
        return str(v)
    # Once US format (1,234.56), sonra virgül<->nokta swap
    s = f"{f:,.{dec}f}"
    s = s.replace(",", "X").replace(".", ",").replace("X", ".")
    return s


def _format_birim(val) -> str:
    """Birim sutunu icin tutarli format (iki tabloda da ayni).

    v1.9.5: Turk format - binlik nokta, ondalik virgul.
    - Tam sayi ise: integer + binlik ayraci (orn 1.000 / 276 / 2.020)
    - Ondalik varsa: en fazla 4 ondalik, trailing sifir yok (orn 5,06 / 0,4567)
    """
    try:
        f = float(val)
    except (TypeError, ValueError):
        return str(val)
    if f == int(f):
        # Tam sayi - sadece binlik ayraci ile
        s = f"{int(f):,}"
        return s.replace(",", ".")
    # Ondalikli - Turk format + trailing zero temizle
    s = _tr_num(f, 4)
    # Trailing zero kaldir (virgulle son bulanlar dahil)
    if "," in s:
        s = s.rstrip("0").rstrip(",")
    return s if s else "0"


# ── Yardımcı ──────────────────────────────────────────────────────────────────

def _logo_b64():
    """Email banner (logo + metin) veya fallback logo dosyasini base64'e cevirir."""
    # Once email banner'i dene
    for p in ["logo_email_clean.png", "logo2.png", "logo.png", "Logo.png"]:
        if os.path.exists(p):
            with open(p, "rb") as f:
                return base64.b64encode(f.read()).decode()
    return None


def _optima_score(row) -> float:
    """v2.0.7.138 (Bahri'nin bulgusu — "başka hisseler de var mı?" taraması):
    fallback formül artık scoring.py'nin AYNI tek kaynağını kullanıyor
    (önceden 6. bir elle-tutulan kopyaydı)."""
    # v2.0.7.380: tedbir/KAP UYARISI etiketi tasiyan satirda skor 0'dir (uygulamada da 0,0); 0'i "veri yok" sayip
    # asagidaki yedek formulle yeniden hesaplamak (ASELS ornegi: 0 yerine 40 gostermek) yanlis olurdu.
    try:
        from uyari_katmani import tedbir_deger
        if tedbir_deger(row) and "Optima_Skor" in row.index and pd.notna(row["Optima_Skor"]) \
                and float(row["Optima_Skor"]) <= 0:
            return 0.0
    except Exception:
        pass
    for col in ["Optima_Skor", "optima_skor", "OptimaSkoru"]:
        if col in row.index and pd.notna(row[col]):
            v = float(row[col])
            if v > 0:
                return v
    rsi   = float(row.get("RSI",   50) or 50)
    ret1m = float(row.get("Ret1M",  0) or  0)
    vol   = float(row.get("Vol",   30) or 30)
    return _scoring_optima_score(rsi, ret1m, vol=vol, has_fundamental=False,
                                 kategori=row.get("Kategori"), tur=row.get("Tur"),
                                 akis=_akis_degeri(row))   # v2.0.7.441/442


def _sig_color(score: float) -> str:
    if score >= 80: return "#00732f"
    if score >= 60: return "#1a7a3a"
    return "#8a5e00"


def _sig_lbl(score: float) -> str:
    """v2.0.7.444: skor yalniz AL / TUT IZLE ayrimini yapar; SAT fiyat/MA20 oranindan gelir (_sinyal_ve_renk)."""
    if score >= 80: return "GÜÇLÜ AL"
    if score >= 60: return "KADEMELİ AL"
    return "TUT İZLE"


def _satir_bul(df_uni, ticker, cat=None):
    """df_uni'de (Ticker[, Kategori]) satiri; yoksa None."""
    try:
        m = df_uni["Ticker"].astype(str) == str(ticker)
        if cat is not None and "Kategori" in df_uni.columns:
            m = m & (df_uni["Kategori"].astype(str) == str(cat))
        r = df_uni[m]
        return r.iloc[0] if not r.empty else None
    except Exception:
        return None


def _sinyal_ve_renk(row, skor: float):
    """(etiket, renk). v2.0.7.380: uygulamadaki tedbir/KAP etiketi e-postada da gorunur
    (KAP UYARISI, KAP DIKKAT, ISLEME KAPALI...); sinirli veride (260 islem gunu alti) AL -> TUT IZLE.
    Etiket yoksa e-postanin mevcut skor eslemesi (_sig_lbl/_sig_color) AYNEN kalir."""
    try:
        from uyari_katmani import tedbir_deger, veri_sinirli_mi, TEDBIR_SINIF, SINYAL_RENK
        t = tedbir_deger(row)
        if t:
            return t, SINYAL_RENK.get(TEDBIR_SINIF[t], "#444444")
        # v2.0.7.444: tek SAT sinyali - fiyat 20 gunluk ortalamanin %2'den fazla altindaysa SAT (uygulamayla ayni)
        # v2.0.7.448: sinyal uygulamayla AYNI kuraldan (Trend-Risk): SAT -> AL (uygun) -> TUT IZLE
        from uyari_katmani import satir_ma20_orani, satir_trend_uygun
        from scoring import sat_mi, SAT_ETIKET, AL_ETIKET, TUT_ETIKET
        if sat_mi(satir_ma20_orani(row)):
            return SAT_ETIKET, "#b71c1c"
        lbl = AL_ETIKET if satir_trend_uygun(row) else TUT_ETIKET
        renk = "#00732f" if lbl == AL_ETIKET else "#8a5e00"
        if veri_sinirli_mi(row) and lbl == AL_ETIKET:
            return "TUT İZLE", _sig_color(40.0)
        return lbl, renk
    except Exception:
        return "TUT İZLE", _sig_color(40.0)   # v2.0.7.448: kural uygulanamazsa notr


def _th(text, align="left", width=None):
    w = f"width:{width}px;" if width else ""
    return (f'<th style="{w}padding:6px 8px;text-align:{align};background:#2c3e6b;white-space:nowrap;'
            f'color:#fff;white-space:nowrap;font-size:11px;">{text}</th>')


def _td(val, align="left", bold=False, color=None, extra="", nowrap=False):
    style = (f"padding:6px 8px;border-bottom:1px solid #e8edf5;"
             f"text-align:{align};font-size:11px;vertical-align:middle;"
             + ("white-space:nowrap;" if nowrap else ""))
    if bold:  style += "font-weight:700;"
    if color: style += f"color:{color};"
    if extra: style += extra
    return f'<td style="{style}">{val}</td>'


def _col_group():
    """<colgroup> ile sütun genişliklerini sabitler."""
    w = _COL_W
    return (f'<colgroup>'
            f'<col style="width:{w["kat"]}px"><col style="width:{w["tkr"]}px">'
            f'<col style="width:{w["ad"]}px"><col style="width:{w["skor"]}px">'
            f'<col style="width:{w["fiyat"]}px"><col style="width:{w["lot"]}px">'
            f'<col style="width:{w["tutar"]}px"><col style="width:{w["sinyal"]}px">'
            f'</colgroup>')


# ── Optimizasyon bölümü ───────────────────────────────────────────────────────

def _build_opt_section(df_uni: pd.DataFrame, budget: float,
                       risk: str, max_assets: int, strateji: str = "trend_risk") -> str:
    """Optimizasyon / Izleme Listesi tablosu.

    v1.9.7.3: budget=0 senaryosu desteklenir -> "Izleme Listesi" modu
              (Birim ve Toplam sutunlari gizlenir, sadece Skor/Fiyat/Sinyal)
              Boylece kullanici butce girmese bile en yuksek skorlu varlıklari görür.
    """
    if df_uni.empty:
        return ""

    # v1.9.7.3 - Watchlist modu: butce 0 ise sadece Top N goster
    watchlist_mode = (budget <= 0)

    w = RISK_W.get(risk, RISK_W["Orta"])

    # v2.0.7.353 (3 Ekim 2026, Bahri'nin talebi - "kullanıcı hangi portföy
    # tarzını tercih ederse emaillerde ve Ana Sayfa portföy bütçesinde AYNI
    # FORMÜL kullanılmalı"): bu fonksiyon artık portfoy_optimizasyon.py'deki
    # TEK, PAYLAŞILAN seçim mantığını çağırıyor - app.py'nin Ana Sayfa'sı da
    # AYNI fonksiyonu kullanıyor, bir daha asla birbirinden SAPMAYACAKLAR
    # (v2.0.7.349'da bulunup düzeltilen sapmanın TEKRARLANMAMASI için).
    # Strateji ('kuresel' | 'kategori_guvenceli') send_report()'tan
    # parametre olarak gelir - emailer_standalone.py DB'den okuyup iletir.
    from portfoy_optimizasyon import optimize_portfolio
    _sonuc = optimize_portfolio(df_uni, budget, w, max_assets,
                                 strateji=strateji, watchlist_mode=watchlist_mode)
    if not _sonuc["secilenler"]:
        return ""

    selected = [
        {"cat": s["cat"], "row": {"Ticker": s["ticker"], "Ad": s["ad"]},
         "price": s["fiyat"], "lot": s["lot"], "gercek": s["gercek"], "skor": s["skor"]}
        for s in _sonuc["secilenler"]
    ]
    skipped_cats = _sonuc["elenen"]

    # v2.0.7.359: sira ORTAK modulden geliyor (yuvarlanmis skor azalan, Ticker
    # artan) - Ana Sayfa ile birebir ayni; burada ayrica sort YAPILMIYOR.

    rows_html   = ""
    grand_total = 0.0

    for s in selected:
        row    = s["row"]
        cat    = s["cat"]
        price  = s["price"]
        lot    = s["lot"]
        gercek = s["gercek"]
        skor   = s["skor"]
        sl, sc = _sinyal_ve_renk(_satir_bul(df_uni, row["Ticker"], cat), skor)
        ad_str = str(row.get("Ad", row["Ticker"]))[:38]
        grand_total += gercek

        if watchlist_mode:
            # Watchlist: Birim/Toplam sutunlari yok
            rows_html += f"""<tr>
              {_td(f'<span style="font-size:10px;color:#6c7a9c">{cat}</span>')}
              {_td(f"<b>{row['Ticker']}</b>", nowrap=True)}
              {_td(ad_str)}
              {_td(f"<b>{skor:.0f}</b>", "right")}
              {_td(f"{_tr_num(price, 4)}", "right", nowrap=True)}
              {_td(f'<span style="background:{sc}20;color:{sc};padding:2px 6px;'
                   f'border-radius:5px;font-size:10px;font-weight:700;'
                   f'white-space:nowrap">{_email_sig(sl)}</span>', "center")}
            </tr>"""
        else:
            # Klasik optimizasyon: Birim/Toplam dahil
            rows_html += f"""<tr>
              {_td(f'<span style="font-size:10px;color:#6c7a9c">{cat}</span>')}
              {_td(f"<b>{row['Ticker']}</b>", nowrap=True)}
              {_td(ad_str)}
              {_td(f"<b>{skor:.0f}</b>", "right")}
              {_td(f"{_tr_num(price, 4)}", "right", nowrap=True)}
              {_td(_format_birim(lot), "right", bold=True, nowrap=True)}
              {_td(f"{_tr_num(gercek, 2)}&nbsp;₺", "right", bold=True, nowrap=True)}
              {_td(f'<span style="background:{sc}20;color:{sc};padding:2px 6px;'
                   f'border-radius:5px;font-size:10px;font-weight:700;'
                   f'white-space:nowrap">{_email_sig(sl)}</span>', "center")}
            </tr>"""

    if not rows_html:
        return ""

    # v1.8 - Butce dagildi banner'i (Streamlit Ana Sayfa ile ayni davranis)
    # v2.0.7.359: metin ve strateji/aday havuzu satiri artik Ana Sayfa'yla AYNI
    # ortak yardimcilardan (portfoy_optimizasyon.py) uretiliyor.
    from portfoy_optimizasyon import elenen_notu, havuz_ozeti, trend_notu, STRATEJI_SECENEK, havuz_kosulu, yer_ozeti
    banner_html = ""
    if not watchlist_mode:
        _not = elenen_notu(_sonuc)
        _durum = (f"<b>Strateji:</b> {STRATEJI_SECENEK.get(_sonuc.get('strateji'), '')} &nbsp;|&nbsp; "
                  + (f"<b>Yer dağılımı:</b> {yer_ozeti(_sonuc)} &nbsp;|&nbsp; " if _sonuc.get("yer_sayilari") else "")
                  + f"<b>Uygun aday havuzu</b> ({havuz_kosulu(_sonuc).replace('≥', '&ge;')}): {havuz_ozeti(_sonuc)}")
        _uyarilar = "".join(f"<b style='color:#b71c1c'>Uyarı:</b> {u}<br>" for u in _sonuc.get("uyarilar", []))
        _trend_not = trend_notu(_sonuc)     # v2.0.7.440
        _icerik = (_uyarilar + (f"<b>Bütçe Dağılımı Notu:</b> {_not}<br>" if _not else "")
                   + (f"{_trend_not}<br>" if _trend_not else "") + _durum)
        banner_html = f"""
    <div style="background:#fff8e1;border-left:4px solid #f0a830;
                padding:10px 12px;margin:10px 0 0 0;font-size:11px;color:#5a4a1a;
                border-radius:4px;">
      {_icerik}
    </div>"""

    # v1.9.7.3 - Watchlist modunda baslik ve tablo yapisi farkli
    if watchlist_mode:
        title_html = f"""
    <h2 style="color:#1b2a4a;margin:24px 0 10px 0;font-size:15px;
               border-left:4px solid #2c3e6b;padding-left:10px;">
      İzleme Listesi &mdash; En Yüksek Optima Skoru Top {len(selected)}
    </h2>
    <p style="font-size:11px;color:#6c7a9c;margin:4px 0 8px 0;font-style:italic;">
      Bütçe girilmedi - bütçe-bağımsız öneri listesi gösteriliyor.
      Bütçe paylaşımı için sol panelden "Portföy Bütçesi" girin.
    </p>"""
        thead_html = f"""
      <thead><tr>
        {_th("Kategori", "left",   _COL_W["kat"])}
        {_th("Ticker",   "left",   _COL_W["tkr"])}
        {_th("Ad",       "left",   _COL_W["ad"])}
        {_th("Skor",     "right",  _COL_W["skor"])}
        {_th("Fiyat",    "right",  _COL_W["fiyat"])}
        {_th("Sinyal",   "center", _COL_W["sinyal"])}
      </tr></thead>"""
        # Watchlist'te tfoot yok (toplam yok)
        tfoot_html = ""
    else:
        title_html = f"""
    <h2 style="color:#1b2a4a;margin:24px 0 10px 0;font-size:15px;
               border-left:4px solid #2c3e6b;padding-left:10px;">
      Portföy Optimizasyonu &mdash; {_tr_num(budget, 0)}&nbsp;₺ &nbsp;|&nbsp; Risk: {risk}
    </h2>{banner_html}"""
        thead_html = f"""
      <thead><tr>
        {_th("Kategori", "left",   _COL_W["kat"])}
        {_th("Ticker",   "left",   _COL_W["tkr"])}
        {_th("Ad",       "left",   _COL_W["ad"])}
        {_th("Skor",     "right",  _COL_W["skor"])}
        {_th("Fiyat",    "right",  _COL_W["fiyat"])}
        {_th("Birim",    "right",  _COL_W["lot"])}
        {_th("Toplam",   "right",  _COL_W["tutar"])}
        {_th("Sinyal",   "center", _COL_W["sinyal"])}
      </tr></thead>"""
        tfoot_html = f"""
      <tfoot>
        <tr style="background:#f4f6fb;border-top:2px solid #1b2a4a;">
          <td colspan="6" style="padding:8px 10px;font-size:11px;
              color:#1b2a4a;font-weight:700;text-align:right;">Genel Toplam:</td>
          <td style="padding:8px 10px;font-size:12px;color:#1b2a4a;
              font-weight:700;text-align:right;white-space:nowrap;">
              {_tr_num(grand_total, 2)}&nbsp;₺</td>
          <td style="padding:8px 10px;font-size:10px;color:#9aa8c0;
              text-align:center;">{len(selected)} varlık</td>
        </tr>
      </tfoot>"""

    return f"""{title_html}
    <div style="overflow-x:auto;-webkit-overflow-scrolling:touch;width:100%;">
<table style="width:100%;border-collapse:collapse;background:#fff;
                  font-size:12px;table-layout:fixed;min-width:560px;">
      {_col_group()}{thead_html}
      <tbody>{rows_html}</tbody>{tfoot_html}
    </table>
</div>
    <p style="font-size:10px;color:#9aa8c0;margin-top:6px;font-style:italic;">
      Yatırım tavsiyesi değildir.
    </p>"""


# ── Portföy bölümü ────────────────────────────────────────────────────────────

def _build_portfolio_section(portfolio: list, df_uni: pd.DataFrame) -> str:
    if not portfolio:
        return """
    <h2 style="color:#1b2a4a;margin:24px 0 10px 0;font-size:15px;
               border-left:4px solid #2c3e6b;padding-left:10px;
               page-break-before:always;">Portföy Durumu</h2>
    <p style="color:#9aa8c0;font-size:12px;font-style:italic;">
      Henüz portföye pozisyon eklenmemiş.
    </p>"""

    rows_html = ""
    pf_total  = 0.0
    pf_pnl    = 0.0

    for pos in portfolio:
        tkr  = str(pos.get("ticker", "")).strip()
        adet = float(pos.get("quantity", pos.get("adet", 0)) or 0)
        mal  = float(pos.get("avg_cost", pos.get("maliyet", 0)) or 0)

        match   = df_uni[df_uni["Ticker"] == tkr]
        cur     = float(match["Son_Fiyat"].iloc[0]) if not match.empty else 0.0
        ad_name = str(match["Ad"].iloc[0])[:38] if (not match.empty and "Ad" in match.columns) else tkr
        cat     = str(match["Kategori"].iloc[0]) if not match.empty else str(pos.get("asset_type", "—"))

        skor = 0.0
        if not match.empty:
            skor = _optima_score(match.iloc[0])
        sl, sc = _sinyal_ve_renk(match.iloc[0] if not match.empty else None, skor)
        if skor <= 0 and sl == "TUT İZLE":
            sl = "—"      # skoru olmayan (veri yok) pozisyon: eski davranis; tedbir etiketi ve SAT (fiyat/MA20) gosterilir

        pnl_pct = round((cur / mal - 1) * 100, 2) if mal > 0 and cur > 0 else 0.0
        toplam  = round(cur * adet, 2)
        pnl_try = round((cur - mal) * adet, 2)
        pf_total += toplam
        pf_pnl   += pnl_try
        clr = "#00732f" if pnl_pct >= 0 else "#b71c1c"

        # K/Z bilgisini Toplam sutununun icinde kucuk alt-satir olarak goster
        # (Boylelikle K/Z ayri sutun gerektirmez, son sutun Sinyal olur)
        toplam_cell = (
            f'<b>{_tr_num(toplam, 2)}&nbsp;₺</b><br>'
            f'<span style="color:{clr};font-size:10px;font-weight:700;">'
            f'{("+" if pnl_pct >= 0 else "") + _tr_num(pnl_pct, 2)}%&nbsp;&nbsp;{("+" if pnl_try >= 0 else "") + _tr_num(pnl_try, 2)}&nbsp;₺</span>'
        )

        rows_html += f"""<tr>
          {_td(f'<span style="font-size:10px;color:#6c7a9c">{cat}</span>')}
          {_td(f"<b>{tkr}</b>", nowrap=True)}
          {_td(ad_name)}
          {_td(f"<b>{skor:.0f}</b>" if (skor > 0 or sl != "—") else "—", "right")}
          {_td(f"{_tr_num(cur, 4)}", "right", nowrap=True)}
          {_td(_format_birim(adet), "right", bold=True, nowrap=True)}
          {_td(toplam_cell, "right", nowrap=True)}
          {_td(f'<span style="background:{sc}20;color:{sc};padding:2px 6px;'
               f'border-radius:5px;font-size:10px;font-weight:700;'
               f'white-space:nowrap">{_email_sig(sl) if sl != "—" else "—"}</span>',
               "center")}
        </tr>"""

    if not rows_html:
        return ""

    pf_color = "#00732f" if pf_pnl >= 0 else "#b71c1c"

    # Genel Toplam icin K/Z'yi de tek satirda goster (Toplam sutununda)
    pf_total_cell = (
        f'<b>{_tr_num(pf_total, 2)}&nbsp;₺</b><br>'
        f'<span style="color:{pf_color};font-size:10px;font-weight:700;">'
        f'K/Z: {("+" if pf_pnl >= 0 else "") + _tr_num(pf_pnl, 2)}&nbsp;₺</span>'
    )

    return f"""
    <h2 style="color:#1b2a4a;margin:24px 0 10px 0;font-size:15px;
               border-left:4px solid #2c3e6b;padding-left:10px;
               page-break-before:always;">Portföy Durumu</h2>
    <div style="overflow-x:auto;-webkit-overflow-scrolling:touch;width:100%;">
<table style="width:100%;border-collapse:collapse;background:#fff;
                  font-size:12px;table-layout:fixed;min-width:560px;">
      {_col_group()}
      <thead><tr>
        {_th("Kategori",  "left",   _COL_W["kat"])}
        {_th("Ticker",    "left",   _COL_W["tkr"])}
        {_th("Ad",        "left",   _COL_W["ad"])}
        {_th("Skor",      "right",  _COL_W["skor"])}
        {_th("Fiyat",     "right",  _COL_W["fiyat"])}
        {_th("Birim",     "right",  _COL_W["lot"])}
        {_th("Toplam",    "right",  _COL_W["tutar"])}
        {_th("Sinyal",    "center", _COL_W["sinyal"])}
      </tr></thead>
      <tbody>{rows_html}</tbody>
      <tfoot>
        <tr style="background:#f4f6fb;border-top:2px solid #1b2a4a;">
          <td colspan="6" style="padding:8px 10px;font-size:11px;
              color:#1b2a4a;font-weight:700;text-align:right;">Genel Toplam:</td>
          <td style="padding:8px 10px;text-align:right;white-space:nowrap;
              font-size:12px;color:#1b2a4a;">{pf_total_cell}</td>
          <td style="padding:8px 10px;"></td>
        </tr>
      </tfoot>
    </table>
</div>"""


# ── Ana HTML ──────────────────────────────────────────────────────────────────

def build_html(df_uni: pd.DataFrame, portfolio: list,
               budget: float = 0, risk: str = "Orta",
               max_assets: int = 10, strateji: str = "trend_risk") -> str:

    now      = _tr_now().strftime("%d.%m.%Y  %H:%M")
    logo_b64 = _logo_b64()

    if logo_b64:
        logo_tag = (
            f'<img src="data:image/png;base64,{logo_b64}" '
            f'width="220" height="198" '
            f'style="display:block;width:220px;height:198px;border:0;max-width:100%;" '
            f'alt="TrendSurf Optima">'
        )
    else:
        logo_tag = (
            '<span style="font-size:22px;font-weight:900;color:#1b2a4a;">TREND</span>'
            '<span style="font-size:22px;font-weight:900;color:#2ecc71;">SURF</span>'
        )

    opt_section = _build_opt_section(df_uni, budget, risk, max_assets, strateji)
    pf_section  = _build_portfolio_section(portfolio, df_uni)

    return f"""<!DOCTYPE html>
<html lang="tr">
<head>
<meta charset="UTF-8">
<meta name="viewport" content="width=device-width,initial-scale=1.0">
<title>TrendSurf Optima Raporu</title>
</head>
<body style="margin:0;padding:0;background:#f0f4f8;
             font-family:Arial,Helvetica,sans-serif;">
<table width="100%" cellpadding="0" cellspacing="0"
       style="background:#f0f4f8;">
<tr><td align="center" style="padding:20px 10px;">
<table width="{_EMAIL_WIDTH}" cellpadding="0" cellspacing="0"
       style="max-width:{_EMAIL_WIDTH}px;width:100%;background:#fff;
              border-radius:10px;overflow:hidden;
              box-shadow:0 2px 12px rgba(0,0,0,.10);">

  <!-- HEADER -->
  <tr><td style="background:#ffffff;padding:10px 24px;
                 border-bottom:3px solid #2c3e6b;">
    <table width="100%" cellpadding="0" cellspacing="0"><tr>
      <td style="vertical-align:middle;width:240px;">{logo_tag}</td>
      <td style="text-align:right;vertical-align:middle;">
        <span style="font-size:11px;color:#6c7a9c;">Finansal Rapor</span><br>
        <span style="font-size:13px;font-weight:700;color:#1b2a4a;">{now}</span>
      </td>
    </tr></table>
  </td></tr>

  <!-- İÇERİK -->
  <tr><td style="padding:20px 28px;">
    {opt_section}
    {pf_section}
    <p style="color:#b0bac8;font-size:10px;margin-top:24px;
              border-top:1px solid #e8edf5;padding-top:12px;
              text-align:center;">
      Bu rapor Bahri Güler'in geliştirdiği, <b>TrendSurf Optima</b> tarafından
      otomatik olarak oluşturulmuştur. Yatırım tavsiyesi değildir.
    </p>
  </td></tr>

</table>
</td></tr>
</table>
</body>
</html>"""


# ── Gönderici ─────────────────────────────────────────────────────────────────

def _email_sig(sig: str) -> str:
    """Email icin sinyal: tam yazi, iki kelime ise alt alta (<br>).

    v1.9.5: GU.AL/KAD.AL gibi kisaltmalar kaldirildi.
    Hucre genisligi (95px) tek kelime icin yeterli; iki kelimeli sinyaller
    <br> ile alt alta yazilarak sigdirilir.
    """
    mapping = {
        "AL":          "Al",          # v2.0.7.448
        "GÜÇLÜ AL":    "Güçlü<br>Al",
        "KADEMELİ AL": "Kademeli<br>Al",
        "TUT İZLE":    "Tut<br>İzle",
        "SAT":         "Sat",
    }
    # v2.0.7.380: tedbir/KAP etiketleri (KAP UYARISI, KAP DIKKAT, ISLEME KAPALI...) iki kelimeliyse alt alta
    return mapping.get(sig, str(sig).replace(" ", "<br>", 1))


def send_report(df_uni: pd.DataFrame = None, portfolio: list = None,
                budget: float = 0, risk: str = "Orta", max_assets: int = 10,
                cfg: dict = None, user_email: str = None, strateji: str = "trend_risk"):
    """E-posta raporu gonder.

    Args:
        user_email: Eger portfolio=None ise, sadece bu kullanicinin portfoyunu
                    DB'den oku. Bos birakirsa hicbir kullanicinin portfoyu cekilmez.
                    Onceki davranis: tum kullanicilarin portfoyu okunuyordu (yanlis).
    """

    if cfg is None:
        cfg = {}
        if os.path.exists(CFG_FILE):
            with open(CFG_FILE) as f:
                cfg = json.load(f)
        # Streamlit Secrets fallback (Cloud reboots sonrası kalıcılık)
        if not cfg:
            try:
                import streamlit as _st
                _s = _st.secrets.get("email", {})
                if _s.get("smtp_user"):
                    cfg = dict(_s)
            except Exception:
                pass

    to_addr   = cfg.get("address",   "")
    smtp_host = cfg.get("smtp_host", "smtp.gmail.com")
    smtp_port = int(cfg.get("smtp_port", 587))
    smtp_user = cfg.get("smtp_user", "")
    smtp_pass = cfg.get("smtp_pass", "")

    if not to_addr or not smtp_user:
        raise ValueError("E-posta ayarlari eksik. app.py sidebar'dan ayarlayin.")

    if df_uni is None:
        df_uni = pd.read_csv(CSV_PATH) if os.path.exists(CSV_PATH) else pd.DataFrame()
        # v2.0.7.138 - bu dal muhtemelen hic tetiklenmiyor (app.py'deki her
        # iki cagiran da kendi df_uni'sini veriyor) ama savunmaci tamlik
        # icin buraya da Firsat Radari overlay'i eklendi.
        if not df_uni.empty and "Ticker" in df_uni.columns:
            try:
                from db import get_intraday_overlay
                _rd_map = get_intraday_overlay(45)
                if _rd_map:
                    _mask_rd = df_uni["Ticker"].astype(str).isin(_rd_map.keys())
                    if _mask_rd.any():
                        if "Optima_Skor" not in df_uni.columns:
                            df_uni["Optima_Skor"] = pd.NA
                        df_uni.loc[_mask_rd, "Optima_Skor"] = df_uni.loc[_mask_rd, "Ticker"].astype(str).map(
                            lambda t: _rd_map[t]["skor"])
                        _mask_bist_e = _mask_rd & (df_uni.get("Kategori") == "BIST")
                        if _mask_bist_e.any():
                            for _col, _key in (("Son_Fiyat","fiyat"),("RSI","rsi"),("Ret1M","ret1m")):
                                df_uni.loc[_mask_bist_e, _col] = df_uni.loc[_mask_bist_e, "Ticker"].astype(str).map(
                                    lambda t, _k=_key: _rd_map[t][_k])
            except Exception:
                pass

    if portfolio is None:
        # Sadece user_email verildiyse o kullanicinin portfoyunu cek.
        # Aksi halde bos kalsin - tum kullanicilari karistirmak yanlis olur.
        if user_email:
            try:
                from db import get_conn
                conn = get_conn()
                rows = conn.execute(
                    "SELECT p.ticker, p.quantity, p.avg_cost, p.asset_type, p.note "
                    "FROM portfolio p JOIN users u ON p.user_id = u.id "
                    "WHERE LOWER(u.email) = LOWER(?) "
                    "ORDER BY p.added_at DESC",
                    (user_email,)
                ).fetchall()
                conn.close()
                portfolio = [dict(r) for r in rows]
            except Exception as _e:
                print(f"[emailer] Portfoy DB okuma hatasi: {_e}")
                portfolio = []
        else:
            portfolio = []

    # v1.9.7.5 - Mail icin selective BIST refresh DEVRE DISI (timeout sorunlari)
    # EUKYO ve diger portfoy BIST'leri CSV verisinden gelir (worker.py her gun gunceller)
    # v1.9.8'de farkli strateji ile tekrar acilacak (async pattern + kisa timeout)
    # Asagidaki blok comment'lendi:
    # try:
    #     from live_data import refresh_bist_selective as _rb_sel
    #     ... selective BIST kodu ...
    # except Exception:
    #     pass

    html = build_html(df_uni, portfolio, budget, risk, max_assets, strateji)
    now  = _tr_now().strftime("%d.%m.%Y %H:%M")

    msg            = MIMEMultipart("alternative")
    msg["Subject"] = f"TrendSurf Optima — Finansal Rapor {now}"
    msg["From"]    = smtp_user
    msg["To"]      = to_addr
    msg.attach(MIMEText(html, "html", "utf-8"))

    with smtplib.SMTP(smtp_host, smtp_port) as s:
        s.ehlo()
        s.starttls()
        s.login(smtp_user, smtp_pass)
        s.sendmail(smtp_user, to_addr, msg.as_string())

    print(f"[{now}] E-posta gonderildi -> {to_addr}")


if __name__ == "__main__":
    send_report()
