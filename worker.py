"""
TrendSurf Optima — Veri Motoru v4 (worker.py)
Calistirma: python worker.py
KAP_SLUG_MAP'ten alinan 771 BIST hissesi + tam listeler
"""
import pandas as pd, numpy as np, os, glob, sys, warnings
warnings.filterwarnings("ignore")

CSV_PATH = os.path.join(os.path.dirname(os.path.abspath(__file__)), "optimized_universe.csv")

# ─── 771 BIST (KAP_SLUG_MAP tam listesi) ────────────────────
BIST_TICKERS = [
    "ACSEL","ADEL","ADESE","ADLVY","ADGYO","AFYON","AGHOL","AGESA","AGROT","AAGYO",
    "AHSGY","AHGAZ","AKSFA","AKFK","AKM","AKCVR","AKBNK","AKCNS","AKDFA","AKYHO",
    "AKENR","AKFGY","AKFIS","AKFYE","AKHAN","ATEKS","AKSGY","AKMGY","AKSA","AKSEN",
    "AKGRT","AKSUE","AKTVK","AFB","ALCAR","ALGYO","ALARK","ALBRK","ALCTL","ALFAS",
    "ALJF","ALKIM","ALKA","ALNUS","AYCES","ALTNY","ALKLC","ALVES","ANSGR","AEFES",
    "ANHYT","ASUZU","ANGEN","ANELE","ARCLK","ARDYZ","ARENA","ARFYE","ARMGD","ARSAN",
    "ARSVY","ARTMS","ARZUM","ASGYO","ASELS","ASTOR","ATAGY","ATATR","ATAVK","ATA",
    "ATAKP","AGYO","ATLFA","ATSYH","ATLAS","ATATP","AVOD","AVGYO","AVTUR","AVHOL",
    "AVPGY","AYDEM","AYEN","AYES","AYGAZ","AZTEK","A1CAP","A1YEN","BAGFS","BAHKM",
    "BAKAB","BALAT","BALSU","BNTAS","BANVT","BARMA","BSRFK","BASGZ","BASCM","BEGYO",
    "BTCIM","BSOKE","BYDNR","BAYRK","BERA","BRKT","BRKSN","BESLR","BESTE","BJKAS",
    "BEYAZ","BIENY","BIGTK","BLCYT","BLKOM","BIMAS","BINBN","BIOEN","BRKVY","BRKO",
    "BIGEN","BRLSM","BRMEN","BIZIM","BLUME","BMSTL","BMSCH","BNPPI","BOBET","BORSK",
    "BORLS","BRSAN","BRYAT","BFREN","BOSSA","BRISA","BULGS","BLS","BLSMD","BURCE",
    "BURVA","BRGAN","BUR","BRGFK","BUCIM","BVSAN","BIGCH","CRFSA","CASA","CEMZY",
    "CEOEM","CCOLA","CONSE","COSMO","CRDFA","CVKMD","CWENE","CGCAM","CAGFA","CMSAN",
    "CANTE","CATES","CLEBI","CELHA","CLKMT","CEMAS","CEMTS","CMBTN","CMENT","CIMSA",
    "CUSAN","DVRLK","DYBNK","DAGI","DAPGM","DARDL","DGATE","DCTTR","DGRVK","DMSAS",
    "DENVA","DENGE","DNZEN","DENFA","DNFIN","DZGYO","DERIM","DERHL","DESA","DESPC",
    "DSTKF","DMD","DSYAT","DEVA","DIMES","DNISI","DIRIT","DITAS","DKVRL","DMRGD",
    "DOCO","DOFRB","DOFER","DOHOL","DGNMO","DOGVY","ARASE","DOGUB","DGGYO","DOAS",
    "DFKTR","DOKTA","DURDO","DURKN","DUNYH","DNYVA","DYOBY","EBEBK","ECOGR","ECZYT",
    "EDATA","EDIP","EFOR","EGEEN","EGGUB","EGPRO","EGSER","EPLAS","EGEGY","ECZIP",
    "ECILC","EKER","EKDMR","EKIZ","EKOFA","EKOS","EKSUN","ELITE","EMKEL","EMNIS",
    "EMIRV","EKTVK","DMLKT","EKGYO","EMVAR","EMPAE","ENDAE","ENJSA","ENERY","ENKAI",
    "ENPRA","ENSRI","ERBOS","ERCB","EREGL","ERGLI","KIMMR","ERSU","ESCAR","ESCOM",
    "ESEN","ETILR","EUKYO","EUYO","ETYAT","EUHOL","TEZOL","EUREN","EUPWR","EYGYO",
    "FADE","FMIZP","FENER","FBB","FBBNK","FKPET","FLAP","FONET","FROTO","FORMT",
    "FRMPL","FORTE","FRIGO","FZLGY","GWIND","GSRAY","GARFA","GARFL","GRNYO","GATEG",
    "GEDIK","GEDZA","GLCVY","GENIL","GENTS","GENKM","GEREL","GZNMI","GIPTA","GMTAS",
    "GESAN","GLB","GLBMD","GLYHO","GGBVK","GSIPD","GOODY","GOKNR","GOLTS","GOZDE",
    "GRTHO","GSDDE","GSDHO","GUBRF","GLRYH","GLRMK","GUNDG","GRSEL","GYVAR","SAHOL",
    "HALKF","HLGYO","HLVKS","HALKI","HLY","HRKET","HATEK","HATSN","HAYVK","HDFFL",
    "HDFGS","HEDEF","HDFVK","HDFYB","HYB","HEKTS","HKTM","HTTBT","HOROZ","HUBVC",
    "HUNER","HUZFA","HURGZ","ENTRA","ICB","ICBCT","ICUGS","INGRM","INVEO","IAZ",
    "INVAZ","INVES","ISKPL","IEYHO","IDGYO","IHEVA","IHLGM","IHGZT","IHAAS","IHLAS",
    "IHYAY","IMASM","INDES","INFO","IYF","INTEK","INTEM","ISDMR","ISTFK","ISTVY",
    "ISFAK","ISFIN","ISGYO","ISGSY","ISMEN","IYM","ISYAT","ISBIR","ISSEN","IZINV",
    "IZENR","IZMDC","IZFAS","JANTS","KFEIN","KLKIM","KLSER","KLVKS","KLYPV","KPTGY",
    "KAPLM","KRDMA","KRDMB","KRDMD","KAREL","KARSN","KRTEK","KARTN","KATVK","KTLEV",
    "KATMR","KFILO","KAYSE","KNTFA","KENT","KRVGD","KERVN","TCKRC","KZBGY","KLGYO",
    "KLRHO","KMPUR","KLMSN","KCAER","KOCFN","KCHOL","KOCMT","KSFIN","KLSYN","KNFRT",
    "KONTR","KONYA","KONKA","KGYO","KORDS","KRPLS","KORTS","KOTON","KOPOL","KRGYO",
    "KRSTL","KRONT","KTKVK","KTSVK","KSTUR","KUVVA","KUYAS","KBORU","KZGYO","KUTPO",
    "KTSKR","LIDER","LIDFA","LILAK","LMKDC","LINK","LOGO","LKMNH","LRSHO","LXGYO",
    "LUKSK","LYDHO","LYDYE","MACKO","MAKIM","MAKTK","MANAS","MRBAS","MRS","MAGEN",
    "MRMAG","MARKA","MARMR","MAALT","MRSHL","MRGYO","MARTI","MTRKS","MAVI","MZHLD",
    "MDIAZ","MEDTR","MEGMT","MEGAP","MEKAG","MEKMD","MSA","MNDRS","MEPET","MERCN",
    "MRBKF","MBFTR","MERIT","MERKO","METEN","METRO","MTRYO","MCARD","MEYSU","MHRGY",
    "MIATK","MDASM","MDS","MGROS","MILKS","MINTF","MSGYO","MSY","MSYBN","MPARK",
    "MMCAS","MNGFA","MOBTL","MOGAN","MNDTR","MOPAS","EGEPO","NATEN","NTHOL","NETAS",
    "NETCD","NIBAS","NUHCM","NUGYO","NURVK","NRBNK","NYB","OBAMS","OBASE","ODAS",
    "ODINE","OFSYM","ONCSM","ONRYT","OPET","ORCAY","ORFIN","ORGE","ORMA","OSVKS",
    "OMD","OSMEN","OSTIM","OTKAR","OTOKC","OTOSR","OTTO","OYAKC","OYA","OYYAT",
    "OYAYO","OYLUM","OZKGY","OZATD","OZGYO","OZRDN","OZSUB","OZYSR","PAMEL","PNLSN",
    "PAGYO","PAPIL","PRFFK","PRDGS","PRKME","PARSN","PBT","PBTR","PASEU","PSGYO",
    "PAHOL","PATEK","PCILT","PGSUS","PEKGY","PENGD","PENTA","PSDTC","PETKM","PKENT",
    "PETUN","PINSU","PNSUT","PKART","PLTUR","POLHO","POLTK","PRZMA","QFINF","QYATB",
    "YBQ","QYHOL","FIN","QNBTR","QNBFF","QNBFK","QNBVK","QUAGR","QUFIN","RNPOL",
    "RALYH","RAYSG","REEDR","RYGYO","RYSAS","RODRG","RGYAS","RTALB","RUBNS","RUZYE",
    "SAFKR","SANEL","SNICA","SANFM","SANKO","SAMAT","SARKY","SASA","SVGYO","SAYAS",
    "SDTTR","SEGMN","SEKUR","SELEC","SELVA","SERNT","SRVGY","SEYKM","SILVR","SNGYO",
    "SKYLP","SMRTG","SMART","SODSN","SOKE","SKTAS","SONME","SNPAM","SUMAS","SUNTK",
    "SURGY","SUWEN","SMRFA","SMRVA","SEKFK","SEGYO","SKY","SKYMD","SEK","SKBNK",
    "SOKM","TABGD","TAC","TCRYT","TAMFA","TNZTP","TARKM","TATGD","TATEN","TAVHL",
    "DRPHN","TEBFA","TEKTU","TKFEN","TKNSA","TMPOL","TRFFA","TRHOL","TEVKS","TAE",
    "TRBNK","TERA","TRA","TEHOL","TFNVK","TGSAS","TIMUR","TRYKI","TOASO","TRGYO",
    "TRMET","TRENJ","TLMAN","TSPOR","TDGYO","TRMEN","TVM","TSGYO","TUCLK","TUKAS",
    "TRCAS","TUREX","MARBL","TRKFN","TRILC","TCELL","TRKNT","TMSN","TUPRS","TRALT",
    "THYAO","PRKAB","TTKOM","TTRAK","TBORG","TURGG","GARAN","TGB","HALKB","THL",
    "EXIMB","THR","ISATR","ISBTR","ISCTR","ISKUR","TIB","KLN","KLNMA","TSK",
    "TSKB","TURSG","SISE","TVB","VAKBN","TV8TV","UFUK","ULAS","ULUFA","ULUSE",
    "ULUUN","UMPAS","USAK","UCAYM","ULKER","UNLU","VAKFA","VAKFN","VKGYO","VKFYO",
    "VAKVK","VAKKO","VANGD","VBTYZ","VDFLO","VRGYO","VERUS","VERTU","VESBE","VESTL",
    "VKING","VSNMD","VDFAS","YKFKT","YKFIN","YKR","YKYAT","YKB","YKBNK","YAPRK",
    "YATAS","YATVK","YYLGD","YAYLA","YGGYO","YEOTK","YYAPI","YESIL","YBTAS","YIGIT",
    "YONGA","YKSLN","YUNSA","ZGYO","ZEDUR","ZERGY","ZRGYO","ZKBVK","ZKBVR","ZOREN",
    "BINHO",
]
BIST_TICKERS = list(dict.fromkeys(BIST_TICKERS))  # dedup -> 771

# ─── v2.0.4.5: Dinamik BIST Evreni (Parca B - Yaklasan Halka Arzlar) ────────
# Amac: Bir sirket SPK onayindan gecip fiilen BIST'te islem gormeye
# basladiginda (XHARZ - BIST Halka Arz Endeksi'ne dustugunde), yukaridaki
# SABIT 771 listeye MANUEL ekleme yapmadan otomatik olarak worker'in izledigi
# evrene katilmasi. Kalicilik icin Supabase'de bist_universe_dynamic tablosu
# kullanilir: bir kez tespit edilen ticker, tum gelecek calismalarda buradan
# otomatik yuklenir.
#
# Guvenlik prensibi: Bu blok WORKER'IN CALISMASINI ASLA ENGELLEMEMELI. Supabase
# erisilemezse, SUPABASE_DB_URL tanimli degilse, KAP/halka_arz_client hata
# verirse -> sessizce bos liste donup statik 771 listeyle devam edilir.

def _ensure_dynamic_universe_table(conn):
    """Tablo yoksa olustur + RLS ac (policy tanimlanmadigi icin sadece
    service_role/postgres baglantisi erisebilir - v2.0.2 guvenlik
    sertlestirmesiyle tutarli, anon/authenticated icin erisim YOK)."""
    try:
        conn.execute("""
            CREATE TABLE IF NOT EXISTS bist_universe_dynamic (
                ticker        TEXT PRIMARY KEY,
                company_name  TEXT,
                added_at      TIMESTAMP NOT NULL DEFAULT CURRENT_TIMESTAMP,
                source        TEXT DEFAULT 'XHARZ_auto'
            )
        """)
        conn.execute("ALTER TABLE bist_universe_dynamic ENABLE ROW LEVEL SECURITY")
        conn.commit()
    except Exception as e:
        print(f"[dinamik-evren] tablo/RLS kurulumu atlandi (hata, muhtemelen zaten var): {e}")


def _load_dynamic_bist_universe() -> list:
    """Supabase'deki bist_universe_dynamic tablosundan onceki calismalarda
    tespit edilmis (XHARZ mezunu) ticker'lari yukler. Hata durumunda
    SESSIZCE bos liste doner."""
    try:
        from db import get_conn
        conn = get_conn()
        _ensure_dynamic_universe_table(conn)
        rows = conn.execute("SELECT ticker, company_name, source FROM bist_universe_dynamic").fetchall()
        tickers = [str(r["ticker"]).strip().upper() for r in rows if r.get("ticker")]
        # v2.0.7.374: KAP listesinden eklenenlerin resmi unvani (yfinance'e dusmeden) isim olarak kullanilir
        for r in rows:
            if r.get("ticker") and str(r.get("source") or "") == "KAP_BIST_auto" and r.get("company_name"):
                _KAP_AD_HARITASI[str(r["ticker"]).strip().upper()] = str(r["company_name"]).strip()
        conn.close()
        if tickers:
            print(f"[dinamik-evren] Supabase'den {len(tickers)} dinamik BIST ticker yuklendi: {tickers}")
        return tickers
    except Exception as e:
        print(f"[dinamik-evren] Supabase'den yukleme atlandi (hata): {e}")
        return []


# v2.0.7.374 (8 Ekim 2026, Bahri'nin bulgusu): KAP'in resmi "BIST sirketleri" listesinde olup evrende
# olmayan hisseler (CITAS, EKIM, GOLDA, KPEKS, ORZAX, ALBTN, KARCL, MASFN, QUICK, TKNKA ...) icin KAP
# bildirimi (VBTS, geri alim vb.) vardi ama uygulamada gosterilecek satir yoktu. XHARZ yolu bunlari
# kacirmisti (endeksten cikmis / endekse hic girmemis olabilirler). Kok cozum: evreni KAP'in kendi
# listesiyle her calismada tamamla. ISIM: KAP unvani ticker -> unvan haritasinda tutulur.
_KAP_AD_HARITASI = {}


def _fiyati_olanlar(tickers: list) -> set:
    """yfinance ile (son 3 ay) kapanisi olan kodlar. Fiyati olmayan KAP kayitlari (fon/borc araci
    ihraccisi vb. - hisse degil) evrene ALINMAZ. Hata -> bos set (hicbir sey eklenmez, sonraki
    calismada tekrar denenir)."""
    if not tickers:
        return set()
    try:
        import yfinance as yf
        raw = yf.download([f"{t}.IS" for t in tickers], period="3mo", progress=False,
                          auto_adjust=True, group_by="ticker")
        ok = set()
        for t in tickers:
            try:
                sub = raw[f"{t}.IS"] if len(tickers) > 1 else raw
                col = sub["Close"].dropna()
                if hasattr(col, "squeeze"):
                    col = col.squeeze()
                if len(col) and float(col.iloc[-1]) > 0:
                    ok.add(t)
            except Exception:
                continue
        return ok
    except Exception as e:
        print(f"[kap-evren] fiyat kontrolu basarisiz (bu calismada ekleme yapilmadi): {e}")
        return set()


def _kap_listesinden_evreni_tamamla(existing_tickers: list) -> list:
    """KAP BIST sirket listesinde olup `existing_tickers`ta olmayan VE fiyati olan hisseleri
    bist_universe_dynamic'e (source='KAP_BIST_auto') kaydeder, bu calismanin evrenine ekler.
    Kapsam disi: baska kategoriyle kod cakisanlar (log'a yazilir), fiyati olmayanlar (hisse degil).
    Hata durumunda SESSIZCE [] doner - worker ASLA durmaz."""
    try:
        import kap_evren
        kap = kap_evren.kap_bist_listesini_cek()
        diger = set()
        try:
            diger |= {t.upper() for t, _ in _kripto_evren_al()}
            diger |= {t.upper() for t, _ in DOVIZ}
            diger |= {t.upper() for t, _ in MADEN}
        except Exception:
            pass
        try:
            from tefas_client import load_excel_all
            _dft = load_excel_all(os.getcwd())
            if not _dft.empty and "Ticker" in _dft.columns:
                diger |= {t.upper() for t in _dft["Ticker"].dropna().astype(str)}
        except Exception as _te:
            print(f"[kap-evren] TEFAS kod listesi alinamadi, cakisma kontrolu eksik: {_te}")
        adaylar, cakisan = kap_evren.eksik_adaylar(kap, existing_tickers, diger)
        if cakisan:
            print(f"[kap-evren] UYARI: {cakisan} kodlari baska kategorilerle cakistigi icin "
                  f"BIST evrenine EKLENMEDI - manuel kontrol gerekebilir")
        if not adaylar:
            print(f"[kap-evren] KAP listesi ({len(kap)} satir) ile evren uyumlu, eklenecek yok.")
            return []
        fiyatli = _fiyati_olanlar([a["ticker"] for a in adaylar])
        eklenecek = [a for a in adaylar if a["ticker"] in fiyatli]
        atlanan = [a["ticker"] for a in adaylar if a["ticker"] not in fiyatli]
        if atlanan:
            print(f"[kap-evren] fiyati olmadigi icin EKLENMEDI ({len(atlanan)}): {atlanan}")
        if not eklenecek:
            return []
        from db import get_conn
        conn = get_conn()
        _ensure_dynamic_universe_table(conn)
        kayitli = []
        for a in eklenecek:
            try:
                conn.execute(
                    "INSERT INTO bist_universe_dynamic (ticker, company_name, source) "
                    "VALUES (?,?,?) ON CONFLICT DO NOTHING",
                    (a["ticker"], a["ad"], "KAP_BIST_auto"))
                kayitli.append(a["ticker"])
                _KAP_AD_HARITASI[a["ticker"]] = a["ad"]
            except Exception as e:
                print(f"[kap-evren] {a['ticker']} kaydi basarisiz (atlandi): {e}")
        conn.commit()
        conn.close()
        print(f"[kap-evren] KAP listesinden evrene EKLENDI ({len(kayitli)}): {kayitli}")
        return kayitli
    except Exception as e:
        print(f"[kap-evren] KAP listesinden evren tamamlama atlandi (hata): {e}")
        return []


