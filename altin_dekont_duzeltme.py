# -*- coding: utf-8 -*-
"""altin_dekont_duzeltme.py - TrendSurf Optima v2.0.7.470 (6 Aralik 2026)

TEK SEFERLIK, KAYNAKLI duzeltme (Bahri'nin onayi: "uygundur"). Kaynak: Bahri'nin verdigi 16 ING Bank dekontu
(30.01.2025 - 31.07.2026, 'Kiymetli Maden Alis/Satis'). Dekontlarin tamami kontrol edildi:
  * her dekontta kur x gram = TL tutari (kurus duzeyinde),
  * gram bakiyesi hic eksiye dusmuyor ve 31.07.2026'da tam sifira iniyor (acilis 1,14 g = ilk satis).

Sorun: TSO'da 01.04.2026 alisli iki ALTIN_TRY satisi (1,00 g ve 3,51 g, alis 5.470,00 TL) vardi. Dekontlara gore bu
4,51 gram tek bir alis degil; 2025 Eylul'den Mayis 2026'ya birikmis dort alistan geliyor, ayrica Ocak-Subat 2026'daki
dort satis ve 20.07.2026'daki satis TSO'da hic yoktu. Kayitli 5.470 TL fiyati ne gercek maliyet (ilk giren ilk
cikar: ortalama 6.200 TL/gr) ne de 01.04'teki piyasa fiyatiydi (~6.880 TL/gr).

Yontem: iki satiri silip dekontlardan turetilen satis satirlarini (alis lotu + satis dekontu eslesmesi, ILK GIREN ILK
CIKAR - dekontlar hangi lotun satildigini belirtmez; toplam K/Z yonteme bagli degildir) ekler. Fiyat = dekont TL
tutari / dekont grami (sayilarda uydurma yok). Alis tarafindaki kambiyo gider vergisi (BSMV) dahil EDILMEZ.

Guvenlik:
  * Varsayilan KURU CALISMA (hicbir sey yazmaz); yazmak icin DUZELT=1.
  * Yalniz tam olarak su iki satir bulunursa calisir: ALTIN_TRY, alis 2026-04-01 @5470, satis 2026-07-31, miktar
    1,00 ve 3,51 (ayni kullanici). Baska bir durumda HICBIR sey degistirmez (cikis kodu 1).
  * Yazmadan once etkilenen kullanicinin TUM portfolio_sales satirlari yedek dosyasina (JSON) yazilir.
  * Tek islem (transaction): silme + ekleme birlikte uygulanir ya da hic.
  * Idempotent: not alani 'DEKONT-V470' ile baslayan satir varsa 'zaten uygulanmis' deyip cikar.
"""
import datetime as _dt
import json
import os
import sys
from collections import deque

NOT_ISARETI = "DEKONT-V470"
NOT_METNI = NOT_ISARETI + ": ING dekontlari, ilk giren ilk cikar eslestirmesi (v2.0.7.470)"

# (tarih, yon, gram, TL tutari) - ING dekontlarindan. Yalniz acik bakiye olusturan 04.09.2025 sonrasi islemler;
# 2025 Mayis'te bakiye sifirlanmisti (dekont 12.05.2025: 5,95 g satis), bu nedenle oncesi lot eslesmesini etkilemez.
DEKONTLAR = [
    ("2025-09-04", "B", 3.10, 14975.81),
    ("2025-10-11", "B", 2.18, 11976.55),
    ("2026-01-20", "S", 1.87, 12145.78),
    ("2026-01-21", "S", 0.15, 1006.74),
    ("2026-02-05", "S", 0.13, 866.47),
    ("2026-02-20", "S", 0.15, 1043.43),
    ("2026-03-16", "B", 0.91, 6618.73),
    ("2026-05-02", "B", 1.17, 8159.10),
    ("2026-07-20", "S", 0.55, 3256.43),
    ("2026-07-31", "S", 1.00, 6062.28),
    ("2026-07-31", "S", 3.51, 21281.80),
]
TICKER, ESKI_ALIS_TARIHI, ESKI_SATIS_TARIHI, ESKI_ALIS_FIYATI = "ALTIN_TRY", "2026-04-01", "2026-07-31", 5470.0


