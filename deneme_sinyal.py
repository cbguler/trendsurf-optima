# -*- coding: utf-8 -*-
"""v2.0.7.477 - Deneme portfoyu 2'nin ("Ucuz + Yukseliste + Az Oynak") 3 aylik hisse listesi.

Kural GERI TEST 5'teki "Degerleme+Momentum+Oynaklik" ile AYNI (geri_test/kalite/bt.py): Ocak/Nisan/Temmuz/Ekim basinda,
onceki ayin son islem gunune kadarki veriyle BIST hisseleri siralanir. Uretilen liste deneme_sinyal tablosuna BIR KEZ
yazilir ve sonradan degismez. Uygulama ve gercek portfoyler bu dosyayi KULLANMAZ.

Kaynak: Is Yatirim (fiyat, piyasa degeri, hacim, bilanco); KAP (yalniz sinyal gununden sonra yayinlanan raporu ayiklamak
icin). NOT: Is Yatirim yil icinde gecen yilin rakamlarini (yil sonu ve ayni donem) sirketin SON raporunun satin alma
gucune cevirir (24.12.2026'da BIMAS, MGROS, EKSUN'da KAP ile dogrulandi); son 12 ay hesabinda ek katsayi gerekmez."""
import argparse
import datetime
import sys
import threading
import time
from concurrent.futures import ThreadPoolExecutor

import numpy as np
import pandas as pd
import requests

ISY = "https://www.isyatirim.com.tr/_layouts/15/Isyatirim.Website/Common/Data.aspx/"
KAP_API = "https://www.kap.org.tr/tr/api/disclosure/members/byCriteria"
H = {"User-Agent": "Mozilla/5.0 (X11; Linux x86_64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/124.0 Safari/537.36",
     "Accept-Language": "tr-TR,tr;q=0.9", "Origin": "https://www.kap.org.tr",
     "Referer": "https://www.kap.org.tr/tr/bildirim-sorgu"}
HARIC = {"ISATR", "ISBTR", "ISKUR"}                 # fiyat serisi guvenilmez (geri testte de haric)
MIN_GUN, MIN_HACIM_USD, MAKS_RAPOR_YASI = 250, 50_000, 270
ALANLAR = ("HGDG_TARIH", "HGDG_KAPANIS", "HGDG_HACIM", "SERMAYE", "PD", "HG_KAPANIS", "END_DEGER", "DD_DEGER")


# ---------------------------------------------------------------- kaynaklar
_yerel = threading.local()


def _isy(yol, p, deneme=4):
    if not hasattr(_yerel, "s"):
        _yerel.s = requests.Session()             # baglanti yeniden kullanilir (kaynak yavas)
    for n in range(deneme):
        try:
            r = _yerel.s.get(ISY + yol, headers={"User-Agent": H["User-Agent"]}, params=p, timeout=90)
            if r.status_code == 200:
                return r.json().get("value") or []
        except Exception:
            pass
        time.sleep(3 * (n + 1))
    return None


def fiyat_cek(ticker, bas, son):
    """Gunluk satirlar (tarih indeksli): K (temettu/bolunme duzeltilmis), H (TL hacim), S, PD, HG (ham kapanis), END, USD."""
    v = _isy("HisseTekil", {"hisse": ticker, "startdate": bas.strftime("%d-%m-%Y"), "enddate": son.strftime("%d-%m-%Y")})
    if v is None:
        return None
    d = pd.DataFrame([[x.get(a) for a in ALANLAR] for x in v], columns=["T", "K", "H", "S", "PD", "HG", "END", "USD"])
    if d.empty:
        return d
    d["T"] = pd.to_datetime(d["T"], format="%d-%m-%Y")
    d = d.set_index("T").astype(float).sort_index()
    d = d[~d.index.duplicated()]
    return d[d.K > 0]


def bilanco_cek(ticker, donemler):
    """(grup, {(yil, ay): {kalem kodu: deger}}); grup None = bilanco yok; tamami None = kaynak hatasi."""
    o, grup = {}, None
    for i in range(0, len(donemler), 4):
        for g in ([grup] if grup else ["XI_29", "UFRS", "UFRS_K"]):
            p = {"companyCode": ticker, "exchange": "TRY", "financialGroup": g}
            for j, (y, a) in enumerate(donemler[i:i + 4], 1):
                p[f"year{j}"], p[f"period{j}"] = y, a
            v = _isy("MaliTablo", p)
            if v is None:
                return None
            if v:
                grup = g
                for j, q in enumerate(donemler[i:i + 4], 1):
                    z = {x["itemCode"]: float(x[f"value{j}"]) for x in v if x.get(f"value{j}") not in (None, "")}
                    if len(z) > 10:
                        o[q] = z
                break
    return grup, o


