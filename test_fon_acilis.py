"""v2.0.7.450 - Kapali fonun yeniden acilisini TEFAS islem verisinden tespit (fon_acilis.py). Ag/veritabani yok."""
from datetime import date, datetime, timedelta
import pandas as pd
import fon_acilis as F

SONUC = []


def ok(kosul, ad):
    SONUC.append(bool(kosul))
    print(("TAMAM " if kosul else "HATA  ") + ad)


gunler = pd.bdate_range("2026-11-17", periods=11)

# --- hareket_ozeti ---
sabit = F.hareket_ozeti(gunler, [1000] * 11, [50] * 11)
ok(sabit == {"gun": 0, "artis": False}, f"kapali fon (pay/yatirimci sabit): {sabit}")
acik = F.hareket_ozeti(gunler, [1000] * 7 + [1100, 1150, 1150, 1300], [50] * 7 + [52, 55, 55, 60])
ok(acik == {"gun": 3, "artis": True}, f"yeniden acilan fon: {acik}")
tasfiye = F.hareket_ozeti(gunler, [1000] * 6 + [900, 800, 700, 600, 500], [50] * 6 + [48, 45, 40, 35, 30])
ok(tasfiye["gun"] == 5 and tasfiye["artis"] is False, f"tasfiye (yalniz azalis): {tasfiye}")
ok(F.hareket_ozeti(gunler[:4], [1, 2, 3, 4]) == {}, "5 gunden az veri: karar yok")
ok(F.hareket_ozeti(gunler, [1000] * 10 + [1001], None) == {"gun": 1, "artis": True}, "yatirimci verisi yoksa yalniz pay")
ok(F.hareket_ozeti(["x"] * 11, ["y"] * 11) == {}, "bozuk veri: karar yok")

# --- acik_mi ---
ok(F.acik_mi(3, True) and not F.acik_mi(1, True) and not F.acik_mi(5, False), "acik_mi: en az 2 gun + artis")
ok(F.acik_mi(2.0, "True") and not F.acik_mi(None, True) and not F.acik_mi("x", True), "acik_mi: CSV metin/bos degerleri")

# --- acilis_adaylari ---
def fon(t, ad, gun, artis):
    return {"Ticker": t, "Ad": ad, "Kategori": "TEFAS", F.HAREKET_GUN_KOLONU: gun, F.HAREKET_ARTIS_KOLONU: artis}


df = pd.DataFrame([
    fon("CVL", "A1 CAPİTAL PORTFÖY ÇOKLU VARLIK KATILIM FONU", 3, True),
    fon("A1X", "A1 CAPİTAL PORTFÖY PARA PİYASASI FONU", 0, False),
    fon("A1Y", "A1 CAPİTAL PORTFÖY HİSSE SENEDİ FONU", 5, False),      # tasfiye: yalniz azalis
    fon("BAG", "BULLS PORTFÖY ATAK DEĞİŞKEN FON", 2, True),
    fon("BL2", "BULLS PORTFÖY BORÇLANMA ARAÇLARI FONU", 4, True),
    fon("HDF", "HEDEF PORTFÖY BİRİNCİ FON", 0, False),
    fon("TDB", "TEDBİR PORTFÖY SERBEST FON", 3, True),
    {"Ticker": "THYAO", "Ad": "TURK HAVA YOLLARI", "Kategori": "BIST", F.HAREKET_GUN_KOLONU: None, F.HAREKET_ARTIS_KOLONU: None},
])
aktif = [
    {"eslesme_turu": "SIRKET_ADI", "deger": "A1 CAPİTAL PORTFÖY", "kategori": "TEFAS", "tedbir_turu": "ISLEME_KAPATMA"},
    {"eslesme_turu": "SIRKET_ADI", "deger": "BULLS PORTFÖY", "kategori": "TEFAS", "tedbir_turu": "ISLEME_KAPATMA"},
    {"eslesme_turu": "SIRKET_ADI", "deger": "HEDEF PORTFÖY", "kategori": "TEFAS", "tedbir_turu": "TASFIYE"},
    {"eslesme_turu": "TICKER", "deger": "TDB", "kategori": "TEFAS", "tedbir_turu": "SPK_TEDBIRI"},   # kapali degil
]
bos = lambda tur, deger, tedbir: []
ad = F.acilis_adaylari(df, aktif, bos, date(2026, 12, 2))
by = {a["deger"]: a for a in ad}
ok(set(by) == {"A1 CAPİTAL PORTFÖY", "BULLS PORTFÖY"}, f"yalniz acilan fonu olan kapali kurallar: {sorted(by)}")
a1 = by["A1 CAPİTAL PORTFÖY"]
ok(a1["tedbir_turu"] == "KISMI_KALDIRMA" and a1["ek_veri"]["acilan_tk"] == ["CVL"]
   and set(a1["ek_veri"]["kalacak_tk"]) == {"A1X", "A1Y"}, f"A1: kismi kaldirma, CVL acilir, tasfiyedeki A1Y kapali kalir: {a1.get('ek_veri')}")
