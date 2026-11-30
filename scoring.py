# -*- coding: utf-8 -*-
"""
scoring.py - Optima Skor hesaplama mantığının TEK, PAYLAŞILAN kaynağı.

v2.0.7.132 (Bahri'nin bulgusu, 10 Ağustos 2026): TUPRS'ın Ana Sayfa'da
83,0, Temettü sayfasında 68,0 görünmesi araştırıldı. Kök neden: bu üç
fonksiyon (_teknik_alt_skor, _temel_alt_skor, optima_score) o zamana
kadar SADECE app.py içinde tanımlıydı. temettu_client.py app.py'yi
GÜVENLE import EDEMEZ (app.py Streamlit UI kodunu modül seviyesinde
çalıştırır - import etmek tüm sayfayı render etmeye çalışırdı), bu
yüzden temettu_client.py Optima_Skor'u optimized_universe.csv'den
DOĞRUDAN, YENİDEN HESAPLAMADAN kopyalıyordu - worker.py'nin son
çalışmasındaki DONMUŞ değer, Ana Sayfa'nın (BIST için seans içi canlı
fiyat yenilemesinden sonra) YENİDEN HESAPLADIĞI CANLI değerden farklı
çıkabiliyordu.

Çözüm: bu üç fonksiyon buraya (bağımsız, Streamlit'e bağımlı olmayan bir
modüle) taşındı - hem app.py hem temettu_client.py buradan import eder,
tek kaynak, iki kopya yok.
"""


def _teknik_alt_skor(rsi, ret1m, vol=30.0):
    """RSI Zonu (0-25) + Momentum (0-35) + Volatilite (0-15) = maks 75.
    v2.0.7.79'da optima_score()'dan ayrildi (Bahri'nin talebi, YAYLA
    ornegi) - "Skor Bilesimi" paneli artik BUNU dogrudan cagirir, boylece
    ekranda gorunen "Teknik Skor" gercekten bu fonksiyonun urettigi HAM
    (normalize edilmemis) degerdir, /70 gibi yanlis bir etiketle 0-100
    olcekli baska bir sayi gosterilmez."""
    if 40 <= rsi <= 60: rsi_s = 25
    elif 35 <= rsi <= 65: rsi_s = 18
    elif 30 <= rsi < 35 or 65 < rsi <= 70: rsi_s = 10
    else: rsi_s = 0

    if ret1m >= 30: mom = 35
    elif ret1m >= 20: mom = 30
    elif ret1m >= 10: mom = 24
    elif ret1m >= 5: mom = 18
    elif ret1m >= 0: mom = 10
    elif ret1m >= -5: mom = 4
    else: mom = 0

    if vol < 20: vol_s = 15
    elif vol < 35: vol_s = 10
    elif vol < 55: vol_s = 5
    else: vol_s = 0

    return rsi_s + mom + vol_s   # maks 75


def _temel_alt_skor(pb=None, pe=None, dy=None):
    """F/K + PD/DD + Temettu = maks 25.
    v2.0.7.79 (Bahri'nin talebi, YAYLA ornegi): eskiden ekranda gosterilen
    "Temel Skor" burada degil, kap_client.py'deki AYRI ve FARKLI esik
    degerlerine (F/K<8 vb.) sahip score_from_fundamentals() ile
    hesaplaniyordu - ekranda gorunen sayi Master Skor'u hic etkilemiyordu.
    Artik TEK kaynak burasi: hem "Skor Bilesimi" paneli hem Master Skor'un
    kendisi (optima_score() araciligiyla) AYNI bu fonksiyonu kullanir.
    kap_client.score_from_fundamentals() artik hicbir yerde cagrilmiyor."""
    fund_s = 0
    if pe and 0 < float(pe) < 12: fund_s += 10
    elif pe and 0 < float(pe) < 25: fund_s += 5
    if pb and 0 < float(pb) < 1.5: fund_s += 8
    elif pb and 0 < float(pb) < 3: fund_s += 4
    if dy and float(dy) > 0.08: fund_s += 7
    elif dy and float(dy) > 0.04: fund_s += 3
    return min(25, fund_s)   # maks 25


