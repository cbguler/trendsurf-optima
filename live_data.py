"""
live_data.py - TrendSurf Optima v1.6+
=====================================
Borsapy tabanli canli veri katmani.

Birincil kaynak: borsapy 0.10+ (canlidoviz.com, BtcTurk, TradingView)
Yedek           : mevcut yfinance / Bigpara / TCMB modulleri (cagri disi)

Bu modul mevcut clientlari (bigpara_client, tcmb_client, tefas_client)
DEGISTIRMEZ. Sadece "once borsapy dene, basarisizsa CSV/yfinance kullan"
mantigini bir katman yukaridan ekler.

Borsapy kurulu degilse modul sessizce devre disi olur ve mevcut akis
hicbir degisiklik olmadan calismaya devam eder.

Lisans notu: borsapy "kisisel ve egitim amacli" kullanim icin lisanslidir.
Bu proje (TrendSurf Optima) kullanici tarafindan kisisel + aile aboneligi
icin gelistirilmistir, ticari kullanim soz konusu degildir.
"""

import streamlit as st
import pandas as pd
import time as _time

# ----------------------------------------------------------------------------
# v2.0.7.91 - KRITIK GUVENLIK KATMANI (Bahri'nin bulgusu: Butce Optimizasyonu
# ve genel sayfa yuklemesi dakikalarca takiliyordu, "Manage app" loglarinda
# 5 dakikalik (autorefresh araligiyla BIREBIR ORTUSEN) bosluklar goruldu).
# borsapy'nin bp.FX(...)/bp.Crypto(...).history() cagrilarinin HICBIRINDE
# zaman asimi koruması YOKTU - canlidoviz/BtcTurk yavas/yanitsiz kalirsa
# (bugun onlarca kez sorgulandiktan sonra olasi) TEK bir cagri bile
# dakikalarca (hatta suresiz) askida kalip TUM sayfayi (266 varlik icin
# calisan overlay) bekletebiliyordu. Asagidaki yardimci HER borsapy
# cagrisini ayri bir thread'de sinirli sureyle calistirir - zaman asimi
# olursa o tek varlik icin sessizce None doner, sayfa asla kilitlenmez.
# ----------------------------------------------------------------------------
def _borsapy_zaman_asimili(fn, timeout=10):
    """fn (parametresiz bir callable) icin zaman asimi korumasi. Basarili
    olursa fn()'in sonucunu, zaman asimi/hata olursa None dondurur."""
    from concurrent.futures import ThreadPoolExecutor, TimeoutError as _FutTimeout
    # v2.0.7.422 (20 Ekim 2026, Bahri'nin bulgusu - "Reddet cok uzun suruyor", loglarda
    # refresh_bist_selective 81-233 sn): ESKI kod `with ThreadPoolExecutor(...)` kullaniyordu;
    # with bloğundan cikarken executor takilan isin BITMESINI bekler (shutdown(wait=True)), yani
    # `result(timeout=...)` None dondurse bile fonksiyon zaman asimina ragmen is bitene kadar
    # donmuyordu (denendi: 2 sn asimi + 12 sn is = 12 sn). Artik wait=False: takilan is arka planda
    # kalir, cagiran HEMEN doner.
    _ex = ThreadPoolExecutor(max_workers=1)
    try:
        _gelecek = _ex.submit(fn)
        try:
            return _gelecek.result(timeout=timeout)
        except _FutTimeout:
            return None
    except Exception:
        return None
    finally:
        _ex.shutdown(wait=False, cancel_futures=True)


# ----------------------------------------------------------------------------
# v1.9.3 — PROFILLEME ARACI
# ----------------------------------------------------------------------------
# Her ana fonksiyon kendi son cagri suresini buraya yazar. Streamlit
# admin tanilama panelinden okunur. Sandboxa veya production'a ek bir
# bagimlilik yok; sadece dict + time.perf_counter.
_TIMINGS: dict = {}


def get_timings() -> dict:
    """Son cagrilarin sureleri (saniye). v1.9.3+ tanilama icin."""
    return dict(_TIMINGS)


def reset_timings() -> None:
    """Tanilama panelinden manuel temizleme icin."""
    _TIMINGS.clear()


def _timed_block(name: str):
    """Context manager - 'with _timed_block(\"refresh_bist\"):' kullanim."""
    class _T:
        def __enter__(self_):
            self_.t0 = _time.perf_counter()
            return self_
        def __exit__(self_, *exc):
            _TIMINGS[name] = _time.perf_counter() - self_.t0
            # Streamlit Cloud Logs'a da yansisin
            try:
                print(f"[timing] {name}: {_TIMINGS[name]:.3f}s")
            except Exception:
                pass
            return False
    return _T()


# ----------------------------------------------------------------------------
# Borsapy guvenli import
# ----------------------------------------------------------------------------
try:
    import borsapy as bp
    BORSAPY_OK = True
    BORSAPY_ERROR = None
    BORSAPY_VERSION = getattr(bp, "__version__", "0.10+")
except Exception as e:
    bp = None
    BORSAPY_OK = False
    BORSAPY_ERROR = str(e)
    BORSAPY_VERSION = None


# ----------------------------------------------------------------------------
# Sistemde takip edilmeyen varliklar (filter_universe ile evrenden cikariliyor)
# ----------------------------------------------------------------------------
# 1) USD bazli emtia filtresi (kullanici karari, 19-20 Haziran 2026 - VIII oturum)
#    Tarim emtialari ve enerji (Brent/WTI/Dogalgaz) Turkiye'de fiziki olarak
#    alinip-satilamayan, dunya borsalarinda USD ile fiyatlanan turetilmis
#    varliklardir; portfoye eklenebilir nitelikte degiller.
#
#    Paladyum ve Bakir geri eklendi: USD bazli olsa da degerli/endustriyel metal
#    olarak yatirim sayilabilir; worker.py CSV'ye yfinance ile yaziyor (× USDTRY).
#
# 2) v1.9.10 - Guvenilir TL fiyat kaynagi olmayan varliklar (27 Haziran 2026 - X oturum)
#    - ONS_ALTIN_TRY: canlidoviz.com "ons-altin" endpoint'i USD veriyor olabilir;
#      bu nedenle CSV ve UI'da gercek TL fiyatin yaklasik 1/47'si goruluyordu
#      (~106k TL gosterirken gercek ~188k TL/ons). Cozum: tamamen cikar.
#      Yatirimci ihtiyac duyarsa: gram altin × 31.1035 ile manuel hesap yapabilir.
#    - BNB: BtcTurk borsasinda BNB/TRY paritesi YOK (regulatif sebep, BtcTurk
#      Binance'in rakibi). borsapy.Crypto("BNBTRY") 404 doner, CSV'deki USD
#      fiyat TL etiketiyle gosteriliyordu (603 gorulurken gercek ~26.300 TL).
#      Cozum: tamamen cikar. Diger kriptolar (BTC, ETH, SOL, XRP, AVAX, vb.)
#      BtcTurk'ta TRY pariteleri var, dogru calismaya devam ediyor.
# ----------------------------------------------------------------------------
EXCLUDED_USD_COMMODITIES = {
    # USD bazli emtialar
    "BRENT_TRY", "PETROL_TRY", "DOGALGAZ_TRY",
    "BUGDAY_TRY", "MISIR_TRY", "SOYA_TRY", "KAKAO_TRY",
    # v1.9.10 - Guvenilir TL fiyat kaynagi olmayan varliklar
    "ONS_ALTIN_TRY",   # canlidoviz endpoint'i USD veriyor (~1/47 gosteriyordu)
    "BNB",             # BtcTurk'ta BNB/TRY paritesi yok (~1/44 gosteriyordu)
    # v2.0.7.38 - Bahri BtcTurk'un 185 TRY paritesini tek tek kontrol etti
    # (13 Temmuz): ICP/TRY YOK. BNB ile ayni durum - gecmis USD verisi
    # (yfinance) var ama gercek TL islem fiyati yok; sentetik USD*kur
    # cevrimi Bahri'nin temel ilkesi geregi YASAK. Fiyatsiz gorunmesindense
    # evrenden cikarilir.
    "ICP",             # BtcTurk'ta ICP/TRY paritesi yok (dogrulandi 13.07.2026)
}


