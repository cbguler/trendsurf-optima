# -*- coding: utf-8 -*-
"""
spk_bulten_izleme.py - SPK Kurul Bultenlerini otomatik tarar; fonlarin/hisselerin
islem kapatma, tasfiye, piyasa dolandiriciligi suc duyurusu gibi KARARLARINI tespit edip
Admin onayina sunar (piyasa_tedbir_tespit tablosu). FON/diger tedbirler ONAYLANMADAN UYGULANMAZ.

v2.0.7.437 (12 Kasim 2026, Bahri'nin karari): HISSE suc duyurusu (kalici skor 0) ve kisilere gecici
islem yasagi (yasak suresince skor 0) ONAYSIZ otomatik uygulanir (spk_hisse_tedbir.py). Ilk calismada
2022'den beri tum bultenler bir kez taranir (gecmis_dolgu). Kapatma: SPK_HISSE_OTOMATIK=0.

v2.0.7.366 (4 Ekim 2026, Bahri'nin talebi - "resmi kaynaklari devreye sok, pop-up onay
penceresi ile onaylayayim"). Tasarim gercek bultenlerden (2026/39-68) cikarildi:

  * Fon krizi (2026/60, /61): "...kurucusu olduğu ve katılma payları TEFAS'ta işlem gören
    tüm yatırım fonlarının ... işleme kapatılmasına" + "aşağıda ünvanlarına yer verilen
    yatırım fonlarının ... tasfiye ettirilmesine" + tam fon unvanlari listesi.
  * Hisse (2026/59, /65, /66): "<Sirket AŞ> (TICKER) hakkında yapılan inceleme sonucunda ...
    suç duyurusu" - ticker parantez icinde.
  * Gonullu tasfiye izinleri ("tasfiye edilmelerine izin verilmesi") rutin ve cok.
  * KALDIRMA ifadeleri SARTLI olabiliyor (2026/67: "işleme açılabileceği") - bu KESIN
    karar DEGIL; duz regex "fonlar acildi" diye yanlis okurdu. Bu yuzden kaldirma sadece
    mevcut aktif kurala baglanir ve sartli dil korumasindan gecer.

Katmanlar (hepsi sirayla; bir aday kuyruga girmek icin TUMUNDEN gecmeli):
  1. Deterministik cikarici (regex + EVREN ESLEMESI) - gercek bultenlerde sinandi.
  2. (Opsiyonel) Yapay zeka ikinci gorus - SADECE anahtar kelime pencerelerini okur, ciktisi
     bultende AYNEN gecen bir alinti ve evrende dogrulanabilir bir varlik adi gerektirir.
  3. Evren dogrulamasi: aday evrende en az 1 varlik etkilemeli, zaten aktif kurallarla
     kapsanmis olmamali, ayni tespit bekliyor/yakin zamanda reddedilmis olmamali.
  4. Insan onayi (app.py'deki pop-up).

Kullanim:  python spk_bulten_izleme.py [--kuru] [--yil 2026] [--bugun YYYY-MM-DD]
"""
import argparse
import json
import os
import re
import sys
import time
from datetime import date, datetime, timedelta, timezone

import pandas as pd

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from piyasa_tedbir import (GENIS_ETKI_ESIGI, TEDBIR_ETIKET, esleyen_maske, etki_ozeti,  # noqa: E402
                           kapsanan_maske, sirket_anahtari, sirket_degeri, tr_harf_norm, tr_norm)
import spk_hisse_tedbir as _ht  # noqa: E402

LISTE_URL = "https://spk.gov.tr/spk-bultenleri/{yil}-yili-spk-bultenleri"
# v2.0.7.437: 2024 ve oncesi yillar SPK sitesinde "gecmis yillara ait bultenler" altinda (ana yil sayfasi bos doner)
LISTE_URL_GECMIS = "https://spk.gov.tr/spk-bultenleri/gecmis-yillara-ait-bultenler/{yil}-yili-spk-bultenleri"


def _liste_url(yil: int) -> str:
    bu_yil = datetime.now(timezone(timedelta(hours=3))).year
    return (LISTE_URL if int(yil) >= bu_yil - 1 else LISTE_URL_GECMIS).format(yil=yil)
HEADERS = {"User-Agent": "Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 "
                         "(KHTML, like Gecko) Chrome/124.0 Safari/537.36"}
AYLAR = {"OCAK": 1, "SUBAT": 2, "MART": 3, "NISAN": 4, "MAYIS": 5, "HAZIRAN": 6, "TEMMUZ": 7,
         "AGUSTOS": 8, "EYLUL": 9, "EKIM": 10, "KASIM": 11, "ARALIK": 12}

ILK_CALISMA_GUN = int(os.environ.get("SPK_ILK_CALISMA_GUN", "14") or 14)   # bundan eski bultenler analiz EDILMEDEN "islendi" sayilir
MAKS_BULTEN = int(os.environ.get("SPK_MAKS_BULTEN", "8") or 8)             # bir calismada en fazla
GUNLUK_AI_BUTCESI = 120                                                    # haber_izleme.py ile PAYLASILAN gunluk limit
AI_MAKS_KARAKTER = 9000
GERCEK_TESHIS_BULTEN = 3     # --groq-test: en yeni kac gercek bulten AI'a gonderilsin
SIRKET_ORANI_ESIGI = 0.8        # sirketin evrendeki fonlarinin >=%80'i listedeyse sirket-seviyesi kural
SIRKET_MIN_FON = 3
MAKS_FON_ADAYI = 25             # bir bultende en fazla bu kadar tekil-fon adayi
REDDEDILEN_SKIP_GUN = 30
# v2.0.7.437: hisse suc duyurusu + kisilere islem yasagi ONAYSIZ otomatik uygulanir. "0" -> eski davranis
# (aday olarak onay penceresine duser; yeni yasak tespiti de uygulanmaz).
HISSE_OTOMATIK = os.environ.get("SPK_HISSE_OTOMATIK", "1").strip() != "0"
GECMIS_ISARET = "__GECMIS_HISSE_DOLGU_v1__"        # spk_bulten_islenmis'te: gecmis taramasi BIR KEZ yapildi
GECMIS_ILK_YIL = 2022

# --- tetikleyiciler (tr_harf_norm uzerinde) -------------------------------------------------
KAPATMA_RX = re.compile(r"ISLEME KAPAT(?:ILMASINA|ILDI|ILMISTIR)")
TASFIYE_ZORUNLU_RX = re.compile(r"TASFIYE ETTIRILMESINE|TASFIYESINE KARAR VERILMISTIR")
TASFIYE_IZNI_RX = re.compile(r"TASFIYE EDILME(?:LERINE|SINE) IZIN VERILMESI")
HISSE_RX = re.compile(r"\(([A-Z0-9]{3,6})\) HAKKINDA YAPILAN INCELEME SONUCUNDA")
KALDIRMA_RX = re.compile(r"ISLEME ACILMASINA KARAR|ISLEME ACILMISTIR|ISLEM YASAGININ KALDIRILMASINA|"
                         r"TEDBIR(?:IN|LERIN) KALDIRILMASINA|KAPATILMASI KARARININ KALDIRILMASINA")
SARTLI_RX = re.compile(r"ACILABILE|ACILABILIR|OLABILIR|MUMKUN|BELIRLENECEK|BELIRLENMESI|TARAFINDAN BELIRLE")
AI_PENCERE_RX = re.compile(r"KALDIRIL|ISLEME ACIL|ISLEME KAPAT|TASFIYE ETTIRIL|ISLEM GORMESININ|"
                           r"GECICI OLARAK DURDUR|TEDBIRIN")
