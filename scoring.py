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


# ─────────────────────────────────────────────────────────────────────────────
# v2.0.7.441 (Bahri'nin karari, 30 Kasim 2026): VOLATILITE PUANI KATEGORI ICI SIRAYLA
# "Hisse senetleri ve fonlarin volatiliteleri iki ayri sekilde degerlendirilmelidir, elma ve armut gibi
# toplayamayiz." Eski sabit esiklerle (Vol<20:15, <35:10, <55:5, digeri 0) fonlarin %65'i tam puan aliyor,
# hicbir hisse alamiyor, hisselerin %44'u sifir aliyordu (30.11.2026 evreni). Artik varlik KENDI GRUBUYLA
# karsilastirilir: grubun en dusuk oynaklikli %25'i 15, sonraki %25'i 10, sonraki %25'i 5, en oynak %25'i 0 puan.
# Grup: BIST/Kripto/Doviz/Maden = kategori; TEFAS = fon turu (Tur) (Bahri: "fon turune gore"); 5'ten az uyeli
# fon turu TEFAS geneline, 5'ten az uyeli kategori eski sabit esiklere duser. Esikler optimized_universe.csv'nin
# KENDISINDEN (fiyati olan, gercek gecmisi olan, Vol'u risk sinifindan tahmin EDILMEMIS satirlar) hesaplanir;
# worker gece derlemesinde esikleri yazdigi verinin kendisinden ayarlar (vol_esiklerini_ayarla) - boylece
# liste (CSV skoru) ve detay (canli hesap) ayni esikleri kullanir. kategori verilmeyen cagri eski sabit esikleri
# kullanir (geriye uyumluluk; tum skor cagrilari kategori gecirecek sekilde guncellendi).
VOL_GRUP_MIN = 5
_VOL_SABIT_ESIKLER = (20.0, 35.0, 55.0)      # eski mutlak bantlar (yedek)
_VOL_ESIK_ELLE = None                        # worker: vol_esiklerini_ayarla(...) ile acikca verilir
_VOL_ESIK_ONBELLEK = {"anahtar": None, "esikler": {}}


def vol_grubu(kategori, tur=None) -> tuple:
    """Karsilastirma grubu: TEFAS'ta (TEFAS, fon turu), digerlerinde (kategori, "")."""
    kat = str(kategori or "").strip()
    if kat == "TEFAS":
        t = "" if tur is None or (isinstance(tur, float) and tur != tur) else str(tur).strip()
        return (kat, t)
    return (kat, "")


def vol_esiklerini_hesapla(df) -> dict:
    """{(kategori, tur): (ceyrek1, medyan, ceyrek3)} - fiyati olan, gecmisi olan ve Vol'u gercek getirilerden
    hesaplanmis satirlar uzerinden. Uye sayisi VOL_GRUP_MIN'den az olan grup kaydedilmez."""
    import pandas as _pd
    if df is None or len(df) == 0 or "Vol" not in df.columns or "Kategori" not in df.columns:
        return {}
    d = _pd.DataFrame({"Kategori": df["Kategori"].astype(str),
                       "Vol": _pd.to_numeric(df["Vol"], errors="coerce")}, index=df.index)
    m = d["Vol"].notna() & (d["Vol"] > 0)
    if "Son_Fiyat" in df.columns:
        m &= _pd.to_numeric(df["Son_Fiyat"], errors="coerce").fillna(0) > 0
    if "_gecmis_veri_yok" in df.columns:
        m &= ~df["_gecmis_veri_yok"].map(lambda x: _bool_veya_none(x) is True)
    if "Vol_Kaynak" in df.columns:
        m &= df["Vol_Kaynak"].fillna("").astype(str) != "RISK_SINIFI"
    d = d[m]
    if d.empty:
        return {}
    tur = df.loc[d.index, "Tur"] if "Tur" in df.columns else _pd.Series(None, index=d.index)
    d["_g"] = [vol_grubu(k, t) for k, t in zip(d["Kategori"], tur)]
    sonuc = {}
    for kat, grp in d.groupby("Kategori"):
        if len(grp) >= VOL_GRUP_MIN:
            q = grp["Vol"].quantile([0.25, 0.5, 0.75])
            sonuc[(str(kat), "")] = (float(q.iloc[0]), float(q.iloc[1]), float(q.iloc[2]))
    for g, grp in d.groupby("_g"):
        if g[1] and len(grp) >= VOL_GRUP_MIN:
            q = grp["Vol"].quantile([0.25, 0.5, 0.75])
            sonuc[g] = (float(q.iloc[0]), float(q.iloc[1]), float(q.iloc[2]))
    return sonuc