# ----------------------------------------------------------------------------
# Ticker -> borsapy sembol esleme tablolari
# ----------------------------------------------------------------------------
# DOVIZ: "USDTRY" -> borsapy.FX("USD") (TRY zaten implicit)
_DOVIZ_TO_BP = {
    "USDTRY": "USD", "EURTRY": "EUR", "GBPTRY": "GBP",
    "JPYTRY": "JPY", "CHFTRY": "CHF", "AUDTRY": "AUD",
    "CADTRY": "CAD", "NZDTRY": "NZD", "NOKTRY": "NOK",
    "SEKTRY": "SEK", "DKKTRY": "DKK", "CNYTRY": "CNY",
    # v2.0.7.80 - KRITIK DUZELTME (Bahri'nin bulgusu, ZARTRY ornegi):
    # bu sozluk eskiden SADECE 12 ana dovizi taniyordu. 51 genisleme
    # dovizi (worker.py'de DOVIZ_GENISLEME) icin worker.py kendi
    # _canlidoviz_hesapla() fonksiyonuyla bp.FX(kod).history() ile GERCEK
    # tarihsel veri alabiliyordu (Harem'e ihtiyac yok - MADEN'deki 9
    # metal gibi dogrudan canlidoviz endpoint'i), ama Detay sayfasinin
    # kendi get_fx_history() fonksiyonu bu kodlari hic bilmedigi icin
    # dogrudan bp.FX(...) denemeden, guvenilmez tek-sembol yfinance
    # sorgusuna (\"ZARTRY=X\" gibi) dusuyordu - "gecmis fiyat verisi
    # yuklenemedi" hatasi ve bos MA/DD tablosunun sebebi buydu. Kodlar
    # worker.py'deki _DOVIZ_TRUNCGIL_KOD ile BIREBIR AYNI (tek kaynak).
    "RUBTRY": "RUB", "AEDTRY": "AED", "KWDTRY": "KWD", "ZARTRY": "ZAR",
    "BHDTRY": "BHD", "LYDTRY": "LYD", "SARTRY": "SAR", "IQDTRY": "IQD",
    "ILSTRY": "ILS", "INRTRY": "INR", "MXNTRY": "MXN", "HUFTRY": "HUF",
    "BRLTRY": "BRL", "IDRTRY": "IDR", "CZKTRY": "CZK", "PLNTRY": "PLN",
    "RONTRY": "RON", "ARSTRY": "ARS", "ALLTRY": "ALL", "AZNTRY": "AZN",
    "BAMTRY": "BAM", "CLPTRY": "CLP", "COPTRY": "COP", "CRCTRY": "CRC",
    "DZDTRY": "DZD", "EGPTRY": "EGP", "HKDTRY": "HKD", "ISKTRY": "ISK",
    "KRWTRY": "KRW", "KZTTRY": "KZT", "LBPTRY": "LBP", "LKRTRY": "LKR",
    "MADTRY": "MAD", "MDLTRY": "MDL", "MKDTRY": "MKD", "MYRTRY": "MYR",
    "OMRTRY": "OMR", "PENTRY": "PEN", "PHPTRY": "PHP", "PKRTRY": "PKR",
    "QARTRY": "QAR", "RSDTRY": "RSD", "SGDTRY": "SGD", "SYPTRY": "SYP",
    "THBTRY": "THB", "TWDTRY": "TWD", "UAHTRY": "UAH", "UYUTRY": "UYU",
    "GELTRY": "GEL", "TNDTRY": "TND", "BGNTRY": "BGN",
}

# MADEN: TRY-direkt gram bazli kiymetli madenler + sikke altinlar
# (canlidoviz.com'dan gercek zamanli TL fiyat)
# v1.9.10 - ONS_ALTIN_TRY cikarildi (canlidoviz endpoint'i guvenilir TL vermiyor)
_MADEN_TO_BP = {
    "ALTIN_TRY":      "gram-altin",
    "GUMUS_TRY":      "gram-gumus",
    "PLATIN_TRY":     "gram-platin",
    # v1.6.1 - sikke altinlar (Turk yatirimcisinin yaygin tuttugu fiziki ureunler)
    "CEYREK_ALTIN":   "ceyrek-altin",
    "YARIM_ALTIN":    "yarim-altin",
    "TAM_ALTIN":      "tam-altin",
    "CUMHURIYET_ALTIN": "cumhuriyet-altin",
    "ATA_ALTIN":      "ata-altin",
}

# Yeni sikke varliklarinin gosterim isimleri (CSV'deki "Ad" sutununa karsilik gelir)
# v1.9.10 - ONS_ALTIN_TRY display'den cikarildi
_NEW_MADEN_DISPLAY = {
    "CEYREK_ALTIN":     "Çeyrek Altın",
    "YARIM_ALTIN":      "Yarım Altın",
    "TAM_ALTIN":        "Tam Altın",
    "CUMHURIYET_ALTIN": "Cumhuriyet Altını",
    "ATA_ALTIN":        "Ata Altını",
}

# Mevcut ALTIN_TRY adini gunceller: "Altin (TL)" yerine "Gram Altın" diye gosterilir
_MADEN_AD_GUNCELLE = {
    "ALTIN_TRY":  "Gram Altın",
    "GUMUS_TRY":  "Gram Gümüş",
    "PLATIN_TRY": "Gram Platin",
}

# v2.0.7.39 - 185+ kriptoya genisleme: worker.py artik BtcTurk'teki TUM
# TRY paritelerini dinamik cekiyor, BIST ile cakisanlari (LINK->CLINK
# ornegindeki gibi) "C" onekiyle yeniden adlandirip esap kripto_parite_
# map.json dosyasina yaziyor. Burada o dosya okunur - boylece "C" ile
# baslayan GERCEK sembolleri (CHZ, COTI gibi) yanlislikla cakisma sanip
# kirpma riski olmadan, SADECE worker.py'nin tespit ettigi gercek
# cakismalar dogru sekilde cozulur. Dosya yoksa/okunamazsa (ilk kurulum,
# worker henuz hic calismadi) CLINK icin eski bilinen esleme yedek olarak
# kullanilir, boylece gecici bir bozulma olmaz.
def _kripto_parite_haritasi_yukle() -> dict:
    try:
        import json as _json_lp
        with open("kripto_parite_map.json", encoding="utf-8") as f:
            return _json_lp.load(f)
    except Exception:
        return {"CLINK": "LINKTRY"}  # worker henuz hic calismadiysa yedek


_KRIPTO_PARITE_MAP = _kripto_parite_haritasi_yukle()


# KRIPTO: BTC -> "BTCTRY", ETH -> "ETHTRY" (BtcTurk borsasindan TRY cifti)
def _kripto_bp_code(ticker: str) -> str:
    t = ticker.upper().strip()
    if t in _KRIPTO_PARITE_MAP:
        return _KRIPTO_PARITE_MAP[t]
    if t.endswith("TRY"):
        return t
    return f"{t}TRY"


# canlidoviz.com Japon Yen'ini "100 Japon Yeni" basina TL olarak yayinliyor
# (borsapy source: _providers/canlidoviz.py satir 40 yorumu: '100 Japon Yeni').
# Bizim CSV ve UI 'per 1 yen' kullaniyor (0.2870 TL/yen gibi). Bu yuzden
# JPYTRY icin borsapy degerini 100'e bolmemiz gerekiyor. Diger 64 para
# birimi per-1 oldugu icin sadece JPY ozel davranis ister.
_PER_N_UNITS = {
    "JPYTRY": 100.0,
}