BOLUM_SONU_RX = re.compile(r"\d{1,2}\. KURUL KARAR ORGANI|(?<=[A-Z\.] )[B-Z]\. [A-Z]{4,}")


def log(msg):
    print(f"[spk-bulten] {msg}", flush=True)


# ════════════════════════════════════════════════════════════════════════════════════════
# 1) Bulten listesi + PDF metni
# ════════════════════════════════════════════════════════════════════════════════════════
_BULTEN_RX = re.compile(r"BULTEN NO\s*:\s*(\d{4}/\d+)\s*YAYIMLANMA\s*:\s*(\d{1,2})\s+([A-Z]+)\s+(\d{4})")


def bulten_listesi_cek(yil: int, get=None, deneme: int = 3, sayfa: int = 1) -> list:
    """[{'no': '2026/68', 'tarih': date, 'url': ...}, ...] YENIDEN ESKIYE.
    v2.0.7.437: `sayfa` (SPK listesi sayfa basina 30 bulten, `?s=N`); varsayilan 1. sayfa = canli izleyicinin
    eski davranisi. Tum yili okumak icin bulten_listesi_tum_yil()."""
    import requests
    from bs4 import BeautifulSoup
    get = get or requests.get
    r, son_hata = None, None
    url = _liste_url(yil) + (f"?s={int(sayfa)}" if sayfa and int(sayfa) > 1 else "")
    for n in range(1, deneme + 1):
        try:
            r = get(url, headers=HEADERS, timeout=30)
            r.raise_for_status()
            break
        except Exception as e:
            son_hata = e
            r = None
            if n < deneme:
                time.sleep(3 * n)
    if r is None:
        raise RuntimeError(f"SPK bulten listesi alinamadi ({yil}): {son_hata}")
    sonuc, gorulen = [], set()
    for a in BeautifulSoup(r.text, "html.parser").find_all("a", href=True):
        m = _BULTEN_RX.search(tr_norm(a.get_text(" ", strip=True)))
        if not m or m.group(1) in gorulen:
            continue
        ay = AYLAR.get(m.group(3))
        if not ay:
            continue
        href = a["href"]
        if href.startswith("/"):
            href = "https://spk.gov.tr" + href
        gorulen.add(m.group(1))
        sonuc.append({"no": m.group(1), "tarih": date(int(m.group(4)), ay, int(m.group(2))), "url": href})
    sonuc.sort(key=lambda b: b["tarih"], reverse=True)
    return sonuc


def bulten_listesi_tum_yil(yil: int, get=None, deneme: int = 3, maks_sayfa: int = 12) -> list:
    """Bir yilin TUM bultenleri (sayfalari gezer; yeni bulten gelmeyen sayfada durur). v2.0.7.437."""
    tum, gorulen = [], set()
    for sayfa in range(1, maks_sayfa + 1):
        yeni = [b for b in bulten_listesi_cek(yil, get=get, deneme=deneme, sayfa=sayfa) if b["no"] not in gorulen]
        if not yeni:
            break
        for b in yeni:
            gorulen.add(b["no"])
        tum += yeni
    tum.sort(key=lambda b: b["tarih"], reverse=True)
    return tum


def pdf_metni_cek(url: str, get=None) -> str:
    import io
    import pdfplumber
    import requests
    get = get or requests.get
    r = get(url, headers=HEADERS, timeout=60)
    r.raise_for_status()
    with pdfplumber.open(io.BytesIO(r.content)) as p:
        return "\n".join((pg.extract_text() or "") for pg in p.pages)


# ════════════════════════════════════════════════════════════════════════════════════════
# 2) Evren (dogrulama icin)
# ════════════════════════════════════════════════════════════════════════════════════════
def evren_hazirla(df: pd.DataFrame) -> dict:
    tefas = df[df["Kategori"] == "TEFAS"]
    sirket_fon = {}
    for ad in tefas["Ad"]:
        k = sirket_anahtari(ad)
        if k:
            sirket_fon.setdefault(k, []).append(str(ad))
    fon_adlari = {}
    for ad in tefas["Ad"]:
        nad = tr_norm(ad)
        if len(nad) >= 15:
            fon_adlari[nad] = str(ad)
    bist = set(df[df["Kategori"] == "BIST"]["Ticker"].astype(str).str.upper())
    return {"df": df, "sirket_fon": sirket_fon, "fon_adlari": fon_adlari, "bist": bist}


def _hizala(metin: str):
    """(duz, norm): bosluklar teke inmis metin ve AYNI UZUNLUKTA normallestirilmis hali."""
    duz = re.sub(r"\s+", " ", metin or "")
    n = tr_harf_norm(duz)
    if len(n) != len(duz):                 # savunma: hizalama bozulursa normallestirilmis metinle devam
        n = tr_norm(duz)
        duz = n
    return duz, n


def _kelime_var(metin_norm: str, anahtar: str) -> bool:
    return re.search(r"(?<![A-Z0-9])" + re.escape(anahtar) + r"(?![A-Z0-9])", metin_norm) is not None


def _alinti(duz: str, bas: int, son: int, azami: int = 260) -> str:
    """Bultenden kisa alinti; KELIME ORTASINDAN baslamaz/bitmez."""
    bas0 = max(0, bas)
    s = duz[bas0:son]
    if bas0 > 0 and duz[bas0 - 1] != " " and " " in s:
        s = s[s.index(" ") + 1:]
    if son < len(duz) and duz[son:son + 1] != " " and " " in s:
        s = s.rsplit(" ", 1)[0]
    s = s.strip()
    if len(s) > azami:
        s = s[-azami:]
        s = "..." + (s[s.index(" ") + 1:] if " " in s else s)
    return s


# ════════════════════════════════════════════════════════════════════════════════════════
# 3) Deterministik cikarici
# ════════════════════════════════════════════════════════════════════════════════════════
def _fon_adaylari(eslesen_adlar, tedbir, alinti, evren, kaynak="deterministik"):
    """Eslesen fon unvanlarini aday kurala cevirir: sirketin fonlarinin cogu listedeyse
    SIRKET-seviyesi, degilse tek tek (en fazla MAKS_FON_ADAYI)."""
    adaylar, tekil = [], []
    gruplar = {}
    for ad in eslesen_adlar:
        k = sirket_anahtari(ad)
        gruplar.setdefault(k, []).append(ad)
    for k, adlar in gruplar.items():
        evrendeki = evren["sirket_fon"].get(k, []) if k else []
        if k and len(adlar) >= SIRKET_MIN_FON and len(adlar) >= SIRKET_ORANI_ESIGI * len(evrendeki):
            adaylar.append({"eslesme_turu": "SIRKET_ADI", "deger": sirket_degeri(adlar[0], k), "kategori": "TEFAS",
                            "tedbir_turu": tedbir, "alinti": alinti, "kaynak": kaynak,
                            "gerekce": f"{k.title()} fonlarinin {len(adlar)}/{len(evrendeki)}'si bultende listelenmis"})
        else:
            tekil.extend(adlar)
    for ad in tekil[:MAKS_FON_ADAYI]:
        adaylar.append({"eslesme_turu": "SIRKET_ADI", "deger": str(ad).upper(), "kategori": "TEFAS",
                        "tedbir_turu": tedbir, "alinti": alinti, "kaynak": kaynak,
                        "gerekce": "Fon unvani bultende aynen listelenmis"})
    return adaylar


