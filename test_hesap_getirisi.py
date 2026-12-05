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

print(f"\n{sum(SONUC)}/{len(SONUC)} TAMAM")
assert all(SONUC)
