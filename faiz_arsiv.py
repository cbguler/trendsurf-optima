"""
TrendSurf Optima - Faiz Arsivi (faiz_arsiv.py)
v2.0.7.407 (11 Ekim 2026, Bahri'nin talebi): Portfoyum > Getiri Kiyaslamasi'ndaki Vadeli Mevduat / Devlet Tahvili /
Repo cizgilerinin DUZENLI guncellenmesi.

ESKI DURUM: uc oran da sayfa her acildiginda (6 saat onbellekli) yalniz BUGUNKU deger olarak cekiliyor ve butun
doneme sabit uygulaniyordu (oran x gun / 365) - oran degisince gecmis cizgi de geriye donuk degisiyordu. Ayrica
"Devlet Tahvili" aslinda gecelik TLREF idi (Repo ile ayni, bkz. PROJE_NOTLARI v2.0.7.169 acik madde).

YENI: bu betik her calistiginda her serinin gunluk degerini `faiz_arsiv` tablosuna yazar; uygulama gunluk oran
yolundan birikimi hesaplar (faiz_arsiv.birikim_serisi). Kaynaklar:
  mevduat   hesapkurdu.com/mevduat, 32 gun vadeli tekliflerin EN YUKSEK orani (Bahri'nin 10 Agustos 2026 karari)
  tahvil2y  doviz.com/tahvil, "TR 2 Yillik Tahvil Faizi" (Turkiye gosterge tahvili; TCMB EVDS'te tek bir gosterge
            tahvil serisi yok - bkz. v2.0.7.129 notu)
  repo      TCMB EVDS TP.AOFOBAP (BIST gecelik repo agirlikli ortalama faiz), GUNLUK GECMIS (EVDS_API_KEY gerekir)
mevduat ve tahvil2y icin kaynaklar yalniz GUNCEL deger verir (gecmis uc noktasi bulunamadi/erisilemedi), bu yuzden
gecmis arsivde ancak bu betigin ilk calistigi gunden itibaren birikir; bundan onceki gunler icin ilk kayitli oran
sabit varsayilir ve grafik altinda bu AYRICA yazilir (tahmin, olculmus gecmis degil).

Tetikleme: kap_risk_tarama.yml'deki adim (cron-job.org ~15 dk); kaynak basina 6 saatte bir gercek istek atilir,
digerlerinde yalniz arsiv tarihine bakilir (hafif).
"""
import re
import sys
import os
import datetime

EVDS_REPO_SERISI = "TP.AOFOBAP"
YENILEME_SAAT = 6
REPO_ILK_GUN = 400
REPO_NORMAL_GUN = 45
SERILER = ("mevduat", "tahvil2y", "repo")
ORAN_ARALIGI = (0.0, 200.0)   # yuzde; bunun disindaki deger kaynak hatasi sayilir

_HEADERS = {
    "User-Agent": ("Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) "
                   "Chrome/124.0.0.0 Safari/537.36"),
    "Accept": "text/html,application/xhtml+xml,*/*",
}


def _tr_float(s: str) -> float:
    return float(str(s).strip().replace(".", "").replace(",", "."))


def _makul(oran) -> bool:
    return oran is not None and ORAN_ARALIGI[0] < float(oran) < ORAN_ARALIGI[1]


# ---------------------------------------------------------------- kaynaklar
def mevduat_ayikla(html: str):
    """hesapkurdu.com/mevduat HTML'inden tum oranlarin EN YUKSEGI (yuzde) ya da None."""
    oranlar = re.findall(r'Table_td__xlSfc">%\s*<!-- -->\s*([\d]+,[\d]+)</td>', html or "")
    if not oranlar:
        return None
    return max(_tr_float(o) for o in oranlar)


def mevduat_cek():
    """(oran, hata). app.py'deki eski _en_yuksek_vadeli_mevduat_cek ile ayni kaynak/ayiklama."""
    try:
        import requests
        r = requests.get("https://www.hesapkurdu.com/mevduat", headers=_HEADERS, timeout=15)
        if r.status_code != 200:
            return None, f"hesapkurdu.com HTTP {r.status_code}"
        oran = mevduat_ayikla(r.text)
        if oran is None:
            return None, "hesapkurdu.com sayfa yapisi degismis olabilir (oran bulunamadi)"
        if not _makul(oran):
            return None, f"hesapkurdu.com makul olmayan oran: {oran}"
        return round(oran, 2), None
    except Exception as e:
        return None, f"{type(e).__name__}: {e}"