def _bolum_penceresi(n: str, bas: int, azami: int) -> str:
    """Tetikleyiciden sonraki metin; bir sonraki karar/bolum basligina kadar."""
    parca = n[bas:bas + azami]
    m = BOLUM_SONU_RX.search(parca, 200)
    return parca[:m.start()] if m else parca


def kapatma_tasfiye_adaylari(duz: str, n: str, evren: dict) -> list:
    adaylar = []
    # (a) "<Sirket listesi> kurucusu olduğu ... tüm fonların ... işleme kapatılmasına"
    for m in KAPATMA_RX.finditer(n):
        bas = max(0, m.start() - 1200)
        onceki = n[bas:m.start()]
        idx = max((onceki.rfind(x) for x in ("KAPSAMINDA", "UYARINCA", "DUYURU:")), default=-1)
        segment = onceki[idx:] if idx >= 0 else onceki[-600:]
        if "KURUCUSU" not in segment:
            continue
        alinti = _alinti(duz, m.start() - 160, m.end())
        for k, adlar in evren["sirket_fon"].items():
            if _kelime_var(segment, k):
                adaylar.append({"eslesme_turu": "SIRKET_ADI", "deger": sirket_degeri(adlar[0], k), "kategori": "TEFAS",
                                "tedbir_turu": "ISLEME_KAPATMA", "alinti": alinti, "kaynak": "deterministik",
                                "gerekce": f"{k.title()} kurucusu olduğu fonlar TEFAS'ta alım-satıma kapatıldı"})
    # (b) zorunlu tasfiye: "aşağıda ünvanlarına yer verilen fonların ... tasfiye ettirilmesine" + liste
    for m in TASFIYE_ZORUNLU_RX.finditer(n):
        pencere = _bolum_penceresi(n, m.end(), 15000)
        bulunan = [orj for nad, orj in evren["fon_adlari"].items() if nad in pencere]
        adaylar += _fon_adaylari(bulunan, "TASFIYE", _alinti(duz, m.start() - 140, m.end()), evren)
    # (c) gonullu tasfiye izni (tablolar iki sutunlu olabilir; tam unvan eslesmesi bulunanlari yakalar)
    for m in TASFIYE_IZNI_RX.finditer(n):
        pencere = n[m.end():m.end() + 6000]
        bulunan = [orj for nad, orj in evren["fon_adlari"].items() if nad in pencere]
        adaylar += _fon_adaylari(bulunan, "TASFIYE_IZNI", _alinti(duz, m.start() - 100, m.end()), evren)
    return adaylar


def hisse_adaylari(duz: str, n: str, evren: dict) -> list:
    adaylar, gorulen = [], set()
    for m in HISSE_RX.finditer(n):
        ticker = duz[m.start(1):m.end(1)]
        if ticker != ticker.upper() or not re.fullmatch(r"[A-Z0-9]{3,6}", ticker):
            continue                                   # "(Fon)", "(Vanet)" gibi sahte yakalamalari ele
        if ticker not in evren["bist"] or ticker in gorulen:
            continue
        gorulen.add(ticker)
        yakin = n[m.end():m.end() + 900]
        tur = ("MANIPULASYON_SUPHESI" if ("PIYASA DOLANDIRICILIGI" in yakin or "PAY PIYASASINDA" in yakin or "107/1" in yakin)
               else "SUC_DUYURUSU")
        adaylar.append({"eslesme_turu": "TICKER", "deger": ticker, "kategori": "BIST", "tedbir_turu": tur,
                        "alinti": _alinti(duz, m.start() - 90, m.end() + 110), "kaynak": "deterministik",
                        "gerekce": f"{ticker} hakkında suç duyurusu kararı"})
    return adaylar


def kaldirma_adaylari(duz: str, n: str, evren: dict, aktif_kurallar: list) -> list:
    """Kesin kaldirma kararlari -> MEVCUT aktif kurala bagli (baska hicbir sey kaldirilamaz)."""
    adaylar = []
    for m in KALDIRMA_RX.finditer(n):
        pencere = n[max(0, m.start() - 700):m.end() + 300]
        if SARTLI_RX.search(n[max(0, m.start() - 200):m.end() + 200]):
            continue                                   # "açılabileceği" gibi sartli dil = KESIN karar degil
        for k in aktif_kurallar:
            anahtar = tr_norm(k["deger"])
            # v2.0.7.370: TICKER kurallarinda en az 3 karakter (TEFAS tickerlari 3 harfli, orn. ILU); eskiden
            # herkes icin >=4 idi -> 3 harfli ticker kurallari OTOMATIK HIC kaldirilamiyordu.
            if len(anahtar) >= (3 if k["eslesme_turu"] == "TICKER" else 4) and _kelime_var(pencere, anahtar):
                adaylar.append({"eslesme_turu": k["eslesme_turu"], "deger": k["deger"], "kategori": k.get("kategori"),
                                "tedbir_turu": "KALDIRMA", "alinti": _alinti(duz, m.start() - 160, m.end() + 80),
                                "kaynak": "deterministik", "gerekce": "Bülten tedbirin kaldırıldığını bildiriyor"})
    return adaylar


def _kural_fonlari(evren: dict, eslesme_turu: str, deger: str) -> set:
    """Bir kuralin evrendeki kapsadigi fonlarin (TEFAS) ORIJINAL unvanlari."""
    df = evren["df"]
    maske = esleyen_maske(df, eslesme_turu, deger)
    return {str(ad) for ad in df[maske]["Ad"]} if int(maske.sum()) else set()


def _tasfiye_fonlari(n: str, evren: dict) -> set:
    """Ayni bultende TASFIYE listelerinde (zorunlu/gonullu) gecen fon unvanlari. Bu fonlar ASLA
    "yeniden aciliyor" sayilmaz: bitisik listelerin karismasina karsi guvence (tasfiyedeki
    fonlarin yanlislikla acilmasi en tehlikeli hata olurdu)."""
    bulunan = set()
    for rx, azami in ((TASFIYE_ZORUNLU_RX, 15000), (TASFIYE_IZNI_RX, 6000)):
        for m in rx.finditer(n):
            pencere = _bolum_penceresi(n, m.end(), azami)
            bulunan |= {orj for nad, orj in evren["fon_adlari"].items() if nad in pencere}
    return bulunan


def acilan_fonlar(duz: str, n: str, evren: dict) -> dict:
    """Bultende KESIN olarak yeniden islem acilmasina/tedbirin kaldirilmasina karar verilen fon
    unvanlari: {orijinal_unvan: alinti}. Sartli dil ("acilabilir") sayilmaz."""
    tasfiye = _tasfiye_fonlari(n, evren)
    sonuc = {}
    for m in KALDIRMA_RX.finditer(n):
        if SARTLI_RX.search(n[max(0, m.start() - 200):m.end() + 200]):
            continue
        onceki = n[max(0, m.start() - 1200):m.start()]
        idx = max((onceki.rfind(x) for x in ("KAPSAMINDA", "UYARINCA", "DUYURU:")), default=-1)
        pencere = (onceki[idx:] if idx >= 0 else "") + " " + _bolum_penceresi(n, m.end(), 8000)
        alinti = _alinti(duz, m.start() - 160, m.end() + 14)       # karar cumlesinde biter; sonraki unvan listesine TASMAZ
        for nad, orj in evren["fon_adlari"].items():
            if nad in pencere and orj not in tasfiye:
                sonuc.setdefault(orj, alinti)
    return sonuc