def fifo_satirlari(dekontlar=DEKONTLAR):
    """Dekontlardan [(miktar, alis_tarihi, alis_fiyati, satis_tarihi, satis_fiyati)] uretir (ilk giren ilk cikar).
    Fiyat = TL tutari / gram. Bakiye eksiye duserse ya da sifirdan farkli kalirsa ValueError."""
    lotlar = deque()
    out = []
    for tarih, yon, gr, tl in sorted(dekontlar, key=lambda x: (x[0], x[1] != "B")):
        fiyat = tl / gr
        if yon == "B":
            lotlar.append([tarih, round(gr, 8), fiyat])
            continue
        kalan = round(gr, 8)
        while kalan > 1e-9:
            if not lotlar:
                raise ValueError(f"{tarih}: satis icin yeterli alis lotu yok")
            lot = lotlar[0]
            al = round(min(lot[1], kalan), 8)
            out.append((al, lot[0], round(lot[2], 6), tarih, round(fiyat, 6)))
            lot[1] = round(lot[1] - al, 8)
            kalan = round(kalan - al, 8)
            if lot[1] <= 1e-9:
                lotlar.popleft()
    if lotlar:
        raise ValueError(f"satilmamis lot kaldi: {list(lotlar)}")
    return out


def beklenen_toplamlar(satirlar):
    maliyet = sum(m * a for m, _, a, _, _ in satirlar)
    hasilat = sum(m * s for m, _, _, _, s in satirlar)
    return round(maliyet, 2), round(hasilat, 2), round(hasilat - maliyet, 2)


def _satir_sozlugu(r):
    return {k: (r[k] if not isinstance(r[k], (_dt.date, _dt.datetime)) else r[k].isoformat()) for k in r.keys()}


