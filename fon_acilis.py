# -*- coding: utf-8 -*-
"""fon_acilis.py - v2.0.7.450 (1 Aralik 2026, Bahri'nin karari): ISLEME KAPALI fonlarin yeniden acilisini TEFAS
islem verisinden otomatik tespit eder ve Admin onay kuyruguna (piyasa_tedbir_tespit) "kaldirma" onerisi yazar.

Neden: SPK'nin 6 Kasim 2026 aciklamasina gore 17 Eylul'de kapatilan fonlarin (A1 Capital, Atlas, Bulls, Hedef,
Pardus, Pusula, Tera) yeniden acilis tarihini PORTFOY SIRKETLERI belirler; acilis SPK bulteninde yayimlanmaz.
spk_bulten_izleme.py bu yuzden acilisi goremez (CVL/BAG: ING emir kabul ediyor, uygulama hala ISLEME KAPALI).

Kanit (kapali kuralin kapsadigi her TEFAS fonu icin): son ACILIS_PENCERE (5) islem gununde tedavuldeki pay ya da
yatirimci sayisi en az ACILIS_EN_AZ_GUN (2) gun degismis VE bunlardan en az biri ARTIS. Artis sarti tasfiyeyi ayirir:
tasfiyede yalniz odeme yapilir, pay ve yatirimci sayisi yalniz azalir; yeni para girisi acik bir fonu gosterir.
Kapali kaldigi surece TEFAS'ta pay ve yatirimci sayisi hic degismez (CVL/BAG: 22 Eylul'den beri sabit).

Oneri turleri (onay mekanizmasi spk_bulten_izleme ile AYNI, db.piyasa_tedbir_onayla):
  - TICKER kurali ya da tek fona denk gelen kural            -> KALDIRMA
  - sirket kurali, kapsadigi fonlarin HEPSI acik            -> KALDIRMA
  - sirket kurali, yalniz BAZI fonlari acik                -> KISMI_KALDIRMA (acilan/kalacak listeleri; onayda
                                                               sirket kurali pasife alinir, kapali kalanlara tekil kural)
Ayni (eslesme_turu, deger, tedbir_turu) icin bekleyen ya da son 30 gunde karara baglanmis tespit varsa tekrar yazilmaz.
Hicbir sey ONAYSIZ uygulanmaz.
"""
from datetime import date

import pandas as pd

from piyasa_tedbir import esleyen_maske, tedbir_sinyali, SINYAL_KAPALI

ACILIS_PENCERE = 5          # son N islem gunu
ACILIS_EN_AZ_GUN = 2        # bu pencerede pay/yatirimci sayisinin degistigi en az gun
TEKRAR_SKIP_GUN = 30        # spk_bulten_izleme.REDDEDILEN_SKIP_GUN ile ayni
HAREKET_GUN_KOLONU = "Pay_Hareket_5G"     # CSV: son 5 islem gununde pay/yatirimci sayisinin degistigi gun sayisi
HAREKET_ARTIS_KOLONU = "Pay_Artis_5G"     # CSV: bu gunlerden en az birinde pay ya da yatirimci sayisi artti mi
KAYNAK_TURU = "TEFAS_AKIS"


def hareket_ozeti(tarih, pay, yatirimci=None, pencere: int = ACILIS_PENCERE) -> dict:
    """Bir fonun gunluk pay (ve varsa yatirimci) sayisindan son `pencere` islem gununun hareketi.
    Doner: {"gun": degisen gun sayisi, "artis": bool} ya da veri yetersizse {} (karar verilmez)."""
    try:
        d = pd.DataFrame({"t": pd.to_datetime(pd.Series(list(tarih)), errors="coerce"),
                          "p": pd.to_numeric(pd.Series(list(pay)), errors="coerce")})
        d["y"] = (pd.to_numeric(pd.Series(list(yatirimci)), errors="coerce")
                  if yatirimci is not None else float("nan"))
    except Exception:
        return {}
    d = d.dropna(subset=["t", "p"]).sort_values("t").drop_duplicates("t", keep="last")
    if len(d) < pencere + 1:
        return {}
    son = d.tail(pencere + 1)
    dp = son["p"].diff().iloc[1:]
    dy = son["y"].diff().iloc[1:]
    degisti = (dp.fillna(0) != 0) | (dy.fillna(0) != 0)
    artis = bool(((dp.fillna(0) > 0) | (dy.fillna(0) > 0)).any())
    return {"gun": int(degisti.sum()), "artis": artis}


def acik_mi(gun, artis) -> bool:
    """Hareket ozetine gore fon islem goruyor (yeniden acilmis) mi? Bilinmeyen -> False."""
    try:
        g = int(gun)
    except (TypeError, ValueError):
        return False
    a = artis if isinstance(artis, bool) else str(artis).strip().lower() in ("true", "1")
    return g >= ACILIS_EN_AZ_GUN and a


def _tespit_engelli(durum_fn, tur, deger, tedbir, bugun) -> bool:
    for durum, zaman in (durum_fn(tur, deger, tedbir) or []):
        gun = (bugun - (zaman.date() if hasattr(zaman, "date") else zaman)).days if zaman else 0
        if durum == "bekliyor" or (durum in ("reddedildi", "onaylandi") and gun <= TEKRAR_SKIP_GUN):
            return True
    return False


