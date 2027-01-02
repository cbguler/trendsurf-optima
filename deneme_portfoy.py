# -*- coding: utf-8 -*-
"""v2.0.7.477 - Deneme portfoyleri (gercek para YOK): uc kural 31.12.2026 kapanisindan itibaren ileriye donuk izlenir.

1) trend_risk : uygulamanin Trend-Risk stratejisi, Yuksek risk, 10 varlik (geri_test/sim.py kurallari)
2) ucuz_yukselen: "Ucuz + Yukseliste + Az Oynak" 10 BIST hissesi, 3 ayda bir yenilenir (deneme_sinyal.py)
3) uc_esit    : v2.0.7.483; ucte bir dunya hisse fonu (TMG), ucte bir altin fonu (TTA), ucte bir para piyasasi; yilda bir esitlenir

Karar her zaman ONCEKI gunun kapanisiyla verilir, islem SONRAKI islem gununun kapanisindan yazilir. Gecmise donuk kayit
yapilmaz; gun atlanirsa bekleyen karar bir sonraki islem gununde uygulanir. Maliyet taraf basina: BIST/kripto %0,2,
doviz %0,5, maden %1, fon 0. Bostaki nakit para piyasasi fonlarinin ortanca getirisiyle isler. Vergi hesaba katilmaz.
Calistiran: .github/workflows/update_data.yml (gece worker'indan sonra). Kullanici portfoylerine dokunmaz."""
import datetime
import json
import os
import sys

import pandas as pd

BASLANGIC_TL = 30000.0
ILK_KARAR = datetime.date(2026, 12, 31)
VARLIK = 10
YUKSEK = {"TEFAS": .15, "DOVIZ": .08, "MADEN": .12, "BIST": .45, "KRIPTO": .20}     # app.py RISK_W["Yüksek"]
MALIYET = {"BIST": .002, "KRIPTO": .002, "DOVIZ": .005, "MADEN": .01, "TEFAS": 0.0}
SAT_ORAN = .98
ADLAR = {"trend_risk": "Trend-Risk (Yüksek)", "ucuz_yukselen": "Ucuz + Yükselişte + Az Oynak",
         "uc_esit": "Üçü Eşit (Dünya + Altın + Para Piyasası)"}
# v2.0.7.483 (Bahri'nin onayi, 2 Ocak 2027). Para piyasasi payi ayri fon olarak ALINMAZ: nakitte durur ve para piyasasi fonlarinin ortanca getirisiyle isler.
UC_ESIT = {"TEFAS|TMG": "İŞ PORTFÖY YABANCI HİSSE SENEDİ FONU", "TEFAS|TTA": "İŞ PORTFÖY ALTIN FONU"}
AMERIKA_FON, AMERIKA_AD = "AFA", "Amerika hisse fonu (AFA)"      # v2.0.7.480: "hic ugrasmadan" alinabilen gercek fon
FIYAT_KIYAS = ("Gram altın", "Dolar", "BIST 100", AMERIKA_AD)
KIYASLAR = ("Para piyasası fonu", AMERIKA_AD, "Gram altın", "BIST 100", "Dolar")


# ================================================================ motor (saf, ag/DB yok)
def yeni_durum(ad):
    return {"ad": ad, "nakit": BASLANGIC_TL, "bekleyen": [], "poz": {}, "kalan": [], "emir": None, "son_donem": None,
            "son_gun": None}


def _k(kat, tic):
    return f"{kat}|{tic}"


def toplam(d):
    return d["nakit"] + sum(b for _, b in d["bekleyen"]) + sum(p["deger"] for p in d["poz"].values())


def degerle(d, gun, fiyat, ppf=1.0):
    """Nakdi isletir, valoru gelen parayi nakde alir, pozisyonlari gunun fiyatiyla degerler."""
    d["nakit"] *= ppf
    d["nakit"] += sum(b for t, b in d["bekleyen"] if t <= gun)
    d["bekleyen"] = [[t, b] for t, b in d["bekleyen"] if t > gun]
    for k, p in d["poz"].items():
        x = fiyat.get(k) or {}
        duz = x.get("duz")                       # {gun: (duzeltilmis kapanis, ham kapanis)}: temettu ve bolunme dahil
        if duz and p["baz_gun"] in duz:
            son = max(duz)
            if son > p["baz_gun"]:
                p["baz_deger"] *= duz[son][0] / duz[p["baz_gun"]][0]
                p["baz_f"], p["baz_gun"] = duz[son][1], son
        f = x.get("f")
        if not f:
            continue                             # fiyat yok: deger ayni kalir
        p["deger"] = p["baz_deger"] * f / p["baz_f"]
        p["f"] = f
        if not k.startswith("BIST|"):
            p["baz_deger"], p["baz_f"], p["baz_gun"] = p["deger"], f, gun


