# -*- coding: utf-8 -*-
"""
portfoy_optimizasyon.py - Portföy/Bütçe Optimizasyonu'nun TEK, PAYLAŞILAN kaynağı.

app.py (Ana Sayfa), emailer.py ve emailer_standalone.py'nin ÜÇÜ de bu
modülü çağırır; bu yüzden aynı veri + aynı strateji = BİREBİR aynı tablo.
Streamlit'e bağımlı DEĞİLDİR.

v2.0.7.359 (3 Ekim 2026, Bahri'nin bulgusu - Ana Sayfa ile e-posta tablosu
varlık seçimi/lot/sıra bakımından farklı çıkıyordu):
  1) "Artan bakiye" lot dağıtımı (v2.0.7.21) SADECE app.py'de vardı, e-postada
     yoktu -> lot sayıları ve toplam tutar farklıydı. Artık burada, ortak.
  2) Nihai sıralama app.py'de kararsız (quicksort) bir sort ile yapılıyordu;
     eşit skorlu varlıkların sırası Ana Sayfa'da farklı çıkıyordu. Artık tek
     ve deterministik: (yuvarlanmış skor azalan, Ticker artan).
  3) Eski "kategori garantili" algoritma bütçeyi AŞIYORDU (30.000 TL bütçede
     38.940 TL öneriyordu: doldurma adımı varlık başına bütçe/max_assets
     kullanıyordu). İki strateji artık AYNI tahsis akışını paylaşıyor; tek fark
     "her kategoriye kaç slot düştüğü":
       a) "kuresel"            -> tüm havuzdan en yüksek skorlu max_assets varlık
       b) "kategori_guvenceli" -> uygun adayı olan HER kategoriye garantili slot,
                                  kalan slotlar en yüksek skorlulara

v2.0.7.445 (1 Aralik 2026, Bahri'nin karari - "en verimli en karli yontemi sisteme uygulamak istiyorum"):
  c) "trend_risk" (VARSAYILAN) -> geri testlerde (Oca-Haz 2025, Oca-Haz 2026, Haz-Agu 2026) en tutarli sonucu
     veren yontem. Uygunluk: fiyat 60 gunluk ortalamanin ustunde VE 3 aylik getiri pozitif (SAT olmayan; kripto
     diliminde stabil coin ve altin tokenleri haric). Kategori icinde 3 aylik getiri / volatilite (risk basina
     getiri) sirasi. Yer sayisi = max_assets x risk agirligi (en buyuk artik yontemi; Orta 10'da BIST 4, TEFAS 3,
     maden 1, doviz 1, kripto 1). Her varliga esit butce (butce / max_assets). Dolmayan yer en iyi para piyasasi
     fonuna. Optima skoru tabloda ve sinyalde kalir; secim Trend-Risk sirasiyla yapilir.
     v2.0.7.475 (23 Aralik 2026): 2023-2026 testinde toplamda en cok kazandiran, ama 2024'te ve 2026 krizinde para
     piyasasi fonunun gerisinde; "en tutarli" ifadesi metinlerden cikarildi (PROJE_NOTLARI GERI TEST 3-4).
  Ayni surumde "kuresel" stratejisinde de kategori yer sayisi risk agirligini izler (Bahri: kategori butcesi
  zorunlu); onceden tum havuzdan en yuksek skorlu N varlik secildigi icin sepet neredeyse tamamen fon oluyordu.
"""
import time
import pandas as pd

from scoring import optima_score as _optima_score_fn
from scoring import dusus_trendinde_mi as _dusus_trendinde_mi
from scoring import akis_degeri as _akis_degeri
from scoring import sat_mi as _sat_mi   # v2.0.7.444: tek SAT sinyali
from scoring import _bool_veya_none as _bool_veya_none
from scoring import trend_risk_uygun_mu as _trend_risk_uygun_mu, TR_HARIC_KRIPTO as _TR_HARIC_KRIPTO   # v2.0.7.448

STRATEJILER = ("trend_risk", "kuresel", "kategori_guvenceli")
VARSAYILAN_STRATEJI = "trend_risk"   # v2.0.7.445

