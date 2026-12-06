"""v2.0.7.470 - altin_dekont_duzeltme.py: dekontlardan ilk giren ilk cikar lot turetimi (veritabani yok)."""
import altin_dekont_duzeltme as A

SONUC = []


def ok(k, ad):
    SONUC.append(bool(k))
    print(("TAMAM " if k else "HATA  ") + ad)


s = A.fifo_satirlari()
ok(len(s) == 10, f"10 satir uretildi: {len(s)}")
m, h, kz = A.beklenen_toplamlar(s)
ok(abs(m - 41730.19) < 0.05, f"toplam maliyet = dekont alislari 41.730,19: {m}")
ok(abs(h - 45662.93) < 0.05, f"toplam hasilat = dekont satislari 45.662,93: {h}")
ok(abs(kz - 3932.74) < 0.06, f"toplam K/Z yonteme bagli degil, 3.932,74: {kz}")
ok(abs(sum(x[0] for x in s) - 7.36) < 1e-9, f"satilan toplam gram = alinan toplam gram (3,10+2,18+0,91+1,17): {sum(x[0] for x in s):.2f}")
t1 = [x for x in s if x[3] == "2026-07-31" and abs(x[4] - 6062.28) < 1e-6]
ok(abs(sum(x[0] for x in t1) - 1.00) < 1e-9 and abs(sum(x[0] * x[4] for x in t1) - 6062.28) < 1e-6, "31.07 (1,00 g) dekontu iki lota bolunur, hasilat 6.062,28")
t2 = [x for x in s if x[3] == "2026-07-31" and x[4] > 6063]
ok(abs(sum(x[0] for x in t2) - 3.51) < 1e-9 and abs(sum(x[0] * x[4] for x in t2) - 21281.80) < 1e-4, "31.07 (3,51 g) dekontu uc lota bolunur, hasilat 21.281,80")
ok(s[0][1] == "2025-09-04" and s[-1][1] == "2026-05-02" and all(x[1] < x[3] for x in s), "her satirda alis tarihi satis tarihinden once")
try:
    A.fifo_satirlari([("2026-01-01", "S", 1.0, 100.0)])
    ok(False, "alissiz satis hata vermeli")
except ValueError:
    ok(True, "alissiz satis reddedilir")
try:
    A.fifo_satirlari([("2026-01-01", "B", 1.0, 100.0)])
    ok(False, "satilmayan lot hata vermeli")
except ValueError:
    ok(True, "satilmayan lot reddedilir (bakiye sifirlanmali)")

print(f"\n{sum(SONUC)}/{len(SONUC)} TAMAM")
assert all(SONUC)
