"""v2.0.7.443 (1 Aralik 2026, Bahri'nin talebi): Portföyüm tablosunda cok kucuk miktarlar (BTC 0,0024 -> "0,00")
ve buyuk fiyatlar (BTC 4.067.140,000000) sutuna sigmiyor/yanlis gorunuyordu. Iki saf yardimci:
- miktar_tr: en az 2, en cok 8 ondalik; 2'den sonraki gereksiz sondaki sifirlar atilir.
- fiyat_tr: buyukluge gore ondalik (>=1000: 2, >=10: 4, digerleri: 6) - fon fiyatlarinin 6 hanesi korunur.
Turkce bicim: binlik ayraci nokta, ondalik ayraci virgul."""
import math

MIKTAR_EN_AZ = 2
MIKTAR_EN_COK = 8


def _tr(sayi: float, ondalik: int) -> str:
    s = f"{abs(sayi):,.{ondalik}f}".replace(",", "X").replace(".", ",").replace("X", ".")
    return ("-" if sayi < 0 else "") + s


def _sayi(val):
    try:
        f = float(val)
    except (TypeError, ValueError):
        return None
    return None if math.isnan(f) or math.isinf(f) else f


def miktar_tr(val) -> str:
    f = _sayi(val)
    if f is None:
        return ""
    s = _tr(f, MIKTAR_EN_COK)
    tam, _, ond = s.partition(",")
    ond = ond.rstrip("0")
    if len(ond) < MIKTAR_EN_AZ:
        ond = ond.ljust(MIKTAR_EN_AZ, "0")
    if tam in ("0", "-0") and set(ond) == {"0"}:
        tam = "0"
    return f"{tam},{ond}"


def fiyat_ondalik(val) -> int:
    f = _sayi(val)
    if f is None:
        return 2
    a = abs(f)
    if a >= 1000:
        return 2
    if a >= 10:
        return 4
    return 6


def fiyat_tr(val) -> str:
    f = _sayi(val)
    if f is None:
        return ""
    return _tr(f, fiyat_ondalik(f))


# v2.0.7.446 (1 Aralik 2026, Bahri'nin talebi): "USDTRY birimi icin girecegim bir birim bulamadigim icin Adet
# yaziyor ... birim tablosunda bulunamiyorsa elle giris secenegi". Portfoy birim secimi icin saf yardimcilar.
BIRIMLER = ["Adet", "Pay", "Gram", "Lot", "Ons", "Varil", "Ton", "kg", "m²"]
ELLE_GIR = "Elle gir..."
BIRIM_EN_UZUN = 12


def birim_temizle(metin) -> str:
    """Elle girilen birim: bastaki/sondaki bosluk atilir, ic bosluklar teke iner, en fazla 12 karakter;
    HTML/ozel karakter (<>&\"') atilir. Bos kalirsa ''."""
    s = " ".join(str(metin or "").split())
    s = "".join(ch for ch in s if ch not in '<>&"\'')
    return s[:BIRIM_EN_UZUN].strip()


def birim_secenekleri(mevcut=None) -> list:
    """Secim listesi: standart birimler; kayitli/varsayilan birim listede yoksa (orn. 'USD', eski 'Diğer') basa
    eklenir ki duzeltme formu onu 'Adet'e cevirmesin; en sonda 'Elle gir...'."""
    liste = list(BIRIMLER)
    m = birim_temizle(mevcut)
    if m and m not in liste and m != ELLE_GIR:
        liste.insert(0, m)
    return liste + [ELLE_GIR]


def doviz_birimi(ticker) -> str:
    """Doviz kurunun birimi kendi para birimidir: USDTRY -> USD, EURTRY -> EUR. Bulunamazsa ''."""
    t = str(ticker or "").upper().strip()
    if len(t) == 6 and t.endswith("TRY") and t[:3].isalpha():
        return t[:3]
    return ""