# Kullanıcıya gösterilen ad/açıklamalar TEK yerde (uygulama + e-posta aynı metni kullanır)
# v2.0.7.404 (Bahri'nin talebi): seçenek adları "Optimal Dağılım" ve "Kategorik Dağılım" oldu
# (önceki adlar PROJE_NOTLARI'nda). Kayıtlı tercih ETİKETLE değil kodla
# ('kuresel' | 'kategori_guvenceli') saklandığı için kullanıcı ayarları etkilenmez.
STRATEJI_ETIKET = {
    "trend_risk": "Trend-Risk",
    "kuresel": "Optimal Dağılım",
    "kategori_guvenceli": "Kategorik Dağılım",
}
STRATEJI_SECENEK = {
    "trend_risk": "Trend-Risk",
    "kuresel": "Optimal Dağılım",
    "kategori_guvenceli": "Kategorik Dağılım",
}
STRATEJI_ACIKLAMA = {
    "trend_risk": ("Fiyatı 60 günlük ortalamanın üstünde ve 3 aylık getirisi pozitif olan varlıklar, kendi "
                   "kategorisinde alınan risk başına getiriye (3 aylık getiri / volatilite) göre sıralanır. "
                   "Kategori payları risk profilinizi izler, her varlığa eşit bütçe ayrılır; uygun aday "
                   "çıkmayan yer para piyasası fonuna gider. 2023-2026 testlerinde toplamda en çok kazandıran yöntemdir; "
                   "2024'te ve 2026 krizinde para piyasası fonunun gerisinde kalmıştır."),
    "kuresel": ("Her kategoriye risk profilinizdeki payı kadar yer ayrılır; o kategoride "
                "en yüksek Optima skorlu varlıklar seçilir. Bir kategoride yeterli aday "
                "yoksa kalan yer diğer kategorilerin en yüksek skorlularına geçer."),
    "kategori_guvenceli": ("Uygun adayı olan her kategoriden (TEFAS, BIST, Döviz, "
                           "Değerli Maden, Kripto) en yüksek skorlu varlıklar "
                           "seçilir; sepet kategoriler arasında dengelenir."),
}

MIN_SKOR = 60.0


def _skor_hesapla(row) -> float:
    """Önce varsa canlı Optima_Skor (Fırsat Radarı dahil), yoksa scoring.py
    formülüyle RSI/Ret1M/Vol'den taze hesaplar."""
    # v2.0.7.363 (Bahri'nin bulgusu - ILU): ESKIDEN `if v > 0` vardi; piyasa tedbiri
    # listesinin ACIKCA 0.0'a sifirladigi varliklar (117 fon + ILU + 3 hisse) "puan
    # yok" sayilip bayat RSI/getiriden YENIDEN puanlaniyor (ILU 0 -> 78,7) ve
    # sepete giriyordu. Artik NaN = eksik (hesapla), 0.0 = ACIK SIFIR (secilemez).
    for col in ["Optima_Skor", "optima_skor", "OptimaSkoru"]:
        if col in row.index and pd.notna(row[col]):
            return float(row[col])
    rsi = float(row.get("RSI", 50) or 50)
    ret1m = float(row.get("Ret1M", 0) or 0)
    vol = float(row.get("Vol", 30) or 30)
    return _optima_score_fn(rsi, ret1m, vol=vol, has_fundamental=False,
                            kategori=row.get("Kategori"), tur=row.get("Tur"),
                            akis=_akis_degeri(row))   # v2.0.7.441/442


MAKS_GETIRI_YASI_GUN = 10


TREND_GRUP_MIN = 5   # v2.0.7.440: ortanca icin en az bu kadar Ret3M'i bilinen uye; azsa ust gruba (kategori) dusulur


def _trend_grubu(kategori, tur) -> tuple:
    """Goreli dusus trendi kurali icin karsilastirma grubu: TEFAS'ta fon turu (Tur), digerlerinde kategori."""
    kat = str(kategori or "")
    if kat == "TEFAS":
        t = "" if tur is None or (isinstance(tur, float) and tur != tur) else str(tur).strip()
        return (kat, t)
    return (kat, "")


def trend_grup_ortancalari(df_uni: pd.DataFrame) -> dict:
    """{(kategori, tur): ortanca Ret3M} - Ret3M'i bilinen ve fiyati olan TUM evren uzerinden (yalniz havuzdan
    degil). Uye sayisi TREND_GRUP_MIN'den az olan alt grup kaydedilmez; boylece kategori ortancasina dusulur."""
    if df_uni is None or df_uni.empty or "Ret3M" not in df_uni.columns:
        return {}
    d = df_uni[["Kategori"]].copy()
    d["_r3"] = pd.to_numeric(df_uni["Ret3M"], errors="coerce")
    if "Son_Fiyat" in df_uni.columns:
        d = d[pd.to_numeric(df_uni["Son_Fiyat"], errors="coerce").fillna(0) > 0]
    d = d.dropna(subset=["_r3"])
    tur = df_uni.loc[d.index, "Tur"] if "Tur" in df_uni.columns else pd.Series(None, index=d.index)
    d["_g"] = [_trend_grubu(k, t) for k, t in zip(d["Kategori"], tur)]
    ort = {}
    for kat, grp in d.groupby("Kategori"):
        if len(grp) >= TREND_GRUP_MIN:
            ort[(str(kat), "")] = float(grp["_r3"].median())
    for g, grp in d.groupby("_g"):
        if g[1] and len(grp) >= TREND_GRUP_MIN:
            ort[g] = float(grp["_r3"].median())
    return ort


def _trend_ortancasi(ortancalar: dict, kategori, tur):
    g = _trend_grubu(kategori, tur)
    if g in ortancalar:
        return ortancalar[g]
    return ortancalar.get((g[0], ""))