def vol_esiklerini_ayarla(esikler):
    """Esikleri acikca ayarlar (worker gece derlemesi). None -> CSV'den okumaya geri doner."""
    global _VOL_ESIK_ELLE
    _VOL_ESIK_ELLE = dict(esikler) if esikler is not None else None


def _evren_csv_yolu():
    import os
    return os.environ.get("OPTIMA_EVREN_CSV") or os.path.join(os.path.dirname(os.path.abspath(__file__)),
                                                             "optimized_universe.csv")


def vol_esikleri() -> dict:
    """Gecerli esikler: acikca ayarlanmissa onlar, yoksa optimized_universe.csv'den (dosya degisince yenilenir)."""
    if _VOL_ESIK_ELLE is not None:
        return _VOL_ESIK_ELLE
    import os
    yol = _evren_csv_yolu()
    try:
        st_ = os.stat(yol)
        anahtar = (yol, st_.st_mtime_ns, st_.st_size)
    except OSError:
        return {}
    if _VOL_ESIK_ONBELLEK["anahtar"] != anahtar:
        try:
            import pandas as _pd
            _VOL_ESIK_ONBELLEK["esikler"] = vol_esiklerini_hesapla(_pd.read_csv(yol, on_bad_lines="skip"))
        except Exception:
            _VOL_ESIK_ONBELLEK["esikler"] = {}
        _VOL_ESIK_ONBELLEK["anahtar"] = anahtar
    return _VOL_ESIK_ONBELLEK["esikler"]


def vol_esigi(kategori, tur=None):
    """Varligin grubunun (q1, medyan, q3) esikleri; grup yoksa kategori geneli; o da yoksa None."""
    if kategori is None:
        return None
    e = vol_esikleri()
    g = vol_grubu(kategori, tur)
    return e.get(g) or e.get((g[0], ""))


def _vol_puani(vol, kategori=None, tur=None):
    """Volatilite puani (0/5/10/15). Kategori verilirse grup ici ceyreklik sira, yoksa eski sabit bantlar."""
    try:
        v = float(vol)
    except (TypeError, ValueError):
        v = 30.0
    q = vol_esigi(kategori, tur)
    if q:
        if v <= q[0]: return 15
        if v <= q[1]: return 10
        if v <= q[2]: return 5
        return 0
    a, b, c = _VOL_SABIT_ESIKLER
    if v < a: return 15
    if v < b: return 10
    if v < c: return 5
    return 0


# ─────────────────────────────────────────────────────────────────────────────
# v2.0.7.442 (Bahri'nin kararlari, 30 Kasim 2026): FON PARA AKISI
# TEFAS her fon icin gunluk pay sayisi (tedavuldeki pay) yayinlar; pay sayisindaki degisim gercek net para giris/
# cikisidir (fiyat degisiminden bagimsiz). Son 20 islem gununde pay sayisi %2'den fazla arttiysa GIRIS (+5 puan),
# %2'den fazla azaldiysa CIKIS (-5 puan), arasi NOTR (0). Fiyat trendinden bagimsizdir (Bahri: "basit").
# Puan, normalize edilmis Optima skoruna EKLENIR (0-100 sinirli); volatilite/teknik bilesenlerini degistirmez.
FON_AKIS_GUN = 20
FON_AKIS_BANT_YUZDE = 2.0
FON_AKIS_PUAN = 5.0
FON_AKIS_GIRIS, FON_AKIS_CIKIS, FON_AKIS_NOTR = "GIRIS", "CIKIS", "NOTR"


def fon_akis_durumu(pay_degisim_yuzde):
    """20 gunluk pay sayisi degisimi (%) -> GIRIS / CIKIS / NOTR; bilinmiyorsa None."""
    v = _sayi_veya_none(pay_degisim_yuzde)
    if v is None:
        return None
    if v > FON_AKIS_BANT_YUZDE:
        return FON_AKIS_GIRIS
    if v < -FON_AKIS_BANT_YUZDE:
        return FON_AKIS_CIKIS
    return FON_AKIS_NOTR