def _normalize_fx_price(ticker: str, price: float) -> float:
    """canlidoviz.com'un 'per N birim' konvansiyonunu CSV/UI 'per 1' formatina cevir."""
    if price is None:
        return None
    divisor = _PER_N_UNITS.get(ticker.upper())
    if divisor and divisor != 1.0:
        return float(price) / divisor
    return float(price)


# ----------------------------------------------------------------------------
# Public API
# ----------------------------------------------------------------------------
def filter_universe(df: pd.DataFrame) -> pd.DataFrame:
    """USD bazli emtialari (Brent/WTI/Bugday vb.) varlik evreninden cikar."""
    if df is None or df.empty or "Ticker" not in df.columns:
        return df
    return df[~df["Ticker"].isin(EXCLUDED_USD_COMMODITIES)].reset_index(drop=True)


def rename_existing_maden(df: pd.DataFrame) -> pd.DataFrame:
    """Mevcut MADEN satirlarinin gosterim adlarini netlestir.

    Eski CSV: ALTIN_TRY -> "Altin (TL)"  (yaniltici, hangi altin belli degil)
    Yeni:                  "Gram Altın"  (net)
    """
    if df is None or df.empty or "Ad" not in df.columns:
        return df
    for ticker, yeni_ad in _MADEN_AD_GUNCELLE.items():
        mask = df["Ticker"] == ticker
        if mask.any():
            df.loc[mask, "Ad"] = yeni_ad
    return df


def _compute_rsi(closes: pd.Series, period: int = 14) -> float:
    """Klasik Wilder RSI hesabi - history'den son 14+ kapanis fiyatiyla."""
    try:
        if closes is None or len(closes) < period + 1:
            return 50.0
        delta = closes.diff().dropna()
        gain = delta.clip(lower=0).rolling(window=period, min_periods=period).mean()
        loss = -delta.clip(upper=0).rolling(window=period, min_periods=period).mean()
        if loss.iloc[-1] == 0:
            return 100.0
        rs = gain.iloc[-1] / loss.iloc[-1]
        rsi = 100.0 - (100.0 / (1.0 + rs))
        if pd.isna(rsi):
            return 50.0
        return float(round(rsi, 1))
    except Exception:
        return 50.0


def _compute_ret_1m(closes: pd.Series) -> float:
    """1 ay onceki kapanisa gore yuzdesel getiri (yaklasik 22 isgunu)."""
    try:
        if closes is None or len(closes) < 22:
            return 0.0
        son = float(closes.iloc[-1])
        ay_once = float(closes.iloc[max(0, len(closes) - 22)])
        if ay_once == 0 or pd.isna(son) or pd.isna(ay_once):
            return 0.0
        return float(round((son - ay_once) / ay_once * 100.0, 4))
    except Exception:
        return 0.0


@st.cache_data(ttl=900, show_spinner=False)
def _teknik_skor_100(rsi, ret1m, vol=30.0, kategori=None):
    """v2.0.7.132 (Bahri'nin bulgusu, TUPRS/scoring celiskileri): bu artik
    ayri bir kopya DEGIL - scoring.py'deki TEK kaynagi cagirir. Onceki not
    (v2.0.7.86, artik gecersiz): "worker.py'yi buraya import etmek riskli"
    - dogruydu, ama scoring.py YAN ETKISIZ (sadece saf fonksiyonlar), bu
    yuzden guvenle import edilebiliyor."""
    from scoring import optima_score
    return optima_score(rsi, ret1m, vol=vol, has_fundamental=False, kategori=kategori)   # v2.0.7.441


def _hacim_dd_duzeltmesi_maden(close_series, volume_series, ret1m):
    """v2.0.7.86 - worker.py'deki _hacim_dd_duzeltmesi() ile BIREBIR AYNI
    esik degerleri (senkron tutulmali). MADEN icin bu duzeltme worker.py
    yerine BURADA (canli overlay) hesaplanir, cunku MADEN'in gercek
    gecmis verisi zaten SADECE burada (uygulama calisirken) cekiliyor."""
    score_adj, dd_adj = 0, 0
    trend = "YUKSELIS" if ret1m >= 0 else "DUSUS"
    if volume_series is not None and len(volume_series) >= 20:
        vs = volume_series.fillna(0)
        if hasattr(vs, "squeeze"):
            vs = vs.squeeze()
        if float(vs.sum()) > 0:
            last5_avg = float(vs.tail(5).mean())
            last20_avg = float(vs.tail(20).mean())
            if last20_avg > 0:
                vol_ratio = last5_avg / last20_avg
                vol_trend = ("ARTIYOR" if vol_ratio >= 1.2 else
                             "AZALIYOR" if vol_ratio <= 0.8 else "NORMAL")
                if trend == "YUKSELIS" and vol_trend == "ARTIYOR": score_adj = +5
                elif trend == "YUKSELIS" and vol_trend == "AZALIYOR": score_adj = -10
                elif trend == "DUSUS" and vol_trend == "ARTIYOR": score_adj = -3
                elif trend == "DUSUS" and vol_trend == "AZALIYOR": score_adj = +2
    if close_series is not None and len(close_series) >= 20:
        win = close_series.tail(252) if len(close_series) >= 252 else close_series
        cummax = win.cummax()
        dd_series = (win - cummax) / cummax * 100
        max_dd = float(dd_series.min())
        if max_dd < -70: dd_adj = -7
        elif max_dd < -50: dd_adj = -3
    return score_adj, dd_adj


_BP_TO_MADEN = {v: k for k, v in _MADEN_TO_BP.items()}
# v2.0.7.389: canlidoviz erisilemedigi icin kendi arsivimizden (maden_arsiv.py) hesaplanan varliklar
# (Admin / durum raporunda gosterilir; kaynak degisimi gizlenmez).
_MADEN_ARSIV_KULLANILAN = set()


def _maden_arsiv_ozeti(bp_code: str) -> tuple:
    """canlidoviz basarisiz olunca: kendi Truncgil TL arsivimizden (son, rsi, ret1m, skor).

    Yeterli birikim (>=22 nokta ve ~30 gun oncesi nokta) yoksa ya da arsivin son noktasi eskiyse
    (None, 50.0, 0.0, None) -> 'veri yok'. Iki kaynak ASLA tek seride birlestirilmez.
    """
    bos = (None, 50.0, 0.0, None)
    try:
        import maden_arsiv as _ma
        ticker = _BP_TO_MADEN.get(bp_code)
        if ticker not in _ma.ARSIV_KEYLERI:
            return bos          # kapsam disi (ornegin Truncgil'in 9 fiyat-yalniz turu zaten buraya gelmez)
        oz = _ma.ozet(_ma.seri(_ma.yukle(), ticker))
        if oz is None:
            print(f"  [live_data] MADEN arsiv yetersiz ({ticker}) - veri yok")
            return bos
        if _ma.son_fiyat(_ma.yukle(), ticker) is None:
            print(f"  [live_data] MADEN arsiv ESKI ({ticker}, son nokta {oz['son_tarih']}) - veri yok")
            return bos
        _MADEN_ARSIV_KULLANILAN.add(ticker)
        print(f"  [live_data] MADEN canlidoviz YOK -> kendi TL arsivi ({ticker}, {oz['n']} nokta, son {oz['son_tarih']})")
        return (oz["son"], oz["rsi"], oz["ret1m"], oz["skor"])
    except Exception as e:
        print(f"  [live_data] MADEN arsiv hatasi ({bp_code}): {type(e).__name__}: {e}")
        return bos


def _fetch_maden_history_summary(bp_code: str) -> tuple:
    """canlidoviz (borsapy) gecmisi; erisilemezse kendi TL arsivimiz (v2.0.7.389). Ikisi birlestirilmez."""
    sonuc = _fetch_maden_history_canlidoviz(bp_code)
    if sonuc[0] is not None:
        _MADEN_ARSIV_KULLANILAN.discard(_BP_TO_MADEN.get(bp_code))
        return sonuc
    return _maden_arsiv_ozeti(bp_code)