def tahvil2y_ayikla(html: str):
    """doviz.com/tahvil HTML'inden 'TR 2 Yillik Tahvil Faizi' degeri (yuzde) ya da None.
    v2.0.7.467: doviz.com ~10 Kasim 2026'da etiketi 'TR 2 Yillik' -> 'Turkiye 2 Yillik' yapti, satir artik
    <tr data-name="Turkiye 2 Yillik Tahvil Faizi"> ve deger 3 ondalikli ("41,940"); eski kalip hic eslesmedigi icin
    10 Kasim'dan beri tahvil kaydedilmemisti. Iki bicim de taninir; deger satirin ILK text-bold hucresidir."""
    h = html or ""
    m = re.search(r'<tr[^>]*data-name="(?:TR|T[üu]rkiye)\s*2\s*Y[ıi]ll[ıi]k\s*Tahvil\s*Faizi"[^>]*>(.*?)</tr>', h, re.I | re.S)
    if m:
        d = re.search(r'<td[^>]*class="[^"]*text-bold[^"]*"[^>]*>\s*([\d.]+,\d+)\s*</td>', m.group(1), re.I | re.S)
        if d:
            return _tr_float(d.group(1))
    m = re.search(r'(?:TR|T[üu]rkiye)\s*2\s*Y[ıi]ll[ıi]k\s*Tahvil\s*Faizi\s*(?:</div>\s*)*</a>\s*</td>\s*<td[^>]*>\s*([\d.]+,[\d]+)\s*</td>',
                  h, re.I | re.S)
    return _tr_float(m.group(1)) if m else None


def tahvil2y_cek():
    """(oran, hata)."""
    try:
        import requests
        r = requests.get("https://www.doviz.com/tahvil", headers=_HEADERS, timeout=15)
        if r.status_code != 200:
            return None, f"doviz.com HTTP {r.status_code}"
        oran = tahvil2y_ayikla(r.text)
        if oran is None:
            return None, "doviz.com sayfa yapisi degismis olabilir (TR 2 Yillik Tahvil Faizi bulunamadi)"
        if not _makul(oran):
            return None, f"doviz.com makul olmayan oran: {oran}"
        return round(oran, 2), None
    except Exception as e:
        return None, f"{type(e).__name__}: {e}"


def evds_df_kayitlar(df, seri_kodu: str):
    """EVDS get_data DataFrame'i -> [(date, oran)] (bos/gecersiz satirlar atilir, tarihe gore sirali)."""
    if df is None or len(df) == 0 or "Tarih" not in df.columns:
        return []
    import pandas as pd
    kolon = seri_kodu.replace(".", "_")
    if kolon not in df.columns:
        kolon = df.columns[-1]
    sonuc = []
    for t, v in zip(df["Tarih"], df[kolon]):
        try:
            d = pd.to_datetime(t, dayfirst=True).date()
            if v is None or pd.isna(v):
                continue
            f = float(v)
        except Exception:
            continue
        if _makul(f):
            sonuc.append((d, round(f, 2)))
    return sorted(sonuc)


def repo_gecmis_cek(gun: int, evds_factory=None):
    """([(date, oran)], hata). EVDS_API_KEY ortam degiskeni gerekir; evds_factory test icin."""
    try:
        key = os.environ.get("EVDS_API_KEY", "").strip()
        if evds_factory is None:
            if not key:
                return [], "EVDS_API_KEY tanimli degil (GitHub Secrets'a eklenmeli)"
            from evds import evdsAPI
            evds_factory = evdsAPI
        e = evds_factory(key)
        bugun = datetime.date.today()
        df = e.get_data([EVDS_REPO_SERISI],
                        startdate=(bugun - datetime.timedelta(days=gun)).strftime("%d-%m-%Y"),
                        enddate=bugun.strftime("%d-%m-%Y"))
        kayit = evds_df_kayitlar(df, EVDS_REPO_SERISI)
        if not kayit:
            return [], f"EVDS'ten gecerli veri gelmedi ({EVDS_REPO_SERISI})"
        return kayit, None
    except Exception as e:
        return [], f"{type(e).__name__}: {e}"