def fon_akis_puani(akis) -> float:
    k = str(akis).strip().upper() if akis is not None and akis == akis else ""
    if k == FON_AKIS_GIRIS:
        return FON_AKIS_PUAN
    if k == FON_AKIS_CIKIS:
        return -FON_AKIS_PUAN
    return 0.0


def akis_degeri(row):
    """Satirin fon akis durumu (yalniz TEFAS satirlarinda; digerlerinde None)."""
    try:
        if str(row.get("Kategori", "")) != "TEFAS":
            return None
        v = row.get("Fon_Akis")
        return None if v is None or v != v else v
    except Exception:
        return None


def fon_akis_ozeti(tarih, pay, fiyat, yatirimci=None, gun=FON_AKIS_GUN) -> dict:
    """Bir fonun gunluk serilerinden son `gun` islem gunu akis ozeti. Seriler ayni sirada (tarih artan) olmalidir.
    Doner: {Pay_Degisim_20G (%), Net_Akis_20G (TL: gunluk pay farki x o gunun fiyati toplami),
            Yatirimci_Degisim_20G, Fon_Akis}; yetersiz veri -> bos sozluk."""
    import pandas as _pd
    try:
        d = _pd.DataFrame({"t": _pd.to_datetime(_pd.Series(list(tarih)), errors="coerce"),
                           "pay": _pd.to_numeric(_pd.Series(list(pay)), errors="coerce"),
                           "fiyat": _pd.to_numeric(_pd.Series(list(fiyat)), errors="coerce")})
        if yatirimci is not None:
            d["yat"] = _pd.to_numeric(_pd.Series(list(yatirimci)), errors="coerce")
        d = d.dropna(subset=["t", "pay"]).sort_values("t")
        d = d[d["pay"] > 0]
    except Exception:
        return {}
    if len(d) < gun + 1:
        return {}
    son, once = float(d["pay"].iloc[-1]), float(d["pay"].iloc[-(gun + 1)])
    if once <= 0:
        return {}
    pay_deg = round((son / once - 1) * 100, 2)
    akis = float((d["pay"].diff() * d["fiyat"]).tail(gun).sum())
    sonuc = {"Pay_Degisim_20G": pay_deg, "Net_Akis_20G": round(akis, 0), "Fon_Akis": fon_akis_durumu(pay_deg)}
    if "yat" in d.columns and d["yat"].notna().iloc[-1] and d["yat"].notna().iloc[-(gun + 1)]:
        sonuc["Yatirimci_Degisim_20G"] = int(d["yat"].iloc[-1] - d["yat"].iloc[-(gun + 1)])
    return sonuc


def _teknik_alt_skor(rsi, ret1m, vol=30.0, kategori=None, tur=None, akis=None):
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

    vol_s = _vol_puani(vol, kategori, tur)   # v2.0.7.441: kategori ici sira (kategori yoksa sabit bantlar)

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


def optima_score(rsi, ret1m, vol=30.0, has_fundamental=False, pb=None, pe=None, dy=None, kategori=None, tur=None,
                 akis=None):
    """
    Optima Skoru (0-100): teknik + temel faktörler.
    Ağırlıklar: RSI Zonu 25%, Momentum 35%, Volatilite 15% (teknik toplam
    75), Temel analiz 25%. v2.0.7.79'da _teknik_alt_skor()/_temel_alt_skor()
    yardımcılarına bölündü - dış davranış (dönen sayı) DEĞİŞMEDİ, sadece
    tek kaynak haline getirildi. v2.0.7.132'de app.py'den scoring.py'ye
    taşındı (bkz. modül docstring'i).
    """
    teknik = _teknik_alt_skor(rsi, ret1m, vol, kategori, tur)   # 0-75 (v2.0.7.441: kategori ici volatilite)

    if has_fundamental:
        temel = _temel_alt_skor(pb, pe, dy)      # 0-25
        return _akis_ekle(min(100, round(teknik + temel, 1)), akis)

    # Temel analiz verisi YOKSA: 75 üzerinden hesaplanan skoru 100'e normalize et
    # Böylece TEFAS/Kripto/Döviz/Maden varlıkları BIST ile adil karşılaştırılır
    return _akis_ekle(min(100, round(teknik * (100.0 / 75.0), 1)), akis)


