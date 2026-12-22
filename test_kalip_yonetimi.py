# -*- coding: utf-8 -*-
"""v2.0.7.471: Kalip Yonetimi Abonelik sayfasinda, puanlar kisiye ozel. Calistir: python3 test_kalip_yonetimi.py
Mantik testleri agsiz; veritabani ve ekran testleri yerel Postgres ister (KALIP_TEST_DSN, yoksa SKIP). Gercek Supabase'e baglanmaz."""
import os
import re

DSN = os.environ.get("KALIP_TEST_DSN")
assert not DSN or "localhost" in DSN or "127.0.0.1" in DSN, "yalniz yerel veritabani"
if DSN:
    os.environ["SUPABASE_DB_URL"] = DSN
_n = {"ok": 0}


def ok(k, m):
    assert k, "BASARISIZ: " + m
    _n["ok"] += 1


import kalip_yonetimi as K

ORTAK = {"jeopolitik": {"MADEN": 8.0, "BIST": -6.0}, "petrol": {"MADEN": 3.0}, "fed": {"BIST": -5.0}}
AYAR = {"jeopolitik": {"aktif": True, "puan": {"MADEN": 4.0, "DOVIZ": 0.0, "BIST": -2.0}}, "petrol": {"aktif": False, "puan": None}}
s = K.kisisel_tablo(ORTAK, AYAR)
ok(s == {"jeopolitik": {"MADEN": 4.0, "BIST": -2.0}, "fed": {"BIST": -5.0}}, f"kisisel puan ortak puanin yerine gecer, 0 etkisiz, kapali kalip yok {s}")
ok(K.kisisel_tablo(ORTAK, {}) == ORTAK and ORTAK["jeopolitik"]["MADEN"] == 8.0, "kaydi olmayan kullanici baslangic puanlariyla ayni; ortak tablo degismez")
ok(K.kapali_kaliplar(AYAR) == {"petrol"}, "kapali kaliplar")
app, admin = open("app.py", encoding="utf-8").read(), open("admin.py", encoding="utf-8").read()
ok("_KY.render(_cur_user)" in app[app.index('elif page=="Abonelik":'):app.index('elif page=="Yardım":')], "bolum Abonelik sayfasinda")
ok("_render_kalip" not in admin and "kalip_etki_kaydet" not in admin and "_render_haber_akisi_bakim()" in admin, "Admin'den cikti, Haber Akisi Bakimi yerinde")
ok(app.index("_KALIP_TABLOSU = _KY.kisisel_tablo(") < app.index("_tespit_puan_onizleme(") and "not in _kapali_kalip" in app, "onizleme ve skor kisisel tabloyu okur, kapali kalip sorulmaz")
db_src = open("db.py", encoding="utf-8").read()
ok('"uygulama_anahtar", "kullanici_kalip_ayar"):' in db_src, "yeni tablo RLS listesinde")

if not DSN:
    print("SKIP: veritabani ve ekran testleri (KALIP_TEST_DSN yok)")