# ---------------------------------------------------------------- birikim (uygulama kullanir)
def birikim_serisi(kayitlar, gun_araligi):
    """kayitlar: [(date, yillik oran %)]. gun_araligi: DatetimeIndex (gunluk).
    Her gun icin O GUNUN orani (kayit olmayan gunde son bilinen; ilk kayittan onceki gunlerde ILK kayit) kullanilir
    ve birikim basit faizle toplanir: kumulatif(t) = toplam(oran_gun / 365), ilk gun 0.
    Donus: (pd.Series % kumulatif getiri, ilk_kayit_tarihi, ilk_kayittan_onceki_gun_sayisi)"""
    import pandas as pd
    s = pd.Series({pd.Timestamp(d): float(o) for d, o in kayitlar}).sort_index()
    s = s[~s.index.duplicated(keep="last")]
    gunluk = s.reindex(pd.DatetimeIndex(gun_araligi), method="ffill").bfill()
    gunluk.index = pd.DatetimeIndex(gun_araligi)
    ilk = s.index[0]
    sabit_gun = int((pd.DatetimeIndex(gun_araligi) < ilk).sum())
    # ilk gun 0: birikim, bir onceki gunun oranindan o gune kadar gecen sureyi sayar
    gun_farki = pd.Series(pd.DatetimeIndex(gun_araligi)).diff().dt.days.fillna(0).values
    artim = (gunluk.shift(1).bfill().values * gun_farki) / 365.0
    kumulatif = pd.Series(artim, index=gunluk.index).cumsum()
    return kumulatif, ilk.date(), sabit_gun


# ---------------------------------------------------------------- calistirma
def _bugun_trt() -> datetime.date:
    return datetime.datetime.now(datetime.timezone(datetime.timedelta(hours=3))).date()


# v2.0.7.469 (Bahri, 6 Aralik: "(varsayim) rakamlarinin gerceklerini bulup koymani istiyorum"): arsiv 11.10.2026'da
# basliyordu, oncesi "ilk oran sabit" varsayimiydi. 2 yillik gosterge tahvil faizinin GERCEK gunluk kapanislari Gedik
# Yatirim gunluk DIBS bultenlerinden ("2 yillik kisa vadeli tahvil faizi ... yuzde X seviyesinde gunu/haftayi
# tamamladilar"; deger bultenden bir onceki islem gununun kapanisi). Tek seferlik, yalniz arsivin ILK kaydindan ONCEKI ve
# kayitli olmayan gunlere yazilir. (kapanis tarihi, oran, bulten tarihi)
TAHVIL2Y_GECMIS = (
    ("2026-04-01", 42.68, "02.04.2026"), ("2026-04-23", 39.88, "24.04.2026"), ("2026-04-24", 40.15, "27.04.2026"),
    ("2026-04-30", 41.22, "04.05.2026"), ("2026-05-07", 40.70, "08.05.2026"), ("2026-05-18", 43.50, "20.05.2026"),
    ("2026-06-11", 43.69, "12.06.2026"), ("2026-06-23", 41.13, "24.06.2026"), ("2026-06-24", 40.93, "25.06.2026"),
    ("2026-06-25", 40.65, "26.06.2026"), ("2026-07-08", 40.92, "09.07.2026"), ("2026-07-17", 41.49, "20.07.2026"),
    ("2026-07-23", 42.46, "24.07.2026"), ("2026-07-24", 42.31, "27.07.2026"), ("2026-07-27", 42.01, "28.07.2026"),
    ("2026-07-28", 41.88, "29.07.2026"), ("2026-07-31", 42.05, "03.08.2026"), ("2026-08-18", 40.96, "19.08.2026"),
    ("2026-09-01", 39.93, "02.09.2026"), ("2026-09-02", 39.78, "03.09.2026"),
)


def gecmis_tamamla(db_mod, log=print) -> int:
    """TAHVIL2Y_GECMIS'i arsivin ilk tahvil kaydindan onceki, kayitli olmayan gunlere yazar. Yazilan sayi."""
    mevcut = (db_mod.faiz_arsiv_oku() or {}).get("tahvil2y", [])
    gunler = {pd_tarih(d) for d, _ in mevcut}
    ilk = min(gunler) if gunler else None
    n = 0
    for t, oran, bulten in TAHVIL2Y_GECMIS:
        g = datetime.date.fromisoformat(t)
        if g in gunler or (ilk is not None and g >= ilk):
            continue
        if db_mod.faiz_arsiv_yaz("tahvil2y", [(g, oran)], f"Gedik Yatırım günlük DİBS bülteni {bulten}"):
            n += 1
    if n:
        log(f"[faiz_arsiv] tahvil2y gecmisi: {n} gunluk kapanis yazildi (Gedik DIBS bultenleri, tek seferlik)")
    return n