def kap_raporlari(bas, son):
    """Finansal rapor bildirimleri [{t, y, a, yay, no}] (bas..son)."""
    o, d = [], bas
    while d <= son:
        e = min(d + datetime.timedelta(days=3), son)
        for n in range(6):
            try:
                r = requests.post(KAP_API, headers=H, timeout=90, json={"fromDate": str(d), "toDate": str(e),
                                                                        "memberTypes": ["IGS"], "disclosureClass": "FR"})
                if r.status_code == 200:
                    break
            except Exception:
                r = None
            time.sleep(20 * (n + 1))
        else:
            raise RuntimeError("KAP rapor listesi alinamadi")
        for x in r.json():
            if x.get("subject") == "Finansal Rapor" and x.get("stockCodes") and x.get("period") in (1, 2, 3, 4):
                for t in x["stockCodes"].split(","):
                    o.append({"t": t.strip(), "y": int(x["year"]), "a": x["period"] * 3, "no": x["disclosureIndex"],
                              "yay": pd.to_datetime(x["publishDate"], format="%d.%m.%Y %H:%M:%S")})
        d = e + datetime.timedelta(days=1)
        time.sleep(1)
    return o


# ---------------------------------------------------------------- hesap (saf)
def _al(z, k):
    v = z.get(k)
    return np.nan if v is None else v


def oniki_aylik(grup, d, q):
    """q donemindeki degerleme kalemleri: son 12 ay net kar, faaliyet kari, isletme nakdi; ozkaynak, borc, nakit.
    Son 12 ay = bu yilin donemi + gecen yil sonu - gecen yilin ayni donemi (hepsi q'nun satin alma gucunde)."""
    y, a = q
    z, sanayi = d[q], grup == "XI_29"
    o = {"oz": _al(z, "2O"), "nakit": _al(z, "1AA"), "borc": (z.get("2AA") or 0) + (z.get("2BA") or 0) if sanayi else np.nan}
    for ad, k in (("T3Z", "3Z"), ("T3DF", "3DF"), ("T4C", "4C")):
        if not sanayi and ad != "T3Z":
            o[ad] = np.nan
        elif a == 12:
            o[ad] = _al(z, k)
        else:
            o[ad] = _al(z, k) + _al(d.get((y - 1, 12)) or {}, k) - _al(d.get((y - 1, a)) or {}, k)
    return o


def sirala(fiyat, temel, sinyal_gunu):
    """fiyat: {ticker: gunluk DataFrame}, temel: {ticker: oniki_aylik}. Donen: sirali DataFrame (puan azalan)."""
    ix = pd.DatetimeIndex(sorted(set().union(*[d.index for d in fiyat.values()])))
    ix = ix[ix <= sinyal_gunu]
    S = {}
    for t, d in fiyat.items():
        d = d.reindex(ix)
        if t in HARIC or t not in temel or d.K.notna().sum() < MIN_GUN or d.K.iloc[-5:].notna().sum() < 3:
            continue
        hac = (d.H / d.USD.ffill()).iloc[-60:]
        if hac.notna().sum() < 40 or hac.median() < MIN_HACIM_USD:
            continue
        r = d.K.pct_change(fill_method=None)
        r = r.where(~(r.abs() > .215), 0.0)          # gunluk sinirin ustu: bolunme/bedelli hatasi
        k = (1 + r.fillna(0)).cumprod().where(d.K.notna()).ffill()
        rv = r.iloc[-120:].dropna()
        pd_ = d.PD.where(d.PD > 0).ffill().iloc[-1]
        if len(rv) < 80 or not pd_ == pd_ or len(k) < 251:
            continue
        w = temel[t]
        ev = max(pd_ + (0 if w["borc"] != w["borc"] else w["borc"]) - (0 if w["nakit"] != w["nakit"] else w["nakit"]), pd_ * .1)
        S[t] = {"d1": w["T3Z"] / pd_, "d2": w["oz"] / pd_, "d3": w["T3DF"] / ev, "d4": w["T4C"] / pd_,
                "m": k.iloc[-22] / k.iloc[-251] - 1 if k.iloc[-251] == k.iloc[-251] else np.nan, "vol": rv.std(),
                "pd": pd_, "kapanis": d.HG.ffill().iloc[-1]}
    X = pd.DataFrame(S).T
    s = X[["d1", "d2", "d3", "d4"]].rank(pct=True)
    deg = s.mean(axis=1).where(s.notna().sum(axis=1) >= 2).rank(pct=True)
    X["deg"], X["mom"], X["oyn"] = deg, X.m.rank(pct=True), (-X.vol).rank(pct=True)
    X["puan"] = X[["deg", "mom", "oyn"]].mean(axis=1).where(X[["deg", "mom", "oyn"]].notna().all(axis=1))
    X = X[X.puan.notna()]
    X["evren"] = len(X)
    return X.sort_values("puan", ascending=False, kind="stable")


def likit_mi(d):
    """Son 60 islem gununun ortanca hacmi esigin ustunde mi (sirala ile ayni kosul)."""
    hac = (d.H / d.USD.ffill()).iloc[-60:]
    return hac.notna().sum() >= 40 and hac.median() >= MIN_HACIM_USD