def _akis_ekle(skor, akis):
    """v2.0.7.442: fon para akisi puani (+5/-5/0) normalize skora eklenir, 0-100 sinirli. akis yoksa skor aynen."""
    p = fon_akis_puani(akis)
    if not p:
        return skor
    return max(0.0, min(100.0, round(float(skor) + p, 1)))


# v2.0.7.444 (1 Aralik 2026, Bahri'nin karari, geri testlerle secildi): TEK SAT SINYALI. Fiyat 20 gunluk
# ortalamanin %2'den fazla altina inerse (son fiyat / MA20 < 0,98) sinyal SAT olur; skor ne olursa olsun once gelir.
# KADEMELI SAT ve NET SAT kaldirildi. Oran bilinmiyorsa (20 gunden az veri) SAT verilmez.
SAT_MA20_ORAN = 0.98
SAT_ETIKET, SAT_SINIF = "SAT", "sig-n"


def sat_mi(ma20_oran) -> bool:
    """Son fiyat / 20 gunluk ortalama < 0,98 mi? Bilinmeyen (None/NaN/metin) -> False."""
    try:
        f = float(ma20_oran)
    except (TypeError, ValueError):
        return False
    if f != f or f <= 0:
        return False
    return f < SAT_MA20_ORAN


# v2.0.7.448 (1 Aralik 2026, Bahri'nin karari - "Tum sinyaller Trend-Risk'ten"): sinyal artik Optima skorundan
# DEGIL, Trend-Risk kuralindan uretilir (butce tablosu "al" derken ayni satirda TUT IZLE yaziyordu):
#   SAT      : fiyat < 0,98 x 20 gunluk ortalama (v2.0.7.444; her seyden once)
#   AL       : Trend-Risk'e uygun - fiyat 60 gunluk ortalamanin ustunde VE 3 aylik getiri pozitif
#              (kripto diliminde stabil coin ve altin tokenleri haric)
#   TUT IZLE : diger her durum (gostergeler bilinmiyorsa da)
# GUCLU AL / KADEMELI AL kaldirildi. Optima skoru tablolarda bilgi olarak gosterilmeye devam eder.
AL_ETIKET, AL_SINIF = "AL", "sig-g"
TUT_ETIKET, TUT_SINIF = "TUT İZLE", "sig-t"

# Kripto diliminde Trend-Risk adayi olamayanlar: fiyati dolara/avroya ya da altina bagli tokenler (v2.0.7.445'te
# portfoy_optimizasyon'da tanimlandi; sinyal de kullandigi icin buraya tasindi). TL'nin deger kaybi bunlarin 3 aylik
# getirisini pozitif, volatilitesini dusuk gosterir; geri testte fiilen dolar tutmak demekti.
TR_HARIC_KRIPTO = frozenset({"USDT", "USDC", "DAI", "FDUSD", "TUSD", "BUSD", "USDP", "PYUSD", "USDE", "USDD",
                             "EURC", "EURT", "EURI", "PAXG", "XAUT"})


def trend_risk_uygun_mu(sma60_alti, ret3m, kategori=None, ticker=None) -> bool:
    """Trend-Risk uygunlugu (butce optimizasyonu ve AL sinyali ayni fonksiyonu kullanir): fiyat 60 gunluk
    ortalamanin ustunde (SMA60_Alti False) VE Ret3M > 0. Gosterge bilinmiyorsa False. KRIPTO'da TR_HARIC_KRIPTO
    tickerlari False."""
    if _bool_veya_none(sma60_alti) is not False:
        return False
    r = _sayi_veya_none(ret3m)
    if r is None or r <= 0:
        return False
    if str(kategori or "").upper() == "KRIPTO" and str(ticker or "").strip().upper() in TR_HARIC_KRIPTO:
        return False
    return True