def _al(d, gun, k, ad, f, adet, islem, neden):
    kat = k.split("|")[0]
    m = MALIYET[kat]
    tut = adet * f
    d["nakit"] -= tut * (1 + m)
    p = d["poz"].get(k)
    if p:
        p["deger"] += tut
        p["baz_deger"], p["baz_f"], p["baz_gun"] = p["deger"], f, gun
        p["maliyet"] += tut * (1 + m)
    else:
        d["poz"][k] = {"ad": ad, "deger": tut, "f": f, "baz_deger": tut, "baz_f": f, "baz_gun": gun, "alis": gun,
                       "maliyet": tut * (1 + m)}
    islem.append({"gun": gun, "islem": "AL", "k": k, "adet": adet, "f": f, "tutar": tut, "masraf": tut * m, "kz": None,
                  "neden": neden})


def _sat(d, gun, k, f, islem, neden, oran=1.0, valor=0):
    kat = k.split("|")[0]
    m = MALIYET[kat]
    p = d["poz"][k]
    tut, mal = p["deger"] * oran, p["maliyet"] * oran
    net = tut * (1 - m)
    islem.append({"gun": gun, "islem": "SAT", "k": k, "adet": tut / f, "f": f, "tutar": tut, "masraf": tut * m,
                  "kz": net - mal, "neden": neden})
    if oran >= 1:
        del d["poz"][k]
    else:
        p["deger"] -= tut
        p["maliyet"] -= mal
        p["baz_deger"], p["baz_f"], p["baz_gun"] = p["deger"], f, gun
    if valor:
        g = pd.Timestamp(gun) + pd.offsets.BDay(valor)
        d["bekleyen"].append([str(g.date()), net])
    else:
        d["nakit"] += net


def trend_risk_isle(d, gun, fiyat, valor_gun):
    """Onceki islem gununun karari (d['emir']) bugunun kapanisindan uygulanir (geri_test/sim.py ile ayni sira)."""
    islem, e = [], d.get("emir")
    if not e or e["karar"] >= gun:
        return islem
    satilan = set()
    for k in e["sat"]:
        x = fiyat.get(k) or {}
        if k in d["poz"] and x.get("f") and not x.get("taban"):
            _sat(d, gun, k, x["f"], islem, "20 günlük ortalamanın %2 altında", valor=valor_gun(k))
            satilan.add(k)
    T, bos = toplam(d), VARLIK - len(d["poz"])
    aday = [h for h in e["hedef"] if h["k"] not in d["poz"] and h["k"] not in satilan and
            (fiyat.get(h["k"]) or {}).get("f") and not fiyat[h["k"]].get("tavan")]
    kota, el = {}, {}
    for h in e["hedef"]:
        c = h["k"].split("|")[0]
        kota[c] = kota.get(c, 0) + 1
    for k in d["poz"]:
        c = k.split("|")[0]
        el[c] = el.get(c, 0) + 1
    uygun = []
    for h in aday:                                # kategorinin yeri doluysa ayni kategoriden yeni varlik alinmaz
        c = h["k"].split("|")[0]
        if el.get(c, 0) < kota[c]:
            uygun.append(h)
            el[c] = el.get(c, 0) + 1
    alt = BASLANGIC_TL * .01
    while bos > 0 and uygun and d["nakit"] >= alt:
        grup, uygun = uygun[:bos], uygun[bos:]
        nk = d["nakit"]
        for h in grup:
            f = fiyat[h["k"]]["f"]
            m = MALIYET[h["k"].split("|")[0]]
            pay = min(nk / len(grup), d["nakit"], 1.25 / VARLIK * T)
            adet = int(pay / (f * (1 + m)))
            if adet > 0 and adet * f * (1 + m) >= alt:
                _al(d, gun, h["k"], h["ad"], f, adet, islem, "Trend-Risk listesinde")
                bos -= 1
    d["emir"] = None
    return islem


