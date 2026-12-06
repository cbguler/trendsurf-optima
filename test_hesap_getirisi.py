"""v2.0.7.462 - Hesap duzeyinde zaman agirlikli getiri (hesap_getirisi.py). Veritabani/ag yok."""
import pandas as pd
import hesap_getirisi as H

SONUC = []


def ok(kosul, ad):
    SONUC.append(bool(kosul))
    print(("TAMAM " if kosul else "HATA  ") + ad)


g = pd.date_range("2026-11-01", "2026-11-10", freq="D")


def seri(degerler):
    return pd.Series(degerler, index=g, dtype=float)


# 1) tek lot, fiyat %10 artar; alis gunu kapanis = alis fiyati
lot = H.lotlar([{"ticker": "A", "asset_type": "BIST", "quantity": 10, "avg_cost": 100, "purchase_date": "2026-11-01"}], [])
r, b = H.zaman_agirlikli_getiri(lot, [], {"A": seri([100] * 5 + [110] * 5)}, g)
ok(abs(r.iloc[-1] - 10) < 1e-9 and b["ortuk_para_yatirma"] == 1000, f"tek lot %10 (kayitsiz para ortuk sayildi): {r.iloc[-1]:.4f}")

# 2) Bahri'nin 24 Kasim durumu: A %24 zararda iken B eklenir (getirisi 0) -> SICRAMA YOK
p = [{"ticker": "A", "asset_type": "KRIPTO", "quantity": 1, "avg_cost": 1000, "purchase_date": "2026-11-01"},
     {"ticker": "B", "asset_type": "DOVIZ", "quantity": 15, "avg_cost": 100, "purchase_date": "2026-11-06"}]
f = {"A": seri([1000, 900, 800, 760, 760, 760, 760, 760, 760, 760]), "B": seri([100] * 10)}
r, _ = H.zaman_agirlikli_getiri(H.lotlar(p, []), [], f, g)
ok(abs(r.loc["2026-11-05"] + 24) < 1e-9 and abs(r.loc["2026-11-06"] + 24) < 1e-9 and abs(r.iloc[-1] + 24) < 1e-9,
   f"yeni pozisyon eklenince cizgi sicramiyor (-%24'te kalir): {r.loc['2026-11-06']:.2f} (eski yontem -%9,6 gosterirdi)")
eski = (760 + 1500) / (1000 + 1500) * 100 - 100
ok(round(eski, 1) == -9.6, "eski deger/maliyet yontemi ayni gunde -%9,6 gosteriyordu (karsilastirma)")

# 3) para yatirma ve cekme getiri sayilmaz
sermaye = [{"Tip": "DEPOSIT", "Tutar": 2000, "Tarih": "2026-11-01"}, {"Tip": "DEPOSIT", "Tutar": 5000, "Tarih": "2026-11-04"},
           {"Tip": "WITHDRAWAL", "Tutar": 3000, "Tarih": "2026-11-08"}]
lot = H.lotlar([{"ticker": "A", "asset_type": "BIST", "quantity": 10, "avg_cost": 100, "purchase_date": "2026-11-01"}], [])
r, b = H.zaman_agirlikli_getiri(lot, sermaye, {"A": seri([100] * 10)}, g)
ok(abs(r).max() < 1e-9 and b["ortuk_para_yatirma"] == 0, "fiyat sabitken para yatirma/cekme cizgiyi oynatmiyor")

# 4) kapanan islem dahil: A %20 karla satilir, sonra nakit bekler
satis = [{"Ticker": "A", "Kategori": "BIST", "Miktar": 10, "Alış Fiyatı": 100, "Alış Tarihi": "2026-11-01",
          "Satış Fiyatı": 120, "Satış Tarihi": "2026-11-05", "Komisyon (₺)": 0, "Vergi (₺)": 0}]
r, _ = H.zaman_agirlikli_getiri(H.lotlar([], satis), [{"Tip": "DEPOSIT", "Tutar": 1000, "Tarih": "2026-11-01"}],
                                {"A": seri([100, 105, 110, 115, 120, 50, 50, 50, 50, 50])}, g)
ok(abs(r.iloc[-1] - 20) < 1e-9, f"kapanan islemin kari cizgide (+%20), satistan sonraki fiyat dususu etkilemez: {r.iloc[-1]:.2f}")

# 5) kismi satis: 10'un 4'u satilir, kalan 6 acik
p = [{"ticker": "A", "asset_type": "BIST", "quantity": 6, "avg_cost": 100, "purchase_date": "2026-11-01"}]
satis = [{"Ticker": "A", "Kategori": "BIST", "Miktar": 4, "Alış Fiyatı": 100, "Alış Tarihi": "2026-11-01",
          "Satış Fiyatı": 110, "Satış Tarihi": "2026-11-03", "Komisyon (₺)": 0, "Vergi (₺)": 0}]
r, b = H.zaman_agirlikli_getiri(H.lotlar(p, satis), [{"Tip": "DEPOSIT", "Tutar": 1000, "Tarih": "2026-11-01"}],
                                {"A": seri([100, 110, 110, 110, 110, 110, 110, 110, 110, 110])}, g)