def _detect_and_register_new_bist_listings(existing_tickers: list) -> list:
    """halka_arz_client.fetch_ipo_list() ile XHARZ (BIST Halka Arz Endeksi)
    uyelerini ceker - bunlar zaten borsada islem gormeye baslamis (mezun
    olmus) sirketlerdir. existing_tickers'ta OLMAYANLARI yeni mezun sayar,
    Supabase'e kalici kaydeder VE bu calismanin listesine ekler ki ayni gun
    fiyat/skor alabilsinler. Hata durumunda SESSIZCE bos liste doner."""
    try:
        from halka_arz_client import fetch_ipo_list
        df_ipo = fetch_ipo_list()
        if df_ipo.empty or "Ticker" not in df_ipo.columns:
            return []

        # v2.0.4.6: Diger kategorilerin (KRIPTO/DOVIZ/MADEN) ticker kodlariyla
        # CAKISMA KORUMASI. Bugun "LINK" kodu hem BIST'te (Link Bilgisayar
        # Sistemleri) hem KRIPTO'da (Chainlink) aynı anda kullanildigi tespit
        # edildi - worker'in son adimindaki drop_duplicates(keep="last") BIST
        # hissesini sessizce siliyordu (KRIPTO daha sonra islendigi icin
        # kazaniyor). O collision ayrica giderildi (KRIPTO->CLINK), ama
        # GELECEKTE yeni bir BIST mezunu tesaduf yoluyla baska bir kategorinin
        # kodu ile ayni olursa (orn. yeni bir sirket "SOL" veya "TON" ticker'i
        # ile borsaya girerse) ayni sessiz veri kaybi tekrar olusabilir. Bunu
        # onlemek icin: cakisan kod tespit edilirse BIST tarafina ALINMAZ,
        # log'a acikca yazilir - boylece fark edilmeden veri kaybi olmaz.
        other_cat_codes = set()
        try:
            other_cat_codes |= {t.upper() for t, _ in _kripto_evren_al()}
            other_cat_codes |= {t.upper() for t, _ in DOVIZ}
            other_cat_codes |= {t.upper() for t, _ in MADEN}
        except Exception:
            pass

        existing_set = set(t.upper() for t in existing_tickers)
        new_rows = []
        skipped_collisions = []
        for _, row in df_ipo.iterrows():
            t = str(row.get("Ticker", "")).strip().upper()
            if not t or len(t) < 2 or len(t) > 8 or not t.isalnum():
                continue
            if t in existing_set:
                continue
            if t in other_cat_codes:
                skipped_collisions.append(t)
                continue
            existing_set.add(t)  # ayni calismada tekrar eklenmesin
            new_rows.append({
                "ticker": t,
                "company_name": str(row.get("Şirket", ""))[:200],
            })

        if skipped_collisions:
            print(f"[dinamik-evren] UYARI: {skipped_collisions} kodlari baska "
                  f"kategorilerle (KRIPTO/DOVIZ/MADEN) cakistigi icin BIST "
                  f"evrenine EKLENMEDI - manuel kontrol gerekebilir")

        if not new_rows:
            return []

        from db import get_conn
        conn = get_conn()
        _ensure_dynamic_universe_table(conn)
        for r in new_rows:
            try:
                conn.execute(
                    "INSERT INTO bist_universe_dynamic (ticker, company_name, source) "
                    "VALUES (?,?,?) ON CONFLICT DO NOTHING",
                    (r["ticker"], r["company_name"], "XHARZ_auto")
                )
            except Exception as e:
                print(f"[dinamik-evren] {r['ticker']} kaydi basarisiz (atlandi): {e}")
        conn.commit()
        conn.close()

        new_tickers = [r["ticker"] for r in new_rows]
        print(f"[dinamik-evren] YENI BIST mezunu(lar) tespit edildi ve kaydedildi: {new_tickers}")
        return new_tickers
    except Exception as e:
        print(f"[dinamik-evren] yeni mezun tespiti atlandi (hata): {e}")
        return []

# ─── Kripto (dinamik - tum BtcTurk TRY pariteleri) ────────────
# v2.0.7.39 - 20'DEN 185+'E GENISLEME (Bahri'nin talebi): Onceki statik
# 20 kriptoluk liste terk edildi. Zaten TUM kripto verisi (fiyat/RSI/
# Ret1M/Vol) dogrudan BtcTurk'ten (bp.Crypto(...).history()) geliyordu -
# yfinance sadece detay sayfasindaki opsiyonel zengin grafik icin
# kullaniliyor (bulunamazsa zaten "gecmis veri yuklenemedi" ile duzgunce
# es geciyor). Yani BtcTurk'un sundugu HER TRY paritesini otomatik
# eklemek, elle liste yazmaktan cok daha guvenilir VE surdurulebilir:
# BtcTurk yeni parite ekledikce/kaldirdikca sistem kendini otomatik
# gunceller, "BNB/ICP'de TRY yok" gibi kesifleri bir daha elle
# yapmamiza gerek kalmaz - artik olmayan parite zaten listede hic
# gorunmez.
#
# COLLISION KORUMASI: LINK (Chainlink) ile BIST'teki "LINK" (Link
# Bilgisayar) arasindaki cakisma nasil "CLINK" onekiyle cozuldüyse,
# 185 pariteye genislerken BENZER cakismalar da otomatik tespit edilip
# ayni yontemle (once "C" harfi eklenerek) cozulur - manuel mudahale
# gerekmez.
#
# FAIL-SAFE: Canli cekim basarisiz olursa (Actions'ta gecici bir ag
# sorunu), eski statik liste YEDEK olarak devreye girer - kripto
# sayfasi hicbir zaman tamamen bos kalmaz.
_KRIPTO_STATIK_YEDEK = [
    ("BTC","BTC-USD"),("ETH","ETH-USD"),("SOL","SOL-USD"),
    ("ADA","ADA-USD"),("XRP","XRP-USD"),("DOGE","DOGE-USD"),("DOT","DOT-USD"),
    ("AVAX","AVAX-USD"),("CLINK","LINK-USD"),("LTC","LTC-USD"),("ATOM","ATOM-USD"),
    ("TRX","TRX-USD"),("NEAR","NEAR-USD"),
    ("OP","OP-USD"),("INJ","INJ-USD"),("SUI","SUI20947-USD"),("TON","TON11419-USD"),
]


def _kripto_evrenini_olustur():
    """BtcTurk'teki TUM TRY paritelerini canli ceker, BIST ile cakisanlari
    'C' onekiyle yeniden adlandirir (CLINK ornegindeki gibi), (ticker,
    yfinance_sembolu) ciftleri listesi doner. Basarisiz olursa yedek
    statik listeye duser. Ayrica _KRIPTO_BP_PARITE_MAP global sozlugunu
    doldurur - ticker -> gercek BtcTurk parite kodu (yeniden adlandirilan
    TUM ticker'lar icin, sadece CLINK degil)."""
    global _KRIPTO_BP_PARITE_MAP
    try:
        import borsapy as bp
        pairs = bp.crypto_pairs("TRY")  # ['BTCTRY','ETHTRY',...]
        if not pairs:
            raise ValueError("bos parite listesi dondu")
        bist_set = {t.upper() for t in BIST_TICKERS}
        # v2.0.7.334 (2 Ekim 2026, Bahri'nin bulgusu - FIL: hem Filecoin
        # hem "FİBA PORTFÖY PARA PİYASASI (TL) FONU" ayni ticker kodunu
        # tasiyordu, Butce Optimizasyonu'nda ikisinin fiyati/skoru
        # birbirine karisiyordu): Bu fonksiyon SADECE BIST ile cakismayi
        # kontrol ediyordu - koddaki bir yorumun ("worker.py'de de TEFAS-
        # farkindalikli yeniden adlandirma eklendi") iddia ettigi TEFAS
        # kontrolu ASLINDA HIC YAPILMIYORDU (GRT/v2.0.7.265'te sadece
        # app.py'deki birlestirme anahtari duzeltilmisti, kaynaktaki
        # yeniden adlandirma hic eklenmemis). TEFAS'in ~1300+ fon kodu,
        # BIST'in 770 hissesinden cok daha fazla kisa/3-5 harfli kod
        # icerdigi icin kripto sembolleriyle cakisma ihtimali de cok daha
        # yuksek - simdi TEFAS fon kodlari da ayni "C" onekiyle yeniden
        # adlandirma kontrolune dahil edildi.
        try:
            from tefas_client import load_excel_all
            _df_tefas_kod = load_excel_all(os.getcwd())
            tefas_set = ({t.upper() for t in _df_tefas_kod["Ticker"].dropna().astype(str)}
                         if not _df_tefas_kod.empty and "Ticker" in _df_tefas_kod.columns
                         else set())
        except Exception as _tefas_kod_err:
            print(f"[kripto-evren] TEFAS kod listesi alinamadi, cakisma kontrolu "
                  f"sadece BIST ile yapilacak: {_tefas_kod_err}")
            tefas_set = set()
        carpisan_set = bist_set | tefas_set
        sonuc = []
        yeniden_adlandirilan = []
        for pair in pairs:
            base = pair[:-3] if pair.upper().endswith("TRY") else pair
            base = base.upper().strip()
            if not base:
                continue
            ticker = base
            if base in carpisan_set:
                # v2.0.4.6'daki LINK->CLINK cozumuyle AYNI yontem
                ticker = f"C{base}"
                _kaynak = ("BIST" if base in bist_set else "") + \
                          ("+TEFAS" if base in bist_set and base in tefas_set else
                           "TEFAS" if base in tefas_set else "")
                yeniden_adlandirilan.append(f"{base}->{ticker} ({_kaynak})")
            _KRIPTO_BP_PARITE_MAP[ticker] = f"{base}TRY"
            yf_sym = f"{base}-USD"  # yfinance icin tahmini sembol (detay
                                     # sayfasi opsiyonel grafik icin - bulunamazsa
                                     # zaten zarifce es geciliyor)
            sonuc.append((ticker, yf_sym))
        if yeniden_adlandirilan:
            print(f"[kripto-evren] Baska kategorilerle cakisan {len(yeniden_adlandirilan)} "
                  f"kripto yeniden adlandirildi: {yeniden_adlandirilan}")
        print(f"[kripto-evren] BtcTurk'ten {len(sonuc)} TRY paritesi canli cekildi.")
        return sonuc
    except Exception as e:
        print(f"[kripto-evren] Canli cekim basarisiz ({type(e).__name__}: {e}) - "
              f"yedek statik listeye (16 varlik) dusuluyor.")
        _KRIPTO_BP_PARITE_MAP = {"CLINK": "LINKTRY"}
        return _KRIPTO_STATIK_YEDEK


_KRIPTO_BP_PARITE_MAP = {}   # ticker -> gercek BtcTurk parite kodu (rename edilenler icin)
# v2.0.7.166 (Bahri'nin bulgusu, 20 Ağustos 2026 — TEFAS akşam
# güncellemesi logunda beklenmedik bir "[kripto-evren] Canli cekim
# basarisiz (ModuleNotFoundError: No module named 'borsapy')" satırı
# görülmesi): KÖK NEDEN: `KRIPTO = _kripto_evrenini_olustur()` MODÜL
# SEVİYESİNDE (fonksiyon dışında) çağrılıyordu - yani worker.py'nin
# SADECE `load_tefas()` fonksiyonu için import edildiği yerlerde bile
# (ör. update_tefas_evening.py) Python bu satırı OTOMATIK OLARAK
# çalıştırıyor, gereksiz bir canlı BtcTurk/borsapy denemesi yapıyordu.
# update_tefas_evening.py ortamına borsapy hiç kurulmadığı için bu
# HER ZAMAN başarısız oluyordu (zararsız - yedek listeye düşüyordu -
# ama gereksiz zaman/log kirliliği yaratıyordu, artık günde 7 kez
# tekrarlandığı için daha da göze batar hale geldi).
# ÇÖZÜM: KRIPTO artık TEMBEL (lazy) - modül import edildiğinde DEĞİL,
# gerçekten ihtiyaç duyulduğu ANDA (worker.py'nin kendi tam çalışması
# içinde) hesaplanıyor. `load_tefas()` KRIPTO'ya hiç dokunmadığı için
# update_tefas_evening.py artık borsapy'yi hiç denemeyecek.
KRIPTO = None


def _kripto_evren_al():
    """KRIPTO'yu İLK GERÇEK KULLANIMDA hesaplar ve modül değişkenine
    yazar (bir daha hesaplamaz - sonraki çağrılar önbellekten döner).
    Bare `KRIPTO` yerine worker.py İÇİNDE HER YERDE bunu çağır."""
    global KRIPTO
    if KRIPTO is None:
        KRIPTO = _kripto_evrenini_olustur()
    return KRIPTO

# POL yfinance'de cevap vermezse MATIC-USD ile dene

# ─── 11 Maden / Emtia (v2.0.7.76: Paladyum kaldirildi - Truncgil'den
# anlik fiyat gelse de RSI/Ret1M icin hicbir kaynakta (canlidoviz'de
# slug yok, Harem/doviz.com arsivi 401 ile kapali) gecmis veri
# bulunamadigi icin Bahri'nin talebiyle sistemden tamamen cikarildi) ──
MADEN = [
    ("ALTIN_TRY","GC=F"),("GUMUS_TRY","SI=F"),
    ("PLATIN_TRY","PL=F"),
    # v2.0.7.43 - GENISLEME (Bahri'nin talebi): Truncgil'in ayni yanitinda
    # zaten yapilandirilmis olarak duran 9 ek altin/gumus turu. Bunlarin
    # HICBIRINDE yfinance karsiligi yok (Turkiye'ye ozgu urunler - ceyrek/
    # yarim/tam altin sikkeler, 14/18 ayar, bilezik vb.) - bu yuzden
    # yf sembolu olarak gercekte VAR OLMAYAN, benzersiz bir yer tutucu
    # kullanilir ve _MADEN_SENTETIK_CEVRIM_YASAK'a eklenir: Platin'deki
    # gibi SADECE Truncgil/Bigpara'nin gercek TL fiyati kullanilir,
    # hicbir sentetik USD->TL cevrimi denenmez.
    ("GRAM_HAS_ALTIN","NOYF_GRAMHAS"),("AYAR14_ALTIN","NOYF_AYAR14"),
    ("AYAR18_ALTIN","NOYF_AYAR18"),("BILEZIK22_ALTIN","NOYF_BILEZIK22"),
    ("IKIBUCUK_ALTIN","NOYF_IKIBUCUK"),("BESLI_ALTIN","NOYF_BESLI"),
    ("GREMSE_ALTIN","NOYF_GREMSE"),("RESAT_ALTIN","NOYF_RESAT"),
    ("HAMIT_ALTIN","NOYF_HAMIT"),
]
# v2.0.4.55/56: Platin ve Paladyum GERI EKLENDI - arastirma sonucu
# Akbank/Papara/doviz.com uzerinden gercek, gram bazli Turkiye TL
# piyasalari oldugu dogrulandi (Bigpara'da yoktu ama doviz.com'da var).
# Bu iki varlik icin bigpara_client.py artik doviz.com'u kullaniyor.
# KRITIK: Bu ikisi icin asagidaki dongude yfinance USD*kur donusum
# YOLU (Kademe 2) BILEREK ATLANIYOR - Bahri'nin acik ilkesi geregi
# ("ABD piyasasi fiyatini TL'ye cevirmek, Turkiye piyasasinda gecerli
# oldugunu varsaymak kadar mantiksiz olamaz"), sadece dogrudan Turkiye
# kaynagi (Kademe 1) veya onceki CSV degeri (Kademe 3) kullanilir -
# hicbir sekilde sentetik cevrim yapilmaz.
_MADEN_SENTETIK_CEVRIM_YASAK = {
    "PL=F",
    "NOYF_GRAMHAS", "NOYF_AYAR14", "NOYF_AYAR18", "NOYF_BILEZIK22",
    "NOYF_IKIBUCUK", "NOYF_BESLI", "NOYF_GREMSE", "NOYF_RESAT", "NOYF_HAMIT",
}