def _tefas_tazelik_suz(df_c: pd.DataFrame):
    """TEFAS fonlarinin getiri/RSI'si (Getiri_Tarihi kolonu) son 10 gun icinde GERCEK
    fiyatlardan hesaplanmamissa o fon onerilmez. Kolon hic yoksa dogrulanamaz ->
    TEFAS tamamen disarida (bayat Excel verisiyle sessizce oneri vermemek icin).
    Dondurur: (suzulmus df, kullaniciya gosterilecek uyari | None)."""
    if df_c.empty:
        return df_c, None
    if "Getiri_Tarihi" not in df_c.columns:
        return df_c.iloc[0:0], ("TEFAS: getiri/RSI verisinin güncelliği doğrulanamadı "
                                "('Getiri_Tarihi' yok) - TEFAS fonları öneri dışı bırakıldı. "
                                "'TEFAS Aksam Guncelle' iş akışı çalışınca düzelir.")
    t = pd.to_datetime(df_c["Getiri_Tarihi"], errors="coerce")
    taze = t >= (pd.Timestamp.now().normalize() - pd.Timedelta(days=MAKS_GETIRI_YASI_GUN))
    n_bayat = int((~taze).sum())
    if n_bayat == 0:
        return df_c, None
    uyari = None
    if n_bayat / len(df_c) > 0.25:      # kucuk oranda (yeni fon vb.) sessizce elenir
        uyari = (f"TEFAS: {n_bayat} fonun getiri/RSI verisi güncel değil (son {MAKS_GETIRI_YASI_GUN} "
                 "günde gerçek fiyatlardan hesaplanmamış) - bu fonlar öneri dışı bırakıldı.")
    return df_c[taze], uyari


def _fiyat(row) -> float:
    p = float(row.get("Son_Fiyat", 0) or 0)
    return p if p > 0 else 1.0