def acilis_adaylari(df: pd.DataFrame, aktif: list, durum_fn, bugun: date = None) -> list:
    """Aktif ISLEME KAPALI kurallarinin kapsadigi TEFAS fonlarindan yeniden acilmis olanlar icin kuyruk onerileri.
    df: evren (Ticker, Ad, Kategori ve HAREKET_* kolonlari). aktif: db.get_aktif_piyasa_tedbirleri() satirlari."""
    bugun = bugun or date.today()
    if df is None or df.empty or not {HAREKET_GUN_KOLONU, HAREKET_ARTIS_KOLONU} <= set(df.columns):
        return []
    tefas = df[df["Kategori"] == "TEFAS"]
    sonuc = []
    for k in aktif or []:
        if tedbir_sinyali(k.get("tedbir_turu")) != SINYAL_KAPALI:
            continue
        tur, deger = k.get("eslesme_turu"), k.get("deger")
        m = esleyen_maske(tefas, tur, deger)
        fonlar = tefas[m] if len(m) else tefas.iloc[0:0]
        if fonlar.empty:
            continue
        acik = fonlar[[acik_mi(g, a) for g, a in zip(fonlar[HAREKET_GUN_KOLONU], fonlar[HAREKET_ARTIS_KOLONU])]]
        if acik.empty:
            continue
        hepsi = len(acik) == len(fonlar)
        tedbir = "KALDIRMA" if (hepsi or tur == "TICKER") else "KISMI_KALDIRMA"
        if _tespit_engelli(durum_fn, tur, deger, tedbir, bugun):
            continue
        aday = {"eslesme_turu": tur, "deger": deger, "kategori": k.get("kategori") or "TEFAS",
                "tedbir_turu": tedbir, "acilan_tk": [str(t) for t in acik["Ticker"]],
                "n_fon": int(len(fonlar))}
        if tedbir == "KISMI_KALDIRMA":
            kalan = fonlar[~fonlar.index.isin(acik.index)]
            aday["ek_veri"] = {"acilan": [str(a).upper() for a in acik["Ad"]],
                               "kalacak": [str(a).upper() for a in kalan["Ad"]],
                               "acilan_tk": [str(t) for t in acik["Ticker"]],
                               "kalacak_tk": [str(t) for t in kalan["Ticker"]]}
        sonuc.append(aday)
    return sonuc


def tespit_metinleri(aday: dict) -> tuple:
    """(gerekce, ozet) - onay penceresinde gosterilir."""
    tk = ", ".join(aday["acilan_tk"][:12]) + (f" (+{len(aday['acilan_tk']) - 12})" if len(aday["acilan_tk"]) > 12 else "")
    gerekce = (f"TEFAS işlem verisi: {tk} fonunda son {ACILIS_PENCERE} işlem gününün en az {ACILIS_EN_AZ_GUN}'sinde "
               "pay ya da yatırımcı sayısı değişti ve yeni para girişi (artış) görüldü; fon yeniden işlem görüyor. "
               "SPK'nın 6 Kasım 2026 açıklamasına göre kapatılan fonların açılış tarihini portföy şirketi belirler, "
               "açılış SPK bülteninde yayımlanmaz. Onaylamadan önce fonun TEFAS sayfasını kontrol edin.")
    if aday["tedbir_turu"] == "KISMI_KALDIRMA":
        ek = aday["ek_veri"]
        ozet = (f"Şirket kuralı kaldırılır: {len(ek['acilan'])} fon yeniden açılır ({', '.join(ek['acilan_tk'][:10])}); "
                f"{len(ek['kalacak'])} fon KAPALI KALIR, her biri için tekil kural yazılır.")
    else:
        ozet = f"Kural kaldırılırsa {aday['n_fon']} fonun etiketi kalkar ve skoru yeniden hesaplanır ({tk})."
    return gerekce[:900], ozet[:500]


def kuyruga_yaz(adaylar: list, db_mod, tarih: date = None, kuru: bool = False, log=print) -> int:
    """Onerileri piyasa_tedbir_tespit'e 'bekliyor' olarak yazar. Yazilan sayisini dondurur."""
    import json
    tarih = tarih or date.today()
    n = 0
    for a in adaylar:
        gerekce, ozet = tespit_metinleri(a)
        log(f"[fon-acilis] {a['eslesme_turu']}:{a['deger']} [{a['tedbir_turu']}] acilan: {', '.join(a['acilan_tk'])}")
        if kuru:
            continue
        ek_kw = {"ek_veri": json.dumps(a["ek_veri"], ensure_ascii=False)} if a.get("ek_veri") else {}
        url = f"https://www.tefas.gov.tr/FonAnaliz.aspx?FonKod={a['acilan_tk'][0]}"
        if db_mod.piyasa_tedbir_tespit_ekle(KAYNAK_TURU, tarih.strftime("%d.%m.%Y"), url, tarih, a["eslesme_turu"],
                                           a["deger"], a.get("kategori"), a["tedbir_turu"], gerekce, ozet, **ek_kw):
            n += 1
    return n