# ─── Döviz (12 ana + 51 Truncgil genisletmesi) ───────────────
DOVIZ = [
    ("USDTRY","USDTRY=X"),("EURTRY","EURTRY=X"),("GBPTRY","GBPTRY=X"),
    ("JPYTRY","JPYTRY=X"),("CHFTRY","CHFTRY=X"),("AUDTRY","AUDTRY=X"),
    ("CADTRY","CADTRY=X"),("NZDTRY","NZDTRY=X"),("NOKTRY","NOKTRY=X"),
    ("SEKTRY","SEKTRY=X"),("DKKTRY","DKKTRY=X"),("CNYTRY","CNYTRY=X"),
]
# v2.0.7.43 - GENISLEME (Bahri'nin talebi): Truncgil'in ayni yanitinda
# ~51 EK doviz kodu var (RUB, AED, KWD, ZAR, ... vb.). Bunlarin coğunun
# yfinance'de guvenilir "XXXTRY=X" karsiligi YOK (Yahoo cogunlukla
# majör pariteleri kapsiyor) - bu yuzden asagidaki dongude bu kodlar
# icin ONCE Truncgil (guvenilir gercek TL fiyati) denenir, RSI/Ret1M/Vol
# icin yfinance best-effort denenir (bulunamazsa MADEN'deki Bigpara-
# kaynakli varliklar gibi notr degerlerle kalir - hata degil, "fiyat var
# ama zengin teknik gosterge yok" durumu).
DOVIZ_GENISLEME = [
    ("RUBTRY","RUBTRY=X"),("AEDTRY","AEDTRY=X"),("KWDTRY","KWDTRY=X"),
    ("ZARTRY","ZARTRY=X"),("BHDTRY","BHDTRY=X"),("LYDTRY","LYDTRY=X"),
    ("SARTRY","SARTRY=X"),("IQDTRY","IQDTRY=X"),("ILSTRY","ILSTRY=X"),
    ("INRTRY","INRTRY=X"),("MXNTRY","MXNTRY=X"),("HUFTRY","HUFTRY=X"),
    ("BRLTRY","BRLTRY=X"),("IDRTRY","IDRTRY=X"),("CZKTRY","CZKTRY=X"),
    ("PLNTRY","PLNTRY=X"),("RONTRY","RONTRY=X"),("ARSTRY","ARSTRY=X"),
    ("ALLTRY","ALLTRY=X"),("AZNTRY","AZNTRY=X"),("BAMTRY","BAMTRY=X"),
    ("CLPTRY","CLPTRY=X"),("COPTRY","COPTRY=X"),("CRCTRY","CRCTRY=X"),
    ("DZDTRY","DZDTRY=X"),("EGPTRY","EGPTRY=X"),("HKDTRY","HKDTRY=X"),
    ("ISKTRY","ISKTRY=X"),("KRWTRY","KRWTRY=X"),("KZTTRY","KZTTRY=X"),
    ("LBPTRY","LBPTRY=X"),("LKRTRY","LKRTRY=X"),("MADTRY","MADTRY=X"),
    ("MDLTRY","MDLTRY=X"),("MKDTRY","MKDTRY=X"),("MYRTRY","MYRTRY=X"),
    ("OMRTRY","OMRTRY=X"),("PENTRY","PENTRY=X"),("PHPTRY","PHPTRY=X"),
    ("PKRTRY","PKRTRY=X"),("QARTRY","QARTRY=X"),("RSDTRY","RSDTRY=X"),
    ("SGDTRY","SGDTRY=X"),("SYPTRY","SYPTRY=X"),("THBTRY","THBTRY=X"),
    ("TWDTRY","TWDTRY=X"),("UAHTRY","UAHTRY=X"),("UYUTRY","UYUTRY=X"),
    ("GELTRY","GELTRY=X"),("TNDTRY","TNDTRY=X"),("BGNTRY","BGNTRY=X"),
]
DOVIZ = DOVIZ + DOVIZ_GENISLEME
# Ticker -> Truncgil doviz kodu (RUBTRY -> RUB)
_DOVIZ_TRUNCGIL_KOD = {f"{k}TRY": k for k in
    ["RUB","AED","KWD","ZAR","BHD","LYD","SAR","IQD","ILS","INR",
     "MXN","HUF","BRL","IDR","CZK","PLN","RON","ARS","ALL","AZN",
     "BAM","CLP","COP","CRC","DZD","EGP","HKD","ISK","KRW","KZT",
     "LBP","LKR","MAD","MDL","MKD","MYR","OMR","PEN","PHP","PKR",
     "QAR","RSD","SGD","SYP","THB","TWD","UAH","UYU","GEL","TND","BGN"]}

OUTPUT = "optimized_universe.csv"



def calc_rsi(s, p=14):
    s = s.dropna()
    if len(s) < p + 1:
        return 50.0
    d = s.diff()
    g = d.where(d > 0, 0.0).rolling(p).mean()
    l = (-d.where(d < 0, 0.0)).rolling(p).mean()
    ll = l.iloc[-1]
    if ll == 0:
        return 100.0
    return round(100 - (100 / (1 + g.iloc[-1] / ll)), 1)


def safe_float(v):
    if v is None:
        return 0.0
    try:
        return float(v)
    except:
        try:
            return float(str(v).strip().replace(",", "."))
        except:
            return 0.0


def _rsi_from_ret(ret1m: float, ret3m: float, ret1y: float) -> float:
    """
    Fiyat geçmişi olmadan getiri verilerinden yaklaşık RSI üretir.
    Mantık: güçlü pozitif getiri → yüksek RSI, negatif → düşük RSI.
    Optima Skoru hesabında makul bir başlangıç noktası verir.
    """
    # Ağırlıklı momentum skoru
    momentum = ret1m * 0.5 + ret3m * 0.3 + ret1y * 0.2
    # -30% ile +30% arasını 30-70 RSI bandına mapler
    rsi = 50.0 + (momentum / 30.0) * 20.0
    return round(max(15.0, min(85.0, rsi)), 1)


# ─── TEFAS: Excel'den tam veri okuma ────────────────────────
TEFAS_FILE_KIND = {
    "Menkul_Kiymet": "YAT",
    "Emeklilik":     "EMK",
    "Borsa_Yatirim": "BYF",
}

# Excel sütun isimlerini normalize et
_COL_MAP = {
    "1 Ay (%)":                  "Ret1M_raw",
    "3 Ay (%)":                  "Ret3M_raw",
    "6 Ay (%)":                  "Ret6M_raw",
    "Yılbaşından İtibaren (%)":  "RetYTD_raw",
    "1 Yıl (%)":                 "Ret1Y_raw",
    "3 Yıl (%)":                 "Ret3Y_raw",
    "5 Yıl (%)":                 "Ret5Y_raw",
}


def load_tefas() -> pd.DataFrame:
    """
    1. Excel'den fon listesi + getiri verileri (Ret1M, Ret1Y vb.)
    2. pytefas ile tüm fonların güncel NAV fiyatları
    3. Fiyat yoksa BEFAS Excel fallback
    """
    try:
        from tefas_client import load_excel_all
        df = load_excel_all(os.getcwd())
        if not df.empty:
            fiyatli = (df["Son_Fiyat"] > 0).sum()
            print(f"  {len(df)} TEFAS fonu hazir | Fiyatli: {fiyatli}")
            return df
    except Exception as e:
        print(f"  tefas_client hatasi: {e}")

    # Minimal fallback
    rows = []
    for fpath in sorted(glob.glob("*.xlsx")):
        if "KAP" in fpath.upper() or "Fon_Verileri" in fpath:
            continue
        kind = "YAT"
        for key, val in TEFAS_FILE_KIND.items():
            if key in fpath:
                kind = val
                break
        try:
            df_raw = pd.read_excel(fpath, header=4)
            df_raw.columns = [str(c).strip() for c in df_raw.columns]
            if "Fon Kodu" not in df_raw.columns:
                continue
            for _, row in df_raw.iterrows():
                kod = str(row.get("Fon Kodu","")).strip().upper()
                if not kod or kod == "NAN" or len(kod) > 8:
                    continue
                def _pct(col):
                    v = row.get(col)
                    if v is None or (isinstance(v, float) and pd.isna(v)):
                        return 0.0
                    v = float(v)
                    return round(v*100,4) if abs(v)<=2.0 else round(v,4)
                ret1m = _pct("1 Ay (%)")
                ret3m = _pct("3 Ay (%)")
                ret1y = _pct("1 Yıl (%)")
                rsi = 50.0 + ((ret1m*0.5+ret3m*0.3+ret1y*0.2)/30.0)*20.0
                rows.append({
                    "Ticker": kod, "Ad": str(row.get("Fon Adı",kod))[:80],
                    "Kategori":"TEFAS","TEFAS_Kind":kind,"Son_Fiyat":0.0,
                    "RSI":round(max(15,min(85,rsi)),1),
                    "Ret1M":ret1m,"Ret3M":ret3m,"Ret1Y":ret1y,"YF_Symbol":"",
                })
        except Exception as e:
            print(f"  [{fpath}] hata: {e}")
    if not rows:
        return pd.DataFrame()
    return pd.DataFrame(rows).drop_duplicates(subset=["Ticker"],keep="last")

def fetch_bist_names_fast(tickers: list) -> dict:
    """
    BIST hisseleri için uzun isimleri 3 kademeli kaynaktan çeker.

    Kademe 1 — KAP_BIST.xlsx  : 771 hissenin resmi KAP adları (anında, birincil)
    Kademe 2 — KAP slug map   : kap_client.KAP_SLUG_MAP üzerinden okunabilir ad
    Kademe 3 — yfinance .info  : Hâlâ eksik kalanlar için paralel (yavaş, fallback)
    """
    import yfinance as yf
    from concurrent.futures import ThreadPoolExecutor, as_completed

    print(f"  BIST uzun isimler cekiliyor ({len(tickers)} hisse, 3 katmanli)...")

    # ── Kademe 1: KAP_BIST.xlsx ──────────────────────────────
    def _load_kap_excel() -> dict:
        """
        KAP_BIST.xlsx'ten ticker → şirket adı eşlemesi.
        Virgülle ayrılmış çoklu ticker satırlarını da doğru parse eder.
        Örn: "GARAN, TGB" → ikisi de "TÜRKİYE GARANTİ BANKASI A.Ş." olarak eşlenir.
        """
        import glob, os
        result = {}
        # worker.py ile aynı klasörde ara
        base_dir = os.path.dirname(os.path.abspath(__file__))
        candidates = (
            glob.glob(os.path.join(base_dir, "KAP_BIST.xlsx")) +
            glob.glob(os.path.join(base_dir, "KAP_BIST*.xlsx")) +
            glob.glob(os.path.join(base_dir, "kap_bist*.xlsx"))
        )
        if not candidates:
            return result
        try:
            df = pd.read_excel(candidates[0], header=None)
            for _, row in df.iterrows():
                raw = str(row.iloc[0]).strip()
                name = str(row.iloc[1]).strip()
                if raw in ("nan", "") or name in ("nan", ""):
                    continue
                for t in raw.split(","):
                    t = t.strip().upper()
                    if t:
                        result[t] = name
            print(f"    K1 KAP_BIST.xlsx: {len(result)} eslesme yuklendi.")
        except Exception as e:
            print(f"    K1 KAP_BIST.xlsx okunamadi: {e}")
        return result

    # ── Kademe 2: KAP slug map ────────────────────────────────
    def _fetch_kap_names(missing: list) -> dict:
        result = {}
        try:
            from kap_client import KAP_SLUG_MAP
            for t in missing:
                slug = KAP_SLUG_MAP.get(t, "")
                if slug:
                    result[t] = slug.replace("-", " ").title()
        except Exception:
            pass
        return result

    # ── Kademe 3: yfinance .info (paralel, sadece hâlâ eksikler) ──
    def _fetch_yf_names(missing: list) -> dict:
        result = {}
        if not missing:
            return result

        def _one(t: str) -> tuple:
            try:
                info = yf.Ticker(f"{t}.IS").info
                name = (info.get("longName") or info.get("shortName") or "").strip()
                if name and name.upper() not in (f"{t}.IS", t):
                    return t, name
            except Exception:
                pass
            return t, ""

        with ThreadPoolExecutor(max_workers=30) as ex:
            futures = {ex.submit(_one, t): t for t in missing}
            done = 0
            for fut in as_completed(futures):
                t, name = fut.result()
                if name:
                    result[t] = name
                done += 1
                if done % 100 == 0:
                    print(f"    yfinance isim: {done}/{len(missing)} islendi...")
        return result

    # ── Birleştir ─────────────────────────────────────────────
    names = {}

    # K1: KAP Excel
    kap_excel = _load_kap_excel()
    for t in tickers:
        if t in kap_excel:
            names[t] = kap_excel[t]
    missing_k1 = [t for t in tickers if t not in names]
    print(f"    K1 sonrasi: {len(names)} isim. Kalan: {len(missing_k1)}")

    # K2: KAP slug
    if missing_k1:
        kap_slug = _fetch_kap_names(missing_k1)
        for t, n in kap_slug.items():
            names[t] = n
        missing_k2 = [t for t in tickers if t not in names]
        print(f"    K2 KAP slug: +{len(kap_slug)} isim. Kalan: {len(missing_k2)}")
    else:
        missing_k2 = []

    # K3: yfinance (sadece hâlâ eksikler)
    if missing_k2:
        yf_names = _fetch_yf_names(missing_k2)
        for t, n in yf_names.items():
            names[t] = n
        missing_final = [t for t in tickers if t not in names]
        print(f"    K3 yfinance: +{len(yf_names)} isim. "
              f"Cozulemeyen: {len(missing_final)}")
    else:
        missing_final = []

    # Son fallback: ticker adını kullan
    for t in missing_final:
        names[t] = t

    total_named = sum(1 for t in tickers if names.get(t, t) != t)
    print(f"  BIST isim sonucu: {total_named}/{len(tickers)} gercek isim alindi.")
    return names



# v2.0.7.132 (Bahri'nin bulgusu, TUPRS 83,0 vs 68,0 celiskisi): worker.py,
# firsat_radari.py ve (eskiden) app.py'de bu formulun UC AYRI, elle
# senkronize edilen kopyasi vardi - bu tutarsizliklarin kok nedeniydi.
# Artik TEK kaynak scoring.py - buradan import edilip AYNI isimle
# (_bist_optima_score) cagrilabilsin diye bir alias yapiliyor, asagidaki
# hicbir cagri satirinin degismesine gerek kalmadi.
from scoring import optima_score as _bist_optima_score
from scoring import trend_gostergeleri as _trend_gostergeleri
from scoring import vol_esiklerini_hesapla as _vol_esiklerini_hesapla, vol_esiklerini_ayarla as _vol_esiklerini_ayarla

# v2.0.7.441 (Bahri, 30 Kasim 2026): volatilite puani kategori ici sira ile verilir; esikler ancak TUM evrenin
# Vol'u bilindiginde belli olur. Bu yuzden worker'in kendi hesapladigi Optima_Skor'larin (BIST, Kripto, Doviz)
# bilesenleri burada saklanir ve build() sonunda, yazilacak verinin KENDI esikleriyle yeniden hesaplanir.
# (Kategori, Ticker) -> {"adj": hacim+DD duzeltmesi, "temel": bool, "pb", "pe", "dy"}
SKOR_BILESEN = {}


def _skor_bileseni_kaydet(kategori, ticker, adj, temel=False, pb=None, pe=None, dy=None):
    SKOR_BILESEN[(kategori, str(ticker))] = {"adj": float(adj or 0), "temel": bool(temel),
                                             "pb": pb, "pe": pe, "dy": dy}

# v2.0.7.440 (Bahri, 30 Kasim 2026): dusus trendi kurali gostergeleri - (Kategori, Ticker) -> {SMA60_Alti, Ret3M,
# Hacim_Dusuyor}. Kural (goreli, hacimsiz) portfoy_optimizasyon'da; Hacim_Dusuyor yalnizca kayit icin yazilir. Her kategorinin cekim kodu kendi gecmis serisinden doldurur; build() CSV'ye yazmadan hemen once
# satirlara isler. Hesaplanamayan varlikta kolonlar BOS kalir (kural o varlikta uygulanmaz, bilinmeyen veri ile elenmez).
TREND_GOSTERGE = {}
TREND_KOLONLARI = ("SMA60_Alti", "Ret3M", "Hacim_Dusuyor", "MA20_Oran")   # v2.0.7.444: MA20_Oran (tek SAT sinyali)


def _trend_kaydet(kategori, ticker, close, volume=None):
    try:
        TREND_GOSTERGE[(kategori, str(ticker))] = _trend_gostergeleri(close, volume)
    except Exception as _te:
        print(f"    [trend] {kategori}/{ticker} hesaplanamadi: {type(_te).__name__}: {_te}")


def batch_bist(tickers, surecler=None):
    """Tüm BIST'i batch download ile indir — RSI + Ret1M + Vol + hacim
    trendi + max drawdown dahil (Optima Skoru'nun TUM bilesenleri).
    v2.0.7.430: `surecler` (ex_gun_duzeltme.surec_haritasi_yukle) verilirse hak kullanim (ex)
    gunu mekanik dususu seriden cikarilir (firsat_radari.tara_bist ile birebir ayni). None -> eski."""
    import ex_gun_duzeltme as _ex_gun
    import fiyat_kaynagi as _fk
    print(f"  BIST gecmis veri ({len(tickers)} hisse): borsapy birincil, Yahoo yedek...")
    result = {}
    chunk_size = 200
    # v2.0.7.432: TEK kaynak katmani (karar kaydi: fiyat_kaynagi.py ust aciklamasi ve PROJE_NOTLARI v432).
    veriler = _fk.bist_gecmis(tickers)
    for i in range(0, len(tickers), chunk_size):
        chunk = tickers[i:i + chunk_size]
        syms = [f"{t}.IS" for t in chunk]
        try:
            for t, sym in zip(chunk, syms):
                try:
                    _v = veriler.get(t) or _fk.Veri()
                    sub = _v.df if _v.df is not None else pd.DataFrame()
                    col = sub["Close"].dropna() if "Close" in sub.columns else pd.Series(dtype=float)
                    if hasattr(col, "squeeze"):
                        col = col.squeeze()
                    # v2.0.7.431/432: ardisik islem yapilmayan is gunu (borsapy: son bar tarihinden; Yahoo: hacim 0 +
                    # fiyat sabit). Uygulama >= islem_gormuyor.ESIK_GUN ise hisseyi "islem gormuyor" isaretler.
                    _iyg = _v.islem_yok_gun
                    if col.empty:
                        result[t] = {"price": 0.0, "rsi": 50.0, "ret1m": 0.0, "vol": 30.0,
                                     "score_adj": 0, "dd_adj": 0, "islem_yok_gun": _iyg}
                        continue
                    col = _ex_gun.uygula(t, col, surecler, "worker")
                    p = round(float(col.iloc[-1]), 4)
                    rsi = calc_rsi(col)
                    ret1m = round((col.iloc[-1] / col.iloc[-22] - 1) * 100, 2) if len(col) >= 22 else 0.0
                    rets = col.pct_change().dropna()
                    vol = round(float(rets.std() * (252 ** 0.5) * 100), 1) if len(rets) > 10 else 30.0

                    # v2.0.4.57: Hacim trendi + Max Drawdown - app.py'nin
                    # detay sayfasindaki mantikla BIREBIR AYNI (bkz. enrich()).
                    score_adj, dd_adj = 0, 0
                    trend = "YUKSELIS" if ret1m >= 0 else "DUSUS"
                    if "Volume" in sub.columns and len(sub) >= 20:
                        vol_series = sub["Volume"].fillna(0)
                        if hasattr(vol_series, "squeeze"):
                            vol_series = vol_series.squeeze()
                        # v2.0.7.1: Bugunun KISMI hacim cubugu dislanir -
                        # firsat_radari.py ile birebir ayni koruma. Gece
                        # kosusunda son cubuk zaten tamamlanmis oldugundan
                        # davranis degismez; worker gunduz manuel
                        # calistirilirsa da skor sapmaz.
                        try:
                            import datetime as _dt
                            _son = vol_series.index[-1]
                            _trt_bugun = _dt.datetime.now(
                                _dt.timezone(_dt.timedelta(hours=3))).date()
                            if hasattr(_son, "date") and _son.date() >= _trt_bugun:
                                vol_series = vol_series.iloc[:-1]
                        except Exception:
                            pass
                        if len(vol_series) >= 20 and float(vol_series.sum()) > 0:
                            last5_avg = float(vol_series.tail(5).mean())
                            last20_avg = float(vol_series.tail(20).mean())
                            if last20_avg > 0:
                                vol_ratio = last5_avg / last20_avg
                                vol_trend = ("ARTIYOR" if vol_ratio >= 1.2 else
                                             "AZALIYOR" if vol_ratio <= 0.8 else "NORMAL")
                                if trend == "YUKSELIS" and vol_trend == "ARTIYOR": score_adj = +5
                                elif trend == "YUKSELIS" and vol_trend == "AZALIYOR": score_adj = -10
                                elif trend == "DUSUS" and vol_trend == "ARTIYOR": score_adj = -3
                                elif trend == "DUSUS" and vol_trend == "AZALIYOR": score_adj = +2
                    _trend_kaydet("BIST", t, col, sub["Volume"] if "Volume" in sub.columns else None)  # v2.0.7.440
                    win = col.tail(252) if len(col) >= 252 else col
                    if len(win) >= 20:
                        cummax = win.cummax()
                        dd_series = (win - cummax) / cummax * 100
                        max_dd = float(dd_series.min())
                        if max_dd < -70: dd_adj = -7
                        elif max_dd < -50: dd_adj = -3

                    result[t] = {"price": p, "rsi": rsi, "ret1m": ret1m, "vol": vol,
                                 "score_adj": score_adj, "dd_adj": dd_adj, "islem_yok_gun": _iyg}
                except Exception:
                    result[t] = {"price": 0.0, "rsi": 50.0, "ret1m": 0.0, "vol": 30.0,
                                 "score_adj": 0, "dd_adj": 0}
        except Exception as e:
            print(f"  Chunk {i // chunk_size + 1} hata: {e}")
            for t in chunk:
                result[t] = {"price": 0.0, "rsi": 50.0, "ret1m": 0.0, "vol": 30.0,
                             "score_adj": 0, "dd_adj": 0}
    return result