def optima_score(rsi, ret1m, vol=30.0, has_fundamental=False, pb=None, pe=None, dy=None):
    """
    Optima Skoru (0-100): teknik + temel faktörler.
    Ağırlıklar: RSI Zonu 25%, Momentum 35%, Volatilite 15% (teknik toplam
    75), Temel analiz 25%. v2.0.7.79'da _teknik_alt_skor()/_temel_alt_skor()
    yardımcılarına bölündü - dış davranış (dönen sayı) DEĞİŞMEDİ, sadece
    tek kaynak haline getirildi. v2.0.7.132'de app.py'den scoring.py'ye
    taşındı (bkz. modül docstring'i).
    """
    teknik = _teknik_alt_skor(rsi, ret1m, vol)   # 0-75

    if has_fundamental:
        temel = _temel_alt_skor(pb, pe, dy)      # 0-25
        return min(100, round(teknik + temel, 1))

    # Temel analiz verisi YOKSA: 75 üzerinden hesaplanan skoru 100'e normalize et
    # Böylece TEFAS/Kripto/Döviz/Maden varlıkları BIST ile adil karşılaştırılır
    return min(100, round(teknik * (100.0 / 75.0), 1))


def get_signal(score, rsi, trend):
    """v2.0.7.68 - KRITIK DUZELTME (Bahri'nin bulgusu, CNYTRY ornegi):
    onceki halde skor<40 oldugunda trend/RSI NE OLURSA OLSUN kosulsuz
    "NET SAT" veriliyordu - diger tum esikler (40/60/80) trend/RSI
    kontrolu yaparken bu en alttaki esik hicbir kontrol yapmiyordu.
    Artik bu esik de digerleriyle TUTARLI: trend hala YUKSELIS ise
    "TUT IZLE" (temkinli), sadece trend de DUSUS/zayifsa "NET SAT"."""
    if score >= 80: lbl, cls = ("GÜÇLÜ AL", "sig-g") if trend == "YUKSELIS" and 35 <= rsi <= 65 else ("KADEMELİ AL", "sig-k")
    elif score >= 60: lbl, cls = ("KADEMELİ AL", "sig-k") if (trend == "YUKSELIS" or 35 <= rsi <= 65) else ("TUT İZLE", "sig-t")
    elif score >= 40: lbl, cls = ("KADEMELİ SAT", "sig-s") if trend == "DUSUS" and rsi > 70 else ("TUT İZLE", "sig-t")
    else: lbl, cls = ("TUT İZLE", "sig-t") if trend == "YUKSELIS" else ("NET SAT", "sig-n")
    return lbl, cls


# v2.0.7.378 (9 Ekim 2026, Bahri'nin karari): BIST hissesinin fiyat gecmisi 260 islem gununden
# (yaklasik bir yil) azsa Optima Skor kisa bir teknik gecmise dayanir: uyari seridi + AL sinyali siniri.
# v2.0.7.415 (14 Ekim 2026, Bahri'nin karari): YAS KADEMESI - BIST, KRIPTO ve TEFAS icin ortak kural.
#   Kademe 0: 1 yildan genc   -> Optima Skor x0,70 (%30 eksilir) + uyari seridi + AL sinyali siniri
#   Kademe 1: 1-2 yil         -> Optima Skor x0,80 (%20 eksilir)
#   Kademe 2: 2-3 yil         -> Optima Skor x0,90 (%10 eksilir)
#   Kademe 3: 3 yil ve uzeri  -> kesinti yok
# "Bir yil": BIST'te 260 islem gunu (hafta sonu islem yok), KRIPTO'da 365 takvim gunu (7/24 islem),
# TEFAS'ta 365 takvim gunu (kalici fiyat arsivinde o tarihte fiyat var mi diye bakilir; bkz. tefas_client).
# Skor eksilince sinyal etiketi de onu izler (get_signal skoru esiklerle karsilastirir).
GECMIS_GUN_ESIK = 260
YAS_ESIKLERI = {"BIST": (260, 520, 780), "KRIPTO": (365, 730, 1095)}
YAS_CARPANLARI = (0.70, 0.80, 0.90)      # kademe 0, 1, 2; kademe 3 = 1,00
_AL_ETIKETLERI = ("GÜÇLÜ AL", "KADEMELİ AL")


def gecmis_gun_say(close) -> int:
    """Kapanis serisindeki (NaN olmayan) islem gunu sayisi."""
    try:
        return int(close.dropna().shape[0])
    except Exception:
        return 0