def _fetch_maden_history_canlidoviz(bp_code: str) -> tuple:
    """Bir madenin 1 aylik tarihcesinden anlik fiyat, RSI, Ret1M, tam skor dondur.

    Returns: (son_fiyat, rsi, ret1m, full_skor) - hata olursa (None, 50.0, 0.0, None)
    v2.0.7.86: full_skor eklendi (DD+hacim dahil, BIST tutarliligi icin).
    """
    if not BORSAPY_OK:
        return (None, 50.0, 0.0, None)
    try:
        h = _borsapy_zaman_asimili(lambda: bp.FX(bp_code).history(period="3mo", interval="1d"), timeout=10)
        if h is None or h.empty:
            print(f"  [live_data] MADEN history BOS ({bp_code}) - CSV degeri korunacak")
            return (None, 50.0, 0.0, None)
        # Close sutununu bul
        col = None
        for c in ("Close", "close", "PRICE", "price"):
            if c in h.columns:
                col = c
                break
        if col is None:
            print(f"  [live_data] MADEN history Close sutunu yok ({bp_code}), kolonlar: {list(h.columns)}")
            return (None, 50.0, 0.0, None)
        closes = pd.to_numeric(h[col], errors="coerce").dropna()
        if closes.empty:
            return (None, 50.0, 0.0, None)
        son = float(closes.iloc[-1])
        rsi = _compute_rsi(closes)
        ret = _compute_ret_1m(closes)
        rets = closes.pct_change().dropna()
        vol = round(float(rets.std() * (252 ** 0.5) * 100), 1) if len(rets) > 10 else 25.0
        _vol_series = h["Volume"] if "Volume" in h.columns else None
        _score_adj, _dd_adj = _hacim_dd_duzeltmesi_maden(closes, _vol_series, ret)
        _base = _teknik_skor_100(rsi, ret, vol, "MADEN")
        full_skor = max(0.0, min(100.0, round(_base + _score_adj + _dd_adj, 1)))
        print(f"  [live_data] MADEN history OK ({bp_code}): son={son}, son_veri_tarihi={h.index[-1] if hasattr(h,'index') else '?'}")
        return (son, rsi, ret, full_skor)
    except Exception as e:
        # v2.0.4.47: Daha once tamamen sessizdi - artik logluyoruz.
        print(f"  [live_data] MADEN history hatasi ({bp_code}): {type(e).__name__}: {e}")
        return (None, 50.0, 0.0, None)


def extend_maden_universe(df: pd.DataFrame) -> pd.DataFrame:
    """Mevcut CSV'de olmayan yeni MADEN sikkelerini DataFrame'e satir olarak ekler.

    Eklenecek satirlar: ceyrek/yarim/tam/cumhuriyet/ata altin + ons-altin (TL).
    Her satir icin canli fiyat, RSI ve Ret1M borsapy tarihçesinden hesaplanir.
    CSV dosyasi degismez, sadece bellekteki DataFrame genisletilir.
    """
    with _timed_block("extend_maden_universe"):
        if df is None or "Ticker" not in df.columns:
            return df

        yeni_satirlar = []
        for ticker, ad in _NEW_MADEN_DISPLAY.items():
            # CSV'de zaten varsa atla
            if (df["Ticker"] == ticker).any():
                continue
            bp_code = _MADEN_TO_BP.get(ticker)
            if not bp_code:
                continue
            son, rsi, ret1m, full_skor = _fetch_maden_history_summary(bp_code)
            _veri_yok = False
            if son is None or son <= 0:
                # v2.0.7.389: canlidoviz da arsiv ozeti de yok. Arsivde yeterince taze bir Truncgil TL
                # fiyati varsa satir YINE eklenir ama teknik gosterge uretilmez ("veri yok", skor bos);
                # fiyat bile yoksa satiri ekleme (anlamsiz olur). Capraz fiyat/uydurma yok.
                try:
                    import maden_arsiv as _ma
                    _sf = _ma.son_fiyat(_ma.yukle(), ticker)
                except Exception:
                    _sf = None
                if not _sf:
                    continue
                son, rsi, ret1m, full_skor = _sf[1], 50.0, 0.0, None
                _veri_yok = True
                print(f"  [live_data] MADEN {ticker}: yalniz Truncgil arsiv fiyati ({_sf[0]}), teknik veri yok")
            row = {
                "Ticker":     ticker,
                "Ad":         ad,
                "Kategori":   "MADEN",
                "TEFAS_Kind": "",
                "Tur":        "",
                "Risk_Deger": "",
                "Son_Fiyat":  float(son),
                "RSI":        float(rsi),
                "Ret1M":      float(ret1m),
                # v2.0.7.454: bilinmeyen getiri SAHTE 0,0 degil, bos (tabloda "0,00" gorunuyordu)
                "Ret3M":      float("nan"),
                "Ret6M":      float("nan"),
                "Ret1Y":      float("nan"),
                "Ret3Y":      float("nan"),
                "Ret5Y":      float("nan"),
                "Vol":        25.0,
                "YF_Symbol":  "",
                "_tcmb_guncellendi": "",
                # v2.0.7.33 - KRITIK DUZELTME (Bahri'nin 12 Temmuz bulgusu):
                # Bu satirlar Optima_Skor'u hic yazmiyordu -> asagidaki
                # "df.columns'da olmayan sutunlari 0.0 ile doldur" adimi
                # bunu SESSIZCE 0.0 yapiyordu (NaN degil!). app.py'deki
                # canli skor tamamlama mantigi ise SADECE NaN olan
                # skorlari yeniden hesapliyor - 0.0 "zaten hesaplanmis
                # gecerli bir skor" sanilip hic dokunulmuyordu. Sonuc:
                # Ceyrek/Yarim/Tam/Cumhuriyet/Ata Altin HER ZAMAN
                # Optima Skor=0 gosteriyordu. Simdi acikca NaN yazilarak
                # app.py'nin optima_score(RSI,Ret1M,Vol) ile gercek bir
                # skor hesaplamasi saglaniyor.
                # v2.0.7.86: full_skor (DD+hacim dahil) mevcutsa dogrudan
                # kullanilir - boylece bu 5 sikke de Detay sayfasiyla AYNI
                # sayiyi gosterir. Yoksa (nadir) NaN kalir, eski davranis.
                "Optima_Skor": float(full_skor) if full_skor is not None else float("nan"),
                # v2.0.7.389: bayrak ACIKCA yazilir (eksik sutun ""/0.0 ile dolar ve "veri var" sanilirdi)
                "_gecmis_veri_yok": bool(_veri_yok),
            }
            yeni_satirlar.append(row)

        if not yeni_satirlar:
            return df

        ek_df = pd.DataFrame(yeni_satirlar)
        # df'deki tum sutunlar varsa onlari kullan, eksikse default
        # v2.0.7.454: trend/getiri gibi bilinmeyen sayisal kolonlar SAHTE 0,0 degil NaN ("veri yok")
        for c in df.columns:
            if c not in ek_df.columns:
                ek_df[c] = "" if df[c].dtype == object else float("nan")
        ek_df = ek_df[df.columns]
        return pd.concat([df, ek_df], ignore_index=True)


@st.cache_data(ttl=300, show_spinner=False)
def get_harem_buy_prices() -> dict:
    """Portfoy degerleme icin Harem'in alis fiyatlari (kullanicinin satinca alacagi).

    Sadece 4 metal icin Harem-ozel verisi var: gram-altin, gram-gumus,
    gram-platin, ons-altin. Diger MADEN varliklarinda canlidoviz mid kullanilir.

    Returns: { ticker: buy_price_tl }   - hata olursa eksik anahtar
    """
    if not BORSAPY_OK:
        return {}
    out = {}
    HAREM_DESTEKLI = {
        "ALTIN_TRY":     "gram-altin",
        "GUMUS_TRY":     "gram-gumus",
        "PLATIN_TRY":    "gram-platin",
        # v1.9.10 - ONS_ALTIN_TRY cikarildi (universe'den de cikarildi)
    }
    for ticker, bp_code in HAREM_DESTEKLI.items():
        try:
            inst = bp.FX(bp_code).institution_rate("harem")
            if isinstance(inst, dict):
                buy = inst.get("buy")
                if buy is not None:
                    f = float(buy)
                    if f > 0:
                        out[ticker] = f
        except Exception:
            continue
    return out