def ucuz_yukselen_isle(d, gun, fiyat, sinyal):
    """sinyal: {'donem','gun','liste':[{'ticker','ad'}...]}. Yeni donem listesi, sinyal gununden sonraki ilk islem
    gununde ilk 10 hisseye esit bolunur (tavanda olan atlanir, tabanda olan sonraki gun satilir)."""
    islem = []
    for k in list(d["kalan"]):
        x = fiyat.get(k) or {}
        if k not in d["poz"]:
            d["kalan"].remove(k)
        elif x.get("f") and not x.get("taban"):
            _sat(d, gun, k, x["f"], islem, "Listeden çıktı")
            d["kalan"].remove(k)
    if not sinyal or sinyal["donem"] == d["son_donem"] or gun <= sinyal["gun"]:
        return islem
    T, sec = toplam(d), []
    for h in sinyal["liste"]:
        k = _k("BIST", h["ticker"])
        x = fiyat.get(k) or {}
        if x.get("f") and (k in d["poz"] or not x.get("tavan")):
            sec.append((k, h.get("ad") or h["ticker"]))
        if len(sec) == VARLIK:
            break
    if len(sec) < VARLIK:
        return islem                              # fiyatlar eksik: yarin yeniden denenir
    d["kalan"], hedef, H = [], T / VARLIK, {k for k, _ in sec}
    for k in list(d["poz"]):
        f = (fiyat.get(k) or {}).get("f")
        taban = (fiyat.get(k) or {}).get("taban")
        if k not in H:
            if not f or taban:
                d["kalan"].append(k)
            else:
                _sat(d, gun, k, f, islem, "Listeden çıktı")
        elif f and not taban and d["poz"][k]["deger"] > hedef * 1.02:
            _sat(d, gun, k, f, islem, "Paylar eşitlendi", oran=1 - hedef / d["poz"][k]["deger"])
    m = MALIYET["BIST"]
    ist = [(k, ad, hedef - (d["poz"][k]["deger"] if k in d["poz"] else 0)) for k, ad in sec]
    ist = [x for x in ist if x[2] > hedef * .02 and not (x[0] in d["poz"] and fiyat[x[0]].get("tavan"))]
    pay = min(1.0, d["nakit"] / (sum(x[2] for x in ist) * (1 + m))) if ist else 0
    for k, ad, tut in ist:
        f = fiyat[k]["f"]
        adet = int(tut * pay / f)
        if adet > 0:
            _al(d, gun, k, ad, f, adet, islem, "Listede ilk 10")
    d["son_donem"] = sinyal["donem"]
    return islem


def uc_esit_isle(d, gun, fiyat, valor_gun):
    """Her yilin ilk islem gununde TMG, TTA ve nakit (para piyasasi) ucte bire getirilir; yil icinde islem yok. Fonlardan birinin fiyati yoksa
    ertesi islem gunu yeniden denenir. Satis parasi valor gununde nakde gecer; alim eldeki nakitle sinirlidir."""
    yil = gun[:4]
    if d["son_donem"] == yil or any(not (fiyat.get(k) or {}).get("f") for k in UC_ESIT):
        return []
    islem, hedef, neden = [], toplam(d) / 3, "İlk alım: üçte bir" if not d["poz"] else "Yıllık eşitleme"
    for k in UC_ESIT:
        if k in d["poz"] and d["poz"][k]["deger"] > hedef * 1.001:
            _sat(d, gun, k, fiyat[k]["f"], islem, neden, oran=1 - hedef / d["poz"][k]["deger"], valor=valor_gun(k))
    for k, ad in UC_ESIT.items():
        eksik = hedef - (d["poz"][k]["deger"] if k in d["poz"] else 0)
        adet = int(min(eksik, d["nakit"]) / fiyat[k]["f"])
        if eksik > hedef * .001 and adet > 0:
            _al(d, gun, k, ad, fiyat[k]["f"], adet, islem, neden)
    d["son_donem"] = yil
    return islem