def main():
    satirlar = fifo_satirlari()
    m, h, kz = beklenen_toplamlar(satirlar)
    print(f"Dekont turetimi: {len(satirlar)} satir, toplam maliyet {m:,.2f} TL, hasilat {h:,.2f} TL, K/Z {kz:,.2f} TL")
    for s in satirlar:
        print("  %.2f g | alis %s @ %.6f | satis %s @ %.6f | K/Z %.2f" % (s[0], s[1], s[2], s[3], s[4], s[0] * (s[4] - s[2])))
    # kontrol: dekont TL toplamlari
    tl_sat = round(sum(tl for _, y, _, tl in DEKONTLAR if y == "S"), 2)
    tl_al = round(sum(tl for _, y, _, tl in DEKONTLAR if y == "B"), 2)
    assert abs(h - tl_sat) < 0.05 and abs(m - tl_al) < 0.05, f"toplamlar dekontlarla uyusmuyor: {h} / {tl_sat}, {m} / {tl_al}"

    from db import get_conn
    uygula = os.environ.get("DUZELT") == "1"
    conn = get_conn()
    zaten = conn.execute("SELECT COUNT(*) AS n FROM portfolio_sales WHERE note LIKE ?", (NOT_ISARETI + "%",)).fetchone()
    if int(zaten["n"] if hasattr(zaten, "keys") else zaten[0]) > 0:
        print("Zaten uygulanmis (not isaretli satirlar var). Hicbir sey yapilmadi.")
        conn.close()
        return 0

    hedef = conn.execute(
        "SELECT id, user_id, asset_type, ticker, unit_type, quantity, buy_price, buy_date, sell_price, sell_date, "
        "fee_amount, tax_amount, gross_pl, net_pl, note FROM portfolio_sales "
        "WHERE ticker=? AND buy_date=? AND sell_date=? ORDER BY quantity", (TICKER, ESKI_ALIS_TARIHI, ESKI_SATIS_TARIHI)
    ).fetchall()
    hedef = [_satir_sozlugu(r) for r in hedef]
    print("Eslesen eski satirlar:", json.dumps(hedef, ensure_ascii=False, default=str))
    miktarlar = sorted(round(float(r["quantity"]), 2) for r in hedef)
    uygun = (len(hedef) == 2 and miktarlar == [1.0, 3.51] and len({r["user_id"] for r in hedef}) == 1
             and all(abs(float(r["buy_price"]) - ESKI_ALIS_FIYATI) < 0.01 for r in hedef))
    if not uygun:
        print("HATA: beklenen iki satir bulunamadi (ALTIN_TRY, alis 2026-04-01 @5470, satis 2026-07-31, miktar 1,00 ve "
              "3,51). Hicbir sey degistirilmedi.")
        conn.close()
        return 1
    uid = hedef[0]["user_id"]
    eski_m = sum(float(r["quantity"]) * float(r["buy_price"]) for r in hedef)
    eski_h = sum(float(r["quantity"]) * float(r["sell_price"]) for r in hedef)
    print(f"Eski iki satir: maliyet {eski_m:,.2f}, hasilat {eski_h:,.2f}, K/Z {eski_h - eski_m:,.2f}; "
          f"yeni: maliyet {m:,.2f}, hasilat {h:,.2f}, K/Z {kz:,.2f}; nakit farki {(h - m) - (eski_h - eski_m):+,.2f} TL")

    tum = conn.execute("SELECT * FROM portfolio_sales WHERE user_id=? ORDER BY id", (uid,)).fetchall()
    yedek = {"zaman": _dt.datetime.now().isoformat(timespec="seconds"), "user_id": uid,
             "portfolio_sales": [_satir_sozlugu(r) for r in tum]}
    yol = os.environ.get("YEDEK_DOSYA", "portfolio_sales_yedek.json")
    with open(yol, "w", encoding="utf-8") as f:
        json.dump(yedek, f, ensure_ascii=False, indent=1, default=str)
    print(f"Yedek yazildi: {yol} ({len(tum)} satir)")

    if not uygula:
        print("KURU CALISMA: veritabani degistirilmedi. Uygulamak icin DUZELT=1.")
        conn.close()
        return 0

    ornek = hedef[0]
    try:
        for r in hedef:
            conn.execute("DELETE FROM portfolio_sales WHERE id=? AND user_id=?", (r["id"], uid))
        for mik, a_t, a_f, s_t, s_f in satirlar:
            brut = round(mik * (s_f - a_f), 2)
            conn.execute(
                "INSERT INTO portfolio_sales (user_id, asset_type, ticker, unit_type, quantity, buy_price, buy_date, "
                "sell_price, sell_date, fee_pct, tax_pct, fee_amount, tax_amount, gross_pl, net_pl, note) "
                "VALUES (?,?,?,?,?,?,?,?,?,?,?,?,?,?,?,?)",
                (uid, ornek["asset_type"], TICKER, ornek["unit_type"], mik, a_f, a_t, s_f, s_t,
                 0.0, 0.0, 0.0, 0.0, brut, brut, NOT_METNI))
        conn.commit()
    except Exception as e:
        conn.rollback()
        conn.close()
        print("HATA: yazma basarisiz, geri alindi:", e)
        return 1
    son = conn.execute("SELECT COUNT(*) AS n, SUM(net_pl) AS kz FROM portfolio_sales WHERE note LIKE ?",
                       (NOT_ISARETI + "%",)).fetchone()
    n = int(son["n"] if hasattr(son, "keys") else son[0])
    k = float(son["kz"] if hasattr(son, "keys") else son[1])
    conn.close()
    print(f"UYGULANDI: {len(hedef)} eski satir silindi, {n} satir eklendi, toplam net K/Z {k:,.2f} TL")
    return 0 if n == len(satirlar) else 1


if __name__ == "__main__":
    sys.exit(main())