def yas_kademesi(kategori, gecmis_gun):
    """BIST/KRIPTO icin gecmis gun sayisindan kademe (0,1,2,3). Kategori kapsam disiysa (TEFAS dahil: onun kademesi
    arsivden gelir) ya da gun sayisi bilinmiyorsa/0 ise None - bilinmeyen veri kesinti sebebi sayilmaz."""
    esik = YAS_ESIKLERI.get(str(kategori))
    if esik is None:
        return None
    try:
        g = float(gecmis_gun)
    except (TypeError, ValueError):
        return None
    if not g > 0:
        return None
    for i, e in enumerate(esik):
        if g < e:
            return i
    return 3


def yas_carpani(kademe) -> float:
    """Kademeye gore Optima Skor carpani; kademe None/3 -> 1,0."""
    try:
        k = int(kademe)
    except (TypeError, ValueError):
        return 1.0
    return YAS_CARPANLARI[k] if 0 <= k < len(YAS_CARPANLARI) else 1.0


def sinirli_veri_mi(kategori, son_fiyat, gecmis_gun) -> bool:
    """BIST/KRIPTO, fiyati olan ve gecmis gun sayisi BILINEN (>0) satir icin: kademe 0 (1 yildan genc).
    Bilinmiyorsa (NaN/None/0/kolon yok) False - bilinmeyen veri uyari sebebi sayilmaz."""
    try:
        if not float(son_fiyat) > 0:
            return False
    except (TypeError, ValueError):
        return False
    return yas_kademesi(kategori, gecmis_gun) == 0


def sinyal_sinirla(lbl, cls, sinirli):
    """Sinirli veride AL etiketlerini TUT IZLE'ye indirir; diger etiketler aynen kalir."""
    if sinirli and lbl in _AL_ETIKETLERI:
        return "TUT İZLE", "sig-t"
    return lbl, cls


def optima_score_breakdown(rsi, ret1m, vol=30.0, has_fundamental=False,
                            pb=None, pe=None, dy=None):
    """v2.0.7.144 (Bahri'nin talebi, 18 Ağustos 2026): "Optima Skor'u
    oluşturan unsurları pasta grafik olarak görebilmek istiyorum" -
    optima_score() ile TAMAMEN AYNI hesaplamayı yapar ama TEK bir sayı
    yerine her bileşeni AYRI AYRI döndürür - pasta grafiği için.

    optima_score()'un kendisi DEĞİŞMEDİ, bu SADECE onun iç adımlarını
    dışarı açan bir "şeffaf" versiyon - tek kaynak (scoring.py) ilkesi
    korunuyor, iki ayrı hesaplama yolu YOK.

    100'e normalize edilmiş bileşenler döner (has_fundamental=False
    olsa bile RSI/Momentum/Volatilite değerleri 100/75 ile ölçeklenir,
    böylece pasta grafiğindeki dilimler TOPLAMDA gösterilen Optima
    Skor'a eşit olur):
        {"RSI Bölgesi": ..., "Momentum": ..., "Volatilite": ...,
         "F/K": ..., "PD/DD": ..., "Temettü Verimi": ...}
    (F/K, PD/DD, Temettü Verimi sadece has_fundamental=True ise dahil
    edilir.)
    """
    rsi_s, mom_s, vol_s = _teknik_alt_skor_ayristirilmis(rsi, ret1m, vol)

    if has_fundamental:
        fk_s, pdd_s, temettu_s = _temel_alt_skor_ayristirilmis(pb, pe, dy)
        return {
            "RSI Bölgesi": rsi_s, "Momentum": mom_s, "Volatilite": vol_s,
            "F/K": fk_s, "PD/DD": pdd_s, "Temettü Verimi": temettu_s,
        }

    # Temel analiz verisi yoksa: teknik bilesenler 100/75 ile normalize
    _olcek = 100.0 / 75.0
    return {
        "RSI Bölgesi": round(rsi_s * _olcek, 1),
        "Momentum": round(mom_s * _olcek, 1),
        "Volatilite": round(vol_s * _olcek, 1),
    }