def portfolio_value_prices(df: pd.DataFrame, tickers: list) -> dict:
    """Portfoy degerleme icin guncel piyasa fiyati.

    v1.8.2: Tek fiyat kaynagi - Son_Fiyat (canlidoviz mid).
    Onceden 4 metal icin Harem alis fiyati kullaniliyordu (v1.6.1) ama
    Madenler sayfasi piyasa fiyati gosterdigi icin kafa karistiriciydi.
    Artik her yerde ayni fiyat (Son_Fiyat) gosterilir.

    Returns: { ticker: price_tl } - her ticker icin Son_Fiyat
    """
    out = {}
    if df is None or df.empty or "Ticker" not in df.columns or "Son_Fiyat" not in df.columns:
        return out

    son_fiyat_map = dict(zip(df["Ticker"].astype(str),
                              pd.to_numeric(df["Son_Fiyat"], errors="coerce")))

    for t in tickers:
        t = str(t)
        v = son_fiyat_map.get(t)
        if v is not None and not pd.isna(v) and v > 0:
            out[t] = float(v)
    return out


def _safe_current(bp_obj) -> float | None:
    """borsapy nesnesinden anlik fiyati guvenli sekilde al.

    borsapy 0.10+ icin:
      - FX.current  -> dict {'symbol','last','open','high','low','update_time'}
      - Crypto.current -> dict {'symbol','last','open','high','low','bid','ask',...}
      - Ticker.fast_info -> dict (yfinance uyumlu)
    Hepsinde fiyat 'last' anahtarinda. Eski surumler veya degisiklikler icin
    bircok olasi anahtar denenir; hepsi bos ise history son satira duser.

    v2.0.7.106 - KRITIK PERFORMANS DUZELTMESI (Bahri'nin bulgusu, 30 Temmuz
    2026: "sistem cok yavasladi", reboot'tan BAGIMSIZ, surekli bir sorun).
    Asagidaki `getattr(bp_obj, attr, None)` cagrisi bir borsapy property'si
    olup ALTTA bir HTTP istegi tetikliyor - ama eskiden HICBIR zaman asimi
    korumasi yoktu (sadece asagidaki history() yedek yolunda vardi). BtcTurk/
    borsapy tarafinda bir yavaslama/hiz siniri olursa (bkz. firsat_radari.py
    v2.0.7.103/104'teki ayni aile sorun) bu satir SANIYELERCE/DAKIKALARCA
    asilabiliyordu - ve _fetch_live_kripto() bunu ~186 kripto icin SIRALI
    (paralel degil) cagirdigindan, tek bir yavas/asili cagri TUM sayfa
    yuklemesini kilitleyebiliyordu. Artik her attr erisimi 8 saniyeyle
    sinirli - asilirsa sonraki attr'a/kaynaga geçilir, sonsuza kadar beklenmez.
    """
    # 1. .current ya da .info (dict beklenir)
    for attr in ("current", "info", "fast_info"):
        try:
            v = _borsapy_zaman_asimili(lambda attr=attr: getattr(bp_obj, attr, None), timeout=8)
        except Exception:
            v = None
        if v is None:
            continue
        # Dict mi?
        if isinstance(v, dict):
            for key in ("last", "lastPrice", "last_price", "price",
                        "regularMarketPrice", "close", "Close",
                        "sell", "ask"):
                if key in v and v[key] is not None:
                    try:
                        f = float(v[key])
                        if f > 0:
                            return f
                    except (TypeError, ValueError):
                        continue
            continue  # Dict ama bilinen anahtar yok -> sonraki attr
        # Sayisal mi?
        try:
            f = float(v)
            if f > 0:
                return f
        except (TypeError, ValueError):
            continue
    # 2. Son care: history son satir
    try:
        h = _borsapy_zaman_asimili(lambda: bp_obj.history(period="5d", interval="1d"), timeout=10)
        if h is not None and not h.empty:
            for col in ("Close", "close", "PRICE", "price"):
                if col in h.columns:
                    f = float(h[col].iloc[-1])
                    if f > 0:
                        return f
    except Exception:
        pass
    return None


@st.cache_data(ttl=300, show_spinner=False)
def _fetch_live_fx_maden() -> dict:
    """borsapy'den DOVIZ, Truncgil'den MADEN anlik fiyatlari getir. 5 dk cache.

    v2.0.4.49: MADEN (ALTIN_TRY vb.) canli fiyat cekimi KALDIRILMISTI.
    Kanit: admin tanilama kutusuyla dogrulandi - CSV (Bigpara, worker.py
    tarafindan her gece guncelleniyor) 6252.5 gibi taze bir deger
    gosterirken, bu fonksiyonun borsapy uzerinden (canlidoviz.com'a
    dayanan) getirdigi "canli" deger gunlerdir sabit 6277.78'de donuk
    kaliyordu ve CSV'nin dogru degerinin uzerine yaziyordu.

    v2.0.4.58: MADEN GERI EKLENDI - bu sefer canlidoviz/borsapy DEGIL,
    Truncgil Finans (ucretsiz, yapilandirilmis JSON, gercek veriyle test
    edildi) kullaniliyor. Boylece Madenler de Doviz/Kripto gibi 5 dk'lik
    hizli katmanda, GitHub Actions'i beklemeden guncelleniyor.
    """
    out = {}

    try:
        from bigpara_client import fetch_truncgil_maden
        truncgil_maden = fetch_truncgil_maden()
        for ticker, v in truncgil_maden.items():
            out[ticker] = v
            print(f"  [live_data] MADEN canli fiyat OK ({ticker}/Truncgil): {v}")
        if not truncgil_maden:
            print("  [live_data] MADEN canli fiyat BOS (Truncgil) - CSV degeri korunacak")
    except Exception as e:
        print(f"  [live_data] MADEN canli fiyat hatasi (Truncgil): {type(e).__name__}: {e}")

    if not BORSAPY_OK:
        print("  [live_data] BORSAPY_OK=False, DOVIZ canli fiyat atlandi")
        return out

    # v2.0.7.106 - bkz. _fetch_live_kripto'daki ayni not: DOVIZ icin sadece
    # ~12 kalem oldugundan risk daha kucuktu, ama ayni desen (paralel +
    # zaman asimi korumali _safe_current) tutarlilik icin burada da uygulandi.
    from concurrent.futures import ThreadPoolExecutor

    def _fetch_doviz_one(item):
        ticker, bp_code = item
        try:
            v = _safe_current(bp.FX(bp_code))
            if v is not None:
                print(f"  [live_data] DOVIZ canli fiyat OK ({ticker}/{bp_code}): {_normalize_fx_price(ticker, v)}")
                return (ticker, _normalize_fx_price(ticker, v))
            print(f"  [live_data] DOVIZ canli fiyat BOS/None ({ticker}/{bp_code}) - CSV degeri korunacak")
        except Exception as e:
            print(f"  [live_data] DOVIZ canli fiyat hatasi ({ticker}/{bp_code}): {type(e).__name__}: {e}")
        return (ticker, None)

    _doviz_items = list(_DOVIZ_TO_BP.items())
    if _doviz_items:
        with ThreadPoolExecutor(max_workers=min(12, len(_doviz_items))) as ex:
            for ticker, v in ex.map(_fetch_doviz_one, _doviz_items):
                if v is not None:
                    out[ticker] = v
    return out