def trend_risk_karari(d, gun, df):
    """Gunun kapanisiyla: satilacaklar + Trend-Risk'in 10 varlikli listesi (uygulamanin kendi fonksiyonu)."""
    from portfoy_optimizasyon import optimize_portfolio
    ma = {_k(c, t): v for c, t, v in zip(df["Kategori"], df["Ticker"].astype(str), pd.to_numeric(df["MA20_Oran"], errors="coerce"))}
    s = optimize_portfolio(df, toplam(d), YUKSEK, VARLIK, "trend_risk")["secilenler"]
    d["emir"] = {"karar": gun, "sat": [k for k in d["poz"] if ma.get(k) is not None and ma[k] < SAT_ORAN],
                 "hedef": [{"k": _k(r["cat"], r["ticker"]), "ad": r["ad"]} for r in s]}


# ================================================================ veritabani
from deneme_tablo import SQL, TABLOLAR  # noqa: E402  (tanimlar ayri dosyada: db.init_db pandas'siz islerde de calisir)


def tablolari_hazirla():
    """GitHub Actions icin (init_db'siz): tablolar + RLS + grant. Uygulamada init_db ayni listeyi kullanir."""
    from db import get_conn
    c = get_conn()
    for q in SQL:
        c.execute(q)
    c.commit()
    for t in TABLOLAR:
        try:
            c.execute(f"ALTER TABLE {t} ENABLE ROW LEVEL SECURITY")
            c.commit()
        except Exception as e:
            print(f"[deneme] RLS adimi atlandi ({t}): {e}", file=sys.stderr)
    c.close()


def _oku(sql, p=()):
    from db import get_conn
    c = get_conn()
    try:
        return c.execute(sql, p).fetchall()
    finally:
        c.close()


def durum_oku():
    return {r["ad"]: json.loads(r["durum"]) for r in _oku("SELECT ad, durum FROM deneme_durum")}


def sinyal_oku(donem=None):
    r = _oku("SELECT donem, sinyal_gunu, liste, bilgi FROM deneme_sinyal WHERE donem=?", (donem,)) if donem else \
        _oku("SELECT donem, sinyal_gunu, liste, bilgi FROM deneme_sinyal ORDER BY donem DESC LIMIT 1")
    if not r:
        return None
    r = r[0]
    return {"donem": r["donem"], "gun": str(r["sinyal_gunu"]), "liste": json.loads(r["liste"]),
            "bilgi": json.loads(r["bilgi"] or "{}")}


def sinyal_yaz(donem, gun, liste, bilgi):
    from db import get_conn
    c = get_conn()
    c.execute("INSERT INTO deneme_sinyal (donem, sinyal_gunu, liste, bilgi) VALUES (?,?,?,?) ON CONFLICT (donem) DO NOTHING",
              (donem, str(gun), json.dumps(liste, ensure_ascii=False), json.dumps(bilgi, ensure_ascii=False)))
    c.commit()
    c.close()


def gunler_oku():
    return [(r["tarih"], r["ad"], float(r["deger"])) for r in _oku("SELECT tarih, ad, deger FROM deneme_gun ORDER BY tarih")]


def islemler_oku(limit=300):
    return _oku("SELECT portfoy, tarih, islem, kategori, ticker, adet, fiyat, tutar, masraf, kar_zarar, neden "
                "FROM deneme_islem ORDER BY tarih DESC, id DESC LIMIT ?", (int(limit),))


def kaydet(durumlar, gun, degerler, islemler):
    """Tek islemde (transaction): durum + gunluk degerler + islemler. Yarim kayit kalmaz."""
    from db import get_conn
    c = get_conn()
    try:
        for ad, d in durumlar.items():
            c.execute("INSERT INTO deneme_durum (ad, durum) VALUES (?,?) ON CONFLICT (ad) DO UPDATE SET "
                      "durum = EXCLUDED.durum, guncelleme = CURRENT_TIMESTAMP", (ad, json.dumps(d, ensure_ascii=False)))
        for ad, v in degerler.items():
            c.execute("INSERT INTO deneme_gun (tarih, ad, deger) VALUES (?,?,?) ON CONFLICT (tarih, ad) DO UPDATE SET "
                      "deger = EXCLUDED.deger", (gun, ad, float(v)))
        for pf, L in islemler.items():
            for x in L:
                kat, tic = x["k"].split("|", 1)
                c.execute("INSERT INTO deneme_islem (portfoy, tarih, islem, kategori, ticker, adet, fiyat, tutar, masraf, "
                          "kar_zarar, neden) VALUES (?,?,?,?,?,?,?,?,?,?,?)",
                          (pf, x["gun"], x["islem"], kat, tic, float(x["adet"]), float(x["f"]), float(x["tutar"]),
                           float(x["masraf"]), None if x["kz"] is None else float(x["kz"]), x["neden"]))
        c.commit()
    finally:
        c.close()