def kismi_kaldirma_adaylari(acilan: dict, aktif_kurallar: list, evren: dict, kaynak: str = "deterministik") -> list:
    """Yeniden acilan FONLAR -> aktif sirket kurallari (v2.0.7.370, CVL/BAG arastirmasindan: SPK
    sirketin fonlarindan YALNIZCA BAZILARINI acabilir - A1 Capital'de 7 fon acilabilir, 4 fon
    tasfiyede). Kuralin kapsadigi fonlarin HEPSI aciliyorsa KALDIRMA; yalnizca BAZILARI
    aciliyorsa KISMI_KALDIRMA: sirket kurali pasife alinir, KAPALI KALANLAR icin tekil kural yazilir."""
    adaylar = []
    for k in aktif_kurallar:
        if k["eslesme_turu"] != "SIRKET_ADI" or not acilan:
            continue
        fonlar = _kural_fonlari(evren, "SIRKET_ADI", k["deger"])
        acilan_k = sorted(ad for ad in fonlar if ad in acilan)
        if not acilan_k:
            continue
        kalacak = sorted(fonlar - set(acilan_k))
        alinti = acilan[acilan_k[0]]
        if not kalacak:
            adaylar.append({"eslesme_turu": "SIRKET_ADI", "deger": k["deger"], "kategori": k.get("kategori"),
                            "tedbir_turu": "KALDIRMA", "alinti": alinti, "kaynak": kaynak,
                            "gerekce": "Bülten şirketin tüm fonlarının yeniden açıldığını bildiriyor"})
        else:
            adaylar.append({"eslesme_turu": "SIRKET_ADI", "deger": k["deger"], "kategori": k.get("kategori") or "TEFAS",
                            "tedbir_turu": "KISMI_KALDIRMA", "alinti": alinti, "kaynak": kaynak,
                            "gerekce": f"{len(acilan_k)} fon yeniden işleme açılıyor, {len(kalacak)} fon kapalı kalıyor",
                            "ek_veri": {"acilan": [a.upper() for a in acilan_k], "kalacak": [a.upper() for a in kalacak]}})
    return adaylar


# ════════════════════════════════════════════════════════════════════════════════════════
# 4) Yapay zeka ikinci gorus (opsiyonel)
# ════════════════════════════════════════════════════════════════════════════════════════
AI_PROMPT = """Aşağıda SPK (Sermaye Piyasası Kurulu) bülteninden alınmış alıntılar var.
GÖREV: Bu alıntılarda geçen KESİN KARARLARI çıkar:
 - EKLE: bir fon şirketinin/fonun/hissenin işleme KAPATILMASI, zorunlu TASFİYESİ veya hakkında
   piyasa dolandırıcılığı / suç duyurusu kararı verilmesi.
 - KALDIR: daha önce getirilmiş böyle bir tedbirin KALDIRILMASI / varlığın işleme AÇILMASI KARARI.
KESİN KURALLAR:
 - Olasılık/şart ifadelerini ("açılabilir", "belirlenecek", "mümkün") KESİN KARAR SAYMA; kesin_karar=false yaz.
 - Rutin başvuru/izin/izahname/halka arz metinlerini YOKSAY.
 - "alinti" alanı metinde AYNEN geçen, en fazla 200 karakterlik bir ifade olmalı.
 - Bir hisse için ticker'ı (BÜYÜK HARF, 3-6 karakter) ver; fon şirketi için şirketin adını ver.
SADECE şu JSON'u döndür:
{{"kararlar":[{{"islem":"EKLE|KALDIR","varlik_turu":"FON_SIRKETI|FON|HISSE","ad":"...","ticker":null,
"tedbir":"ISLEME_KAPATMA|TASFIYE|MANIPULASYON_SUPHESI|KALDIRMA","kesin_karar":true,
"alinti":"...","gerekce":"tek cümle"}}]}}
Karar yoksa {{"kararlar":[]}} döndür.

ALINTILAR:
{metin}
"""


def _ai_pencereleri(duz: str, n: str) -> str:
    parcalar = []
    for m in AI_PENCERE_RX.finditer(n):
        a, b = max(0, m.start() - 900), min(len(duz), m.end() + 900)
        if parcalar and a <= parcalar[-1][1]:
            parcalar[-1] = (parcalar[-1][0], b)
        else:
            parcalar.append((a, b))
    metin = "\n---\n".join(duz[a:b] for a, b in parcalar)
    return metin[:AI_MAKS_KARAKTER]


_GEMINI_429 = {"goruldu": False}      # bir calismada bir kez 429 gorulduyse Gemini'ye TEKRAR gidilmez


def _hata_govdesi(e) -> str:
    try:
        return f" | Govde: {e.response.text[:400]}"
    except Exception:
        return ""


def _groq_yuk(prompt: str) -> dict:
    """Groq istegi govdesi (ai_cagir_gercek ve --groq-test AYNI yukü kullanir)."""
    return {"model": "openai/gpt-oss-120b", "messages": [{"role": "user", "content": prompt}],
            "response_format": {"type": "json_object"}, "temperature": 0.2,
            "max_completion_tokens": 4000}


def groq_teshis() -> int:
    """v2.0.7.395: Groq 400 nedenini gormek icin. Gercek istekle AYNI yuk, ama kucuk ornek metinle:
    (A) kisa JSON istegi, (B) gercek AI_PROMPT + kisa ornek alinti. Her biri icin HTTP kodu ve govde loglanir.
    Veritabanina yazmaz, butce harcamaz. Dondurur: 0 (ikisi de 200) | 1."""
    import requests
    qk = os.environ.get("GROQ_API_KEY", "")
    if not qk:
        log("GROQ_API_KEY yok - teshis yapilamadi.")
        return 1
    ornek = "SPK Kurulu karari: ORNEK FON A.S. unvanli sirketin islem yapmasi yasaklanmistir. (test metni)"
    denemeler = [("A kisa JSON istegi", 'Su JSON\'u aynen dondur: {"kararlar":[]}'),
                 ("B gercek prompt + kisa metin", AI_PROMPT.format(metin=ornek))]
    sonuc = 0
    for ad, prompt in denemeler:
        try:
            r = requests.post("https://api.groq.com/openai/v1/chat/completions",
                              headers={"Authorization": f"Bearer {qk}", "Content-Type": "application/json"},
                              json=_groq_yuk(prompt), timeout=60)
            log(f"Groq teshis [{ad}]: HTTP {r.status_code} | prompt {len(prompt)} karakter | govde: {r.text[:700]}")
            if r.status_code != 200:
                sonuc = 1
        except Exception as e:
            log(f"Groq teshis [{ad}]: {type(e).__name__}: {str(e)[:200]}")
            sonuc = 1
    # (C) GERCEK bultenler: AI'a giden metin (AI penceresi) bu bultenlerden uretilir. Sorun yalniz uzun gercek
    # metinde cikiyorsa (A ve B 200 donerken) burada gorunur. Her bulten icin HTTP kodu, prompt uzunlugu,
    # finish_reason, token kullanimi ve icerigin gecerli JSON olup olmadigi loglanir.
    try:
        liste = sorted(bulten_listesi_cek(date.today().year), key=lambda b: b["tarih"], reverse=True)[:GERCEK_TESHIS_BULTEN]
    except Exception as e:
        log(f"Groq teshis [C gercek bulten]: bulten listesi alinamadi ({type(e).__name__}: {str(e)[:150]})")
        return 1
    for b in liste:
        try:
            metin = pdf_metni_cek(b["url"])
            if not metin or len(metin) < 150:
                log(f"Groq teshis [C {b['no']}]: bulten metni alinamadi/cok kisa.")
                continue
            duz, n = _hizala(metin)
            pencere = _ai_pencereleri(duz, n)
            if not pencere:
                log(f"Groq teshis [C {b['no']}]: AI penceresi bos (AI cagrilmazdi), atlandi.")
                continue
            prompt = AI_PROMPT.format(metin=pencere)
            r = requests.post("https://api.groq.com/openai/v1/chat/completions",
                              headers={"Authorization": f"Bearer {qk}", "Content-Type": "application/json"},
                              json=_groq_yuk(prompt), timeout=90)
            ek = ""
            if r.status_code == 200:
                try:
                    j = r.json()
                    icerik = (j["choices"][0]["message"].get("content") or "").strip()
                    try:
                        json.loads(icerik)
                        gecerli = "evet"
                    except Exception:
                        gecerli = "HAYIR"
                    ek = (f" | finish_reason={j['choices'][0].get('finish_reason')} | usage={j.get('usage')}"
                          f" | icerik gecerli JSON: {gecerli} | icerik: {icerik[:200]}")
                except Exception as e:
                    ek = f" | yanit ayristirilamadi: {type(e).__name__}"
            else:
                sonuc = 1
                ek = f" | govde: {r.text[:700]}"
            log(f"Groq teshis [C {b['no']}]: HTTP {r.status_code} | pencere {len(pencere)} karakter | "
                f"prompt {len(prompt)} karakter{ek}")
        except Exception as e:
            log(f"Groq teshis [C {b['no']}]: {type(e).__name__}: {str(e)[:200]}")
            sonuc = 1
    return sonuc