@st.cache_data(ttl=300, show_spinner=False)
def _fetch_live_kripto(tickers_key: tuple) -> dict:
    """borsapy'den kripto TRY fiyatlari getir. 5 dk cache.

    v2.0.7.106 - KRITIK PERFORMANS DUZELTMESI (Bahri'nin bulgusu, 30 Temmuz
    2026: "sistem cok yavasladi", surekli/bagimsiz bir sorun). Eskiden bu
    dongu ~186 kripto icin SIRALI (tek tek) calisiyordu - _fetch_live_bist
    (asagida) gibi paralellestirilmemisti. _safe_current() artik zaman
    asimi korumali (bkz. yukaridaki not) ama 186 cagriyi sirayla yapmak
    yine de (8sn * yavas/asili cagri sayisi) kadar surebiliyordu. Artik
    _fetch_live_bist ile AYNI desen: ThreadPoolExecutor ile es zamanli."""
    if not BORSAPY_OK:
        print("  [live_data] BORSAPY_OK=False, KRIPTO canli fiyat atlandi")
        return {}
    from concurrent.futures import ThreadPoolExecutor

    def _fetch_one(t):
        try:
            v = _safe_current(bp.Crypto(_kripto_bp_code(t)))
            if v is not None:
                print(f"  [live_data] KRIPTO canli fiyat OK ({t}): {v}")
            else:
                print(f"  [live_data] KRIPTO canli fiyat BOS/None ({t}) - CSV degeri korunacak")
            return (t, v)
        except Exception as e:
            print(f"  [live_data] KRIPTO canli fiyat hatasi ({t}): {type(e).__name__}: {e}")
            return (t, None)

    out = {}
    if not tickers_key:
        return out
    with ThreadPoolExecutor(max_workers=min(20, len(tickers_key))) as ex:
        for t, v in ex.map(_fetch_one, tickers_key):
            if v is not None:
                out[t] = v
    return out


@st.cache_data(ttl=300, show_spinner=False)
def _fetch_live_bist(tickers_key: tuple, toplam_sn=None) -> dict:
    """borsapy.download ile BIST hisselerinin son kapanis fiyatlarini batch cek.

    5 dk cache. BIST regulatif olarak 15 dakika gecikmeli yayinlandigi icin
    5 dk cache mantikli (canli ile aradaki en buyuk fark ~20 dk olur).

    Args:
        tickers_key: BIST ticker'larin tuple'i (cache key icin hashable olmali)
        toplam_sn: v2.0.7.422 - None (varsayilan) = eski davranis, sinirsiz bekler.
            Sayi verilirse TOPLAM bekleme bu kadar saniyeyle sinirlanir: sure dolunca
            takilan tickerlar BEKLENMEZ, gelen fiyatlar dondurulur (gelmeyenler icin
            cagiran CSV fiyatini korur). Not: kismi sonuc da 5 dk onbellege girer.

    Returns:
        {ticker: son_fiyat} dict. Hata olursa bos dict.

    v1.9.5: borsapy.download (sirali, 770 ticker icin 344s) yerine
            ThreadPoolExecutor ile paralel borsapy.Ticker.fast_info/history
            (30 worker -> beklenen ~20-30s).
    """
    if not BORSAPY_OK or not tickers_key:
        return {}

    from concurrent.futures import ThreadPoolExecutor

    def _fetch_one(ticker: str):
        """Tek bir BIST hissesinin son fiyatini al. Once fast_info dene
        (en hizli), sonra history (yedek)."""
        try:
            tobj = bp.Ticker(ticker)
            # 1) En hizli: fast_info.last_price
            # v2.0.7.422: fast_info okumasinin (ozellikler tembel olarak ag cagrisi yapabilir)
            # HIC zaman asimi yoktu; artik 8 sn ile korunuyor.
            def _fast_oku():
                fi = tobj.fast_info
                # FastInfo objesi olarak veya dict olarak gelebilir
                v = None
                if hasattr(fi, "last_price"):
                    v = fi.last_price
                if v is None and hasattr(fi, "todict"):
                    v = fi.todict().get("last_price") or fi.todict().get("regularMarketPrice")
                return v
            try:
                v = _borsapy_zaman_asimili(_fast_oku, timeout=8)
                if v is not None and float(v) > 0:
                    return ticker, float(v)
            except Exception:
                pass
            # 2) Yedek: 1 gunluk history (yine de hizli)
            try:
                h = _borsapy_zaman_asimili(lambda: tobj.history(period="2d", interval="1d"), timeout=10)
                if h is not None and len(h) > 0:
                    for col in ("Close", "close", "CLOSE"):
                        if col in h.columns:
                            close = h[col].dropna()
                            if not close.empty:
                                v = float(close.iloc[-1])
                                if v > 0:
                                    return ticker, v
                            break
            except Exception:
                pass
        except Exception:
            pass
        return ticker, None

    out: dict = {}
    if toplam_sn is None:
        try:
            # 30 paralel worker -> 770 ticker / 30 ~= 26 ticker per thread
            with ThreadPoolExecutor(max_workers=30) as ex:
                for ticker, price in ex.map(_fetch_one, tickers_key):
                    if price is not None and price > 0:
                        out[ticker] = price
        except Exception:
            return out
        return out

    # v2.0.7.422: SINIRLI MOD - toplam bekleme toplam_sn ile sinirli, takilanlar beklenmez.
    from concurrent.futures import wait as _wait
    ex = ThreadPoolExecutor(max_workers=min(30, max(1, len(tickers_key))))
    try:
        gelecekler = [ex.submit(_fetch_one, t) for t in tickers_key]
        biten, _bitmeyen = _wait(gelecekler, timeout=toplam_sn)
        for g in biten:
            try:
                ticker, price = g.result()
            except Exception:
                continue
            if price is not None and price > 0:
                out[ticker] = price
        if _bitmeyen:
            print(f"[live_data] BIST canli fiyat: {len(_bitmeyen)}/{len(tickers_key)} ticker "
                  f"{toplam_sn} sn icinde gelmedi - CSV fiyati korunur.", flush=True)
    except Exception:
        pass
    finally:
        ex.shutdown(wait=False, cancel_futures=True)
    return out


def refresh_bist(df: pd.DataFrame) -> pd.DataFrame:
    """BIST hisselerinin Son_Fiyat'ini borsapy ile (15dk gecikmeli) canli yenile.

    v1.9.0: Worker.py/CSV bagimliligini BIST icin de kaldirir. Yedek: borsapy
    cagrisi basarisiz olursa CSV'deki Son_Fiyat (worker.py cikti si) korunur.

    TEFAS dokunulmaz (gunluk NAV, regulatif).
    """
    with _timed_block("refresh_bist"):
        if df is None or df.empty or not BORSAPY_OK:
            return df
        if "Kategori" not in df.columns or "Son_Fiyat" not in df.columns:
            return df

        bist_tickers = sorted(
            df[df["Kategori"] == "BIST"]["Ticker"].dropna().astype(str).tolist()
        )
        if not bist_tickers:
            return df

        prices = _fetch_live_bist(tuple(bist_tickers))
        if not prices:
            return df

        df = df.copy()
        mask = (df["Kategori"] == "BIST") & df["Ticker"].isin(prices.keys())
        if mask.any():
            df.loc[mask, "Son_Fiyat"] = df.loc[mask, "Ticker"].map(prices).astype(float)

        return df