def _teknik_alt_skor_ayristirilmis(rsi, ret1m, vol=30.0):
    """_teknik_alt_skor()'un AYNI eşik değerleriyle, ayrıştırılmış hali -
    optima_score_breakdown() için. _teknik_alt_skor()'un kendisi
    değiştirilmedi (dış davranış aynı kalsın diye)."""
    if 40 <= rsi <= 60: rsi_s = 25
    elif 35 <= rsi <= 65: rsi_s = 18
    elif 30 <= rsi < 35 or 65 < rsi <= 70: rsi_s = 10
    else: rsi_s = 0

    if ret1m >= 30: mom = 35
    elif ret1m >= 20: mom = 30
    elif ret1m >= 10: mom = 24
    elif ret1m >= 5: mom = 18
    elif ret1m >= 0: mom = 10
    elif ret1m >= -5: mom = 4
    else: mom = 0

    if vol < 20: vol_s = 15
    elif vol < 35: vol_s = 10
    elif vol < 55: vol_s = 5
    else: vol_s = 0

    return rsi_s, mom, vol_s


def _temel_alt_skor_ayristirilmis(pb=None, pe=None, dy=None):
    """_temel_alt_skor()'un AYNI eşik değerleriyle, ayrıştırılmış hali."""
    fk_s = 0
    if pe and 0 < float(pe) < 12: fk_s = 10
    elif pe and 0 < float(pe) < 25: fk_s = 5

    pdd_s = 0
    if pb and 0 < float(pb) < 1.5: pdd_s = 8
    elif pb and 0 < float(pb) < 3: pdd_s = 4

    temettu_s = 0
    if dy and float(dy) > 0.08: temettu_s = 7
    elif dy and float(dy) > 0.04: temettu_s = 3

    return fk_s, pdd_s, temettu_s


# ─────────────────────────────────────────────────────────────────────────────
# v2.0.7.440 (Bahri'nin kararlari, 30 Kasim 2026): DUSUS TRENDI KURALI (GORELI)
# Ilk talep: "60 gunluk ortalamanin altindaysa, 3 aylik getirisi negatifse ve hacim de dusuyorsa optimizasyon
# tablosuna alinmasin." Gercek veride (30.11.2026) iki sorun goruldu ve Bahri kurali degistirdi:
#  1) Fon krizi sonrasi piyasa geneli dustu (BIST 100 3A -%22,6; yatirim fonlarinin %48'i, emeklilik fonlarinin
#     %63'u iki sarti birden sagliyordu) -> mutlak "3A negatif" yerine GORELI: 3 aylik getiri, varligin KENDI
#     GRUBUNUN ortanca 3 aylik getirisinden kotu (grup: BIST/Kripto/Doviz/Maden = kategori; TEFAS = fon turu).
#  2) Sert dusen hisselerde tepki yukselisiyle hacim arttigi icin hacim sarti onlari koruyordu -> hacim sarti
#     KALDIRILDI. Hacim_Dusuyor gostergesi yine hesaplanip CSV'ye yazilir (ileride skor icin), kuralda kullanilmaz.
# SMA60, Ret3M veya grup ortancasi bilinmiyorsa kural UYGULANMAZ (bilinmeyen veri ile varlik elenmez).
# Gostergeler worker (gece) ve tefas_client (TEFAS) tarafindan optimized_universe.csv'ye yazilir; filtre
# portfoy_optimizasyon.optimize_portfolio'dadir (uygulama + e-posta ortak).
TREND_SMA_GUN = 60          # islem gunu (bar)
TREND_RET3M_GUN = 90        # takvim gunu (tefas_client'in Ret3M tanimiyla ayni)
TREND_RET3M_TOLERANS = 5    # seri tam 90 gun geriye uzanmiyorsa en fazla bu kadar kisa pencere kabul edilir
TREND_HACIM_ORAN_ESIK = 0.8  # son 5 gun / son 20 gun ortalama hacim <= 0.8 -> "hacim dusuyor" (worker ile ayni esik)


def _trt_bugun():
    import datetime as _dt
    return _dt.datetime.now(_dt.timezone(_dt.timedelta(hours=3))).date()


def _seri_temizle(s):
    import pandas as _pd
    if s is None:
        return None
    try:
        if hasattr(s, "squeeze") and not isinstance(s, _pd.Series):
            s = s.squeeze()
        s = _pd.to_numeric(_pd.Series(s), errors="coerce")
    except Exception:
        return None
    return s