def ai_cagir_gercek(prompt: str, db_mod=None):
    """Gemini, olmazsa Groq (haber_izleme.py ile AYNI uc noktalar/modeller/anahtar adlari ve
    PAYLASILAN gunluk butce). Dondurur: JSON dict | None (anahtar yok/butce bitti/hata).

    v2.0.7.367 (canli kuru calisma logundan): Gemini anahtari haber_izleme ile PAYLASILIYOR ve
    kotasi hep dolu (her cagri 429). Eskiden 429'da 65 sn bekleyip tekrar deniyordum -> 4 bulten
    x 66 sn = ~4,5 dk bosa. Artik 429'da BEKLEME YOK, bu calismanin geri kalaninda Gemini atlanir,
    dogrudan Groq'a gidilir. Groq'un 400 hatasinin govdesi artik loglaniyor (teshis icin)."""
    import requests
    if db_mod is not None and db_mod.ai_cagri_sayisi_bugun() >= GUNLUK_AI_BUTCESI:
        log("Gunluk AI butcesi doldu - AI ikinci gorus atlandi.")
        return None
    gk, qk = os.environ.get("GEMINI_API_KEY", ""), os.environ.get("GROQ_API_KEY", "")
    if not gk and not qk:
        log("GEMINI_API_KEY/GROQ_API_KEY yok - AI ikinci gorus atlandi (deterministik cikarici calisti).")
        return None
    if gk and not _GEMINI_429["goruldu"]:
        try:
            url = "https://generativelanguage.googleapis.com/v1beta/models/gemini-2.5-flash:generateContent"
            resp = requests.post(url, headers={"Content-Type": "application/json", "x-goog-api-key": gk},
                                 json={"contents": [{"parts": [{"text": prompt}]}]}, timeout=45)
            resp.raise_for_status()
            metin = resp.json()["candidates"][0]["content"]["parts"][0]["text"].strip()
            metin = metin.replace("```json", "").replace("```", "").strip()
            if db_mod is not None:
                db_mod.ai_cagri_kaydet(1)
            return json.loads(metin)
        except Exception as e:
            kod = getattr(getattr(e, "response", None), "status_code", None)
            if kod == 429:
                _GEMINI_429["goruldu"] = True
                log("Gemini 429 (kota dolu) - bu calismanin geri kalaninda Gemini atlanacak, Groq'a geciliyor.")
            else:
                log(f"Gemini AI hatasi: {type(e).__name__}: {str(e)[:100]}{_hata_govdesi(e)}")
    if qk:
        try:
            resp = requests.post("https://api.groq.com/openai/v1/chat/completions",
                                 headers={"Authorization": f"Bearer {qk}", "Content-Type": "application/json"},
                                 json=_groq_yuk(prompt), timeout=60)
            resp.raise_for_status()
            if db_mod is not None:
                db_mod.ai_cagri_kaydet(1)
            return json.loads(resp.json()["choices"][0]["message"]["content"].strip())
        except Exception as e:
            log(f"Groq AI hatasi: {type(e).__name__}: {str(e)[:100]}{_hata_govdesi(e)}")
    return None


def ai_adaylari(duz: str, n: str, evren: dict, aktif_kurallar: list, ai_fn, acilan_cikti=None) -> list:
    """AI ciktisini KATI dogrular: kesin_karar + metinde aynen gecen alinti + evrende
    dogrulanabilir varlik. Dogrulanamayan HICBIR sey aday olmaz."""
    pencere = _ai_pencereleri(duz, n)
    if not pencere or ai_fn is None:
        return []
    veri = ai_fn(AI_PROMPT.format(metin=pencere))
    if not isinstance(veri, dict):
        return []
    pencere_n = tr_norm(pencere)
    adaylar = []
    for k in (veri.get("kararlar") or []):
        try:
            if not k.get("kesin_karar"):
                continue
            alinti = str(k.get("alinti") or "").strip()
            if len(alinti) < 12 or tr_norm(alinti) not in pencere_n:
                continue                                    # uydurma/yaklasik alinti -> RED
            islem, vtur = str(k.get("islem")).upper(), str(k.get("varlik_turu")).upper()
            ad, ticker = str(k.get("ad") or ""), str(k.get("ticker") or "").upper().strip()
            gerekce = str(k.get("gerekce") or "")[:240]
            if islem == "KALDIR":
                if SARTLI_RX.search(tr_norm(alinti)):
                    continue
                if vtur == "FON" and acilan_cikti is not None and not any(
                        r["eslesme_turu"] == "TICKER" and ticker and ticker == r["deger"] for r in aktif_kurallar):
                    # TEK bir fon aciliyor: sirket kuralini komple kaldirmak tasfiyedeki fonlari da acardi.
                    # Fon, KISMI_KALDIRMA mantigina devredilir (bkz. kismi_kaldirma_adaylari).
                    orj = evren["fon_adlari"].get(tr_norm(ad))
                    if orj and orj not in _tasfiye_fonlari(n, evren):
                        acilan_cikti[orj] = alinti
                    continue
                aday = None
                for r in aktif_kurallar:
                    anahtar = tr_norm(r["deger"])
                    if (len(anahtar) >= (3 if r["eslesme_turu"] == "TICKER" else 4)
                            and (_kelime_var(tr_norm(ad), anahtar) or _kelime_var(anahtar, tr_norm(ad))
                                               or (ticker and ticker == anahtar))):
                        aday = {"eslesme_turu": r["eslesme_turu"], "deger": r["deger"], "kategori": r.get("kategori"),
                                "tedbir_turu": "KALDIRMA", "alinti": alinti, "kaynak": "ai", "gerekce": gerekce}
                        break
                if aday:
                    adaylar.append(aday)
            elif islem == "EKLE":
                tedbir = str(k.get("tedbir") or "").upper()
                if tedbir not in ("ISLEME_KAPATMA", "TASFIYE", "MANIPULASYON_SUPHESI"):
                    tedbir = "SUC_DUYURUSU"
                if vtur == "HISSE":
                    if ticker in evren["bist"] and re.search(r"(?<![A-Z0-9])" + re.escape(ticker) + r"(?![A-Z0-9])", pencere_n):
                        adaylar.append({"eslesme_turu": "TICKER", "deger": ticker, "kategori": "BIST", "tedbir_turu": tedbir,
                                        "alinti": alinti, "kaynak": "ai", "gerekce": gerekce})
                elif vtur == "FON_SIRKETI":
                    nad = tr_norm(ad)
                    for anahtar, adlar in evren["sirket_fon"].items():
                        if _kelime_var(nad, anahtar) and _kelime_var(pencere_n, anahtar):
                            adaylar.append({"eslesme_turu": "SIRKET_ADI", "deger": sirket_degeri(adlar[0], anahtar),
                                            "kategori": "TEFAS", "tedbir_turu": tedbir, "alinti": alinti,
                                            "kaynak": "ai", "gerekce": gerekce})
                elif vtur == "FON":
                    orj = evren["fon_adlari"].get(tr_norm(ad))
                    if orj:
                        adaylar.append({"eslesme_turu": "SIRKET_ADI", "deger": str(orj).upper(), "kategori": "TEFAS",
                                        "tedbir_turu": tedbir, "alinti": alinti, "kaynak": "ai", "gerekce": gerekce})
        except Exception as e:                              # tek bir bozuk kayit digerlerini engellemesin
            log(f"AI karar kaydi atlandi ({type(e).__name__}: {e})")
    return adaylar