def get_signal(score, rsi, trend, ma20_oran=None, trend_uygun=None):
    """Etiketler: SAT, AL, TUT IZLE (v2.0.7.448). score/rsi/trend artik etiketi belirlemez; eski cagrilar bozulmasin
    diye imzada duruyor. trend_uygun: trend_risk_uygun_mu() sonucu (satirsiz cagrida None -> TUT IZLE)."""
    if sat_mi(ma20_oran):
        return SAT_ETIKET, SAT_SINIF
    if trend_uygun:
        return AL_ETIKET, AL_SINIF
    return TUT_ETIKET, TUT_SINIF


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
_AL_ETIKETLERI = ("AL", "GÜÇLÜ AL", "KADEMELİ AL")   # v2.0.7.448: AL (eski ikisi geriye uyum icin)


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
                            pb=None, pe=None, dy=None, kategori=None, tur=None, akis=None):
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
    rsi_s, mom_s, vol_s = _teknik_alt_skor_ayristirilmis(rsi, ret1m, vol, kategori, tur)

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


def _teknik_alt_skor_ayristirilmis(rsi, ret1m, vol=30.0, kategori=None, tur=None, akis=None):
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

    vol_s = _vol_puani(vol, kategori, tur)   # v2.0.7.441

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

    Doner: {"SMA60_Alti": bool|None, "Ret3M": float|None, "Hacim_Dusuyor": bool|None, "MA20_Oran": float|None}
      MA20_Oran     : v2.0.7.444 - son kapanis / son 20 kapanisin ortalamasi (20 bardan az veri -> None)
      SMA60_Alti    : son kapanis, son 60 kapanisin ortalamasinin altinda mi (60 bardan az veri -> None)
      Ret3M         : 90 takvim gunu onceki (en yakin onceki) kapanisa gore % getiri; seri o kadar geriye
                      uzanmiyorsa en fazla 5 gun kisa pencere kabul edilir, daha kisaysa None. Tarih indeksi
                      olmayan seride None (bar sayisindan tarih uydurulmaz).
      Hacim_Dusuyor : son 5 gunun ortalama hacmi son 20 gunun ortalamasinin %80'i veya altinda mi. Bugunun
                      kismi hacim cubugu dislanir (worker ile ayni koruma). Hacim yok/hep 0/20 gunden az -> None.
    """
    import pandas as _pd
    sonuc = {"SMA60_Alti": None, "Ret3M": None, "Hacim_Dusuyor": None, "MA20_Oran": None}
    s = _seri_temizle(close)
    if s is None:
        return sonuc
    s = s.dropna()
    s = s[s > 0]
    if s.empty:
        return sonuc
    if isinstance(s.index, _pd.DatetimeIndex):
        s = s[~s.index.isna()].sort_index()
    if len(s) >= 20:   # v2.0.7.444: tek SAT sinyali icin son fiyat / 20 gunluk ortalama
        _m20 = float(s.tail(20).mean())
        if _m20 > 0:
            sonuc["MA20_Oran"] = round(float(s.iloc[-1]) / _m20, 4)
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


def tefas_skorlari(df):
    """v2.0.7.442: TEFAS satirlarinin Optima skoru (RSI + 1A getiri + fon turu ici volatilite + para akisi).
    Fiyati olan TEFAS satirlari icin {index: skor} doner. Esikler cagiranin ayarladigi (vol_esiklerini_ayarla) ya da
    CSV'deki esiklerdir. TEFAS skoru artik CSV'ye yazilir (onceden sayfa hesapliyordu); boylece liste, detay,
    Ana Sayfa, e-posta ve Firsat Radari para akisi dahil ayni sayiyi gorur."""
    import pandas as _pd
    out = {}
    if df is None or len(df) == 0 or "Kategori" not in df.columns:
        return out
    m = df["Kategori"].astype(str) == "TEFAS"
    if "Son_Fiyat" in df.columns:
        m &= _pd.to_numeric(df["Son_Fiyat"], errors="coerce").fillna(0) > 0
    for i, r in df[m].iterrows():
        def _f(k, v):
            x = _sayi_veya_none(r.get(k))
            return v if x is None else x
        out[i] = optima_score(_f("RSI", 50.0), _f("Ret1M", 0.0), vol=_f("Vol", 30.0), has_fundamental=False,
                              kategori="TEFAS", tur=r.get("Tur"), akis=r.get("Fon_Akis"))
    return out