def pd_tarih(d):
    """date/datetime/str -> date."""
    if isinstance(d, datetime.datetime):
        return d.date()
    if isinstance(d, datetime.date):
        return d
    return datetime.date.fromisoformat(str(d)[:10])


BAYAT_GUN = 3   # v2.0.7.467: bu kadar gundur yazilmayan seri icin alarm (hafta sonu + tatil payi)


def calistir(db_mod, mevduat_fn=mevduat_cek, tahvil_fn=tahvil2y_cek, repo_fn=repo_gecmis_cek, simdi=None, zorla=False) -> dict:
    """Her seri icin: son guncelleme YENILEME_SAAT'ten yeniyse atla (zorla=True ise hep cek); degilse kaynaktan cek ve arsive yaz.
    Donus: {seri: 'yazildi N' | 'atlandi' | 'HATA: ...'}"""
    simdi = simdi or datetime.datetime.now(datetime.timezone.utc)
    bugun = _bugun_trt()
    sonuc = {}

    def _taze(seri):
        if zorla:
            return False
        son = db_mod.faiz_arsiv_son_guncelleme(seri)
        return son is not None and (simdi - son) < datetime.timedelta(hours=YENILEME_SAAT)

    for seri, fn in (("mevduat", mevduat_fn), ("tahvil2y", tahvil_fn)):
        if _taze(seri):
            sonuc[seri] = "atlandi"
            continue
        oran, hata = fn()
        if oran is None:
            sonuc[seri] = f"HATA: {hata}"
            continue
        db_mod.faiz_arsiv_yaz(seri, [(bugun, oran)], "hesapkurdu.com" if seri == "mevduat" else "doviz.com")
        sonuc[seri] = f"yazildi 1 ({oran})"

    if _taze("repo"):
        sonuc["repo"] = "atlandi"
    else:
        gun = REPO_ILK_GUN if db_mod.faiz_arsiv_kayit_sayisi("repo") < 30 else REPO_NORMAL_GUN
        kayit, hata = repo_fn(gun)
        if not kayit:
            sonuc["repo"] = f"HATA: {hata}"
        else:
            db_mod.faiz_arsiv_yaz("repo", kayit, "TCMB EVDS TP.AOFOBAP")
            sonuc["repo"] = f"yazildi {len(kayit)} (son {kayit[-1][1]})"
    return sonuc


def main(argv=None) -> int:
    import argparse
    ap = argparse.ArgumentParser()
    ap.add_argument("--zorla", action="store_true", help="6 saatlik tazelik kontrolunu atla, her kaynagi simdi cek")
    a = ap.parse_args(argv)
    import db
    db.toplu_mod_ac()
    try:
        db.init_db()
        try:
            gecmis_tamamla(db)              # v2.0.7.469
        except Exception as _e_g:
            print(f"[faiz_arsiv] tahvil2y gecmisi yazilamadi: {_e_g}")
        sonuc = calistir(db, zorla=a.zorla)
        for k, v in sonuc.items():
            print(f"[faiz_arsiv] {k}: {v}")
        bayat = []
        for k in SERILER:
            son = db.faiz_arsiv_son_guncelleme(k)
            print(f"[faiz_arsiv] arsiv durumu {k}: {db.faiz_arsiv_kayit_sayisi(k)} kayit, son yazim {son}")
            # v2.0.7.467: tahvil 10 Kasim'dan 6 Aralik'a kadar sessizce yazilmamisti -> 3 gunden eski seri ALARM
            if son is not None and (datetime.datetime.now(datetime.timezone.utc) - son) > datetime.timedelta(days=BAYAT_GUN):
                bayat.append(k)
                print(f"::error::Faiz arsivi '{k}' {BAYAT_GUN} gunden uzun suredir yazilmiyor (son yazim {son}): {sonuc.get(k)}")
        return 1 if bayat else 0
    except Exception as e:
        print(f"[faiz_arsiv] HATA: {e}")
        return 1
    finally:
        db.toplu_mod_kapat()


if __name__ == "__main__":
    sys.exit(main())