ok(abs(r.loc["2026-11-02"] - 10) < 1e-9 and abs(r.iloc[-1] - 10) < 1e-9,
   f"kismi satis gecmisi bozmaz: 2 Kasim +%10 (10 adetin hepsi), sonra sabit: {r.loc['2026-11-02']:.2f}/{r.iloc[-1]:.2f}")

# 6) ortuk para + sonradan kaydedilen para yatirma: hayali nakit yok
lot = H.lotlar([{"ticker": "A", "asset_type": "BIST", "quantity": 10, "avg_cost": 100, "purchase_date": "2026-11-01"}], [])
r, b = H.zaman_agirlikli_getiri(lot, [{"Tip": "DEPOSIT", "Tutar": 1000, "Tarih": "2026-11-07"}],
                                {"A": seri([100] * 5 + [110] * 5)}, g)
ok(abs(r.iloc[-1] - 10) < 1e-9 and abs(b["deger"].iloc[-1] - 1100) < 1e-9,
   f"sonradan kaydedilen para yatirma ortuk tutari kapatir, deger 1.100 (hayali +1.000 nakit yok): {b['deger'].iloc[-1]}")

# 7) alis gunu hareketi: tepeden alinip dusuk kapanis (Bahri BTC 29 Ekim: 4.067.153 alis, 3.874.930 kapanis)
lot = H.lotlar([{"ticker": "BTC", "asset_type": "KRIPTO", "quantity": 0.00245, "avg_cost": 4067153,
                 "purchase_date": "2026-11-01"}], [])
r, _ = H.zaman_agirlikli_getiri(lot, [], {"BTC": seri([3874930] * 10)}, g)
ok(round(r.iloc[0], 2) == -4.73, f"alis gunu kapanis farki sayilir: %{r.iloc[0]:.2f}")

# 8) fiyat gecmisi olmayan varlik maliyette sabit, bilgi listesinde
r, b = H.zaman_agirlikli_getiri(H.lotlar([{"ticker": "Z", "asset_type": "TEFAS", "quantity": 1, "avg_cost": 5,
                                           "purchase_date": "2026-11-01"}], []), [], {}, g)
ok(b["fiyatsiz"] == ["Z"] and abs(r).max() < 1e-9, "fiyati olmayan varlik listelenir, getirisi 0 sayilir")
ok(H.baslangic_tarihi(H.lotlar(p, satis)) == pd.Timestamp("2026-11-01"), "baslangic = ilk alis")

# 9) v2.0.7.463: fiyat verisi alistan SONRA baslayan varlik (geriye doldurulmamis seri): sahte ilk gun kazanci yok
ham = pd.Series([float("nan")] * 5 + [122.0, 123, 124, 125, 126], index=g)   # veri 6 Kasim'da 122'den basliyor
lot = H.lotlar([{"ticker": "F", "asset_type": "TEFAS", "quantity": 10, "avg_cost": 100, "purchase_date": "2026-11-01"}], [])
r, _ = H.zaman_agirlikli_getiri(lot, [], {"F": ham}, g)
ok(abs(r.loc["2026-11-01"]) < 1e-9 and abs(r.loc["2026-11-05"]) < 1e-9 and abs(r.loc["2026-11-06"] - 22) < 1e-9,
   f"veri gelene kadar alis fiyatinda, artis veri baslayinca gorunur: 1 Kas {r.loc['2026-11-01']:.1f}, 6 Kas {r.loc['2026-11-06']:.1f}")
geri = ham.bfill()
r2, _ = H.zaman_agirlikli_getiri(lot, [], {"F": geri}, g)
ok(round(r2.loc["2026-11-01"], 1) == 22.0, "geriye doldurulmus seri ilk gun sahte +%22 uretirdi (Bahri'nin gordugu, karsilastirma)")

# 10) ortuk para: toplam ve eslesmeyen kisim ayri
lot = H.lotlar([{"ticker": "A", "asset_type": "BIST", "quantity": 10, "avg_cost": 100, "purchase_date": "2026-11-01"}], [])
r, b = H.zaman_agirlikli_getiri(lot, [{"Tip": "DEPOSIT", "Tutar": 600, "Tarih": "2026-11-05"}], {"A": seri([100] * 10)}, g)
ok(b["ortuk_para_yatirma"] == 1000 and b["ortuk_eslesmeyen"] == 400, f"ortuk 1.000, 600 sonradan eslesti, 400 eslesmedi: {b['ortuk_eslesmeyen']}")