def _slotlari_belirle(cat_pools: dict, max_assets: int, strateji: str, risk_weights: dict = None) -> dict:
    """Her kategoriye kaç varlık düşeceğini döndürür (strateji farkı SADECE burada)."""
    slots = {c: 0 for c in cat_pools}
    if strateji == "kategori_guvenceli":
        kats = list(cat_pools.keys())
        if len(kats) > max_assets:
            # Kategori sayısı varlık sayısından fazla: en iyi adayı en yüksek
            # skorlu max_assets kategori birer slot alır.
            kats = sorted(kats, key=lambda c: (-float(cat_pools[c]["_skor"].iloc[0]), c))[:max_assets]
            for c in kats:
                slots[c] = 1
            return slots
        taban = max(1, max_assets // len(kats))
        for c in kats:
            slots[c] = min(taban, len(cat_pools[c]))
        kalan = max_assets - sum(slots.values())
        if kalan > 0:
            artan = pd.concat(
                [cat_pools[c].iloc[slots[c]:].assign(_Kategori=c) for c in kats],
                ignore_index=True)
            if not artan.empty:
                artan = artan.sort_values(["_skor", "Ticker"], ascending=[False, True], kind="mergesort")
                for _, r in artan.head(kalan).iterrows():
                    slots[r["_Kategori"]] += 1
        return slots

    # "kuresel" - v2.0.7.445 (Bahri: kategori butcesi zorunlu): once her kategoriye risk agirligi kadar yer
    # (yer_sayilari; havuzdaki aday sayisiyla sinirli), dolmayan yerler kalan adaylarin en yuksek skorlularina.
    # Agirlik verilmezse (eski cagri) saf kuresel en iyi N.
    if risk_weights:
        hedef = yer_sayilari({c: risk_weights.get(c, 0) for c in cat_pools}, max_assets)
        for c in cat_pools:
            slots[c] = min(hedef.get(c, 0), len(cat_pools[c]))
        kalan = max_assets - sum(slots.values())
        if kalan > 0:
            artan = pd.concat([cat_pools[c].iloc[slots[c]:].assign(_Kategori=c) for c in cat_pools],
                              ignore_index=True)
            if not artan.empty:
                artan = artan.sort_values(["_skor", "Ticker"], ascending=[False, True], kind="mergesort")
                for _, r in artan.head(kalan).iterrows():
                    slots[r["_Kategori"]] += 1
        return slots
    tum = pd.concat([df.assign(_Kategori=c) for c, df in cat_pools.items()], ignore_index=True)
    tum = tum.sort_values(["_skor", "Ticker"], ascending=[False, True], kind="mergesort")
    for c, grp in tum.head(max_assets).groupby("_Kategori"):
        slots[c] = len(grp)
    return slots


def _on_suz(df_uni: pd.DataFrame, cat: str, sonuc: dict, watchlist_mode: bool) -> pd.DataFrame:
    """Iki strateji ailesinin ortak on suzgeci (v2.0.7.445'te optimize_portfolio'dan ayrildi, davranis ayni):
    fiyat/TEFAS tazeligi, sinirli veri, tedbir/KAP etiketi."""
    if cat == "TEFAS":
        df_c = df_uni[(df_uni["Kategori"] == cat) & (df_uni["Ret1M"] != 0)].copy()
        df_c, _uyari = _tefas_tazelik_suz(df_c)
        if _uyari:
            sonuc["uyarilar"].append(_uyari)
        # v2.0.7.392: genc fon (~1 yildan kisa gecmis) icin AL sinyali uretilmedigi icin otomatik portfoy onerisine alinmaz
        # (izleme listesi modunda kullanicinin secimi korunur).
        if not watchlist_mode and "Veri_Sinirli" in df_c.columns:
            df_c = df_c[~df_c["Veri_Sinirli"].fillna(False).astype(bool)]
    else:
        df_c = df_uni[(df_uni["Kategori"] == cat) & (df_uni["Son_Fiyat"] > 0)].copy()
        # v2.0.7.378: 260 islem gunu altindaki (SINIRLI VERI) hisse icin AL sinyali uretilmedigi
        # icin otomatik portfoy onerisine de ALINMAZ (izleme listesi modunda kullanicinin secimi korunur).
        if not watchlist_mode and "Veri_Sinirli" in df_c.columns:
            df_c = df_c[~df_c["Veri_Sinirli"].fillna(False).astype(bool)]
    # v2.0.7.380: tedbir/KAP etiketi tasiyan varlik (KAP DIKKAT skoru yariya iner ama 60 ustunde kalabilir)
    # AL gibi onerilmez (TUM kategoriler); izleme listesi modunda kullanicinin secimi etiketiyle gosterilir.
    if not watchlist_mode and "Piyasa_Tedbiri" in df_c.columns:
        df_c = df_c[df_c["Piyasa_Tedbiri"].fillna("").astype(str) == ""]
    return df_c


def _sat_suz(df_c: pd.DataFrame, cat: str, sonuc: dict, watchlist_mode: bool) -> pd.DataFrame:
    """v2.0.7.444: SAT sinyalindeki varlik (fiyat < 0,98 x MA20) alinmaz; oran yoksa kural uygulanmaz."""
    if not watchlist_mode and not df_c.empty and "MA20_Oran" in df_c.columns:
        _sm = df_c["MA20_Oran"].map(_sat_mi).astype(bool)
        if _sm.any():
            sonuc["sat_elenen"][cat] = sonuc["sat_elenen"].get(cat, 0) + int(_sm.sum())
            df_c = df_c[~_sm]
    return df_c


def yer_sayilari(risk_weights: dict, max_assets: int) -> dict:
    """v2.0.7.445: kategori yer sayisi = max_assets x agirlik, en buyuk artik yontemiyle tam sayiya yuvarlanir
    (esit artikta agirligi buyuk olan, sonra adi). Orta 10 varlik: BIST 4, TEFAS 3, MADEN 1, DOVIZ 1, KRIPTO 1."""
    w = {c: float(v) for c, v in (risk_weights or {}).items() if v and float(v) > 0}
    toplam = sum(w.values())
    if toplam <= 0 or max_assets <= 0:
        return {c: 0 for c in w}
    ham = {c: max_assets * v / toplam for c, v in w.items()}
    yer = {c: int(h) for c, h in ham.items()}
    kalan = max_assets - sum(yer.values())
    for c in sorted(w, key=lambda c: (-(ham[c] - yer[c]), -w[c], c))[:kalan]:
        yer[c] += 1
    return yer


# v2.0.7.448: TR_HARIC_KRIPTO ve uygunluk kurali scoring.py'ye tasindi (AL sinyali de ayni kurali kullanir)
TR_HARIC_KRIPTO = _TR_HARIC_KRIPTO


def _sayi(x):
    try:
        f = float(x)
        return None if f != f else f
    except (TypeError, ValueError):
        return None


def _trend_risk_uygun(df_c: pd.DataFrame, cat: str) -> pd.DataFrame:
    """Fiyat 60 gunluk ortalamanin ustunde (SMA60_Alti False) VE Ret3M > 0. Gosterge bilinmiyorsa aday degil."""
    if df_c.empty or not {"SMA60_Alti", "Ret3M"} <= set(df_c.columns):
        return df_c.iloc[0:0]
    m = [_trend_risk_uygun_mu(a, r, cat, t) for a, r, t in zip(df_c["SMA60_Alti"], df_c["Ret3M"], df_c["Ticker"])]
    return df_c[pd.Series(m, index=df_c.index, dtype=bool)]


def _risk_basina_getiri(df_c: pd.DataFrame, vol_taban: float = 1.0) -> pd.Series:
    vol = df_c["Vol"].map(_sayi) if "Vol" in df_c.columns else pd.Series(30.0, index=df_c.index)
    vol = vol.fillna(30.0).clip(lower=vol_taban)
    return df_c["Ret3M"].map(_sayi).astype(float) / vol.astype(float)


def _para_piyasasi_fonlari(df_uni: pd.DataFrame, sonuc: dict) -> pd.DataFrame:
    """Trend-Risk'te dolmayan yerler icin: on suzgec ve SAT suzgecinden gecen para piyasasi fonlari,
    3 aylik getiri / volatilite sirasiyla (geri testteki yedek)."""
    if "Tur" not in df_uni.columns:
        return df_uni.iloc[0:0]
    _gecici = {"uyarilar": [], "sat_elenen": {}}
    d = _on_suz(df_uni, "TEFAS", _gecici, False)
    d = _sat_suz(d, "TEFAS", _gecici, False)
    d = d[d["Tur"].fillna("").astype(str).str.contains("Para Piyasas", case=False)]
    d = d[d["Ret3M"].map(_sayi).notna()] if "Ret3M" in d.columns else d.iloc[0:0]
    if d.empty:
        return d
    d = d.assign(_m=_risk_basina_getiri(d, vol_taban=0.5))
    return d.sort_values(["_m", "Ticker"], ascending=[False, True], kind="mergesort")


def _trend_risk_havuzu(df_uni, cat, sonuc, watchlist_mode=False) -> pd.DataFrame:
    """Bir kategorinin Trend-Risk aday havuzu: on suzgec + SAT suzgeci + uygunluk; _m (risk basina getiri),
    _tr (Trend-Risk puani: kategori icinde _m yuzdelik sirasi, 0-100, en iyi 100) ve _skor (Optima) kolonlariyla,
    _m azalan sirali. v2.0.7.451: Ana Sayfa (_trend_risk) ve kategori sayfalari (trend_risk_puanlari) AYNI
    fonksiyonu kullanir, puanlar iki yerde birebir aynidir."""
    df_c = _on_suz(df_uni, cat, sonuc, watchlist_mode)
    df_c = _sat_suz(df_c, cat, sonuc, watchlist_mode)
    df_c = _trend_risk_uygun(df_c, cat)
    if not df_c.empty:
        df_c = df_c.assign(_m=_risk_basina_getiri(df_c))
        df_c["_tr"] = (df_c["_m"].rank(method="max", pct=True) * 100).round(1)
        df_c["_skor"] = df_c.apply(_skor_hesapla, axis=1)
        df_c = df_c.sort_values(["_m", "Ticker"], ascending=[False, True], kind="mergesort")
    return df_c


def trend_risk_puanlari(df_uni: pd.DataFrame, cat: str) -> dict:
    """v2.0.7.451: kategori sayfasi icin {Ticker: Trend-Risk puani}. Yalniz Ana Sayfa'nin aday havuzundaki
    varliklarin puani vardir (digerleri sozlukte yoktur). Hesap Ana Sayfa ile ayni (_trend_risk_havuzu)."""
    try:
        d = _trend_risk_havuzu(df_uni, cat, {"uyarilar": [], "sat_elenen": {}, "havuz_sayilari": {}}, False)
    except Exception:
        return {}
    if d.empty:
        return {}
    d = d.drop_duplicates("Ticker", keep="first")
    return {str(t): float(v) for t, v in zip(d["Ticker"], d["_tr"]) if _sayi(v) is not None}


def _trend_risk(df_uni, budget, risk_weights, max_assets, sonuc, watchlist_mode):
    yer = yer_sayilari(risk_weights, max_assets)
    sonuc["yer_sayilari"] = dict(yer)
    havuz = {}
    for cat, n in yer.items():
        df_c = _trend_risk_havuzu(df_uni, cat, sonuc, watchlist_mode)
        sonuc["havuz_sayilari"][cat] = int(len(df_c))
        havuz[cat] = df_c

    per = float(budget or 0) / max_assets if max_assets > 0 else 0.0
    secim, bos_yer = [], 0
    karsilanamayan = []
    for cat, n in yer.items():
        alinan = 0
        for _, row in havuz[cat].iterrows():
            if alinan >= n:
                break
            if not watchlist_mode and _fiyat(row) > per:
                continue     # payina dusen tutardan pahali: siradaki aday
            secim.append((cat, row))
            alinan += 1
        if alinan < n:
            bos_yer += n - alinan
            if len(havuz[cat]) and alinan == 0:
                karsilanamayan.append(cat)
    sonuc["elenen"] = [c for c, n in yer.items() if n > 0 and sonuc["havuz_sayilari"].get(c, 0) == 0]
    sonuc["karsilanamayan"] = karsilanamayan

    if bos_yer:
        pp = _para_piyasasi_fonlari(df_uni, sonuc)
        secili = {(c, r["Ticker"]) for c, r in secim}
        eklenen = 0
        for _, row in pp.iterrows():
            if eklenen >= bos_yer:
                break
            if ("TEFAS", row["Ticker"]) in secili or (not watchlist_mode and _fiyat(row) > per):
                continue
            row = row.copy()
            row["_tr"] = None
            row["_skor"] = _skor_hesapla(row)
            secim.append(("TEFAS", row))
            secili.add(("TEFAS", row["Ticker"]))
            eklenen += 1
        sonuc["para_piyasasi_yedek"] = eklenen

    rows = []
    for cat, row in secim:
        price = _fiyat(row)
        if watchlist_mode:
            lot, gercek = 0, 0.0
        else:
            lot = int(per / price) if price > 0 else 0
            gercek = round(lot * price, 2) if float(row.get("Son_Fiyat", 0) or 0) > 0 else per
        r = {"cat": cat, "ticker": row["Ticker"], "ad": str(row.get("Ad", row["Ticker"])),
             "skor": float(row["_skor"]), "fiyat": price, "lot": lot, "gercek": gercek,
             "rsi": float(row.get("RSI", 50)), "ret1m": float(row.get("Ret1M", 0)),
             "gercek_fiyat_var": float(row.get("Son_Fiyat", 0) or 0) > 0,
             "tr_puan": (None if row.get("_tr") is None or _sayi(row.get("_tr")) is None else float(row["_tr"])),
             "ret3m": _sayi(row.get("Ret3M")), "yedek_ppf": row.get("_tr") is None}
        rows.append(r)
    # Siralama: Trend-Risk puani azalan (para piyasasi yedegi en sonda), esitlikte Ticker
    rows.sort(key=lambda r: (r["tr_puan"] is None, -(r["tr_puan"] or 0), r["ticker"]))
    if watchlist_mode:
        sonuc["secilenler"] = rows
        sonuc["kalan_butce"] = 0.0
        return sonuc
    kalan = round(float(budget or 0) - sum(r["gercek"] for r in rows), 2)
    sonuc["kalan_butce"] = max(_artan_bakiye(rows, kalan), 0.0)
    sonuc["secilenler"] = rows
    return sonuc


def _artan_bakiye(rows, kalan):
    """Kalan butce, siradaki varliklardan baslayarak birer lot eklenerek dagitilir (v2.0.7.21'den; guvenlik
    freni: en fazla 100.000 iterasyon / 5 saniye - bkz. v2.0.7.92). Kalan tutari dondurur."""
    adaylar = [r for r in rows if r["gercek_fiyat_var"]]
    t0, iterasyon, ilerleme, fren = time.time(), 0, True, False
    while kalan > 0.01 and ilerleme and adaylar:
        ilerleme = False
        for r in adaylar:
            if 0 < r["fiyat"] <= kalan:
                r["lot"] += 1
                r["gercek"] = round(r["gercek"] + r["fiyat"], 2)
                kalan = round(kalan - r["fiyat"], 2)
                ilerleme = True
            iterasyon += 1
            if iterasyon >= 100_000 or time.time() - t0 > 5.0:
                fren = True
                break
        if fren:
            break
    return kalan


def optimize_portfolio(df_uni: pd.DataFrame, budget: float, risk_weights: dict,
                       max_assets: int, strateji: str = VARSAYILAN_STRATEJI,
                       watchlist_mode: bool = False) -> dict:
    """Döndürür:
      secilenler      : nihai (artan bakiye dağıtılmış, sıralı) varlık listesi
      elenen          : slot alamayan kategoriler (kendi havuzunda aday olsa bile)
      karsilanamayan  : payını karşılayacak hiçbir varlık bulunamayan kategoriler
      havuz_sayilari  : {kategori: uygun aday sayısı (skor>=60 ve Ret1M>0; trend_risk'te Trend-Risk uygunlugu)}
      strateji        : fiilen kullanılan strateji
      kalan_butce     : dağıtılamayan bakiye
    """
    if strateji not in STRATEJILER:
        strateji = VARSAYILAN_STRATEJI
    sonuc = {"secilenler": [], "elenen": [], "karsilanamayan": [],
             "havuz_sayilari": {}, "strateji": strateji, "kalan_butce": float(budget or 0),
             "uyarilar": [], "trend_elenen": {}, "sat_elenen": {}}
    if df_uni is None or df_uni.empty:
        return sonuc
    if strateji == "trend_risk":
        return _trend_risk(df_uni, budget, risk_weights, max_assets, sonuc, watchlist_mode)

    _trend_ort = trend_grup_ortancalari(df_uni)   # v2.0.7.440
    cat_pools = {}
    for cat, weight in risk_weights.items():
        if weight <= 0:
            continue
        df_c = _on_suz(df_uni, cat, sonuc, watchlist_mode)
        # v2.0.7.440 (Bahri, 30 Kasim 2026): dusus trendindeki varlik optimizasyon tablosuna ALINMAZ. Goreli kural:
        # fiyat 60 gunluk ortalamanin altinda VE 3 aylik getiri kendi grubunun ortancasindan kotu (scoring.py notu).
        # Izleme listesi modunda kullanicinin secimi korunur. Gosterge kolonlari yoksa (eski CSV) kural uygulanmaz.
        # (Filtre skor/1A suzmesinden SONRA uygulanir: not, yalniz tabloya girebilecekken cikarilanlari sayar.)
        if df_c.empty:
            sonuc["havuz_sayilari"][cat] = 0
            continue
        df_c["_skor"] = df_c.apply(_skor_hesapla, axis=1)
        df_c = (df_c[(df_c["Ret1M"] > 0) & (df_c["_skor"] >= MIN_SKOR)]
                .sort_values(["_skor", "Ticker"], ascending=[False, True], kind="mergesort"))
        if not watchlist_mode and not df_c.empty and {"SMA60_Alti", "Ret3M"} <= set(df_c.columns):
            _tur = df_c["Tur"] if "Tur" in df_c.columns else pd.Series(None, index=df_c.index)
            _dt = pd.Series([_dusus_trendinde_mi(a, r, _trend_ortancasi(_trend_ort, k, t)) for a, r, k, t in
                             zip(df_c["SMA60_Alti"], df_c["Ret3M"], df_c["Kategori"], _tur)], index=df_c.index)
            if _dt.any():
                sonuc["trend_elenen"][cat] = int(_dt.sum())
                df_c = df_c[~_dt]
        df_c = _sat_suz(df_c, cat, sonuc, watchlist_mode)
        sonuc["havuz_sayilari"][cat] = int(len(df_c))
        if not df_c.empty:
            cat_pools[cat] = df_c

    if not cat_pools:
        sonuc["elenen"] = [c for c, w in risk_weights.items() if w > 0]
        return sonuc

    def _satir(cat, row, price, lot, gercek):
        return {
            "cat": cat, "ticker": row["Ticker"], "ad": str(row.get("Ad", row["Ticker"])),
            "skor": float(row["_skor"]), "fiyat": price, "lot": lot, "gercek": gercek,
            "rsi": float(row.get("RSI", 50)), "ret1m": float(row.get("Ret1M", 0)),
            "gercek_fiyat_var": float(row.get("Son_Fiyat", 0) or 0) > 0,
            "ret3m": _sayi(row.get("Ret3M")),     # v2.0.7.453: ana tablo sutunu (tum stratejiler)
        }

    def _sirala(rows):
        # Görünen skor (1 ondalık) eşitse Ticker alfabetik - HER yerde aynı sıra
        return sorted(rows, key=lambda r: (-round(r["skor"], 1), r["ticker"]))

    slots = _slotlari_belirle(cat_pools, max_assets, strateji, risk_weights)

    # Watchlist (bütçe yok): sadece seçim, tutar/lot yok
    if watchlist_mode:
        rows = []
        for cat, n in slots.items():
            for _, row in cat_pools[cat].head(n).iterrows():
                rows.append(_satir(cat, row, _fiyat(row), 0, 0.0))
        sonuc["secilenler"] = _sirala(rows)
        sonuc["elenen"] = [c for c, w in risk_weights.items() if w > 0 and slots.get(c, 0) <= 0]
        sonuc["kalan_butce"] = 0.0
        return sonuc

    # Kalite ağırlıklı kategori bütçeleri
    adj, toplam_adj = {}, 0.0
    for cat, weight in risk_weights.items():
        n = slots.get(cat, 0)
        if cat not in cat_pools or n <= 0:
            continue
        kalite = float(cat_pools[cat]["_skor"].head(n).mean()) / 100.0
        adj[cat] = weight * kalite
        toplam_adj += adj[cat]
    if toplam_adj > 0:
        adj = {c: a / toplam_adj for c, a in adj.items()}

    rows, karsilanamayan = [], []
    for cat, agirlik in adj.items():
        sample = cat_pools[cat].head(slots[cat])
        cat_bud = budget * agirlik
        aktif = list(sample.iterrows())
        per = 0.0
        # Payını karşılayamayan varlık elenir, kalan bütçe kalanlara dağılır
        while aktif:
            pay = cat_bud / len(aktif)
            elenecek = [i for i, (_, r) in enumerate(aktif) if _fiyat(r) > pay]
            if not elenecek:
                per = pay
                break
            aktif = [x for i, x in enumerate(aktif) if i not in elenecek]
        else:
            per = 0.0
        if not aktif:
            karsilanamayan.append(cat)
            continue
        for _, row in aktif:
            price = _fiyat(row)
            lot = int(per / price) if price > 0 else int(per)
            gercek_var = float(row.get("Son_Fiyat", 0) or 0) > 0
            gercek = round(lot * price, 2) if gercek_var else per
            rows.append(_satir(cat, row, price, lot, gercek))

    # Artan bakiye: kalan bütçe, skoru en yüksek varlıklardan başlayarak
    # birer lot daha eklenerek dağıtılır (v2.0.7.21'den taşındı; güvenlik
    # freni: en fazla 100.000 iterasyon / 5 saniye - bkz. v2.0.7.92).
    rows = _sirala(rows)
    kalan = _artan_bakiye(rows, round(budget - sum(r["gercek"] for r in rows), 2))

    sonuc["secilenler"] = rows
    sonuc["karsilanamayan"] = karsilanamayan
    sonuc["elenen"] = [c for c, w in risk_weights.items() if w > 0 and c not in adj]
    sonuc["kalan_butce"] = max(kalan, 0.0)
    return sonuc


def elenen_notu(sonuc: dict) -> str:
    """Slot alamayan kategoriler için DOĞRU açıklama - uygulama ve e-posta AYNI
    metni kullanır. Ayrım: (1) hiç uygun adayı olmayan kategoriler, (2) adayı
    olduğu halde diğer kategorilere göre daha düşük skorlu kalanlar."""
    elenen = sonuc.get("elenen") or []
    if sonuc.get("strateji") == "trend_risk":   # v2.0.7.445
        parca = []
        if elenen:
            parca.append("uygun aday bulunamadı (fiyatı 60 günlük ortalamanın üstünde ve 3 aylık getirisi pozitif, "
                         f"SAT sinyalinde olmayan varlık yok): {', '.join(elenen)}")
        n_pp = int(sonuc.get("para_piyasasi_yedek") or 0)
        if n_pp:
            parca.append(f"dolmayan {n_pp} yer para piyasası fonuna ayrıldı")
        return ("Trend-Risk: " + "; ".join(parca) + ".") if parca else ""
    if not elenen:
        return ""
    havuz = sonuc.get("havuz_sayilari", {})
    adaysiz = [c for c in elenen if havuz.get(c, 0) == 0]
    yarisi_kaybeden = [c for c in elenen if havuz.get(c, 0) > 0]
    parcalar = []
    if adaysiz:
        parcalar.append("uygun aday bulunamadı (skor ≥ 60, pozitif 1 aylık getiri ve düşüş trendinde olmama şartını "
                        f"sağlayan varlık yok): {', '.join(adaysiz)}")
    if yarisi_kaybeden:
        parcalar.append("adayları var ancak şu an diğer kategorilerin adaylarından daha düşük "
                        f"skorlu kaldı: {', '.join(yarisi_kaybeden)}")
    return "Bütçe diğer kategorilere dağıtıldı - " + "; ".join(parcalar) + "."


def trend_notu(sonuc: dict) -> str:
    """v2.0.7.440: dusus trendi kurali nedeniyle tabloya alinmayan varlik sayilari (uygulama ve e-posta ayni metin)."""
    te = {c: n for c, n in (sonuc.get("trend_elenen") or {}).items() if n}
    se = {c: n for c, n in (sonuc.get("sat_elenen") or {}).items() if n}   # v2.0.7.444
    _s = lambda d: ", ".join(f"{c} {n}" for c, n in sorted(d.items(), key=lambda x: (-x[1], x[0])))
    parca = []
    if te:
        parca.append("Düşüş trendi kuralı (fiyat 60 günlük ortalamanın altında ve 3 aylık getiri kendi grubunun "
                     f"ortanca getirisinden kötü) nedeniyle tabloya alınmayan: {_s(te)}.")
    if se:
        parca.append(f"SAT sinyali (fiyat 20 günlük ortalamanın %2'den fazla altında) nedeniyle tabloya alınmayan: {_s(se)}.")
    return " ".join(parca)


def havuz_ozeti(sonuc: dict) -> str:
    """Örn. 'TEFAS 166 · KRIPTO 72 · DOVIZ 9 · BIST 1 · MADEN 0' (uygun aday sayıları)."""
    h = sonuc.get("havuz_sayilari", {})
    return " · ".join(f"{c} {n}" for c, n in sorted(h.items(), key=lambda x: (-x[1], x[0])))


def havuz_kosulu(sonuc: dict) -> str:
    """v2.0.7.445: 'Uygun aday havuzu' satirindaki kosul metni stratejiye gore (uygulama ve e-posta ayni metin)."""
    if (sonuc or {}).get("strateji") == "trend_risk":
        return "fiyat 60 günlük ortalamanın üstünde, 3 aylık getiri pozitif, SAT sinyalinde değil"
    return "skor ≥ 60, pozitif 1A getiri, düşüş trendinde değil"


def yer_ozeti(sonuc: dict) -> str:
    """v2.0.7.445: Trend-Risk yer dagilimi, orn. 'BIST 4 · TEFAS 3 · DOVIZ 1 · KRIPTO 1 · MADEN 1'."""
    y = (sonuc or {}).get("yer_sayilari") or {}
    return " · ".join(f"{c} {n}" for c, n in sorted(y.items(), key=lambda x: (-x[1], x[0])) if n)
