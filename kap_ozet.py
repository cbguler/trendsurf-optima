# -*- coding: utf-8 -*-
"""
kap_ozet.py - TrendSurf Optima
KAP bildiriminin ham HTML'inden 1-3 cumlelik okunur ozet (Bahri'nin istegi, 31 Aralik 2026: "bazilarinin aciklamalari
anlamsiz, iki cumle de olsa bildirimin ozetini icerseler").

ILKE: cumleler bildirimin KENDI metninden SECILIR, yeniden yazilmaz ve yapay zeka kullanilmaz: rakam/tarih uydurulamaz.
  1. Aciklama metni: "Ek Aciklamalar" / "Aciklamalar" basligindan sonraki duzyazi. Kaliplasmis cumleler (saygi, beyan,
     Ingilizce ceviri notu, mevzuat girisi) atilir.
  2. Duzyazi yoksa: formdaki ilk tam cumleler; toplu duyurularda (MKK/Borsa listesi) ilgili hissenin tablo satiri eklenir.
  3. O da yoksa "Ozet Bilgi" satiri (baslikla ayniysa atlanir), yoksa bos metin (anlamsiz form basligi gosterilmez; ekranda baslik ve KAP baglantisi kalir).
Yalniz standart kutuphane kullanir.
"""
import re
from html.parser import HTMLParser

EN_FAZLA = 480          # hedef uzunluk (karakter)
TEK_CUMLE = 900         # tek cumle uzunsa bu sinira kadar kesilmez (Turkcede yuklem sonda: erken kesilen cumle anlamini yitirir)
_BLOK = {"p", "div", "td", "tr", "table", "br", "li", "h1", "h2", "h3", "h4", "ul", "ol"}


class _Satirlar(HTMLParser):
    def __init__(self):
        super().__init__(convert_charrefs=True)
        self.p, self.atla = [], 0
        self.yigin, self.tablolar = [], []          # ic ice tablolar: her tablo = satir listesi, satir = hucre metinleri

    def handle_starttag(self, tag, attrs):
        if tag in ("style", "script"):
            self.atla += 1
        elif tag in _BLOK:
            self.p.append("\n")
        if tag == "table":
            self.yigin.append([])
        elif tag == "tr" and self.yigin:
            self.yigin[-1].append([])
        elif tag in ("td", "th") and self.yigin and self.yigin[-1]:
            self.yigin[-1][-1].append("")

    def handle_endtag(self, tag):
        if tag in ("style", "script"):
            self.atla = max(0, self.atla - 1)
        elif tag in _BLOK:
            self.p.append("\n")
        if tag == "table" and self.yigin:
            self.tablolar.append(self.yigin.pop())

    def handle_data(self, d):
        if not self.atla:
            d = re.sub(r"[\s\u200b\ufeff]+", " ", d)
            self.p.append(d)
            if self.yigin and self.yigin[-1] and self.yigin[-1][-1]:
                self.yigin[-1][-1][-1] += d


def _coz(html: str) -> _Satirlar:
    a = _Satirlar()
    a.feed(html or "")
    a.close()
    return a


def satirlar(html) -> list:
    """Hucre/paragraf basina bir satir; bos satirlar atilir."""
    a = html if isinstance(html, _Satirlar) else _coz(html)
    return [s for s in (re.sub(r"\s+", " ", x).strip() for x in "".join(a.p).split("\n")) if s]


def _kucuk(s: str) -> str:
    return s.replace("İ", "i").replace("I", "ı").lower()


_KUCUK_KELIME = re.compile(r"\b[a-zçğıöşü]{3,}\b.*\b[a-zçğıöşü]{3,}\b")      # duzyazi isareti (sirket unvani / tablo satiri degil)
_LISTE = re.compile(r"(\d{2}/\d{2}/\d{4}.*){3}|\?\s*(HAYIR|EVET)|İlgili Şirketler \[|^\(\*")
_BEYAN = re.compile(r"^(yukarıdaki açıklamalarımızın|we proclaim|we hereby declare|bu bildirim(in)? .*sorumlu)", re.I)
_DUR = {"pay alım satım bilgileri", "eklenen dökümanlar", "eklenen dokümanlar", "ekler", "bildirim içeriği", "işlem tarihi"}
_KALIP = re.compile(            # her uzunlukta atilir
    r"ingilizce (çeviri|tercüme|versiyon)|türkçe (açıklama|versiyon)\w* esas|türkçe ve ingilizce|^\s*\(?in the event|"
    r"^\s*this (statement|is an english)|mkk tarafından (incelendiği|yapılıyor)|içeriğinin mkk|ek:? ?\d+\b.*\.(pdf|docx?|xlsx?)", re.I)
_KISA_KALIP = re.compile(       # yalniz kisa cumlede atilir (uzun cumle bilgi de tasiyabilir)
    r"saygı|bilgilerinize|yatırımcılarımızın|kamuoyunun bilgisine|kamuoyuna duyurulur", re.I)
_INGILIZCE = re.compile(r"\b(the|of|and|with|our|company|has been|within|regarding)\b", re.I)
_TURKCE = re.compile(r"[çğışöüÇĞİŞÖÜ]|\b(ve|ile|bir|olarak|tarihinde|tarihli)\b")
_KISALTMA = re.compile(r"(?:\b(?:A\.Ş|T\.A\.Ş|A\.O|A|Ş|T|Ltd|Şti|San|Tic|No|Dr|Prof|Doç|Av|vb|vs|md|Md|Mah|Cad|Sok|Sk|Blv|Apt|Yön|Inc|Co|S\.p\.A)|\b[A-ZÇĞİÖŞÜ]|\d)\.$")