# 11) v2.0.7.470: baslangictan ONCE alinmis lot = acilis pozisyonu, baslangic gununun piyasa degeriyle baslar.
# Bahri'nin altini: maliyet 100 (kayitli), baslangic gunu piyasa 125, sonra %2 artar -> cizgi 0'dan baslar, +%2 gosterir
# (eskiden maliyetle piyasa farki ilk gunde sahte +%25 uretirdi)
gb = pd.date_range("2026-11-05", "2026-11-10", freq="D")
fb = pd.Series([125.0, 125, 125, 125.0 * 1.02, 125.0 * 1.02, 125.0 * 1.02], index=gb)
lot = H.lotlar([{"ticker": "G", "asset_type": "MADEN", "quantity": 10, "avg_cost": 100, "purchase_date": "2026-11-01"}], [])
r, b = H.zaman_agirlikli_getiri(lot, [], {"G": fb}, gb)
ok(abs(r.iloc[0]) < 1e-9 and abs(r.iloc[-1] - 2.0) < 1e-9,
   f"acilis pozisyonu baslangic piyasa degeriyle baslar (0'dan), sonraki %2 gorunur: {r.iloc[0]:.2f} -> {r.iloc[-1]:.2f}")
ok(abs(b["deger"].iloc[0] - 1250) < 1e-9, f"baslangic hesap degeri 10 x 125 = 1.250: {b['deger'].iloc[0]}")

# 12) baslangic gunu tatil/hafta sonu: onceki kapanis kullanilir (eskiden NaN -> alis fiyati -> sahte sicrama)
gh = pd.date_range("2026-11-07", "2026-11-10", freq="D")                   # 7 Kasim Cumartesi
fh = pd.Series([200.0, 210.0], index=pd.to_datetime(["2026-11-06", "2026-11-09"]))
lot = H.lotlar([{"ticker": "H", "asset_type": "BIST", "quantity": 1, "avg_cost": 150, "purchase_date": "2026-10-01"}], [])
r, b = H.zaman_agirlikli_getiri(lot, [], {"H": fh}, gh)
ok(abs(b["deger"].iloc[0] - 200) < 1e-9 and abs(r.iloc[0]) < 1e-9, f"hafta sonu baslangicinda onceki kapanis (200): {b['deger'].iloc[0]}")
ok(abs(r.iloc[-1] - 5.0) < 1e-9, f"9 Kasim 210: +%5: {r.iloc[-1]:.2f}")

# 13) kiyas_baslangici ve baslangicta_elde (Bahri'nin dekontlari: ilk alis 04.09.2025, kaynakli veri 01.04.2026)
ok(H.kiyas_baslangici("2025-09-04", "2026-04-01") == pd.Timestamp("2026-04-01"), "ilk alis eskiyse baslangic = en erken kaynakli tarih")
ok(H.kiyas_baslangici("2026-08-03", "2026-04-01") == pd.Timestamp("2026-08-03"), "ilk alis yeniyse baslangic = ilk alis")
ok(H.kiyas_baslangici(None, "2026-04-01") is None, "lot yoksa baslangic yok")
satis = [{"Ticker": "ALTIN_TRY", "Kategori": "MADEN", "Miktar": q, "Alış Fiyatı": f, "Alış Tarihi": a,
          "Satış Fiyatı": 6063.19, "Satış Tarihi": s, "Komisyon (₺)": 0, "Vergi (₺)": 0}
         for q, f, a, s in [(1.87, 4830.9, "2025-09-04", "2026-01-20"), (0.25, 4830.9, "2025-09-04", "2026-07-31"),
                            (0.75, 5493.8, "2025-10-11", "2026-07-31"), (1.43, 5493.8, "2025-10-11", "2026-07-31"),
                            (0.91, 7273.3, "2026-03-16", "2026-07-31"), (1.17, 6973.6, "2026-05-02", "2026-07-31")]]
lt = H.lotlar([], satis)
el = dict(H.baslangicta_elde(lt, "2026-04-01"))
ok(abs(el["ALTIN_TRY"] - 3.34) < 1e-9, f"01.04.2026'da eldeki altin: 0,25+0,75+1,43+0,91 = {el['ALTIN_TRY']:.2f} g (Jan satisi 1,87 hesaba girmez)")
ok(H.baslangicta_elde(lt, "2025-01-01") == [], "baslangic ilk alistan once: elde pozisyon yok")

# 14) uctan uca: dekont lotlari, baslangic 01.04.2026; Nisan'da hesap, altinin Nisan hareketini izler
gu = pd.date_range("2026-04-01", "2026-05-03", freq="D")
alt = pd.Series([6879.0 if d < pd.Timestamp("2026-05-01") else 6973.59 for d in gu], index=gu)
alt.loc[pd.Timestamp("2026-04-30")] = 6879.0 * 1.0057
r, b = H.zaman_agirlikli_getiri(lt, [], {"ALTIN_TRY": alt}, gu)
nisan = (1 + r.loc["2026-04-30"] / 100) / (1 + r.loc["2026-04-01"] / 100) - 1
# acilis degeri: eldeki altin 3,34 g (bu test setinde) x piyasa; getiri yalniz fiyat hareketinden gelir (nakit payi olabilir)
ok(0 < nisan * 100 <= 0.57 + 1e-9, f"Nisan'da hesap getirisi altin hareketini (+%0,57) asmaz ve sahte +%22 yok: {nisan * 100:.2f}")

print(f"\n{sum(SONUC)}/{len(SONUC)} TAMAM")
assert all(SONUC)