# ════════════════════════════════════════════════════════════════════════════════════════
# 5) Dogrulama + kayit
# ════════════════════════════════════════════════════════════════════════════════════════
def adaylari_suz(adaylar: list, evren: dict, aktif: list, durum_fn, bugun: date) -> list:
    """Evren dogrulamasi, kapsanma, tekrar ve bekleyen/reddedilen kontrolu. Dondurur: kuyruga girecekler."""
    df = evren["df"]
    kapsanan = kapsanan_maske(df, aktif)
    birlestirilmis = {}
    for a in adaylar:                                       # ayni (tur, deger, tedbir): iki kaynak = teyit
        anahtar = (a["eslesme_turu"], a["deger"], a["tedbir_turu"])
        if anahtar in birlestirilmis:
            if birlestirilmis[anahtar]["kaynak"] != a["kaynak"]:
                birlestirilmis[anahtar]["kaynak"] = "deterministik+ai"
            continue
        birlestirilmis[anahtar] = dict(a)
    sonuc = []
    # En genis etkili aday ONCE: sirket-seviyesi kural kabul edilince, ayni bultende onun
    # zaten kapsadigi tekil-fon adaylari (orn. 25 tekil TASFIYE) elenir - onay penceresi
    # gurultulu olmasin.
    sirali = sorted(birlestirilmis.items(),
                    key=lambda kv: -int(esleyen_maske(df, kv[0][0], kv[0][1]).sum()))
    for (tur, deger, tedbir), a in sirali:
        maske = esleyen_maske(df, tur, deger)
        n_etkilenen = int(maske.sum())
        if tedbir in ("KALDIRMA", "KISMI_KALDIRMA"):
            if not any(r["eslesme_turu"] == tur and r["deger"] == deger for r in aktif):
                continue                                    # kaldirilacak aktif kural yok
        else:
            if n_etkilenen == 0:
                continue                                    # evrende hicbir varliga denk gelmiyor
            if bool(maske[~kapsanan].sum() == 0):
                continue                                    # zaten aktif kurallarla kapsanmis
        mevcut = durum_fn(tur, deger, tedbir) or []
        engel = False
        for durum, zaman in mevcut:
            gun = (bugun - (zaman.date() if hasattr(zaman, "date") else zaman)).days if zaman else 0
            if durum == "bekliyor" or (durum in ("reddedildi", "onaylandi") and gun <= REDDEDILEN_SKIP_GUN):
                engel = True
        if engel:
            continue
        a["n_etkilenen"] = n_etkilenen
        a["etki"] = etki_ozeti(df, tur, deger)
        if tedbir == "KISMI_KALDIRMA":
            ek = a["ek_veri"]
            ad_tk = {str(r.Ad).upper(): str(r.Ticker) for r in df[df["Kategori"] == "TEFAS"].itertuples()}
            ek["acilan_tk"] = [ad_tk.get(x, "?") for x in ek["acilan"]]
            ek["kalacak_tk"] = [ad_tk.get(x, "?") for x in ek["kalacak"]]
            a["n_etkilenen"] = len(ek["acilan"])
        sonuc.append(a)
        if tedbir not in ("KALDIRMA", "KISMI_KALDIRMA"):
            kapsanan = kapsanan | maske                    # sonraki adaylar bunu da "zaten kapsanmis" sayar
    return sonuc


def _tespit_metinleri(a: dict) -> tuple:
    etiket = TEDBIR_ETIKET.get(a["tedbir_turu"], a["tedbir_turu"])
    kaynak = {"deterministik": "otomatik tarama", "ai": "yapay zekâ", "deterministik+ai": "otomatik tarama + yapay zekâ (teyitli)"}.get(a["kaynak"], a["kaynak"])
    gerekce = f"{etiket}. {a['gerekce']}. [{kaynak}] Bültenden: \"{a['alinti']}\""
    e = a["etki"]
    ornek = ", ".join(t for t, _ in e["ornekler"])
    if a["tedbir_turu"] == "KISMI_KALDIRMA":
        ek = a["ek_veri"]
        ozet = (f"Şirket kuralı kaldırılır: {len(ek['acilan'])} fon yeniden açılır, skoru yeniden hesaplanır "
                f"({', '.join(ek['acilan_tk'][:10])}); {len(ek['kalacak'])} fon KAPALI KALIR, her biri için tekil kural "
                f"yazılır ({', '.join(ek['kalacak_tk'][:10])}).")
    elif a["tedbir_turu"] == "KALDIRMA":
        ozet = f"Kural kaldırılırsa {a['n_etkilenen']} varlığın skoru yeniden hesaplanır (örn. {ornek})."
        if a["eslesme_turu"] == "SIRKET_ADI" and a["n_etkilenen"] > 1:
            # CVL/BAG arastirmasindan (4 Ekim 2026): SPK sirketin fonlarindan YALNIZCA BAZILARINI yeniden
            # acabilir (ornegin A1 Capital: 7 fon acilabilir, 4 fon tasfiyede). Sirket kurali hepsini kapsar.
            ozet += (" DİKKAT: Bu şirket kuralı TASFİYEDEKİ fonları da kapsar; onaylarsanız onlar da yeniden "
                     "skorlanır. Bülten yalnızca bazı fonların açıldığını söylüyorsa ONAYLAMAYIN, reddedip bildirin.")
    else:
        ozet = f"Etkilenen varlık: {a['n_etkilenen']} (örn. {ornek}). Onaylanırsa Optima Skor 0'a sabitlenir."
        if e["genis"]:
            ozet += f" DİKKAT: ETKİ ÇOK GENİŞ (>{GENIS_ETKI_ESIGI} varlık) - onaylamadan önce bülteni kontrol edin."
    return gerekce[:900], ozet[:500]


