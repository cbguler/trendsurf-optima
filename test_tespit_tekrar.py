# -*- coding: utf-8 -*-
"""v2.0.7.483 - Onaylanan kalip yururlukteyken ayni kaliptan yeni haber pencere acmaz. Yerel Postgres ister:
SUPABASE_DB_URL=postgresql://postgres:x@localhost:5432/tv_test python3 test_tespit_tekrar.py (yalniz localhost)."""
import os
import sys

U = os.environ.get("SUPABASE_DB_URL", "")
if "localhost" not in U:
    print("ATLANDI: yerel veritabani yok"); sys.exit(0)
import db

db.init_db()
c = db.get_conn()
hata = 0


def ok(k, ad):
    global hata
    hata += not k
    print("TAMAM" if k else "HATA", ad)


def q(s, p=()):
    c.execute(s, p); c.commit()


K = []
for e in ("tekrar_a@example.com", "tekrar_b@example.com"):
    q("DELETE FROM users WHERE email=?", (e,))
    q("INSERT INTO users (email, password, full_name) VALUES (?,?,?)", (e, "x", "Test"))
    r = c.execute("SELECT id FROM users WHERE email=?", (e,)).fetchone()
    K.append(r["id"])
A, B = K
q("DELETE FROM kullanici_tespit_karari"); q("DELETE FROM beklenti_otomatik_tespit")


def haber(kalip, kaynak, baslik, saat=1, siddet="Yüksek", kalan=47):
    q("INSERT INTO beklenti_otomatik_tespit (kalip_key, siddet, haber_basligi, haber_url, haber_kaynak, ai_gerekce, tespit_zamani, gecerlilik_bitis) "
      f"VALUES (?,?,?,?,?,?, now() - interval '{saat} hours', now() + interval '{kalan} hours')",
      (kalip, siddet, baslik, f"https://example.invalid/{kaynak}/{kalip}/{saat}", kaynak, "gerekce"))


bek = lambda k: [t["kalip_key"] for t in db.get_bekleyen_tespitler(k)]
B1 = "Oil prices jump as Iran war fears grow"
haber("jeopolitik", "Euronews", B1, 5); haber("jeopolitik", "BBC World", "Oil prices jump as Iran war fears rise", 4)
ok(bek(A) == ["jeopolitik"], "ilk olay bir kez sorulur")
db.tespit_onayla(A, db.get_bekleyen_tespitler(A)[0]["id"])
ok(bek(A) == [], "onaydan hemen sonra ayni olayin diger haberi sorulmaz")
haber("jeopolitik", "Guardian", "Oil prices jump as Iran war fears deepen", 1)
ok(bek(A) == [], "sonradan gelen yeni haber de sorulmaz")
ok(len(db.get_onaylanmis_tespitler(A)) == 1, "onay yururlukte, puan uygulanmaya devam eder")
ok(bek(B) == ["jeopolitik"], "onaylamayan diger kullaniciya sorulur")
haber("fed", "Reuters", "Fed surprises markets with rate hike", 2); haber("fed", "CNBC", "Fed surprises markets with a rate hike", 2)
ok(bek(A) == ["fed"], "baska kalip yine sorulur")
q("UPDATE beklenti_otomatik_tespit SET gecerlilik_bitis = now() - interval '1 minute' WHERE id IN (SELECT tespit_id FROM kullanici_tespit_karari WHERE kullanici_id=? AND karar='onaylandi')", (A,))
ok(sorted(bek(A)) == ["fed", "jeopolitik"], "onayin 48 saati dolunca olay suruyorsa yeniden sorulur")
db.tespit_reddet(A, [t for t in db.get_bekleyen_tespitler(A) if t["kalip_key"] == "jeopolitik"][0]["id"])
ok(bek(A) == ["fed"], "ret kurali (24 saat) degismedi")
for e in ("tekrar_a@example.com", "tekrar_b@example.com"):
    q("DELETE FROM users WHERE email=?", (e,))
q("DELETE FROM kullanici_tespit_karari"); q("DELETE FROM beklenti_otomatik_tespit"); c.close()
print("HATA" if hata else "HEPSI TAMAM", hata)
sys.exit(1 if hata else 0)