# ================================================================ gunluk is
def valor_oku():
    try:
        v = pd.read_csv(os.path.join(os.path.dirname(os.path.abspath(__file__)), "fon_satis_valor.csv"))
        v = dict(zip(v["kod"].astype(str), v["satis_valor_gun"].astype(int)))
    except Exception:
        v = {}
    return lambda k: 2 if k.startswith("BIST|") else v.get(k.split("|", 1)[1], 2) if k.startswith("TEFAS|") else 0


def bist_kapanis(ticker, gun):
    """borsapy gunluk kapanis: (gunun kapanisi, onceki kapanis); gun yoksa None."""
    import borsapy as bp
    for _ in range(3):
        try:
            h = bp.Ticker(ticker).history(period="1mo")["Close"].dropna()
            h.index = [str(pd.Timestamp(t).date()) for t in h.index]
            if gun in h.index:
                i = list(h.index).index(gun)
                return float(h.iloc[i]), (float(h.iloc[i - 1]) if i else None)
            return None
        except Exception:
            continue
    return None


def borsa_acik_mi(gun, kaynaklar=None):
    """O gun BIST seansi oldu mu? v2.0.7.482: iki bagimsiz kaynak (borsapy, Is Yatirim). Biri gunu iceriyorsa acik; ikisi de
    cevap verip icermiyorsa kapali. Hafta sonu sorulmaz. Kaynak cevap vermiyorsa "kapali" SAYILMAZ, is hata verir
    (1 Ocak 2027: borsapy bir an cevap vermeyince 31 Aralik 'kapali' gorunmustu; alim gununde olsa alimlar atlanirdi)."""
    if datetime.date.fromisoformat(gun).weekday() >= 5:
        return False

    def _borsapy():
        import borsapy as bp
        h = bp.Ticker("THYAO").history(period="1mo")["Close"].dropna()
        return [str(pd.Timestamp(t).date()) for t in h.index]

    def _isyatirim():
        import deneme_sinyal as ds
        s = ds.fiyat_cek("THYAO", pd.Timestamp(gun) - pd.Timedelta(days=20), pd.Timestamp(gun))
        return [] if s is None else [str(t.date()) for t in s.index]

    cevap = 0
    for f in kaynaklar or (_borsapy, _isyatirim):
        for _ in range(3):
            try:
                gunler = f()
            except Exception:
                continue
            if gunler:
                cevap += 1
                if gun in gunler:
                    return True
                break
    if cevap < 2:
        raise RuntimeError(f"{gun}: borsanin acik olup olmadigi dogrulanamadi ({cevap}/2 kaynak cevap verdi)")
    return False