def bulten_adaylari(metin: str, evren: dict, aktif: list, ai_fn=None) -> list:
    duz, n = _hizala(metin)
    acilan = acilan_fonlar(duz, n, evren)
    duz_kaldirma = kaldirma_adaylari(duz, n, evren, aktif)
    # Bultende yeniden acilan fon LISTESI varsa, sirket adi cumlede gectigi icin uretilen DUZ sirket
    # KALDIRMA'si bastirilir (hepsini acardi); onun yerine KISMI/tam KALDIRMA uretilir.
    duz_kaldirma = [a for a in duz_kaldirma
                    if not (a["eslesme_turu"] == "SIRKET_ADI" and (_kural_fonlari(evren, "SIRKET_ADI", a["deger"]) & set(acilan)))]
    adaylar = (kapatma_tasfiye_adaylari(duz, n, evren) + hisse_adaylari(duz, n, evren) + duz_kaldirma)
    ai_acilan = {}
    try:
        adaylar += ai_adaylari(duz, n, evren, aktif, ai_fn, acilan_cikti=ai_acilan)
    except Exception as e:
        log(f"AI ikinci gorus atlandi ({type(e).__name__}: {e})")
    tum_acilan = {**ai_acilan, **acilan}
    if tum_acilan:
        kaynak = "deterministik+ai" if (acilan and ai_acilan) else ("deterministik" if acilan else "ai")
        adaylar += kismi_kaldirma_adaylari(tum_acilan, aktif, evren, kaynak)
    return adaylar


# ════════════════════════════════════════════════════════════════════════════════════════
# 5b) Hisse tedbirlerinin ONAYSIZ otomatik uygulanmasi (v2.0.7.437)
# ════════════════════════════════════════════════════════════════════════════════════════
def hisse_kayitlari_uygula(kayitlar: list, df_uni, db_mod, bugun: date, kaynak_turu: str, kuru: bool = False) -> dict:
    """Cikarilan hisse kayitlarini (suc duyurusu / kisilere islem yasagi) onay beklemeden uygular.
    Dondurur: {'yazilan': n, 'atlanan': n, 'hata': n}. Karar mantigi spk_hisse_tedbir.plan_olustur'da (saf, testli)."""
    ozet = {"yazilan": 0, "atlanan": 0, "hata": 0}
    if not kayitlar:
        return ozet
    _, baska = _ht.evren_bist(df_uni)
    mevcut = db_mod.piyasa_tedbir_ticker_kurallari()
    if mevcut is None:
        log("Hisse tedbirleri: mevcut kurallar okunamadi - bu turda UYGULANMADI (sonraki calismada tekrar denenecek).")
        ozet["hata"] += 1
        return ozet
    for e in _ht.plan_olustur(kayitlar, mevcut, bugun, baska):
        k = e["kayit"]
        etiket = (f"{e['ticker']} [{e['tur']}] {k['bulten']}"
                  + (f" bitis {e['bitis']}" if e["bitis"] else "") + (" (TAHMINI tarih)" if k.get("tahmini") else ""))
        if e["islem"] != "YAZ":
            ozet["atlanan"] += 1
            log(f"   - atlandi: {etiket} -> {e['neden']}")
            continue
        log(f"   + otomatik kural: {etiket} -> {e['neden']}" + (" [kuru calisma: yazilmadi]" if kuru else ""))
        if kuru:
            ozet["yazilan"] += 1
            continue
        etiket_t = TEDBIR_ETIKET.get(e["tedbir_turu"], e["tedbir_turu"])
        gerekce = (f"{etiket_t}. {k['ticker']} hissesi. [onaysız otomatik uygulama - bültenden] \"{k['alinti']}\"")[:900]
        ozet_m = ("Otomatik uygulandı: Optima Skor 0'a sabitlendi"
                  + (f" ({e['bitis'].strftime('%d.%m.%Y')} tarihine kadar)." if e["bitis"] else " (kalıcı)."))
        if db_mod.piyasa_tedbir_otomatik_yaz(e["ticker"], "BIST", e["tedbir_turu"], kaynak_turu, k["bulten"], k.get("url"),
                                             k["bulten_tarihi"], gerekce, ozet_m, e["kaynak_aciklama"], e["bitis"]):
            ozet["yazilan"] += 1
        else:
            ozet["hata"] += 1
    return ozet


def gecmis_dolgu(db_mod, df_uni, bugun: date, liste_fn=None, metin_fn=None, kuru: bool = False,
                 ilk_yil: int = GECMIS_ILK_YIL, is_parcacigi: int = 6) -> dict:
    """2022'den bugune TUM bultenleri tarar (sayfalayarak) ve hisse tedbirlerini otomatik uygular.
    Idempotent: kural zaten varsa yazilmaz. Tum bultenler okunamazsa uygulama YAPILIR (okunanlar icin), ama
    'tamamlandi' isareti konmaz; sonraki calismada eksikler tekrar denenir."""
    from concurrent.futures import ThreadPoolExecutor
    liste_fn = liste_fn or bulten_listesi_tum_yil
    metin_fn = metin_fn or pdf_metni_cek
    bist, _ = _ht.evren_bist(df_uni)
    liste = []
    for yil in range(ilk_yil, bugun.year + 1):
        try:
            liste += list(liste_fn(yil))
        except Exception as e:
            log(f"Gecmis dolgu: {yil} bulten listesi alinamadi ({type(e).__name__}: {str(e)[:120]})")
            return {"tamam": False, "bulten": 0, "kayit": 0, "yazilan": 0, "atlanan": 0, "hata": 1}
    log(f"Gecmis dolgu: {len(liste)} bulten taranacak ({ilk_yil}-{bugun.year}).")

    def al(b):
        for _ in range(3):
            try:
                t = metin_fn(b["url"])
                if t and len(t) >= 150:
                    return b, t
            except Exception:
                pass
        return b, None

    kayitlar, okunamayan = [], []
    with ThreadPoolExecutor(max(1, int(is_parcacigi))) as ex:
        for b, t in ex.map(al, liste):
            if t is None:
                okunamayan.append(b["no"])
                continue
            kayitlar += _ht.kayitlari_cikar(t, bist, b["no"], b["tarih"], b["url"])
    suc = len({k["ticker"] for k in kayitlar if k["tur"] == _ht.TUR_SUC})
    yasak = len({k["ticker"] for k in kayitlar if k["tur"] == _ht.TUR_YASAK})
    log(f"Gecmis dolgu: {len(liste) - len(okunamayan)} bulten okundu; evrende {suc} hisse suc duyurulu, "
        f"{yasak} hisse yasakli (gecmis dahil). Okunamayan: {okunamayan or 'yok'}.")
    s = hisse_kayitlari_uygula(kayitlar, df_uni, db_mod, bugun, _ht.KAYNAK_GECMIS, kuru)
    tamam = not okunamayan and s["hata"] == 0
    if tamam and not kuru:
        db_mod.spk_bulten_islendi_isaretle(GECMIS_ISARET)
    log(f"Gecmis dolgu BITTI: {s['yazilan']} kural {'yazilacak' if kuru else 'yazildi'}, {s['atlanan']} atlandi, "
        f"{s['hata']} hata" + ("" if tamam else " [TAMAMLANDI ISARETI KONMADI - tekrar denenecek]") + ".")
    return {"tamam": tamam, "bulten": len(liste), "kayit": len(kayitlar), **s}


