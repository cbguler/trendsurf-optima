# -*- coding: utf-8 -*-
"""kap_ozet.py ve ekrandaki temizleyici. Metinler gercek KAP bildirimlerinin yapisini tasir (kisaltilmis)."""
import ast
import re
import sys

import kap_ozet as K

S = []


def ok(k, ad):
    S.append(bool(k)); print("TAMAM " if k else "HATA  ", ad)


def h(x): return f"<table><tbody><tr><td><div> {x} </div></td></tr></tbody></table>"


BEYAN = h("Yukarıdaki açıklamalarımızın, Sermaye Piyasası Kurulu'nun yürürlükteki Özel Durumlar Tebliği'nde yer alan esaslara uygun olduğunu beyan ederiz.")
CSS = '<p style="' + "--tw-shadow: 0 0 #000; " * 400 + '">'
FORM = "".join(h(x) for x in ("Yapılan Açıklama Güncelleme mi?", "Hayır (No)", "Bildirim İçeriği", "Pay Alım Satım Bilgileri", "Açıklamalar"))
CUMLE = ("30.12.2026 tarihinde bağlı ortaklığımız MHR GAYRİMENKUL YATIRIM ORTAKLIĞI A.Ş. payları ile ilgili olarak 2,84 TL - 2,95 TL "
         "fiyat aralığından 2.619.293 TL nominal tutarlı pay alış işlemi Şirketimiz tarafından gerçekleştirilmiştir.")
o = K.ozetle(FORM + CSS + CUMLE + "</p>" + h("Pay Alım Satım Bilgileri") + h("İşlem Tarihi") + BEYAN, "MHRGY", "Pay Alım Satım Bildirimi")
ok(o == CUMLE, "pay alim satim: uzun bicim kodunun ardindaki asil cumle bulunur, tablo basligi karismaz")

alim = h("Özet Bilgi") + h("30.12.2026 Tarihli Pay Geri Alım İşlemleri") + h("Söz Konusu Geri Alımın Amacı") + h("Pay sahiplerini korumak.") + \
    h("Ek Açıklamalar") + h("Geri alım programı kapsamında 30.12.2026 tarihinde 17,36 TL - 17,46 TL fiyat aralığından toplam 456.786 adet pay geri alınmıştır. "
                            "Sahip olunan ENERY payları toplamı 443.078.871 adede ulaşmıştır. Kamuoyuna saygıyla duyurulur.") + BEYAN
o = K.ozetle(alim, "ENERY")
ok("456.786 adet" in o and "443.078.871" in o and "saygı" not in o and "beyan" not in o, "geri alim: Ek Aciklamalar kullanilir; saygi ve beyan cumlesi atilir")

ok(K.cumleler("ABC A.Ş. Yönetim Kurulu 1. maddeyi onayladı. Karar 3 No. Tebliğ uyarınca alındı.") ==
   ["ABC A.Ş. Yönetim Kurulu 1. maddeyi onayladı.", "Karar 3 No. Tebliğ uyarınca alındı."], "cumle bolme: A.Ş., 1., No. noktalarinda bolunmez")
ok(K.ozetle(h("Özet Bilgi") + h("Olağan Genel Kurul Çağrısı")) == "Olağan Genel Kurul Çağrısı", "duzyazi yoksa Ozet Bilgi")
ok(K.ozetle(h("Özet Bilgi") + h("Hak Kullanımı"), "", "Hak Kullanımı") == "", "Ozet Bilgi baslikla ayniysa tekrar edilmez")
ok(K.ozetle(FORM) == "" and K.ozetle("") == "", "yalniz form basligi varsa bos (anlamsiz metin yok)")
liste = "<table><tr><td>BORSA KODU</td><td>TEMETTÜ BRÜT ORAN</td><td>NAKİT ÖDEME TARİHİ</td></tr><tr><td>ASELS</td><td>42,76315</td><td>26/11/2026</td></tr><tr><td>BRYAT</td><td>99</td><td>27/11/2026</td></tr></table>"
o = K.ozetle(h("Hak kullanım ödemelerine ait kayıtlar aşağıda yer almaktadır.") + liste, "ASELS")
ok("42,76315" in o and "26/11/2026" in o and "99" not in o, "toplu duyuru: yalniz bu hissenin satiri")
uzun = "Yönetim Kurulumuzca " + "çok uzun bir gerekçe ile " * 60 + "karar alınmıştır."
o = K.ozetle(h("Açıklamalar") + h(uzun))
ok(len(o) <= K.TEK_CUMLE + 6 and o.endswith("(...)"), "asiri uzun cumle kelime sinirinda kesilir ve belirtilir")
ok("company" not in K.ozetle(h("Açıklamalar") + h("Şirketimiz ile üniversite arasında yeni bir iş birliği sözleşmesi imzalanmıştır.") +
                             h("The agreement has been signed between our company and the university.")), "Ingilizce kopya atilir")

# ekrandaki temizleyici (app.py'den AST ile)
agac = ast.parse(open("app.py", encoding="utf-8").read())
f = next(n for n in agac.body if isinstance(n, ast.FunctionDef) and n.name == "_kap_icerik_temizle")
ortam = {"_tarih_tr": lambda x: "/".join(reversed(x.split("-")))}
exec(compile(ast.Module([f], []), "app", "exec"), ortam)
T = ortam["_kap_icerik_temizle"]
ok(T("30.12.2026 tarihinde 2.619.293 TL ve 15.12.2026 gün") == "30/12/2026 tarihinde 2.619.293 TL ve 15/12/2026 gün", "ekran: tarihler cevrilir, tutarlar degismez")
ok(T("Pay Alım Satım Bilgileri </") == "" and T("Özet Bilgi 30 Aralık Yapılan Açıklama Güncelleme mi ? Evet") == "" and T(None) == "", "ekran: eski ham form metni gosterilmez")
ok(T("5*3 $a$") == r"5\*3 \$a\$", "ekran: markdown isaretleri etkisiz")
print(f"\n{sum(S)}/{len(S)} TAMAM"); sys.exit(0 if all(S) else 1)
