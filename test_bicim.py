"""v2.0.7.443 - Portföyüm tablosu sayi bicimi (bicim.py)."""
from bicim import miktar_tr, fiyat_tr, fiyat_ondalik

SONUC = []


def esit(ad, gercek, beklenen):
    ok = gercek == beklenen
    SONUC.append(ok)
    print(("TAMAM " if ok else "HATA  ") + f"{ad}: {gercek!r} (beklenen {beklenen!r})")


# Miktar
esit("BTC kucuk miktar", miktar_tr(0.0024), "0,0024")
esit("tam sayi pay", miktar_tr(3066), "3.066,00")
esit("iki ondalik", miktar_tr(298.05), "298,05")
esit("gram altin 0,17", miktar_tr(0.17), "0,17")
esit("bes ondalik", miktar_tr(1.23456), "1,23456")
esit("sekiz ondalik siniri", miktar_tr(0.123456789), "0,12345679")
esit("sifir", miktar_tr(0), "0,00")
esit("buyuk sayi", miktar_tr(11238), "11.238,00")
esit("negatif", miktar_tr(-0.5), "-0,50")
esit("None", miktar_tr(None), "")
esit("NaN", miktar_tr(float("nan")), "")
esit("metin", miktar_tr("abc"), "")

# Fiyat
esit("BTC fiyat", fiyat_tr(4067140.0), "4.067.140,00")
esit("BTC guncel", fiyat_tr(3075110.0), "3.075.110,00")
esit("fon fiyati 6 hane", fiyat_tr(1.304412), "1,304412")
esit("dolar kuru", fiyat_tr(51.0342), "51,0342")
esit("hisse 10-1000", fiyat_tr(321.25), "321,2500")
esit("1000 siniri", fiyat_tr(1000), "1.000,00")
esit("10 siniri", fiyat_tr(10), "10,0000")
esit("10 alti", fiyat_tr(9.99), "9,990000")
esit("None fiyat", fiyat_tr(None), "")
esit("ondalik None", fiyat_ondalik(None), 2)

# v2.0.7.446 - birim secimi
from bicim import birim_temizle, birim_secenekleri, doviz_birimi, ELLE_GIR, BIRIMLER
esit("doviz birimi USDTRY", doviz_birimi("USDTRY"), "USD")
esit("doviz birimi kucuk harf", doviz_birimi("eurtry"), "EUR")
esit("doviz olmayan", doviz_birimi("THYAO"), "")
esit("birim temizle bosluk", birim_temizle("  Kilo   gram "), "Kilo gram")
esit("birim temizle 12 karakter", birim_temizle("Cokuzunbirimadi"), "Cokuzunbirim")
esit("birim temizle html", birim_temizle("<b>USD</b>"), "bUSD/b")
esit("birim temizle None", birim_temizle(None), "")
esit("secenekler standart", birim_secenekleri("Lot"), BIRIMLER + [ELLE_GIR])
esit("secenekler kayitli USD basa", birim_secenekleri("USD")[:2], ["USD", "Adet"])
esit("secenekler eski Diger korunur", birim_secenekleri("Diğer")[0], "Diğer")
esit("secenekler son eleman elle gir", birim_secenekleri(None)[-1], ELLE_GIR)
esit("Elle gir metni birim olamaz", birim_secenekleri(ELLE_GIR).count(ELLE_GIR), 1)

print(f"\n{sum(SONUC)}/{len(SONUC)} TAMAM")
assert all(SONUC)