def fetch_bist_fundamentals_parallel(tickers, max_workers=8, retry_workers=4, retry_delay=15, raw_out=None):
    """v2.0.4.57: Optima Skoru'nun temel analiz bileşeni (P/B, P/E, temettü
    verimi) icin yfinance'i tum BIST hisseleri icin paralel olarak
    cagirir. Bu, gecede BIR KEZ calisir (worker.py) - boylece Ana Sayfa/
    BIST listesi gibi sayfalar her acildiginda 772 kez bu cagriyi tekrar
    yapmiyor (hem tutarlilik hem hiz kazanci).

    v2.0.7.110 - GUVENILIRLIK DUZELTMESI (Bahri'nin bulgusu, IZMDC/BIGTK
    ornekleri, 30 Temmuz 2026: BIST evreninin %85'i F/K'siz, %71'i
    PD/DD'siz, %98'i temettu verimsizdi). Eskiden 25 es zamanli worker ile
    yfinance'in `.info` endpoint'i (Yahoo'nun en agir/hiz-sinirina en
    yatkin endpoint'i) 772 hisse icin ANINDA cagriliyordu. Kesin kok neden
    (hiz siniri mi, Yahoo'nun kucuk BIST hisseleri icin veri eksikligi mi)
    bu ortamdan gercek Yahoo API'sine erisim olmadigindan DOGRULANAMADI -
    ama es zamanliligi dusurup basarisiz olanlari bir sure sonra dusuk
    esizamanlilikla tekrar denemek, hiz siniri kaynakli basarisizliklari en
    azindan KISMEN azaltmasi beklenen, dusuk riskli bir onlem. (KAP'tan tam
    hesaplama - hisse sayisi sorunu nedeniyle - AYRI bir oturumda ele
    alinacak, bkz. PROJE_NOTLARI Bolum 5.)

    Ayrica: eskiden bu fonksiyon `fetch_kap_fundamentals()` (yfinance +
    KAP birlikte) cagiriyordu ama KAP kismini hic kullanmiyordu (sadece
    pb_ratio/pe_ratio/div_yield okunuyordu, hepsi yfinance kaynakli) -
    yani her hisse icin bosa bir KAP HTTP istegi de yapiliyordu. Artik
    dogrudan `_fetch_yfinance()` cagriliyor - hem gereksiz KAP isteklerini
    kaldirir hem de RETRY'nin (asagida) `st.cache_data` onbellegine
    takilip AYNI basarisiz sonucu tekrar dondurmesini onler (KAP fonksiyonu
    24 saatlik cache'li, retry'nin ise gercekten YENIDEN denemesi lazim)."""
    from concurrent.futures import ThreadPoolExecutor
    import time as _t
    try:
        from kap_client import _fetch_yfinance
    except Exception as e:
        print(f"  [Fundamentals] kap_client import edilemedi: {e}")
        return {}

    print(f"  [Fundamentals] {len(tickers)} hisse icin P/B, P/E, temettu verimi cekiliyor "
          f"({max_workers} es zamanli worker)...")

    def _tek(t):
        from concurrent.futures import ThreadPoolExecutor as _TPE, TimeoutError as _FutTimeout
        try:
            # v2.0.7.110 - _fetch_yfinance()'in kendi bir zaman asimi yok;
            # tek bir asili/yavas cagri, ThreadPoolExecutor'un TUM
            # ex.map() sonucunu bekletebilir (45dk'lik is zaman asimini
            # riske atar). 15sn ile sinirlandi - bkz. ayni desen
            # firsat_radari.py/live_data.py'de de kullaniliyor.
            with _TPE(max_workers=1) as _one:
                _fut = _one.submit(_fetch_yfinance, t)
                try:
                    raw = _fut.result(timeout=15)
                except _FutTimeout:
                    return (t, None, None, None)
            if raw_out is not None:        # v2.0.7.381: ham Yahoo verisi (para birimi alanlariyla) KAP birlesimi icin
                raw_out[t] = raw
            return (t, raw.get("pb_ratio"), raw.get("pe_ratio"), raw.get("div_yield"))
        except Exception:
            return (t, None, None, None)

    sonuc = {}
    with ThreadPoolExecutor(max_workers=max_workers) as ex:
        for t, pb, pe, dy in ex.map(_tek, tickers):
            sonuc[t] = (pb, pe, dy)

    basarisiz = [t for t, v in sonuc.items() if v[0] is None and v[1] is None and v[2] is None]
    ok = len(tickers) - len(basarisiz)
    print(f"  [Fundamentals] Ilk gecis: {ok}/{len(tickers)} hisse icin en az bir veri alindi "
          f"({len(basarisiz)} basarisiz).")

    if basarisiz:
        print(f"  [Fundamentals] {len(basarisiz)} basarisiz hisse icin {retry_delay}sn "
              f"bekleyip dusuk esizamanlilikla ({retry_workers} worker) tekrar deneniyor...")
        _t.sleep(retry_delay)
        with ThreadPoolExecutor(max_workers=retry_workers) as ex:
            for t, pb, pe, dy in ex.map(_tek, basarisiz):
                if pb is not None or pe is not None or dy is not None:
                    sonuc[t] = (pb, pe, dy)

    ok_final = sum(1 for v in sonuc.values() if v[0] or v[1] or v[2])
    print(f"  [Fundamentals] SONUC (tekrar deneme sonrasi): {ok_final}/{len(tickers)} "
          f"hisse icin en az bir veri alindi.")
    return sonuc


KAP_TEMEL_ARDISIK_HATA = 15           # KAP art arda bu kadar sayfa cekimini basarisiz yaparsa o gece KAP birakilir
KAP_TEMEL_ZAMAN_BUTCESI_SN = 10 * 60   # KAP PD/DD + F/K adimi icin ust sinir (gece derlemesi 45 dk'lik zaman asimli)


def _temel_icin_kurlar():
    """USD/EUR -> TL kuru (yalniz USD/EUR raporlayan sirketlerin PD/DD ve F/K'sini ayni para biriminde
    hesaplamak icin). Doviz satirlari bu adimdan SONRA uretildigi icin son CSV'den (en fazla 1 gun eski),
    CSV'de yoksa yfinance'ten okunur. Okunamazsa {} - o durumda ilgili oranlar hesaplanmaz (kur uydurulmaz)."""
    kurlar = {}
    try:
        if os.path.exists(CSV_PATH):
            d = pd.read_csv(CSV_PATH, on_bad_lines="skip")
            for kod in ("USD", "EUR"):
                x = d.loc[d["Ticker"] == kod + "TRY", "Son_Fiyat"]
                if len(x) and float(x.iloc[-1]) > 0:
                    kurlar[kod] = float(x.iloc[-1])
    except Exception as e:
        print(f"  [KAP-Temel] kur CSV'den okunamadi: {e}")
    for kod in ("USD", "EUR"):
        if kod in kurlar:
            continue
        try:
            import yfinance as yf
            h = yf.Ticker(kod + "TRY=X").history(period="5d")["Close"].dropna()
            if len(h) and float(h.iloc[-1]) > 0:
                kurlar[kod] = float(h.iloc[-1])
        except Exception as e:
            print(f"  [KAP-Temel] {kod}TRY kuru alinamadi: {type(e).__name__}")
    return kurlar


def fetch_bist_temel_kap_oncelikli(tickers, fiyatlar, kurlar, max_workers=3, log=print, onbellek_yolu=None, bugun=None):
    """v2.0.7.381 (Bahri, 9 Ekim 2026, THYAO Temel Skor 0/25): Optima Temel Skoru girdileri (PD/DD, F/K, temettu)
    artik KAP'tan (birincil kaynak) hesaplanir; yfinance yalniz (a) temettu verimi, (b) KAP'ta verisi olmayan
    hisseler icin PARA BIRIMI TUTARLIYSA yedek, (c) ara donemde iz. 12A F/K icin (KAP PD/DD ile dogrulanarak).
    Bkz. kap_temel.py.

    v2.0.7.383: KAP ham verisi (ozkaynak, net kar, pay adedi) `kap_temel_onbellek.json`'da tutulur; PD/DD ve F/K her
    gece GUNCEL fiyatla bu veriden hesaplanir. KAP'a gece yalniz en eksik/eski kayitlarin bir kismi (kota) sorulur:
    ilk canli calismada KAP, GitHub IP'sine ~200 istekten sonra yanit vermeyi kesmisti.
    Dondurur: ({ticker: (pb, pe, dy)}, {ticker: meta})."""
    from concurrent.futures import ThreadPoolExecutor
    import datetime as _dt
    import time as _tm_
    import kap_temel
    raw = {}
    yahoo = fetch_bist_fundamentals_parallel(tickers, raw_out=raw)

    bugun = bugun or _dt.datetime.now(_dt.timezone(_dt.timedelta(hours=3))).date()
    yol = onbellek_yolu or os.path.join(os.path.dirname(os.path.abspath(CSV_PATH)), "kap_temel_onbellek.json")
    onbellek = kap_temel.onbellek_yukle(yol)
    liste = kap_temel.yenilenecekler(tickers, onbellek, bugun)
    log(f"  [KAP-Temel] onbellek: {sum(1 for t in tickers if t in onbellek)}/{len(tickers)} hisse kayitli; bu gece "
        f"yenilenecek: {len(liste)} (kota {kap_temel.ONBELLEK_GUNLUK_KOTA}).")

    kap_temel.istatistik_sifirla()
    _son = _tm_.monotonic() + KAP_TEMEL_ZAMAN_BUTCESI_SN
    _sayac = {"yenilendi": 0, "basarisiz": 0, "atlanan": 0}

    def _yenile(t):
        # Zaman butcesi doldu veya KAP art arda yanit vermiyor (devre kesici): kalan hisseler yarina kalir.
        if _tm_.monotonic() > _son or kap_temel.istatistik()["ardisik"] >= KAP_TEMEL_ARDISIK_HATA:
            _sayac["atlanan"] += 1
            return t, "atlandi"
        try:
            ham = kap_temel.ham_cek(t, bugun=bugun.isoformat())
        except Exception as e:      # tek hissenin hatasi tum geceyi durdurmasin
            log(f"  [KAP-Temel] {t}: {type(e).__name__}: {str(e)[:80]}")
            ham = None
        return t, ham

    if liste:
        with ThreadPoolExecutor(max_workers=max_workers) as ex:
            for t, ham in ex.map(_yenile, liste):
                if ham == "atlandi":
                    continue
                if ham is None:
                    _sayac["basarisiz"] += 1        # onbellekteki eski kayit (varsa) korunur
                else:
                    onbellek[t] = ham
                    _sayac["yenilendi"] += 1
        _i = kap_temel.istatistik()
        log(f"  [KAP-Temel] KAP sayfa cekimi: basarili={_i['ok']}, basarisiz={_i['fail']} (son hata: {_i.get('son_hata')}); "
            f"hisse: yenilendi={_sayac['yenilendi']}, basarisiz={_sayac['basarisiz']}, yarina kalan={_sayac['atlanan']}.")
        try:
            kap_temel.onbellek_kaydet(yol, onbellek)
        except Exception as e:
            log(f"  [KAP-Temel] onbellek yazilamadi: {type(e).__name__}: {e}")

    kap = {}
    for t in tickers:
        kap[t] = kap_temel.hesapla_ham(t, float(fiyatlar.get(t) or 0), fiyatlar, kurlar, onbellek.get(t))
    sonuc, meta = {}, {}
    n_kap = n_yf = n_yok = 0
    for t in tickers:
        pb, pe, dy, m = kap_temel.oranlari_birlestir(kap.get(t), raw.get(t), float(fiyatlar.get(t) or 0), kurlar)
        sonuc[t], meta[t] = (pb, pe, dy), m
        if m["kaynak"] == "KAP": n_kap += 1
        elif m["kaynak"]: n_yf += 1
        else: n_yok += 1
    log(f"  [KAP-Temel] PD/DD kaynagi: KAP={n_kap}, yfinance(yedek)={n_yf}, hicbiri={n_yok}.")
    # Yahoo'nun kendi PD/DD'si ile KAP'inki cok ayriysa gozle gorunur olsun (karar KAP'ta; sadece rapor)
    ayrik = []
    for t in tickers:
        kp, yp = (kap.get(t) or {}).get("pb"), (raw.get(t) or {}).get("pb_ratio")
        if kp and yp and not (0.6 <= yp / kp <= 1.6):
            ayrik.append(f"{t}: KAP {kp:.2f} / Yahoo {yp:.2f}")
    if ayrik:
        log(f"  [KAP-Temel] KAP-Yahoo PD/DD uyusmazligi ({len(ayrik)} hisse; KAP kullanildi): "
            + "; ".join(ayrik[:25]) + (" ..." if len(ayrik) > 25 else ""))
    return sonuc, meta


TEMEL_VERI_MAKS_YAS_GUN = 30


def _temel_veri_birlestir(taze: dict, tickers, csv_path=None, bugun=None,
                          maks_yas_gun: int = TEMEL_VERI_MAKS_YAS_GUN, log=print, tohum_yolu=None, dy_koru=None):
    """BIST temel verisi (PB/PE/DY): Yahoo bu gece bir hisse icin HIC veri vermediyse
    (uc alan da bos = cekim basarisiz) onceki CSV'deki degerleri korur.

    v2.0.7.365 (4 Ekim 2026, Bahri'nin bulgusu - 9 gecelik derlemeyi karsilastirinca):
    PD/DD verisi gelen hisse sayisi geceden geceye 183 ile 605 arasinda DALGALANIYOR
    (Yahoo, GitHub'in IP'sine "Crumb fetch rate-limited (HTTP 429)" veriyor; worker
    zaten bir tekrar deneme turu yapiyor ama yetmiyor). Temel veri skorun %25'i:
    CANLI OLCUM - ayni hisse (RSI 55, 1A +%8, vol 35): temel veri ucuz gorunumlu = 73
    puan, veri YOK = 48 puan (25 puan kayip -> 60 esiginin altina dusup sepete
    giremiyor). Yani BIST skorlari ve BIST'in sepete girip girmemesi Yahoo'nun o
    geceki ruh haline bagliydi (en son 194/612 hisse; bir saat onceki derleme 605).
    Temel oranlar ceyreklik degisir, bu yuzden basarisiz cekimde SON BILINEN deger
    kullanilir - en fazla `maks_yas_gun` gun eskiyse atilir (eski veriyle yaniltmamak
    icin). Kismi veri (orn. PB var, DY yok) GUVENILIR sayilir, o hisse korunmaz.

    Dondurur: (birlesik {ticker: (pb, pe, dy)}, {ticker: son taze cekim tarihi 'YYYY-MM-DD'})."""
    import math
    from datetime import datetime, timezone, timedelta
    csv_path = csv_path or CSV_PATH
    bugun = bugun or datetime.now(timezone(timedelta(hours=3))).date()

    def dolu(v):
        if v is None:
            return False
        try:
            return not math.isnan(float(v))
        except (TypeError, ValueError):
            return False

    onceki = {}
    try:
        if os.path.exists(csv_path):
            d = pd.read_csv(csv_path, on_bad_lines="skip")
            if {"Ticker", "Kategori", "PB", "PE", "DY"}.issubset(d.columns):
                d = d[d["Kategori"] == "BIST"].drop_duplicates(subset=["Ticker"], keep="last")
                tcol = d["Temel_Tarihi"] if "Temel_Tarihi" in d.columns else [None] * len(d)
                for tk, pb, pe, dy, ts in zip(d["Ticker"], d["PB"], d["PE"], d["DY"], tcol):
                    onceki[str(tk)] = (pb, pe, dy, ts)
    except Exception as e:
        log(f"  [Fundamentals] Onceki CSV okunamadi: {e}")

    # Tek seferlik tohum (bist_temel_tohum.json): ONCEKI CSV'de de veri olmayan hisseler
    # icin yedek. Gerek: koruma devreye girdigi ilk gece "onceki CSV" cok olasilikla
    # Yahoo'nun kotu davrandigi bir derlemenin CSV'sidir (9 derlemenin 6'sinda boyleydi).
    n_tohum = 0
    try:
        tohum_yolu = tohum_yolu or os.path.join(os.path.dirname(os.path.abspath(csv_path)), "bist_temel_tohum.json")
        if os.path.exists(tohum_yolu):
            import json as _json
            with open(tohum_yolu, encoding="utf-8") as _f:
                _t = _json.load(_f)
            for tk, (pb, pe, dy) in _t.get("veri", {}).items():
                o = onceki.get(str(tk))
                if (o is None or not any(dolu(x) for x in o[:3])) and any(dolu(x) for x in (pb, pe, dy)):
                    onceki[str(tk)] = (pb, pe, dy, _t.get("Temel_Tarihi"))
                    n_tohum += 1
    except Exception as e:
        log(f"  [Fundamentals] Tohum dosyasi okunamadi: {e}")

    sonuc, tarih = {}, {}
    n_taze = n_korunan = n_yok = n_eski = n_dy_korunan = 0
    for t in tickers:
        v = taze.get(t, (None, None, None))
        if any(dolu(x) for x in v):
            # v2.0.7.381: PD/DD ve F/K artik KAP'tan gelir; yfinance (temettu verimi kaynagi) bu gece hic
            # yanit vermediyse temettu "yok" sanilmasin - onceki degeri (en fazla maks_yas_gun gun eski) koru.
            if dy_koru and t in dy_koru and not dolu(v[2]):
                _o = onceki.get(str(t))
                if _o and dolu(_o[2]):
                    _ts = pd.to_datetime(_o[3], errors="coerce")
                    _gun = (_ts.date() if pd.notna(_ts) else bugun - timedelta(days=1))
                    if (bugun - _gun).days <= maks_yas_gun:
                        v = (v[0], v[1], float(_o[2]))
                        n_dy_korunan += 1
            sonuc[t] = v
            tarih[t] = bugun.isoformat()
            n_taze += 1
            continue
        o = onceki.get(str(t))
        if o and any(dolu(x) for x in o[:3]):
            ts = pd.to_datetime(o[3], errors="coerce")
            ts_gun = (ts.date() if pd.notna(ts) else bugun - timedelta(days=1))   # damga yoksa: dunku derleme
            if (bugun - ts_gun).days <= maks_yas_gun:
                sonuc[t] = tuple(float(x) if dolu(x) else None for x in o[:3])
                tarih[t] = ts_gun.isoformat()
                n_korunan += 1
                continue
            n_eski += 1
        else:
            n_yok += 1
        sonuc[t] = (None, None, None)
    log(f"  [Fundamentals] Birlestirme: taze={n_taze}, ONCEKI CSV'DEN KORUNAN={n_korunan}, "
        f"hic veri yok={n_yok}, {maks_yas_gun} gunden eski (atildi)={n_eski}, tohumdan yararlanilan={n_tohum}, "
        f"temettu onceki degerden korunan={n_dy_korunan}.")
    return sonuc, tarih