def refresh_fx_maden_kripto(df: pd.DataFrame) -> pd.DataFrame:
    """DOVIZ + MADEN + KRIPTO satirlarinin Son_Fiyat'ini canli verilerle uzerine yaz.

    v1.8: MADEN tickerlari icin ek olarak RSI ve Ret1M da borsapy history'den
    yeniden hesaplanir (boylece altin trendi optimizatore yansir).

    v1.9.4: MADEN history call'lari ThreadPoolExecutor ile paralelize edildi
            (5 sıralı çağrı yerine eş zamanlı, ~5x speedup beklenir).
    v1.9.4: Alt-seviye timing'ler (sub-step) eklendi.

    BIST ve TEFAS:
      - BIST: v1.9.0'da refresh_bist() ile ayri fonksiyon olarak eklendi (borsapy.download batch)
      - TEFAS: 1347 fon, gunluk NAV (regulatif), worker.py sorumlu
    """
    with _timed_block("refresh_fx_maden_kripto"):
        if df is None or df.empty:
            return df
        if "Ticker" not in df.columns or "Son_Fiyat" not in df.columns:
            return df

        # v1.9.4 alt-timing: DOVIZ canlidoviz cagrisi
        with _timed_block("  sub.fx_maden_live"):
            live = _fetch_live_fx_maden()

        # v1.9.4 alt-timing: KRIPTO BtcTurk
        with _timed_block("  sub.kripto_live"):
            kripto_list = df[df["Kategori"] == "KRIPTO"]["Ticker"].dropna().astype(str).tolist()
            if kripto_list:
                live.update(_fetch_live_kripto(tuple(sorted(kripto_list))))

        if live:
            # v2.0.7.334 (2 Ekim 2026, Bahri'nin bulgusu - Butce Optimizasyonu
            # tablosunda TEFAS/FIL (Fiba Portfoy Para Piyasasi Fonu) ile
            # KRIPTO/FIL (Filecoin) AYNI "Emir Fiyati"ni gosteriyordu):
            # KOK NEDEN - bu maske sadece Ticker string'ine bakiyordu,
            # Kategori'yi HIC kontrol etmiyordu. Ayni ticker sembolu farkli
            # kategorilerde CAKISTIGINDA (FIL: hem Filecoin hem bir TEFAS
            # fonu), KRIPTO icin cekilen canli fiyat, ayni tickera sahip
            # TEFAS/DOVIZ/MADEN/BIST satirina da SIZIYORDU - cunku bu
            # fonksiyonun KENDI DOCSTRING'I "sadece DOVIZ+MADEN+KRIPTO"
            # diyordu ama maske bunu hic UYGULAMIYORDU. Duzeltme: Kategori
            # kontrolu eklendi.
            mask = df["Ticker"].isin(live.keys()) & df["Kategori"].isin(["DOVIZ", "MADEN", "KRIPTO"])
            if mask.any():
                df.loc[mask, "Son_Fiyat"] = df.loc[mask, "Ticker"].map(live).astype(float)

        # v1.8 - MADEN tickerlari icin RSI ve Ret1M'i borsapy history'den tazele
        # v1.9.4: ThreadPoolExecutor ile paralelize (5 ticker es zamanli)
        if "RSI" in df.columns and "Ret1M" in df.columns:
            with _timed_block("  sub.maden_history_parallel"):
                from concurrent.futures import ThreadPoolExecutor

                # Sadece df'de var olan MADEN tickerlari al
                to_fetch = []
                for ticker, bp_code in _MADEN_TO_BP.items():
                    if (df["Ticker"] == ticker).any():
                        to_fetch.append((ticker, bp_code))

                if to_fetch:
                    # Paralel cagri (her birinin cache_data koruması var, kosey durumlarda hizli doner)
                    def _fetch_one(item):
                        ticker, bp_code = item
                        son, rsi, ret, full_skor = _fetch_maden_history_summary(bp_code)
                        return (ticker, son, rsi, ret, full_skor)

                    with ThreadPoolExecutor(max_workers=min(8, len(to_fetch))) as ex:
                        results = list(ex.map(_fetch_one, to_fetch))

                    # Sonuclari df'ye yaz
                    # v2.0.4.49: Son_Fiyat ARTIK MADEN icin bu kaynaktan
                    # yazilmiyor (asagidaki not - ayni borsapy/canlidoviz
                    # kaynagi fiyat icin donuk/guvenilmez cikti). RSI ve
                    # Ret1M icin gorece daha az riskli oldugundan (ve
                    # Optima Skoru'nun bir bileseni oldugundan) korunuyor.
                    # v2.0.7.76: RSI/Ret1M yalnizca fetch GERCEKTEN basariliysa
                    # (son is not None) yazilir; basarisizsa worker.py'nin
                    # gece hesapladigi deger dokunulmadan korunur. Ayrica
                    # basarili fetch'te "_gecmis_veri_yok" bayragi temizlenir
                    # - aksi halde app.py bu satirlarin Optima Skor'unu
                    # (ekranda gercek RSI/Ret1M gorunse bile) 0'a sifirlamaya
                    # devam ediyordu (ALTIN_TRY/GUMUS_TRY/PLATIN_TRY hatasi).
                    # v2.0.7.86 (Bahri'nin talebi, CSKY ornegi): full_skor
                    # (DD+hacim dahil) de yaziliyor - boylece Maden listesi
                    # de Detay sayfasiyla AYNI sayiyi gosterir.
                    _has_flag_col = "_gecmis_veri_yok" in df.columns
                    _has_skor_col = "Optima_Skor" in df.columns
                    for ticker, son, rsi, ret, full_skor in results:
                        row_mask = df["Ticker"] == ticker
                        if not row_mask.any():
                            continue
                        if son is None:
                            continue
                        df.loc[row_mask, "RSI"]   = float(rsi)
                        df.loc[row_mask, "Ret1M"] = float(ret)
                        if _has_flag_col:
                            df.loc[row_mask, "_gecmis_veri_yok"] = False
                        if full_skor is not None:
                            if not _has_skor_col:
                                df["Optima_Skor"] = pd.NA
                                _has_skor_col = True
                            df.loc[row_mask, "Optima_Skor"] = full_skor

        return df


# v2.0.7.422: secili (az sayida) ticker'in canli yenilemesi icin TOPLAM bekleme ust siniri (sn).
# Ana Sayfa her yeniden calismada (Onayla/Reddet dahil) 40 ticker yeniliyordu; borsapy takilinca
# 81-233 sn bekleniyordu (Bahri'nin loglari, 20 Ekim 2026).
_SECILI_CANLI_TOPLAM_SN = 20


def refresh_bist_selective(df: pd.DataFrame, tickers: list) -> pd.DataFrame:
    """Sadece belirli BIST tickerlarini canli yenile (v1.9.7).

    Tum 770 ticker yerine sadece kullanicinin portfoyundeki + Top N
    optimizasyon adaylari icin canli refresh yapilir. 1-50 ticker = 1-5 sn.

    Args:
        df: Ana evren DataFrame
        tickers: Yenilenecek BIST tickerlari listesi (string list)

    Returns:
        Belirtilen tickerlar canli, digerleri degistirilmeden DataFrame.

    Performans:
        - 1 ticker  -> ~0.5s
        - 5 ticker  -> ~1s   (portfoy senaryosu)
        - 50 ticker -> ~3-5s (optimizasyon senaryosu)
    """
    with _timed_block("refresh_bist_selective"):
        if df is None or df.empty or not BORSAPY_OK:
            return df
        if not tickers:
            return df
        if "Kategori" not in df.columns or "Son_Fiyat" not in df.columns:
            return df

        # Tickerlari sanitize et + sadece df'de var olanlar
        wanted = set()
        for t in tickers:
            if t and isinstance(t, str):
                wanted.add(t.strip().upper())
        if not wanted:
            return df

        # Sadece df'de mevcut olan BIST tickerlari
        bist_mask = df["Kategori"] == "BIST"
        actual = sorted(
            t for t in df.loc[bist_mask, "Ticker"].dropna().astype(str)
            if t in wanted
        )
        if not actual:
            return df

        # _fetch_live_bist zaten paralel + cache_data ile sarmalanmis
        prices = _fetch_live_bist(tuple(actual), _SECILI_CANLI_TOPLAM_SN)
        if not prices:
            return df

        df = df.copy()
        mask = bist_mask & df["Ticker"].isin(prices.keys())
        if mask.any():
            df.loc[mask, "Son_Fiyat"] = df.loc[mask, "Ticker"].map(prices).astype(float)
        return df