def ceyrekler(gun, n=8):
    """gun'den onceki son n ceyrek sonu [(yil, ay)], yeniden eskiye."""
    o, y, a = [], gun.year, ((gun.month - 1) // 3) * 3
    if gun.month in (3, 6, 9, 12) and (gun + datetime.timedelta(days=1)).month != gun.month:
        a = gun.month
    while len(o) < n:
        if a == 0:
            y, a = y - 1, 12
        o.append((y, a))
        a -= 3
    return o


def uret(sinyal_gunu, tickerlar, isci=6, log=print):
    """Ham veriyi ceker ve listeyi uretir. Donen: (sirali DataFrame, bilgi sozlugu)."""
    sg = pd.Timestamp(sinyal_gunu)
    D = ceyrekler(sg.date())
    F, M, hata, kil, t0 = {}, {}, [], threading.Lock(), time.time()

    def _bir(t):
        f = fiyat_cek(t, sg - pd.Timedelta(days=420), sg)
        m = bilanco_cek(t, D) if f is not None and len(f) >= MIN_GUN and likit_mi(f) else ("YOK", {})
        with kil:
            if f is None or m is None:
                hata.append(t)
            else:
                F[t], M[t] = f, m
            n = len(F) + len(hata)
            if n % 50 == 0:
                log(f"[deneme-sinyal] {n}/{len(tickerlar)} {round(time.time() - t0)} sn, hata {len(hata)}")
    with ThreadPoolExecutor(isci) as ex:
        list(ex.map(_bir, tickerlar))
    if len(hata) > len(tickerlar) * .03:
        raise RuntimeError(f"kaynak hatasi cok: {len(hata)}/{len(tickerlar)}")
    son = max(d.index.max() for d in F.values() if len(d))
    if (sg - son).days > 6:
        raise RuntimeError(f"fiyatlar eski: {son.date()}")
    F = {t: d for t, d in F.items() if len(d)}
    bugun = pd.Timestamp.now().normalize()
    sonraki = {(x["t"], x["y"], x["a"]) for x in (kap_raporlari((sg + pd.Timedelta(days=1)).date(), bugun.date())
                                                  if bugun > sg else [])}
    donem = {}
    for t, (g, d) in M.items():
        q = next((q for q in D if q in d and (t,) + q not in sonraki), None)
        if q and (sg - (pd.Timestamp(q[0], q[1], 1) + pd.offsets.MonthEnd(0))).days <= MAKS_RAPOR_YASI:
            donem[t] = q
    temel = {t: oniki_aylik(M[t][0], M[t][1], q) for t, q in donem.items()}
    X = sirala(F, temel, sg)
    X["donem"] = [f"{donem[t][0]}/{donem[t][1]:02d}" for t in X.index]
    return X, {"son_fiyat_gunu": str(son.date()), "evren": len(X), "hata": len(hata)}


# ---------------------------------------------------------------- is
def sinyal_donemi(bugun):
    """bugun (date) -> (donem anahtari 'YYYY-MM', sinyal gunu = onceki ayin son takvim gunu) ya da None (sirasi degil)."""
    if bugun.month not in (1, 4, 7, 10) or bugun < datetime.date(2027, 1, 1) or bugun.day > 20:
        return None
    return f"{bugun.year}-{bugun.month:02d}", bugun.replace(day=1) - datetime.timedelta(days=1)


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--dene", help="YYYY-MM-DD: veritabanina yazmadan bu sinyal gunuyle hesapla")
    ap.add_argument("--sinir", type=int, default=0)
    a = ap.parse_args()
    u = pd.read_csv("optimized_universe.csv")
    L = sorted(u[(u.Kategori == "BIST") & (u.Son_Fiyat > 0)].Ticker.astype(str).unique())
    if a.dene:
        X, b = uret(datetime.date.fromisoformat(a.dene), L[:a.sinir] if a.sinir else L)
        print(b)
        print(X[["puan", "deg", "mom", "oyn", "donem"]].head(20).round(4).to_string())
        return 0
    import deneme_portfoy as dp
    s = sinyal_donemi((datetime.datetime.utcnow() + datetime.timedelta(hours=3)).date())
    if s is None:
        print("[deneme-sinyal] sirasi degil, cikiliyor")
        return 0
    dp.tablolari_hazirla()
    if dp.sinyal_oku(s[0]):
        print(f"[deneme-sinyal] {s[0]} listesi zaten var, cikiliyor")
        return 0
    X, b = uret(s[1], L)
    adlar = dict(zip(u.Ticker.astype(str), u.Ad.astype(str)))
    if len(X) < 200:
        raise RuntimeError(f"siralanan hisse az: {len(X)}")
    dp.sinyal_yaz(s[0], s[1], [{"ticker": t, "ad": adlar.get(t, t), "puan": round(float(r.puan), 4), "deg": round(float(r.deg), 3),
                                "mom": round(float(r.mom), 3), "oyn": round(float(r.oyn), 3), "donem": r.donem}
                               for t, r in X.head(40).iterrows()], b)
    print(f"[deneme-sinyal] {s[0]} yazildi: {b}; ilk 10: {list(X.index[:10])}")
    return 0


if __name__ == "__main__":
    sys.exit(main())