def _hacim_dd_duzeltmesi(close_series, volume_series, ret1m):
    """v2.0.7.86 (Bahri'nin talebi, CSKY ornegi): BIST'in batch_bist()'inde
    ve app.py'nin enrich()'inde kullanilan hacim trendi + Max Drawdown skor
    duzeltmesini, artik KRIPTO/DOVIZ/MADEN icin de AYNI mantikla hesaplar.
    Eskiden bu kategorilerin Liste skoru bu duzeltmeyi hic icermiyordu,
    Detay sayfasi (enrich()) iceriyordu - CSKY'nin Liste'de 70,7, Detay'da
    60,7 (Hacim cezasi -10) gostermesinin sebebi buydu. Bu fonksiyon
    app.py'deki enrich()'in AYNI esik degerlerini kullanir - biri
    degisirse digeri de guncellenmeli.
    Donen: (score_adj, dd_adj) - ikisi de int, varsayilan 0.
    """
    score_adj, dd_adj = 0, 0
    trend = "YUKSELIS" if ret1m >= 0 else "DUSUS"
    if volume_series is not None and len(volume_series) >= 20:
        vs = volume_series.fillna(0)
        if hasattr(vs, "squeeze"):
            vs = vs.squeeze()
        if float(vs.sum()) > 0:
            last5_avg = float(vs.tail(5).mean())
            last20_avg = float(vs.tail(20).mean())
            if last20_avg > 0:
                vol_ratio = last5_avg / last20_avg
                vol_trend = ("ARTIYOR" if vol_ratio >= 1.2 else
                             "AZALIYOR" if vol_ratio <= 0.8 else "NORMAL")
                if trend == "YUKSELIS" and vol_trend == "ARTIYOR": score_adj = +5
                elif trend == "YUKSELIS" and vol_trend == "AZALIYOR": score_adj = -10
                elif trend == "DUSUS" and vol_trend == "ARTIYOR": score_adj = -3
                elif trend == "DUSUS" and vol_trend == "AZALIYOR": score_adj = +2
    if close_series is not None and len(close_series) >= 20:
        win = close_series.tail(252) if len(close_series) >= 252 else close_series
        cummax = win.cummax()
        dd_series = (win - cummax) / cummax * 100
        max_dd = float(dd_series.min())
        if max_dd < -70: dd_adj = -7
        elif max_dd < -50: dd_adj = -3
    return score_adj, dd_adj


def single_full(yf_sym, label="", period="1y"):
    """
    Tek sembol için fiyat + RSI + Ret1M.
    yfinance 1.4.x uyumlu: period yerine start= kullan (döviz için kritik).
    """
    import yfinance as yf
    from datetime import datetime, timedelta

    syms_to_try = [yf_sym]
    if (not yf_sym.endswith("=X") and not yf_sym.endswith("-USD")
            and "=F" not in yf_sym and "=X" not in yf_sym):
        syms_to_try.append(yf_sym + "=X")

    # start/end tarihi ile çek — period= ile bazı pariteler sadece 1 gün veriyor
    period_days = {"1mo": 35, "3mo": 100, "6mo": 185, "1y": 400, "5y": 1830}
    days = period_days.get(period, 400)
    start_dt = (datetime.now() - timedelta(days=days)).strftime("%Y-%m-%d")
    end_dt   = datetime.now().strftime("%Y-%m-%d")

    for sym in syms_to_try:
        try:
            # start/end ile çek — döviz çiftleri için çok daha güvenilir
            h = yf.download(sym, start=start_dt, end=end_dt,
                            auto_adjust=True, progress=False)
            if h.empty:
                # Fallback: period= dene
                h = yf.Ticker(sym).history(period=period, auto_adjust=True)
            if h.empty:
                continue
            pr = h["Close"].dropna()
            if hasattr(pr, "squeeze"):
                pr = pr.squeeze()   # MultiIndex → Series (yf 1.4.x)
            if len(pr) < 2:
                continue
            price = round(float(pr.iloc[-1]), 6)
            rsi   = calc_rsi(pr)
            ret1m = round((float(pr.iloc[-1]) / float(pr.iloc[-22]) - 1) * 100, 2) if len(pr) >= 22 else 0.0
            rets  = pr.pct_change().dropna()
            vol   = round(float(rets.std() * (252 ** 0.5) * 100), 1) if len(rets) > 10 else 30.0
            return price, rsi, ret1m, vol
        except Exception as e:
            continue
    return 0.0, 50.0, 0.0, 30.0




# v2.0.7.81 - get_cross_rate_hist() KALDIRILDI (Bahri'nin ilkesi: bir
# paritenin Turkiye'de kendi gercek piyasasi (canlidoviz/Harem) varsa,
# USD uzerinden matematiksel turetme kullanilmamali - MADEN'deki "Son_
# Fiyat'a sentetik USD*kur yazilmaz" ilkesinin DOVIZ'e de uygulanmasi).
# Eskiden JPYTRY/AUDTRY/CADTRY/NZDTRY/NOKTRY/SEKTRY/DKKTRY/CNYTRY icin
# burada USD uzerinden capraz kur hesaplaniyordu - artik DOVIZ dongusu
# bu 8 parite icin de dogrudan canlidoviz'in gercek Turkiye fiyatini
# (Harem/serbest piyasa) ilk once deniyor.

def _kripto_gecmis_gun_hesapla(pariteler, onceki, getir=None, bugun=None, log=print):
    """v2.0.7.415: kripto varligin BtcTurk'teki ilk fiyat kaydindan bugune TAKVIM GUNU sayisi (7/24 islem oldugu icin
    bir yil = 365 gun). pariteler: {ticker: BtcTurk parite kodu}. onceki: {ticker: gun} son CSV'den.
    Onceden >= 3 yil (1095 gun) olan varlik bir daha sorgulanmaz (gecmis kisalmaz). Sorgu basarisizsa onceki deger
    (varsa) korunur, yoksa sonuca KONMAZ -> uygulama 'bilinmiyor' sayar, kesinti uygulamaz (uydurma yok).
    NOT: bu, varligin gercek cikis tarihi degil BtcTurk'te islem gormeye basladigi tarihtir.
    getir(parite, baslangic_dt) -> kapanis serisi (test icin enjekte edilir)."""
    from datetime import datetime, timedelta
    from concurrent.futures import ThreadPoolExecutor
    from scoring import YAS_ESIKLERI
    tam = YAS_ESIKLERI["KRIPTO"][-1]
    bugun = bugun or datetime.now()
    sonuc = {t: int(g) for t, g in onceki.items() if t in pariteler and g and g > 0}
    sorgula = [t for t in pariteler if sonuc.get(t, 0) < tam]
    log(f"  [kripto-yas] {len(sorgula)}/{len(pariteler)} varlik icin ilk fiyat tarihi sorgulaniyor...")
    if getir is None:
        import borsapy as bp

        def getir(parite, bas):
            h = bp.Crypto(parite).history(start=bas, interval="1d")
            if h is None or h.empty or "Close" not in h.columns:
                return None
            return pd.to_numeric(h["Close"], errors="coerce")
    baslangic = bugun - timedelta(days=tam + 60)      # 3 yildan fazlasi gorulurse tam yas olarak sayilir

    def _tek(t):
        try:
            c = getir(pariteler[t], baslangic)
            if c is None:
                return t, None
            c = c.dropna()
            c = c[c > 0]
            if c.empty:
                return t, None
            ilk = pd.Timestamp(c.index.min()).to_pydatetime().replace(tzinfo=None)
            return t, max(1, (bugun - ilk).days)
        except Exception:
            return t, None

    if sorgula:
        with ThreadPoolExecutor(max_workers=min(10, len(sorgula))) as ex:
            for t, g in ex.map(_tek, sorgula):
                if g:
                    sonuc[t] = int(g)
    return sonuc


def _gecmis_gun_hesapla(tickers, onceki):
    """v2.0.7.378: BIST hisselerinin yfinance'taki islem gunu sayisi (v415: en fazla 5 yil bakilir; 780 gun = 3 yil yeterli).
    onceki: {ticker: gun} son CSV'den. Onceden >= esik olan hisse bir daha sorgulanmaz (gecmis
    kisalmaz). Bir parti basarisiz olursa o hisseler icin onceki deger (varsa) korunur, yoksa
    sonuca konmaz -> uygulama 'bilinmiyor' sayar, uyari uretmez (uydurma yok)."""
    import yfinance as yf
    from scoring import YAS_ESIKLERI, gecmis_gun_say
    _tam_yas = YAS_ESIKLERI["BIST"][-1]          # v2.0.7.415: 3 yil (780 islem gunu) ve uzeri bir daha sorgulanmaz
    sonuc = {t: int(g) for t, g in onceki.items() if t in set(tickers) and g and g > 0}
    sorgula = [t for t in tickers if sonuc.get(t, 0) < _tam_yas]
    print(f"  [gecmis-gun] {len(sorgula)}/{len(tickers)} hisse icin islem gunu sayisi hesaplaniyor...")
    for i in range(0, len(sorgula), 100):
        parca = sorgula[i:i + 100]
        syms = [f"{t}.IS" for t in parca]
        try:
            raw = yf.download(syms, period="5y", progress=False, auto_adjust=True, group_by="ticker")
            for t, sym in zip(parca, syms):
                try:
                    sub = raw if len(syms) == 1 else (
                        raw[sym] if sym in raw.columns.get_level_values(0) else None)
                    if sub is None or "Close" not in sub.columns:
                        continue
                    col = sub["Close"]
                    if hasattr(col, "squeeze"):
                        col = col.squeeze()
                    g = gecmis_gun_say(col)
                    if g > 0:
                        sonuc[t] = g
                except Exception:
                    continue
        except Exception as e:
            print(f"  [gecmis-gun] parti {i // 100 + 1} basarisiz (onceki degerler korunur): {e}")
    return sonuc


