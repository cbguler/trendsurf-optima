# -*- coding: utf-8 -*-
"""v2.0.7.479: db.py ve icinden cagirilan yerel moduller, psycopg2 disinda kurulum isteyen paket import edemez.

init_db her GitHub isinde calisir; pandas gibi bir paket her iste kurulu degildir (25 Aralik 2026: ENAG isi bu yuzden durdu).
init_db govdesindeki her import, yerel modulse onun modul duzeyindeki importlari da izlenerek denetlenir."""
import ast
import os
import sys

KOK = os.path.dirname(os.path.abspath(__file__))
IZINLI = set(sys.stdlib_module_names) | {"psycopg2"}


def importlar(dugumler):
    for d in dugumler:
        if isinstance(d, ast.Import):
            for a in d.names:
                yield a.name.split(".")[0]
        elif isinstance(d, ast.ImportFrom) and d.module:
            yield d.module.split(".")[0]


def modul_duzeyi(agac):
    """Fonksiyon/sinif govdesi disindaki dugumler (import aninda calisanlar)."""
    yigin = list(agac.body)
    while yigin:
        d = yigin.pop()
        yield d
        if not isinstance(d, (ast.FunctionDef, ast.AsyncFunctionDef, ast.ClassDef, ast.Lambda)):
            yigin.extend(ast.iter_child_nodes(d))


def ihlaller(ad, zincir, gorulen):
    if ad in IZINLI:
        return []
    yol = os.path.join(KOK, ad + ".py")
    if not os.path.exists(yol):
        return [" -> ".join(zincir + [ad])]
    if ad in gorulen:
        return []
    gorulen.add(ad)
    agac = ast.parse(open(yol, encoding="utf-8").read())
    return [h for m in importlar(modul_duzeyi(agac)) for h in ihlaller(m, zincir + [ad], gorulen)]


agac = ast.parse(open(os.path.join(KOK, "db.py"), encoding="utf-8").read())
govde = [f for f in agac.body if isinstance(f, ast.FunctionDef) and f.name in ("init_db", "_init_db_bir_kez", "_kilit_imleci")]
assert len(govde) == 3, "init_db fonksiyonlari bulunamadi"
adlar = sorted(set(importlar(d for f in govde for d in ast.walk(f))))
hata = [h for a in adlar for h in ihlaller(a, ["init_db"], set())]
if hata:
    print("BASARISIZ: init_db her iste kurulu olmayan paket istiyor:", hata)
    sys.exit(1)
assert ihlaller("deneme_portfoy", ["init_db"], set()), "denetim calismiyor (pandas'li modul yakalanmali)"
print(f"test_init_db_bagimlilik: gecti (init_db importlari: {', '.join(adlar)})")