else:
    import db
    db.init_db()
    c = db.get_conn()
    c.execute("DELETE FROM users WHERE email LIKE ?", ("kalip-test-%",))
    for i, adm in ((1, 1), (2, 0)):
        c.execute("INSERT INTO users (email, password, full_name, is_active, is_admin) VALUES (?,?,?,1,?)", (f"kalip-test-{i}@ornek", "x", f"T{i}", adm))
    c.commit()
    U = {r["email"][11]: r["id"] for r in c.execute("SELECT id, email FROM users WHERE email LIKE ?", ("kalip-test-%",)).fetchall()}
    c.close()
    A, B = U["1"], U["2"]
    once = {k["kalip_key"]: k["etkiler"] for k in db.get_kaliplar()}
    ok(db.get_kullanici_kalip_ayarlari(B) == {} and db.kullanici_kalip_ayar_kaydet(B, "jeopolitik", True, {"MADEN": 2.5, "BIST": 0}), "kayit")
    ok(db.get_kullanici_kalip_ayarlari(B) == {"jeopolitik": {"aktif": True, "puan": {"MADEN": 2.5, "BIST": 0.0}}} and db.get_kullanici_kalip_ayarlari(A) == {}, "kayit yalniz o kullanicida")
    ok({k["kalip_key"]: k["etkiler"] for k in db.get_kaliplar()} == once, "ortak puanlar degismez")
    ok(db.kullanici_kalip_ayar_kaydet(B, "jeopolitik", False, None) and db.get_kullanici_kalip_ayarlari(B)["jeopolitik"] == {"aktif": False, "puan": None}, "kapatma")
    ok(db.kullanici_kalip_ayar_kaydet(B, "jeopolitik", True, None) and db.get_kullanici_kalip_ayarlari(B) == {}, "varsayilana donus satiri siler")
    ok(db.kullanici_kalip_ayar_kaydet(B, "yok_boyle", True, {"MADEN": 1}) is False and db.kullanici_kalip_ayar_kaydet(None, "petrol", True, None) is False, "gecersiz kalip / kullanici")

    from streamlit.testing.v1 import AppTest

    def ekran(uid, yonetici):
        a = AppTest.from_string(f"import kalip_yonetimi as K\nK.render({{'id': {uid}, 'is_admin': {int(yonetici)}}})", default_timeout=60)
        return a.run()

    def dugme(a, metin):
        return [b for b in a.button if re.search(metin, b.label)]

    k_ = ekran(B, False)
    ok(not k_.exception and len(k_.dataframe[0].value) == 6 and set(k_.dataframe[0].value["Puan"]) == {"Başlangıç"}, f"kullanici ekrani acilir {k_.exception}")
    ok(not dugme(k_, "Sil|Ekle|Oluştur|Başlangıç puanı olarak") and not [t for t in k_.toggle if "herkes" in t.label or "dayana" in t.label], "kullanici ortak ayarlari goremez")
    giris = [x for x in k_.number_input if x.key.startswith("kalip_etki_jeopolitik_MADEN")][0]
    ok(giris.value == 8.0, "kutu baslangic puaniyla acilir")
    giris.set_value(3.0)
    [b for b in k_.button if b.label == "Puanlarımı Kaydet"][0].click().run()
    ok(not k_.exception and db.get_kullanici_kalip_ayarlari(B)["jeopolitik"]["puan"]["MADEN"] == 3.0 and k_.dataframe[0].value["Değerli Maden"][0] == "+3,0" and k_.success, "kullanici puanini kaydeder, tablo guncellenir")
    y_ = ekran(A, True)
    ok(y_.dataframe[0].value["Değerli Maden"][0] == "+8,0" and {k["kalip_key"]: k["etkiler"] for k in db.get_kaliplar()} == once, "digerinin puani yoneticiye ve ortak tabloya yansimaz")
    dugme(k_, "Başlangıç puanlarına dön")[0].click().run()
    ok(db.get_kullanici_kalip_ayarlari(B) == {} and [x for x in k_.number_input if x.key.startswith("kalip_etki_jeopolitik_MADEN")][0].value == 8.0, "baslangic puanlarina doner, kutu yenilenir")
    [t for t in k_.toggle if t.key == "kalip_acik_petrol"][0].set_value(False).run()
    ok(not k_.exception and db.get_kullanici_kalip_ayarlari(B) == {"petrol": {"aktif": False, "puan": None}} and "sizin için kapalı" in k_.dataframe[0].value["Kalıp"][1], "kullanici kalibi kendisi icin kapatir")
    ok(all(k["aktif"] for k in db.get_kaliplar()), "ortak tarama acik kalir")

    # yonetici: ortak ayarlar
    x = [x for x in y_.number_input if x.key.startswith("kalip_etki_fed_BIST")][0]
    x.set_value(-4.0)
    f_ix = [i for i, k in enumerate(db.get_kaliplar()) if k["kalip_key"] == "fed"][0]
    dugme(y_, "Başlangıç puanı olarak")[f_ix].click().run()
    ok(not y_.exception and {k["kalip_key"]: k["etkiler"] for k in db.get_kaliplar()}["fed"]["BIST"] == -4.0 and db.get_kullanici_kalip_ayarlari(A) == {}, "yonetici baslangic puanini degistirir")
    ok(K.kisisel_tablo({k["kalip_key"]: k["etkiler"] for k in db.get_kaliplar()}, db.get_kullanici_kalip_ayarlari(B))["fed"]["BIST"] == -4.0, "kendi puani olmayan kullanici yeni baslangici alir")
    db.kalip_etki_kaydet("fed", "BIST", once["fed"]["BIST"])
    y_ = ekran(A, True)
    [i for i in y_.text_input if i.key == "yeni_kalip_key"][0].set_value("deneme kalip")
    [i for i in y_.text_input if i.key == "yeni_kalip_ad"][0].set_value("Deneme")
    dugme(y_, "Kalıbı Oluştur")[0].click().run()
    ok("deneme_kalip" in {k["kalip_key"] for k in db.get_kaliplar()} and not y_.exception, "yonetici kalip ekler")
    [i for i in y_.text_input if i.key == "kalip_yeni_kel_deneme_kalip_tr"][0].set_value("Kuraklık")
    dugme(y_, "^Ekle$")[-2].click().run()
    ok([k for k in db.get_kaliplar() if k["kalip_key"] == "deneme_kalip"][0]["kelimeler"]["tr"] == ["kuraklık"], "yonetici kelime ekler")
    dugme(y_, "Sil: kuraklık")[0].click().run()
    ok([k for k in db.get_kaliplar() if k["kalip_key"] == "deneme_kalip"][0]["kelimeler"]["tr"] == [], "yonetici kelime siler")
    [t for t in y_.toggle if t.key == "kalip_tarama_deneme_kalip"][0].set_value(False).run()
    ok(len(ekran(B, False).dataframe[0].value) == 6, "taramasi kapali kalip kullaniciya gorunmez")
    db.kullanici_kalip_ayar_kaydet(B, "deneme_kalip", True, {"BIST": 1})
    [b for b in y_.button if b.key == "kalip_sil_btn_deneme_kalip"][0].click().run()
    ok("deneme_kalip" in {k["kalip_key"] for k in db.get_kaliplar()} and dugme(y_, "Evet, Sil"), "silme onay ister")
    dugme(y_, "Evet, Sil")[0].click().run()
    ok("deneme_kalip" not in {k["kalip_key"] for k in db.get_kaliplar()} and "deneme_kalip" not in db.get_kullanici_kalip_ayarlari(B) and not y_.exception, "silinince kisisel kayit da gider")
    c = db.get_conn(); c.execute("DELETE FROM users WHERE id=?", (B,)); c.commit()
    ok(c.execute("SELECT count(*) AS n FROM kullanici_kalip_ayar WHERE kullanici_id=?", (B,)).fetchone()["n"] == 0, "kullanici silinince kayitlari da silinir")
    c.execute("DELETE FROM users WHERE id=?", (A,)); c.commit(); c.close()
print(f"test_kalip_yonetimi: {_n['ok']}/{_n['ok']} OK")