def build():
    global BIST_TICKERS

    # v2.0.4.5: Dinamik BIST evreni - Supabase'den daha once tespit edilen
    # ticker'lari yukle, sonra XHARZ'da yeni mezun var mi kontrol et. Ikisi de
    # BIST_TICKERS'a eklenir (statik 771 + dinamik). Herhangi bir adimda hata
    # olursa sessizce atlanir, statik 771 ile devam edilir - worker asla cokmez.
    _dyn_existing = _load_dynamic_bist_universe()
    _combined = list(dict.fromkeys(BIST_TICKERS + _dyn_existing))
    _new_grads = _detect_and_register_new_bist_listings(_combined)
    # v2.0.7.374: KAP'in resmi BIST listesiyle evreni tamamla (XHARZ'in kacirdiklari dahil).
    _new_kap = _kap_listesinden_evreni_tamamla(list(dict.fromkeys(_combined + _new_grads)))
    _new_grads = list(dict.fromkeys(_new_grads + _new_kap))
    if _new_grads or _dyn_existing:
        BIST_TICKERS = list(dict.fromkeys(_combined + _new_grads))
        print(f"[dinamik-evren] Toplam BIST evreni: {len(BIST_TICKERS)} "
              f"(statik 771 + dinamik {len(BIST_TICKERS) - 771})")

    print("\n" + "=" * 60)
    print("  TrendSurf Optima — Evren Olusturma v7")
    print(f"  BIST: {len(BIST_TICKERS)} | Kripto: {len(_kripto_evren_al())} | "
          f"Maden: {len(MADEN)} | Doviz: {len(DOVIZ)}")
    print("=" * 60)
    all_rows = []

    # ── 1. TEFAS ─────────────────────────────────────────────
    print("\n[1/4] TEFAS verisi hazirlanıyor...")
    df_t = load_tefas()
    if not df_t.empty:
        # pytefas ile güncel fiyatları güncelle
        try:
            from tefas_client import fetch_all_current_prices
            fund_list = df_t[["Ticker","TEFAS_Kind"]].to_dict("records")
            pytefas_prices = fetch_all_current_prices(fund_list)
            if pytefas_prices:
                df_t["Son_Fiyat"] = df_t["Ticker"].map(pytefas_prices).combine_first(df_t["Son_Fiyat"])
                ok = (df_t["Son_Fiyat"] > 0).sum()
                print(f"  pytefas fiyat guncellendi: {ok}/{len(df_t)} fon")
        except Exception as e:
            print(f"  pytefas fiyat guncelleme atlandi: {e}")

        # v2.0.7.363 (4 Ekim 2026, Bahri'nin bulgusu - ILU Ana Sayfa'da "78,7 puan,
        # 1A getiri +%12,80, RSI 53,1" ile cikti): TEFAS getirileri/RSI'si repodaki
        # "*_2026-05-26.xlsx" (26 Mayis'ta bir kez indirilmis, 5 aylik) dosyalardan
        # geliyordu. v2.0.7.352 bunu SADECE update_tefas_evening.py'de duzeltmisti;
        # BU tam calisma (gece 02:00 TRT) CSV'yi tekrar Excel'den kurup duzeltmeyi
        # her gece SILIYORDU. Artik AYNI ortak fonksiyon (tefas_client.
        # gercek_getiri_rsi_guncelle) burada da cagriliyor. Basarisiz olursa Excel'in
        # bayat degerleri YERINE onceki CSV'deki (gunluk isin yazdigi) degerler korunur.
        _getiri_ok = False
        try:
            from tefas_client import gercek_getiri_rsi_guncelle, GETIRI_TARIHI_KOLONU
            df_t, _, _gozet = gercek_getiri_rsi_guncelle(df_t, log=lambda m: print(f"  {m}"))
            _getiri_ok = _gozet.get("guncellenen", 0) > 0
        except Exception as e:
            print(f"  GERCEK getiri/RSI guncellemesi hata verdi: {type(e).__name__}: {e}")
        if not _getiri_ok:
            try:
                if os.path.exists(CSV_PATH):
                    _prev = pd.read_csv(CSV_PATH, on_bad_lines="skip")
                    _prev = (_prev[_prev["Kategori"] == "TEFAS"]
                             .drop_duplicates(subset=["Ticker"], keep="last").set_index("Ticker"))
                    _kol = ["Ret1M", "Ret3M", "Ret6M", "Ret1Y", "Ret3Y", "Ret5Y", "RSI", "Getiri_Tarihi", "Vol", "Vol_Kaynak", "Genc_Fon", "Yas_Kademe"]
                    for _c in _kol:
                        if _c in _prev.columns:
                            df_t[_c] = df_t["Ticker"].map(_prev[_c])
                    print("  UYARI: gercek getiri hesaplanamadi - onceki CSV'deki getiri/RSI degerleri korundu "
                          "(bayat Excel degerleri KULLANILMADI).")
            except Exception as e:
                print(f"  Onceki getiri degerlerini koruma atlandi: {e}")

        # v2.0.7.186 (Bahri'nin bulgusu, 25 Ağustos 2026 — "HTS ve HOY
        # yine 0 gösteriyor"): KRİTİK KAPSAM EKSİĞİ BULUNDU. v2.0.7.174'te
        # "önceki geçerli fiyatı koru" koruması SADECE
        # `update_tefas_evening.py`'ye (günde 7 kez çalışan kısmi
        # güncelleme) eklenmişti - bu TAM/gece çalışması olan
        # `worker.py`'nin KENDİ TEFAS yükleme adımında AYNI koruma HİÇ
        # YOKTU. Log kanıtı: 21-24 Ağustos arası HTS/HOY fiyatları
        # sabit ve doğruydu (kısmi güncellemenin koruması işliyordu),
        # ama 24 Ağustos'taki GECE (tam) çalışmasında HTS/HOY için
        # pytefas/BEFAS ikisi de başarısız olunca fiyat SESSİZCE 0'a
        # düştü - bu koruma olmadığı için. Sonrasında kısmi güncelleme
        # koruması "önceki fiyata" bakmaya devam etti ama önceki fiyat
        # ARTIK KENDİSİ 0'dı - kurtaracak bir şey kalmamıştı.
        # ÇÖZÜM: AYNI koruma (önceki CSV'de geçerli fiyat varsa satırın
        # TAMAMINI koru) burada da uygulanıyor - iki script artık
        # TUTARLI şekilde davranıyor.
        try:
            if os.path.exists(CSV_PATH):
                _df_onceki = pd.read_csv(CSV_PATH, on_bad_lines="skip")
                _onceki_tefas = (
                    _df_onceki[_df_onceki["Kategori"] == "TEFAS"]
                    .drop_duplicates(subset=["Ticker"], keep="last")
                    .set_index("Ticker")
                )
                # v2.0.7.371: ortak fonksiyon; NAV_Durumu="SIFIR" (TEFAS acikca 0 yayinliyor) geri yuklenmez
                from tefas_client import onceki_satiri_koru
                _korunan = onceki_satiri_koru(df_t, _onceki_tefas)
                if _korunan:
                    print(f"  {_korunan} TEFAS fonu bu turda fiyat alamadı - "
                          f"onceki gecerli fiyatlar korundu (worker.py tam calismasi).")
        except Exception as e:
            print(f"  Onceki fiyat koruma kontrolu atlandi: {e}")

        all_rows += df_t.to_dict("records")
        fiyatli = (df_t["Son_Fiyat"] > 0).sum()
        print(f"  {len(df_t)} TEFAS fonu eklendi | Fiyatli: {fiyatli}")
    else:
        print("  TEFAS Excel bulunamadi! Klasorde xlsx dosyasi var mi?")

    # ── 2. BIST ───────────────────────────────────────────────
    print(f"\n[2/4] {len(BIST_TICKERS)} BIST hissesi (batch)...")
    try:
        import ex_gun_duzeltme as _exg
        _surecler = _exg.surec_haritasi_yukle()
        print(f"  ex-gun duzeltmesi: {len(_surecler)} hissede KAP sermaye artirimi sureci var.")
    except Exception as _e:
        _surecler = None
        print(f"  ex-gun duzeltmesi atlandi: {type(_e).__name__}: {str(_e)[:150]}")
    bist_data = batch_bist(BIST_TICKERS, _surecler)

    # Sadece fiyat gelen hisseler için isim çek
    priced_tickers = [t for t in BIST_TICKERS if bist_data.get(t, {}).get("price", 0) > 0]
    bist_names = fetch_bist_names_fast(priced_tickers)
    # v2.0.7.374: KAP listesinden eklenen hisselerin resmi unvani (yfinance kisa adi yerine).
    for _t, _ad in _KAP_AD_HARITASI.items():
        if _t in priced_tickers and _ad:
            bist_names[_t] = _ad
    for t in BIST_TICKERS:
        if t not in bist_names:
            # Fiyat gelen ama isim gelemeyen hisseler
            if bist_data.get(t, {}).get("price", 0) > 0:
                bist_names[t] = t  # Ticker'ı ad olarak kullan
            else:
                bist_names[t] = f"{t} (islem gormuyor)"

    for t in BIST_TICKERS:
        d = bist_data.get(t, {})
        all_rows.append({
            "Ticker":    t,
            "Ad":        bist_names.get(t, t),
            "Kategori":  "BIST",
            "Son_Fiyat": d.get("price", 0.0),
            "RSI":       d.get("rsi", 50.0),
            "Ret1M":     d.get("ret1m", 0.0),
            "Vol":       d.get("vol", 30.0),
            "YF_Symbol": f"{t}.IS",
            "_score_adj": d.get("score_adj", 0),
            "_dd_adj":    d.get("dd_adj", 0),
            "Islem_Yok_Gun": d.get("islem_yok_gun"),
        })
    ok_bist = sum(1 for r in all_rows if r["Kategori"] == "BIST" and r["Son_Fiyat"] > 0)
    print(f"  {ok_bist}/{len(BIST_TICKERS)} fiyat alindi. "
          f"Kalan {len(BIST_TICKERS) - ok_bist} borsada islem gormuyordur.")

    # ── BIST cache yediği: fiyat 0 olan hisseleri son CSV'den tamamla ──
    bist_cache_ok = 0
    if os.path.exists(CSV_PATH):
        try:
            _df_cache = pd.read_csv(CSV_PATH).set_index("Ticker")
            for r in all_rows:
                if r.get("Kategori") == "BIST" and r.get("Son_Fiyat", 0) == 0:
                    t = r["Ticker"]
                    if t in _df_cache.index:
                        _cr = _df_cache.loc[t]
                        cached_p = float(_cr.get("Son_Fiyat", 0))
                        if cached_p > 0:
                            r["Son_Fiyat"] = cached_p
                            r["RSI"]       = float(_cr.get("RSI", 50))
                            r["Ret1M"]     = float(_cr.get("Ret1M", 0))
                            r["_cache"]    = True
                            bist_cache_ok += 1
            if bist_cache_ok:
                print(f"  [cache] {bist_cache_ok} BIST fiyati son CSV'den tamamlandi.")
        except Exception as _ce:
            print(f"  [cache] BIST cache atlanıyor: {_ce}")

    # v2.0.7.431: bu gece hacim/fiyat verisi alinamayan BIST hissesinde (Islem_Yok_Gun bos) onceki CSV degeri
    # korunur: gecici bir indirme hatasi "islem gormuyor" uyarisini bir gece kaldirip geri getirmesin.
    try:
        if os.path.exists(CSV_PATH):
            _dy = pd.read_csv(CSV_PATH)
            if "Islem_Yok_Gun" in _dy.columns:
                _onceki_iyg = {str(t): float(g) for t, g in zip(_dy["Ticker"], _dy["Islem_Yok_Gun"]) if pd.notna(g)}
                for r in all_rows:
                    if r.get("Kategori") == "BIST" and r.get("Islem_Yok_Gun") is None:
                        if r["Ticker"] in _onceki_iyg:
                            r["Islem_Yok_Gun"] = _onceki_iyg[r["Ticker"]]
    except Exception as _iy_err:
        print(f"  [islem-yok] onceki deger korunamadi: {type(_iy_err).__name__}: {_iy_err}")

    # v2.0.7.378: islem gunu sayisi (Gecmis_Gun) - uygulama 260 gunden azsa SINIRLI VERI uyarisi + AL siniri
    try:
        _onceki_gun = {}
        if os.path.exists(CSV_PATH):
            _dg = pd.read_csv(CSV_PATH)
            if "Gecmis_Gun" in _dg.columns:
                _onceki_gun = {str(t): float(g) for t, g in zip(_dg["Ticker"], _dg["Gecmis_Gun"])
                               if pd.notna(g)}
        _gun = _gecmis_gun_hesapla(
            [r["Ticker"] for r in all_rows if r["Kategori"] == "BIST" and r["Son_Fiyat"] > 0],
            _onceki_gun)
        for r in all_rows:
            if r["Kategori"] == "BIST":
                r["Gecmis_Gun"] = _gun.get(r["Ticker"])
    except Exception as _gg_err:     # bu bilgi eksik kalsa da gece derlemesi DURMAZ
        print(f"  [gecmis-gun] atlandi: {type(_gg_err).__name__}: {_gg_err}")

    # v2.0.4.57: Fiyati olan BIST hisseleri icin temel analiz + tam Optima
    # Skoru hesapla. ONBELLEK TAMAMLAMASINDAN SONRA yapiliyor (yukarida) -
    # boylece skor, cache'den tamamlanmis olsa bile GUNCEL/DOGRU RSI/Ret1M
    # ile hesaplanir. Bu, artik uygulamanin HER YERINDE (Ana Sayfa, BIST
    # listesi, Portfoyum, Detay sayfasi) okunacak TEK skor.
    _bist_priced = [r["Ticker"] for r in all_rows if r["Kategori"] == "BIST" and r["Son_Fiyat"] > 0]
    _fiyat_haritasi = {r["Ticker"]: float(r["Son_Fiyat"]) for r in all_rows
                       if r["Kategori"] == "BIST" and r["Son_Fiyat"] > 0}
    _kurlar = _temel_icin_kurlar()
    _temel_meta = {}
    try:
        _fundamentals, _temel_meta = fetch_bist_temel_kap_oncelikli(_bist_priced, _fiyat_haritasi, _kurlar)
    except Exception as _kt_err:       # KAP katmani coksa eski (yalniz yfinance) yola don - gece derlemesi DURMAZ
        print(f"  [KAP-Temel] atlandi, yfinance'e donuluyor: {type(_kt_err).__name__}: {_kt_err}")
        _fundamentals = fetch_bist_fundamentals_parallel(_bist_priced)
    try:
        _fundamentals, _temel_tarih = _temel_veri_birlestir(
            _fundamentals, _bist_priced,
            dy_koru={t for t, m in _temel_meta.items() if not m.get('yf_ok', True)})
    except Exception as _tv_err:       # koruma basarisiz olsa bile gece derlemesi DURMAZ
        print(f"  [Fundamentals] Onceki degerleri koruma atlandi: {type(_tv_err).__name__}: {_tv_err}")
        _temel_tarih = {}
    from datetime import datetime as _dt_, timezone as _tz_, timedelta as _td_
    _bugun_iso = _dt_.now(_tz_(_td_(hours=3))).date().isoformat()
    for r in all_rows:
        if r["Kategori"] != "BIST":
            continue
        _pb, _pe, _dy = _fundamentals.get(r["Ticker"], (None, None, None))
        r["Temel_Tarihi"] = _temel_tarih.get(r["Ticker"])
        _tm = _temel_meta.get(r["Ticker"]) or {}
        r["Temel_Kaynak"] = _tm.get("kaynak") or None
        r["Temel_Donem"] = _tm.get("donem")
        r["Temel_FK_Tur"] = _tm.get("fk_tur")
        r["Temel_FK_Donem"] = _tm.get("fk_donem")
        r["Temel_Uyari"] = _tm.get("uyari")
        r["Temel_PD"] = _tm.get("piyasa_degeri")     # v2.0.7.385: KAP pay adedi x fiyat (TL)
        # onceki derlemeden KORUNAN deger (bu gece taze cekilemedi): kaynak/donem bilgisi de eskidir
        if r["Temel_Tarihi"] and not _tm.get("kaynak"):
            r["Temel_Kaynak"] = "yfinance" if (not _temel_meta and r["Temel_Tarihi"] == _bugun_iso) else "onceki derleme"
        # v2.0.5.2: Fiyati olmayan (islem gormeyen) sembol notr varsayilanlarla
        # (RSI=50, Ret1M=0, Vol=30) 45 puan aliyordu - "veri yok" durumu
        # "vasat skor" gibi gorunuyordu. Islem gormeyen varligin skoru 0'dir.
        if float(r.get("Son_Fiyat", 0) or 0) <= 0:
            r.pop("_score_adj", None); r.pop("_dd_adj", None)
            r["Optima_Skor"] = 0.0
            r["PB"], r["PE"], r["DY"] = _pb, _pe, _dy
            continue
        _base = _bist_optima_score(r["RSI"], r["Ret1M"], r["Vol"], True, _pb, _pe, _dy)
        _total_adj = r.pop("_score_adj", 0) + r.pop("_dd_adj", 0)
        r["Optima_Skor"] = max(0.0, min(100.0, round(_base + _total_adj, 1)))
        _skor_bileseni_kaydet("BIST", r["Ticker"], _total_adj, True, _pb, _pe, _dy)   # v2.0.7.441
        # v2.0.5: Temel analiz bilesenlerini CSV'ye de yaz - Firsat Radari
        # (firsat_radari.py) gunduz taramalarinda yfinance'i 611 kez daha
        # yormadan ayni temel veriyle worker ile BIREBIR ayni skoru uretsin.
        r["PB"] = _pb
        r["PE"] = _pe
        r["DY"] = _dy

    # ── 3. Kripto ─────────────────────────────────────────────
    # v2.0.7.40 - 186 kriptoya genisleme sonrasi isim sozlugu de genisletildi
    # (Bahri'nin bulgusu: "Ad" sutununda ticker tekrarlaniyordu). borsapy
    # tam isim vermiyor (sadece fiyat/hacim), bu yuzden bilinen ~150+
    # kripto icin elle isim eslemesi eklendi. Hala eslesmeyen (cok
    # yeni/az bilinen) bir ticker olursa, kod zaten .get(t, t) ile
    # ticker'in kendisine zarifce duser - hicbir zaman bos/hatali gostermez.
    KRIPTO_ADLAR = {
        "BTC": "Bitcoin", "ETH": "Ethereum", "BNB": "BNB",
        "SOL": "Solana", "ADA": "Cardano", "XRP": "XRP",
        "DOGE": "Dogecoin", "DOT": "Polkadot", "AVAX": "Avalanche",
        "CLINK": "Chainlink", "LTC": "Litecoin", "ATOM": "Cosmos",
        "TRX": "TRON", "NEAR": "NEAR Protocol", "ICP": "Internet Computer",
        "OP": "Optimism", "INJ": "Injective",
        "SUI": "Sui", "TON": "Toncoin",
        # v2.0.7.40 - genisletilen liste
        "USDT": "Tether", "USDC": "USD Coin", "STETH": "Lido Staked ETH",
        "WBTC": "Wrapped Bitcoin", "SHIB": "Shiba Inu", "DAI": "Dai",
        "BCH": "Bitcoin Cash", "LEO": "UNUS SED LEO", "XLM": "Stellar",
        "HBAR": "Hedera", "FIL": "Filecoin", "APT": "Aptos",
        "ARB": "Arbitrum", "MKR": "Maker", "VET": "VeChain",
        "RENDER": "Render", "IMX": "Immutable", "GRT": "The Graph",
        "ALGO": "Algorand", "FTM": "Fantom", "AAVE": "Aave",
        "FLOW": "Flow", "SAND": "The Sandbox", "MANA": "Decentraland",
        "EGLD": "MultiversX", "XTZ": "Tezos", "THETA": "Theta Network",
        "AXS": "Axie Infinity", "EOS": "EOS", "KAVA": "Kava",
        "CHZ": "Chiliz", "ZEC": "Zcash", "DASH": "Dash",
        "MINA": "Mina Protocol", "XMR": "Monero", "NEO": "NEO",
        "IOTA": "IOTA", "KSM": "Kusama", "WAVES": "Waves",
        "COMP": "Compound", "SNX": "Synthetix", "CRV": "Curve DAO",
        "1INCH": "1inch", "ENJ": "Enjin Coin", "BAT": "Basic Attention Token",
        "ZIL": "Zilliqa", "QTUM": "Qtum", "OMG": "OMG Network",
        "ANKR": "Ankr", "CELO": "Celo", "GALA": "Gala",
        "APE": "ApeCoin", "LDO": "Lido DAO", "RPL": "Rocket Pool",
        "PEPE": "Pepe", "WIF": "dogwifhat", "FLOKI": "Floki",
        "BONK": "Bonk", "JUP": "Jupiter", "PYTH": "Pyth Network",
        "TIA": "Celestia", "SEI": "Sei", "STX": "Stacks",
        "RUNE": "THORChain", "KAS": "Kaspa", "ORDI": "Ordinals",
        "WLD": "Worldcoin", "JASMY": "JasmyCoin", "GMT": "STEPN",
        "DYDX": "dYdX", "ENS": "Ethereum Name Service", "GNO": "Gnosis",
        "BLUR": "Blur", "ROSE": "Oasis Network", "ONE": "Harmony",
        "CFX": "Conflux", "SKL": "SKALE", "OCEAN": "Ocean Protocol",
        "AR": "Arweave", "STORJ": "Storj", "BAND": "Band Protocol",
        "CVC": "Civic", "REN": "Ren", "SXP": "Solar",
        "SUSHI": "SushiSwap", "UMA": "UMA", "BAL": "Balancer",
        "YFI": "yearn.finance", "ZRX": "0x Protocol", "KNC": "Kyber Network",
        "LRC": "Loopring", "NMR": "Numeraire", "OXT": "Orchid",
        "REP": "Augur", "MTL": "Metal", "DGB": "DigiByte",
        "SC": "Siacoin", "ICX": "ICON", "ONT": "Ontology",
        "ZEN": "Horizen", "RVN": "Ravencoin", "ANT": "Aragon",
        "AUDIO": "Audius", "CTSI": "Cartesi", "DENT": "Dent",
        "HOT": "Holo", "IOST": "IOST", "WAXP": "WAX",
        "CVX": "Convex Finance", "FXS": "Frax Share", "SPELL": "Spell Token",
        "TWT": "Trust Wallet Token", "WOO": "WOO Network", "GLMR": "Moonbeam",
        "MOVR": "Moonriver", "ASTR": "Astar", "ACH": "Alchemy Pay",
        "API3": "API3", "RSR": "Reserve Rights", "PERP": "Perpetual Protocol",
        "SUPER": "SuperVerse", "ALICE": "MyNeighborAlice", "TLM": "Alien Worlds",
        "COTI": "COTI", "MASK": "Mask Network", "RAD": "Radicle",
        "POLYX": "Polymesh", "PHA": "Phala Network", "DUSK": "Dusk",
        "TRB": "Tellor", "BADGER": "Badger DAO", "FARM": "Harvest Finance",
        "ILV": "Illuvium", "PENDLE": "Pendle", "STRK": "Starknet",
        "MANTA": "Manta Network", "ALT": "AltLayer", "DYM": "Dymension",
        "PIXEL": "Pixels", "PORTAL": "Portal", "AEVO": "Aevo",
        "ETHFI": "ether.fi", "ENA": "Ethena", "OMNI": "Omni Network",
        "SAGA": "Saga", "TAO": "Bittensor", "NOT": "Notcoin",
        "IO": "io.net", "ZK": "ZKsync", "LISTA": "Lista DAO",
        "ZRO": "LayerZero", "BLAST": "Blast", "BOME": "Book of Meme",
        "KAITO": "Kaito", "HYPE": "Hyperliquid", "PENGU": "Pudgy Penguins",
        "S": "Sonic", "TRUMP": "Official Trump", "PNUT": "Peanut the Squirrel",
        "MOODENG": "Moo Deng", "ACT": "Act I The AI Prophecy",
        "VIRTUAL": "Virtuals Protocol", "AI16Z": "ai16z",
        "GRASS": "Grass", "BERA": "Berachain", "LAYER": "Solayer",
        "PARTI": "Particle Network", "OM": "MANTRA",
    }
    print(f"\n[3/4] {len(_kripto_evren_al())} kripto varlik (toplu download)...")
    from datetime import datetime, timedelta

    # v2.0.4.54: KOKTEN DUZELTME - USD fiyati alip ayri bir USD/TRY kuruyla
    # TL'ye "cevirmek" YASAKLANDI (Bahri'nin acik talimati: iki farkli anda
    # cekilen iki ayri verinin sentetik carpimi gercek bir piyasa fiyati
    # degildir, gercek BTC/TRY fiyati BtcTurk'te bundan farkli olabilir).
    # Bunun yerine borsapy'nin Crypto sinifi (BtcTurk API - GERCEK, DOGRUDAN
    # TL cinsinden islem gören fiyat) kullaniliyor - live_data.py'deki canli
    # overlay'in zaten guvenilir sekilde kullandigi AYNI kaynak.
    # v2.0.7.39 - Artik SADECE CLINK degil, BIST ile cakisip yeniden
    # adlandirilan HERHANGI bir kripto icin _KRIPTO_BP_PARITE_MAP'teki
    # gercek BtcTurk parite kodu kullanilir (bkz. _kripto_evrenini_olustur,
    # 185+ kriptoya genisleme). Onceki CLINK-ozel cozum artik gereksiz -
    # genel mekanizma onu da kapsiyor.
    def _kripto_bp_kod(ticker: str) -> str:
        t = ticker.upper().strip()
        if t in _KRIPTO_BP_PARITE_MAP:
            return _KRIPTO_BP_PARITE_MAP[t]
        return t if t.endswith("TRY") else f"{t}TRY"

    kripto_results = {}
    try:
        import borsapy as bp
        from concurrent.futures import ThreadPoolExecutor

        def _tek_kripto_cek(item):
            t, _yf_s_unused = item
            try:
                h = bp.Crypto(_kripto_bp_kod(t)).history(period="3mo", interval="1d")
                col = None
                for c in ("Close", "close"):
                    if h is not None and not h.empty and c in h.columns:
                        col = pd.to_numeric(h[c], errors="coerce").dropna()
                        break
                if col is None or col.empty or len(col) < 2:
                    raise ValueError("yetersiz veri")
                p    = round(float(col.iloc[-1]), 6)  # DOGRUDAN TL - cevrim YOK
                rsi  = calc_rsi(col)
                ret  = round((float(col.iloc[-1]) / float(col.iloc[-22]) - 1) * 100, 2) if len(col) >= 22 else 0.0
                rets_k = col.pct_change().dropna()
                vol_k  = round(float(rets_k.std() * (252 ** 0.5) * 100), 1) if len(rets_k) > 10 else 60.0
                # v2.0.7.86 (Bahri'nin talebi, CSKY ornegi): BIST'teki gibi
                # tam (DD+hacim dahil) skoru burada (gece, bir kez) hesapla
                # - boylece Kripto listesi de Detay sayfasiyla AYNI sayiyi
                # gosterir. Ek ag istegi YOK - h zaten cekilmisti.
                _vol_series = h["Volume"] if "Volume" in h.columns else None
                _trend_kaydet("KRIPTO", t, col, _vol_series)   # v2.0.7.440
                _score_adj, _dd_adj = _hacim_dd_duzeltmesi(col, _vol_series, ret)
                _skor_bileseni_kaydet("KRIPTO", t, _score_adj + _dd_adj)   # v2.0.7.441
                _base = _bist_optima_score(rsi, ret, vol_k, False)
                _full_skor = max(0.0, min(100.0, round(_base + _score_adj + _dd_adj, 1)))
                return (t, p, rsi, ret, vol_k, _full_skor)
            except Exception as e:
                print(f"    [Kripto/borsapy] {t} hatasi: {type(e).__name__}: {e}")
                return (t, 0.0, 50.0, 0.0, 30.0, None)

        with ThreadPoolExecutor(max_workers=min(10, len(_kripto_evren_al()))) as ex:
            sonuclar = list(ex.map(_tek_kripto_cek, _kripto_evren_al()))
        for t, p, rsi, ret, vol_k, full_skor in sonuclar:
            kripto_results[t] = (p, rsi, ret, vol_k, full_skor)
    except Exception as e:
        print(f"  Kripto borsapy toplu cekim hatasi: {e}")

    for t, yf_s in _kripto_evren_al():
        p, rsi, ret, vol_v, full_skor = kripto_results.get(t, (0.0, 50.0, 0.0, 30.0, None))
        _row_k = {
            "Ticker": t, "Ad": KRIPTO_ADLAR.get(t, t),
            "Kategori": "KRIPTO", "Son_Fiyat": p,
            # v2.0.7.393: YF_Symbol bos - fiyat BtcTurk TRY cifti, Yahoo (USD) sembolu kullanilmiyor/yaniltici
            "RSI": rsi, "Ret1M": ret, "Vol": vol_v, "YF_Symbol": "",
        }
        if full_skor is not None:
            _row_k["Optima_Skor"] = full_skor
        all_rows.append(_row_k)
    ok_k = sum(1 for r in all_rows if r["Kategori"] == "KRIPTO" and r["Son_Fiyat"] > 0)
    print(f"  {ok_k}/{len(_kripto_evren_al())} kripto fiyati alindi (dogrudan TL, BtcTurk/borsapy).")

    # v2.0.7.415: kripto yasi (BtcTurk'te ilk fiyat tarihi) -> Gecmis_Gun; uygulama yas kademesine gore skoru eksiltir.
    try:
        _onceki_kg = {}
        if os.path.exists(CSV_PATH):
            _dk = pd.read_csv(CSV_PATH, on_bad_lines="skip")
            if "Gecmis_Gun" in _dk.columns:
                _dk = _dk[_dk["Kategori"] == "KRIPTO"]
                _onceki_kg = {str(t): float(g) for t, g in zip(_dk["Ticker"], _dk["Gecmis_Gun"]) if pd.notna(g)}
        _kg = _kripto_gecmis_gun_hesapla(
            {r["Ticker"]: _kripto_bp_kod(r["Ticker"]) for r in all_rows
             if r["Kategori"] == "KRIPTO" and r["Son_Fiyat"] > 0}, _onceki_kg)
        for r in all_rows:
            if r["Kategori"] == "KRIPTO":
                r["Gecmis_Gun"] = _kg.get(r["Ticker"])
        print(f"  [kripto-yas] {len(_kg)} kripto icin yas biliniyor.")
    except Exception as _ky_err:     # bu bilgi eksik kalsa da gece derlemesi DURMAZ
        print(f"  [kripto-yas] atlandi: {type(_ky_err).__name__}: {_ky_err}")

    # ── 4. Maden + Döviz ─────────────────────────────────────
    MADEN_ADLAR = {
        "ALTIN_TRY": "Altin (TL)", "GUMUS_TRY": "Gumus (TL)",
        "PLATIN_TRY": "Platin (TL)",
        # v2.0.7.43 - genisleme
        "GRAM_HAS_ALTIN": "Gram Has Altin", "AYAR14_ALTIN": "14 Ayar Altin",
        "AYAR18_ALTIN": "18 Ayar Altin", "BILEZIK22_ALTIN": "22 Ayar Bilezik",
        "IKIBUCUK_ALTIN": "Ikibucuk Altin", "BESLI_ALTIN": "Besli Altin",
        "GREMSE_ALTIN": "Gremse Altin", "RESAT_ALTIN": "Resat Altin",
        "HAMIT_ALTIN": "Hamit Altin",
    }
    DOVIZ_ADLAR = {
        "USDTRY": "Amerikan Dolari / Turk Lirasi",
        "EURTRY": "Euro / Turk Lirasi",
        "GBPTRY": "Ingiliz Sterlini / Turk Lirasi",
        "JPYTRY": "Japon Yeni / Turk Lirasi",
        "CHFTRY": "Isvicre Frangi / Turk Lirasi",
        "AUDTRY": "Avustralya Dolari / Turk Lirasi",
        "CADTRY": "Kanada Dolari / Turk Lirasi",
        "NZDTRY": "Yeni Zelanda Dolari / Turk Lirasi",
        "NOKTRY": "Norvec Kronu / Turk Lirasi",
        "SEKTRY": "Isvec Kronu / Turk Lirasi",
        "DKKTRY": "Danimarka Kronu / Turk Lirasi",
        "CNYTRY": "Cin Yuani / Turk Lirasi",
        # v2.0.7.43 - genisleme (Truncgil'den kesfedilen 51 ek doviz)
        "RUBTRY": "Rus Rublesi / Turk Lirasi", "AEDTRY": "BAE Dirhemi / Turk Lirasi",
        "KWDTRY": "Kuveyt Dinari / Turk Lirasi", "ZARTRY": "Guney Afrika Randi / Turk Lirasi",
        "BHDTRY": "Bahreyn Dinari / Turk Lirasi", "LYDTRY": "Libya Dinari / Turk Lirasi",
        "SARTRY": "Suudi Riyali / Turk Lirasi", "IQDTRY": "Irak Dinari / Turk Lirasi",
        "ILSTRY": "Israil Sekeli / Turk Lirasi", "INRTRY": "Hindistan Rupisi / Turk Lirasi",
        "MXNTRY": "Meksika Pesosu / Turk Lirasi", "HUFTRY": "Macar Forinti / Turk Lirasi",
        "BRLTRY": "Brezilya Reali / Turk Lirasi", "IDRTRY": "Endonezya Rupiahi / Turk Lirasi",
        "CZKTRY": "Cek Korunasi / Turk Lirasi", "PLNTRY": "Polonya Zlotisi / Turk Lirasi",
        "RONTRY": "Romen Leyi / Turk Lirasi", "ARSTRY": "Arjantin Pesosu / Turk Lirasi",
        "ALLTRY": "Arnavutluk Leki / Turk Lirasi", "AZNTRY": "Azerbaycan Manati / Turk Lirasi",
        "BAMTRY": "Bosna Markı / Turk Lirasi", "CLPTRY": "Sili Pesosu / Turk Lirasi",
        "COPTRY": "Kolombiya Pesosu / Turk Lirasi", "CRCTRY": "Kosta Rika Kolonu / Turk Lirasi",
        "DZDTRY": "Cezayir Dinari / Turk Lirasi", "EGPTRY": "Misir Lirasi / Turk Lirasi",
        "HKDTRY": "Hong Kong Dolari / Turk Lirasi", "ISKTRY": "Izlanda Kronu / Turk Lirasi",
        "KRWTRY": "Guney Kore Wonu / Turk Lirasi", "KZTTRY": "Kazakistan Tengesi / Turk Lirasi",
        "LBPTRY": "Lubnan Lirasi / Turk Lirasi", "LKRTRY": "Sri Lanka Rupisi / Turk Lirasi",
        "MADTRY": "Fas Dirhemi / Turk Lirasi", "MDLTRY": "Moldova Leyi / Turk Lirasi",
        "MKDTRY": "Makedonya Dinari / Turk Lirasi", "MYRTRY": "Malezya Ringgiti / Turk Lirasi",
        "OMRTRY": "Umman Riyali / Turk Lirasi", "PENTRY": "Peru Solu / Turk Lirasi",
        "PHPTRY": "Filipin Pesosu / Turk Lirasi", "PKRTRY": "Pakistan Rupisi / Turk Lirasi",
        "QARTRY": "Katar Riyali / Turk Lirasi", "RSDTRY": "Sirbistan Dinari / Turk Lirasi",
        "SGDTRY": "Singapur Dolari / Turk Lirasi", "SYPTRY": "Suriye Lirasi / Turk Lirasi",
        "THBTRY": "Tayland Bahti / Turk Lirasi", "TWDTRY": "Tayvan Dolari / Turk Lirasi",
        "UAHTRY": "Ukrayna Grivnasi / Turk Lirasi", "UYUTRY": "Uruguay Pesosu / Turk Lirasi",
        "GELTRY": "Gurcistan Larisi / Turk Lirasi", "TNDTRY": "Tunus Dinari / Turk Lirasi",
        "BGNTRY": "Bulgar Levasi / Turk Lirasi",
    }
    print(f"\n[4/4] {len(MADEN)} maden + {len(DOVIZ)} doviz (toplu download)...")
    # v2.0.7.388 (Bahri, 10 Ekim 2026: "uygulamamizda asla ve asla capraz fiyat kullanilmama kurali"): MADEN icin
    # yfinance (GC=F/SI=F/PL=F ons USD serisi) HIC kullanilmaz - ne fiyat, ne RSI/Ret1M/Vol. Fiyat yalniz Turkiye
    # kaynagindan (Truncgil/Bigpara); teknik gostergeler uygulamada Turkiye gecmisinden (borsapy gram-altin vb.)
    # hesaplanir (live_data.refresh_fx_maden_kripto). Kaynak yoksa "veri yok" (_gecmis_veri_yok), uydurma yok.
    # Not: v2.0.7.387'deki `yf` import duzeltmesi bu blokla birlikte gereksiz kaldi (blok silindi).

    # v2.0.7.390: USDTRY kuru burada artik GEREKMEZ - Bigpara'nin kripto USD x kur yolu kaldirildi (kripto yalniz
    # BtcTurk TL paritesinden gelir). Maden fiyati zaten dogrudan TL.

    # Bigpara'dan maden TL fiyatlarını çek (birincil kaynak)
    bp_maden = {}
    try:
        from bigpara_client import fetch_all_bigpara
        bp_maden = fetch_all_bigpara()
        bp_ok = sum(1 for k in ["ALTIN_TRY","GUMUS_TRY","PLATIN_TRY"] if bp_maden.get(k, 0) > 0)
        if bp_ok:
            print(f"  [Bigpara] {bp_ok} maden fiyati Bigpara'dan alindi.")
    except Exception as _bp_err:
        print(f"  [Bigpara] Atlanıyor: {_bp_err}")

    # v2.0.7.389 (Bahri, 10 Ekim 2026 - canlidoviz kesintisine dayaniklilik): Truncgil'in bugunku TL satis fiyati
    # kendi arsivimize (maden_tl_gecmis.json) eklenir. Yalniz canlidoviz gecmisi olan 8 varlik; Truncgil'in diger 9
    # fiyat-yalniz turu (18 Temmuz 2026 karari) arsive GIRMEZ. Capraz fiyat yok; alinamazsa nokta eklenmez.
    # v2.0.7.454 (Bahri: "maden eksik verileri var, Trend-Risk puanlari yok"): gosterge serisi ONCE canlidoviz'in 1 yillik
    # gercek TL gecmisi (3A getiri / 60 gunluk ortalama icin yeterli), yoksa kendi arsivimiz. Birlestirme yok.
    _arsiv_ozetleri = {}
    _maden_kaynak = {}
    try:
        import maden_arsiv as _ma
        _ma.gece_guncelle()
        _a = _ma.yukle()
        for _t in _ma.ARSIV_KEYLERI:
            _sr, _kyn = _ma.gosterge_serisi(_t, _a)
            _oz = _ma.ozet(_sr) if _sr is not None else None
            if _oz:
                _arsiv_ozetleri[_t] = _oz
                _maden_kaynak[_t] = _kyn
                _trend_kaydet("MADEN", _t, _sr)   # v2.0.7.440/454: hacim yok
        print(f"  [maden] gosterge kaynagi: {_maden_kaynak or 'yok'}")
    except Exception as _ma_err:
        print(f"  [maden_arsiv] Atlaniyor: {_ma_err}")

    for t, yf_s in MADEN:
        p, rsi, ret, vol_v = 0.0, 50.0, 0.0, 25.0
        _gecmis_veri_var = False

        # Kademe 1: Bigpara TL fiyatı (gram bazlı, direkt TL)
        bp_p = bp_maden.get(t, 0.0)
        if isinstance(bp_p, float) and bp_p > 0:
            p = bp_p
            rsi  = 50.0  # Bigpara'dan RSI geçmişi yok, nötr
            ret  = 0.0
            vol_v = 25.0
            print(f"    [Bigpara] {t}: {p:,.4f} TL (birincil)")

        # Kademe 2 (yfinance USD -> TRY cevrimi ve ons serisinden RSI/Ret1M/Vol) v2.0.7.388'de KALDIRILDI:
        # capraz fiyat kurali (Bahri). Turkiye kaynagi yoksa Kademe 3'e (onceki CSV fiyati) dusulur.

        # Kademe 3: Son CSV'den tamamla
        if p == 0.0 and os.path.exists(CSV_PATH):
            try:
                _df_c = pd.read_csv(CSV_PATH)
                _row  = _df_c[_df_c["Ticker"] == t]
                if not _row.empty:
                    # v2.0.7.388: yalniz FIYAT tasinir (Turkiye kaynagi o gece alinamadiysa); eski RSI/Ret1M/Vol
                    # (v2.0.7.387 oncesi yfinance ons serisinden) tasinmaz -> "veri yok" (_gecmis_veri_var=False)
                    p     = float(_row["Son_Fiyat"].iloc[0])
                    print(f"    [cache] {t} maden fiyati CSV'den alindi.")
            except Exception:
                pass

        # v2.0.7.389: teknik gostergeler YALNIZ kendi Truncgil TL arsivimizden (yeterli birikim varsa); aksi halde
        # "veri yok". Uygulamada canlidoviz erisilebilirse o (daha uzun gecmis) bunun uzerine yazar.
        if t in _arsiv_ozetleri:
            _oz = _arsiv_ozetleri[t]
            rsi, ret, vol_v = _oz["rsi"], _oz["ret1m"], _oz["vol"]
            _gecmis_veri_var = True

        all_rows.append({"Ticker": t, "Ad": MADEN_ADLAR.get(t, t),
                         "Kategori": "MADEN", "Son_Fiyat": p,
                         # v2.0.7.393: YF_Symbol bos - fiyat Truncgil/canlidoviz TL, ons vadeli (GC=F) sembolu kullanilmiyor/yaniltici
                         "RSI": rsi, "Ret1M": ret, "Vol": vol_v, "YF_Symbol": "",
                         # v2.0.7.69 - bkz. DOVIZ dongusundeki ayni bayragin
                         # yorumu: Bigpara'dan gelen Gram Altin/Gumus gibi
                         # varliklar da SIRF fiyat var diye "veri var"
                         # sanilip RSI=50 (en iyi bolge) yuzunden yapay
                         # yuksek skor almasin diye acikca isaretleniyor.
                         "_gecmis_veri_yok": not _gecmis_veri_var})

    # v2.0.7.454: canlidoviz gecmisi olan 5 sikke (Ceyrek/Yarim/Tam/Cumhuriyet/Ata) artik CSV'de (onceden yalniz
    # uygulama bellekte ekliyordu ve 3A getiriyi sahte 0,0 yaziyordu, trend kolonlari hic yoktu). Fiyat: bu gece
    # arsive yazilan Truncgil TL satis fiyati (capraz yok); fiyat yoksa satir eklenmez (uygulama eski yolla ekler).
    _SIKKE_ADLARI = {"CEYREK_ALTIN": "Çeyrek Altın", "YARIM_ALTIN": "Yarım Altın", "TAM_ALTIN": "Tam Altın",
                     "CUMHURIYET_ALTIN": "Cumhuriyet Altını", "ATA_ALTIN": "Ata Altını"}
    try:
        import maden_arsiv as _ma2
        _a2 = _ma2.yukle()
        for _t, _ad in _SIKKE_ADLARI.items():
            _sf = _ma2.son_fiyat(_a2, _t)
            if not _sf:
                print(f"    [sikke] {_t}: guncel Truncgil fiyati yok - CSV'ye eklenmedi")
                continue
            _oz = _arsiv_ozetleri.get(_t)
            all_rows.append({"Ticker": _t, "Ad": _ad, "Kategori": "MADEN", "Son_Fiyat": float(_sf[1]),
                             "RSI": _oz["rsi"] if _oz else 50.0, "Ret1M": _oz["ret1m"] if _oz else 0.0,
                             "Vol": _oz["vol"] if _oz else 25.0, "YF_Symbol": "",
                             "_gecmis_veri_yok": not bool(_oz)})
            print(f"    [sikke] {_t}: {_sf[1]:,.2f} TL ({_sf[0]}), gosterge: {_maden_kaynak.get(_t, 'yok')}")
    except Exception as _sk_err:
        print(f"  [sikke] Atlaniyor: {_sk_err}")

    # Döviz — her parite ayrı çek (=X pariteler toplu download'da sorunlu)
    # v2.0.7.81 - CROSS_PAIRS (JPYTRY/AUDTRY/CADTRY/... icin USD uzerinden
    # capraz kur hesabi) TAMAMEN KALDIRILDI - bkz. asagidaki dongudeki not.
    # v2.0.7.43 - GENISLEME: 51 yeni doviz icin Truncgil'i TEK istekte
    # onceden cek (ayni sekilde MADEN'in Bigpara/Truncgil kullandigi gibi).
    # yfinance'in bu kodlarin cogunda "XXXTRY=X" karsiligi olmadigi icin,
    # yfinance denemeleri (single_full) basarisiz olursa bu sozluk YEDEK/
    # tamamlayici kaynak olarak devreye girer.
    try:
        from bigpara_client import fetch_truncgil_doviz
        truncgil_doviz = fetch_truncgil_doviz()
        if truncgil_doviz:
            print(f"  [Truncgil] {len(truncgil_doviz)} ek doviz fiyati alindi: {list(truncgil_doviz.keys())}")
    except Exception as _tg_err:
        truncgil_doviz = {}
        print(f"  [Truncgil] Ek doviz cekimi atlandi: {_tg_err}")

    print(f"  Doviz: {len(DOVIZ)} parite (cross rate destekli)...")
    # v2.0.7.73/74 - Bahri'nin talebi (Harem/Kapalicarsi serbest piyasa
    # kurlari, YATIRIMCILARIN GERCEKTE KULLANDIGI FIYAT): borsapy
    # kutuphanesinin canlidoviz saglayicisi TUM 51 genisleme dovizini
    # (RUB'dan Bulgar Levasi'na kadar) numarali kod olarak tanidigi ve
    # institution_history("harem", ...) ile GERCEK tarihsel Harem/serbest
    # piyasa verisi dondugu icin BIRINCIL/TEK katman budur.
    # v2.0.7.74 - TCMB (resmi/banka kuru) TAMAMEN BIRAKILDI - Bahri'nin
    # acik talebi: "yatirimcilarin kullandigi fiyatlar daha cok serbest
    # piyasa fiyatlaridir". Harem 51 dovizin tamamini kapsadigi icin
    # TCMB'nin sadece 10 doviz kapsayan onceki (v2.0.7.72) katmanina
    # artik hic gerek yok - koddan tamamen cikarildi (asagida ve dosya
    # sonundaki "TCMB yedek" blogunda).
    try:
        import borsapy as _bp_doviz
        _CANLIDOVIZ_OK = True
    except Exception as _cd_imp_err:
        _CANLIDOVIZ_OK = False
        print(f"  [canlidoviz] borsapy import edilemedi: {_cd_imp_err}")

    def _canlidoviz_hesapla(kod: str):
        """RUB/BGN/RSD gibi bir ISO kod icin Harem (yoksa genel canlidoviz
        serbest piyasa) tarihsel serisinden gercek fiyat/RSI/Ret1M/Vol/tam
        skor hesaplar. Basarisizlikta None doner - notr deger UYDURULMAZ.
        v2.0.7.86 (Bahri'nin talebi): artik DD/hacim dahil TAM skoru da
        (full_skor) dondurur - BIST'teki gibi Liste/Detay tutarliligi icin.
        """
        if not _CANLIDOVIZ_OK:
            return None
        try:
            fx = _bp_doviz.FX(kod)
            try:
                hist = fx.institution_history("harem", period="3mo")
            except Exception:
                hist = fx.history(period="3mo")
            if hist is None or hist.empty or "Close" not in hist.columns:
                return None
            import kur_birimi
            col = kur_birimi.seri(kod, hist["Close"].dropna())      # v2.0.7.476: yen 1 birime cevrilir (canli fiyat ve grafikle ayni)
            if len(col) < 15:
                return None
            fiyat = round(float(col.iloc[-1]), 6)
            rsi   = calc_rsi(col)
            ret   = round((float(col.iloc[-1]) / float(col.iloc[-22]) - 1) * 100, 2) if len(col) >= 22 else 0.0
            rets  = col.pct_change().dropna()
            vol   = round(float(rets.std() * (252 ** 0.5) * 100), 1) if len(rets) > 10 else 15.0
            _vol_series = hist["Volume"] if "Volume" in hist.columns else None
            _trend_kaydet("DOVIZ", f"{kod}TRY", col, _vol_series)   # v2.0.7.440
            _score_adj, _dd_adj = _hacim_dd_duzeltmesi(col, _vol_series, ret)
            _skor_bileseni_kaydet("DOVIZ", f"{kod}TRY", _score_adj + _dd_adj)   # v2.0.7.441
            _base = _bist_optima_score(rsi, ret, vol, False)
            full_skor = max(0.0, min(100.0, round(_base + _score_adj + _dd_adj, 1)))
            return fiyat, rsi, ret, vol, full_skor
        except Exception:
            return None

    ok_d = 0
    _cd_basarili = 0
    for t, yf_s in DOVIZ:
        p, rsi, ret, vol_v = 0.0, 50.0, 0.0, 30.0
        _full_skor_d = None
        _gecmis_veri_var = False
        # v2.0.7.81 - KRITIK DUZELTME (Bahri'nin talebi/ilkesi - daha
        # once MADEN icin de belirtilmisti: "bir urunun Turkiye'de kendi
        # piyasasi varsa, USD fiyatini kur ile carpip TURETMEK yerine o
        # gercek Turkiye fiyati kullanilmali - cunku Turkiye'deki arz/talep
        # kosullari farkli gelismis olabilir"). Eskiden JPY/AUD/CAD/NZD/
        # NOK/SEK/DKK/CNY icin USD uzerinden CAPRAZ KUR HESABI (get_
        # cross_rate_hist/CROSS_PAIRS) canlidoviz'in GERCEK Harem/serbest
        # piyasa fiyatindan ONCE deneniyordu - bu, Bahri'nin ilkesinin
        # TAM TERSIYDI. Capraz kur hesaplamasi TAMAMEN KALDIRILDI;
        # canlidoviz (gercek Turkiye piyasasi) artik TUM 63 doviz icin
        # HER ZAMAN ilk denenir.
        _cd_kod = t[:-3] if t.endswith("TRY") else None
        if _cd_kod:
            _sonuc_cd = _canlidoviz_hesapla(_cd_kod)
            if _sonuc_cd is not None:
                p, rsi, ret, vol_v, _full_skor_d = _sonuc_cd
                _gecmis_veri_var = True
                _cd_basarili += 1
        if p == 0.0:
            # Yedek: dogrudan yfinance (canlidoviz basarisizsa)
            p, rsi, ret, vol_v = single_full(yf_s, t)
            if p > 0:
                _gecmis_veri_var = True
        if p == 0.0:
            # Son care: Truncgil (SADECE anlik fiyat - RSI/Ret1M/Vol icin
            # gecmis veri yok, notr kalir; bu bir hata degil).
            _tg_kod = _DOVIZ_TRUNCGIL_KOD.get(t, _cd_kod)
            if _tg_kod and _tg_kod in truncgil_doviz:
                import kur_birimi
                p = kur_birimi.fiyat(t, truncgil_doviz[_tg_kod])
                rsi, ret, vol_v = 50.0, 0.0, 15.0
                # _gecmis_veri_var = False (zaten baslangic degeri)
        if p > 0:
            ok_d += 1
        _row_d = {"Ticker": t, "Ad": DOVIZ_ADLAR.get(t, t),
                         "Kategori": "DOVIZ", "Son_Fiyat": p,
                         "RSI": rsi, "Ret1M": ret, "Vol": vol_v, "YF_Symbol": yf_s,
                         # v2.0.7.69 - KRITIK DUZELTME (Bahri'nin bulgusu):
                         # fiyat Truncgil'den geldigi icin Son_Fiyat>0 oluyor
                         # ama RSI/Ret1M/Vol SAHTE NOTR degerler (50/0/15) -
                         # eskiden bu, "Son_Fiyat<=0 ise skor 0" guvenlik
                         # onlemini atlatip RSI=50'nin (en iyi RSI bolgesi!)
                         # ve dusuk sahte Vol'un YAPAY OLARAK YUKSEK bir skor
                         # (66.7 gibi) uretmesine yol aciyordu - veri OLMAYAN
                         # bir varlik, veri OLAN bir varliktan daha iyi
                         # gorunuyordu. Artik bu durum acikca isaretleniyor,
                         # app.py skoru sifirlayacak.
                         "_gecmis_veri_yok": not _gecmis_veri_var}
        if _full_skor_d is not None:
            _row_d["Optima_Skor"] = _full_skor_d
        all_rows.append(_row_d)
    print(f"  {ok_d}/{len(DOVIZ)} doviz fiyati alindi ({_cd_basarili} tanesi Harem/canlidoviz'den - BIRINCIL kaynak).")

    # v2.0.7.74 - DUZELTME (Bahri'nin talebi: "yatirimcilarin kullandigi
    # fiyatlar daha cok serbest piyasa fiyatlaridir, TCMB'yi birakabiliriz"):
    # eskiden burada TCMB (resmi/banka kuru) yedegi vardi - artik TAMAMEN
    # kaldirildi, yerine ayni Harem/canlidoviz serbest piyasa kaynagi
    # kullaniliyor. Bu, orijinal 12 dovizi de (USD/EUR/GBP vb.) kapsar -
    # onlar da "XXXTRY" formatinda oldugu icin son 3 harf (TRY) silinerek
    # ISO kodu (USD, EUR...) elde edilir, ayri bir esleme sozlugune gerek yok.
    _harem_yedek_sayisi = 0
    for _row in all_rows:
        if _row.get("Kategori") != "DOVIZ":
            continue
        if float(_row.get("Son_Fiyat", 0) or 0) > 0:
            continue
        _iso_kod = _row["Ticker"][:-3] if _row["Ticker"].endswith("TRY") else None
        if not _iso_kod:
            continue
        _sonuc_yedek = _canlidoviz_hesapla(_iso_kod)
        if _sonuc_yedek is not None:
            _row["Son_Fiyat"], _row["RSI"], _row["Ret1M"], _row["Vol"], _full_skor_y = _sonuc_yedek
            _row["_gecmis_veri_yok"] = False
            _row["Optima_Skor"] = _full_skor_y
            _harem_yedek_sayisi += 1
    if _harem_yedek_sayisi:
        print(f"  [Harem/canlidoviz yedek] {_harem_yedek_sayisi} kur tamamlandi.")

    # ── Kaydet ────────────────────────────────────────────────
    # v2.0.7.441: volatilite esikleri yazilacak verinin KENDISINDEN; worker'in hesapladigi skorlar bu esiklerle
    # yeniden hesaplanir (uygulama ayni CSV'den ayni esikleri okur -> liste ve detay tutarli).
    try:
        _esikler = _vol_esiklerini_hesapla(pd.DataFrame(all_rows))
        _vol_esiklerini_ayarla(_esikler)
        _yeniden = 0
        for _r in all_rows:
            _b = SKOR_BILESEN.get((_r.get("Kategori"), str(_r.get("Ticker"))))
            if not _b or _r.get("Optima_Skor") is None or float(_r.get("Son_Fiyat", 0) or 0) <= 0:
                continue
            _taban = _bist_optima_score(_r["RSI"], _r["Ret1M"], _r["Vol"], _b["temel"], _b["pb"], _b["pe"], _b["dy"],
                                        kategori=_r.get("Kategori"), tur=_r.get("Tur"))
            _r["Optima_Skor"] = max(0.0, min(100.0, round(_taban + _b["adj"], 1)))
            _yeniden += 1
        print(f"  [vol-esik] {len(_esikler)} grup icin kategori ici volatilite esigi; {_yeniden} skor yeniden hesaplandi.")
        # v2.0.7.442: TEFAS skoru (fon turu ici volatilite + para akisi) da CSV'ye yazilir
        from scoring import tefas_skorlari as _tefas_skorlari
        _df_ts = pd.DataFrame(all_rows)
        _ts = _tefas_skorlari(_df_ts)
        for _i, _v in _ts.items():
            all_rows[_i]["Optima_Skor"] = _v
        print(f"  [tefas-skor] {len(_ts)} fon icin Optima skoru (para akisi dahil) yazildi.")
    except Exception as _ve:
        print(f"  [vol-esik] atlandi (skorlar sabit esiklerle kaldi): {type(_ve).__name__}: {_ve}")

    # v2.0.7.440: dusus trendi gostergeleri (TEFAS satirlarinda tefas_client yazar; burada ezilmez)
    for _r in all_rows:
        _tg = TREND_GOSTERGE.get((_r.get("Kategori"), str(_r.get("Ticker"))))
        if _tg:
            for _k in TREND_KOLONLARI:
                _r[_k] = _tg.get(_k)
    df = pd.DataFrame(all_rows)
    for col in ["RSI", "Ret1M"]:
        df[col] = pd.to_numeric(df[col], errors="coerce").fillna(50.0 if col == "RSI" else 0.0)
    # v2.0.7.78 - DUZELTME (Bahri'nin bulgusu, DTH ornegi): Ret3M/Ret1Y
    # icin buradaki eski ".fillna(0.0)" satiri, tefas_client.py'nin artik
    # BILEREK None birakip "veri yok" ile "gercekten %0 getiri"yi ayirt
    # ettigi degerleri tekrar sahte sifira ceviriyordu - "TEFAS Getiri ve
    # Risk Analizi" panelinde 6 Ay/1 Yil icin yanlis %0,00 gorunmesinin
    # kaynagi buydu. Artik sadece numerik tipe cevriliyor, GERCEK NaN
    # (veri yoksa) korunuyor - ekranda fmt_tr bunu otomatik bos gosterir.
    for col in ["Ret3M", "Ret1Y"]:
        if col not in df.columns:
            df[col] = np.nan
        df[col] = pd.to_numeric(df[col], errors="coerce")
    if "Vol" not in df.columns:
        df["Vol"] = 30.0
    df["Vol"] = pd.to_numeric(df["Vol"], errors="coerce").fillna(30.0)
    if "YF_Symbol" not in df.columns:
        df["YF_Symbol"] = ""
    if "TEFAS_Kind" not in df.columns:
        df["TEFAS_Kind"] = ""
    df = df.drop_duplicates(subset=["Ticker"], keep="last").reset_index(drop=True)
    df.to_csv(OUTPUT, index=False, encoding="utf-8")

    # v2.0.7.39 - Kripto parite eslemesini (BIST cakismasi yuzunden
    # yeniden adlandirilan ticker -> gercek BtcTurk parite kodu) kucuk
    # bir JSON'a yaz. live_data.py (canli fiyat overlay) bunu okuyup ayni
    # eslemeyi kullanir - "C" ile baslayan GERCEK sembolleri (CHZ, COTI
    # gibi) yanlislikla cakisma sanip kirpmaktan bu sekilde kacinilir.
    try:
        import json as _json_kp
        with open("kripto_parite_map.json", "w", encoding="utf-8") as f:
            _json_kp.dump(_KRIPTO_BP_PARITE_MAP, f, ensure_ascii=False, indent=2)
        print(f"[kripto-evren] kripto_parite_map.json yazildi "
              f"({len(_KRIPTO_BP_PARITE_MAP)} yeniden adlandirilan/eslenen kayit).")
    except Exception as e:
        print(f"[kripto-evren] kripto_parite_map.json yazilamadi: {e}")

    # ── v2.0.4.8: Yaklasan Halka Arzlar + Fiyat Tespit Raporu cache'i ────────
    # Bu adim optimized_universe.csv'yi ETKILEMEZ - ayri bir cache dosyasina
    # (upcoming_ipo_cache/*.json) yazar. app.py bu cache'i OKUR, kendisi asla
    # PDF indirip OCR yapmaz - boylece Streamlit Cloud'da sayfa acilisi
    # yavaslamaz. force_refresh=True: KAP izahname listesi her gece taze
    # cekilir; PDF indirme/OCR ise kendi ic cache'i (fiyat_tespit_sonuclari.json)
    # sayesinde sadece DAHA ONCE ISLENMEMIS raporlar icin yapilir.
    # Hata durumunda (KAP erisilemez, tesseract kurulu degil vb.) SESSIZCE
    # atlanir - worker asla bu yuzden cokmez, ana CSV zaten kaydedildi.
    try:
        from upcoming_ipo_client import fetch_upcoming_ipos
        _df_ipo = fetch_upcoming_ipos(force_refresh=True)
        print(f"  [Yaklasan Halka Arz] {len(_df_ipo)} kayit cache'e yazildi.")
    except Exception as e:
        print(f"  [Yaklasan Halka Arz] Atlaniyor (hata): {e}")

    print("\n" + "=" * 60)
    print(f"  TAMAM: {len(df)} varlik -> {OUTPUT}")
    for cat, cnt in df.groupby("Kategori").size().sort_values(ascending=False).items():
        fiyatli = df[(df["Kategori"] == cat) & (df["Son_Fiyat"] > 0)]
        ret_ok  = df[(df["Kategori"] == cat) & (df.get("Ret1M", pd.Series(0)) != 0)] if "Ret1M" in df else pd.DataFrame()
        print(f"    {cat:10}: {cnt:5} toplam  |  {len(fiyatli):5} fiyatli")
    print("=" * 60 + "\n")


if __name__ == "__main__":
    build()