# ════════════════════════════════════════════════════════════════════════════════════════
# 6) Ana akis
# ════════════════════════════════════════════════════════════════════════════════════════
def calistir(yil=None, kuru=False, bugun=None, ilk_gun=ILK_CALISMA_GUN, maks_bulten=MAKS_BULTEN,
             liste_fn=None, metin_fn=None, ai_fn="varsayilan", df_uni=None, db_mod=None, gecmis=False) -> dict:
    bugun = bugun or datetime.now(timezone(timedelta(hours=3))).date()
    yil = yil or bugun.year
    if db_mod is None:
        import db as db_mod
    if df_uni is None:
        df_uni = pd.read_csv(os.path.join(os.path.dirname(os.path.abspath(__file__)), "optimized_universe.csv"),
                             on_bad_lines="skip")
    liste_fn = liste_fn or bulten_listesi_cek
    metin_fn = metin_fn or pdf_metni_cek
    if ai_fn == "varsayilan":
        ai_fn = lambda prompt: ai_cagir_gercek(prompt, db_mod)      # noqa: E731

    liste = list(liste_fn(yil))
    if bugun.month == 1 and bugun.day <= 14:                         # yil basi: onceki yilin son bultenleri
        try:
            liste += list(liste_fn(yil - 1))
        except Exception as e:
            log(f"Onceki yil listesi alinamadi: {e}")
    liste.sort(key=lambda b: b["tarih"], reverse=True)
    log(f"{len(liste)} bulten listede (en yeni: {liste[0]['no'] if liste else '-'}).")

    evren = evren_hazirla(df_uni)
    # v2.0.7.437: gecmis (2022-) hisse tedbirleri BIR KEZ otomatik uygulanir; sonra canli akis bunu surdurur.
    if HISSE_OTOMATIK and (gecmis or GECMIS_ISARET not in (
            db_mod.spk_islenmis_bultenler() if hasattr(db_mod, "spk_islenmis_bultenler") else set())):
        try:
            gecmis_dolgu(db_mod, df_uni, bugun, metin_fn=metin_fn, kuru=kuru)
        except Exception as e:
            log(f"Gecmis dolgu HATA {type(e).__name__}: {str(e)[:160]} - canli tarama devam ediyor.")
    aktif = db_mod.get_aktif_piyasa_tedbirleri()
    # 5 Aralik 2026: aktif kurallar denetim icin loga yazilir (geri test haric listesi)
    for _k in aktif or []:
        print(f"[tedbir-aktif] {_k.get('eslesme_turu')}|{_k.get('deger')}|{_k.get('kategori')}|{_k.get('tedbir_turu')}|{str(_k.get('kaynak_aciklama') or '')[:80]}")
    # v2.0.7.367: tek sorguyla islenmis bultenler (eskiden bulten basina ayri baglanti: 30 baglanti ~35 sn)
    if hasattr(db_mod, "spk_islenmis_bultenler"):
        islenmis = db_mod.spk_islenmis_bultenler()
    else:
        islenmis = {b["no"] for b in liste if db_mod.spk_bulten_islendi_mi(b["no"])}
    islenecek, baz_liste = [], []
    for b in liste:
        if b["no"] in islenmis:
            continue
        if (bugun - b["tarih"]).days > ilk_gun:
            baz_liste.append(b["no"])                                # eski bulten: analiz edilmeden "islendi"
            continue
        islenecek.append(b)
    if baz_liste:
        if not kuru:
            if hasattr(db_mod, "spk_bulten_toplu_isaretle"):
                db_mod.spk_bulten_toplu_isaretle(baz_liste)
            else:
                for no in baz_liste:
                    db_mod.spk_bulten_islendi_isaretle(no)
        log(f"{len(baz_liste)} eski bulten (>{ilk_gun} gun) analiz edilmeden 'islendi' sayildi (baz cizgisi)"
            + (" [kuru calisma: yazilmadi]." if kuru else "."))
    islenecek = islenecek[:maks_bulten][::-1]                        # eskiden yeniye

    ozet = {"bulten": 0, "aday": 0, "yeni_tespit": [], "hata": 0}
    for b in islenecek:
        try:
            metin = metin_fn(b["url"])
            if not metin or len(metin) < 150:
                log(f"{b['no']}: metin cikarilamadi (taranmis PDF olabilir) - sonraki calismada tekrar denenecek.")
                ozet["hata"] += 1
                continue
            if HISSE_OTOMATIK:
                try:                                   # v2.0.7.437: hisse suc duyurusu / kisilere yasak -> ONAYSIZ kural
                    hk = _ht.kayitlari_cikar(metin, evren["bist"], b["no"], b["tarih"], b["url"])
                    if hk:
                        log(f"{b['no']}: {len(hk)} hisse tedbir kaydi (otomatik uygulanacak).")
                        hisse_kayitlari_uygula(hk, df_uni, db_mod, bugun, _ht.KAYNAK_CANLI, kuru)
                        aktif = db_mod.get_aktif_piyasa_tedbirleri()
                except Exception as e:
                    log(f"{b['no']}: otomatik hisse tedbiri atlandi ({type(e).__name__}: {str(e)[:120]})")
            adaylar = bulten_adaylari(metin, evren, aktif, ai_fn)
            yeni = adaylari_suz(adaylar, evren, aktif, getattr(db_mod, "piyasa_tedbir_tespit_durumlari"), bugun)
            log(f"{b['no']} ({b['tarih']}): {len(adaylar)} ham aday -> {len(yeni)} yeni tespit.")
            tum_yazildi = True
            for a in yeni:
                gerekce, ozet_m = _tespit_metinleri(a)
                log(f"   + {a['eslesme_turu']}:{a['deger']} [{a['tedbir_turu']}] ({a['kaynak']}) - {a['n_etkilenen']} varlik")
                if kuru:
                    continue
                ek_kw = {"ek_veri": json.dumps(a["ek_veri"], ensure_ascii=False)} if a.get("ek_veri") else {}
                if not db_mod.piyasa_tedbir_tespit_ekle("SPK_BULTEN", b["no"], b["url"], b["tarih"], a["eslesme_turu"],
                                                        a["deger"], a.get("kategori"), a["tedbir_turu"], gerekce, ozet_m,
                                                        **ek_kw):
                    tum_yazildi = False
            if not kuru and tum_yazildi:
                db_mod.spk_bulten_islendi_isaretle(b["no"])
            elif not kuru:
                log(f"{b['no']}: bazi tespitler yazilamadi - bulten 'islendi' sayilmadi, tekrar denenecek.")
                ozet["hata"] += 1
            ozet["bulten"] += 1
            ozet["aday"] += len(adaylar)
            ozet["yeni_tespit"] += [(b["no"], a["eslesme_turu"], a["deger"], a["tedbir_turu"]) for a in yeni]
        except Exception as e:
            ozet["hata"] += 1
            log(f"{b['no']}: HATA {type(e).__name__}: {str(e)[:160]}")
    log(f"BITTI: {ozet['bulten']} bulten islendi, {len(ozet['yeni_tespit'])} yeni tespit, {ozet['hata']} hata.")
    return ozet


if __name__ == "__main__":
    ap = argparse.ArgumentParser()
    ap.add_argument("--kuru", action="store_true", help="veritabanina YAZMAZ, sadece ne bulacagini gosterir")
    ap.add_argument("--yil", type=int)
    ap.add_argument("--bugun", help="YYYY-MM-DD (test)")
    ap.add_argument("--groq-test", action="store_true", help="yalniz Groq 400 teshisi (DB'ye yazmaz)")
    ap.add_argument("--gecmis", action="store_true", help="2022'den beri TUM bultenlerde hisse tedbirlerini yeniden tara/uygula")
    a = ap.parse_args()
    if a.groq_test:
        sys.exit(groq_teshis())
    try:
        s = calistir(yil=a.yil, kuru=a.kuru, bugun=date.fromisoformat(a.bugun) if a.bugun else None, gecmis=a.gecmis)
    except Exception as e:
        log(f"KRITIK HATA: {type(e).__name__}: {e}")
        sys.exit(1)
    sys.exit(1 if (s["hata"] and not s["bulten"] and not a.kuru) else 0)
