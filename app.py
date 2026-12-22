"""TrendSurf Optima — Terminal v5 | streamlit run app.py"""
import streamlit as st, pandas as pd, numpy as np, os, json, base64, time
import streamlit.components.v1 as components

# v2.0.7.427 (20 Ekim 2026, Bahri'nin bulgusu - "[timing] satirlari loglarda yok"): Streamlit Cloud'da
# stdout bir TTY degil; Python bu durumda stdout'u BLOK-TAMPONLAR (~8 KB dolana kadar yazmaz), stderr ise
# aninda yazar. Bu yuzden print() ile basilan [timing]/[piyasa-tedbir]/[kap-risk] satirlari yeniden baslatma
# sonrasi dakikalarca loga dusmuyor, [db] satirlari (stderr) ise hemen gorunuyordu (4 log dosyasinda olculdu:
# yeniden baslatma sonrasi 3 logda stdout satiri 0, stderr satiri 15-135). Satir tamponu: her print hemen yazilir.
try:
    import sys as _sys_tampon
    _sys_tampon.stdout.reconfigure(line_buffering=True)
except Exception:
    pass

try:
    import plotly.graph_objects as go, plotly.express as px
    HAS_PLOTLY = True
except: HAS_PLOTLY = False

st.set_page_config(page_title="TrendSurf Optima", page_icon="favicon.png", layout="wide",
                   initial_sidebar_state="expanded")

# ══════════════════════════════════════════════════════════════
# CSS
# ══════════════════════════════════════════════════════════════
st.markdown("""<style>
/* v2.0.1 - Stale (script running) opacity'yi GIZLE
   Streamlit rerun sirasinda UI elemanlarini soluklastiriyordu (~50% opacity).
   Autorefresh her 5 dakikada tetiklendigi icin kullanici bu bulanikligi
   gormeye basliyordu. Bu CSS opacity'yi sabit 1.0'a kilitliyor, fade-out
   efekti kayboluyor. Streamlit'in stale gostergesi gorsel ama hicbir
   fonksiyonel anlam tasimiyor (data yeniden cekiliyor olsa bile UI gorunur).
   Selektorler: hem element-container hem stApp ve block-container icin tum
   olasi stale variantlarini hedefliyor. */
[data-stale="true"],[data-test-stale="true"],
.element-container[data-stale="true"],
.stApp[data-test-script-state="running"] [data-stale="true"],
.stApp[data-test-script-state="running"] .element-container,
[data-testid="stAppViewContainer"][data-stale="true"],
[data-testid="stSidebar"][data-stale="true"]{
    opacity:1!important;
    filter:none!important;
    transition:none!important;
}
.stApp,[data-testid="stAppViewContainer"],.main,.block-container{background:#f0f4f8!important;}
/* v2.0.7.146 (Bahri'nin bulgusu, ikinci kez bildirdi - "sayfaların
   üstlerindeki devasa boşluk her sayfada var"): Streamlit'in KENDİ
   varsayılan .block-container üst dolgusu (araç çubuğuyla çakışmasın
   diye tasarımda bırakılan, genellikle ~6rem gibi geniş bir değer)
   şimdiye kadar hiç küçültülmemişti - sadece MOBİL breakpoint'te
   (aşağıdaki @media satırı) küçültülüyordu, masaüstü/geniş görünümde
   Streamlit'in varsayılanı aynen kalıyordu. Bu CSS global olduğu için
   (her sayfa aynı stili paylaşıyor) "her sayfada var" şikayeti tam
   olarak buradan kaynaklanıyordu. Not: sadece st.set_page_config'teki
   Streamlit sürüm varsayılanına bağlı olarak bu deger degisebilir; asil
   test canli ortamda yapilmali.*/
.block-container{padding-top:2rem!important;}
/* v2.0.4.38: Mobilde sidebar kapaliyken acma oku (>>) sayfayla birlikte
   kayip yukari gitmeden gorunmez oluyordu - tablonun altindaysaniz sidebar'i
   acmak icin en tepeye scroll etmek gerekiyordu. Sabit (fixed) konuma
   alindi, artik her zaman erisilebilir. */
[data-testid="collapsedControl"]{
    position:fixed!important; top:8px!important; left:8px!important;
    z-index:999999!important; background:#ffffffcc!important;
    border-radius:8px!important;
}
[data-testid="stSidebar"]{background:#d0e4ff!important;border-right:1px solid #e0eeff!important;}
/* v2.0.7.149 (Bahri'nin talebi, 18 Ağustos 2026): "Sidebar'daki
   aralıkları da azaltmamız gerekiyor" - Streamlit'in varsayılan
   element-container üst/alt boşlukları sidebar'da (dar bir alanda çok
   sayıda kontrol olduğu için) gereksiz büyük görünüyordu. */
[data-testid="stSidebar"] [data-testid="stVerticalBlock"]{gap:0.35rem!important;}
[data-testid="stSidebar"] .element-container{margin-bottom:0!important;}
[data-testid="stSidebar"] hr{margin:0.6rem 0!important;}
[data-testid="stSidebar"] p,[data-testid="stSidebar"] span,
[data-testid="stSidebar"] div,[data-testid="stSidebar"] label,
[data-testid="stSidebar"] small{color:#1b2a4a!important;}
[data-testid="stSidebar"] [data-testid="stCaptionContainer"]{color:#2c3e6b!important;}
[data-testid="stSidebar"] .stSlider [data-testid="stMarkdownContainer"] p{color:#1b2a4a!important;}
[data-testid="stSidebar"] h1,[data-testid="stSidebar"] h2,
[data-testid="stSidebar"] h3{color:#1b2a4a!important;}
[data-testid="stSidebar"] hr{border-color:#e0eeff!important;}
[data-testid="stSidebar"] input{background:#e0eeff!important;color:#1b2a4a!important;border:1px solid #d0e4ff!important;}
[data-testid="stSidebar"] .stButton>button,[data-testid="stSidebar"] .stButton button,[data-testid="stSidebar"] button[kind="secondary"],[data-testid="stSidebar"] button[kind="primary"],[data-testid="stSidebar"] [data-testid="stExpander"] .stButton>button,[data-testid="stSidebar"] [data-testid="stExpander"] .stButton button{color:#ffffff!important;font-weight:700!important;opacity:1!important;}
[data-testid="stSidebar"] img{filter:brightness(1.15)!important;}
/* Ana içerik koyu metin */
.main p,.main span,.main div,.main label,.block-container p,
.block-container span,.block-container label{color:#1b2a4a!important;}
/* v2.0.7.377: Streamlit st.markdown satir ici '!important' bildirimlerini SILER; beyaz rozet yazisi sinif kuraliyla. */
.block-container .kap-rozet,.block-container .kap-rozet *,.block-container .uyari-rozet,.block-container .uyari-rozet *{color:#ffffff!important;}
h1,h2,h3,h4{color:#1b2a4a!important;font-weight:700!important;}
h1{font-size:26px!important;} h2{font-size:20px!important;} h3{font-size:16px!important;}
/* Metrik kartları */
[data-testid="metric-container"]{background:#fff!important;border:1px solid #c8d6e8!important;
  border-radius:10px!important;padding:14px 18px!important;box-shadow:0 2px 8px rgba(27,42,74,.10)!important;}
[data-testid="stMetricLabel"]>div,[data-testid="stMetricLabel"] p{color:#4a5a7a!important;font-size:12px!important;font-weight:600!important;}
[data-testid="stMetricValue"]>div,[data-testid="stMetricValue"]{color:#1b2a4a!important;font-size:22px!important;font-weight:800!important;}
/* Tablolar */
[data-testid="stDataFrame"]{background:#fff!important;border-radius:8px!important;}
[data-testid="stDataFrame"] th{background:#eef2fa!important;color:#1b2a4a!important;font-weight:700!important;}
[data-testid="stDataFrame"] td{color:#1b2a4a!important;background:#fff!important;}
/* Butonlar — tüm butonlarda yazı beyaz */
.stButton>button{background:#1b2a4a!important;color:#fff!important;border:none!important;border-radius:6px!important;font-weight:700!important;}
.stButton>button p,.stButton>button span,.stButton>button div{color:#fff!important;}
.stButton>button:hover{background:#2c3e6b!important;color:#fff!important;}
div[data-testid="stButton"]>button{color:#fff!important;}
div[data-testid="stButton"]>button p{color:#fff!important;}
/* Ana içerik radio */
section.main [data-testid="stRadio"] label,
section.main [data-testid="stRadio"] label p,
section.main [data-testid="stRadio"] label span,
.block-container [data-testid="stRadio"] label,
.block-container [data-testid="stRadio"] label p{color:#1b2a4a!important;font-size:14px!important;font-weight:600!important;}
/* Sidebar radio */
[data-testid="stSidebar"] [data-testid="stRadio"] label,
[data-testid="stSidebar"] [data-testid="stRadio"] label p,
[data-testid="stSidebar"] [data-testid="stRadio"] label span{color:#1b2a4a!important;font-size:14px!important;}
/* Select / input */
[data-testid="stSelectbox"] label,[data-testid="stSelectbox"] p{color:#1b2a4a!important;font-weight:600!important;}
.stSelectbox>div>div{background:#fff!important;color:#1b2a4a!important;}
[data-testid="stNumberInput"] label,[data-testid="stNumberInput"] p{color:#1b2a4a!important;font-weight:600!important;}
.stNumberInput input{color:#1b2a4a!important;background:#fff!important;}
[data-testid="stSlider"] label,[data-testid="stSlider"] p{color:#1b2a4a!important;font-weight:600!important;}
[data-testid="stSidebar"] [data-testid="stNumberInput"] label,[data-testid="stSidebar"] [data-testid="stNumberInput"] p{color:#1b2a4a!important;}
[data-testid="stSidebar"] [data-testid="stSlider"] label,[data-testid="stSidebar"] [data-testid="stSlider"] p,[data-testid="stSidebar"] [data-testid="stSlider"] [data-testid="stMarkdownContainer"] p,[data-testid="stSidebar"] .stSlider p,[data-testid="stSidebar"] .stSlider span{color:#1b2a4a!important;font-weight:600!important;}
[data-testid="stSidebar"] [data-testid="stSlider"] div[data-testid="stTickBarMin"],[data-testid="stSidebar"] [data-testid="stSlider"] div[data-testid="stTickBarMax"]{color:#2c3e6b!important;}
[data-testid="stSidebar"] [role="slider"]{background:#5b8dee!important;}
.stCaption,[data-testid="stCaptionContainer"] p{color:#5a6a8a!important;}
[data-testid="stSidebar"] .stCaption,[data-testid="stSidebar"] [data-testid="stCaptionContainer"] p{color:#2c3e6b!important;}
/* v2.0.7.359: kenar cubugundaki TUM aciklama yazilari okunakli (koyu, buyuk, opak) */
[data-testid="stSidebar"] [data-testid="stCaptionContainer"],
[data-testid="stSidebar"] [data-testid="stCaptionContainer"] p,
[data-testid="stSidebar"] [data-testid="stCaptionContainer"] span,
[data-testid="stSidebar"] .stCaption,[data-testid="stSidebar"] small,
[data-testid="stSidebar"] [data-testid="stWidgetLabel"] p{color:#10203f!important;opacity:1!important;font-size:14px!important;line-height:1.5!important;font-weight:500!important;}
[data-testid="stSidebar"] .strateji-not{color:#10203f!important;font-size:13.5px!important;line-height:1.5!important;margin:4px 0 8px 0;}
/* Strateji secenekleri (radyo) kalin */
[data-testid="stSidebar"] .st-key-strateji_radio label p,
[data-testid="stSidebar"] [role="radiogroup"][aria-label="Bütçe Dağılım Stratejisi"] label p{font-weight:700!important;}
[data-testid="stSidebar"] .strateji-not b,[data-testid="stSidebar"] .strateji-not i{color:#0b1830!important;}
/* v2.0.7.369 (Bahri'nin talebi - "Butce Dagilim Stratejisi basligini bir satir asagi al"): baslik 21 px'lik
   BIR SATIR (14 px x 1,5) asagi kayar. Gercek tarayicida olculdu: bosluk 5,6 -> 26,6 px (+21). Ek bir bosluk
   elemani KULLANILMADI (div yuksekligi cizilmiyordu, &nbsp; ise 31 px = 1,5 satir kaydiriyordu). Uc secici
   AYNI elemani hedefler (ust uste binmez, olculdu); yedek seciciler st-key- sinifi olmayan eski
   Streamlit surumlerinde de calisir. */
[data-testid="stSidebar"] .st-key-strateji_radio,
[data-testid="stSidebar"] [data-testid="stElementContainer"]:has([role="radiogroup"][aria-label="Bütçe Dağılım Stratejisi"]),
[data-testid="stSidebar"] .element-container:has([role="radiogroup"][aria-label="Bütçe Dağılım Stratejisi"]){margin-top:21px!important;}
[data-testid="stAlert"] p{color:#1b2a4a!important;}
[data-testid="stExpander"] summary p{color:#1b2a4a!important;font-weight:600!important;}
/* Özel bileşenler */
.ts-card{background:#fff;border:1px solid #c8d6e8;border-radius:10px;padding:18px 22px;
  margin-bottom:12px;box-shadow:0 2px 8px rgba(27,42,74,.08);}
.ts-sig{display:inline-block;padding:5px 16px;border-radius:16px;font-weight:700;font-size:14px;}
.sig-g{background:#e8f9ee!important;color:#00732f!important;border:2px solid #00732f!important;}
.sig-k{background:#e3f4e8!important;color:#1a7a3a!important;border:1px solid #1a7a3a!important;}
.sig-t{background:#fef9e6!important;color:#8a5e00!important;border:1px solid #c8890a!important;}
.sig-s{background:#fef0eb!important;color:#c0451b!important;border:1px solid #c0451b!important;}
.sig-n{background:#fde8e8!important;color:#b71c1c!important;border:2px solid #b71c1c!important;}
.sig-kapali{background:#eceff3!important;color:#3b4350!important;border:2px solid #5b6472!important;}
.sig-tedbir{background:#f4e9f8!important;color:#6a1b8a!important;border:2px solid #6a1b8a!important;}
.sig-kisitli{background:#e8f0f9!important;color:#1f4e79!important;border:1px solid #1f4e79!important;}
.sig-kap-agir{background:#fdecea!important;color:#8e1b10!important;border:2px solid #8e1b10!important;}
.sig-kap-orta{background:#fff4e0!important;color:#9a5b00!important;border:2px solid #c77700!important;}
.top5-row{background:#fff;border:1px solid #c8d6e8;border-radius:8px;padding:8px 14px;margin:3px 0;
  display:flex;align-items:center;gap:10px;cursor:pointer;}
.top5-ticker{font-weight:700;color:#1b2a4a!important;font-size:14px;min-width:70px;}
.pos{color:#006d28!important;font-weight:700;} .neg{color:#b71c1c!important;font-weight:700;}
.kap-table{width:100%;border-collapse:collapse;}
.kap-table td{padding:7px 12px;border-bottom:1px solid #e0e8f4;font-size:13px;color:#1b2a4a!important;}
.kap-table td:first-child{color:#4a5a7a!important;font-weight:600;width:45%;}
/* Mobil responsive */
@media(max-width:768px){
  .block-container{padding:0.5rem 0.5rem!important;}
  h1{font-size:20px!important;} h2{font-size:16px!important;}
  [data-testid="metric-container"]{padding:8px 10px!important;}
  [data-testid="stMetricValue"]>div{font-size:16px!important;}
}

    [data-testid="stTextInput"] {width:100%!important;}
    </style>""", unsafe_allow_html=True)

# ══════════════════════════════════════════════════════════════
# SABITLER & YARDIMCILAR
# ══════════════════════════════════════════════════════════════
CSV_PATH, PORTFOLIO_FILE = "optimized_universe.csv", "portfolio.json"
EMAIL_CFG_FILE = "email_config.json"
# v2.0.7.160 (Bahri'nin talebi, 19 Agustos 2026): "Haberler" sayfasi
# eklendi. Menude EN ALTA konuldu - tek istisna El Kitabi, cunku sidebar
# onu PAGES[:-1] + [el_kitabi_etiketi] seklinde kuruyor (yani PAGES'in
# SON elemani HER ZAMAN "Yardim" olmak zorunda, yoksa navigasyon bozulur).
PAGES = ["Ana Sayfa","Portföyüm","BIST","TEFAS","Döviz","Değerli Madenler","Kriptolar","Halka Arz","Temettü","Makro Göstergeler","SonDakika Haberleri","Abonelik","Yardım"]
# v2.0.7.275 (8 Eylul 2026): "Periyot" secim etiketinin (yfinance period
# string'i) yaklasik gun sayisina cevrimi - render_candle_interactive'in
# varsayilan (ilk acilis) gorunum penceresini, secilen Periyot'a gore
# ayarlamak icin kullanilir. Grafigin KENDI ZOOM SINIRI (1 hafta - 5 yil/
# mevcut veri) bundan BAGIMSIZDIR - HER ZAMAN ayrica cekilen 5 yillik
# veriye gore hesaplanir (bkz. render_candle_interactive cagri noktalari).
_PERIYOT_GUN_MAP = {"1mo": 30, "3mo": 90, "6mo": 180, "1y": 365, "5y": 1825}
CAT   = {"BIST":"BIST","TEFAS":"TEFAS","Döviz":"DOVIZ","Değerli Madenler":"MADEN","Kriptolar":"KRIPTO"}
SIG_COLORS = {"sig-g":"#00732f","sig-k":"#1a7a3a","sig-t":"#8a5e00","sig-s":"#c0451b","sig-n":"#b71c1c",
              "sig-kapali":"#3b4350","sig-tedbir":"#6a1b8a","sig-kisitli":"#1f4e79",
              "sig-kap-agir":"#8e1b10","sig-kap-orta":"#9a5b00"}

def _bist_seans_acik() -> bool:
    """BIST seans saatleri icinde miyiz? (Hafta ici 10:00-18:00 TRT)

    v2.0.4.50: BIST fiyatlarini otomatik canli yenilemeyi sadece bu
    pencerede tetiklemek icin - hafta sonu/mesai disi zaten piyasa
    kapali oldugundan CSV degeri (son kapanis) esasen dogru, gereksiz
    API cagrisi/gecikme yaratmamak icin canli yenileme atlanir.
    """
    import datetime as _dt
    try:
        _simdi = _dt.datetime.now(_dt.timezone(_dt.timedelta(hours=3)))  # TRT = UTC+3
    except Exception:
        _simdi = _dt.datetime.now()
    if _simdi.weekday() >= 5:  # 5=Cumartesi, 6=Pazar
        return False
    return _dt.time(10, 0) <= _simdi.time() <= _dt.time(18, 0)

# ── Canli veri katmani (borsapy) - v1.6+ ─────────────────────────────────────
from live_data import (
    filter_universe as _ld_filter_universe,
    rename_existing_maden as _ld_rename_maden,
    extend_maden_universe as _ld_extend_maden,
    refresh_fx_maden_kripto as _ld_refresh_overlay,
    refresh_bist as _ld_refresh_bist,
    refresh_bist_selective as _ld_refresh_bist_sel,  # v1.9.7
    portfolio_value_prices as _ld_portfolio_prices,
    get_fx_history as _ld_fx_history,
    get_maden_history as _ld_maden_history,
    get_kripto_history as _ld_kripto_history,
    BORSAPY_OK as _LIVE_BORSAPY_OK,
    status_summary as _ld_status,
)

# v1.9.7 - Otomatik sayfa yenileme (streamlit-autorefresh paketi)
try:
    from streamlit_autorefresh import st_autorefresh as _st_autorefresh
    _AUTOREFRESH_OK = True
except ImportError:
    _AUTOREFRESH_OK = False
    def _st_autorefresh(*args, **kwargs):
        """Fallback (paket yoksa no-op)."""
        return 0

# v1.9.9 - Beni Hatirla: tarayici cookie persistence
# v1.9.9.1 - streamlit-cookies-controller paketi async timing sorunlari yaratti
# Bunun yerine localStorage tabanli JavaScript yontemi kullaniyoruz (daha guvenilir).
# (streamlit_cookies_controller import'u kaldirildi - artik gerek yok)
_COOKIE_OK = True  # localStorage her zaman erisilebilir

# v1.9.9.3.1 - components.v1.html icin module-level import (scope sorunu engellenir)
# Asagidaki render_auth_gate ve logout button'da kullaniliyor.
import streamlit.components.v1 as _stc_v1
import extra_streamlit_components as stx

# ── Yeni Auth sistemi (SQLite) ───────────────────────────────────────────────
from db import init_db


# v1.8.2 - init_db'yi session basina 1 kez calistir (PostgreSQL roundtrip'leri pahali)
@st.cache_resource(show_spinner=False)
def _init_db_once():
    # v2.0.7.471: yeni tablo (kullanici_kalip_ayar). Bu gövde değişince önbellek anahtarı da değişir, init_db bir kez daha çalışır.
    init_db()
    return True

_init_db_once()  # Tablolari olustur ve Secrets'tan admin'i seed et (db.py icinde, 1 kez)
from auth import get_current_user, login_user, register_user, logout
from admin import render_admin_panel
# v2.0 - Kar Realizasyonu Uyari Sistemi (alert_settings + peak_tracker tablolari Supabase'de)
from alert_settings import (
    load_alert_settings, save_alert_settings,
    DEFAULTS as ALERT_DEFAULTS,
    ALERT_MODES, EMIR_FORMULS,
)
# v2.0 asama 3a - Peak Tracker (peak/threshold mantigi)
from peak_tracker import (
    evaluate_user_alerts, get_user_peaks, reset_peaks_for_user,
)
# v2.0 asama 3b - Peak Alert Emailer (uyari maillerini gonderir)
from peak_alert_emailer import send_peak_alert


# ════════════════════════════════════════════════════════════════════════════
# v2.0.7.412 - ANLIK BILDIRIM E-POSTASINDAN CIKMA (mailin altindaki baglanti)
# URL: <uygulama>/?abonelik_iptal=<kullanici_id>.<imza>  (imza: abonelik.py). Baglanti acmak tek basina iptal etmez
# (mail tarayicilari onceden acabilir); onay dugmesi gerekir. Giris gerektirmez; ayni sayfadan tekrar abone olunabilir.
# ════════════════════════════════════════════════════════════════════════════
_abn_token = st.query_params.get("abonelik_iptal", "")
if _abn_token:
    import abonelik as _abn
    import db as _abn_db
    _sp_a, _col_a, _sp_b = st.columns([1, 1.6, 1])
    with _col_a:
        st.subheader("Anlık Bildirim E-postaları")
        try:
            _abn_uid = _abn.token_dogrula(_abn_token, _abn.anahtar_al())
        except Exception:
            _abn_uid = None
        if not _abn_uid:
            st.error("Bu bağlantı geçersiz. Lütfen e-postadaki bağlantının tamamını kullanın.")
        else:
            _abn_cikmis = _abn_db.bildirim_iptal_var(_abn_uid)
            if _abn_cikmis:
                st.success("Anlık bildirim e-postalarından çıkarıldınız.")
                st.caption("KAP uyarıları, SPK tedbirleri, halka arz ve temettü bildirimleri artık e-posta ile gönderilmeyecek. "
                           "Günlük rapor e-postalarınız bu işlemden etkilenmez.")
                if st.button("Tekrar abone ol", key="abn_tekrar"):
                    if _abn_db.bildirim_iptal_sil(_abn_uid):
                        st.rerun()
                    else:
                        st.error("İşlem yapılamadı, lütfen biraz sonra tekrar deneyin.")
            else:
                st.write("KAP uyarıları, SPK tedbirleri, halka arz ve temettü bildirimlerinin anlık e-postasını almayı bırakmak istiyor musunuz? "
                         "Günlük rapor e-postalarınız etkilenmez.")
                if st.button("Anlık bildirimlerden çık", key="abn_cik", type="primary"):
                    if _abn_db.bildirim_iptal_yaz(_abn_uid):
                        st.rerun()
                    else:
                        st.error("İşlem yapılamadı, lütfen biraz sonra tekrar deneyin.")
    st.stop()


# ════════════════════════════════════════════════════════════════════════════
# HTTP TRIGGER ENDPOINT (v1.8 - Asama 2)
# URL: https://trendsurf-optima.streamlit.app/?trigger=email&token=<SECRET>
# cron-job.org bu URL'i hafta ici 09:00 ve 12:00 TRT'de hit eder.
# st.stop() ile normal app yuklenmeden tamamlanir.
# ════════════════════════════════════════════════════════════════════════════
_qp = st.query_params
if _qp.get("trigger") == "email":
    # 1) Token validasyonu
    _expected = ""
    try:
        _expected = st.secrets["trigger"]["token"]
    except Exception:
        pass
    _provided = _qp.get("token", "")

    if not _expected:
        st.write("ERROR: `trigger.token` Streamlit Secrets'ta tanimli degil.")
        st.write("Secrets'a ekle: [trigger]\\ntoken = \"...\"")
        st.stop()

    if _provided != _expected:
        st.write("403 Forbidden: Invalid token")
        st.stop()

    # 2) Email gonderimi
    import time as _t
    _t0 = _t.time()
    try:
        from emailer import send_report
        from live_data import (filter_universe, rename_existing_maden,
                                extend_maden_universe, refresh_fx_maden_kripto,
                                refresh_bist)

        # Universe CSV'yi yukle (worker.py her gun guncelliyor)
        _csv = os.path.join(os.path.dirname(os.path.abspath(__file__)),
                            "optimized_universe.csv")
        _df_uni = pd.read_csv(_csv)

        # v2.0.7.138 (Bahri'nin bulgusu, 11 Ağustos 2026 — "TUPRS'a baktım,
        # başka hisseler de var mıdır?" sorusu üzerine tarama): bu uç nokta
        # da (e-posta tetikleyicisi) kendi ayrı CSV yükünü yapıyordu ve
        # load_universe()'in Fırsat Radarı overlay'ini (Supabase
        # intraday_scores, 20 dk taze) HİÇ uygulamıyordu - Temettü/Halka
        # Arz'da bulunanla AYNI hata. Artık burada da uygulanıyor.
        try:
            from db import get_intraday_overlay
            _rd_map = get_intraday_overlay(45)
            if _rd_map:
                # v2.0.7.334: load_universe()'deki AYNI duzeltme burada da -
                # Kategori eslesmeden Ticker-only eslestirme, cakisan
                # tickerlarda (orn. FIL: Filecoin/KRIPTO vs. bir TEFAS fonu)
                # yanlis kategoriye skor sizdiriyordu.
                _rd_kategori_map_trig = {t: v["kategori"] for t, v in _rd_map.items()}
                _df_uni_rd_kat = _df_uni["Ticker"].astype(str).map(_rd_kategori_map_trig)
                _mask_rd = _df_uni["Ticker"].astype(str).isin(_rd_map.keys()) & (_df_uni_rd_kat == _df_uni["Kategori"])
                if _mask_rd.any():
                    if "Optima_Skor" not in _df_uni.columns:
                        _df_uni["Optima_Skor"] = pd.NA
                    _df_uni.loc[_mask_rd, "Optima_Skor"] = _df_uni.loc[_mask_rd, "Ticker"].astype(str).map(
                        lambda t: _rd_map[t]["skor"])
                    _mask_bist_rd = _mask_rd & (_df_uni["Kategori"] == "BIST")
                    if _mask_bist_rd.any():
                        for _col, _key in (("Son_Fiyat","fiyat"),("RSI","rsi"),("Ret1M","ret1m")):
                            _df_uni.loc[_mask_bist_rd, _col] = _df_uni.loc[_mask_bist_rd, "Ticker"].astype(str).map(
                                lambda t, _k=_key: _rd_map[t][_k])
        except Exception as _rd_err_trig:
            print(f"[radar-overlay][trigger] atlandi: {_rd_err_trig}")

        # Live data pipeline (mevcut Streamlit ile ayni - tutarli sonuc)
        _df_uni = filter_universe(_df_uni)
        _df_uni = rename_existing_maden(_df_uni)
        _df_uni = extend_maden_universe(_df_uni)
        _df_uni = refresh_fx_maden_kripto(_df_uni)
        _df_uni = refresh_bist(_df_uni)

        # v2.0.7.380: tedbir/KAP/SINIRLI VERI katmani (bu uc noktada HIC uygulanmiyordu)
        try:
            from uyari_katmani import uyari_katmanini_uygula
            _df_uni = uyari_katmanini_uygula(_df_uni)
        except Exception as _uk_err_trig:
            print(f"[uyari-katmani][trigger] atlandi: {_uk_err_trig}")

        # Email config (Secrets'tan)
        _cfg = {
            "address":   st.secrets["email"]["address"],
            "smtp_host": st.secrets["email"]["smtp_host"],
            "smtp_port": int(st.secrets["email"]["smtp_port"]),
            "smtp_user": st.secrets["email"]["smtp_user"],
            "smtp_pass": st.secrets["email"]["smtp_pass"],
        }

        # Optimizasyon parametreleri (Secrets'ta [trigger]'dan veya default)
        _trig = st.secrets.get("trigger", {})
        _budget     = int(_trig.get("budget", 20000))
        _risk       = str(_trig.get("risk", "Orta"))
        _max_assets = int(_trig.get("max_assets", 10))

        # Admin user'in portfoyu (Secrets'tan email ile)
        _admin_email = st.secrets.get("admin", {}).get("email", "")

        # send_report portfolio=None + user_email -> sadece o kullanicinin portfoyu
        from db import get_portfoy_ayarlari_by_email
        _kayitli_tr = get_portfoy_ayarlari_by_email(_admin_email) if _admin_email else {}
        send_report(_df_uni, portfolio=None, cfg=_cfg,
                    budget=_budget, risk=_risk, max_assets=_max_assets,
                    user_email=_admin_email,
                    strateji=_kayitli_tr.get("strateji", "trend_risk"))

        _dt = _t.time() - _t0
        st.write(f"OK: Email gonderildi ({_dt:.1f}s)")  # fmt_tr bu noktada henuz tanimli degildi (NameError)
        st.write(f"Alici: {_cfg['address']}")
        st.write(f"Universe: {len(_df_uni)} satir | Butce: {_budget} TL | "
                 f"Risk: {_risk} | Max varlik: {_max_assets}")
    except Exception as _e:
        import traceback
        st.write(f"ERROR: {type(_e).__name__}: {_e}")
        st.code(traceback.format_exc(), language=None)

    st.stop()


def _logo_html():
    for p in ["logo.png","Logo.png","LOGO.PNG"]:
        if os.path.exists(p):
            with open(p,"rb") as f:
                b64=base64.b64encode(f.read()).decode()
            return f'<div style="text-align:center;padding:6px 0 2px 0;"><img src="data:image/png;base64,{b64}" style="width:150px;"></div>'
    return '<div style="font-size:16px;font-weight:800;color:#fff;padding:8px 0;">TrendSurf Optima</div>'

def _logo_splash_html():
    """v2.0.3.5-3.7: Giris aninda 2 kez oynayan hareketli logo, sonra statik
    logoya doner. %25 buyutulmus (188px) + mix-blend-mode:multiply ile
    (beyazlatilmis) arka plan sidebar rengiyle (#d0e4ff) gorsel olarak kayboluyor.

    NOT (2 Temmuz 2026): Bu fonksiyon Halka Arz modulu eklenirken yanlislikla
    eski bir app.py kopyasi uzerinden calisilmasi sonucu bir ara kayboldu,
    bugun tekrar eklendi. Video assets/logo_animated.mp4 dosyasindan CALISMA
    ZAMANINDA okunur (koda gomulu degil, ayri dosya olarak kalir).
    """
    video_path = None
    for p in ["assets/logo_animated.mp4", "logo_animated.mp4"]:
        if os.path.exists(p):
            video_path = p
            break
    if not video_path:
        return None

    try:
        with open(video_path, "rb") as f:
            vid_b64 = base64.b64encode(f.read()).decode()
    except Exception:
        return None

    img_tag = ""
    for p in ["logo.png","Logo.png","LOGO.PNG"]:
        if os.path.exists(p):
            with open(p,"rb") as f:
                img_b64 = base64.b64encode(f.read()).decode()
            img_tag = f'<img id="logoImgStatic" src="data:image/png;base64,{img_b64}" style="width:150px;display:none;">'
            break

    return f"""
    <style>html,body{{margin:0;padding:0;background:#d0e4ff;}}</style>
    <div style="text-align:center;padding:6px 0 2px 0;background:#d0e4ff;">
      <video id="logoVidSplash" width="188" autoplay muted playsinline
             style="display:block;margin:0 auto;mix-blend-mode:multiply;">
        <source src="data:video/mp4;base64,{vid_b64}" type="video/mp4">
      </video>
      {img_tag}
    </div>
    <script>
      const vid = document.getElementById('logoVidSplash');
      const img = document.getElementById('logoImgStatic');
      let playCount = 0;
      if (vid) {{
        vid.addEventListener('ended', function() {{
          playCount++;
          if (playCount < 2) {{
            vid.currentTime = 0;
            vid.play();
          }} else {{
            vid.style.display = 'none';
            if (img) {{ img.style.display = 'block'; }}
          }}
        }});
      }}
    </script>
    """

SVG_LOGO = '<div style="font-size:15px;font-weight:800;color:#fff;">TrendSurf Optima</div>'

# ══════════════════════════════════════════════════════════════
# GIRIS / KAYIT EKRANI
# ══════════════════════════════════════════════════════════════
def render_auth_gate():
    # Giriş sayfasına özel CSS — input görünürlüğü
    st.markdown("""<style>
    [data-testid="stTextInput"] input {
        background:#ffffff!important;color:#1b2a4a!important;
        border:1.5px solid #c8d6e8!important;border-radius:6px!important;
        font-size:15px!important;padding:10px 14px!important;
    }
    .stTextInput > div > div > input {max-width:380px!important;}
    [data-testid="stTextInput"] label p {
        color:#1b2a4a!important;font-weight:600!important;font-size:14px!important;
    }
    [data-testid="stTabs"] button p { color:#1b2a4a!important;font-weight:600!important; }
    [data-testid="stCheckbox"] label p { color:#1b2a4a!important; }
    </style>""", unsafe_allow_html=True)

    # Şifre sıfırlama token'ı URL'de varsa önce onu göster
    _reset_token = st.query_params.get("reset_token", "")
    if _reset_token:
        _,col,_ = st.columns([1,1.2,1])
        with col:
            st.subheader("Yeni Şifre Belirle")
            from auth_reset import verify_reset_token, reset_password
            _verify = verify_reset_token(_reset_token)
            if not _verify["ok"]:
                st.error(_verify["msg"])
            else:
                st.info(f"Hesap: {_verify['email']}")
                _np1 = st.text_input("Yeni Şifre", type="password", key="rp_new1", placeholder="En az 8 karakter")
                _np2 = st.text_input("Yeni Şifre (Tekrar)", type="password", key="rp_new2")
                if st.button("Şifremi Güncelle", width='stretch', key="btn_rp"):
                    if not _np1 or not _np2:
                        st.warning("Lütfen her iki alanı doldurun.")
                    elif _np1 != _np2:
                        st.error("Şifreler eşleşmiyor.")
                    else:
                        _res = reset_password(_reset_token, _np1)
                        if _res["ok"]:
                            st.success(_res["msg"])
                            st.query_params.clear()
                        else:
                            st.error(_res["msg"])
        st.stop()

    # ── Giriş ekranı: sol logo, sağ form ────────────────────
    _sp1, col_logo, col_form, _sp2 = st.columns([0.8, 0.7, 0.65, 0.8])

    with col_logo:
        st.markdown("<div style='padding-top:40px'>", unsafe_allow_html=True)
        try: st.image("logo.png", width=200)
        except: st.markdown("## TrendSurf Optima")
        st.markdown(
            "<p style='color:#6c7a9c;font-size:13px;margin-top:8px'>"
            "Finansal Varlık Takip<br>ve Sinyal Terminali</p>",
            unsafe_allow_html=True
        )
        st.markdown("</div>", unsafe_allow_html=True)

    with col_form:
        st.markdown("<div style='padding-top:30px'>", unsafe_allow_html=True)
        tab_login, tab_register, tab_reset = st.tabs(["Giris Yap", "Kayit Ol", "Sifremi Unuttum"])

        with tab_login:
            # v1.9.9.4 - st.form ile sarma: browser autofill (Edge password manager)
            # form submit ile DOM'daki gercek values'i Streamlit'e iletir; React state
            # senkronize degilse bile email/sifre dogru yakalanir.
            # Onceki sorun: autofill DOM'da values'i guncelliyordu ama Streamlit
            # text_input state'i sifir kaliyordu, "Lutfen tum alanlari doldurun" uyarisi.

            # Email autofill: ts_rem_email cookie'sinden email'i URL query'sine koy
            _remembered_email = st.query_params.get("_re", "")
            _stc_v1.html("""
            <script>
            (function() {
                try {
                  var loc = window.parent.location;
                  if (loc.search.indexOf('_re=') !== -1) return;  // zaten eklenmis
                  // Cookie'den email oku
                  var v = "; " + window.parent.document.cookie;
                  var p = v.split("; ts_rem_email=");
                  if (p.length === 2) {
                    var em = decodeURIComponent(p.pop().split(";")[0]);
                    if (em) {
                      var u = new URL(loc.href);
                      u.searchParams.set("_re", em);
                      loc.href = u.toString();
                    }
                  }
                } catch(e) { console.log('tso email autofill err:', e); }
            })();
            </script>
            """, height=0)

            with st.form("login_form_v1994", clear_on_submit=False):
                email = st.text_input("E-posta", key="li_email",
                                      placeholder="ornek@gmail.com",
                                      value=_remembered_email)
                pwd   = st.text_input("Sifre", type="password", key="li_pass",
                                      placeholder="Sifreniz")
                remember = st.checkbox("Beni Hatirla (90 gün)", key="li_remember", value=False)

                # v1.9.9.3 - Browser password manager entegrasyonu (fallback)
                # Streamlit 1.32+ text_input autocomplete parametresi var (yukarida);
                # eski sürümlerde calismadigi icin yedek MutationObserver script'i:
                _stc_v1.html("""
                <script>
                (function() {
                  function applyAutofill() {
                    try {
                      var doc = window.parent.document;
                      var inputs = doc.querySelectorAll('input[aria-label]');
                      inputs.forEach(function(inp) {
                        var lbl = (inp.getAttribute('aria-label') || '').toLowerCase();
                        if (lbl.indexOf('posta') !== -1 || lbl.indexOf('mail') !== -1) {
                          if (inp.getAttribute('autocomplete') !== 'username') {
                            inp.setAttribute('autocomplete', 'username');
                            inp.setAttribute('name', 'username');
                          }
                        }
                      });
                      var passes = doc.querySelectorAll('input[type="password"]');
                      passes.forEach(function(inp) {
                        if (inp.getAttribute('autocomplete') !== 'current-password') {
                          inp.setAttribute('autocomplete', 'current-password');
                          inp.setAttribute('name', 'password');
                        }
                      });
                    } catch(e) { console.log('[tso] autofill attr err:', e); }
                  }
                  applyAutofill();
                  var iv = setInterval(applyAutofill, 800);
                  setTimeout(function() { clearInterval(iv); }, 30000);
                })();
                </script>
                """, height=0)

                submitted = st.form_submit_button("Giris Yap", width='stretch')

            if submitted:
                if email and pwd:
                    # v1.9.9 - remember=True ise 90 gunluk DB token uretilir
                    res = login_user(email, pwd, remember=remember)
                    if res["ok"]:
                        st.session_state["auth_token"] = res["token"]
                        # v1.9.9.2 - Hem localStorage hem email cookie yaz (components.v1.html ile)
                        # Email cookie 90 gun, localStorage token 90 gun (DB token suresi ile ayni)
                        if remember:
                            # v2.0.7.36 - CookieManager ile GERCEK tarayici
                            # cerezi yazilir (90 gun) - herhangi bir cihaz/
                            # tarayicida calisir, URL/bookmark bagimliligi yok.
                            from datetime import datetime, timedelta
                            _expire = datetime.now() + timedelta(days=90)
                            cookie_manager.set(
                                "tso_auth", res["token"],
                                expires_at=_expire, key="set_tso_auth",
                                same_site="lax",
                            )
                            print("[auth] Beni Hatirla aktif: tso_auth cerezi CookieManager ile yazildi")
                        else:
                            # v2.0.7.2 -> v2.0.7.41: Beni Hatirla ISARETSIZ:
                            # eski bir tso_auth cerezi kalmissa temizle.
                            # v2.0.7.41 - KRITIK DUZELTME: extra-streamlit-
                            # components'in CookieManager.delete() metodu,
                            # cerez o an tarayicida/kutuphanenin kendi ic
                            # sozlugunde HENUZ HIC YOKSA "del self.cookies
                            # [cookie]" ile KeyError firlatiyor (kutuphanenin
                            # kendi hatasi) - Bahri'nin ekran goruntusunde
                            # gorulen "KeyError" cokmesi tam olarak bu.
                            # Cerez zaten yoksa silmeye calismanin bir
                            # anlami da yok - try/except ile sessizce
                            # atlanir.
                            try:
                                cookie_manager.delete("tso_auth", key="del_tso_auth_login")
                            except KeyError:
                                pass
                        st.rerun()
                    else:
                        st.error(res["msg"])
                else:
                    st.warning("Lutfen tum alanlari doldurun.")

        with tab_register:
            full_name = st.text_input("Ad Soyad",   key="reg_name",   placeholder="Adiniz Soyadiniz")
            email_r   = st.text_input("E-posta",    key="reg_email",  placeholder="ornek@gmail.com")
            pass_r    = st.text_input("Sifre",      key="reg_pass",   type="password", placeholder="En az 8 karakter")
            pass_r2   = st.text_input("Sifre (Tekrar)", key="reg_pass2", type="password", placeholder="Sifreyi tekrar girin")
            if st.button("Kayit Ol", key="btn_register", width='stretch'):
                if not all([full_name, email_r, pass_r, pass_r2]):
                    st.warning("Lutfen tum alanlari doldurun.")
                elif pass_r != pass_r2:
                    st.error("Sifreler eslesmiyor.")
                elif len(pass_r) < 8:
                    st.error("Sifre en az 8 karakter olmali.")
                else:
                    res = register_user(email_r, pass_r, full_name)
                    if res["ok"]:
                        # Sadece admin e-postası veya ilk kullanıcıysa otomatik onayla
                        try:
                            _admin_email = st.secrets.get("admin",{}).get("email","")
                            from db import get_conn as _gc2
                            _cc2 = _gc2()
                            _user_count = _cc2.execute("SELECT COUNT(*) FROM users").fetchone()[0]
                            _is_admin_email = email_r.lower() == _admin_email.lower()
                            if _is_admin_email or _user_count <= 1:
                                # auth.py kolonlari: is_active (aktif/onayli), is_admin, plan
                                for _s2 in [
                                    "UPDATE users SET is_active=1 WHERE email=?",
                                    "UPDATE users SET is_admin=1 WHERE email=?",
                                    "UPDATE users SET plan='premium' WHERE email=?",
                                ]:
                                    try: _cc2.execute(_s2,(email_r,)); _cc2.commit()
                                    except: pass
                                st.success("Kaydiniz tamamlandi. Giris Yap sekmesinden girebilirsiniz.")
                            else:
                                st.info("Kaydiniz alindi. Admin onayi bekleniyor.")
                            _cc2.close()
                        except:
                            st.success(res["msg"])
                    else: st.error(res["msg"])

        with tab_reset:
            st.markdown("E-posta adresinizi girin, şifre sıfırlama bağlantısı göndereceğiz.")
            reset_email = st.text_input("E-posta", key="rst_email", placeholder="ornek@gmail.com")
            if st.button("Sıfırlama Bağlantısı Gönder", width='stretch', key="btn_reset"):
                if not reset_email:
                    st.warning("Lütfen e-posta adresinizi girin.")
                else:
                    try:
                        from auth_reset import generate_reset_token
                        res = generate_reset_token(reset_email)
                        if res["ok"]:
                            st.success(res["msg"])
                        else:
                            st.error(res["msg"])
                    except Exception as _re:
                        st.error(f"Hata: {_re}")
        st.markdown("</div>", unsafe_allow_html=True)

# Beni Hatirla: onceki token ile otomatik giris
# v2.0.7.36 - Beni Hatirla GERCEK COZUM: onceki st.query_params tabanli
# yontem calisan ama kirilgan bir gecici cozumdu - token tarayici adres
# cubugunda tasindigi icin SADECE o tam URL (bookmarkli) tekrar acilirsa
# calisiyordu; farkli bir cihazda/tarayicida (Serdar'in bilgisayari gibi)
# normal giris deneyimi saglamiyordu. KESIN COZUM: extra-streamlit-
# components paketinin CookieManager'i - bu, Streamlit'in RESMI cift-
# yonlu bilesen protokolunu (window.parent.postMessage) kullanir, navigasyon
# GEREKTIRMEZ, bu yuzden daha once tum JS/URL denemelerini kirip gecen
# sandboxed iframe navigasyon kisitina hic takilmaz. Artik GERCEK bir
# tarayici cerezi (tso_auth) yazilip okunuyor - herhangi bir cihazda normal
# "giris yap + Beni Hatirla isaretle" deneyimi calisir, URL'ye veya
# bookmark'a bagimlilik yok.
cookie_manager = stx.CookieManager(key="tso_cookie_mgr")

if "auth_token" not in st.session_state:
    _tso_cookies = cookie_manager.get_all(key="tso_cookies_get_all")
    _tso_token_cookie = (_tso_cookies or {}).get("tso_auth")
    if _tso_token_cookie:
        st.session_state["auth_token"] = _tso_token_cookie
        print("[auth] tso_auth cerezinden (CookieManager) oturum geri yuklendi")

# v1.9.9.3 - Beni Hatirla yapilanmasi:
#   Daha onceki localStorage + cookie yontemleri Streamlit Cloud iframe sandboxing
#   nedeniyle calismadi. Bunun yerine browser password manager'i (Edge/Chrome) ile
#   entegre calisan basit bir yontem: input alanlarina autocomplete attribute ekle.
#
#   Browser autofill her iki alani (username + password) tek tikla doldurur.
#   DB tarafindaki 90 gunluk token uretilmeye devam ediyor (gelecekteki kullanim icin).
#
# Ana JavaScript trick'i: Streamlit DOM'undaki email input'una autocomplete="username"
# ve sifre input'una autocomplete="current-password" attribute'larini ekle.
# MutationObserver ile Streamlit re-render'larinda attribute'lar korunur.

_cur_user = get_current_user()
# is_admin override: role=="admin" veya Secrets email eşleşmesi
if _cur_user:
    try:
        _asec2 = st.secrets.get("admin", {})
        _is_adm = (
            _cur_user.get("role") == "admin" or
            _cur_user.get("is_admin") == True or
            _cur_user.get("is_admin") == 1 or
            (_asec2.get("email") and
             _cur_user.get("email","").lower() == _asec2["email"].lower())
        )
        _cur_user["is_admin"] = _is_adm
        if _is_adm:
            _cur_user["plan"] = "premium"
    except Exception:
        pass
if _cur_user is None:
    render_auth_gate()
    st.stop()

# v2.0.7.88 - GERI ALINDI (Bahri'nin bulgusu): v2.0.7.87'de eklenen
# st.empty()+"Yukleniyor..." yer tutucusu beklenen isi yapmadi - Streamlit
# yeni elemani ESKI elemanlarin YERINE koymuyor, yanina/ustune EKLIYOR;
# script bitene kadar onceki calismadan kalan (giris formu gibi) elemanlar
# sayfada kalmaya devam ediyor. Sonuc, sorunu cozmek yerine ustune bir
# mesaj daha eklemek oldu (daha karisik gorunum). Asil cozum yukleme
# suresinin KISALTILMASI (bkz. "Ilk acilis yavasligi" - mimari odunlesim,
# PROJE_NOTLARI.md) - kozmetik bir yama ile duzeltilemez.

# v2.0.7.9 - "Yeni Abonelik Basvurusu" mailindeki dogrudan link icin:
# ?go=admin URL parametresi, ADMIN kullanicisini otomatik Admin Paneli'ne
# yonlendirir. Sadece is_admin=True icin calisir (baskasi bu linki elde
# ederse hicbir sey olmaz - normal sayfaya duser). Beni Hatirla (tso_auth
# cerezi) ile birlikte kullanildiginda mobilden tek tikla onay ekranina inilir.
if st.query_params.get("go") == "admin" and _cur_user.get("is_admin"):
    st.session_state["page_override"] = "admin"
    del st.query_params["go"]

# ══════════════════════════════════════════════════════════════
# VERİ
# ══════════════════════════════════════════════════════════════
import json as _json

_TEFAS_CACHE_DIR = os.path.join(os.path.dirname(os.path.abspath(__file__)), "tefas_cache")
# v2.0.7.341 (2 Ekim 2026, Bahri'nin bulgusu - BAG'in Detay grafiginde
# Temmuz-Agustos donemi ~0,96 duz gosteriliyordu ama pytefas'tan DOGRUDAN
# cekilen GERCEK veri o tarihlerde 0,98-1,04 araliginda cikti): KOK NEDEN -
# bu dosya tabanli onbellek 24 saate kadar "taze" sayiliyordu, ICERIGI
# DOGRU MU diye hic kontrol edilmiyordu. Bugunku ard arda duzeltmeler
# (v2.0.7.335-340) SIRASINDA, kod HENUZ TAM DUZELTILMEMISKEN basarili
# sayilan bir pytefas cagrisi (ornegin "5y" sinir hatasindan ONCEKI bir
# ara durum) bu dosyaya YAZILMIS ve sonraki TUM duzeltmelere ragmen 24
# saat boyunca SESSIZCE sunulmaya devam etmis olabilir. KALICI COZUM:
# onbellek dosya adina bir SURUM etiketi eklendi - kod her onemli sekilde
# degistiginde bu etiket de degistirilmeli, boylece ESKI surumun yazdigi
# dosyalar YENI kod tarafindan GORULMEZ (yeniden adlandirilmis gibi,
# otomatik olarak "yok" sayilir) ve HER ZAMAN taze bir pytefas cagrisi
# tetiklenir - 24 saat beklemeye ya da elle silmeye gerek kalmaz.
_TEFAS_CACHE_SURUM = "v2"

def _load_tefas_cache(ticker: str, period: str) -> pd.DataFrame:
    """Yerel JSON cache'ten fon geçmişi oku."""
    fpath = os.path.join(_TEFAS_CACHE_DIR, f"{ticker}_{period}_{_TEFAS_CACHE_SURUM}.json")
    if not os.path.exists(fpath):
        return pd.DataFrame()
    try:
        import time
        if time.time() - os.path.getmtime(fpath) > 86400:
            return pd.DataFrame()
        with open(fpath, "r") as f:
            data = _json.load(f)
        df = pd.DataFrame(data)
        df.index = pd.to_datetime(df.index)
        return df
    except Exception:
        return pd.DataFrame()

def _save_tefas_cache(ticker: str, period: str, hist: pd.DataFrame):
    """Fon geçmişini yerel JSON cache'e yaz."""
    try:
        os.makedirs(_TEFAS_CACHE_DIR, exist_ok=True)
        fpath = os.path.join(_TEFAS_CACHE_DIR, f"{ticker}_{period}_{_TEFAS_CACHE_SURUM}.json")
        data = hist[["Open","High","Low","Close"]].copy()
        data.index = data.index.strftime("%Y-%m-%d")
        data.to_json(fpath, orient="index")
    except Exception:
        pass


@st.cache_data(ttl=300,show_spinner=False)  # v1.9.4: 60s -> 600s (kullanici beklemesi 1dk yerine 10dk'da bir)
# v2.0.7.219 (Bahri'nin bulgusu, 31 Ağustos 2026 — TEFAS workflow'unu
# elle çalıştırıp CSV'nin başarıyla güncellendiğini doğruladı, ama
# uygulamada tarayıcı yenilemesiyle yeni değer görünmedi - sadece TAM
# REBOOT sonrası göründü): 600sn (10 dk) -> 300sn (5 dk). Kök neden
# kod hatası DEĞİLDİ - bu, `st.cache_data`'nın SUNUCU TARAFI, TÜM
# kullanıcılar arası PAYLAŞIMLI önbelleği - tarayıcı yenilemesi bunu
# TEMİZLEMEZ, sadece TTL süresi dolunca (ya da uygulama yeniden
# başlayınca) yeni veri okunur.
def load_universe():
    import time as _t
    _t0 = _t.perf_counter()
    if not os.path.exists(CSV_PATH): return pd.DataFrame()
    df=pd.read_csv(CSV_PATH,on_bad_lines="skip")
    if not all(c in df.columns for c in ["Ticker","Kategori","Son_Fiyat"]): return pd.DataFrame()
    if "Ad" not in df.columns: df["Ad"]=df["Ticker"]
    if "YF_Symbol" not in df.columns: df["YF_Symbol"]=""
    if "RSI" not in df.columns: df["RSI"]=50.0
    if "Ret1M" not in df.columns: df["Ret1M"]=0.0
    df["Son_Fiyat"]=pd.to_numeric(df["Son_Fiyat"],errors="coerce").fillna(0)
    df["RSI"]=pd.to_numeric(df["RSI"],errors="coerce").fillna(50)
    df["Ret1M"]=pd.to_numeric(df["Ret1M"],errors="coerce").fillna(0)
    # v2.0.5: Firsat Radari overlay - GitHub Actions'in gun ici tam-evren
    # taramasi (firsat_radari.py) Supabase intraday_scores tablosuna yazar.
    # 45 dk'dan taze kayit varsa Optima_Skor (tum kategoriler) ve BIST icin
    # Son_Fiyat/RSI/Ret1M CSV'nin (gece verisi) uzerine bindirilir. Boylece
    # 772 hissenin TAMAMI en fazla ~30 dk tazelikte degerlendirilmis olur -
    # "firsat takip etmedigim hissedeyse kacirmayayim" ilkesi. DOVIZ/MADEN/
    # KRIPTO fiyatlari asagidaki 5-10 dk'lik canli katman tarafindan zaten
    # daha taze yazilacagi icin burada sadece skorlari alinir.
    try:
        from db import get_conn
        _rd_rows = get_conn().execute(
            "SELECT ticker, kategori, skor, fiyat, rsi, ret1m FROM intraday_scores "
            "WHERE updated_at > now() - interval '45 minutes'").fetchall()
        if _rd_rows:
            def _rv(r, k, i):
                return r[k] if isinstance(r, dict) else r[i]
            _rd_map = {}
            for _r in _rd_rows:
                _rd_map[str(_rv(_r, "ticker", 0))] = {
                    "kategori": _rv(_r, "kategori", 1),
                    "skor":  _rv(_r, "skor", 2),  "fiyat": _rv(_r, "fiyat", 3),
                    "rsi":   _rv(_r, "rsi", 4),   "ret1m": _rv(_r, "ret1m", 5)}
            # v2.0.7.334 (2 Ekim 2026, Bahri'nin bulgusu - TEFAS/FIL ile
            # KRIPTO/FIL'in Optima Skoru'nun da AYNI gostermesi): bu maske
            # de sadece Ticker string'ine bakiyordu, Kategori'yi kontrol
            # etmiyordu - ayni ticker FARKLI kategorilerde cakistiginda
            # (FIL: Filecoin/KRIPTO vs. Fiba Portfoy Fonu/TEFAS), radar'in
            # bir kategori icin hesapladigi skor, digerine de siziyordu.
            # _rd_map zaten her kayit icin KENDI "kategori"sini tutuyor -
            # artik satirin KENDI Kategori'si de eslesmedigi surece
            # uygulanmiyor.
            _rd_kategori_map = {t: v["kategori"] for t, v in _rd_map.items()}
            _df_rd_kat = df["Ticker"].astype(str).map(_rd_kategori_map)
            _mask_rd = df["Ticker"].astype(str).isin(_rd_map.keys()) & (_df_rd_kat == df["Kategori"])
            if _mask_rd.any():
                if "Optima_Skor" not in df.columns:
                    df["Optima_Skor"] = pd.NA
                df.loc[_mask_rd, "Optima_Skor"] = df.loc[_mask_rd, "Ticker"].astype(str).map(
                    lambda t: _rd_map[t]["skor"])
                _mask_bist = _mask_rd & (df["Kategori"] == "BIST")
                if _mask_bist.any():
                    for _col, _key in (("Son_Fiyat","fiyat"),("RSI","rsi"),("Ret1M","ret1m")):
                        df.loc[_mask_bist, _col] = df.loc[_mask_bist, "Ticker"].astype(str).map(
                            lambda t, _k=_key: _rd_map[t][_k])
    except Exception as _rd_err:
        # Tablo henuz yoksa / baglanti sorunuysa sessizce CSV ile devam
        print(f"[radar-overlay] atlandi: {_rd_err}")
    # v2.0.7.427: radarin fiyat-MA20 TRENDI (tablo sinyali detay paneliyle ayni olcuyle hesaplansin diye).
    # Skor overlay'inden AYRI ve kendi korumasinda: `trend` kolonu henuz yoksa yalniz bu adim atlanir, skor
    # overlay'i etkilenmez. 96 saat tazelik: BIST seans disinda fiyat degismedigi icin hafta sonu da gecerli.
    try:
        from db import get_intraday_trend
        _tr_map = get_intraday_trend(96)
        if _tr_map:
            _tr_t = df["Ticker"].astype(str)
            _tr_kat = _tr_t.map(lambda t: _tr_map.get(t, (None, None))[0])
            _tr_val = _tr_t.map(lambda t: _tr_map.get(t, (None, None))[1])
            _tr_mask = (_tr_kat == df["Kategori"]) & _tr_val.notna()
            if _tr_mask.any():
                if "Trend" not in df.columns:
                    df["Trend"] = ""
                df.loc[_tr_mask, "Trend"] = _tr_val[_tr_mask]
    except Exception as _tr_err:
        print(f"[radar-trend] atlandi: {_tr_err}")
    # v1.6: USD bazli emtialari evrenden cikar (Brent/WTI/Dogalgaz/tarim emtialari)
    df = _ld_filter_universe(df)
    # v1.6.1: Mevcut MADEN adlarini netlestir (ALTIN_TRY -> "Gram Altin")
    df = _ld_rename_maden(df)
    # v1.6.1: Yeni MADEN sikkelerini ekle (Ceyrek/Yarim/Tam/Cumhuriyet/Ata/Ons-TL)
    df = _ld_extend_maden(df)
    # v1.6: DOVIZ + MADEN + KRIPTO icin canli fiyat uzerine yaz (borsapy)
    df = _ld_refresh_overlay(df)
    # v1.9.5.2 ACIL: refresh_bist tamamen kaldirildi (770 ticker 380+ sn aliyordu)
    # BIST fiyatlari CSV'den (worker.py her gun guncelliyor, 1 gun gecikmeli)
    # v1.9.6'da: portfoydeki + top N BIST icin selective canli refresh yapilacak
    # NOT: BIST sayfasinda "Canli Yenile" butonu manuel tetikleme icin uygun olur
    # v1.9.3 - profilleme: cache miss durumunda toplam yukleme suresi
    try:
        from live_data import _TIMINGS as _LD_TIMINGS
        _LD_TIMINGS["load_universe_TOPLAM"] = _t.perf_counter() - _t0
        # refresh_bist artik cagrilmiyor - eski timing varsa sil
        _LD_TIMINGS.pop("refresh_bist", None)
        print(f"[timing] load_universe (cache MISS, ilk yukleme): "
              f"{_LD_TIMINGS['load_universe_TOPLAM']:.3f}s")
    except Exception:
        pass

    # v2.0.7.322 (17 Eylul 2026, Bahri'nin bulgusu/talebi - SPK'nin 17
    # Eylul 2026 tarihli 2026/60 sayili Bulteni): Tera/Pusula/Hedef/
    # Atlas/A1 Capital/Pardus/Bulls Portfoy'un TEFAS'ta islem goren TUM
    # fonlari SPK karariyla alim-satima kapatildi, bir kismi da tasfiye
    # edilecek. Bu fonlar artik YATIRIMCI TARAFINDAN ALINIP SATILAMADIGI
    # icin Optima Skoru ANLAMSIZ (ve yaniltici - "AL" onerisi asla
    # gerceklestirilemeyecek bir islem icin verilir) hale geldi. Skor
    # burada SIFIRLANIYOR ki Firsat Radari/Portfoy Onerisi gibi hicbir
    # siralama-secim mekanizmasi bu fonlari onermesin. Bu kontrol
    # load_universe()'in EN SONUNDA yapiliyor ki yukaridaki hicbir
    # overlay (Firsat Radari dahil) bunu ezemesin.
    # v2.0.7.342 (3 Ekim 2026, Bahri'nin talebi - otomatik piyasa tedbiri
    # izleme mimarisi): YUKARIDAKI iki statik, spk_tedbir_fonlari.py'den
    # okuyan blok KALDIRILDI - artik veritabani tabanli `piyasa_tedbir_
    # listesi` tablosundan okunuyor (spk_bulten_izleme.py + Admin Panel
    # onayi ile beslenir). spk_tedbir_fonlari.py dosyasi SADECE bu
    # tablonun ILK TOHUMLANMASI icin (bkz. PROJE_NOTLARI) kullanildi,
    # artik kod tarafindan OKUNMUYOR - yeni bir tedbir icin artik kod
    # degisikligi/push GEREKMIYOR, sadece Admin Panel'den onay yeterli.
    # Ayni iki eslesme turu (TICKER tam esitlik, SIRKET_ADI fon adinda
    # alt-dize arama - YENI eklenen fonlari da otomatik yakalar) korundu.
    # v2.0.7.380: tedbir / KAP riski / SINIRLI VERI katmani ortak modulde (e-posta yollari da kullanir).
    from uyari_katmani import uyari_katmanini_uygula
    df = uyari_katmanini_uygula(df)

    return df.reset_index(drop=True)

@st.cache_data(ttl=3600,show_spinner=False)
def _guess_tefas_kind(ticker: str, df_uni=None) -> str:
    """
    CSV'de TEFAS_Kind yoksa Excel dosyalarından fon türünü bul.
    Bulamazsa YAT döner.
    """
    # 1. CSV'den bak
    if df_uni is not None and "TEFAS_Kind" in df_uni.columns:
        match = df_uni[df_uni["Ticker"] == ticker]
        if not match.empty:
            k = str(match["TEFAS_Kind"].iloc[0]).strip()
            if k and k not in ("", "nan", "0"):
                return k

    # 2. Excel dosyalarından ara
    import glob
    kind_map = {"Menkul_Kiymet": "YAT", "Emeklilik": "EMK", "Borsa_Yatirim": "BYF"}
    for fpath in sorted(glob.glob("*.xlsx")):
        if "KAP" in fpath.upper():
            continue
        kind = "YAT"
        for key, val in kind_map.items():
            if key in fpath:
                kind = val
                break
        try:
            import pandas as pd
            df_xl = pd.read_excel(fpath, header=4, usecols=["Fon Kodu"])
            codes = df_xl["Fon Kodu"].dropna().astype(str).str.upper().str.strip().tolist()
            if ticker.upper() in codes:
                return kind
        except Exception:
            continue
    return "YAT"


@st.cache_data(ttl=86400, show_spinner="Fon verisi yukleniyor...")
def _fetch_tefas_hist_cached(ticker: str, kind: str, period: str, _surum: int = 2) -> pd.DataFrame:
    """pytefas ile geçmiş veri — 1 saat cache.

    v2.0.7.341: `_surum` parametresi, bu fonksiyonun mantığı ONEMLI
    sekilde degistiginde (ornegin v2.0.7.340'in 5y sinir duzeltmesi gibi)
    Streamlit'in @st.cache_data onbellegini de GECERSIZ KILMAK icindir -
    sadece bu sayiyi arttirmak, cagiran koddaki degisiklik olmasa bile,
    o anahtarla daha once onbelleklenmis (olasi hatali) bir sonucun BIR
    DAHA ASLA kullanilmayacagini garantiler (ttl=86400 beklemeye veya
    reboot'a gerek kalmaz).
    """
    # v2.0.7.337 (2 Ekim 2026, Bahri'nin bulgusu - v2.0.7.335 push'u +
    # reboot + TEFAS Aksam Guncelle'yi elle 2 kez calistirmaya RAGMEN
    # CVL/BAG/FIL gibi fonlarin Detay grafigi HALA pruzsuz/sentetik
    # gorunuyordu): v2.0.7.335, tefas_client.py'deki _fetch_via_pytefas()
    # fonksiyonunu duzeltmisti - ama bu sayfanin ASIL cagirdigi fonksiyon
    # BU (app.py icindeki AYRI, bagimsiz bir kopya) ve bunun sutun
    # eslestirmesi zaten TAM esitlik kullaniyordu (o hata burada YOKTU).
    # Yani gercek sorun BASKA bir yerde - ama HER hata sessizce
    # yutuluyordu (asagidaki except), bu yuzden GERCEK sebep hic
    # gorunmuyordu. Gecici TESHIS GUNLUGU eklendi - Streamlit Cloud'un
    # "Manage app" panelindeki loglardan gercek hata artik GORULEBILIR.
    # Bu print'ler kok neden bulunup kalici duzeltme yapildiktan SONRA
    # kaldirilmali.
    try:
        from pytefas import Crawler
        from datetime import datetime, timedelta
        period_days = {"1mo": 35, "3mo": 95, "6mo": 190,
                       "1y": 370, "3y": 1100, "5y": 1800}
        # v2.0.7.340 (2 Ekim 2026, Bahri'nin paylaştığı teşhis logundan
        # bulundu - "TefasAPIError: Baslangic Tarihi 5 yildan eski
        # olamaz"): "5y" icin 1830 gun = 1830/365.25 ≈ 5,01 yıl - TEFAS
        # API'sinin TAM 5 yillik sinirini birkac gun asiyordu. 1800 güne
        # (≈4,93 yıl) çekildi, güvenli pay bırakıyor. ÖNEMLİ: loglarda
        # AYNI zamanda CVL/BAG/HOY icin "YAT: BASARILI, 69 satir" de
        # görüldü - yani varsayılan "3 Ay" periyodu ile gerçek pytefas
        # verisi ZATEN BAŞARIYLA ÇEKİLİYORDU, bu "5y" hatası AYRI,
        # muhtemelen periyot radyo düğmesinden "5 Yıl" denenince ortaya
        # çıkan bir yan sorundu.
        days = period_days.get(period, 370)
        start = (datetime.now() - timedelta(days=days)).strftime("%Y-%m-%d")
        end   = datetime.now().strftime("%Y-%m-%d")
        # v2.0.7.346: Crawler'in varsayilani (max_retry=5, timeout=60) bir
        # ARKA PLAN/toplu is icin makul ama bu ETKILESIMLI Detay sayfasinda
        # kullanici ekranda beklerken HER fetch() cagrisinin kendi icinde
        # 5 deneme yapmasi (üstüne 3 fon turu icin TEKRARLANINCA) "sonsuza
        # kadar donme" hissini guclendiriyordu. Burada daha sabirsiz bir
        # Crawler kullanmak, basarisiz/hiz-sinirli durumlarda senteze cok
        # daha hizli dusulmesini saglar - normal/hizli (1-3 sn) basarili
        # cagrilari ETKILEMEZ.
        c = Crawler(timeout=15, max_retry=2)
        # v2.0.7.346 (3 Ekim 2026, Bahri'nin bulgusu - BAG dahil TEFAS
        # fonlarinin Detay grafigi "surekli donuyor", bir turlu
        # acilmiyordu): Bahri'nin paylastigi loglarda GERCEK sebep
        # gorunur oldu - "TefasRateLimitError: 5 denemeden sonra
        # basarisiz" (pytefas'in KENDI ic retry mekanizmasi, HER
        # fetch() cagrisinda 5 deneme + bekleme yapiyor). Eski kod bu
        # hatada da EMK/BYF'yi DE denemeye devam ediyordu - ayni hiz
        # siniri HER UCUNDE de tetiklenecegi icin bu, 3 KAT (15 toplam
        # deneme + bekleme) gereksiz sureyi UZATIYOR, sayfanin
        # "sonsuza kadar donmesi" hissini yaratan asil sey bu olabilir.
        # Artik hiz siniri hatasinda diger turler HIC denenmeden hemen
        # pes ediliyor (break) - sentetik yedege cok daha hizli
        # dusuluyor.
        from pytefas import TefasRateLimitError
        for try_kind in [kind] + [k for k in ["YAT","EMK","BYF"] if k != kind]:
            try:
                df = c.fetch(start=start, end=end, kind=try_kind, fund_code=ticker)
            except TefasRateLimitError as _e_rate:
                print(f"[tefas-hist] {ticker}/{try_kind}: HIZ SINIRI - "
                      f"{_e_rate} - diger turler denenmeden vazgeciliyor.", flush=True)
                break
            except Exception as _e_fetch:
                print(f"[tefas-hist] {ticker}/{try_kind}: c.fetch() HATASI - "
                      f"{type(_e_fetch).__name__}: {_e_fetch}", flush=True)
                continue
            if df.empty:
                print(f"[tefas-hist] {ticker}/{try_kind}: c.fetch() BOS DataFrame dondu.", flush=True)
                continue
            # Sütun normalize
            col_price = next((c2 for c2 in df.columns
                              if c2.lower() in ("price","fiyat")), None)
            col_date  = next((c2 for c2 in df.columns
                              if c2.lower() in ("date","tarih")), None)
            if not col_price or not col_date:
                print(f"[tefas-hist] {ticker}/{try_kind}: price/date sutunu "
                      f"bulunamadi. Gelen sutunlar: {df.columns.tolist()}", flush=True)
                continue
            df = df.rename(columns={col_price: "Close", col_date: "date"})
            df["date"] = pd.to_datetime(df["date"], errors="coerce")
            df = df.dropna(subset=["date"]).set_index("date").sort_index()
            df["Close"] = pd.to_numeric(df["Close"], errors="coerce")
            df = df.dropna(subset=["Close"])
            if len(df) < 5:
                print(f"[tefas-hist] {ticker}/{try_kind}: temizlik sonrasi "
                      f"sadece {len(df)} satir kaldi (<5, yetersiz).", flush=True)
                continue
            df["Open"]  = df["Close"].shift(1).fillna(df["Close"])
            df["High"]  = df[["Open","Close"]].max(axis=1)
            df["Low"]   = df[["Open","Close"]].min(axis=1)
            return df[["Open","High","Low","Close"]]
    except Exception as _e_disi:
        print(f"[tefas-hist] {ticker}: DIS try/except HATASI - "
              f"{type(_e_disi).__name__}: {_e_disi}", flush=True)
    # v2.0.7.343 (3 Ekim 2026, Bahri'nin bulgusu - v2.0.7.341'in surum
    # etiketi sayesinde ILU/HOY/HTS/CVL duzeldi ama BAG HALA eski
    # puruzsuz/sentetik gorunuyordu, DOGRUDAN pytefas testi ise BAG icin
    # O ANDA basariyla CALISIYORDU - yani sorun pytefas'ta DEGIL, bu
    # fonksiyonun KENDISINDE): KESIN KOK NEDEN - bu fonksiyon basarisiz
    # olunca `pd.DataFrame()` (BOS ama HATASIZ bir sonuc) DONUYORDU, ve
    # @st.cache_data VARSAYILAN OLARAK "basarili" sayip BU BOS SONUCU DA
    # 24 SAAT (ttl=86400) ONBELLEKLIYORDU - Bahri'nin art arda birkac
    # fonu hizlica gezmesi sirasinda BAG'in istegi TESADUFEN/GECICI bir
    # sebeple (muhtemelen kisa sureli hiz siniri) basarisiz oldu, bu TEK
    # basarisizlik 24 saat boyunca "dondu". v2.0.7.341'in surum etiketi
    # bu spesifik olayi COZMEDI cunku SORUN ESKI surumden kalma bir
    # onbellek DEGILDI - YENI surumun kendi ic akisinda OLUSAN taze bir
    # basarisiz onbellek kaydiydi. COZUM: artik basarisizlikta BOS
    # DataFrame yerine _HistEmptyError firlatiliyor - st.cache_data
    # İSTİSNA FIRLATAN cagrilari HIC ONBELLEKLEMEZ (sadece basarili
    # donuşler cache'lenir), bu yuzden bir sonraki goruntuleme HER ZAMAN
    # taze bir pytefas denemesi yapacak, 24 saat beklemeye gerek
    # kalmayacak.
    raise _HistEmptyError()


class _HistEmptyError(Exception):
    """get_hist() basarisiz/bos sonuc verdiginde kullanilir - boylece
    st.cache_data BU sonucu ONBELLEKLEMEZ (sadece basarili veri cache'lenir),
    gecici bir yfinance/kaynak aksakligi 5 dakika boyunca donup kalmaz."""
    pass

@st.cache_data(ttl=300, show_spinner=False)  # v2.0.4.x: BIST yfinance cagrisi onbelleksizdi
                                              # - her rerun'da (her 5dk'lik autorefresh dahil)
                                              # tekrar canli cekiliyordu. 300s = mevcut
                                              # "5 dakikalik pencere" canli veri formuluyle
                                              # birebir ayni tazelik, DOVIZ/MADEN/KRIPTO icin
                                              # zaten var olan 900s onbellekle celismez (300<900).
                                              # v2.0.4.x+1: basarisiz sonuclar _HistEmptyError
                                              # firlatir - Streamlit exception'i cache'lemez,
                                              # yani gecici aksaklik her cagrida yeniden denenir.
                                              #
                                              # v2.0.7.295 (12 Eylul 2026): `_usd_hist_try_cevir()`
                                              # BURAYA (v2.0.7.294'te) yanlislikla EKLENMISTI - bu
                                              # dekoratoru _get_hist_cached'den "calip" o fonksiyonun
                                              # ONBELLEKSIZ kalmasina yol acmisti (fonksiyonel olarak
                                              # calismaya devam etsede performans kaybi olusuyordu).
                                              # _usd_hist_try_cevir TAMAMEN KALDIRILDI (capraz-kur
                                              # yasagi ihlali oldugu icin) - dekorator artik DOGRU
                                              # sekilde _get_hist_cached'e uygulaniyor.
def _get_hist_cached(ticker, yf_symbol, category, period="1y"):
    # TEFAS - v2.0.7.359 sirasi: (0) kalici fiyat arsivi (pytefas'a HIC gitmeden,
    # hiz sinirindan bagimsiz), (1) yerel disk cache, (2) pytefas, (2b) kismi
    # arsiv, (3) sentetik.
    if category == "TEFAS":
        _df_arsiv_kismi = None
        try:
            from db import tefas_fiyat_gecmisi_oku
            _gun_map = {"1mo": 35, "3mo": 95, "6mo": 190, "1y": 370, "3y": 1100, "5y": 1825}
            _gun = _gun_map.get(period, 1825)
            _arsiv = tefas_fiyat_gecmisi_oku(ticker, _gun)
            if len(_arsiv) >= 5:
                _da = pd.DataFrame(_arsiv, columns=["date", "Close"])
                _da["date"] = pd.to_datetime(_da["date"])
                _da = _da.set_index("date").sort_index()
                _da["Open"] = _da["Close"].shift(1).fillna(_da["Close"])
                _da["High"] = _da[["Open", "Close"]].max(axis=1)
                _da["Low"] = _da[["Open", "Close"]].min(axis=1)
                _da = _da[["Open", "High", "Low", "Close"]]
                _df_arsiv_kismi = _da
                _taze = (pd.Timestamp.now().normalize() - _da.index[-1].normalize()).days <= 6
                # Kisa periyotlarda beklenen islem gunu sayisinin ~%60'i, uzun
                # periyotlarda (pytefas'in tek-fon uzun aralik sorgusu guvenilmez
                # oldugundan) en az 20 satir yeterli sayilir.
                if period in ("1mo", "3mo"):
                    _yeterli = len(_da) >= int(_gun * 5 / 7 * 0.6)
                else:
                    _yeterli = len(_da) >= 20
                if _taze and _yeterli:
                    return _da
        except Exception as _arsiv_okuma_err:
            print(f"[tefas-hist] {ticker}: arsiv okuma hatasi - {_arsiv_okuma_err}", flush=True)
        # v2.0.7.364: arsiv bu istegi karsilayamadiysa (bos/bayat/hata) pytefas'a SADECE
        # hafif bir sorgu gider ("3 Ay"a kadar): tek-fon 6 ay/1 yil/5 yil sorgusu TEFAS'ta
        # yavas/hiz-sinirli (canli olculdu) - uzun periyot isteniyorsa bile eldeki en iyi
        # (kisa ama GERCEK) veri gosterilir, sentetik/yavas sorgu yerine.
        _pt_period = period if period in ("1mo", "3mo") else "3mo"
        # 1. Yerel cache dene (worker.py tarafından oluşturulur)
        try:
            cache_hist = _load_tefas_cache(ticker, _pt_period)
            if cache_hist is not None and not cache_hist.empty and len(cache_hist) >= 5:
                return cache_hist
        except Exception:
            pass
        # 2. pytefas ile gerçek veri (cache'li, yavaş ama doğru)
        try:
            df_u = load_universe()
            kind = _guess_tefas_kind(ticker, df_u)
            hist = _fetch_tefas_hist_cached(ticker, kind, _pt_period, _surum=2)
            if hist is not None and not hist.empty and len(hist) >= 5:
                # Başarılı veriyi cache'e yaz (sonraki açılışta hızlı)
                _save_tefas_cache(ticker, _pt_period, hist)
                return hist
        except Exception:
            pass
        # 2b. pytefas basarisiz: elimizdeki KISMI arsiv, sentetikten her zaman iyidir
        if _df_arsiv_kismi is not None and len(_df_arsiv_kismi) >= 5:
            return _df_arsiv_kismi
        # 3. Sentetik fallback
        try:
            from tefas_client import _synthetic_from_excel
            hist = _synthetic_from_excel(ticker, _pt_period)
            if hist is not None and not hist.empty:
                return hist
        except Exception:
            pass
        raise _HistEmptyError()

    # v1.6: DOVIZ - borsapy direkt TRY cifti (capraz kur matematigi yok)
    if category == "DOVIZ":
        hist = _ld_fx_history(ticker, period)
        if hist is not None and not hist.empty and len(hist) >= 5:
            return hist
        # Yedek: yfinance USDTRY=X formati
        try:
            import yfinance as yf
            from data_pipeline import _format_yf_symbol
            _sym = _format_yf_symbol(ticker, category)
            _h = yf.Ticker(_sym).history(period=period, auto_adjust=True)
            if not _h.empty and len(_h) >= 5:
                return _h[["Open","High","Low","Close"]].dropna()
        except Exception:
            pass
        raise _HistEmptyError()

    # v1.6: MADEN - sadece TRY-direkt gram bazli (canlidoviz.com gercek zamanli)
    if category == "MADEN":
        hist = _ld_maden_history(ticker, period)
        if hist is not None and not hist.empty and len(hist) >= 5:
            return hist
        # v2.0.7.295 (12 Eylul 2026, Bahri'nin KESIN uyarisi - "bir
        # varligin TL fiyati yoksa USD fiyatini TL'ye cevirerek
        # kullanmak (capraz kur ile degerleme) cok onceden sistemden
        # KALDIRILDI - ons altin-su celiskisi tam da bunun neden
        # ekonomik olarak GECERSIZ oldugunu gosterir"): v2.0.7.294'TE
        # EKLENEN USDTRY CEVRIM MANTIGI TAMAMEN GERI ALINDI - bu, PROJE_
        # NOTLARI.md'nin "0. TEMEL ILKE" bolumunun DOGRUDAN IHLALIYDI
        # (Degerli Madenler icin zaten worker.py'de
        # `_MADEN_SENTETIK_CEVRIM_YASAK` seti olarak kod haline
        # getirilmis bir kuraldi - app.py'nin bu SEPARATE grafik-veri
        # yolunda ayni koruma EKSIKTI, simdi eklendi). yfinance yedegi
        # ARTIK HIC DENENMIYOR - gercek kaynak (canlidoviz) basarisiz
        # olursa durum durustce "veri yok" olarak birakiliyor.
        raise _HistEmptyError()

    # v1.6: KRIPTO - borsapy direkt TRY cifti (BtcTurk gercek zamanli)
    if category == "KRIPTO":
        hist = _ld_kripto_history(ticker, period)
        # v2.0.7.295 (12 Eylul 2026): v2.0.7.285'TE EKLENEN "yfinance'in
        # gercek araligi BtcTurk'ten daha uzunsa yfinance'i kullan"
        # mantigi TAMAMEN GERI ALINDI - bu da AYNI capraz-kur yasagini
        # ihlal ediyordu (yfinance'in USD verisini USDTRY ile
        # "zenginlestirerek" BtcTurk'un GERCEK ama daha KISA verisinin
        # yerine koyuyordu). Eger BtcTurk'un GERCEK verisi 30 gun gibi
        # kisa bir sureyse, bu ARTIK BIR HATA DEGIL - bu, o varligin
        # BtcTurk'te GERCEKTEN ne kadar surdur islem gordugunun DURUST
        # yansimasidir. yfinance/capraz-kur yedegi ARTIK HIC
        # DENENMIYOR.
        if hist is not None and not hist.empty and len(hist) >= 5:
            return hist
        raise _HistEmptyError()

    # v2.0.7.290 (12 Eylul 2026, Bahri'nin bulgusu - "daha once kaynak
    # cesitlendirme konusunu ele almistik, neden unutuyorsun?"): KESIN
    # BULGU - kodda v1.7'den beri bekleyen bir TODO vardi: "BIST -
    # simdilik yfinance (v1.7'de borsapy.Ticker'a gecilecek)". Doviz/
    # Maden/Kripto ZATEN borsapy'ye gecirilmisti (yukaridaki bloklar),
    # ama BIST bu gecisi HIC ALMAMISTI - yfinance'in BIST icin en son
    # gunun Open/High/Low/Close alanlarini bazen NaN birakmasi sorununun
    # KOK NEDENI buydu. `bp.Ticker(ticker).history()` gercek veriyle
    # test edildi: 11 Eylul'u EKSIKSIZ donduruyor (yfinance'in NaN
    # biraktigi TAM O GUN). Artik borsapy ONCE deneniyor, yfinance
    # SADECE yedek (borsapy basarisiz olursa).
    _bp_donemde_islem_yok = False
    try:
        import borsapy as bp
        _bp_hist = bp.Ticker(ticker).history(period=period, interval="1d")
        if _bp_hist is not None and not _bp_hist.empty and len(_bp_hist) >= 5:
            _bp_cols = ["Open", "High", "Low", "Close"]
            if "Volume" in _bp_hist.columns:
                _bp_cols.append("Volume")
            _bp_hist = _bp_hist[_bp_cols].dropna(subset=["Open","High","Low","Close"])
            # v2.0.7.433: borsapy period'u BAR SAYISI olarak uyguluyor ("1y"=365 bar=17 ay, seyrek islem goren
            # hissede yillar oncesi) - seri gercek takvim penceresine kirpilir. Pencerede hic bar yoksa hisse o
            # donemde islem gormemistir: Yahoo'ya DUSULMEZ (Yahoo bayat/sabit bar uretir), veri yok denir.
            _bp_tam = _bp_hist
            try:
                from fiyat_kaynagi import donem_kirp as _donem_kirp
                _bp_hist = _donem_kirp(_bp_hist, period)
            except Exception:
                _bp_hist = _bp_tam
            if _bp_hist.empty and not _bp_tam.empty:
                _bp_donemde_islem_yok = True       # asagida (try disinda) HistEmpty firlatilir
            elif len(_bp_hist) >= 5:
                return _bp_hist
    except Exception:
        pass
    if _bp_donemde_islem_yok:
        raise _HistEmptyError()

    # BIST - yfinance (borsapy basarisiz olursa yedek)
    from data_pipeline import _format_yf_symbol
    sym = _format_yf_symbol(ticker, category)
    if yf_symbol and yf_symbol.strip() and "=F" in str(yf_symbol):
        sym = yf_symbol.strip()

    try:
        import yfinance as yf
        h = yf.Ticker(sym).history(period=period, auto_adjust=True)
        if not h.empty and len(h) >= 5:
            # v2.0.3: Volume varsa ekle (hacim subplot icin)
            cols = ["Open", "High", "Low", "Close"]
            if "Volume" in h.columns:
                cols.append("Volume")
            return h[cols].dropna(subset=["Open","High","Low","Close"])
    except Exception:
        pass
    raise _HistEmptyError()


def get_hist(ticker, yf_symbol, category, period="1y"):
    """Ince, onbelleksiz sarmalayici: basarili sonucu _get_hist_cached'ten
    (5 dk onbellekli) dondurur; basarisizlik durumunda (istisna) bos
    DataFrame dondurur - bu sayede gecici bir veri kaynagi aksakligi
    onbellege takilip 5 dakika donup kalmaz, her cagrida yeniden denenir."""
    try:
        return _get_hist_cached(ticker, yf_symbol, category, period)
    except _HistEmptyError:
        return pd.DataFrame()

def calc_rsi(s,p=14):
    s=s.dropna()
    if len(s)<p+1: return 50.0
    d=s.diff(); g=d.where(d>0,0.0).rolling(p).mean()
    l=(-d.where(d<0,0.0)).rolling(p).mean()
    ll=l.iloc[-1]
    if ll==0: return 100.0
    return round(100-(100/(1+g.iloc[-1]/ll)),1)

def calc_macd(s):
    if len(s)<26: return 0.0,0.0
    m=s.ewm(span=12).mean()-s.ewm(span=26).mean()
    return round(float(m.iloc[-1]),4),round(float(m.ewm(span=9).mean().iloc[-1]),4)

# v2.0.7.132 (Bahri'nin bulgusu, TUPRS 83,0 vs 68,0 celiskisi): skor
# hesaplama mantigi (_teknik_alt_skor, _temel_alt_skor, optima_score,
# get_signal) paylasilan scoring.py modulune tasindi - artik hem app.py
# hem temettu_client.py AYNI, TEK kaynagi kullaniyor (temettu_client.py
# app.py'yi guvenle import edemezdi, bu yuzden CSV'den donmus deger
# kopyaliyordu - bkz. scoring.py'nin modul docstring'i).
from scoring import _teknik_alt_skor, _temel_alt_skor, optima_score, get_signal, optima_score_breakdown, sinyal_sinirla


def _skor_grubu(row) -> dict:
    """v2.0.7.441: skor fonksiyonlarina varligin volatilite karsilastirma grubu (kategori, fon turu).
    Volatilite puani artik kendi grubu icindeki sirasina gore verilir (scoring.vol_esikleri)."""
    try:
        if row is None:
            return {}
        _g = row.get if hasattr(row, "get") else (lambda k, d=None: d)
        _k = _g("Kategori")
        _a = _g("Fon_Akis") if str(_k) == "TEFAS" else None     # v2.0.7.442: fon para akisi (+5/-5/0)
        return {"kategori": _k, "tur": _g("Tur"), "akis": (None if _a is None or _a != _a else _a)}
    except Exception:
        return {}


# ══ BASLA: TEDBIR_SINYAL ═══════════════════════════════════════════════════════════════
# v2.0.7.371 (8 Ekim 2026, Bahri'nin bulgusu - DFI): tedbirli/islem kapali bir varlik tabloda
# "TUT IZLE", detayda "NET SAT" gosteriyordu. Kok neden: get_signal() skor<40 iken TRENDE bakar;
# tablo trendi bayat Ret1M isaretinden, detay ise gercek fiyat gecmisinden geliyordu. Ustelik
# islem kapali varlik icin "NET SAT" anlamsiz (satilamaz). Tum sinyal noktalari artik
# get_signal_row() kullanir: satirda Piyasa_Tedbiri varsa (load_universe isaretler) SKOR/TREND
# NE OLURSA OLSUN tedbirin etiketi gosterilir -> tablo = detay = birlesik sinyal, hep ayni.
# v2.0.7.380: tedbir/KAP/SINIRLI VERI mantigi ve etiket secimi ortak modulde (e-posta yollari da kullanir).
from uyari_katmani import (TEDBIR_SINIF as _TEDBIR_SINIF, tedbir_deger as _tedbir_deger,
                           veri_sinirli_mi as _veri_sinirli_mi, veri_sinirli_aciklama as _veri_sinirli_aciklama,
                           yas_kesinti_mi as _yas_kesinti_mi, yas_kesinti_aciklama as _yas_kesinti_aciklama,
                           deger_riski_mi as _deger_riski_mi, deger_riski_aciklama as _deger_riski_aciklama,
                           getiri_uyarisi_mi as _getiri_uyarisi_mi, getiri_uyarisi_aciklama as _getiri_uyarisi_aciklama,
                           get_signal_row, tablo_trendi as _tablo_trendi)


@st.cache_data(ttl=600, show_spinner=False)
def _msci_duyurulari_yukle():
    """v2.0.7.429: msci_izleme.py'nin arsivledigi Turkiye ile ilgili MSCI duyurulari (10 dk onbellek).
    Tablo/baglanti sorununda [] (serit yalniz elle ozetlenmis kayitlarla calisir)."""
    try:
        import db as _db
        return _db.get_msci_duyurulari(45)
    except Exception as _e:
        print(f"[piyasa-rejimi] msci duyurulari okunamadi: {_e}", flush=True)
        return []


def _piyasa_rejimi_goster(sayfa):
    """v2.0.7.426: Turkiye geneli piyasa rejimi bilgi seridi (ornegin MSCI dondurmasi). Skoru DEGISTIRMEZ.
    Kayitlar piyasa_rejimi.REJIMLER'de; hata olursa sayfa etkilenmez."""
    try:
        import html as _html
        from piyasa_rejimi import aktif_rejimler, otomatik_rejimler
        _kayitlar = list(aktif_rejimler(sayfa))
        try:
            _kayitlar += otomatik_rejimler(_msci_duyurulari_yukle(), sayfa)
        except Exception as _e2:
            print(f"[piyasa-rejimi] otomatik MSCI seridi atlandi: {_e2}", flush=True)
        for _r in _kayitlar:
            st.markdown(
                '<div style="display:flex;align-items:flex-start;gap:12px;border:2px solid #1f4e79;'
                'border-left:10px solid #1f4e79;background:#dbeafe;padding:12px 16px;border-radius:8px;'
                'margin:8px 0 6px 0;color:#0f2a4a;">'
                '<div class="kap-rozet" style="background:#1f4e79;font-weight:800;font-size:13px;'
                'letter-spacing:0.5px;padding:4px 10px;border-radius:6px;white-space:nowrap;">'
                f'<span>{_html.escape(_r["rozet"])}</span></div>'
                '<div style="font-size:15px;line-height:1.45;">'
                f'<b>{_html.escape(_r["baslik"])}</b><br>{_html.escape(_r["ozet"])}'
                '</div></div>',
                unsafe_allow_html=True)
            with st.expander("Ayrıntı ve kaynaklar"):
                for _m in _r.get("ayrinti", []):
                    st.markdown(f"- {_m}")
                for _ad, _url in _r.get("kaynaklar", []):
                    st.markdown(f"[{_ad}]({_url})")
    except Exception as _e:
        print(f"[piyasa-rejimi] serit gosterilemedi: {_e}", flush=True)


def _tedbir_serit_goster(row):
    """Detay basliginin altinda tedbir/KAP seridi (hicbiri yoksa hicbir sey cizmez).
    v2.0.7.373: KAP etiketleri ayni seride; etiketsiz KAP bilgisi (geri alim, bedelsiz...) mavi bilgi seridi."""
    import html as _html
    t = _tedbir_deger(row)
    try:
        acik = row.get("Tedbir_Aciklama") if row is not None else ""
        bilgi = row.get("KAP_Bilgi") if row is not None else ""
    except Exception:
        acik, bilgi = "", ""
    acik = acik if isinstance(acik, str) else ""
    bilgi = bilgi if isinstance(bilgi, str) else ""
    if t:
        renk = SIG_COLORS.get(_TEDBIR_SINIF[t], "#444")
        st.markdown(
            f'<div style="border-left:6px solid {renk};background:#f7f7fa;padding:10px 14px;'
            f'border-radius:6px;margin:6px 0 10px 0;color:#1b2a4a;">'
            f'<b style="color:{renk};">{_html.escape(t)}</b> &nbsp;{_html.escape(acik)}</div>',
            unsafe_allow_html=True)
    if _veri_sinirli_mi(row):
        # v2.0.7.378: 260 islem gunu altindaki BIST hissesi - amber uyari seridi (tedbir/KAP ile birlikte gorunebilir)
        st.markdown(
            '<div style="display:flex;align-items:flex-start;gap:12px;border:2px solid #b45309;'
            'border-left:10px solid #b45309;background:#fef3c7;padding:12px 16px;border-radius:8px;'
            'margin:8px 0 14px 0;color:#5a2d02;">'
            '<div class="uyari-rozet" style="background:#b45309;font-weight:800;font-size:13px;'
            'letter-spacing:0.5px;padding:4px 10px;border-radius:6px;white-space:nowrap;">'
            '<span>SINIRLI VERİ</span></div>'
            f'<div style="font-size:15px;font-weight:600;line-height:1.4;">{_html.escape(_veri_sinirli_aciklama(row))}'
            '</div></div>',
            unsafe_allow_html=True)
    if _yas_kesinti_mi(row):
        # v2.0.7.415: 1-3 yillik varlik - skor kademeli eksildi (AL siniri yok); sade, daha az baskin amber serit
        st.markdown(
            '<div style="display:flex;align-items:flex-start;gap:12px;border:1px solid #b45309;'
            'border-left:8px solid #b45309;background:#fffbeb;padding:10px 14px;border-radius:8px;'
            'margin:8px 0 12px 0;color:#5a2d02;">'
            '<div class="uyari-rozet" style="background:#b45309;font-weight:800;font-size:12px;'
            'letter-spacing:0.5px;padding:3px 9px;border-radius:6px;white-space:nowrap;">'
            '<span>YAŞ KESİNTİSİ</span></div>'
            f'<div style="font-size:14px;font-weight:600;line-height:1.4;">{_html.escape(_yas_kesinti_aciklama(row))}'
            '</div></div>',
            unsafe_allow_html=True)
    if _deger_riski_mi(row):
        # v2.0.7.420: PD/DD erken uyarisi (skor kademeli eksildi) - turuncu-kirmizi serit, risk isareti (kesin hukum degil)
        st.markdown(
            '<div style="display:flex;align-items:flex-start;gap:12px;border:2px solid #b91c1c;'
            'border-left:10px solid #b91c1c;background:#fef2f2;padding:12px 16px;border-radius:8px;'
            'margin:8px 0 14px 0;color:#5f1313;">'
            '<div class="uyari-rozet" style="background:#b91c1c;font-weight:800;font-size:13px;'
            'letter-spacing:0.5px;padding:4px 10px;border-radius:6px;white-space:nowrap;">'
            '<span>DEĞERLEME RİSKİ</span></div>'
            f'<div style="font-size:15px;font-weight:600;line-height:1.4;">{_html.escape(_deger_riski_aciklama(row))}'
            '</div></div>',
            unsafe_allow_html=True)
    if _getiri_uyarisi_mi(row):
        # v2.0.7.420: fon - tur medyaninin cok ustunde 1 aylik getiri; yalniz uyari, skor degismez
        st.markdown(
            '<div style="display:flex;align-items:flex-start;gap:12px;border:1px solid #b45309;'
            'border-left:8px solid #b45309;background:#fffbeb;padding:10px 14px;border-radius:8px;'
            'margin:8px 0 12px 0;color:#5a2d02;">'
            '<div class="uyari-rozet" style="background:#b45309;font-weight:800;font-size:12px;'
            'letter-spacing:0.5px;padding:3px 9px;border-radius:6px;white-space:nowrap;">'
            '<span>AŞIRI GETİRİ</span></div>'
            f'<div style="font-size:14px;font-weight:600;line-height:1.4;">{_html.escape(_getiri_uyarisi_aciklama(row))}'
            '</div></div>',
            unsafe_allow_html=True)
    if bilgi:
        # v2.0.7.375 (Bahri'nin talebi): KAP BILGI seridi belirginlestirildi - koyu rozet, kalin 16px metin,
        # 2px cerceve + 10px sol serit. Hala uyari (kirmizi/turuncu) renklerinden farkli: mavi = bilgi.
        st.markdown(
            '<div style="display:flex;align-items:flex-start;gap:12px;border:2px solid #1f4e79;'
            'border-left:10px solid #1f4e79;background:#dbeafe;padding:12px 16px;border-radius:8px;'
            'margin:8px 0 14px 0;color:#0f2a4a;">'
            '<div class="kap-rozet" style="background:#1f4e79;font-weight:800;font-size:13px;'
            'letter-spacing:0.5px;padding:4px 10px;border-radius:6px;white-space:nowrap;">'
            '<span>KAP BİLGİ</span></div>'
            f'<div><div style="font-size:16px;font-weight:700;line-height:1.35;">{_html.escape(bilgi)}</div>'
            '<div style="font-size:13px;margin-top:4px;color:#27476b;">'
            'Bu bildirim tek başına risk sayılmaz; skor ve sinyal değişmedi.</div></div></div>',
            unsafe_allow_html=True)


# v2.0.7.376 (Bahri'nin talebi): Halka Arz (XHARZ) ve Temettu tablolarinda da tedbir/KAP uyarisi gorunsun.
# Skor zaten load_universe'ten (KAP carpani uygulanmis) geliyor; eksik olan ETIKET + aciklamaydi.
def _uyari_haritasi(df_uni_):
    """{TICKER: (etiket, aciklama)}: Piyasa_Tedbiri etiketi olanlar (SPK tedbiri / KAP UYARISI / KAP DİKKAT /
    İŞLEME KAPALI) + yalniz KAP_Bilgi'si olanlar ('KAP BİLGİ')."""
    harita = {}
    try:
        if df_uni_ is None or df_uni_.empty or "Ticker" not in df_uni_.columns:
            return harita
        for _, r in df_uni_.iterrows():
            t = _tedbir_deger(r)
            if t:
                acik = r.get("Tedbir_Aciklama")
                harita[str(r["Ticker"]).upper()] = (t, acik if isinstance(acik, str) else "")
                continue
            bilgi = r.get("KAP_Bilgi") if "KAP_Bilgi" in df_uni_.columns else ""
            if isinstance(bilgi, str) and bilgi:
                harita[str(r["Ticker"]).upper()] = ("KAP BİLGİ", bilgi)
                continue
            if _veri_sinirli_mi(r):
                harita[str(r["Ticker"]).upper()] = ("SINIRLI VERİ", _veri_sinirli_aciklama(r))
    except Exception:
        return {}
    return harita


def _uyari_rozet_html(etiket, aciklama=""):
    """Tablo hucresi icin renkli rozet (beyaz yazi, uygulamanin '.block-container span' kuralini !important ile ezer)."""
    import html as _html
    if not etiket:
        return "—"
    if etiket == "KAP BİLGİ":
        renk = "#1f4e79"
    elif etiket == "SINIRLI VERİ":
        renk = "#b45309"
    else:
        renk = SIG_COLORS.get(_TEDBIR_SINIF.get(etiket, ""), "#444")
    return (f'<span class="uyari-rozet" title="{_html.escape(aciklama or "")}" style="background:{renk};'
            f'padding:4px 9px;border-radius:12px;font-size:12px;font-weight:700;display:inline-block;'
            f'white-space:nowrap;">{_html.escape(etiket)}</span>')


# v2.0.7.406 (Bahri'nin talebi): Arz Fiyati renklendirmesi iki Halka Arz tablosunda (Yaklasan + XHARZ) ORTAK ve
# altindaki "Nasil okunur" notu belirgin kutu. Kural (yeni degil, 2.0.4.x'ten beri ayni): Arz Fiyati, Graham Degeri
# ile Carpan Bazli Degerin alt-ust sinirina gore konumlanir.
ARZ_RENKLER = {"alt": "#e6f4ea", "icinde": "#fff8e1", "ust": "#fdeaea"}


def arz_konumu(arz, graham, carpan):
    """Arz Fiyati'nin Graham/Carpan degerlerine gore konumu: 'alt' (her ikisinin de altinda), 'icinde' (ikisinin
    arasinda), 'ust' (ikisinin de ustunde) ya da None (Arz Fiyati yok ya da iki degerden hicbiri yok).
    Yalniz BIR deger varsa alt=ust=o deger: altindaysa 'alt', ustundeyse 'ust', tam esitse 'icinde'."""
    def _gecerli(v):
        try:
            return v is not None and not pd.isna(v)
        except Exception:
            return False
    degerler = [float(v) for v in (graham, carpan) if _gecerli(v)]
    if not degerler or not _gecerli(arz):
        return None
    alt, ust = min(degerler), max(degerler)
    arz = float(arz)
    if arz < alt:
        return "alt"
    if arz > ust:
        return "ust"
    return "icinde"


def halka_arz_nasil_okunur_html(ek_html=""):
    """Halka Arz tablolarinin altindaki belirgin aciklama kutusu (renk anlami + Graham/Carpan yontemi + sinirlar)."""
    def _chip(anahtar, etiket):
        return (f'<span style="display:inline-block;background:{ARZ_RENKLER[anahtar]};border:1px solid #9aa5b1;'
                f'border-radius:4px;padding:1px 10px;font-weight:700;color:#1a1a1a;">{etiket}</span>')
    return (
        '<div style="border:2px solid #0d2b4e;border-left:10px solid #0d2b4e;background:#f1f6fb;border-radius:8px;'
        'padding:14px 18px;margin:12px 0 8px 0;color:#1a1a1a;font-size:15px;line-height:1.55;">'
        '<div style="font-weight:800;font-size:17px;color:#0d2b4e;margin-bottom:6px;">Nasıl okunur: Arz Fiyatı değerlendirmesi</div>'
        '<div style="margin-bottom:8px;"><b>Arz Fiyatı</b> hücresinin rengi, arz fiyatını tablodaki iki hesaplanmış sayıyla '
        'karşılaştırır: <b>Graham Değeri</b> ve <b>Çarpan Bazlı Değer</b>. Bu iki sayı, şirketin hisse başına değerinin '
        'TrendSurf Optima tarafından yapılmış iki ayrı tahminidir. Karşılaştırılan borsadaki güncel fiyat değil, '
        'aracı kurumun belirlediği <b>Arz Fiyatı</b>\'dır.</div>'
        '<ul style="margin:0 0 8px 20px;padding:0;">'
        f'<li>{_chip("alt", "Yeşil")} Arz Fiyatı, <b>Graham Değeri\'nden de Çarpan Bazlı Değer\'den de düşük</b>. '
        'Yani iki hesaba göre de şirket arz fiyatından daha değerli görünüyor; arz fiyatı görece <b>ucuz</b>.</li>'
        f'<li style="margin-top:4px;">{_chip("icinde", "Sarı")} Arz Fiyatı, <b>Graham Değeri ile Çarpan Bazlı Değer\'in '
        'arasında</b> (ikisinden küçük olandan yüksek, büyük olandan düşük; birine eşit olması da buraya girer). '
        'İki hesap birbirinden farklı sonuç verdiği için net bir yorum çıkmıyor.</li>'
        f'<li style="margin-top:4px;">{_chip("ust", "Kırmızı")} Arz Fiyatı, <b>Graham Değeri\'nden de Çarpan Bazlı '
        'Değer\'den de yüksek</b>. Yani iki hesaba göre de şirket arz fiyatından daha az değerli görünüyor; arz fiyatı '
        'görece <b>pahalı</b>.</li>'
        '<li style="margin-top:4px;"><b>Renksiz</b> hücre: Arz Fiyatı yok ya da Graham Değeri ile Çarpan Bazlı Değer\'in '
        'ikisi de hesaplanamadı. Yalnız biri hesaplanabildiyse Arz Fiyatı sadece onunla kıyaslanır (düşükse yeşil, '
        'yüksekse kırmızı).</li>'
        '</ul>'
        '<div style="background:#ffffff;border:1px solid #c9d3de;border-radius:6px;padding:8px 12px;margin:0 0 8px 0;">'
        '<b>Örnek:</b> Graham Değeri 20 TL, Çarpan Bazlı Değer 30 TL olsun. Arz Fiyatı 15 TL ise '
        f'{_chip("alt", "Yeşil")} (ikisinden de düşük), 25 TL ise {_chip("icinde", "Sarı")} (20 ile 30 arasında), '
        f'35 TL ise {_chip("ust", "Kırmızı")} (ikisinden de yüksek) görünür.</div>'
        '<div style="font-weight:700;margin-top:6px;">İki değer nasıl hesaplanır</div>'
        '<ul style="margin:2px 0 8px 20px;padding:0;">'
        '<li><b>Graham Değeri</b> (muhafazakar taban değer): √(22,5 × hisse başı kâr × hisse başı özkaynak).</li>'
        '<li style="margin-top:4px;"><b>Çarpan Bazlı Değer</b>: şirket EBITDA\'sı × sektör medyan çarpanı, '
        'net borç düşülür, hisse sayısına bölünür.</li>'
        '</ul>'
        '<div style="background:#fff3cd;border:1px solid #e0b84a;border-radius:6px;padding:8px 12px;margin:8px 0;">'
        '<b>Uyarı:</b> Bu bir alım tavsiyesi ya da "bu fiyatın altından al" önerisi değildir. Renk, yalnızca '
        'modellerin arz fiyatıyla karşılaştırmasıdır; iki model de kendi varsayımlarına bağlıdır ve gerçek değeri '
        'garanti etmez. Kâr veya özkaynak negatifse ya da Fiyat Tespit Raporu\'nun biçimi izin vermiyorsa Graham hesaplanamaz ve hücre boş kalır.</div>'
        + (f'<div style="margin-top:6px;">{ek_html}</div>' if ek_html else "") +
        '</div>')


# v2.0.7.403 (Bahri'nin talebi): Halka Arz XHARZ tablosu st.dataframe'den ozel HTML tabloya cevrildi - baslik
# metni iki satira bolunebilir, sirket adi sutunu yok (adi ticker hucresinin ustune gelince gorunur), sutun
# genislikleri sabit yuzde (table-layout:fixed) -> yatay kaydirma gerekmez; yalniz dikey kaydirma (sabit baslik).
_XH_SUTUNLAR = [
    # (alan, baslik (iki satir icin <br>), genislik %, hizalama, tur)
    ("Ticker", "Hisse<br>Kodu", 7, "left", "ticker"),
    ("Son_Fiyat", "Fiyat<br>(₺)", 8, "right", "num4"),
    ("RSI", "RSI<br>(14)", 5, "right", "num1"),
    ("Ret1M", "1 Aylık<br>Getiri (%)", 7, "right", "num2"),
    ("Optima_Skor", "Optima<br>Skor", 6, "right", "num1"),
    ("Arz_Fiyati", "Arz<br>Fiyatı (₺)", 7, "right", "num2"),
    ("Iskonto_Orani", "İskonto<br>(%)", 6, "right", "num2"),
    ("Graham_Degeri", "Graham<br>Değeri (₺)", 8, "right", "num2"),
    ("Carpan_Bazli_Deger", "Çarpan Bazlı<br>Değer (₺)", 9, "right", "num2"),
    ("Uyari", "Uyarı", 17, "left", "uyari"),
    ("Fiyat_Tespit_URL", "Fiyat Tespit<br>Raporu", 10, "center", "link:Rapor"),
    ("KAP_URL", "KAP<br>Bildirimi", 10, "center", "link:Görüntüle"),
]
_XH_BASLIK_IPUCU = {
    "Arz_Fiyati": "KAP Fiyat Tespit Raporu'ndan; bulunamazsa boş",
    "Iskonto_Orani": "Halka arz iskontosu; bulunamazsa boş",
    "Graham_Degeri": "Bağımsız, muhafazakar taban değer: √(22,5 × hisse başı kâr × hisse başı özkaynak); hesaplanamadıysa boş",
    "Carpan_Bazli_Deger": "EBITDA × sektör medyan çarpanı, net borç düşülüp hisse sayısına bölünür; hesaplanamadıysa boş",
    "Uyari": "SPK tedbiri / KAP uyarısı (KAP UYARISI, KAP DİKKAT, İŞLEME KAPALI...) veya KAP BİLGİ (geri alım vb.)",
}


def _xharz_tablo_html(df):
    """XHARZ tablosu -> HTML (iki satirli basliklar, sirket adi sutunu yok, yatay kaydirma yok)."""
    import html as _h
    sutunlar = [c for c in _XH_SUTUNLAR if c[0] in df.columns]

    def _bos(v):
        return v is None or (isinstance(v, float) and pd.isna(v)) or str(v) == ""

    thead = "".join(
        f'<th style="width:{w}%;" title="{_h.escape(_XH_BASLIK_IPUCU.get(alan, ""))}">{baslik}</th>'
        for alan, baslik, w, _al, _t in sutunlar)
    satirlar = []
    for _, r in df.iterrows():
        hucreler = []
        for alan, _b, _w, hiza, tur in sutunlar:
            v = r.get(alan)
            arz_stil, arz_ipucu = "", ""
            if tur == "ticker":
                ad = _h.escape(str(r.get("Şirket", "") or ""))
                dis = str(r.get("Durum", "") or "").startswith("XHARZ dışı")
                yildiz = '<sup title="XHARZ listesine henüz alınmamış, işlem gören yeni halka arz">*</sup>' if dis else ""
                ic = f'<span title="{ad}"><b>{_h.escape(str(v or ""))}</b>{yildiz}</span>'
            elif tur.startswith("num"):
                _dec = int(tur[3:])
                if _dec == 4 and not _bos(v) and abs(float(v)) >= 10000:
                    _dec = 2  # cok buyuk fiyatlar (orn. 4.950.000,00) sutuna sigsin
                ic = "" if _bos(v) else fmt_tr(float(v), _dec)
                if alan == "Arz_Fiyati":
                    _k = arz_konumu(v, r.get("Graham_Degeri"), r.get("Carpan_Bazli_Deger"))
                    if _k:
                        arz_stil = f"background-color:{ARZ_RENKLER[_k]};font-weight:700;"
                        _g, _c = r.get("Graham_Degeri"), r.get("Carpan_Bazli_Deger")
                        _yaz = {"alt": "ikisinden de düşük (yeşil)", "icinde": "ikisinin arasında (sarı)",
                                "ust": "ikisinden de yüksek (kırmızı)"}[_k]
                        arz_ipucu = ("Graham " + ("yok" if _bos(_g) else fmt_tr(float(_g), 2)) + " TL, Çarpan Bazlı "
                                     + ("yok" if _bos(_c) else fmt_tr(float(_c), 2)) + " TL: Arz Fiyatı " + _yaz)
            elif tur == "uyari":
                t = "" if _bos(v) else str(v)
                renk = ""
                if t:
                    tu = t.upper()
                    if "DİKKAT" in tu or "DIKKAT" in tu:
                        renk = "color:#b45309;font-weight:700;"
                    elif "BİLGİ" in tu or "BILGI" in tu:
                        renk = "color:#1f4e79;font-weight:600;"
                    else:
                        renk = "color:#8e1b10;font-weight:700;"
                ic = f'<span style="{renk}">{_h.escape(t)}</span>'
            else:  # link
                etiket = tur.split(":", 1)[1]
                ic = (f'<a href="{_h.escape(str(v))}" target="_blank" rel="noopener">{etiket}</a>'
                      if isinstance(v, str) and v.startswith("http") else "")
            sinif = ' class="xh-uyari"' if tur == "uyari" else ""
            _tt = f' title="{_h.escape(arz_ipucu)}"' if arz_ipucu else ""
            hucreler.append(f'<td{sinif}{_tt} style="text-align:{hiza};{arz_stil}">{ic}</td>')
        satirlar.append("<tr>" + "".join(hucreler) + "</tr>")
    css = """
    <style>
    .xh-wrap { width:100%; max-height:640px; overflow-y:auto; overflow-x:hidden; border:1px solid #e3e7ec; border-radius:6px; }
    table.xh-tablo { width:100%; border-collapse:collapse; table-layout:fixed; font-size:13.5px; }
    table.xh-tablo th { position:sticky; top:0; z-index:1; background:#0d2b4e; color:#fff; text-align:center; padding:8px 4px;
                        font-weight:600; font-size:12.5px; line-height:1.3; white-space:normal; }
    table.xh-tablo td { padding:7px 6px; border-bottom:1px solid #e3e7ec; color:#1a1a1a; line-height:1.35; white-space:nowrap; }
    table.xh-tablo td.xh-uyari { white-space:normal; word-wrap:break-word; }
    table.xh-tablo tr:nth-child(even) td { background:#f7f9fb; }
    /* Telefon/dar ekran: 12 sutun fiziksel olarak sigmaz; yalniz burada yatay kaydirma acilir (masaustunde yok). */
    @media (max-width: 820px) {
        .xh-wrap { overflow-x:auto; }
        table.xh-tablo { min-width:720px; font-size:12px; }
        table.xh-tablo th { font-size:11px; padding:6px 3px; }
        table.xh-tablo td { padding:5px 4px; }
    }
    </style>"""
    return (css + '<div class="xh-wrap"><table class="xh-tablo"><thead><tr>' + thead + "</tr></thead><tbody>"
            + "".join(satirlar) + "</tbody></table></div>")


def _uyari_ozeti_goster(tickerlar, harita, sinirli_goster=True):
    """Tablo ustunde ozet: gorunen hisselerden uyarisi olanlari listeler. Hic yoksa hicbir sey cizmez.
    v2.0.7.401: sinirli_goster=False -> "Sinirli veri" seridi cizilmez (Halka Arz sayfasi: orada hisselerin
    cogu zaten yenidir, genc varlik kurali o sayfada uygulanmaz)."""
    import html as _html
    uyarili, bilgili, sinirli = [], [], []
    for t in tickerlar:
        v = harita.get(str(t).upper())
        if not v:
            continue
        if v[0] == "SINIRLI VERİ":
            sinirli.append(str(t).upper())
        else:
            (bilgili if v[0] == "KAP BİLGİ" else uyarili).append((str(t).upper(), v[0], v[1]))
    if uyarili:
        satirlar = "".join(
            f'<li><b>{_html.escape(t)}</b> — {_html.escape(e)}: {_html.escape(a)}</li>' for t, e, a in uyarili)
        st.markdown(
            '<div style="border:2px solid #8e1b10;border-left:10px solid #8e1b10;background:#fdecea;'
            'padding:10px 16px;border-radius:8px;margin:8px 0 12px 0;color:#5a1109;">'
            f'<div style="font-weight:800;font-size:15px;">Bu listede piyasa tedbiri / KAP uyarısı olan {len(uyarili)} hisse var</div>'
            f'<ul style="margin:6px 0 0 18px;font-size:14px;">{satirlar}</ul></div>',
            unsafe_allow_html=True)
    if bilgili:
        st.markdown(
            '<div style="border:2px solid #1f4e79;border-left:10px solid #1f4e79;background:#dbeafe;'
            'padding:8px 16px;border-radius:8px;margin:6px 0 12px 0;color:#0f2a4a;font-size:14px;font-weight:600;">'
            f'KAP bilgi notu olan {len(bilgili)} hisse: '
            + _html.escape(", ".join(t for t, _, _ in bilgili)) +
            ' (geri alım vb.; tek başına risk sayılmaz)</div>',
            unsafe_allow_html=True)
    if sinirli and sinirli_goster:
        gosterilen = ", ".join(sinirli[:15]) + (f" ve {len(sinirli) - 15} diğeri" if len(sinirli) > 15 else "")
        st.markdown(
            '<div style="border:2px solid #b45309;border-left:10px solid #b45309;background:#fef3c7;'
            'padding:8px 16px;border-radius:8px;margin:6px 0 12px 0;color:#5a2d02;font-size:14px;font-weight:600;">'
            f'Sınırlı veri: {len(sinirli)} hissenin fiyat geçmişi 260 işlem gününden kısa '
            f'({_html.escape(gosterilen)}). Bu hisseler için AL sinyali üretilmez; en fazla TUT verilir.</div>',
            unsafe_allow_html=True)
# ══ BITIS: TEDBIR_SINYAL ═══════════════════════════════════════════════════════════════


def _render_skor_pasta_grafigi(d, row, key_prefix="det"):
    """v2.0.7.144 (Bahri'nin talebi, 18 Ağustos 2026): "Optima Skor'u
    oluşturan unsurları pasta grafik olarak görebilmek istiyorum, her
    varlık sayfasının en başındaki devasa boşluğa oturtabiliriz" -
    scoring.optima_score_breakdown() ile TUTARLI (aynı RSI/Ret1M/Vol/
    PB/PE/DY girdilerinden, aynı bileşenler - toplamı gösterilen Optima
    Skor'a eşittir, ayrı bir hesaplama yolu YOK).

    Üç ayrı Detay bloğunda (Ana Sayfa, Portföyüm, Kategori sayfaları)
    ORTAK kullanılıyor - tek kaynak, üç kopya yok.

    d: enrich()'in döndürdüğü dict (rsi/ret1m/vol içerir)
    row: PB/PE/DY (varsa) içeren pandas Series (df_uni satırı)."""
    try:
        _pb, _pe, _dy = row.get("PB"), row.get("PE"), row.get("DY")
        _has_fund = any(
            v is not None and str(v) != "nan" and float(v or 0) > 0
            for v in (_pb, _pe, _dy)
        )
        _parcalar = optima_score_breakdown(
            float(d.get("rsi", 50)), float(d.get("ret1m", 0)),
            vol=float(d.get("vol", 30)), has_fundamental=_has_fund,
            pb=_pb, pe=_pe, dy=_dy, **_skor_grubu(row))
        _parcalar = {k: v for k, v in _parcalar.items() if v > 0}
        if not _parcalar:
            st.caption("Skor bileşimi için yeterli veri yok.")
            return
        import plotly.graph_objects as go
        _renkler_pasta = {
            "RSI Bölgesi": "#1d4ed8", "Momentum": "#15803d", "Volatilite": "#b45309",
            "F/K": "#7e22ce", "PD/DD": "#a21caf", "Temettü Verimi": "#0e7490",
        }
        fig = go.Figure(data=[go.Pie(
            labels=list(_parcalar.keys()), values=list(_parcalar.values()),
            marker=dict(colors=[_renkler_pasta.get(k, "#6b7280") for k in _parcalar.keys()],
                       line=dict(color="white", width=2)),
            hole=0.45, textinfo="label+percent", textposition="outside",
            hovertemplate="<b>%{label}</b>: %{value:.1f} puan<extra></extra>",
        )])
        fig.update_layout(
            height=300, margin=dict(l=10, r=10, t=35, b=10),
            showlegend=False,
            title=dict(text="Optima Skor Bileşimi", font=dict(size=13, color="#1b2a4a"), x=0.5),
            paper_bgcolor="white",
            annotations=[dict(text=f"<b>{fmt_tr(sum(_parcalar.values()),1)}</b>",
                              x=0.5, y=0.5, font=dict(size=20, color="#1b2a4a"),
                              showarrow=False)],
        )
        st.plotly_chart(fig, use_container_width=True, key=f"pasta_{key_prefix}_{row.get('Ticker','')}")
    except Exception as _pasta_err:
        st.caption(f"Skor bileşimi grafiği yüklenemedi: {_pasta_err}")



def _csv_alan(row, kolon):
    """CSV satirindan (worker.py'nin dondurulmus/toplu snapshot'i) bir
    sayisal alani guvenle okur - kolon yoksa veya NaN ise None doner.
    v2.0.7.105'te eklendi: bkz. asagidaki 3 Detay blogundaki ayni not."""
    try:
        v = row.get(kolon)
        if v is None:
            return None
        v = float(v)
        return None if v != v else v  # NaN kontrolu
    except Exception:
        return None

def enrich(row, period="1y", pre_fetched_hist=None):
    """
    Varlık analizi.
    TUTARLILIK KURALI: Optima Skoru ve sinyal HER ZAMAN CSV'deki
    (worker.py'nin yazdığı) RSI / Ret1M / Vol değerlerinden hesaplanır —
    optimizasyon tablosuyla birebir aynı.
    Grafik ve güncel teknik görünüm (MA20 trendi, MACD) histten gelir.

    v2.0.3: Hacim trendi analizi (BIST/KRIPTO icin).
    Hacim azalirken fiyat yukseliyorsa zayif onay -> skor cezasi.
    Hacim artiyor + fiyat yukseliyorsa saglikli yukselis -> skor primi.

    v2.0.7.347 (3 Ekim 2026, Bahri'nin bulgusu - TEFAS Detay sayfasinda
    "olumcul bekleme suresi", banner (Trend/MACD) ile grafigin birbiriyle
    TUTARSIZ gorundugu, BAG gibi fonlarin HALA eski/yanlis gorunmesi):
    KESIN KOK NEDEN - cagiran kod (Portfoyum/Ana Sayfa/Kategori detay
    panelleri) bu fonksiyonu KULLANICININ SECTIGI periyotla (orn. "3mo")
    cagiriyordu, SONRA grafigi cizmek icin AYRICA, BAGIMSIZ bir "5y"
    get_hist() cagrisi daha yapiyordu - yani AYNI ticker icin SAYFA
    BASINA IKI AYRI pytefas cagrisi oluyordu: biri bu fonksiyonun
    icinde (banner/skor icin), biri disarida (grafik icin). Bu hem
    bekleme suresini/hiz siniri riskini IKIYE KATLIYOR hem de banner ile
    grafigin FARKLI fetch'lerden (biri basarili biri sentetik fallback'e
    dusmus olabilir) gelmesine, yani TUTARSIZ gorunmesine yol aciyordu.
    `pre_fetched_hist` parametresi, cagiran taraf ZATEN "5y" veriyi
    cekmisse bunu BURAYA da gecirip IKINCI fetch'i tamamen ONLEMEK icin
    eklendi - None ise (butun eski cagri yerleri) davranis AYNEN eskisi
    gibi devam eder. Ayrica BONUS duzeltme: "52 Hafta Yuksek/Dusuk" ve
    "Max Drawdown" hesaplari asagida 252 gunluk pencere BEKLIYOR - eskiden
    "3mo" (~68 gun) hist ile bu HICBIR ZAMAN dolmuyordu (sessizce TUM
    mevcut 68 gune geriliyordu, gercek bir "52 hafta" DEGILDI) - 5y
    hist ile artik GERCEKTEN dogru hesaplaniyor.
    """
    t=str(row["Ticker"]); cat=str(row["Kategori"]); yfs=str(row.get("YF_Symbol",""))
    # CSV verileri — skorun TEK kaynağı (ham)
    csv_rsi   = float(row.get("RSI",50))
    csv_ret1m = float(row.get("Ret1M",0))
    csv_vol   = float(row.get("Vol",30) or 30)
    base_score = optima_score(csv_rsi, csv_ret1m, csv_vol, **_skor_grubu(row))

    hist = pre_fetched_hist if pre_fetched_hist is not None else get_hist(t,yfs,cat,period)
    trend,ret3m,macd_v,macd_s="YUKSELIS" if csv_ret1m>=0 else "DUSUS",0.0,0.0,0.0
    live_rsi, live_vol = csv_rsi, csv_vol

    # v2.0.3: Hacim trendi
    vol_trend = "YOK"   # YOK / ARTIYOR / AZALIYOR / NORMAL
    vol_ratio = 0.0     # son5gun_ort / son20gun_ort
    score_adj = 0       # skor duzeltmesi (+/- puan)

    # v2.0.3.2: 52H, MA50, Max Drawdown
    week52_high = None
    week52_low = None
    week52_pct = None      # su anki fiyat 52H Yuksek'e yakinlik yuzdesi (0-100)
    ma50_val = None
    max_dd = None          # son 1Y maksimum drawdown yuzdesi (negatif sayi)
    dd_adj = 0             # Max DD icin skor cezasi

    _ma20_oran = None   # v2.0.7.444
    if not hist.empty:
        pr=hist["Close"].dropna() if "Close" in hist.columns else hist.iloc[:,0].dropna()
        live_rsi=calc_rsi(pr); last=float(pr.iloc[-1])
        ma20=float(pr.rolling(20).mean().iloc[-1]) if len(pr)>=20 else last
        if len(pr) >= 20 and ma20 > 0:
            _ma20_oran = round(last / ma20, 4)
        trend="YUKSELIS" if last>=ma20 else "DUSUS"
        ret3m=round((last/float(pr.iloc[-66])-1)*100,2) if len(pr)>=66 else 0.0
        live_vol=round(float(pr.pct_change().std()*np.sqrt(252)*100),1) if len(pr)>5 else csv_vol
        macd_v,macd_s=calc_macd(pr)

        # v2.0.3.2: MA50
        if len(pr)>=50:
            ma50_val = float(pr.rolling(50).mean().iloc[-1])

        # v2.0.3.2: 52H Yuksek / Dusuk (son 252 gun, yoksa tum data)
        win = pr.tail(252) if len(pr) >= 252 else pr
        if len(win) >= 20:
            week52_high = float(win.max())
            week52_low  = float(win.min())
            _spread = week52_high - week52_low
            if _spread > 0:
                # Su anki fiyatin 52H aralıgındaki konumu (0=dip, 100=tepe)
                week52_pct = round((last - week52_low) / _spread * 100, 1)

        # v2.0.3.2: Maksimum Drawdown (son 252 gun)
        if len(win) >= 20:
            cummax = win.cummax()
            dd_series = (win - cummax) / cummax * 100
            max_dd = round(float(dd_series.min()), 1)
            # Skor cezasi (Cevap B = B2)
            if max_dd < -70:
                dd_adj = -7
            elif max_dd < -50:
                dd_adj = -3
            else:
                dd_adj = 0

        # v2.0.3: Hacim trendi analizi
        if "Volume" in hist.columns and len(hist) >= 20:
            vol_series = hist["Volume"].fillna(0)
            if vol_series.sum() > 0:
                last5_avg = float(vol_series.tail(5).mean())
                last20_avg = float(vol_series.tail(20).mean())
                if last20_avg > 0:
                    vol_ratio = last5_avg / last20_avg
                    if vol_ratio >= 1.2:
                        vol_trend = "ARTIYOR"
                    elif vol_ratio <= 0.8:
                        vol_trend = "AZALIYOR"
                    else:
                        vol_trend = "NORMAL"

                    # v2.0.3.1: Skor duzeltmesi (hacim + trend kombinasyonu) - agresif
                    if trend == "YUKSELIS" and vol_trend == "ARTIYOR":
                        score_adj = +5   # Saglikli yukselis - guclu onay
                    elif trend == "YUKSELIS" and vol_trend == "AZALIYOR":
                        score_adj = -10  # Supheli yukselis (hacim zayif)
                    elif trend == "DUSUS" and vol_trend == "ARTIYOR":
                        score_adj = -3   # Panik satis onayi
                    elif trend == "DUSUS" and vol_trend == "AZALIYOR":
                        score_adj = +2   # Dusus bitiyor olabilir

    # v2.0.3.2: Toplam skor duzeltmesi (hacim + Max DD)
    total_adj = score_adj + dd_adj
    final_score = max(0, min(100, round(base_score + total_adj, 1)))

    return dict(hist=hist,rsi=csv_rsi,trend=trend,ret1m=csv_ret1m,ret3m=ret3m,
                vol=csv_vol,score=final_score,base_score=base_score,
                score_adj=score_adj,dd_adj=dd_adj,total_adj=total_adj,
                vol_trend=vol_trend,vol_ratio=vol_ratio,
                week52_high=week52_high,week52_low=week52_low,week52_pct=week52_pct,
                ma20=float(hist["Close"].rolling(20).mean().iloc[-1]) if (not hist.empty and "Close" in hist.columns and len(hist)>=20) else None,
                ma20_oran=_ma20_oran,   # v2.0.7.444: tek SAT sinyali (son fiyat / MA20; 20 gunden az veri -> None)
                ma50=ma50_val,max_dd=max_dd,
                macd=macd_v,macd_sig=macd_s,
                live_rsi=live_rsi,live_vol=live_vol)

def live_optima_score(row, period="1mo"):
    """v2.0.4.x+2: enrich()'in ayni canli hesabini (hacim/DD dahil) tek
    bir satir icin guvenli sekilde dondurur. SADECE o an ekranda gorunen
    (sayfalanmis/kucuk) satir kumelerine uygulanmali - tum evrene degil,
    yoksa performans sorunu geri doner. get_hist() zaten 5 dk onbellekli
    oldugundan tekrar gorunumler hizli olur. Basarisizlikta CSV'deki
    onceden hesaplanmis Optima_Skor'a (veya ham optima_score()'a) duser."""
    # v2.0.7.69 - KRITIK DUZELTME (Bahri'nin bulgusu): worker.py bu
    # satirin RSI/Ret1M/Vol'unun SAHTE NOTR degerler oldugunu (gercek
    # gecmis veri bulunamadigi icin) acikca isaretlemisse, asagidaki
    # hesaplamalara hic girmeden dogrudan 0 dondur - Son_Fiyat<=0 ile
    # AYNI mantik (bkz. kategori sayfasindaki ayni yorum).
    # v2.0.7.77 - KRITIK DUZELTME (Bahri'nin bulgusu, FZJ/TEFAS ornegi):
    # bool(x) Python'da NaN icin de True doner ("NaN sifir degil" mantigi
    # yuzunden) - ama bu bayrak SADECE DOVIZ/MADEN satirlarinda ayarlanir,
    # TEFAS/BIST/KRIPTO'da hic yok, yani df birlestirilince NaN olur.
    # bool(NaN)==True oldugu icin TEFAS/BIST/KRIPTO'nun HEPSI yanlislikla
    # "veri yok" sanilip skoru sifirlaniyordu - liste tablosu ise "== True"
    # kullandigindan (NaN==True daima False) bu hataya hic dusmuyordu, bu
    # yuzden liste dogru/detay yanlis gibi bir celiski olusuyordu. Asagidaki
    # "== True" karsilastirmasi liste ile AYNI (dogru) mantigi kullanir.
    if row.get("_gecmis_veri_yok") == True:
        return 0.0
    try:
        d = enrich(row, period)
        return float(d["score"])
    except Exception:
        pass
    _fallback = row.get("Optima_Skor")
    if _fallback is not None and _fallback == _fallback:
        return float(_fallback)
    try:
        return float(optima_score(float(row.get("RSI", 50)), float(row.get("Ret1M", 0)),
                                   vol=float(row.get("Vol", 30) or 30), **_skor_grubu(row)))
    except Exception:
        return 0.0

def _sinyal_renk_stil(v):
    """v2.0.7.31/32 - Sinyal metnine gore renk dondurur (Bahri'nin talebi):
    AL yesil (v2.0.7.448: Trend-Risk; eski GUCLU AL koyu / KADEMELI AL acik yesil), TUT IZLE sari,
    SAT kirmizi (v2.0.7.444: tek SAT). Sadece YAZI RENGI + kalin -
    v2.0.7.32'de arkaplan/hucre dolgusu kaldirildi (Bahri: 'sadece
    yazinin rengi degissin, hucre komple degismesin'). clickable_table()
    ve Portfoyum tablosunda ortak kullanilir."""
    v = str(v).upper()
    # v2.0.7.371: tedbir etiketleri (TUT/SAT aramalarindan ONCE bakilir)
    if "İŞLEME KAPALI" in v or "ISLEME KAPALI" in v:
        return "color: #5b6472; font-weight: 700;"
    elif "SPK TEDB" in v:
        return "color: #6a1b8a; font-weight: 700;"
    elif "KISITLI" in v:
        return "color: #1f4e79; font-weight: 700;"
    elif "KAP UYARISI" in v:
        return "color: #8e1b10; font-weight: 700;"
    elif "KAP D" in v and "KKAT" in v:
        return "color: #9a5b00; font-weight: 700;"
    if v.strip() == "AL" or "GÜÇLÜ AL" in v or "GUCLU AL" in v:   # v2.0.7.448: tek AL (Trend-Risk)
        return "color: #1b8a4a; font-weight: 700;"
    elif "KADEMELİ AL" in v or "KADEMELI AL" in v:
        return "color: #66bb6a; font-weight: 700;"
    elif "TUT" in v:
        return "color: #b8860b; font-weight: 700;"
    elif v.strip() == "SAT":   # v2.0.7.444: tek SAT sinyali (KADEMELI SAT / NET SAT kaldirildi)
        return "color: #e74c3c; font-weight: 700;"
    return ""


@st.cache_data(show_spinner=False, ttl=600)
def _clickable_table_turkce_format(df_show: pd.DataFrame, kolon_ondalik_items: tuple):
    """v2.0.7.63 - PERFORMANS (Bahri'nin bulgusu: "sistem agirlasti",
    eski sayfali gorunume DONMEK ISTEMIYOR): Turkce format donusumu
    (.apply ile hucre hucre string islemi) BIST(772)/TEFAS(1339) gibi
    buyuk, sayfasiz listelerde her Streamlit yeniden calismasinda
    (her tiklamada) TEKRAR TEKRAR yapiliyordu - asil yavaslama kaynagi
    muhtemelen buydu. Alttaki veri zaten load_universe() ile 10 dk
    onbelleklendigi icin, bu donusumu de AYNI onbellege alip sadece
    veri GERCEKTEN degistiginde yeniden hesaplamak mantikli - ayni
    tabloya tekrar tekrar tiklamak artik hicbir bicimlendirme maliyeti
    getirmez (cache hit)."""
    df_show = df_show.copy()
    _turkce_cevrilen = []
    for c, dec in kolon_ondalik_items:
        if c in df_show.columns:
            df_show[c] = df_show[c].apply(lambda v: fmt_tr(v, dec))
            _turkce_cevrilen.append(c)
    return df_show, _turkce_cevrilen


def clickable_table(df_show, key, sel_ticker="", col_cfg=None):
    """on_select ile satır seçimi — checkbox Streamlit'in kendi davranışı.

    v2.0.4.29: col_cfg parametresi eklendi. Öncesinde bu fonksiyon dışarıdan
    sütun ayarı (genişlik, başlık, format) kabul etmiyordu - çağıran kod
    özenle bir col_cfg sözlüğü hazırlasa bile sessizce yok sayılıyordu.
    Şimdi disaridan verilen col_cfg, otomatik tespit edilenin üzerine yazar.

    v2.0.7.31: "Sinyal" sutunu varsa otomatik renklendirilir (bkz.
    _sinyal_renk_stil). Ana Sayfa, BIST, TEFAS - hepsi bu fonksiyonu
    kullandigi icin tek yerden tum tablolara yayilir.

    v2.0.7.60 - KRITIK, SISTEM GENELI DUZELTME (Bahri'nin bulgusu:
    "Turkce sayi formati sorunu her sayfada karsima cikiyor"): Bu fonksiyon
    Ana Sayfa/BIST/TEFAS/Doviz/Maden/Kripto TARAFINDAN PAYLASILIYOR - NumberColumn
    format="%.4f" gibi INGILIZCE format string'leri kullaniyordu, bu yuzden
    TEK bir yerdeki hata butun bu sayfalara ayni anda yayiliyordu. Simdi
    numerik sutunlar Turkce bicimli metne cevriliyor (Portfoyum'deki
    duzeltmeyle AYNI desen) - boylece Ana Sayfa/BIST/TEFAS/Doviz/Maden/
    Kripto'nun HEPSI TEK SEFERDE duzelir.

    v2.0.7.63 - Turkce donusumu artik _clickable_table_turkce_format()
    icinde ONBELLEKLI yapiliyor (bkz. o fonksiyonun docstring'i).
    """
    # v2.0.7.60 - kolon adina gore ondalik hassasiyeti (eski NumberColumn
    # format spec'leriyle AYNI hassasiyet, sadece artik Turkce virgul).
    _kolon_ondalik = {
        "Son Fiyat": 4, "Fiyat": 4, "Emir Fiyati": 4, "Emir Fiyatı": 4,
        "1A Getiri%": 2, "1A Getiri %": 2, "1A%": 2, "Ret1M": 2,
        "Optima Skor": 1, "Optima Skoru": 1, "Skor": 1,
        "RSI": 1,
        "Tutar (₺)": 2, "Tutar": 2,
        "Trend-Risk Puanı": 1, "3A Getiri %": 2,   # v2.0.7.445
    }
    df_show, _turkce_cevrilen = _clickable_table_turkce_format(
        df_show, tuple(_kolon_ondalik.items()))

    auto_cfg = {}
    for c in df_show.columns:
        if c in _turkce_cevrilen:
            # v2.0.7.61 - CSS hack yerine GERCEK alignment parametresi
            # (Streamlit'in kendi TextColumn ozelligi, daha guvenilir).
            auto_cfg[c] = st.column_config.TextColumn(alignment="right")
    # v2.0.7.453 (Bahri): Sinyal degerleri (AL/SAT/TUT IZLE/etiketler) sutunda ortali - tum tablolar
    if "Sinyal" in df_show.columns:
        auto_cfg["Sinyal"] = st.column_config.TextColumn(alignment="center")
    if col_cfg:
        auto_cfg.update(col_cfg)

    try:
        df_render = df_show.style
        if "Sinyal" in df_show.columns:
            df_render = df_render.map(_sinyal_renk_stil, subset=["Sinyal"])
    except AttributeError:
        df_render = df_show.style
        if "Sinyal" in df_show.columns:
            df_render = df_render.applymap(_sinyal_renk_stil, subset=["Sinyal"])

    evt = st.dataframe(
        df_render,
        width='stretch',
        hide_index=True,
        on_select="rerun",
        selection_mode="single-row",
        column_config=auto_cfg,
        key=key,
    )
    if evt and hasattr(evt, "selection") and evt.selection.rows:
        idx = evt.selection.rows[0]
        if idx < len(df_show):
            return str(df_show.iloc[idx]["Ticker"])
    return sel_ticker


# ── v2.0.7.266 (5 Eylul 2026, Bahri'nin talebi): GRAFIK YORUMLAMA ──────────
# Instagram tarzi sidebar denemesinden sonra planlanan, Bahri'nin kendi
# sablonuyla verdigi ozellik. Karma yaklasim: asagidaki fonksiyon TUM
# SAYISAL degerleri (MA20/MA50 kesisimi, destek/direnc, hacim onayi)
# ALGORITMIK olarak hesaplar - HICBIR METIN URETMEZ. Metin uretimi
# (dogal cumleler) AYRI bir fonksiyonda (_grafik_yorumu_uret), AI
# anahtari VARSA Gemini ile, YOKSA sabit bir sablonla yapilir - boylece
# ozellik st.secrets'ta GEMINI_API_KEY/GROQ_API_KEY tanimli olmasa BILE
# calisir (daha sade ama eksiksiz bir metinle).
#
# v2.0.7.299 (14 Eylul 2026, O&M4, Bahri'nin talebi): tarihler artik
# ISO ("2026-05-21") yerine Turkce ("21 Mayis 2026") formatta; ayrica
# "Kritik Seviyeler" bolumu artik SADECE mevcut destek/direnci degil,
# o seviye KIRILIRSA fiyatin gidebilecegi BIR SONRAKI hedefi de
# hesapliyor (Bahri'nin verdigi ornek formata gore). Hedefler
# UYDURULMUYOR: ya gercek bir onceki pivot (ikinci direnc/destek) ya da
# klasik "olculu hareket" (measured move) projeksiyonu kullaniliyor.
_AYLAR_TR = ["Ocak", "Şubat", "Mart", "Nisan", "Mayıs", "Haziran",
             "Temmuz", "Ağustos", "Eylül", "Ekim", "Kasım", "Aralık"]


def _tarih_tr(tarih) -> str:
    """ISO tarih string'i ("2026-05-21", saatli/saat dilimli halleri
    dahil) ya da bir Timestamp/date nesnesini "21 Mayıs 2026" seklinde
    Turkce formata cevirir. Gecersiz/bos girdide oldugu gibi doner."""
    from datetime import datetime as _dt_tr
    if tarih is None or tarih == "":
        return ""
    if isinstance(tarih, str):
        try:
            tarih = _dt_tr.strptime(tarih[:10], "%Y-%m-%d").date()
        except ValueError:
            return tarih
    elif hasattr(tarih, "date") and callable(getattr(tarih, "date")):
        tarih = tarih.date()
    return f"{tarih.day} {_AYLAR_TR[tarih.month - 1]} {tarih.year}"


def _grafik_teknik_analiz(hist: pd.DataFrame) -> dict:
    """Bir varligin OHLCV gecmisinden teknik analiz icin gereken TUM
    sayisal degerleri hesaplar. Yetersiz veri (20 gunden az) varsa
    bos sozluk doner."""
    if hist is None or hist.empty or "Close" not in hist.columns:
        return {}
    pr = hist["Close"].dropna()
    if len(pr) < 20:
        return {}

    son_fiyat = float(pr.iloc[-1])
    ma20 = pr.rolling(20).mean()
    ma50 = pr.rolling(50).mean() if len(pr) >= 50 else None

    sonuc = {
        "son_fiyat": son_fiyat,
        "ma20": float(ma20.iloc[-1]),
        "ma50": float(ma50.iloc[-1]) if ma50 is not None and ma50.notna().iloc[-1] else None,
        "donem_gun_sayisi": int((pr.index[-1] - pr.index[0]).days) if len(pr) > 1 else 0,
    }

    if ma50 is not None and ma50.notna().iloc[-1]:
        fark_simdi = ma20.iloc[-1] - ma50.iloc[-1]
        pencere = min(20, len(pr) - 50)
        kesisim_turu = None
        if pencere > 1:
            fark_serisi = (ma20 - ma50).tail(pencere)
            for i in range(1, len(fark_serisi)):
                onceki, simdiki = fark_serisi.iloc[i-1], fark_serisi.iloc[i]
                if onceki < 0 and simdiki >= 0:
                    kesisim_turu = "golden_cross"
                elif onceki > 0 and simdiki <= 0:
                    kesisim_turu = "death_cross"
        sonuc["ma20_ma50_iliski"] = "MA20_USTUNDE_MA50" if fark_simdi > 0 else "MA20_ALTINDA_MA50"
        sonuc["son_kesisim"] = kesisim_turu
    else:
        sonuc["ma20_ma50_iliski"] = None
        sonuc["son_kesisim"] = None

    sonuc["fiyat_ma_ustunde"] = bool(son_fiyat > ma20.iloc[-1])

    # Destek/Direnc: yerel tepe/dip tespiti (basit +/-10 gunluk pencere)
    pencere_boyu = 10
    highs = hist["High"] if "High" in hist.columns else pr
    lows = hist["Low"] if "Low" in hist.columns else pr
    tepeler, dipler = [], []
    for i in range(pencere_boyu, len(hist) - pencere_boyu):
        pencere_h = highs.iloc[i-pencere_boyu:i+pencere_boyu+1]
        pencere_l = lows.iloc[i-pencere_boyu:i+pencere_boyu+1]
        if highs.iloc[i] == pencere_h.max():
            tepeler.append((hist.index[i], float(highs.iloc[i])))
        if lows.iloc[i] == pencere_l.min():
            dipler.append((hist.index[i], float(lows.iloc[i])))

    ustteki_tepeler = [t for t in tepeler if t[1] > son_fiyat]
    ana_direnc = min(ustteki_tepeler, key=lambda t: t[1]) if ustteki_tepeler else (
        (hist.index[-1], float(highs.max())))
    tum_tepeler_sirali = sorted(tepeler, key=lambda t: -t[1])
    ikinci_direnc = next((t for t in tum_tepeler_sirali if t[1] > ana_direnc[1]), None)

    altteki_dipler = [d for d in dipler if d[1] < son_fiyat]
    ana_destek = max(altteki_dipler, key=lambda d: d[1]) if altteki_dipler else (
        (hist.index[-1], float(lows.min())))
    tum_dipler_sirali = sorted(dipler, key=lambda d: d[1])
    ikinci_destek = next((d for d in tum_dipler_sirali if d[1] < ana_destek[1]), None)

    sonuc["ana_direnc"] = {"tarih": str(ana_direnc[0].date()), "fiyat": ana_direnc[1]}
    sonuc["ikinci_direnc"] = ({"tarih": str(ikinci_direnc[0].date()), "fiyat": ikinci_direnc[1]}
                               if ikinci_direnc else None)
    sonuc["ana_destek"] = {"tarih": str(ana_destek[0].date()), "fiyat": ana_destek[1]}
    sonuc["ikinci_destek"] = ({"tarih": str(ikinci_destek[0].date()), "fiyat": ikinci_destek[1]}
                               if ikinci_destek else None)

    # v2.0.7.299: kirilim hedefleri. Once GERCEK bir sonraki pivot
    # denenir (ikinci_direnc/ikinci_destek); yukari yonde yoksa klasik
    # "olculu hareket" (measured move) projeksiyonu kullanilir - bu
    # yonde HER ZAMAN direnc uzerine pozitif bir aralik eklendigi icin
    # guvenlidir. Asagi yonde ise olculu hareket kullanilmiyor (buyuk
    # bir araligin ana_destek'ten cikarilmasi bazen eksi/anlamsiz bir
    # fiyat uretebiliyordu) - bunun yerine HER ZAMAN gercek, gozlenmis
    # bir deger olan donem ici en dusuk fiyat kullaniliyor. Hicbir
    # sayi rastgele uydurulmuyor.
    _aralik = max(ana_direnc[1] - ana_destek[1], 0.0)
    if ikinci_direnc is not None:
        sonuc["yukari_kirilim_hedefi"] = {"fiyat": ikinci_direnc[1], "kaynak": "onceki_zirve"}
    elif _aralik > 0:
        sonuc["yukari_kirilim_hedefi"] = {"fiyat": ana_direnc[1] + _aralik, "kaynak": "olculu_hareket"}
    else:
        sonuc["yukari_kirilim_hedefi"] = None
    _donem_dusuk_deger = float(pr.min())
    if ikinci_destek is not None:
        sonuc["asagi_kirilim_hedefi"] = {"fiyat": ikinci_destek[1], "kaynak": "onceki_dip"}
    elif _donem_dusuk_deger < ana_destek[1]:
        sonuc["asagi_kirilim_hedefi"] = {"fiyat": _donem_dusuk_deger, "kaynak": "donem_dusugu"}
    else:
        sonuc["asagi_kirilim_hedefi"] = None

    def _ikili_var_mi(noktalar, tolerans=0.03):
        if len(noktalar) < 2:
            return None
        for i in range(len(noktalar) - 1, 0, -1):
            for j in range(i - 1, -1, -1):
                p1, p2 = noktalar[i][1], noktalar[j][1]
                if abs(p1 - p2) / max(p1, p2) < tolerans:
                    return (noktalar[j], noktalar[i])
        return None
    sonuc["ikili_dip"] = _ikili_var_mi(dipler)
    sonuc["ikili_tepe"] = _ikili_var_mi(tepeler)

    if "Volume" in hist.columns and hist["Volume"].fillna(0).sum() > 0:
        vol = hist["Volume"].fillna(0)
        vol_ort20 = vol.rolling(20).mean()
        sonuc["hacim_guncel_ort20_orani"] = (
            float(vol.iloc[-1] / vol_ort20.iloc[-1]) if vol_ort20.iloc[-1] > 0 else None)
        sonuc["hacim_var"] = True
    else:
        sonuc["hacim_var"] = False
        sonuc["hacim_guncel_ort20_orani"] = None

    sonuc["donem_en_dusuk"] = {"tarih": str(pr.idxmin().date()), "fiyat": float(pr.min())}
    sonuc["donem_en_yuksek"] = {"tarih": str(pr.idxmax().date()), "fiyat": float(pr.max())}
    return sonuc


def _grafik_yorumu_sablon(t: dict, ticker: str, birim: str = "TL") -> str:
    """AI KULLANILAMADIGINDA (anahtar yok veya AI hatasi) devreye giren,
    SABIT ama EKSIKSIZ sablon.

    v2.0.7.299 (14 Eylul 2026, O&M4, Bahri'nin talebi): format tamamen
    Bahri'nin verdigi ornege gore yeniden yazildi - genel bir giris
    paragrafi, "{TICKER} {N} Gunluk Grafik Analizi" basligi, 4 maddelik
    yapisal ozet (Trend/Ortalamalar/Hacim/Son Durum), ve en onemlisi
    "Kritik Seviyeler ve Fiyat Hedefleri" artik bir TABLO - her seviyenin
    KIRILMASI durumunda fiyatin nereye gidebilecegini de gosteriyor.
    Tarihler artik Turkce ("21 Mayıs 2026")."""
    def _f(x):
        return fmt_tr(x, 2 if x < 1000 else 0)

    yon_yukselen = t["fiyat_ma_ustunde"]
    trend_kelime = "Yükselen Trend" if yon_yukselen else "Düşen Trend"
    donem_gun = t.get("donem_gun_sayisi") or 90

    # ── Genel giris paragrafi (sabit, egitici baglam) ──────────────
    giris = (
        "Teknik analizde kritik destek veya direnç seviyelerinin aşılması "
        "durumunda fiyatın izleyebileceği potansiyel hedef noktalarını "
        "belirlemek analizin temel unsurlarından biridir. Direnç "
        "kırılımlarında formasyon hedefleri, geçmiş zirveler veya ölçülü "
        "hareket (measured move) projeksiyonları yukarı yönlü hedef "
        "oluştururken; destek kırılımlarında ise alt hareketli ortalamalar "
        "ve önceki dip seviyeleri aşağı yönlü hedef olarak takip edilir."
    )

    baslik = f"**{ticker} {donem_gun} Günlük Grafik Analizi**"

    # ── Madde 1: Trend Yapısı ───────────────────────────────────────
    if yon_yukselen:
        trend_madde = (
            f"**Trend Yapısı ({trend_kelime}):** {t['donem_en_dusuk']['tarih_tr']} tarihli "
            f"~{_f(t['donem_en_dusuk']['fiyat'])} {birim} dip seviyesinden itibaren yükseliş "
            f"kazanan {ticker}, {t['donem_en_yuksek']['tarih_tr']} tarihinde ~"
            f"{_f(t['donem_en_yuksek']['fiyat'])} {birim} seviyesine kadar ivme kazanmıştır; "
            f"güncel fiyat ~{_f(t['son_fiyat'])} {birim}."
        )
    else:
        trend_madde = (
            f"**Trend Yapısı ({trend_kelime}):** {t['donem_en_yuksek']['tarih_tr']} tarihli "
            f"~{_f(t['donem_en_yuksek']['fiyat'])} {birim} zirve seviyesinden itibaren gerileyen "
            f"{ticker}, {t['donem_en_dusuk']['tarih_tr']} tarihinde ~"
            f"{_f(t['donem_en_dusuk']['fiyat'])} {birim} seviyesine kadar düşüş kaydetmiştir; "
            f"güncel fiyat ~{_f(t['son_fiyat'])} {birim}."
        )

    # ── Madde 2: Hareketli Ortalamalar ──────────────────────────────
    if t.get("ma50") is not None:
        iliski = "üzerinde" if t["ma20_ma50_iliski"] == "MA20_USTUNDE_MA50" else "altında"
        kesisim_metni = ""
        if t.get("son_kesisim") == "golden_cross":
            kesisim_metni = " Kısa süre önce MA20, MA50'yi yukarı kesmiştir (Golden Cross)."
        elif t.get("son_kesisim") == "death_cross":
            kesisim_metni = " Kısa süre önce MA20, MA50'yi aşağı kesmiştir (Death Cross)."
        konum = ("üzerinde seyretmesi yükseliş trendinin gücünü göstermektedir" if yon_yukselen
                 else "altında seyretmesi düşüş trendinin baskısını göstermektedir")
        ma_madde = (
            f"**Hareketli Ortalamalar (MA20 & MA50):** Kısa vadeli MA20 (~{_f(t['ma20'])} {birim}) "
            f"ile orta vadeli MA50 (~{_f(t['ma50'])} {birim}), MA20'nin MA50'nin {iliski} "
            f"seyretmesiyle {trend_kelime.lower()}i teyit etmektedir.{kesisim_metni} "
            f"Fiyatın ortalamaların {konum}."
        )
    else:
        ma_madde = (
            f"**Hareketli Ortalamalar (MA20):** ~{_f(t['ma20'])} {birim} seviyesindeki MA20'nin "
            f"{'üzerinde' if yon_yukselen else 'altında'} seyreden fiyat, MA50 için yeterli geçmiş "
            f"veri bulunmadığından sadece MA20 ile değerlendirilmiştir."
        )

    # ── Madde 3: Hacim Analizi ───────────────────────────────────────
    if t.get("hacim_var") and t.get("hacim_guncel_ort20_orani"):
        oran = t["hacim_guncel_ort20_orani"]
        if oran > 1.2:
            hacim_madde = (
                f"**Hacim Analizi:** Güncel hacim, 20 günlük ortalamanın {oran:.1f} katı - "
                f"bu, mevcut fiyat hareketinin hacimle desteklendiğine ve olası bir kırılımın "
                f"güvenilirliğinin arttığına işaret etmektedir."
            )
        else:
            hacim_madde = (
                f"**Hacim Analizi:** Güncel hacim, 20 günlük ortalamanın {oran:.1f} katı - "
                f"ortalama seviyede seyretmekte, belirgin bir hacim onayı henüz oluşmamıştır."
            )
    else:
        hacim_madde = "**Hacim Analizi:** Bu varlık için hacim verisi bulunmuyor."

    # ── Madde 4: Formasyon / Son Durum ──────────────────────────────
    formasyon_cumle = ""
    if t.get("ikili_dip"):
        (t1, p1), (t2, p2) = t["ikili_dip"]
        formasyon_cumle = (f" Ayrıca {_tarih_tr(t1)} - {_tarih_tr(t2)} aralığında "
                            f"~{_f((p1+p2)/2)} {birim} seviyesinde bir İkili Dip "
                            f"(Double Bottom) formasyonu görülmektedir.")
    elif t.get("ikili_tepe"):
        (t1, p1), (t2, p2) = t["ikili_tepe"]
        formasyon_cumle = (f" Ayrıca {_tarih_tr(t1)} - {_tarih_tr(t2)} aralığında "
                            f"~{_f((p1+p2)/2)} {birim} seviyesinde bir İkili Tepe "
                            f"(Double Top) formasyonu görülmektedir.")
    son_durum_madde = (
        f"**Son Durum:** Fiyat şu anda ~{_f(t['son_fiyat'])} {birim} seviyesinde, "
        f"ana direnç ~{_f(t['ana_direnc']['fiyat'])} {birim} ile ana destek "
        f"~{_f(t['ana_destek']['fiyat'])} {birim} arasında hareket etmektedir."
        f"{formasyon_cumle}"
    )

    # ── Kritik Seviyeler ve Fiyat Hedefleri (TABLO) ─────────────────
    def _ilk_harf_buyuk(s: str) -> str:
        """s.capitalize() KULLANMA - o TUM string'i kucuk harfe cevirip
        sadece ilk harfi buyutur, icindeki 'TL'/'MA20' gibi kisaltmalari
        bozar ('tl' olur). Bu sadece ILK karakteri buyutur, gerisine
        dokunmaz."""
        return s[:1].upper() + s[1:] if s else s

    def _hedef_kaynagi_cumle(hedef):
        if not hedef:
            return "Bu seviyenin ötesinde belirgin bir geçmiş referans yok."
        if hedef["kaynak"] == "onceki_zirve":
            return f"fiyatın bir sonraki hedefi ~{_f(hedef['fiyat'])} {birim} önceki zirve olur."
        if hedef["kaynak"] == "onceki_dip":
            return f"fiyatın bir sonraki hedefi ~{_f(hedef['fiyat'])} {birim} önceki dip olur."
        if hedef["kaynak"] == "donem_dusugu":
            return f"fiyatın bir sonraki hedefi dönem içindeki en düşük seviye olan ~{_f(hedef['fiyat'])} {birim} olur."
        return (f"ölçülü hareket (measured move) projeksiyonuna göre fiyatın "
                f"~{_f(hedef['fiyat'])} {birim} seviyesine yönelmesi beklenir.")

    direnc_hedef_cumle = _hedef_kaynagi_cumle(t.get("yukari_kirilim_hedefi"))
    destek_hedef_cumle = _hedef_kaynagi_cumle(t.get("asagi_kirilim_hedefi"))

    ma20_str = f"~{_f(t['ma20'])} {birim} (MA20)"
    if yon_yukselen:
        kisa_vadeli_satir = (
            f"| Kısa Vadeli Destek | {ma20_str} | Fiyatın bu seviyenin altına sarkması "
            f"durumunda düşüş onayı alınır ve fiyat ilk olarak ana destek seviyesine "
            f"çekilebilir. |"
        )
    else:
        kisa_vadeli_satir = (
            f"| Kısa Vadeli Direnç | {ma20_str} | Fiyatın bu seviyeyi hacimli aşması "
            f"durumunda toparlanma onayı alınır ve fiyat ilk olarak ana direnç "
            f"seviyesine yönelebilir. |"
        )

    if t.get("ma50") is not None:
        ana_alt_str = f"~{_f(t['ma50'])} {birim} (MA50)"
        ana_alt_var = True
    elif yon_yukselen:
        ana_alt_str = f"~{_f(t['ana_destek']['fiyat'])} {birim} ({t['ana_destek']['tarih_tr']})"
        ana_alt_var = True
    elif t.get("ikinci_direnc"):
        # MA50 yok VE dusen trend: "ana_destek" (bir dip) buraya asla
        # konmaz - o bir direnc degil. Onun yerine GERCEK ikinci bir
        # direnc varsa o kullanilir.
        ana_alt_str = f"~{_f(t['ikinci_direnc']['fiyat'])} {birim} ({t['ikinci_direnc']['tarih_tr']})"
        ana_alt_var = True
    else:
        ana_alt_str = ""
        ana_alt_var = False
    if yon_yukselen:
        ana_alt_satir = (
            f"| Ana Destek | {ana_alt_str} | Kısa vadeli destek kırılırsa ana hedef ve "
            f"karar noktası bu seviyedir. {_ilk_harf_buyuk(destek_hedef_cumle)} Bu seviyenin de "
            f"kırılması trendin tamamen tersine döndüğüne işaret eder. |"
        )
    elif ana_alt_var:
        ana_alt_satir = (
            f"| Ana Direnç (2.) | {ana_alt_str} | Kısa vadeli direnç aşılırsa ana hedef "
            f"ve karar noktası bu seviyedir. Bu seviyenin de aşılması trendin tamamen "
            f"tersine döndüğüne işaret eder. |"
        )
    else:
        ana_alt_satir = (
            "| Ana Direnç (2.) | Yeterli veri yok | MA50 hesaplanamayacak kadar kısa "
            "geçmiş ve ikinci bir direnç noktası bulunamadı. |"
        )

    tablo = (
        "**Kritik Seviyeler ve Fiyat Hedefleri**\n\n"
        "| Seviye Tipi | Fiyat Noktası | Kırılım Durumunda İzlenecek Hedefler |\n"
        "|---|---|---|\n"
        f"| Ana Direnç | ~{_f(t['ana_direnc']['fiyat'])} {birim} "
        f"({t['ana_direnc']['tarih_tr']}) | Bu seviye yukarı yönlü hacimli kırılırsa, "
        f"{direnc_hedef_cumle} |\n"
        f"{kisa_vadeli_satir}\n"
        f"{ana_alt_satir}"
    )

    return (
        f"{giris}\n\n{baslik}\n\n"
        f"- {trend_madde}\n"
        f"- {ma_madde}\n"
        f"- {hacim_madde}\n"
        f"- {son_durum_madde}\n\n"
        f"{tablo}\n\n"
        f"Grafikteki mevcut görünüm, fiyatın {'ana destek' if yon_yukselen else 'ana direnç'} "
        f"seviyesine olan mesafesini ve {'ana direnç' if yon_yukselen else 'ana destek'} "
        f"seviyesini sınama ihtimalini takip etmeyi gerektirmektedir.\n\n"
        f"*Bu otomatik bir teknik özet olup yatırım tavsiyesi değildir. "
        f"Doğrudan alım/satım yerine belirtilen seviyelerin hacimli kırılımını veya "
        f"seviyeye geri çekilmeyi beklemek riski azaltan bir yaklaşımdır.*"
    )


def _grafik_yorum_hist_sec(hist_5y: pd.DataFrame, zoom_araligi: dict, nominal_gun: int):
    """v2.0.7.301 (Bahri'nin talebi - "grafiği açtığım tarih aralığına
    göre yorum yapılmalı"): kullanıcı grafiği fare tekerlegiyle
    zumlamışsa (zoom_araligi dolu), 'Grafiği Yorumla' O ARALIĞI analiz
    eder - nominal Periyot seçimi DEĞİL. Zumlanmamışsa (None - JS
    köprüsü henüz veri göndermedi ya da başarısız oldu) davranış
    ESKİSİ GİBİ kalır: tam 5 yıllık veriden nominal_gun kadar geriye
    gidilir. Dönüş: (kullanılacak_hist, o araliktaki_gun_sayisi)."""
    if zoom_araligi and zoom_araligi.get("baslangic") and zoom_araligi.get("bitis"):
        try:
            dilim = hist_5y.loc[zoom_araligi["baslangic"]:zoom_araligi["bitis"]]
            if not dilim.empty and len(dilim) >= 5:
                return dilim, int(zoom_araligi.get("gun") or nominal_gun)
        except Exception:
            pass
    return hist_5y, nominal_gun


def _grafik_yorumu_uret(hist: pd.DataFrame, ticker: str, kategori: str, birim: str = "TL",
                         nominal_gun: int = None) -> str:
    """Ana giris noktasi: once sayisal analiz hesaplanir (algoritma),
    sonra elde varsa Gemini ile dogal cumleler uretilir, YOKSA/hata
    olursa sabit sablona (_grafik_yorumu_sablon) dusulur - ozellik
    HER DURUMDA calisir, sadece metin kalitesi degisir.

    v2.0.7.300 (14 Eylul 2026, O&M4, Bahri'nin bulgusu - "grafik 90 gun
    diyor, analiz 132 gun diyor, celiskili"): KOK NEDEN - grafigin
    kendisi (v2.0.7.275'ten beri, BILEREK) her zaman 5 yillik veri
    cekip ekranda sadece SON N TAKVIM GUNUNU gosteriyor (varsayilan_gun);
    ama 'Grafigi Yorumla' fonksiyonuna giden 'hist' AYRI bir cagriyla
    (enrich() icinde get_hist(..., "3mo")) geliyor - "3mo" borsapy/
    yfinance'ta ~90 ISLEM GUNU demek, bu da haftasonu/tatiller yuzunden
    ~130+ TAKVIM GUNUNE yayiliyor. Iki sayi da DOGRU ama FARKLI seyi
    olcuyor (gorunen takvim penceresi vs cekilen islem gunu sayisi).
    COZUM: metnin basligindaki gun sayisi artik HESAPLANMIYOR, cagiran
    yerden (Periyot secimine karsilik gelen NOMINAL deger, _PERIYOT_GUN_MAP)
    aliniyor - boylece grafikle HER ZAMAN aynı sayiyi gosterir."""
    t = _grafik_teknik_analiz(hist)
    if not t:
        return "Bu varlık için yeterli geçmiş veri bulunmuyor (en az 20 günlük veri gerekir)."
    if nominal_gun:
        t["donem_gun_sayisi"] = int(nominal_gun)

    # v2.0.7.299: tum ISO tarihleri Turkce formata cevirip t'ye ekliyoruz -
    # hem sablon hem Gemini prompt'u tek noktadan Turkce tarih kullansin.
    for _alan in ("ana_direnc", "ikinci_direnc", "ana_destek", "ikinci_destek",
                  "donem_en_dusuk", "donem_en_yuksek"):
        if t.get(_alan):
            t[_alan]["tarih_tr"] = _tarih_tr(t[_alan]["tarih"])

    api_key = st.secrets.get("GEMINI_API_KEY", "") if hasattr(st, "secrets") else ""
    if not api_key:
        return _grafik_yorumu_sablon(t, ticker, birim)

    try:
        import requests, json as _json
        prompt = f"""Sen bir teknik analiz asistanisin. Asagidaki HESAPLANMIS sayisal
verileri kullanarak, ASAGIDAKI FORMATI BIREBIR izleyen, Turkce, gorece
detayli bir teknik analiz metni yaz. SAYILARI UYDURMA - sadece verilenleri
kullan. TUM TARIHLERI Turkce formatta yaz (orn. "21 Mayıs 2026"), ISO
formatta ("2026-05-21") YAZMA - asagida verilen "_tr" ekli alanlari kullan.

Varlik: {ticker} ({kategori})
Donem: {t.get('donem_gun_sayisi')} gun
Guncel fiyat: {t['son_fiyat']:.2f} {birim}
Donem en dusugu: {t['donem_en_dusuk']['fiyat']:.2f} {birim} ({t['donem_en_dusuk']['tarih_tr']})
Donem en yuksegi: {t['donem_en_yuksek']['fiyat']:.2f} {birim} ({t['donem_en_yuksek']['tarih_tr']})
MA20: {t.get('ma20')}, MA50: {t.get('ma50')}
MA20/MA50 iliskisi: {t.get('ma20_ma50_iliski')}, son kesisim: {t.get('son_kesisim')}
Fiyat MA20 ustunde mi: {t.get('fiyat_ma_ustunde')}
Ana direnc: {t['ana_direnc']}
Ikinci direnc: {t.get('ikinci_direnc')}
Ana destek: {t['ana_destek']}
Ikinci destek: {t.get('ikinci_destek')}
Yukari kirilim hedefi (direnc asilirsa): {t.get('yukari_kirilim_hedefi')}
Asagi kirilim hedefi (destek kirilirsa): {t.get('asagi_kirilim_hedefi')}
Ikili dip var mi: {t.get('ikili_dip') is not None}
Ikili tepe var mi: {t.get('ikili_tepe') is not None}
Hacim guncel/ort20 orani: {t.get('hacim_guncel_ort20_orani')}

Format (Markdown, BIREBIR bu yapida):
Once, teknik analizde kirilim sonrasi hedef belirlemenin onemini anlatan
1 genel giris paragrafi.

**{ticker} {{donem}} Gunluk Grafik Analizi**

- **Trend Yapısı (...):** ...
- **Hareketli Ortalamalar (MA20 & MA50):** ...
- **Hacim Analizi:** ...
- **Son Durum:** ...

**Kritik Seviyeler ve Fiyat Hedefleri**

| Seviye Tipi | Fiyat Noktası | Kırılım Durumunda İzlenecek Hedefler |
|---|---|---|
| Ana Direnç | ... | Kırılırsa gidebilecegi hedef (verilen yukari_kirilim_hedefi'ni kullan) |
| Kısa Vadeli Destek/Direnç (MA20) | ... | ... |
| Ana Destek/Direnç (MA50 varsa, yoksa ikinci destek/direnc) | ... | (verilen asagi_kirilim_hedefi'ni kullan) |

Sonda 1 kapanis cumlesi (mevcut durumun hangi seviyeleri sinadigi), ardindan
ayri bir satirda italik: "Bu otomatik bir teknik özet olup yatırım tavsiyesi
değildir." ifadesini mutlaka ekle. En fazla 280 kelime."""
        url = ("https://generativelanguage.googleapis.com/v1beta/models/"
               "gemini-2.5-flash:generateContent")
        resp = requests.post(
            url, headers={"Content-Type": "application/json", "x-goog-api-key": api_key},
            json={"contents": [{"parts": [{"text": prompt}]}]}, timeout=20)
        resp.raise_for_status()
        metin = resp.json()["candidates"][0]["content"]["parts"][0]["text"].strip()
        return metin
    except Exception as e:
        print(f"[app] Grafik yorumu AI hatasi (sablona dusuluyor): {type(e).__name__}: {e}")
        return _grafik_yorumu_sablon(t, ticker, birim)


@st.cache_resource(show_spinner=False)
def _plotly_js_govde_yukle():
    """v2.0.7.283 (8 Eylul 2026, Bahri'nin bulgusu - "grafik yine
    gelmedi, bu KESINLIKLE cozulmeli, projenin en can alici tarafi"):
    Plotly.js KUTUPHANESI ARTIK CDN'DEN DEGIL, repoya GOMULU yerel
    dosyadan (`plotly_bundle.min.js`) okunuyor - boylece HERHANGI bir
    ag/CDN/reklam-engelleyici sorunu bu grafigi ETKILEYEMEZ, kutuphane
    HTML ile birlikte SEYAHAT EDER. `st.cache_resource` ile dosya
    SADECE BIR KEZ diskten okunur (4.5MB), sonraki tum cagrilar
    bellekten gelir - performans maliyeti ihmal edilebilir.
    Bu TAM OLARAK ayni dosya - Playwright/Chromium ile gercek bir
    tarayicida SVG uretip mouse tekerlegi simulasyonuyla dogru Y ekseni
    guncellemesi yaptigi ONCEDEN DOGRULANMISTI (bkz. PROJE_NOTLARI.md
    v2.0.7.282 notu) - CDN'den degil, sadece KAYNAGI degisiyor."""
    _yol = os.path.join(os.path.dirname(os.path.abspath(__file__)), "plotly_bundle.min.js")
    with open(_yol, "r", encoding="utf-8") as f:
        return f.read()


# v2.0.7.361 (3 Ekim 2026, Bahri'nin bulgusu - "grafigin sol ustundeki yazi
# yarim kesiliyor, okunmuyor"): efsane (legend) ogelerinin genisligi Plotly'nin
# KENDI yazi tipiyle olculuyordu; sayfada farkli bir yazi tipi cizilince ogeler
# (ticker / MA20 / MA50) ust uste biniyor, sonuncusu kirpiliyordu. Artik yazi
# tipi acikca belirleniyor ve her ogeye SABIT piksel genisligi veriliyor
# (olcumden bagimsiz, ust uste binme/kirpilma olamaz). Onizleme plotly+kaleido
# ile cizilip dogrulandi.
@st.cache_data(ttl=3600, show_spinner=False)
def _tefas_akis_cached(ticker: str, kind: str, _surum: int = 1) -> pd.DataFrame:
    """v2.0.7.442: fonun son ~3 ayinin gunluk pay sayisi, yatirimci sayisi ve fiyati (pytefas, 1 saat onbellek).
    Net_Akis = gunluk pay farki x o gunun fiyati (TL, net para giris/cikisi). Hata/bos -> bos DataFrame."""
    try:
        from pytefas import Crawler
        from datetime import datetime, timedelta
        start = (datetime.now() - timedelta(days=95)).strftime("%Y-%m-%d")
        end = datetime.now().strftime("%Y-%m-%d")
        c = Crawler(timeout=15, max_retry=2)
        for try_kind in [kind] + [k for k in ["YAT", "EMK", "BYF"] if k != kind]:
            try:
                df = c.fetch(start=start, end=end, kind=try_kind, fund_code=ticker)
            except Exception as _e:
                print(f"[tefas-akis] {ticker}/{try_kind}: {type(_e).__name__}: {_e}", flush=True)
                continue
            if df is None or df.empty or "shares_outstanding" not in df.columns:
                continue
            d = pd.DataFrame({"date": pd.to_datetime(df["date"], errors="coerce"),
                              "pay": pd.to_numeric(df["shares_outstanding"], errors="coerce"),
                              "fiyat": pd.to_numeric(df["price"], errors="coerce"),
                              "yat": pd.to_numeric(df.get("investor_count"), errors="coerce")
                              if "investor_count" in df.columns else None})
            d = d.dropna(subset=["date", "pay"]).sort_values("date")
            d = d[d["pay"] > 0]
            if len(d) < 2:
                continue
            d["Net_Akis"] = d["pay"].diff() * d["fiyat"]
            d = d.set_index(d["date"].dt.normalize())
            return d[["Net_Akis", "yat"]].rename(columns={"yat": "Yatirimci"})
    except Exception as _e_dis:
        print(f"[tefas-akis] {ticker}: {type(_e_dis).__name__}: {_e_dis}", flush=True)
    return pd.DataFrame()


def _fon_akisi_ekle(hist, row):
    """v2.0.7.442: TEFAS fon grafigine gunluk net para akisi (ve yatirimci sayisi) ekler; diger varliklarda hist aynen.
    Akis verisi alinamazsa grafik eskisi gibi tek panel cizilir."""
    try:
        if hist is None or hist.empty or row is None or str(row.get("Kategori", "")) != "TEFAS":
            return hist
        _ak = _tefas_akis_cached(str(row.get("Ticker", "")), str(row.get("TEFAS_Kind") or "YAT"), _surum=1)
        if _ak is None or _ak.empty:
            return hist
        h = hist.copy()
        _gun = pd.to_datetime(h.index).normalize()
        h["Net_Akis"] = _gun.map(_ak["Net_Akis"]).astype(float)
        if "Yatirimci" in _ak.columns:
            h["Yatirimci"] = _gun.map(_ak["Yatirimci"]).astype(float)
        return h
    except Exception as _e:
        print(f"[tefas-akis] grafik eklenemedi: {type(_e).__name__}: {_e}", flush=True)
        return hist


_CANDLE_LEGEND = dict(
    orientation="h", yanchor="bottom", y=1.02, xanchor="left", x=0,
    bgcolor="rgba(0,0,0,0)",
    font=dict(family="Arial, Helvetica, sans-serif", size=13, color="#1b2a4a"),
    entrywidth=120, entrywidthmode="pixels", itemsizing="constant", tracegroupgap=0)


def candle_fig(hist, ticker, varsayilan_gun=90, gostergeler=None):
    """v2.0.3: Mum grafigi + opsiyonel hacim subplot.

    Volume kolonu varsa (BIST/KRIPTO) altta tek-renk hacim cubuklari gosterilir.
    DOVIZ/MADEN/TEFAS'ta Volume yok -> eski tek-panel davranis korunur.

    v2.0.7.275: `varsayilan_gun` cagiran tarafin secili "Periyot"a gore baslangic
    penceresi; eksenler acikca gorunur (tema bilesende saglanmadigi icin).

    v2.0.7.460 (12 Aralik 2026, Bahri'nin talebi - Almanya surumundeki grafik
    hosuna gitti): `gostergeler` sozlugu ({"ma","boll","rsi","macd"}) ile MA20/MA50,
    Bollinger bantlari, RSI paneli (0-100, 30/70 cizgileri) ve MACD paneli istege
    bagli eklenir. Varsayilan (None) = eski gorunum: yalniz MA20/MA50. RSI/MACD/
    Bollinger tanimlari skor motoruyla aynidir (RSI basit ortalamali, MACD 12-26-9,
    Bollinger 20 gun/2 std). Tarayici tarafi her paneli gorunen araliga gore
    olcekler; RSI sabit kalir (layout.meta.sabit_y)."""
    if not HAS_PLOTLY or hist.empty: return None
    g = {"ma": True, "boll": False, "rsi": False, "macd": False}
    g.update(gostergeler or {})
    has_ohlc = all(c in hist.columns for c in ["Open","High","Low","Close"])
    use_candle = has_ohlc and len(hist) >= 5 and (hist["High"] - hist["Low"]).sum() > 0

    has_volume = (use_candle and "Volume" in hist.columns
                  and hist["Volume"].fillna(0).sum() > 0)
    has_akis = (use_candle and not has_volume and "Net_Akis" in hist.columns
                and hist["Net_Akis"].fillna(0).abs().sum() > 0)
    iki_panel = has_volume or has_akis

    ek_rsi = bool(g["rsi"]) and use_candle and len(hist) >= 15
    ek_macd = bool(g["macd"]) and use_candle and len(hist) >= 27
    n_ek = int(ek_rsi) + int(ek_macd)
    satirlar = ["fiyat"] + (["alt"] if iki_panel else []) + (["rsi"] if ek_rsi else []) + (["macd"] if ek_macd else [])
    sira = {ad: i + 1 for i, ad in enumerate(satirlar)}
    use_sub = len(satirlar) > 1
    if use_sub:
        from plotly.subplots import make_subplots
        if n_ek == 0:
            _yuk = [0.75, 0.25]                       # eski iki panelli gorunum aynen
        else:
            _w = {"fiyat": 0.56, "alt": 0.14, "rsi": 0.15, "macd": 0.15}
            _top = sum(_w[a] for a in satirlar)
            _yuk = [_w[a] / _top for a in satirlar]
        fig = make_subplots(rows=len(satirlar), cols=1, shared_xaxes=True,
                            row_heights=_yuk, vertical_spacing=0.03 if n_ek == 0 else 0.025)
    else:
        fig = go.Figure()

    def _ekle(tr, ad="fiyat"):
        if use_sub:
            fig.add_trace(tr, row=sira[ad], col=1)
        else:
            fig.add_trace(tr)

    if use_candle:
        _ekle(go.Candlestick(
            x=hist.index, open=hist.Open, high=hist.High,
            low=hist.Low, close=hist.Close, name=ticker,
            increasing_line_color="#00732f", decreasing_line_color="#b71c1c",
            increasing_fillcolor="#e8f9ee", decreasing_fillcolor="#fde8e8"))

        if g["ma"] and len(hist) >= 20:
            _ekle(go.Scatter(x=hist.index, y=hist.Close.rolling(20).mean(),
                name="MA20", line=dict(color="#1b2a4a", width=1.5, dash="dot"),
                hovertemplate="%{y}  |  20 günlük basit ortalama<extra>MA20</extra>"))
        if g["ma"] and len(hist) >= 50:
            _ekle(go.Scatter(x=hist.index, y=hist.Close.rolling(50).mean(),
                name="MA50", line=dict(color="#f4a300", width=1.5, dash="dash"),
                hovertemplate="%{y}  |  50 günlük basit ortalama<extra>MA50</extra>"))
        if g["boll"] and len(hist) >= 20:
            _orta = hist.Close.rolling(20).mean()
            _sd = hist.Close.rolling(20).std()
            # v2.0.7.461: iki bant ayri adla (imlec kutusunda hangisi oldugu belli olsun): "Bollinger ust" / "Bollinger alt"
            # v2.0.7.462: imlec kutusunda ad + deger + kisa aciklama (ozel sablon adi dusurdugu icin <extra> ile geri verilir)
            for _ad, _seri, _ac in (("Bollinger üst", _orta + 2 * _sd, "20 günlük ortalama + 2 standart sapma"), ("Bollinger alt", _orta - 2 * _sd, "20 günlük ortalama - 2 standart sapma")):
                _ekle(go.Scatter(x=hist.index, y=_seri, name=_ad,
                                 line=dict(color="#7f9cc9", width=1, dash="dot"),
                                 hovertemplate="%{y}  |  " + _ac + "<extra>" + _ad + "</extra>"))

        if has_volume:
            _up_color   = "#3b7dd8"   # mavi - yukselen gun
            _down_color = "#1b2a4a"   # lacivert - dusen gun
            _bar_colors = [
                _up_color if (c >= o) else _down_color
                for c, o in zip(hist["Close"], hist["Open"])
            ]
            _ekle(go.Bar(
                x=hist.index, y=hist["Volume"],
                name="Hacim",
                marker=dict(color=_bar_colors),
                opacity=0.75,
                showlegend=False
            ), "alt")
        if has_akis:
            _ak = hist["Net_Akis"]
            _yat = hist["Yatirimci"] if "Yatirimci" in hist.columns else pd.Series(float("nan"), index=hist.index)

            def _tl(v):
                return f"{abs(v):,.0f}".replace(",", ".")
            _etiket = [("" if v != v else (f"Net giriş +{_tl(v)} TL" if v >= 0 else f"Net çıkış -{_tl(v)} TL"))
                       for v in _ak]
            _ekle(go.Bar(
                x=hist.index, y=_ak.abs(), name="Para akışı",
                marker=dict(color=["#3b7dd8" if (v == v and v >= 0) else "#1b2a4a" for v in _ak]),
                opacity=0.75, showlegend=False,
                customdata=[[e, ("" if y != y else f"{int(y):,}".replace(",", "."))] for e, y in zip(_etiket, _yat)],
                hovertemplate="%{x|%d.%m.%Y}<br>%{customdata[0]}<br>Yatırımcı: %{customdata[1]}<extra></extra>",
            ), "alt")
        if ek_rsi:
            _d = hist.Close.diff()
            _gk = _d.where(_d > 0, 0.0).rolling(14).mean()
            _ls = (-_d.where(_d < 0, 0.0)).rolling(14).mean()
            _rsi = 100 - 100 / (1 + _gk / _ls)
            _rsi = _rsi.where(~((_ls == 0) & (_gk > 0)), 100.0)
            _ekle(go.Scatter(x=hist.index, y=_rsi, name="RSI (14)", line=dict(color="#1b2a4a", width=1.3),
                         hovertemplate="%{y}  |  14 günlük göreceli güç endeksi (30 altı aşırı satım, 70 üstü aşırı alım)<extra>RSI (14)</extra>"), "rsi")
            for _lv in (30, 70):
                fig.add_hline(y=_lv, line=dict(color="#9aa8bf", width=1, dash="dash"), row=sira["rsi"], col=1)
        if ek_macd:
            _m = hist.Close.ewm(span=12).mean() - hist.Close.ewm(span=26).mean()
            _s = _m.ewm(span=9).mean()
            _ekle(go.Bar(x=hist.index, y=_m - _s, name="MACD histogram", marker_color="#9db4d8", showlegend=False,
                        hovertemplate="%{y}  |  MACD ile sinyal farkı<extra>MACD histogram</extra>"), "macd")
            _ekle(go.Scatter(x=hist.index, y=_m, name="MACD", line=dict(color="#1b2a4a", width=1.3),
                        hovertemplate="%{y}  |  12 ve 26 günlük üstel ortalamaların farkı<extra>MACD</extra>"), "macd")
            _ekle(go.Scatter(x=hist.index, y=_s, name="MACD sinyal", line=dict(color="#f4a300", width=1.3),
                        hovertemplate="%{y}  |  MACD'nin 9 günlük üstel ortalaması<extra>MACD sinyal</extra>"), "macd")
    else:
        col = "Close" if "Close" in hist.columns else hist.columns[0]
        if hist[col].nunique() < 2:
            return None
        line_trace = go.Scatter(x=hist.index, y=hist[col], name=ticker,
            line=dict(color="#1b2a4a", width=2),
            fill="tozeroy", fillcolor="rgba(27,42,74,.07)")
        fig.add_trace(line_trace)

    _uc_son_tarih = hist.index[-1]
    _uc_baslangic = max(hist.index[0], _uc_son_tarih - pd.Timedelta(days=varsayilan_gun))

    _gorunen = hist[(hist.index >= _uc_baslangic) & (hist.index <= _uc_son_tarih)]
    if _gorunen.empty:
        _gorunen = hist
    _y_low_col = _gorunen["Low"] if "Low" in _gorunen.columns else _gorunen["Close"]
    _y_high_col = _gorunen["High"] if "High" in _gorunen.columns else _gorunen["Close"]
    _y_min = float(_y_low_col.min()) * 0.99
    _y_max = float(_y_high_col.max()) * 1.01

    _eksen_ortak = dict(showgrid=True, gridcolor="#eef0f7",
                        showticklabels=True,
                        tickfont=dict(size=11, color="#3d4a63"))

    if use_sub:
        _hacim_min = 0.0
        _hacim_max = None
        if iki_panel:
            if has_volume:
                _gorunen_hacim = _gorunen["Volume"] if "Volume" in _gorunen.columns else None
                _hacim_max = float(_gorunen_hacim.max()) * 1.05 if _gorunen_hacim is not None and len(_gorunen_hacim) else None
            else:   # v2.0.7.449: para akisi buyuklugu (hep pozitif) - hacim gibi 0'dan baslar
                _ga = _gorunen["Net_Akis"].dropna().abs() if "Net_Akis" in _gorunen.columns else pd.Series(dtype=float)
                _hacim_max = float(_ga.max()) * 1.05 if len(_ga) and float(_ga.max()) > 0 else None
        fig.update_layout(
            height=(490 if iki_panel else 390) + 130 * n_ek, paper_bgcolor="#fff", plot_bgcolor="#fafbff",
            legend=_CANDLE_LEGEND,
            margin=dict(l=55, r=15, t=(70 if (n_ek or g["boll"]) else 40), b=30))
        for _ad in satirlar:
            _son = (_ad == satirlar[-1])
            fig.update_xaxes(**{**_eksen_ortak, "showticklabels": _son},
                             rangeslider=dict(visible=False), row=sira[_ad], col=1)
        fig.update_yaxes(**_eksen_ortak, range=[_y_min, _y_max], autorange=False, row=1, col=1)
        if iki_panel:
            fig.update_yaxes(**_eksen_ortak,
                             range=([_hacim_min, _hacim_max] if _hacim_max is not None else None),
                             autorange=(_hacim_max is None),
                             title_text=("Hacim" if has_volume else "Para akışı (TL)"),
                             title_font=dict(size=10, color="#6c7a9c"),
                             row=sira["alt"], col=1)
        if ek_rsi:
            fig.update_yaxes(**_eksen_ortak, range=[0, 100], autorange=False, row=sira["rsi"], col=1)
        if ek_macd:
            fig.update_yaxes(**_eksen_ortak, autorange=True, row=sira["macd"], col=1)
        if ek_rsi:
            _ri = sira["rsi"]
            fig.update_layout(meta=dict(sabit_y=["yaxis" + (str(_ri) if _ri > 1 else "")]))
    else:
        fig.update_layout(height=390, paper_bgcolor="#fff", plot_bgcolor="#fafbff",
            xaxis=dict(**_eksen_ortak, rangeslider=dict(visible=False)),
            yaxis=dict(**_eksen_ortak, range=[_y_min, _y_max], autorange=False),
            legend=_CANDLE_LEGEND,
            margin=dict(l=55, r=15, t=40, b=30))

    fig.update_xaxes(range=[_uc_baslangic, _uc_son_tarih + pd.Timedelta(hours=12)])
    # v2.0.7.460 (Bahri'nin talebi - Almanya grafigindeki gibi): imlec nereye gelirse gelsin (fiyat, hacim, RSI, MACD)
    # ayni gune ait dikey cizgi ve TUM serilerin degerlerini gosteren tek kutu.
    fig.update_xaxes(hoverformat="%d.%m.%Y")
    fig.update_layout(hovermode="x unified", hoverlabel=dict(namelength=-1))
    return fig


def _hist_canli_ile_tamamla(hist, canli_fiyat, kategori: str = ""):
    """v2.0.7.289 (12 Eylul 2026, Bahri'nin bulgusu - "grafikte son
    tarih eksik, seans sirasinda da gunun son verisi gorulmeli"):
    5 yillik gecmis veriye, GUNCEL (canli) fiyati YANSITAN bir "bugun"
    bari ekler/duzeltir. Gercek kok neden: yfinance, BIST icin en son
    gunun Open/High/Low/Close alanlarini bazen NaN birakiyor (Hacim
    dolu olsa bile) - canli.b.al fiyati kesinlestirmeden once - kod
    bu NaN satirlari otomatik eledigi icin grafik o gunu HIC
    GOSTERMIYORDU. Ayrica, seans devam ederken (gunun barı HENUZ HIC
    olusmadan) da ayni sorun ortaya cikar.
    - hist'in SON satiri NaN Close iceriyorsa: canli fiyatla DOLDURULUR
      (yerine konur).
    - hist'in SON GECERLI satiri bugunden ONCEYSE (bugunku bar hic
      yok): canli fiyatla YENI bir "bugun" bari EKLENIR - AMA SADECE
      KRIPTO disindaki kategoriler icin bugun bir HAFTA ICI GUNSE
      (v2.0.7.291, 12 Eylul 2026, Bahri'nin bulgusu - "hafta sonu
      olmasina ragmen bos bir 12 Eylul goruyorum, 11 Eylul hala yok":
      KESIN KOK NEDEN - BIST/TEFAS/Doviz/Maden HAFTA SONU ISLEM
      GORMEZ, ama bu fonksiyon bunu bilmeden Cuma'nin kapanisini
      TEKRARLAYAN GEREKSIZ bir "Cumartesi" bari ekliyordu - bu, Cuma
      (gercek son islem gunu, orn. 11 Eylul) ile bitisik/CAKISIR gibi
      gorunup GORSEL KARISIKLIK yaratiyordu, kullanici "11 Eylul
      kayip" saniyordu. KRIPTO 7/24 islem gordugu icin ONUN icin
      hafta sonu kontrolu YAPILMIYOR.)
    "Son_Fiyat" sutunu TUM kategorilerde (BIST/TEFAS/Doviz/Maden/
    Kripto) zaten CANLI tutuldugu icin bu fonksiyon KATEGORIDEN
    BAGIMSIZ, tum varlik turlerine ayni sekilde uygulanabilir.
    HERHANGI bir adimda sorun cikarsa hist DEGISTIRILMEDEN (oldugu
    gibi) donuyor - bu ozellik basarisiz olsa bile grafik calismaya
    devam eder."""
    if hist is None or hist.empty or canli_fiyat is None:
        return hist
    try:
        canli_fiyat = float(canli_fiyat)
        if canli_fiyat != canli_fiyat or canli_fiyat <= 0:  # NaN/gecersiz kontrolu
            return hist

        hist = hist.copy()
        _bugun = pd.Timestamp.now(tz=hist.index.tz).normalize() if hist.index.tz else pd.Timestamp.now().normalize()
        _son_close = hist["Close"].iloc[-1]
        _son_tarih = hist.index[-1].normalize()
        _hafta_sonu = _bugun.weekday() >= 5  # 5=Cumartesi, 6=Pazar

        if pd.isna(_son_close):
            # Son satir NaN - canli fiyatla DOLDUR (yerine koy)
            _onceki_close = (float(hist["Close"].iloc[-2])
                             if len(hist) >= 2 and not pd.isna(hist["Close"].iloc[-2])
                             else canli_fiyat)
            hist.loc[hist.index[-1], "Open"] = _onceki_close
            hist.loc[hist.index[-1], "Close"] = canli_fiyat
            hist.loc[hist.index[-1], "High"] = max(_onceki_close, canli_fiyat,
                                                     float(hist["High"].iloc[-1]) if not pd.isna(hist["High"].iloc[-1]) else 0)
            hist.loc[hist.index[-1], "Low"] = min(_onceki_close, canli_fiyat) if pd.isna(hist["Low"].iloc[-1]) else min(_onceki_close, canli_fiyat, float(hist["Low"].iloc[-1]))
        elif _son_tarih < _bugun and not (_hafta_sonu and kategori.upper() != "KRIPTO"):
            # Bugunku bar HIC YOK - yeni bir tane EKLE (seans devam
            # ediyor olabilir ya da henuz gunluk veri yayinlanmadi) -
            # KRIPTO DISINDA hafta sonuysa bu adim ATLANIR.
            _onceki_close = float(_son_close)
            _yeni_satir = {
                "Open": _onceki_close, "Close": canli_fiyat,
                "High": max(_onceki_close, canli_fiyat),
                "Low": min(_onceki_close, canli_fiyat),
            }
            if "Volume" in hist.columns:
                _yeni_satir["Volume"] = 0
            hist.loc[_bugun] = _yeni_satir
        return hist
    except Exception:
        return hist


def render_candle_interactive(hist, ticker, key: str, varsayilan_gun: int = 90, gostergeler_goster: bool = True):
    """candle_fig()'i kullanarak figuru olusturur, SONRA onu ham
    st.plotly_chart YERINE ozel bir HTML+JS sarmalayicisi ile gosterir.

    v2.0.7.281 (8 Eylul 2026, Bahri'nin bulgusu - "iki reboot'a ragmen
    duzelmedi" - v2.0.7.279/280'in "Plotly.js chartDiv.data'yi cozer"
    VARSAYIMI DOGRULANAMADAN yapilmis bir TAHMINDI, YANLIS cikti):
    KESIN, VARSAYIMSIZ COZUM. `fig.to_json()`, 1000+ satirlik sayisal
    dizileri (High/Low/Hacim - artik her zaman 5 yillik veri) duz JSON
    listesi yerine `{{dtype:'f8', bdata:'<base64>'}}` seklinde
    SIKISTIRIYOR (bu, gercek `fig.to_json()` ciktisi incelenerek SOMUT
    olarak dogrulandi). Onceki iki deneme (v2.0.7.279, 280) "Plotly.js
    bunu kendi ic `chartDiv.data`sinda COZUYOR olmali" varsayimina
    dayaniyordu - bu varsayim gercek tarayicida DOGRULANAMADI ve
    goruldugu uzere YANLIS cikti. Bu surumde ARTIK HICBIR VARSAYIMA
    DAYANMIYORUZ: base64 "bdata" JS'in KENDISI tarafindan (Plotly'nin
    ic davranisindan TAMAMEN BAGIMSIZ) COZULUYOR - bu, tarayicilarin
    KENDI standart `atob()` fonksiyonuyla yapilan, Plotly'nin herhangi
    bir surumune/ic davranisina baglı OLMAYAN, garantili bir yontem.
    Bu sayede asenkron `.then()` bekleme karmasikligina da ARTIK GEREK
    YOK - cozme islemi ESZAMANLI ve HEMEN yapiliyor.
    - (1) Eksen etiketleri: candle_fig()'te acikca showticklabels/
      tickfont + yeterli sol kenar bosluğu (margin) ayarlandi.
    - (2)+(3) Y ekseni: HER tekerlek hareketinde, o an GORUNEN X
      araligindaki (dogru COZULMUS) High/Low/Hacim degerlerinden
      YENIDEN hesaplaniyor.
    - (4) Yakinlastirma siniri "Periyot" secimine BAGLI DEGIL - cagiran
      taraf HER ZAMAN 5 yillik (ya da mevcut olan TUM) veriyi geciyor.
      Min pencere: 7 gun.
    - (5) Tarih araligi gostergesi: grafigin ALTINDA, guncel baslangic-
      bitis tarihi ve gun sayisi gosteriliyor.
    - (6) Tik ile ac/kapa: grafige TIKLANINCA tekerlegin "grafigi
      yakinlastirma" MI yoksa "sayfayi kaydirma" MI yapacagi TERSINE
      cevriliyor.
    JS herhangi bir nedenle calismazsa kullanici yine de "Periyot"
    dugmeleriyle araligi degistirebilir - bu ozellik basarisiz olsa
    bile uygulama islevini kaybetmez.

    v2.0.7.301 (14 Eylul 2026, O&M4, Bahri'nin talebi - "grafiği açtığım
    tarih aralığına göre yorum yapılmalı"): Grafik artik SADECE tek
    yonlu (Python -> tarayici) degil, ayni zamanda fare tekerlegiyle
    secilen g/orunen tarih araligini TARAYICIDAN PYTHON'A da bildiriyor.
    Bu, npm/React derlemesi OLMADAN, Streamlit'in kendi belgelenmis
    postMessage protokolu ELLE uygulanarak yapildi (componentReady/
    setComponentValue/setFrameHeight) - GERCEK bir tarayicida
    (Playwright + Chromium, yerel plotly.js ile - CDN degil, ayni
    v2.0.7.283 nedeniyle) uctan uca DOGRULANDI: relayout -> 600ms
    debounce -> Python'da deger goruldu, sozde/varsayimsal degil.
    Debounce (600ms) BILEREK eklendi - eklenmeseydi HER tekerlek
    hareketinde tam sayfa yeniden calisirdi (Streamlit rerun), zumu
    kesintiye ugratirdi. 'Tek app.py' kuraliyla celismemesi icin
    bilesenin index.html'i GIT REPOSUNA eklenmiyor - /tmp altinda
    (anahtar/key basina bir kez) calisma zamaninda olusturuluyor.
    JS bu koprude BASARISIZ olursa (ornegin eski bir tarayici) zoom
    araligi Python'a hic ulasmaz - cagiran taraf None alir ve
    NOMINAL Periyot secimine (eskisi gibi) duser, ozellik kaybolmaz.

    Donus degeri: (fig, zoom_araligi). zoom_araligi ya None (henuz
    zumlenmedi/JS basarisiz oldu) ya da {"baslangic":"YYYY-MM-DD",
    "bitis":"YYYY-MM-DD","gun":int} sozlugu."""
    # v2.0.7.460 (12 Aralik 2026, Bahri'nin talebi): Almanya surumundeki gibi gosterge secimi
    # (MA20/MA50, Bollinger, RSI paneli, MACD paneli). Varsayilan: yalniz MA (eski gorunum).
    _gst = None
    if gostergeler_goster and hist is not None and not hist.empty and all(c in hist.columns for c in ("Open", "High", "Low", "Close")):
        _gk = st.columns(4)
        _gst = {
            "ma": _gk[0].checkbox("MA20 / MA50", value=True, key=f"gst_ma_{key}"),
            "boll": _gk[1].checkbox("Bollinger bantları", value=False, key=f"gst_boll_{key}"),
            "rsi": _gk[2].checkbox("RSI paneli", value=False, key=f"gst_rsi_{key}"),
            "macd": _gk[3].checkbox("MACD paneli", value=False, key=f"gst_macd_{key}"),
        }
    fig = candle_fig(hist, ticker, varsayilan_gun=varsayilan_gun, gostergeler=_gst)
    if fig is None:
        return None, None

    import re, tempfile
    _has_volume = any(getattr(t, "yaxis", None) == "y2" for t in fig.data)
    _yukseklik = int(fig.layout.height or 480)
    # v2.0.7.293: son mumun tam gorunmesi icin sag kenara 12 saatlik
    # tampon eklendi (candle_fig()'in kendi ic x-ekseni ayarindaki AYNI
    # duzeltmeyle tutarli).
    _son_tarih_ms = int(hist.index[-1].timestamp() * 1000) + (12 * 60 * 60 * 1000)
    _tam_baslangic_ms = int(hist.index[0].timestamp() * 1000)
    _min_pencere_ms = 7 * 24 * 60 * 60 * 1000  # en az 7 gunluk pencere

    _fig_json = fig.to_json()
    _div_id = f"ts_candle_{re.sub(r'[^a-zA-Z0-9]', '_', key)}"
    _plotly_js = _plotly_js_govde_yukle()

    _html = f"""
    <div id="{_div_id}" style="width:100%;height:{_yukseklik}px;"></div>
    <div style="display:flex;justify-content:space-between;align-items:center;
                padding:8px 6px 2px 6px;">
        <span id="{_div_id}_tarih"
              style="font-size:15px;font-weight:700;color:#1b2a4a;
                     background:#eef1fb;padding:4px 10px;border-radius:6px;">—</span>
        <span id="{_div_id}_mod"
              style="font-size:12px;font-weight:600;color:#6c7a9c;">Tekerlek: Sayfa kaydırma (yakınlaştırmak için grafiğe tıklayın)</span>
    </div>
    <script>
    {_plotly_js}
    </script>
    <script>
    (function() {{
        // v2.0.7.301: Streamlit ozel bilesen protokolu - ELLE (npm/React
        // OLMADAN) uygulaniyor. Playwright ile GERCEK tarayicida
        // dogrulandi (bkz. fonksiyonun docstring'i).
        function sendMessageToStreamlit(type, data) {{
            var outData = Object.assign({{isStreamlitMessage: true, type: type}}, data || {{}});
            window.parent.postMessage(outData, "*");
        }}
        function setComponentValue(value) {{
            sendMessageToStreamlit("streamlit:setComponentValue", {{value: value, dataType: "json"}});
        }}

        // v2.0.7.283: Plotly.js artik YUKARIDA, CDN'den DEGIL,
        // repoya gomulu yerel dosyadan (_plotly_js_govde_yukle())
        // dogrudan gomuldu - bu script bloğu calistiginda Plotly
        // HER ZAMAN hazir, hicbir ag/CDN riski yok.
        var figData = {_fig_json};
        var chartDiv = document.getElementById("{_div_id}");
        var tarihDiv = document.getElementById("{_div_id}_tarih");
        var modDiv   = document.getElementById("{_div_id}_mod");

        var SON_TARIH_MS = {_son_tarih_ms};
        var TAM_BASLANGIC_MS = {_tam_baslangic_ms};
        var MIN_PENCERE_MS = {_min_pencere_ms};
        var TAM_PENCERE_MS = SON_TARIH_MS - TAM_BASLANGIC_MS;
        // v2.0.7.453 (Bahri): tekerlek ONCE kapali (sayfa kayar); grafige tiklaninca yakinlastirma acilir,
        // tekrar tiklaninca kapanir.
        var tekerlekYakinlastirmaAktif = false;
        var mevcutPencereMsTakip = {int(varsayilan_gun)} * 24 * 60 * 60 * 1000;
        if (mevcutPencereMsTakip > TAM_PENCERE_MS) mevcutPencereMsTakip = TAM_PENCERE_MS;

        // v2.0.7.281: base64 "bdata"yi TARAYICININ KENDI standart
        // atob() fonksiyonuyla COZUP duz bir JS dizisine ceviren
        // VARSAYIMSIZ yardimci fonksiyon - Plotly'nin surumune/ic
        // davranisina HIC bagimli degil.
        // v2.0.7.284 (8 Eylul 2026, Bahri'nin bulgusu - "hacim barlari
        // yine bozuluyor", KESIN kok neden bulundu): fig.to_json(),
        // TAM SAYI degerli dizileri (Hacim - hisse adedi hep tam sayi
        // olur) `dtype:'f8'` (8 baytlik float) YERINE `dtype:'i4'`
        // (4 baytlik tam sayi) ile kodluyormus - bu, Fiyat (High/Low,
        // hep ondalikli) icin 'f8' kullanilirken Hacim icin FARKLI bir
        // format secildigi anlamina geliyor. `alanCoz()` HER ZAMAN
        // Float64Array (8 bayt/eleman) varsayiyordu - Hacim'in 4
        // baytlik verisiyle karsilasinca "byte length ... multiple of
        // 8 olmali" JS HATASI firlatiyordu (gercek Chromium'da SOMUT
        // olarak yakalandi). Cozum: dtype alanina BAKARAK doğru
        // TypedArray'i (Int32Array, Float32Array, vb.) secen TAM
        // kapsamli bir cozucu yazildi.
        var DTYPE_HARITASI = {{
            'f8': Float64Array, 'f4': Float32Array,
            'i1': Int8Array, 'i2': Int16Array, 'i4': Int32Array,
            'u1': Uint8Array, 'u2': Uint16Array, 'u4': Uint32Array,
        }};
        function alanCoz(alan) {{
            if (Array.isArray(alan)) return alan;
            if (alan && typeof alan === 'object' && typeof alan.bdata === 'string') {{
                var ikiliMetin = atob(alan.bdata);
                var arabellek = new ArrayBuffer(ikiliMetin.length);
                var gorunum = new Uint8Array(arabellek);
                for (var i = 0; i < ikiliMetin.length; i++) {{
                    gorunum[i] = ikiliMetin.charCodeAt(i);
                }}
                var TipDizisi = DTYPE_HARITASI[alan.dtype] || Float64Array;
                return Array.from(new TipDizisi(arabellek));
            }}
            return [];
        }}

        // v2.0.7.460: TUM paneller (fiyat, hacim/akis, RSI, MACD) icin genel Y olcekleme.
        // RSI gibi sabit eksenler layout.meta.sabit_y ile bildirilir; Plotly cizince layout
        // degistigi icin liste CIZIMDEN ONCE okunur.
        var sabitY = (figData.layout && figData.layout.meta && figData.layout.meta.sabit_y) || [];
        var seriler = [];
        for (var i = 0; i < figData.data.length; i++) {{
            var tr = figData.data[i];
            var ek = (tr.yaxis || "y").replace("y", "yaxis");
            var xs = Array.isArray(tr.x) ? tr.x : alanCoz(tr.x);
            var ys = [];
            if (tr.type === 'candlestick') {{ ys.push(alanCoz(tr.high)); ys.push(alanCoz(tr.low)); }}
            else {{ ys.push(alanCoz(tr.y)); }}
            seriler.push({{ek: ek, x: xs.map(function (v) {{ return new Date(v).getTime(); }}), ys: ys, bar: tr.type === 'bar'}});
        }}

        function gorunenYAraligiHesapla(baslangicMs, bitisMs) {{
            var m = {{}};
            seriler.forEach(function (sr) {{
                if (sabitY.indexOf(sr.ek) >= 0) return;
                var r = m[sr.ek] || (m[sr.ek] = {{lo: null, hi: null, bar: false}});
                if (sr.bar) r.bar = true;
                for (var i = 0; i < sr.x.length; i++) {{
                    if (sr.x[i] < baslangicMs || sr.x[i] > bitisMs) continue;
                    for (var k = 0; k < sr.ys.length; k++) {{
                        var v = sr.ys[k][i];
                        if (v === null || v === undefined || v !== v) continue;
                        if (r.lo === null || v < r.lo) r.lo = v;
                        if (r.hi === null || v > r.hi) r.hi = v;
                    }}
                }}
            }});
            var sonuc = {{}};
            Object.keys(m).forEach(function (ek) {{
                var r = m[ek]; if (r.lo === null) return;
                var lo = r.lo, hi = r.hi;
                if (r.bar) {{ lo = Math.min(lo, 0); hi = Math.max(hi, 0); }}
                var pay = (hi - lo) * 0.05 || Math.abs(hi) * 0.01 || 1;
                var fiyatEkseni = (ek === 'yaxis');
                sonuc[ek + '.range'] = fiyatEkseni ? [lo * 0.99, hi * 1.01]
                                                   : [(r.bar && lo === 0) ? 0 : lo - pay, hi + pay];
                sonuc[ek + '.autorange'] = false;
            }});
            return sonuc;
        }}

        // v2.0.7.301: fare tekerlegiyle secilen araligi Python'a
        // bildiren fonksiyon - DEBOUNCE'lu (600ms) cagriliyor, HER
        // tekerlek hareketinde degil (yoksa her hareket bir Streamlit
        // rerun'u tetikler, zumu kesintiye ugratirdi).
        var _zoomGonderZamanlayici = null;
        function zoomDegeriGonder() {{
            var xr = chartDiv.layout.xaxis.range;
            if (!xr) return;
            var b = new Date(xr[0]), s = new Date(xr[1]);
            var gunSayisi = Math.round((s - b) / (24*60*60*1000));
            setComponentValue({{
                baslangic: b.toISOString().slice(0, 10),
                bitis: s.toISOString().slice(0, 10),
                gun: gunSayisi
            }});
        }}

        function tarihEtiketiGuncelle() {{
            var xr = chartDiv.layout.xaxis.range;
            if (!xr) return;
            var b = new Date(xr[0]), s = new Date(xr[1]);
            var gunSayisi = Math.round((s - b) / (24*60*60*1000));
            var fmt = function(d) {{
                return d.toLocaleDateString('tr-TR', {{day:'2-digit', month:'short', year:'numeric'}});
            }};
            tarihDiv.textContent = fmt(b) + " – " + fmt(s) + "  (" + gunSayisi + " gün)";

            if (_zoomGonderZamanlayici) clearTimeout(_zoomGonderZamanlayici);
            _zoomGonderZamanlayici = setTimeout(zoomDegeriGonder, 600);
        }}

        var icGuncelleme = false;
        figData.layout.dragmode = 'pan';   // v2.0.7.460: surukleyerek kaydirma (DE grafigindeki gibi)
        Plotly.newPlot(chartDiv, figData.data, figData.layout,
            {{responsive: true, scrollZoom: false, displaylogo: false}}).then(function () {{
            var xr0 = chartDiv.layout.xaxis.range;
            if (xr0) {{
                icGuncelleme = true;
                Plotly.relayout(chartDiv, gorunenYAraligiHesapla(new Date(xr0[0]).getTime(), new Date(xr0[1]).getTime()))
                    .then(function () {{ icGuncelleme = false; }}, function () {{ icGuncelleme = false; }});
            }}
        }});

        tarihEtiketiGuncelle();
        chartDiv.on('plotly_relayout', function (e) {{
            if (!icGuncelleme && e && e['xaxis.range[0]'] !== undefined && e['xaxis.range[1]'] !== undefined) {{
                // kullanici surukledi/kaydirdi: sinirlar icinde tut, Y eksenlerini gorunen araliga gore yeniden olcekle
                var b = new Date(e['xaxis.range[0]']).getTime(), z = new Date(e['xaxis.range[1]']).getTime(), w = z - b;
                if (b < TAM_BASLANGIC_MS) {{ b = TAM_BASLANGIC_MS; z = b + w; }}
                if (z > SON_TARIH_MS) {{ z = SON_TARIH_MS; b = z - w; }}
                mevcutPencereMsTakip = w;
                var g2 = gorunenYAraligiHesapla(b, z);
                g2['xaxis.range'] = [new Date(b).toISOString(), new Date(z).toISOString()];
                icGuncelleme = true;
                Plotly.relayout(chartDiv, g2).then(function () {{ icGuncelleme = false; }}, function () {{ icGuncelleme = false; }});
            }}
            tarihEtiketiGuncelle();
        }});

        chartDiv.addEventListener('click', function() {{
            tekerlekYakinlastirmaAktif = !tekerlekYakinlastirmaAktif;
            modDiv.textContent = tekerlekYakinlastirmaAktif
                ? "Tekerlek: Yakınlaştırma (kapatmak için grafiğe tıklayın)"
                : "Tekerlek: Sayfa kaydırma (yakınlaştırmak için grafiğe tıklayın)";
        }});

        chartDiv.addEventListener('wheel', function(evt) {{
            if (!tekerlekYakinlastirmaAktif) return;  // sayfa normal kaysin
            evt.preventDefault();

            var carpan = evt.deltaY > 0 ? 1.15 : 0.87;
            var yeniPencereMs = mevcutPencereMsTakip * carpan;
            yeniPencereMs = Math.max(MIN_PENCERE_MS, Math.min(TAM_PENCERE_MS, yeniPencereMs));
            mevcutPencereMsTakip = yeniPencereMs;  // ESZAMANLI guncelle

            var _bitisMs = Math.min(new Date(chartDiv.layout.xaxis.range[1]).getTime(), SON_TARIH_MS);
            var yeniBaslangicMs = _bitisMs - yeniPencereMs;
            if (yeniBaslangicMs < TAM_BASLANGIC_MS) {{ yeniBaslangicMs = TAM_BASLANGIC_MS; _bitisMs = Math.min(SON_TARIH_MS, yeniBaslangicMs + yeniPencereMs); }}
            var _guncelleme = gorunenYAraligiHesapla(yeniBaslangicMs, _bitisMs);
            _guncelleme['xaxis.range'] = [new Date(yeniBaslangicMs).toISOString(), new Date(_bitisMs).toISOString()];
            icGuncelleme = true;
            Plotly.relayout(chartDiv, _guncelleme).then(function () {{ icGuncelleme = false; }}, function () {{ icGuncelleme = false; }});
        }}, {{passive: false}});

        // v2.0.7.301: bilesen protokolu - HAZIR ve YUKSEKLIK bildirimi.
        // Gercek yukseklik onceden bilindigi (Python tarafinda
        // hesaplandigi) icin dinamik olcum yerine SABIT deger
        // gonderiliyor - eski components.html(height=...) ile AYNI.
        sendMessageToStreamlit("streamlit:componentReady", {{apiVersion: 1}});
        sendMessageToStreamlit("streamlit:setFrameHeight", {{height: {_yukseklik + 35}}});
    }})();
    </script>
    """
    # v2.0.7.301: components.html() YERINE declare_component() - ilki
    # tek yonlu (Python->JS), ikincisi JS->Python donus degeri
    # destekliyor (zoom araligi icin sart). 'Tek app.py' kuraliyla
    # celismemek icin index.html GIT'E EKLENMIYOR, /tmp altinda anahtar
    # basina bir klasorde calisma zamaninda yaziliyor (ayni klasor
    # tekrar tekrar kullanilir, disk sismez).
    _guvenli_anahtar = re.sub(r'[^a-zA-Z0-9_]', '_', key)
    # v2.0.7.460: bilesen adi/klasoru ICERIK ozetini de tasir. Eskiden ayni anahtarla HTML yeniden yazilsa bile
    # tarayicidaki iframe ayni kaldigi icin grafik degismiyordu (Playwright ile gercek tarayicida gorulduktan sonra
    # duzeltildi: gosterge/periyot degisince iframe yeniden yuklenir). Ayni icerik = ayni iframe, yani Python'daki
    # baska bir tiklama (orn. Grafigi Yorumla) kullanicinin yakinlastirmasini bozmaz. Ayni anahtarin eski varyantlari
    # silinir (her klasorde 4.8 MB'lik Plotly.js var; disk sismesin).
    import hashlib, shutil
    _ozet = hashlib.md5(_html.encode("utf-8")).hexdigest()[:10]
    _kok_dizin = os.path.join(tempfile.gettempdir(), "tso_zoom_bilesen")
    _dizin_adi = f"{_guvenli_anahtar}__{_ozet}"
    _bilesen_dizin = os.path.join(_kok_dizin, _dizin_adi)
    os.makedirs(_bilesen_dizin, exist_ok=True)
    _index_yolu = os.path.join(_bilesen_dizin, "index.html")
    if not os.path.exists(_index_yolu):
        with open(_index_yolu, "w", encoding="utf-8") as _f:
            _f.write(_html)
    try:
        for _d in os.listdir(_kok_dizin):
            if _d != _dizin_adi and _d.rsplit("__", 1)[0] == _guvenli_anahtar:
                shutil.rmtree(os.path.join(_kok_dizin, _d), ignore_errors=True)
    except Exception:
        pass
    _bilesen = components.declare_component(f"tso_zoom_{_dizin_adi}", path=_bilesen_dizin)
    _zoom_araligi = _bilesen(default=None, key=f"zoom_state_{_guvenli_anahtar}_{_ozet}")
    return fig, _zoom_araligi


# v2.0.7.435: fiilen islem gormeyen BIST hissesinde Yahoo satirlari / teknik gostergeler gizlenir (bkz. islem_gormuyor)
from islem_gormuyor import (satir_kapali_mi as _kapali_mi, yahoo_satirlarini_ayikla as _yahoo_ayikla,
                            GIZLENDI_NOTU as _GIZLENDI_NOTU)


def _skor_bilesim_ic_html(kapali, teknik, temel, temel_etiket="Temettü"):
    """Skor Bilesimi kartinin Teknik/Temel satirlari. Islem gormeyen hissede (skor 0'a sabit) bu dokum bayat veriden
    uretildigi icin gosterilmez."""
    if kapali:
        return ("<small style='color:#6c7a9c'>Optima Skor, hisse işlem görmediği için 0'a sabitlenmiştir; "
                "teknik ve temel skor bileşimi gösterilmiyor.</small><br>")
    return (f"<small style='color:#6c7a9c'>Teknik Skor (RSI + Momentum + Vol + Hacim/DD)</small><br>"
            f"<b style='font-size:20px;color:#1b2a4a'>{fmt_tr(teknik,1)} / 75</b><br><br>"
            f"<small style='color:#6c7a9c'>Temel Skor (F/K + PD/DD + {temel_etiket})</small><br>"
            f"<b style='font-size:20px;color:#1b2a4a'>{fmt_tr(temel,1)} / 25</b><br>")


def render_teknik_gostergeler(d, son_fiyat):
    """v2.0.3.2: Detay panelinde Teknik Gostergeler tablosu (expander icinde).

    d: enrich() ciktisi (dict)
    son_fiyat: float - mevcut fiyat (52H yakinliği icin)

    Expander varsayilan kapali; kullanici "Goster"e tiklarsa acilir.
    Sutunlar: Gosterge | Deger
    """
    def _fmt(v, fmt="{:.4f}"):
        if v is None or (isinstance(v, float) and pd.isna(v)):
            return "—"
        try:
            # v2.0.7.60 - Turkce format: fmt parametresindeki ondalik
            # basamak sayisini koru, virgul ayiraciyla goster.
            _ondalik = int(fmt.split(".")[1][0]) if "." in fmt else 2
            return fmt_tr(float(v), _ondalik)
        except Exception:
            return "—"

    # 52H yakinlik etiketi
    w52h_str = _fmt(d.get("week52_high"))
    w52l_str = _fmt(d.get("week52_low"))
    w52_pct = d.get("week52_pct")
    if w52_pct is not None and d.get("week52_high"):
        if w52_pct >= 90:
            w52_note = f"<span style='color:#27ae60;font-size:11px'>(tepeye %{w52_pct:.0f} yakin)</span>"
        elif w52_pct <= 10:
            w52_note = f"<span style='color:#e74c3c;font-size:11px'>(dipe %{100-w52_pct:.0f} yakin)</span>"
        else:
            w52_note = f"<span style='color:#6c7a9c;font-size:11px'>(araliktaki konum: %{w52_pct:.0f})</span>"
        w52h_full = f"{w52h_str} ₺ {w52_note}"
    else:
        w52h_full = f"{w52h_str} ₺" if w52h_str != "—" else "—"

    # Max DD - renkli
    max_dd = d.get("max_dd")
    if max_dd is not None:
        dd_clr = "#e74c3c" if max_dd < -50 else "#f39c12" if max_dd < -30 else "#27ae60"
        dd_adj = d.get("dd_adj", 0)
        adj_note = f" <span style='color:{dd_clr};font-size:11px'>({dd_adj:+d} skor)</span>" if dd_adj != 0 else ""
        dd_str = f"<span style='color:{dd_clr}'><b>{fmt_tr(max_dd,1)}%</b></span>{adj_note}"
    else:
        dd_str = "—"

    # MA20/MA50 - MA20'ye gore trend
    ma20_val = d.get("ma20")
    ma50_val = d.get("ma50")
    if ma20_val is not None:
        ma20_clr = "#27ae60" if son_fiyat >= ma20_val else "#e74c3c"
        ma20_str = f"<span style='color:{ma20_clr}'><b>{_fmt(ma20_val)} ₺</b></span>"
    else:
        ma20_str = "—"
    if ma50_val is not None:
        ma50_clr = "#27ae60" if son_fiyat >= ma50_val else "#e74c3c"
        ma50_str = f"<span style='color:{ma50_clr}'><b>{_fmt(ma50_val)} ₺</b></span>"
    else:
        ma50_str = "—"

    rows = [
        ("MA20 (Trend Cizgisi)",     ma20_str),
        ("MA50",                      ma50_str),
        ("52H Yüksek",                w52h_full),
        ("52H Düşük",                 f"{w52l_str} ₺" if w52l_str != "—" else "—"),
        ("Max Drawdown (1Y)",         dd_str),
        ("MACD",                      _fmt(d.get("macd"), "{:.4f}")),
    ]

    table_html = '<table class="kap-table" style="margin-top:6px">'
    for k, v in rows:
        table_html += f"<tr><td style='width:45%'>{k}</td><td>{v}</td></tr>"
    table_html += '</table>'

    with st.expander("Teknik Göstergeleri Göster", expanded=False):
        st.markdown(table_html, unsafe_allow_html=True)
        st.caption(
            "MA: Hareketli Ortalama (fiyat MA'nın üzerinde = yukseliş trendi). "
            "52H: Son 1 yılın en yüksek ve en düşük noktaları. "
            "Max Drawdown: Tepe noktasından en derin dip noktasına düşüş yüzdesi. "
            "MACD: Momentum göstergesi."
        )



def _simple_portfolio(portfolio, df_uni):
    """Gelir hesabı yapılamadığında sade portföy tablosu."""
    rows = []
    for pos in portfolio:
        tkr = pos["ticker"]
        match = df_uni[df_uni["Ticker"] == tkr]
        cur = float(match["Son_Fiyat"].iloc[0]) if not match.empty else 0.0
        mal = float(pos["maliyet"]); ad = float(pos["adet"])
        rows.append({
            "Ticker": tkr, "Adet": ad, "Alış": mal, "Güncel": cur,
            "K/Z %": round((cur/mal-1)*100, 2) if mal > 0 else 0.0,
            "K/Z (₺)": round((cur-mal)*ad, 2),
            "Toplam": round(cur*ad, 2),
        })
    if rows:
        df_p = pd.DataFrame(rows)
        df_p_g = df_p.copy()
        for _c, _dec in [("Alış",4),("Güncel",4),("Toplam",2),("K/Z (₺)",2)]:
            df_p_g[_c] = df_p_g[_c].apply(lambda v: fmt_tr(v, _dec))
        df_p_g["K/Z %"] = df_p_g["K/Z %"].apply(lambda v: fmt_tr_isaretli(v,2,yuzde=True))
        st.dataframe(df_p_g, width='stretch', hide_index=True)
        c1, c2 = st.columns(2)
        c1.metric("Toplam Değer", f"{fmt_tr(df_p['Toplam'].sum())} ₺")
        c2.metric("Toplam K/Z", fmt_tr_isaretli(df_p['K/Z (₺)'].sum())+" ₺")

def fmt_tr(val, decimals=2):
    """Float -> Türkçe format: 1.234,56
    v2.0.7.76 (Bahri'nin talebi): eskiden eksik/None deger icin "—"
    isareti gosteriliyordu - artik hicbir isaret yok, hucre BOS kalir
    (emoji/widget yok kuraliyla ayni ruhta: sistemde gereksiz gorsel
    isaretleyici olmasin)."""
    if val is None or (isinstance(val, float) and pd.isna(val)):
        return ""
    sign = "-" if val < 0 else ""
    s = f"{abs(val):,.{decimals}f}"          # "1,234.56"
    s = s.replace(",", "X").replace(".", ",").replace("X", ".")
    return sign + s

def fmt_tr_isaretli(val, decimals=2, yuzde=False):
    """v2.0.7.60 - Türkçe format + acik +/- isareti (eskiden "%+.2f" gibi
    Ingilizce format spec'leri kullanilan onlarca yerde tek noktadan
    tekrar kullanilir: 1A Getiri%, K/Z, MACD degisimi vb."""
    if val is None or (isinstance(val, float) and pd.isna(val)):
        return ""
    try:
        val = float(val)
    except (TypeError, ValueError):
        return str(val)
    taban = fmt_tr(abs(val), decimals)
    isaret = "+" if val > 0 else ("-" if val < 0 else "")
    return f"{isaret}{taban}{'%' if yuzde else ''}"

def parse_tr(s):
    """Türkçe format string -> float: '1.234,56' -> 1234.56"""
    try:
        return float(str(s).replace(".", "").replace(",", "."))
    except Exception:
        return 0.0


def load_portfolio(user_id: int = None) -> list:
    """
    Kullanıcıya özel portföyü SQLite'tan çeker.
    Eski portfolio.json varsa ilk çalıştırmada migrate eder.
    """
    from db import get_conn
    if user_id is None:
        user_id = (_cur_user or {}).get("id")
    if not user_id:
        return []

    # Eski JSON'dan tek seferlik migration
    if os.path.exists(PORTFOLIO_FILE):
        try:
            with open(PORTFOLIO_FILE) as f:
                old_data = json.load(f)
            if old_data:
                conn = get_conn()
                existing = conn.execute(
                    "SELECT COUNT(*) FROM portfolio WHERE user_id=?", (user_id,)
                ).fetchone()[0]
                if existing == 0:
                    df_u = load_universe()
                    for pos in old_data:
                        t = str(pos.get("ticker","")).strip()
                        if not t: continue
                        cat = "BIST"
                        if not df_u.empty:
                            m = df_u[df_u["Ticker"]==t]
                            if not m.empty:
                                cat = str(m["Kategori"].iloc[0])
                        conn.execute(
                            "INSERT INTO portfolio (user_id,asset_type,ticker,quantity,avg_cost) "
                            "VALUES (?,?,?,?,?)",
                            (user_id, cat, t,
                             float(pos.get("adet",0)),
                             float(pos.get("maliyet",0)))
                        )
                    conn.commit()
                conn.close()
            os.rename(PORTFOLIO_FILE, PORTFOLIO_FILE + ".migrated")
        except Exception:
            pass

    conn = get_conn()
    # v2.0.7.246: purchase_date/unit_type migration artik init_db()'de
    # (oturum basina 1 kez) yapiliyor - bkz. db.py'deki not. Burada HER
    # SAYFA YENILEMESINDE tekrar denenmesi Supabase'e gereksiz 2 ekstra
    # round-trip yaptiriyordu, ki bu "popup onaylandiktan/reddedildikten
    # sonra uzun bekleme" sikayetinin bir baska katkida bulunani idi.
    rows = conn.execute(
        "SELECT id, asset_type, ticker, quantity, avg_cost, note, added_at, "
        "COALESCE(purchase_date,'') as purchase_date, "
        "COALESCE(unit_type,'Adet') as unit_type "
        "FROM portfolio WHERE user_id=? ORDER BY purchase_date ASC, added_at ASC",
        (user_id,)
    ).fetchall()
    conn.close()
    return [dict(r) for r in rows]


def add_portfolio_item(ticker: str, adet: float, maliyet: float,
                        asset_type: str = "BIST", note: str = "",
                        purchase_date: str = "", unit_type: str = "Adet") -> bool:
    from db import get_conn
    user_id = (_cur_user or {}).get("id")
    if not user_id: return False
    conn = get_conn()
    for _col in ["purchase_date TEXT DEFAULT ''", "unit_type TEXT DEFAULT 'Adet'"]:
        try:
            conn.execute(f"ALTER TABLE portfolio ADD COLUMN {_col}")
            conn.commit()
        except Exception:
            pass
    conn.execute(
        "INSERT INTO portfolio (user_id,asset_type,ticker,quantity,avg_cost,note,purchase_date,unit_type) "
        "VALUES (?,?,?,?,?,?,?,?)",
        (user_id, asset_type, ticker.strip().upper(), adet, maliyet, note, purchase_date, unit_type)
    )
    conn.commit(); conn.close()
    return True


def delete_portfolio_item(item_id: int) -> bool:
    from db import get_conn
    user_id = (_cur_user or {}).get("id")
    if not user_id: return False
    conn = get_conn()
    conn.execute(
        "DELETE FROM portfolio WHERE id=? AND user_id=?", (item_id, user_id)
    )
    conn.commit(); conn.close()
    return True


def update_portfolio_item(item_id: int, adet: float, maliyet: float,
                           purchase_date: str = "", unit_type: str = "Adet",
                           note: str = None) -> dict:
    """v2.0.7.114 (Bahri'nin talebi): açık bir pozisyonun giriş bilgilerini
    (miktar, maliyet, alış tarihi, birim türü, not) sonradan düzeltebilmek
    için - ör. yanlış girilmiş bir maliyeti ya da tarihi elden düzeltmek.
    Ticker/asset_type KASITLI OLARAK degistirilemez (varlığın kendisini
    değiştirmek "düzeltme" değil, sil+yeniden-ekle olmalı - farklı bir
    işlem)."""
    from db import get_conn
    user_id = (_cur_user or {}).get("id")
    if not user_id:
        return {"basari": False, "hata": "Oturum bulunamadı."}
    try:
        adet = float(adet); maliyet = float(maliyet)
    except (TypeError, ValueError):
        return {"basari": False, "hata": "Geçersiz miktar/maliyet."}
    if adet <= 0:
        return {"basari": False, "hata": "Miktar 0'dan büyük olmalı."}
    if maliyet <= 0:
        return {"basari": False, "hata": "Maliyet 0'dan büyük olmalı."}
    conn = get_conn()
    try:
        if note is None:
            _cur = conn.execute(
                "UPDATE portfolio SET quantity=?, avg_cost=?, purchase_date=?, unit_type=? "
                "WHERE id=? AND user_id=?",
                (adet, maliyet, purchase_date, unit_type, item_id, user_id)
            )
        else:
            _cur = conn.execute(
                "UPDATE portfolio SET quantity=?, avg_cost=?, purchase_date=?, unit_type=?, note=? "
                "WHERE id=? AND user_id=?",
                (adet, maliyet, purchase_date, unit_type, note, item_id, user_id)
            )
        # v2.0.7.116 - KRITIK DUZELTME (Bahri'nin bulgusu, HTS ornegi, 31
        # Temmuz 2026: Duzelt formuyla maliyeti degistirdi, kaydet dedi,
        # tabloda hic degismedi - hicbir hata da gorunmedi). Eskiden bu
        # fonksiyon UPDATE'i hicbir try/except OLMADAN calistiriyordu -
        # bir hata olsaydi Streamlit'in kirmizi traceback kutusu cikardi,
        # AMA rowcount==0 (yani "WHERE id=? AND user_id=?" hicbir satirla
        # eslesmedi - ornegin item_id/user_id uyumsuzlugu) durumunda
        # HATASIZ ama ETKISIZ bir UPDATE calisiyordu - hic satir
        # degismedi, hic hata da firlamadi, "basari: True" donuyordu.
        # Artik rowcount kontrol ediliyor + yazdiktan hemen sonra satir
        # tekrar okunup GERCEKTEN degisip degismedigi dogrulaniyor.
        if _cur.rowcount == 0:
            conn.rollback(); conn.close()
            return {"basari": False,
                    "hata": "Güncelleme hiçbir satırı etkilemedi (kayıt bulunamadı ya da "
                            "size ait değil) - hiçbir değer değiştirilmedi."}
        conn.commit()
        _dogrula = conn.execute(
            "SELECT quantity, avg_cost FROM portfolio WHERE id=? AND user_id=?",
            (item_id, user_id)
        ).fetchone()
        conn.close()
        if _dogrula is None or round(float(_dogrula["avg_cost"]), 6) != round(maliyet, 6):
            return {"basari": False,
                    "hata": "Kayıt güncellendi ama doğrulama okuması beklenen değeri "
                            "göstermiyor - lütfen sayfayı yenileyip tekrar kontrol edin."}
        return {"basari": True}
    except Exception as e:
        try:
            conn.rollback(); conn.close()
        except Exception:
            pass
        return {"basari": False, "hata": f"Veritabanı hatası: {type(e).__name__}: {e}"}


def clear_portfolio() -> bool:
    from db import get_conn
    user_id = (_cur_user or {}).get("id")
    if not user_id: return False
    conn = get_conn()
    conn.execute("DELETE FROM portfolio WHERE user_id=?", (user_id,))
    conn.commit(); conn.close()
    return True


def save_portfolio(p):
    """Geriye dönük uyumluluk — artık kullanılmıyor."""
    pass

def load_email_cfg(user_id=None):
    """E-posta ayarlarini yukle.

    v1.9.8: Kullanici saatleri (times) Supabase'den gelir, SMTP credentials
    Streamlit Secrets'tan. Saat ayarlari kalici (logout sonrasi kaybolmaz).

    Args:
        user_id: Kullanici ID'si. Verilmezse default saatler kullanilir.
    """
    # 1) Önce secrets.toml (Streamlit Cloud)
    cfg = {"address":"", "smtp_host":"smtp.gmail.com", "smtp_port":587,
           "smtp_user":"", "smtp_pass":"", "times":["08:30","11:30"], "tcmb_key":""}
    try:
        s = st.secrets
        _es = dict(s.get("email", {}) or {})
        email_user = (s.get("EMAIL_USER") or s.get("SMTP_USER")
                      or s.get("smtp_user")
                      or _es.get("smtp_user") or "")
        email_pass = (s.get("EMAIL_PASS") or s.get("SMTP_PASS")
                      or s.get("smtp_pass")
                      or _es.get("smtp_pass") or "")
        email_addr = (s.get("EMAIL_ADDRESS") or s.get("address")
                      or s.get("ADMIN_EMAIL")
                      or _es.get("address") or "")
        smtp_host  = (s.get("SMTP_HOST") or _es.get("smtp_host","smtp.gmail.com"))
        smtp_port  = int(s.get("SMTP_PORT") or _es.get("smtp_port", 587))
        if email_user and email_pass:
            cfg = {
                "address":   email_addr or email_user,
                "smtp_host": smtp_host,
                "smtp_port": smtp_port,
                "smtp_user": email_user,
                "smtp_pass": email_pass,
                "times":     list(s.get("REPORT_TIMES", ["08:30","11:30"])),
                "tcmb_key":  s.get("TCMB_KEY", ""),
            }
    except Exception:
        pass

    # 2) Lokal email_config.json (Secrets yoksa)
    if not cfg["smtp_user"]:
        if os.path.exists(EMAIL_CFG_FILE):
            try:
                with open(EMAIL_CFG_FILE) as f:
                    cfg.update(json.load(f))
            except Exception:
                pass

    # 3) v1.9.8 - Kullanici saatleri Supabase'den (kalici)
    if user_id:
        try:
            from db import get_conn as _gc_es
            _conn_es = _gc_es()
            _row_es = _conn_es.execute(
                "SELECT gonderim_saati_1, gonderim_saati_2 FROM email_settings WHERE user_id=?",
                (user_id,)
            ).fetchone()
            if _row_es:
                cfg["times"] = [str(_row_es[0]), str(_row_es[1])]
        except Exception as _es_err:
            print(f"[db] email_settings okuma hatasi (default kullanilacak): {_es_err}")

    return cfg

def save_email_cfg(cfg, user_id=None):
    """E-posta ayarlarini kaydet.

    v1.9.8: Saatler Supabase'e, SMTP credentials lokal dosyaya.
    """
    # Saatleri Supabase'e (kalici)
    if user_id and cfg.get("times"):
        try:
            from db import get_conn as _gc_es
            _conn_es = _gc_es()
            _t1 = str(cfg["times"][0]) if len(cfg["times"]) > 0 else "09:00"
            _t2 = str(cfg["times"][-1]) if len(cfg["times"]) > 1 else "12:00"
            # UPSERT - postgres syntax
            _conn_es.execute(
                """INSERT INTO email_settings (user_id, gonderim_saati_1, gonderim_saati_2, son_guncelleme)
                   VALUES (?, ?, ?, NOW())
                   ON CONFLICT (user_id) DO UPDATE SET
                     gonderim_saati_1 = EXCLUDED.gonderim_saati_1,
                     gonderim_saati_2 = EXCLUDED.gonderim_saati_2,
                     son_guncelleme = NOW()""",
                (user_id, _t1, _t2)
            )
            try:
                _conn_es.commit()
            except Exception:
                pass
            print(f"[db] email_settings kaydedildi: user={user_id} t1={_t1} t2={_t2}")
        except Exception as _es_err:
            print(f"[db] email_settings yazma hatasi: {_es_err}")
            # Yedek: lokal dosyaya da yaz (eski davranis)
            try:
                with open(EMAIL_CFG_FILE,"w") as f: json.dump(cfg,f)
            except Exception:
                pass
    else:
        # user_id yoksa eski davranis (lokal dosya)
        with open(EMAIL_CFG_FILE,"w") as f: json.dump(cfg,f)

# ══════════════════════════════════════════════════════════════
# SIDEBAR
# ══════════════════════════════════════════════════════════════
# ══════════════════════════════════════════════════════════════
# BEKLENTİ MODU — GLOBAL uygulama (v2.0.7.149, Bahri'nin bulgusu)
# ══════════════════════════════════════════════════════════════
# Kontroller sidebar'da (yukarıda) - burada SADECE session_state okunup
# df_uni'ye TEK SEFERDE, TÜM sayfa yönlendirmesinden ÖNCE uygulanıyor.
# Böylece Ana Sayfa/Döviz/BIST/TEFAS/Maden/Kripto/Portföyüm/Temettü/
# Halka Arz HEPSİ aynı ayarlanmış Optima_Skor'u görür.
#
# v2.0.7.152 (Bahri'nin talebi, 18 Ağustos 2026 - iki yönlü genişletme):
# (1) Tekil tarihli referans olaylar KALDIRILDI ("13 sene önceki bir
# olayı bugüne örnek göstermek anlamsız" - Bahri haklı, TEK bir olay
# istatistik değil, anekdottur). Açıklamalar artık ÇOK SAYIDA olayı
# kapsayan akademik ÇALIŞMALARA (panel/olay çalışması, onlarca yıl,
# yüzlerce olay) atıfta bulunuyor - istatistiksel ifade, tarih değil.
# (2) SADECE 3 kalıp yeterli değildi - araştırma genişletildi, İKİ yeni
# kalıp eklendi: Kredi notu değişikliği ve Kripto-özel şok (KRIPTO
# kategorisi önceden HİÇ kapsanmıyordu).
#
# Kaynaklar (hepsi çok-olaylı akademik çalışmalar, tek anekdot değil):
# - Jeopolitik: Caldara-Iacoviello Jeopolitik Risk Endeksi (1900-günümüz)
# - Kredi notu: gelişen piyasa panel çalışması, 1990-2016 günlük veri
# - Kripto: çok sayıda kripto parada halving olay çalışması (2014-2023)
# v2.0.7.162 (Bahri'nin talebi, 19 Ağustos 2026 — "anahtar kelime
# ön-filtresi ve kalıplara daha sonra ekleme yapılabilir hale getirilebilir
# mi, kalıpların netleşmesi halinde hangi varlıkların skorları hangi
# oranda etkilenecek tabloda görmek isterim"): 6 kalıp ARTIK KODA GÖMÜLÜ
# DEĞİL — db.get_kaliplar() ile Supabase'den okunuyor. Yeni kalıp/kelime/
# etki puanı eklemek Abonelik > "Kalıp Yönetimi" bölümünden yapılır (v2.0.7.471),
# KOD DEĞİŞİKLİĞİ/DEPLOY GEREKMEZ. Puan tablosu da aynı yerde görünür
# hale geldi (Bahri'nin istediği "hangi kategori hangi oranda etkilenecek"
# tablosu).
# SADECE aktif=True kalıplar yüklenir - pasif kalıp hem ön-filtrede hem AI
# doğrulamasında hem skor uygulamasında görünmez (kalıcı silme değil,
# admin panelinden geri açılabilir).
@st.cache_data(ttl=300, show_spinner=False)
def _kalip_verilerini_yukle():
    """5 dakikada bir tazelenir - Abonelik sayfasında (yönetici) bir kalıp
    değiştirildiğinde de cache açıkça temizlenir (bkz. kalip_yonetimi.py), yani
    değişiklik en geç 5 dakikada, çoğu zaman ANINDA yansır."""
    from db import get_kaliplar
    try:
        _kaliplar = get_kaliplar(sadece_aktif=True)
    except Exception:
        _kaliplar = []
    _tablosu, _isim, _aciklama = {}, {}, {}
    for _k in _kaliplar:
        _kk = _k["kalip_key"]
        _tablosu[_kk] = _k["etkiler"]
        _isim[_kk] = _k["ad"]
        _aciklama[_kk] = _k["aciklama"] or ""
    return _tablosu, _isim, _aciklama

_KALIP_TABLOSU, _KALIP_ISIM, _KALIP_ACIKLAMA = _kalip_verilerini_yukle()
# v2.0.7.471: puanlar kişiye özel - ortak tablo, bu kullanıcının kendi puanları ve kapattığı kalıplarla değiştirilir.
# Pop-up önizlemesi, onay listesi ve skor uygulaması aynı _KALIP_TABLOSU'nu okuduğu için hepsi tutarlı kalır.
import kalip_yonetimi as _KY
try:
    _kisisel_kalip = _KY.kisisel_ayarlar(_cur_user["id"]) if _cur_user else {}
except Exception as _ky_hata:                      # okunamazsa başlangıç puanlarıyla devam (uygulama durmaz)
    print(f"[app] kisisel kalip ayarlari okunamadi: {_ky_hata}", flush=True)
    _kisisel_kalip = {}
_KALIP_TABLOSU = _KY.kisisel_tablo(_KALIP_TABLOSU, _kisisel_kalip)
with st.sidebar:
    # v2.0.3.5: Sadece login aninda 2 kez oynayan hareketli logo, sonra statik logo
    if not st.session_state.get("logo_splash_played", False):
        st.session_state["logo_splash_played"] = True
        _splash_html = _logo_splash_html()
        if _splash_html:
            components.html(_splash_html, height=150)
        else:
            st.markdown(_logo_html(), unsafe_allow_html=True)
    else:
        st.markdown(_logo_html(), unsafe_allow_html=True)
    plan_badge = {"free":"Ucretsiz","pro":"Pro","premium":"Premium"}
    st.markdown(
        f"<small style='color:#8ca3cc'>"
        f"<b>{_cur_user['full_name']}</b><br>"
        f"{plan_badge.get(_cur_user['plan'], _cur_user['plan'])}"
        f"</small>",
        unsafe_allow_html=True
    )
    st.divider()

    _yardim_etiket = "Admin El Kitabı" if _cur_user.get("is_admin") else "Kullanıcı El Kitabı"
    _pages_display = PAGES[:-1] + [_yardim_etiket]

    # v2.0.7.272 (8 Eylul 2026, Bahri'nin bulgusu - "Sol barin tamamiyla
    # kaybolmasini istiyordum, bir parcasinin ve abidik yazilarin
    # gorunmesi hosuma gitmedi. Uygulamanin ilk acilisinda sol menu bar
    # kaybolmasin, ilk komutu verince (orn. portfoyumu secince)
    # gizlensin"): IKI DUZELTME.
    # (1) 74px -> 10px: 74px, kirik/harf-harf metin parcalarini gorunur
    # birakiyordu (tam istenen "tamamen kaybolma" degildi) - 10px'te
    # HICBIR SEY okunacak kadar yer kalmiyor, gercekten "kaybolmus"
    # gorunuyor. (:hover yine calismaya devam etsin diye 0px DEGIL,
    # 10px - tamamen 0 olursa uzerine gelinecek bir yuzey kalmaz).
    # (2) Session state ile "bu SESSION'DA ilk render mi?" kontrolu
    # eklendi - ILK render'da (sayfa YENI acildiginda, henuz hicbir
    # secim yapilmadan) sidebar TAM GENISLIKTE kalir (collapse CSS'i
    # HIC UYGULANMAZ). Kullanici HERHANGI bir etkilesimde bulunup
    # (orn. bir sayfa secince) script YENIDEN calistiginda ise artik
    # collapse CSS'i devreye girer - o andan itibaren sidebar dar/
    # hover-genisler halinde kalir.
    _sidebar_daraltilsin = st.session_state.get("_sidebar_ilk_render_gecti", False)
    st.session_state["_sidebar_ilk_render_gecti"] = True

    if _sidebar_daraltilsin:
        st.markdown("""
        <style>
        [data-testid="stSidebar"] {
            min-width: 10px !important;
            max-width: 10px !important;
            overflow: hidden !important;
            transition: min-width 0.22s ease, max-width 0.22s ease;
        }
        [data-testid="stSidebar"]:hover {
            min-width: 300px !important;
            max-width: 300px !important;
            overflow: visible !important;
        }
        </style>
        """, unsafe_allow_html=True)

    _page_secim = st.radio("", _pages_display, label_visibility="collapsed")
    page = "Yardım" if _page_secim == _yardim_etiket else _page_secim
    st.divider()

    # v2.0.7.254 (5 Eylul 2026, Bahri'nin talebi - Admin Paneli'nde
    # abone kullanim istatistikleri): sadece sayfa GERCEKTEN degistiginde
    # (session_state'teki bir onceki sayfayla KARSILASTIRILARAK) bir
    # kayit yazilir - her tiklamada/widget etkilesiminde DEGIL. Bu,
    # bugunku oturumda defalarca bulunan "her renderda gereksiz Supabase
    # baglantisi" hatasindan BILEREK KACINIYOR.
    if _cur_user and st.session_state.get("_son_izlenen_sayfa") != page:
        st.session_state["_son_izlenen_sayfa"] = page
        try:
            from db import sayfa_ziyareti_kaydet
            sayfa_ziyareti_kaydet(_cur_user["id"], page)
        except Exception:
            pass

    # v2.0.7.355 (3 Ekim 2026, Bahri'nin bulgusu - e-posta 20.000 TL/Orta/10
    # (ortam değişkeni varsayılanı) kullanırken, uygulama 25.000 TL/Orta/10
    # (app.py'nin KENDİ varsayılanı, _DEFAULT_BUTCE) kullanıyordu - İKİSİ
    # DE "varsayılan" olduğu için sapma hiç fark edilmemişti): Bütçe/Risk/
    # Max Varlık/Strateji artık DÖRDÜ BİRDEN kalıcı, kullanıcı bazlı bir
    # tercih - hem bu sayfa hem zamanlanmış e-posta (emailer_standalone.py)
    # AYNI KAYDI okuyor, bir daha asla sapmayacaklar.
    from db import get_portfoy_ayarlari, set_portfoy_ayarlari
    _kayitli_ayarlar = (get_portfoy_ayarlari(_cur_user["id"]) if _cur_user
                        else {"butce": 20000.0, "risk": "Orta", "max_varlik": 10, "strateji": "trend_risk"})
    _DEFAULT_BUTCE = int(_kayitli_ayarlar["butce"])

    st.markdown("**Bütçe (TL)**")
    butce_str = st.text_input(
        "Butce",
        value=str(int(st.session_state.get("butce_val", _DEFAULT_BUTCE))),
        label_visibility="collapsed",
        placeholder="Tutar girin, örnek: 100000",
        key="butce_input"
    )
    try:
        budget = int(butce_str.replace(".", "").replace(",", "").replace(" ", ""))
        if budget < 0:
            budget = 0
        st.session_state["butce_val"] = budget
    except ValueError:
        budget = int(st.session_state.get("butce_val", _DEFAULT_BUTCE))
    if budget > 0:
        st.caption(f"Seçilen: {budget:,} TL".replace(",", "."))
        if budget == _DEFAULT_BUTCE:
            st.caption("Bu, kayıtlı tercihiniz (ya da varsayılan) - dilediğiniz gibi değiştirebilirsiniz.")
    risk=st.select_slider("Risk Toleransı",
                           options=["Çok Düşük","Düşük","Orta","Yüksek","Çok Yüksek"],
                           value=_kayitli_ayarlar["risk"])
    max_assets=st.slider("Max Varlık Sayısı",min_value=2,max_value=30,
                          value=_kayitli_ayarlar["max_varlik"],step=1,
                          help="Portföyde kaç farklı varlık olacağını belirler")

    # v2.0.7.353 (3 Ekim 2026, Bahri'nin talebi - "kullanıcı hangi portföy
    # tarzını tercih ederse emaillerde ve Ana Sayfa portföy bütçesinde AYNI
    # FORMÜL kullanılmalı, kullanıcıya açıklayıcı bir not ile sunulmalı"):
    from portfoy_optimizasyon import STRATEJI_SECENEK, STRATEJI_ACIKLAMA, STRATEJILER, VARSAYILAN_STRATEJI
    # v2.0.7.445: Trend-Risk (varsayilan, en ustte) + iki eski strateji
    _secenek_listesi = [STRATEJI_SECENEK[k] for k in STRATEJILER]
    _kod_by_secenek = {STRATEJI_SECENEK[k]: k for k in STRATEJILER}
    # v2.0.7.359 (Bahri'nin talebi - "combo box degil, alt alta secenekler ve
    # solunda secim kutucugu"): st.radio + sabit key. Baslangic degeri kayitli
    # tercihten SADECE ILK acilista verilir (index parametresi her calismada
    # degisirse widget kimligi degisip secim sifirlanabiliyordu).
    if st.session_state.get("strateji_radio") not in _secenek_listesi:
        st.session_state.pop("strateji_radio", None)   # eski etiketli oturum degeri
    if "strateji_radio" not in st.session_state:
        st.session_state["strateji_radio"] = STRATEJI_SECENEK.get(
            _kayitli_ayarlar.get("strateji"), STRATEJI_SECENEK[VARSAYILAN_STRATEJI])
    _secilen_strateji_etiket = st.radio("Bütçe Dağılım Stratejisi", _secenek_listesi,
                                        key="strateji_radio")
    st.markdown(
        "<div class='strateji-not'>"
        + "".join(f"<b>{STRATEJI_SECENEK[k]}:</b> {STRATEJI_ACIKLAMA[k]}<br><br>" for k in STRATEJILER) +
        "<i>Seçiminiz kaydedilir; Ana Sayfa tablosu ve e-postalar aynı stratejiyle üretilir.</i>"
        "</div>", unsafe_allow_html=True)
    _secilen_strateji = _kod_by_secenek[_secilen_strateji_etiket]

    if _cur_user:
        _degisti = (budget != _kayitli_ayarlar["butce"] or risk != _kayitli_ayarlar["risk"]
                   or max_assets != _kayitli_ayarlar["max_varlik"]
                   or _secilen_strateji != _kayitli_ayarlar["strateji"])
        if _degisti:
            set_portfoy_ayarlari(_cur_user["id"], butce=budget, risk=risk, max_varlik=max_assets)
            if _secilen_strateji != _kayitli_ayarlar["strateji"]:
                from db import set_portfoy_stratejisi
                set_portfoy_stratejisi(_cur_user["id"], _secilen_strateji)
    st.session_state["_portfoy_stratejisi"] = _secilen_strateji

    # v2.0.7.158 (Bahri'nin talebi, 19 Ağustos 2026 — "artık bunlara gerek
    # kalmadı ki"): Sidebar'daki "Beklenti Modu" bölümü (ana anahtar + 6
    # kalıbın elle işaretlenmesi + şiddet kaydırıcıları) TAMAMEN KALDIRILDI.
    # Sebep: v2.0.7.154-157 ile kurulan otomatik akış (haber_izleme.py son
    # dakika haberi yakalar → 6 kalıptan birine eşler → kategori/yön/şiddet
    # hesaplar → kullanıcıya doğal bir cümleyle sunar → SADECE onaylanırsa
    # uygulanır) elle işaretlemeyi gereksiz kıldı.
    # DİKKAT — 6 KALIP v2.0.7.162'den beri KOD DEĞİL, VERİTABANI (bkz.
    # yukarıdaki `_kalip_verilerini_yukle`). `_KALIP_TABLOSU`/`_KALIP_ISIM`/
    # `_KALIP_ACIKLAMA` artık db.get_kaliplar()'ın CACHE'LENMİŞ sonucudur -
    # bunları elle koda geri yazmaya kalkma, tek doğruluk kaynağı
    # `haber_kaliplari`/`haber_kalip_kelime`/`haber_kalip_etki` tabloları.
    # Ayarlamanın kendisi df_uni yüklendikten HEMEN SONRA, TÜM sayfa
    # yönlendirmesinden ÖNCE uygulanır (v2.0.7.149'da kurulan mimari aynen
    # korunuyor) - böylece Ana Sayfa/Döviz/BIST/TEFAS/Maden/Kripto/Portföyüm
    # HEPSİ AYNI ayarlanmış skoru görür.
    st.divider()

    # E-posta ayarları
    with st.expander("E-posta Ayarları"):
        st.markdown("""<style>
        [data-testid="stSidebar"] [data-testid="stExpander"] summary p,
        [data-testid="stSidebar"] [data-testid="stExpander"] label p,
        [data-testid="stSidebar"] [data-testid="stExpander"] [data-testid="stCaptionContainer"] {
            color:#1b2a4a!important;font-weight:600!important;
        }
        [data-testid="stSidebar"] [data-testid="stExpander"] .stButton button p,
        [data-testid="stSidebar"] [data-testid="stExpander"] .stButton>button p {
            color:#ffffff!important;font-weight:700!important;
        }
        </style>""", unsafe_allow_html=True)
        # v1.9.8 - Saatler artik Supabase'den (kalici, logout sonrasi kaybolmaz)
        _uid_for_cfg = _cur_user.get("id") if _cur_user else None
        ecfg=load_email_cfg(user_id=_uid_for_cfg)
        e_addr=st.text_input("Alıcı E-posta",value=ecfg.get("address",""))
        e_t1=st.text_input("1. Gönderim (HH:MM)",value=ecfg.get("times",["09:00"])[0])
        e_t2=st.text_input("2. Gönderim (HH:MM)",value=ecfg.get("times",["09:00","12:00"])[-1])
        st.markdown('<style>[data-testid="stSidebar"] button{color:#ffffff!important;font-weight:700!important;opacity:1!important;}</style>', unsafe_allow_html=True)
        if st.button("Ayarları Kaydet", key="ecfg_save", width='stretch'):
            save_email_cfg({"address":e_addr,"smtp_host":"smtp.gmail.com","smtp_port":587,
                             "smtp_user":ecfg.get("smtp_user",""),
                             "smtp_pass":ecfg.get("smtp_pass",""),
                             "times":[e_t1,e_t2],
                             "tcmb_key":ecfg.get("tcmb_key","")},
                            user_id=_uid_for_cfg)
            st.success("Kaydedildi! (Saatler Supabase'de kalıcı)")
        if st.button("Şimdi Gönder", key="send_now", width='stretch'):
            try:
                # Streamlit Cloud için: Secrets'dan cfg oku, email_config.json'a yaz
                import json as _ej
                # v1.9.8: user_id ile Supabase'den saatleri de al
                _ecfg = load_email_cfg(user_id=_uid_for_cfg)
                if _ecfg.get("smtp_user") and _ecfg.get("smtp_pass"):
                    with open("email_config.json", "w", encoding="utf-8") as _ef:
                        _ej.dump(_ecfg, _ef)
                from emailer import send_report
                df_uni2=load_universe()
                pf=load_portfolio()
                # v1.9.7.3: butce 0 ise emailer Watchlist (Top 10) modunda calisir
                # Kullaniciya bilgilendirme:
                if budget <= 0:
                    st.info("Bütçe girilmedi — İzleme Listesi (Top 10) modunda gönderiliyor.")
                send_report(df_uni2,pf,budget,risk,max_assets,cfg=_ecfg,
                            strateji=st.session_state.get("_portfoy_stratejisi", "trend_risk"))
                st.success("E-posta gönderildi!")
            except Exception as ex:
                st.error(f"Hata: {ex}")

    # v2.0 - Kar Realizasyonu Uyarı Sistemi (Uyarı Ayarları)
    # E-posta Ayarları'na paralel mantik: DB-tabanli, kullanici bazli, kalici.
    # GitHub Actions workflow (peak_check.yml) bu ayarlari okuyup her kullanici
    # icin uygun frekansta fiyat takibi yapar ve uyari maillerini kullanicinin
    # KENDI e-posta adresine gonderir.
    with st.expander("Uyarı Ayarları"):
        _uid_for_alert = _cur_user.get("id") if _cur_user else None
        if _uid_for_alert is None:
            st.warning("Kullanıcı bilgisi alınamadı.")
        else:
            # v2.0.7.248 (4 Eylul 2026, Bahri'nin bulgusu - "pop-up hala
            # cok yavas kayboluyor", genel yavasligin DORDUNCU kaynagi):
            # load_alert_settings() bu noktada HER PORTFOYUM RENDER'INDA
            # (expander kapali olsa BILE - Streamlit expander icerigini
            # hep calistirir, sadece gorsel olarak gizler) YENI bir
            # Supabase baglantisi aciyordu - v2.0.7.244'teki get_current_
            # user() ile AYNI sinif sorun. 15 saniyelik onbellek eklendi
            # (kaydet butonuna basilinca hemen temizleniyor - asagida bkz).
            @st.cache_data(ttl=15, show_spinner=False)
            def _uyari_ayarlari_onbellekli(_uid):
                return load_alert_settings(_uid)

            _acfg = _uyari_ayarlari_onbellekli(_uid_for_alert)

            # Sistem aktif/pasif
            a_enabled = st.checkbox(
                "Uyarı sistemi aktif",
                value=_acfg["enabled"],
                key="alert_enabled",
                help="Kapalıyken hiçbir uyarı maili gönderilmez. Açıkken "
                     "portföyünüzdeki varlıklar takip edilir."
            )

            # Threshold (düşüş eşiği) - hazır seçenekler + özel
            _thr_choices = ["%2 (agresif)", "%3 (önerilen)", "%5 (rahat)", "Özel..."]
            _cur_thr = float(_acfg["threshold_pct"])
            if abs(_cur_thr - 2.0) < 0.01:   _thr_idx = 0
            elif abs(_cur_thr - 3.0) < 0.01: _thr_idx = 1
            elif abs(_cur_thr - 5.0) < 0.01: _thr_idx = 2
            else:                            _thr_idx = 3

            a_thr_pick = st.radio(
                "Düşüş eşiği (peak'ten %)",
                _thr_choices,
                index=_thr_idx,
                key="alert_thr_pick",
                help="Peak fiyatına göre bu yüzde kadar düşüş olursa uyarı tetiklenir."
            )
            if a_thr_pick == "Özel...":
                a_thr = st.slider("Özel eşik (%)", 0.5, 10.0, _cur_thr, 0.5,
                                  key="alert_thr_custom")
            elif a_thr_pick == "%2 (agresif)":
                a_thr = 2.0
            elif a_thr_pick == "%5 (rahat)":
                a_thr = 5.0
            else:
                a_thr = 3.0

            # Kar koşulu
            a_kar_only = st.checkbox(
                "Sadece kârdayken uyar",
                value=_acfg["kar_only"],
                key="alert_kar_only",
                help="İşaretliyse: uyarı yalnızca güncel fiyat alış fiyatının üstündeyken "
                     "gelir (kar realizasyonu). İşaretsizse: zararda olsa bile peak "
                     "sonrası düşüşlerde uyarı gelir (stop-loss mantığı)."
            )

            # Kontrol sıklığı
            _intv_labels = {15: "15 dk", 30: "30 dk", 60: "60 dk (saatlik)"}
            _intv_keys   = list(_intv_labels.keys())
            _cur_intv    = int(_acfg["check_interval_min"])
            _intv_idx    = _intv_keys.index(_cur_intv) if _cur_intv in _intv_keys else 1
            a_intv_lbl = st.radio(
                "Kontrol sıklığı",
                [_intv_labels[k] for k in _intv_keys],
                index=_intv_idx,
                key="alert_intv",
                help="Sistemin fiyatları ne sıklıkta kontrol edeceği. "
                     "Daha sık = daha hızlı uyarı, daha çok mail."
            )
            a_intv = _intv_keys[[_intv_labels[k] for k in _intv_keys].index(a_intv_lbl)]

            # Uyarı modu (tekrar mantığı)
            _mode_keys   = list(ALERT_MODES.keys())
            _mode_labels = [ALERT_MODES[k] for k in _mode_keys]
            _cur_mode    = _acfg["alert_mode"]
            _mode_idx    = _mode_keys.index(_cur_mode) if _cur_mode in _mode_keys else 0
            a_mode_lbl = st.selectbox(
                "Uyarı tekrar mantığı",
                _mode_labels,
                index=_mode_idx,
                key="alert_mode_sel",
            )
            a_mode = _mode_keys[_mode_labels.index(a_mode_lbl)]

            # Tavsiye emir fiyatı formülü
            _fml_keys   = list(EMIR_FORMULS.keys())
            _fml_labels = [EMIR_FORMULS[k] for k in _fml_keys]
            _cur_fml    = _acfg["emir_formul"]
            _fml_idx    = _fml_keys.index(_cur_fml) if _cur_fml in _fml_keys else 0
            a_fml_lbl = st.selectbox(
                "Tavsiye emir fiyatı",
                _fml_labels,
                index=_fml_idx,
                key="alert_fml_sel",
            )
            a_fml = _fml_keys[_fml_labels.index(a_fml_lbl)]

            # Kaydet butonu
            with st.container(border=True):
                st.caption("**Uyarı Ayarlarını Kaydet** — yukarıdaki eşik, kâr koşulu, "
                           "kontrol sıklığı, uyarı modu ve emir fiyatı formülü "
                           "ayarlarınızı kalıcı olarak kaydeder (Supabase).")
                if st.button("Uyarı Ayarlarını Kaydet", key="alert_save",
                             width='stretch'):
                    ok = save_alert_settings(_uid_for_alert, {
                        "threshold_pct":      float(a_thr),
                        "kar_only":           bool(a_kar_only),
                        "check_interval_min": int(a_intv),
                        "alert_mode":         a_mode,
                        "emir_formul":        a_fml,
                        "enabled":            bool(a_enabled),
                    })
                    if ok:
                        _uyari_ayarlari_onbellekli.clear()  # v2.0.7.248: yeni kaydedilen ayarlar hemen yansisin
                        st.success("Uyarı ayarları kaydedildi. (Supabase'de kalıcı)")
                    else:
                        st.error("Kaydetme hatası — loglara bakın.")

            st.divider()

            # v2.0.7.243 (2 Eylül 2026, Bahri'nin talebi — "Bir örnek posta
            # gönder de görelim"): mobil kart tasarımını (v2.0.7.241) canlı
            # e-posta ile önizlemek için, GERÇEK bir düşüş beklemeden örnek
            # veriyle test maili gönderme düğmesi. `send_peak_alert`'e
            # `test_mode=True` verilir - bu hem konu satırına "(TEST)" hem
            # de gövdeye açık bir "ÖRNEK/TEST" şeridi ekler VE
            # `mark_alert_sent` HİÇ çağrılmaz (örnek ticker'lar gerçek
            # peaks tablosuna yazılmaz) - portföy/uyarı durumunu etkilemez.
            st.caption(
                "**Test E-postası Gönder** — Gerçek bir düşüş beklemeden, "
                "örnek (uydurma) veriyle uyarı e-postasının nasıl "
                "göründüğünü kendi adresinize gönderir. E-posta açıkça "
                "'ÖRNEK/TEST' olarak işaretlenir; portföyünüzü veya peak "
                "kayıtlarınızı ETKİLEMEZ."
            )
            if st.button("Test E-postası Gönder (Örnek Veriyle)",
                         key="alert_test_mail", width='stretch'):
                with st.spinner("Test e-postası gönderiliyor..."):
                    _ornek_alerts = [
                        {"ticker": "BAG", "asset_type": "TEFAS",
                         "alish_fiyat": 1.0036, "peak_price": 1.0018,
                         "current_price": 0.9812, "drop_pct": 2.06,
                         "tavsiye_fiyat": 0.9818, "miktar": 3985.0,
                         "unit_type": "Pay", "toplam_deger": 3910.08},
                        {"ticker": "MTG", "asset_type": "TEFAS",
                         "alish_fiyat": 1.668877, "peak_price": 1.85,
                         "current_price": 1.719344, "drop_pct": 7.06,
                         "tavsiye_fiyat": 1.813, "miktar": 7119.0,
                         "unit_type": "Pay", "toplam_deger": 12240.01},
                        {"ticker": "CVL", "asset_type": "TEFAS",
                         "alish_fiyat": 1.304412, "peak_price": 1.65,
                         "current_price": 1.595447, "drop_pct": 3.31,
                         "tavsiye_fiyat": 1.617, "miktar": 3066.0,
                         "unit_type": "Pay", "toplam_deger": 4891.64},
                    ]
                    _test_settings = load_alert_settings(_uid_for_alert)
                    _test_res = send_peak_alert(
                        _uid_for_alert, _ornek_alerts, _test_settings,
                        test_mode=True)
                if _test_res.get("sent"):
                    st.success(
                        f"Test e-postası gönderildi: {_test_res.get('to')} "
                        f"— gelen kutunuzu (ve spam/gereksiz klasörünü) "
                        f"kontrol edin."
                    )
                else:
                    st.error(f"Gönderilemedi: {_test_res.get('reason')}")

            st.divider()

            # v2.0 asama 3a.2 - Manuel Test (autorefresh-safe)
            # streamlit-autorefresh her 60 sn sayfayi yeniliyor. Buton state
            # Streamlit'te sadece basildigi turda True doner, sonraki rerunlarda
            # False. Bu yuzden sonuc render'i buton bloku DISINDA olmali,
            # session_state'den okuyarak. Aksi halde kullanici sonucu goremez.
            st.caption("**Manuel Test** — Portföyünüzdeki varlıkların peak değerlerini "
                       "güncelleyip threshold kontrolü yapar. Mail gönderilmez.")
            if st.button("Şimdi Kontrol Et (Test)", key="alert_test_run",
                         width='stretch'):
                with st.spinner("Peak kontrol ediliyor..."):
                    try:
                        df_uni_test = load_universe()
                        _alert_res = evaluate_user_alerts(_uid_for_alert, df_uni_test)
                        # Sonucu session_state'e koy, render buton DISINDA olacak
                        from datetime import datetime as _dt_alert
                        st.session_state["alert_test_result"] = _alert_res
                        st.session_state["alert_test_ts"] = _dt_alert.now()
                    except Exception as _ate:
                        st.session_state["alert_test_error"] = str(_ate)
                        st.session_state["alert_test_result"] = None

            # Sonuc render'i (buton bloku DISINDA, session_state'den)
            # autorefresh sayfayi yenilese bile bu blok her rerun'da calisir
            # ve son sonucu gosterir.
            _last_err = st.session_state.get("alert_test_error")
            _last_res = st.session_state.get("alert_test_result")
            _last_ts  = st.session_state.get("alert_test_ts")
            if _last_err:
                st.error(f"Test sirasinda hata: {_last_err}")
            elif _last_res is not None and _last_ts is not None:
                st.caption(f"Son kontrol: {_last_ts.strftime('%H:%M:%S')}")
                st.success(
                    f"Kontrol tamamlandı: "
                    f"{len(_last_res['updated_peaks'])} peak güncellendi, "
                    f"{len(_last_res['alerts_pending'])} uyarı bekliyor, "
                    f"{len(_last_res['skipped'])} varlık atlandı."
                )

                # Uyari bekleyen tickerlari tablo halinde goster
                if _last_res["alerts_pending"]:
                    st.markdown("**Uyarı Bekleyen Varlıklar:**")
                    _alert_rows = []
                    for a in _last_res["alerts_pending"]:
                        _alert_rows.append({
                            "Ticker":      a["ticker"],
                            "Kategori":    a["asset_type"],
                            "Alış":        fmt_tr(a['alish_fiyat'],4),
                            "Peak":        fmt_tr(a['peak_price'],4),
                            "Şu Anki":     fmt_tr(a['current_price'],4),
                            "Düşüş (%)":   fmt_tr(a['drop_pct'],2),
                            "Tavsiye":     fmt_tr(a['tavsiye_fiyat'],4) if a['tavsiye_fiyat'] > 0 else "—",
                            "Miktar":      fmt_tr(a['miktar'],4),
                            "Toplam (TL)": fmt_tr(a['toplam_deger'],2),
                        })
                    if _alert_rows:
                        st.dataframe(_alert_rows, width='stretch',
                                     hide_index=True)

                    # v2.0 asama 3b - Mail gonder butonu
                    # Sadece alerts_pending doluyken gorunur. Mail basariyla
                    # gonderildikten sonra her ticker icin mark_alert_sent
                    # cagrilir, ayni peak icin tekrar mail gelmez.
                    st.caption(
                        f"**Bekleyen Uyarıları Mail Gönder** — Yukarıdaki "
                        f"{len(_last_res['alerts_pending'])} uyarıyı e-posta "
                        f"adresinize gönderir. Gönderim sonrası her ticker için "
                        f"'alert sent' flag'i set edilir, aynı peak için tekrar "
                        f"mail gelmez (uyarı modunuza göre)."
                    )
                    if st.button("Bekleyen Uyarıları Mail Gönder",
                                 key="alert_send_email",
                                 width='stretch'):
                        with st.spinner("Mail gönderiliyor..."):
                            _alert_settings = load_alert_settings(_uid_for_alert)
                            _mail_res = send_peak_alert(
                                _uid_for_alert,
                                _last_res["alerts_pending"],
                                _alert_settings
                            )
                        if _mail_res.get("sent"):
                            st.success(
                                f"Mail gönderildi: {_mail_res.get('to')} adresine "
                                f"{_mail_res.get('count')} uyarı "
                                f"({_mail_res.get('marked', 0)} ticker için "
                                f"alert flag set edildi)."
                            )
                            # Mail gonderildikten sonra test sonucunu temizle
                            # (eski uyari bekliyor gibi gosterilmesin)
                            st.session_state.pop("alert_test_result", None)
                            st.session_state.pop("alert_test_ts", None)
                        else:
                            st.error(
                                f"Mail gönderilemedi: "
                                f"{_mail_res.get('reason', 'bilinmeyen hata')}"
                            )
                else:
                    st.caption("Şu an uyarı tetikleyen varlık yok.")

                # Yeni peak yapan tickerlar
                if _last_res["updated_peaks"]:
                    _peak_msgs = [
                        f"{t} -> {fmt_tr(p,4)} ({s})"
                        for t, p, s in _last_res["updated_peaks"]
                    ]
                    st.caption("Peak güncellemeleri: " + ", ".join(_peak_msgs))

                # Atlananlar
                if _last_res["skipped"]:
                    _skip_msgs = [f"{t}: {r}" for t, r in _last_res["skipped"]]
                    st.caption("Atlananlar: " + ", ".join(_skip_msgs))

            # Peak'leri Sifirla butonu
            # v2.0.7.13 - "Simdi Kontrol Et" butonuyle karisiyordu (Bahri geri
            # bildirimi): sadece divider() yeterli ayrim yaratmiyordu. Gorunur
            # SINIRLI KUTU (border=True) icine alindi - artik hangi metnin
            # hangi butona ait oldugu goz onunde acikca ayrisir.
            st.divider()
            with st.container(border=True):
                st.caption("**Tüm Peak'leri Sıfırla** — DB'deki tüm peak kayıtlarınızı "
                           "siler. Bir sonraki kontrolde mevcut fiyatlardan yeni "
                           "peak başlatılır.")
                if st.button("Tüm Peak'leri Sıfırla", key="alert_peak_reset",
                             width='stretch'):
                    ok = reset_peaks_for_user(_uid_for_alert)
                    if ok:
                        # Test sonucunu da temizle - eski peak kayitlari gosterilmesin
                        st.session_state.pop("alert_test_result", None)
                        st.session_state.pop("alert_test_ts", None)
                        st.session_state.pop("alert_test_error", None)
                        st.success("Peak kayıtları sıfırlandı.")
                    else:
                        st.error("Sıfırlama hatası — loglara bakın.")

            # Bilgilendirme
            st.caption(
                "Uyarı mailleri **sizin e-posta adresinize** gönderilir "
                "(E-Posta Ayarları'ndaki alıcı). Yalnızca **portföyünüzdeki** "
                "varlıklar takip edilir. Sistem hafta sonu sadece kripto varlıkları "
                "için aktif çalışır (BIST/TEFAS/döviz piyasaları kapalı)."
            )

    st.divider()
    if _cur_user.get("is_admin"):
        # v1.9.3 - Sistem Tanilama paneli (yavaslik teshisi icin)
        with st.expander("Sistem Tanılama"):
            st.markdown("""<style>
            [data-testid="stSidebar"] [data-testid="stExpander"] summary p,
            [data-testid="stSidebar"] [data-testid="stExpander"] label p,
            [data-testid="stSidebar"] [data-testid="stExpander"] [data-testid="stCaptionContainer"] {
                color:#1b2a4a!important;font-weight:600!important;
            }
            </style>""", unsafe_allow_html=True)
            try:
                from live_data import get_timings as _ld_get_timings, reset_timings as _ld_reset_timings
                _tdict = _ld_get_timings()
                if _tdict:
                    # Sayfa yuklemesi: cache hit ise tum degerler eski, cache miss ise yeni
                    _toplam = _tdict.get("load_universe_TOPLAM", 0.0)
                    if _toplam > 0:
                        st.caption(f"**Son yüklenme:** {fmt_tr(_toplam,2)} sn")
                    st.caption("**Parça parça (saniye):**")
                    _order = ["extend_maden_universe", "refresh_fx_maden_kripto", "refresh_bist"]
                    _shown = set()
                    for k in _order:
                        if k in _tdict:
                            v = _tdict[k]
                            _shown.add(k)
                            _color = "#00732f" if v < 1 else ("#a06000" if v < 5 else "#b71c1c")
                            st.markdown(
                                f"<small><code>{k}</code>: "
                                f"<b style='color:{_color}'>{v:.3f}s</b></small>",
                                unsafe_allow_html=True)
                    # Sirada olmayan ek olculmus seyler varsa goster
                    for k, v in _tdict.items():
                        if k in _shown or k == "load_universe_TOPLAM":
                            continue
                        st.markdown(f"<small><code>{k}</code>: {v:.3f}s</small>",
                                    unsafe_allow_html=True)
                else:
                    st.caption("Henüz ölçüm yok — bir sayfa açın.")
                if st.button("Olcumleri Sifirla", key="diag_reset", width='stretch'):
                    _ld_reset_timings()
                    st.rerun()
                st.caption(
                    "İlk yükleme cache miss = 30-60 sn beklenir. "
                    "Sonraki açılışlar 5 dk içinde hızlı (cache hit, ~0s). "
                    "Streamlit Cloud Logs'a `[timing]` satırları da basar."
                )
            except Exception as _e:
                st.caption(f"Tanilama yuklenemedi: {_e}")

        if st.button("Admin Paneli", width='stretch'):
            st.session_state["page_override"] = "admin"
            st.rerun()
    if st.button("Cikis Yap", width='stretch'):
        # v2.0.7.36 -> v2.0.7.41 - CookieManager ile gercek cerez silme.
        # KeyError korumasi: cerez hic yoksa kutuphane kendi ic sozlugunde
        # bulamayip KeyError firlatiyor - bkz. login blogundaki not.
        try:
            cookie_manager.delete("tso_auth", key="del_tso_auth_logout")
        except KeyError:
            pass
        logout()
        st.rerun()

# Admin panel override
if st.session_state.get("page_override") == "admin":
    render_admin_panel()
    if st.button("Panele Don"):
        st.session_state.pop("page_override", None)
        st.rerun()
    st.stop()


# ══════════════════════════════════════════════════════════════
# VERİ YÜKLE
# ══════════════════════════════════════════════════════════════
df_uni=load_universe()

_beklenti_ayarlar = {}

# v2.0.7.156 (Bahri'nin talebi, 18 Ağustos 2026 — KRİTİK tasarım
# düzeltmesi, "hemen otomatik uygula" YANLIŞ anlaşılmıştı): Otomatik
# tespitler ARTIK ASLA kendiliğinden uygulanmaz. Akış: haber_izleme.py
# tespit eder → burada "bekliyor" olarak okunur → TÜM sayfalarda görünen
# bir bildirimle kullanıcıya gösterilir (haber + AI gerekçesi + hangi
# kategoriye ne kadar puan etkisi olacağı) → kullanıcı Ana Sayfa'da
# Onayla/Reddet der → SADECE onaylananlar Optima Skor'a uygulanır.
# v2.0.7.158 GÜNCELLEMESİ: buradaki eski "anahtara bağlıdır" cümlesi
# geçersiz - sidebar'daki Beklenti Modu anahtarı tamamen kaldırıldı,
# artık ONAY/RED kararının kendisi tek kontroldür.
try:
    from db import get_bekleyen_tespitler as _gbt_raw

    # v2.0.7.168 (Bahri'nin bulgusu, 20 Ağustos 2026 — "uygulama yeniden
    # çok ağırlaştı"): KÖK NEDEN bulundu - bu çağrı ÖNBELLEKSİZDİ, yani
    # sayfa fark etmeksizin HER rerun'da (her tıklama, her widget
    # etkileşimi, uygulamanın HERHANGİ bir yerinde) Supabase'e YENİ bir
    # bağlantı açılıyordu (bağlantı havuzu YOK - v2.0.7.142'de denenmiş,
    # iki farklı çöküşe yol açmıştı, bu yüzden havuza DÖNÜLMEDİ). 20
    # saniyelik kısa ömürlü önbellek ekleyerek: haber_izleme.py zaten
    # 2 saatte bir çalıştığı için 20 saniyelik gecikme hiçbir şeyi
    # geciktirmiyor, ama art arda tıklamalarda (ör. bir sayı kutusuna
    # yazarken her tuşta rerun tetiklenmesi) gereksiz onlarca bağlantı
    # açılması engelleniyor.
    # v2.0.7.203 (Bahri'nin talebi — "Optima Skor kişiye özel olsun"):
    # kullanici_id artık PARAMETRE - st.cache_data zaten argüman
    # DEĞERİNE göre ayrı önbellek tutuyor, bu yüzden bu tek değişiklik
    # otomatik olarak KULLANICI BAZLI önbellekleme de sağlıyor (bir
    # kullanıcının önbelleği başka bir kullanıcıya asla karışmaz).
    @st.cache_data(ttl=20, show_spinner=False)
    def _bekleyen_tespitler_onbellekli(_kid):
        return _gbt_raw(_kid)

    _bekleyen_tespitler = (
        _bekleyen_tespitler_onbellekli(_cur_user["id"]) if _cur_user else [])
    # v2.0.7.471: kullanıcının kendisi için kapattığı kalıplar sorulmaz
    _kapali_kalip = _KY.kapali_kaliplar(_kisisel_kalip)
    _bekleyen_tespitler = [_t for _t in _bekleyen_tespitler if _t["kalip_key"] not in _kapali_kalip]
except Exception:
    _bekleyen_tespitler = []

if _bekleyen_tespitler:
    st.warning(
        f"**{len(_bekleyen_tespitler)} adet otomatik tespit edilen olay onayınızı bekliyor** "
        f"— incelemek için Ana Sayfa'daki 'Onay Bekleyen Otomatik Tespitler' "
        f"bölümüne gidin. Hiçbiri siz onaylamadan Optima Skor'a uygulanmaz."
    )

# v2.0.7.302 (15 Eylül 2026, O&M4, Bahri'nin talebi - "CATES'te VBTS
# tedbiri haberini gözden kaçırdık"): YUKARIDAKİ otomatik tespit
# sistemiyle KASITLI olarak AYRI - bu, portföydeki HER TICKER için
# KAP'ın (Kamuyu Aydınlatma Platformu) o şirkete özel bildirimlerini
# gösteriyor (VBTS tedbiri, sermaye artırımı, temettü kararı vb.).
# Bir skoru DEĞİŞTİRMEZ, sadece OKUNACAK bilgidir - bu yüzden
# Onayla/Reddet YOK, sadece bilgilendirme banner'ı.
try:
    from db import get_yeni_kap_bildirimleri as _gykb_raw

    @st.cache_data(ttl=60, show_spinner=False)
    def _yeni_kap_bildirimleri_onbellekli(_kid):
        return _gykb_raw(_kid)

    _yeni_kap_bildirimleri = (
        _yeni_kap_bildirimleri_onbellekli(_cur_user["id"]) if _cur_user else [])
except Exception:
    _yeni_kap_bildirimleri = []


def _kap_icerik_temizle(metin: str, baslik: str = "") -> str:
    """v2.0.7.307 (15 Eylul 2026, O&M4, Bahri'nin bulgusu - "yazılar
    okunmuyor"): kap_bildirim_izleme.py'nin ham metinden cektigi ozet,
    KAP'in kendi form alanlarini (Gonderim Tarihi/Bildirim Tipi/Yil/
    Periyot/Ilgili Sirketler/Ilgili Fonlar/Yapilan Aciklama Guncelleme
    mi? vb.) OLDUGU GIBI iceriyordu - bunlar zaten UI'da ayri ayri
    gosteriliyor ya da hicbir bilgi degeri tasimiyor. Bu etiketler
    bildirim TURUNE gore FARKLI SIRADA/bicimde gelebiliyor (CATES'te
    parantezli liste, AKFGY'de virgullu duz liste gibi) - bu yuzden
    ANCHOR/konum bazli degil, HER YERDE eslesen REGEX temizligi
    kullaniliyor. Zaten Supabase'de saklanmis ESKI kayitlar icin de
    (yeniden tarama beklemeden) calisir, cunku bu fonksiyon GOSTERIM
    ANINDA calisiyor."""
    if not metin:
        return metin
    import re
    if baslik:
        metin = metin.replace(baslik, "", 1)
    desenler = [
        r"Gönderim Tarihi:\d{2}\.\d{2}\.\d{4}\s+\d{2}:\d{2}:\d{2}",
        r"Bildirim Tipi:\S*",
        r"\bYıl:\s*",
        r"\bPeriyot:\s*",
        r"İlgili Şirketler\s*\[[^\]]*\]",
        r"İlgili Şirketler\s+(?:[A-ZÇĞİÖŞÜ0-9]+(?:,\s*)?)+(?=\s|$)",
        r"İlgili Fonlar\s*\[[^\]]*\]",
        r"Yapılan Açıklama (?:Güncelleme|Düzeltme) mi\?\s*(?:Evet|Hayır)\s*(?:\((?:Yes|No)\))?",
        r"Konuya İlişkin Daha Önce Yapılan Açıklamanın Tarihi\s*-?\s*"
        r"(?:\d{2}\.\d{2}\.\d{4}(?:\s+\d{2}:\d{2}:\d{2})?)?",
        r"\bBildirim İçeriği\b",
        r"\bAçıklamalar\b",
    ]
    for desen in desenler:
        metin = re.sub(desen, " ", metin)
    metin = re.sub(r"\s+", " ", metin).strip()
    # v2.0.7.307: metnin ICINDEKI tarihler de ("15/09/2026 tarihli
    # islemlerden...") Turkce formata cevriliyor - sadece basliktaki
    # tek tarih degil, aciklama govdesindeki TUM tarihler. NOT:
    # _tarih_tr() SADECE ISO ("YYYY-MM-DD") string'leri anliyor -
    # buradaki tarihler GG.AA.YYYY oldugu icin ONCE elle parse edilip
    # SONRA _tarih_tr()'e ISO olarak veriliyor (ilk denemede bu adim
    # atlanip dogrudan _tarih_tr'e GG.AA.YYYY verilmisti, sessizce
    # HICBIR SEY CEVRILMEMISTI - bu, testte fark edildi).
    def _icteki_tarih_cevir(eslesme):
        try:
            g, a, y = re.split(r"[./]", eslesme.group(0))
            return _tarih_tr(f"{y}-{a}-{g}")
        except Exception:
            return eslesme.group(0)
    metin = re.sub(r"\d{2}[./]\d{2}[./]\d{4}", _icteki_tarih_cevir, metin)
    # Basliktan hemen sonra kalan yalniz "Türkçe" dil isaretini at.
    metin = re.sub(r"^Türkçe\s+", "", metin)
    return metin


_onemli_kap_bildirimleri = [b for b in _yeni_kap_bildirimleri if b.get("onemli_mi")]
if _onemli_kap_bildirimleri:
    with st.expander(
        f"📋 **Portföyünüzdeki hisselerle ilgili {len(_onemli_kap_bildirimleri)} yeni "
        f"KAP bildirimi var** (son 72 saat)", expanded=False
    ):
        # v2.0.7.308 (15 Eylül 2026, O&M4, Bahri'nin bulgusu - "yine silik
        # yazılı ve küçük fontlu, cümle de yarıda kesiliyor, gerekirse
        # linkine tıklayıp tam habere gitmek gerekli"): v2.0.7.307
        # SADECE metnin İÇERİĞİNİ temizlemişti - GÖSTERİM ŞEKLİ ayrı bir
        # sorunmuş. `st.caption()` Streamlit'te BİLEREK küçük/soluk stil
        # kullanıyor (ikincil bilgi için tasarlanmış) - normal `st.markdown`
        # ile değiştirildi. Kesme noktası da artık rastgele 400. karakter
        # DEĞİL, mümkünse bir CÜMLE SONU (". ") - böylece kelimenin
        # ortasında kesilmiyor. Tam metin için KAP linki: her bildirime
        # özel bir bağlantı KAP'ın verisinde YOK (sadece bazı bildirimler
        # BAŞKA bir bildirime capraz referans veriyor, hepsinde değil) -
        # bu yüzden dürüstçe şirketin KAP'taki TAM bildirim listesine
        # (özel bir bildirime değil) bağlantı veriliyor.
        from kap_client import KAP_SLUG_MAP

        for _b in _onemli_kap_bildirimleri:
            st.markdown(
                f"**{_b['ticker']}** — {_b['kap_baslik']} "
                f"({_b['gonderen']}, {_tarih_tr(_b['gonderim_tarihi'])})"
            )
            _temiz_ozet = _kap_icerik_temizle(_b.get("icerik_ozet", ""), _b.get("kap_baslik", ""))
            if _temiz_ozet:
                _sinir = 600
                if len(_temiz_ozet) > _sinir:
                    _kesme = _temiz_ozet.rfind(". ", 0, _sinir)
                    _goster = (_temiz_ozet[:_kesme + 1] if _kesme > 200
                               else _temiz_ozet[:_sinir]) + " (…)"
                else:
                    _goster = _temiz_ozet
                st.markdown(_goster)
            _slug_url = KAP_SLUG_MAP.get(_b["ticker"])
            if _slug_url:
                _slug = _slug_url.rstrip("/").split("/")[-1]
                st.markdown(
                    f"[KAP'ta {_b['ticker']} bildirim listesinin tamamı →]"
                    f"(https://www.kap.org.tr/tr/sirket-bildirimleri/{_slug})"
                )
            st.markdown("---")

# v2.0.7.159 (Bahri'nin talebi, 19 Ağustos 2026 — "bir mesaj kutusunun
# çıkmasını tercih ederim, mobildeki uygulamayı da düşünmek lazım"):
# Onay bekleyen tespitler artık sadece Ana Sayfa'daki listede değil,
# HANGİ SAYFADA OLURSA OLSUN bir MODAL KUTU (st.dialog) ile önüne çıkar.
# Sebep: son dakika haberi zaman hassasiyetli - kullanıcı Portföyüm'deyken
# de görmeli, Ana Sayfa'ya gitmesini beklememeliyiz.
# ÜÇ TEKNİK KISIT (Streamlit'in kendi davranışı, tasarım bunlara göre):
#  1. st.dialog Streamlit 1.37.0'da genel kullanıma açıldı - requirements.txt
#     bu yüzden >=1.37.0'a yükseltildi. Yine de `hasattr` ile korunuyor:
#     eski bir sürüme düşülürse modal atlanır, Ana Sayfa listesi çalışmaya
#     devam eder (çökme YOK).
#  2. Bir script çalışmasında SADECE TEK dialog açılabilir - bu yüzden
#     bekleyen tespitler sırayla gösterilir (en yenisi ilk), başlıkta
#     "1 / N" sayacı var. Onayla/Reddet sonrası rerun ile bir sonraki açılır.
#  3. Uygulamada 5 dakikada bir sessiz autorefresh var - önlem alınmazsa
#     modal kullanıcı okurken tekrar tekrar önüne düşer. Bu yüzden
#     "Daha sonra incele" düğmesi oturum boyunca modalı susturur
#     (`tespit_modal_ertelendi`); üstteki uyarı şeridi kalmaya devam eder.
_MODAL_ERTELE_KEY = "tespit_modal_ertelendi"

# v2.0.7.251 (5 Eylul 2026, Bahri'nin bulgusu - ikinci NameError:
# _tespit_puan_onizleme, modalin ICINDE): v2.0.7.249 ile AYNI SINIF hata,
# bu sefer modalin kendi govdesinde. Bu fonksiyon asagidaki "if
# (_bekleyen_tespitler and hasattr(st, 'dialog') ...)" blogunun ICINDE
# tanimliydi - bu bir "if" oldugu icin (bir "def" DEGIL) Python'un scope
# kurallarina gore teorik olarak modul seviyesinde bir isim olmasi
# gerekirdi, AMA @st.dialog'un "fragment" davranisi (dialog govdesini
# script'in geri kalanindan YARI-BAGIMSIZ calistirmasi) bu tur "if
# blogu icinde tanimli" isimlere modal icinden GUVENILIR sekilde
# erisemiyor - modal baslik/mesaji basariyla gosterdikten HEMEN SONRA,
# bir sonraki adimda (_tespit_puan_onizleme cagrisinda) coktu. Cozum:
# v2.0.7.249'daki AYNI yaklasim - fonksiyon KOSULSUZ modul seviyesine
# tasindi (asagidaki "risk" degiskenine bagimliligini KORUYOR - risk,
# yukarida (satir ~2050, sidebar'daki "Risk Toleransi" kaydiricisi)
# zaten tanimlanmis oluyor, bu tasima o bagimliligi bozmuyor).
def _tespit_puan_onizleme(_kalip_key_o, _siddet_o):
    """Tespit ONAYLANIRSA hangi kategoriye kaç puan gideceğini önceden
    hesaplar - aşağıdaki asıl uygulama bloğuyla AYNI çarpanları kullanır
    (şiddet x risk toleransı). İki yer birbirinden ayrışırsa kullanıcıya
    gösterilen sayı ile gerçekte uygulanan sayı tutmaz - değiştirirken
    ikisini birlikte güncelle."""
    _sc_o = {"Düşük": 0.5, "Orta": 1.0, "Yüksek": 1.5}.get(_siddet_o, 1.0)
    _rc_o = {"Çok Düşük": 0.4, "Düşük": 0.7, "Orta": 1.0,
             "Yüksek": 1.3, "Çok Yüksek": 1.6}.get(risk, 1.0)
    # DİKKAT: çarpım sırası asıl blokla BİREBİR aynı olmalı - önce
    # (şiddet x risk) çarpanı, SONRA puan ile çarpım. Ters sırada
    # (puan x şiddet) x risk yazılırsa kayan nokta aritmetiği yüzünden
    # 90 kombinasyonun 16'sında bit düzeyinde farklı sonuç çıkar.
    _carpan_o = _sc_o * _rc_o
    _ad_o = {"MADEN": "Değerli Maden", "DOVIZ": "Döviz",
             "BIST": "BIST", "KRIPTO": "Kripto"}
    return [(_ad_o.get(_k_o, _k_o), _p_o * _carpan_o)
            for _k_o, _p_o in _KALIP_TABLOSU.get(_kalip_key_o, {}).items()]


# v2.0.7.249 (5 Eylul 2026, Bahri'nin bulgusu - NameError: 
# _cok_kaynakli_cumle_olustur tanimli degil, Ana Sayfa'daki 'Onay Bekleyen
# Otomatik Tespitler' listesi): KESIN KOK NEDEN BULUNDU. Bu uc yardimci
# fonksiyon (_turkce_liste_birlestir, _cok_kaynakli_cumle_olustur,
# _kaynak_bolumu_goster) HEM modal (@st.dialog) HEM Ana Sayfa listesi
# icin kullanilmasi GEREKIYORDU (kendi docstring'leri bunu acikca
# soyluyordu), AMA bir onceki (ic ice/nested) konumlarinda SADECE
# modal'i iceren dis fonksiyonun kapsamina (scope) dahildiler - Ana
# Sayfa'nin kod blogu FARKLI bir kapsam oldugu icin bu isimlere hic
# erisemiyor, NameError firlatiyordu. Cozum: ucu de MODUL SEVIYESINE
# (disariya) tasindi - hicbiri disaridaki degiskenlere bagimli degildi
# (hepsi tum girdilerini parametre olarak aliyor), bu yuzden tasima
# guvenli. Artik HER İKİ cagri yeri (modal + Ana Sayfa) ayni, tek
# tanimdan besleniyor.
def _turkce_liste_birlestir(ogeler):
    """v2.0.7.217: ['A'] -> 'A', ['A','B'] -> 'A ve B',
    ['A','B','C'] -> 'A, B ve C' - dogal Turkce liste birlestirme."""
    if not ogeler:
        return ""
    if len(ogeler) == 1:
        return ogeler[0]
    return ", ".join(ogeler[:-1]) + " ve " + ogeler[-1]

def _cok_kaynakli_cumle_olustur(ai_gerekce, haber_kaynak, teyit_listesi):
    """v2.0.7.217 (Bahri'nin sorusu — "üç, dört, beş, altı kaynak
    olması halinde pop-up bunları da gösterebilecek mi?"): ARTIK
    TEK BİR teyit_kaynak DEĞİL, `teyit_listesi` (sözlük listesi)
    alıyor - kaç tane teyit eden kaynak varsa hepsi doğal bir
    Türkçe listede ("X, Y ve Z kaynaklarından da teyit edilen")
    cümleye ekleniyor.

    v2.0.7.240 (Bahri'nin bulgusu, 2 Eylül 2026 — pop-up'ta üstteki
    cümle hep TEK kaynak gösteriyordu, alttaki "Kaynaklar:" listesi
    3 kaynak gösterse bile): KESİN KÖK NEDEN BULUNDU. AI (Gemini),
    prompt şablonundaki "[Kaynak] kaynağından alınan habere göre"
    örneğindeki köşeli parantezleri bazen YER TUTUCU işareti olarak
    değil, ÇIKTININ BİR PARÇASI olarak yorumluyor - "[Investing.com
    TR] kaynağından alınan habere göre..." gibi PARANTEZLİ üretiyor.
    Eski `eski_ifade` ise PARANTEZSİZ ("Investing.com TR
    kaynağından...") arıyordu - metin İÇİNDE hiç bulunamıyordu,
    `if eski_ifade not in ai_gerekce: return ai_gerekce` güvenli
    geri dönüşü SESSİZCE devreye giriyordu. Düzeltme: sabit metin
    arama yerine, kaynak adının etrafında OPSİYONEL köşeli parantez
    toleranslı bir regex kullanılıyor - parantezli/parantezsiz
    HER İKİ hâli de yakalanıp DOĞRU (parantezsiz, tutarlı) yeni
    ifadeyle değiştiriliyor."""
    if not ai_gerekce or not teyit_listesi or not haber_kaynak:
        return ai_gerekce
    import re
    desen = r"\[?" + re.escape(haber_kaynak) + r"\]?\s*kaynağından alınan habere göre"
    if not re.search(desen, ai_gerekce):
        return ai_gerekce  # beklenen kalıpta değilse dokunma - guvenli geri donus
    _teyit_isimleri = [t.get("kaynak", "") for t in teyit_listesi if t.get("kaynak")]
    if not _teyit_isimleri:
        return ai_gerekce
    _isim_metni = _turkce_liste_birlestir(_teyit_isimleri)
    # v2.0.7.216: "tespit edilen" -> "teyit edilen" (Bahri'nin
    # talebi - anlamsal olarak daha doğru kelime).
    _kaynak_ek = "kaynağından" if len(_teyit_isimleri) == 1 else "kaynaklarından"
    yeni_ifade = (f"{haber_kaynak}'den alınan ve {_isim_metni} "
                  f"{_kaynak_ek} da teyit edilen habere göre")
    return re.sub(desen, yeni_ifade, ai_gerekce, count=1)

def _kaynak_bolumu_goster(satir):
    """Hem modal hem Ana Sayfa listesi icin AYNI numarali kaynak
    gosterimi.

    v2.0.7.217 (Bahri'nin sorusu — "üç, dört, beş, altı kaynak
    olması halinde pop-up bunları da gösterebilecek mi?"): ARTIK
    SINIRSIZ SAYIDA teyit eden kaynak destekleniyor - eskiden
    `teyit_kaynak` tekil bir alandı (en fazla 1 teyit
    gösterilebiliyordu, `db.py`'deki eşleştirme mantığı da ilk
    eşleşmede duruyordu). Şimdi `teyit_listesi` bir DİZİ - kaç
    tane bağımsız kaynak aynı olayı doğruladıysa hepsi 2, 3, 4...
    şeklinde numaralanarak gösteriliyor.

    v2.0.7.216: teyit eden bir kaynağın `haber_url`'i boşsa link
    yerine düz metin olarak gösteriliyor - kaynak GENE DE
    listeden tamamen gizlenmiyor."""
    if not satir.get("haber_url"):
        return
    _tum_maddeler = [f"[{satir.get('haber_kaynak','')} — {satir.get('haber_basligi','')}]({satir.get('haber_url')})"]
    for _t in satir.get("teyit_listesi") or []:
        if _t.get("url"):
            _tum_maddeler.append(f"[{_t.get('kaynak','')} — {_t.get('baslik','')}]({_t.get('url')})")
        else:
            # url yoksa duz metin olarak goster - kaynak GENE DE
            # gorunur kalsin, tamamen gizlenmesin (v2.0.7.216).
            _tum_maddeler.append(f"{_t.get('kaynak','')} — {_t.get('baslik','')}")
    if len(_tum_maddeler) == 1:
        st.caption(f"Kaynak: {_tum_maddeler[0]}")
    else:
        _numarali = "  \n".join(f"{i+1}- {m}" for i, m in enumerate(_tum_maddeler))
        st.caption(f"Kaynaklar: {_numarali}")

# ══ BASLA: SPK_TEDBIR_ONAY ═══════════════════════════════════════════════════════════════
# v2.0.7.366 (4 Ekim 2026, Bahri'nin talebi - "resmi kaynaklari devreye sok, pop-up onay
# penceresi ile onaylayayim"): spk_bulten_izleme.py'nin SPK bultenlerinden buldugu fon/hisse
# tedbirleri (islem kapatma, tasfiye, suc duyurusu, tedbirin kaldirilmasi) burada ADMIN'in
# onayina sunulur (v2.0.7.368: TUM giris yapmis kullanicilara). ONAYLANMADAN HICBIR SEY UYGULANMAZ. Haber modalinin (asagida) ogrettigi
# kurallara uyuldu: (1) govde fonksiyonu KOSULSUZ modul seviyesinde tanimli (v2.0.7.251),
# (2) bir calismada TEK dialog (bu acilirsa haber modali o turda atlanir), (3) "Daha sonra
# incele" 5 dk'lik autorefresh'te pencerenin tekrar tekrar acilmasini onler, (4) pencere
# acilirken hata olursa uygulama COKMEZ - ayni govde satir ici bir panelde gosterilir.
_TEDBIR_ERTELE_KEY = "piyasa_tedbir_modal_ertelendi"


@st.cache_data(ttl=20, show_spinner=False)
def _bekleyen_piyasa_tedbirleri_onbellekli():
    from db import get_bekleyen_piyasa_tedbirleri
    return get_bekleyen_piyasa_tedbirleri()


def _tedbir_zaten_karara_baglandi(tespit_id) -> bool:
    """Karar TUM kullanicilar icin ortak: baska bir kullanici ayni karari az once verdiyse (veya
    20 sn'lik onbellek bayatsa) onay/red False doner. Bu bir HATA degil - tespit artik bekleyenler
    arasinda degilse True doner ve pencere sessizce bir sonraki karara gecer."""
    try:
        from db import get_bekleyen_piyasa_tedbirleri
        return not any(x["id"] == tespit_id for x in get_bekleyen_piyasa_tedbirleri())
    except Exception:
        return False


def _piyasa_tedbir_cache_temizle():
    _bekleyen_piyasa_tedbirleri_onbellekli.clear()
    try:
        load_universe.clear()          # onay/red sonrasi skorlar HEMEN yeniden hesaplansin
    except Exception:
        st.cache_data.clear()


def _tedbir_yazi(metin, boyut=14.5, renk="#111827", kalin=False, italik=False):
    """Pop-up'taki ACIKLAMA yazilari icin KOYU, okunur metin. v2.0.7.368 (Bahri'nin talebi - "aciklama
    yazisi daha koyu renkli okunur olmali"): eskiden st.caption (kucuk ve soluk gri) kullaniliyordu.
    Metin HTML'e KACIRILIR (bultenden gelen < > & karakterleri sayfayi bozmasin)."""
    import html as _html
    st.markdown(
        f"<div style='color:{renk};font-size:{boyut}px;line-height:1.55;"
        f"font-weight:{'700' if kalin else '400'};font-style:{'italic' if italik else 'normal'};'>"
        f"{_html.escape(str(metin))}</div>", unsafe_allow_html=True)


def _piyasa_tedbir_govdesi():
    """Pop-up'in (ve acilamazsa satir ici yedegin) icerigi: bekleyen tespitleri sirayla gosterir."""
    from db import piyasa_tedbir_onayla, piyasa_tedbir_reddet
    from piyasa_tedbir import etki_ozeti, TEDBIR_ETIKET
    liste = _bekleyen_piyasa_tedbirleri_onbellekli()
    if not liste:
        st.info("Onay bekleyen SPK kararı kalmadı.")
        return
    t = liste[0]
    tedbir = str(t.get("tedbir_turu") or "")
    kaldirma = tedbir in ("KALDIRMA", "KISMI_KALDIRMA")
    kismi = tedbir == "KISMI_KALDIRMA"
    ek = {}
    if kismi:                       # v2.0.7.370: acilan / kapali kalan fon listeleri (JSON)
        import json as _json
        try:
            ek = _json.loads(t.get("ek_veri") or "{}")
        except Exception:
            ek = {}
    if len(liste) > 1:
        _tedbir_yazi(f"1 / {len(liste)} bekleyen karar", boyut=13.5, renk="#1f2937", kalin=True)
    try:
        _tarih = t["kaynak_tarihi"].strftime("%d.%m.%Y") if t.get("kaynak_tarihi") else ""
    except Exception:
        _tarih = str(t.get("kaynak_tarihi") or "")
    renk = "#166534" if kaldirma else "#b91c1c"
    # v2.0.7.450: kapali fon acilisi TEFAS islem verisinden de tespit edilir (fon_acilis.py)
    _tefas_kaynak = str(t.get("kaynak_turu") or "") == "TEFAS_AKIS"
    _kaynak_baslik = ("TEFAS işlem verisi" if _tefas_kaynak else f"SPK Bülteni {t.get('kaynak_referans','')}")
    st.markdown(
        f"<div style='border-left:5px solid {renk};background:#f8fafc;padding:10px 14px;border-radius:6px;'>"
        f"<div style='font-size:13.5px;color:#1f2937;'>{_kaynak_baslik} &nbsp;·&nbsp; {_tarih}</div>"
        f"<div style='font-size:17px;font-weight:700;color:{renk};margin-top:2px;'>{TEDBIR_ETIKET.get(tedbir, tedbir)}</div>"
        f"<div style='font-size:15px;margin-top:4px;'><b>{t.get('deger','')}</b></div></div>",
        unsafe_allow_html=True)

    try:
        etki = etki_ozeti(load_universe(), t["eslesme_turu"], t["deger"], 8)
    except Exception:
        etki = {"adet": 0, "ornekler": [], "genis": False}
    if kismi:
        _ac, _kal = list(ek.get("acilan_tk") or ek.get("acilan") or []), list(ek.get("kalacak_tk") or ek.get("kalacak") or [])
        st.markdown(f"Onaylarsanız şirket kuralı **kaldırılır**: **{len(_ac)} fon yeniden açılır** (Optima Skoru yeniden "
                    f"hesaplanır) ve **{len(_kal)} fon kapalı kalır** (her biri için tekil kural yazılır).")

        def _liste(tk, azami=24):
            return ", ".join(str(x) for x in tk[:azami]) + (f" (+{len(tk) - azami} daha)" if len(tk) > azami else "")
        _tedbir_yazi("Yeniden açılacak: " + (_liste(_ac) or "-"), boyut=14, renk="#14532d", kalin=True)
        _tedbir_yazi("Kapalı kalacak: " + (_liste(_kal) or "-"), boyut=14, renk="#7f1d1d", kalin=True)
    elif kaldirma:
        st.markdown(f"Onaylarsanız bu kural **kaldırılır**; **{etki['adet']} varlığın** Optima Skoru yeniden hesaplanır.")
    else:
        st.markdown(f"Onaylarsanız **{etki['adet']} varlığın** Optima Skoru **0'a sabitlenir** "
                    f"(Ana Sayfa, e-postalar ve tüm tablolarda).")
    if etki["genis"]:
        st.error(f"Etki çok geniş ({etki['adet']} varlık). Onaylamadan önce bülteni mutlaka kontrol edin.")
    if etki["ornekler"] and not kismi:
        _tedbir_yazi("Etkilenen varlıklar (örnek): " + ", ".join(f"{tk} - {str(ad)[:34]}" for tk, ad in etki["ornekler"]),
                     boyut=14, renk="#1f2937")
    if t.get("ai_gerekce"):
        import html as _html
        _ana, _ayrac, _alinti = str(t["ai_gerekce"]).partition(" Bültenden: ")
        st.markdown(
            "<div style='background:#f1f5f9;border:1px solid #94a3b8;border-radius:6px;padding:10px 12px;margin:6px 0;"
            "color:#111827;font-size:14.5px;line-height:1.55;'>"
            f"<div>{_html.escape(_ana)}</div>"
            + (f"<div style='margin-top:6px;font-style:italic;color:#1f2937;'>Bültenden: {_html.escape(_alinti)}</div>"
               if _ayrac else "")
            + "</div>", unsafe_allow_html=True)
    if t.get("kaynak_url"):
        st.link_button("Fonun TEFAS sayfasını aç" if _tefas_kaynak else "Bülteni PDF olarak aç", str(t["kaynak_url"]))

    c1, c2 = st.columns(2)
    _kid = _cur_user["id"] if _cur_user else None
    with c1:
        if st.button("Onayla", key=f"tedbir_onay_{t['id']}", type="primary", use_container_width=True):
            if piyasa_tedbir_onayla(t["id"], _kid):
                _piyasa_tedbir_cache_temizle()
                st.rerun()
            elif _tedbir_zaten_karara_baglandi(t["id"]):
                _piyasa_tedbir_cache_temizle()
                st.rerun()
            else:
                st.error("Kaydedilemedi - veritabanı yazması başarısız (sunucu loglarına bakın). Tekrar deneyin.")
    with c2:
        if st.button("Reddet", key=f"tedbir_red_{t['id']}", use_container_width=True):
            if piyasa_tedbir_reddet(t["id"], _kid):
                _piyasa_tedbir_cache_temizle()
                st.rerun()
            elif _tedbir_zaten_karara_baglandi(t["id"]):
                _piyasa_tedbir_cache_temizle()
                st.rerun()
            else:
                st.error("Reddedilemedi - veritabanı yazması başarısız (sunucu loglarına bakın). Tekrar deneyin.")
    if st.button("Daha sonra incele", key=f"tedbir_ertele_{t['id']}", use_container_width=True):
        st.session_state[_TEDBIR_ERTELE_KEY] = True
        st.rerun()
    _tedbir_yazi("Bu karar TÜM kullanıcılar için geçerlidir ve hemen uygulanır; ilk veren kullanıcının kararı geçer. "
                 "Reddedilen karar 30 gün boyunca tekrar sorulmaz. 'Daha sonra incele' bu oturumda pencereyi "
                 "susturur; karar silinmez.", boyut=13.5, renk="#1f2937")


_piyasa_tedbir_modali = (st.dialog("SPK kararı - onayınız gerekiyor")(_piyasa_tedbir_govdesi)
                         if hasattr(st, "dialog") else None)

_tedbir_modal_acik = False
try:
    # v2.0.7.368 (Bahri'nin talebi): pencere artik GIRIS YAPMIS TUM kullanicilara acilir (eskiden yalniz admin).
    _bekleyen_tedbirler = _bekleyen_piyasa_tedbirleri_onbellekli() if _cur_user else []
except Exception:
    _bekleyen_tedbirler = []

if _bekleyen_tedbirler:
    st.warning(f"**{len(_bekleyen_tedbirler)} adet SPK kararı onayınızı bekliyor** — siz onaylamadan "
               f"Optima Skor'a uygulanmaz.")
    if st.session_state.get(_TEDBIR_ERTELE_KEY):
        if st.button("Onay penceresini aç", key="tedbir_modal_yeniden_ac"):
            st.session_state.pop(_TEDBIR_ERTELE_KEY, None)
            st.rerun()
    else:
        try:
            if _piyasa_tedbir_modali is None:
                raise RuntimeError("st.dialog bu Streamlit surumunde yok")
            _piyasa_tedbir_modali()
            _tedbir_modal_acik = True
        except Exception as _tedbir_modal_hata:
            print(f"[app] SPK tedbir modali acilamadi (satir ici panele dusuldu): {_tedbir_modal_hata}", flush=True)
            with st.expander("Onay bekleyen SPK kararları (pencere açılamadı - buradan onaylayabilirsiniz)", expanded=True):
                _piyasa_tedbir_govdesi()
# ══ BITTI: SPK_TEDBIR_ONAY ════════════════════════════════════════════════════════════════

if (_bekleyen_tespitler and hasattr(st, "dialog")
        and not st.session_state.get(_MODAL_ERTELE_KEY)
        and not _tedbir_modal_acik):      # v2.0.7.366: bir calismada TEK dialog - SPK karari onceliklidir

    @st.dialog("Otomatik tespit")
    def _tespit_onay_modali():
        _tm = _bekleyen_tespitler[0]
        _tkm = _tm["kalip_key"]
        _sdm = _tm.get("siddet", "Orta")
        if len(_bekleyen_tespitler) > 1:
            st.caption(f"1 / {len(_bekleyen_tespitler)} bekleyen tespit")
        _cumle_m = _tm.get("ai_gerekce", "") or (
            f"{_KALIP_ISIM.get(_tkm, _tkm)} kalıbı tespit edildi.")
        _cumle_m = _cok_kaynakli_cumle_olustur(
            _cumle_m, _tm.get("haber_kaynak"), _tm.get("teyit_listesi"))
        st.markdown(f"{_cumle_m} **Onaylıyor musunuz?**")

        _onizleme = _tespit_puan_onizleme(_tkm, _sdm)
        if _onizleme:
            st.caption("Onaylarsanız uygulanacak")
            for _kat_ad_m, _puan_m in _onizleme:
                _pc1, _pc2 = st.columns([3, 1])
                _pc1.markdown(_kat_ad_m)
                _pc2.markdown(f"**{_puan_m:+.1f}**")

        # v2.0.7.195 (Bahri'nin talebi, 25 Ağustos 2026 — "Kalıp/Şiddet/
        # Geçerlilik yazısının daha çok görünürlüğünü sağla"): sade,
        # gri bir st.caption yerine, şiddete göre renklenen (Yüksek=
        # kırmızı, Orta=turuncu, Düşük=gri), daha büyük/kalın bir rozet.
        _siddet_renk = {"Yüksek": "#b91c1c", "Orta": "#b45309", "Düşük": "#6b7280"}.get(_sdm, "#6b7280")
        st.markdown(
            f"""<div style="background:#f3f4f6;border-left:4px solid {_siddet_renk};
                 border-radius:6px;padding:10px 14px;margin:6px 0;font-size:15px;">
                 <b>Kalıp:</b> {_KALIP_ISIM.get(_tkm, _tkm)} &nbsp;·&nbsp;
                 <b>Şiddet:</b> <span style="color:{_siddet_renk};font-weight:700;">{_sdm}</span>
                 &nbsp;·&nbsp; <b>Geçerlilik:</b> 48 saat</div>""",
            unsafe_allow_html=True)
        _kaynak_bolumu_goster(_tm)
        # v2.0.7.215: Eski "Ayrıca ... teyit edildi" satırı KALDIRILDI -
        # bu bilgi artık ana cümlenin başında ve yukarıdaki numaralı
        # Kaynak listesinde zaten gösteriliyor (bkz. yukarıdaki yorumlar).

        _mc1, _mc2 = st.columns(2)
        with _mc1:
            if st.button("Onayla", key="modal_tespit_onay",
                         use_container_width=True):
                try:
                    from db import tespit_onayla
                    # v2.0.7.192 (Bahri'nin bulgusu, 25 Ağustos 2026 —
                    # "onay butonunu tıklıyorum ama hiçbir buton
                    # çalışmıyor"): KESİN KÖK NEDEN - `tespit_onayla`
                    # HATA FIRLATMIYOR, veritabanı yazması başarısız
                    # olsa bile SADECE `False` döndürüyor (arka planda
                    # print ediyor, kullanıcıya hiç yansımıyor). Buradaki
                    # eski kod bu dönüş değerini HİÇ KONTROL ETMİYORDU -
                    # "except" bloğu hiçbir zaman tetiklenmiyordu (çünkü
                    # exception hiç fırlamıyordu), kod her zaman "else"
                    # dalına düşüp SESSİZCE cache temizleyip rerun
                    # ediyordu. Gerçek bir yazma hatası olduğunda,
                    # veritabanındaki satır GÜNCELLENMEMİŞ haliyle
                    # kalıyordu - rerun sonrası AYNI tespit AYNI pop-up'ta
                    # tekrar görünüyordu, hiçbir hata mesajı olmadan -
                    # tam da Bahri'nin tarif ettiği "hiçbir şey olmuyor"
                    # deneyimi.
                    _basarili = tespit_onayla(_cur_user["id"] if _cur_user else None, _tm["id"])
                except Exception as _me1:
                    st.error(f"Onaylanamadı: {_me1}")
                else:
                    if _basarili:
                        # v2.0.7.193 (Bahri'nin bulgusu, 25 Ağustos 2026 —
                        # "onay butonu çok geç çalıştı"): `st.cache_data.
                        # clear()` (GENEL temizleme) yerine SADECE bu iki
                        # küçük tespit önbelleğini temizliyoruz. Eski kod
                        # UYGULAMADAKİ HER önbellekli fonksiyonu (tüm evren
                        # CSV'si, BIST/TEFAS verileri, her şey) tek seferde
                        # siliyordu - onay sonrası rerun bu yüzden HER ŞEYİ
                        # sıfırdan yeniden hesaplamak zorunda kalıyor,
                        # "çok geç çalıştı" hissi buradan geliyordu.
                        try:
                            _bekleyen_tespitler_onbellekli.clear()
                            _onaylanmis_tespitler_onbellekli.clear()
                        except Exception:
                            st.cache_data.clear()  # guvenli yedek - fonksiyonlar hic tanimlanmamissa
                        st.rerun()
                    else:
                        st.error(
                            "Onaylanamadı - veritabanı yazması başarısız "
                            "oldu (sunucu loglarına bakılmalı). Tekrar "
                            "deneyin, sürerse Bahri'ye bildirin.")
        with _mc2:
            if st.button("Reddet", key="modal_tespit_red",
                         use_container_width=True):
                try:
                    from db import tespit_reddet
                    _basarili = tespit_reddet(_cur_user["id"] if _cur_user else None, _tm["id"])
                except Exception as _me2:
                    st.error(f"Reddedilemedi: {_me2}")
                else:
                    if _basarili:
                        try:
                            _bekleyen_tespitler_onbellekli.clear()
                            _onaylanmis_tespitler_onbellekli.clear()
                        except Exception:
                            st.cache_data.clear()
                        st.rerun()
                    else:
                        st.error(
                            "Reddedilemedi - veritabanı yazması başarısız "
                            "oldu (sunucu loglarına bakılmalı). Tekrar "
                            "deneyin, sürerse Bahri'ye bildirin.")

        if st.button("Daha sonra incele", key="modal_tespit_ertele",
                     use_container_width=True):
            st.session_state[_MODAL_ERTELE_KEY] = True
            st.rerun()
        st.caption(
            "Kutuyu kapatırsanız sayfa yenilendiğinde tekrar açılır. "
            "Bu oturumda bir daha çıkmasın isterseniz 'Daha sonra incele' "
            "düğmesini kullanın - tespit silinmez, Ana Sayfa'daki listede "
            "durmaya devam eder.")

    # v2.0.7.250 (5 Eylul 2026, Bahri'nin bulgusu - "StreamlitInvalidLayout
    # ContextError: Dialogs may not be nested inside other dialogs"): Kesin
    # kok neden tam olarak izole edilemedi (Streamlit'in kendi ic durum
    # takibiyle ilgili, muhtemelen COK sayida bekleyen tespit - "11 adet" -
    # ile ilgili bir kenar durum) - AMA modal opsiyonel bir gosterim
    # katmani: "Onay Bekleyen Otomatik Tespitler" listesi (Ana Sayfa'da,
    # asagida) AYNI onay/red islevini modal OLMADAN zaten saglıyor. Bu
    # yuzden modal acilirken BEKLENMEDİK bir hata olursa TUM UYGULAMANIN
    # COKMESİ yerine SESSIZCE atlaniyor - kullanici alttaki listeden
    # onay/red islemine devam edebilir, hicbir islevsellik kaybolmuyor.
    try:
        _tespit_onay_modali()
    except Exception as _modal_hata:
        print(f"[app] Otomatik tespit modali acilamadi (atlaniyor, liste "
              f"uzerinden onay/red hala calisir): {_modal_hata}", flush=True)

# v2.0.7.158 (Bahri'nin kararı, 19 Ağustos 2026): Bu blok ESKİDEN
# `if st.session_state.get("beklenti_aktif"):` içindeydi - yani sidebar'daki
# ana anahtar KAPALIYKEN, kullanıcı bir tespiti onaylasa bile Optima Skor'a
# HİÇ uygulanmıyordu (sessiz işlevsizlik). Sidebar bölümü kaldırıldığı için
# bu kapı da kaldırıldı: ONAYLANAN TESPİTLER ARTIK HER ZAMAN UYGULANIR.
# Kullanıcının kontrolü artık anahtarda değil, ONAY/RED kararının kendisinde.
# Uygulanmayı durdurmanın iki yolu var: (1) tespiti en baştan Reddet,
# (2) hiçbir şey yapma - onaylanan tespitler 48 saat sonra `gecerlilik_bitis`
# ile kendiliğinden düşer (bkz. db.tespit_ekle, gecerlilik_saat=48).
try:
    from db import get_onaylanmis_tespitler as _got_raw

    # v2.0.7.168: yukarıdaki _bekleyen_tespitler_onbellekli ile AYNI
    # sebep/çözüm - bu çağrı da ÖNBELLEKSİZDİ, her rerun'da yeni bir
    # Supabase bağlantısı açıyordu. 20 saniyelik önbellek eklendi.
    # v2.0.7.203 (Bahri'nin talebi — "Optima Skor kişiye özel olsun"):
    # kullanici_id artık PARAMETRE - önbellek de otomatik olarak
    # kullanıcı bazlı ayrışıyor (bkz. yukarıdaki _bekleyen_tespitler_
    # onbellekli'deki AYNI açıklama).
    @st.cache_data(ttl=20, show_spinner=False)
    def _onaylanmis_tespitler_onbellekli(_kid):
        return _got_raw(_kid)

    _onaylanmis_tespitler = (
        _onaylanmis_tespitler_onbellekli(_cur_user["id"]) if _cur_user else [])
except Exception:
    _onaylanmis_tespitler = []

# Aynı kalıp için birden fazla onaylı tespit varsa (ör. iki ayrı haber aynı
# "Fed şahin sürprizi" kalıbına düştüyse) puan İKİ KEZ eklenmez - YÜKSEK olan
# şiddet kazanır, kalıp tek kez sayılır.
_siddet_sira = {"Düşük": 0, "Orta": 1, "Yüksek": 2}
for _tespit in _onaylanmis_tespitler:
    _tk = _tespit["kalip_key"]
    _ts = _tespit.get("siddet", "Orta")
    if _tk not in _KALIP_TABLOSU:
        continue  # eski/tanimsiz bir kalip - guvenli sekilde atla
    _mevcut = _beklenti_ayarlar.get(_tk)
    if _mevcut is None or _siddet_sira.get(_ts, 1) > _siddet_sira.get(_mevcut, 1):
        _beklenti_ayarlar[_tk] = _ts

_beklenti_log = []
_beklenti_kategori_ayar = {"MADEN": 0.0, "DOVIZ": 0.0, "BIST": 0.0, "KRIPTO": 0.0}
if _beklenti_ayarlar:
    _siddet_carpan = {"Düşük": 0.5, "Orta": 1.0, "Yüksek": 1.5}
    _risk_carpan = {"Çok Düşük": 0.4, "Düşük": 0.7, "Orta": 1.0,
                    "Yüksek": 1.3, "Çok Yüksek": 1.6}.get(risk, 1.0)
    for _kalip_key, _siddet in _beklenti_ayarlar.items():
        _carpan = _siddet_carpan.get(_siddet, 1.0) * _risk_carpan
        for _kat, _puan in _KALIP_TABLOSU.get(_kalip_key, {}).items():
            _beklenti_kategori_ayar[_kat] += _puan * _carpan
        # v2.0.7.158: kaynak etiketi ("manuel"/"onaylanmış otomatik") artık
        # tek türden olduğu için satırdan çıkarıldı - hepsi onaylanmış
        # otomatik tespit.
        _beklenti_log.append(f"{_KALIP_ISIM[_kalip_key]} ({_siddet} şiddet)")

    # v2.0.7.150 (Bahri'nin bulgusu, 18 Ağustos 2026 — "Ort. Optima Skor
    # yine de eskide kalmış"): KÖK NEDEN bulundu - birçok Döviz/Maden/
    # BIST varlığının Optima_Skor'u henüz NaN'dı (hiç hesaplanmamış).
    # NaN + puan = NaN (Python/pandas'ta NaN aritmetiği hep NaN verir) -
    # yani ayarlama bu varlıklar için SESSİZCE hiç uygulanmıyordu, sonra
    # sayfa kendi "eksik skoru doldur" mantığıyla bunları HAM (ayarlanmamış)
    # formülle dolduruyordu. En üstte gösterilen (zaten skoru olan) birkaç
    # varlık doğru ayarlanmış görünürken, geri kalanların ÇOĞU ayarlamayı
    # hiç almıyor, ortalama da bu yüzden eski kalıyordu. Düzeltme:
    # ayarlama uygulanmadan ÖNCE, etkilenen kategorilerdeki TÜM eksik
    # (NaN) Optima_Skor'lar önce scoring.py ile tam olarak hesaplanıp
    # dolduruluyor - böylece ayarlama HİÇBİR varlığı atlamadan uygulanır.
    #
    # v2.0.7.242 (2 Eylül 2026, Bahri'nin bulgusu — "onayladıktan sonra
    # neden çok uzun süre bekliyorum"): KESİN KÖK NEDEN BULUNDU. Aşağıdaki
    # `.apply(..., axis=1)` çağrısı satır satır Python seviyesinde
    # çalışıyor (pandas'ın en yavaş kalıplarından biri) VE ÖNBELLEKSİZDİ -
    # bir tespit onaylandığında SADECE o anki tıklamada değil, tespitin
    # 48 saatlik geçerlilik süresi boyunca HER TEK sayfa yenilemesinde/
    # etkileşiminde (Streamlit her etkileşimde TÜM betiği yeniden
    # çalıştırır) BIST'in (772 satır) NaN skorlu TÜM satırları için
    # YENİDEN hesaplanıyordu - "onayladıktan sonra uzun süre bekleme"
    # aslında tek seferlik değil, SÜREKLİ tekrar eden bir yavaşlıktı.
    # Çözüm: hesaplama `st.cache_data` ile önbelleğe alındı (5 dakika) -
    # aynı eksik-skorlu alt küme için tekrar tekrar hesaplama yapılmıyor,
    # sadece alttaki veri gerçekten değiştiğinde (CSV yenilendiğinde)
    # yeniden hesaplanıyor.
    @st.cache_data(ttl=300, show_spinner=False)
    def _eksik_skor_doldur_onbellekli(_alt_df: pd.DataFrame) -> pd.Series:
        return _alt_df.apply(
            lambda r: optima_score(
                float(r.get("RSI", 50) or 50), float(r.get("Ret1M", 0) or 0),
                vol=float(r.get("Vol", 30) or 30),
                has_fundamental=any(
                    v is not None and str(v) != "nan" and float(v or 0) > 0
                    for v in (r.get("PB"), r.get("PE"), r.get("DY"))),
                pb=r.get("PB"), pe=r.get("PE"), dy=r.get("DY"), **_skor_grubu(r)),
            axis=1)

    _etkilenen_kategoriler = [k for k, v in _beklenti_kategori_ayar.items() if v != 0]
    for _kat_doldur in _etkilenen_kategoriler:
        _mask_eksik = (df_uni["Kategori"] == _kat_doldur) & (df_uni["Optima_Skor"].isna())
        if _mask_eksik.any():
            df_uni.loc[_mask_eksik, "Optima_Skor"] = _eksik_skor_doldur_onbellekli(
                df_uni.loc[_mask_eksik])

    for _kat, _ayar in _beklenti_kategori_ayar.items():
        if _ayar != 0:
            _mask_bk = df_uni["Kategori"] == _kat
            df_uni.loc[_mask_bk, "Optima_Skor"] = (
                df_uni.loc[_mask_bk, "Optima_Skor"] + _ayar).clip(0, 100)

    # v2.0.7.149: TÜM sayfalarda görünen kısa bir üst şerit - kullanıcı
    # hangi sayfada olursa olsun ayarlamanın aktif olduğunu ve HANGİ
    # kategorilerin ne kadar etkilendiğini bilsin, sadece Ana Sayfa'da
    # değil.
    st.info(
        f"**Onayladığınız tespitler uygulanıyor** — {', '.join(_beklenti_log)} (Risk: {risk}). "
        f"Değerli Maden **{_beklenti_kategori_ayar['MADEN']:+.1f}**, "
        f"Döviz **{_beklenti_kategori_ayar['DOVIZ']:+.1f}**, "
        f"BIST **{_beklenti_kategori_ayar['BIST']:+.1f}**, "
        f"Kripto **{_beklenti_kategori_ayar['KRIPTO']:+.1f}** puan ayarlandı — "
        f"tahmin değildir, onayladığınız tespitlere dayalıdır."
    )

# v1.9.7 - Otomatik veri yenileme (her 60 saniyede sessiz re-run)
# Cache hit oldugunda kullanici fark etmez, cache miss oldugunda yeni veri gelir.
# Boylece kullanici hicbir buton tiklamadan portfoyundeki fiyatlari guncel gorur.
if _AUTOREFRESH_OK:
    # v2.0.1 - Autorefresh interval 60sn -> 5dk
    # Sebep: Her 60sn'de tum sayfa rerun ediliyor, bu da Streamlit'in stale
    # opacity efektine yol acip kisa bulanikliga sebep oluyordu. 5dk daha
    # makul: canli veri (BIST/kripto) zaten dakika hassasiyetinde degil,
    # autorefresh esas amaci sidebar timestamp + manuel calismayan widget'lar
    # icin gerekli minimum yenileme.
    _st_autorefresh(interval=300_000, key="trendsurf_auto_refresh", limit=None)

# v1.9.7.5 - Selective BIST refresh ACIL DEVRE DISI
# Sebep: app sayfa render'inda selective refresh bazen takiliyor, sayfalar bos kaliyor
# EUKYO/diger BIST tickerlari CSV verisinden gelir (worker.py her gun gunceller)
# v1.9.8'de daha guvenli bir strateji ile (kisa timeout + async pattern) tekrar acilacak
_portfolio_bist_tickers = []  # placeholder, kullanilmiyor
# Asagidaki blok comment'lendi - timeout korumasi yetersiz kaldi:
# try:
#     ... selective BIST refresh kodu ...
# except Exception:
#     pass

# session_state: seçili ticker
for pg in PAGES:
    if f"sel_{pg}" not in st.session_state:
        st.session_state[f"sel_{pg}"]=None

RISK_W={
    "Çok Düşük":{"TEFAS":.60,"DOVIZ":.20,"MADEN":.10,"BIST":.08,"KRIPTO":.02},
    "Düşük":    {"TEFAS":.45,"DOVIZ":.15,"MADEN":.15,"BIST":.20,"KRIPTO":.05},
    "Orta":     {"TEFAS":.30,"DOVIZ":.10,"MADEN":.15,"BIST":.35,"KRIPTO":.10},
    "Yüksek":   {"TEFAS":.15,"DOVIZ":.08,"MADEN":.12,"BIST":.45,"KRIPTO":.20},
    "Çok Yüksek":{"TEFAS":.05,"DOVIZ":.05,"MADEN":.10,"BIST":.50,"KRIPTO":.30},
}

# ══════════════════════════════════════════════════════════════
# ANA SAYFA
# ══════════════════════════════════════════════════════════════

def _render_gerceklesmis_kar_zarar(_cur_user):
    """v2.0.7.111 - Bahri'nin bulgusu (30 Temmuz 2026): portfoy tamamen
    bosaldiginda (tum pozisyonlar satildiginda) bu bolum eskiden HIC
    gorunmuyordu, cunku birazdan gorulecek 'Henuz pozisyon yok' mesajinin
    hemen ardindan gelen st.stop() TUM sayfa calismasini durduruyordu -
    bu bolume (portfolio_sales tablosundan gelen satis gecmisi/gerceklesen
    kar-zarar) hic sira gelmiyordu. Bu bolum ACIK POZISYONLARA bagli
    DEGIL (sadece _cur_user'a bagli) - fonksiyona cikarildi, hem bos hem
    dolu portfoy durumunda cagrilabilsin diye."""
    # ══════════════════════════════════════════════════════════
    # v2.0.7.49 - GERÇEKLEŞMİŞ KÂR/ZARAR (Bahri'nin talebi): gerçek bir
    # muhasebe katmanı - satış geçmişi, komisyon/vergi düşülmüş net K/Z,
    # tarih aralığı + aylık/yıllık özet raporu.
    # DUZELTME (v2.0.7.49): Bu blok yanlislikla "elif page in CAT:"
    # (BIST/TEFAS/Doviz/Maden/Kripto ortak blogu) icine eklenmisti - bu
    # yuzden TUM kategori sayfalarinda goruyordu. Dogru yere (yalnizca
    # Portfoyum sayfasinin sonuna) tasindi. Ayrica emoji/widget KESINLIKLE
    # kullanilmiyor - proje kuralinin ihlaliydi, duzeltildi.
    # ══════════════════════════════════════════════════════════
    st.divider()
    st.subheader("Gerçekleşmiş Kâr/Zarar (Muhasebe)")
    from portfolio_ledger import (get_fee_settings, save_fee_settings,
                                   get_sales_history, get_monthly_summary,
                                   get_yearly_summary, get_realized_summary)

    with st.expander("Komisyon / Vergi Ayarları (kategori bazlı)"):
        st.caption(
            "Aşağıdaki oranlar genel/yaklaşık başlangıç değerleridir, kesin "
            "mali müşavirlik veya vergi danışmanlığı yerine geçmez. Kendi "
            "aracı kurumunuzun/borsanızın komisyon oranına ve güncel "
            "mevzuata göre düzenleyin.")
        _fee_ayarlari = get_fee_settings(_cur_user["id"])
        for _cat_key, _cat_lbl in [("BIST","BIST"),("TEFAS","TEFAS"),
                                     ("KRIPTO","Kripto"),("DOVIZ","Döviz"),
                                     ("MADEN","Değerli Maden")]:
            _fc1, _fc2, _fc3 = st.columns([1, 1, 1])
            _mevcut = _fee_ayarlari.get(_cat_key, {"fee_pct":0.0,"tax_pct":0.0})
            with _fc1:
                st.markdown(f"**{_cat_lbl}**")
            with _fc2:
                _yeni_fee = parse_tr(st.text_input(
                    "Komisyon %", value=fmt_tr(float(_mevcut["fee_pct"]), 2),
                    key=f"fee_ayar_{_cat_key}"))
            with _fc3:
                _yeni_tax = parse_tr(st.text_input(
                    "Vergi %", value=fmt_tr(float(_mevcut["tax_pct"]), 2),
                    key=f"tax_ayar_{_cat_key}"))
            if _yeni_fee != _mevcut["fee_pct"] or _yeni_tax != _mevcut["tax_pct"]:
                save_fee_settings(_cur_user["id"], _cat_key, _yeni_fee, _yeni_tax)

    _pl_tum = get_sales_history(_cur_user["id"])
    if _pl_tum.empty:
        st.caption("Henüz gerçekleşmiş (satılmış) bir işlem yok. Bir varlığı "
                   "yukarıdaki tablodan seçip Sat butonuyla satış kaydı "
                   "oluşturduğunuzda burada raporlanır.")
    else:
        # v2.0.7.58 - Yardimci Turkce format fonksiyonlari erken tanimlandi
        # (Aylik/Yillik ozet + Tum Islem Gecmisi, hepsi bunlari kullanir).
        def _tr_sayi(x, ondalik=2):
            try:
                return (f"{float(x):,.{ondalik}f}"
                        .replace(",", "X").replace(".", ",").replace("X", "."))
            except (TypeError, ValueError):
                return str(x)

        def _pl_netkz_renk(v):
            # v2.0.7.61 - CSS "text-align" hack'i kaldirildi - artik
            # column_config'in GERCEK alignment="right" parametresi
            # kullaniliyor, sadece renk burada kaliyor.
            try:
                sayi = float(str(v).replace(".", "").replace(",", "."))
            except (TypeError, ValueError):
                return ""
            if sayi > 0:
                return "color: #1b8a4a; font-weight: 600;"
            elif sayi < 0:
                return "color: #c0392b; font-weight: 600;"
            return ""

        st.markdown("**Tarih Aralığına Göre Özet**")
        dr1, dr2 = st.columns(2)
        import datetime as _dt_pl
        with dr1:
            _pl_bas = st.date_input("Başlangıç", key="pl_bas_tarih",
                                     value=_dt_pl.date.today() - _dt_pl.timedelta(days=30),
                                     format="DD.MM.YYYY")
        with dr2:
            _pl_bit = st.date_input("Bitiş", key="pl_bit_tarih", value=_dt_pl.date.today(),
                                     format="DD.MM.YYYY")
        # v2.0.7.62 - PERFORMANS: asagidaki 3 cagri artik AYRI sorgu
        # yapmiyor, yukarida zaten cekilmis "_pl_tum" DataFrame'ini
        # tekrar kullaniyor - Portfoyum sayfasi basina 4 yerine 1
        # veritabani sorgusu (Bahri'nin "sistem agirlasti" bulgusu).
        _ozet = get_realized_summary(_cur_user["id"],
                                      _pl_bas.strftime("%Y-%m-%d"),
                                      _pl_bit.strftime("%Y-%m-%d"),
                                      df=_pl_tum)
        o1, o2, o3, o4, o5 = st.columns(5)
        o1.metric("İşlem Sayısı", _ozet["islem_sayisi"])
        o2.metric("Brüt K/Z", f"{fmt_tr(_ozet['brut_kz'])} ₺")
        # v2.0.7.462: sifir tutar "-0,00" degil "0,00" yazilir
        o3.metric("Komisyon", f"{'-' if _ozet['komisyon'] > 0.004 else ''}{fmt_tr(_ozet['komisyon'])} ₺")
        o4.metric("Vergi", f"{'-' if _ozet['vergi'] > 0.004 else ''}{fmt_tr(_ozet['vergi'])} ₺")
        o5.metric("Net K/Z", f"{fmt_tr(_ozet['net_kz'])} ₺")

        # v2.0.7.58 - Aylik/Yillik ozet tablolarina Turkce sayi formati
        # uygulandi (onceki halde "68.35" gibi ingilizce noktali gorunuyordu).
        def _ozet_tablo_gostergisi(df_ozet):
            df_g = df_ozet.copy()
            for _c in ["Ödenmiş Komisyon (₺)", "Ödenmiş Vergi (₺)",
                       "İşlem Tutarı (₺)", "Toplam Net K/Z"]:
                if _c in df_g.columns:
                    df_g[_c] = df_g[_c].apply(lambda v: fmt_tr(v))
            if "Toplam Net K/Z" in df_g.columns:
                return df_g.style.map(_pl_netkz_renk, subset=["Toplam Net K/Z"])
            return df_g

        st.markdown("**Aylık Özet**")
        st.dataframe(_ozet_tablo_gostergisi(get_monthly_summary(_cur_user["id"], df=_pl_tum)),
                     width='stretch', hide_index=True)

        st.markdown("**Yıllık Özet**")
        st.dataframe(_ozet_tablo_gostergisi(get_yearly_summary(_cur_user["id"], df=_pl_tum)),
                     width='stretch', hide_index=True)

        st.markdown("**Tüm İşlem Geçmişi**")
        from portfolio_ledger import delete_sale_record, update_sale_record

        # v2.0.7.55 - Bahri'nin bulguları: (1) tarihler Turkce (GG.AA.YYYY)
        # olmali, (2) sayilar Turkce ondalik (virgul) formatinda olmali,
        # (3) Net K/Z pozitif/negatife gore yesil/kirmizi renklensin ve
        # genis rakamlar (100 bin+) icin sutun genisletilsin, (4) Miktar/
        # Komisyon/Vergi sutunlari daraltilsin.
        # v2.0.7.99 - Bahri'nin talebi (20 Temmuz 2026): Alış/Satış Tutarı
        # eklenince tablo genisleyip yatay scroll olusmustu. "Kategori"
        # sutunu (zaten Ticker'dan cikarilabilecek, az bilgi tasiyan bir
        # sutun) tamamen kaldirildi - yer acmak icin.
        _pl_gosterim = _pl_tum.drop(
            columns=["id", "Kategori", "Birim", "Komisyon %", "Vergi %", "Brüt K/Z", "Not"]).copy()

        # v2.0.7.98 - KRITIK EKSIKLIK DUZELTMESI (Bahri'nin bulgusu, 20
        # Temmuz 2026: gerçek bir altın satışı sonrası - ING dekontunda
        # "TL Karşılığı: 3.256,43 TL" yazarken, uygulamada sadece birim
        # fiyat (Satış Fiyatı) ve Net K/Z görünüyordu, GERÇEK SATIŞ TUTARI
        # (Miktar × Satış Fiyatı) hiçbir yerde gösterilmiyordu - banka
        # dekontuyla doğrudan karşılaştırma/mutabakat yapılamıyordu). Aynı
        # eksiklik Alış Tutarı için de geçerliydi. Artık ikisi de
        # (Miktar × ilgili birim fiyat) hesaplanıp tabloya ekleniyor,
        # ilgili fiyat sütununun hemen sağına yerleştiriliyor.
        _pl_gosterim.insert(
            _pl_gosterim.columns.get_loc("Alış Fiyatı") + 1, "Alış Tutarı",
            (_pl_tum["Miktar"] * _pl_tum["Alış Fiyatı"]).round(2))
        _pl_gosterim.insert(
            _pl_gosterim.columns.get_loc("Satış Fiyatı") + 1, "Satış Tutarı",
            (_pl_tum["Miktar"] * _pl_tum["Satış Fiyatı"]).round(2))

        for _dcol in ["Alış Tarihi", "Satış Tarihi"]:
            _pl_gosterim[_dcol] = pd.to_datetime(
                _pl_gosterim[_dcol], errors="coerce").dt.strftime("%d.%m.%Y")
        for _ncol in ["Miktar", "Alış Fiyatı", "Alış Tutarı", "Satış Fiyatı",
                      "Satış Tutarı", "Komisyon (₺)", "Vergi (₺)"]:
            _pl_gosterim[_ncol] = _pl_gosterim[_ncol].apply(_tr_sayi)
        _pl_gosterim["Net K/Z"] = _pl_gosterim["Net K/Z"].apply(lambda v: _tr_sayi(v))

        # v2.0.7.60 - DUZELTME (Bahri'nin bulgusu: ayri tablo denemesi -
        # kendi basligi ve satir araligiyla - "korkunc" gorundu, tabloyla
        # devam ediyormus gibi algilanmiyordu). TOPLAM satiri tekrar AYNI
        # tabloya donduruldu (v2.0.7.56'daki gibi) - tek baslik, sifir
        # bosluk, mukemmel hizalama. Bedel: o satirda da bir isaret kutusu
        # gorunur ama tiklaninca "bu bir kayit degil" diye uyarilip yok
        # sayilir - bu, iki ayri tablonun yarattigi gorsel kopukluktan
        # daha az rahatsiz edici.
        _pl_satir_sayisi = len(_pl_gosterim)
        _pl_toplam_netkz = float(_pl_tum["Net K/Z"].sum())
        _pl_toplam_alis  = float((_pl_tum["Miktar"] * _pl_tum["Alış Fiyatı"]).sum())
        _pl_toplam_satis = float((_pl_tum["Miktar"] * _pl_tum["Satış Fiyatı"]).sum())
        _pl_toplam_satir = {c: "" for c in _pl_gosterim.columns}
        _pl_toplam_satir["Ticker"] = "TOPLAM"
        _pl_toplam_satir["Alış Tutarı"] = _tr_sayi(_pl_toplam_alis)
        _pl_toplam_satir["Satış Tutarı"] = _tr_sayi(_pl_toplam_satis)
        _pl_toplam_satir["Net K/Z"] = _tr_sayi(_pl_toplam_netkz)
        _pl_gosterim = pd.concat(
            [_pl_gosterim, pd.DataFrame([_pl_toplam_satir])], ignore_index=True)

        def _pl_toplam_satir_kalin(row):
            if row.name == _pl_satir_sayisi:
                return ["font-weight: 700; border-top: 2px solid #1b2a4a;"] * len(row)
            return [""] * len(row)

        _pl_styled = (_pl_gosterim.style
                      .map(_pl_netkz_renk, subset=["Net K/Z"])
                      .apply(_pl_toplam_satir_kalin, axis=1))

        # v2.0.7.56 - Bahri'nin talebi: Kategori/Ticker/fiyat/tarih
        # sutunlari da daraltildi (yanal scroll azaltmak icin) - Miktar/
        # Komisyon/Vergi zaten kucuktu, digerleri de artik kucuk; Net K/Z
        # tek genis sutun (buyuk rakamlar icin, orn. 100.000+).
        # v2.0.7.99 - Bahri'nin talebi: Alış/Satış Tutarı eklenince yatay
        # scroll olustu - "Kategori" kaldirildi (yukarida), "Ticker"
        # Portfoy Varliklari Tablosu'yla AYNI piksel genisligine (79px)
        # cekildi, "Komisyon (₺)" basligi "Kom. (₺)" olarak kisaltilip
        # daha da daraltildi (sutun ADI degismedi - column_config'in ilk
        # pozisyonel argumanindan SADECE goruntu etiketi degistirildi,
        # tipki asagidaki Portfoy Varliklari Tablosu'ndaki "Skor" ->
        # "Optima Skor" deseninin aynisi).
        _pl_col_config = {
            "Ticker":        st.column_config.Column(width=79),
            "Miktar":        st.column_config.Column(width="small", alignment="right"),
            "Alış Fiyatı":   st.column_config.Column(width="small", alignment="right"),
            "Alış Tutarı":   st.column_config.Column(width="small", alignment="right"),
            "Alış Tarihi":   st.column_config.Column(width="small"),
            "Satış Fiyatı":  st.column_config.Column(width="small", alignment="right"),
            "Satış Tutarı":  st.column_config.Column(width="small", alignment="right"),
            "Satış Tarihi":  st.column_config.Column(width="small"),
            "Komisyon (₺)":  st.column_config.Column("Kom. (₺)", width=60, alignment="right"),
            "Vergi (₺)":     st.column_config.Column(width="small", alignment="right"),
            "Net K/Z":       st.column_config.Column(width="small", alignment="right"),
        }
        _pl_event = st.dataframe(
            _pl_styled, width='stretch', hide_index=True,
            column_config=_pl_col_config,
            on_select="rerun", selection_mode="single-row", key="pl_gecmis_tablo")
        _pl_sel = _pl_event.selection.rows if hasattr(_pl_event, "selection") else []
        if _pl_sel and _pl_sel[0] >= _pl_satir_sayisi:
            st.caption("TOPLAM satırı bir işlem kaydı değildir, düzenlenemez/silinemez.")
            _pl_sel = []
        if _pl_sel:
            _pl_si = _pl_sel[0]
            _pl_row = _pl_tum.iloc[_pl_si]
            _pl_sel_id = int(_pl_row["id"])
            _pl_sel_tkr = _pl_row["Ticker"]

            _pdz1, _pdz2 = st.columns([1, 1])
            if _pdz1.button(f"Düzelt: {_pl_sel_tkr}", type="primary", key="pl_duzelt_ac"):
                st.session_state["pl_duzelt_form_id"] = _pl_sel_id
            with _pdz2:
                st.caption(
                    "Bu kaydı silebilirsiniz (örn. bir test satışını geri almak "
                    "için). 'Pozisyonu geri aç' işaretlenirse satılan miktar "
                    "açık pozisyona geri eklenir; işaretlenmezse sadece "
                    "muhasebe kaydı silinir, pozisyon değişmez.")
            _pl_geri_ac = st.checkbox("Pozisyonu geri aç (miktarı portföye geri ekle)",
                                       key="pl_geri_ac")
            if st.button(f"Kaydı Sil: {_pl_sel_tkr}", type="secondary", key="pl_kayit_sil"):
                _pl_sonuc = delete_sale_record(_cur_user["id"], _pl_sel_id, _pl_geri_ac)
                if _pl_sonuc["basari"]:
                    st.success("Satış kaydı silindi.")
                    st.rerun()
                else:
                    st.error(_pl_sonuc["hata"])

            # v2.0.7.52 - Duzeltme formu (Bahri'nin talebi: silmek yetmez,
            # yanlis girilen bir kaydin miktar/fiyat/tarih/oranlari
            # duzeltilebilmeli).
            if st.session_state.get("pl_duzelt_form_id") == _pl_sel_id:
                with st.container(border=True):
                    st.markdown(f"**{_pl_sel_tkr} — Kayıt Düzeltme**")
                    dz1, dz2, dz3 = st.columns(3)
                    with dz1:
                        _dz_miktar = parse_tr(st.text_input(
                            "Miktar", value=fmt_tr(float(_pl_row["Miktar"]), 4),
                            key="dz_miktar"))
                    with dz2:
                        _dz_alis = parse_tr(st.text_input(
                            "Alış Fiyatı", value=fmt_tr(float(_pl_row["Alış Fiyatı"]), 4),
                            key="dz_alis"))
                    with dz3:
                        _dz_satis = parse_tr(st.text_input(
                            "Satış Fiyatı", value=fmt_tr(float(_pl_row["Satış Fiyatı"]), 4),
                            key="dz_satis"))
                    dz4, dz5, dz6 = st.columns(3)
                    import datetime as _dt_dz
                    with dz4:
                        try:
                            _dz_alis_tarih_val = _dt_dz.datetime.strptime(
                                str(_pl_row["Alış Tarihi"]), "%Y-%m-%d").date()
                        except Exception:
                            _dz_alis_tarih_val = _dt_dz.date.today()
                        _dz_alis_tarih = st.date_input(
                            "Alış Tarihi", value=_dz_alis_tarih_val,
                            key="dz_alis_tarih", format="DD.MM.YYYY")
                    with dz5:
                        try:
                            _dz_satis_tarih_val = _dt_dz.datetime.strptime(
                                str(_pl_row["Satış Tarihi"]), "%Y-%m-%d").date()
                        except Exception:
                            _dz_satis_tarih_val = _dt_dz.date.today()
                        _dz_satis_tarih = st.date_input(
                            "Satış Tarihi", value=_dz_satis_tarih_val,
                            key="dz_satis_tarih", format="DD.MM.YYYY")
                    with dz6:
                        st.caption("")
                    dz7, dz8 = st.columns(2)
                    with dz7:
                        _dz_komisyon = parse_tr(st.text_input(
                            "Komisyon (₺) — aracı kurumun kestiği gerçek tutar",
                            value=fmt_tr(float(_pl_row["Komisyon (₺)"]), 2),
                            key="dz_komisyon"))
                    with dz8:
                        _dz_vergi = parse_tr(st.text_input(
                            "Vergi (₺) — aracı kurumun kestiği gerçek tutar",
                            value=fmt_tr(float(_pl_row["Vergi (₺)"]), 2),
                            key="dz_vergi"))

                    dzb1, dzb2 = st.columns([1, 1])
                    if dzb1.button("Düzeltmeyi Kaydet", type="primary", key="pl_duzelt_kaydet"):
                        _dz_sonuc = update_sale_record(
                            _cur_user["id"], _pl_sel_id, _dz_miktar, _dz_alis,
                            _dz_alis_tarih.strftime("%Y-%m-%d"), _dz_satis,
                            _dz_satis_tarih.strftime("%Y-%m-%d"),
                            _dz_komisyon, _dz_vergi)
                        if _dz_sonuc["basari"]:
                            st.session_state.pop("pl_duzelt_form_id", None)
                            if _dz_sonuc.get("uyari"):
                                st.warning(_dz_sonuc["uyari"])
                            st.success(f"Kayıt düzeltildi — Net K/Z: {fmt_tr(_dz_sonuc['net_kz'])} ₺")
                            st.rerun()
                        else:
                            st.error(_dz_sonuc["hata"])
                    if dzb2.button("Vazgeç", key="pl_duzelt_vazgec"):
                        st.session_state.pop("pl_duzelt_form_id", None)
                        st.rerun()


def _render_sermaye_nakit_ozeti(_cur_user, portfolio, guncel_varlik_degeri):
    """v2.0.7.112 (Bahri'nin talebi, 30 Temmuz 2026): "başlangıç sermaye
    miktarının, ne kadar zamanda kaça geldiğinin, sattığımda ne kâr
    ettiğimin ve elimde güncel olarak finansal varlık veya nakit olarak
    ne miktarlar olduğunun" görülebilmesi. Bu fonksiyon, Gerçekleşmiş
    Kâr/Zarar bölümüyle AYNI mantıkla (bkz. _render_gerceklesmis_kar_zarar),
    hem portföy boşken hem doluyken çağrılır - sermaye/nakit takibi açık
    pozisyonlara bağlı değil, sadece kullanıcının kendisine bağlı.

    Tasarım (Bahri'nin onayıyla): sermaye tek seferlik sabit bir sayı
    DEĞİL - zaman içinde mevduat/çekim eklenip çıkarılabilen bir hareket
    defteri. Nakit bakiyesi negatife düşebilir (bilinçli - "sermaye
    hayali değil, gerçek durumu göstersin")."""
    from portfolio_ledger import (get_capital_tx_history, add_capital_tx,
                                   delete_capital_tx, get_sales_history,
                                   get_cash_balance)
    import datetime as _dt_cap

    st.divider()
    st.subheader("Sermaye ve Nakit Durumu")

    with st.expander("Sermaye Hareketi Ekle (Para Yatırma / Çekme)"):
        sc1, sc2, sc3 = st.columns([1, 1, 1])
        with sc1:
            _tx_secim = st.selectbox(
                "İşlem Tipi", ["Para Yatırma", "Para Çekme"], key="cap_tx_tip")
        with sc2:
            _tx_tutar_str = st.text_input(
                "Tutar (TL)", key="cap_tx_tutar", placeholder="Örn: 50.000")
        with sc3:
            _tx_tarih = st.date_input(
                "Tarih", key="cap_tx_tarih", format="DD.MM.YYYY")
        _tx_not = st.text_input(
            "Not (isteğe bağlı)", key="cap_tx_not",
            placeholder="Örn: Maaştan aktarım, ilk sermaye")
        if st.button("Kaydet", key="cap_tx_ekle_btn"):
            try:
                _tx_tutar = parse_tr(_tx_tutar_str) if _tx_tutar_str.strip() else 0.0
            except Exception:
                _tx_tutar = 0.0
            _tip = "DEPOSIT" if _tx_secim == "Para Yatırma" else "WITHDRAWAL"
            _sonuc = add_capital_tx(
                _cur_user["id"], _tip, _tx_tutar,
                _tx_tarih.strftime("%Y-%m-%d"), _tx_not)
            if _sonuc["basari"]:
                st.success("Sermaye hareketi kaydedildi.")
                st.rerun()
            else:
                st.error(_sonuc["hata"])

    _cap_df = get_capital_tx_history(_cur_user["id"])
    _sales_df_ozet = get_sales_history(_cur_user["id"])
    _hesap = get_cash_balance(
        _cur_user["id"], portfolio_rows=portfolio,
        sales_df=_sales_df_ozet, capital_df=_cap_df)

    _toplam_servet = _hesap["nakit_bakiye"] + guncel_varlik_degeri
    _toplam_getiri_tl = _toplam_servet - _hesap["net_sermaye"]
    try:
        _toplam_getiri_pct = ((_toplam_servet / _hesap["net_sermaye"] - 1) * 100
                               if _hesap["net_sermaye"] else 0.0)
    except Exception:
        _toplam_getiri_pct = 0.0

    m1, m2, m3, m4, m5 = st.columns(5)
    m1.metric("Net Yatırılan Sermaye", f"{fmt_tr(_hesap['net_sermaye'])} ₺")
    # v2.0.7.460: nakit = kullanilabilir + valorde bekleyen satis parasi
    if _hesap.get("valorde_bekleyen", 0) > 0:
        m2.metric("Kullanılabilir Nakit", f"{fmt_tr(_hesap['kullanilabilir_nakit'])} ₺",
                  delta=f"Valörde bekleyen: {fmt_tr(_hesap['valorde_bekleyen'])} ₺", delta_color="off",
                  help="Satış parasının henüz hesaba geçmemiş kısmı ayrı gösterilir; hesaba geçince "
                       "kullanılabilir nakde eklenir. Toplam nakit = kullanılabilir + valörde bekleyen.")
    else:
        m2.metric("Kullanılabilir Nakit", f"{fmt_tr(_hesap['nakit_bakiye'])} ₺")
    m3.metric("Güncel Varlık Değeri", f"{fmt_tr(guncel_varlik_degeri)} ₺")
    m4.metric("Toplam Servet (Nakit+Varlık)", f"{fmt_tr(_toplam_servet)} ₺")
    # v2.0.7.462: ayni sayfadaki uc getiri rakami ayri seyleri olcer; etiket ve aciklama bunu soyler
    m5.metric("Toplam Kâr/Zarar",
              f"{'+' if _toplam_getiri_tl >= 0 else ''}{fmt_tr(_toplam_getiri_tl)} ₺",
              delta=f"{'+' if _toplam_getiri_pct >= 0 else ''}{fmt_tr(_toplam_getiri_pct)}% (net sermayeye göre)",
              help="Toplam servet − net yatırılan sermaye: açık pozisyonların K/Z'si + gerçekleşmiş K/Z. Yüzde, net "
                   "yatırılan sermayeye bölünerek bulunur. Portföy tablosunun altındaki K/Z % yalnız açık "
                   "pozisyonların maliyetine göredir; Getiri Kıyaslaması'ndaki 'Portföyünüz' ise hesabın zaman "
                   "ağırlıklı getirisidir (para giriş-çıkışından ve alım zamanlamasından etkilenmez).")

    # v2.0.7.460: valorde bekleyen satislar
    if _hesap.get("valorde_bekleyen", 0) > 0:
        from portfolio_ledger import valorde_bekleyen_satislar
        _bek = valorde_bekleyen_satislar(_sales_df_ozet)
        if not _bek.empty:
            st.caption("Valörde bekleyen satış parası: " + "; ".join(
                f"{r['Ticker']} {fmt_tr(r['Net Hasılat'])} ₺ → {r['Hesaba Geçiş'].strftime('%d.%m.%Y')}"
                for _, r in _bek.iterrows())
                + ". Bu para hesaba geçmeden yeni alımda kullanılamaz (BIST T+2, fonlarda fon bazında "
                  "Takasbank listesi; resmi tatiller bir gün kaydırabilir).")

    # v2.0.7.460 (Bahri: "portföye ekstra para koymamız gerekiyor, bunu sistem sorabilir"): negatif nakit
    # kaydedilmemis bir para yatirmadir; tek tikla sermaye girisi olarak kaydedilebilir.
    if _hesap["nakit_bakiye"] < -0.005:
        _eksik_tl = round(-_hesap["nakit_bakiye"], 2)
        st.warning(
            f"Nakit bakiyeniz **-{fmt_tr(_eksik_tl)} ₺**: alışların toplamı, yatırdığınız sermaye ve satış "
            "gelirlerinden fazla. Gerçekte bir varlık, hesapta para olmadan alınamaz; muhtemelen bir para "
            "yatırma kaydı eksik. Eksik tutarı sermaye girişi olarak kaydedebilirsiniz.")
        _ek1, _ek2 = st.columns([1, 2], vertical_alignment="bottom")   # v2.0.7.461: dugme tarih kutusuyla hizali
        with _ek1:
            _ek_tarih = st.date_input("Para yatırma tarihi", key="cap_eksik_tarih", format="DD.MM.YYYY",
                                      help="Paranın hesaba gerçekte yatırıldığı tarih (bilmiyorsanız eksiğin "
                                           "oluştuğu alım tarihini seçin).")
        with _ek2:
            if st.button(f"Eksik {fmt_tr(_eksik_tl)} ₺'yi para yatırma olarak kaydet", key="cap_eksik_btn"):
                _r = add_capital_tx(_cur_user["id"], "DEPOSIT", _eksik_tl, _ek_tarih.strftime("%Y-%m-%d"),
                                    "Eksik sermaye tamamlama (negatif nakit)")
                if _r["basari"]:
                    st.success("Para yatırma kaydedildi.")
                    st.rerun()
                else:
                    st.error(_r["hata"])

    if _cap_df.empty:
        st.caption("Henüz bir sermaye hareketi (mevduat/çekim) kaydı yok. "
                   "Yukarıdaki bölümden ekleyebilirsin.")
    else:
        with st.expander("Sermaye Hareketi Geçmişi", expanded=False):
            _cap_show = _cap_df.copy()
            _cap_show["Tip"] = _cap_show["Tip"].map(
                {"DEPOSIT": "Para Yatırma", "WITHDRAWAL": "Para Çekme"})
            _cap_show["Tutar"] = _cap_show["Tutar"].apply(lambda v: fmt_tr(v, 2))
            _cap_show["Tarih"] = _cap_show["Tarih"].apply(
                lambda v: _dt_cap.datetime.strptime(v, "%Y-%m-%d").strftime("%d.%m.%Y")
                if v and len(str(v)) == 10 else v)
            st.dataframe(_cap_show.drop(columns=["id"]), width='stretch', hide_index=True)

            _sil_id = st.selectbox(
                "Silinecek işlem (id)", _cap_df["id"].tolist(), key="cap_tx_sil_id")
            if st.button("Seçili İşlemi Sil", key="cap_tx_sil_btn"):
                delete_capital_tx(_cur_user["id"], int(_sil_id))
                st.success("Sermaye hareketi silindi.")
                st.rerun()


@st.cache_data(ttl=3600, show_spinner=False)
def _benchmark_close_series(df):
    """v2.0.7.128 - yfinance'in degisen kolon bicimlerinden (MultiIndex ya
    da tekli) tek boyutlu bir Close Serisi cikarir. None donerse cagiran
    taraf o kiyaslamayi atlar."""
    if df is None or len(df) == 0:
        return None
    try:
        if isinstance(df.columns, pd.MultiIndex):
            for col in df.columns:
                if str(col[0]).lower() == "close":
                    return df[col]
            return None
        if "Close" in df.columns:
            return df["Close"]
        if "close" in df.columns:
            return df["close"]
        return df.iloc[:, 0]
    except Exception:
        return None


# v2.0.7.457 (Bahri: "BIST100 hatali gibi gorunuyor"): kiyaslama serilerinin BAZI = portfoyun ilk alis gunune
# kadarki SON kapanis. Eskiden veri tam ilk alis gunundan (BIST 100) ya da ilk alisa gore SIKI secilen periyotla
# (35 gun -> "1mo") cekiliyordu; ilk alis tatil/hafta sonu ya da periyot kisa kalinca seri baslangictan SONRA
# basliyor, eksik gun bfill ile SONRAKI kapanisla doluyordu (29 Ekim baslangic: BIST 100 bazi 30 Ekim 10.759,6
# oldu, grafik +%1,20 gosterdi; dogrusu 28 Ekim 11.165,4 bazla -%2,48). Altin/Dolar ayni sorundan etkileniyordu.
KIYAS_BAZ_TAMPON_GUN = 10
# v2.0.7.470: kiyas verisinin (ENAG aylik, 2 yillik tahvil, repo) KAYNAKLI basladigi en erken gun. Hesabin ilk alisi
# bundan eskiyse (Bahri'nin ING dekontlari: altin 2025 Eylul'den beri birikmis) karsilastirma bu gunden baslar ve o
# gune kadarki pozisyonlar baslangic gununun piyasa degeriyle acilis sayilir. Yeni kaynakli veri eklenirse ONCE bu
# tarih geriye cekilir (PROJE_NOTLARI.md v470).
KIYAS_EN_ERKEN_TARIH = pd.Timestamp("2026-04-01")


def _kiyas_periyodu(gun_farki: int) -> str:
    """get_hist periyodu: ilk alisa kadarki gun + tampon kadar geriye uzanan en kisa periyot."""
    g = int(gun_farki) + KIYAS_BAZ_TAMPON_GUN
    if g <= 30: return "1mo"
    if g <= 90: return "3mo"
    if g <= 180: return "6mo"
    if g <= 365: return "1y"
    if g <= 1095: return "3y"
    return "5y"


def _kiyas_seri_hizala(close_serisi, gun_araligi, bfill: bool = True):
    """Kapanis serisini gunluk araliga hizalar: her gun = o gune kadarki SON kapanis (ffill). Seri araliktan once
    hic veri icermiyorsa (yeni varlik) ilk gunler ilk kapanisla doldurulur (bfill, son care)."""
    _s = close_serisi.astype(float).copy()
    _idx = pd.to_datetime(_s.index)
    if getattr(_idx, "tz", None) is not None:
        _idx = _idx.tz_localize(None)
    _s.index = _idx.normalize()
    _s = _s[~_s.index.duplicated(keep="last")].sort_index()
    _s = _s.reindex(pd.DatetimeIndex(gun_araligi), method="ffill")
    return _s.bfill() if bfill else _s


@st.cache_data(ttl=300, show_spinner=False)
def _kiyaslama_ticker_serileri_cek(portfolio, ek_varliklar=(), baslangic_zorla=None, ham=False):
    """v2.0.7.132 (Bahri'nin bulgusu, 10 Ağustos 2026 — "sistem çok
    ağırlaşmış" şikayeti üzerine performans düzeltmesi): Bu, portföydeki
    her benzersiz ticker için geçmiş fiyat serisini (+ son güne canlı
    fiyat eziyor) çeken PAHALI kısımdı - hem `_kiyaslama_gunluk_serileri`
    (ana grafik) hem `_render_pozisyon_karsilastirma` (pozisyon grafiği)
    bunu AYRI AYRI, ÖNBELLEKSİZ yapıyordu - yani Portföyüm sayfası her
    açıldığında AYNI geçmiş veri 2 KEZ çekiliyordu, hiçbiri
    önbelleklenmiyordu (her widget etkileşiminde - Streamlit'in tam
    script yeniden çalıştırma modeli yüzünden - ikisi de baştan
    çalışıyordu). Artık TEK, PAYLAŞILAN, 5 DAKİKA önbellekli bu
    fonksiyon - iki grafik de aynı sonucu (aynı Streamlit oturumunda)
    tekrar tekrar çekmeden kullanıyor.

    Döner: (_ticker_seri: {ticker: pd.Series}, _gun_araligi: DatetimeIndex,
    _baslangic: date) - ya da hiçbir geçerli alış tarihi yoksa
    (None, None, None)."""
    import datetime as _dt_ks

    _tarihler = []
    for _p in portfolio:
        _t = _p.get("purchase_date", "")
        if _t and len(str(_t)) == 10:
            try:
                _tarihler.append(_dt_ks.date.fromisoformat(_t))
            except Exception:
                pass
    # v2.0.7.462: hesap getirisi icin baslangic = hesabin ilk alisi (kapanan islemler dahil)
    if baslangic_zorla is not None:
        _tarihler.append(baslangic_zorla)
    if not _tarihler:
        return None, None, None
    _baslangic = baslangic_zorla if baslangic_zorla is not None else min(_tarihler)
    _bugun = _dt_ks.date.today()
    if _baslangic >= _bugun:
        return None, None, None

    _gun_farki = (_bugun - _baslangic).days
    _period = _kiyas_periyodu(_gun_farki)   # v2.0.7.457: baz tamponu dahil

    _gun_araligi = pd.date_range(_baslangic, _bugun, freq="D")

    def _seri_hazirla(_close_serisi):   # v2.0.7.457: ortak, tamponlu baz (bkz. _kiyas_seri_hizala)
        return _kiyas_seri_hizala(_close_serisi, _gun_araligi)

    _ticker_seri = {}
    _ticker_ham = {}
    _benzersiz_tickerlar = []
    # v2.0.7.462: kapanan islemlerin varliklari da (satis kayitlari) cekilir
    _hepsi = list(portfolio) + [{"ticker": _t, "asset_type": _k} for _t, _k in (ek_varliklar or ())]
    for _p in _hepsi:
        _tkr = _p.get("ticker")
        _kat = _p.get("asset_type") or "BIST"
        if not _tkr or _tkr in _ticker_seri:
            continue
        _benzersiz_tickerlar.append(_tkr)
        try:
            _h = get_hist(_tkr, "", _kat, _period)
        except Exception:
            _h = None
        if _h is not None and not _h.empty and "Close" in _h.columns:
            _ticker_seri[_tkr] = _seri_hazirla(_h["Close"])
            # v2.0.7.463: geriye doldurulmamis seri (hesap getirisi: veri baslamadan onceki gunler alis fiyatinda)
            _ticker_ham[_tkr] = _kiyas_seri_hizala(_h["Close"], _gun_araligi, bfill=False)

    try:
        _canli_fiyatlar = _ld_portfolio_prices(df_uni, _benzersiz_tickerlar)
    except Exception:
        _canli_fiyatlar = {}
    for _tkr in _benzersiz_tickerlar:
        if _tkr not in _ticker_seri:
            continue
        _canli = _canli_fiyatlar.get(_tkr, 0.0)
        if not _canli or _canli <= 0:
            _match_u = df_uni[df_uni["Ticker"] == _tkr]
            if not _match_u.empty:
                try:
                    _canli = float(_match_u["Son_Fiyat"].iloc[0])
                except Exception:
                    _canli = 0.0
        if _canli and _canli > 0:
            _ticker_seri[_tkr].iloc[-1] = _canli
            if _tkr in _ticker_ham:
                _ticker_ham[_tkr].iloc[-1] = _canli

    if ham:   # v2.0.7.463
        return _ticker_seri, _gun_araligi, _baslangic, _ticker_ham
    return _ticker_seri, _gun_araligi, _baslangic


@st.cache_data(ttl=300, show_spinner=False)
def _kiyaslama_gunluk_serileri(portfolio, satislar=(), sermaye=()):
    """v2.0.7.128 (Bahri'nin talebi, 10 Ağustos 2026 — köklü yeniden
    tasarım): Portföyün VE her kıyaslama aracının GÜNLÜK kümülatif getiri
    serisini hesaplar (başlangıç = portföydeki EN ERKEN alış tarihi,
    bitiş = bugün). Grafik çizimi için {seri_adı: pd.Series} döner.

    Portföy serisi için TSO'nun ZATEN sahip olduğu birleşik `get_hist()`
    kullanılıyor. Altın için de (eski sentetik GC=F×USDTRY yerine)
    `get_hist(..., "MADEN", ...)` kullanılıyor - MADEN için "hiçbir
    sentetik USD->TL çevrimi denenmez" kuralıyla tutarlı.

    v2.0.7.132 - PERFORMANS: ticker-seri çekme kısmı artık paylaşılan,
    önbellekli `_kiyaslama_ticker_serileri_cek()`'ten geliyor (bkz. o
    fonksiyonun notu) - hem bu fonksiyon hem `_render_pozisyon_karsilastirma`
    tekrar tekrar aynı veriyi çekmiyor. Ayrıca BU fonksiyonun kendisi de
    5 dakika önbellekli - Portföyüm sayfası her rerun olduğunda (herhangi
    bir widget etkileşiminde) baştan hesaplanmıyor."""
    import datetime as _dt_ks
    from db import enag_oranlari_getir

    # v2.0.7.462: hesap duzeyinde zaman agirlikli getiri (bkz. hesap_getirisi.py). Baslangic = hesabin ilk alisi
    # (kapanan islemler dahil); kapanan varliklarin fiyat gecmisi de cekilir.
    import hesap_getirisi as _hg
    _lotlar = _hg.lotlar(portfolio, list(satislar or ()))
    _hesap_ilk_alis = _hg.baslangic_tarihi(_lotlar)
    # v2.0.7.470: karsilastirma baslangici = max(ilk alis, kaynakli kiyas verisinin en erken gunu)
    _hesap_bas = _hg.kiyas_baslangici(_hesap_ilk_alis, KIYAS_EN_ERKEN_TARIH)
    _ek_varliklar = tuple(sorted({(str(_x.get("Ticker")), _x.get("Kategori") or "BIST") for _x in (satislar or ())
                                  if _x.get("Ticker")}))
    _cek = _kiyaslama_ticker_serileri_cek(
        portfolio, _ek_varliklar, _hesap_bas.date() if _hesap_bas is not None else None, ham=True)
    if _cek[0] is None:
        return None
    _ticker_seri, _gun_araligi, _baslangic, _ticker_ham = _cek

    def _seri_hazirla(_close_serisi):   # v2.0.7.457: ortak, tamponlu baz (bkz. _kiyas_seri_hizala)
        return _kiyas_seri_hizala(_close_serisi, _gun_araligi)

    _gun_farki = (_dt_ks.date.today() - _baslangic).days
    _period = _kiyas_periyodu(_gun_farki)   # v2.0.7.457: baz tamponu dahil

    _portfoy_deger = pd.Series(0.0, index=_gun_araligi)
    _portfoy_maliyet = pd.Series(0.0, index=_gun_araligi)
    for _p in portfolio:
        _tkr = _p.get("ticker")
        _t = _p.get("purchase_date", "")
        if not _t or _tkr not in _ticker_seri:
            continue
        try:
            _alis_tarihi = pd.Timestamp(_dt_ks.date.fromisoformat(_t))
        except Exception:
            continue
        _adet = float(_p.get("quantity", 0) or 0)
        _maliyet_birim = float(_p.get("avg_cost", 0) or 0)
        if _adet <= 0 or _maliyet_birim <= 0:
            continue
        _s = _ticker_seri[_tkr]
        _aktif = _gun_araligi >= _alis_tarihi
        _portfoy_deger.loc[_aktif] += _adet * _s.loc[_aktif]
        _portfoy_maliyet.loc[_aktif] += _adet * _maliyet_birim

    # v2.0.7.462: eski deger/maliyet orani (yalniz acik pozisyonlar) yerine hesap duzeyinde zaman agirlikli getiri.
    # Yukaridaki _portfoy_deger/_portfoy_maliyet artik cizgide kullanilmiyor (eski yontem; karsilastirma icin duruyor).
    # v2.0.7.463 (Bahri'nin ekran goruntusu: cizgi 1 Nisan'da ilk gunden ~+%22): geriye doldurulmus seri, fiyat
    # verisi alistan SONRA baslayan varligin aylar sonraki fiyatini alis gunune yaziyordu (sahte kazanc). Hesap
    # getirisi geriye doldurulmamis seriyle hesaplanir; veri baslamadan onceki gunler alis fiyatinda sabit.
    _portfoy_getiri, _hg_bilgi = _hg.zaman_agirlikli_getiri(_lotlar, list(sermaye or ()), _ticker_ham, _gun_araligi)
    _gec_baslayan = []
    for _l in _lotlar:
        _hs = _ticker_ham.get(_l["ticker"])
        if _hs is None:
            continue
        _ilk = _hs.first_valid_index()
        _son_gun = _l["satis"] if _l["satis"] is not None else _gun_araligi[-1]
        _ref_alis = max(_l["alis"], pd.Timestamp(_baslangic))    # v2.0.7.470: baslangictan onceki lotlar icin baslangic
        if _ilk is not None and _ilk > _ref_alis and _ref_alis < _son_gun:
            _gec_baslayan.append((_l["ticker"], _ilk))
    _gec_baslayan = sorted({(t, i) for t, i in _gec_baslayan})
    # v2.0.7.464 (Bahri: "Hesabimin ilk alisi Nisan ayinda miydi?"): baslangici belirleyen kayit gosterilir
    _ilk_lotlar = sorted([_l for _l in _lotlar if _hesap_bas is not None and _l["alis"] == _hesap_bas],
                         key=lambda _l: _l["ticker"])
    _acilis_pozisyon = _hg.baslangicta_elde(_lotlar, _hesap_bas)      # v2.0.7.470
    _ilk_kayit = [(_l["ticker"], "satış kaydı (satış " + _l["satis"].strftime("%d.%m.%Y") + ")"
                   if _l["satis"] is not None else "açık pozisyon") for _l in _ilk_lotlar]
    _sonuc = {"Portföyünüz": _portfoy_getiri,
              "__bilgi": {"baslangic": _baslangic, "ortuk": _hg_bilgi["ortuk_para_yatirma"],
                          "ilk_kayit": _ilk_kayit, "ilk_alis": _hesap_ilk_alis,
                          "acilis_pozisyon": _acilis_pozisyon,
                          "ortuk_eslesmeyen": _hg_bilgi.get("ortuk_eslesmeyen", 0.0),
                          "fiyatsiz": _hg_bilgi["fiyatsiz"], "gec_baslayan": _gec_baslayan}}
    # v2.0.7.466 (Bahri, 5 Aralik 2026: "hicbir varlik sifirdan baslamamali, her birinin degeri nisanda ne kadarsa
    # grafikteki baslangici o degerden baslamali" - secim: "Kendi fiyatlari"): her aracin KENDI birimindeki seviyesi
    # ayrica saklanir (yuzde serileri degismez). {ad: {"seri": pd.Series, "birim": str, "ondalik": int, "not": str}}
    _seviye = {"Portföyünüz": {"seri": _hg_bilgi["deger"], "birim": "TL", "ondalik": 0,
                                "not": "hesap değeri: nakit + varlıkların o günkü piyasa değeri; para yatırma/çekme "
                                       "değeri değiştirir"}}
    _sonuc["__seviye"] = _seviye
    _ham_kapanis = {}            # v2.0.7.468: {ad: ham kapanis serisi} (aylik degisim, baslangic ayindan onceki ay sonu dahil)

    # 2) BIST 100 endeksi (yfinance, TSO evreninde olmayan tek dış varlık)
    # v2.0.7.169 (Bahri'nin bulgusu, 20 Ağustos 2026 — "BIST100'ün
    # buradan çıktığını görüyorum, bir süre bekleyince geri geliyor"):
    # KÖK NEDEN: yfinance geçici bir ağ/rate-limit hatası verdiğinde
    # eski kod `except Exception: pass` ile BIST 100'ü SESSİZCE
    # düşürüyordu. Bu fonksiyon 5 dakika önbellekli olduğu için, tam o
    # anda oluşan bir hata "BIST 100 yok" durumunu TAM 5 DAKİKA
    # boyunca dondurup önbelleğe kaydediyordu - "bir süre bekleyince
    # geri gelmesi" bu yüzdendi (önbellek süresi dolup yeni bir deneme
    # başarılı olana kadar). Çözüm: 2 KEZ daha dene (kısa bekleme ile)
    # önce pes et - yfinance'ın bilinen geçici flakiness'ini tolere
    # etmek için (live_data.py'deki borsapy retry desenleriyle tutarlı).
    # v2.0.7.175 (Bahri'nin bulgusu, 21 Ağustos 2026 — "BIST100'ün
    # grafikte olmaması yine devam eden bir sorun"): v2.0.7.169'daki
    # RETRY MANTIĞINDA BİR HATA VARDI - `break` satırı, exception
    # FIRLAMADIĞI her durumda ÇALIŞIYORDU, `_bs` GERÇEKTEN BOŞ/YETERSİZ
    # gelse bile. yfinance'ın EN YAYGIN başarısızlık şekli tam olarak bu:
    # hata FIRLATMADAN boş bir DataFrame döndürmek (rate-limit'te sık
    # görülür). Yani eski kod, İLK denemede "boş ama hatasız" bir sonuç
    # aldığında HİÇ YENİDEN DENEMİYORDU - retry'nin kendisi işlevsizdi.
    # ÇÖZÜM: `break` artık SADECE gerçekten `_sonuc["BIST 100"]`
    # ATANDIĞINDA çalışıyor - boş/yetersiz veri de artık normal başarısız
    # bir deneme sayılıp yeniden deneniyor.
    for _bist100_deneme in range(3):
        try:
            import yfinance as yf
            # v2.0.7.457: baslangic tatil/hafta sonuysa ilk veri SONRAKI gun oluyor ve baz oraya kayiyordu
            # (29 Ekim -> 30 Ekim: grafik +%1,20, gercek -%2,48). Tampon gunlerle indirilir; baz = baslangica
            # kadarki son kapanis.
            _bb = yf.download("XU100.IS", start=(_baslangic - _dt_ks.timedelta(days=KIYAS_BAZ_TAMPON_GUN)).isoformat(),
                              progress=False)
            _bs = _benchmark_close_series(_bb)
            if _bs is not None and len(_bs) > 1:
                _ham_kapanis["BIST 100"] = _bs          # v2.0.7.468: aylik degisim icin baz oncesi kapanislar dahil
                _bs = _seri_hazirla(_bs)
                if float(_bs.iloc[0]) > 0:
                    _sonuc["BIST 100"] = (_bs / float(_bs.iloc[0]) - 1) * 100
                    _seviye["BIST 100"] = {"seri": _bs, "birim": "puan", "ondalik": 0, "not": ""}   # v2.0.7.466
                    break  # GERÇEKTEN basarili - veri atandi, artik dur
            # Buraya dustuyse: exception YOK ama veri bos/yetersizdi -
            # bu da basarisizlik sayilir, asagidaki ayni bekleme/retry
            # bloguna duser (exception blogundakiyle AYNI davranis).
            if _bist100_deneme < 2:
                import time as _time_b100
                _time_b100.sleep(1.5)
        except Exception:
            if _bist100_deneme < 2:
                import time as _time_b100
                _time_b100.sleep(1.5)
                continue
            # 3 denemenin hepsi basarisiz - BIST 100 bu turda YOK,
            # ama en azindan sebepsiz yere ilk hatada pes edilmedi.

    # 3) Altın ve Dolar/TL - TSO'nun kendi kategori verisiyle (sentetik yok)
    for _ad, _tkr, _kat in (("Altın", "ALTIN_TRY", "MADEN"), ("Dolar/TL", "USDTRY", "DOVIZ")):
        try:
            _h = get_hist(_tkr, "", _kat, _period)
        except Exception:
            _h = None
        if _h is not None and not _h.empty and "Close" in _h.columns:
            _ham_kapanis[_ad] = _h["Close"]          # v2.0.7.468
            _s = _seri_hazirla(_h["Close"])
            if float(_s.iloc[0]) > 0:
                _sonuc[_ad] = (_s / float(_s.iloc[0]) - 1) * 100
                _seviye[_ad] = {"seri": _s, "birim": "TL/gram" if _ad == "Altın" else "TL", "ondalik": 2,
                                "not": ""}   # v2.0.7.466

    # 4) Mevduat / Devlet Tahvili / Repo.
    # v2.0.7.407 (Bahri'nin talebi - "duzenli guncellensin"): oranlar artik faiz_arsiv tablosundan GUNLUK
    # olarak okunur (faiz_arsiv.py her ~15 dk tetiklemede 6 saatte bir yazar); birikim o gunun oraniyla
    # hesaplanir, gecmis cizgi oran degisince geriye donuk degismez. "Devlet Tahvili" artik gercek TR 2 yillik
    # gosterge tahvil faizi (doviz.com); eski kaynak TLREF aslinda Repo ile ayni gecelik orandi.
    # Arsivde bir seri yoksa (ilk kurulum/DB sorunu) ESKI davranis: guncel canli oran tum doneme sabit.
    from faiz_arsiv import birikim_serisi as _birikim
    try:
        from db import faiz_arsiv_oku as _faiz_arsiv_oku
        _arsiv = _faiz_arsiv_oku(_baslangic)
    except Exception:
        _arsiv = {}
    _gun_sayilari = np.array([(d.date() - _baslangic).days for d in _gun_araligi], dtype=float)
    _canli_kaynak = {
        "mevduat": lambda: _evds_referans_oranlari_cek()["mevduat"],
        "tahvil2y": lambda: _evds_referans_oranlari_cek()["tahvil2y"],
        "repo": lambda: _evds_referans_oranlari_cek()["repo"],
    }
    for _ad, _key in (("Vadeli Mevduat", "mevduat"), ("Devlet Tahvili", "tahvil2y"), ("Repo", "repo")):
        _kayit = _arsiv.get(_key)
        if _kayit:
            _seviye[_ad] = _faiz_seviye_serisi(_kayit, _gun_araligi)   # v2.0.7.466: yillik oran, yalniz kayitli gunler
            _bir, _ilk, _sabit_gun = _birikim(_kayit, _gun_araligi)
            _bir.attrs["kaynak_notu"] = (
                f"{_ad}: arşivde {len(_kayit)} günlük kayıt, ilk kayıt {_ilk.strftime('%d.%m.%Y')}"
                + (f"; bundan önceki {_sabit_gun} gün için ilk kayıtlı oran sabit varsayıldı (ölçülmüş geçmiş değil)"
                   if _sabit_gun > 0 else "")
                # v2.0.7.467: son kaydi eski seri acikca yazilir (tahvil 10.11-06.12 sessizce kaydedilmemisti)
                + (lambda _sk: (f"; SON KAYIT {_sk.strftime('%d.%m.%Y')}, sonrası için son oran sabit varsayıldı"
                                if (pd.Timestamp(_gun_araligi[-1]) - _sk).days > 3 else ""))(
                    pd.Timestamp(max(d for d, _ in _kayit))))
            _sonuc[_ad] = _bir
            continue
        try:
            _oran, _hata = _canli_kaynak[_key]()
        except Exception as _e_canli:
            _oran, _hata = None, str(_e_canli)
        if _oran and _oran > 0:
            _bir = pd.Series(_oran / 365 * _gun_sayilari, index=_gun_araligi)
            _bir.attrs["kaynak_notu"] = (f"{_ad}: arşiv henüz boş; güncel oran (%{_oran:.2f}) tüm döneme sabit "
                                          "uygulandı (tahmin)")
            _sonuc[_ad] = _bir

    # v2.0.7.318 (16 Eylül 2026, Bahri'nin AÇIK talimatı - "Asla ve
    # katta sahte TÜİK verilerinin bu uygulamada yer almasını
    # istemiyorum nokta"): v2.0.7.313'te eklenen TÜİK TÜFE (EVDS
    # TP.FG.J0) TAMAMEN KALDIRILDI - o seri kodu araştırma sırasında
    # KESİN doğrulanamamıştı (bkz. eski `_tufe_endeks_serisi_cek`
    # docstring'i), Bahri bu belirsizliği "sahte veri" riski olarak
    # değerlendirdi ve özelliğin TAMAMEN çıkarılmasını istedi - "düzeltmek"
    # değil, KALDIRMAK istendi. `_tufe_endeks_serisi_cek` fonksiyonunun
    # kendisi de silindi (bkz. aşağıda `_evds_referans_oranlari_cek`'in
    # hemen üstü).

    # 5) ENAG - TAM OTOMATİK (enag_izleme.py: çoklu haber kaynağı onayı, v2.0.7.439'dan itibaren Halk TV YOK)
    # - elle giriş YOK.
    _enag_oranlari = enag_oranlari_getir()
    if _enag_oranlari:
        _enag_seri, _enag_eksik_aylar = _enflasyon_gunluk_seri(
            _enag_oranlari, _gun_araligi, _baslangic)
        _sonuc["ENAG Enflasyon"] = _enag_seri
        # v2.0.7.460: eksik ay yoksa onceki uyari temizlenir (eskiden bir kez yazilinca kaliyordu)
        st.session_state["_enag_eksik_aylar_uyarisi"] = _enag_eksik_aylar or None
    else:
        st.session_state["_enag_eksik_aylar_uyarisi"] = None

    # v2.0.7.468: her aracin AYLIK degisim orani (Bahri: "her birinin aylik artis azalis (degisim) oranlarini
    # istiyorum, ENAG icin Nisan ayi enflasyonu degeri baslangic degeri olmali")
    try:
        _sonuc["__aylik"] = _aylik_degisim_tablosu(_sonuc, _ham_kapanis, _seviye, _enag_oranlari or {},
                                                   _baslangic, _gun_araligi[-1])
    except Exception as _e_ay:
        import sys as _sys_ay
        print(f"[kiyas] aylik degisim hesaplanamadi: {_e_ay}", file=_sys_ay.stderr)
    return _sonuc


def _faiz_seviye_serisi(kayitlar, gun_araligi):
    """v2.0.7.466: faiz arsivi [(date, yillik %)] -> gunluk YILLIK ORAN serisi (kendi birimi). Ilk kayittan ONCEKI
    gunler NaN (olculmemis oran cizilmez; getiri hesabindaki 'ilk oran sabit' varsayimi burada kullanilmaz)."""
    _s = pd.Series({pd.Timestamp(d): float(o) for d, o in kayitlar}).sort_index()
    _s = _s[~_s.index.duplicated(keep="last")]
    _idx = pd.DatetimeIndex(gun_araligi)
    _g = _s.reindex(_s.index.union(_idx)).ffill().reindex(_idx)
    _ilk = _s.index[0]
    return {"seri": _g, "birim": "yıllık %", "ondalik": 2,
            "not": ("" if _ilk <= _idx[0] else "ilk kayıt " + _ilk.strftime("%d.%m.%Y") + ", öncesi ölçülmedi")}


def _evds_seri_cek(seri_kodu, gun_geriye=120):
    """v2.0.7.129 (Bahri'nin talebi, 10 Ağustos 2026): "elle veri girişi
    asla kabul edilemez" - v2.0.7.126'daki mevduat-özel fonksiyon
    genelleştirildi, artık TCMB EVDS'deki HERHANGİ bir seriyi çekebiliyor.
    Araştırma sonucu bulunan 3 seri:
      - Mevduat: TP.MT210AGS.TRY.MT01 ("1 Aya Kadar Vadeli TL Mevduat,
        Stok, %", aylık)
      - Repo:    TP.AOFOBAP ("Borsa İstanbul Gecelik Repo Ağırlıklı
        Ortalama Faiz Oranı", günlük)
      - Tahvil:  TP.BISTTLREF.ORAN ("BIST TLREF - TL Gecelik Referans
        Faiz Oranı", günlük) - EVDS'de tek bir "gösterge tahvil getirisi"
        serisi yok (DİBS verisi 2500+ tekil ISIN bazlı, tek bir gösterge
        değil), TLREF piyasada yaygın kullanılan gerçek bir referans oranı
        olduğu için en yakın anlamlı otomatik alternatif.

    GÜVENLİK: API anahtarı ASLA kod içine yazılmaz (bu repo public) - önce
    EVDS_API_KEY ortam değişkeninden, sonra Streamlit secrets'tan okunur.

    (değer, hata_detayı) tuple'ı döner - değer None ise hata_detayı NEDEN
    başarısız olduğunu açıkça söyler."""
    try:
        _key = os.environ.get("EVDS_API_KEY", "")
        if not _key:
            try:
                _key = st.secrets.get("EVDS_API_KEY", "")
            except Exception:
                _key = ""
        if not _key:
            return None, "EVDS_API_KEY tanımlı değil (ne ortam değişkeninde ne Streamlit secrets'ta bulundu)"
        try:
            from evds import evdsAPI
        except Exception as e:
            return None, f"'evds' paketi import edilemedi: {type(e).__name__}: {e}"
        import datetime as _dt_evds
        e = evdsAPI(_key)
        bugun = _dt_evds.date.today()
        onceki = bugun - _dt_evds.timedelta(days=gun_geriye)
        df = e.get_data([seri_kodu],
                         startdate=onceki.strftime("%d-%m-%Y"),
                         enddate=bugun.strftime("%d-%m-%Y"))
        if df is None or df.empty:
            return None, f"EVDS'ten boş sonuç döndü ({seri_kodu})"
        _kolon = seri_kodu.replace(".", "_")
        if _kolon not in df.columns:
            _kolon = df.columns[-1]
        _son = df[_kolon].dropna()
        if _son.empty:
            return None, f"EVDS serisinde geçerli veri yok ({seri_kodu})"
        return round(float(_son.iloc[-1]), 2), None
    except Exception as _dis_hata:
        return None, f"{type(_dis_hata).__name__}: {_dis_hata}"


def _en_yuksek_vadeli_mevduat_cek():
    """v2.0.7.407: asil uygulama faiz_arsiv.mevduat_cek'e tasindi (hesapkurdu.com, 32 gun vadeli tekliflerin
    EN YUKSEGI; v2.0.7.131 karari). (deger, hata) doner."""
    from faiz_arsiv import mevduat_cek
    return mevduat_cek()


def _enflasyon_gunluk_seri(aylik_oranlar: dict, gun_araligi, baslangic):
    """Aylik ENAG oranlarindan ({"YYYY-MM": oran_yuzde}) GUNLUK kumulatif enflasyon serisi (%).

    v2.0.7.456 (Bahri, 3 Aralik 2026: "ENAG'i neden her ay artan cizgilerle goremiyorum? Kasim neden +%4,47?"):
    eski BASAMAK yontemi (v2.0.7.313) bir ayin oranini ay bitince TEK SEFERDE ekliyordu ve BASLANGIC AYINI TAM
    sayiyordu: 29 Ekim'de baslayan portfoyde Ekim'in tamami (%2,68) + Kasim (%1,74) = %4,47 cikiyordu; dogrusu
    Ekim'in yalniz 3 gunu. YENI YONTEM - gunluk bilesik dagitim: ayin her takvim gunu (1 + oran)^(1/ayin gun sayisi)
    carpani ekler; ay sonunda o ayin TAM orani elde edilir (ay sonu degerleri ENAG ile birebir ayni, ara gunler
    esit bilesik dagitimdir - ENAG gunluk veri yayinlamaz). Baslangic ayinda yalniz kapsanan gunler sayilir.
    Orani henuz aciklanmamis ay (bugunku ay ya da eksik ay) %0 katki verir (cizgi duz kalir); tamamlanmis ama
    kayitsiz aylar ikinci donus degerinde (UI uyarisi).
    v2.0.7.460: kayitli ILK aydan once ENAG verisi yok - seri ilk kayitli ayin 1'inde %0'dan baslar, oncesi NaN.
    Gun d'deki deger = baslangic gunu dahil, d gunu HARIC gunlerin carpani (baslangic gunu %0)."""
    import calendar as _cal_es
    import datetime as _dt_es
    _bugun = _dt_es.date.today()
    _ilk_ay = min(aylik_oranlar) if aylik_oranlar else None
    if _ilk_ay:
        _ilk_gun = _dt_es.date(int(_ilk_ay[:4]), int(_ilk_ay[5:7]), 1)
        if baslangic < _ilk_gun:
            baslangic = _ilk_gun

    # Tamamlanmis (bugunku ay HARIC) ve kayitsiz aylar - uyari icin
    _eksik_aylar = []
    _y, _a = baslangic.year, baslangic.month
    while (_y, _a) < (_bugun.year, _bugun.month):
        _k = f"{_y:04d}-{_a:02d}"
        if _k not in aylik_oranlar:
            _eksik_aylar.append(_k)
        _y, _a = (_y + 1, 1) if _a == 12 else (_y, _a + 1)

    _gunler = pd.DatetimeIndex(gun_araligi)
    if len(_gunler) == 0:
        return pd.Series(dtype=float, index=gun_araligi), _eksik_aylar
    _bas_ts = pd.Timestamp(baslangic)
    _son_ts = max(_gunler.max().normalize(), _bas_ts)
    _takvim = pd.date_range(_bas_ts, _son_ts + pd.Timedelta(days=1), freq="D")

    def _gunluk_carpan(_t):
        _k = f"{_t.year:04d}-{_t.month:02d}"
        _oran = aylik_oranlar.get(_k)
        if _oran is None:
            return 1.0
        return (1.0 + float(_oran) / 100.0) ** (1.0 / _cal_es.monthrange(_t.year, _t.month)[1])

    _carpanlar = pd.Series([_gunluk_carpan(_t) for _t in _takvim], index=_takvim)
    # deger(d) = prod(carpan[t] for baslangic <= t < d)
    _kumulatif = _carpanlar.cumprod().shift(1).fillna(1.0)
    _degerler = []
    for _gun in _gunler:
        _g = _gun.normalize()
        if _g < _bas_ts:
            _degerler.append(float("nan"))
        else:
            _degerler.append((float(_kumulatif.get(_g, _kumulatif.iloc[-1])) - 1.0) * 100.0)
    return pd.Series(_degerler, index=gun_araligi), _eksik_aylar


@st.cache_data(ttl=21600, show_spinner=False)
def _evds_referans_oranlari_cek():
    """Arsiv BOSKEN kullanilan canli yedek (6 saat cache): mevduat (hesapkurdu.com en yuksek), tahvil2y
    (doviz.com TR 2 yillik), repo (TCMB EVDS TP.AOFOBAP). {"mevduat": (deger,hata), ...}.
    v2.0.7.407: tahvil artik TLREF degil gercek 2 yillik gosterge tahvil faizi."""
    from faiz_arsiv import mevduat_cek, tahvil2y_cek
    return {
        "mevduat": mevduat_cek(),
        "tahvil2y": tahvil2y_cek(),
        "repo": _evds_seri_cek("TP.AOFOBAP", gun_geriye=10),
    }


def _render_karsilastirma(_cur_user, portfolio):
    """v2.0.7.129 (Bahri'nin talebi, 10 Ağustos 2026 — ikinci köklü
    revizyon): (1) Mevduat/Tahvil/Repo artık ÜÇÜ DE TCMB EVDS'ten tam
    otomatik çekiliyor (araştırma: TP.MT210AGS.TRY.MT01, TP.AOFOBAP,
    TP.BISTTLREF.ORAN) - "elle veri girişi asla kabul edilemez" talebi
    üzerine manuel giriş bölümü TAMAMEN kaldırıldı. (2) Grafik çizgi
    renkleri daha belirgin/canlı (soft tonlar değil) ve kalınlaştırıldı.
    (3) Portföyünüzdeki ilk alışın tarihinden bugüne, günlük kümülatif
    getiri - her araç ayrı renkli çizgi (Plotly)."""
    st.subheader("Getiri Kıyaslaması")
    # v2.0.7.462: "Portfoyunuz" hesap duzeyinde zaman agirlikli getiri; kapanan islemler dahil
    try:
        from portfolio_ledger import get_sales_history as _gsh, get_capital_tx_history as _gch
        _satislar = _gsh(_cur_user["id"]).to_dict("records")
        _sermaye = _gch(_cur_user["id"]).to_dict("records")
    except Exception:
        _satislar, _sermaye = [], []

    if not portfolio and not _satislar:
        st.info("Karşılaştırma için açık pozisyon ya da işlem geçmişi yok.")
        return

    with st.spinner("Geçmiş piyasa verileri hesaplanıyor (BIST100/Altın/Dolar/Mevduat/Tahvil/Repo/portföy varlıkları)..."):
        _seriler_ham = _kiyaslama_gunluk_serileri(portfolio, _satislar, _sermaye)

    if not _seriler_ham:
        st.info("Karşılaştırma için geçerli alış tarihi olan pozisyon bulunamadı.")
        return
    _hg_bilgi = _seriler_ham.get("__bilgi", {})
    _seriler = {k: v for k, v in _seriler_ham.items() if not k.startswith("__")}   # onbellekteki nesne degistirilmez
    _seviye = _seriler_ham.get("__seviye", {})   # v2.0.7.466
    _hb = _hg_bilgi.get("baslangic")
    st.caption(
        f"Karşılaştırma başlangıcından ({_hb.strftime('%d.%m.%Y') if _hb else '-'}) bugüne günlük kümülatif getiri - "
        "TSO'da olan/olmayan diğer araçlarla karşılaştırmalı. **Portföyünüz** çizgisi hesabın **zaman ağırlıklı "
        "getirisidir**: kapanan işlemler dahildir, para yatırma/çekme ve yeni alım çizgiyi sıçratmaz (yalnız "
        "fiyat hareketleri getiri sayılır)."
    )
    _ilk_alis = _hg_bilgi.get("ilk_alis")
    if _ilk_alis is not None and _hb is not None and pd.Timestamp(_ilk_alis).date() < pd.Timestamp(_hb).date():
        # v2.0.7.470: ilk alis, kaynakli kiyas verisinin basladigi gunden eski
        _acilis = _hg_bilgi.get("acilis_pozisyon") or []
        st.caption(
            f"Hesabınızın ilk alışı {pd.Timestamp(_ilk_alis).strftime('%d.%m.%Y')}; ancak ENAG, devlet tahvili ve repo "
            f"verisi kaynaklı olarak {pd.Timestamp(_hb).strftime('%d.%m.%Y')} tarihinden itibaren var. Karşılaştırma bu "
            "tarihte başlar; o gün elinizde olan pozisyonlar o günün piyasa değeriyle başlangıç alındı"
            + (": " + ", ".join(f"{t} ({fmt_tr(a)})" for t, a in _acilis) if _acilis else "")
            + ". Bu pozisyonların gerçek alış tarihi/fiyatı kâr/zarar hesabında kullanılır, grafikte kullanılmaz.")
    elif _hg_bilgi.get("ilk_kayit"):
        st.caption("Hesabın başlangıcı " + (_hb.strftime('%d.%m.%Y') if _hb else "-") + ": "
                   + "; ".join(f"{t} alışı ({k})" for t, k in _hg_bilgi["ilk_kayit"])
                   + ". Tarih yanlışsa Tüm İşlem Geçmişi'nden ilgili kaydın alış tarihini düzeltebilirsiniz.")
    if _hg_bilgi.get("ortuk", 0) > 0.5:
        # v2.0.7.463: toplam ile sonradan kaydedilen para yatirmalarla eslesmeyen kisim ayri yazilir
        _esl = _hg_bilgi.get("ortuk_eslesmeyen", 0.0)
        st.caption(
            f"Alım günü kayıtlı nakit yetmediği için zaman içinde toplam {fmt_tr(_hg_bilgi['ortuk'])} ₺ o gün "
            "dışarıdan hesaba girmiş sayıldı (para yatırma kayıtlarınız alımlardan sonraki tarihlerde olabilir); "
            f"bunun {fmt_tr(_hg_bilgi['ortuk'] - _esl)} ₺'si sonradan kaydedilen para yatırmalarla eşleşti"
            + (f", {fmt_tr(_esl)} ₺'si hiçbir kayıtla eşleşmiyor (Sermaye ve Nakit Durumu bölümünden kaydedebilirsiniz)"
               if _esl > 0.5 else "")
            + ". Bu, getiri hesabını etkilemez.")
    if _hg_bilgi.get("gec_baslayan"):
        st.caption("Fiyat geçmişi alıştan sonra başlayan varlıklar (öncesindeki günler alış fiyatında sabit "
                   "sayıldı): " + ", ".join(f"{t} ({i.strftime('%d.%m.%Y')})" for t, i in _hg_bilgi["gec_baslayan"]) + ".")
    if _hg_bilgi.get("fiyatsiz"):
        st.caption("Fiyat geçmişi bulunamadığı için alış fiyatında sabit sayılan varlıklar: "
                   + ", ".join(_hg_bilgi["fiyatsiz"]) + ".")

    if "BIST 100" not in _seriler:
        st.caption(
            "BIST 100 karşılaştırması şu an yüklenemedi (Yahoo Finance "
            "tarafında geçici bir sorun olabilir) - sayfayı birkaç dakika "
            "sonra yenilemeyi deneyin."
        )

    import plotly.graph_objects as go
    # v2.0.7.167 (Bahri'nin talebi, 20 Ağustos 2026 — "grafik çok
    # anlaşılmaz bir hal aldı barları kaldır"): v2.0.7.166'da eklenen
    # günlük değişim barları GERİ ALINDI - 7 varlığın barları üst üste
    # binince (yarı saydam da olsa) çizgi grafiği okunaksız hale
    # getirdi. Sadece kümülatif çizgilere geri dönüldü (v2.0.7.143'teki
    # hal). Günlük hareketi görmek isterse ayrı, daha sade bir çözüm
    # (ör. tek seçili varlık için ayrı bir bar grafiği) ileride
    # düşünülebilir - burada TÜMÜNÜ AYNI ANDA basmak yanlış çıktı.
    _renkler = {
        "Portföyünüz": "#1d4ed8", "BIST 100": "#111827",
        # v2.0.7.318 (16 Eylül 2026, Bahri'nin talebi): "Altın" rengi
        # daha ALTIN rengine benzesin diye #b45309 (kahverengimsi amber)
        # yerine klasik altın tonu #d4af37 kullanıldı.
        "Altın": "#d4af37",
        "Dolar/TL": "#15803d", "Vadeli Mevduat": "#a21caf",
        "Devlet Tahvili": "#4338ca", "Repo": "#b91c1c",
        "ENAG Enflasyon": "#dc2626",
    }
    # v2.0.7.169 (Bahri'nin bulgusu, 20 Ağustos 2026 — "çizgi ve etiket
    # renkleri ile çizgi kalınlıkları ayırt edici değil, anlaşılır hale
    # getir"): RENK TEK BAŞINA yeterli değildi - her çizgi kendine özgü
    # bir DESEN de alıyor (düz/kesikli/noktalı/nokta-çizgi). Bu özellikle
    # Devlet Tahvili/Repo gibi DEĞERLERİ neredeyse aynı çıkıp üst üste
    # binen çizgilerin birbirini TAMAMEN gizlemesini önlüyor.
    _desenler = {
        "Portföyünüz": "solid", "BIST 100": "dash", "Altın": "solid",
        "Dolar/TL": "dot", "Vadeli Mevduat": "dashdot",
        "Devlet Tahvili": "longdash", "Repo": "longdashdot",
        # v2.0.7.318 (Bahri'nin talebi): ENAG artık KALIN, DÜZ kırmızı
        # çizgi (noktalı değil) - genişlik asagida ozel olarak ayarlandı.
        "ENAG Enflasyon": "solid",
    }
    # v2.0.7.467 (Bahri, 6 Aralik: "Grafikleri birbirinden ayirmissin ben bunu istemedim ... Tum varlik hareketlerini
    # tek bir grafikte gormek isterim"): v466'nin ayri kucuk grafikleri kaldirildi, tek grafik geri geldi. Her cizginin
    # uzerine gelince o gunku KENDI degeri de gorunur (BIST 100 puan, altin TL/gram, faiz yillik %, hesap degeri TL).
    fig = go.Figure()
    for _ad, _seri in _seriler.items():
        _txt = _kiyas_hover_metni(_seri, _seviye.get(_ad))
        fig.add_trace(go.Scatter(
            x=_seri.index, y=_seri.values, mode="lines", name=_ad,
            line=dict(width=4 if _ad in ("Portföyünüz", "ENAG Enflasyon") else 2.75,
                      color=_renkler.get(_ad, "#374151"),
                      dash=_desenler.get(_ad, "solid")),
            text=_txt,
            hovertemplate="<b>" + _ad + "</b>: %{y:.2f}%<br>%{x|%d.%m.%Y}%{text}<extra></extra>",
        ))
        # v2.0.7.169: çizginin sağ ucuna doğrudan etiket - hover'a gerek
        # kalmadan hangi çizginin hangi varlık olduğu görülüyor.
        fig.add_annotation(
            x=_seri.index[-1], y=float(_seri.iloc[-1]),
            text=f" {_ad}", showarrow=False, xanchor="left",
            font=dict(size=11, color=_renkler.get(_ad, "#374151")),
        )
    fig.add_hline(y=0, line_width=1, line_color="rgba(120,120,120,0.4)")
    fig.update_layout(
        template="plotly_white", height=440,
        # v2.0.7.169: sağ uçtaki etiketlerin sığması için sağ kenar
        # boşluğu artırıldı (10 -> 90).
        margin=dict(l=10, r=90, t=10, b=10),
        # v2.0.7.143 (Bahri'nin talebi): imleci bir CIZGININ uzerine
        # goturunce SADECE o serinin adi/degeri gorunsun - "x unified"
        # (butun serileri tek kutuda listeler) yerine "closest" (imlecin
        # en yakin oldugu TEK cizgiyi gosterir).
        hovermode="closest",
        legend=dict(orientation="h", yanchor="bottom", y=1.02, xanchor="left", x=0),
        yaxis=dict(title="Kümülatif Getiri", ticksuffix="%",
                   gridcolor="rgba(120,120,120,0.15)", zeroline=False),
        xaxis=dict(gridcolor="rgba(120,120,120,0.08)"),
        plot_bgcolor="white", paper_bgcolor="white",
        font=dict(size=13), separators=",.",
    )
    # v2.0.7.468 (Bahri, 6 Aralik: "her birinin aylik artis azalis (degisim) oranlarini istiyorum, ENAG icin Nisan ayi
    # enflasyonu degeri baslangic degeri olmali"): ana grafik artik AYLIK DEGISIM; kumulatif grafik yalniz aylik
    # tablo hesaplanamazsa yedek olarak cizilir.
    _aylik = _seriler_ham.get("__aylik")
    if _aylik and _aylik.get("oran"):
        _kiyas_aylik_ciz(_aylik, _renkler, _desenler)
    else:
        st.plotly_chart(fig, use_container_width=True)

    _ozet = " · ".join(
        f"{_ad}: {fmt_tr_isaretli(float(_seri.iloc[-1]), 2, yuzde=True)}"
        for _ad, _seri in _seriler.items()
    )
    st.caption(f"Başlangıçtan bugüne toplam değişim — {_ozet}")
    st.caption(
        "Vadeli Mevduat: hesapkurdu.com'daki bankaların 32 gün vadeli tekliflerinden EN YÜKSEK oran. "
        "Devlet Tahvili: Türkiye 2 yıllık gösterge tahvil faizi (doviz.com). Repo: TCMB EVDS BIST gecelik repo "
        "ağırlıklı ortalama faiz oranı. Oranlar her gün arşive kaydedilir ve getiri, o günün oranıyla basit faiz "
        "(oran × gün/365) olarak birikir - gerçek bir işlemin (stopaj, minimum vade vb.) tam yerine geçmez. "
        "Kısa dönemli getiriler piyasa koşullarına bağlıdır, tek bir dönemden genel bir sonuç çıkarmak "
        "yanıltıcı olabilir."
    )
    _faiz_notlari = [s_.attrs.get("kaynak_notu") for s_ in _seriler.values() if s_.attrs.get("kaynak_notu")]
    if _faiz_notlari:
        st.caption("Oran arşivi — " + " | ".join(_faiz_notlari))

    # v2.0.7.313 (16 Eylül 2026, Bahri'nin talebi - "portföyümün getirisi
    # enflasyonun altında mı üstünde mi olduğunu görmem gerekli"): grafik
    # ve özet satırı bunu zaten İÇERİYOR ama dolaylı (sayıları kendi
    # kendine çıkarmak gerekiyor) - burada AÇIKÇA "üstünde/altında" diye
    # ifade eden ayrı bir bölüm.
    # v2.0.7.318 (16 Eylül 2026, Bahri'nin talebi - emoji/simge KULLANMA
    # kuralı çiğnenmişti, düzeltildi): 🟢/🔴/⚠ TAMAMEN kaldırıldı, düz
    # metin kullanılıyor. TÜİK karşılaştırması da (bkz. yukarıdaki not)
    # TAMAMEN kaldırıldığı için sadece ENAG'a göre kıyaslanıyor.
    if "Portföyünüz" in _seriler and "ENAG Enflasyon" in _seriler:
        st.divider()
        st.markdown("**Enflasyona Karşı Performans**")
        _portfoy_son = float(_seriler["Portföyünüz"].iloc[-1])
        _enf_son = float(_seriler["ENAG Enflasyon"].iloc[-1])
        # v2.0.7.460: ENAG verisi portfoyun ilk alisindan SONRA basliyorsa (ilk kayitli ay Agustos 2026) iki getiri
        # ayni donemi kapsamaz; yanlis "X puan ustunde/altinda" yazilmaz, durum acikca soylenir.
        _enag_ilk = _seriler["ENAG Enflasyon"].first_valid_index()
        _portfoy_ilk = _seriler["Portföyünüz"].index[0]
        if _enag_ilk is not None and _enag_ilk > _portfoy_ilk:
            st.markdown(
                f"ENAG verisi **{_enag_ilk.strftime('%d.%m.%Y')}** tarihinden itibaren kayıtlı; portföyünüzün ilk "
                f"alışı ({_portfoy_ilk.strftime('%d.%m.%Y')}) daha eski olduğu için tüm dönem için kıyas yapılamıyor. "
                f"{_enag_ilk.strftime('%d.%m.%Y')} tarihinden bugüne ENAG Enflasyon: "
                f"{fmt_tr_isaretli(_enf_son, 1, yuzde=True)} "
                f"(Portföy, ilk alıştan bugüne: {fmt_tr_isaretli(_portfoy_son, 1, yuzde=True)})."
            )
        else:
            _fark = _portfoy_son - _enf_son
            _durum = "üstünde" if _fark >= 0 else "altında"
            st.markdown(
                f"Portföyünüz, **ENAG Enflasyon**'a göre "
                f"**{abs(_fark):.1f} puan {_durum}** "
                f"(Portföy: {fmt_tr_isaretli(_portfoy_son, 1, yuzde=True)}, "
                f"ENAG Enflasyon: {fmt_tr_isaretli(_enf_son, 1, yuzde=True)})"
            )
        if st.session_state.get("_enag_eksik_aylar_uyarisi"):
            st.caption(
                "ENAG için eksik ay(lar) var, kümülatif hesap bu ayları "
                "0% olarak sayıyor (gerçekte olduğundan düşük çıkabilir): "
                + ", ".join(st.session_state["_enag_eksik_aylar_uyarisi"])
            )


def _kiyas_aylik_ciz(aylik: dict, renkler: dict, desenler: dict, aciklama: str = None):
    """v2.0.7.468: tek grafik - x: aylar, y: o ayin degisim orani (%), her arac bir cizgi; altinda ay ay tablo."""
    import plotly.graph_objects as go
    aylar = aylik["aylar"]
    son_kismi = aylik.get("son_kismi")
    son_gun = pd.Timestamp(aylik.get("son_gun")) if aylik.get("son_gun") is not None else None
    etiket = []
    for j, ay in enumerate(aylar):
        e = f"{_TR_AY_KISA[ay.month - 1]} {ay.year}"
        if son_kismi and j == len(aylar) - 1 and son_gun is not None:
            e += f" ({son_gun.day} güne kadar)"
        etiket.append(e)
    fig = go.Figure()
    for ad, o in aylik["oran"].items():
        y = [None if v is None else (round(v, 2) if abs(v) >= 0.005 else 0.0) for v in o]   # "-0,00" yazilmaz
        if all(v is None for v in y):
            continue
        metin = [f"{_TR_AY_UZUN[ay.month - 1]} {ay.year}: "
                 + ("-" if v is None else fmt_tr_isaretli(v, 2, yuzde=True)) + "<br>" + t
                 for ay, v, t in zip(aylar, y, aylik["metin"][ad])]
        fig.add_trace(go.Scatter(
            x=etiket, y=y, mode="lines+markers", name=ad, connectgaps=False,
            line=dict(width=4 if ad in ("Portföyünüz", "ENAG Enflasyon") else 2.5, color=renkler.get(ad, "#374151"),
                      dash=desenler.get(ad, "solid")),
            marker=dict(size=8 if ad in ("Portföyünüz", "ENAG Enflasyon") else 6),
            text=metin, hovertemplate="<b>" + ad + "</b><br>%{text}<extra></extra>"))
    fig.add_hline(y=0, line_width=1, line_color="rgba(120,120,120,0.5)")
    fig.update_layout(template="plotly_white", height=460, margin=dict(l=10, r=10, t=10, b=10), hovermode="closest",
                      legend=dict(orientation="h", yanchor="bottom", y=1.02, xanchor="left", x=0),
                      yaxis=dict(title="Aylık değişim", ticksuffix="%", gridcolor="rgba(120,120,120,0.15)",
                                 zeroline=False),
                      xaxis=dict(type="category", gridcolor="rgba(120,120,120,0.08)"),
                      plot_bgcolor="white", paper_bgcolor="white", font=dict(size=13), separators=",.")
    st.plotly_chart(fig, use_container_width=True)
    _vs = aylik.get("varsayim", {})
    tablo = pd.DataFrame({ad: [("" if v is None else fmt_tr_isaretli(v if abs(v) >= 0.005 else 0.0, 2, yuzde=True)
                                + (" (varsayım)" if _vs.get(ad, [False] * len(o))[k] else ""))
                               for k, v in enumerate(o)]
                          for ad, o in aylik["oran"].items()}, index=etiket)
    tablo.index.name = "Ay"
    st.dataframe(tablo, use_container_width=True)
    if aciklama is not None:          # v2.0.7.469: Pozisyon Bazli grafigin kendi aciklamasi
        st.caption(aciklama + (" Son ay ay içidir (bugüne kadar)." if son_kismi else ""))
        return
    st.caption(
        "Her nokta o ayın değişim oranıdır (ay sonu / bir önceki ay sonu). BIST 100, Altın ve Dolar/TL: ay sonu "
        "kapanışlarından (noktanın üzerine gelince iki kapanış ve değerleri görünür). ENAG: açıklanan aylık E-TÜFE. "
        "Portföyünüz: hesabın o aydaki zaman ağırlıklı getirisi (para yatırma/çekme getiri sayılmaz; ilk ay ilk alış "
        "gününden itibaren). Vadeli Mevduat, Devlet Tahvili, Repo: o ayın günlerine düşen faiz getirisi (yıllık oran "
        "× gün/365)." + (" Son ay ay içidir (bugüne kadar)." if son_kismi else "")
        + (" '(varsayım)': faiz arşivinin ilk kaydından önceki aylar; oran ölçülmedi, ilk kayıtlı oran kullanıldı."
           if any(any(x) for x in _vs.values()) else ""))


_TR_AY_KISA = ["Oca", "Şub", "Mar", "Nis", "May", "Haz", "Tem", "Ağu", "Eyl", "Eki", "Kas", "Ara"]
_TR_AY_UZUN = ["Ocak", "Şubat", "Mart", "Nisan", "Mayıs", "Haziran", "Temmuz", "Ağustos", "Eylül", "Ekim", "Kasım",
               "Aralık"]
_AYLIK_SIRA = ("Portföyünüz", "BIST 100", "Altın", "Dolar/TL", "ENAG Enflasyon", "Vadeli Mevduat", "Devlet Tahvili",
               "Repo")


def _aylik_degisim_tablosu(yuzde: dict, ham_kapanis: dict, seviye: dict, enag_aylik: dict, baslangic, son_gun,
                           sira=None) -> dict:
    """v2.0.7.468: her arac icin ay ay degisim orani (%).
    - BIST 100 / Altin / Dolar: ay sonu kapanisi / onceki ay sonu kapanisi - 1 (baslangic ayi icin onceki ayin son
      kapanisi ham veriden; ENAG ile ayni tam ay tanimi).
    - ENAG: kayitli aylik E-TUFE orani (hesap yok).
    - Portfoyunuz: zaman agirlikli getirinin o aydaki kismi; Mevduat/Tahvil/Repo: o ayin gunlerine dusen faiz getirisi
      (kumulatif serilerden; ilk ay baslangic gununden itibaren).
    Son ay (bugun ay sonu degilse) ay ici: bugune kadar.
    Doner {"aylar": [Period], "oran": {ad: [float|None]}, "metin": {ad: [str]}, "son_kismi": bool}."""
    bas = pd.Timestamp(baslangic)
    son = pd.Timestamp(son_gun)
    aylar = list(pd.period_range(bas.to_period("M"), son.to_period("M"), freq="M"))
    oran, metin, varsayim = {}, {}, {}

    def _tr(d):
        return pd.Timestamp(d).strftime("%d.%m.%Y")

    for ad in (sira or _AYLIK_SIRA):      # v2.0.7.469: Pozisyon Bazli grafik kendi sirasini (ticker'lar) verir
        o, m = [], []
        if ad == "ENAG Enflasyon":
            if not enag_aylik:
                continue
            for ay in aylar:
                v = enag_aylik.get(f"{ay.year:04d}-{ay.month:02d}")
                o.append(None if v is None else float(v))
                m.append("ENAG aylık E-TÜFE" if v is not None else "henüz açıklanmadı")
        elif ad in ham_kapanis:
            c = pd.Series(ham_kapanis[ad], dtype=float).dropna()
            i = pd.to_datetime(c.index)
            if getattr(i, "tz", None) is not None:
                i = i.tz_localize(None)
            c.index = i.normalize()
            c = c[~c.index.duplicated(keep="last")].sort_index()
            c = c[(c > 0) & (c.index <= son)]
            if c.empty:
                continue
            per = c.index.to_period("M")
            kap = c.groupby(per).last()
            tar = pd.Series(c.index, index=c.index).groupby(per).last()
            sv = seviye.get(ad, {})
            d, b = sv.get("ondalik", 2), sv.get("birim", "")
            for ay in aylar:
                onceki = c[c.index <= (ay - 1).end_time]      # onceki ay sonuna kadarki SON kapanis (bos ay atlanir)
                if ay in kap.index and not onceki.empty:
                    b0, t0 = float(onceki.iloc[-1]), onceki.index[-1]
                    o.append((float(kap[ay]) / b0 - 1.0) * 100.0)
                    m.append(f"{_tr(t0)}: {fmt_tr(b0, d)} -> {_tr(tar[ay])}: {fmt_tr(float(kap[ay]), d)} {b}")
                else:
                    o.append(None)
                    m.append("veri yok")
        elif ad in yuzde:
            c = pd.Series(yuzde[ad], dtype=float)
            v = (1.0 + c / 100.0).dropna()
            if v.empty:
                continue
            _sv = (seviye.get(ad) or {}).get("seri")
            _ilk_olc = _sv.first_valid_index() if (_sv is not None and ad != "Portföyünüz") else None
            if _ilk_olc is not None:     # faiz arsivinin ilk kaydindan once ay: oran OLCULMEDI (ilk oran varsayildi)
                varsayim[ad] = [ay.start_time.normalize() < pd.Timestamp(_ilk_olc).normalize() for ay in aylar]
            me = v.groupby(v.index.to_period("M")).last()
            for ay in aylar:
                if ay not in me.index:
                    o.append(None)
                    m.append("veri yok")
                    continue
                onc = float(me[ay - 1]) if (ay - 1) in me.index else 1.0
                if ad == "Portföyünüz":       # zaman agirlikli getiri bilesik -> oran
                    o.append((float(me[ay]) / onc - 1.0) * 100.0)
                    m.append("hesabın zaman ağırlıklı aylık getirisi")
                else:                         # faiz birikimi basit toplam (oran x gun/365) -> fark; sabit oran = sabit aylik
                    o.append((float(me[ay]) - onc) * 100.0)
                    _vs = varsayim.get(ad, [False] * len(aylar))[len(o) - 1]
                    m.append("o ayın günlerine düşen faiz getirisi"
                             + (f" - VARSAYIM: oran {pd.Timestamp(_ilk_olc).strftime('%d.%m.%Y')} öncesi ölçülmedi, "
                                "ilk kayıtlı oran kullanıldı" if _vs else ""))
        else:
            continue
        oran[ad], metin[ad] = o, m
    son_kismi = son.normalize() != (son.to_period("M").end_time.normalize())
    return {"aylar": aylar, "oran": oran, "metin": metin, "varsayim": varsayim, "son_kismi": bool(son_kismi),
            "son_gun": son}


def _kiyas_hover_metni(seri_yuzde, seviye):
    """v2.0.7.467: tek grafikte her noktanin hover'ina aracin o gunku KENDI degeri (" - 12.938 puan").
    Olculmemis faiz gunu: " - oran ölçülmedi (ilk kayıtlı oran varsayıldı)". seviye yoksa bos metin."""
    if not seviye:
        return [""] * len(seri_yuzde)
    _v = seviye["seri"].reindex(seri_yuzde.index).ffill()
    _bos = (" - oran ölçülmedi (ilk kayıtlı oran varsayıldı)" if seviye["birim"] == "yıllık %" else "")
    return [(_bos if pd.isna(x) else f" - {fmt_tr(float(x), seviye['ondalik'])} {seviye['birim']}") for x in _v.values]


def _render_pozisyon_karsilastirma(_cur_user, portfolio):
    """v2.0.7.131 (Bahri'nin talebi, 10 Ağustos 2026): "Portföyümdeki
    varlıkların getirilerini kıyaslayan ikinci bir grafik oluşturalım,
    eğer beğenmezsem kaldırırız" - DENEME özellik. Ana Getiri
    Kıyaslaması'ndan TAMAMEN BAĞIMSIZ, kendi kendine yeten - beğenilmezse
    bu tek fonksiyonu ve çağrı satırını silmek yeterli, başka hiçbir
    yere dokunmaya gerek yok.

    Portföydeki HER POZİSYONUN (dış kıyaslama araçları OLMADAN, sadece
    kendi varlıklar birbirine göre) kendi alış tarihinden bugüne kümülatif
    getirisini ayrı bir çizgi olarak gösterir. Aynı ticker farklı
    tarihlerde birden fazla kez alınmışsa (ör. MTG iki kez), her pozisyon
    kendi çizgisini alır ("MTG", "MTG #2" gibi etiketlenir) - tek bir
    tarihe zorlamak yanıltıcı olurdu.

    v2.0.7.132 - PERFORMANS (Bahri'nin bulgusu, "sistem çok ağırlaşmış"):
    ticker geçmiş verisi artık `_kiyaslama_gunluk_serileri`nin de
    kullandığı PAYLAŞILAN, 5 dakika önbellekli
    `_kiyaslama_ticker_serileri_cek()`'ten geliyor - eskiden bu fonksiyon
    KENDİ ayrı, önbelleksiz kopyasını çekiyordu (Portföyüm sayfasında iki
    grafik = aynı veri 2 kez, hiç önbelleksiz, her widget etkileşiminde
    tekrar tekrar)."""
    if not portfolio:
        return

    import datetime as _dt_pk

    st.divider()
    st.subheader("Pozisyon Bazlı Getiri Karşılaştırması")
    # v2.0.7.469 (Bahri, 6 Aralik: "Pozisyon Bazli Getiri Karsilastirmasi'ni da boyle yap. ... 1 haziranda altin
    # alsaydim, haziran sonunda ne kadar deger kazanacakti ... bunu gormek istiyorum"): ana grafikle ayni bicim - her
    # pozisyondaki varligin AYLIK degisim orani (ay sonu / onceki ay sonu) ve ENAG aylik enflasyonu, tek grafik + tablo.
    _alislar_pk = {}
    for _p in portfolio:
        _tkr, _t = _p.get("ticker"), _p.get("purchase_date", "")
        try:
            _ad_pk = pd.Timestamp(_dt_pk.date.fromisoformat(str(_t)[:10]))
        except Exception:
            continue
        if _tkr:
            _alislar_pk.setdefault(_tkr, []).append(_ad_pk)
    if not _alislar_pk:
        st.info("Pozisyon bazlı karşılaştırma için geçerli alış tarihi bulunamadı.")
        return
    _ilk_alis_pk = min(min(v) for v in _alislar_pk.values())
    _zorla_pk = (_ilk_alis_pk.to_period("M").start_time - pd.Timedelta(days=1)).date()   # onceki ay sonu kapanisi icin
    _cek_pk = _kiyaslama_ticker_serileri_cek(portfolio, baslangic_zorla=_zorla_pk, ham=True)
    if not _cek_pk or _cek_pk[0] is None:
        st.info("Pozisyon bazlı karşılaştırma için fiyat geçmişi alınamadı.")
        return
    _ham_pk = {t: s_ for t, s_ in _cek_pk[3].items() if t in _alislar_pk}
    from db import enag_oranlari_getir as _enag_oranlari_getir_pk
    try:
        _enag_oranlari_pk = _enag_oranlari_getir_pk() or {}
    except Exception:
        _enag_oranlari_pk = {}
    _sira_pk = [t for t in _alislar_pk if t in _ham_pk] + ["ENAG Enflasyon"]
    _aylik_pk = _aylik_degisim_tablosu({}, _ham_pk, {t: {"birim": "TL", "ondalik": 2} for t in _ham_pk},
                                       _enag_oranlari_pk, _ilk_alis_pk.date(), _cek_pk[1][-1], sira=_sira_pk)
    if not _aylik_pk.get("oran"):
        st.info("Pozisyon bazlı karşılaştırma için geçerli veri bulunamadı.")
        return
    for _tkr, _tarihler_pk in _alislar_pk.items():       # hover: alis tarihi / alistan onceki aylar
        if _tkr not in _aylik_pk["metin"]:
            continue
        _ilk_t = min(_tarihler_pk)
        _aylik_pk["metin"][_tkr] = [
            _m + ("<br>(alıştan önceki ay - varlığın o ayki değişimi)" if _ay.end_time < _ilk_t else
                  (f"<br>alış: {', '.join(x.strftime('%d.%m.%Y') for x in sorted(_tarihler_pk))}"
                   if _ay == _ilk_t.to_period("M") else ""))
            for _ay, _m in zip(_aylik_pk["aylar"], _aylik_pk["metin"][_tkr])]
    _renk_paleti_pk = ["#1d4ed8", "#15803d", "#b45309", "#7e22ce", "#0e7490", "#a21caf", "#4d7c0f", "#be123c",
                       "#111827", "#0369a1"]
    _desen_paleti_pk = ["solid", "dash", "dot", "dashdot", "longdash", "longdashdot"]
    _renk_pk = {t: _renk_paleti_pk[i_ % len(_renk_paleti_pk)] for i_, t in enumerate(_sira_pk[:-1])}
    _renk_pk["ENAG Enflasyon"] = "#dc2626"
    _desen_pk = {t: _desen_paleti_pk[i_ % len(_desen_paleti_pk)] for i_, t in enumerate(_sira_pk[:-1])}
    _desen_pk["ENAG Enflasyon"] = "solid"
    st.caption(
        "Portföyünüzdeki her varlığın ay ay değişim oranı ve ENAG aylık enflasyonu. Örneğin bir varlığın Haziran "
        "noktası, 1 Haziran'da alsaydınız Haziran sonunda yüzde kaç değişeceğini gösterir.")
    _kiyas_aylik_ciz(_aylik_pk, _renk_pk, _desen_pk, aciklama=(
        "Her nokta o ayın değişim oranıdır (ay sonu kapanışı / bir önceki ay sonu kapanışı; noktanın üzerine gelince "
        "iki kapanış ve alış tarihi görünür). Grafik, en eski alışınızın ayından başlar; bir varlığın alış ayından "
        "önceki aylar da o varlığın o ayki değişimidir. ENAG: açıklanan aylık E-TÜFE."))


if page=="Ana Sayfa":
    import time as _t_ana
    _t_ana_basla = _t_ana.perf_counter()
    st.title("Bütçe Optimizasyonu")
    _piyasa_rejimi_goster("Ana Sayfa")
    if df_uni.empty:
        st.error("`python worker.py` ile veriyi oluşturun."); st.stop()

    cats=df_uni["Kategori"].value_counts()
    # v2.0.7.42 - "Döviz+Maden" birlesik karti ayri iki karta bolundu
    # (Bahri'nin bulgusu: birlesik etiket, Doviz'in sayiya dahil oldugunu
    # gizliyor, sanki eksikmis gibi goruniyordu - matematiksel olarak
    # eksik degildi, sadece etiket yaniltici sekilde tek kategori gibi
    # okunuyordu).
    c1,c2,c3,c4,c5,c6=st.columns(6)
    c1.metric("Toplam Varlık",fmt_tr(len(df_uni),0))
    c2.metric("TEFAS",fmt_tr(cats.get('TEFAS',0),0))
    c3.metric("BIST",fmt_tr(cats.get('BIST',0),0))
    c4.metric("Kripto",fmt_tr(cats.get('KRIPTO',0),0))
    c5.metric("Döviz",fmt_tr(cats.get('DOVIZ',0),0))
    c6.metric("Maden",fmt_tr(cats.get('MADEN',0),0))


    # v2.0.7.196 (Bahri'nin bulgusu, 25 Ağustos 2026 — "sayfanın
    # devamı yok burada bitiyor zaten"): KRİTİK YERLEŞİM HATASI
    # BULUNDU VE DÜZELTİLDİ. Bu blok (Onay Bekleyen Otomatik
    # Tespitler + Onaylanan Tespitler) ESKİDEN aşağıda, "if
    # budget<=0: st.stop()" kontrolünden SONRA duruyordu - bütçe
    # girilmemişse (Bahri'nin durumu tam buydu) `st.stop()` TÜM
    # SAYFAYI orada durduruyordu, bu blok DAHİL hiçbir şey
    # çalışmıyordu. Tespit onay/red işlemi bütçe girilip
    # girilmemesinden TAMAMEN BAĞIMSIZ olması gerektiği için, blok
    # bütçe kontrolünden ÖNCEYE taşındı - artık bütçe girilmese bile
    # her zaman görünür.
    if _bekleyen_tespitler:
        st.divider()
        st.markdown("**Onay Bekleyen Otomatik Tespitler**")
        st.caption(
            "Bunlar HENÜZ Optima Skor'a uygulanmadı - sadece onayladığınız "
            "tespitler uygulanır."
        )

        # v2.0.7.194 (Bahri'nin talebi, 25 Ağustos 2026 — "her
        # haberin optima skoruna etki etmesi söz konusu olamaz,
        # bazı kriterler belirlemeliyiz"): TOPLU ONAY - ama SADECE
        # ÜÇ KRİTERİ DE karşılayan tespitler onaylanır, geri kalanı
        # OTOMATİK REDDEDİLİR (skor etkilemez, listeden çıkar).
        # Kriterler: (1) Şiddet="Yüksek", (2) aynı kalıpta FARKLI
        # bir kaynaktan son 24 saatte başka bir tespit var (çoklu
        # kaynak teyidi), (3) kalıbın "istatistiksel_dayanak"
        # bayrağı işaretli (Abonelik > Kalıp Yönetimi'nden
        # ayarlanır - gerçek akademik/tarihsel dayanağı olan
        # kalıplar: jeopolitik, petrol, fed, kredi_notu,
        # tcmb_kredibilite).
        try:
            from db import get_kaliplar as _gk_toplu, coklu_kaynak_teyidi as _ckt
            _kalip_dayanak_haritasi = {
                k["kalip_key"]: k.get("istatistiksel_dayanak", False)
                for k in _gk_toplu()
            }
        except Exception:
            _kalip_dayanak_haritasi = {}

        def _tespit_kriterleri_karsiliyor_mu(_t):
            if (_t.get("siddet") or "").strip() != "Yüksek":
                return False
            if not _kalip_dayanak_haritasi.get(_t.get("kalip_key"), False):
                return False
            try:
                if not _ckt(_t.get("kalip_key"), _t.get("haber_kaynak", ""), saat=24):
                    return False
            except Exception:
                return False
            return True

        # v2.0.7.255 (5 Eylul 2026, Bahri'nin talebi - "Tumunu Onayla
        # butonunun yazisindaki parantez ici yaziyi kaldir, butonu
        # kucülterek Tümünü Reddet ile esit boyutlandir, sola yanastir"):
        # Metin kisaldigi icin (parantez kismi kaldirildi) iki dugme
        # artik esit uzunlukta - esit dar sutunlara alindi, kalan genislik
        # BOS bir 3. sutuna (spacer) birakildi.
        _col_onay_toplu, _col_red_toplu, _col_bosluk_toplu = st.columns([1, 1, 4])
        with _col_onay_toplu:
            _onayla_toplu_tiklandi = st.button(
                "Tümünü Onayla",
                key="tumunu_onayla_kriterli", use_container_width=True)
        with _col_red_toplu:
            # v2.0.7.252 (5 Eylul 2026, Bahri'nin talebi): "Tumunu Onayla"nin
            # yanina, ASAGIDA bekleyen TUM tespitleri (kriter filtresi
            # OLMADAN, hepsini) tek seferde reddeden bir dugme.
            _reddet_toplu_tiklandi = st.button(
                "Tümünü Reddet", key="tumunu_reddet_hepsi",
                use_container_width=True)

        if _onayla_toplu_tiklandi:
            from db import tespit_karar_toplu as _karar_toplu
            _onaylanacaklar = [t["id"] for t in _bekleyen_tespitler if _tespit_kriterleri_karsiliyor_mu(t)]
            _reddedilecekler = [t["id"] for t in _bekleyen_tespitler if not _tespit_kriterleri_karsiliyor_mu(t)]
            # v2.0.7.286 (10 Eylul 2026, Bahri'nin bulgusu - "Tumunu
            # Reddet cok uzun suruyor, log ekliyorum"): ONCEKI kod her
            # tespit icin AYRI bir DB cagrisi (AYRI baglanti) yapiyordu -
            # dusinlerce bekleyen tespitte bu ONLARCA ag gidis-gelisi
            # demekti. Artik onaylanacaklar VE reddedilecekler HER GRUP
            # icin TEK BIR toplu sorguyla (bkz. tespit_karar_toplu)
            # yaziliyor - toplam 2 DB cagrisina indi (kac tespit olursa
            # olsun).
            _onaylanan_sayisi = _karar_toplu(_cur_user["id"] if _cur_user else None, _onaylanacaklar, "onaylandi")
            _reddedilen_sayisi = _karar_toplu(_cur_user["id"] if _cur_user else None, _reddedilecekler, "reddedildi")
            try:
                _bekleyen_tespitler_onbellekli.clear()
                _onaylanmis_tespitler_onbellekli.clear()
            except Exception:
                st.cache_data.clear()
            st.success(
                f"{_onaylanan_sayisi} tespit kriterleri karşıladığı için "
                f"onaylandı, {_reddedilen_sayisi} tespit kriterleri "
                f"karşılamadığı için otomatik reddedildi.")
            st.rerun()

        if _reddet_toplu_tiklandi:
            from db import tespit_karar_toplu as _karar_toplu_hepsi
            _tum_id_listesi = [t["id"] for t in _bekleyen_tespitler]
            # v2.0.7.286: ayni toplu-yazma optimizasyonu burada da -
            # tek DB cagrisi, tum bekleyen tespitler icin.
            _reddedilen_hepsi_sayisi = _karar_toplu_hepsi(
                _cur_user["id"] if _cur_user else None, _tum_id_listesi, "reddedildi")
            try:
                _bekleyen_tespitler_onbellekli.clear()
                _onaylanmis_tespitler_onbellekli.clear()
            except Exception:
                st.cache_data.clear()
            st.success(f"{_reddedilen_hepsi_sayisi} bekleyen tespitin tümü reddedildi.")
            st.rerun()

        st.caption(
            "Kriterler: Şiddet=Yüksek + son 24 saatte farklı bir "
            "kaynaktan teyit + kalıbın istatistiksel dayanağı olması "
            "(yönetici ayarlar). Karşılamayanlar otomatik "
            "reddedilir, skoru etkilemez. \"Tümünü Reddet\" ise kritersiz, "
            "bekleyen HEPSİNİ doğrudan reddeder.")

        for _tespit in _bekleyen_tespitler:
            _tk2 = _tespit["kalip_key"]
            _kalip_adi_gosterim = _KALIP_ISIM.get(_tk2, _tk2)
            with st.container(border=True):
                # v2.0.7.157 (Bahri'nin talebi): AI'nin ürettiği doğal
                # cümle ("[Kaynak]'a göre, ... bu durumda ... Optima
                # Skorlarını artırmamız/azaltmamız gerekir") artık
                # ANA MESAJ olarak, teknik bir "AI gerekçesi:" etiketi
                # ARKASINDA gizlenmeden, doğrudan gösteriliyor.
                _dogal_cumle = _tespit.get('ai_gerekce', '') or (
                    f"{_kalip_adi_gosterim} kalıbı tespit edildi.")
                # v2.0.7.215: modal dialogdaki AYNI cok-kaynakli cumle
                # donusumu - tutarlilik icin (bkz. o yorum).
                _dogal_cumle = _cok_kaynakli_cumle_olustur(
                    _dogal_cumle, _tespit.get('haber_kaynak'), _tespit.get('teyit_listesi'))
                st.markdown(f"{_dogal_cumle} **Onaylıyor musunuz?**")
                # v2.0.7.195: modal dialogdaki AYNI rozet stili -
                # tutarlılık için (bkz. o yorum).
                _sdt2 = _tespit.get('siddet', 'Orta')
                _sr2 = {"Yüksek": "#b91c1c", "Orta": "#b45309", "Düşük": "#6b7280"}.get(_sdt2, "#6b7280")
                st.markdown(
                    f"""<div style="background:#f3f4f6;border-left:4px solid {_sr2};
                         border-radius:6px;padding:8px 12px;margin:4px 0;font-size:14px;">
                         <b>Kalıp:</b> {_kalip_adi_gosterim} &nbsp;·&nbsp;
                         <b>Önerilen şiddet:</b> <span style="color:{_sr2};font-weight:700;">{_sdt2}</span></div>""",
                    unsafe_allow_html=True)
                # v2.0.7.215: modal dialogdaki AYNI numarali kaynak
                # gosterimi - tutarlilik icin (bkz. o yorum).
                _kaynak_bolumu_goster(_tespit)
                _oc1, _oc2, _oc3 = st.columns([1, 1, 4])
                with _oc1:
                    if st.button("Onayla", key=f"tespit_onay_{_tespit['id']}"):
                        try:
                            from db import tespit_onayla
                            _basarili_ah = tespit_onayla(_cur_user["id"] if _cur_user else None, _tespit["id"])
                        except Exception as _onay_err:
                            st.error(f"Onaylanamadı: {_onay_err}")
                        else:
                            if _basarili_ah:
                                # v2.0.7.193: GENEL st.cache_data.clear()
                                # yerine SADECE bu iki kucuk tespit
                                # onbellegi temizleniyor - modal
                                # dialogdaki v2.0.7.193 duzeltmesiyle
                                # AYNI sebep/cozum (bkz. o yorum).
                                try:
                                    _bekleyen_tespitler_onbellekli.clear()
                                    _onaylanmis_tespitler_onbellekli.clear()
                                except Exception:
                                    st.cache_data.clear()
                                st.success("Onaylandı, Optima Skor'a uygulanacak.")
                                st.rerun()
                            else:
                                st.error(
                                    "Onaylanamadı - veritabanı yazması "
                                    "başarısız oldu. Tekrar deneyin.")
                with _oc2:
                    if st.button("Reddet", key=f"tespit_red_{_tespit['id']}"):
                        try:
                            from db import tespit_reddet
                            _basarili_rh = tespit_reddet(_cur_user["id"] if _cur_user else None, _tespit["id"])
                        except Exception as _red_err:
                            st.error(f"Reddedilemedi: {_red_err}")
                        else:
                            if _basarili_rh:
                                try:
                                    _bekleyen_tespitler_onbellekli.clear()
                                    _onaylanmis_tespitler_onbellekli.clear()
                                except Exception:
                                    st.cache_data.clear()
                                st.info("Reddedildi, bir daha gösterilmeyecek.")
                                st.rerun()
                            else:
                                st.error(
                                    "Reddedilemedi - veritabanı yazması "
                                    "başarısız oldu. Tekrar deneyin.")

    if _beklenti_ayarlar:
        st.divider()
        # v2.0.7.158: manuel işaretleme kaldırıldığı için kaynak ayrımı
        # (elle/otomatik) da anlamsızlaştı - buradaki her satır artık
        # kullanıcının ONAYLADIĞI bir otomatik tespittir.
        st.markdown("**Onayladığınız Tespitler ve Gerekçeleri**")
        for _kalip_key, _siddet in _beklenti_ayarlar.items():
            st.markdown(
                f"**{_KALIP_ISIM[_kalip_key]}** ({_siddet} şiddet): "
                f"{_KALIP_ACIKLAMA[_kalip_key]}"
            )
        st.caption(
            "Yukarıdaki yön ve büyüklük ilişkileri, tek bir olaya değil, "
            "onlarca yıl ve çok sayıda olayı kapsayan akademik panel/olay "
            "çalışmalarına (event study) dayanır — ama gelecekteki her "
            "olay öncekilerle birebir aynı büyüklükte gerçekleşmez, bu "
            "istatistiksel bir eğilimdir, kesin bir tahmin değildir. "
            "Otomatik tespitler SİZ ONAYLAMADAN asla uygulanmaz. "
            "Yatırım tavsiyesi değildir."
        )

    if budget<=0:
        st.info("Sol panelden **Bütçe** girerek optimize edilmiş öneri listesini görün.")
        st.stop()

    w=RISK_W[risk]
    st.subheader(f"Önerilen Dağılım — {fmt_tr(budget,0)} ₺  |  Risk: {risk}  |  Max: {max_assets} varlık")
    if st.session_state.get("_portfoy_stratejisi", "trend_risk") == "trend_risk":   # v2.0.7.445
        st.caption(
            "**Trend-Risk:** fiyatı 60 günlük ortalamanın üstünde ve 3 aylık getirisi pozitif varlıklar, kendi "
            "kategorisinde 3 aylık getiri / volatilite (risk başına getiri) sırasına göre seçilir; her varlığa eşit "
            "bütçe ayrılır. **Trend-Risk Puanı** bu sıranın kategori içindeki yüzdeliğidir (en iyi 100). "
            "**Sinyal** aynı kuraldan gelir (AL: uygun; SAT: fiyat 20 günlük ortalamanın %2'den fazla altında). "
            "**Optima Skoru** varlığın genel durumunu ve uyarılarını özetler (RSI bölgesi, 1 aylık getiri, "
            "oynaklık, hissede temel analiz; tedbir, KAP uyarısı ve kısa geçmiş skoru düşürür); seçimi ve sinyali "
            "belirlemez. **Yatırım tavsiyesi değildir.**"
        )
    else:
        st.caption(
            "**Optima Skoru** = RSI Zonu (25%) + Momentum/Getiri (35%) + Volatilite (15%) + Temel Analiz (25%). "
            "Her kategori içinde en yüksek Optima Skoruna sahip varlıklar seçilir. "
            "**Yatırım tavsiyesi değildir.**"
        )

    # ── Optimizasyon v2: Min skor eşiği + kalite bazlı ağırlık ──
    MIN_SKOR = 60.0   # Sadece "KADEMELİ AL" ve üstü sinyaller önerilir

    # 1. Adım: Her kategorideki uygun varlıkları skorla ve filtrele
    # v2.0.4.50: Optimizasyona girmeden once, BIST adaylarinin fiyatini
    # seans saatlerinde canli yenile. Hangi hisselerin sonunda secilecegini
    # henuz bilmiyoruz (skor/butce hesabi asagida yapiliyor), o yuzden
    # cok genis bir ust-kume (1A getirisine gore ilk 40 BIST hissesi)
    # canli yenileniyor - secilecek olanlari neredeyse her zaman kapsar,
    # 40 ticker de refresh_bist_selective icin hizli (birkac saniye).
    if _bist_seans_acik() and w.get("BIST", 0) > 0:
        _bist_aday = (df_uni[(df_uni["Kategori"] == "BIST") & (df_uni["Son_Fiyat"] > 0)]
                      .sort_values("Ret1M", ascending=False).head(40))
        if not _bist_aday.empty:
            _t_bist0 = _t_ana.perf_counter()
            df_uni = _ld_refresh_bist_sel(df_uni, _bist_aday["Ticker"].tolist())
            print(f"[timing][AnaSayfa] BIST canli yenileme (40 ticker): "
                  f"{_t_ana.perf_counter() - _t_bist0:.3f}s")

    # v2.0.7.353 (3 Ekim 2026, Bahri'nin talebi - "kullanıcı hangi
    # portföy tarzını tercih ederse emaillerde ve Ana Sayfa portföy
    # bütçesinde AYNI FORMÜL kullanılmalı"): bu BÜYÜK blok, artık
    # portfoy_optimizasyon.py'deki TEK, PAYLAŞILAN fonksiyona taşındı -
    # app.py/emailer.py/emailer_standalone.py'nin ÜÇÜ de BUNU çağırıyor.
    # Kullanıcının "Admin El Kitabı" yakınındaki ayardan seçtiği strateji
    # ('kuresel' | 'kategori_guvenceli') burada kullanılıyor.
    from portfoy_optimizasyon import optimize_portfolio
    _strateji = st.session_state.get("_portfoy_stratejisi", "trend_risk")
    _sonuc = optimize_portfolio(df_uni, budget, w, max_assets, strateji=_strateji)

    opt_rows = []
    karsilanamayan_kategoriler = _sonuc["karsilanamayan"]
    for _s in _sonuc["secilenler"]:
        rsi_v = _s["rsi"]
        trend_v = "YUKSELIS" if _s["ret1m"] >= 0 else "DUSUS"
        # v2.0.7.380: tedbir/KAP etiketi ve sinirli-veri siniri get_signal_row'dan (tablo/detay/e-posta ile ayni)
        try:
            _vr = df_uni[(df_uni["Ticker"] == _s["ticker"]) & (df_uni["Kategori"] == _s["cat"])]
            # v2.0.7.427: radarin fiyat-MA20 trendi varsa onu kullan (detay paneliyle ayni olcu)
            trend_v = _tablo_trendi(_vr.iloc[0] if not _vr.empty else None, _s["ret1m"])
            sig_lbl, _ = get_signal_row(_vr.iloc[0] if not _vr.empty else None, _s["skor"], rsi_v, trend_v)
        except Exception:
            sig_lbl, _ = get_signal(_s["skor"], rsi_v, trend_v)
        opt_rows.append({
            "Kategori": _s["cat"],
            "Ticker": _s["ticker"],
            "Ad": _s["ad"][:50],
            "Optima Skoru": _s["skor"],
            "Sinyal": sig_lbl,
            "RSI": rsi_v,
            "1A Getiri %": _s["ret1m"],
            "Emir Fiyatı": _s["fiyat"],
            "Birim": _s["lot"],
            "Tutar (₺)": _s["gercek"],
            "_gercek_fiyat": _s["gercek_fiyat_var"],
            # v2.0.7.445: Trend-Risk sutunlari (para piyasasi yedeginde puan bos)
            "Trend-Risk Puanı": _s.get("tr_puan"),
            "3A Getiri %": _s.get("ret3m"),
        })


    # Elenen kategorileri bildir (v2.0.7.359: metin artik e-postayla AYNI ortak
    # yardimciyla uretiliyor ve "hic aday yok" ile "adayi var ama yarisi
    # kaybetti" ayrimini dogru yapiyor).
    from portfoy_optimizasyon import elenen_notu, havuz_ozeti, trend_notu, STRATEJI_SECENEK, havuz_kosulu, yer_ozeti
    elenen = _sonuc["elenen"]
    _not = elenen_notu(_sonuc)
    if _not:
        st.info(_not)
    _trend_not = trend_notu(_sonuc)     # v2.0.7.440: dusus trendi kurali ile disarida kalanlar
    if _trend_not:
        st.caption(_trend_not)
    for _uyari in _sonuc.get("uyarilar", []):
        st.warning(_uyari)      # v2.0.7.363: ornegin bayat TEFAS getiri verisi nedeniyle disarida birakma
    st.markdown(
        f"<div style='font-size:13px;color:#1b2a4a;margin:2px 0 6px 0;'>"
        f"<b>Strateji:</b> {STRATEJI_SECENEK[_sonuc['strateji']]} &nbsp;|&nbsp; "
        + (f"<b>Yer dağılımı:</b> {yer_ozeti(_sonuc)} &nbsp;|&nbsp; " if _sonuc.get("yer_sayilari") else "")
        + f"<b>Uygun aday havuzu</b> ({havuz_kosulu(_sonuc)}): {havuz_ozeti(_sonuc)}"
        f"</div>", unsafe_allow_html=True)
    if karsilanamayan_kategoriler:
        st.info(f"Şu kategorilerde ayrılan bütçe, havuzdaki hiçbir varlığın "
                f"birim fiyatını karşılamadığı için o kategoriye hiç alım "
                f"önerilemedi: {', '.join(karsilanamayan_kategoriler)}. "
                f"Bütçeyi artırmak veya Max Varlık Sayısı'nı azaltmak bu durumu çözebilir.")
    print(f"[timing][AnaSayfa] Sayfa basindan oneri listesi hazir olana kadar TOPLAM: "
          f"{_t_ana.perf_counter() - _t_ana_basla:.3f}s")

    # v2.0.7.21 "BUTCE KULLANIM VERIMLILIGI" (artan bakiyenin skoru en yuksek
    # varliklara ek lot olarak dagitilmasi, v2.0.7.92 guvenlik freniyle) -
    # v2.0.7.359'da portfoy_optimizasyon.py'ye TASINDI: e-posta da ayni dagitimi
    # yapsin diye (lot sayilari/toplam tutar Ana Sayfa ile birebir ayni olsun).

    if opt_rows:
        df_opt=pd.DataFrame(opt_rows)
        # Sira ortak modulden (yuvarlanmis skor azalan, Ticker artan) geldi;
        # v2.0.7.359: pandas'in kararsiz varsayilan sort'u KALDIRILDI (esit
        # skorlu varliklarin sirasi Ana Sayfa'da farkli cikiyordu).
        df_opt=df_opt.reset_index(drop=True)

        # Gelir projeksiyonu sütunlarını ana tabloya ekle
        try:
            from dividend_engine import calc_optimization_income
            with st.spinner("Pasif gelir hesaplanıyor..."):
                df_opt_gelir = calc_optimization_income(df_opt, df_uni, budget)
            if not df_opt_gelir.empty and "Yıllık Gelir (₺)" in df_opt_gelir.columns:
                toplam_gelir = df_opt_gelir["Yıllık Gelir (₺)"].sum()
                # Gelir sütunlarını Ticker + Kategori üzerinden birleştir
                # v2.0.7.265 (5 Eylul 2026, Bahri'nin bulgusu - GRT'nin
                # hem TEFAS hem KRIPTO olarak 4 kez gorunmesi): KOK NEDEN
                # BULUNDU - bu birlestirme SADECE "Ticker"a gore yapiliyordu,
                # "Kategori"ye gore DEGIL. TEFAS'in "GRT" (Garanti Portfoy
                # Teknoloji fonu) ile KRIPTO'nun "GRT" (The Graph) ayni kisa
                # koda sahip OLUNCA, bu birlestirme CAPRAZ CARPIM yaratiyordu:
                # her TEFAS-GRT satiri hem kendi gelir verisiyle hem
                # YANLISLIKLA KRIPTO-GRT'nin gelir verisiyle eslesip IKI
                # satira bolunuyordu (ve KRIPTO-GRT icin de tam tersi) -
                # toplam 4 satir ortaya cikiyordu. Cozum: birlestirme artik
                # "Ticker" + "Kategori" ikilisine gore yapiliyor - ayni
                # kisa kodu paylasan ama FARKLI kategorideki varliklar
                # artik birbirine karismiyor. (Kripto tarafinda ayni
                # cakismayi KAYNAGINDAN onlemek icin worker.py'de de
                # TEFAS-farkindalikli yeniden adlandirma eklendi - bkz.
                # o dosyadaki v2.0.7.265 notu.)
                gelir_merge = df_opt_gelir[
                    [c for c in ["Ticker","Kategori","Gelir Türü","Gelir Oranı (%)","Yıllık Gelir (₺)"]
                     if c in df_opt_gelir.columns]
                ]
                _gelir_merge_anahtar = (["Ticker", "Kategori"]
                                        if "Kategori" in gelir_merge.columns
                                        else ["Ticker"])
                df_opt = df_opt.merge(gelir_merge, on=_gelir_merge_anahtar, how="left")
                # Özet metrikler
                if toplam_gelir > 0:
                    pg1, pg2, pg3 = st.columns(3)
                    pg1.metric("Tahmini Yıllık Pasif Gelir", f"{fmt_tr(toplam_gelir)} ₺")
                    pg2.metric("Aylık Gelir (~)", f"{fmt_tr(toplam_gelir/12)} ₺")
                    pg3.metric("Bütçeye Oranı",
                               f"{fmt_tr(toplam_gelir/budget*100)}%" if budget > 0 else "—")
        except Exception as e:
            st.caption(f"Gelir projeksiyonu: {e}")

        # Birleşik tablo — sütun sırası
        # v2.0.4.29: "Kategori Payı %" kaldırıldı (Kategori Dağılımı pasta
        # grafiğinde zaten gösteriliyor, tabloda tekrar oluyordu). "Gelir
        # Türü/Oranı/Yıllık Gelir" sütunları da tablodan çıkarıldı - üstteki
        # özet metrikler (Tahmini Yıllık Pasif Gelir vb.) zaten aynı veriyi
        # gösteriyor, df_opt_gelir'den hesaplanmaları bundan etkilenmiyor.
        # v2.0.7.453 (Bahri): sutun sirasi Kategori, Ticker, Optima Skoru, Trend-Risk Puani, Sinyal, 3A Getiri %,
        # 1A Getiri %, Emir Fiyati, Birim, Tutar. Trend-Risk Puani yalniz Trend-Risk stratejisinde (digerlerinde bos).
        base_cols = ["Kategori","Ticker","Ad","Optima Skoru","Trend-Risk Puanı","Sinyal",
                     "3A Getiri %","1A Getiri %","Emir Fiyatı","Birim","Tutar (₺)"]
        if _sonuc.get("strateji") != "trend_risk":
            base_cols = [c for c in base_cols if c != "Trend-Risk Puanı"]
        col_order = base_cols
        df_opt = df_opt[[c for c in col_order if c in df_opt.columns]]

        # v2.0.7.451: Trend-Risk'te artan bakiye tablo sirasiyla (Trend-Risk Puani) dagitilir, Optima Skoru ile degil
        _artan_olcut = ("tablodaki sırayla (Trend-Risk Puanı en yüksekten başlayarak) varlıklara"
                        if _sonuc.get("strateji") == "trend_risk" else "Optima Skoru en yüksek varlıklara")
        st.caption("Tutar = Lot x Emir Fiyatı. Kategori içi eşit bölüşümden artan bakiye, "
                   f"{_artan_olcut} ek lot olarak dağıtılarak bütçenin mümkün "
                   "olduğunca tamamı kullanılır. "
                   "Pasif gelir tahmini üstteki özet metriklerde gösterilir — BIST (temettü) ve "
                   "Kripto (staking APY) GERÇEK verilere dayanır; TEFAS, Döviz ve Değerli Maden "
                   "için ise gerçek/sabit bir gelir kaynağı olmadığından tutarlı bir yöntemle "
                   "1 aylık getiri bileşik olarak yıllıklandırılır — bu SPEKÜLATİF bir trend "
                   "projeksiyonudur, gerçek gelir garantisi değildir. Yatırım tavsiyesi değildir.")

        # v2.0.4.40: Deneme - Ana Sayfa'yi da Portfoyum/kategori sayfalarinda
        # zaten basariyla kullanilan native st.dataframe (clickable_table)
        # formatina cevirdik. Bu format mobilde dagilmiyor (tek parca bir
        # bilesen, st.columns() gibi dikey istiflenmiyor) ve satirin
        # HERHANGI bir yerine tiklamak secim yapiyor (checkbox'a tiklamak
        # zorunlu degil - checkbox sadece gorsel bir isaret). Risk: bu
        # bilesen metin kaydirma (word-wrap) desteklemedigi icin dar
        # sutunlarda eskisi gibi sikisma/kesilme olabilir - bunu canlida
        # birlikte degerlendirecegiz.
        # v2.0.7.60 - KRITIK DUZELTME (Bahri'nin bulgusu): bu sozluk
        # clickable_table()'a col_cfg olarak veriliyor ve auto_cfg.update()
        # ile onun Turkce TextColumn ayarlarinin USTUNE yaziyordu - bu
        # yuzden clickable_table'i duzeltmis olmama ragmen Ana Sayfa hala
        # Ingilizce NumberColumn format="%.1f" gibi spec'ler gosteriyordu.
        # Artik Turkce'ye cevrilen sutunlarda format belirtilmiyor (sadece
        # genislik), TextColumn kullaniliyor - deger zaten clickable_table
        # icinde Turkce metne cevrilmis oluyor.
        col_cfg_ana = {
            "Kategori": st.column_config.TextColumn("Kategori", width="small"),
            "Ticker": st.column_config.TextColumn("Ticker", width="small"),
            "Optima Skoru": st.column_config.TextColumn("Optima Skoru", width="small", alignment="right"),
            "Trend-Risk Puanı": st.column_config.TextColumn("Trend-Risk Puanı", width="small", alignment="right"),
            "3A Getiri %": st.column_config.TextColumn("3A Getiri %", width="small", alignment="right"),
            "Sinyal": st.column_config.TextColumn("Sinyal", width="small", alignment="center"),   # v2.0.7.453
            "RSI": st.column_config.TextColumn("RSI", width="small", alignment="right"),
            "1A Getiri %": st.column_config.TextColumn("1A Getiri %", width="small", alignment="right"),
            "Emir Fiyatı": st.column_config.TextColumn("Emir Fiyatı", width="small", alignment="right"),
            "Birim": st.column_config.NumberColumn("Birim", format="%d", width="small"),
            "Tutar (₺)": st.column_config.TextColumn("Tutar (₺)", width="small", alignment="right"),
        }
        st.markdown("""
        <style>
        @media (min-width: 769px) {
            .block-container { padding-left: 1rem !important; padding-right: 1rem !important;
                                max-width: 100% !important; }
        }
        </style>
        """, unsafe_allow_html=True)
        sel_ana = st.session_state.get("sel_Ana Sayfa", "")
        df_opt_show = df_opt.drop(columns=["Ad"], errors="ignore").reset_index(drop=True)
        _yeni_secim = clickable_table(df_opt_show, key="anasayfa_df", sel_ticker=sel_ana, col_cfg=col_cfg_ana)

        # v2.0.7.24 - Siralama degistirildi (Bahri'nin talebi): Bütçe
        # Kullanımı once, Toplam Tutar en sona (en saga) alindi - boylece
        # tablonun en sagindaki "Tutar (₺)" sutununun devami gibi hizalaniyor.
        # "Tutar" etiketi "Toplam Tutar" olarak degistirildi.
        _toplam_gercek = df_opt["Tutar (₺)"].sum()
        st.markdown(
            f"<div style='border-top:2px solid #2c3e6b;padding:8px 4px;"
            f"display:flex;justify-content:space-between;'>"
            f"<b style='font-size:13px;color:#6c7a9c;'>TOPLAM</b>"
            f"<span style='font-size:14px;'>"
            f"Bütçe Kullanımı: <b style='color:#1b2a4a;'>"
            f"{fmt_tr((_toplam_gercek/budget*100 if budget>0 else 0),1)}%</b>"
            f"&nbsp;&nbsp;|&nbsp;&nbsp;Toplam Tutar: <b style='color:#1b2a4a;'>{fmt_tr(_toplam_gercek)} ₺</b>"
            f"</span></div>",
            unsafe_allow_html=True
        )

        # v2.0.7.93 - KALICI ACIKLAMA, SADECE EKSIK OLDUGUNDA (Bahri'nin
        # talebi, 19 Temmuz 2026: "sadece bu durum bir daha gerceklesirse
        # not ciksin istemistim" - basari durumunda HICBIR SEY gosterme,
        # onceki surumde yanlislikla her zaman gosteriyordum). Bir kategori
        # uygun fiyatli/sinyalli varlik bulamadiginda, istenen "Max Varlik
        # Sayisi"ndan daha az varlik onerilir - abonelerin sohbette
        # aciklayacak biri olmadan "neden 10 istedim 8 geldi" sorusuna
        # kendi basina cevap bulabilmesi icin SADECE bu durumda bir not
        # gosterilir.
        _teslim_edilen = len(df_opt)
        if _teslim_edilen < max_assets:
            _eksik_kategoriler = sorted(set(elenen) | set(karsilanamayan_kategoriler))
            _kategori_metni = (f" ({', '.join(_eksik_kategoriler)} kategorisinde/lerinde "
                               f"uygun fiyatlı/sinyalli varlık bulunamadığı için)"
                               if _eksik_kategoriler else "")
            st.caption(
                f"İstenen varlık sayısı **{max_assets}**, önerilen **{_teslim_edilen}**"
                f"{_kategori_metni}. Sistem, boş kalan slotları uygun olmayan bir "
                f"varlıkla zorla doldurmaz — bütçeyi artırmak veya Max Varlık "
                f"Sayısı'nı azaltmak bu durumu çözebilir."
            )

        if _yeni_secim and _yeni_secim != sel_ana:
            st.session_state["sel_Ana Sayfa"] = _yeni_secim
            st.rerun()

        # ── Tıklanan varlığın analizi ──────────────────────────
        sel_ana = st.session_state.get("sel_Ana Sayfa")
        if sel_ana:
            # v2.0.7.285 (8 Eylul 2026, Bahri'nin bulgusu - "JUP fonu
            # kripto gibi davraniyor, AURA PORTFOY JUPITER SERBEST FON
            # kriptolardan buraya karismis olmali"): AYNI ticker kodu
            # (orn. "JUP") HEM bir TEFAS fonuna HEM bir kripto varliga
            # ait olabiliyor - `df_uni[df_uni["Ticker"]==sel_ana]` bu
            # durumda YANLIS satiri (ilk eslesen - hangi kategori once
            # geliyorsa) secebiliyordu. Once TIKLANAN tablonun kendisinde
            # (df_opt - Butce Optimizasyonu) bu ticker'in Kategorisini
            # bulup, sel_row_ana'yi BUNA GORE filtreliyoruz.
            _cat_ana_ipucu = None
            try:
                _df_opt_eslesme = df_opt[df_opt["Ticker"] == sel_ana]
                if not _df_opt_eslesme.empty:
                    _cat_ana_ipucu = str(_df_opt_eslesme.iloc[0]["Kategori"])
            except Exception:
                pass
            if _cat_ana_ipucu:
                sel_row_ana = df_uni[(df_uni["Ticker"] == sel_ana) & (df_uni["Kategori"] == _cat_ana_ipucu)]
            else:
                sel_row_ana = df_uni[df_uni["Ticker"] == sel_ana]
            if not sel_row_ana.empty:
                sel_row_ana = sel_row_ana.iloc[0]
                cat_ana = str(sel_row_ana["Kategori"])
                st.divider()
                st.subheader(f"Detay: {sel_ana}  —  {str(sel_row_ana['Ad'])[:60]}")
                _tedbir_serit_goster(sel_row_ana)

                period_map = {"1 Ay":"1mo","3 Ay":"3mo","6 Ay":"6mo","1 Yil":"1y","5 Yil":"5y"}
                p_lbl = st.radio("Periyot", list(period_map.keys()),
                                 index=1, horizontal=True, key="per_ana")
                period_val = period_map[p_lbl]

                with st.spinner("Analiz yukleniyor..."):
                    # v2.0.7.348 (3 Ekim 2026, Bahri'nin bulgusu - v2.0.7.347
                    # sonrasi BAG HALA eski/sentetik gorunuyordu): v2.0.7.347
                    # "5y"yi HER ZAMAN cekerek tek-fetch'e indirmisti, ama
                    # CANLI OLCUM bunun TUZAK oldugunu gosterdi - TEFAS API'si
                    # istenen tarih araligi BUYUDUKCE cok agirlasiyor: "3 Ay"
                    # 1,78 saniyede basariyla donerken, "5 Yil" 38+ saniyede
                    # HIC TAMAMLANMADI (zaman asimi), "6 Ay" bile 33 saniye
                    # surdu. Yani "5y"yi HER ZAMAN cekmek, TUTARLILIGI
                    # duzeltirken TEFAS icin GUVENILIRLIGI ciddi sekilde
                    # BOZMUSTU. v2.0.7.357 (3 Ekim 2026, Bahri'nin bulgusu -
                    # "KRIPTO'da 93, BIST'te 129, DOVIZ'de 89, MADEN'de 89
                    # gunluk limit olustu, once 5 yillik goruyordum"): bu
                    # "kullanicinin sectigi periyodu kullan" kararı YANLIŞLIKLA
                    # TÜM KATEGORİLERE uygulanmıştı - oysa büyük-aralık
                    # sorunu SADECE TEFAS/pytefas'a özgüydü (yfinance,
                    # BIST/DÖVİZ/MADEN/KRIPTO için büyük aralıklarda SORUN
                    # YAŞAMIYOR). Artık SADECE TEFAS kullanıcının seçtiği
                    # (hafif) periyodu kullanıyor - diğer TÜM kategoriler
                    # ESKİ, güvenilir "her zaman 5y" davranışına döndü.
                    # v2.0.7.364 (4 Ekim 2026, Bahri'nin bulgusu - "TEFAS fonlarinda hala 95 gunle
                    # sinirliyim, 5 yil gorunmuyor"): TEFAS de artik diger kategoriler gibi HER ZAMAN
                    # "5y" ceker; gorunen pencere secilen periyoda gore ayarlanir, kullanici uzaklastirip
                    # 5 yila kadar gorebilir. Eskiden TEFAS yalnizca secilen periyodu ceker (varsayilan
                    # "3 Ay" = 95 gun) ve uzaklastirilacak veri HIC OLMAZDI - cunku tek-fon uzun pytefas
                    # sorgusu guvenilmezdi. Artik kalici fiyat arsivi (1,2 milyon satir) bunu hizla
                    # karsiliyor; arsiv kullanilamazsa _get_hist_cached hafif bir pytefas sorgusuna duser.
                    _ana_periyot = "5y"
                    _hist_sel_ana = get_hist(sel_ana, str(sel_row_ana.get("YF_Symbol","")),
                                              str(sel_row_ana.get("Kategori","")), _ana_periyot)
                    d = enrich(sel_row_ana, period_val, pre_fetched_hist=_hist_sel_ana)
                    # v2.0.4.x: Tabloyla AYNI sayiyi goster - worker.py'nin
                    # onceden hesapladigi (hacim/DD dahil) skor varsa onu kullan.
                    # Canli hacim okumasi asagida sadece bilgi notu olarak kalir.
                    # v2.0.5.1: Skorun TEK kaynagi Firsat Radari (load_universe
                    # overlay'i sel_row'a yansimis durumda). Detay basligi da ayni
                    # sayiyi gosterir -> tablo = detay birebir esit. Radar yoksa
                    # (tablo bos / 45dk'dan eski) canli enrich() skoruna duser.
                    _rd_ana = sel_row_ana.get("Optima_Skor")
                    disp_score_ana = float(_rd_ana) if (_rd_ana is not None and _rd_ana == _rd_ana) else d["score"]
                    # v2.0.7.34 - ayni tutarlilik kurali (bkz. genel Detay
                    # sayfasindaki not): fiyatsiz varligin skoru daima 0.
                    if float(sel_row_ana.get("Son_Fiyat", 0) or 0) <= 0:
                        disp_score_ana = 0.0
                    # v2.0.7.71 - KRITIK DUZELTME (Bahri'nin bulgusu, BGNTRY
                    # ornegi): v2.0.7.69'daki "_gecmis_veri_yok" duzeltmesi
                    # SADECE liste/tablo gorunumunun yerel kopyasina (df_cat)
                    # uygulanmisti - sel_row_ana ise DUZELTILMEMIS df_uni'den
                    # okundugu icin bu Detay sayfasi hala eski (yanlis
                    # yuksek) skoru gosteriyordu. Ayni Son_Fiyat kontrolu
                    # gibi burada da acikca tekrarlaniyor.
                    # v2.0.7.77 - bkz. live_optima_score()'daki ayni not:
                    # bool(NaN)==True oldugu icin TEFAS/BIST/KRIPTO burada
                    # yanlislikla hep 0 gosteriyordu - "== True" ile duzeltildi.
                    if sel_row_ana.get("_gecmis_veri_yok") == True:
                        disp_score_ana = 0.0
                    sig_lbl, sig_cls = get_signal_row(sel_row_ana, disp_score_ana, d["rsi"], d["trend"], d.get("ma20_oran"))

                _kpl_ana = _kapali_mi(sel_row_ana)      # v2.0.7.435
                r1,r2,r3,r4,r5 = st.columns(5)
                r1.metric("Son Fiyat",    fmt_tr(float(sel_row_ana['Son_Fiyat']),4))
                r2.metric("Optima Skor",  fmt_tr(disp_score_ana,1))
                r3.metric("RSI (14)",     "—" if _kpl_ana else fmt_tr(d['rsi'],1))
                r4.metric("1A Getiri %",  "—" if _kpl_ana else fmt_tr_isaretli(d['ret1m'],2,yuzde=True))
                r5.metric("Yillik Vol %", "—" if _kpl_ana else fmt_tr(d['vol'],1)+"%")

                    # v2.0.7.153 (Bahri'nin talebi, 18 Agustos 2026): tekil varlik
                    # skor bilesimi grafigi simdilik kaldirildi (fonksiyon tanimi
                    # duruyor, farkli bir grafik sekliyle - 3D SVG - istenirse
                    # kolayca geri eklenebilir).

                sig_color = SIG_COLORS.get(sig_cls, "#666")

                # v2.0.3: Hacim trendi bilgisi (varsa)
                _vol_html_ana = ""
                if d.get("vol_trend", "YOK") != "YOK":
                    _vt = d["vol_trend"]
                    _vr = d.get("vol_ratio", 0.0)
                    _adj = d.get("score_adj", 0)
                    # v2.0.7.109 (Bahri'nin talebi, BULGS ornegi, 30 Temmuz
                    # 2026): v2.0.7.108'de TEK renk (skor isaretine gore) hem
                    # hacim yazisina hem skora uygulanmisti. Bahri "hacim
                    # ARTIYOR yazisi yesil olmali (yon oldugu gibi kalsin),
                    # skor kendi isaretiyle (-3 ise kirmizi) ayri boyansin"
                    # dedi - haklı, ikisi farkli seyi anlatiyor (biri ham
                    # hacim yonu, biri o yonun O TREND baglamindaki etkisi).
                    # Artik IKI AYRI renk: hacim yazisi yon bazli (ARTIYOR=
                    # yesil/AZALIYOR=kirmizi, oldugu gibi), skor kendi
                    # isaretine gore (pozitif=yesil/negatif=kirmizi).
                    _vol_clr = {"ARTIYOR": "#27ae60", "AZALIYOR": "#e74c3c", "NORMAL": "#7f8c8d"}.get(_vt, "#7f8c8d")
                    _adj_clr = "#27ae60" if _adj > 0 else ("#e74c3c" if _adj < 0 else "#7f8c8d")
                    _adj_str = f" <b style='color:{_adj_clr}'>({_adj:+d} skor)</b>" if _adj != 0 else ""
                    _vol_html_ana = (
                        f' | Hacim: <b style="color:{_vol_clr}">{_vt}</b> '
                        f'<small>(5g/20g = {fmt_tr(_vr,2)})</small>{_adj_str}'
                    )

                # v2.0.3.2: Max DD cezasi bilgisi
                _dd_html_ana = ""
                if d.get("dd_adj", 0) != 0:
                    _dd_val = d.get("max_dd")
                    _dd_clr = "#e74c3c"
                    _dd_html_ana = (
                        f' | Max DD: <b style="color:{_dd_clr}">{fmt_tr(_dd_val,1)}%</b> '
                        f'<b style="color:{_dd_clr}">({d["dd_adj"]:+d} skor)</b>'
                    )

                _trend_ana = "" if _kpl_ana else f"Trend: <b>{d['trend']}</b> &nbsp;|&nbsp; "
                _macd_ana = "" if _kpl_ana else f" &nbsp;|&nbsp; MACD: <b>{fmt_tr(d['macd'],4)}</b>{_vol_html_ana}{_dd_html_ana}"
                st.markdown(f"""
                <div class="ts-card" style="border-left:5px solid {sig_color};padding:12px 18px;">
                  <span class="ts-sig {sig_cls}">{sig_lbl}</span>
                  <span style="color:#6c7a9c;font-size:12px;margin-left:14px">
                    {_trend_ana}Optima Skor: <b>{disp_score_ana}/100</b>{_macd_ana}
                  </span>
                </div>""", unsafe_allow_html=True)

                # v2.0.3.2: Teknik Gostergeler expander (v2.0.7.435: islem gormeyen hissede gizli)
                if not _kpl_ana:
                    render_teknik_gostergeler(d, float(sel_row_ana["Son_Fiyat"]))

                if not d["hist"].empty:
                    # v2.0.7.275/347/348: grafik artik "5y" degil, YUKARIDA
                    # enrich() icin cekilen _hist_sel_ana'yi (kullanicinin
                    # SECTIGI periyot) paylasiyor - bkz. yukaridaki v2.0.7.348
                    # notu (guvenilirlik nedeniyle "her zaman 5y" GERI ALINDI).
                    if _hist_sel_ana is None or _hist_sel_ana.empty:
                        _hist_sel_ana = d["hist"]
                    # v2.0.7.289: grafik, "Son_Fiyat" (zaten canli
                    # tutulan) ile tamamlanip en guncel gunu/ani yansitir.
                    _hist_sel_ana = _hist_canli_ile_tamamla(_hist_sel_ana, sel_row_ana.get("Son_Fiyat"), cat_ana)
                    _hist_sel_ana = _fon_akisi_ekle(_hist_sel_ana, sel_row_ana)   # v2.0.7.442
                    _fig_ana, _zoom_ana = render_candle_interactive(
                        _hist_sel_ana, sel_ana, key=f"ana_{sel_ana}",
                        varsayilan_gun=_PERIYOT_GUN_MAP.get(period_val, 90))

                    # v2.0.7.274 (8 Eylul 2026, Bahri'nin talebi):
                    # "Grafigi Yorumla" Ana Sayfa'nin Butce Optimizasyonu
                    # tablosundaki varliklarin detay grafigine de eklendi
                    # (BIST/TEFAS/Kripto/vb. ve Portfoyum'de zaten vardi).
                    _grafik_yorum_key_ana = f"_grafik_yorum_ac_ana_{sel_ana}"
                    if st.button("Grafiği Yorumla", key=f"grafik_yorum_btn_ana_{sel_ana}"):
                        st.session_state[_grafik_yorum_key_ana] = not st.session_state.get(_grafik_yorum_key_ana, False)
                    if st.session_state.get(_grafik_yorum_key_ana):
                        with st.spinner("Grafik analiz ediliyor..."):
                            # v2.0.7.301: zumlanmis araligi varsa ONU
                            # analiz et, yoksa eskisi gibi nominal Periyot.
                            _yorum_hist_ana, _yorum_gun_ana = _grafik_yorum_hist_sec(
                                _hist_sel_ana, _zoom_ana, _PERIYOT_GUN_MAP.get(period_val, 90))
                            _yorum_metni_ana = _grafik_yorumu_uret(
                                _yorum_hist_ana, sel_ana, str(sel_row_ana.get("Kategori", "")),
                                nominal_gun=_yorum_gun_ana)
                        st.markdown(_yorum_metni_ana)
                else:
                    st.warning(f"{sel_ana} icin gecmis fiyat verisi yuklenemedi.")

                # BIST ise temel analiz
                if cat_ana == "BIST":
                    st.divider()
                    st.subheader("Temel Analiz")
                    _kpl_ana = _kapali_mi(sel_row_ana)      # v2.0.7.435
                    try:
                        from kap_client import (fetch_kap_fundamentals,
                                                fundamentals_to_display,
                                                get_kap_url, temel_satiri)
                        kap_url = get_kap_url(sel_ana)
                        with st.spinner("Temel veriler yukleniyor..."):
                            raw  = fetch_kap_fundamentals(sel_ana)
                            _temel_k = temel_satiri(sel_row_ana)        # v2.0.7.381: Temel Skor girdileri (KAP oncelikli)
                            disp = fundamentals_to_display(raw, _temel_k)
                            if _kpl_ana:
                                disp = _yahoo_ayikla(disp)       # v2.0.7.435
                        pb = raw.get("pb_ratio"); pe = raw.get("pe_ratio")
                        dy = raw.get("div_yield")
                        # v2.0.7.79 (Bahri'nin talebi, YAYLA ornegi): Skor
                        # Bilesimi paneli artik Master Skor'u BELIRLEYEN
                        # AYNI fonksiyonlari kullanir - eskiden ekranda
                        # gorunen "Teknik Skor" _d['score'] (0-100'e
                        # normalize edilmis, DD/hacim dahil) idi ama "/70"
                        # etiketliydi; "Temel Skor" da Master Skor'u hic
                        # etkilemeyen ayri bir formuldu (kap_client.
                        # score_from_fundamentals). Ikisi de artik tek
                        # kaynaktan (_teknik_alt_skor/_temel_alt_skor).
                        #
                        # v2.0.7.105 - KRITIK DUZELTME (Bahri'nin bulgusu,
                        # AKSEN ornegi, 29 Temmuz 2026): Teknik/Temel skorlar
                        # CANLI (bu sayfa acilirken enrich()'in dondurdugu
                        # anlik RSI/Ret1M/Vol + tam simdi KAP'tan cekilen
                        # PB/PE/DY) ile hesaplaniyordu, ama Master Skor
                        # asagida CSV'deki (worker.py'nin GECE hesapladigi,
                        # hacim/DD ayari zaten gomulu) Optima_Skor'u
                        # kullaniyordu. Iki farkli anda, iki farkli
                        # kaynaktan hesaplanan sayilar yan yana konunca
                        # "54+9=63 ama Master Skor 68" gibi aciklanamayan
                        # farklar ortaya cikiyordu (54+9 CANLI, 68 GECEDEN
                        # DONDURULMUS). Artik: CSV'de Optima_Skor varsa
                        # Teknik/Temel de AYNI CSV satirinin dondurulmus
                        # RSI/Ret1M/Vol/PB/PE/DY degerlerinden hesaplanir -
                        # boylece uc sayi da HER ZAMAN ayni anin/kaynagin
                        # urunu olur. (Hacim/DD ayari GECE'den Optima_Skor'a
                        # gomulu oldugu icin Teknik+Temel toplami, Master
                        # Skor'dan o ayar kadar farkli GORUNEBILIR - bu artik
                        # celiskili degil, sadece ayri bir katman.)
                        _precomp = sel_row_ana.get("Optima_Skor")
                        if _precomp is not None and _precomp == _precomp:
                            combined = float(_precomp)
                            _csv_rsi  = _csv_alan(sel_row_ana, "RSI")
                            _csv_ret1m = _csv_alan(sel_row_ana, "Ret1M")
                            _csv_vol  = _csv_alan(sel_row_ana, "Vol")
                            _csv_pb   = _csv_alan(sel_row_ana, "PB")
                            _csv_pe   = _csv_alan(sel_row_ana, "PE")
                            _csv_dy   = _csv_alan(sel_row_ana, "DY")
                            teknik_skor = _teknik_alt_skor(
                                _csv_rsi if _csv_rsi is not None else 50.0,
                                _csv_ret1m if _csv_ret1m is not None else 0.0,
                                _csv_vol if _csv_vol is not None else 30.0, **_skor_grubu(sel_row_ana))
                            fund_skor = _temel_alt_skor(_csv_pb, _csv_pe, _csv_dy)
                            # v2.0.7.107 (Bahri'nin talebi): hacim/DD ayari
                            # artik Teknik Skor'un icine katlaniyor - ayri,
                            # gorunmez bir katman olarak kalmiyor. Ayarin
                            # kendisi CSV'deayri saklanmadigindan, artik
                            # (Master Skor - Teknik - Temel) FARKI olarak
                            # geri turetiliyor - bu fark matematiksel olarak
                            # TAM OLARAK worker.py'nin uyguladigi hacim/DD
                            # ayarina esittir (bkz. ATATP dogrulamasi,
                            # 30 Temmuz 2026: 43+17=60, Master=65,
                            # fark=+5 = "Hacim: ARTIYOR (+5 skor)" rozetiyle
                            # birebir tutuyordu).
                            teknik_skor = teknik_skor + (combined - teknik_skor - fund_skor)
                        else:
                            teknik_skor = _teknik_alt_skor(d["rsi"], d["ret1m"], d["vol"], **_skor_grubu(sel_row_ana))
                            fund_skor = _temel_alt_skor(pb, pe, dy)
                            tech_with_fund = optima_score(d["rsi"], d["ret1m"], d["vol"], True, pb, pe, dy, **_skor_grubu(sel_row_ana))
                            _total_adj = d.get("total_adj", d.get("score_adj", 0))
                            teknik_skor = teknik_skor + _total_adj
                            combined = max(0, min(100, round(tech_with_fund + _total_adj, 1)))
                        final_lbl, final_cls = get_signal_row(sel_row_ana, combined, d["rsi"], d["trend"], d.get("ma20_oran"))
                        from kap_client import kaynak_notu
                        st.caption(f"Kaynak: {kaynak_notu(raw, _temel_k)}")
                        if _kpl_ana:
                            st.caption(_GIZLENDI_NOTU)
                        if kap_url: st.caption(f"[KAP Finansal Bilgiler Sayfasi]({kap_url})")
                        ka, kb = st.columns([2, 1])
                        with ka:
                            rows_html = "".join(
                                f"<tr><td>{k}</td><td><b>{v}</b></td></tr>"
                                for k, v in disp.items())
                            st.markdown(f'<table class="kap-table">{rows_html}</table>',
                                        unsafe_allow_html=True)
                        with kb:
                            clr = SIG_COLORS.get(final_cls, "#666")
                            st.markdown(f"""
                            <div class="ts-card">
                            <b>Skor Bilesimi</b><br><br>
                            {_skor_bilesim_ic_html(_kpl_ana, teknik_skor, fund_skor, 'Temettu')}
                            <hr style='border-color:#e0e8f4;margin:10px 0'>
                            <small style='color:#6c7a9c'>Master Skor</small><br>
                            <b style='font-size:30px;color:{clr}'>{combined}</b> <small>/100</small><br><br>
                            <span class="ts-sig {final_cls}">{final_lbl}</span>
                            </div>""", unsafe_allow_html=True)
                    except Exception as e:
                        st.warning(f"Temel analiz yuklenemedi: {e}")

        # v2.0.4.26: Gercek 3D pasta grafigi (once Plotly Pie + pull ile sahte
        # "3D-effect" deniyordu - aslinda duz/2D bir donut'tu, sadece dilimler
        # disari cekilmisti). Kullanicinin verdigi referans gorsele (parlak,
        # kalin kesitli, gercekten hacimli 3D pasta dilimleri) uygun olmasi
        # icin Plotly'nin native 3D pasta grafigi olmadigindan ozel bir SVG
        # ile elips govde + kenar/govde yuzeyleri (extrusion) cizilerek
        # gercek 3D dilim gorunumu elde edildi. Her dilim: ust yuz (aciklik
        # rengi), on/dis govde (koyu ton) ve iki radyal yan govde (orta ton)
        # olarak ayri path'lerle cizilir; arkadan one dogru z-sirasiyla
        # (sin(orta_aci) kucukten buyuge) cizilerek dogru ortusme saglanir.
        cat_sum=df_opt.groupby("Kategori")["Tutar (₺)"].sum().reset_index()
        n=len(cat_sum)
        colors=["#1b2a4a","#3b9eff","#00d4aa","#f4a300","#e74c3c",
                "#9b59b6","#2ecc71","#e67e22","#1abc9c","#e91e63"][:n]

        import math
        def _3d_pasta_ton(hex_renk, faktor):
            hex_renk = hex_renk.lstrip("#")
            r, g, b = int(hex_renk[0:2],16), int(hex_renk[2:4],16), int(hex_renk[4:6],16)
            if faktor >= 0:
                r, g, b = r+(255-r)*faktor, g+(255-g)*faktor, b+(255-b)*faktor
            else:
                r, g, b = r*(1+faktor), g*(1+faktor), b*(1+faktor)
            r, g, b = max(0,min(255,int(r))), max(0,min(255,int(g))), max(0,min(255,int(b)))
            return f"#{r:02x}{g:02x}{b:02x}"

        def _3d_pasta_nokta(cx, cy, rx, ry, aci_derece):
            a = math.radians(aci_derece)
            return cx + rx*math.cos(a), cy + ry*math.sin(a)

        def _3d_pasta_svg(etiketler, degerler, renkler, baslik="Kategori Dağılımı", genislik=700, yukseklik=410, baslangic_aci=-90.0):
            toplam = sum(degerler)
            cx0, cy0 = genislik*0.42, yukseklik*0.44
            rx, ry = genislik*0.235, yukseklik*0.265
            derinlik = ry*0.34
            # v2.0.4.43: Ayrik/patlatilmis dilim denemesinden (birkac
            # revizyon) vazgecildi - kullanici defalarca test etti, dilimin
            # ic kesit yuzeyi hicbir kalinlik degerinde dogru/dolu
            # gorunmedi ("vazo" hissi). Bitisik (explode'suz) tasarima geri
            # donuldu: tum dilimler ayni merkezi paylasiyor, aralarinda
            # bosluk/kesit yuzeyi hic olmadigi icin bu sorun yapisal olarak
            # ortaya cikamaz. Bu versiyon daha once kullanici tarafindan
            # onaylanmisti.

            acilar, basla = [], baslangic_aci
            for v in degerler:
                bit = basla + (v/toplam)*360.0
                acilar.append((basla, bit))
                basla = bit
            # v2.0.7.145 (Bahri'nin bulgusu, 18 Ağustos 2026): tek bir
            # kategori %100 olduğunda (ör. portföy tamamen TEFAS), bu
            # dilimin başlangıç açısı (-90°) ile bitiş açısı (270°) AYNI
            # NOKTAYA denk geliyordu (270° = -90°+360° aynı koordinat).
            # SVG standardına göre bir yayın başlangıç/bitiş noktaları
            # aynıysa o yay TAMAMEN ATLANIR (görünmez olur) - sadece
            # <text> etiketleri (başlık, "TEFAS", "%100,0") kalıyordu,
            # dilimin kendisi hiç çizilmiyordu. Düzeltme: herhangi bir
            # dilimin açısal genişliği 359,99°'yi geçemez - matematiksel
            # olarak görünmez fark ama SVG'nin "aynı nokta" kenar durumunu
            # kesin olarak önler.
            acilar = [(a0, min(a1, a0 + 359.99)) for (a0, a1) in acilar]

            dilimler = []
            for i, ((a0, a1), renk) in enumerate(zip(acilar, renkler)):
                orta = (a0+a1)/2.0
                dilimler.append(dict(i=i, a0=a0, a1=a1, orta=orta, renk=renk))

            sirali = sorted(dilimler, key=lambda w: math.sin(math.radians(w["orta"])))

            parcalar = [f'<svg viewBox="0 0 {genislik} {yukseklik}" width="100%" '
                        f'xmlns="http://www.w3.org/2000/svg" style="font-family:Segoe UI,Arial,sans-serif;">']
            parcalar.append(f'<text x="{genislik/2:.1f}" y="26" font-size="15" font-weight="700" fill="#1b2a4a" text-anchor="middle">{_html_esc(baslik)}</text>')

            for w in sirali:
                a0, a1, renk = w["a0"], w["a1"], w["renk"]
                buyuk_yay = 1 if (a1-a0) > 180 else 0
                ust_renk = _3d_pasta_ton(renk, 0.14)
                govde_renk = _3d_pasta_ton(renk, -0.34)

                p0 = _3d_pasta_nokta(cx0, cy0, rx, ry, a0)
                p1 = _3d_pasta_nokta(cx0, cy0, rx, ry, a1)
                p0a = (p0[0], p0[1]+derinlik)
                p1a = (p1[0], p1[1]+derinlik)

                govde_yolu = (f"M {p0[0]:.2f},{p0[1]:.2f} "
                              f"A {rx},{ry} 0 {buyuk_yay} 1 {p1[0]:.2f},{p1[1]:.2f} "
                              f"L {p1a[0]:.2f},{p1a[1]:.2f} "
                              f"A {rx},{ry} 0 {buyuk_yay} 0 {p0a[0]:.2f},{p0a[1]:.2f} Z")
                parcalar.append(f'<path d="{govde_yolu}" fill="{govde_renk}"/>')

                ust_yolu = (f"M {cx0:.2f},{cy0:.2f} L {p0[0]:.2f},{p0[1]:.2f} "
                            f"A {rx},{ry} 0 {buyuk_yay} 1 {p1[0]:.2f},{p1[1]:.2f} Z")
                parcalar.append(f'<path d="{ust_yolu}" fill="{ust_renk}" stroke="#ffffff" stroke-width="1.5">'
                                 f'<title>{etiketler[w["i"]]}: %{fmt_tr(degerler[w["i"]]/toplam*100,1)}</title></path>')


            # v2.0.7.147 (Bahri'nin bulgusu, 18 Ağustos 2026 — Optima Skor
            # Bileşimi'nde 6 dilim olunca komşu küçük dilimlerin etiketleri
            # üst üste biniyordu, ör. "Temettü Verimi %0,0" ile "PD/DD
            # %6,0"): sabit yarıçaplı etiket yerleşimi, açısal olarak
            # birbirine YAKIN dilimlerde (özellikle küçük/komşu dilimler)
            # çakışmaya açıktı - Kategori Dağılımı'nda nadiren sorun
            # olmuyordu çünkü orada genelde 2-3, az sayıda ve büyük dilim
            # var. Bu artık DEĞERLERDEN BAĞIMSIZ, sağlam bir sistem: açıya
            # göre sıralanmış etiketler arasında 28°'den DAR açısal boşluk
            # varsa "sıkışık" sayılır ve bu etiket bir sonraki (daha uzak)
            # yarıçap kademesine itilir - kademeler dönüşümlü olarak
            # yakın/uzak arasında geçiş yapar, kaç dilim/hangi değerler
            # olursa olsun otomatik uyum sağlar. Uzak kademedeki etiketler
            # için dilime geri bağlayan ince bir çizgi eklendi, hangi
            # dilime ait olduğu belirsiz kalmasın diye.
            _sirali_acilar = sorted(dilimler, key=lambda w: w["orta"] % 360)
            _esik_derece = 28.0
            _kademe_haritasi, _son_aci_kademe, _kademe_simdi = {}, None, 0
            for w in _sirali_acilar:
                _bu_aci = w["orta"] % 360
                if _son_aci_kademe is not None and (_bu_aci - _son_aci_kademe) % 360 < _esik_derece:
                    _kademe_simdi = (_kademe_simdi + 1) % 2
                else:
                    _kademe_simdi = 0
                _kademe_haritasi[w["i"]] = _kademe_simdi
                _son_aci_kademe = _bu_aci

            for w in dilimler:
                rad = math.radians(w["orta"])
                # v2.0.4.31: On/alt (front-facing, sin(orta)>0) dilimlerin

                # etiketleri pastanin govdesiyle cakisiyordu, cunku o
                # bolgede govde derinlik kadar daha asagiya taşiyor ama
                # eski formul sabit bir miktar YUKARI cekiyordu (tam ters
                # yönde). Şimdi on tarafa dogru orantili ek boşluk ekleniyor.
                _kademe_bu = _kademe_haritasi.get(w["i"], 0)
                _yaricap_carpani = 1.30 + _kademe_bu * 0.26
                lx = cx0 + math.cos(rad)*(rx*_yaricap_carpani)
                ly = cy0 + math.sin(rad)*(ry*_yaricap_carpani) + derinlik*max(0.0, math.sin(rad))*1.3
                yuzde = degerler[w["i"]]/toplam*100
                hiza = "start" if math.cos(rad) >= 0 else "end"
                if _kademe_bu > 0:
                    _bag_x0 = cx0 + math.cos(rad)*(rx*1.02)
                    _bag_y0 = cy0 + math.sin(rad)*(ry*1.02) + derinlik*max(0.0, math.sin(rad))*1.3
                    parcalar.append(f'<line x1="{_bag_x0:.1f}" y1="{_bag_y0:.1f}" x2="{lx:.1f}" y2="{ly-4:.1f}" '
                                     f'stroke="#b7c3d9" stroke-width="1"/>')
                parcalar.append(f'<text x="{lx:.1f}" y="{ly:.1f}" font-size="12.5" fill="#1b2a4a" '
                                 f'text-anchor="{hiza}" font-weight="600">{_html_esc(etiketler[w["i"]])}</text>')
                parcalar.append(f'<text x="{lx:.1f}" y="{ly+15:.1f}" font-size="11.5" fill="#5a6a8a" '
                                 f'text-anchor="{hiza}">%{fmt_tr(yuzde,1)}</text>')

            parcalar.append("</svg>")
            return "".join(parcalar)

        import html as _html_mod
        _html_esc = _html_mod.escape

        # v2.0.7.146 (Bahri'nin talebi, 18 Ağustos 2026): "Optima skor
        # bileşimi pasta grafiğini herhangi bir varlığa tıklanmadan,
        # Kategori Dağılımı ile yan yana görmek istiyorum" - önerilen
        # SEPETTEKİ TÜM varlıkların skor bileşimini (Tutar'a göre
        # ağırlıklı ortalama), Kategori Dağılımı ile AYNI 3D SVG
        # tarzında, yan yana gösteriyor. Tek bir varlığa tıklamaya HİÇ
        # gerek yok - "neden bu sepeti önerdik" sorusunun toplu cevabı.
        _agirlikli_bilesim = {}
        _toplam_agirlik_bilesim = 0.0
        for _, _or in df_opt.iterrows():
            _tkr_o = _or.get("Ticker")
            _agirlik_o = float(_or.get("Tutar (₺)", 0) or 0)
            if _agirlik_o <= 0:
                continue
            _match_o = df_uni[df_uni["Ticker"] == _tkr_o]
            if _match_o.empty:
                continue
            _row_o = _match_o.iloc[0]
            _pb_o, _pe_o, _dy_o = _row_o.get("PB"), _row_o.get("PE"), _row_o.get("DY")
            _has_fund_o = any(
                v is not None and str(v) != "nan" and float(v or 0) > 0
                for v in (_pb_o, _pe_o, _dy_o))
            _parcalar_o = optima_score_breakdown(
                float(_or.get("RSI", 50) or 50), float(_or.get("1A Getiri %", 0) or 0),
                vol=float(_row_o.get("Vol", 30) or 30), has_fundamental=_has_fund_o,
                pb=_pb_o, pe=_pe_o, dy=_dy_o, **_skor_grubu(_row_o))
            _toplam_agirlik_bilesim += _agirlik_o
            for _k_o, _v_o in _parcalar_o.items():
                _agirlikli_bilesim[_k_o] = _agirlikli_bilesim.get(_k_o, 0.0) + _v_o * _agirlik_o

        _kg_col, _sk_col = st.columns(2)
        with _kg_col:
            st.markdown(_3d_pasta_svg(cat_sum["Kategori"].tolist(),
                                        cat_sum["Tutar (₺)"].tolist(),
                                        colors, baslik="Kategori Dağılımı"), unsafe_allow_html=True)
        with _sk_col:
            # v2.0.7.147 (Bahri'nin bulgusu): sıfıra yuvarlanan bileşenler
            # (ör. "Temettü Verimi %0,0") sıfır genişlikte bir dilim
            # yaratıp komşusuyla aynı noktada çakışıyordu (tek varlık
            # pasta grafiğindeki %100 hatasıyla AYNI kök sınıf) - artık
            # 0'a yuvarlanan bileşenler grafiğe hiç dahil edilmiyor.
            _bilesim_ham = {k: v / _toplam_agirlik_bilesim for k, v in _agirlikli_bilesim.items()} \
                if _toplam_agirlik_bilesim > 0 else {}
            _bilesim_ham = {k: v for k, v in _bilesim_ham.items() if round(v, 1) > 0}
            if _bilesim_ham:
                _bilesim_etiket = list(_bilesim_ham.keys())
                _bilesim_deger = [round(v, 1) for v in _bilesim_ham.values()]
                _bilesim_renk_harita = {
                    "RSI Bölgesi": "#1d4ed8", "Momentum": "#15803d", "Volatilite": "#b45309",
                    "F/K": "#7e22ce", "PD/DD": "#a21caf", "Temettü Verimi": "#0e7490",
                }
                _bilesim_renkler = [_bilesim_renk_harita.get(k, "#6b7280") for k in _bilesim_etiket]
                st.markdown(_3d_pasta_svg(_bilesim_etiket, _bilesim_deger, _bilesim_renkler,
                                            baslik="Bütçe Sepetinin Optima Skor Bileşimi",
                                            baslangic_aci=-180.0),
                           unsafe_allow_html=True)
            else:
                st.caption("Skor bileşimi için yeterli veri yok.")

        # v2.0.7.293 (12 Eylul 2026, Bahri'nin bulgusu - "grafikteki
        # oranlar (orn. RSI %36,8) ile yazidaki agirliklar (RSI %25)
        # celisiyor gibi gorunuyor"): Bu bir HATA DEGIL - iki FARKLI
        # olcum. %25/%35/15/25 FORMULUN YAPISAL agirliklaridir (SABIT,
        # hep aynidir). Pasta grafigindeki % ise bu SEPETTEKI varliklarin
        # HER bilesende NE KADAR PUAN KAZANDIGINI (mumkun olan maksimuma
        # gore) yansitir - orn. RSI'nin agirligi sabit %25 olsa da, eger
        # sepetteki varliklar RSI'de COK IYI puan alip Volatilite'de
        # DAHA AZ iyi puan aldiysa, RSI'nin KAZANILAN TOPLAM PUANA
        # (payi) katkisi %25'ten YUKSEK gorunur - bu VERIYE BAGLI, veri
        # her degistiginde bu oranlar da degisir. Asagidaki not artik bu
        # ayrimi acikca belirtiyor.
        st.caption(
            "**Optima Skoru** sepetteki varlıkların genel durumunu ve uyarılarını özetler; Trend-Risk "
            "stratejisinde varlıkları seçen o değildir (seçim Trend-Risk sırasıyla yapılır). "
            "**Optima Skoru bileşenleri (sabit formül ağırlıkları):** "
            "RSI Bölgesi (%25) + Momentum/Getiri (%35) + Volatilite "
            "(%15) + Temel Analiz (%25). Temel Analiz kendi içinde "
            "varlık türüne göre F/K (Fiyat/Kazanç), PD/DD (Piyasa "
            "Değeri/Defter Değeri) ve Temettü Verimi bileşenlerinden "
            "oluşur. **Bu ağırlıklar HER ZAMAN sabittir** — formülün "
            "kendisi değişmez."
        )
        st.caption(
            "**Pasta grafiğindeki yüzdeler ise FARKLI bir şeyi gösterir:** "
            "bu sepetteki varlıkların her bileşende GERÇEKTE ne kadar "
            "puan kazandığını (mümkün olan maksimuma göre) yansıtır. "
            "Örneğin RSI'nin ağırlığı sabit %25 olsa da, sepetteki "
            "varlıklar RSI'de görece güçlü, Volatilite'de görece zayıf "
            "puan aldıysa, RSI'nin KAZANILAN toplam puana katkısı "
            "%25'in ÜZERİNDE görünebilir — bu bir hata değil, sepetin "
            "gerçek performans dağılımını yansıtır ve varlıklar/piyasa "
            "değiştikçe bu oranlar da değişir. Pasta grafiği ayrıca "
            "SADECE bu sepette gerçekten payı olan (sıfıra "
            "yuvarlanmayan) bileşenleri gösterir - bir bileşenin "
            "grafikte görünmemesi, o bileşenin formülden çıkarıldığı "
            "anlamına gelmez, sadece sepetteki varlıkların o bileşene "
            "(örn. temettü ödemeyen varlıklar) katkısının olmadığı "
            "anlamına gelir."
        )

# ══════════════════════════════════════════════════════════════
# PORTFÖYÜM
# ══════════════════════════════════════════════════════════════
elif page=="Portföyüm":
    st.title("Portföyüm")
    portfolio = load_portfolio()

    # ── v1.9.11 - Birim Türü için akıllı default (UX iyileştirmesi) ──────────
    # Kullanici yeni varlik eklerken Birim Türünü kategoriden mantikli bir
    # baslangic degeriyle gosterir. Kullanici yine de manuel degistirebilir.
    def _default_unit_for(ticker: str, kategori: str) -> str:
        k = (kategori or "").upper()
        t = (ticker or "").upper()
        if k == "BIST":
            return "Lot"
        if k == "MADEN":
            # Gram-bazli kiymetli madenler
            if t in {"ALTIN_TRY", "GUMUS_TRY", "PLATIN_TRY"}:
                return "Gram"
            # Sikkeler ve diger madenler (Bakir vb.) -> Adet
            return "Adet"
        # v2.0.7.113 (Bahri'nin bulgusu, ILU fon ornegi, 31 Temmuz 2026):
        # TEFAS fonlari "Adet" degil "Pay" birimiyle islem gorur (TEFAS'ta
        # katilma payi denir). Onceden "Adet" varsayilandi - yanlisti.
        if k == "TEFAS":
            return "Pay"
        # v2.0.7.446: doviz kurunun birimi kendi para birimi (USDTRY -> USD)
        if k == "DOVIZ":
            from bicim import doviz_birimi as _doviz_birimi
            return _doviz_birimi(t) or "Adet"
        # KRIPTO ve digerleri -> Adet
        return "Adet"

    def _birim_sec(etiket: str, varsayilan: str, key: str) -> str:
        """v2.0.7.446: birim listeden secilir; listede yoksa 'Elle gir...' ile yazilir (en fazla 12 karakter).
        Kayitli/varsayilan birim listede yoksa basa eklenir (duzeltme formu onu 'Adet'e cevirmesin)."""
        from bicim import birim_secenekleri, birim_temizle, ELLE_GIR
        _ops = birim_secenekleri(varsayilan)
        _v = birim_temizle(varsayilan)
        _idx = _ops.index(_v) if _v in _ops else 0
        _sec = st.selectbox(etiket, _ops, index=_idx, key=key)
        if _sec == ELLE_GIR:
            _yaz = birim_temizle(st.text_input("Birim adı", key=f"{key}_elle", max_chars=12,
                                               placeholder="Örn: USD"))
            return _yaz or "Adet"
        return _sec

    # ── Yeni Pozisyon Ekle ──────────────────────────────────────
    with st.expander("Yeni Pozisyon Ekle", expanded=not portfolio):
        if df_uni.empty:
            st.warning("`python worker.py` ile veriyi önce oluşturun.")
        else:
            df_uni_copy = df_uni.copy()
            df_uni_copy["_label"] = df_uni_copy["Ticker"] + " — " + df_uni_copy["Ad"].astype(str).str[:50]
            labels       = df_uni_copy["_label"].tolist()
            tickers_list = df_uni_copy["Ticker"].tolist()
            cats_list    = df_uni_copy["Kategori"].tolist()
            sel_label = st.selectbox("Varlık", labels, index=None,
                                     placeholder="Varlık ara veya seç...",
                                     key="pf_varlik_sel")
            if sel_label is None:
                st.caption("Eklemek istediğiniz varlığı yukarıdan seçin.")
            else:
                idx_sel   = labels.index(sel_label)
                pt        = tickers_list[idx_sel]
                pt_cat    = cats_list[idx_sel]
                _pm       = df_uni[df_uni["Ticker"] == pt]
                auto_price = float(_pm["Son_Fiyat"].iloc[0]) if not _pm.empty and float(_pm["Son_Fiyat"].iloc[0]) > 0 else 0.0
                f_c1, f_c2, f_c3, f_c4 = st.columns([1.2, 0.9, 0.8, 1.2])
                with f_c1:
                    import datetime as _dt
                    satin_tarih = st.date_input("Satın Alma Tarihi", value=_dt.date.today(),
                                                key="pf_tarih", format="DD.MM.YYYY")
                with f_c2:
                    pa_str = st.text_input("Birim (miktar)", value="1", key="pf_adet",
                                           placeholder="Örn: 5,06")
                    try:    pa = parse_tr(pa_str)
                    except: pa = 0.0
                with f_c3:
                    # v1.9.11 - Otomatik Birim Turu (UX)
                    # Default kategoriye gore (BIST->Lot, MADEN gram->Gram, vs).
                    # Key ticker'a baglandigi icin yeni varlik secildikce dropdown
                    # uygun default'a doner. Kullanici manuel de degistirebilir.
                    # v2.0.7.446: listede olmayan birim "Elle gir..." ile yazilir
                    unit_type = _birim_sec("Birim Türü", _default_unit_for(pt, pt_cat), key=f"pf_unit_{pt}")
                with f_c4:
                    _ph = fmt_tr(auto_price,4) if auto_price>0 else "Örn: 6.277,08"
                    pm_str = st.text_input("Alış Fiyatı (birim, TL)", value="",
                                           key="pf_maliyet", placeholder=_ph)
                    try:    pm = parse_tr(pm_str) if pm_str.strip() else auto_price
                    except: pm = auto_price
                if auto_price>0 and pa>0:
                    st.caption(f"Güncel piyasa fiyatı: {fmt_tr(auto_price,4)} TL"
                               f"  |  Tahmini toplam: {fmt_tr(pa*auto_price)} TL")
                pf_note = st.text_input("Not (isteğe bağlı)", key="pf_not",
                                        placeholder="Örn: İlk alım, uzun vadeli")
                if st.button("EKLE", width='stretch', key="pf_ekle"):
                    if pa > 0:
                        # v2.0.7.460 (Bahri): satis parasi gelmeden / nakit olmadan alim yapilamaz; nakit
                        # yetmiyorsa sistem sorar (ek sermaye mi, yine de kaydet mi, vazgec mi).
                        _alim = {"pt": pt, "pa": pa, "pm": pm, "kat": pt_cat, "not": pf_note,
                                 "tarih": satin_tarih.strftime("%Y-%m-%d"), "birim": unit_type}
                        try:
                            from portfolio_ledger import get_cash_balance, alim_nakit_kontrolu
                            _kont = alim_nakit_kontrolu(pa * pm, get_cash_balance(_cur_user["id"],
                                                                                   portfolio_rows=portfolio))
                        except Exception:
                            _kont = {"eksik": 0}
                        if _kont.get("eksik", 0) > 0.005:
                            st.session_state["pf_bekleyen_alim"] = {**_alim, **_kont}
                            st.rerun()
                        add_portfolio_item(pt, pa, pm, asset_type=pt_cat, note=pf_note,
                                           purchase_date=_alim["tarih"], unit_type=unit_type)
                        st.success(f"{pt} eklendi — {fmt_tr(pa,4)} {unit_type} @ {fmt_tr(pm,4)} TL")
                        st.rerun()
                    else:
                        st.warning("Birim 0'dan büyük olmalı.")

            # v2.0.7.460: nakit yetmeyen alim icin onay adimi
            _ba = st.session_state.get("pf_bekleyen_alim")
            if _ba:
                _metin = (f"**{_ba['pt']}** alımı **{fmt_tr(_ba['tutar'])} ₺** tutuyor; kullanılabilir nakit "
                          f"**{fmt_tr(_ba['kullanilabilir'])} ₺**")
                if _ba.get("bekleyen", 0) > 0:
                    _metin += f" (ayrıca valörde bekleyen satış parası **{fmt_tr(_ba['bekleyen'])} ₺**)"
                _metin += f". Eksik: **{fmt_tr(_ba['eksik'])} ₺**"
                if _ba.get("kullanilabilir", 0) < 0:
                    _metin += " (nakit bakiyenin mevcut eksisi dahil)"
                _metin += "."
                if _ba.get("bekleyen", 0) > 0 and _ba.get("sermaye_eksigi", 0) <= 0.005:
                    _metin += (" Bekleyen satış parası hesaba geçince alım karşılanıyor; gerçekte bu alım o "
                               "tarihe kadar yapılamaz. Alış tarihini paranın hesaba geçtiği güne göre girin.")
                st.warning(_metin)
                _ek = _ba.get("sermaye_eksigi", 0) if _ba.get("bekleyen", 0) > 0 else _ba["eksik"]
                _b1, _b2, _b3 = st.columns(3)
                with _b1:
                    if _ek > 0.005 and st.button(f"Eksik {fmt_tr(_ek)} ₺'yi para yatırma olarak kaydet ve ekle",
                                                 key="pf_alim_sermaye", width='stretch'):
                        from portfolio_ledger import add_capital_tx
                        _r = add_capital_tx(_cur_user["id"], "DEPOSIT", _ek, _ba["tarih"],
                                            f"{_ba['pt']} alımı için ek sermaye")
                        if _r["basari"]:
                            add_portfolio_item(_ba["pt"], _ba["pa"], _ba["pm"], asset_type=_ba["kat"],
                                               note=_ba["not"], purchase_date=_ba["tarih"], unit_type=_ba["birim"])
                            st.session_state.pop("pf_bekleyen_alim", None)
                            st.success(f"{fmt_tr(_ek)} ₺ para yatırma ve {_ba['pt']} alımı kaydedildi.")
                            st.rerun()
                        else:
                            st.error(_r["hata"])
                with _b2:
                    if st.button("Sermaye kaydetmeden ekle", key="pf_alim_zorla", width='stretch'):
                        add_portfolio_item(_ba["pt"], _ba["pa"], _ba["pm"], asset_type=_ba["kat"],
                                           note=_ba["not"], purchase_date=_ba["tarih"], unit_type=_ba["birim"])
                        st.session_state.pop("pf_bekleyen_alim", None)
                        st.success(f"{_ba['pt']} eklendi (nakit bakiye eksiye düşebilir).")
                        st.rerun()
                with _b3:
                    if st.button("Vazgeç", key="pf_alim_vazgec", width='stretch'):
                        st.session_state.pop("pf_bekleyen_alim", None)
                        st.rerun()

    if not portfolio:
        st.info("Henüz pozisyon yok. Yukarıdan ekleyebilirsin.")
        _render_sermaye_nakit_ozeti(_cur_user, portfolio, 0.0)
        _render_gerceklesmis_kar_zarar(_cur_user)
        st.stop()

    import datetime as _dt, pandas as _pd

    # ── Portföy Varlıkları Tablosu ───────────────────────────────
    st.divider()
    st.subheader("Portföy Varlıkları Tablosu")

    # v1.6.1: Portfoy degerleme icin Harem alis fiyati (kullanicinin satinca alacagi)
    # Sadece 4 ana metal (gram-altin/gumus/platin, ons-altin TL) icin Harem-spesifik;
    # diger varliklarda Son_Fiyat (canlidoviz mid / yfinance last) kullanilir.
    _pf_tickers = [pos["ticker"] for pos in portfolio]

    # v2.0.4.50: Portfoydeki BIST hisselerini seans saatlerinde canli
    # yenile. refresh_bist_selective() zaten yazilmis ama hic
    # cagrilmiyordu - kucuk ticker sayisinda (portfoy tipik olarak
    # birkac hisse) hizli ve guvenli (1-50 ticker = 1-5sn).
    if _bist_seans_acik():
        _pf_bist_tickers = [
            t for t in _pf_tickers
            if not df_uni.loc[df_uni["Ticker"] == t, "Kategori"].empty
            and df_uni.loc[df_uni["Ticker"] == t, "Kategori"].iloc[0] == "BIST"
        ]
        if _pf_bist_tickers:
            df_uni = _ld_refresh_bist_sel(df_uni, _pf_bist_tickers)

    _satis_fiyatlari = _ld_portfolio_prices(df_uni, _pf_tickers)

    # Tablo verisi
    _pf_rows = []
    _tr_cache_pf = {}   # v2.0.7.464: kategori -> {ticker: Trend-Risk puani}
    _id_map  = {}
    for pos in portfolio:
        _tkr  = pos["ticker"]
        _adet = float(pos["quantity"])
        _alis = float(pos["avg_cost"])
        _unit = pos.get("unit_type","Adet") or "Adet"
        _traw = pos.get("purchase_date","")
        _tg   = (_dt.datetime.strptime(_traw,"%Y-%m-%d").strftime("%d.%m.%Y")
                 if _traw and len(_traw)==10 else _traw or "—")
        _match  = df_uni[df_uni["Ticker"]==_tkr]
        # Once Harem alis (varsa), yoksa Son_Fiyat'a duser
        _guncel = _satis_fiyatlari.get(_tkr, 0.0)
        if _guncel <= 0 and not _match.empty:
            _try = float(_match["Son_Fiyat"].iloc[0])
            _guncel = _try if _try > 0 else 0.0
        if not _match.empty:
            _row = _match.iloc[0]
            def _sf(v,d):
                try: fv=float(v); return d if _pd.isna(fv) else fv
                except: return d
            # v2.0.5.1: Skorun tek kaynagi Firsat Radari destekli Optima_Skor
            # (load_universe overlay) - tablo/Top5/Detay ile birebir ayni.
            _rs_pf = _row.get("Optima_Skor")
            _skor = float(_rs_pf) if (_rs_pf is not None and not _pd.isna(_rs_pf)) else live_optima_score(_row)
        else:
            _skor = 0.0
        _toplam = _adet * _guncel
        _kz_pct = round(((_guncel/_alis-1)*100) if _alis>0 else 0.0, 2)

        # v2.0.7.336 (2 Ekim 2026, Bahri'nin bulgusu - CVL/BAG icin tablo
        # "TUT" derken hemen altindaki Detay paneli AYNI varlik icin
        # "NET SAT" gosteriyordu, skor ikisinde de 0.0 oldugu halde):
        # KOK NEDEN - bu satir "hizli yontem" (Ret1M isaretine bakan kaba
        # bir tahmin) kullaniyordu, Detay paneli ise enrich()'in MA20
        # bazli DAHA HASSAS trend hesabini kullaniyordu - ikisi FARKLI
        # mantik oldugundan sinirda kalan varliklarda CELISEBILIYORLARDI
        # (CVL'de tam olarak bu oldu: Ret1M pozitifti ama MA20-bazli
        # yontem DUSUS diyordu). Portföyüm tablosu, buyuk evren
        # tablolarinin (Ana Sayfa/Kategori, 1000+ satir) aksine HER ZAMAN
        # kucuktur (kullanicinin sahip oldugu varlik sayisi kadar) - bu
        # yuzden performans endisesi olmadan, Detay paneliyle TUTARLI
        # tek bir kaynak (enrich()) kullanilabilir. Artik tablo da
        # enrich()'in hesapladigi AYNI hassas trend'i kullaniyor - bu
        # ikisi arasinda celiski bir daha OLMAYACAK.
        if not _match.empty:
            try:
                _d_pf_sinyal = enrich(_row, "3mo")
                _trend_v = _d_pf_sinyal["trend"]
                _rsi_v = _d_pf_sinyal["rsi"]
                _m20_v = _d_pf_sinyal.get("ma20_oran")   # v2.0.7.444
            except Exception:
                # enrich() basarisiz olursa (orn. gecici veri kaynagi
                # sorunu), eski hizli yonteme duser - tablo hic bos
                # kalmaz.
                _rsi_v = _sf(_row.get("RSI"), 50.0)
                _ret1m_v = _sf(_row.get("Ret1M"), 0.0)
                _trend_v = "YUKSELIS" if _ret1m_v >= 0 else "DUSUS"
                _m20_v = None
            _sig_lbl, _ = get_signal_row(_row, _skor, _rsi_v, _trend_v, _m20_v)
        else:
            _sig_lbl = "—"

        _id_map[_tkr + "_" + str(pos["id"])] = pos["id"]
        _kz_tl = _toplam - (_adet * _alis)
        # v2.0.7.464 (Bahri): Optima'nin yanina Trend-Risk puani (Ana Sayfa ile ayni fonksiyon; yalniz uygun adaylarda)
        _kat_pf = pos.get("asset_type", "BIST") or "BIST"
        if _kat_pf not in _tr_cache_pf:
            try:
                from portfoy_optimizasyon import trend_risk_puanlari as _trp_f
                _tr_cache_pf[_kat_pf] = _trp_f(df_uni, _kat_pf)
            except Exception:
                _tr_cache_pf[_kat_pf] = {}
        _tr_v = _tr_cache_pf[_kat_pf].get(str(_tkr))
        _pf_rows.append({
            "Ticker":       _tkr,
            "Tarih":        _tg,
            "Miktar":       _adet,
            "Birim":        _unit,
            "Alış":         _alis,
            "Güncel":       _guncel,
            "Toplam":       _toplam,
            "K/Z":          round(_kz_tl, 2),
            "K/Z %":        _kz_pct,
            "Skor":         _skor,
            "Trend-Risk":   _tr_v,
            "Sinyal":       _sig_lbl,
            "_id":          pos["id"],
            "_asset_type":  pos.get("asset_type","BIST") or "BIST",
            "_purchase_date_raw": _traw,
        })

    import pandas as _pd2
    df_pf = _pd2.DataFrame(_pf_rows)
    df_show = df_pf.drop(columns=["_id", "_asset_type", "_purchase_date_raw"])

    # v2.0.7.58 - KRITIK DUZELTME (Bahri'nin bulgusu): bu tablo NumberColumn
    # format="%.4f" gibi INGILIZCE (nokta ondalik) format string'leri
    # kullaniyordu - K/Z/Sinyal renklendirmesi eklenmisti ama sayilarin
    # kendisi hic Turkce'ye cevrilmemisti. Artik tum sayisal sutunlar
    # Turkce bicimli METIN olarak gosteriliyor (once eski _fmt_tr_isaretli
    # ile +/- isareti korunuyor - K/Z ve K/Z % onceden "%+.2f" kullaniyordu).
    def _fmt_tr_isaretli(x, ondalik=2, yuzde=False):
        try:
            xf = float(x)
        except (TypeError, ValueError):
            return str(x)
        taban = fmt_tr(abs(xf), ondalik)
        isaret = "+" if xf > 0 else ("-" if xf < 0 else "")
        return f"{isaret}{taban}{'%' if yuzde else ''}"

    # v2.0.7.443: cok kucuk miktar (BTC 0,0024) ve buyuk fiyat (BTC 4.067.140) icin uyarlanir ondalik (bicim.py)
    from bicim import miktar_tr as _miktar_tr, fiyat_tr as _fiyat_tr
    df_show["Miktar"] = df_show["Miktar"].apply(_miktar_tr)
    df_show["Alış"]   = df_show["Alış"].apply(_fiyat_tr)
    df_show["Güncel"] = df_show["Güncel"].apply(_fiyat_tr)
    df_show["Toplam"] = df_show["Toplam"].apply(lambda v: fmt_tr(v, 2))
    df_show["K/Z"]    = df_show["K/Z"].apply(lambda v: _fmt_tr_isaretli(v, 2))
    df_show["K/Z %"]  = df_show["K/Z %"].apply(lambda v: _fmt_tr_isaretli(v, 2, yuzde=True))
    df_show["Skor"]   = df_show["Skor"].apply(lambda v: fmt_tr(v, 1))
    df_show["Trend-Risk"] = df_show["Trend-Risk"].apply(
        lambda v: fmt_tr(v, 1) if v is not None and v == v else "")   # v2.0.7.464: uygun aday degilse bos

    # v2.0.7.30 - K/Z ve K/Z % sutunlarina pozitif/negatif renk kodlamasi
    # (Bahri'nin talebi): pozitif yesil, negatif kirmizi. st.dataframe bir
    # pandas Styler kabul eder, column_config ile birlikte calisir.
    def _kz_renk(v):
        # v2.0.7.58 - Deger artik Turkce bicimli STRING ("+1.234,56" gibi) -
        # renk tespiti icin virgul/nokta cevrilip float'a donduruluyor.
        try:
            temiz = str(v).replace(".", "").replace(",", ".").replace("%", "").replace("+", "")
            vv = float(temiz)
        except (TypeError, ValueError):
            return "text-align: right;"
        if vv > 0:
            return "color: #1b8a4a; font-weight: 600; text-align: right;"
        elif vv < 0:
            return "color: #c0392b; font-weight: 600; text-align: right;"
        return "text-align: right;"

    def _sayi_saga_yasla(v):
        return "text-align: right;"

    # v2.0.7.31 - Sinyal renklendirmesi icin ortak _sinyal_renk_stil()
    # fonksiyonu kullanilir (bkz. clickable_table yakinindaki tanim) -
    # Ana Sayfa/BIST/TEFAS ile tutarli olsun diye kod tekrari yapilmadi.
    try:
        df_show_styled = df_show.style.map(_kz_renk, subset=["K/Z", "K/Z %"]) \
                                       .map(_sinyal_renk_stil, subset=["Sinyal"]) \
                                       .map(_sayi_saga_yasla, subset=["Miktar", "Alış", "Güncel", "Toplam", "Skor", "Trend-Risk"])
    except AttributeError:
        # eski pandas surumlerinde .map yok, .applymap kullan
        df_show_styled = df_show.style.applymap(_kz_renk, subset=["K/Z", "K/Z %"]) \
                                       .applymap(_sinyal_renk_stil, subset=["Sinyal"]) \
                                       .applymap(_sayi_saga_yasla, subset=["Miktar", "Alış", "Güncel", "Toplam", "Skor", "Trend-Risk"])

    # st.dataframe — Daraltilmis sutunlar + Sinyal eklendi
    _event = st.dataframe(
        df_show_styled,
        width='stretch',
        hide_index=True,
        on_select="rerun",
        selection_mode="multi-row",
        column_config={
            # v2.0.7.61 - Bahri'nin talebi: artik KESIN PIKSEL genislikleri
            # kullaniliyor (Streamlit'in "small"=75px/"medium"=200px/
            # "large"=400px varsayilanlarindan yuzdelik hesaplandi):
            # Ticker +%5, Miktar +%10, Birim -%10, Sinyal -%40. Ayrica
            # CSS hack'i yerine GERCEK alignment parametresi kullanildi
            # (daha guvenilir, Styler CSS destegine bagimli degil).
            "Ticker": st.column_config.TextColumn(width=79),
            "Tarih":  st.column_config.TextColumn(width="small"),
            "Miktar": st.column_config.TextColumn(width=64, alignment="right"),
            "Birim":  st.column_config.TextColumn(width=54),
            # v2.0.7.443: BTC gibi milyonluk fiyatlar (4.067.140,00) sigsin diye 92 piksel
            "Alış":   st.column_config.TextColumn(width=92, alignment="right", help="Alış fiyatı (TL)"),
            "Güncel": st.column_config.TextColumn(width=92, alignment="right", help="Güncel piyasa fiyatı (TL)"),
            "Toplam": st.column_config.TextColumn(width="small", alignment="right", help="Pozisyon toplam değeri (TL)"),
            "K/Z":    st.column_config.TextColumn(width="small", alignment="right", help="Kâr/Zarar (TL) — Toplam − Alış maliyeti"),
            "K/Z %":  st.column_config.TextColumn(width="small", alignment="right", help="Kâr/Zarar yüzdesi"),
            # v2.0.7.464 (Bahri): basliklar "Optima" ve "Trend-Risk"; Sinyal ortali (v2.0.7.453 karari bu tabloya da)
            "Skor":   st.column_config.TextColumn(
                "Optima", width="small", alignment="right",
                help="Optima Skoru (0-100): varlığın genel durumu ve uyarıları; seçimi/sinyali belirlemez."),
            "Trend-Risk": st.column_config.TextColumn(
                "Trend-Risk", width="small", alignment="right",
                help="Trend-Risk Puanı: kategorisindeki uygun adaylar içinde risk başına 3 aylık getiri sırası "
                     "(en iyi 100). Boşsa varlık şu an Trend-Risk'e uygun değil (AL sinyalinde değil)."),
            "Sinyal": st.column_config.TextColumn(
                width=120, alignment="center",
                help="AL / SAT / TUT (Trend-Risk kuralı). Detay için satırı seçin."),
        }
    )

    # Toplam satırı — v2.0.7.28 (Bahri'nin talebi): Onceki versiyonda
    # "TOPLAM PORTFOY DEGERI" etiketi AYNI satirda soldan yer kapladigi
    # icin butun rakam satiri saga kayiyor, sutun agirliklari dogru olsa
    # bile hizalama tutmuyordu. Cozum: etiket AYRI bir ust satira alindi,
    # rakam satiri artik tablonun sol kenariyla AYNI noktadan basliyor -
    # boylece sutun agirliklari gercekten karsilik gelen sutunlarin
    # ALTINA denk geliyor (native dataframe oldugu icin yine de piksel
    # piksel garanti degil, ama onceki halden cok daha yakin).
    # v2.0.7.61 - DUZELTME (Bahri'nin talebi): etiket tekrar ayni satira,
    # rakamlarla YAN YANA getirildi. Onceki (v2.0.7.28) endise - etiketin
    # sutun hizalamasini bozmasi - ilk uc BOS sutunu (checkbox spaceri +
    # Ticker + Tarih, toplam agirlik 2.45) TEK bir sola-yasli etiket
    # kutusuna birlestirerek cozuldu - geri kalan sutunlarin (Miktar,
    # Birim, Alis, Guncel, Toplam, KZ) hizalamasi/agirligi DEGISMEDI.
    _total_val = df_pf["Toplam"].sum()
    _total_kz  = round((df_pf["Toplam"] - df_pf["Miktar"]*df_pf["Alış"]).sum(), 2)
    # v2.0.7.122 (Bahri'nin talebi, 31 Temmuz 2026): Toplam K/Z %'yi de
    # footer'a ekliyoruz. DIKKAT: bu, satirlardaki K/Z %'lerin BASIT
    # ORTALAMASI ya da TOPLAMI DEGIL - o yanlis olurdu (kucuk bir pozisyonun
    # %50 degisimi ile buyuk bir pozisyonun %1 degisimi esit agirlikta
    # sayilmis olur, portfoyun gercek getirisini carpitir). Dogrusu:
    # Toplam K/Z (TL) / Toplam MALIYET (TL) - yani AGIRLIKLI/gercek
    # portfoy getirisi.
    _total_maliyet = (df_pf["Miktar"] * df_pf["Alış"]).sum()
    _total_kz_pct = round((_total_kz / _total_maliyet * 100), 2) if _total_maliyet else 0.0
    _tcc = "#27ae60" if _total_kz >= 0 else "#e74c3c"
    _tcs = "+" if _total_kz > 0 else ""
    _tcs_pct = "+" if _total_kz_pct > 0 else ""
    # v2.0.7.372 (8 Ekim 2026, Bahri'nin bulgusu - "alis toplami biraz saga, guncel toplam, K/Z
    # ve K/Z % hic uymuyor"): eski satir `flex:` AGIRLIKLARIYLA hizaliyordu; oysa st.dataframe
    # sutunlari sabit piksel (Ticker 79, Tarih 75, Miktar 64, Birim 54, "small"=75, Sinyal 120)
    # verilip tablo genisligine ORANTILI gerilir (checkbox sutunu ise ~33 px SABIT kalir, olculdu).
    # Footer artik AYNI kurali CSS grid ile uygular: `33px` + her sutun icin `<piksel>fr` ->
    # ayni genislikte, ayni oranla; sutunlar tablo ile birebir ust uste gelir (her genislikte).
    # Hucre ici bosluk: dataframe hucrelerinde sag-yasli sayilar kenardan ~8 px iceridedir.
    _G = "min-width:0;white-space:nowrap;padding:0 8px;text-align:right;"
    _footer_html = (
        f"<div style='grid-column:1 / span 3;min-width:0;white-space:nowrap;padding:0 8px;text-align:left;'>"
        f"<b style='font-size:13px;color:#6c7a9c;'>TOPLAM PORTFÖY DEĞERİ</b></div>"
        f"<div style='grid-column:4 / span 2;'></div>"
        f"<div style='grid-column:6;{_G}'><b style='font-size:14px;color:#1b2a4a;'>{fmt_tr(_total_maliyet)} TL</b></div>"
        f"<div style='grid-column:7;'></div>"
        f"<div style='grid-column:8;{_G}'><b style='font-size:14px;color:#1b2a4a;'>{fmt_tr(_total_val)} TL</b></div>"
        f"<div style='grid-column:9;{_G}'><b style='font-size:14px;color:{_tcc};'>{_tcs}{fmt_tr(_total_kz)} TL</b></div>"
        f"<div style='grid-column:10;{_G}'><b style='font-size:14px;color:{_tcc};'>{_tcs_pct}{fmt_tr(_total_kz_pct)}%</b></div>"
    )
    # Olculen davranis (1100/1500/1900 px'te dogrulandi): checkbox sutunu 33 px SABIT; geri kalan 11
    # sutunun HER BIRI ham piksel genisligine ESIT miktarda ek alan alir (e = (tablo - 875) / 11),
    # orantili GERMEZ - eski "oranli fr" yaklasimi dar sutunlarda (Miktar/Birim) sapiyordu.
    # CSS'te ayni formul: her iz = calc(<ham px> + max(0px, (100% - 875px) / 11)).
    # Streamlit ek alani TAM PIKSELE yuvarlar (asagi) ve tablo kenarligi ~2 px yer kaplar: gercek e =
    # floor((tablo - 877) / 11). CSS round(down, ...) bunu birebir yapar (Chrome 125+/Safari/Firefox 118+);
    # eski tarayicilar icin ikinci bildirim gecersiz sayilir ve yuvarlamasiz ilk bildirim gecerli kalir (<=3 px sapma).
    # v2.0.7.464: Trend-Risk sutunu eklendi (12 sutun) ve Alis/Guncel'in v2.0.7.443'ten beri 92 piksel olan genisligi
    # alt satira da islendi (eskiden 75 kalmisti). Ham toplam: 33 + 951 + 2 (kenarlik) = 986.
    def _sutunlar(ek):
        return "33px " + " ".join(f"calc({_ham}px + {ek})"
                                  for _ham in (79, 75, 64, 54, 92, 92, 75, 75, 75, 75, 75, 120))
    _grid_stil = (f"grid-template-columns:{_sutunlar('max(0px, (100% - 986px) / 12)')};"
                  f"grid-template-columns:{_sutunlar('max(0px, round(down, (100% - 986px) / 12, 1px))')};")
    st.markdown(
        f"<div style='border-top:2px solid #2c3e6b;padding-top:6px;margin-top:6px;'></div>"
        f"<div style='display:grid;{_grid_stil}padding:2px 0 8px 0;overflow:hidden;'>"
        f"{_footer_html}</div>",
        unsafe_allow_html=True
    )

    # Seçili satır(lar) — Coklu ise toplu Sil, tekli ise Sil + Analiz
    _sel = _event.selection.rows if hasattr(_event,"selection") else []
    if len(_sel) > 1:
        _sel_tickers = [_pf_rows[i]["Ticker"] for i in _sel]
        _sel_ids     = [_pf_rows[i]["_id"] for i in _sel]
        st.info(f"{len(_sel)} varlık seçildi: " + ", ".join(_sel_tickers))
        if st.button(f"Seçilen {len(_sel)} Varlığı Sil", type="secondary",
                     key="pf_sil_coklu"):
            for _sid in _sel_ids:
                delete_portfolio_item(_sid)
            st.rerun()
    elif _sel:
        _si  = _sel[0]
        _row_data = _pf_rows[_si]
        _sel_tkr  = _row_data["Ticker"]
        _sel_id   = _row_data["_id"]
        _ca, _cb, _cd, _cc  = st.columns([1, 1, 1, 3])
        if _ca.button(f"Sil: {_sel_tkr}", type="secondary", key="pf_sil"):
            delete_portfolio_item(_sel_id)
            st.rerun()
        if _cb.button(f"Sat: {_sel_tkr}", type="primary", key="pf_sat_ac"):
            st.session_state["pf_satis_form_id"] = _sel_id
        if _cd.button(f"Düzelt: {_sel_tkr}", type="secondary", key="pf_duzelt_ac"):
            st.session_state["pf_giris_duzelt_id"] = _sel_id

        # v2.0.7.114 (Bahri'nin talebi): açık pozisyonun giriş bilgilerini
        # (miktar, maliyet, alış tarihi, birim türü) düzeltme formu.
        # Ticker/kategori KASITLI değiştirilemez - farklı bir varlığa
        # dönüştürmek "düzeltme" değil, ayrı bir işlemdir (sil+ekle).
        if st.session_state.get("pf_giris_duzelt_id") == _sel_id:
            with st.container(border=True):
                st.markdown(f"**{_sel_tkr} — Giriş Bilgilerini Düzelt**")
                import datetime as _dt_duz
                _raw_tarih = _row_data.get("_purchase_date_raw", "")
                try:
                    _duz_tarih_def = (_dt_duz.datetime.strptime(_raw_tarih, "%Y-%m-%d").date()
                                       if _raw_tarih and len(_raw_tarih) == 10
                                       else _dt_duz.date.today())
                except Exception:
                    _duz_tarih_def = _dt_duz.date.today()

                dz1, dz2, dz3, dz4 = st.columns(4)
                with dz1:
                    _duz_miktar_str = st.text_input(
                        "Miktar", value=fmt_tr(_row_data["Miktar"], 4),
                        key="pf_duzelt_miktar")
                with dz2:
                    _duz_maliyet_str = st.text_input(
                        "Maliyet (birim, TL)", value=fmt_tr(_row_data["Alış"], 4),
                        key="pf_duzelt_maliyet")
                with dz3:
                    _duz_tarih = st.date_input(
                        "Alış Tarihi", value=_duz_tarih_def,
                        key="pf_duzelt_tarih", format="DD.MM.YYYY")
                with dz4:
                    # v2.0.7.446: kayitli birim (orn. USD) listede yoksa korunur; "Elle gir..." ile degistirilebilir
                    _duz_unit = _birim_sec("Birim Türü", _row_data.get("Birim", "Adet") or "Adet",
                                           key="pf_duzelt_birim")

                dzb1, dzb2 = st.columns([1, 1])
                if dzb1.button("Düzeltmeyi Kaydet", type="primary", key="pf_duzelt_kaydet"):
                    _duz_miktar = parse_tr(_duz_miktar_str)
                    _duz_maliyet = parse_tr(_duz_maliyet_str)
                    _sonuc = update_portfolio_item(
                        _sel_id, _duz_miktar, _duz_maliyet,
                        _duz_tarih.strftime("%Y-%m-%d"), _duz_unit)
                    if _sonuc["basari"]:
                        st.session_state.pop("pf_giris_duzelt_id", None)
                        st.success(f"{_sel_tkr} giriş bilgileri güncellendi.")
                        st.rerun()
                    else:
                        st.error(_sonuc["hata"])
                if dzb2.button("Vazgeç", key="pf_duzelt_vazgec2"):
                    st.session_state.pop("pf_giris_duzelt_id", None)
                    st.rerun()

        # v2.0.7.47 - Satış formu (Bahri'nin talebi: gerçek muhasebe -
        # satış kalıcı bir kayıt olarak tutulur, komisyon+vergi düşülmüş
        # NET gerçekleşmiş K/Z hesaplanır).
        if st.session_state.get("pf_satis_form_id") == _sel_id:
            from portfolio_ledger import get_fee_settings, sell_portfolio_item
            _pf_oranlar = get_fee_settings(_cur_user["id"])
            _pf_asset_type = _row_data.get("_asset_type", "BIST")
            _oran = _pf_oranlar.get(_pf_asset_type, {"fee_pct": 0.0, "tax_pct": 0.0})

            with st.container(border=True):
                st.markdown(f"**{_sel_tkr} — Satış Formu** (elinizde: {fmt_tr(_row_data['Miktar'],4)} {_row_data['Birim']})")
                import datetime as _dt_pf
                fs1, fs2, fs3 = st.columns(3)
                with fs1:
                    _satis_miktar_str = st.text_input(
                        "Satış Miktarı", value=fmt_tr(_row_data["Miktar"], 4),
                        key="pf_satis_miktar")
                    _satis_miktar = parse_tr(_satis_miktar_str)
                with fs2:
                    _satis_fiyat_str = st.text_input(
                        "Satış Fiyatı (birim, TL)", value=fmt_tr(_row_data["Güncel"], 4),
                        key="pf_satis_fiyat")
                    _satis_fiyat = parse_tr(_satis_fiyat_str)
                with fs3:
                    _satis_tarih = st.date_input(
                        "Satış Tarihi", value=_dt_pf.date.today(), key="pf_satis_tarih",
                        format="DD.MM.YYYY")
                fs4, fs5 = st.columns(2)
                # v2.0.7.58 - Bahri'nin talebi: Satis dekontu geldiginde
                # gercek TL tutari elde olur, oran degil - bu yuzden
                # Komisyon/Vergi artik dogrudan TL olarak girilir. Kategori
                # varsayilan yuzdesi sadece bir BASLANGIC ONERISI hesaplamak
                # icin kullanilir (onizleme oncesi tahmini tutar), kullanici
                # dekonttaki gercek tutarla degistirir.
                _tahmini_alis_deger = float(_row_data["Miktar"]) * _row_data["Alış"]
                _tahmini_satis_deger = float(_row_data["Miktar"]) * _row_data["Güncel"]
                _tahmini_brut = _tahmini_satis_deger - _tahmini_alis_deger
                _oneri_komisyon_tl = round(
                    (_tahmini_alis_deger + _tahmini_satis_deger) * _oran["fee_pct"] / 100.0, 2)
                _oneri_vergi_tl = round(max(0.0, _tahmini_brut) * _oran["tax_pct"] / 100.0, 2)
                with fs4:
                    _satis_komisyon_str = st.text_input(
                        "Komisyon (₺)", value=fmt_tr(_oneri_komisyon_tl, 2),
                        key="pf_satis_komisyon",
                        help="Aracı kurumun satış dekontunda gösterdiği gerçek komisyon tutarı. "
                             "Kategori ortalamasına göre bir başlangıç önerisiyle dolduruldu, "
                             "dekonttaki gerçek tutarla değiştirebilirsiniz.")
                    _satis_komisyon = parse_tr(_satis_komisyon_str)
                with fs5:
                    _satis_vergi_str = st.text_input(
                        "Vergi (₺)", value=fmt_tr(_oneri_vergi_tl, 2),
                        key="pf_satis_vergi",
                        help="Aracı kurumun kestiği gerçek vergi/stopaj tutarı. Genel bir "
                             "tahminle dolduruldu, mali müşavirinize danışıp düzeltebilirsiniz.")
                    _satis_vergi = parse_tr(_satis_vergi_str)

                # Önizleme
                _alis_deger = _satis_miktar * _row_data["Alış"]
                _satis_deger = _satis_miktar * _satis_fiyat
                _brut = _satis_deger - _alis_deger
                _kom_tl = _satis_komisyon
                _verg_tl = _satis_vergi
                _net = round(_brut - _kom_tl - _verg_tl, 2)
                _net_renk = "#1b8a4a" if _net >= 0 else "#c0392b"
                st.markdown(
                    f"Brüt K/Z: **{fmt_tr(_brut)} ₺**  |  Komisyon: **-{fmt_tr(_kom_tl)} ₺**  |  "
                    f"Vergi: **-{fmt_tr(_verg_tl)} ₺**  |  "
                    f"<span style='color:{_net_renk};font-weight:700;'>Net K/Z: {fmt_tr(_net)} ₺</span>",
                    unsafe_allow_html=True)

                fb1, fb2 = st.columns([1, 1])
                if fb1.button("Satışı Onayla ve Kaydet", type="primary", key="pf_satis_onay"):
                    _sonuc = sell_portfolio_item(
                        _cur_user["id"], _sel_id, _satis_miktar, _satis_fiyat,
                        _satis_tarih.strftime("%Y-%m-%d"), _satis_komisyon, _satis_vergi)
                    if _sonuc["basari"]:
                        st.session_state.pop("pf_satis_form_id", None)
                        st.success(f"Satış kaydedildi — Net K/Z: {fmt_tr(_sonuc['net_kz'])} ₺")
                        st.rerun()
                    else:
                        st.error(_sonuc["hata"])
                if fb2.button("Vazgeç", key="pf_satis_vazgec"):
                    st.session_state.pop("pf_satis_form_id", None)
                    st.rerun()

        # Analiz
        _sm = df_uni[df_uni["Ticker"]==_sel_tkr]
        if not _sm.empty:
            _sr = _sm.iloc[0]
            st.divider()
            st.subheader(f"Detay: {_sel_tkr} — {str(_sr['Ad'])[:60]}")
            _tedbir_serit_goster(_sr)
            _pm2 = {"1 Ay":"1mo","3 Ay":"3mo","6 Ay":"6mo","1 Yıl":"1y","5 Yıl":"5y"}
            _pl  = st.radio("Periyot", list(_pm2.keys()), index=1, horizontal=True, key="pf_per")
            with st.spinner("Yükleniyor..."):
                # v2.0.7.348 (bkz. Ana Sayfa'daki ayni not - "5y" guvenilirlik
                # sorunu nedeniyle GERI ALINDI): kullanicinin SECTIGI
                # (varsayilan "3 Ay", hafif/hizli) periyot hem enrich()
                # (banner/skor) hem asagidaki grafik tarafindan TEK fetch'te
                # PAYLASILIYOR. v2.0.7.357: SADECE TEFAS icin - diger
                # kategoriler (yfinance, buyuk araliklarda sorunsuz) "5y"ye
                # geri dondu (bkz. Ana Sayfa'daki ayni not).
                # v2.0.7.364 (4 Ekim 2026, Bahri'nin bulgusu - "TEFAS fonlarinda hala 95 gunle
                # sinirliyim, 5 yil gorunmuyor"): TEFAS de artik diger kategoriler gibi HER ZAMAN
                # "5y" ceker; gorunen pencere secilen periyoda gore ayarlanir, kullanici uzaklastirip
                # 5 yila kadar gorebilir. Eskiden TEFAS yalnizca secilen periyodu ceker (varsayilan
                # "3 Ay" = 95 gun) ve uzaklastirilacak veri HIC OLMAZDI - cunku tek-fon uzun pytefas
                # sorgusu guvenilmezdi. Artik kalici fiyat arsivi (1,2 milyon satir) bunu hizla
                # karsiliyor; arsiv kullanilamazsa _get_hist_cached hafif bir pytefas sorgusuna duser.
                _pf_periyot = "5y"
                _hist_sel_pf = get_hist(_sel_tkr, str(_sr.get("YF_Symbol","")),
                                         str(_sr.get("Kategori","")), _pf_periyot)
                _d = enrich(_sr, _pm2[_pl], pre_fetched_hist=_hist_sel_pf)
                # v2.0.4.x: Tabloyla AYNI sayiyi goster (bkz. Ana Sayfa Detay notu)
                # v2.0.5.1: Skorun TEK kaynagi Firsat Radari (bkz. Ana Sayfa notu).
                _rd_pf = _sr.get("Optima_Skor")
                disp_score_pf = float(_rd_pf) if (_rd_pf is not None and _rd_pf == _rd_pf) else _d["score"]
                # v2.0.7.34 - ayni tutarlilik kurali: fiyatsiz varligin skoru daima 0.
                if float(_sr.get("Son_Fiyat", 0) or 0) <= 0:
                    disp_score_pf = 0.0
                # v2.0.7.71 - bkz. Ana Sayfa/Kategori Detay'daki ayni not:
                # _sr de DUZELTILMEMIS df_uni'den okunuyor.
                # v2.0.7.77 - bkz. live_optima_score()'daki ayni not:
                # bool(NaN)==True oldugu icin TEFAS/BIST/KRIPTO burada
                # yanlislikla hep 0 gosteriyordu - "== True" ile duzeltildi.
                if _sr.get("_gecmis_veri_yok") == True:
                    disp_score_pf = 0.0
                _sig_lbl, _sig_cls = get_signal_row(_sr, disp_score_pf, _d["rsi"], _d["trend"], _d.get("ma20_oran"))
            _kpl_pf = _kapali_mi(_sr)      # v2.0.7.435
            _m1,_m2,_m3,_m4,_m5 = st.columns(5)
            _m1.metric("Son Fiyat",   fmt_tr(float(_sr['Son_Fiyat']),4))
            _m2.metric("Optima Skor", fmt_tr(disp_score_pf,1))
            _m3.metric("RSI (14)",    "—" if _kpl_pf else fmt_tr(_d['rsi'],1))
            _m4.metric("1A Getiri %", "—" if _kpl_pf else fmt_tr_isaretli(_d['ret1m'],2,yuzde=True))
            _m5.metric("Yıllık Vol %","—" if _kpl_pf else fmt_tr(_d['vol'],1)+"%")

                # v2.0.7.153 (Bahri'nin talebi, 18 Agustos 2026): tekil varlik
                # skor bilesimi grafigi simdilik kaldirildi (fonksiyon tanimi
                # duruyor, farkli bir grafik sekliyle - 3D SVG - istenirse
                # kolayca geri eklenebilir).

            _sc = SIG_COLORS.get(_sig_cls,"#666")

            # v2.0.3: Hacim trendi bilgisi (varsa)
            _vol_html = ""
            if _d.get("vol_trend","YOK") != "YOK":
                _vt = _d["vol_trend"]
                _vr = _d.get("vol_ratio", 0.0)
                _adj = _d.get("score_adj", 0)
                # v2.0.7.109 - bkz. Ana Sayfa blogundaki ayni not.
                _vol_clr = {"ARTIYOR": "#27ae60", "AZALIYOR": "#e74c3c", "NORMAL": "#7f8c8d"}.get(_vt, "#7f8c8d")
                _adj_clr = "#27ae60" if _adj > 0 else ("#e74c3c" if _adj < 0 else "#7f8c8d")
                _adj_str = f" <b style='color:{_adj_clr}'>({_adj:+d} skor)</b>" if _adj != 0 else ""
                _vol_html = (
                    f' | Hacim: <b style="color:{_vol_clr}">{_vt}</b> '
                    f'<small>(5g/20g = {fmt_tr(_vr,2)})</small>{_adj_str}'
                )

            # v2.0.3.2: Max DD cezasi bilgisi (kullaniciya hatirlat)
            _dd_html = ""
            if _d.get("dd_adj", 0) != 0:
                _dd_val = _d.get("max_dd")
                _dd_clr = "#e74c3c"
                _dd_html = (
                    f' | Max DD: <b style="color:{_dd_clr}">{fmt_tr(_dd_val,1)}%</b> '
                    f'<b style="color:{_dd_clr}">({_d["dd_adj"]:+d} skor)</b>'
                )

            _trend_pf = "" if _kpl_pf else f'Trend: <b>{_d["trend"]}</b> | '
            _macd_pf = "" if _kpl_pf else f' | MACD: <b>{fmt_tr(_d["macd"],4)}</b>{_vol_html}{_dd_html}'
            st.markdown(f'''<div class="ts-card" style="border-left:5px solid {_sc};padding:12px 18px;">
      <span class="ts-sig {_sig_cls}">{_sig_lbl}</span>
      <span style="color:#6c7a9c;font-size:12px;margin-left:14px">
        {_trend_pf}Optima Skor: <b>{disp_score_pf}/100</b>{_macd_pf}
      </span></div>''', unsafe_allow_html=True)

            # v2.0.3.2: Teknik Gostergeler expander (v2.0.7.435: islem gormeyen hissede gizli)
            if not _kpl_pf:
                render_teknik_gostergeler(_d, float(_sr["Son_Fiyat"]))

            if not _d["hist"].empty:
                # v2.0.7.348: yukarida enrich() icin cekilen _hist_sel_pf
                # (kullanicinin SECTIGI periyot) burasi icin de paylasiliyor.
                if _hist_sel_pf is None or _hist_sel_pf.empty:
                    _hist_sel_pf = _d["hist"]
                _hist_sel_pf = _hist_canli_ile_tamamla(_hist_sel_pf, _sr.get("Son_Fiyat"), str(_sr.get("Kategori","")))
                _hist_sel_pf = _fon_akisi_ekle(_hist_sel_pf, _sr)   # v2.0.7.442
                _fig_pf, _zoom_pf = render_candle_interactive(
                    _hist_sel_pf, _sel_tkr, key=f"pf_{_sel_tkr}",
                    varsayilan_gun=_PERIYOT_GUN_MAP.get(_pm2[_pl], 90))

                # v2.0.7.269 (8 Eylul 2026, Bahri'nin talebi - "grafigi
                # yorumla butonu tam istedigim gibi olmus, bunu
                # Portfoyumdeki varliklar icin de istiyorum"): AYNI
                # ozellik (v2.0.7.266) Portfoyum'un kendi pozisyon
                # detay grafigine de eklendi.
                _grafik_yorum_key_pf = f"_grafik_yorum_ac_pf_{_sel_tkr}"
                if st.button("Grafiği Yorumla", key=f"grafik_yorum_btn_pf_{_sel_tkr}"):
                    st.session_state[_grafik_yorum_key_pf] = not st.session_state.get(_grafik_yorum_key_pf, False)
                if st.session_state.get(_grafik_yorum_key_pf):
                    with st.spinner("Grafik analiz ediliyor..."):
                        # v2.0.7.301: zumlanmis araligi varsa ONU analiz
                        # et, yoksa eskisi gibi nominal Periyot.
                        _yorum_hist_pf, _yorum_gun_pf = _grafik_yorum_hist_sec(
                            _hist_sel_pf, _zoom_pf, _PERIYOT_GUN_MAP.get(_pm2[_pl], 90))
                        _yorum_metni_pf = _grafik_yorumu_uret(
                            _yorum_hist_pf, _sel_tkr, str(_sr.get("Kategori", "")),
                            nominal_gun=_yorum_gun_pf)
                    st.markdown(_yorum_metni_pf)
            else:
                st.info(f"{_sel_tkr} için geçmiş fiyat verisi yüklenemedi.")

            # v2.0.3.1: BIST varligi icin Temel Analiz blogu (kategori sayfasiyla ayni mantik)
            _sel_cat = str(_sr["Kategori"])
            if _sel_cat == "BIST":
                st.divider()
                st.subheader("Temel Analiz")
                _kpl_pf = _kapali_mi(_sr)      # v2.0.7.435
                try:
                    from kap_client import (fetch_kap_fundamentals,
                                            fundamentals_to_display, get_kap_url, temel_satiri)
                    _kap_url = get_kap_url(_sel_tkr)

                    with st.spinner("Temel veriler yükleniyor (KAP + yfinance)..."):
                        _raw  = fetch_kap_fundamentals(_sel_tkr)
                        _disp = fundamentals_to_display(_raw, temel_satiri(_sr))   # v2.0.7.381
                        if _kpl_pf:
                            _disp = _yahoo_ayikla(_disp)       # v2.0.7.435

                    _pb = _raw.get("pb_ratio"); _pe = _raw.get("pe_ratio"); _dy = _raw.get("div_yield")
                    # v2.0.7.79 (Bahri'nin talebi, YAYLA ornegi) - bkz.
                    # yukaridaki Ana Sayfa blogundaki ayni not: Skor
                    # Bilesimi artik Master Skor'u belirleyen AYNI
                    # fonksiyonlari kullanir.
                    #
                    # v2.0.7.105 - bkz. Ana Sayfa Detay blogundaki ayni
                    # KRITIK DUZELTME notu (Bahri'nin bulgusu, AKSEN ornegi):
                    # CSV'de Optima_Skor varsa Teknik/Temel de AYNI CSV
                    # satirinin dondurulmus degerlerinden hesaplanir.
                    _precomp2 = _sr.get("Optima_Skor")
                    if _precomp2 is not None and _precomp2 == _precomp2:
                        _combined = float(_precomp2)
                        _csv_rsi2   = _csv_alan(_sr, "RSI")
                        _csv_ret1m2 = _csv_alan(_sr, "Ret1M")
                        _csv_vol2   = _csv_alan(_sr, "Vol")
                        _csv_pb2    = _csv_alan(_sr, "PB")
                        _csv_pe2    = _csv_alan(_sr, "PE")
                        _csv_dy2    = _csv_alan(_sr, "DY")
                        _teknik_skor = _teknik_alt_skor(
                            _csv_rsi2 if _csv_rsi2 is not None else 50.0,
                            _csv_ret1m2 if _csv_ret1m2 is not None else 0.0,
                            _csv_vol2 if _csv_vol2 is not None else 30.0, **_skor_grubu(_sr))
                        _fund_skor = _temel_alt_skor(_csv_pb2, _csv_pe2, _csv_dy2)
                        # v2.0.7.107 (Bahri'nin talebi) - bkz. Ana Sayfa
                        # blogundaki ayni not: hacim/DD ayari artik Teknik
                        # Skor'a katlaniyor (fark = Master - Teknik - Temel).
                        _teknik_skor = _teknik_skor + (_combined - _teknik_skor - _fund_skor)
                    else:
                        _teknik_skor = _teknik_alt_skor(_d["rsi"], _d["ret1m"], _d["vol"], **_skor_grubu(_sr))
                        _fund_skor = _temel_alt_skor(_pb, _pe, _dy)
                        _tech_with_fund = optima_score(_d["rsi"], _d["ret1m"], _d["vol"], True, _pb, _pe, _dy, **_skor_grubu(_sr))
                        _total_adj2 = _d.get("total_adj", _d.get("score_adj", 0))
                        _teknik_skor = _teknik_skor + _total_adj2
                        _combined = max(0, min(100, round(_tech_with_fund + _total_adj2, 1)))
                    _final_lbl, _final_cls = get_signal_row(_sr, _combined, _d["rsi"], _d["trend"], _d.get("ma20_oran"))

                    # Kaynak bilgisi
                    from kap_client import kaynak_notu, temel_satiri as _ts_
                    st.caption(f"Kaynak: {kaynak_notu(_raw, _ts_(_sr))}")
                    if _kpl_pf:
                        st.caption(_GIZLENDI_NOTU)

                    if _kap_url:
                        st.caption(f"[KAP Finansal Bilgiler Sayfası]({_kap_url})")

                    _ka, _kb = st.columns([2, 1])
                    with _ka:
                        _rows_html = "".join(
                            f"<tr><td>{k}</td><td><b>{v}</b></td></tr>"
                            for k, v in _disp.items()
                        )
                        st.markdown(
                            f'<table class="kap-table">{_rows_html}</table>',
                            unsafe_allow_html=True
                        )
                    with _kb:
                        _clr = SIG_COLORS.get(_final_cls, "#666")
                        st.markdown(f"""
                        <div class="ts-card">
                        <b style='font-size:14px'>Skor Bileşimi</b><br><br>
                        {_skor_bilesim_ic_html(_kpl_pf, _teknik_skor, _fund_skor, 'Temettü')}
                        <hr style='border-color:#e0e8f4;margin:10px 0'>
                        <small style='color:#6c7a9c'>Master Skor</small><br>
                        <b style='font-size:30px;color:{_clr}'>{_combined}</b> <small>/100</small><br><br>
                        <span class="ts-sig {_final_cls}">{_final_lbl}</span>
                        </div>
                        """, unsafe_allow_html=True)

                except Exception as e:
                    st.warning(f"Temel analiz yüklenemedi: {e}")
                    st.info("Kontrol: `pip install yfinance` kurulu mu?")

    st.caption("Analiz için tablodaki varlığın solundaki kutucuğu işaretleyin.")

    st.divider()
    _render_karsilastirma(_cur_user, portfolio)
    _render_pozisyon_karsilastirma(_cur_user, portfolio)
    _render_sermaye_nakit_ozeti(_cur_user, portfolio, float(df_pf["Toplam"].sum()))
    _render_gerceklesmis_kar_zarar(_cur_user)




# ══════ KATEGORİ SAYFALARI ══════
elif page in CAT:
    cat_code=CAT[page]
    st.title(page)
    if cat_code in ("BIST", "TEFAS"):
        _piyasa_rejimi_goster(page)    # v2.0.7.426: piyasa rejimi bilgi seridi (BIST/TEFAS)
    if df_uni.empty: st.error("`python worker.py` çalıştırın."); st.stop()

    # v2.0.7.74 - Bahri'nin talebi: Doviz fiyatlarinin SERBEST PIYASA
    # (Harem/Kapalicarsi kaynakli) oldugu acikca belirtiliyor - TCMB
    # (resmi/banka kuru) kullanimi tamamen birakildi, cunku yatirimcilarin
    # gercekte kullandigi fiyatlar serbest piyasa fiyatlaridir.
    if cat_code == "DOVIZ":
        st.caption("Fiyatlar Serbest Piyasa kaynaklıdır - TCMB resmi kuru değildir.")

    # v2.0.7.45 - Ons Altın (USD) - Bahri'nin talebi: SADECE bilgi amaçlı,
    # TL'ymiş gibi gizlenmeden USD olarak gösterilir. Evrene/skorlamaya/
    # bütçe dağıtımına KATILMAZ (bkz. bigpara_client.fetch_truncgil_ons_usd
    # docstring) - bu yüzden ayrı bir metrik olarak, kategori tablosunun
    # dışında gösteriliyor.
    if cat_code == "MADEN":
        @st.cache_data(ttl=1800, show_spinner=False)
        def _ons_usd_cached():
            try:
                from bigpara_client import fetch_truncgil_ons_usd
                return fetch_truncgil_ons_usd()
            except Exception:
                return 0.0
        _ons_usd = _ons_usd_cached()
        if _ons_usd > 0:
            st.caption(f"Ons Altın (USD, bilgi amaçlı — TL fiyatlara dahil değildir): **${fmt_tr(_ons_usd)}**")

    df_cat=df_uni[df_uni["Kategori"]==cat_code].copy()
    if df_cat.empty: st.warning(f"{page} verisi bulunamadı."); st.stop()

    # v2.0.7.64 - KALDIRILDI (Bahri'nin talebi, 15 Temmuz): v2.0.4.50'den
    # (6 Temmuz) beri duran manuel "Canli Fiyatlari Yenile (ilk 100
    # hisse)" butonu gereksiz bulunup kaldirildi. Sebep: Firsat Radari
    # (firsat_radari.py) zaten BIST seans saatlerinde 15 dk'da bir TUM
    # 772 hisseyi tariyor, Supabase intraday_scores'a yaziyor, ve
    # load_universe() bunu 45 dk tazelik penceresinde otomatik yansitiyor
    # (bkz. yukaridaki "Firsat Radari overlay" notu) - yani bu buton hem
    # gereksizdi hem de kapsadigi 100 hisse otomatik sistemin kapsadigi
    # 772'den azdi.

    # Optima Skoru hesapla (BIST icin oncelikle worker.py'nin onceden
    # hesapladigi tam skor kullanilir - bkz. v2.0.4.57 notu, Ana Sayfa'daki
    # ayni mantik)
    if "Optima_Skor" in df_cat.columns and df_cat["Optima_Skor"].notna().any():
        df_cat["Optima_Skor"] = pd.to_numeric(df_cat["Optima_Skor"], errors="coerce")
        _eksik_c = df_cat["Optima_Skor"].isna()
        if _eksik_c.any():
            df_cat.loc[_eksik_c, "Optima_Skor"] = df_cat.loc[_eksik_c].apply(
                lambda r: optima_score(float(r.get("RSI",50)),float(r.get("Ret1M",0)),
                                       vol=float(r.get("Vol",30) or 30), **_skor_grubu(r)), axis=1)
    else:
        df_cat["Optima_Skor"]=df_cat.apply(
            lambda r: optima_score(float(r.get("RSI",50)),float(r.get("Ret1M",0)),
                                   vol=float(r.get("Vol",30) or 30), **_skor_grubu(r)),axis=1)

    # Fiyatlılar üste, fiyatsızlar alta — skor sıralı
    # v2.0.5.2: Islem gormeyen (fiyatsiz) varligin skoru HER kosulda 0 -
    # notr varsayilanlar (RSI=50/Ret1M=0/Vol=30) 45 puan uretiyordu, "veri
    # yok" durumu vasat skor gibi gorunuyordu. CSV eski olsa bile burada
    # sifirlanir (worker.py'ye de ayni kural eklendi).
    df_cat.loc[df_cat["Son_Fiyat"] <= 0, "Optima_Skor"] = 0.0
    # v2.0.7.69 - KRITIK DUZELTME (Bahri'nin bulgusu: Doviz'de ilk ~50
    # varlik "gecmis fiyat verisi yuklenemedi" diyor ama Optima Skoru
    # digerlerinden YUKSEKTI): yukaridaki satir sadece Son_Fiyat<=0 olan
    # varliklari yakaliyordu. Ama bu Doviz/Maden varliklarinin fiyati VAR
    # (Truncgil/Bigpara'dan) - sadece RSI/Ret1M/Vol SAHTE NOTR degerler
    # (50/0/dusuk-vol). RSI=50 tam da "en iyi RSI bolgesi" oldugu ve sahte
    # vol dusuk oldugu icin, veri OLMAYAN bir varlik veri OLAN bir
    # varliktan daha yuksek skor aliyordu. worker.py artik bu durumu acikca
    # "_gecmis_veri_yok" ile isaretliyor - burada da skor sifirlanir.
    if "_gecmis_veri_yok" in df_cat.columns:
        df_cat.loc[df_cat["_gecmis_veri_yok"] == True, "Optima_Skor"] = 0.0
        # v2.0.7.76 (Bahri'nin talebi): gercek gecmis verisi olmayan
        # satirlarda RSI/Ret1M artik sahte notr (50/0) gostermiyor - hucre
        # BOS kalir (fmt_tr artik None/NaN icin "" donduruyor). Boylece
        # "RSI hep 50 gorunuyor, kafa karistirici" durumu ortadan kalkar.
        for _col in ("RSI", "Ret1M"):
            if _col in df_cat.columns:
                df_cat.loc[df_cat["_gecmis_veri_yok"] == True, _col] = None
    df_cat["_fiyatli"] = (df_cat["Son_Fiyat"] > 0).astype(int)
    df_cat = df_cat.sort_values(["_fiyatli","Optima_Skor"], ascending=[False,False])
    df_cat = df_cat.drop(columns=["_fiyatli"])

    # v2.0.7.389: canlidoviz erisilemediginde madenlerin teknik gostergeleri kendi Truncgil TL arsivimizden
    # hesaplanir; kaynak degisimi gizlenmez.
    if cat_code == "MADEN":
        try:
            _arsiv_k = _ld_status().get("maden_arsiv_kullanilan") or []
        except Exception:
            _arsiv_k = []
        if _arsiv_k:
            st.caption(f"Geçmiş veri kaynağı geçici olarak (canlidoviz erişilemedi) kendi Truncgil TL kayıtlarımızdır: "
                       f"{len(_arsiv_k)} varlık için RSI / 1A getiri / skor bu kayıtlardan hesaplandı.")

    # Özet metrikler
    m1,m2,m3,m4=st.columns(4)
    fiyatli=df_cat[df_cat["Son_Fiyat"]>0]
    # TEFAS için Ret1M>0 olan varlıklar da değerlendirilebilir
    degerli = fiyatli if cat_code != "TEFAS" else df_cat[df_cat["Ret1M"] != 0]
    if degerli.empty:
        degerli = df_cat
    m1.metric("Toplam Varlık",len(df_cat))
    m2.metric("Fiyatı Olan" if cat_code != "TEFAS" else "Getiri Verisi",
              len(fiyatli) if cat_code != "TEFAS" else len(degerli))
    ret_mean = degerli["Ret1M"].mean() if not degerli.empty else 0.0
    m3.metric("Ort. 1A Getiri %",f"{fmt_tr(ret_mean,2)}%")
    m4.metric("Ort. Optima Skor",fmt_tr(degerli['Optima_Skor'].mean(),1) if not degerli.empty else "N/A")

    # v2.0.7.356 (3 Ekim 2026, Bahri'nin talebi - "Top 5 listesine gerek
    # yok, altındaki Tüm Varlıklar listesi ZATEN Top5 sıralanmış
    # durumda"): KALDIRILDI - "Tüm Varlıklar" tablosu ZATEN Optima_Skor'a
    # göre azalan sıralı (bkz. yukarıdaki df_cat.sort_values), yani Top 5
    # gerçekten o tablonun İLK 5 SATIRIYLA birebir aynıydı - ayrı bir
    # bölüm olarak göstermenin hiçbir katma değeri yoktu.

    # ── Tüm Varlıklar Tablosu (tıklanabilir) ─────────────────
    st.divider()
    st.subheader("Tüm Varlıklar")
    # v2.0.7.46 - Arama kutusu artik TUM kategorilerde (once sadece BIST/
    # TEFAS icin vardi - Bahri'nin talebi: Doviz 63'e, Kripto 186'ya
    # cikinca onlarda da arama gerekli hale geldi). Mantik zaten kategoriden
    # bagimsizdi, sadece kisitlama kaldirildi.
    srch=st.text_input("Ara",placeholder="Ticker veya ad...",key=f"srch_{page}")
    if srch.strip():
        mask=(df_cat["Ticker"].str.contains(srch.strip().upper(),na=False)|
              df_cat["Ad"].str.contains(srch.strip(),case=False,na=False))
        df_cat=df_cat[mask]

    # v2.0.5.1: Sayfalama KALDIRILDI - 772 varligin tamami tek listede.
    # st.dataframe satirlari sanallastirarak cizdigi icin 772 satir hizli
    # render edilir (kaydirma ile gezilir). Skor kaynagi artik Firsat
    # Radari (load_universe'te overlay, 15 dk'da bir tam-evren, worker
    # formulunun birebir aynisi) oldugu icin sayfa-ici canli hesap
    # (live_optima_score, 50 satir) da kaldirildi - hem 772 satirda
    # yapilamazdi hem de kuresel siralamayi bozuyordu (skor sayfa icinde
    # azalirken sonraki sayfada artiyordu). Tek kaynak = tutarli siralama.
    sel_now = st.session_state.get(f"sel_{page}", "")

    # v2.0.7.339: ayni nedenle (yukarida Top5'teki not) "Tüm Varlıklar"
    # tablosuna da Sinyal eklendi - hizli yontem, 1300+ satirda bile
    # ag cagrisi olmadigi icin performans maliyeti yok.
    _sinyal_hizli_tum = df_cat.apply(
        lambda r: get_signal_row(
            r, float(r.get("Optima_Skor", 0) or 0), float(r.get("RSI", 50) or 50),
            _tablo_trendi(r, float(r.get("Ret1M", 0) or 0)))[0],
        axis=1)
    # v2.0.7.451 (Bahri'nin bulgusu: Ana Sayfa ile kategori sayfasinin siralamasi farkliydi): kategori sayfasi da
    # Trend-Risk'e gore siralanir. Puan Ana Sayfa'nin AYNI fonksiyonundan (trend_risk_puanlari) gelir ve TUM
    # kategori uzerinden hesaplanir (arama kutusu puani degistirmez). Sira: fiyatli once; AL, TUT IZLE, SAT,
    # diger etiketler (tedbir/KAP); grup icinde Trend-Risk Puani azalan (puani olmayan sonra), sonra Optima Skoru.
    from portfoy_optimizasyon import trend_risk_puanlari
    _tr_puan = trend_risk_puanlari(df_uni, cat_code)
    _grup_sira = {"AL": 0, "TUT": 1, "SAT": 2}
    df_cat = df_cat.assign(
        _sinyal=_sinyal_hizli_tum.values,
        _trp=df_cat["Ticker"].astype(str).map(_tr_puan),
        _fiyatli=(pd.to_numeric(df_cat["Son_Fiyat"], errors="coerce").fillna(0) > 0).astype(int))
    df_cat["_grup"] = df_cat["_sinyal"].map(lambda x: _grup_sira.get(x, 3))
    df_cat["_trp_yok"] = df_cat["_trp"].isna().astype(int)
    df_cat = df_cat.sort_values(["_fiyatli", "_grup", "_trp_yok", "_trp", "Optima_Skor", "Ticker"],
                                ascending=[False, True, True, False, False, True], kind="mergesort")
    if "Ret3M" not in df_cat.columns:
        df_cat["Ret3M"] = None
    # v2.0.7.453 (Bahri): Ana Sayfa ile ayni sira - Ticker, (Ad), Optima Skoru, Trend-Risk Puani, Sinyal, 3A, 1A,
    # sonra fiyat; RSI en sonda. Sutun adlari Ana Sayfa ile ayni yazim.
    df_page_show = df_cat[["Ticker","Ad","Optima_Skor","_trp","_sinyal","Ret3M","Ret1M","Son_Fiyat","RSI"]].copy()
    df_page_show.columns = ["Ticker","Ad","Optima Skoru","Trend-Risk Puanı","Sinyal","3A Getiri %","1A Getiri %",
                            "Son Fiyat","RSI"]
    df_page_show["Ad"] = df_page_show["Ad"].astype(str).str[:50]
    st.caption(f"{len(df_cat)} varlık - Trend-Risk Puanına göre sıralı (önce AL, sonra TUT, sonra SAT; "
               "puanı olmayanlar Optima Skoruna göre). Puan Ana Sayfa'daki ile aynıdır.")
    new_sel = clickable_table(df_page_show, key=f"cat_{page}_full", sel_ticker=sel_now)
    if new_sel and new_sel != sel_now:
        st.session_state[f"sel_{page}"] = new_sel
        st.rerun()

    # ── DETAY ANALİZ ─────────────────────────────────────────
    sel=st.session_state.get(f"sel_{page}")
    if not sel:
        st.info("Analiz için tablodaki varlığın solundaki kutucuğu işaretleyin.")
        st.stop()

    all_tickers=df_uni[df_uni["Kategori"]==cat_code]["Ticker"].tolist()
    if sel not in all_tickers:
        st.session_state[f"sel_{page}"]=all_tickers[0] if all_tickers else None
        st.rerun()

    sel_row=df_uni[(df_uni["Ticker"]==sel) & (df_uni["Kategori"]==cat_code)].iloc[0]
    st.divider()
    st.subheader(f"Detay: {sel}  —  {str(sel_row['Ad'])[:60]}")
    _tedbir_serit_goster(sel_row)

    period_map={"1 Ay":"1mo","3 Ay":"3mo","6 Ay":"6mo","1 Yıl":"1y","5 Yıl":"5y"}
    p_lbl=st.radio("Periyot",list(period_map.keys()),index=1,horizontal=True,key=f"per_{page}")
    period_val=period_map[p_lbl]

    with st.spinner("Analiz yükleniyor..."):
        # v2.0.7.348 (bkz. Ana Sayfa'daki ayni not - "5y" guvenilirlik
        # sorunu nedeniyle GERI ALINDI): kullanicinin SECTIGI periyot hem
        # enrich() hem grafik tarafindan TEK fetch'te paylasiliyor.
        # v2.0.7.357: SADECE TEFAS icin - diger kategoriler (yfinance,
        # buyuk araliklarda sorunsuz) "5y"ye geri dondu.
        # v2.0.7.364 (4 Ekim 2026, Bahri'nin bulgusu - "TEFAS fonlarinda hala 95 gunle
        # sinirliyim, 5 yil gorunmuyor"): TEFAS de artik diger kategoriler gibi HER ZAMAN
        # "5y" ceker; gorunen pencere secilen periyoda gore ayarlanir, kullanici uzaklastirip
        # 5 yila kadar gorebilir. Eskiden TEFAS yalnizca secilen periyodu ceker (varsayilan
        # "3 Ay" = 95 gun) ve uzaklastirilacak veri HIC OLMAZDI - cunku tek-fon uzun pytefas
        # sorgusu guvenilmezdi. Artik kalici fiyat arsivi (1,2 milyon satir) bunu hizla
        # karsiliyor; arsiv kullanilamazsa _get_hist_cached hafif bir pytefas sorgusuna duser.
        _cat_periyot = "5y"
        _hist_sel_cat = get_hist(sel, str(sel_row.get("YF_Symbol","")),
                                 str(sel_row.get("Kategori","")), _cat_periyot)
        d=enrich(sel_row,period_val, pre_fetched_hist=_hist_sel_cat)
        # v2.0.4.x: Tabloyla AYNI sayiyi goster (bkz. Ana Sayfa Detay notu)
        # v2.0.5.1: Skorun TEK kaynagi Firsat Radari (bkz. Ana Sayfa notu).
        _rd_cat = sel_row.get("Optima_Skor")
        disp_score_cat = float(_rd_cat) if (_rd_cat is not None and _rd_cat == _rd_cat) else d["score"]
        # v2.0.7.34 - TUTARLILIK DUZELTMESI (Bahri'nin 12 Temmuz bulgusu):
        # sel_row, DUZELTILMEMIS df_uni'den okunuyor - "Tum Varliklar"
        # listesindeki "fiyatsiz varligin skoru HER ZAMAN 0'dir" kurali
        # (bkz. df_cat.loc[Son_Fiyat<=0, Optima_Skor]=0.0) buraya hic
        # yansimiyordu. Sonuc: CLINK/ICP gibi fiyati 0 olan varliklar,
        # enrich()'in kendi (genelde notr varsayilanlardan tureyen)
        # skoruyla KADEMELI AL/NET SAT gibi anlamli gorunen ama aslinda
        # veri yoklugundan kaynaklanan celiskili sinyaller uretiyordu.
        # Ayni kural burada da uygulanir.
        if float(sel_row.get("Son_Fiyat", 0) or 0) <= 0:
            disp_score_cat = 0.0
        # v2.0.7.71 - KRITIK DUZELTME (Bahri'nin bulgusu, BGNTRY ornegi):
        # v2.0.7.69'daki "_gecmis_veri_yok" duzeltmesi SADECE liste/tablo
        # gorunumunun yerel kopyasina (df_cat) uygulanmisti - sel_row ise
        # DUZELTILMEMIS df_uni'den okundugu icin bu Detay sayfasi hala
        # eski (yanlis yuksek, orn. 66.7) skoru gosteriyordu. Ayni
        # Son_Fiyat kontrolu gibi burada da acikca tekrarlaniyor.
        # v2.0.7.77 - KRITIK DUZELTME (Bahri'nin bulgusu, FZJ/TEFAS ornegi:
        # liste tablosunda Optima Skor 66,7 ama hemen altindaki Detay
        # panelinde 0,0 gorunuyordu). bool(NaN)==True oldugu icin (Python'da
        # NaN "sifir degil" sayildigindan) bu bayragin hic ayarlanmadigi
        # TEFAS/BIST/KRIPTO kategorilerinde skor yanlislikla hep 0'a
        # sifirlaniyordu - liste tablosu "== True" kullandigi icin (NaN==True
        # daima False) bu hataya dusmuyordu. Asagidaki karsilastirma artik
        # liste ile birebir ayni (dogru) mantigi kullanir.
        if sel_row.get("_gecmis_veri_yok") == True:
            disp_score_cat = 0.0
        sig_lbl,sig_cls=get_signal_row(sel_row,disp_score_cat,d["rsi"],d["trend"],d.get("ma20_oran"))

    _kpl_cat = _kapali_mi(sel_row)      # v2.0.7.435
    r1,r2,r3,r4,r5=st.columns(5)
    r1.metric("Son Fiyat",fmt_tr(float(sel_row['Son_Fiyat']),4))
    r2.metric("Optima Skor",fmt_tr(disp_score_cat,1))
    r3.metric("RSI (14)","—" if _kpl_cat else fmt_tr(d['rsi'],1))
    r4.metric("1A Getiri %","—" if _kpl_cat else fmt_tr_isaretli(d['ret1m'],2,yuzde=True))
    r5.metric("Yıllık Vol %","—" if _kpl_cat else fmt_tr(d['vol'],1)+"%")

        # v2.0.7.153 (Bahri'nin talebi, 18 Agustos 2026): tekil varlik
        # skor bilesimi grafigi simdilik kaldirildi (fonksiyon tanimi
        # duruyor, farkli bir grafik sekliyle - 3D SVG - istenirse
        # kolayca geri eklenebilir).

    sig_color=SIG_COLORS.get(sig_cls,"#666")

    # v2.0.3: Hacim trendi bilgisi (varsa)
    vol_html = ""
    if d.get("vol_trend","YOK") != "YOK":
        _vt = d["vol_trend"]
        _vr = d.get("vol_ratio", 0.0)
        _adj = d.get("score_adj", 0)
        # v2.0.7.109 - bkz. Ana Sayfa blogundaki ayni not.
        _vol_clr = {"ARTIYOR": "#27ae60", "AZALIYOR": "#e74c3c", "NORMAL": "#7f8c8d"}.get(_vt, "#7f8c8d")
        _adj_clr = "#27ae60" if _adj > 0 else ("#e74c3c" if _adj < 0 else "#7f8c8d")
        _adj_str = f" <b style='color:{_adj_clr}'>({_adj:+d} skor)</b>" if _adj != 0 else ""
        vol_html = (
            f' &nbsp;|&nbsp; Hacim: <b style="color:{_vol_clr}">{_vt}</b> '
            f'<small>(5g/20g = {fmt_tr(_vr,2)})</small>{_adj_str}'
        )

    # v2.0.3.2: Max DD cezasi bilgisi
    dd_html = ""
    if d.get("dd_adj", 0) != 0:
        _dd_val = d.get("max_dd")
        dd_html = (
            f' &nbsp;|&nbsp; Max DD: <b style="color:#e74c3c">{fmt_tr(_dd_val,1)}%</b> '
            f'<b style="color:#e74c3c">({d["dd_adj"]:+d} skor)</b>'
        )

    _trend_cat = "" if _kpl_cat else f"Trend: <b>{d['trend']}</b> &nbsp;|&nbsp; "
    _macd_cat = "" if _kpl_cat else f" &nbsp;|&nbsp; MACD: <b>{fmt_tr(d['macd'],4)}</b>{vol_html}{dd_html}"
    st.markdown(f"""
    <div class="ts-card" style="border-left:5px solid {sig_color};padding:12px 18px;">
      <span class="ts-sig {sig_cls}">{sig_lbl}</span>
      <span style="color:#6c7a9c;font-size:12px;margin-left:14px">
        {_trend_cat}Optima Skor: <b>{disp_score_cat}/100</b>{_macd_cat}
      </span>
    </div>""",unsafe_allow_html=True)

    # v2.0.3.2: Teknik Gostergeler expander (v2.0.7.435: islem gormeyen hissede gizli)
    if not _kpl_cat:
        render_teknik_gostergeler(d, float(sel_row["Son_Fiyat"]))

    # Mum grafiği
    if not d["hist"].empty:
        # v2.0.7.347: ikinci fetch KALDIRILDI - yukarida enrich()'e
        # gecirilen _hist_sel_cat zaten bu amacla da paylasiliyor.
        if _hist_sel_cat is None or _hist_sel_cat.empty:
            _hist_sel_cat = d["hist"]
        _hist_sel_cat = _hist_canli_ile_tamamla(_hist_sel_cat, sel_row.get("Son_Fiyat"), str(sel_row.get("Kategori","")))
        _hist_sel_cat = _fon_akisi_ekle(_hist_sel_cat, sel_row)   # v2.0.7.442
        _fig_cat, _zoom_cat = render_candle_interactive(
            _hist_sel_cat, sel, key=f"cat_{sel}",
            varsayilan_gun=_PERIYOT_GUN_MAP.get(period_val, 90))

        # v2.0.7.266 (5 Eylul 2026, Bahri'nin talebi): grafigin ALTINDA,
        # BIST/TEFAS/Doviz/Degerli Madenler/Kriptolar'in HEPSINDE (bu
        # blok "elif page in CAT:" ile ortak) calisan grafik yorumlama
        # dugmesi. Aç/kapa (toggle) - tekrar basinca gizlenir.
        _grafik_yorum_key = f"_grafik_yorum_ac_{sel}"
        if st.button("Grafiği Yorumla", key=f"grafik_yorum_btn_{sel}"):
            st.session_state[_grafik_yorum_key] = not st.session_state.get(_grafik_yorum_key, False)
        if st.session_state.get(_grafik_yorum_key):
            with st.spinner("Grafik analiz ediliyor..."):
                # v2.0.7.301: zumlanmis araligi varsa ONU analiz et,
                # yoksa eskisi gibi nominal Periyot.
                _yorum_hist, _yorum_gun = _grafik_yorum_hist_sec(
                    _hist_sel_cat, _zoom_cat, _PERIYOT_GUN_MAP.get(period_val, 90))
                _yorum_metni = _grafik_yorumu_uret(_yorum_hist, sel, cat_code,
                                                    nominal_gun=_yorum_gun)
            st.markdown(_yorum_metni)
    else:
        st.warning(f"{sel} için geçmiş fiyat verisi yüklenemedi.")

    # BIST Temel Analiz
    if cat_code=="BIST":
        st.divider()
        st.subheader("Temel Analiz")
        _kpl_cat = _kapali_mi(sel_row)      # v2.0.7.435
        try:
            from kap_client import (fetch_kap_fundamentals, fundamentals_to_display,
                                    get_kap_url, temel_satiri)
            kap_url = get_kap_url(sel)

            with st.spinner("Temel veriler yükleniyor (KAP + yfinance)..."):
                raw  = fetch_kap_fundamentals(sel)
                disp = fundamentals_to_display(raw, temel_satiri(sel_row))   # v2.0.7.381
                if _kpl_cat:
                    disp = _yahoo_ayikla(disp)       # v2.0.7.435

            pb = raw.get("pb_ratio"); pe = raw.get("pe_ratio"); dy = raw.get("div_yield")
            # v2.0.7.79 (Bahri'nin talebi, YAYLA ornegi) - bkz. yukaridaki
            # diger iki detay blogundaki ayni not.
            #
            # v2.0.7.105 - bkz. Ana Sayfa Detay blogundaki ayni KRITIK
            # DUZELTME notu (Bahri'nin bulgusu, AKSEN ornegi, 29 Temmuz
            # 2026): CSV'de Optima_Skor varsa Teknik/Temel de AYNI CSV
            # satirinin dondurulmus degerlerinden hesaplanir - boylece
            # ekranda yan yana gorunen 3 sayi (Teknik, Temel, Master) HER
            # ZAMAN ayni anin/kaynagin urunu olur.
            _precomp3 = sel_row.get("Optima_Skor")
            if _precomp3 is not None and _precomp3 == _precomp3:
                combined = float(_precomp3)
                _csv_rsi3   = _csv_alan(sel_row, "RSI")
                _csv_ret1m3 = _csv_alan(sel_row, "Ret1M")
                _csv_vol3   = _csv_alan(sel_row, "Vol")
                _csv_pb3    = _csv_alan(sel_row, "PB")
                _csv_pe3    = _csv_alan(sel_row, "PE")
                _csv_dy3    = _csv_alan(sel_row, "DY")
                teknik_skor = _teknik_alt_skor(
                    _csv_rsi3 if _csv_rsi3 is not None else 50.0,
                    _csv_ret1m3 if _csv_ret1m3 is not None else 0.0,
                    _csv_vol3 if _csv_vol3 is not None else 30.0, **_skor_grubu(sel_row))
                fund_skor = _temel_alt_skor(_csv_pb3, _csv_pe3, _csv_dy3)
                # v2.0.7.107 (Bahri'nin talebi) - bkz. Ana Sayfa blogundaki
                # ayni not: hacim/DD ayari artik Teknik Skor'a katlaniyor.
                teknik_skor = teknik_skor + (combined - teknik_skor - fund_skor)
            else:
                teknik_skor = _teknik_alt_skor(d["rsi"], d["ret1m"], d["vol"], **_skor_grubu(sel_row))
                fund_skor = _temel_alt_skor(pb, pe, dy)
                _tech_with_fund = optima_score(d["rsi"], d["ret1m"], d["vol"], True, pb, pe, dy, **_skor_grubu(sel_row))
                _total_adj3 = d.get("total_adj", d.get("score_adj", 0))
                teknik_skor = teknik_skor + _total_adj3
                combined = max(0, min(100, round(_tech_with_fund + _total_adj3, 1)))
            final_lbl, final_cls = get_signal_row(sel_row, combined, d["rsi"], d["trend"], d.get("ma20_oran"))

            # Kaynak bilgisi
            # v2.0.7.50 - DUZELTME (Bahri'nin bulgusu): "_kap_note" alani
            # zaten TAM bir cumleydi ("Veri kaynağı: yfinance"), ama buraya
            # "KAP: " oneki eklenerek yapistiriliyordu - sonuc "Kaynak:
            # yfinance | KAP: Veri kaynağı: yfinance" gibi anlamsiz,
            # tekrarli bir metin oluyordu. Artik acik ve tek seferlik.
            from kap_client import kaynak_notu
            st.caption(f"Kaynak: {kaynak_notu(raw, temel_satiri(sel_row))}")
            if _kpl_cat:
                st.caption(_GIZLENDI_NOTU)
            if not raw.get("_kap_available"):
                st.caption("Bu hisse için KAP bilanço verisi bulunamadı, sadece yfinance kullanıldı.")

            if kap_url:
                st.caption(f"[KAP Finansal Bilgiler Sayfası]({kap_url})")

            ka, kb = st.columns([2, 1])
            with ka:
                rows_html = "".join(
                    f"<tr><td>{k}</td><td><b>{v}</b></td></tr>"
                    for k, v in disp.items()
                )
                st.markdown(
                    f'<table class="kap-table">{rows_html}</table>',
                    unsafe_allow_html=True
                )
            with kb:
                clr = SIG_COLORS.get(final_cls, "#666")
                st.markdown(f"""
                <div class="ts-card">
                <b style='font-size:14px'>Skor Bileşimi</b><br><br>
                {_skor_bilesim_ic_html(_kpl_cat, teknik_skor, fund_skor, 'Temettü')}
                <hr style='border-color:#e0e8f4;margin:10px 0'>
                <small style='color:#6c7a9c'>Master Skor</small><br>
                <b style='font-size:30px;color:{clr}'>{combined}</b> <small>/100</small><br><br>
                <span class="ts-sig {final_cls}">{final_lbl}</span>
                </div>
                """, unsafe_allow_html=True)

        except Exception as e:
            st.warning(f"Temel analiz yüklenemedi: {e}")
            st.info("Kontrol: `pip install yfinance` kurulu mu?")

    # TEFAS Getiri ve Risk Analizi (API verisinden)
    if cat_code=="TEFAS":
        st.divider(); st.subheader("TEFAS Getiri ve Risk Analizi")
        # v2.0.7.285: .get(key, varsayilan) SADECE anahtar YOKSA
        # varsayilani kullanir - deger None/NaN ISE (orn. bir onceki
        # "JUP" karismasi gibi bir nedenle) int() burada patlar. Artik
        # bu durumu da savunmaci sekilde ele aliyoruz.
        _risk_ham = sel_row.get("Risk_Deger", 4)
        try:
            risk_val = int(_risk_ham) if _risk_ham is not None and str(_risk_ham) != "nan" else 4
        except (ValueError, TypeError):
            risk_val = 4
        risk_labels={1:"Çok Düşük",2:"Düşük",3:"Orta Altı",4:"Orta",
                     5:"Orta Üstü",6:"Yüksek",7:"Çok Yüksek"}


        # Excel'den gelen getiri metrikleri — her zaman göster
        ret1m_x = float(sel_row.get("Ret1M", 0) or 0)
        ret3m_x = float(sel_row.get("Ret3M", 0) or 0)
        ret6m_x = float(sel_row.get("Ret6M", 0) or 0) if "Ret6M" in sel_row.index else 0.0
        ret1y_x = float(sel_row.get("Ret1Y", 0) or 0) if "Ret1Y" in sel_row.index else 0.0
        ret3y_x = float(sel_row.get("Ret3Y", 0) or 0) if "Ret3Y" in sel_row.index else 0.0
        ret5y_x = float(sel_row.get("Ret5Y", 0) or 0) if "Ret5Y" in sel_row.index else 0.0

        # v2.0.7.70 - DUZELTME (Bahri'nin bulgusu: rakamlar hizali degil):
        # onceki halde satirlar FARKLI sutun sayisi kullaniyordu (4, sonra
        # 3, sonra 2) - Streamlit her st.columns() cagrisinda esit genislik
        # ureten AYRI bir izgara olusturur, bu yuzden farkli satirlarin
        # sutun sinirlari alt alta gelmiyordu. Artik TUM satirlar sabit
        # 4 sutunlu tek bir izgarada - kullanilmayan hucreler bos birakilir,
        # boylece butun degerler dikey olarak hizali gorunur.
        ta,tb,tc,td = st.columns(4)
        ta.metric("1 Ay",  fmt_tr_isaretli(ret1m_x,2,yuzde=True))
        tb.metric("3 Ay",  fmt_tr_isaretli(ret3m_x,2,yuzde=True))
        tc.metric("6 Ay",  fmt_tr_isaretli(ret6m_x,2,yuzde=True))
        td.metric("1 Yil", fmt_tr_isaretli(ret1y_x,2,yuzde=True))

        te,tf,tg,th = st.columns(4)
        if ret3y_x != 0 or ret5y_x != 0:
            te.metric("3 Yil", fmt_tr_isaretli(ret3y_x,2,yuzde=True))
            tf.metric("5 Yil", fmt_tr_isaretli(ret5y_x,2,yuzde=True))
            tg.metric("Risk Puani", f"{risk_val}/7 — {risk_labels.get(risk_val,'')}")
        else:
            te.metric("Risk Puani", f"{risk_val}/7 — {risk_labels.get(risk_val,'')}")

        if not d["hist"].empty:
            pr = d["hist"]["Close"].dropna() if "Close" in d["hist"].columns else d["hist"].iloc[:,0].dropna()
            if len(pr) > 20 and pr.pct_change().dropna().std() > 0:
                rets=pr.pct_change().dropna(); rf=0.42/252; ex=rets-rf
                sharpe=round(float(ex.mean()/ex.std()*np.sqrt(252)),3)
                maxdd=round(float(((pr-pr.cummax())/pr.cummax()).min()*100),2)
                s1,s2,s3,s4=st.columns(4)
                s1.metric("Tahmini Sharpe",fmt_tr(sharpe,3),
                          help="Getiri noktalarindan uretilen sentetik seriden hesaplanmistir.")
                s2.metric("Tahmini Max Drawdown",f"{fmt_tr(maxdd,2)}%",
                          help="Getiri noktalarindan uretilen sentetik seriden hesaplanmistir.")
        _gtar = sel_row.get("Getiri_Tarihi") if "Getiri_Tarihi" in sel_row.index else None
        if _gtar is not None and pd.notna(_gtar):
            st.caption(f"Kaynak: TEFAS günlük fiyatları (pytefas + fiyat arşivi) - {_gtar} NAV tarihi itibarıyla hesaplandı.")
        else:
            st.caption("Kaynak: TEFAS Excel (26.05.2026 dışa aktarımı) - güncel olmayabilir; "
                       "'TEFAS Aksam Guncelle' çalışınca gerçek fiyatlardan yenilenir.")

# ══════════════════════════════════════════════════════════════
# HALKA ARZ
# ══════════════════════════════════════════════════════════════
elif page=="Halka Arz":
    from datetime import datetime
    st.title("Halka Arz Takip")

    # ── v2.0.4: Yaklaşan Halka Arzlar (henüz borsada işlem görmeyen, ──────────
    # ── izahname sürecindeki şirketler) — KAP izahname bildirimlerinden ──────
    st.subheader("Yaklaşan Halka Arzlar")
    st.caption(
        "Kaynak: KAP (Kamuyu Aydınlatma Platformu) — İzahname bildirimleri, "
        "iki aşama: SPK Onayına Sunulan (başvuru) ve SPK Tarafından Onaylanan "
        "(talep toplama sürecinde/yakında). Sadece henüz BIST evreninde olmayan "
        "(yeni) şirketler gösterilir; mevcut şirketlerin sermaye artırımı "
        "izahnameleri hariç tutulur."
    )
    _col_baslik, _col_buton = st.columns([5, 1])
    with _col_buton:
        _zorla_yenile = st.button("Zorla Yenile", help="12 saatlik önbelleği atlayıp KAP'tan taze veri çeker (yavaş olabilir)")
    try:
        from upcoming_ipo_client import fetch_upcoming_ipos
        with st.spinner("KAP izahname bildirimleri yükleniyor..."):
            df_upcoming = fetch_upcoming_ipos(force_refresh=_zorla_yenile)
    except Exception as _uip_ex:
        df_upcoming = pd.DataFrame()
        st.info(
            f"Yaklaşan halka arz verisi şu an yüklenemedi. "
            f"(Teknik not: {_uip_ex})"
        )

    if not df_upcoming.empty:
        # v2.0.4.10: st.dataframe metin sarma (word-wrap) desteklemediginden
        # (uzun Durum/Kod metinleri "..." ile kesiliyordu, Tarih'te gereksiz
        # saat bilgisi vardi, alt not dusuk kontrastli gorunuyordu) tablo
        # ozel stillendirilmis bir HTML tabloya cevrildi - boylece hucre
        # icinde tam metin sarma, okunur kontrast ve Arz Fiyati'nin bagimsiz
        # degerlere (Graham/Carpan) gore nerede durdugunu gosteren bir
        # "Referans Araligi" sutunu eklenebildi.
        import html as _html

        def _fmt_num(v, suffix=""):
            if v is None or (isinstance(v, float) and pd.isna(v)):
                return "—"
            return f"{v:,.2f}{suffix}".replace(",", "X").replace(".", ",").replace("X", ".")

        def _arz_renk(arz, graham, carpan):
            """Arz Fiyati renkleri (v2.0.7.406: ortak arz_konumu); aciklama kutusu halka_arz_nasil_okunur_html."""
            k = arz_konumu(arz, graham, carpan)
            return f"background-color:{ARZ_RENKLER[k]};" if k else ""

        _basliklar = [
            ("Tarih", "9%"), ("Kod", "7%"), ("Şirket", "18%"), ("Durum", "15%"),
            ("Arz Fiyatı (TL)", "10%"), ("İskonto (%)", "8%"),
            ("Graham Değeri (TL)", "12%"), ("Çarpan Bazlı Değer (TL)", "12%"),
            ("Rapor", "9%"),
        ]
        _tooltips = [
            "", "", "", "",
            "Fiyat Tespit Raporu'ndan otomatik çıkarılmıştır (bulunamazsa boş kalır)",
            "Halka arz iskontosu — Fiyat Tespit Raporu'ndan otomatik çıkarılmıştır",
            "Bağımsız, muhafazakar taban değer — √(22.5 × Hisse Başı Kâr × Hisse Başı Özkaynak). Arz Fiyatı hücresinin rengi bu değerle Çarpan Bazlı Değer'in alt-üst sınırına göre belirlenir.",
            "Bağımsız değer — Şirket EBITDA'sı × sektör medyan çarpanı, net borç düşülüp hisse sayısına bölünmüştür",
            "Fiyat Tespit Raporu — Resmi KAP bildirimi (varsa)",
        ]

        _rows_html = []
        for _, r in df_upcoming.iterrows():
            tarih_gosterim = str(r.get("Tarih", "") or "").split(" ")[0]
            kod = _html.escape(str(r.get("Kod", "") or ""))
            sirket = _html.escape(str(r.get("Sirket", "") or ""))
            durum = _html.escape(str(r.get("Durum", "") or ""))
            arz = r.get("Arz_Fiyati")
            iskonto = r.get("Iskonto_Orani")
            graham = r.get("Graham_Degeri")
            carpan = r.get("Carpan_Bazli_Deger")
            url = r.get("Fiyat_Tespit_URL", "") or ""
            arz_bg = _arz_renk(arz, graham, carpan)
            link_html = (f'<a href="{_html.escape(url)}" target="_blank">KAP\'ta Aç</a>'
                         if url else "—")
            _rows_html.append(f"""
            <tr>
                <td>{_html.escape(tarih_gosterim)}</td>
                <td>{kod}</td>
                <td>{sirket}</td>
                <td>{durum}</td>
                <td style="{arz_bg}">{_fmt_num(arz)}</td>
                <td>{_fmt_num(iskonto, "%")}</td>
                <td>{_fmt_num(graham)}</td>
                <td>{_fmt_num(carpan)}</td>
                <td>{link_html}</td>
            </tr>""")

        _thead = "".join(
            f'<th style="width:{w};" title="{_html.escape(tip)}">{_html.escape(baslik)}</th>'
            for (baslik, w), tip in zip(_basliklar, _tooltips)
        )

        st.markdown(f"""
        <style>
        @media (min-width: 769px) {{
            .block-container {{ padding-left: 2rem !important; padding-right: 2rem !important;
                                 max-width: 100% !important; }}
        }}
        .ha-tablo-wrap {{ overflow-x: auto; }}
        table.ha-tablo {{ width: 100%; min-width: 820px; border-collapse: collapse; table-layout: fixed;
                           font-size: 14.5px; }}
        table.ha-tablo th {{ background-color: #0d2b4e; color: #ffffff; text-align: left;
                              padding: 10px 12px; font-weight: 600; white-space: normal;
                              font-size: 13.5px; line-height: 1.3; }}
        table.ha-tablo td {{ padding: 10px 12px; border-bottom: 1px solid #e3e7ec;
                              white-space: normal; word-wrap: break-word;
                              vertical-align: top; color: #1a1a1a; line-height: 1.4; }}
        table.ha-tablo td:first-child {{ white-space: nowrap; }}
        table.ha-tablo tr:nth-child(even) {{ background-color: #f7f9fb; }}
        </style>
        <div class="ha-tablo-wrap">
        <table class="ha-tablo">
        <thead><tr>{_thead}</tr></thead>
        <tbody>{"".join(_rows_html)}</tbody>
        </table>
        </div>
        """, unsafe_allow_html=True)

        st.markdown(halka_arz_nasil_okunur_html(
            "<b>Diğer notlar:</b> Şirket bazlı getiri tahmini sunulmaz. Arz Fiyatı ve İskonto sütunları Fiyat Tespit "
            "Raporu PDF'inden otomatik çıkarılır; bazı raporlarda biçim farkı nedeniyle boş kalabilir. İskonto oranı "
            "yalnızca aracı kurumun hesapladığı değere göre uygulanan indirim yüzdesidir, arz sonrası fiyat performansını "
            "göstermez. \"Fiyat Tespit Raporu\" sütunundaki bağlantı KAP'ın resmi belgesine götürür (henüz "
            "yayınlanmamışsa boş görünür). Ayrıntı için <a href='https://www.kap.org.tr/tr/bildirim-sorgu' "
            "target='_blank'>KAP Bildirim Sorgulama</a> sayfasına bakabilirsiniz."), unsafe_allow_html=True)
    else:
        st.info("Şu anda takip edilen yeni halka arz başvurusu bulunmuyor.")

    st.divider()

    # ── Mevcut: XHARZ Endeks Üyeleri (borsada işlem gören, son 2 yıl) ────────
    st.subheader("XHARZ Endeks Üyeleri")
    st.caption("BIST Halka Arz Endeksi (XHARZ) üyeleri — Borsa İstanbul Endeksler.xlsx kaynağından. Her 4 saatte bir güncellenir.")

    # ── Kontroller ──────────────────────────────────────────
    ha_col1, ha_col2 = st.columns([4, 1])
    with ha_col1:
        ha_ara = st.text_input("Ara (ticker veya şirket adı)", placeholder="GUNDG, Güldoğdu...", key="ha_ara")
    with ha_col2:
        st.markdown("<br>", unsafe_allow_html=True)
        ha_refresh = st.button("Yenile", key="ha_refresh", width='stretch')

    # ── Veri yükle ──────────────────────────────────────────
    try:
        from halka_arz_client import fetch_ipo_list, get_ipo_summary
        with st.spinner("XHARZ üye listesi yükleniyor..."):
            df_ipo = fetch_ipo_list(force_refresh=ha_refresh, df_uni_hazir=df_uni)
        ha_error = None
    except Exception as _ha_ex:
        df_ipo = pd.DataFrame()
        ha_error = str(_ha_ex)

    if ha_error:
        st.error(f"Hata: {ha_error}")
        st.stop()

    if df_ipo.empty:
        st.warning(
            "Veri yüklenemedi. Olası nedenler:\n"
            "- `Endeksler.xlsx` klasörde yok\n"
            "- Borsa İstanbul'a bağlanılamıyor\n\n"
            "Çözüm: borsaistanbul.com -> Endeksler -> Excel olarak indir -> "
            "klasöre `Endeksler.xlsx` adıyla kaydet."
        )
        st.stop()

    # v2.0.7.402 (Bahri'nin talebi): Arz Fiyati / Iskonto / Graham / Carpan sutunlari XHARZ tablosunda KALICI
    # (degeri olmayan hucre bos). Ek olarak, endeks revizyonu gecikmesi yuzunden XHARZ listesinde HENUZ olmayan
    # ama islem goren ve arsivde adi tam eslesen yeni halka arzlar tabloya eklenir (ozet metrikler yalniz
    # gercek XHARZ uyelerini sayar).
    try:
        from upcoming_ipo_client import xharz_ipo_degerlerini_ekle
        df_ipo, _df_ha_ek = xharz_ipo_degerlerini_ekle(df_ipo, df_uni)
    except Exception:
        _df_ha_ek = pd.DataFrame()
        for _k in ("Arz_Fiyati", "Iskonto_Orani", "Graham_Degeri", "Carpan_Bazli_Deger", "Fiyat_Tespit_URL"):
            if _k not in df_ipo.columns:
                df_ipo[_k] = None

    # ── Özet metrikler ──────────────────────────────────────
    n_fiyatli = len(df_ipo[df_ipo.get("Son_Fiyat", pd.Series([0]*len(df_ipo))).fillna(0) > 0]) if "Son_Fiyat" in df_ipo.columns else 0
    m1, m2, m3, m4 = st.columns(4)
    m1.metric("XHARZ Üye Sayısı", len(df_ipo))
    m2.metric("Fiyat Verisi Olan", n_fiyatli)
    if "Optima_Skor" in df_ipo.columns:
        ort_skor = df_ipo[df_ipo["Optima_Skor"] > 0]["Optima_Skor"].mean()
        m3.metric("Ort. Optima Skor", fmt_tr(ort_skor,1) if not pd.isna(ort_skor) else "—")
    if "Ret1M" in df_ipo.columns:
        ort_ret = df_ipo[df_ipo["Ret1M"] != 0]["Ret1M"].mean()
        m4.metric("Ort. 1A Getiri", fmt_tr_isaretli(ort_ret,2,yuzde=True) if not pd.isna(ort_ret) else "—")

    # ── Filtre ──────────────────────────────────────────────
    df_show = df_ipo.copy()
    if _df_ha_ek is not None and not _df_ha_ek.empty:
        df_show = pd.concat([df_show, _df_ha_ek], ignore_index=True)
    if ha_ara:
        mask = (
            df_show["Ticker"].str.upper().str.contains(ha_ara.upper(), na=False) |
            df_show["Şirket"].str.upper().str.contains(ha_ara.upper(), na=False)
        )
        df_show = df_show[mask]

    # Optima Skoru varsa sırala
    if "Optima_Skor" in df_show.columns:
        df_show = df_show.sort_values("Optima_Skor", ascending=False)

    st.caption(f"{len(df_show)} üye gösteriliyor")

    if df_show.empty:
        st.info("Arama sonucu bulunamadı.")
        st.stop()

    # v2.0.7.376: tedbir/KAP uyarisi (Uyari sutunu + ustte ozet)
    # v2.0.7.401 (Bahri'nin talebi): Halka Arz sayfasinda GENC VARLIK (260 islem gunu SINIRLI VERI) kisiti yok -
    # XHARZ uyeleri zaten yeni sirketlerdir. Tedbir/KAP uyarilari aynen gosterilir; yalniz SINIRLI VERI etiketi
    # bu sayfada ne sutunda ne seritte cikar. (Kural BIST/Optimizer/e-posta gibi diger yerlerde degismedi.)
    _ha_uyari = {k: v for k, v in _uyari_haritasi(df_uni).items() if v[0] != "SINIRLI VERİ"}
    df_show = df_show.copy()
    df_show["Uyari"] = df_show["Ticker"].astype(str).str.upper().map(lambda t: _ha_uyari.get(t, ("", ""))[0])
    _uyari_ozeti_goster(df_show["Ticker"].tolist(), _ha_uyari, sinirli_goster=False)

    # ── Tablo ───────────────────────────────────────────────
    # v2.0.7.403: ozel HTML tablo (bkz. _xharz_tablo_html): iki satirli basliklar, sirket adi sutunu yok,
    # sabit yuzde genislikler, yatay kaydirma yok.
    st.markdown(_xharz_tablo_html(df_show.reset_index(drop=True)), unsafe_allow_html=True)
    st.markdown(halka_arz_nasil_okunur_html(
        "<b>Tablo notları:</b> Şirket adı için hisse koduna fare ile gelin. Arz Fiyatı, İskonto, Graham ve Çarpan Bazlı "
        "Değer sütunları KAP Fiyat Tespit Raporu'ndan otomatik çıkarılır; rapor bulunamadığında ya da değer "
        "hesaplanamadığında hücre boş kalır. <b>*</b> işaretli hisseler, borsada işlem görmeye başlamış ama XHARZ "
        "listesine henüz alınmamış yeni halka arzlardır."), unsafe_allow_html=True)

    # ── CSV indir ────────────────────────────────────────────
    csv_bytes = df_show.to_csv(index=False).encode("utf-8-sig")
    st.download_button(
        "CSV İndir",
        data=csv_bytes,
        file_name=f"xharz_{datetime.now().strftime('%Y%m%d')}.csv",
        mime="text/csv"
    )

# ══════════════════════════════════════════════════════════════
# TEMETTÜ
# ══════════════════════════════════════════════════════════════
elif page=="Temettü":
    from datetime import datetime
    st.title("Temettü Takip")
    st.caption("BIST Temettü Endeksi (XTMTU) üyeleri — KAP verisi. Temettü bilgisi yfinance'den çekilir. Her 4 saatte bir güncellenir.")

    # ── Kontroller ───────────────────────────────────────────
    tm_col1, tm_col2 = st.columns([4, 1])
    with tm_col1:
        tm_ara = st.text_input("Ara (ticker veya şirket adı)", key="tm_ara",
                               placeholder="THYAO, Türk Hava...")
    with tm_col2:
        st.markdown("<br>", unsafe_allow_html=True)
        tm_refresh = st.button("Yenile", key="tm_refresh", width='stretch')

    # ── Veri yükle ───────────────────────────────────────────
    try:
        from temettu_client import fetch_temettu_list
        with st.spinner("XTMTU verileri yükleniyor..."):
            df_tm = fetch_temettu_list(force_refresh=tm_refresh, df_uni_hazir=df_uni)
        tm_error = None
    except Exception as _tm_ex:
        df_tm = pd.DataFrame()
        tm_error = str(_tm_ex)

    if tm_error:
        st.error(f"Hata: {tm_error}")
        st.stop()

    if df_tm.empty:
        st.warning("XTMTU verisi çekilemedi. İnternet bağlantısını kontrol edin.")
        st.stop()

    # ── Özet metrikler ───────────────────────────────────────
    n_temettu   = len(df_tm[df_tm.get("div_yield", pd.Series([0]*len(df_tm))).fillna(0) > 0]) if "div_yield" in df_tm.columns else 0
    ort_verim   = df_tm[df_tm["div_yield"] > 0]["div_yield"].mean() if "div_yield" in df_tm.columns else 0
    maks_verim  = df_tm["div_yield"].max() if "div_yield" in df_tm.columns else 0
    ex_yakinda  = 0
    if "ex_date" in df_tm.columns:
        try:
            from datetime import datetime, timedelta
            bugun = datetime.now()
            for ed in df_tm["ex_date"]:
                try:
                    d = datetime.strptime(str(ed), "%d.%m.%Y")
                    if bugun <= d <= bugun + timedelta(days=30):
                        ex_yakinda += 1
                except Exception:
                    pass
        except Exception:
            pass

    m1, m2, m3, m4 = st.columns(4)
    m1.metric("XTMTU Üye Sayısı",   len(df_tm))
    m2.metric("Temettü Verisi Olan", n_temettu)
    m3.metric("Ort. Temettü Verimi", f"%{fmt_tr(ort_verim,2)}" if ort_verim else "—")
    m4.metric("30 Gün İçinde Ex-Date", ex_yakinda)

    # ── Filtre ───────────────────────────────────────────────
    df_show = df_tm.copy()
    if tm_ara:
        mask = (
            df_show["Ticker"].str.upper().str.contains(tm_ara.upper(), na=False) |
            df_show["Şirket"].str.upper().str.contains(tm_ara.upper(), na=False)
        )
        df_show = df_show[mask]

    st.caption(f"{len(df_show)} şirket gösteriliyor — Ex-date'e göre sıralı (yakın tarih üste), ardından temettü verimine göre")

    if df_show.empty:
        st.info("Arama sonucu bulunamadı.")
        st.stop()

    # ── Tablo ────────────────────────────────────────────────
    # v2.0.4.25: Halka Arz sayfasindaki gibi st.dataframe (dinamik sutun
    # genislikleri -> yatay scroll) sabit genislikli HTML tabloya cevrildi.
    # Ayrica Ex-Date'e 14 gun veya daha az kalan satirlar renkle vurgulaniyor
    # (temettu hakkindan faydalanmak icin o tarihten once alinmis olmasi
    # gerektigi icin bu "aksiyon alinabilir" bir sinyal - Halka Arz'daki
    # Arz Fiyati renklendirmesiyle ayni mantik: bagimsiz bir sinyali goze
    # carpacak sekilde one cikarmak).
    import html as _html
    from datetime import datetime as _dt, timedelta as _td

    def _fmt_num(v, suffix="", ondalik=2):
        if v is None or (isinstance(v, float) and pd.isna(v)):
            return "—"
        return f"{v:,.{ondalik}f}{suffix}".replace(",", "X").replace(".", ",").replace("X", ".")

    def _exdate_renk(ex_date_str):
        """Ex-Date'e 14 gun veya daha az varsa turuncumsu vurgu (yakinda
        temettu hakki dusuyor - hisseyi elde tutmak/almak icin son gunler).
        Tarih gecmisse renklendirme yapilmaz (zaten gecmis kayittir)."""
        if not ex_date_str:
            return ""
        try:
            d = _dt.strptime(str(ex_date_str), "%d.%m.%Y")
            bugun = _dt.now()
            if bugun <= d <= bugun + _td(days=14):
                return "background-color:#fff3e0;"
        except Exception:
            pass
        return ""

    _kolonlar = []  # (anahtar, baslik, genislik, tooltip, hizalama)
    if "Ticker" in df_show.columns:
        _kolonlar.append(("Ticker", "Ticker", "6%", "", "nowrap"))
    if "Şirket" in df_show.columns:
        _kolonlar.append(("Şirket", "Şirket", "15%", "", ""))
    if "Son_Fiyat" in df_show.columns:
        _kolonlar.append(("Son_Fiyat", "Fiyat (₺)", "8%", "Son kapanış fiyatı", ""))
    if "div_per_share" in df_show.columns:
        _kolonlar.append(("div_per_share", "Temettü/Hisse (₺)", "10%",
                           "Hisse başına ödenen/duyurulan brüt temettü tutarı (yfinance)", ""))
    if "div_yield" in df_show.columns:
        _kolonlar.append(("div_yield", "Temettü Verimi %", "9%",
                           "Temettü/Hisse ÷ Fiyat × 100", ""))
    if "ex_date" in df_show.columns:
        _kolonlar.append(("ex_date", "Ex-Date", "9%",
                           "Haklardan düşme tarihi — temettüyü almak için bu tarihten önce hisseye sahip olunmalı", "nowrap"))
    if "Durum" in df_show.columns:
        _kolonlar.append(("Durum", "Durum", "11%",
                           "Yaklaşıyor: ex-date bugün veya ileride. Geçti: ex-date geçmişte kalmış (referans amaçlı gösterilir).", "nowrap"))
    if "frequency" in df_show.columns:
        _kolonlar.append(("frequency", "Sıklık", "6%", "Temettü ödeme sıklığı", ""))
    if "Ret1M" in df_show.columns:
        _kolonlar.append(("Ret1M", "1A Getiri %", "8%", "Son 1 aylık fiyat getirisi", ""))
    if "Optima_Skor" in df_show.columns:
        _kolonlar.append(("Optima_Skor", "Optima Skor", "8%",
                           "TrendSurf Optima bileşik puanı (0-100)", ""))
    if "Toplam_Getiri" in df_show.columns:
        _kolonlar.append(("Toplam_Getiri", "Tahmini Toplam Getiri %", "8%",
                           "1 Aylık Momentum + Temettü Verimi (gösterge, yatırım tavsiyesi değildir)", ""))
    # v2.0.7.376: tedbir/KAP uyarisi sutunu + ustte ozet
    _tm_uyari = _uyari_haritasi(df_uni)
    if "Ticker" in df_show.columns:
        _kolonlar.append(("Uyari", "Uyarı", "9%",
                           "SPK tedbiri / KAP uyarısı veya KAP bilgi notu (imleci rozetin üzerine getirin)", "nowrap"))
        _uyari_ozeti_goster(df_show["Ticker"].tolist(), _tm_uyari)
    if "KAP_URL" in df_show.columns:
        _kolonlar.append(("KAP_URL", "KAP", "9%", "Kamuyu Aydınlatma Platformu şirket sayfası", ""))

    _thead = "".join(
        f'<th style="width:{w};" title="{_html.escape(tip)}">{_html.escape(baslik)}</th>'
        for (_, baslik, w, tip, _hiz) in _kolonlar
    )

    _rows_html = []
    for _, r in df_show.iterrows():
        ex_date_val = r.get("ex_date") if "ex_date" in df_show.columns else None
        exdate_bg = _exdate_renk(ex_date_val)
        _tds = []
        for anahtar, _baslik, _w, _tip, hiz in _kolonlar:
            v = r.get(anahtar)
            if anahtar in ("Ticker", "Şirket", "frequency"):
                deger = _html.escape(str(v)) if v is not None and not (isinstance(v, float) and pd.isna(v)) else "—"
            elif anahtar == "ex_date":
                _bos = v is None or (isinstance(v, float) and pd.isna(v)) or str(v).strip() == "" or str(v).lower() == "nan"
                deger = "—" if _bos else _html.escape(str(v))
            elif anahtar == "Durum":
                _durum_stil = {"Yaklaşıyor": ("#c8e6c9", "#1b5e20"),
                               "Geçti":      ("#e0e0e0", "#616161")}.get(str(v))
                _durum_txt = _html.escape(str(v)).upper() if v is not None else "—"
                if _durum_stil:
                    _bgc, _fgc = _durum_stil
                    deger = (f'<span style="background:{_bgc};color:{_fgc};'
                             f'padding:4px 9px;border-radius:12px;font-size:12px;'
                             f'font-weight:700;letter-spacing:0.2px;'
                             f'display:inline-block;white-space:nowrap;">'
                             f'{_durum_txt}</span>')
                else:
                    deger = _durum_txt
            elif anahtar == "div_per_share":
                deger = _fmt_num(v, ondalik=4)
            elif anahtar == "div_yield":
                deger = _fmt_num(v, suffix="%")
            elif anahtar == "Ret1M":
                deger = _fmt_num(v, suffix="%")
            elif anahtar == "Optima_Skor":
                deger = _fmt_num(v, ondalik=1)
            elif anahtar == "Toplam_Getiri":
                deger = _fmt_num(v, suffix="%")
            elif anahtar == "Uyari":
                _u = _tm_uyari.get(str(r.get("Ticker")).upper())
                deger = _uyari_rozet_html(_u[0], _u[1]) if _u else "—"
            elif anahtar == "KAP_URL":
                _bos = v is None or (isinstance(v, float) and pd.isna(v)) or str(v).strip() == "" or str(v).lower() == "nan"
                deger = ("—" if _bos else f'<a href="{_html.escape(str(v))}" target="_blank">Görüntüle</a>')
            else:
                deger = _fmt_num(v)
            nowrap = "white-space:nowrap;" if hiz == "nowrap" else ""
            bg = exdate_bg if anahtar == "ex_date" else ""
            stil = f' style="{bg}{nowrap}"' if (bg or nowrap) else ""
            _tds.append(f"<td{stil}>{deger}</td>")
        _rows_html.append(f"<tr>{''.join(_tds)}</tr>")

    st.markdown(f"""
    <style>
    @media (min-width: 769px) {{
        .block-container {{ padding-left: 2rem !important; padding-right: 2rem !important;
                             max-width: 100% !important; }}
    }}
    .tm-tablo-wrap {{ overflow-x: auto; }}
    table.tm-tablo {{ width: 100%; min-width: 900px; border-collapse: collapse; table-layout: fixed;
                       font-size: 14.5px; }}
    table.tm-tablo th {{ background-color: #0d2b4e; color: #ffffff; text-align: left;
                          padding: 10px 12px; font-weight: 600; white-space: normal;
                          font-size: 13.5px; line-height: 1.3; }}
    table.tm-tablo td {{ padding: 10px 12px; border-bottom: 1px solid #e3e7ec;
                          white-space: normal; word-wrap: break-word;
                          vertical-align: top; color: #1a1a1a; line-height: 1.4; }}
    table.tm-tablo tr:nth-child(even) {{ background-color: #f7f9fb; }}
    </style>
    <div class="tm-tablo-wrap">
    <table class="tm-tablo">
    <thead><tr>{_thead}</tr></thead>
    <tbody>{"".join(_rows_html)}</tbody>
    </table>
    </div>
    """, unsafe_allow_html=True)

    st.markdown(
        "<div style='color:#333333; font-size:14px; line-height:1.6; margin-top:10px;'>"
        "<b>Bu tablo nedir:</b> BIST Temettü Endeksi (XTMTU) üyesi şirketlerin temettü "
        "getirisini ve kısa vadeli fiyat momentumunu bir arada gösterir — düzenli nakit "
        "temettü dağıtan şirketleri karşılaştırmak için kullanılır."
        "<br><br>"
        "<b>Nasıl okunur:</b> "
        "<span style='background-color:#fff3e0;'>Turuncu</span> vurgulu Ex-Date hücreleri, "
        "haklardan düşme tarihine 14 gün veya daha az kaldığını gösterir — temettüyü almak "
        "için hisseye bu tarihten <i>önceki</i> günün kapanışında sahip olunması gerekir; "
        "ex-date'te veya sonrasında alım o dönemin temettüsünü kaçırır. "
        "<b>Temettü Verimi %</b>, Temettü/Hisse ÷ Fiyat oranıdır — sırf fiyat artışından değil, "
        "düzenli nakit dağıtımından elde edilen getiriyi ölçer. "
        "<b>Tahmini Toplam Getiri %</b> = 1 Aylık Momentum + Temettü Verimi; kaba bir gösterge "
        "olup kesin bir öngörü değildir, çünkü 1 aylık kısa vadeli hareketi yıllık bir oranla topluyor."
        "<br><br>"
        "<b>Nasıl kullanılır — üç yöntem:</b>"
        "<br>"
        "<b>1. Temettü geliri hesabı:</b> Bütçe × Temettü Verimi % = o hisseye "
        "yatırılırsa yıllık beklenen brüt nakit temettü tutarı (stopaj bu hesaba dahil değildir, "
        "ayrıca düşülmelidir)."
        "<br>"
        "<b>2. Ex-date takvimi:</b> Yaklaşan (turuncu vurgulu) ve yüksek verimli satırları "
        "filtreleyerek, o ayki temettü hakkını kaçırmadan almak istenen hisselerin bir listesini "
        "çıkarmak için kullanılabilir."
        "<br>"
        "<b>3. Kalite filtresi:</b> Sadece en yüksek Temettü Verimi %'ne bakmak yanıltıcı "
        "olabilir — bazen düşen fiyat verimi yapay olarak şişirir. Optima Skor ve 1A Getiri "
        "sütunlarıyla birlikte değerlendirip, \"yüksek verim + pozitif/nötr momentum + makul "
        "Optima Skor\" kombinasyonunu arayan bir eleme yapılabilir."
        "<br><br>"
        "Buradaki hiçbir sayı yatırım tavsiyesi değildir — geçmiş/duyurulmuş verilerin "
        "matematiksel bir özetidir."
        "</div>", unsafe_allow_html=True
    )

    # ── CSV indir ────────────────────────────────────────────
    csv_bytes = df_show.to_csv(index=False).encode("utf-8-sig")
    st.download_button(
        "CSV İndir",
        data=csv_bytes,
        file_name=f"xtmtu_{datetime.now().strftime('%Y%m%d')}.csv",
        mime="text/csv"
    )


elif page=="Makro Göstergeler":
    st.title("Makro Göstergeler")
    st.caption("MKK Veri Analiz Platformu (VAP) — Türkiye sermaye piyasası yatırımcı ve saklama istatistikleri. Haftalık güncellenir.")

    st.subheader("VAP — Veri Analiz Platformu")
    st.markdown(
        "MKK (Merkezi Kayıt Kuruluşu) tarafından yönetilen VAP, Türkiye sermaye piyasasına ait "
        "yatırımcı sayıları, saklama değerleri, yerli/yabancı analizleri ve endeks bazlı verileri "
        "haftalık olarak yayınlamaktadır. Aşağıdaki bağlantılardan ilgili sayfaya doğrudan ulaşabilirsiniz."
    )

    VAP_LINKS = [
        {
            "baslik": "Genel Bakış",
            "aciklama": "Toplam yatırımcı, bakiyeli hesap sayısı ve saklanan menkul kıymet değeri.",
            "url": "https://www.vap.org.tr/",
        },
        {
            "baslik": "Yaş Grupları Bazında Yatırımcı Sayıları",
            "aciklama": "Demografik dağılım — yaş grubu ve cinsiyet bazında yatırımcı profili.",
            "url": "https://www.vap.org.tr/yas-gruplari-bazinda-yatirimci-sayilari",
        },
        {
            "baslik": "Yerli / Yabancı Pay Senedi Analizi",
            "aciklama": "Yerli ve yabancı yatırımcıların pay senedi portföy dağılımı.",
            "url": "https://www.vap.org.tr/yerli-yabanci-pay-senedi-analizi",
        },
        {
            "baslik": "Yabancı Yatırımcı Sayıları (İlk 10 Ülke)",
            "aciklama": "Ülke bazında yabancı yatırımcı sayıları ve portföy değerleri.",
            "url": "https://www.vap.org.tr/pay-senedi-yabanci-yatirimci-sayilari-ilk-10-ulke",
        },
        {
            "baslik": "BIST Endeksleri Bazında Portföy Değerleri",
            "aciklama": "9 farklı BIST endeksi için yatırımcı sayısı ve portföy değeri.",
            "url": "https://www.vap.org.tr/bist-endeksleri-bazinda-portfoy-degerleri",
        },
        {
            "baslik": "Dönemsel Finansal Oranlar",
            "aciklama": "BIST şirketlerinin F/K, PD/DD, temettü verimi gibi finansal oranları.",
            "url": "https://www.vap.org.tr/donemsel-finansal-oranlar",
        },
        {
            "baslik": "REKS — Risk İştahı Endeksi",
            "aciklama": "Türkiye sermaye piyasası risk iştahı endeksi ve tarihsel trendi.",
            "url": "https://www.vap.org.tr/reks",
        },
        {
            "baslik": "MKK Aylık Piyasa Bülteni",
            "aciklama": "Yatırımcı ve piyasa verilerinin aylık özet raporu (PDF).",
            "url": "https://www.mkk.com.tr/veri-hizmetleri/mkk-aylik-piyasa-bulteni",
        },
    ]

    _makro_cols = st.columns(2)
    for _mi, _link in enumerate(VAP_LINKS):
        with _makro_cols[_mi % 2]:
            st.markdown(
                f'''<a href="{_link['url']}" target="_blank" style="text-decoration:none;">
                <div style="background:#fff;border:1.5px solid #c8d6e8;border-radius:10px;
                            padding:16px 18px;margin-bottom:14px;cursor:pointer;">
                    <div style="font-size:14px;font-weight:700;color:#1b2a4a;
                                margin-bottom:6px;">{_link['baslik']}</div>
                    <div style="font-size:12px;color:#6c7a9c;">{_link['aciklama']}</div>
                </div></a>''',
                unsafe_allow_html=True
            )

    st.divider()
    st.subheader("Güncel Piyasa Verileri (MKK)")
    st.markdown("_Güncel veriler için yukarıdaki VAP bağlantılarını kullanın._")

    _mkk_cols = st.columns(5)
    _mkk_data = [
        ("Saklanan MK Değeri", "35,14 Trilyon ₺"),
        ("Toplam Yatırımcı",   "38,57 Milyon"),
        ("Toplam Hesap",       "92,60 Milyon"),
        ("Bakiyeli Yatırımcı", "10,64 Milyon"),
        ("Bakiyeli Hesap",     "15,45 Milyon"),
    ]
    for _col, (_lbl, _val) in zip(_mkk_cols, _mkk_data):
        with _col:
            st.metric(_lbl, _val)
    st.caption("Kaynak: vap.org.tr | MKK Merkezi Kayıt Kuruluşu. Veriler haftalık güncellenmektedir.")

elif page=="SonDakika Haberleri":
    # v2.0.7.160 (Bahri'nin talebi, 19 Ağustos 2026 — "durumun stabil
    # olduğunu nasıl görebilirim diye düşünürken haber sayfası fikri
    # oluşmaya başladı"): Beklenti Modu'nun izlediği haber akışının
    # kendisi. AMAÇ: "hiçbir şey olmuyor" bilgisini görünür kılmak —
    # sistem sessizse bunun sebebi sistemin çalışmaması değil, gerçekten
    # sakin olması. Bahri'nin kararı: TÜM akış gösterilir, ama ön-filtreye
    # takılan (piyasa etkisi olası) haberler AYRICA ÜSTTE işaretli durur.
    st.title("SonDakika Haberleri")
    st.caption("Beklenti Modu'nun 10 dakikada bir taradığı kaynaklar — en yeni haber en üstte")

    try:
        from db import get_haber_akisi

        # v2.0.7.168: bu sayfadayken yapılan HER etkileşim (scroll'a bağlı
        # rerun, başka bir widget tıklaması vb.) öncesinde önbelleksiz
        # olarak 300 satıra kadar sorgu atılıyordu. 20 saniyelik önbellek
        # eklendi - haber akışı zaten en hızlı 2 saatte bir tazeleniyor,
        # 20 saniyelik gecikme hiçbir bilgiyi geciktirmiyor.
        @st.cache_data(ttl=20, show_spinner=False)
        def _haber_akisi_onbellekli():
            return get_haber_akisi(saat=48, limit=300)

        _akis = _haber_akisi_onbellekli()
    except Exception as _hak_err:
        _akis = []
        st.error(f"Haber akışı okunamadı: {_hak_err}")

    if not _akis:
        st.info(
            "Henüz haber akışı birikmemiş. Haber izleme betiği GitHub "
            "Actions'ta 10 dakikada bir çalışıyor — ilk tur tamamlandıktan "
            "sonra buraya haberler düşmeye başlar."
        )
    else:
        _ilgili = [h for h in _akis if h.get("eslesen_kalip")]
        _digerleri = [h for h in _akis if not h.get("eslesen_kalip")]

        # ── Durum özeti: Bahri'nin asıl sorusuna doğrudan cevap ──────
        _c1, _c2, _c3 = st.columns(3)
        _c1.metric("Son 48 saatte taranan", len(_akis))
        _c2.metric("Filtreye takılan", len(_ilgili))
        _c3.metric("Onay bekleyen tespit", len(_bekleyen_tespitler))
        if not _ilgili:
            st.success(
                "Son 48 saatte hiçbir haber izlenen 6 kalıbın anahtar "
                "kelimelerine takılmadı."
            )
        st.divider()

        def _haber_satiri(_h, _isaretli=False):
            _bas = _h.get("baslik_tr") or _h.get("baslik") or ""
            _zaman = _h.get("zaman")
            try:
                _zaman_str = _zaman.strftime("%d.%m.%Y %H:%M")
            except Exception:
                _zaman_str = str(_zaman or "")
            _kalip_etiket = ""
            if _isaretli and _h.get("eslesen_kalip"):
                _kalip_adlari = [_KALIP_ISIM.get(_k.strip(), _k.strip())
                                 for _k in str(_h["eslesen_kalip"]).split(",") if _k.strip()]
                _kalip_etiket = " · Kalıp: " + ", ".join(_kalip_adlari)
            if _h.get("haber_url"):
                st.markdown(f"[{_bas}]({_h['haber_url']})")
            else:
                st.markdown(_bas)
            # v2.0.7.179 (Bahri'nin talebi, 21 Ağustos 2026 — "başlığı
            # çevirebiliyorsak özeti de çevirebiliriz"): başlığın hemen
            # altında, RSS kaynağının kendi kısa özeti (çevrilmişse
            # Türkçesi, değilse orijinali) gösteriliyor - HABERİN TAMAMI
            # DEĞİL, sadece kaynağın verdiği 1-3 cümlelik özet (telif
            # açısından kaynağa link vermeye devam ediyoruz, tam metni
            # ASLA kazımıyoruz/göstermiyoruz - bkz. PROJE_NOTLARI.md).
            _ozet_goster = _h.get("ozet_tr") or _h.get("ozet") or ""
            if _ozet_goster:
                st.caption(_ozet_goster)
            _cev_not = ""
            if _h.get("baslik_tr"):
                _cev_not = " · Türkçeye çevrildi"
            st.caption(f"{_h.get('kaynak','')} · {_zaman_str}{_kalip_etiket}{_cev_not}")

        if _ilgili:
            st.subheader("Anahtar kelime filtresine takılan haberler")
            st.caption(
                "Bu bölüm bir DEĞERLENDİRME DEĞİL, sadece kaba bir eleme. "
                "Buradaki haberlerin çoğunun piyasayla ilgisi olmayabilir — "
                "listede olmak yalnızca haberin metninde kalıbın anahtar "
                "kelimelerinden biri geçtiği anlamına gelir. Gerçek "
                "değerlendirmeyi AI doğrulaması yapar; Optima Skor'a etki "
                "etmesi için oradan da geçip SİZİN onayınızı alması gerekir."
            )
            for _h in _ilgili:
                with st.container(border=True):
                    _haber_satiri(_h, _isaretli=True)
            st.divider()

        st.subheader("Tüm akış")
        for _h in _digerleri:
            _haber_satiri(_h)

        st.divider()
        st.caption(
            "Kaynaklar: BBC World, Investing.com TR, "
            "Sözcü Ekonomi, Euronews Türkçe, "
            "NPR Business, Handelsblatt "
            "Finanzen (Almanya), Sky News, BBC Business, Sky News Business "
            "(İngiltere), ABC News Australia (Avustralya), Euronews "
            "(pan-Avrupa), ANSA (İtalya), Meduza (Rusya), CBC Business "
            "(Kanada), Yle News (Finlandiya), RTÉ Business (İrlanda), "
            "Africanews (pan-Afrika), Philippine Star Business "
            "(Filipinler), TCMB Basın Duyuruları. "
            "Türkçe olmayan kaynaklar (İngilizce, Almanca, İtalyanca, "
            "Rusça) Türkçeye çevrilir; diğerleri zaten Türkçe yayın "
            "yapar. Çeviri günlük bir AI bütçesine tabidir — bütçe "
            "dolarsa başlık orijinal dilinde kalır, haber izleme durmaz. "
            "Akış 7 gün saklanır."
        )

# ══════════════════════════════════════════════════════════════
# ABONELİK
# ══════════════════════════════════════════════════════════════
# v2.0.7.206 (Bahri'nin talebi, 27 Ağustos 2026 — "diğer aboneler
# artık kendi optima skorlarını son dakika haberlerine göre nasıl
# oluşturabilecekler? ... ayrı bir 'abonelik' menüsü oluştursak mı"):
# v2.0.7.203'te tespit onayı/Optima Skor kişiye özel hale getirilmişti
# ama "Varsayılan Skor" sıfırlama düğmesi SADECE Admin Panel'de
# (admin.py) vardı - admin OLMAYAN aboneler kendi onaylarını
# yönetebilecekleri bir arayüze hiç sahip değildi. Bu sayfa TÜM
# kullanıcılara (admin dahil) açık - herkes SADECE KENDİ onaylarını
# görür/yönetir, admin.py'deki gibi başka bir kullanıcının onayına
# dokunulamaz.
elif page=="Abonelik":
    st.title("Abonelik")
    st.caption(f"{_cur_user['full_name']} — {plan_badge.get(_cur_user['plan'], _cur_user['plan'])}")

    # v2.0.7.214 (Bahri'nin talebi, 29 Ağustos 2026 — "Abonelik
    # Ayarları'na profil bilgileri, iletişim bilgileri, şifre
    # değişikliği eklensin, kalıp ayarları eskisi gibi admin panelinde
    # kalsın"). v2.0.7.471 (22 Aralık 2026): Bahri'nin yeni kararıyla
    # Kalıp Yönetimi BU SAYFAYA taşındı (sayfanın sonu) ve puanlar kişiye
    # özel oldu; Haber Akışı Bakımı admin.py'de. Bu sayfaya sadece
    # HER kullanıcının (admin dahil) kendi hesabına yönelik ayarlar
    # eklendi.
    st.divider()
    st.markdown("**Profil Bilgileri**")
    from auth import kullanici_profil_guncelle, kullanici_sifre_degistir
    with st.form("abonelik_profil_form"):
        _yeni_ad = st.text_input("Ad Soyad", value=_cur_user.get("full_name", ""))
        _yeni_tel = st.text_input("Telefon (opsiyonel)", value=_cur_user.get("phone_number") or "",
                                   placeholder="ör. 0555 123 45 67")
        _profil_kaydet = st.form_submit_button("Profili Kaydet")
    if _profil_kaydet:
        if not _yeni_ad.strip():
            st.error("Ad Soyad boş bırakılamaz.")
        elif kullanici_profil_guncelle(_cur_user["id"], _yeni_ad, _yeni_tel):
            st.cache_data.clear()
            st.success("Profil bilgileri güncellendi.")
        else:
            st.error("Güncellenemedi - sunucu hatası (loglara bakılmalı).")

    st.divider()
    st.markdown("**İletişim Bilgileri**")
    st.text_input("E-posta", value=_cur_user.get("email", ""), disabled=True,
                   help="E-posta adresi güvenlik nedeniyle bu sayfadan değiştirilemez.")
    st.caption(
        "E-posta adresiniz giriş kimliğinizdir ve buradan değiştirilemez "
        "- değiştirmeniz gerekiyorsa admin ile iletişime geçin."
    )

    st.divider()
    st.markdown("**Şifre Değiştir**")
    with st.form("abonelik_sifre_form"):
        _eski_sifre = st.text_input("Mevcut Şifre", type="password")
        _yeni_sifre = st.text_input("Yeni Şifre (en az 6 karakter)", type="password")
        _yeni_sifre_tekrar = st.text_input("Yeni Şifre (tekrar)", type="password")
        _sifre_kaydet = st.form_submit_button("Şifreyi Değiştir")
    if _sifre_kaydet:
        if not _eski_sifre or not _yeni_sifre:
            st.error("Tüm alanları doldurun.")
        elif _yeni_sifre != _yeni_sifre_tekrar:
            st.error("Yeni şifreler eşleşmiyor.")
        else:
            _basarili_sifre, _mesaj_sifre = kullanici_sifre_degistir(
                _cur_user["id"], _eski_sifre, _yeni_sifre)
            if _basarili_sifre:
                st.success(_mesaj_sifre)
            else:
                st.error(_mesaj_sifre)

    st.divider()
    st.markdown("**Otomatik Haber Tespiti ve Optima Skor**")
    st.caption(
        "TrendSurf Optima, önemli haberleri tespit edip size onay için "
        "sunar (bkz. Ana Sayfa'daki pop-up ve 'Onay Bekleyen Otomatik "
        "Tespitler' bölümü). Bu tamamen KİŞİSELDİR: bir haberi "
        "onaylamanız SADECE SİZİN Optima Skorunuzu etkiler - diğer "
        "abonelerin skorunu değiştirmez, onlar da aynı haberi kendi "
        "başlarına görüp kendi kararlarını vermek zorundadır."
    )

    try:
        from db import get_onaylanmis_tespitler as _got_abonelik, tum_onaylanan_etkileri_sifirla as _tos_abonelik
        _benim_onaylarim = _got_abonelik(_cur_user["id"]) if _cur_user else []
    except Exception:
        _benim_onaylarim = []

    _ac1, _ac2 = st.columns(2)
    _ac1.metric("Şu an aktif onayınız", len(_benim_onaylarim))

    if _benim_onaylarim:
        with st.expander(f"Aktif onaylarınızın listesi ({len(_benim_onaylarim)})"):
            for _t in _benim_onaylarim:
                st.caption(f"- {_t.get('kalip_key', '')}: {_t.get('haber_basligi', '')}")

    st.divider()
    if st.button("Varsayılan Skor", key="abonelik_varsayilan_skor_btn"):
        _etkilenen_ab = _tos_abonelik(_cur_user["id"] if _cur_user else None)
        if _etkilenen_ab < 0:
            st.error("Sıfırlanamadı - veritabanı hatası (sunucu loglarına bakılmalı).")
        elif _etkilenen_ab == 0:
            st.info("Zaten aktif bir onayınız yoktu - değişiklik yapılmadı.")
        else:
            st.cache_data.clear()
            st.success(
                f"{_etkilenen_ab} onayınız kaldırıldı - Optima Skorunuz "
                f"artık varsayılan (haber etkisi olmayan) haline döndü. "
                f"Bu SADECE sizin skorunuzu etkiledi, diğer abonelerin "
                f"onayları değişmedi.")
    st.caption(
        "Varsayılan Skor: şu an aktif (onayladığınız, süresi dolmamış) "
        "tüm haber tespiti etkilerinizi HEMEN kapatır - geçmiş kayıtlar "
        "silinmez, sadece SİZİN için etkileri durdurulur."
    )

    st.divider()
    if _cur_user:
        _KY.render(_cur_user)

elif page=="Yardım":
    is_admin = _cur_user.get("is_admin", False)

    # v2.0.4.45: Yardim sayfasi tamamen el kitaplarina cevrildi. Icerik,
    # ayri .md dosyalarindan okunuyor (app.py'yi sismemesi icin) - bu
    # dosyalar TrendSurf_Optima klasorunde app.py ile ayni dizinde
    # bulunmali: el_kitabi_abone.md / el_kitabi_admin.md. Ayrica orijinal
    # Word (.docx) dosyalarini indirebilmek icin bir buton da ekleniyor.
    import os as _os_yk

    if is_admin:
        _md_dosya = "el_kitabi_admin.md"
        _docx_dosya = "TrendSurf_Optima_Yonetici_El_Kitabi.docx"
        _baslik = "Admin El Kitabı"
        _altbaslik = "TrendSurf Optima — Sistem Mimarisi ve İşletim Kılavuzu (GİZLİ — yalnızca yönetici)"
    else:
        _md_dosya = "el_kitabi_abone.md"
        _docx_dosya = "TrendSurf_Optima_Abone_El_Kitabi.docx"
        _baslik = "Kullanıcı El Kitabı"
        _altbaslik = "TrendSurf Optima — Nasıl Kullanılır, Değerler Ne Anlama Gelir"

    st.title(_baslik)
    st.caption(_altbaslik)

    _md_yol = _os_yk.path.join(_os_yk.path.dirname(__file__), _md_dosya)
    _docx_yol = _os_yk.path.join(_os_yk.path.dirname(__file__), _docx_dosya)

    if _os_yk.path.exists(_docx_yol):
        with open(_docx_yol, "rb") as _f:
            st.download_button(
                "Word (.docx) olarak indir",
                data=_f.read(),
                file_name=_docx_dosya,
                mime="application/vnd.openxmlformats-officedocument.wordprocessingml.document",
            )

    st.divider()

    if _os_yk.path.exists(_md_yol):
        with open(_md_yol, "r", encoding="utf-8") as _f:
            _icerik = _f.read()
        st.markdown(_icerik, unsafe_allow_html=True)
    else:
        st.warning(f"El kitabı içerik dosyası bulunamadı: {_md_dosya}. Bu dosyanın app.py ile aynı klasörde olduğundan emin olun.")