# ----------------------------------------------------------------------------
# Tarihsel veri (OHLC) - app.py'deki _CROSS blogunu degistirir
# ----------------------------------------------------------------------------
def _normalize_ohlc(h) -> pd.DataFrame:
    """borsapy'den gelen DataFrame'i Open/High/Low/Close[+Volume] standartina indirge.

    v2.0.3: Volume kolonu varsa korunur (KRIPTO icin BtcTurk 24h hacim verir).
    DOVIZ/MADEN icin Volume genelde yoktur veya 0'dir.
    """
    if h is None or len(h) == 0:
        return pd.DataFrame()
    cols_lower = {c.lower(): c for c in h.columns}
    want = ("open", "high", "low", "close")
    out_cols = [cols_lower[w] for w in want if w in cols_lower]
    if len(out_cols) != 4:
        return pd.DataFrame()
    # v2.0.3: Volume varsa ekle (opsiyonel)
    if "volume" in cols_lower:
        out_cols.append(cols_lower["volume"])
    out = h[out_cols].copy()
    new_names = ["Open", "High", "Low", "Close"]
    if "volume" in cols_lower:
        new_names.append("Volume")
    out.columns = new_names
    out = out.dropna(subset=["Open", "High", "Low", "Close"])
    return out


@st.cache_data(ttl=900, show_spinner=False)
def get_fx_history(ticker: str, period: str = "1mo") -> pd.DataFrame:
    """DOVIZ ticker (USDTRY, JPYTRY, vb.) icin TRY-direkt OHLC tarihce.

    Capraz kur (cross-rate) matematigi YOK - canlidoviz.com'dan dogrudan
    TRY cifti aliniyor. Bos donerse cagiran yfinance fallback uygulamali.
    JPYTRY icin canlidoviz 'per 100 yen' verdigi icin tum OHLC degerleri
    100'e bolunur (per 1 yen format'ina cevirmek icin).
    """
    if not BORSAPY_OK:
        return pd.DataFrame()
    bp_code = _DOVIZ_TO_BP.get(ticker.upper())
    if not bp_code:
        return pd.DataFrame()
    try:
        h = _borsapy_zaman_asimili(lambda: bp.FX(bp_code).history(period=period, interval="1d"), timeout=10)
        out = _normalize_ohlc(h)
        if not out.empty:
            divisor = _PER_N_UNITS.get(ticker.upper())
            if divisor and divisor != 1.0:
                # v2.0.3: Volume varsa o satiri bolme (sadece OHLC bolunmeli)
                ohlc_cols = [c for c in ["Open","High","Low","Close"] if c in out.columns]
                out[ohlc_cols] = out[ohlc_cols] / divisor
        return out
    except Exception:
        return pd.DataFrame()


@st.cache_data(ttl=900, show_spinner=False)
def get_maden_history(ticker: str, period: str = "1mo") -> pd.DataFrame:
    """MADEN ticker (ALTIN_TRY, GUMUS_TRY, PLATIN_TRY) icin gercek zamanli TL OHLC."""
    if not BORSAPY_OK:
        return pd.DataFrame()
    bp_code = _MADEN_TO_BP.get(ticker.upper())
    if not bp_code:
        return pd.DataFrame()
    try:
        h = _borsapy_zaman_asimili(lambda: bp.FX(bp_code).history(period=period, interval="1d"), timeout=10)
        out = _normalize_ohlc(h)
        if not out.empty:
            return out
    except Exception:
        pass
    return _maden_arsiv_grafik(ticker.upper(), period)


def _maden_arsiv_grafik(ticker: str, period: str) -> pd.DataFrame:
    """v2.0.7.389: canlidoviz erisilemezse kendi Truncgil TL arsivimizden grafik verisi.

    Arsivde gunde TEK fiyat var (gercek acilis/yuksek/dusuk degil): Open=High=Low=Close ayni fiyat.
    Bos donerse cagiran 'veri yok' gosterir. Kaynaklar birlestirilmez."""
    try:
        import maden_arsiv as _ma
        s = _ma.seri(_ma.yukle(), ticker)
        if s.empty:
            return pd.DataFrame()
        _GUN = {"1mo": 31, "3mo": 92, "6mo": 183, "1y": 366, "5y": 1827}
        s = s[s.index >= s.index[-1] - pd.Timedelta(days=_GUN.get(period, 31))]
        if len(s) < 2:
            return pd.DataFrame()
        out = pd.DataFrame({"Open": s, "High": s, "Low": s, "Close": s})
        out.attrs["kaynak"] = "Truncgil TL arsivi (gunluk tek fiyat)"
        _MADEN_ARSIV_KULLANILAN.add(ticker)
        return out
    except Exception:
        return pd.DataFrame()


@st.cache_data(ttl=900, show_spinner=False)
def get_kripto_history(ticker: str, period: str = "1mo") -> pd.DataFrame:
    """KRIPTO ticker (BTC, ETH, vb.) icin TRY-direkt OHLC tarihce (BtcTurk).

    v2.0.7.296 (12 Eylul 2026, Bahri'nin bulgusu - "Hic bir kriptonun
    verisi 31 gunden geriye gitmiyor"): KESIN KOK NEDEN BULUNDU -
    `bp.Crypto(...).history(period="5y")` GERCEKTE sadece ~30 GUNLUK
    veri donduruyordu (BTC/ETH/HNT UCU DE, TAM AYNI 31 satir/AYNI
    baslangic tarihiyle) - bu, borsapy kutuphanesinin "period" string
    parametresini (en azindan "5y" icin) DOGRU islemedigini gosteriyor.
    DOGRUDAN `start`/`end` tarihleriyle test edildiginde, BtcTurk'un
    GERCEKTEN cok daha eski (en az Ocak 2024'e, muhtemelen daha
    eskiye) GERCEK veri sundugu dogrulandi - yani sorun veri
    EKSIKLIGI DEGIL, "period" parametresinin YANLIS YORUMLANMASIYDI.
    Cozum: "period" stringi yerine ARTIK ACIKCA hesaplanan `start`/`end`
    tarihleri kullaniliyor - bu HALA GERCEK BtcTurk verisi (sentetik/
    capraz-kur DEGIL), sadece kutuphaneye DOGRU sekilde talep ediliyor."""
    if not BORSAPY_OK:
        return pd.DataFrame()
    _PERIYOT_GUN = {"1mo": 31, "3mo": 92, "6mo": 183, "1y": 366, "5y": 1827}
    _gun_sayisi = _PERIYOT_GUN.get(period, 31)
    try:
        import datetime as _dt
        _bitis = _dt.datetime.now()
        _baslangic = _bitis - _dt.timedelta(days=_gun_sayisi)
        h = _borsapy_zaman_asimili(
            lambda: bp.Crypto(_kripto_bp_code(ticker)).history(
                start=_baslangic, end=_bitis, interval="1d"),
            timeout=15)
        return _normalize_ohlc(h)
    except Exception:
        return pd.DataFrame()


# ----------------------------------------------------------------------------
# Tani / durum raporu
# ----------------------------------------------------------------------------
def status_summary() -> dict:
    """Borsapy entegrasyonu durumu - Admin sayfasinda gosterilebilir."""
    return {
        "borsapy_yuklu":      BORSAPY_OK,
        "borsapy_versiyon":   BORSAPY_VERSION,
        "borsapy_hata":       BORSAPY_ERROR,
        "doviz_ticker_sayi":  len(_DOVIZ_TO_BP),
        "maden_ticker_sayi":  len(_MADEN_TO_BP),
        "maden_arsiv_kullanilan": sorted(_MADEN_ARSIV_KULLANILAN),
        "haric_tutulan_emtia": sorted(EXCLUDED_USD_COMMODITIES),
    }