ok(all(len(x) >= 15 for x in a1["ek_veri"]["kalacak"]), "kalacak fon adlari tam unvan (onay kontrolu: en az 15 karakter)")
ok(by["BULLS PORTFÖY"]["tedbir_turu"] == "KALDIRMA" and set(by["BULLS PORTFÖY"]["acilan_tk"]) == {"BAG", "BL2"},
   "Bulls: kapsadigi fonlarin hepsi acik -> KALDIRMA")
ok("HEDEF PORTFÖY" not in by, "hareketsiz fonlar icin oneri yok")
ok("TDB" not in by, "kapatma olmayan tedbir turu (SPK TEDBIRI) icin oneri yok")
tk = F.acilis_adaylari(df, [{"eslesme_turu": "TICKER", "deger": "CVL", "tedbir_turu": "ISLEME_KAPATMA"}], bos)
ok(len(tk) == 1 and tk[0]["tedbir_turu"] == "KALDIRMA", "TICKER kurali -> KALDIRMA")

# tekrar engeli
bekliyor = lambda tur, deger, tedbir: [("bekliyor", datetime(2026, 12, 1))]
ok(F.acilis_adaylari(df, aktif, bekliyor, date(2026, 12, 2)) == [], "bekleyen tespit varsa tekrar yazilmaz")
red_yeni = lambda tur, deger, tedbir: [("reddedildi", datetime(2026, 11, 20))]
ok(F.acilis_adaylari(df, aktif, red_yeni, date(2026, 12, 2)) == [], "son 30 gunde reddedildiyse tekrar yazilmaz")
red_eski = lambda tur, deger, tedbir: [("reddedildi", datetime(2026, 10, 1))]
ok(len(F.acilis_adaylari(df, aktif, red_eski, date(2026, 12, 2))) == 2, "30 gunden eski red: yeniden onerilir")
ok(F.acilis_adaylari(df.drop(columns=[F.HAREKET_GUN_KOLONU]), aktif, bos) == [], "kolon yoksa (eski CSV) oneri yok")

# --- metin ve kuyruk ---
g, o = F.tespit_metinleri(a1)
ok("CVL" in g and "portföy şirketi" in g and "1 fon yeniden açılır" in o and "2 fon KAPALI KALIR" in o, f"metinler: {o}")


class SahteDB:
    def __init__(self):
        self.yazilan = []

    def piyasa_tedbir_tespit_ekle(self, *a, **k):
        self.yazilan.append((a, k))
        return True


db = SahteDB()
n = F.kuyruga_yaz(ad, db, date(2026, 12, 2), log=lambda m: None)
ok(n == 2 and db.yazilan[0][0][0] == "TEFAS_AKIS" and "FonKod=" in db.yazilan[0][0][2], "kuyruga TEFAS_AKIS kaynagiyla yazildi")
ok(any("ek_veri" in k for _, k in db.yazilan), "kismi kaldirmada ek_veri (JSON) yazildi")
ok(F.kuyruga_yaz(ad, db, kuru=True, log=lambda m: None) == 0, "kuru calisma yazmaz")

print(f"\n{sum(SONUC)}/{len(SONUC)} TAMAM")
assert all(SONUC)