def fiyatlari_topla(anahtarlar, df, gun, elde=()):
    """{k: {f, tavan, taban, duz}}: BIST gunun kapanisi (borsapy) + ELDEKI hisseler icin duzeltilmis seri (Is Yatirim);
    digerleri CSV fiyati."""
    from concurrent.futures import ThreadPoolExecutor
    import deneme_sinyal as ds
    csv = {_k(c, t): float(f) for c, t, f in zip(df["Kategori"], df["Ticker"].astype(str), df["Son_Fiyat"]) if f == f and f > 0}
    seri = {}
    eld = [k for k in sorted(set(elde)) if k.startswith("BIST|")]
    with ThreadPoolExecutor(5) as ex:             # Is Yatirim istegi basina 5-20 sn surebiliyor
        for k, s in zip(eld, ex.map(lambda k: ds.fiyat_cek(k[5:], pd.Timestamp(gun) - pd.Timedelta(days=45),
                                                           pd.Timestamp(gun)), eld)):
            seri[k] = s
    o = {}
    for k in sorted(set(anahtarlar)):
        kat, tic = k.split("|", 1)
        if kat != "BIST":
            if k in csv:
                o[k] = {"f": csv[k]}
            continue
        x = {}
        b = bist_kapanis(tic, gun)
        if b:
            x["f"] = b[0]
            if b[1]:
                r = b[0] / b[1] - 1
                x["tavan"], x["taban"] = r >= .095, r <= -.095
        if "f" not in x and k not in seri:        # v2.0.7.482: borsapy vermediyse alinacak hissenin fiyati da Is Yatirim'dan (ham kapanis)
            seri[k] = ds.fiyat_cek(tic, pd.Timestamp(gun) - pd.Timedelta(days=20), pd.Timestamp(gun))
        s = seri.get(k)
        if s is not None and len(s):
            x["duz"] = {str(t.date()): (float(a), float(h)) for t, a, h in zip(s.index, s.K, s.HG) if h == h}
            if "f" not in x and gun in x["duz"]:
                x["f"] = x["duz"][gun][1]
        o[k] = x
    return o


def kiyas_ham(df, gun):
    """Kiyas araclarinin gunun fiyati + para piyasasi fonlarinin tek tek fiyati."""
    import deneme_sinyal as ds
    q = lambda c, t: next((float(x) for x in df[(df["Kategori"] == c) & (df["Ticker"].astype(str) == t)]["Son_Fiyat"]), None)
    s = ds.fiyat_cek("THYAO", pd.Timestamp(gun) - pd.Timedelta(days=20), pd.Timestamp(gun))
    bist = float(s.END.dropna().iloc[-1]) if s is not None and len(s) and str(s.index[-1].date()) == gun else None
    if bist is None:
        try:
            import borsapy as bp
            h = bp.Index("XU100").history(period="1mo")["Close"].dropna()
            bist = next((float(v) for t, v in h.items() if str(pd.Timestamp(t).date()) == gun), None)
        except Exception:
            bist = None
    p = df[(df["Kategori"] == "TEFAS") & df["Tur"].fillna("").astype(str).str.contains("Para Piyasas", case=False)]
    return {"Gram altın": q("MADEN", "ALTIN_TRY"), "Dolar": q("DOVIZ", "USDTRY"), "BIST 100": bist,
            AMERIKA_AD: q("TEFAS", AMERIKA_FON),
            "ppf": {str(t): float(f) for t, f in zip(p["Ticker"], p["Son_Fiyat"]) if f == f and f > 0}}


def ppf_carpani(eski, yeni):
    r = pd.Series({t: yeni[t] / eski[t] for t in yeni if t in (eski or {}) and eski[t] > 0}, dtype=float)
    r = r[(r > .98) & (r < 1.1)]
    return float(r.median()) if len(r) >= 5 else 1.0


def calisma_gunu(simdi):
    """TRT saat -> islenecek gun ('YYYY-MM-DD'); seans icinde (10:00-18:30) None (kapanis fiyati olmaz)."""
    if 10 <= simdi.hour < 18 or (simdi.hour == 18 and simdi.minute < 30):
        return None
    return str((simdi - datetime.timedelta(hours=18)).date())


