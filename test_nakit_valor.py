"""v2.0.7.460 - Satis parasinin valoru, kullanilabilir nakit, alim nakit kontrolu. Veritabani yok."""
import datetime as d
import pandas as pd
import portfolio_ledger as L

SONUC = []


def ok(kosul, ad):
    SONUC.append(bool(kosul))
    print(("TAMAM " if kosul else "HATA  ") + ad)


# --- valor gunleri ---
fv = L._fon_valor_tablosu()
ok(len(fv) > 1000, f"fon valor listesi yuklendi ({len(fv)} fon)")
ok(L.satis_valor_gun("BIST", "THYAO") == 2, "BIST T+2")
ok(L.satis_valor_gun("TEFAS", "CVL") == fv.get("CVL", 2), f"CVL listeden: T+{L.satis_valor_gun('TEFAS', 'CVL')}")
ok(L.satis_valor_gun("TEFAS", "YOKBOYLE") == 2, "listede olmayan fon T+2 varsayimi")
ok(L.satis_valor_gun("KRIPTO", "BTC") == 0 and L.satis_valor_gun("DOVIZ", "USDTRY") == 0
   and L.satis_valor_gun("MADEN", "ALTIN_TRY") == 0, "kripto/doviz/maden aninda")

# --- is gunu ---
ok(L.valor_tarihi("2026-12-03", 2) == d.date(2026, 12, 7), "Persembe T+2 -> Pazartesi (hafta sonu atlanir)")
ok(L.valor_tarihi("2026-12-04", 1) == d.date(2026, 12, 7), "Cuma T+1 -> Pazartesi")
ok(L.valor_tarihi("2026-12-03", 0) == d.date(2026, 12, 3), "T+0 ayni gun")
ok(L.valor_tarihi("bozuk", 2) is None, "okunamayan tarih -> None")

# --- bekleyen satislar ---
satis = pd.DataFrame([
    {"Kategori": "BIST", "Ticker": "AAA", "Miktar": 100, "Alış Fiyatı": 10.0, "Satış Fiyatı": 12.0,
     "Satış Tarihi": "2026-12-04", "Komisyon (₺)": 2.0, "Vergi (₺)": 0.0},          # T+2 -> 8 Ara
    {"Kategori": "BIST", "Ticker": "BBB", "Miktar": 10, "Alış Fiyatı": 50.0, "Satış Fiyatı": 40.0,
     "Satış Tarihi": "2026-12-01", "Komisyon (₺)": 0.0, "Vergi (₺)": 0.0},          # T+2 -> 3 Ara (gecti)
    {"Kategori": "KRIPTO", "Ticker": "BTC", "Miktar": 0.001, "Alış Fiyatı": 3e6, "Satış Fiyatı": 3.1e6,
     "Satış Tarihi": "2026-12-05", "Komisyon (₺)": 0.0, "Vergi (₺)": 0.0},          # aninda
])
bek = L.valorde_bekleyen_satislar(satis, bugun=d.date(2026, 12, 5))
ok(list(bek["Ticker"]) == ["AAA"] and bek["Net Hasılat"].iloc[0] == 1198.0
   and bek["Hesaba Geçiş"].iloc[0] == d.date(2026, 12, 8), f"yalniz AAA bekliyor (1.198 TL, 8 Ara): {bek.to_dict('records')}")

# --- get_cash_balance: kullanilabilir = nakit - bekleyen ---
sermaye = pd.DataFrame([{"id": 1, "Tip": "DEPOSIT", "Tutar": 5000.0, "Tarih": "2026-11-01", "Not": ""}])
acik = [{"quantity": 2, "avg_cost": 1000.0}]
import datetime as _dd
orj = _dd.date


class _T(_dd.date):
    @classmethod
    def today(cls): return orj(2026, 12, 5)


_dd.date = _T
try:
    h = L.get_cash_balance(1, portfolio_rows=acik, sales_df=satis, capital_df=sermaye)
finally:
    _dd.date = orj
nakit_beklenen = 5000 - (2000 + 1000 + 500 + 3000) + (1198 + 400 + 3100)
ok(abs(h["nakit_bakiye"] - nakit_beklenen) < 0.01, f"nakit bakiye formulu degismedi: {h['nakit_bakiye']}")
ok(h["valorde_bekleyen"] == 1198.0 and abs(h["kullanilabilir_nakit"] - (nakit_beklenen - 1198)) < 0.01,
   f"kullanilabilir = nakit - bekleyen: {h['kullanilabilir_nakit']} / bekleyen {h['valorde_bekleyen']}")

# --- alim kontrolu ---
k = L.alim_nakit_kontrolu(3000, {"kullanilabilir_nakit": 1000, "valorde_bekleyen": 2500})
ok(k["eksik"] == 2000 and k["sermaye_eksigi"] == 0, f"bekleyen para gelince karsilanir: {k}")
k = L.alim_nakit_kontrolu(5000, {"kullanilabilir_nakit": 1000, "valorde_bekleyen": 2500})
ok(k["eksik"] == 4000 and k["sermaye_eksigi"] == 1500, f"bekleyen gelse de 1.500 eksik: {k}")
k = L.alim_nakit_kontrolu(800, {"kullanilabilir_nakit": 1000, "valorde_bekleyen": 0})
ok(k["eksik"] == 0, "nakit yeterli: soru yok")
k = L.alim_nakit_kontrolu(500, {"kullanilabilir_nakit": -1101.09, "valorde_bekleyen": 0})
ok(k["eksik"] == 1601.09 and k["sermaye_eksigi"] == 1601.09, f"nakit zaten -1.101,09 iken 500 TL alim: gercek eksik 1.601,09 ({k['eksik']})")

print(f"\n{sum(SONUC)}/{len(SONUC)} TAMAM")
assert all(SONUC)