def trend_gostergeleri(close, volume=None, bugun=None) -> dict:
    """Kapanis (ve varsa hacim) serisinden dusus trendi kuralinin uc girdisini hesaplar.

    Doner: {"SMA60_Alti": bool|None, "Ret3M": float|None, "Hacim_Dusuyor": bool|None}
      SMA60_Alti    : son kapanis, son 60 kapanisin ortalamasinin altinda mi (60 bardan az veri -> None)
      Ret3M         : 90 takvim gunu onceki (en yakin onceki) kapanisa gore % getiri; seri o kadar geriye
                      uzanmiyorsa en fazla 5 gun kisa pencere kabul edilir, daha kisaysa None. Tarih indeksi
                      olmayan seride None (bar sayisindan tarih uydurulmaz).
      Hacim_Dusuyor : son 5 gunun ortalama hacmi son 20 gunun ortalamasinin %80'i veya altinda mi. Bugunun
                      kismi hacim cubugu dislanir (worker ile ayni koruma). Hacim yok/hep 0/20 gunden az -> None.
    """
    import pandas as _pd
    sonuc = {"SMA60_Alti": None, "Ret3M": None, "Hacim_Dusuyor": None}
    s = _seri_temizle(close)
    if s is None:
        return sonuc
    s = s.dropna()
    s = s[s > 0]
    if s.empty:
        return sonuc
    if isinstance(s.index, _pd.DatetimeIndex):
        s = s[~s.index.isna()].sort_index()
    if len(s) >= TREND_SMA_GUN:
        sonuc["SMA60_Alti"] = bool(float(s.iloc[-1]) < float(s.tail(TREND_SMA_GUN).mean()))
    if isinstance(s.index, _pd.DatetimeIndex) and len(s) >= 2:
        son_t = s.index[-1]
        hedef = son_t - _pd.Timedelta(days=TREND_RET3M_GUN)
        once = s[s.index <= hedef]
        if not once.empty:
            baz = float(once.iloc[-1])
        elif s.index[0] <= son_t - _pd.Timedelta(days=TREND_RET3M_GUN - TREND_RET3M_TOLERANS):
            baz = float(s.iloc[0])
        else:
            baz = None
        if baz and baz > 0:
            sonuc["Ret3M"] = round((float(s.iloc[-1]) / baz - 1) * 100, 2)
    v = _seri_temizle(volume)
    if v is not None:
        v = v.fillna(0)
        try:
            bugun = bugun or _trt_bugun()
            if isinstance(v.index, _pd.DatetimeIndex) and len(v) and v.index[-1].date() >= bugun:
                v = v.iloc[:-1]
        except Exception:
            pass
        if len(v) >= 20 and float(v.tail(20).sum()) > 0:
            son5, son20 = float(v.tail(5).mean()), float(v.tail(20).mean())
            if son20 > 0:
                sonuc["Hacim_Dusuyor"] = bool(son5 / son20 <= TREND_HACIM_ORAN_ESIK)
    return sonuc


def _bool_veya_none(x):
    """CSV'den gelen True/False/'True'/NaN degerlerini bool ya da None'a cevirir."""
    if x is None:
        return None
    if isinstance(x, bool):
        return x
    try:
        import numpy as _np
        if isinstance(x, _np.bool_):
            return bool(x)
    except Exception:
        pass
    if isinstance(x, str):
        k = x.strip().lower()
        if k in ("true", "1", "evet"):
            return True
        if k in ("false", "0", "hayir"):
            return False
        return None
    try:
        import math
        if isinstance(x, float) and math.isnan(x):
            return None
    except Exception:
        pass
    if isinstance(x, (int, float)):
        return bool(x)
    return None


def _sayi_veya_none(x):
    try:
        f = float(x)
    except (TypeError, ValueError):
        return None
    return None if f != f else f


def dusus_trendinde_mi(sma60_alti, ret3m, grup_ortanca_ret3m) -> bool:
    """Bahri'nin kurali (goreli): son fiyat 60 gunluk ortalamanin altinda VE 3 aylik getiri, varligin kendi
    grubunun ortanca 3 aylik getirisinden KOTU (kucuk). Uc degerden biri bilinmiyorsa False (kural uygulanmaz)."""
    alti = _bool_veya_none(sma60_alti)
    r3 = _sayi_veya_none(ret3m)
    ort = _sayi_veya_none(grup_ortanca_ret3m)
    if alti is not True or r3 is None or ort is None:
        return False
    return r3 < ort