def gunu_isle(gun, df, durum, sinyal, acik, fiyat_f=fiyatlari_topla, kiyas_f=kiyas_ham, valor_gun=None):
    """Bir gunu isler. Donen: (durumlar, degerler, islemler) ya da None (yapilacak is yok)."""
    valor_gun = valor_gun or valor_oku()
    ilk = not durum
    if ilk:
        durum = {a: yeni_durum(a) for a in ADLAR}
        durum["kiyas"] = {"baz": None, "ppf": {}, "ppf_deger": BASLANGIC_TL, "son_gun": None}
    durum.setdefault("uc_esit", yeni_durum("uc_esit"))      # v2.0.7.483: 31 Aralik'ta kaydedilen durumda yoktu; karari sabit, alim ilk islem gununde
    tr, uy, ue, ky = durum["trend_risk"], durum["ucuz_yukselen"], durum["uc_esit"], durum["kiyas"]
    if not acik:                                  # tatil: yalniz ilk kurulumda karar verilir
        if not ilk:
            return None
        trend_risk_karari(tr, gun, df)
        return durum, {}, {}
    if ky["son_gun"] and gun <= ky["son_gun"]:
        return None
    baslangic_gunu = gun <= str(ILK_KARAR)        # 31 Aralik: yalniz karar; alimlar yilin ilk islem gununde
    ky["son_gun"] = gun
    if baslangic_gunu or ilk:
        trend_risk_karari(tr, gun, df)
        return durum, {}, {}
    elde = list(tr["poz"]) + list(uy["poz"])
    ist = elde + [h["k"] for h in (tr["emir"] or {}).get("hedef", [])]
    if sinyal and sinyal["donem"] != uy["son_donem"]:
        ist += [_k("BIST", h["ticker"]) for h in sinyal["liste"][:25]]
    fiyat = fiyat_f(ist + list(UC_ESIT), df, gun, elde)
    ham = kiyas_f(df, gun)
    if not ky["baz"]:                             # ilk alim gunu: kiyaslar ayni kapanistan baslar
        eksik = [a for a in FIYAT_KIYAS if not ham.get(a)]
        if eksik:
            raise RuntimeError(f"kiyas baslangic fiyati yok: {eksik}")
        ky["baz"] = {a: ham[a] for a in FIYAT_KIYAS}
        ky["baz_gun"] = gun
        carp = 1.0
    else:
        carp = ppf_carpani(ky["ppf"], ham["ppf"])
    ky["ppf"] = {**ky["ppf"], **ham["ppf"]}
    ky["ppf_deger"] *= carp
    islem = {}
    for ad, d in (("trend_risk", tr), ("ucuz_yukselen", uy), ("uc_esit", ue)):
        degerle(d, gun, fiyat, carp)
        islem[ad] = (trend_risk_isle(d, gun, fiyat, valor_gun) if ad == "trend_risk" else uc_esit_isle(d, gun, fiyat, valor_gun)
                     if ad == "uc_esit" else ucuz_yukselen_isle(d, gun, fiyat, sinyal))
        d["son_gun"] = gun
    deger = {ADLAR["trend_risk"]: toplam(tr), ADLAR["ucuz_yukselen"]: toplam(uy), ADLAR["uc_esit"]: toplam(ue), "Para piyasası fonu": ky["ppf_deger"]}
    for a, b in ky["baz"].items():
        if ham.get(a):
            deger[a] = BASLANGIC_TL * ham[a] / b
    trend_risk_karari(tr, gun, df)
    return durum, deger, islem


def main():
    simdi = datetime.datetime.utcnow() + datetime.timedelta(hours=3)
    gun = calisma_gunu(simdi)
    if gun is None or gun < str(ILK_KARAR):
        print(f"[deneme] is yok ({'seans icinde' if gun is None else 'baslangic 31.12.2026'})")
        return 0
    tablolari_hazirla()
    df = pd.read_csv("optimized_universe.csv")
    from uyari_katmani import uyari_katmanini_uygula
    df = uyari_katmanini_uygula(df)
    durum = durum_oku()
    s = sinyal_oku()
    acik = borsa_acik_mi(gun)
    r = gunu_isle(gun, df, durum, s, acik)
    if r is None:
        print(f"[deneme] {gun}: islenecek yeni gun yok (BIST {'acik' if acik else 'kapali'})")
        return 0
    kaydet(r[0], gun, r[1], r[2])
    print(f"[deneme] {gun} islendi: " + ", ".join(f"{a} {v:,.0f}" for a, v in r[1].items())
          + f" | islem {sum(len(x) for x in r[2].values())}")
    if r[1] and r[0]["ucuz_yukselen"]["son_donem"] is None:
        print("::warning::Deneme portfoyu: 3 aylik hisse listesi henuz yok, ikinci portfoy nakitte bekliyor")
    if r[1] and r[0]["uc_esit"]["son_donem"] is None:
        print("::warning::Deneme portfoyu: TMG ya da TTA fiyati yok, ucuncu portfoy nakitte bekliyor")
    return 0


if __name__ == "__main__":
    sys.exit(main())