def cumleler(metin: str) -> list:
    """Turkce metni cumlelere boler; 'A.Ş.', 'No.', '30.12.2026', '1.' gibi noktalarda bolmez."""
    out, bas = [], 0
    for m in re.finditer(r"[.!?;](?=\s+[\"'“(]?[A-ZÇĞİÖŞÜ0-9])", metin):
        parca = metin[bas:m.end()]
        if m.group() == "." and _KISALTMA.search(parca):
            continue
        if m.group() == ";":
            continue
        out.append(parca.strip())
        bas = m.end()
    if metin[bas:].strip():
        out.append(metin[bas:].strip())
    return out


def _ingilizce_mi(s: str) -> bool:
    return len(_INGILIZCE.findall(s)) >= 2 and len(_TURKCE.findall(s)) <= 2


def _duzyazi(satir: list) -> str:
    """'Ek Aciklamalar' (yoksa son 'Aciklamalar') basligindan beyan cumlesine kadar olan metin."""
    yer = [i for i, s in enumerate(satir) if _kucuk(s).rstrip(": ") in ("ek açıklamalar", "açıklamalar", "açıklama")]
    for i in reversed(yer):
        tekil = _kucuk(satir[i]).rstrip(": ") == "açıklama"        # tablolarda sutun basligi da olabilir: yalniz ardisik tam cumleler
        al = []
        for s in satir[i + 1:]:
            if _BEYAN.search(s) or _kucuk(s).rstrip(": ") in _DUR:
                break
            if tekil and not (len(s) >= 40 and re.search(r"[.;:]$", s) and _KUCUK_KELIME.search(s)):
                break
            al.append(s)
        metin = " ".join(x if re.search(r"[.!?:;,]$", x) or len(x) < 25 else x + "." for x in al if not _ingilizce_mi(x))
        if len(metin) >= 40:
            return metin
    return ""


def _kirp(s: str, n: int) -> str:
    if len(s) <= n:
        return s
    k = s.rfind(" ", 0, n)
    return s[:k if k > 0 else n].rstrip(" ,;:") + " (...)"


def _deger(satir: list, etiket: str) -> str:
    for i, s in enumerate(satir[:-1]):
        if _kucuk(s).rstrip(": ") == etiket:
            return satir[i + 1]
    return ""


def _tablo_satiri(tablolar: list, ticker: str) -> str:
    """Toplu duyuruda hissenin satiri: 'Baslik: deger; ...'. Baslik ve satir hucre sayisi ayni degilse kullanilmaz."""
    for t in tablolar:
        for i, satir in enumerate(t):
            hucre = [re.sub(r"\s+", " ", x).strip() for x in satir]
            if i == 0 or len(hucre) < 3 or ticker not in hucre:
                continue
            for bas in reversed(t[:i]):
                bas = [re.sub(r"\s+", " ", x).strip(" *") for x in bas]
                if len(bas) == len(hucre) and sum(bool(re.search(r"\d", x)) for x in bas) <= len(bas) // 2 and all(bas[:2]) \
                        and not any(re.fullmatch(r"[\d.,/]+", x) for x in bas):
                    cift = [f"{b}: {h}" for b, h in zip(bas, hucre) if b and h and h not in ("-", ticker)
                            and not re.match(r"(?i)s[ıi]ra no|isin|k[ıi]ymet|pay ad[ıi]|satışa konu pay|açıklama|değer \(|ihraççı üye", b)]
                    return f"{ticker} - " + "; ".join(cift) + "." if cift else ""
    return ""


def _sec(liste: list, en_fazla: int) -> str:
    sec, uzunluk = [], 0
    for c in liste:
        if _KALIP.search(c) or _LISTE.search(c) or not re.search(r"[a-zçğıöşü]{3}", c) or len(c) < 12 or (len(c) < 110 and _KISA_KALIP.search(c)) or c in sec:
            continue
        if sec and uzunluk + len(c) + 1 > en_fazla:
            break
        sec.append(c)
        uzunluk += len(c) + 1
        if len(sec) == 3:
            break
    return _kirp(" ".join(sec), TEK_CUMLE) if sec else ""


def ozetle(html: str, ticker: str = "", baslik: str = "", en_fazla: int = EN_FAZLA) -> str:
    a = _coz(html)
    satir = satirlar(a)
    toplu = _tablo_satiri(a.tablolar, ticker) if ticker else ""
    metin = _sec(cumleler(_duzyazi(satir)), en_fazla)
    if metin and not toplu:
        return metin
    if not metin:
        tam = []
        for s in satir:
            if _BEYAN.search(s):
                break
            if len(s) >= 50 and s.endswith(".") and _KUCUK_KELIME.search(s) and not _ingilizce_mi(s):
                tam += cumleler(s)
        metin = _sec(tam[:2], en_fazla)
    if metin or toplu:
        return _kirp((metin + " " + toplu).strip(), TEK_CUMLE)
    o = _deger(satir, "özet bilgi")
    ayni = lambda x: re.sub(r"[\W_]+", "", _kucuk(x))
    return _kirp(o, en_fazla) if len(o) >= 8 and not o.rstrip().endswith("?") and ayni(o) != ayni(baslik) else ""
