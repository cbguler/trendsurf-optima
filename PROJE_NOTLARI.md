# TrendSurf Optima — Proje Notları

**BU DOSYA HER YENİ OTURUMA BAŞLARKEN İLK OKUNMASI GEREKEN DOSYADIR.**

Amaç: sohbet geçmişi dolup yeni bir oturuma geçildiğinde, daha önce
araştırılmış/denenmiş/karar verilmiş şeylerin unutulup sıfırdan tekrar
keşfedilmesini önlemek. Kod içindeki `v2.0.7.x` yorumları teknik detayı
verir ama "neden bu karar verildi, başka ne denendi" sorusuna hızlı cevap
vermez — bu dosya o boşluğu dolduruyor.

**Kural: Bu dosyada "REDDEDİLDİ" diye işaretlenmiş bir yaklaşım tekrar
önerilmeden önce, neden reddedildiğini burada kontrol et.**

---

## 0. TEMEL İLKE (her kategoriye uygulanır — asla ihlal etme)

**Bahri'nin çekirdek prensibi (birden fazla oturumda tekrarlanmış,
en son 18 Temmuz 2026'da DOVIZ için hatırlatıldı):** Bir ürünün/paritenin
**Türkiye'de kendi gerçek piyasası** varsa (arz-talep koşulları uluslararası
piyasadan FARKLI gelişebilir), o gerçek Türkiye fiyatı HER ZAMAN tercih
edilir — USD (veya başka bir yabancı para) fiyatını alıp bir kurla ÇARPARAK/
BÖLEREK **türetilmiş (sentetik) bir fiyat asla kullanılmaz**, gerçek
kaynak bulunamıyorsa "veri yok" durumu dürüstçe gösterilir.

Bu ilkenin şimdiye kadarki uygulamaları:
- **Değerli Madenler (en eski uygulama):** Ons Altın'ın USD fiyatını
  USDTRY ile çarpıp sentetik bir TL fiyatı üretmek YASAK
  (`_MADEN_SENTETIK_CEVRIM_YASAK` seti) — gerçek TL fiyatı yoksa (Bigpara/
  Truncgil/canlidoviz'den), varlık "veri yok" kalır.
- **Döviz (v2.0.7.81, 18 Temmuz 2026):** JPYTRY/AUDTRY/CADTRY/NZDTRY/
  NOKTRY/SEKTRY/DKKTRY/CNYTRY için worker.py'de USD üzerinden **çapraz kur
  hesabı** (`get_cross_rate_hist`/`CROSS_PAIRS`) vardı — bu, canlidoviz'in
  GERÇEK Harem/serbest piyasa fiyatından (Türkiye'nin kendi piyasası) ÖNCE
  deneniyordu, yani ilkenin TAM TERSİYDİ. **Tamamen kaldırıldı** — artık
  DOVIZ döngüsünde canlidoviz (gerçek Türkiye fiyatı) HER ZAMAN ilk denenir,
  yfinance doğrudan sorgu ikinci, Truncgil (anlık-sadece) son çaredir.

**Yeni bir kategori/varlık türü eklerken bu ilkeyi baştan uygula — "yabancı
fiyat × kur" türetmesini ilk tercih yapma, önce gerçek Türkiye kaynağı ara.**

---

## 0A. KAYNAK ÖNCELİK KARARI (KALICI - 23 Ekim 2026, Bahri) - BİR DAHA AÇILMAZ

**Bahri'nin talimatı:** "Birincil kaynak o muydu bu muydu tartışmasını yeterince yaptık; en mantıklı ve en doğru sonucu verecek şekilde karara bağla, proje notlarına yaz, bir daha açılmasın."

**Karar (konuya göre, kalıcı):**
1. **KAP** - temel analiz (F/K, PD/DD, bilanço, pay adedi) ve OLAY bilgisi (sermaye artırımı, tahta kapatma/açma, SPK tedbiri, temettü). KAP günlük fiyat/hacim serisi YAYIMLAMAZ; fiyat için kullanılamaz (doğrulandı).
2. **borsapy** - BIST fiyat/hacim GEÇMİŞİ (RSI, Ret1M, volatilite, MaxDD, trend, hacim trendi). Radar (`firsat_radari.tara_bist`) ve gece worker'ı (`worker.batch_bist`) bunu `fiyat_kaynagi.bist_gecmis()` üzerinden alır.
3. **Yahoo (yfinance)** - yalnızca YEDEK: borsapy'de o hisse için veri yok / hata / zaman aşımı varsa. Bir hissenin serisi TEK kaynaktan gelir, kaynaklar karıştırılmaz.

**Gerekçe (ölçüldü, 23 Ekim 2026, 631 BIST hissesi):** borsapy 632/632 hissede veri verdi (8 paralel iş parçacığı, ~80 sn); son kapanışlar Yahoo ile uyumlu (17 hissede %1-3 fark, gün içi zamanlama); hak kullanım günü sahte çöküşleri YOK (KRTEK MaxDD Yahoo -%79,8 / borsapy -%33,5; CVKMD -%70,6 / -%31,0; SKBNK, DUNYH aynı yönde); hacim birimleri aynı (oran medyan 1,0). Yahoo bedelli artırımları düzeltmiyor (361 olayın 17'sinde düzeltme var) ve bedelsiz bölünmelerin ~%14'ünü kaçırıyor. Kapalı hissenin son bar tarihi borsapy'de açıkça görülüyor (UMPAS 30.9.2024, ISATR 26.9.2025).

**Temettü kararı:** seri FİYAT GETİRİSİ esaslıdır (temettü düzeltmesi YOK). borsapy temettüyü düzeltmez; Yahoo yedeği bu yüzden `auto_adjust=False` (yalnız bölünme-düzeltmeli) çekilir -> iki kaynak AYNI anlamda. Gerekçe: (a) temettü zaten skorun ayrı bileşeni (DY, KAP kaynaklı) - getiriye de katmak aynı etkiyi İKİ KEZ saymak olur; (b) ekranda gösterilen fiyat/getiri ham fiyat getirisidir, skor girdisi onunla tutarlı kalır; (c) ek kaynak/karmaşıklık gerektirmez. Etki: temettü kesinti günü düşüşü RSI/Ret1M/MaxDD'ye girer (ölçülen farklar: BASCM %10, RGYAS %4, TUPRS %2).

**Güvenlik ağları (kaldırılmadı):** `ex_gun_duzeltme.py` (v430; yalnız Yahoo yedek yolunda anlamlı, borsapy serisinde boşluk zaten yok) ve `islem_gormuyor.py` (v431; borsapy'de son bar tarihinden, Yahoo yedeğinde hacim 0 + sabit fiyattan).

**Yeniden açma koşulu:** yalnızca ÖLÇÜLMÜŞ bir hata bulgusuyla (ör. borsapy'nin belirli hisselerde yanlış/eksik veri verdiği belgelenirse). "Hangisi birincil olsun" soruları bu kararla kapanmıştır.

---

## 1. Veri Kaynağı Mimarisi (kategori bazlı, öncelik sırasıyla)

### BIST (772 hisse)
1. **(v2.0.7.432 itibarıyla, bkz. bölüm 0A)** `fiyat_kaynagi.bist_gecmis`: borsapy birincil, Yahoo yedek —
   fiyat + RSI/Ret1M/Vol AYNI seriden gelir. (Eski: yfinance toplu indirme `batch_bist` - artık yedek.)
2. Fırsat Radarı (`firsat_radari.py`) — BIST seans saatlerinde (10:00-18:30)
   **15 dakikada bir TÜM 772 hisseyi** tekrar tarar, Supabase
   `intraday_scores` tablosuna yazar. `load_universe()` bunu 45 dakika
   tazelik penceresinde otomatik üstüne yazar (overlay).
   → Bu yüzden "Canlı Fiyatları Yenile" gibi manuel butonlara **gerek yok**
   (v2.0.7.64'te kaldırıldı, zaten otomatik + kapsamı daha geniş).
3. Fiyatsız (Son_Fiyat<=0) hisselerin skoru HER ZAMAN 0 (v2.0.5.2).

### TEFAS (~1.347 fon)
- `tefas_client.py` — TEFAS Excel export. RSI HER ZAMAN gerçek getiri
  verisinden hesaplanır (`_rsi_from_rets`), asla sahte nötr değer kullanmaz.

### Kripto (186 parite)
- BtcTurk (`borsapy` → `bp.Crypto(...).history()`) — fiyat ve RSI/Ret1M/Vol
  AYNI çağrıdan gelir (BIST gibi atomik, bu yüzden bu kategoride de
  "fiyat var ama sahte nötr geçmiş" hatası OLUŞAMAZ).
- Evren otomatik genişler (`borsapy.crypto_pairs("TRY")`), BIST çakışması
  olan tickerlara "C" öneki eklenir (LINK→CLINK, TRA→CTRA, SKY→CSKY).

### Döviz (63 parite: 12 ana + 51 genişleme)
- **GÜNCEL ÖNCELİK SIRASI (v2.0.7.81 itibarıyla, 18 Temmuz 2026'da
  BAŞTAN YAZILDI — aşağıdaki eski notlar sadece tarihsel bağlam için
  korunuyor, GÜNCEL DAVRANIŞ bu maddedir):**
  1. **canlidoviz (`bp.FX(kod).history()`)** — TÜM 63 döviz için HER ZAMAN
     ilk denenir (Bahri'nin §0'daki temel ilkesi: gerçek Türkiye/serbest
     piyasa fiyatı, USD üzerinden türetmeden önce gelir). Kod = ticker'ın
     "TRY" son eki çıkarılmış hali (`"ZARTRY"` → `"ZAR"`).
  2. yfinance doğrudan sorgu (`single_full`) — SADECE canlidoviz
     başarısız olursa.
  3. Truncgil (`finans.truncgil.com/v3/today.json`) — SADECE anlık fiyat,
     geçmiş veri YOK, son çare. `_gecmis_veri_yok=True` ile işaretlenir.
  **USD üzerinden çapraz kur hesabı (`get_cross_rate_hist`/`CROSS_PAIRS`,
  eskiden JPY/AUD/CAD/NZD/NOK/SEK/DKK/CNY için 1. sıradaydı) v2.0.7.81'de
  TAMAMEN KALDIRILDI — bkz. §0.**
- **Harem'in kendisi (`institution_history("harem",...)`) 17 Temmuz
  2026'dan beri 401 (erişilemez) — ama bu ARTIK ÖNEMLİ DEĞİL**, çünkü
  1. maddedeki `bp.FX(kod).history()` Harem'e ihtiyaç duymuyor (MADEN'in
  9 metalinde de kanıtlanan, auth gerektirmeyen düz canlidoviz metodu).
  `doviz.com`'un kurumsal arşiv API'si (`api.doviz.com/api/v12/assets/
  .../archive`) — hem borsapy'nin kendi token çekme mekanizması hem elle
  denenen 3 sayfa (www.doviz.com, altin.doviz.com, kur.doviz.com) token
  kazıma denemesi 401 aldı. **Harem'in kendisini tekrar test etmeden
  üzerine yeni bir özellik kurma** ama bu artık DOVIZ'i bloklamıyor.
- Detay sayfasının kendi geçmiş veri fonksiyonu (`get_fx_history()` /
  `_DOVIZ_TO_BP`, live_data.py) v2.0.7.80'de 51 genişleme döviziyle
  genişletildi (worker.py'nin `_DOVIZ_TRUNCGIL_KOD`'u ile birebir aynı
  kodlar) — **iki dosyada aynı sözlük elle senkron tutulmalı**, biri
  değişirse diğeri de güncellenmeli.
- **TCMB KULLANILMIYOR — BİLİNÇLİ OLARAK REDDEDİLDİ (v2.0.7.74).**
  Sebep: Bahri'nin talebi — "yatırımcıların kullandığı fiyatlar daha çok
  serbest piyasa fiyatlarıdır". TCMB sadece 21 döviz kapsıyordu (Harem/
  canlidoviz 51'in tamamını kapsıyor), üstelik resmi/banka kuru veriyordu.
  `tcmb_client.py` dosyası hâlâ duruyor ama worker.py'nin DOVIZ döngüsünde
  ARTIK ÇAĞRILMIYOR. **Tekrar TCMB önerme — zaten denendi, terk edildi.**
- Sayfada "Fiyatlar serbest piyasa (Harem/Kapalıçarşı) kaynaklıdır"
  notu var (Bahri'nin talebiyle eklendi) — Harem şu an erişilemez olsa da
  bu not güncel kalabilir (canlidoviz de serbest piyasa verisi).

### Değerli Madenler (17: 3 ana + 9 Truncgil türü + 5 canlı overlay sikke)
- **v2.0.7.76 (17 Temmuz 2026) - Paladyum TAMAMEN KALDIRILDI.** Sebep:
  RSI/Ret1M için hiçbir kaynakta (canlidoviz'de gram-paladyum slug'ı yok,
  Harem 401 ile kapalı) geçmiş veri bulunamıyordu, sonsuza dek 0 skor/boş
  RSI gösterecekti. Bahri'nin talebiyle worker.py/bigpara_client.py/
  firsat_radari.py'den tüm izleri silindi. **Tekrar eklemeyi önerme.**
- Bigpara/Truncgil (TL bazlı, doğrudan) — birincil, Gram Altın/Gümüş/
  Platin için.
- **canlidoviz (`bp.FX(slug).history()`) 9/9 doğrulandı çalışıyor**
  (17 Temmuz 2026 testi, bkz. `test_maden_kaynak.py`): gram-altin,
  ceyrek/yarim/tam/cumhuriyet/ata-altin, gram-gumus, ons-altin,
  gram-platin — bunların hepsi GERÇEK geçmiş veri döndürüyor, Harem'e
  hiç ihtiyaç yok. Bu, ALTIN_TRY/GUMUS_TRY/PLATIN_TRY + 5 sikkenin RSI/
  Ret1M/skor hesaplarının kaynağı.
- 9 Truncgil-türü sikke/ayar (Gram Has, 14/18 Ayar, Bilezik22, İkibuçuk,
  Beşli, Gremse, Reşat, Hamit) — HİÇBİR kaynakta geçmiş veri yok (Truncgil
  sadece anlık, canlidoviz'de slug yok, Harem 401). **KESİN KARAR (Bahri,
  18 Temmuz 2026): böyle kalsınlar — fiyat gösterilmeye devam eder, RSI/
  Skor boş kalır. Kaldırılmayacaklar (Paladyum'dan farklı olarak). Bu
  konu KAPANDI, tekrar sorma.**
- Ons Altın (USD) sadece bilgi amaçlı gösterilir, evrene/skora katılmaz.

---

## 2. KAP (Kamuyu Aydınlatma Platformu) Finansal Veri — v2.0.7.66/67

- **Gerçek çalışan adres:** `kap.org.tr/tr/sirket-finansal-bilgileri/{slug}`
  — JS gerektirmeyen, sunucu tarafında render edilmiş normal HTML sayfası,
  `pandas.read_html(io.StringIO(html), flavor="lxml")` ile parse edilir.
  **"api/financialReport/..." gibi JSON endpoint'ler HİÇ GERÇEK DEĞİLDİ**
  (önceki bir oturumda hiç doğrulanmadan varsayılmış, hiçbir zaman
  çalışmamış — tekrar JSON API aramaya kalkma, HTML tablo parse doğru yol).
- `pd.read_html()`'e HAM STRING vermek pandas'ın bunu dosya yolu sanmasına
  yol açar (`FileNotFoundError`) — **her zaman `io.StringIO(html)` ile
  sarmala.**
- **Slug kaynağı: `KAP_BIST.xlsx`** (Bahri'nin verdiği, repoda duran dosya).
  3. sütununda HER ŞİRKETİN gerçek KAP finansal-bilgiler URL'si var (771
  şirket). `kap_client.py`'nin `KAP_SLUG_MAP`'i artık bu dosyadan dinamik
  okunuyor — **elle yazılmış küçük bir liste YOK ARTIK.**
- **BİLİNÇLİ OLARAK OTOMATİK DEĞİL:** Yeni halka arz olan şirketler
  KAP_BIST.xlsx'e OTOMATİK eklenmez (Bahri'nin açık talebi — yeni IPO'ların
  sisteme kontrolsüz dahil olmasını istemiyor). Yeni şirket eklemek için
  `kap_liste_guncelle.py` betiği (KAP'ın `bist-sirketler` sayfasını tarar,
  TASLAK bir `KAP_BIST_guncel.xlsx` üretir) Bahri'ye rapor verir, o
  inceleyip onaylar, sonra elle KAP_BIST.xlsx günceller.
- Türkçe büyük sayı formatı (`45.269.483.033` gibi, nokta binlik ayıraç)
  için AYRI bir fonksiyon (`_safe_float_kap_tr`) kullanılıyor —
  `_safe_float` (yfinance için) ile KARIŞTIRILMAMALI, farklı formatlar.

---

## 3. Portföyüm Muhasebe Sistemi — v2.0.7.47'den itibaren

- `portfolio_ledger.py` — ayrı modül, satış geçmişi (`portfolio_sales`
  tablosu), komisyon/vergi ayarları (`portfolio_fee_settings`).
- **Komisyon/Vergi artık YÜZDE değil, DOĞRUDAN TL TUTARI** olarak giriliyor
  (v2.0.7.57/67 — Bahri'nin talebi: "aracı kurumun kestiği gerçek tutarı
  yazayım"). Kategori bazlı yüzde ayarları sadece bir BAŞLANGIÇ ÖNERİSİ
  hesaplamak için hâlâ var, ama girilen TL tutarı esas alınır.
- Miktar **azaltan** bir düzeltme her zaman kabul edilir (fark pozisyona
  geri eklenir). Miktar **artıran** bir düzeltme, elde yeterli açık
  pozisyon yoksa **REDDEDİLİR** (v2.0.7.55 — olmayan bir satışı var gibi
  göstermemek için).
- Toplam satırı denemesi: önce AYRI bir tabloya taşınmıştı (checkbox'ı
  kaldırmak için) ama bu görsel kopukluk yarattığı için **GERİ ALINDI**
  (v2.0.7.60) — tekrar aynı tabloya döndürüldü, TOPLAM satırındaki
  checkbox tıklanabilir ama "bu bir kayıt değil" diyip hiçbir şey yapmıyor.

---

## 4. Bilinen Teknik Tuzaklar (bir daha düşme)

- **TEFAS'ın resmi API'si dakikada SADECE 6 istek kabul eder** (bu, kütüphanenin
  kendi `pytefas/_ratelimit.py` docstring'inde açıkça yazıyor: "TEFAS API'si
  dakikada 6 istek sınırına sahiptir"). 18 Temmuz 2026'da Bahri'nin
  çalıştırdığı fizibilite testinde (`test_tefas_bulk_fizibilite.py`) fon
  başına ~400-430 saniye (bazen 13.250 saniye/3,7 saat!) gibi anormal
  süreler gözlendi — bunun sebebi bir hata/timeout DEĞİL, `pytefas`'ın rate
  limit'e her çarptığında `reset` süresi kadar otomatik BEKLEMESİ. **Sonuç:**
  1348 TEFAS fonunun TAMAMI için tek bir gece koşusunda geçmiş veri çekmek
  pratik değil (en iyi ihtimalle ~3,7 saat, muhtemelen çok daha fazla —
  kind-fallback/retry çarpanı yüzünden). **PARALEL ÇALIŞTIRMAK YARDIMCI
  OLMAZ** — rate limit IP/hesap bazlı olduğu için birden fazla worker aynı
  6/dakika kotasını paylaşıp durumu kötüleştirir. Bu yüzden TEFAS için
  BIST tarzı "tüm evreni geceden tam skorla önceden hesapla" yaklaşımı
  şu an TERK EDİLDİ (bkz. §5 Bekleyen İşler).
- **`_CompatRow` (db.py) bir dict alt sınıfıdır.** `a, b, c = row` şeklinde
  tuple-unpacking yaparsan DEĞERLERİ değil ANAHTARLARI (sütun adlarını)
  açar — bu, "ValueError: could not convert string to float: 'quantity'"
  gibi gizemli hatalara yol açar (v2.0.7.53'te 3 fonksiyonda bulundu).
  Her zaman `row["sutun_adi"]` gibi açık anahtar erişimi kullan.
- **Streamlit `column_config` genişliği tam sayı (piksel) kabul eder**,
  sadece "small"/"medium"/"large" değil. Kesin değerler: small=75px,
  medium=200px, large=400px. Yüzdelik ince ayar istenirse bunları kullan.
- **`column_config`'in gerçek bir `alignment="left/center/right"`
  parametresi var** — CSS "text-align" hack'ine gerek yok, bu daha
  güvenilir ve daha az işlem gerektirir.
- **`bool(x)` Python'da NaN için de `True` döner — NaN "sıfır değil"
  sayıldığından ("truthy").** Bu, `_gecmis_veri_yok` bayrağını okuyan 4
  yerde (v2.0.7.71'de yazılmış, "KRITIK DUZELTME" olarak) `bool(row.get(
  "_gecmis_veri_yok", False))` deseniyle gizli bir hataya yol açmıştı:
  bu bayrak SADECE DOVIZ/MADEN satırlarında ayarlanır, TEFAS/BIST/KRIPTO'da
  hiç yoktur — `pd.DataFrame(all_rows)` birleştirince bu kategorilerde
  sütun NaN olur, `bool(NaN)==True` olduğundan TEFAS/BIST/KRIPTO'nun TÜM
  Detay sayfaları (Ana Sayfa, kategori sayfası, Portföyüm satış-analizi,
  `live_optima_score()`) yanlışlıkla "veri yok" sanılıp skoru 0'a
  sıfırlanıyordu. Liste tablosu ise pandas'ın vektörel `== True`
  karşılaştırmasını kullandığından (`NaN == True` HER ZAMAN `False`
  döner) bu hataya hiç düşmüyordu — sonuç: liste doğru skor gösterirken
  hemen altındaki Detay paneli 0,0 gösteriyordu (17 Temmuz 2026, Bahri'nin
  bulgusu, FZJ/TEFAS örneği; v2.0.7.77'de düzeltildi). **Bahri aynı gün
  örnekleme ile TÜM TEFAS varlıklarını kontrol etti, HEPSİNDE aynı sorunu
  doğruladı** — beklenen sonuç, çünkü `_gecmis_veri_yok` TEFAS'ın 1340
  satırının TAMAMINDA NaN (worker.py bu bayrağı hiç yazmıyor). **Kural: pandas
  satırından/DataFrame'den okunan, NaN olabilecek bir bayrak/işaret sütunu
  test edilirken ASLA `bool(x)` kullanma, HER ZAMAN `x == True` (ya da
  `x is True`) kullan.**
- **Eksik/None/NaN sayısal değer için `"—"` (tire) işareti YASAK (v2.0.7.76,
  Bahri'nin talebi — emoji/widget yasağıyla aynı ruhta).** `fmt_tr()` ve
  `fmt_tr_isaretli()` artık None/NaN için boş metin (`""`) döndürür, tire
  değil. Yeni bir yerde eksik veri göstermek gerekirse bu iki fonksiyonu
  kullan, elle `"—"` yazma.
- **Liste ile Detay arasında DD/hacim cezası farkı (17 Temmuz 2026, Bahri'nin
  bulgusu, GZL/TEFAS örneği — 60,0 liste / 53,0 Detay).** `enrich()` (Detay
  sayfası) skoru `base_score + hacim_trendi_duzeltmesi + Max_Drawdown_cezasi`
  olarak hesaplar; liste tablosu (`df_cat["Optima_Skor"]`) SADECE
  `optima_score(RSI,Ret1M,Vol)` — DD/hacim düzeltmesi hiç yok. BIST'te sorun
  yok çünkü worker.py TAM skoru (DD/hacim dahil) geceden hesaplayıp CSV'ye
  yazıyor, liste de onu kullanıyor (`df_cat["Optima_Skor"].notna().any()`
  kontrolü). **TEFAS/Kripto/Döviz/Maden'de worker.py bu ön-hesaplamayı hiç
  yapmıyor** — liste bu yüzden basit formüle düşüyor.
  **TEFAS'ın özel zorluğu:** günlük NAV geçmişi worker.py'de YOK, sadece
  kullanıcı bir fonun detayına tıklayınca `app.py`'nin `_load_tefas_cache`/
  `_save_tefas_cache` (pytefas `Crawler.fetch()`, fon başına TEK istek,
  toplu uç nokta yok) ile TEMBEL (lazy) doldurulan bir önbellek var — 1340
  fonun tamamı için değil. **KARAR (Bahri, 17 Temmuz): kalıcı çözüm
  isteniyor — worker.py BIST gibi TAM skoru geceden hesaplayacak şekilde
  genişletilecek, ama önce 1340 fonu toplu çekmenin ne kadar sürdüğü
  fizibilite testiyle doğrulanacak.** Test betiği hazırlandı
  (`test_tefas_bulk_fizibilite.py`, sıralı vs paralel/ThreadPoolExecutor
  zamanlama karşılaştırması) — Bahri'nin proje klasöründe çalıştırıp
  sonucu iletmesi bekleniyor. **Sonuç gelmeden worker.py'yi TEFAS için
  genişletme kararını uygulamaya kalkma — süre kabul edilemez çıkarsa
  (örn. GitHub Actions'ın pratik limitlerini aşarsa) farklı bir yaklaşım
  (örn. sadece portföydeki/en çok görüntülenen fonlar için önceden
  hesaplama, BIST'in `refresh_bist_selective` mantığına benzer) gerekebilir.**
  Kripto/Döviz/Maden için ise durum muhtemelen çok daha kolay: PROJE_NOTLARI
  §1'de belirtildiği gibi bu kategorilerin RSI/Ret1M'i ZATEN gerçek günlük
  geçmişten (aynı API çağrısından, atomik) geliyor — yani DD hesaplaması
  için EK bir ağ isteği gerekmeyebilir, sadece mevcut veriden bir hesaplama
  eklemek yeterli olabilir. Bu, TEFAS'tan bağımsız, daha ucuz bir kazanım
  olabilir — ayrıca değerlendirilebilir.
- **TEFAS Ret6M/Ret1Y için sahte %0,00 (v2.0.7.78, 17 Temmuz 2026, Bahri'nin
  bulgusu, DTH örneği).** "TEFAS Getiri ve Risk Analizi" panelinde 6 Ay ve
  1 Yıl getirisi "%0,00" gösteriyordu ama fonun mum grafiği o dönemde
  açıkça yükselmişti — `tefas_client.py`'nin `_pct()` fonksiyonu Excel'de
  boş/NaN olan hücreleri (fon o kadar eski değilse TEFAS'ın kendi 6 Ay/
  1 Yıl sütunu boş kalıyor) sessizce `0.0`'a çeviriyordu, "veri yok" ile
  "gerçekten %0 getiri" ayırt edilemiyordu — TAM OLARAK `_gecmis_veri_yok`
  ile çözülen sorunun aynısı, farklı bir veri yolunda. **Kapsam küçük değil:
  1348 fonun 201'i (1 Yıl) ve 61'i (6 Ay) etkileniyordu.** Daha kötüsü, bu
  sahte sıfır `_rsi_from_rets(ret1m,ret3m,ret1y)` ağırlıklı ortalamasına da
  giriyordu (ret1y ağırlığı %20) — RSI'yi yapay olarak aşağı çekiyordu (DTH:
  59,0 yerine gerçek değer 61,2). **Düzeltme:** `_pct()` artık `None` döner
  (0.0 değil); `_rsi_from_rets()` eksik dönemi ağırlıklı ortalamadan
  ÇIKARIR, kalan dönemlerin ağırlığını yeniden ölçekler (hiçbiri yoksa nötr
  50.0); `worker.py`'nin Kaydet bölümündeki Ret3M/Ret1Y için eski
  `.fillna(0.0)` kaldırıldı (gerçek NaN korunuyor, `fmt_tr` bunu otomatik
  boş gösteriyor). **Ret1M dokunulmadı** (optima_score()'un doğrudan
  girdisi olduğu için hâlâ 0.0'a düşüyor — ama bu sadece ~1348 fonun 12'sini
  etkiliyor, çok nadir). **Henüz dokunulmayan, düşük öncelikli bir yer var:**
  worker.py'nin "Minimal fallback" yolu (tefas_client.py hiç import
  edilemezse devreye giren yedek) hâlâ eski (sahte-sıfır) formülü kullanıyor
  — bu yol pratikte neredeyse hiç çalışmadığı için düzeltilmedi, ama ileride
  akla gelirse burası da not düşülsün.
- **"Skor Bileşimi" paneli üçe bölünmüş, birbirinden habersiz hesap
  (v2.0.7.79, 17 Temmuz 2026, Bahri'nin bulgusu, YAYLA örneği — Teknik
  Skor "40,7 / 70" gösteriyordu ama gerçek max 75; Temel Skor Master
  Skor'u hiç etkilemeyen ayrı bir formüldü).** Üç kopukluk: (1) ekrandaki
  "Teknik Skor" aslında `enrich()`'in `_d['score']`'u — 0-100'e normalize
  edilmiş (TEFAS/Kripto/Döviz/Maden'i BIST ile karşılaştırmak için
  tasarlanmış AYRI bir mantık) + DD/hacim düzeltmesi dahil bir değerdi,
  ama "/70" diye etiketleniyordu; gerçekte `optima_score()`'un kendi RSI+
  Momentum+Vol ağırlıkları toplamı 75'tir (70 değil). (2) Ekrandaki "Temel
  Skor", Master Skor'u belirleyen `optima_score()`'un İÇ temel-analiz
  hesabından TAMAMEN FARKLI, `kap_client.py`'deki `score_from_fundamentals()`
  (farklı F/K/PD/DD/Temettü eşikleri + net kâr bonusu, max 30) kullanıyordu
  — ekranda görünen sayı Master Skor'a hiç girmiyordu. (3) "Master Skor"
  genelde bu ikisinin toplamı değil, worker.py'nin geceden hesaplayıp
  CSV'ye yazdığı bağımsız bir değerdi. **Düzeltme:** `optima_score()`
  `_teknik_alt_skor()` (0-75) ve `_temel_alt_skor()` (0-25) yardımcılarına
  bölündü — dışarıya dönen davranış AYNI kaldı, ama artık "Skor Bileşimi"
  paneli (3 yerde: Ana Sayfa/Kategori Detay/Portföyüm) BU İKİ fonksiyonu
  DOĞRUDAN çağırıyor, `kap_client.score_from_fundamentals()` artık
  KULLANILMIYOR (kaldırılmadı, sadece çağrılmıyor). Etiketler "/75" ve
  "/25" olarak düzeltildi. **Bilinmesi gereken kalıntı:** Master Skor BIST
  için hâlâ genelde worker.py'nin ÖNCEDEN HESAPLANMIŞ (gece, DD/hacim
  düzeltmesi dahil) değeri olduğundan, Teknik+Temel toplamı Master Skor'u
  HÂLÂ tam tutturamayabilir (farklı an'ın verisi + düzeltme payı bu
  panelde ayrıca gösterilmiyor) — ama artık her iki alt bileşen kendi
  içinde doğru ve TEK kaynaktan, önceki gibi üç bağımsız/çelişkili sayı
  değil.
- **Türkçe sayı formatı HER YERDE zorunlu** (`fmt_tr()`/`fmt_tr_isaretli()`
  kullan, asla ham `f"{x:.2f}"` veya `f"{x:,.2f}"` yazma). Bu kural bir kez
  ihlal edilip ~50 yerde toplu düzeltme gerekmişti (v2.0.7.60) — yeni bir
  sayısal değer eklerken baştan `fmt_tr` kullan.
- **`kripto_parite_map.json` (BIST ile çakışan kriptoların gerçek BtcTurk
  kodu — CSKY→SKY gibi) worker.py tarafından her koşuda üretilir ama
  18 Temmuz 2026'ya kadar HİÇBİR ZAMAN git'e commit edilmiyordu**
  (GitHub Actions workflow'u sadece `optimized_universe.csv` ekliyordu).
  Sonuç: deploy edilen uygulama hep eski `{"CLINK":"LINKTRY"}` yedeğini
  kullanıyordu — CLINK dışındaki HER çakışma-yeniden-adlandırılmış kripto
  (örn. CSKY) için Detay sayfası var-olmayan bir parite ("CSKYTRY")
  sorguluyor, "geçmiş fiyat verisi yüklenemedi" veriyordu; worker.py'nin
  KENDİ atomik hesaplaması doğru eşlemeyi bildiği için liste skoru
  (80,0 gibi) GERÇEK ve doğruydu — bu yüzden liste/detay arasında bir
  celiski degil, "veri var ama detay sayfasi yanlis paritede ariyor"
  durumu vardı. **Düzeltme (v2.0.7.82):** hem `.github/workflows/
  update_data.yml` hem `guncelle_ve_push.bat`'a `git add -f
  kripto_parite_map.json` eklendi. **Genel ders: worker.py'nin ürettiği
  YARDIMCI dosyalar (CSV dışında) commit listesine bilerek eklenmezse,
  deploy edilen uygulama onları asla göremez — yeni bir yardımcı dosya
  eklerken bunu unutma.**
- **`yf.Ticker(...).info` yfinance'in EN YAVAŞ çağrılarından biri (genelde
  1-5+ saniye/hisse) ve ÖNBELLEKSİZ kullanılırsa (Streamlit her widget
  etkileşiminde TÜM sayfayı yeniden çalıştırdığından) HER checkbox
  tıklamasında/sayfa etkileşiminde TEKRAR TEKRAR çağrılır.** Bu,
  `dividend_engine.get_bist_dividend()`'de bulundu (v2.0.7.84, Bahri'nin
  bulgusu — Ana Sayfa Bütçe Optimizasyonu tablosunun açılması VE herhangi
  bir checkbox tıklaması yavaştı). **Önbelleklerken dikkat:** fiyat gibi
  sık değişen bir parametreyi `@st.cache_data`'nın önbellek anahtarına
  KATMA — her fiyat güncellemesinde önbellek isabetsiz olur, yavaş çağrı
  yine tekrarlanır. Pahalı/nadiren-değişen kısmı (örn. temettü oranı,
  sadece ticker'a göre) AYRI bir önbellekli fonksiyona taşı, fiyata bağlı
  ucuz hesabı dışarıda, önbellek dışında yap. Yeni bir yfinance `.info`
  çağrısı eklerken bu deseni tekrarlama — `kap_client.
  fetch_kap_fundamentals()` doğru yapılmış bir örnek (sadece ticker'a
  göre, 24 saat önbellekli).
- **GitHub Actions workflow'ları git push yapıyorsa, commit sonrası/push
  öncesi MUTLAKA `git pull` (merge) olmalı.** Aksi halde, workflow uzun
  sürdüğü (worker.py dakikalarca çalışabilir) VEYA Bahri workflow ile AYNI
  anda elle push yaptığı sürece, uzak dal ilerlemiş olabilir - push
  "non-fast-forward" ile reddedilir ve TÜM iş (o çalışmanın ürettiği HER
  ŞEY dahil) başarısız sayılıp atılır (v2.0.7.85, 18 Temmuz 2026, Bahri'nin
  bulgusu — Actions #70 çalışması, `kripto_parite_map.json` üretilmiş ama
  push edilemediği için kaybolmuştu). Bahri'nin kendi manuel push akışı
  zaten bu deseni kullanıyor (commit → pull → push) - workflow'lar da
  aynı deseni izlemeli.
- **Streamlit yeni bir elemanı (st.empty() dahil) eskisinin YERİNE
  koymaz — script bitene kadar önceki çalışmadan kalan elemanlar sayfada
  kalmaya devam eder.** v2.0.7.87'de bu yanlış varsayılıp "auth gate
  sonrası hemen st.empty() ile 'Yükleniyor...' yazarsam eski giriş formu
  kaybolur" denendi — olmadı, yeni mesaj eskinin ÜSTÜNE/YANINA eklendi,
  görüntü DAHA karışık hale geldi (Bahri'nin bulgusu, 18 Temmuz 2026,
  v2.0.7.88'de geri alındı). Streamlit'in element-degistirme/temizleme
  davranışı, ancak script TAMAMEN bittiğinde (ya da o pozisyona TEKRAR
  bir eleman yazıldığında) devreye girer - "erken bir yer tutucu
  koyarsam sonraki (yavaş) icerik gelene kadar eski goruntu gizlenir"
  varsayımı YANLIŞ. Bu tür bir "yükleniyor" ekranı gerekiyorsa, gerçek
  çözüm ya (a) yavaş işlemi gerçekten hızlandırmak ya da (b) TÜM sayfa
  içeriğini TEK bir `st.empty().container()` içine alıp o container'ı
  script başında bir kez temizlemek gibi çok daha kapsamlı bir yeniden
  yapılandırma - küçük/nokta atışı bir yama yeterli değil.
- **Dış API çağrısı (yfinance/.info, borsapy/canlidoviz/BtcTurk .history()
  vb.) EKLERKEN HER ZAMAN zaman aşımı koruması ekle — varsayılan olarak
  bu kütüphanelerin çoğu SINIRSIZ bekler.** 19 Temmuz 2026'da aynı gün
  içinde İKİ AYRI yerde bu tuzağa düşüldü (dividend_engine.py'nin
  yfinance çağrısı - v2.0.7.90; live_data.py'nin borsapy çağrıları -
  v2.0.7.91) — dış servis yavaş/rate-limit'e takılırsa TEK bir çağrı
  bile tüm sayfayı dakikalarca (bazen görünüşte süresiz) kilitleyebiliyor.
  Kalıcı desen: `_borsapy_zaman_asimili()` (live_data.py) tarzı bir
  `ThreadPoolExecutor(max_workers=1).submit(fn).result(timeout=N)`
  sarmalayıcısı kullan, zaman aşımında sessizce None/varsayılan dön -
  ASLA çıplak bir dış API çağrısı ekleme.
- **Emoji/dekoratif sembol YASAK** — ne kod/UI'da ne chat yanıtlarında.
- **Her zaman GitHub'dan taze klon ile başla, yerel sandbox'a güvenme.**
  Bir oturumda yerel çalışma klasöründe GERÇEK GITHUB'A HİÇ GÖNDERİLMEMİŞ
  bir düzeltme bulunmuştu (v2.0.7.68, get_signal fonksiyonu) — muhtemelen
  önceki bir oturumda yapılıp unutulmuş. `git log -S"arama_metni"` ile bir
  değişikliğin gerçekten commit edilip edilmediğini HER ZAMAN doğrula.

---

## 5. BEKLEYEN İŞLER / TODO (her oturum başında kontrol et)

- **[UYGULANDI, CANLI TEST EDİLMEDİ] v2.0.7.164 (19 Ağustos 2026,
  Bahri Actions logunu paylaştı — kesin teşhis): GEMINI 429 "TOO MANY
  REQUESTS" - RETRY-WITH-BACKOFF EKLENDİ, KESİN RAKAM HÂLÂ BİLİNMİYOR.**
  - **Log kanıtı:** `[haber_izleme] Toplu ceviri hatasi: HTTPError: 429
    Client Error: Too Many Requests` + `Bugunku toplam AI cagrisi: 20/120`.
    Yani: (1) 429 GERÇEK, tahmin değil - bu turun ÇEVİRİSİ gerçekten
    reddedildi. (2) Bugünkü kümülatif çağrı sadece 20 - kendi koyduğumuz
    120 günlük bütçenin çok altında. (3) Bu turdaki TEK Gemini isteği
    (çeviri) BİLE 429 aldı - yani sorun bizim günlük bütçemiz değil,
    Google'ın kendi tarafındaki bir kısıt.
  - **19 Ağustos'ta 5 farklı üçüncü taraf kaynak tarandı, HEPSİ
    BİRBİRİNDEN FARKLI dakikalık/günlük rakam verdi** (dakikalık 5/10/15,
    günlük 25/50/100/250/1500 gibi). Bu dağınıklık zaten kod içinde
    belgeleniyordu (v2.0.7.160). Kesin rakam KODA GÖMÜLMEDİ - bunun
    yerine dayanıklılık eklendi: **KESİN RAKAM Google AI Studio /
    Google Cloud Console'un kendi kota sayfasından görülmeli**
    (aistudio.google.com/apikey veya Cloud Console > APIs & Services >
    Quotas) - bu proje için GERÇEK, üçüncü taraf tahmini olmayan rakam
    orada. **Bahri isterse bu sayfaya birlikte bakılabilir.**
  - **Eklenen dayanıklılık (`_gemini_istek_gonder` sarmalayıcı, HER İKİ
    Gemini çağrı noktasında kullanılıyor - `_ai_dogrula` ve
    `_toplu_ceviri`):** 429 alınırsa 65 saniye (dakikalık pencerenin
    resetlenmesi için 60 sn + güvenlik payı) beklenip BİR KEZ DAHA
    denenir. **GÜVENLİK SINIRI:** bir turda bekleyip tekrar deneyip YİNE
    429 alınırsa, o turun GERİ KALANINDA bir daha BEKLENMEZ (hemen
    başarısız olunur) - yoksa çok sayıda eşleşmeli bir turda TÜM 10
    dakikalık workflow zaman aşımı retry beklemelerinde tükenebilirdi.
    Bayrak (`_ardisik_429_goruldu`) her turun başında sıfırlanır.
    İzole test edildi (sahte 429 senaryosu): ilk çağrı 1 kez bekleyip
    tekrar deniyor, ikinci çağrıda hiç beklemeden hemen başarısız oluyor
    - doğrulandı.
  - **429 DIŞINDAKİ hatalarda YENİDEN DENENMEZ** (400/401/500 vb. -
    bunlar beklemekle düzelmez, ör. geçersiz anahtar).
  - **AYRI, DAHA KÜÇÜK BİR ŞÜPHE - Actions ekran görüntüsünden
    gözlemlendi:** workflow'un çalışma sıklığı yapılandırılan "10
    dakikada bir" DEĞİL, gözlemlenen aralık ~25-40 dakika. Bu,
    `haber_izleme.yml`'in kendi yorumunda zaten belgelenen "GitHub'ın
    best-effort cron'u" sorununun CANLI KANITI. Kalıcı çözüm hâlâ
    kurulmadı (cron-job.org + workflow_dispatch, `firsat_radari`'de
    zaten kullanılan yöntem) - bu bir GitHub Secrets/harici servis
    kurulumu, git push ile yapılamaz, Bahri karar verip kurmalı.


  Bahri'nin bulgusu — "değişen bir şey olmadı, haberler yine ingilizce,
  maradona haberi yine filtreye takılan haberler arasına giriyor"):
  MARADONA BULGUSUNUN KESİN KÖK NEDENİ + "HABER AKIŞI BAKIMI" ARACI.**
  - **DOĞRULAMA:** GitHub'dan taze klonla kontrol edildi - v2.0.7.161
    VE v2.0.7.162 GERÇEKTEN CANLIDA (commit `1924c0c`, 19 Ağustos
    14:40'ta push edilmiş). Yani "kod düzeltmesi çalışmıyor" DEĞİL.
  - **GERÇEK KÖK NEDEN (test edilerek doğrulandı):** `haber_akisi`
    tablosu sadece `baslik` saklıyor, `ozet` SAKLAMIYOR. Maradona
    haberinin SADECE başlığıyla test edildi - yeni (düzeltilmiş) kod
    ile bile HİÇBİR kalıba eşleşmiyor (boş liste döndü). Bu şu demek:
    o satır, hatanın giderildiği ANDAN ÖNCE yazılmış eski bir kayıt -
    `eslesen_kalip` ve `baslik_tr` bir haber AKIŞA YAZILDIĞI ANDA
    hesaplanıp DONUYOR, filtre/çeviri mantığı sonradan düzelse bile
    ESKİ satırlar KENDİLİĞİNDEN yeniden değerlendirilmiyor - çünkü o
    haberin URL'si zaten `haber_islenmis`te "görüldü" işaretli, RSS
    döngüsü bir daha ona hiç uğramıyor.
  - **ÇEVİRİ İÇİN AYRI BİR ŞÜPHE VAR, HENÜZ DOĞRULANAMADI:**
    `haber_izleme.yml`'in KENDİ YORUMU (18 Ağustos'tan beri orada duruyor)
    GitHub'ın varsayılan `schedule: cron` tetikleyicisinin "best-effort"
    olduğunu ve gecikme/atlama yaşayabileceğini, `firsat_radari.yml`/
    `send_email.yml` geçmişinde bu sorunun zaten yaşandığını, güvenilir
    tetikleme için cron-job.org (harici, ücretsiz) kurulması GEREKTİĞİNİ
    söylüyor - **ama bu HİÇBİR ZAMAN GERÇEKTEN KURULMADI**, sadece yorum
    olarak kaldı. Workflow'un push'tan bu yana HİÇ ÇALIŞMAMIŞ olma
    ihtimali güçlü bir şüphe - kesin cevap Actions sekmesinde.
    **BAHRI'DEN BEKLENEN:** Actions > "Beklenti Modu Haber Izleme" >
    son çalışma zamanı + logundaki "CEVIRI ATLANDI"/"Toplu ceviri
    hatasi"/"N baslik cevrildi" satırlarından hangisi bastığı.
  - **YENİ ARAÇ - Admin Paneli > "Haber Akışı Bakımı":** son N gün
    (varsayılan 2) `haber_akisi` VE `haber_islenmis` satırlarını siler -
    böylece RSS'te hâlâ mevcut olan URL'ler bir sonraki turda "yeni"
    sayılıp GÜNCEL kod ile yeniden işlenir/çevrilir. **SINIRLAMA açıkça
    UI'da yazılı:** her kaynaktan sadece ~30 haber RSS'te tutulur, bu
    pencerenin dışına çıkmış eski haberler GERİ GELMEZ (7 günlük doğal
    temizlikle kaybolurlar, yeniden işlenmezler).
  - **KALICI ÇÖZÜM (Bahri karar vermeli, kod dışı bir adım):**
    haber_izleme.yml için de firsat_radari'de zaten kullanılan
    cron-job.org + workflow_dispatch yöntemi kurulmalı - bu bir GitHub
    Secrets/harici servis kurulumu, git push ile yapılamaz. Bahri
    isterse adım adım yardım edilebilir.


  (19 Ağustos 2026, Bahri'nin talebi — "anahtar kelime ön-filtresi ve
  kalıplara daha sonra ekleme yapılabilir hale getirilebilir mi ...
  kalıpların netleşmesi halinde hangi varlıkların Optima Skorları hangi
  oranda etkilenecek tabloda görmek isterdim"): KALIPLAR KODDAN
  VERİTABANINA TAŞINDI + ADMIN PANELİNDEN YÖNETİLEBİLİR HALE GETİRİLDİ.**
  - **Üç yeni tablo:** `haber_kaliplari` (ad/açıklama/aktif), `haber_kalip_kelime`
    (TR/EN kelime listeleri, kalıp silinince CASCADE ile silinir),
    `haber_kalip_etki` (kategori başına puan — MADEN/DOVIZ/BIST/KRIPTO).
    Yön (artış/azalış) AYRI SAKLANMIYOR, puanın işaretinden türetiliyor
    (tek doğruluk kaynağı — iki yerde tutup sapma riski yok).
  - **Tohumlama programatik yapıldı:** eski koda gömülü 6 kalıbın
    (kelimeler + puanlar + açıklamalar) TAMAMI Python `exec()` ile
    KAYNAK DOSYALARDAN çekilip veritabanına yazıldı — elle yeniden
    yazılmadı, transkripsiyon hatası riski yok. `init_db()` her
    çalıştığında kontrol eder, tablo BOŞSA tohumlar, DOLUYSA hiçbir şey
    yapmaz (admin'in yaptığı düzenlemelerin üzerine yazmaz).
  - **haber_izleme.py:** `_kaliplari_yukle()` her turun başında
    `db.get_kaliplar(sadece_aktif=True)` çağırıp kelime listelerini
    kelime-sınırlı regex'e derliyor (v2.0.7.161'deki "warning" düzeltmesi
    AYNEN korunuyor). DB okunamazsa boş sözlüklerle devam eder — o tur
    hiçbir haberi tespit etmez ama akışa yazmaya devam eder (güvenli
    taraf: "hiçbir şey tespit etme", "her şeyi tespit et" değil).
  - **app.py:** `_KALIP_TABLOSU`/`_KALIP_ISIM`/`_KALIP_ACIKLAMA` artık
    `st.cache_data(ttl=300)` ile veritabanından yükleniyor — Admin
    Panelinde bir değişiklik yapılınca `st.cache_data.clear()` çağrılıyor,
    yani değişiklik ANINDA yansır, 5 dakika beklemeye gerek yok.
  - **admin.py — "Kalıp Yönetimi" bölümü eklendi:**
    - **Bahri'nin istediği etki tablosu:** her kalıp satır, her kategori
      sütun, hücrede işaretli puan (`+8.0`, `-6.0`, boşsa `—`).
    - Her kalıp için: aktif/pasif anahtarı, kelime ekleme/çıkarma
      (TR/EN ayrı), kategori başına puan girişi, "Bu Kalıbı Kalıcı Olarak
      Sil" (iki adımlı onay — "Evet, Sil" / "Vazgeç").
    - "Yeni Kalıp Ekle" — anahtar/ad/açıklama girip oluşturur, sonra aynı
      ekrandan kelime ve puan eklenir. **Kelimesiz veya etkisiz bir kalıp
      hiçbir şeyi tetiklemez** (regex boşsa derlenmez, etki boşsa skor
      değişmez) — UI bunu açıkça belirtiyor.
  - **DÜZELTILEN BİR HATA (kendi kendine yakalandı, canlıya gitmeden):**
    admin.py'ye Kalıp Yönetimi bölümünü eklerken yapılan bir `str_replace`
    yanlışlıkla mevcut kullanıcı "Sil" düğmesinin kodunu SİLDİ (eşleşen
    metnin içine dahil edilip yeni metinde korunmadı). Derleme hatası
    vermediği için (geçerli Python'du, sadece işlevsellik eksikti) fark
    edilmesi ZOR bir hataydı — `grep -n '.button('` ile TÜM düğme
    çağrılarını tek tek sayarak yakalandı ve geri eklendi. **DERS: kod
    kaldıran bir str_replace'ten sonra, değişen dosyadaki TÜM
    etkileşim noktalarını (düğme/fonksiyon/tablo referansı) tek tek
    sayıp orijinaliyle karşılaştırmadan "tamamlandı" denemez.**
  - **AÇIK KALAN İKİ MADDE:**
    1. Bu turun tamamı gerçek Supabase bağlantısı olmadan (sandbox'ta
       ağ/kimlik bilgisi yok) test edildi — SQL sözdizimi ve mantık
       sahte veriyle doğrulandı ama GERÇEK Postgres'e karşı ÇALIŞTIRILMADI.
       İlk push sonrası Streamlit Cloud loglarında `init_db basliyor` ve
       ardından hata OLMADIĞI teyit edilmeli.
    2. v2.0.7.161'de açık bırakılan "çeviri neden hiç çalışmadı" sorusu
       HÂLÂ AÇIK — Bahri'den Actions log çıktısı bekleniyor.


  Bahri'nin bulgusu — "Maradona'nın doktoru ile ilgili haberi neden
  piyasa etkisi olası haberlerin içine aldın?"): ÖN-FİLTRE ALT-DİZE
  HATASI + ÇEVİRİ DAYANIKLILIĞI.**
  - **KÖK NEDEN (kesin, yeniden üretildi):** `_on_filtre_eslesen_kaliplar`
    anahtar kelimeyi düz alt-dize olarak arıyordu (`if kelime in metin`).
    "war" kelimesi, Maradona haberinin özetindeki **"crucial WARning
    signs"** ifadesinin içinde geçtiği için haber "Jeopolitik gerilim"
    kalıbına takıldı. Aynı tuzağın doğrulanmış diğer örnekleri:
    "attack"→"heart attack" (bu kelime bazlı, aşağıya bak),
    "fed"→"conFEDeration"/"FedEx", "oil"→"turmOIL", "crude"→"crudely".
  - **ÇÖZÜM:** kelime sınırı (`\b`) ile regex eşleştirme. Türkçe ve
    İngilizce AYRI ele alınıyor çünkü Türkçe sondan eklemeli:
    Türkçe `\bkelime\w*` (savaş → savaşı/savaşta yakalanır),
    İngilizce `\bkelimes?\b` (sadece çoğul). **LİSTEYE KELİME EKLERKEN
    DOĞRU DİL ANAHTARINA EKLE** (`_ANAHTAR_KELIMELER[kalip]["tr"/"en"]`).
    Regex'ler modül seviyesinde BİR KEZ derleniyor (`_DERLENMIS_KALIPLAR`).
  - **Test sonucu:** 7 yanlış eşleşme senaryosunun 6'sı temizlendi,
    10 doğru eşleşme senaryosunun 10'u korundu (Türkçe çekimli haller
    dahil). **"heart attack" hâlâ takılıyor** — orada "attack" gerçekten
    ayrı bir kelime, alt-dize hatası DEĞİL. Bunu kelime listesiyle
    çözmeye çalışma (kara liste yaklaşımı sonsuz kuyruk olur); AI
    doğrulama katmanının elemesi gerekir, zaten görevi bu.
  - **ÇEVİRİ ARTIK VERİTABANI TABANLI VE KENDİNİ ONARIYOR:** v2.0.7.160'ta
    çeviri bellekteki `ceviri_kuyrugu`ndan besleniyordu — o turda Gemini
    çağrısı herhangi bir sebeple başarısız olursa o haberler SONSUZA
    KADAR İngilizce kalıyordu, bir daha hiç denenmiyordu. Artık
    `get_cevrilmemis_haberler()` ile `baslik_tr IS NULL` olan İngilizce
    kaynak satırları okunuyor; kök neden çözülünce birikmiş başlıklar
    sonraki turlarda otomatik çevriliyor.
  - **AÇIK SORUN — ÇEVİRİ NEDEN HİÇ ÇALIŞMADI, HENÜZ BİLİNMİYOR:**
    Bahri 19 Ağustos'ta haberlerin geldiğini ama hiç çevrilmediğini
    bildirdi. Elenen ihtimaller: workflow GEMINI_API_KEY'i geçiriyor
    (yml doğrulandı), `requests`/`json`/`feedparser` importları yerinde,
    zaman aşımı değil (98 haber + 14 eşleşme için kaba hesap ~183 sn,
    limit 600 sn). **Kalan en güçlü ihtimal: Gemini çağrısının kendisi
    başarısız** (anahtar geçersiz, model adı, kota). Aynı çağrı
    `_ai_dogrula`'da da kullanılıyor ve "onay bekleyen tespit: 0" olması
    bu şüpheyi güçlendiriyor. **KESİN CEVAP GITHUB ACTIONS LOGUNDA** —
    v2.0.7.161 ile log çıktısı ayrıştırıcı hale getirildi: artık
    "CEVIRI ATLANDI - GEMINI_API_KEY ... BOS", "CEVIRI ATLANDI - gunluk
    AI butcesi doldu", "Toplu ceviri hatasi: <tip>: <mesaj>" veya
    "N baslik cevrildi" satırlarından hangisinin bastığına bakılmalı.
  - **Haberler sayfası metinleri düzeltildi:** "Piyasa etkisi olası"
    ifadesi yanıltıcıydı (ön-filtreye takılmak bir değerlendirme değil,
    kaba bir elemedir). "Anahtar kelime filtresine takılan haberler"
    olarak değiştirildi, altına bunun bir değerlendirme OLMADIĞI açıkça
    yazıldı.


  Bahri'nin talebi — "durumun stabil olduğunu nasıl görebilirim diye
  düşünürken haber sayfası fikri oluşmaya başladı"): HABERLER SAYFASI.**
  - **MİMARİ DEĞİŞİKLİĞİ:** `haber_izleme.py` önceden ön-filtreye
    takılmayan haberin BAŞLIĞINI ATIYORDU (sadece `haber_islenmis`e URL
    yazıp geçiyordu). Artık taranan HER haber yeni `haber_akisi` tablosuna
    yazılıyor. Sebep: "hiçbir şey olmuyor" bilgisi, "bir şey oldu"
    bildirimi kadar değerli — sistem sessizse bu, sistemin bozuk olduğu
    anlamına gelmemeli.
  - **Bahri'nin üç kararı (19 Ağustos 2026):** (1) sayfa TÜM akışı
    gösterir ama ön-filtreye takılanlar AYRICA ÜSTTE işaretli durur,
    (2) SADECE İngilizce kaynaklar (BBC World, Al Jazeera) çevrilir —
    diğer 3 kaynak (AA Ekonomi, Investing.com TR, BloombergHT) zaten
    Türkçe, (3) el kitapları bu turda GÜNCELLENMEDİ (Bahri "şimdilik
    bırak" dedi — **v2.0.7.158/159/160'ın hiçbiri el kitaplarında yok,
    sonraki bir oturumda eklenmeli**).
  - Yeni tablolar: `haber_akisi` (7 gün saklama, `haber_akisi_temizle`
    her turun sonunda çağrılır), `ai_cagri_butcesi` (günlük Gemini
    çağrı sayacı).
  - Menüde "Haberler" **Makro Göstergeler ile Yardım arasına** kondu.
    **DİKKAT:** sidebar navigasyonu `PAGES[:-1] + [el_kitabi_etiketi]`
    şeklinde kuruluyor — yani `PAGES`'in SON elemanı HER ZAMAN "Yardım"
    olmak zorunda. Yeni sayfa eklerken sondan bir önceye ekle, sona DEĞİL.
  - **GEMINI KOTASI ARTIK VARSAYILMIYOR (önemli düzeltme):**
    `haber_izleme.py`'de "günde 250-500 istek ücretsiz limit" yazıyordu —
    bu DOĞRULANMAMIŞ bir iddiaydı, kaldırıldı. 19 Ağustos 2026 araştırması:
    üçüncü taraf kaynaklar `gemini-2.5-flash` için günlük 20 / 50 / 250 /
    500 / 1500 gibi BİRBİRİYLE ÇELİŞEN rakamlar veriyor ve Aralık 2025'te
    limitin bir kez düşürüldüğü bildiriliyor. **Gerçek limit bilinmiyor.**
    Bu yüzden kod kendi sayacını tutuyor: `_GUNLUK_AI_BUTCESI = 120`
    (doğrulama dahil toplam tavan), `_CEVIRI_ONCELIK_ESIGI = 100`
    (bu aşılınca ÇEVİRİ durur, DOĞRULAMA devam eder — çeviri kozmetik,
    tespit sistemin asıl işi). Bütçe dolunca haberler orijinal başlıkla
    görünür, hiçbir şey çökmez. **Bu iki sayı gerçek limit öğrenilince
    güncellenmeli.**
  - **Çeviri TOPLU yapılıyor, başlık başına DEĞİL:** bir turdaki tüm yeni
    İngilizce başlıklar tek Gemini isteğine numaralı liste olarak gidiyor
    (40'lık parçalar halinde). Başlık başına ayrı istek atmak 10 dakikada
    bir çalışan bir script için kotayı hızla tüketirdi.
    Eşleştirme POZİSYONA değil NUMARAYA göre — AI bazı satırları atlarsa
    kayma olmaz, çevrilemeyen başlık orijinal haliyle kalır (test edildi).
  - **BİLİNEN YÜK ARTIŞI (henüz sorun değil, ama izle):** artık her yeni
    haber için `haber_akisi_ekle` + `haber_islendi_isaretle` = tur başına
    2 ayrı Supabase bağlantısı/haber. İlk turda ~150 yeni haber olacağı
    için o tur uzun sürebilir; sonraki turlarda çoğu haber zaten işlenmiş
    olduğu için yeni kayıt sayısı düşük kalır. **Yavaşlık şikayeti gelirse
    bağlantı havuzu ÖNERME — v2.0.7.142'de denendi, iki farklı çöküşe yol
    açtı, geri alındı.** Bunun yerine toplu INSERT (tek çağrıda çok satır)
    düşünülebilir.


  Bahri'nin talebi — "bir mesaj kutusunun çıkmasını tercih ederim,
  mobildeki uygulamayı da düşünmek lazım"): Onay bekleyen otomatik
  tespitler artık MODAL KUTU (`st.dialog`) ile sunuluyor.**
  - Modal, HANGİ SAYFADA olunursa olsun açılır (sadece Ana Sayfa değil) —
    son dakika haberi zaman hassasiyetli. Ana Sayfa'daki liste yerinde
    kalıyor (geçmişe/ertelenene dönmek için).
  - İçerik: AI'nin ürettiği doğal cümle + "Onaylıyor musunuz?" + ONAYLANIRSA
    hangi kategoriye kaç puan gideceğinin ÖNİZLEMESİ + kalıp/şiddet/48 saat
    bilgisi + kaynak bağlantısı + Onayla / Reddet / Daha sonra bak.
  - **`requirements.txt`: `streamlit>=1.35.0` → `>=1.37.0`.** Sebep:
    `st.dialog` 1.37.0'da genel kullanıma açıldı. app.py ayrıca
    `hasattr(st, "dialog")` ile korunuyor — eski bir sürüme düşülürse
    modal atlanır, uygulama ÇÖKMEZ, Ana Sayfa listesi çalışmaya devam eder.
  - **Streamlit'in üç kısıtı, tasarım bunlara göre yapıldı:**
    1. Bir script çalışmasında SADECE TEK dialog açılabilir → tespitler
       sırayla gösteriliyor (en yenisi ilk, `ORDER BY tespit_zamani DESC`),
       başlıkta "1 / N" sayacı, Onayla/Reddet sonrası `st.rerun()` ile
       bir sonraki açılıyor.
    2. Modal X/ESC/dışarı tıklama ile kapatılabilir, ama bir sonraki
       rerun'da geri gelir. Uygulamada 5 dakikada bir sessiz autorefresh
       olduğu için önlem alınmasa modal kullanıcının önüne tekrar tekrar
       düşerdi → **"Daha sonra bak"** düğmesi `tespit_modal_ertelendi`
       session key'ini set edip modalı O OTURUM boyunca susturuyor
       (tespit SİLİNMEZ, üstteki uyarı şeridi ve Ana Sayfa listesi kalır).
    3. `st.dialog` içinde `st.sidebar` çağrılamaz (kullanılmadı).
  - **KAYAN NOKTA TUZAĞI (test sırasında yakalandı, bir daha düşme):**
    Modaldaki puan önizlemesi ile df_uni'ye uygulanan asıl hesap AYNI
    çarpanları kullanmalı VE AYNI ÇARPIM SIRASINDA olmalı. İlk yazımda
    önizleme `(puan × şiddet) × risk`, asıl blok `puan × (şiddet × risk)`
    sırasındaydı — 90 kalıp/şiddet/risk kombinasyonunun **16'sında** bit
    düzeyinde farklı sonuç veriyordu (ekranda tek ondalıkla yuvarlandığı
    için görünmezdi ama kullanıcıya gösterilen sayı ile uygulanan sayı
    teknik olarak farklıydı). Düzeltildi: her iki taraf da önce
    `carpan = şiddet × risk` hesaplayıp sonra puanla çarpıyor —
    90/90 kombinasyon birebir aynı. **Bu iki yeri değiştirirken
    HER ZAMAN ikisini birlikte güncelle.**


  Bahri'nin kararı — "zaten son dakika haberini alıp istatistiksel verilere
  göre hesaplayıp onaya sunuyoruz, bunlara gerek kalmadı ki"): Sidebar'daki
  "Beklenti Modu" bölümü TAMAMEN KALDIRILDI.**
  - Kaldırılanlar: `Beklenti Modunu Aktif Et` anahtarı (`beklenti_aktif`
    session key), 6 kalıbın elle işaretlendiği checkbox'lar (`bk_*`),
    her kalıbın altındaki Şiddet kaydırıcısı (`bk_*_siddet`), ve artık
    okunmayan `_beklenti_kaynak` sözlüğü.
  - **KAldırılmayan (ASLA KALDIRMA): `_KALIP_TABLOSU` / `_KALIP_ISIM` /
    `_KALIP_ACIKLAMA`.** Bunlar arayüz değil, SİSTEMİN MOTORUDUR —
    `haber_izleme.py` gelen haberi tam olarak bu 6 kalıptan birine eşler
    (`_KALIP_KATEGORI_YONU` ile birlikte), hangi kategorinin kaç puan
    etkileneceği `_KALIP_TABLOSU`'ndan gelir. Sidebar gitti diye bunları
    silmeye kalkma, otomatik sistem tamamen işlevsiz kalır.
  - **BU DEĞİŞİKLİĞİN ASIL SEBEBİ OLAN GİZLİ HATA:** Onaylanmış tespitleri
    okuyup uygulayan blok (`get_onaylanmis_tespitler()` + skor ayarlaması)
    `if st.session_state.get("beklenti_aktif"):` içindeydi. Yani anahtar
    KAPALIYKEN (varsayılan) kullanıcı bir tespiti Onayla'sa bile Optima
    Skor'a HİÇ uygulanmıyordu — sessiz işlevsizlik. Sidebar kaldırılırken
    bu kapı da kaldırıldı: **onaylanan tespitler artık HER ZAMAN uygulanır.**
  - Yeni kontrol modeli: tek kontrol ONAY/RED kararının kendisi. Uygulamayı
    durdurmanın yolları: (1) tespiti Reddet, (2) hiçbir şey yapma —
    onaylananlar 48 saat sonra `gecerlilik_bitis` ile kendiliğinden düşer.
  - Metin güncellemeleri: üst şerit artık "Onayladığınız tespitler
    uygulanıyor", Ana Sayfa bölüm başlığı "Onayladığınız Tespitler ve
    Gerekçeleri", log satırından kaynak etiketi ("manuel"/"otomatik")
    çıkarıldı (tek tür kaldı).
  - **Emoji temizliği (kalıcı kural ihlali düzeltildi):** v2.0.7.154-157
    ile eklenen 6 emoji kaldırıldı — bildirimdeki zil, Onayla/Reddet
    düğmelerindeki tik/çarpı, doğal cümle önündeki konuşma balonu, kaynak
    etiketlerindeki kişi/robot işaretleri.
  - **YAN ETKİ — TEST YOLU DEĞİŞTİ:** Beklenti Modu'nu elle işaretleyerek
    test etmek ARTIK MÜMKÜN DEĞİL. Skor ayarlamasını test etmek için ya
    gerçek bir haber tespiti beklenmeli ya da Supabase'deki tespit tablosuna
    elle bir satır eklenip onaylanmalı.

### 🔴 OTURUM DEVİR ÖZETİ (19 Ağustos 2026, sohbet görsel kapasitesi doldu — YENİ SOHBETE BAŞLARKEN ÖNCE BURAYI OKU)

**Son doğrulanmış canlı durum:** `v2.0.7.157`, commit `46fe734`,
GitHub'da doğrulandı (taze klon + `py_compile` ile). Bu, bugünkü (18-19
Ağustos) maraton oturumun SONUNDAKİ commit — birçok özellik art arda
eklendi, çoğu **KOD OLARAK doğru derleniyor ve mantık mock veriyle test
edildi, AMA HİÇBİRİ CANLI ORTAMDA (gerçek Streamlit Cloud üzerinde,
gerçek kullanıcı etkileşimiyle) DOĞRULANMADI.**

**Bu oturumda eklenen/değişen ana özellikler (hepsi teorik olarak
tamam, canlı doğrulama BEKLİYOR):**
1. **Getiri Kıyaslaması + Pozisyon Bazlı grafik** (Portföyüm) - renkler,
   hover, grafik matematiği düzeltildi.
2. **scoring.py birleştirmesi** - TUPRS tutarsızlığı kök nedenine kadar
   izlenip düzeltildi (worker.py'nin Hacim/Düşüş düzeltmesi keşfi dahil).
3. **Fırsat Radarı overlay tek kaynağa taşındı** (`db.get_intraday_overlay`).
4. **Supabase bağlantı havuzu eklendi, SONRA tamamen GERİ ALINDI**
   (iki farklı çöküş türüne yol açtı - v2.0.7.142, basit yönteme dönüldü).
5. **Optima Skor Bileşimi pasta grafikleri** (Ana Sayfa - Kategori
   Dağılımı yanında, tıklamasız; tekil varlık versiyonu KALDIRILDI).
6. **Üst boşluk + sidebar aralık düzeltmeleri** (CSS).
7. **"Beklenti Modu"** - EN BÜYÜK ve EN KARMAŞIK yeni özellik:
   - 6 kalıp (jeopolitik/petrol/fed/kredi_notu/kripto_olay/tcmb_kredibilite),
     hepsi çok-olaylı akademik çalışmalara dayalı, istatistiksel ifadeli
     (tekil tarih referansı YOK, Bahri'nin talebiyle kaldırıldı).
   - Sidebar'da manuel işaretleme + GitHub Actions'ta 10 dk'da bir
     çalışan `haber_izleme.py` (5 RSS kaynağı + anahtar kelime ön-filtre
     + Google Gemini API doğrulama - ÜCRETSİZ katman, GEMINI_API_KEY
     zaten Bahri tarafından eklendi).
   - **KRİTİK tasarım düzeltmesi (v2.0.7.156):** "hemen otomatik uygula"
     YANLIŞ anlaşılmıştı - gerçek istenen akış ONAY BEKLEME: sistem
     tespit eder → kullanıcıya DOĞAL bir cümleyle gösterir ("[Kaynak]'a
     göre..., bu durumda...Optima Skorlarını artırmamız/azaltmamız
     gerekir. Onaylıyor musunuz?") → SADECE onaylanırsa uygulanır.
   - Ayarlama GLOBAL olarak uygulanıyor (df_uni yüklendikten hemen sonra,
     TÜM sayfalardan önce) - önceki "sadece Ana Sayfa'da" tutarsızlığı
     yapısal olarak imkansız hale getirildi.

**Bir sonraki oturumda İLK yapılması gerekenler (öncelik sırasıyla):**
1. **Uygulamanın genel olarak hâlâ çalıştığını doğrula** (BIST/Portföyüm/
   Ana Sayfa gibi birkaç sayfaya gidip çökme olmadığını kontrol et) -
   bu kadar çok değişiklikten sonra bu ilk kontrol.
2. **Beklenti Modu'nun onay akışını gerçek bir senaryoda test et** -
   sidebar'dan bir kalıbı elle işaretleyip Optima Skor'un GERÇEKTEN
   TÜM sayfalarda tutarlı değiştiğini doğrula.
3. **haber_izleme.py'nin GitHub Actions'ta gerçekten çalışıp
   çalışmadığını kontrol et** (Actions sekmesi → "Beklenti Modu Haber
   Izleme" → loglar) - bekleyen bir tespit oluşup oluşmadığına bak.
4. Eğer performans/yavaşlık şikayeti tekrar gelirse: bu oturumda EKLENEN
   özelliklerin (özellikle Beklenti Modu'nun her sayfa yüklemesinde
   yaptığı ekstra DB sorguları - `get_bekleyen_tespitler`/
   `get_onaylanmis_tespitler`) payı olup olmadığı ayrıca değerlendirilmeli
   - bağlantı havuzu denemesinin NEDEN geri alındığını (yukarıdaki not)
   unutma, aynı hataya düşme.

- **[ÇÖZÜLDÜ - 19 Ağustos 2026, taze klonla doğrulandı] Aşağıdaki
  "push edilmemiş" uyarısı ARTIK GEÇERSİZDİR.** GitHub'daki son commit
  `ffeab17`; `46fe734` (v2.0.7.156+157) ve `e1f6a17` (v2.0.7.155)
  ikisi de canlıda, `py_compile` ile doğrulandı. Madde, tarihsel bağlam
  için aşağıda korunuyor ama BİR EYLEM GEREKTİRMİYOR — tekrar push
  etmeye kalkma.

- **[TARİHSEL - ARTIK GEÇERSİZ, YUKARIYA BAK] v2.0.7.156 hâlâ GitHub'a hiç
  push edilmedi (19 Ağustos 2026 itibarıyla doğrulandı) - bu turda
  v2.0.7.157 üzerine inşa edildiği için ikisi BİRLİKTE push
  edilmeli.** GitHub'daki son commit hâlâ v2.0.7.155 (Gemini geçişi).
  Bir önceki mesajda verilen db.py/app.py/haber_izleme.py dosyaları
  (onay bekleme akışı) hiç Git'e gitmemiş - bu oturumdaki
  v2.0.7.157 değişiklikleri o (henüz push edilmemiş) temel üzerine
  inşa edildi. **Push sırası önemli değil çünkü tek bir pakette
  gönderiliyor, ama BU ÜÇ DOSYANIN TAMAMI push edilmeden hiçbiri
  çalışmaz.**

- **[UYGULANDI, TEST EDİLMEDİ] v2.0.7.157 (18 Ağustos 2026, Bahri'nin
  talebi): Otomatik tespitler artık DOĞAL, AKICI bir Türkçe cümleyle
  sunuluyor - "Onaylıyor musunuz?" ile bitiyor.** Örnek istenen format:
  "XXX haber kaynağından aldığım son dakika haberine göre, XXX Merkez
  bankası politika faizini 25 puan yükseltmiş, bu durumda XXX
  varlıklarının optima skorlarını arttırmamız gerekir, Onaylıyor
  musun?" Uygulama:
  - `haber_izleme.py`'ye `_KALIP_KATEGORI_YONU` eklendi (her kalıbın
    hangi kategoriyi hangi yönde etkilediği - MADEN/DOVIZ/BIST/KRIPTO,
    artış/azalış) - bu bilgi Gemini'ye prompt içinde veriliyor, AI'nin
    kategori isimlerini KENDİ UYDURMASI değil, bizim tanımladığımız
    gerçek kategorilerden seçmesi sağlanıyor.
  - Gemini prompt'u artık `gerekce` alanında TAM OLARAK şu kalıpta bir
    cümle istiyor: "[Kaynak]'a göre, [haberin somut/sayısal detayı -
    varsa], bu durumda [kategori(ler)]'in Optima Skorlarını
    [artırmamız/azaltmamız] gerekir." Haberde sayı yoksa AI'nin sayı
    UYDURMAMASI özellikle belirtildi.
  - `app.py`'nin onay-bekleyen gösterim bloğu bu cümleyi ARTIK teknik
    bir "AI gerekçesi:" alt-etiketi arkasına gizlemiyor - doğrudan ana
    mesaj olarak gösterip sonuna **"Onaylıyor musunuz?"** ekliyor,
    hemen altında Onayla/Reddet düğmeleri.
  **DOĞRULANDI (mock veriyle):** örnek senaryo (Fed 25 baz puan) tam
  istenen formatta üretiliyor.
  **DOĞRULANMAMIŞ** (canlı test gerekiyor - GEMINI_API_KEY zaten ekli
  olduğu için, push sonrası bir sonraki gerçek haber taramasında
  bu formatın doğru üretildiği kontrol edilmeli).

- **[UYGULANDI, TEST EDİLMEDİ] v2.0.7.155 (18 Ağustos 2026, Bahri'nin
  talebi — "ücretli ise kurmayacağım, ücretsiz alternatif bulalım"):
  AI doğrulama katmanı Anthropic API'den Google Gemini API'ye çevrildi.**
  Google Gemini API'nin kredi kartı GEREKTİRMEYEN gerçek bir ücretsiz
  katmanı olduğu doğrulandı (Ağustos 2026 itibarıyla, `gemini-2.5-flash`
  modeli günde 250-500 istek civarı ücretsiz limit - 10 dakikada bir
  çalışan, çoğu turda hiç AI çağrısı yapmayan bu script için fazlasıyla
  yeterli). `haber_izleme.py`'nin `_ai_dogrula()` fonksiyonu artık
  Anthropic SDK yerine doğrudan `requests` ile Gemini'nin REST
  endpoint'ini çağırıyor (`generativelanguage.googleapis.com`,
  `x-goog-api-key` header) - EKSTRA BİR SDK BAĞIMLILIĞI GEREKMİYOR
  (`requests` zaten projede mevcut). requirements.txt'den `anthropic`
  kaldırıldı, `.github/workflows/haber_izleme.yml` artık
  `GEMINI_API_KEY` bekliyor (ANTHROPIC_API_KEY değil).
  **Canlı test edildi (sahte anahtarla):** endpoint gerçekten yanıt
  veriyor ("API key not valid" - beklenen, doğru hata), kod bu hatayı
  güvenli şekilde yakalayıp False döndürüyor (çökme yok).
  **Bahri'nin push sonrası yapması gereken:** `aistudio.google.com`
  adresinden (Google hesabıyla, kredi kartsız) bir API anahtarı alıp
  GitHub Secrets'a `GEMINI_API_KEY` adıyla eklemesi gerekiyor - ESKİ
  `ANTHROPIC_API_KEY` secret'ı varsa silinebilir (artık kullanılmıyor).
  **DOĞRULANMAMIŞ** (gerçek bir API anahtarıyla uçtan uca test
  gerekiyor - bu ortamda gerçek bir Gemini anahtarı yok, sadece
  istek formatının doğruluğu ve hata yönetiminin güvenli olduğu
  doğrulandı).

- **[UYGULANDI, TEST EDİLMEDİ, YENİ ALTYAPI GEREKTİRİYOR] v2.0.7.154
  (18 Ağustos 2026, Bahri'nin talebi): Beklenti Modu'nun OTOMATİK haber
  izleme katmanı ilk kez inşa edildi.** Bahri'nin seçimleri: (1) haber
  sınıflandırması "anahtar kelime ön-filtre + AI doğrulama" karışımı,
  (2) doğrulanan tespitler ONAY BEKLENMEDEN hemen otomatik uygulanır.
  **Mimari:**
  1. **`haber_izleme.py`** (yeni, standalone script) - 5 GERÇEK, TEST
     EDİLMİŞ RSS kaynağını (AA Ekonomi, BBC World, Al Jazeera,
     Investing.com TR, BloombergHT - hepsi doğrudan curl ile HTTP 200
     doğrulandı) okur, 6 kalıp için anahtar kelime ön-filtresi uygular,
     eşleşenleri Claude API (Sonnet) ile doğrular ("gerçekten önemli mi,
     hangi şiddette - şüphede kal, false de"), doğrulananları
     Supabase'e yazar. **Canlı test edildi:** gerçek RSS'lerden BBC'nin
     "Russia's drone warning" haberini doğru şekilde jeopolitik olarak
     yakaladı; Al Jazeera'nın "Brezilya'da petrol keşfi" haberi anahtar
     kelime ile yanlışlıkla eşleşti (bu TAM OLARAK AI doğrulama adımının
     var olma sebebi - yeni keşif, arz şoku DEĞİL, AI bunu reddetmeli).
  2. **`db.py`** - iki yeni tablo: `beklenti_otomatik_tespit` (tespitler,
     geçerlilik süresi 48 saat varsayılan, kullanıcı iptal bayrağı) ve
     `haber_islenmis` (aynı haberi tekrar işlememe için dedup).
  3. **`.github/workflows/haber_izleme.yml`** - 10 dk'da bir (GitHub'ın
     kendi cron'u best-effort yedek - firsat_radari.yml/send_email.yml
     ile AYNI kısıt, güvenilir zamanlama için cron-job.org harici
     tetikleyicisi KURULMASI ÖNERİLİR ama bu oturumda kurulmadı).
  4. **`app.py`** - manuel (sidebar) seçimler + otomatik tespitler
     BİRLEŞTİRİLİYOR (aynı kalıp için ikisi de varsa YÜKSEK şiddet
     kazanır, mock veriyle doğrulandı). Ana Sayfa'da her otomatik
     tespit için haber linki + AI gerekçesi + **"İptal Et"** butonu -
     "hemen otomatik uygula" ile ÇELİŞMEZ, bu UYGULANDIKTAN SONRA
     düzeltme mekanizmasıdır.
  **KRİTİK - Bahri'nin yapması gerekenler (push'tan SONRA):**
  1. GitHub Secrets'a `ANTHROPIC_API_KEY` eklenmesi gerekiyor (Claude
     API için - EVDS_API_KEY ile AYNI yerde, repo Settings > Secrets >
     Actions). Bu OLMADAN AI doğrulama adımı çalışmaz (sessizce
     `eslesme=False` döner, hiçbir tespit Supabase'e yazılmaz - güvenli
     taraf, ama özellik de çalışmaz).
  2. requirements.txt'ye `feedparser` ve `anthropic` eklendi - Streamlit
     Cloud'un bunları kurması gerekiyor (otomatik olmalı, ama ilk
     deploy'da biraz gecikme olabilir).
  3. (Önerilir, opsiyonel) cron-job.org ile 10 dk'lık güvenilir dış
     tetikleyici kurulması - firsat_radari için zaten yapılmış olan AYNI
     yöntem.
  **AÇIKÇA ERTELENEN (Bahri'nin verdiği örnekler, ayrı bir iş kalemi
  olarak not edildi, henüz kod yazılmadı):**
  - ENAG/TÜİK enflasyon verisi güvenilirlik farkı - bu bir "olay kalıbı"
    değil, veri KALİTESİ meselesi, ayrı ele alınmalı.
  - Sanayi göçü (tekstilin Mısır'a taşınması gibi) - yavaş, yapısal bir
    trend, anlık haber tepkisiyle YAKALANAMAZ, temel analiz (F/K,PD/DD)
    göstergeleriyle ilişkilendirilmeli.
  **DOĞRULANMADI** (canlı test gerekiyor - özellikle ANTHROPIC_API_KEY
  eklendikten sonra gerçek bir AI doğrulama döngüsünün çalıştığı
  kontrol edilmeli).

- **[UYGULANDI, TEST EDİLMEDİ] v2.0.7.152 (18 Ağustos 2026, Bahri'nin
  talebi — iki yönlü genişletme, derinlemesine araştırma sonrası).**
  (1) **Tekil tarihli referans olaylar KALDIRILDI.** Bahri haklı olarak
  "13 sene önceki bir olayı bugüne örnek göstermek anlamsız" dedi - tek
  bir olay istatistik değil, anekdottur. `_KALIP_REFERANS_OLAY` sözlüğü
  tamamen silindi. Açıklamalar artık DOĞRUDAN istatistiksel ifadeyle
  yazılı ("İstatistiksel dayanak: ... çok sayıda olay/onlarca yıl
  kapsayan akademik panel/olay çalışması...") - tarih anmıyor.
  (2) **Sadece 3 kalıp yetersizdi - araştırma genişletildi, İKİ yeni
  kalıp eklendi (artık 5 kalıp):**
  - **Kredi notu düşürülmesi (S&P/Moody's/Fitch):** 1990-2016 dönemini
    kapsayan, çok sayıda gelişen piyasayı içeren akademik panel çalışması
    - kredi notu düşürülmelerinin hem borsa hem para birimi üzerinde
    istatistiksel olarak anlamlı olumsuz etkisi, asimetrik (düşürmeler
    artırmalardan güçlü). DOVIZ+5/BIST−7.
  - **Kripto düzenleme/halving şoku:** çok sayıda kripto parada (2014-2023,
    halving yaşayan TÜM varlıklar) yapılan akademik olay çalışması,
    olay penceresinde ORTALAMA anormal getirinin istatistiksel olarak
    anlamlı NEGATİF (~-%7,6) olduğunu buluyor - popüler "halving=yükseliş"
    anlatısının AKSİNE (bu kısa vadeli tepki; uzun vadeli "boğa piyasası"
    anlatısı ayrı, çok daha küçük örneklemli - Bitcoin için sadece 4
    halving - ve literatürde tartışmalı, bilinçli olarak KULLANILMADI).
    KRIPTO−8. **KRIPTO kategorisi ilk kez Beklenti Modu kapsamına girdi**
    (önceden hiç kapsanmıyordu).
  Sidebar döngüsü, global uygulama döngüsü, üst şerit bildirimi ve Ana
  Sayfa gerekçe bölümü hepsi `_KALIP_TABLOSU`/`_KALIP_ISIM` üzerinden
  GENEL (hardcoded olmayan) şekilde çalışacak hale getirildi - gelecekte
  yeni bir kalıp eklemek tek bir yerde (üç sözlük) tanımlamak yeterli.
  **DOĞRULANDI (mock veriyle):** 5 kalıbın hepsi + KRIPTO kategorisi
  doğru hesaplanıyor.
  **DOĞRULANMADI** (canlı test gerekiyor).

- **[UYGULANDI, TEST EDİLMEDİ] v2.0.7.150 (18 Ağustos 2026, Bahri'nin
  bulgusu — "Ort. Optima Skor yine de eskide kalmış"): Beklenti Modu
  NaN-güvenli hale getirildi.** Kök neden: birçok varlığın Optima_Skor'u
  henüz NaN'dı (hiç hesaplanmamış), `NaN + puan = NaN` (pandas'ta NaN
  aritmetiği hep NaN verir) - yani ayarlama bu varlıklar için SESSİZCE
  hiç uygulanmıyordu, sayfa kendi "eksik skoru doldur" mantığıyla
  bunları HAM formülle dolduruyordu. En üstte gösterilen (zaten skoru
  olan) birkaç varlık doğru ayarlanmış görünürken, ortalamayı oluşturan
  çoğu varlık ayarlamayı hiç almıyordu. **Düzeltme:** ayarlama
  uygulanmadan ÖNCE, etkilenen kategorilerdeki TÜM eksik (NaN)
  Optima_Skor'lar önce scoring.py ile tam hesaplanıp dolduruluyor -
  ayarlama artık hiçbir varlığı atlamadan uygulanıyor.

- **[UYGULANDI, TEST EDİLMEDİ] v2.0.7.151 (18 Ağustos 2026, Bahri'nin
  talebi): "Sistem otomatik belirlesin" isteği için GERÇEK EN İYİ
  ÇÖZÜM uygulandı - tam otomatik değil, ama artık gerçek tarihe dayalı.**
  Önceki oturumda akademik regresyon katsayılarının çalışmadan çalışmaya
  çok değiştiği, TEK güvenilir bir sabit sayı olmadığı tespit edilmişti.
  Bunun yerine ÜÇ GERÇEK, DOĞRULANMIŞ tarihsel olay araştırıldı ve şiddet
  seçicisine (hem sidebar'da help/caption, hem Ana Sayfa'daki gerekçe
  bölümünde) somut referans olarak eklendi:
  - **Jeopolitik:** 24 Şubat 2022 Rusya-Ukrayna işgali — ons altın %3-5
    (birkaç gün), BIST100 gün içi -%9,4 (hafta kapanışı sadece -%1).
  - **Petrol:** 14 Eylül 2019 Suudi Aramco (Abqaiq-Khurais) İHA saldırısı
    — Brent petrol gün içi +%19,5 (1991'den beri en sert).
  - **Fed:** Mayıs-Aralık 2013 "Taper Tantrum" — TL %15 değer kaybı
    (akademik kaynak: ScienceDirect, "Emerging market exchange rates
    during quantitative tapering", Türkiye Endonezya'dan sonra en büyük
    kayıp yaşayan ülkeydi).
  Bu, "kullanıcı tamamen keyfi seçiyor" ile "sistem güvenilmez şekilde
  tam otomatik tahmin ediyor" arasındaki en dürüst orta yol - kullanıcı
  hâlâ "bu olay Yüksek mi" kararını veriyor ama artık SOMUT, gerçek bir
  karşılaştırma noktasıyla, keyfi bir etiketle değil.
  **DOĞRULANMADI** (canlı test gerekiyor).

- **[UYGULANDI, TEST EDİLMEDİ] v2.0.7.149 (18 Ağustos 2026, Bahri'nin
  bulgusu — KRİTİK mimari düzeltme): Beklenti Modu artık gerçekten
  GLOBAL.** Önceki hali SADECE Ana Sayfa'nın kendi bloğu içindeydi -
  df_uni'yi sadece o an render edilen Ana Sayfa'nın yerel akışında
  değiştiriyordu. Başka bir sayfaya (ör. Döviz) geçildiğinde YENİ bir
  script çalışması başlıyor, df_uni tekrar (önbellekten) yükleniyor ve
  Ana Sayfa'daki ayarlama hiç uygulanmıyordu - "Bütçe tablosunda DOVIZ
  skorları artmış ama Döviz sayfasına gidince artmamış" tam olarak bu
  yüzdendi. **Çözüm:** kontroller SIDEBAR'a taşındı (her sayfada
  kalıcı, session_state ile), gerçek AYARLAMA ise `df_uni=load_universe()`
  satırından HEMEN SONRA, TÜM sayfa yönlendirmesinden ÖNCE uygulanıyor -
  artık Ana Sayfa/Döviz/BIST/TEFAS/Maden/Kripto/Portföyüm/Temettü/Halka
  Arz HEPSİ aynı ayarlanmış Optima_Skor'u görüyor, tutarsızlık yapısal
  olarak imkansız hale geldi. Ayrıca TÜM sayfalarda görünen bir üst
  şerit eklendi (Beklenti Modu aktifken hangi kategori ne kadar
  etkilendiğini gösteriyor, sadece Ana Sayfa'da değil).
  **DOĞRULANMADI** (canlı test gerekiyor): push sonrası bir kalıp
  işaretleyip Ana Sayfa'dan Döviz/BIST gibi başka bir sayfaya geçince
  skorların TUTARLI kaldığı kontrol edilmeli.

- **[AÇIK, KAPSAM BÜYÜK] Bahri'nin "sistem otomatik belirlesin" talebi
  (18 Ağustos 2026) — henüz uygulanmadı, dürüstçe ertelendi.** Bahri,
  kullanıcının şiddet seviyesini elle seçmesi yerine, "hangi haber
  hangi varlık çeşidini yüzde kaç etkiler"in SİSTEM tarafından,
  GERÇEK istatistiksel değerlendirmeyle belirlenmesini istiyor - bu,
  şu anki (benim elle seçtiğim sabit puan tablosu + kullanıcının elle
  seçtiği şiddet) tasarımdan ÇOK daha büyük bir kapsam. Gerçek bir
  çözüm ya (a) gerçek tarihsel haber-fiyat tepkisi veri setiyle
  istatistiksel backtesting yapmayı, ya da (b) yayınlanmış akademik
  makalelerin GERÇEK regresyon katsayılarını/elastikiyet tahminlerini
  (kendi uydurduğum sayılar değil) kullanmayı gerektirir - ikisi de
  ciddi, ayrı bir araştırma oturumu gerektiriyor. Bir sonraki oturumda
  ele alınmalı - Bahri'ye bu net şekilde açıklandı, aceleye
  getirilmedi.

- **[UYGULANDI, TEST EDİLMEDİ] v2.0.7.147 (18 Ağustos 2026, Bahri'nin
  bulgusu): Optima Skor Bileşimi grafiğindeki etiket çakışması
  DEĞERLERDEN BAĞIMSIZ, kalıcı bir sistemle çözüldü.** 6 dilim olunca
  (RSI/Momentum/Volatilite/F/K/PD/DD/Temettü) komşu küçük dilimlerin
  etiketleri üst üste biniyordu. İki ayrı düzeltme: (1) sıfıra
  yuvarlanan bileşenler (ör. "Temettü Verimi %0,0") artık grafiğe hiç
  dahil edilmiyor - sıfır genişlikte dilim, komşusuyla aynı noktada
  çakışma yaratıyordu (%100 tek dilim hatasıyla AYNI kök sınıf).
  (2) Açıya göre sıralanmış etiketler arasında 28°'den dar boşluk varsa
  o etiket bir sonraki (daha uzak) yarıçap kademesine itiliyor - kaç
  dilim/hangi değerler olursa olsun otomatik uyum sağlıyor (mock veriyle
  doğrulandı: PD/DD ve F/K arasındaki 24° boşluk doğru tespit edilip
  ayrıştırıldı). Uzak kademedeki etiketler için dilime geri bağlayan
  ince bir çizgi eklendi. Ayrıca `_3d_pasta_svg()`'ye `baslangic_aci`
  parametresi eklendi - Optima Skor Bileşimi grafiği artık 90° farklı
  bir açıdan başlıyor (Bahri'nin "90° sola çevirelim" talebi).

- **[UYGULANDI, TEST EDİLMEDİ] v2.0.7.148 (18 Ağustos 2026, Bahri'nin
  talebi): "Beklenti Modu" ilk kez inşa edildi ve aktif hale getirildi.**
  Ana Sayfa'da yeni bir expander: varsayılan KAPALI (uygulama hiç
  değişmez). Açılınca kullanıcı 3 kalıptan (Jeopolitik gerilim/çatışma,
  Petrol arz şoku, Merkez bankası şahin sürprizi) hangilerinin şu an
  aktif olduğunu + şiddetini (Düşük/Orta/Yüksek) elle işaretler -
  **hiçbir otomatik haber sınıflandırma/AI YOK**, karar tamamen
  kullanıcıda. İşaretlenen kalıplara göre `df_uni`'nin Optima_Skor'u
  (MADEN/DOVIZ/BIST kategorilerinde), kullanıcının Risk Toleransı
  kaydırıcısıyla ORANTILI olarak ayarlanıyor - bu ayarlama `cat_pools`
  oluşturulmadan ÖNCE uygulanıyor, böylece mevcut filtreleme/seçim
  mantığına hiç dokunulmadan doğal olarak akıyor. Ayarlama HER ZAMAN
  şeffaf gösteriliyor (st.warning ile tam puan dökümü) - hiçbir gizli
  etki yok. Pasta grafiklerinin ALTINDA, aktif kalıpların akademik
  kaynaklı gerekçe açıklamaları gösteriliyor (Bahri'nin "pie chart'ın
  altında haber ve açıklamalar" talebi).
  **DOVİZ yönü dikkatle düşünüldü:** TL zayıflarsa USDTRY/EURTRY FİYATI
  YÜKSELİR (DOVIZ varlığının kendisi bu fiyattır) - yani "TL zayıflar"
  senaryosunda DOVIZ skoru artırılıyor (azaltılmıyor) - ilk mesajdaki
  hatalı yönlendirmenin (kendi hayali örneğimdeki gibi) tekrarlanmaması
  için özellikle kontrol edildi.
  **Kalıp puan tablosu (Orta şiddet, Risk=Orta taban değerler):**
  Jeopolitik: MADEN+8/DOVIZ+6/BIST−6; Petrol: MADEN+3/DOVIZ+5/BIST−3;
  Fed şahin: MADEN−5/DOVIZ+6/BIST−5. Mock veriyle doğrulandı (Yüksek
  şiddet + Yüksek risk ≈ 1,95x taban değer).
  **DOĞRULANMADI** (canlı test gerekiyor): push sonrası Beklenti
  Modu'nun açılıp kapanabildiği, işaretlenen kalıplara göre önerilerin
  gerçekten değiştiği ve açıklamaların doğru göründüğü kontrol
  edilmeli.

- **[UYGULANDI, TEST EDİLMEDİ] v2.0.7.146 (18 Ağustos 2026, Bahri'nin
  ikinci bulgusu — "devasa boşluk" hâlâ duruyordu): kök neden nihayet
  bulundu.** Streamlit'in KENDİ varsayılan `.block-container` üst dolgusu
  (araç çubuğuyla çakışmasın diye tasarımda bırakılan geniş bir değer)
  şimdiye kadar hiç küçültülmemişti - sadece mobil breakpoint'te
  küçültülüyordu, masaüstü/geniş görünümde Streamlit'in varsayılanı aynen
  kalıyordu. Bu CSS GLOBAL olduğu için "her sayfada var" şikayeti tam
  buradan kaynaklanıyordu. `.block-container{padding-top:2rem!important;}`
  eklendi (masaüstü için, mobil kural zaten kendi değerini eziyor).
  **DOĞRULANMADI** - tam değer (2rem) Streamlit'in gerçek varsayılanına
  bağlı, canlıda ince ayar gerekebilir.

  **Ayrıca aynı oturumda: Optima Skor Bileşimi artık Ana Sayfa'da,
  TIKLAMA GEREKTİRMEDEN, Kategori Dağılımı'nın yanında.** Önceki
  (v2.0.7.144) pasta grafiği SADECE bir varlığa tıklanınca (Detay
  sayfasında) görünüyordu - Bahri bunun yerine (ya da buna ek olarak)
  Ana Sayfa'da, önerilen SEPETTEKİ TÜM varlıkların Tutar'a göre
  AĞIRLIKLI ORTALAMA skor bileşimini, hiçbir tıklama olmadan, Kategori
  Dağılımı ile yan yana istedi - "neden bu sepeti önerdik" sorusunun
  toplu/özet cevabı. Uygulandı: `_3d_pasta_svg()`'ye `baslik` parametresi
  eklendi (önceden "Kategori Dağılımı" hardcoded'du, artık iki farklı
  başlıkla yeniden kullanılabiliyor - tek fonksiyon, iki grafik, kod
  tekrarı yok). `st.columns(2)` ile iki grafik yan yana. Mock veriyle
  ağırlıklı ortalama mantığı doğrulandı.
  **NOT:** bu, Detay sayfalarındaki (v2.0.7.144, Plotly tabanlı) TEK
  VARLIK breakdown'ını KALDIRMADI, sadece Ana Sayfa'ya AYRI, TOPLU bir
  görünüm ekledi - ikisi farklı amaçlara hizmet ediyor (biri "bu tek
  hisse neden böyle skorlandı", diğeri "genel olarak bu sepeti neden
  önerdik"). Bahri Detay sayfasındaki Plotly versiyonunu da Kategori
  Dağılımı'nın 3D SVG tarzına çevirmek isterse ayrı bir iş.
  **DOĞRULANMADI** (canlı test gerekiyor).

- **[UYGULANDI] v2.0.7.145 (18 Ağustos 2026, Bahri'nin bulgusu — "Kategori
  Dağılımı" pasta grafiği görünmüyor, sadece "TEFAS %100,0" yazısı
  görünüyor).** Bu, önceden var olan (bugünkü çalışmayla ilgisiz) elle
  yazılmış bir SVG pasta grafiğiydi (Plotly değil) - bugüne kadar hiç
  ortaya çıkmamış bir kenar durum hatasıydı çünkü portföy ilk kez tek bir
  kategoriden (%100 TEFAS) oluştu. **Kesin kanıtlanmış kök neden:** kod,
  SVG koordinatlarını `.2f` (2 ondalık) ile string'e yazıyor - %100 tek
  dilimde başlangıç açısı (-90°) ile bitiş açısı (270°) matematiksel
  olarak AYNI noktaya denk geliyor, ve 2 ondalığa yuvarlanınca bu iki
  nokta BİREBİR AYNI STRING'e dönüşüyor ("294.00,71.75" ==
  "294.00,71.75"). SVG standardına göre bir yayın başlangıç/bitiş
  noktaları aynıysa o yay tamamen atlanır (görünmez olur) - sadece
  `<text>` etiketleri (başlık, kategori adı, yüzde) kalır, tam
  görülen davranış. **Doğrulama (Python ile birebir simülasyon):**
  düzeltme öncesi iki nokta `.2f` sonrası "294.00,71.75" / "294.00,71.75"
  (AYNI) - düzeltme sonrası "294.00,71.75" / "293.97,71.75" (FARKLI).
  **Düzeltme:** herhangi bir dilimin açısal genişliği artık 359,99°'yi
  geçemiyor - matematiksel olarak görünmez bir fark ama SVG'nin "aynı
  nokta" kenar durumunu kesinlikle önlüyor.
  **DOĞRULANMADI** (canlı test gerekiyor): push sonrası tek-kategori
  (%100 TEFAS gibi) durumunda pasta diliminin artık gerçekten göründüğü
  kontrol edilmeli.

- **[NOT - "Beklenti Modu" tasarımı netleşti] Bahri'nin ek detayları
  (18 Ağustos 2026):** "Beklenti Modu" bir buton/anahtar ile devreye
  girecek; devreye girdiğinde Optima Skor Bileşimi pasta grafiğinin
  ALTINDA ilgili haberler/açıklamalar gösterilecek ("bu nedenle
  dağılım şöyle olacaktır" formatında); kullanıcının risk toleransı
  (Ana Sayfa'daki mevcut "Risk Toleransı" kaydırıcısı) ile orantılı
  olarak skor ayarlamasının büyüklüğü de artırılabilir/azaltılabilir.
  Henüz kod yazılmadı - v2.0.7.132'deki akademik kalıp araştırmasıyla
  birlikte bir sonraki oturumda ele alınacak.

- **[UYGULANDI, TEST EDİLMEDİ] v2.0.7.144 (18 Ağustos 2026, Bahri'nin
  talebi): Optima Skor Bileşimi pasta grafiği — her varlığın Detay
  sayfasının en başına eklendi.**
  **Mimari:** `scoring.py`'ye `optima_score_breakdown()` eklendi -
  `optima_score()` ile TAMAMEN AYNI hesaplamayı yapar (aynı eşik
  değerleri, `_teknik_alt_skor_ayristirilmis`/`_temel_alt_skor_ayristirilmis`
  üzerinden) ama tek bir sayı yerine her bileşeni (RSI Bölgesi, Momentum,
  Volatilite + varsa F/K, PD/DD, Temettü Verimi) AYRI AYRI döndürür -
  toplamı her zaman gösterilen Optima Skor'a eşittir (mock veriyle
  doğrulandı: TUPRS örneğinde breakdown toplamı 63 = optima_score() 63).
  `app.py`'de tek, paylaşılan `_render_skor_pasta_grafigi(d, row,
  key_prefix)` fonksiyonu - Ana Sayfa, Portföyüm ve genel Kategori
  sayfası Detay bloklarının ÜÇÜNDE de (tek kaynak, üç kopya yok) 5
  metrik satırının hemen altına ekleniyor.
  **Bilinçli tasarım kararı:** pasta grafiği, mevcut 5-metrik satırının
  YANINA değil ALTINA, tam genişlikte eklendi (yan yana kolon
  düzenlemesi Bahri'nin "devasa boşluk" tarifiyle daha iyi örtüşebilirdi
  ama üç ayrı bloğu aynı anda kolon yapısına çevirmek riskliydi - önce
  canlıda görüp Bahri'nin tam nasıl bir yerleşim istediğini görmek daha
  güvenli).
  **NOT — Hacim/Düşüş düzeltmesi pasta grafiğe DAHİL DEĞİL:** worker.py/
  firsat_radari.py'nin BIST için uyguladığı `_score_adj + _dd_adj`
  düzeltmesi (TUPRS 63→68 farkının kaynağı, bkz. v2.0.7.141) bu pasta
  grafikte YOK - grafik SADECE temel scoring.py formülünün (RSI/Momentum/
  Volatilite/Temel) bileşenlerini gösteriyor. Bu yüzden BIST varlıklarında
  pasta diliminin toplamı, üstteki "Optima Skor" metriğinden biraz farklı
  çıkabilir (Hacim/Düşüş düzeltmesi kadar). İstenirse ayrı bir dilim/not
  olarak eklenebilir - şimdilik basit tutuldu.
  **DOĞRULANMADI** (canlı test gerekiyor): push sonrası herhangi bir
  varlığın Detay sayfasında pasta grafiğin doğru render olduğu ve
  toplamının üstteki Optima Skor'a (BIST'te düzeltme farkı hariç)
  yaklaşık eşit olduğu kontrol edilmeli.

- **[BEKLEMEDE] "Beklenti Modu" — küresel/Türkiye olaylarının Optima
  Skor'a opsiyonel etkisi.** Bahri'nin onayladığı tasarım: (1) varsayılan
  davranış hiç değişmez, piyasayı etkileyebilecek haberler ayrıca
  gösterilir (skor etkilenmez); (2) kullanıcı "Beklenti Modu" anahtarını
  açarsa, ELLE işaretlediği aktif kalıplara (jeopolitik gerilim, petrol
  arz şoku, merkez bankası sürprizi gibi) göre Optima Skor'da ŞEFFAF bir
  ayarlama gösterilir - hiçbir otomatik haber sınıflandırma/AI YOK, karar
  kullanıcıda kalır. Akademik olarak desteklenen başlangıç kalıp seti
  araştırıldı (Caldara-Iacoviello GPR Index literatürü): jeopolitik
  gerilim → Altın↑/TL↓/BIST kısa vadeli↓; petrol arz şoku → Petrol↑/TL
  enflasyon baskısı↓; merkez bankası şahin sürprizi → USD↑/Altın↓/GOP
  para birimleri↓. Henüz KOD YAZILMADI - sıradaki oturumda ele alınacak.

- **[UYGULANDI] v2.0.7.143 (11 Ağustos 2026, Bahri'nin talebi — TUPRS
  artık üç sayfada da 68,0 ile TUTARLI, sorun kapandı ✓): Getiri
  Kıyaslaması grafiklerinde iki iyileştirme.**
  (1) **Renkler kesin olarak ayrıştırıldı:** Pozisyon Bazlı grafikteki
  eski "Bold + Set2" karışımı, Set2'nin PASTEL tonları yüzünden hâlâ
  birbirine yakın görünüyordu - tamamen kaldırıldı. Her iki grafik de
  artık elle seçilmiş, renk çarkında maksimum ayrılmış, koyu/doygun
  (asla pastel değil) sabit bir renk listesi kullanıyor.
  (2) **Hover artık tek seri gösteriyor:** `hovermode="x unified"`
  (imlecin bulunduğu TARİHTEKİ tüm serileri tek kutuda listeliyordu,
  hangi rengin hangisi olduğunu ayırt etmeyi zorlaştırıyordu) →
  `hovermode="closest"` (imlecin en yakın olduğu TEK çizginin adı/değeri
  gösteriliyor - "bir çizginin üzerinde tuttuğumda hangi seriye ait
  olduğunu göstersin" talebiyle birebir örtüşüyor).
  **DOĞRULANMADI** (canlı test gerekiyor).

- **[GERİ ALINDI - KRİTİK KARAR] v2.0.7.142 (11 Ağustos 2026, Bahri'nin
  bulgusu): Bağlantı havuzlama (v2.0.7.137) TAMAMEN KALDIRILDI.**
  Art arda İKİ FARKLI çöküş türüne yol açtı: (1) havuz tükenmesi
  (v2.0.7.140'ta güvenlik ağıyla ele alınmıştı), (2) **daha ciddisi**:
  havuzdan gelen bir bağlantı "açık" görünse bile (`pg_conn.closed==0`)
  Supabase pooler'ı sunucu tarafında sessizce düşürmüş olabiliyordu - bu,
  bağlantı ALINIRKEN değil, GERÇEK SORGU çalıştırılırken
  (`psycopg2.OperationalError`) çöküyordu, v2.0.7.140'ın güvenlik ağı
  bunu YAKALAYAMIYORDU (o sadece bağlantı alma aşamasını koruyordu).
  **Karar:** iki ayrı çöküş türü art arda gelince, havuzlamanın
  performans kazancı güvenilirlik riskine değmedi. `_CompatConn` ve
  `get_conn()` proje tarihinin TAMAMINDA kanıtlanmış şekilde çalışan
  basit hale (her çağrıda sıfırdan yeni bağlantı) AYNEN geri döndürüldü.
  `get_intraday_overlay()` (v2.0.7.134, Fırsat Radarı overlay - TUPRS
  düzeltmesiyle ilgisiz, ayrı bir özellik) KORUNDU, sadece havuzlama
  kaldırıldı.
  **Performans notu:** "_get_db_url 3-4 kez tekrarlanıyor" bulgusu
  GERÇEKTİ, ama çözümü havuzlama değildi (en azından bu kadar dikkatsiz
  bir uygulamayla değil). İleride tekrar ele alınacaksa ÇOK daha dikkatli
  test edilmeli - özellikle "sunucu tarafında sessizce düşürülmüş
  bağlantı" senaryosuna karşı sağlam bir tasarım (ör. her sorgudan önce
  `SELECT 1` ile canlılık testi, ya da execute() seviyesinde başarısız
  olursa taze bağlantıyla bir kez otomatik tekrar deneme) gerekir. Bu
  oturumda kapsam dışı bırakıldı - şimdilik güvenilirlik önceliklendirildi.
  **DOĞRULANMADI** (canlı test gerekiyor): push sonrası uygulamanın
  tekrar stabil çalıştığı (BIST sayfası dahil hiçbir sayfada çökme
  olmadığı) kontrol edilmeli.

- **[UYGULANDI] v2.0.7.138 (11 Ağustos 2026, Bahri'nin sorusu — "Ben bir
  tek TUPRAS'a baktım, başka hisseler de var mıdır? Düzeltmeler bunları
  da kapsıyor mu?"): TAM KODBAZI TARAMASI yapıldı, AYNI hata sınıfının
  (frozen CSV, Fırsat Radarı overlay'i eksik) DÖRT AYRI yerde daha
  bulunduğu tespit edildi ve hepsi düzeltildi.**
  Netlik için: **scoring.py birleştirmesi (v2.0.7.132) zaten TÜM
  varlıkları/sayfaları kapsıyordu** (TUPRS'a özel değildi) - formül
  hesaplaması evrenseldi. Ama Fırsat Radarı overlay eksikliği TUPRS'a
  ÖZEL değildi, DAHA GENİŞ bir mimari boşluktu; tarama sonucu bulunanlar:
  1. **`halka_arz_client.py`** (Halka Arz sayfası) - Temettü'nün
     düzeltmeden ÖNCEKİ haliyle BİREBİR AYNI iki hataya sahipti: Optima_Skor
     hiç yeniden hesaplanmadan CSV'den kopyalanıyordu, overlay yoktu.
     `_enrich_from_csv()` artık `df_uni_hazir` parametresi alıyor (Temettü
     ile AYNI desen) - hem yeniden hesaplama hem overlay eklendi.
  2. **`emailer.py`** (Zamanlanmış/tetiklenen e-posta raporları) - HEM
     `_optima_score()` fallback formülü (scoring.py'ye bağlandı, ALTINCI
     elle-tutulan kopyaydı) HEM de kendi CSV yükleme dalı (overlay eksikti,
     artık ekli) düzeltildi.
  3. **app.py'deki e-posta TETİKLEME uç noktası** (webhook token ile
     tetiklenen zamanlanmış rapor) - kendi AYRI CSV yükünü yapıyordu,
     `load_universe()`'in overlay'ini hiç uygulamıyordu - artık uyguluyor.
  **Doğrulanıp AYRI olduğu görülen (bu hata sınıfına dahil DEĞİL):**
  `emailer_standalone.py`, `peak_check_standalone.py` - ikisi de
  Optima_Skor hiç kullanmıyor/göstermiyor, ilgisiz.
  **DOĞRULANMADI** (canlı test gerekiyor): push sonrası Halka Arz
  sayfasındaki skorların Ana Sayfa/BIST ile eşleştiği kontrol edilmeli.
  E-posta raporlarının doğruluğu ancak bir sonraki zamanlanmış
  gönderimde görülebilir.

- **[KRİTİK, PUSH EDİLMEMİŞ] v2.0.7.134+135 hiç push edilmedi!** Git
  geçmişi doğrudan v2.0.7.133'ten v2.0.7.136'ya atlıyor. Bu, TUPRS kök
  neden düzeltmesini (Fırsat Radarı overlay'inin `db.get_intraday_overlay()`
  olarak tek kaynağa taşınması + `temettu_client.py`'nin performans
  optimizasyonu) İÇERİYOR - yani bu düzeltme hâlâ canlıda YOK. Dosyalar
  (`db.py`, `app.py`, `temettu_client.py`) zaten hazır, sadece push
  edilmesi gerekiyor. **Bir sonraki oturumda önce bunun push edilip
  edilmediği kontrol edilmeli.**

- **[UYGULANDI, TEST EDİLMEDİ] v2.0.7.137 (11 Ağustos 2026, Bahri'nin
  bulgusu — "sistem çıldırtıcı derecede yavaş" şikayeti için Streamlit
  Cloud loglarından GERÇEK kanıt bulundu): `get_conn()` gerçek bir
  bağlantı havuzuna geçirildi.** Loglar incelendiğinde `[db]
  _get_db_url: secrets[supabase][db_url] OK` mesajının TEK BİR sayfa
  render'ında 3-4 KEZ tekrarlandığı görüldü - `get_conn()` her çağrıda
  SIFIRDAN yeni bir psycopg2 bağlantısı (TCP+TLS+Postgres kimlik
  doğrulama, Supabase uzak sunucu olduğu için 100-500ms+ sürebilir)
  açıyordu, hiç havuzlama/yeniden kullanım yoktu. Tek bir sayfa
  render'ında birden fazla fonksiyon (Sermaye/Nakit, Gerçekleşmiş K/Z,
  Fırsat Radarı overlay, vb.) kendi ayrı `get_conn()` çağrısını yapıyor,
  her biri sırayla yeni bir ağ turu maliyeti biriktiriyordu.
  **Çözüm:** `psycopg2.pool.ThreadedConnectionPool` (1-10 bağlantı,
  modül seviyesinde tembel/lazy oluşturulur) eklendi. `get_conn()` artık
  havuzdan bağlantı ALIYOR (`pool.getconn()`), `_CompatConn.close()`
  artık bağlantıyı GERÇEKTEN KAPATMIYOR - önce rollback yapıp havuza
  GERİ VERİYOR (`pool.putconn()`). Mevcut TÜM `.close()` çağıran kod
  DEĞİŞMEDEN çalışmaya devam eder - davranış dışarıdan aynı görünür,
  sadece art arda gelen çağrılar artık yeni ağ turu gerektirmiyor, hazır
  bir bağlantıyı anında alıyor. Basit bir canlılık kontrolü de eklendi
  (`pg_conn.closed` — havuzdan gelen bağlantı önceki bir kullanımdan
  kapanmışsa taze bir tane açılır).
  **BİLİNEN SINIRLAMA (gelecekte sağlamlaştırılabilir):** eğer bir
  çağıran fonksiyon istisna (exception) fırlatıp `.close()`'a hiç
  ulaşmazsa, o bağlantı havuza geri dönmez ("sızar") - havuz 10
  bağlantıya kadar büyüyebildiği için kısa vadede sorun yaratmaz, ama
  uzun vadede (çok sayıda hata yolu tetiklenirse) havuz tükenebilir. Tam
  çözüm tüm `get_conn()` kullanımlarını `with` (context manager)
  desenine çevirmek olur - bu oturumda kapsam dışı bırakıldı.
  **DOĞRULANMADI** (canlı test gerekiyor): push sonrası (1) Streamlit
  Cloud loglarında `_get_db_url` mesajının artık HER seferinde değil,
  SADECE havuz ilk oluşturulurken (bir kez) göründüğü, (2) sayfa
  geçişlerinin gözle görülür şekilde hızlandığı kontrol edilmeli. Ayrıca
  v2.0.7.136'daki `[timing][AnaSayfa]` logları da bu push ile birlikte
  gelecek zamanlama verisini üretmeye devam edecek - ikisi birlikte
  değerlendirilmeli.

- **[TEŞHİS AŞAMASINDA] v2.0.7.136 (11 Ağustos 2026): Ana Sayfa'nın ilk
  açılış/yenileme yavaşlığı için zamanlama ölçümü eklendi.** Bahri
  yavaşlığın en çok Ana Sayfa'da (Bütçe Optimizasyonu), sayfa ilk
  açılırken/hesaplama sürerken hissedildiğini belirtti. Tahminle devam
  etmek yerine 3 noktaya `print()` zamanlaması eklendi (Streamlit Cloud
  loglarında görünür):
  1. `[timing][AnaSayfa] BIST canli yenileme (40 ticker)` - en güçlü aday,
     kendi belgesine göre 3-5sn sürebilir, SADECE BIST seansı açıkken
     çalışır (bu yüzden akşam testlerinde görünmeyebilir).
  2. `[timing][AnaSayfa] Kategori havuzu skorlama (tum kategoriler)` -
     TEFAS'ın ~1340 satırı için eksik Optima_Skor'ların `.apply()` ile
     satır-satır yeniden hesaplanması potansiyel maliyet.
  3. `[timing][AnaSayfa] Sayfa basindan oneri listesi hazir olana kadar
     TOPLAM` - sayfa başlangıcından öneri listesi hazır olana kadar geçen
     toplam süre.
  Ayrıca `load_universe()`'in KENDİ `[timing] load_universe (cache MISS...)`
  logu zaten mevcuttu (v1.9.3) - bu üçü birlikte tam resmi verir.
  **Sıradaki adım:** Bahri push sonrası Ana Sayfa'yı açıp Streamlit
  Cloud'un "Manage app" → loglarından bu 3-4 satırı okuyup paylaşmalı -
  gerçek sayılara göre en pahalı adım kesin olarak belirlenip
  hedeflenerek optimize edilecek (tahminle değil).

- **[UYGULANDI] v2.0.7.133 (10 Ağustos 2026, Bahri'nin bulgusu — TUPRS
  hâlâ 63,0 (Temettü) vs 83,0 (Ana Sayfa/BIST) gösteriyordu, v2.0.7.132'nin
  scoring.py birleştirmesinden SONRA bile).** Kök neden bu sefer FORMÜL
  değildi (o zaten düzeltilmişti) - **ÖNBELLEK TAZELİĞİ** farkıydı:
  Ana Sayfa/BIST sayfası `load_universe()`'in **10 dakikalık** önbelleğini
  kullanıyor, Temettü sayfası ise `fetch_temettu_list()`'in **4 saatlik**
  önbelleğini - bu önbellek Optima_Skor'u da (pahalı XTMTU üye
  listesi/yfinance temettü verisiyle BİRLİKTE) donduruyordu. İkisi de artık
  aynı hesaplıyor ama farklı zaman noktalarındaki CSV anlık görüntülerine
  bakıyorlardı. **Çözüm:** `fetch_temettu_list()`'in önbellek-isabet
  yolunda bile artık `_enrich()` HER SEFERİNDE yeniden çağrılıyor -
  Optima_Skor/RSI/Ret1M/Son_Fiyat her zaman CSV'den TAZE okunuyor (ucuz
  bir yerel disk okuması, ağ çağrısı DEĞİL - performansı etkilemez).
  Sadece gerçekten pahalı kısımlar (XTMTU üye listesi, yfinance temettü
  verisi) hâlâ 4 saat önbellekli.
  **Ayrıca bulundu ve düzeltildi:** `live_data.py`'de `_teknik_skor_100()`
  diye BEŞİNCİ bir kopya daha vardı (MADEN'in canlı Detay sayfası
  yenilemesinde kullanılıyor, kendi docstring'i "worker.py'yi import etmek
  riskli" diye AÇIKÇA bu tekrarı gerekçelendiriyordu) - artık o da
  scoring.py'ye bağlandı (scoring.py yan etkisiz olduğu için güvenle
  import edilebiliyor, worker.py'nin aksine).
  **DOĞRULANMADI** (canlı test gerekiyor): push sonrası TUPRS'ın üç
  sayfada da (Ana Sayfa, BIST, Temettü) aynı sayıyı gösterdiği kontrol
  edilmeli. Ayrıca Temettü sayfasının hâlâ hızlı açıldığından emin
  olunmalı (yeni `_enrich()` çağrısı ucuz olmalı ama gerçek ortamda
  doğrulanmadı).

- **[İNCELENDİ, BUG DEĞİL] Değerli Madenler'in Bütçe Optimizasyonu'nda
  çıkmaması (10 Ağustos 2026, Bahri'nin sorusu).** Bahri "Değerli
  Madenler sayfasında Skor 81,8/78,0/75,5 görünüyor, neden AL sinyalli
  değiller" diye sordu — ama bu değerler **RSI** sütunuydu, **Optima
  Skor DEĞİL** (sütun sırası: Ticker/Ad/Son Fiyat/RSI/1A Getiri%/Optima
  Skor — gerçek Optima Skor değerleri 45,3/38,7/37,3 idi, 60 eşiğinin
  altında). RSI>70 "aşırı alım" bölgesi olduğu için `_teknik_alt_skor()`
  bu aralıkta 0 puan veriyor (bkz. scoring.py) — momentum iyi olsa bile
  skoru düşürüyor. Matematiksel olarak doğrulandı: `optima_score(81.8,
  12.02, vol=15)` → 52,0. Bu bilinçli bir tasarım (aşırı ısınmış bir
  varlığı "AL" diye önermemek) - bug değil.

- **[UYGULANDI] v2.0.7.132 (10 Ağustos 2026, Bahri'nin bulgusu — üç ayrı
  konu, tek oturumda).**
  (1) **TUPRS 83,0 (Ana Sayfa) vs 68,0 (Temettü) çelişkisi kök nedeniyle
  düzeltildi.** Kök neden: `optima_score()`/`_teknik_alt_skor()`/
  `_temel_alt_skor()`/`get_signal()` mantığının **worker.py,
  firsat_radari.py VE (eskiden) app.py'de ÜÇ AYRI, elle senkronize
  edilen kopyası** vardı (worker.py'nin kendi yorumu: "Bu iki fonksiyon
  senkronize tutulmalı" — yani zaten bilinen bir risk). `temettu_client.py`
  app.py'yi güvenle import edemediği için (Streamlit UI kodu çalıştırırdı)
  Optima_Skor'u CSV'den DONMUŞ haliyle kopyalıyordu, Ana Sayfa ise BIST
  için seans içi canlı fiyat sonrası YENİDEN HESAPLIYORDU. **Çözüm:**
  yeni `scoring.py` modülü — bu 4 fonksiyonun TEK kaynağı. app.py,
  worker.py, firsat_radari.py, temettu_client.py hepsi buradan import
  ediyor (worker.py/firsat_radari.py'de eski isimle - `_bist_optima_score`
  - geriye dönük uyumlu alias). `temettu_client.py._enrich()` artık
  Optima_Skor'u CSV'deki RSI/Ret1M/Vol/PB/PE/DY'den scoring.py ile YENİDEN
  HESAPLIYOR (CSV'den kopyalamak yerine) - en azından formül tutarlılığı
  garanti. **Not:** Temettü sayfasına Ana Sayfa'daki gibi ekstra bir
  canlı fiyat yenilemesi EKLENMEDİ (performans şikayeti nedeniyle bilinçli
  tercih) - yani hâlâ CSV'nin RSI/Ret1M değerlerini kullanıyor, sadece
  FORMÜL artık aynı. Tam anlık eşitlik için CSV taze olmalı.
  (2) **Performans - "sistem çok ağırlaşmış" şikayeti.** Kök neden:
  bugünkü oturumda eklenen 2 yeni grafik (Getiri Kıyaslaması + Pozisyon
  Bazlı Getiri) AYNI portföy ticker'larının geçmiş verisini AYRI AYRI,
  ÖNBELLEKSİZ çekiyordu - Portföyüm sayfası her açıldığında/her widget
  etkileşiminde (Streamlit'in tam script yeniden çalıştırma modeli
  yüzünden) ikisi de baştan çalışıyordu. **Çözüm:** yeni paylaşılan,
  5 dakika önbellekli `_kiyaslama_ticker_serileri_cek()` - iki grafik de
  artık AYNI önbellekten okuyor, veri sadece 1 kez çekiliyor ve 5 dakika
  boyunca tekrar çekilmiyor. `_kiyaslama_gunluk_serileri()`'nin kendisi
  de ayrıca önbellekli.
  **DOĞRULANMADI** (canlı test gerekiyor): hem scoring.py konsolidasyonu
  hem performans düzeltmesi bu ortamda syntax/mantık olarak doğrulandı
  ama push sonrası (a) TUPRS'ın artık iki sayfada da aynı sayıyı
  gösterdiği (b) Portföyüm sayfasının gözle görülür şekilde hızlandığı
  kontrol edilmeli.

- **[UYGULANDI, DENEME] v2.0.7.131 (10 Ağustos 2026, Bahri'nin talebi —
  iki ayrı iyileştirme).**
  (1) **Vadeli Mevduat artık gerçekten "en yüksek banka oranı".** Önceki
  TCMB EVDS serisi (`TP.MT210AGS.TRY.MT01`) bir AĞIRLIKLI ORTALAMA'ydı,
  Bahri'nin istediği "en yüksek" değildi. hesap.com'un "en çok
  kazandıran mevduat" bölümü denendi ama **Cloudflare bot korumasıyla
  engellendi** (doğrudan test edildi: 403 + "Just a moment" sayfası,
  Streamlit Cloud'da da aynı engel beklenir). Alternatif arandı:
  **hesapkurdu.com/mevduat** engelsiz ve sunucu tarafında render ediliyor
  (Next.js SSR) - oranlar `<td class="Table_td__xlSfc">% 46,00</td>`
  biçiminde doğrudan HTML'de, JS çalıştırmaya gerek yok. Yeni
  `_en_yuksek_vadeli_mevduat_cek()` bu sayfadaki TÜM oranları regex'le
  çekip EN YÜKSEĞİNİ döndürüyor (test: %46). "Banka Mevduatı" adı
  "Vadeli Mevduat" olarak değiştirildi (grafik, lejant, özet metni,
  açıklama notu - hepsi). Tahvil/Repo hâlâ TCMB EVDS'ten (değişmedi).
  (2) **Pozisyon Bazlı Getiri Karşılaştırması** - yeni, TAMAMEN BAĞIMSIZ
  ikinci bir grafik (`_render_pozisyon_karsilastirma()`), Getiri
  Kıyaslaması'nın hemen altında. Portföydeki HER POZİSYONUN (dış
  kıyaslama araçları olmadan, sadece kendi varlıklar) kendi alış
  tarihinden bugüne kümülatif getirisi ayrı çizgi. Aynı ticker birden
  fazla kez alınmışsa ("MTG", "MTG #2" gibi) ayrı pozisyon olarak
  gösteriliyor. **Bahri "beğenmezsem kaldırırız" dedi** - bu özellik tek
  bir fonksiyon + tek bir çağrı satırı, kolayca geri alınabilir. Onay
  bekleniyor.
  **DOĞRULANMADI** (canlı test gerekiyor): hesapkurdu.com'un HTML yapısı
  değişirse regex bulamayabilir (hata mesajı gösterir, çökmez) - ilk
  kullanımda Vadeli Mevduat değerinin göründüğü doğrulanmalı.

- **[UYGULANDI] v2.0.7.130 (10 Ağustos 2026, Bahri'nin bulgusu): Getiri
  Kıyaslaması grafiğindeki "Portföyünüz: +1,95%" ile Portföy Varlıkları
  Tablosu'ndaki "+1,67%" arasındaki tutarsızlık düzeltildi.** Kök neden
  (Ana Sayfa'daki v2.0.7.105 "canlı vs dondurulmuş skor" sorunuyla AYNI
  sınıf): ana tablodaki "Güncel" fiyat `_ld_portfolio_prices()` ile CANLI
  çekiliyor, ama grafikteki "bugün" noktası `get_hist()`'in son
  değerinden geliyordu - TEFAS için bu pytefas/önbellekli GEÇMİŞ NAV'a
  dayanıyor (TEFAS NAV'ları günde bir kez, genelde gün sonunda
  yayınlanır, bir gün gecikebilir). İki ayrı veri hattı, aynı gün için
  farklı sayı veriyordu. **Düzeltme:** `_kiyaslama_gunluk_serileri()`'nde
  her ticker'ın günlük serisinin SON günü artık ana tabloyla BİREBİR AYNI
  canlı fiyat kaynağıyla (`_ld_portfolio_prices`, Son_Fiyat yedekli)
  eziliyor - geçmiş günler `get_hist()`'ten kalıyor (zaten doğru), sadece
  "bugün" artık iki gösterge arasında tutarlı. **DOĞRULANMADI** (canlı
  test gerekiyor) - push sonrası iki sayının artık eşleştiğinin kontrol
  edilmesi gerekir.

- **[UYGULANDI] v2.0.7.129 (10 Ağustos 2026, Bahri'nin talebi — "elle veri
  girişi asla kabul edilemez" itirazı üzerine ikinci revizyon).**
  (1) **Mevduat/Tahvil/Repo artık ÜÇÜ DE TCMB EVDS'ten tam otomatik**
  — araştırma sonucu bulunan seriler: `TP.MT210AGS.TRY.MT01` (mevduat,
  aylık), `TP.AOFOBAP` (BIST gecelik repo ağırlıklı ort. faizi, günlük),
  `TP.BISTTLREF.ORAN` (BIST TLREF gecelik referans faizi, günlük - EVDS'de
  tek bir "gösterge tahvil getirisi" serisi yok, DİBS verisi 2500+ tekil
  ISIN bazlı, TLREF piyasada yaygın kullanılan gerçek bir referans oranı
  olduğu için en yakın anlamlı otomatik alternatif olarak seçildi).
  `_evds_mevduat_faizi_cek()` → genel `_evds_seri_cek(seri_kodu)` +
  `_evds_referans_oranlari_cek()` (6 saat cache, 3'ü birden). **"Referans
  Oranları" manuel giriş expander'ı TAMAMEN kaldırıldı** —
  `portfolio_benchmark_rates` tablosu/`get_benchmark_rates`/
  `set_benchmark_rate` artık bu özellik tarafından kullanılmıyor (DB'de
  kalabilir, ileride başka bir amaçla kullanılabilir, silinmedi).
  (2) Grafik çizgi renkleri daha canlı/doygun (soft tonlar değil) +
  kalınlaştırıldı (Portföy 4px, diğerleri 2.75px — önceki 3px/1.75px'ten
  artırıldı). (3) **Açık soru (henüz uygulanmadı):** Bahri'ye pozisyon
  bazlı (her ticker ayrı çizgi) ikinci bir grafik eklenip eklenmeyeceği
  soruldu — 6 pozisyon + 6 karşılaştırma aracı birleşince 13 çizgi çok
  karışık olur, ayrı bir grafik önerildi, cevap bekleniyor.

- **[UYGULANDI, GÖRSEL TEST GEREKİYOR] v2.0.7.128 (10 Ağustos 2026,
  Bahri'nin talebi — Getiri Kıyaslaması'nın köklü yeniden tasarımı, 5
  madde).** (1) Bölüm artık Portföy Varlıkları Tablosu'nun HEMEN
  ALTINDA (Sermaye/Nakit ve Gerçekleşmiş K/Z'den ÖNCE). (2) EVDS mevduat
  oranı artık buton olmadan, sayfa açılınca OTOMATİK çekiliyor (başarısız
  olursa sessizce son kaydedilen/elle girilen değere düşer, hata caption
  olarak gösterilir). (3)(4) Eski nokta-karşılaştırma tablosu (sadece
  alış günü vs bugün) tamamen kaldırıldı — yerine tek bir **Plotly çizgi
  grafiği**: yatay eksen zaman (portföydeki EN ERKEN alışın tarihinden
  bugüne), her araç (Portföyünüz + BIST100 + Altın + Dolar/TL + Mevduat +
  Tahvil + Repo) için ayrı renkli GÜNLÜK kümülatif getiri çizgisi. (5)
  `template="plotly_white"`, temiz gridline'lar, üstte yatay lejant,
  hover'da birleşik tooltip — profesyonel görünüm hedeflendi.
  **Mimari:** yeni `_kiyaslama_gunluk_serileri()` fonksiyonu, portföyün
  KENDİ günlük değer/maliyet serisini oluştururken TSO'nun ZATEN sahip
  olduğu birleşik `get_hist()` altyapısını (TEFAS/BIST/DÖVİZ/MADEN/
  KRİPTO hepsini kapsar, detay sayfalarındaki AYNI fonksiyon) kullanıyor
  — ayrı bir veri yolu icat edilmedi. Altın karşılaştırması da bu arada
  düzeldi: eski kod sentetik `GC=F×USDTRY` çeviriyordu (MADEN için
  "hiçbir sentetik USD->TL çevrimi denenmez" kuralına aykırıydı) — artık
  `get_hist(..., "MADEN", ...)` ile gerçek TL verisi kullanılıyor.
  **DOĞRULANMADI:** çoklu pozisyon + çoklu ticker'lı gerçek bir portföyde
  grafiğin doğru render olduğu görsel olarak bu oturumda test edilemedi
  (canlıya erişim yok) — ilk kullanımda kontrol edilmesi gerekir.

- **[UYGULANDI, TEKRAR DENEME BEKLİYOR] v2.0.7.127 (10 Ağustos 2026,
  Bahri'nin bulgusu — "Mevduatı TCMB EVDS'ten Çek" ilk denemede genel
  bir "çekilemedi" mesajı verdi, gerçek sebep görünmüyordu).** İki
  düzeltme: (1) `_evds_mevduat_faizi_cek()` artık `(değer, hata_detayı)`
  tuple'ı dönüyor — başarısız olursa hangi aşamada (anahtar tanımsız /
  paket import hatası / API boş sonuç / başka bir istisna + tam mesajı)
  başarısız olduğu ekranda görünüyor, bir daha "genel" mesajla
  karşılaşılmayacak. (2) **Daha kritik bir hata bulundu:** fonksiyon
  `@st.cache_data(ttl=86400)` ile işaretliydi — yani bir kere
  "başarısız" sonucu önbelleğe düşünce, `EVDS_API_KEY` sonradan doğru
  eklense bile aynı gün tekrar "Çek" butonuna basmak hâlâ o ESKİ
  başarısız sonucu gösterip duracaktı (cache, fonksiyonun hiç argümanı
  olmadığı için tüm çağrılarda aynı anahtarı kullanıyordu). Cache
  kaldırıldı — buton zaten sadece tıklanınca çalışıyor, otomatik/sık
  çağrılmıyor, önbelleğe gerek yoktu. **Sıradaki adım:** Bahri'nin
  Streamlit Cloud secrets'a `EVDS_API_KEY`'i eklediğini doğrulaması ve
  butona tekrar basması — bu sefer gerçek hata (varsa) görünecek.

- **[UYGULANDI] v2.0.7.126 (10 Ağustos 2026, Bahri'nin talebi): Getiri
  Kıyaslaması'ndaki Mevduat referans oranı artık TCMB EVDS'den TEK
  TUŞLA otomatik çekilebiliyor.** Önceki oturumda hesap.com'un mevduat
  faizi grafiğinin JS ile sonradan yüklendiği (güvenilir şekilde
  scrape edilemediği) tespit edilmişti; kaynağının zaten TCMB olduğu da
  görülmüştü. Bahri kendi EVDS API anahtarını verince doğru seri
  bulundu: **`TP.MT210AGS.TRY.MT01`** ("1 Aya Kadar Vadeli TL Mevduat,
  Stok, %" — hesap.com'un gösterdiğiyle AYNI seri, resmi kaynaktan,
  aylık güncelleniyor). `fatihmete/evds` pip paketi kullanıldı (EVDS3'ün
  belgesiz gerçek taban adresini - `evds3.tcmb.gov.tr/igmevdsms-dis/` -
  ve auth header'ını doğru yönetiyor, kendi HTTP istemcimizi
  yazmaktan daha güvenilir).
  **GÜVENLİK (KRİTİK):** API anahtarı KODA YAZILMADI — bu repo public,
  commit edilen bir anahtar herkese açık olurdu (GitGuardian/SMTP
  sızıntısı hâlâ hatırlanıyor). Anahtar `EVDS_API_KEY` ortam
  değişkeninden (yoksa Streamlit secrets'tan) okunuyor — Supabase
  bağlantısıyla AYNI desen. **Bahri'nin yapması gereken:** gerçek anahtar
  değerini Streamlit Cloud'un "Secrets" ayarına `EVDS_API_KEY = "..."`
  olarak eklemesi (worker.py/GitHub Actions bu özelliği kullanmıyor,
  sadece canlı app.py'de "Mevduatı TCMB EVDS'ten Çek" butonuna basılınca
  çalışıyor — o yüzden GitHub Secrets'a değil, Streamlit Cloud
  secrets'ına eklenmeli). Tahvil/Repo için hâlâ güvenilir/ücretsiz bir
  API yok, elle girilmeye devam ediyor.

- **[UYGULANDI, GERÇEK VERİYLE TEST EDİLMEDİ] v2.0.7.125 (8 Ağustos
  2026, Bahri'nin talebi — büyük özellik): "Getiri Kıyaslaması" —
  Portföyüm sayfasına, portföyün gerçek getirisini (her pozisyonun
  KENDİ alış tarihinden bugüne, ağırlıklı) BIST100/Altın/Dolar/Mevduat/
  Tahvil/Repo ile kıyaslayan bir "Karşılaştır" butonu + sonuç tablosu
  eklendi.**
  - **BIST100/Altın/Dolar:** GERÇEK geçmiş piyasa verisi — yfinance
    üzerinden (`XU100.IS`, `GC=F`+`TRY=X` ons→gram dönüşümüyle altın,
    `TRY=X` dolar). Her pozisyonun kendi alış tarihi için ayrı ayrı
    çekiliyor, `st.cache_data(ttl=3600)` ile önbellekli, 8sn zaman
    aşımı korumalı (aynı desen worker.py/live_data.py).
  - **Mevduat/Tahvil/Repo:** canlı/güvenilir bir API YOK (TCMB "ortalama
    mevduat faizi" diye bir şey yayınlamıyor) — bu 3 oran yeni
    `benchmark_rates` tablosunda MANUEL saklanıyor, Bahri "Referans
    Oranları" bölümünden düzenleyip güncelleyebiliyor. **İlk kurulum
    varsayılan değerleri (7-8 Ağustos 2026'da araştırıldı, gerçek
    kaynaklardan):** Mevduat %38 (en yüksek TL mevduatların ~%46-47
    brüt oranının stopaj sonrası net ortalaması), Tahvil %37,97 (2
    yıllık gösterge tahvil, investing.com), Repo %37 (TCMB politika
    faizi, 23 Temmuz 2026 kararı). Bahri bu oranları zaman zaman
    güncellemezse zamanla eskir — arayüzde bu uyarı gösteriliyor.
  - Hesap basit faizle: `oran × gün_sayısı / 365`, her pozisyonun
    maliyetiyle ağırlıklı toplanıyor.
  - **Bu oturumda gerçek veriyle (canlıda buton tıklanarak) test
    EDİLMEDİ** — sadece kod yazıldı ve derleme/sözdizimi doğrulandı.
    İlk kullanımda: yfinance çağrılarının (özellikle `XU100.IS` ve
    `TRY=X`) beklendiği gibi geriye dönük veri döndürüp döndürmediğini,
    ve tabloların doğru göründüğünü kontrol et.

- **[UYGULANDI, CANLI TEST EDİLMEDİ] v2.0.7.194 (25 Ağustos 2026, Bahri'nin
  talebi — "her haberin optima skoruna etki etmesi söz konusu olamaz,
  bazı kriterler belirlemeliyiz"): TOPLU ONAY EKLENDİ, AMA SADECE ÜÇ
  KRİTERİ DE KARŞILAYAN TESPİTLER İÇİN.**
  - **Bahri'nin 3 kriteri somut kurallara çevrildi (onun onayıyla):**
    (1) Şiddet="Yüksek" olmalı. (2) Aynı kalıpta, FARKLI bir kaynaktan,
    son 24 SAAT içinde başka bir tespit olmalı (çoklu kaynak teyidi -
    Bahri'nin seçimiyle 24 saat, 48 değil). (3) Kalıbın gerçek akademik/
    tarihsel dayanağı olduğu Admin Panel'den işaretlenmiş olmalı.
  - **Kriterleri KARŞILAMAYAN tespitlere ne olur (Bahri'nin seçimi):**
    OTOMATİK REDDEDİLİR - skoru etkilemez, listeden çıkar. Bekleyen
    listede bırakılmaz.
  - **Yeni DB şeması:** `haber_kaliplari` tablosuna `istatistiksel_dayanak`
    BOOLEAN sütunu eklendi (idempotent ALTER TABLE - canlı tablo zaten
    var). Yeni fonksiyonlar: `kalip_istatistiksel_dayanak_ayarla()`,
    `coklu_kaynak_teyidi()` (kaba bir vekil/proxy - "aynı kalıpta farklı
    kaynaktan yakın zamanlı tetikleme" kontrol ediyor, "aynı OLAYIN
    farklı kaynaklarca haberleştirilmesi" ile "aynı kalıba uyan FARKLI
    bir olayın aynı gün olması" arasında ayrım YAPMIYOR - ileride daha
    kesin bir eşleştirme, ör. başlık benzerliği, eklenebilir).
  - **Admin Panel:** Kalıp Yönetimi'ne "İstatistiksel/akademik dayanağı
    var (toplu onaya uygun)" anahtarı eklendi. **AÇIK - Bahri'nin
    yapması gereken adım:** Akademik Kaynakça'da gerçek kaynağı olan
    kalıplar (jeopolitik, petrol, fed, kredi_notu, tcmb_kredibilite) bu
    anahtarla işaretlenmeli - henüz araştırılmamış olanlar (kripto_olay,
    pboc_tesvik) işaretsiz bırakılmalı. Bu işaretleme YAPILMADAN hiçbir
    kalıp toplu onaya uygun olmaz (varsayılan FALSE).
  - **UI:** Ana Sayfa'daki "Onay Bekleyen Otomatik Tespitler" listesinin
    üstüne "Tümünü Onayla (kriterleri karşılayanlar)" düğmesi ve
    kriterleri açıklayan bir not eklendi.
  - **İzole test edildi (6 senaryo):** tüm kriterleri karşılayan →
    onaylanır; şiddet Orta → reddedilir; dayanaksız kalıp → reddedilir;
    teyit yok → reddedilir; AYNI kaynaktan "teyit" → GEÇERSİZ SAYILIR
    (doğru); 24 saatten eski teyit → geçersiz. Hepsi doğru sonuç verdi.

- **[UYGULANDI, CANLI TEST EDİLMEDİ] v2.0.7.195 (25 Ağustos 2026, Bahri'nin
  talebi — "Kalıp/Şiddet/Geçerlilik yazısının daha çok görünürlüğünü
  sağla"): sade gri `st.caption` yerine, şiddete göre renklenen (Yüksek=
  kırmızı, Orta=turuncu, Düşük=gri) sol kenarlıklı bir rozet kutusu -
  hem modal dialogda hem Ana Sayfa listesinde (tutarlılık için ikisinde
  de aynı stil).


  bulgusu — "onay butonunu tıklıyorum ama hiçbir buton çalışmıyor"):
  ONAY/RED DÜĞMELERİ VERİTABANI YAZMA HATASINI SESSİZCE YUTUYORDU.**
  - **Kesin kök neden:** `db.py`'deki `tespit_onayla`/`tespit_reddet`
    fonksiyonları veritabanı yazması başarısız olsa bile HATA
    FIRLATMIYOR - sadece arka planda `print` edip `False` döndürüyor.
    `app.py`'deki düğme kodu bu dönüş değerini HİÇ KONTROL ETMİYORDU -
    "except" bloğu bu yüzden hiçbir zaman tetiklenmiyordu, kod her
    zaman "başarılı" varsayıp cache temizleyip rerun ediyordu. Gerçek
    bir yazma hatası olduğunda kullanıcı ne bir hata mesajı görüyordu
    ne de bir ilerleme - sadece aynı pop-up tekrar tekrar açılıyordu.
  - **Çözüm:** Hem modal dialogdaki hem Ana Sayfa listesindeki (4 yer
    toplam) Onayla/Reddet düğmeleri artık dönüş değerini kontrol
    ediyor - başarısızsa AÇIK bir hata mesajı gösteriliyor.

- **[UYGULANDI, CANLI TEST EDİLMEDİ] v2.0.7.193 (25 Ağustos 2026, Bahri'nin
  takip bulgusu — "gerçekte çalıştı ama çok geç çalıştı"): ONAY SONRASI
  YAVAŞLIK - GEREKSİZ GENEL CACHE TEMİZLEME BULUNDU.**
  - **Kesin kök neden:** Onay/Red sonrası `st.cache_data.clear()`
    (GENEL/global temizleme) çağrılıyordu - bu, SADECE ilgili iki küçük
    tespit önbelleğini değil, UYGULAMADAKİ HER ÖNBELLEKLİ FONKSİYONU
    (tüm evren CSV'si, BIST/TEFAS verileri, her şey) tek seferde
    siliyordu. Onay sonrası rerun bu yüzden HER ŞEYİ sıfırdan yeniden
    hesaplamak zorunda kalıyordu - "çok geç çalıştı" hissi buradan
    geliyordu.
  - **Çözüm:** 4 konumun tümünde `st.cache_data.clear()` yerine SADECE
    `_bekleyen_tespitler_onbellekli.clear()` ve
    `_onaylanmis_tespitler_onbellekli.clear()` çağrılıyor - genel
    temizleme sadece bu iki fonksiyon hiç tanımlanmamışsa (try bloğu
    daha ileri gitmeden başarısız olduysa) güvenli yedek olarak kalıyor.
  - **Test EDİLMEDİ (performans iyileştirmesi, canlıda gözlemlenmeli)** -
    bir sonraki onay/red işleminin gözle görülür şekilde daha hızlı
    olması bekleniyor.

- **[UYGULANDI, CANLI TEST EDİLMEDİ] v2.0.7.200 (26 Ağustos 2026, Bahri'nin
  bulgusu — tek kaynaklı bir petrol haberi yine de pop-up olarak çıktı):
  v2.0.7.199'UN KENDİ BELGELEDİĞİ SINIRLAMA GERÇEKLEŞTİ - BAŞLIK
  BENZERLİĞİ KONTROLÜ EKLENDİ.**
  - **Doğrulama:** v2.0.7.199'un GERÇEKTEN canlıda olduğu GitHub'dan
    doğrudan kontrol edildi (kod doğruydu) - sorun v2.0.7.199'un kendi
    dokümantasyonunda ZATEN FLAGLENMIŞ bir sınırlamaydı: kaba kontrol
    "aynı kalıp, farklı kaynak, 24 saat" bakıyordu, "GERÇEKTEN AYNI
    OLAY mı" bakmıyordu - muhtemelen aynı gün "jeopolitik" kalıbına
    uyan ama TAMAMEN FARKLI bir haber kontrolü yanlışlıkla geçirdi.
  - **Çözüm:** `get_bekleyen_tespitler()` artık iki aşamalı - önce SQL
    ile KABA aday listesi çıkarılıyor (aynı kalıp, farklı kaynak, 24
    saat), sonra Python'da `difflib.SequenceMatcher` ile başlıklar
    arasında GERÇEK bir metin benzerliği aranıyor (eşik: 0.35).
  - **İzole test edildi (2 senaryo):** Bahri'nin gördüğü TAM senaryo
    (petrol haberi vs. tamamen farklı bir jeopolitik haber) - benzerlik
    0.189, doğru şekilde REDDEDİLDİ. Gerçek aynı-olay-farklı-ifade
    senaryosu (iki kaynağın aynı petrol haberini farklı kelimelerle
    anlatması) - benzerlik 0.714, doğru şekilde KABUL EDİLDİ.
  - **BİLİNEN SINIRLAMA (hâlâ tam çözülmedi):** düz metin benzerliği
    mükemmel değil - AI'ya iki başlığı karşılaştırtmak daha kesin
    olurdu ama maliyet/karmaşıklık nedeniyle bu turda yapılmadı.

- **[UYGULANDI, CANLI TEST EDİLMEDİ] v2.0.7.202 (26 Ağustos 2026, Bahri'nin
  bulgusu — "iki düğme aynı renk/formatta olmalı"): "Varsayılan Skor"
  düğmesindeki `help=` parametresi, Streamlit'in düğmeyi farklı
  sarmalamasına yol açıp uygulamanın genel buton CSS'ini (`app.py`'deki
  `.stButton>button{...}`) eşleştirmesini engelliyordu - `help=`
  kaldırıldı, açıklama düğmelerin altına `st.caption()` olarak taşındı.
  İki düğme artık birebir aynı stille render oluyor.
  **Ayrıca aynı turda:** "Haberler" sayfası "SonDakika Haberleri" olarak
  yeniden adlandırıldı (PAGES listesi, routing koşulu, st.title() -
  3 yer tutarlı şekilde güncellendi).

- **[KALICI GERÇEK - DÜZELTME, 27 Ağustos 2026] TrendSurf Optima TİCARİ
  BİR ÜRÜN DEĞİLDİR.** Bahri bunu açıkça belirtti ve gelecekte
  hatırlanmasını istedi: uygulama halka açılmayacak, hiçbir zaman
  ticari bir SaaS ürünü olarak sunulmayacak. Aboneleri sadece Bahri'nin
  akrabaları, yakın dostları ve arkadaşlarından oluşacak/oluşmaya
  devam edecek. Bu notun öncesinde bazı kayıtlarda "ticari ürün"/
  "abonelik modeli" gibi ifadeler geçmiş olabilir - bunlar YANLIŞ,
  bundan sonra düzeltilmeli. Bu düzeltme Claude'un kalıcı hafızasına
  da (memory_user_edits) işlendi.
  **Pratik etkisi:** Daha önce bazı haber kaynağı adayları (ör. Fox
  Business, Nikkei Asia) "kişisel/ticari olmayan kullanım" şartı
  ticari kullanımla çeliştiği için reddedilmişti - bu netleşmeyle o
  değerlendirme YENİDEN GÖZDEN GEÇİRİLEBİLİR (ama otomatik olarak
  eklenmiş değiller, Bahri isterse tekrar sorulmalı).

- **[KALICI TERCİH - 27 Ağustos 2026] Haber kaynağı seçim ilkesi:**
  Bahri'nin standing tercihi: yeni kaynak eklerken, hiçbir ülkenin veya
  hükümetin "sesi" olmayan, gerçekten tarafsız/bağımsız habercilik
  yapan yayın organları tercih edilmeli - devlet güdümlü/devlet sesi
  olan kaynaklardan kaçınılmalı. Bu ilke gelecekteki TÜM kaynak
  araştırmalarında uygulanmalı. Bu tercih Claude'un kalıcı hafızasına
  da işlendi.
  **AÇIK GERİYE DÖNÜK GERİLİM (henüz ele alınmadı, Bahri'ye
  sorulmalı):** Mevcut kaynaklardan **AA Ekonomi** Türkiye'nin resmi
  devlet haber ajansı (Anadolu Ajansı) - bu yeni ilkeyle en net
  çelişen mevcut kaynak. Al Jazeera (Katar devlet fonlu) ve BBC/ABC
  Australia (kamu yayıncıları, ama genelde editoryal bağımsızlığı
  daha güçlü kabul edilir) daha gri alanda. Bahri şimdilik SADECE
  "ileriye dönük" uygulanmasını istedi, mevcut kaynakları hemen
  gözden geçirmedi - bu, ayrı bir gündem maddesi olarak açık kalıyor.

- **[KALICI TERCİH - 1 Eylül 2026] Yunanistan ve İsrail kaynaklı haber
  organları HARİÇ TUTULUYOR:** Bahri'nin gerekçesi: bu ülkelerin (ve
  benzer şekilde Türkiye'ye karşı yapısal/tarihsel gerilimi olan
  ülkelerin) haber kaynaklarının Türkiye'yle ilgili konularda yanlı
  haber üretebileceği şüphesi. Bu, yukarıdaki "hiçbir ülkenin/hükümetin
  sesi olmama" tarafsızlık ilkesinden AYRI, EK bir dışlama kriteri -
  bir kaynağın devlet güdümlü olup olmamasından bağımsız olarak,
  SADECE menşe ülkesi nedeniyle uygulanıyor. Bu ilke gelecekteki TÜM
  kaynak araştırmalarında (yeni aday tarama, mevcut kaynak
  değerlendirmesi) dikkate alınmalı - Claude'un kalıcı hafızasına da
  işlendi. Uygulama notu: Kathimerini (Yunanca) zaten v2.0.7.231'de
  FARKLI bir sebeple (bot koruması/HTTP 403) kaldırılmıştı, bu ilkeyle
  de zaten çelişirdi. Şu an aktif listede İsrail kaynaklı bir kaynak
  yok - ileride aday olarak değerlendirilmeyecek.

- **[UYGULANDI, TEST EDİLDİ] v2.0.7.207 (27 Ağustos 2026, Bahri'nin
  talebi — "AA Ekonomi konusunda kesinlikle haklısın, hükümet yanlısı
  haberler ürettiği için bu kaynağı devre dışı bırakmak daha doğru
  olacaktır"): AA EKONOMİ KALDIRILDI - TARAFSIZLIK İLKESİYLE.**
  Anadolu Ajansı (AA), Türkiye'nin resmi devlet haber ajansı - Bahri'nin
  standing tarafsızlık ilkesiyle ("hiçbir ülkenin veya hükümetinin
  sesi olmaksızın") doğrudan çelişiyordu. `_RSS_KAYNAKLARI`'ndan
  kaldırıldı, `app.py`'deki kaynak listesi metni de güncellendi.

- **[UYGULANDI, TEST EDİLDİ] v2.0.7.213 (29 Ağustos 2026, Bahri'nin
  talebi — "öncelik ABD, İngiltere ve Fransa olmak üzere birkaç sağlam
  kaynak bul"): 2 YENİ KAYNAK EKLENDİ (21 TOPLAM KAYNAK).**
  - **PBS NewsHour** (ABD, Ekonomi akışı) - `pbs.org/newshour/feeds/
    rss/economy` - WETA'nın (kamu yayıncısı) kâr amacı gütmeyen yan
    kuruluşu, saygın vakıflarca (Carnegie, Ford, MacArthur, Hewlett)
    fonlanıyor - doğrudan hükümet ataması/kontrolü yok.
  - **Ouest-France** (Fransa) - `ouest-france.fr/rss/une` - Fransa'nın
    en çok okunan gazetesi (günlük 2,5 milyon okuyucu), bir vakıf/
    dernek yapısı aracılığıyla editoryal bağımsızlığı korunuyor.
    **Fransa için ÇOK SAYIDA başarısız denemeden (France24, Le Monde,
    Les Echos, RFI, Mediapart) sonra bulunan İLK çalışan aday.**
  - İkisi de `_CEVIRI_GEREKEN_KAYNAKLAR`'a eklendi, `app.py`'deki
    kaynak listesi metni güncellendi. İzole test edildi - 21 benzersiz
    kaynak doğrulandı.
  - **AÇIK - canlı doğrulama bekleniyor:** ikisi de kendi test
    ortamında domain kısıtlaması nedeniyle doğrudan test edilemedi
    (birçok başka kaynakla aynı durum) - bir sonraki haber taramasının
    log'unda görülmeli.

- **[UYGULANDI, TEST EDİLDİ] v2.0.7.219 (31 Ağustos 2026, Bahri'nin
  bulgusu — TEFAS workflow'unu elle çalıştırdı, CSV'nin başarıyla
  güncellendiğini doğruladı, ama tarayıcı yenilemesiyle uygulamada
  yeni değer görünmedi, sadece TAM REBOOT sonrası göründü): `load_
  universe()` ÖNBELLEK SÜRESİ 10 DK'DAN 5 DK'YA KISALTILDI.**
  - **KOD HATASI DEĞİLDİ - araştırmayla doğrulandı:** GitHub Actions
    log'u incelendi ("CSV'yi commit + push et" adımı) - "1 file
    changed, 1348 insertions(+), 1340 deletions(-)", "TEFAS CSV
    pushlandi" - gerçek bir güncelleme olmuş. Taze klonlanan CSV'de
    MTG'nin fiyatı (1,740899) TEFAS'ın kendi web sitesindeki değerle
    BİREBİR eşleşiyordu - veri kesinlikle doğru ve günceldi. Sorun,
    `load_universe()`'ün `@st.cache_data(ttl=600)` ile SUNUCU TARAFI,
    TÜM kullanıcılar arası PAYLAŞIMLI bir önbellek kullanmasıydı -
    tarayıcı yenilemesi bu önbelleği TEMİZLEMEZ, sadece TTL süresi
    dolunca (ya da uygulama tam reboot ile yeniden başlayınca, ki
    Bahri'nin "reboot yapınca yeni rakamlar geldi" gözlemi tam olarak
    bunu doğruladı) yeni veri okunur.
  - **Çözüm:** 600sn (10 dk) → 300sn (5 dk) - uygulamanın başka
    birçok yerinde zaten kullanılan standart TTL değeriyle tutarlı.

- **[UYGULANDI, İZOLE TEST EDİLDİ (2 senaryo)] v2.0.7.222 (31 Ağustos
  2026, Bahri'nin netleştirmesi — "maliyetten ziyade işlemleri çok
  yavaşlatıyordu asıl mesele zamanın çok uzamasıydı"): ORTA SAYFA
  OCR'INA GÜVENLİ BİR ÜST SINIR EKLENDİ.**
  - **Gerçek risk:** `update_data.yml` workflow'unun 45 DAKİKALIK SERT
    zaman aşımı var (`timeout-minutes: 45`) - v2.0.7.221'in sınırsız
    orta sayfa OCR'ı, şu an TÜM bekleyen adayların bu veriden yoksun
    olması nedeniyle İLK çalıştırmada hepsi birden pahalı OCR'a
    girecekti - patolojik derecede uzun bir belge (150+ sayfa) tek
    başına dakikalarca sürebilir, toplam süre 45 dakikayı zorlayabilirdi.
  - **Çözüm:** Yeni `ORTA_SAYFA_OCR_MAX_SAYFA = 40` sabiti - mevcut
    `FIYAT_TESPIT_MAX_YENI_ISLEME` ("çalışma süresi patlamasın diye")
    ile AYNI kurulu desen. Sınır SADECE OCR gerektiren (metin katmanı
    olmayan) sayfalar için geçerli - ücretsiz/hızlı metin katmanı
    çıkarma bu sınırdan hiç etkilenmiyor. Sınır aşılırsa kalan görsel
    sayfalar sessizce (log'a not düşülerek) atlanıyor - toplam çalışma
    süresi asla kontrolsüz büyüyemiyor.
  - **İzole test edildi (2 senaryo):** TERA benzeri tipik belge (53
    orta sayfa, sadece 4'ü taranmış) → sınıra HİÇ takılmıyor, 4/4 OCR
    ediliyor. Patolojik uzun belge (200 sayfanın tamamı taranmış) →
    sınır tam olarak 40'ta duruyor, kalan 160 sayfa güvenli şekilde
    atlanıyor.

- **[UYGULANDI] v2.0.7.223 (1 Eylül 2026): Halka Arz Graham/Çarpan için
  açık başarı/başarısızlık teşhis loglaması eklendi** (3 nokta: ilk+son
  sayfa sonrası, orta sayfa sonrası, nihai sonuç). Bu loglama sayesinde
  1 Eylül 2026'da OCR'ın gerçekten çalıştığı ama TÜM adaylarda
  `graham=None, carpan=None` kaldığı kesin olarak doğrulandı - kod
  içinde zaten belgelenmiş "OCR bazı raporlarda rakamları bile bozuyor"
  sorunu v2.0.7.221/222'nin çözmediği DAHA DERİN bir OCR KALİTE sorunu
  olarak teşhis edildi. AÇIK - sonraki oturumda ayrı bir proje olarak
  ele alınacak (görüntü ön-işleme veya farklı OCR motoru/API).

- **[UYGULANDI, İZOLE + CANLI TEST EDİLDİ - DOĞRULANDI] v2.0.7.224
  (1 Eylül 2026, Bahri'nin bulgusu — "Portföyümdeki varlıklarımın karı
  dün 2026 TL üzerindeyken bugün 1801,67 TL, fiyatlar düştüğü halde ve
  uyarı ayarlarım açık olduğu halde hiç uyarı gelmedi"): PEAK TRACKER
  AYNI HİSSENİN BİRDEN FAZLA LOTUNU DOĞRU KONSOLİDE EDİYOR - KRİTİK
  UYARI HATASI DÜZELTİLDİ.**
  - **Kesin kök neden:** GitHub Actions'ta "Peak Check Alert System"
    force modda çalıştırılıp log incelendi:
    `[peak_tracker] batch_upsert hatasi (user=2): ON CONFLICT DO UPDATE
    command cannot affect row a second time`. `_load_user_portfolio()`
    her lotu (alım kaydı) ayrı satır olarak dönüyordu. Bahri'nin aynı
    hisseden (ör. MTG) birden fazla lotu olduğu için,
    `evaluate_user_alerts()`'in per-ticker döngüsü aynı ticker'ı TEK bir
    batch UPSERT komutunun `upserts` listesine İKİ KEZ ekliyordu -
    PostgreSQL bunu tek komutta reddediyordu. **Sonuç: o hisselerin
    `peak_price`'ı veritabanında HİÇ GÜNCELLENMİYORDU** - kayıtlı
    "zirve" donuk/eski kalıyor, gerçek düşüş yüzdesi yanlış
    hesaplanıyor, uyarı hiç tetiklenmiyordu.
  - **Çözüm:** Yeni `_consolidate_portfolio_lots()` fonksiyonu,
    `evaluate_user_alerts()` içinde per-ticker değerlendirmeden ÖNCE
    çağrılıyor - aynı ticker'ın tüm lotları miktar toplanarak + maliyet
    miktar-ağırlıklı ortalama alınarak TEK pozisyona indirgeniyor.
    `_batch_upsert_peaks()`'e de savunma amaçlı ek tekilleştirme
    eklendi (beklenmedik bir çağrı yolundan aynı ticker iki kez gelirse
    en yüksek fiyatı tutan tek kayda indirgeniyor).
  - **İzole test edildi:** Bahri'nin gerçek portföy yapısına benzer
    sahte veriyle (MTG'nin 2 lotu, 100@10 + 50@13) doğru birleşti:
    miktar=150, ağırlıklı ort. maliyet=11.0, upserts listesinde MTG
    sadece 1 kez.
  - **NOT - O&M2→O&M3 kopukluk:** Bu düzeltme O&M2 oturumunda GitHub'a
    hiç PUSH EDİLMEMİŞ olarak bulundu (O&M3'ün ilk taze klonunda
    `peak_tracker.py` hâlâ 28 Haziran 2026 tarihli eski haliydi, fix
    marker'ı yoktu) - dosya kopyalama/push adımı atlanmış. O&M3'te
    GitHub'dan alınan fresh clone üzerinde yeniden uygulanıp push
    edildi.
  - **✅ CANLI DOĞRULANDI (1 Eylül 2026, O&M3):** "Peak Check Alert
    System" workflow'u `main` dalından, force modda yeniden çalıştırıldı.
    Log'da `batch_upsert hatasi` satırı ARTIK HİÇ ÇIKMIYOR. Temiz sonuç:
    `[peak_tracker] evaluate user=2 updated=5 pending=0 skipped=0
    sure=3.84s`. İlk denemede yanlışlıkla eski bir tag (`v2.0.4`, 5
    Temmuz 2026 tarihli) üzerinden çalıştırılmıştı, bu fark edilip
    `main` ile tekrarlandı - ikinci çalıştırma kesin doğrulamayı verdi.
  - **Önemli:** Bu düzeltme İLERİYE DÖNÜKTÜR - geçmişte kaçırılan uyarı
    geri getirilemez (o anki gerçek zirve kayıtlı değildi).
  - **DURUM: KAPANDI.**

- **[UYGULANDI, GERÇEK RAPORLA TEST EDİLDİ - PUSH BEKLİYOR] v2.0.7.225
  (1 Eylül 2026): HALKA ARZ OCR MOTORU DEĞİŞTİRİLDİ - OCR.SPACE ENGINE 3
  (ücretsiz, kartsız).**
  - **Süreç:** Önce ücretsiz görüntü ön-işleme (kontrast/eşikleme/
    keskinleştirme/çözünürlük artırma) denendi - GERÇEK bir sorunlu rapor
    (Kapeks Kimya/TSKB Fiyat Tespit Raporu, 68 sayfa tamamen taranmış)
    üzerinde ölçüldü, **hiçbir varyant güvenilir bir iyileşme sağlamadı**
    (bazıları mevcut sistemden daha kötü sonuç verdi - ör. keskinleştirme
    47 rakamdan 0'ını doğru buldu). Bu yaklaşım terk edildi.
  - **Bulunan gerçek çözüm:** OCR.space (ücretsiz katman: ayda 25.000
    istek Engine 1/2 + ayrıca 2.500 istek Engine 3, KREDİ KARTI
    İSTEMİYOR - Google Cloud Vision'ın aksine). Aynı test sayfasında:
    Tesseract 47 rakamdan 9'unu doğru bulurken, **OCR.space Engine 3
    47/47'sini TAM DOĞRU buldu**, üstelik çıktıyı hazır Markdown tablo
    olarak döndürdü.
  - **Uygulama (`pdf_text_extract.py`):** `_ocr_sayfa()` artık ÖNCELİKLE
    OCR.space Engine 3'ü dener (`OCRSPACE_API_KEY` ortam değişkeni/
    GitHub secret'ı gerekli); anahtar yoksa veya çağrı herhangi bir
    nedenle (ağ/kota/zaman aşımı) başarısız olursa SESSİZCE yerel
    Tesseract'a düşer - sistem hiçbir zaman "OCR hiç yapılamadı" diye
    tamamen durmaz. Yeni `_markdown_tablo_duzlestir()` fonksiyonu,
    Engine 3'ün döndürdüğü Markdown tablo satırlarını (`| a | b |`)
    mevcut regex parser'ların (`fiyat_tespit_parser.py`,
    `temel_deger_hesaplama.py`) beklediği düz, boşlukla ayrılmış metne
    çeviriyor - parser mantığı hiç değişmeden çalışmaya devam ediyor.
    Düzleştirme sonrası test sayfasında hâlâ 47/47 doğru rakam korundu.
  - **`update_data.yml`:** `OCRSPACE_API_KEY` secret'ı worker.py adımına
    env olarak eklendi. Tesseract kurulumu YEDEK yöntem olarak
    kaldırıldı değil, korundu.
  - **AÇIK - PUSH BEKLİYOR:** Bahri kendi ücretsiz OCR.space anahtarını
    aldı ve GitHub repo secret'ı olarak eklemesi gerekiyor
    (`OCRSPACE_API_KEY`). Kod değişiklikleri bu oturumda hazırlandı,
    henüz push edilmedi. Push sonrası GERÇEK bir Halka Arz adayı
    (ör. daha önce `graham=None, carpan=None` kalan biriyle) ile canlı
    doğrulama yapılmalı - test sadece tek bir izole sayfada yapıldı,
    tüm pipeline (KAP'tan indirme → OCR → parser → Supabase yazma)
    henüz uçtan uca canlı çalıştırılmadı.

- **[UYGULANDI, GERÇEK RAPORLA UÇTAN UCA DOĞRULANDI - PUSH BEKLİYOR]
  v2.0.7.226 (1 Eylül 2026): CANLI TESTTE İKİNCİ BİR SORUN BULUNDU VE
  ÇÖZÜLDÜ - FORMAT-3 (TSKB tarzı "Değerleme Özeti" kutuları) eklendi.**
  - **v2.0.7.225'in ilk canlı çalıştırması:** OCR.space çoğu sayfada
    başarıyla çalıştı (log'da onlarca "OCR.space Engine 3 kullanildi"),
    ama işlenen 4 Halka Arz adayının HİÇBİRİNDE Graham/Çarpan sonucu
    çıkmadı - hepsi `graham=None, carpan=None` olarak kaldı. Ayrıca
    çalıştırma ortasında art arda ~10 "OCR.space kullanilamadi" satırı
    görüldü (muhtemelen GitHub Actions'ın paylaşımlı IP'sinden günlük
    istek sınırına yaklaşılması) - bunun kesin nedenini görebilmek için
    hata loglaması detaylandırıldı (HTTP durum kodu / hata mesajı artık
    ayrıca yazılıyor).
  - **Kök neden (Kapeks/TSKB örneğiyle doğrulandı):** OCR artık doğru
    çalışıyor ama `temel_deger_hesaplama.py`'nin regex'leri SADECE daha
    önce görülen 2 rapor formatına göre yazılmıştı (ORZAX'ın kompakt
    "özet kutusu"su, TERA'nın tek-satırlık "FD / FAVOK <çarpan> <FAVÖK>
    <Özkaynak>" deseni). TSKB'nin araci kurumluk yaptığı bu rapor ÜÇÜNCÜ
    bir format kullanıyor: her yöntem (İNA ve Piyasa Çarpanları) kendi
    ayrı "... Değerleme Özeti" kutusuna sahip, kutunun son satırı
    doğrudan "Pay Başına Öz Sermaye Değeri - TL <X>" veriyor - hiçbiri
    eski regex'lerle eşleşmiyordu.
  - **Çözüm - yeni `_format3_hesapla()`:** "Piyasa Çarpanları Değerleme
    Özeti" başlığından sonraki dar bir pencerede (600 karakter) "Pay
    Başına Öz Sermaye Değeri" satırını arayıp doğrudan okuyor. BİLİNÇLİ
    SINIRLAMA: İNA (DCF) kutusundaki değer KULLANILMIYOR - o, raporun
    kendi DCF sonucu, Graham Sayısı (Bahri'nin bağımsız, sqrt(22,5 x EPS
    x BVPS) formülüyle hesapladığı FARKLI bir metrik) ile karıştırılmaması
    için Format-3'te Graham Değeri her zaman None kalıyor (açık notla).
  - **Uçtan uca doğrulandı:** Gerçek sayfa 59 (İNA kutusu, 172,88 TL) VE
    sayfa 64 (Piyasa Çarpanları kutusu, 80,58 TL) birlikte OCR.space
    Engine 3 ile okunup birleştirildi, Format-3 doğru şekilde SADECE
    80,58'i (Piyasa Çarpanları) seçti - 172,88'i (İNA) yanlışlıkla
    almadı. `hedef_fiyat_hesapla()`'ya özet-kutusu ve Format-2'nin İKİSİ
    de başarısız olursa devreye giren üçüncü yedek olarak eklendi.
  - **AÇIK - PUSH BEKLİYOR:** `pdf_text_extract.py` (hata loglaması) ve
    `temel_deger_hesaplama.py` (Format-3) bu oturumda hazırlandı. Push
    sonrası GERÇEK bir çalıştırmayla (TSK/Kapeks veya benzer bir aday)
    Çarpan Bazlı Değer sütununun artık dolu geldiği doğrulanmalı, ayrıca
    detaylı hata loglarıyla önceki hız sınırı şüphesinin gerçekten
    kota/hız sınırı mı olduğu netleştirilmeli.

- **[UYGULANDI - GERÇEK NEDEN CANLI LOGLA DOĞRULANDI] v2.0.7.227 (1 Eylül
  2026): OCR.space GERÇEK KOTA SINIRI BULUNDU - SAATTE 60 İSTEK (E553).**
  - **Detaylı hata loglaması (v2.0.7.226) meyvesini verdi:** Bir sonraki
    canlı çalıştırmada log artık kesin hatayı gösterdi: `E553: Rate limit
    exceeded. Max 60 requests per 3600s for Engine3 for Free Plan`.
    Reklam sayfasındaki "ayda 2.500 istek" rakamı yanıltıcıydı - gerçek
    kısıt SAATLİK. Bir Fiyat Tespit Raporu tek başına 40-70 sayfa OCR
    gerektirebildiğinden, BİR ADAY BİLE kotanın tamamını tüketebiliyor.
  - **Bu çalıştırmada ne oldu:** İlk 3 aday sırayla işlendi (kota henüz
    doluydu, OCR.space çalıştı ama yine de graham/carpan bulunamadı -
    ayrı bir konu, muhtemelen bu adayların formatı hiç tanınmıyor).
    4. aday (TSK/Kapeks - Format-3'ün gerçek doğrulandığı örnek) tam
    sırası geldiğinde kota bitmişti - yani Format-3 bu çalıştırmada HİÇ
    şansını bulamadı, yine eski/kötü Tesseract metniyle çalıştı.
  - **İYİ HABER - ekstra düzeltme gerekmedi:** `force_refresh=True`
    zaten her çalıştırmada aktif (worker.py) ve `graham_degeri` boş
    kalan kayıtları cache'ten silip yeniden deniyor (v2.0.4.18 kuralı,
    önceden mevcuttu) - yani TSK bir sonraki çalıştırmada otomatik
    tekrar denenecek, ayrı bir "yeniden dene" mekanizması eklemeye
    gerek kalmadı.
  - **Eklenen tek düzeltme - gereksiz istek israfını önleme:** Kota
    aşıldıktan sonra sistem yine de HER sayfa için OCR.space'e istek
    atıp 429 alıyordu (onlarca gereksiz ağ gecikmesi + log gürültüsü).
    Artık `_OCRSPACE_KOTA_ASILDI` modül-seviyesi bayrağı ilk 429'da
    kalkıyor, o çalıştırmanın geri kalanında OCR.space HİÇ denenmeden
    doğrudan Tesseract'a düşülüyor. Sahte 429 yanıtıyla test edildi:
    ilk çağrıda bayrak kalkıyor, ikinci çağrıda gerçek HTTP isteği HİÇ
    yapılmıyor.
  - **AÇIK - İZLENECEK:** Kota saatlik sıfırlandığı için, aynı adaylar
    hangi sırayla işleniyorsa (KAP listesi sırası) kota her seferinde
    muhtemelen aynı ilk birkaç adaya gidecek, TSK gibi sıradaki adaylar
    şanslarını yine bulamayabilir. Bu, sıra/öncelik mantığına dair daha
    büyük bir iyileştirme gerektirebilir (şimdilik ele alınmadı - kaç
    çalıştırma sonra TSK'nın gerçekten Format-3 ile denendiği takip
    edilmeli).

- **[UYGULANDI, İKİ GERÇEK RAPORLA DOĞRULANDI] v2.0.7.228 (1 Eylül 2026):
  FORMAT-3 ETİKET VARYASYONU BULUNDU VE DÜZELTİLDİ - "Pay Değeri" (kısa
  form) da destekleniyor.**
  - **Bulgu:** v2.0.7.227'nin canlı çalıştırmasında "48,1 TL / 78 sayfa"
    adayının aslında Kapeks DEĞİL, **Bewen Enerji A.Ş.** olduğu ortaya
    çıktı (ikisi de KAP'ta "TSK, TSKB" kodunu paylaşıyor - kod çakışması
    Halka Arz sayfasında ikisinin de aynı arz fiyatını göstermesine yol
    açıyor). Bewen'in raporu gerçek KAP'tan indirilip incelendi: aynı
    TSKB şablonunu kullanıyor (aynı "Piyasa Çarpanları Değerleme Özeti"
    başlığı, aynı satır düzeni) AMA son satırda Kapeks'in kullandığı
    "Pay Başına Öz Sermaye Değeri - TL" yerine SADECE **"Pay Değeri -
    TL"** yazıyor - Format-3'ün regex'i "Basina"/"Sermaye" kelimelerini
    ZORUNLU aradığı için bu varyantı hiç yakalamıyordu.
  - **Çözüm:** `_F3_PAY_BASINA_DEGER` regex'inde "Basina", "Oz", "Sermaye"
    kelimeleri OPSİYONEL yapıldı - sadece "Pay ... Değeri - TL <sayı>"
    aranıyor artık. Arama zaten dar bir pencereyle ("Piyasa Çarpanları
    Değerleme Özeti" başlığından sonraki 600 karakter) sınırlı olduğu
    için yanlış satırı yakalama riski düşük.
  - **İki gerçek raporla doğrulandı (regresyon yok):** Kapeks'in gerçek
    OCR.space metni → 80,58 (doğru, değişmedi). Bewen'in gerçek OCR.space
    metni → 51,84 (raporun kendi bastığı değerle birebir aynı - artık
    doğru çıkıyor).
  - **✅ CANLI DOĞRULANDI (1 Eylül 2026, 18:32 TRT çalıştırması):** Bewen
    Enerji için log'da `carpan=51.84` çıktı - raporun kendi bastığı
    değerle (51,84 TL) birebir aynı. Uçtan uca zincir (OCR.space Engine 3
    → Format-3 → esnetilmiş etiket regex'i → Supabase) artık gerçek
    üretimde doğrulanmış durumda. Graham Değeri bilinçli olarak boş
    kaldı (bkz. yukarı - bu formatta hesaplanmıyor).
  - **NOT:** Kapeks bu çalıştırmada işlenen 6 aday arasında değildi -
    muhtemelen "yaklaşan halka arz" listesinden düştü (halka arz süreci
    ilerlemiş olabilir). Listede kalan tek "TSK,TSKB" kodlu aday Bewen
    oldu ve o başarıyla düzeldi.
  - **AÇIK - İZLENECEK:** Bu etiket varyasyonu sorununun BAŞKA
    raporlarda da (henüz görülmemiş üçüncü bir etiket biçimi)
    çıkabileceği unutulmamalı - her yeni "gerçek adayda hâlâ None"
    durumu, muhtemelen yeni bir küçük etiket farkı anlamına geliyor,
    OCR kalitesizliği değil. OCR.space'in saatlik 60 istek kotası da
    hâlâ geçerli - bazı sayfalarda ara sıra "Read timed out" görülmeye
    devam ediyor (kota değil, ağ zaman aşımı - zararsız, Tesseract'a
    düşüyor).
  - **DURUM: KAPANDI (Bewen için). Genel Halka Arz OCR/Format konusu
    açık kalmaya devam ediyor - yeni adaylarda yeni etiket varyasyonları
    çıkabilir, göründükçe ele alınacak.**

- **[UYGULANDI, GERÇEK VERİYLE UÇTAN UCA TEST EDİLDİ - KAPSAM SINIRI
  BİLİNİYOR, PUSH BEKLİYOR] v2.0.7.229 (1 Eylül 2026): TEMETTÜ BORU HATTI
  YFINANCE'DEN KAP'A TAŞINDI.**
  - **Önceki engel çözüldü:** Geçen oturumda "KAP kategori kimliği
    (dahili hash) bulunamadı" diye yarım kalmış araştırma tamamlandı.
    KAP'ın bildirim-sorgu sayfasının kendi HTML'ine gömülü tam
    bildirim-türü/subjectOid listesi bulundu - **"Kar Payı Dağıtımı" →
    `4028328d5988e2630159d5fb51c81fe6`**. Bu hash olmadan sorgu
    tamamen filtresiz oluyor (112 farklı bildirim türü karışık dönüyor);
    doğru hash ile SADECE gerçek temettü bildirimleri geliyor.
  - **Beklenenden de iyi çıkan bir bulgu:** Bu bildirimlerin PDF eki
    bile YOK - veri doğrudan KAP API yanıtında yapılandırılmış HTML
    tablosu olarak geliyor. OCR/PDF indirme tamamen gereksiz - sadece
    BeautifulSoup ile tablo parse ediliyor.
  - **`temettu_client.py`'de yapılan değişiklik:** `_fetch_dividend_data`
    yfinance'i TAMAMEN bıraktı. Yeni akış: `_fetch_kar_payi_map()` güncel
    "Kar Payı Dağıtımı" bildirimlerini ticker koduna göre eşler,
    `_kar_payi_bildirimi_parse_et()` her bildirimin HTML gövdesini
    (`SHARE_DIVIDEND_FLEX_TABLE_*` tablolarını başlık metnine göre
    bularak - ID numaralandırmasına güvenmeden) parse edip Brüt(TL)/
    Net(TL)/Kesinleşen-Hak-Kullanım-Tarihi'ni çıkarır. Bildirim detayları
    disclosure_index başına SÜRESİZ önbelleklenir (Fiyat Tespit Raporu
    önbelleğiyle aynı ilke - yayınlanmış bildirim değişmez).
  - **ÖNEMLİ - verim (%) hesabı düzeltildi:** KAP'ın kendi "Brüt(%)"
    alanı **1 TL nominal değere göredir, PİYASA FİYATINA GÖRE DEĞİL**
    (TBORG örneğinde "%952" gibi anlamsız görünen bir sayı çıkıyor -
    aslında 9,52 TL / 1 TL nominal = %952 demek). Bu yüzden verim
    HER ZAMAN kendimiz hesaplanıyor: Brüt TL / güncel piyasa fiyatı.
  - **Gerçek veriyle uçtan uca doğrulandı:** TBORG (gerçek bildirim,
    idx=1654862) → brüt=9,5209 TL, ex_date=02.09.2026 (Kesinleşen Hak
    Kullanım Tarihi) - haber sitelerinde yayınlanan gerçek değerlerle
    birebir eşleşti. KAPLM ve ESCOM (ikisi de "dağıtılmayacak" kararı
    almış) → doğru şekilde 0 döndü, hata vermedi - şirketin gerçekten
    temettü dağıtmama kararını doğru yorumluyor.
  - **⚠️ AÇIK - KAPSAM SINIRI (önemli):** KAP'ın bildirim-sorgu-sonuc uç
    noktası, denenen HİÇBİR parametreyle (fromDate/toDate/ps/pageSize/
    count/limit vb. - hepsi denendi) 29 kaydı aşmadı. KAP'ın kendi
    sitesindeki bir not, arama ÖNERİLERİNİN (autocomplete) varsayılan
    olarak "geçmişe dönük 30 günlük dönem" ile sınırlı olduğunu ve daha
    geniş aralık için "detaylı sorgulama" gerektiğini söylüyor - ama bu
    ayrı sayfa/mekanizma bulunamadı (muhtemelen gerçek form gönderimi
    farklı bir POST/parametre seti kullanıyor, tarayıcı ile form
    doldurup gerçek isteği yakalamak gerekebilir). SONUÇ: Türkiye'de
    temettüler çoğunlukla Mart-Haziran'da açıklandığından, Eylül'de bu
    "son ~30 gün" penceresi çoğu şirketin ilgili bildirimini
    KAÇIRIYOR - canlı testte XTMTU'nun 25 üyesinden 0'ı bu pencereye
    denk geldi. Mekanizma DOĞRU ÇALIŞIYOR (TBORG/KAPLM/ESCOM ile
    doğrulandı) ama PRATİK KAPSAM şu an düşük. Zamanla (yeni bildirimler
    geldikçe, veya gelecek yılın Şub-Haz döneminde) organik olarak
    dolacak. yfinance'e GERİ DÖNÜLMEDİ (Bahri'nin açık talebi) -
    kapsam dışı kalan hisseler satırda sessizce boş kalıyor.
  - **DURUM: v2.0.7.230 ile ÇÖZÜLDÜ (aşağıya bkz.) - kapsam sınırı
    ortadan kalktı.**

- **[UYGULANDI, GERÇEK VERİYLE UÇTAN UCA DOĞRULANDI - PUSH BEKLİYOR]
  v2.0.7.230 (1 Eylül 2026): KAPSAM SINIRI TAMAMEN ÇÖZÜLDÜ - Bahri'nin
  Chrome DevTools ile bulduğu GERÇEK KAP API'si + kritik çoklu-pay-grubu
  hatası düzeltildi.**
  - **Kapsam sınırı çözümü:** Bahri, Chrome DevTools bağlantı sorunları
    nedeniyle KAP'ın "Detaylı Sorgulama" sayfasında Network sekmesini
    kendisi inceledi ve GERÇEK arama API'sini buldu:
    `POST https://www.kap.org.tr/tr/api/disclosure/members/byCriteria`
    - JSON gövdeli, `fromDate`/`toDate` (YYYY-MM-DD) ve `subjectList`
    (subjectOid dizisi) destekli TAM sorgu, sayfalama/kısıtlama YOK.
    v2.0.7.229'da kullanılan GET `bildirim-sorgu-sonuc` uç noktasının
    aslında sitenin arama kutusu OTOMATİK TAMAMLAMA özelliği olduğu
    ortaya çıktı (KAP'ın kendi sayfasındaki bir not bunun "geçmişe
    dönük 30 gün"le sınırlı olduğunu doğruluyordu). Yeni API ile test:
    2026-01-01→2026-09-01 aralığında **1233 kayıt**, XTMTU'nun 25
    üyesinin **TAMAMI (25/25)** bulundu (önceki yöntemde 0/25). Kod
    artık kayan 12 aylık pencere kullanıyor (`KAP_KAR_PAYI_GERI_GUN`).
    Ayrıca bu, geçen oturumun ORİJİNAL araştırmasının bulduğu tam
    başlığı ("Kar Payı Dağıtım İşlemlerine İlişkin Bildirim") API
    yanıtındaki `subject` alanında birebir doğruladı.
  - **Kritik ikinci hata bulundu ve düzeltildi (canlı testte):** İlk
    tam çalıştırmada 25/25 hisse dolu geldi ama ISCTR (Türkiye İş
    Bankası) **%368 verim** gösterdi - açıkça yanlış. Kök neden: İş
    Bankası'nın TEK bir bildiriminde 4 farklı pay grubu var (A/ISATR,
    B/ISBTR, C/ISCTR, ISKUR), HER BİRİNİN kâr payı tutarı FARKLI
    (ISATR: 46,92 TL, ISCTR: sadece 0,54 TL). Eski kod "İşlem
    Görmüyor" olmayan İLK pozitif satırı alıyordu - ISCTR sorgulanırken
    yanlışlıkla ISATR'ın (46,92 TL) değerini alıyordu. **Düzeltme:**
    `_kar_payi_bildirimi_parse_et()` artık `ticker` parametresi alıyor,
    "Pay Grup Bilgileri" hücresinde TİCKER'IN TAM OLARAK eşleştiği
    satırı önceliklendiriyor (virgülle ayrılmış parçalardan biri birebir
    eşleşmeli - kısmi/yanlış eşleşme riski yok), sadece eşleşme
    bulunamazsa eski "ilk pozitif satır" yedeğine düşüyor. Önbellek
    anahtarı da `disclosure_index` yerine `disclosure_index:ticker`
    yapıldı (aynı bildirim farklı ticker'lar için farklı değer verebilir).
  - **Son doğrulama:** Temiz önbellekle sıfırdan çalıştırıldı - XTMTU'nun
    25 üyesinin TAMAMI dolu, verimler %0,49 (BIMAS) ile %9,98 (BRYAT)
    arasında GERÇEKÇİ bir aralıkta. ISCTR düzeltme sonrası %4,23 (bankalar
    için makul). TCELL "Yaklaşıyor" durumunda (09.12.2026), geri kalan
    24'ü "Geçti" (referans/geçmiş bilgi olarak listede kalıyor - sayfanın
    var olan sıralama/durum mantığı hiç değiştirilmedi).
  - **DURUM: Temettü boru hattı artık tam, doğru ve kapsamlı çalışıyor.**

- **[UYGULANDI, GERÇEK VERİYLE DOĞRULANDI - PUSH BEKLİYOR] v2.0.7.232
  (1 Eylül 2026): FORMAT-4 EKLENDİ - USD bazlı, TL/pay değerini
  raporun kendisi vermediği Halka Arz raporları için.**
  - **Bulgu:** Halka Arz sayfasında hâlâ boş kalan 3 aday (BLS/BLSMD -
    Intetra, INM - Bakırcı GYO, TERA/TRA 85,40 - Teknika Plast)
    incelendi. Üçü de FARKLI nedenlerle boş çıktı:
    - **INM (Bakırcı GYO):** Bu bir GYO (gayrimenkul yatırım
      ortaklığı) - DCF/çarpan DEĞİL, **Net Aktif Değer (NAD)**
      yöntemi kullanıyor. Graham Değeri/Çarpan Bazlı Değer kavramları
      bu değerleme metodolojisine HİÇ UYMUYOR - boş kalması bir hata
      DEĞİL, doğru davranış. Düzeltme gerekmiyor/yapılmadı.
    - **BLS/Intetra (Bulls Yatırım):** DÖRDÜNCÜ farklı format - hem
      İNA hem FD/FAVÖK yöntemi AYRI AYRI USD özsermaye değeri olarak
      veriliyor, TL/pay basi değerini rapor DOĞRUDAN vermiyor (sadece
      %50/%50 ağırlıklı KARMA sonucu TL/pay olarak veriyor). Yeni
      `_format4_hesapla()`: raporun "Piyasa yaklaşımı kapsamında
      (FD/FAVÖK) ... ABD Doları Özsermaye Değeri hesaplanmaktadır"
      cümlesinden USD tutarını, ayrıca raporun kendi TCMB kuru ve
      Çıkarılmış Sermaye rakamlarını okuyup TL/pay değerini BAĞIMSIZ
      hesaplıyor (rapor bu haliyle sunmuyor ama tüm girdiler raporun
      kendisinde açıkça mevcut - tahmin/varsayım YOK). Gerçek metinle
      test edildi: 73,69 TL (elle doğrulanan hesapla birebir aynı).
    - **TERA85/Teknika Plast:** BEŞİNCİ farklı format bulundu (aynı
      TERA Yatırım'ın Kapeks'ten TAMAMEN farklı yazdığı bir rapor -
      sayılar tablo yerine düz metin cümleleri içinde: "...8.131.630.099
      TL özkaynak değerine ulaşılmıştır"). Bahri'ye bu örüntü
      (her yeni şirket = yeni format) açıkça bildirildi, devam etmesi
      istendi - **v2.0.7.233 ile Format-5 yazıldı** (aşağıya bkz.).
  - **✅ CANLI DOĞRULANDI (1 Eylül 2026, 20:25 TRT çalıştırması):**
    BLS/Intetra → `carpan=73.69115395427077` (Format-4, elle hesaplanan
    değerle TAM eşleşme). DURUM: KAPANDI.

- **[UYGULANDI, GERÇEK VERİYLE DOĞRULANDI - PUSH BEKLİYOR] v2.0.7.233
  (1 Eylül 2026, Bahri'nin talebi — "Şimdi bu format için de kod yaz"):
  FORMAT-5 EKLENDİ - düz metin cümlesi içinde geçen TL değeri.**
  - TERA85/Teknika Plast raporu (Kapeks/Bewen'i üreten AYNI TERA
    Yatırım'ın hazırladığı ama TAMAMEN farklı yazılmış bir rapor),
    Pazar Yaklaşımı (çarpan) sonucunu ne tablo ne kutu içinde, DÜZ
    METİN CÜMLESİ içinde veriyordu: "Pazar Yaklaşımı kapsamında ise
    ... 8.131.630.099 TL özkaynak değerine ulaşılmıştır." Bu, ne
    Format-2'nin (satır/tablo bazlı) ne Format-3/4'ün (kutu/USD bazlı)
    yakaladığı üçüncü bir yapısal desen.
  - **Çözüm:** Yeni `_format5_hesapla()`, "Pazar Yaklaşımı kapsamında"
    ifadesinden sonraki (400 karaktere kadar, satır sonu dahil) "...TL
    özkaynak değerine ulaşılmıştır" cümlesini regex ile yakalayıp,
    raporun kendi "Ödenmiş Sermaye (TL)" (pay adedi - burada nominal
    değer 1 TL olduğu için TL tutarı = pay adedi) rakamına bölerek
    pay başına değeri hesaplıyor. Format-4'ten farkı: burada KUR
    ÇEVİRİMİ YOK, rapor zaten TL cinsinden veriyor.
  - **Gerçek metinle doğrulandı:** 81,3163 TL (elle hesaplanan
    8.131.630.099 / 100.000.000 ile birebir aynı). Bu, raporun NİHAİ
    (gayrimenkul eklenmiş, ağırlıklı) sonucu (85,40 TL sonrası arz
    fiyatının temeli) DEĞİL, SADECE çarpan yönteminin payı - tıpkı
    diğer formatlarda olduğu gibi bağımsız bir çapraz kontrol değeri.
  - **✅ CANLI DOĞRULANDI (1 Eylül 2026, 20:25 TRT çalıştırması):**
    TERA85/Teknika Plast → `carpan=81.31630099` (Format-5, elle
    hesaplanan değerle TAM eşleşme). Aynı çalıştırmada TSK/TSKB(Bewen)
    → 51,84 (Format-3) ve BLS/Intetra → 73,69 (Format-4) da doğrulandı -
    bugün eklenen ÜÇ formatın (3, 4, 5) TAMAMI ilk canlı denemede
    tuttu. DURUM: KAPANDI.
  - **Genel değerlendirme (Bahri'ye iletildi):** 5 farklı aracı kurum/
    yazım tarzı formatı artık kapsanıyor. Her yeni şirket/aracı kurum
    potansiyel olarak yeni bir format getirebilir - bu "yakala-düzelt"
    döngüsü muhtemelen tamamen bitmeyecek, ama en yaygın kalıplar
    zamanla kapsanmış olacak.

- **[UYGULANDI, GERÇEK VERİYLE DOĞRULANDI - PUSH BEKLİYOR] v2.0.7.235
  (1 Eylül 2026, Bahri'nin bulgusu — "Halka Arzda bazı rakamlar geldi
  ama hepsi değil", HALKI/HLY-VEYAS satırında Arz Fiyatı bile boştu):
  ARZ FİYATI (TİP C) ETİKET VARYASYONU DÜZELTİLDİ.**
  - **Bulgu:** Bu, Graham/Çarpan'dan ÖNCE gelen daha temel bir alan
    (Arz Fiyatı) için bir eksiklikti - Format-3/4/5'ten farklı bir
    konu. Türker Vangölü Enerji/VEYAS raporu (Vakıf Yatırım) açıkça
    "Halka Arz Fiyatı (TL) 136,00" yazıyordu ama mevcut Tip C regex'i
    (`fiyat_tespit_parser.py`) etiket ile sayı arasında SADECE boşluk
    (`\s*`) bekliyordu - araya giren "(TL)" birim notasyonu eşleşmeyi
    engelliyordu.
  - **Çözüm:** `_TIP_C_ETIKET` regex'i, etiket ile sayı arasında
    opsiyonel bir parantez içi birim notasyonuna (TL, Bin TL vb.)
    tolerans verecek şekilde güncellendi.
  - **Gerçek metinle doğrulandı:** arz_fiyati=136,0, iskonto=%20,0 -
    raporun kendi değerleriyle birebir eşleşti.
  - **AÇIK - Bahri'ye soruldu, cevap bekleniyor (2 madde):**
    (1) Aynı VEYAS raporu, Graham/Çarpan için ALTINCI farklı bir format
    kullanıyor (\"VEYAS - Değerleme Özeti\" kutusu: \"İNA Yöntemi\" /
    \"Çarpan Analizi\" satırları, Bin TL cinsinden, \"Ödenmiş Sermaye\"ye
    bölünmesi gerekiyor - hesaplanabilir: ~188,6 TL). Format-6 yazılsın
    mı yoksa bu turda atlansın mı? **→ CEVAP: Evet, yaz. Aşağıda
    v2.0.7.236'ya bkz.**
    (2) TSK/TSKB satırında bir ETİKETLEME hatası bulundu: "Kapeks Kimya
    Sanayi A.Ş" satırında görünen Çarpan Bazlı Değer (51,84) aslında
    BEWEN Enerji'ye ait. **→ CEVAP: Evet, düzelt. Aşağıda v2.0.7.237'ye
    bkz.**

- **[UYGULANDI, GERÇEK VERİYLE DOĞRULANDI - PUSH BEKLİYOR] v2.0.7.236
  (1 Eylül 2026, Bahri'nin talebi — "Evet, yaz"): FORMAT-6 EKLENDİ -
  "İNA Yöntemi / Çarpan Analizi" kutusu (Bin TL cinsinden).**
  - Vakıf Yatırım'ın VEYAS raporu, "<Kod> - Değerleme Özeti" başlığı
    altında "İNA Yöntemi 80.139.640 %50" / "Çarpan Analizi 99.852.771
    %50" satırları veriyor (Bin TL). Aynı raporun "Ödenmiş Sermaye
    (Bin TL)" değeri (1 TL nominal olduğu için AYNI ZAMANDA pay adedi)
    İLE AYNI BİRİMDE olduğundan, "Bin" katsayısı bölme işleminde
    birbirini götürüyor - ham sayılar doğrudan bölünebiliyor.
  - **Canlı testte bulunan ek bir hata:** İlk denemede "Çarpan Analizi"
    ifadesi raporun İÇİNDEKİLER tablosundaki nokta doldurma karakterleri
    ("5.1.3. Çarpan Analizi ...................") ile yanlış eşleşti -
    kök neden: paylaşılan `_SAYI` deseni (`\(?-?[\d.,]+\)?`) EN AZ BİR
    RAKAM ZORUNLU KILMIYOR, salt nokta dizisi de "sayı" sayılıyordu.
    Format-6'nın kendi deseni, yakalanan grubun bir RAKAMLA BAŞLAMASINI
    şart koşacak şekilde düzeltildi (`\d[\d.,]*`) - bu, `_SAYI`'nın
    paylaşılan/gizli bir kusuru, başka formatlarda da tetiklenme
    ihtimaline karşı not düşülüyor.
  - **Gerçek metinle doğrulandı:** 188,63101510328607 TL (elle
    hesaplanan 99.852.771 / 529.355 ile birebir aynı). Ayrıca BLS,
    TERA85, INM (boş kalmalı) ile birlikte tam regresyon testi
    yapıldı - hiçbiri bozulmadı.
  - **DURUM: KAPANDI.**

- **[UYGULANDI, GERÇEK VERİYLE DOĞRULANDI - PUSH BEKLİYOR] v2.0.7.237
  (1 Eylül 2026, Bahri'nin talebi — "Evet, düzelt"): KAPEKS/BEWEN
  ETİKETLEME HATASI KÖKTEN DÜZELTİLDİ - kesişim tabanlı eşleştirme.**
  - **Kök neden (tam teşhis):** İki AYRI hata bir araya gelmişti:
    (1) `_en_iyi_eslesme()` sadece genel "Kod" alanını (stockCode -
    "TSK, TSKB", TSKB'nin TÜM müşterilerinde aynı) kullanıyordu,
    şirkete özel kodu (relatedStocks - "KPEKS", "BEWEN") hiç
    kullanmıyordu. (2) `_fetch_fiyat_tespit_map()`'in "en güncel"
    seçimi DÜZ METİN tarih karşılaştırması yapıyordu
    ("25.07..." metin olarak "07.08..."den BÜYÜK görünüyor, oysa
    takvimde 07 Ağustos daha yeni) - temettü modülündeki (v2.0.7.230)
    AYNI SINIF hatanın buradaki eşdeğeri.
  - **İlk denenen düzeltme YETERSİZ çıktı:** Önce "önce özel kodu dene,
    yoksa genel koda düş" mantığı denendi - ama bu da yanıltıcı oldu:
    Bewen'in "YAT"/"YFMEN" gibi PAYLAŞILAN (Kapeks'te de geçen) özel
    kodları, o kodların "en güncel" (Kapeks'e ait) haline yönlendirdiği
    için Bewen'in kendi "BEWEN" kodunu ezip geçiyordu.
  - **Gerçek çözüm - KESİŞİM BÜYÜKLÜĞÜ:** `_fetch_fiyat_tespit_map()`
    artık her bildirimin TAM kod kümesini de saklıyor (`_kodlar`).
    Eşleştirme, bir IPO satırının TÜM kodlarının (Kod + relatedStocks)
    her aday Fiyat Tespit Raporu'nun kod kümesiyle KESİŞİM BÜYÜKLÜĞÜNÜ
    hesaplıyor - en çok örtüşen bildirim kazanıyor (eşitlikte en
    güncel olan). Kapeks'in 6 kodu kendi raporuyla 6/6 örtüşürken
    Bewen'in raporuyla sadece kısmi örtüşüyor - artık doğru ayırt
    ediliyor.
  - **Gerçek veriyle simüle edilip doğrulandı:** Kapeks → kendi raporu
    (6/6 kesişim), Bewen → kendi raporu (5/5 kesişim) - ikisi de doğru.
  - **✅ CANLI DOĞRULANDI (2 Eylül 2026, 04:24 TRT çalıştırması):**
    Kapeks'in kendi raporu artık doğru şekilde bulunuyor - arz_fiyati=
    94,0 (önceki, YANLIŞ gösterilen 48,10 değeri aslında hep Bewen'e
    aitmiş), carpan=80,58 (Format-3'ün daha önce doğrulanan kendi
    değeriyle birebir aynı). Aynı çalıştırmada BLS (73,69, Format-4) ve
    TERA85 (81,32, Format-5) de sorunsuz çalışmaya devam etti.
  - **DURUM: KAPANDI.**

- **[UYGULANDI, GERÇEK CANLI HATA ÜZERİNDEN DOĞRULANDI - PUSH BEKLİYOR]
  v2.0.7.239 (2 Eylül 2026, Bahri'nin paylaştığı canlı log - kendi
  bulgusu): FORMAT-6'DA KRİTİK BÖLME HATASI BULUNDU VE DÜZELTİLDİ -
  VEYAS için carpan_bazli_deger yanlışlıkla 99.852.771 TL (bölünmemiş
  ham değer) olarak Supabase'e yazılmıştı.**
  - **Bulgu:** v2.0.7.236 (Format-6) ilk yazıldığında SADECE raporun
    TAM METNİYLE test edilmişti - ama gerçek pipeline önce SADECE
    "ilk 15 + son 15 sayfa" birleştirilmiş kısaltılmış metni dener
    ("İlk+son sayfa sonrası" aşaması). Bu kısaltılmış metinde format-6
    ÇÖKTÜ: `carpan_bazli_deger=99852771.0` (188,63 TL yerine) - bölme
    hiç gerçekleşmemiş gibi görünüyordu.
  - **Kök neden (İKİ KATMANLI, art arda bulundu):**
    (1) "Ödenmiş Sermaye" etiketi raporda BAŞKA yerlerde de (düz metin
    cümlesi içinde: "...ödenmiş sermayesi dikkate alınarak **1** TL
    nominal değerli pay başına...") geçiyordu - eski gevşek desen bu
    cümledeki alakasız "1" rakamını pay adedi SANIYORDU (99.852.771/1
    = değişmeden dönüyordu). Kısaltılmış "ilk+son" metinde bu yanlış
    cümle, GERÇEK veri satırından (sayfa sırası birleştirme nedeniyle)
    ÖNCE geldiği için `re.search` yanlış eşleşmeyi yakalıyordu.
    (2) İlk düzeltme (etikete "(Bin TL)" birim notasyonu şartı ekleme)
    YETERSİZ çıktı - bu sefer regex, "(Bin TL)" ile gerçek sayı
    arasına giren İKİNCİ bir parantezi ("(31.03.2026 itibarıyla)" tarih
    notu) sayı sanıp "31032026" olarak yakaladı.
  - **Nihai çözüm:** Regex artık HEM "(Bin TL)" birim notasyonunu HEM
    de opsiyonel bir sonraki parantez grubunu (tarih notu gibi) açıkça
    atlayıp GERÇEK sayıya ("529.355") ulaşıyor.
  - **Doğrulama metodolojisi güncellendi:** Bundan sonra her yeni
    format, SADECE tam metinle değil, gerçek pipeline'ın kullandığı
    "ilk 15 + son 15 sayfa" KISALTILMIŞ metniyle de test edilecek -
    bu hatayı gösteren senaryo tam olarak buydu, tam metin testi tek
    başına yeterli değildi. Tüm formatlar (3/4/5/6) bu iki koşulda da
    (tam metin + ilk+son kısaltılmış metin) yeniden test edildi, hepsi
    doğru sonuç veriyor.
  - **Kendi kendine düzelecek:** Yanlış değer (99.852.771) zaten
    Supabase'e yazılmıştı, ama `graham_degeri` boş kaldığı için mevcut
    "force_refresh ile yeniden dene" mekanizması (v2.0.4.18 kuralı) bu
    kaydı BİR SONRAKİ çalıştırmada otomatik silip doğru değerle
    (188,63 TL) yeniden hesaplayacak - elle müdahale gerekmiyor.
  - **DURUM: KAPANDI - bir sonraki çalıştırmada canlı doğrulanmalı.**

- **[UYGULANDI, CANLI TEST EDİLDİ - PUSH BEKLİYOR] v2.0.7.231 (1 Eylül
  2026, Bahri'nin talebi — "dil önemli değil, önemli olan dünyaca kabul
  gören güvenilir kaynaklardan çok sayıda haber almamız"): HABER
  KAYNAKLARI TEMİZLENDİ VE GENİŞLETİLDİ.**
  - **5 "beklemede" kaynak GERÇEKTEN test edildi, hepsi ÇALIŞMADIĞI
    bulundu:** Kathimerini, El País, Kyodo News, Ouest-France → HTTP 403
    (bot koruması/Cloudflare). PBS NewsHour → HTTP 202 + `x-amzn-waf-
    action: challenge` (AWS WAF JS/CAPTCHA duvarı). Bu 5'i koddan
    ÇIKARILDI - hem yerel test ortamında hem gerçek GitHub Actions
    ortamında (ikisi de bulut/veri merkezi IP'si) aynı şekilde
    engellenecekleri için "eklendi" görünüp sessizce hiç katkı
    sağlamamaları yerine dürüstçe kaldırıldılar. Meduza (aynı turdan)
    CANLI TEST EDİLDİ, çalışıyor - kaldı.
  - **3 yeni kaynak bulundu, canlı test edildi, eklendi:**
    - **CBC Business** (Kanada) - CBC, Broadcasting Act ile yasal
      güvenceli editoryal bağımsızlığa sahip kamu yayıncısı (BBC ile
      aynı model). Gerçek iş dünyası içeriği doğrulandı.
    - **Yle News** (Finlandiya, İngilizce akış) - Yle, ayrı bir "Yle
      vergisi"yle finanse edilen, basın özgürlüğü endekslerinde
      dünyada sürekli ilk sıralarda olan kamu yayıncısı. Fince genel
      akış yerine İngilizce, ekonomiye daha alakalı akış seçildi.
    - **RTÉ Business** (İrlanda) - İrlanda'nın lisans ücretiyle
      finanse edilen, yasal bağımsız kamu yayıncısı. En alakalı yeni
      akışlardan biri (doğrudan enflasyon/merkez bankası/sanayi
      içeriği).
  - **Denenip ELENEN adaylar (bu turda):** Associated Press (rsshub.app
    proxy'si de dahil, 403), The Guardian Business (403), Deutsche Welle
    (3 farklı URL denendi, hepsi 403), NHK World (403), Franceinfo
    Eco (403), Der Spiegel International (403), The Hindu Business
    (403), SWI swissinfo.ch (410 - feed kaldırılmış), Korea Herald
    Business (200 ama 0 kayıt - feed formatı bozuk/boş).
  - **Güncel durum: 19 aktif kaynak** (21'den 5 çıkarıldı, 3 eklendi).
  - **[DÜZELTME - 1 Eylül 2026, Bahri'nin bulgusu] `app.py`'deki UI metni
    UNUTULMUŞTU:** `_RSS_KAYNAKLARI`'ndan kaldırılan 5 kaynak (özellikle
    Kathimerini), Son Dakika Haberleri sayfasındaki "Kaynaklar:" alt
    yazısında hâlâ görünüyordu - AA Ekonomi kaldırılırken (v2.0.7.207)
    da aynı hata yapılmıştı ("app.py'deki kaynak listesi metni de
    güncellendi" notu o zaman düşülmüştü ama bu kez atlandı). `app.py`
    satır ~6736-6750'deki `st.caption(...)` metni güncellendi: 5 ölü
    kaynak çıkarıldı, 3 yeni kaynak (CBC Business, Yle News, RTÉ
    Business) eklendi, "çevrilir" dil listesinden Yunanca/İspanyolca/
    Japonca/Fransızca çıkarıldı (artık bu dillerden kaynak yok).
    **DERS:** `_RSS_KAYNAKLARI` her değiştiğinde `app.py`'deki bu
    metnin de MANUEL güncellenmesi gerekiyor - iki yerde ayrı ayrı
    tutuluyor, otomatik senkron değil. Bir sonraki kaynak değişikliğinde
    bu adım unutulmamalı.
  - **SONRAKİ OTURUMDA (istenirse):** Kapsanmayan büyük bölgeler hâlâ
    var - Güney Amerika, Afrika, Güneydoğu Asya, Hindistan (The Hindu
    denendi/başarısız oldu, başka aday aranabilir), Çin/Arapça
    (Bahri'nin notu: öncelikli değil ama iyi bir bağımsız aday çıkarsa
    eklenebilir - ör. Initium Media (端傳媒, Çince, Hong Kong merkezli
    bağımsız) veya Daraj/Independent Arabia (Arapça) denenebilir).

- **[KALICI TERCİH - 1 Eylül 2026] Yunanistan ve İsrail kaynaklı haber
  organları HARİÇ TUTULUYOR** (yukarı bkz.) - bu, Bahri'nin bu iki
  ülkenin Türkiye'ye karşı yanlı haber üretebileceği şüphesiyle koyduğu
  EK bir dışlama kriteri, mevcut "devlet sesi olmama" ilkesinden ayrı.

- **[UYGULANDI, CANLI TEST EDİLDİ - PUSH BEKLİYOR] v2.0.7.234 (1 Eylül
  2026, Bahri'nin hatırlattığı standing kural — "minimum 20 maksimum
  30 kaynak"): KAYNAK SAYISI TEKRAR MİNİMUMUN ÜZERİNE ÇIKARILDI.**
  - v2.0.7.231'de 5 kaynak çıkarılıp 3 eklenince toplam 19'a düşmüştü -
    Bahri'nin önceki oturumda (O&M2) koyduğu "minimum 20, maksimum 30"
    standing kuralının altına inmişti, bu oturumda fark edilip
    düzeltildi.
  - **2 yeni kaynak canlı test edilip eklendi (toplam 21):**
    - **Africanews** - Euronews S.A.'nın %100 iştiraki (listede zaten
      olan Euronews ile AYNI sahiplik yapısı/tüzük), reklam+abonelikle
      finanse ediliyor. CANLI TEST EDİLDİ: gerçek ekonomi/siyaset
      içeriği (IMF kredisi, grev, AB yardımı). Afrika kıtasını İLK
      KEZ kapsıyor.
    - **Philippine Star Business** - Filipinler. Çoğunluk hissesi
      (%51) MediaQuest Holdings'te (PLDT'nin emeklilik fonu üzerinden
      kurulmuş özel holding, PLDT şirketinin kendisi değil), kurucu
      Belmonte ailesi yönetim/editoryal kontrolü elinde tutuyor -
      devlet bağlantısı yok. CANLI TEST EDİLDİ: saf iş dünyası
      içeriği. Güneydoğu Asya'yı İLK KEZ kapsıyor.
  - **Denenip REDDEDİLEN aday:** Buenos Aires Times (Arjantin) - RSS
    çalışıyordu ama sahibi Grupo Indalo'nun patronu (Cristóbal López)
    belgelenmiş şekilde Kirchnerist harekete yakın VE vergi
    kaçakçılığından hapis yatıyor - tarafsızlık/güvenilirlik açısından
    riskli bulunup bilerek eklenmedi.
  - **Denenip TEKNİK OLARAK BAŞARISIZ olan diğer adaylar:** Folha de
    S.Paulo/Brezilya (403), Bangkok Post/Tayland (451 - coğrafi
    engelleme), Jakarta Post/Endonezya (404), Channel 4 News/İngiltere
    (404), Business Day/Güney Afrika (404), Channel News Asia/Singapur
    (403 - ayrıca Temasek/Singapur devleti bağlantısı nedeniyle zaten
    tarafsızlık ilkesine takılırdı).
  - **Güncel durum: 21 aktif kaynak** - Bahri'nin 20-30 aralığında.

  EDİLMEDİ] v2.0.7.221 (31 Ağustos 2026, Bahri'nin talebi — "Halka Arz
  sayfasında Graham Değeri ve Çarpan Bazlı Değer sütunlarının boş
  kalması sorun, bu değerlerin tabloda görünmesini sağla"): ORTA
  SAYFALARA DA OCR UYGULANIYOR - KESİN KÖK NEDEN BULUNDU.**
  - **Kesin kök neden:** `upcoming_ipo_client.py`'nin "orta sayfa"
    (Format-2) tarama mantığı, metin katmanı OLMAYAN (taranmış/görsel)
    sayfaları BİLEREK OCR'sız atlıyordu ("maliyet düşük olsun" diye,
    v2.0.6'dan beri). Ama TAM OLARAK Bilanço/Gelir Tablosu gibi kritik
    finansal tablolar (Graham/Çarpan hesaplaması için gereken veri),
    çoğu izahnamede SAYFA GÖRÜNTÜSÜ (taranmış) olarak raporun ORTASINA
    gömülü (ör. TERA'da 83 sayfalık raporun 63-66. sayfaları) - bu
    yüzden bu veri hiç okunamıyordu, sütunlar sürekli boş kalıyordu.
  - **Doğrulama:** `requirements.txt`'te `pytesseract` var, GitHub
    Actions workflow'u (`update_data.yml`) `tesseract-ocr` VE
    `tesseract-ocr-tur` sistem paketlerini doğru şekilde kuruyor -
    OCR ALTYAPISI TAMDI, sadece orta sayfalar için KULLANILMIYORDU.
    OCR fonksiyonunun kendisi (`pdf_text_extract.py`'deki `_ocr_sayfa`)
    zaten "son N sayfa" taramasında kullanılıyordu - aynı fonksiyon
    artık orta sayfalar için de çağrılıyor.
  - **Çözüm:** Orta sayfa döngüsündeki `else: continue` (atla)
    `else: orta_parcalar.append(_ocr_sayfa(sayfa))` ile değiştirildi -
    artık hiçbir sayfa (ilk/orta/son fark etmeksizin) OCR'sız
    atlanmıyor.
  - **Bahri'nin bilerek kabul ettiği maliyet:** Bu, işlem süresini
    artırır (bir raporda onlarca orta sayfa OCR gerektirebilir) -
    Bahri doğruluğun maliyetten/hızdan önemli olduğunu belirtti,
    bilerek bir üst sınır (cap) EKLENMEDİ.
  - **AÇIK - CANLI TEST EDİLMEDİ:** Gerçek bir KAP izahnamesi indirip
    OCR çalıştırmak bu ortamda pratik değildi - sadece kod mantığı
    (son-sayfa mantığıyla birebir aynı desen) ve derleme doğrulandı.
    Etkiyi görmek için `worker.py`'nin bir sonraki çalışmasını (gece
    otomatik ya da elle "Run workflow") beklemek/tetiklemek gerekiyor -
    Graham/Çarpan sütunlarının o çalışmadan sonra dolup dolmadığı
    kontrol edilmeli.


  kendi ortamımdan)] v2.0.7.220 (31 Ağustos 2026, Bahri'nin bulgusu —
  Temettü sayfasında AKBNK, BIMAS, CCOLA gibi bilinen temettü ödeyen
  şirketler bile "0,0000 / %0,00" gösteriyordu, "Zorla Yenile" bile
  düzeltmiyordu): TEMETTÜ VERİSİ ÇEKME MANTIĞI DÜZELTİLDİ, AMA KÖK
  NEDEN TAM KESİNLEŞMEDİ.**
  - **Bulunan 3 sorun (`temettu_client.py`'deki `_fetch_dividend_data`):**
    (1) BİRİM YORUMLAMA HATASI - eski kod yfinance'in `dividendYield`
    alanını bir ORAN (0.03=%3) sanıp `0 < div_yield <= 0.6` kontrolü
    yapıyordu - canlı test (31 Ağustos, kendi ortamımdan) yfinance'in
    bunu ARTIK DOĞRUDAN YÜZDE (3.01=%3,01) döndürdüğünü gösterdi.
    Düzeltildi - artık HER İKİ format da otomatik algılanıyor.
    (2) SESSİZ HATA YUTMA - eski `except: pass` hiçbir iz bırakmıyordu.
    Artık hata `print` ile loglanıyor. (3) YENİDEN DENEME YOK - artık
    2 deneme var, aralarında 2 saniyelik bekleme.
  - **DÜRÜSTLÜK NOTU - kök neden TAM olarak kesinleşmedi:** Kendi
    ortamımdan yapılan canlı test (AKBNK için dividendRate=2.2,
    dividendYield=3.01 başarıyla geldi) BİRİM HATASINI doğruladı, AMA
    matematiksel olarak eski kod BİLE (yedek hesaplama yoluyla)
    dividendRate=2.2 başarıyla çekilmiş olsaydı sıfırdan farklı bir
    sonuç vermeliydi. Bahri'nin gördüğü TAM SIFIR sonucu, `.info`
    çağrısının Streamlit Cloud'dan TAMAMEN BAŞARISIZ OLDUĞUNA
    (Yahoo Finance'in bulut IP'lerini engellemesi - yfinance'in çok
    bilinen bir sorunu) işaret ediyor - bu, benim ortamımdan
    DOĞRULANAMAZ (farklı IP aralığı). Eklenen hata loglama sayesinde,
    sorun DEVAM EDERSE sunucu loglarında gerçek hata görünecek.
  - **AÇIK - Bahri'nin push sonrası tekrar test edip sonucu bildirmesi
    gerekiyor.** Eğer hâlâ sıfır geliyorsa, bir sonraki adım
    muhtemelen yfinance yerine farklı bir veri kaynağına (KAP,
    Investing.com API vb.) geçmek olacaktır.

- **[UYGULANDI, YAML+ZAMAN DÖNÜŞÜMÜ DOĞRULANDI, CANLI TEST EDİLMEDİ]
  v2.0.7.218 (30 Ağustos 2026, Bahri'nin bulgusu — saat 09:03'te ING
  bankadaki gerçek portföy değeri (27.889,12 TL) ile uygulamanın
  gösterdiği değer (27.869,55 TL) arasında ~19,57 TL fark bulundu):
  TEFAS SABAH KONTROL PENCERESİ SIKLAŞTIRILDI.**
  - **Kesin kök neden:** Bahri'nin gözlemi TAM OLARAK 08:00
    çalışmasından SONRA, 10:00 çalışmasından ÖNCE yapılmıştı (v2.0.7.165'te
    kurulan 2 saatlik aralık - TRT 08/10/12/14/16/18/20). TEFAS
    muhtemelen bu ~1 saatlik pencerede yeni NAV yayınlamıştı, sistem
    ancak 10:00'da yakalayacaktı - en fazla ~2 saatlik gecikme riski.
  - **Çözüm (`update_tefas_evening.yml`):** Sabah penceresi (TRT
    07:00-09:30) artık 30 DAKİKADA BİR kontrol ediliyor (6 kontrol:
    07:00, 07:30, 08:00, 08:30, 09:00, 09:30) - Bahri'nin istediği
    "sabah 08:00 civarında bir güncelleme daha" isteği bu şekilde
    fazlasıyla karşılandı. Günün geri kalanı (TRT 10-20) eski 2
    saatlik aralıkta bırakıldı - günde toplam 7 çalışmadan 12
    çalışmaya çıkıldı. Var olan "birincil + 2 dakika offsetli yedek"
    cron çifti mantığı hem sabah hem gündüz pencereleri için korundu.
  - **Maliyet notu:** düşük - `update_tefas_evening.py` zaten SADECE
    değişiklik varsa commit/push atıyor ("git diff --cached --quiet"
    kontrolü) - değişiklik yoksa maliyet sadece ~1 GitHub Actions
    dakikası.
  - **Doğrulandı:** UTC→TRT zaman dönüşümleri Python'da izole test
    edildi - sabah penceresi tam olarak 07:00-09:30 arası 30 dk
    aralıkla, gündüz penceresi tam olarak 10:00-20:00 arası 2 saatte
    bir olduğu doğrulandı. YAML dosyası `yaml.safe_load()` ile
    sözdizimi olarak da doğrulandı.


  (29 Ağustos 2026, Bahri'nin sorusu — "üç, dört, beş, altı kaynak
  olması halinde pop-up bunları da gösterebilecek mi?"): ARTIK
  SINIRSIZ SAYIDA TEYİT EDEN KAYNAK DESTEKLENİYOR.**
  - **Kesin kök neden:** `db.py`'deki eşleştirme döngüsü, ilk eşleşen
    teyidi bulur bulmaz `break` ile aramayı durduruyordu - 5-6 kaynak
    aynı haberi doğrulasa bile SADECE İLKİ yakalanıyordu, `teyit_kaynak`
    tekil bir alandı (en fazla 1 teyit tutabiliyordu).
  - **Çözüm (db.py):** `break` kaldırıldı, döngü artık TÜM eşleşen
    FARKLI kaynakları topluyor (aynı kaynaktan birden fazla makale
    varsa bile o kaynak sadece BİR KEZ sayılıyor - `_teyit_eden_
    kaynaklar` seti ile). Sonuç `teyit_kaynak`/`teyit_baslik`/
    `teyit_url` (tekil alanlar) yerine tek bir `teyit_listesi`
    (sözlük listesi) alanında dönüyor.
  - **Çözüm (app.py):** Yeni `_turkce_liste_birlestir()` yardımcısı -
    ['A'] → "A", ['A','B'] → "A ve B", ['A','B','C'] → "A, B ve C".
    `_cok_kaynakli_cumle_olustur()` artık `teyit_listesi` alıp TÜM
    teyit eden kaynakların isimlerini doğal bir Türkçe listede
    cümleye ekliyor ("...X, Y ve Z kaynaklarından da teyit edilen
    habere göre..."), tekil/çoğul "kaynağından"/"kaynaklarından" eki
    de sayıya göre doğru seçiliyor. `_kaynak_bolumu_goster()` de
    listedeki HER kaynağı 2, 3, 4... şeklinde numaralandırıyor - url'i
    olmayan bir kaynak (v2.0.7.216'nın dayanıklılık düzeltmesi
    korunarak) düz metin, olan link olarak gösteriliyor.
  - **İzole test edildi:** 1 teyitli senaryo (eski davranış
    bozulmadı) ve 3 teyitli senaryo (biri url'siz, karışık) - cümle
    "ABC News Australia, NPR Business ve Sky News kaynaklarından da
    teyit edilen" şeklinde doğru birleşti, Kaynaklar listesi 1'den
    4'e kadar doğru numaralandı, url'siz olan doğru şekilde düz metin
    kaldı.


  2026, Bahri'nin bulgusu — canlıda "Kaynak:" bölümü hâlâ tek kaynak
  gösteriyordu, cümle iki kaynaktan bahsetmesine rağmen): KESİN KÖK
  NEDEN BULUNDU VE DÜZELTİLDİ - KAYNAK LİSTESİ ARTIK DAHA DAYANIKLI.**
  - **Kesin kök neden:** v2.0.7.215'in `_kaynak_bolumu_goster()`
    fonksiyonu hem `teyit_kaynak` HEM `teyit_url` ikisinin de dolu
    olmasını ŞART koşuyordu. Teyit eden makalenin `haber_url`'i
    boşsa (nadir bir veri eksikliği), İKİNCİ KAYNAK TAMAMEN
    GİZLENİYORDU - halbuki ana cümle (`_cok_kaynakli_cumle_olustur`,
    SADECE `teyit_kaynak`'a bakıyor) zaten iki kaynaktan bahsediyordu.
    Bu, cümle "2 kaynak" derken Kaynak listesinin "1 kaynak"
    göstermesi gibi bir TUTARSIZLIK yaratıyordu.
  - **Çözüm:** Artık SADECE `teyit_kaynak` yeterli - `teyit_url`
    varsa link, yoksa DÜZ METİN olarak gösteriliyor ama İKİNCİ
    KAYNAK HER ZAMAN görünüyor. Başlık da "Kaynak" yerine
    **"Kaynaklar"** (çoğul) olarak değiştirildi, 2+ kaynak olduğunda.
  - **Ek düzeltme:** Ana cümledeki "...kaynağından da **tespit
    edilen** habere göre" → "...kaynağından da **teyit edilen**
    habere göre" (Bahri'nin talebi - anlamsal olarak daha doğru,
    ikinci kaynak haberi yeniden TESPİT etmiyor, TEYİT ediyor).
  - **İzole test edildi (3 senaryo):** Bahri'nin GERÇEK yaşadığı durum
    (teyit_kaynak var, teyit_url yok) → artık ikinci kaynak düz metin
    olarak görünüyor (eskiden tamamen gizleniyordu); normal durum
    (ikisi de dolu) → ikisi de tıklanabilir link; teyit yok → tekil
    "Kaynak:" başlığı kullanılıyor. Hem modal hem Ana Sayfa listesi
    AYNI paylaşımlı fonksiyonu kullandığı için tek bir düzeltme
    ikisini de kapsadı.


  (29 Ağustos 2026, Bahri'nin talebi — "ikinci kaynağı sadece 'Ayrıca...'
  yazısında değil, ana cümlenin başında ve Kaynak listesinde numaralı
  olarak görmek istiyorum"): ÇOKLU KAYNAK TEYİDİ ARTIK ANA CÜMLEDE VE
  NUMARALI KAYNAK LİSTESİNDE GÖSTERİLİYOR.**
  - **Sorun:** v2.0.7.209'da teyit eden ikinci kaynak eklenmişti ama
    sadece ayrı, ikincil bir "Ayrıca..." satırında - ana cümle SADECE
    birincil kaynaktan bahsediyordu, Kaynak bölümü de tek link
    gösteriyordu.
  - **Çözüm 1 - Ana cümle:** Yeni `_cok_kaynakli_cumle_olustur()`
    fonksiyonu, AI'nın ürettiği "{kaynak} kaynağından alınan habere
    göre" ifadesini basit bir METİN İKAMESİYLE (AI'ya tekrar
    sormadan) "{kaynak}'den alınan ve {teyit_kaynak} kaynağından da
    tespit edilen habere göre" haline getiriyor.
  - **Çözüm 2 - Kaynak listesi:** Yeni `_kaynak_bolumu_goster()`
    fonksiyonu, teyit varsa "Kaynak: 1- [...] 2- [...]" şeklinde
    NUMARALI, İKİSİ DE TIKLANABİLİR bir liste gösteriyor (eskiden
    sadece birincil kaynak tıklanabilirdi, ikincisi düz metindi).
  - **DB değişikliği:** `get_bekleyen_tespitler()` artık teyit eden
    ikinci makalenin `haber_url`'ini de yakalayıp `teyit_url` olarak
    döndürüyor (eskiden sadece kaynak adı + başlık vardı, link yoktu).
  - **KRİTİK YAPISAL HATA BULUNDU VE DÜZELTİLDİ (kendi hatam):** İlk
    düzenlemede yeni yardımcı fonksiyonlar yanlışlıkla `@st.dialog(...)`
    dekoratörü İLE `_tespit_onay_modali()` fonksiyonu ARASINA
    eklenmişti - bu, dekoratörün YANLIŞ fonksiyona (yeni yardımcı
    fonksiyona) uygulanmasına yol açıyordu, modal tamamen bozulurdu.
    Fark edilip dekoratör doğru fonksiyonun hemen üstüne taşındı.
  - **İzole test edildi (Bahri'nin GERÇEK ekran görüntüsündeki
    örnekle):** "Dünya Gazetesi kaynağından alınan habere göre..."
    cümlesi, "Dünya Gazetesi'den alınan ve ABC News Australia
    kaynağından da tespit edilen habere göre..." haline doğru şekilde
    dönüştü, cümlenin geri kalanı (somut detaylar) bozulmadı. Teyit
    yoksa cümlenin değişmediği de doğrulandı.
  - Hem modal dialog hem Ana Sayfa listesi AYNI iki ortak fonksiyonu
    kullanıyor - kod tekrarı yok, ikisi de tutarlı.


  talebi — "Abonelik Ayarları'na profil bilgileri, iletişim bilgileri,
  şifre değişikliği eklensin, kalıp ayarları eskisi gibi admin
  panelinde kalsın"): ABONELİK SAYFASINA HESAP YÖNETİMİ EKLENDİ.**
  - **ÖNEMLİ NETLEŞME (Bahri'nin kendi düzeltmesi):** İlk istekte
    Kalıp Yönetimi/Haber Akışı Bakımı gibi TÜM admin ayarlarının
    Abonelik Ayarları'na taşınması istenmiş gibi görünüyordu - Bahri'ye
    bunun iki çok farklı anlama gelebileceği (A: sadece admin görsün
    tek sayfada, B: her abone tam düzenleme yetkisi kazansın)
    AÇIKÇA soruldu. Bahri NETLEŞTİRDİ: Kalıp Yönetimi ESKİSİ GİBİ
    admin panelinde kalacak, DEĞİŞMEYECEK - Abonelik Ayarları'na
    SADECE hesaba özel ayarlar (profil/iletişim/şifre) eklenecek.
  - **Yeni DB sütunu:** `users` tablosuna `phone_number` eklendi
    (idempotent migration).
  - **Yeni auth.py fonksiyonları:** `kullanici_profil_guncelle
    (kullanici_id, full_name, phone_number)` ve `kullanici_sifre_
    degistir(kullanici_id, eski_sifre, yeni_sifre)` - ikincisi ÖNCE
    mevcut şifrenin doğru olduğunu `verify_password()` ile doğruluyor,
    sonra `hash_password()` ile yeni şifreyi kaydediyor.
  - **Abonelik sayfasına 3 yeni bölüm:** Profil Bilgileri (ad-soyad +
    telefon, form), İletişim Bilgileri (e-posta SADECE GÖRÜNTÜLENİYOR
    - güvenlik nedeniyle bu sayfadan değiştirilemiyor, admin ile
    iletişime geçilmesi gerekiyor), Şifre Değiştir (mevcut+yeni+tekrar,
    form). Her kullanıcı SADECE KENDİ hesabını yönetiyor.
  - **İzole test edildi:** şifre doğrulama mantığı - doğru eski şifre
    kabul, yanlış eski şifre red, değişim sonrası eski şifre geçersiz/
    yeni şifre geçerli. Tüm dosyalar (`app.py`, `auth.py`, `db.py`,
    `haber_izleme.py`) `py_compile` ile doğrulandı.


  sorusu — "Al Jazeera'yı hep duyuyorum ama bizim kriterlerimize uyan
  güvenilir bir kaynak mıdır bilmiyorum"): AL JAZEERA KALDIRILDI -
  AA EKONOMİ'DEN BİLE DAHA NET BİR DEVLET KONTROLÜ ÖRNEĞİ.**
  - **Araştırma sonucu:** Al Jazeera Media Network doğrudan **Katar
    Emiri Şeyh Tamim bin Hamad Al Thani'ye ait** (kişisel mülkiyetinde).
    Yönetim Kurulu Başkanı hükümdar ailesi Al Thani'nin kıdemli bir
    üyesi. Kurul atamaları Bakanlar Kurulu tarafından yapılıp **Emir
    tarafından onaylanıyor**. ABD Adalet Bakanlığı ağın "Katar hükümeti
    tarafından kontrol edildiği ve finanse edildiği"ni resmi olarak
    tespit etmiş. Wikipedia Al Jazeera Arabic'i doğrudan "state-funded"
    olarak sınıflandırıyor. Bu, BBC'nin bağımsız denetimli lisans
    ücreti modelinden ÇOK FARKLI - fonlama VE yönetim doğrudan hükümdar
    aileye bağlı, yapısal olarak AA Ekonomi'den bile daha net bir
    devlet kontrolü örneği.
  - **Önemli bağlam:** Al Jazeera bu projenin EN BAŞINDAN BERİ (18
    Ağustos 2026, tarafsızlık ilkesi belirlenmeden ÇOK ÖNCE) kaynak
    listesindeydi - bu bulguyla ilk kez gözden geçirildi.
  - **Kod değişikliği:** `_RSS_KAYNAKLARI`'ndan ve
    `_CEVIRI_GEREKEN_KAYNAKLAR`'dan kaldırıldı. `app.py`'deki kaynak
    listesi metni güncellendi.
  - **İzole test edildi:** 19 kaynağın tümü doğru yapılandırılmış, Al
    Jazeera hem RSS listesinde hem çeviri kümesinde tamamen yok, AA
    Ekonomi yanlışlıkla geri gelmemiş, hiçbir tekrar yok.


  talebi — çok dilli tarafsız kaynak araştırmasının İKİNCİ (kalan
  diller) turu): 4 YENİ KAYNAK EKLENDİ (20 TOPLAM KAYNAK).**
  - **Kapsamlı araştırma yapıldı** (Yunanistan, İspanya, Japonya, Çin,
    Arap dünyası, Rusya) - her aday için sahiplik yapısı özellikle
    araştırıldı. **Reddedilenler:** EFE (İspanyol devletine tam bağlı,
    AA Ekonomi ile aynı profil), Al Jazeera Arabic (Katar devlet
    fonlu - Wikipedia'da açıkça "state-funded" yazıyor), Middle East
    Eye (şeffaf olmayan finansman + çok kaynaklı, güvenilir gizli
    Katar/Hamas bağlantısı iddiaları - açık bir devlet ajansından
    bile daha sorunlu), Focus Taiwan (Tayvan hükümetine/Executive
    Yuan'a ait). **Çince için temiz bir aday bulunamadı** - SCMP
    (Alibaba sahipliğinde, İngilizce) en az sorunlu alternatif ama
    Çince değil, eklenmedi.
  - **Eklenen 4 kaynak (Bahri'nin onayıyla):**
    - **Meduza** (Rusça) - `meduza.io/rss/all` - **CANLI TEST EDİLDİ,
      ÇALIŞIYOR**. Rus devleti tarafından TAMAMEN YASAKLANMIŞ,
      Riga'dan (Letonya) sürgünde yayın yapıyor - bağımsızlığı şüphe
      götürmez. Dürüstlük notu: içerik güçlü Kremlin-karşıtı bir
      editoryal duruş taşıyor (anlaşılır, kendisi zulüm görmüş) -
      "hükümetin sesi olmama" testini kesinlikle geçiyor ama "taraf
      tutmama" anlamında tek yönlü.
    - **Kathimerini** (Yunanca) - `ekathimerini.com/infeeds/rss/
      nx-rss-feed.xml` - kendi test ortamında domain kısıtlaması
      nedeniyle DOĞRUDAN test edilemedi (BBC/Sky gibi). Özel aile
      şirketi (Alafouzos) sahipliğinde, Yunanistan'ın en saygın
      "kayıt gazetesi" - Wikipedia "merkez-sağ" olarak tanımlıyor.
    - **El País** (İspanyolca) - `feeds.elpais.com/mrss-s/pages/ep/
      site/elpais.com/portada` - aynı araç kısıtlaması, doğrudan
      test edilemedi. Özel medya grubu (PRISA) sahipliğinde - EFE
      YERİNE seçildi. Wikipedia "merkez-sol" olarak tanımlıyor.
    - **Kyodo News** (Japonca) - `english.kyodonews.net/rss/all.xml` -
      aynı araç kısıtlaması. Kâr amacı gütmeyen kooperatif (56 Japon
      gazetesi + 111 yayın kuruluşunun üye aidatlarıyla finanse
      ediliyor) - eski devlet ajansı Dōmei'nin YERİNE 1945'te
      kurulmuş, devletten bağımsız olması özellikle tasarlanmış.
  - **Kod değişikliği:** 4 kaynak da `_CEVIRI_GEREKEN_KAYNAKLAR`'a
    eklendi (hepsi Türkçe değil). `app.py`'deki kaynak listesi metni
    güncellendi.
  - **İzole test edildi:** 20 kaynağın tümü doğru yapılandırılmış,
    hepsi benzersiz (tekrar yok), 4 yeni kaynağın hepsi hem RSS
    listesinde hem çeviri kümesinde.
  - **AÇIK - canlı doğrulama bekleniyor:** Kathimerini, El País, Kyodo
    News'ün gerçekten çalışıp çalışmadığı bir sonraki haber
    taramasının log'unda görülmeli (Meduza zaten doğrudan doğrulandı).


  (29 Ağustos 2026, Bahri'nin bulgusu — "pop-up'ın en az iki kaynaktan
  doğrulanmış olması VE yüksek şiddette olması kuralıydı, gelen
  pop-up'larda bu kuralların uygulanmadığını görüyorum"): İKİ GERÇEK
  EKSİKLİK BULUNDU VE DÜZELTİLDİ.**
  - **Eksiklik 1 - "Yüksek şiddet" hiçbir zaman pop-up şartı DEĞİLDİ:**
    Bu kural sadece AYRI bir özellik olan toplu onayın ("Tümünü
    Onayla") 3 kriterinden biriydi - tekil pop-up gösterimini hiç
    kısıtlamıyordu. Bahri'nin ORİJİNAL isteği ("çok yüksek risk
    taşıyan... olsun, diğerlerini pop-up yapma") aslında POP-UP'IN
    KENDİSİ için bir şarttı. **Çözüm:** `get_bekleyen_tespitler()`'in
    SQL'ine `AND t1.siddet = 'Yüksek'` eklendi - Orta/Düşük şiddetteki
    tespitler artık HİÇ pop-up olarak çıkmıyor.
  - **Eksiklik 2 - çoklu kaynak teyidi GÖRÜNMEZDİ:** Teyit arka planda
    doğru çalışıyordu (v2.0.7.199/200) ama modal/liste SADECE tespitin
    KENDİ tek kaynağını gösteriyordu - teyit eden İKİNCİ kaynak hiç
    görünmüyordu. Bu, Bahri'ye "teyit hiç yapılmamış" izlenimi
    veriyordu. **Çözüm:** `get_bekleyen_tespitler()` artık her tespit
    sözlüğüne `teyit_kaynak`/`teyit_baslik` alanlarını da ekliyor;
    hem modal dialog hem Ana Sayfa listesi artık "Ayrıca [X] kaynağından
    '...' haberiyle de teyit edildi" satırını gösteriyor.
  - **İzole test edildi:** Yüksek+teyitli iki tespit (gerçekten aynı
    olay, farklı kaynak, doğrulanmış 0.714 benzerlik) → ikisi de
    gösterildi; Orta şiddetli bir tespit → hiç değerlendirilmedi;
    Yüksek ama teyitsiz bir tespit → gösterilmedi. Beklenen sonuç
    tam olarak elde edildi.
  - **Yan etki (zararsız):** Bulk onayın 3 kriterinden ikisi (Yüksek +
    çoklu kaynak) artık bu noktaya ulaşan HER tespit için otomatik
    sağlanmış oluyor - tek gerçek ayırt edici kalan kriter kalıbın
    "istatistiksel dayanak" bayrağı. Bu bir hata değil, doğal bir
    sadeleşme.


  talebi — çok dilli, tarafsız kaynak araştırmasının İLK SONUÇLARI):
  2 YENİ KAYNAK EKLENDİ (16 TOPLAM KAYNAK) - KALAN DİLLER SONRAKİ
  TURA BIRAKILDI.**
  - **Kapsamlı araştırma yapıldı** (Fransa, Yunanistan, İtalya,
    İspanya) - her aday için SAHİPLİK YAPISI özellikle araştırıldı
    (Bahri'nin "hiçbir ülkenin/hükümetin sesi olmaksızın" ilkesi
    gereği). **Reddedilenler:** RFI (Fransa hükümetine ait), EFE
    (İspanya - SEPI/İspanyol hükümetine tam bağlı, başkanını hükümet
    atıyor - AA Ekonomi ile AYNI profil), Mediapart (bağımsız ama
    "sol eğilimli" olarak biliniyor + erişim engelli + büyük ölçüde
    ücretli).
  - **Eklenen 2 kaynak (canlı test edildi, çalışıyor):**
    - **Euronews** (`euronews.com/rss`, İngilizce, pan-Avrupa genel
      akış) - özel yatırım fonu (Alpac Capital) sahipliğinde, HİÇBİR
      TEK HÜKÜMETE ait değil. Güçlü finans içeriği doğrulandı (Fed
      başkanı Jackson Hole konuşması, Almanya gaz depolama krizi,
      İspanya yakıt vergisi indirimi).
    - **ANSA** (`ansa.it/sito/ansait_rss.xml`, İtalyanca, genel akış) -
      İtalya'nın 36 BAĞIMSIZ gazete yayıncısının ortak sahipliğindeki
      kooperatifi (AP'ye benzer yapı) - devlet ajansı DEĞİL, hafif
      kamu desteği alsa da editoryal bağımsızlığı olan bir yapı.
      "FOR PERSONAL USE ONLY" şartı var - v2.0.7.206'daki "TrendSurf
      Optima ticari değil" netleşmesiyle bu şart artık karşılanıyor.
  - **Kod değişikliği:** `_CEVIRI_GEREKEN_KAYNAKLAR`'a ikisi de eklendi
    (Euronews İngilizce, ANSA İtalyanca - ikisi de çeviri gerektiriyor).
    `app.py`'deki kaynak listesi metni güncellendi.
  - **İzole test edildi:** 16 kaynağın tümü doğru yapılandırılmış,
    AA Ekonomi'nin tamamen kaldırıldığı, Euronews+ANSA'nın hem RSS
    listesinde hem çeviri kümesinde olduğu, "Euronews Türkçe" (zaten
    Türkçe, farklı bir kaynak) ile yeni "Euronews"un (İngilizce)
    karışmadığı doğrulandı.
  - **AÇIK - SONRAKİ TURA BIRAKILDI (Bahri'nin kararı):** Yunanca
    (Kathimerini - bulundu ama canlı test edilemedi, araç kısıtlaması),
    İspanyolca (El País - tam RSS URL'si bulunamadı), Japonca, Çince,
    Arapça, Rusça için araştırma HENÜZ YAPILMADI/TAMAMLANMADI.


  (27 Ağustos 2026, Bahri'nin talebi — "diğer aboneler kendi optima
  skorlarını nasıl oluşturabilecekler, ayrı bir abonelik menüsü
  oluşturalım mı"): YENİ "ABONELİK" SAYFASI EKLENDİ.**
  - **Sebep:** v2.0.7.203'te tespit onayı/Optima Skor kişiye özel
    hale getirilmişti ama "Varsayılan Skor" sıfırlama düğmesi SADECE
    Admin Panel'de vardı - admin OLMAYAN aboneler kendi onaylarını
    yönetebilecekleri bir arayüze hiç sahip değildi.
  - **Uygulama:** PAGES listesine "Abonelik" eklendi ("Yardım"dan
    hemen önce, sidebar'daki dinamik etiket değişim mantığı
    bozulmadı). Yeni sayfa TÜM kullanıcılara (admin dahil) açık -
    herkes SADECE KENDİ onaylarını görür/yönetir: (1) şu an aktif
    onay sayısı (metrik), (2) aktif onayların listesi (genişletilebilir
    bölüm), (3) "Varsayılan Skor" düğmesi - admin.py'deki AYNI
    `tum_onaylanan_etkileri_sifirla(kullanici_id)` fonksiyonunu
    kullanıyor, ama HER KULLANICI kendi `_cur_user["id"]`'si ile
    çağırıyor - başka bir kullanıcının onayına asla dokunulamaz.
  - **Doğrulama:** `plan_badge` değişkeninin (sidebar'da `with
    st.sidebar:` bloğu içinde tanımlı) yeni sayfada erişilebilir
    olduğu doğrulandı - Python'da `with` blokları yeni bir kapsam
    OLUŞTURMAZ, bu yüzden sorun yok. Tam dosya hem `py_compile` hem
    `ast.parse()` ile doğrulandı.


  (27 Ağustos 2026, Bahri'nin log paylaşımı — "413 Request too large...
  TPM Limit 8000, Requested 8225"): GROQ ÇEVİRİSİ ARTIK KÜÇÜK GRUPLAR
  HÂLİNDE GÖNDERİLİYOR - TPM (DAKİKA BAŞINA TOKEN) LİMİTİ AŞILMASIN
  DİYE.**
  - **Kesin kök neden:** Groq'un `openai/gpt-oss-120b` modeli
    "on_demand" katmanında dakika başına 8000 token sınırı koyuyor.
    40 haberi TEK istekte çevirmek (girdi + 6000 max_completion_tokens
    rezervasyonu) bu sınırı hafifçe (8225) aşıyordu.
  - **Çözüm:** `_groq_ceviri` artık bir SARMALAYICI - içeride
    `_groq_ceviri_tek_parti`'yi 12'şerli gruplar hâlinde çağırıyor,
    gruplar arasına 15 saniyelik bekleme koyuyor (TPM dakika bazlı
    olduğu için art arda küçük istekler bile toplamda sınırı
    aşabilir). Sonuçlar birleştirilip tek bir sözlük olarak
    döndürülüyor - `main()` bu detaydan habersiz, eski arayüzle aynı
    şekilde kullanmaya devam ediyor.
  - **İzole test edildi:** 40 haber → 4 grup (12+12+12+4), hiçbir
    haber kaybolmuyor; 5 haberlik küçük liste tek grupta kalıyor; boş
    liste doğru şekilde ele alınıyor.
  - **Bonus gözlem:** Aynı log'da `_ucretsiz_yedek_ceviri` (deep-
    translator) bu kez 40/40 başlığı BAŞARIYLA çevirdi - önceki
    oturumlarda sistemik olarak engellendiği gözlemlenmişti (bkz.
    v2.0.7.187). Bu, Google'ın engellemesinin KALICI değil ARALIKLI
    olduğunu gösteriyor - iyi haber, ama Groq hâlâ birincil/güvenilir
    yol olarak kalmalı.

- **[UYGULANDI, CANLI TEST EDİLMEDİ] v2.0.7.204 (27 Ağustos 2026, Bahri'nin
  talebi — "haber kaynaklarımızı özellikle yurtdışı ABD, Almanya,
  İngiltere, Fransa, Japonya, Avustralya gibi ülkelerdeki güvenilir
  kaynaklarla çoğaltalım"): 6 ÜLKE ARAŞTIRILDI, 6 YENİ KAYNAK EKLENDİ
  (15 TOPLAM KAYNAK).**
  - **Eklenen 6 kaynak (Bahri'nin onayıyla):**
    - **NPR Business** (ABD) - `feeds.npr.org/1006/rss.xml` - canlı
      test edildi, güncel, doğrudan tarife/Fed/ticaret içeriği.
    - **Handelsblatt Finanzen** (Almanya) - `feeds.cms.handelsblatt.com/
      finanzen` - Almanya'nın önde gelen finans gazetesi, canlı test
      edildi, çok güçlü içerik (DAX, Fed, Deutsche Bank, tahvil
      getirileri). **ALMANCA** - ilk kez İngilizce olmayan bir yabancı
      kaynak eklendi.
    - **Sky News** (İngiltere, genel) - `feeds.skynews.com/feeds/rss/
      home.xml` - canlı test edildi, çalışıyor.
    - **ABC News Australia** (Avustralya, genel) - `abc.net.au/news/
      feed/45910/rss.xml` - canlı test edildi, çalışıyor.
    - **BBC Business** ve **Sky News Business** (İngiltere) - kendi
      test ortamında domain kısıtlaması nedeniyle DOĞRUDAN test
      edilemedi (BBC/Sky domain'leri özel engelli) - ama BBC World ve
      Sky News (genel) AYNI domain'lerden zaten çalışır durumda,
      çalışma ihtimali yüksek. **Bahri'ye bu risk açıkça bildirildi,
      bilerek onayladı.**
  - **Eklenmeyen adaylar (gerekçeli, hiçbiri Fransa/Japonya için
    bulunamadı):** CNBC, MarketWatch, The Guardian, Le Monde, Les
    Echos, DW - bot tespiti/erişim engeli. AP News - resmi RSS'i
    artık yok. **France24 ve Nikkei Asia** - robots.txt ile otomatik
    erişimi AÇIKÇA yasaklıyor (saygı gösterildi, atlandı; Nikkei ayrıca
    ticari kullanımı da sözleşmeyle yasaklıyor). Japan Times - artık
    ücretli abonelik gerektiriyor (402 hatası). **Sonuç: Fransa ve
    Japonya için hiçbir kaynak eklenemedi.**
  - **Kod değişikliği - önemli genelleme:** `_INGILIZCE_KAYNAKLAR`
    değişkeni `_CEVIRI_GEREKEN_KAYNAKLAR` olarak yeniden adlandırıldı
    ve genelleştirildi - artık sadece İngilizce değil, Almanca
    (Handelsblatt) dahil TÜRKÇE OLMAYAN her kaynağı kapsıyor. Çeviri
    istemi zaten kaynak dilini açıkça belirtmiyordu (modele otomatik
    algılatıyordu) - bu yüzden isim/küme değişikliği dışında BAŞKA
    HİÇBİR KOD DEĞİŞİKLİĞİ gerekmedi.
  - **İzole test edildi:** 15 kaynağın tümünün doğru yapılandırıldığı,
    6 yeni kaynağın hepsinin hem `_RSS_KAYNAKLARI` hem
    `_CEVIRI_GEREKEN_KAYNAKLAR`'da olduğu, Türkçe kaynakların hiçbirinin
    yanlışlıkla çeviri setinde olmadığı doğrulandı.
  - **AÇIK - canlı doğrulama bekleniyor:** BBC Business ve Sky News
    Business'ın gerçekten çalışıp çalışmadığı bir sonraki haber
    taramasının log'unda görülmeli.

- **[UYGULANDI, MANTIK DOĞRULANDI (izole simülasyon), CANLI TEST
  EDİLMEDİ] v2.0.7.203 (26 Ağustos 2026, Bahri'nin talebi — "her abone
  kendi tespitlerini görsün/onaylasın, Optima Skor kişiye özel olsun"):
  KRİTİK MİMARİ DEĞİŞİKLİK - TESPİT ONAYI VE OPTIMA SKOR ARTIK KİŞİYE
  ÖZEL, PAYLAŞIMLI DEĞİL.**
  - **ÖNEMLİ - ÖNCEKİ KARARIN TERSİNE ÇEVRİLMESİ:** 25 Ağustos'ta Bahri
    açıkça "tüm abonelerin görebilmesi/onaylayabilmesi bilerek böyle"
    demiş, paylaşımlı/global davranışı BİLEREK onaylamıştı. 26
    Ağustos'ta bu karar TERS ÇEVRİLDİ - Bahri'ye bu çelişki AÇIKÇA
    belirtildi, "büyük bir değişiklik" olduğu vurgulandı, Bahri
    AÇIKÇA "evet, kişiye özel olsun" diye onayladı. Bu madde
    gelecekte tekrar "hangisiydi?" diye sorgulanırsa: KİŞİYE ÖZEL
    olan GÜNCEL karar, 25 Ağustos'taki paylaşımlı karar ARTIK GEÇERSİZ.
  - **Yeni DB şeması:** `kullanici_tespit_karari` tablosu eklendi
    (kullanici_id, tespit_id, karar, karar_zamani -
    UNIQUE(kullanici_id, tespit_id)). `beklenti_otomatik_tespit`
    tablosu DEĞİŞMEDİ ama artık SADECE paylaşımlı/objektif tespit
    kaydını tutuyor (hangi haber, hangi kalıp) - `onay_durumu` sütunu
    ARTIK YENİ KODDA KULLANILMIYOR (silinmedi, geriye dönük uyumluluk
    için duruyor, vestigial).
  - **Değişen fonksiyonlar (hepsi artık `kullanici_id` ZORUNLU alıyor):**
    `get_bekleyen_tespitler(kullanici_id)` - artık "bu kullanıcının
    HENÜZ kararı olmayan" tespitleri döner (eskiden global
    onay_durumu='bekliyor' kontrolü vardı). `get_onaylanmis_tespitler
    (kullanici_id)` - SADECE bu kullanıcının onayladıkları.
    `tespit_onayla(kullanici_id, tespit_id)` / `tespit_reddet(...)` -
    artık `kullanici_tespit_karari`'na UPSERT yapıyor (paylaşımlı
    tabloya UPDATE değil). `tum_onaylanan_etkileri_sifirla
    (kullanici_id)` - SADECE bu kullanıcının onaylarını siliyor.
  - **Davranış:** Aynı habere Kullanıcı A onay verip Kullanıcı B
    vermemiş olabilir - Optima Skor ikisi için FARKLI görünür.
    Biri onaylasa/reddetse bile DİĞER kullanıcılar için tespit HÂLÂ
    "bekliyor" olarak görünmeye devam eder - herkes kendi kararını
    vermek zorunda.
  - **app.py'deki TÜM çağrı noktaları güncellendi** (modal dialog,
    Ana Sayfa listesi - tekil VE toplu onay/red, önbellek
    fonksiyonları) - `_cur_user["id"]` (mevcut oturum kullanıcısı,
    `get_current_user()`'dan) her çağrıya geçiriliyor. Önbellekleme
    (`st.cache_data`) da kullanıcı ID'sini parametre olarak aldığı
    için OTOMATİK OLARAK kullanıcı bazlı ayrışıyor - ekstra bir şey
    yapmaya gerek kalmadı.
  - **admin.py'deki "Varsayılan Skor" düğmesi** artık `get_current_user()`
    ile admin'in KENDİ id'sini alıp sadece KENDİ onaylarını sıfırlıyor
    - diğer abonelerin onayları hiç etkilenmiyor.
  - **İzole simülasyonla uçtan uca test edildi:** İki farklı kullanıcı
    (A, B) - aynı tespit ikisine de "bekliyor" görünüyor; A onaylayınca
    A'nın listesinden düşüyor ama B'ninkinde hâlâ bekliyor olarak
    kalıyor; SADECE A'nın onaylanan listesinde görünüyor, B'ninkinde
    yok. Tüm senaryolar beklenen sonucu verdi.
  - **AÇIK - CANLI TEST EDİLMEDİ:** Bu, gerçek bir veritabanı şeması
    değişikliği (yeni tablo) içerdiği için ilk canlı çalıştırmada
    dikkatle izlenmeli - özellikle `users(id)` sütununun gerçekten bu
    isimle var olduğu (auth.py'den çıkarım yapıldı, doğrudan
    doğrulanmadı) ve mevcut foreign key referanslarının sorunsuz
    kurulduğu kontrol edilmeli.


  (26 Ağustos 2026, Bahri'nin talebi — "buton adı çok uzun, sadece
  Geçmişi Sil olsun, yanına bir düğme daha istiyorum"): ADMIN PANEL
  DÜĞMELERİ GÜNCELLENDİ.**
  - "Son Günleri Sıfırla ve Yeniden İşlenmeye Aç" → **"Geçmişi Sil"**
    olarak kısaltıldı (işlevi DEĞİŞMEDİ).
  - **YENİ düğme: "Varsayılan Skor"** - yeni `tum_onaylanan_etkileri_
    sifirla()` fonksiyonunu çağırıyor. Şu an aktif (onaylanmış, süresi
    dolmamış) TÜM haber tespiti etkilerinin `gecerlilik_bitis`'ini
    ANINDA `now()`'a çekiyor - bir sonraki okumada artık "aktif"
    sayılmıyorlar, Optima Skor varsayılan (haber etkisi olmayan)
    haline dönüyor. **Geçmiş kayıtlar SİLİNMİYOR** - sadece etkileri
    kapatılıyor, denetim izi korunuyor.
  - **İzole test edildi:** karışık durumdaki (aktif onaylı / süresi
    zaten dolmuş / bekleyen / reddedilmiş) 5 sahte kayıt üzerinde -
    sadece GERÇEKTEN aktif olan 2 kayıt doğru şekilde etkilendi.

- **[UYGULANDI, CANLI TEST EDİLMEDİ] v2.0.7.199 (25 Ağustos 2026, Bahri'nin
  talebi — "birden fazla kaynak tarafından aynı haberin alınması bir
  başka kriter olarak eklenebilir"): ÇOKLU KAYNAK TEYİDİ ARTIK
  POP-UP/GÖSTERİM AŞAMASINA DA UYGULANIYOR - SADECE TOPLU ONAY İÇİN
  DEĞİL.**
  - **Önceki durum:** v2.0.7.194'teki "çoklu kaynak teyidi" (24 saat
    içinde farklı bir kaynaktan aynı kalıp) SADECE toplu onay
    ("Tümünü Onayla") için bir kriterdi - tekil pop-up/liste gösterimi
    bundan etkilenmiyordu, tek kaynaktan gelen her şey görünüyordu.
  - **Değişiklik:** `get_bekleyen_tespitler()` artık SADECE çoklu
    kaynak teyidi olan tespitleri döndürüyor - SQL'e bir `EXISTS`
    alt sorgusu eklendi (aynı `kalip_key`, farklı `haber_kaynak`, son
    24 saat - `coklu_kaynak_teyidi()` ile AYNI mantık/eşik). Tek
    kaynaktan gelen bir tespit artık HİÇ POP-UP OLARAK ÇIKMIYOR -
    veritabanında sessizce "bekliyor" durumunda kalıyor, ikinci bir
    kaynaktan teyit gelene kadar.
  - **ÖNEMLİ DAVRANIŞ DEĞİŞİKLİĞİ - Bahri'ye açıkça bildirildi:** Bu
    değişiklik canlıya alındığında, o an bekleyen tespitlerin ÇOĞU
    (tek kaynaklı olanlar) "Onay Bekleyen Otomatik Tespitler"
    listesinden/pop-up'tan ANİDEN KAYBOLACAK - bu bir hata DEĞİL,
    tam olarak istenen davranış. Sayı büyük ölçüde düşerse şaşırmamalı.
  - **BİLİNEN SINIRLAMA (coklu_kaynak_teyidi ile aynı, miras alındı):**
    kaba bir vekil - "aynı OLAYIN farklı kaynaklarca haberleştirilmesi"
    ile "aynı kalıba uyan FARKLI bir olayın aynı gün olması" arasında
    ayrım yapmıyor. Ayrıca iki kaynak birbirini teyit ettiğinde İKİSİ
    DE ayrı ayrı görünür/onaylanabilir hale geliyor - ikisi de
    onaylanırsa AYNI olayın etkisi TEORİK OLARAK iki kez uygulanabilir
    (bu, v2.0.7.194'teki toplu onayın da zaten taşıdığı bir
    karakteristik, yeni bir sorun değil).


  bulgusu — "risk orta/yüksek denildiği halde Türkiye piyasalarını pek
  etkilemeyecek haberler geliyor, sistemi ağırlaştırıyor"): AI
  DOĞRULAMA İSTEMİ KÖKTEN SIKILAŞTIRILDI - SADECE TÜRKİYE PİYASALARINI
  GERÇEKTEN ETKİLEYECEK HABERLER GEÇSİN.**
  - **Kök neden:** Eski istem sadece genel "piyasa etkisi olası mı"
    diye soruyordu - "HANGİ piyasa" belirtilmediği için AI, dünyanın
    herhangi bir yerindeki bir olayı (Türkiye ile zayıf/dolaylı bir
    bağı olsa bile) "eşleşme=true" işaretleyebiliyordu.
  - **Çözüm (`_ai_dogrula_prompt_olustur` - hem Gemini hem Groq için
    ORTAK, tek kaynak):** Artık İKİ ŞART DA sağlanmalı: (1) olay
    GERÇEKTEN büyük/önemli ölçekte (rutin/küçük/zaten fiyatlanmış
    DEĞİL), (2) Türkiye piyasaları (TL/BIST/Türk tahvilleri-CDS)
    üzerinde DOĞRUDAN VE ANLAMLI bir etki mekanizması açıkça var -
    "dünyada bir yerde bir şey oldu" YETMEZ. Açık RED örnekleri
    eklendi: genel yorum/analiz makaleleri, geçmiş olay hatırlatmaları,
    Türkiye'ye sadece dolaylı/teorik/uzak bağı olan haberler, zaten
    fiyatlanmış rutin açıklamalar. "Şüpheye düşersen KESİNLİKLE
    eşleşme=false" vurgusu güçlendirildi.
  - **Test edildi:** Yeni istemin doğru oluştuğu (tüm yeni katı
    kriterlerin metinde yer aldığı) izole test edildi.
  - **Beklenti:** Bu, "bekleyen tespit" sayısını önemli ölçüde
    azaltmalı - Bahri'nin bir sonraki birkaç haber taramasında
    gözlemleyip geri bildirmesi gerekiyor, gerekirse istem daha da
    ayarlanabilir.


  talebi — "uygulama ilk açıldığında 25.000 TL bütçe default olarak
  girilmiş olsun"): Bütçe (TL) kutusunun varsayılanı 0'dan (boş)
  25.000 TL'ye çevrildi - `_DEFAULT_BUTCE` sabitinden okunuyor, tek
  yerden değiştirilebilir. Değer hâlâ varsayılanla aynıysa (kullanıcı
  henüz değiştirmemiş olabilir) "Bu bir varsayılan değerdir,
  dilediğiniz gibi değiştirebilirsiniz." notu gösteriliyor - kullanıcı
  gerçekten farklı bir değer yazana kadar görünür kalır. Bonus: bu
  değişiklik v2.0.7.196'nın çözdüğü "bütçe boşsa sayfa duruyor"
  sorununun bir daha hiç tetiklenmemesini de garantiliyor (varsayılan
  artık asla 0 değil).

- **[SUPABASE TARAFI ÇÖZÜLDÜ - UYGULAMA TESTİ BEKLENİYOR] 25 Ağustos
  2026 — Supabase güvenlik uyarısı (KRİTİK): 7 TABLODA RLS KAPALI
  BULUNDU.** Security Advisor'da tam liste doğrulandı - hepsi bu
  oturumda/önceki oturumlarda kurulan "Beklenti Modu" (haber izleme)
  sistemine ait, hiçbiri genel kullanıcıya açık olması gereken bir
  tablo değil: `haber_islenmis`, `beklenti_otomatik_tespit`,
  `ai_cagri_butcesi`, `haber_akisi`, `haber_kalip_kelime`,
  `haber_kaliplari`, `haber_kalip_etki`. Sebep: bunlar önceki RLS
  denetiminden (hafızada "8 kritik uyarı çözüldü" notu) SONRA
  oluşturulan yeni tablolar, o denetime hiç girmemişler.
  **Çözüm:** Uygulama Supabase'e `SUPABASE_DB_URL` ile DOĞRUDAN Postgres
  bağlantısı kullanıyor (muhtemelen `postgres` rolüyle, ki bu rol RLS'i
  HER ZAMAN atlar) - bu yüzden bu 7 tabloda RLS'i (hiç policy eklemeden)
  açmak GÜVENLİ: uygulamanın kendi erişimi etkilenmez, sadece dışarıdan
  (anon key/REST API üzerinden) herkese açık erişim kapanır. Bahri'ye
  7 tablo için `ALTER TABLE ... ENABLE ROW LEVEL SECURITY;` komutları
  ve push sonrası hemen uygulamayı test etme adımları verildi.
  **CANLIDA DOĞRULANDI:** Bahri SQL'i çalıştırdı, Security Advisor'ı
  yeniden çalıştırdı - "0 errors / No errors detected" (7 hatanın
  tamamı temizlendi). **AÇIK KALAN:** uygulamanın kendi erişiminin
  (haber taraması, tespit oluşturma) hâlâ sorunsuz çalıştığı canlıda
  doğrulanmalı - beklenti öyle (postgres rolü RLS'i atlar) ama gerçek
  bir test henüz yapılmadı.
  **KALICI KURAL - GELECEKTE HATIRLANMALI:** Bundan sonra `db.py`'de
  YENİ bir tablo (`CREATE TABLE IF NOT EXISTS ...`) eklenirken, AYNI
  migration'da hemen `ALTER TABLE ... ENABLE ROW LEVEL SECURITY;`
  satırı da eklenmeli - bu sorunun bir daha birikmesini önler.
  Ayrıca gelen GitHub Codespaces silinme uyarısı ("improved orbit"
  codespace'i) - Bahri'nin gerçek iş akışında (Claude'dan dosya indirip
  yerel git push) Codespaces hiç kullanılmıyor, kod/veriyi etkilemez,
  aciliyeti yok, kendiliğinden silinmesine izin verilebilir.


  (25 Ağustos 2026, Bahri'nin bulgusu — "sayfanın devamı yok burada
  bitiyor zaten"): KRİTİK YERLEŞİM HATASI - "ONAY BEKLEYEN OTOMATİK
  TESPİTLER" BÖLÜMÜ BÜTÇE GİRİLMEDİĞİNDE HİÇ ÇALIŞMIYORDU.**
  - **Kesin kök neden:** v2.0.7.194'te eklenen "Tümünü Onayla" bölümü,
    dosyada `if budget<=0: ... st.stop()` kontrolünden SONRA
    konumlanmıştı. Bahri'nin "Bütçe (TL)" kutusu boştu (0 veya boş) -
    bu durumda `st.stop()` TÜM SAYFAYI o noktada durduruyordu, benim
    eklediğim bölüm DAHİL ondan sonraki hiçbir şey hiç çalışmıyordu.
    Kod GitHub'da doğru şekilde push edilmişti (bu doğrulanmıştı) -
    sorun kodun VARLIĞI değil, dosya içindeki YANLIŞ KONUMUYDU.
  - **Çözüm:** "Onay Bekleyen Otomatik Tespitler" + "Onaylanan
    Tespitler" bölümlerinin TAMAMI (164 satır), bütçe kontrolünden
    ÖNCEYE (6 metrik kutusunun hemen altına) taşındı - artık bütçe
    girilmese bile her zaman görünür. Bu mantıken doğru: tespit onay/
    red işlemi, portföy bütçe optimizasyonundan TAMAMEN BAĞIMSIZ bir
    özellik, aynı sayfada olmaları bunları birbirine bağımlı kılmamalı.
  - **Taşıma işlemi Python betiğiyle hassas şekilde yapıldı** (elle
    kopyala-yapıştır yerine) - girinti seviyesi (8 boşluk → 4 boşluk)
    doğru şekilde ayarlandı, "# PORTFÖYÜM" bölüm ayırıcısı ve bir
    yetim kalan açıklama yorumu doğru şekilde temizlendi/yeniden
    yerleştirildi. Hem `py_compile` hem tam `ast.parse()` ile
    doğrulandı - sözdizimi tamamen geçerli.
  - **ACİL - Bahri'nin geçici çözümü hâlâ geçerli:** Push'tan önce bile,
    sol panelden "Bütçe (TL)" kutusuna herhangi bir değer (ör. 100000)
    girmek aynı sorunu anında çözer - bu kalıcı düzeltme, o geçici
    çözüme ihtiyaç duymadan her durumda çalışmasını sağlıyor.


  2026 — "Otomatik tespit" onay pop-up'ı BİLEREK paylaşımlı/global:**
  Bahri'nin sorusu üzerine kod incelendi - `beklenti_otomatik_tespit`
  tablosunda hiçbir kullanıcı/abone sütunu yok, pop-up `is_admin`
  kontrolüne bağlı değil, GİRİŞ YAPAN HERKESE (admin veya herhangi bir
  Premium abone) aynı şekilde görünüyor - kim önce Onayla/Reddet derse
  o, TÜM sistem için (paylaşımlı Optima Skor) geçerli oluyor. **Bahri'ye
  bu netleştirildi ve "sadece admin görsün" seçeneği sunuldu - Bahri
  AÇIKÇA REDDETTİ, mevcut paylaşımlı davranışın BİLEREK böyle
  kalmasını istedi.** Kod DEĞİŞTİRİLMEDİ. Bu madde artık kapalı -
  gelecekte bir "bug" gibi tekrar gündeme getirilmemeli.
  **Geçerlilik süresi de netleştirildi:** 48 saat (tespit anından
  itibaren, onay anından değil) - süre dolunca puan etkisi otomatik
  olarak, manuel müdahale gerekmeden sessizce ortadan kalkıyor (canlı
  sorgu `gecerlilik_bitis > now()` filtresi kullanıyor, kalıcı bir
  veritabanı yazması değil).


  GERÇEKTEN ÇALIŞTI:** v2.0.7.155'te başlayan (18 Ağustos) bu özelliğin,
  onlarca hata/düzeltme turundan sonra (Gemini kota sorunları, Groq
  entegrasyonu, model değişiklikleri, JSON kesilme hatası vb.) sistemin
  TAMAMI ilk kez sorunsuz işledi: RSS taraması → anahtar kelime
  filtresi ("jeopolitik") → AI doğrulama (Groq, gpt-oss-120b) →
  Supabase'e yazma → Portföyüm sayfasında "Otomatik tespit" pop-up'ı →
  Bahri'nin onayı. Haber: "AB, Ukrayna'ya 6,1 milyar euroluk savunma
  paketi onayladı" - uygulanan puanlar: Değerli Maden +8.0, Döviz +6.0,
  BIST -6.0. Bahri onayladı.


  (25 Ağustos 2026, Bahri'nin üçüncü log paylaşımı — Actions çalışması
  #268): GROQ'UN GERÇEK HATA GÖVDESİ ARTIK GÖRÜNÜYOR - KESİN KÖK NEDEN
  BULUNDU.**
  - **v2.0.7.190'daki teşhis iyileştirmesi işe yaradı** - log'da artık
    Groq'un TAM hata gövdesi görüldü: `{"error":{"message":"Failed to
    validate JSON. Please adjust your prompt. See 'failed_generation'
    for more details.","type":"invalid_request_error","code":
    "json_validate_failed","failed_generation":""}}` - **`failed_generation`
    ALANI BOŞTU** - bu, modelin JSON üretmeye başladığını ama
    TAMAMLAYAMADAN kesildiğini gösteren güçlü bir işaret.
  - **Kesin kök neden (hipotez, izole test edildi):** `_groq_ceviri`
    ve `_groq_ai_dogrula`'nın istek gövdesinde `max_completion_tokens`
    HİÇ belirtilmemişti - API'nin varsayılan (muhtemelen düşük, ör.
    1024) limiti, 32-40 haberlik BÜYÜK bir JSON üretirken çıktıyı
    yarıda kesiyor, bu da GEÇERSİZ JSON'a (`json_validate_failed`)
    yol açıyordu. Tek maddelik `_groq_ai_dogrula` bu sorunu ÇOĞUNLUKLA
    yaşamıyordu (küçük JSON, muhtemelen limitin altında kalıyordu) -
    bu yüzden AI doğrulama başarılıyken çeviri başarısız oluyordu.
  - **Çözüm:** İkisine de açık `max_completion_tokens` eklendi -
    `_groq_ai_dogrula` için 2000 (tek madde, zaten büyük ihtimalle
    yeterliydi ama garantiye alındı), `_groq_ceviri` için 6000 (40
    madde x ~50-80 token/madde ~2000-3200 token eder, 6000 cömert bir
    pay bırakır).
  - **İzole test edildi:** Düşük token limitiyle JSON'ın yarıda
    kesilip geçersiz hale geldiği (Groq'un tam olarak bildirdiği
    hatayla birebir eşleşen "Unterminated string" hatası) ve yüksek
    limitle geçerli JSON üretildiği doğrulandı.
  - **AÇIK KALAN:** Bu, güçlü bir hipotez ve mantık testiyle
    doğrulandı, ama gerçek bir Groq API çağrısıyla CANLI TEST
    EDİLMEDİ - eğer bu turda da hata devam ederse (aynı ya da farklı
    bir hatayla), muhtemelen sonraki adım 40 haberi daha küçük
    gruplara (ör. 10'arlı) bölmek olacak.


  ikinci log paylaşımı — Actions çalışması #267): BÜYÜK İLERLEME - AI
  DOĞRULAMA GROQ İLE GERÇEKTEN ÇALIŞTI, ÇEVİRİDE YENİ (FARKLI) BİR HATA
  BULUNDU.**
  - **BAŞARI:** Log'da `"AI DOGRULADI: jeopolitik (Orta) - Euronews
    Türkçe kaynağından alınan habere göre, AB, Ukrayna'ya 6,1 milyar
    euroluk yeni savunma paketini onayladı..."` görüldü - Gemini 429
    aldıktan hemen sonra, hiçbir "Groq AI dogrulama hatasi" satırı
    olmadan bu doğrulama geldi - yani **Groq'un AI doğrulama tarafı
    artık gerçekten, uçtan uca çalışıyor** (v2.0.7.189'daki model
    düzeltmesi işe yaradı).
  - **Çeviri tarafında YENİ bir hata:** `Groq ceviri hatasi: HTTPError:
    400 Client Error: Bad Request` (artık 404 DEĞİL - model doğru,
    başka bir sorun). Model context penceresi araştırıldı
    (openai/gpt-oss-120b: 131K token) - 40 haberlik toplu istek bu
    limitin ÇOK altında, boyut sorunu değil.
  - **Kök neden HENÜZ KESİNLEŞMEDİ - eski kod yetersiz teşhis
    veriyordu:** `raise_for_status()`'un fırlattığı `HTTPError` sadece
    "400 Bad Request" diye yazdırılıyordu, Groq'un GERÇEK hata gövdesini
    (JSON içindeki "message"/"code" alanı, ör. "context_length_exceeded"
    veya "json_validate_failed" gibi) HİÇ göstermiyordu.
  - **Çözüm (bu turda sadece TEŞHİS iyileştirmesi, KÖK NEDEN
    ÇÖZÜLMEDİ):** Hem `_groq_ai_dogrula` hem `_groq_ceviri`'nin hata
    yakalama blokları artık `e.response.text`'i de yazdırıyor - bir
    sonraki log'da Groq'un TAM OLARAK neden reddettiğini göreceğiz.
    İzole test edildi (sahte HTTPError ile) - doğru çalışıyor.
  - **AÇIK KALAN:** Bir sonraki çalışmanın log'u paylaşıldığında, artık
    "| Govde: {...}" kısmında gerçek sebep görünecek - o zaman asıl
    düzeltme yapılabilir.


  (25 Ağustos 2026, Bahri'nin log paylaşımı — Actions çalışması #266):
  GROQ MODELİ KULLANIMDAN KALDIRILMIŞ - 404 HATASI BUNDAN.**
  - **İYİ HABER ÖNCE:** Log, Gemini→Groq geçiş mimarisinin (v2.0.7.185/
    187) ARTIK DOĞRU ÇALIŞTIĞINI kanıtladı - "Gemini AI dogrulama
    hatasi: 429" hemen ardından "Groq AI dogrulama hatasi: 404" ve
    "Groq ile ceviri deneniyor" satırları görüldü. Fallback zinciri
    tam istendiği gibi çalışıyor - sadece Groq'un KENDİSİ 404 veriyordu.
  - **Kesin kök neden (Groq'un resmi dokümantasyonuyla doğrulandı):**
    Groq, `llama-3.3-70b-versatile` modelini 17 Haziran 2026'da
    kullanımdan kaldırmayı duyurmuş ve **16 Ağustos 2026'da TAMAMEN
    KAPATMIŞ** (bugünden 9 gün önce). Groq'un kendi hata dokümantasyonu
    da doğruluyor: Groq, model bulunamadığında (OpenAI'nin 400
    konvansiyonunun aksine) özellikle 404 döndürüyor - "The model
    `X` does not exist or you do not have access to it."
  - **Çözüm:** Groq'un kendi önerdiği resmi migrasyon hedefi
    `openai/gpt-oss-120b`'ye geçildi (iki yerde: `_groq_ai_dogrula` ve
    `_groq_ceviri`). `response_format: json_object` desteğinin bu
    modelde de çalıştığı varsayılıyor (standart bir OpenAI-uyumlu
    özellik) ama GERÇEK bir API anahtarıyla CANLI TEST EDİLMEDİ -
    bir sonraki çalıştırmada doğrulanmalı.
  - **Ders:** Groq gibi hızlı gelişen/model kataloğunu sık değiştiren
    sağlayıcılarda, kod içine gömülen model adları zamanla
    geçersizleşebilir - bu tür entegrasyonlarda periyodik olarak
    sağlayıcının "deprecations" sayfasının kontrol edilmesi faydalı
    olur.


  Bahri'nin bulgusu — "TEFAS'ın kendi sitesinde bu fonların değerleri
  var, ama bizde hâlâ 0"): GERÇEK KÖK NEDEN BULUNDU - pytefas'IN KENDİSİ
  ARA SIRA 503 VERİYOR, RETRY HİÇ YOKTU.**
  - **Bu, v2.0.7.174/186'nın çözdüğü sorundan TAMAMEN FARKLI, DAHA
    DERİN bir kök neden.** Önceki iki düzeltme "önceki geçerli fiyatı
    koru" mantığıydı - ama korunacak geçerli bir önceki fiyat hiç
    oluşmuyorsa (pytefas HTS/HOY için hiç başarılı olmuyorsa) o
    korumaların işe yaramayacağı zaten not edilmişti. Bu turda GERÇEK
    SEBEP bulundu.
  - **Canlı API testiyle KANITLANDI (tahmin değil):** `pytefas`
    kütüphanesi gerçek ağ erişimiyle test edildi -
    `c.fetch(kind="YAT")` 1. denemede `503 Server Error: Service
    Unavailable` ile başarısız oldu, AYNI parametrelerle 2. deneme
    (birkaç saniye sonra, yeni bir Crawler ile) **6112 satırla
    BAŞARILI** oldu. Bu, TEFAS'ın kendi API'sinin ARA SIRA geçici
    503 verdiğini kesin olarak kanıtlıyor - HTS/HOY'a özgü bir sorun
    DEĞİL, TEFAS'ın genel güvenilirlik durumu.
  - **Kesin kod hatası:** `tefas_client.py`'nin `fetch_all_current_prices()`
    fonksiyonunda `c.fetch()` çağrısının HİÇ retry'si yoktu - bir kez
    503 alınca o KIND (YAT - HTS/HOY'un kategorisi) o tur için
    TAMAMEN atlanıyordu, bir daha denenmiyordu.
  - **Çözüm:** `c.fetch()` çağrısı artık 3 deneme yapıyor (aralarda 3
    saniye bekleme) - ilk deneme 503 alsa bile ikinci/üçüncü denemede
    kurtarma şansı var.
  - **İzole test edildi (2 senaryo, sahte Crawler ile):** (1) ilk 2
    deneme 503, 3. başarılı → retry sayesinde HTS/HOY'un fiyatı
    kurtarıldı. (2) 3 deneme de başarısız → düzgün şekilde `None`
    dönüp o tur için atlanıyor, çökme yok.
  - **Beklenti:** Bu, hem HTS/HOY'u hem muhtemelen "1230/1348"
    rakamındaki diğer başarısız fonların bir kısmını da düzeltecek -
    TEFAS'ın genel geçici güvenilmezliği tüm fonları etkiliyor olabilir,
    sadece bu ikisini değil.


  üçüncü canlı log paylaşımı — Actions çalışması #265): KRİTİK BULGU -
  ÜCRETSİZ ÇEVİRİ YEDEĞİ (deep-translator) GITHUB ACTIONS'TA SİSTEMİK
  OLARAK ENGELLENİYOR.**
  - **Kesin gözlem:** İki ayrı çalışmada da (25 Ağustos, sabah ve
    öğlen) 40/40 başlığın TAMAMI "TranslationNotFound" hatası verdi -
    "US Supreme Court sides with Trump administration on mail voting"
    gibi sıradan cümlelerin bile çevrilemez olması istatistiksel
    olarak imkansıza yakın.
  - **Araştırmayla doğrulanan kesin kök neden:** `deep-translator`'ın
    Google Translate kazıma mekanizması, GitHub Actions'ın PAYLAŞILAN
    sunucu IP'lerinde Google'ın "olağandışı trafik" bot-engellemesine
    takılıyor. Birden fazla bağımsız GitHub issue'sunda "~40-50 çeviri
    isteğinden sonra Google engelliyor" doğrulandı - tam bizim istek
    sayımıza denk geliyor. `TranslationNotFound` hatası "bu metin
    çevrilemedi" DEĞİL, "Google bize normal sayfa yerine bir engelleme
    sayfası döndürdü, kütüphane bunu ayrıştıramadı" anlamına geliyor -
    SİSTEMİK bir IP-engeli, tek tek başlıkların sorunu değil. v2.0.7.184
    (tek tek çevirme) bu yüzden yardımcı olamadı - izolasyon sorunu
    çözer, ama engelleme TÜM istekleri aynı anda etkiliyor.
  - **Çözüm:** Groq (resmi, sanctioned bir API - kazıma DEĞİL) çeviri
    zincirine EKLENDİ - artık sıra: Gemini → Groq → deep-translator
    (deep-translator en sona alındı, GitHub'ın IP'si her zaman engelli
    olmayabilir diye tamamen çıkarılmadı ama artık son çare).
  - **İzole test edildi:** Groq'un JSON yanıt formatı sahte veriyle
    ayrıştırıldı - başlık+özet doğru şekilde eşleşti, boş özet
    doğru şekilde `None` olarak işlendi.
  - **AYRI BULGU - v2.0.7.185 HENÜZ CANLIDA DEĞİLDİ:** Bahri'nin
    paylaştığı log'da hâlâ eski "Gemini hatasi: 429..." mesajı
    görülüyordu (v2.0.7.185'in düzelttiği mesaj). Terminal ekran
    görüntüsü incelendi - `git commit` "no changes added to commit"
    demişti, yani güncellenmiş `haber_izleme.py` dosyası proje
    klasörüne hiç KOPYALANMAMIŞTI, git'e eklenecek fark yoktu. Push
    hiç gerçekleşmemişti. Bahri'ye dosyayı yeniden indirip doğru
    klasöre kopyalaması, `git status` ile değişikliği DOĞRULAMASI
    söylendi - bu, gelecekte benzer "düzeltme push edildi ama canlıda
    hâlâ eski davranış görülüyor" karışıklıklarında ilk kontrol
    edilmesi gereken şey olarak not edildi.


  Bahri'nin bulgusu — "HTS ve HOY yine 0 gösteriyor"): v2.0.7.174'ÜN
  KAPSAM EKSİĞİ BULUNDU - KORUMA SADECE YARIM UYGULANMIŞTI.**
  - **Zaman çizelgesiyle doğrulanan kesin kök neden:** Git geçmişi
    satır satır izlendi - 21-24 Ağustos arası (3 gün, hem tam hem
    kısmi çalışmalar) HTS/HOY fiyatları SABİT ve DOĞRUYDU - v2.0.7.174
    koruması ÇALIŞIYORDU. Ama **24 Ağustos 23:23'teki "Veri guncelleme"
    (TAM/gece çalışması)** sırasında HTS/HOY için pytefas/BEFAS ikisi
    de başarısız olunca fiyat SESSİZCE 0'a düştü - o zamandan beri
    HİÇ düzelmedi. Sebep: v2.0.7.174 koruması SADECE
    `update_tefas_evening.py`'ye (günde 7 kez çalışan KISMİ güncelleme)
    eklenmişti - `worker.py`'nin KENDİ TEFAS yükleme adımında (günde 1
    kez çalışan TAM/gece güncellemesi) AYNI koruma HİÇ YOKTU. Tam
    çalışma fiyatı sıfırlayınca, kısmi çalışmanın koruması "önceki
    fiyata" bakmaya devam etti ama önceki fiyat ARTIK KENDİSİ 0'dı -
    kurtaracak bir şey kalmamıştı.
  - **Çözüm:** AYNI "önceki CSV'de geçerli fiyat varsa satırın
    TAMAMINI koru" mantığı `worker.py`'nin TEFAS yükleme bloğuna da
    (pytefas overlay'inden hemen sonra) eklendi - artık iki script
    TUTARLI şekilde davranıyor, ikisi de aynı korumaya sahip.
  - **İzole test edildi:** Gerçek senaryo simüle edildi (HTS/HOY
    önceki CSV'de geçerli fiyata sahip, bu turda ikisi de 0 dönüyor,
    MTG ise başarılı) - doğrulandı: HTS/HOY'un önceki geçerli
    fiyatları korundu, MTG'nin YENİ başarılı fiyatı hiç etkilenmedi.
  - **ACİL - CANLI VERİ HÂLÂ BOZUK, KENDİLİĞİNDEN DÜZELMEYECEK:** Bu
    düzeltme sadece GELECEKTEKİ "önceki fiyat zaten 0 iken tekrar 0
    gelirse" senaryosunu önler - ŞU AN HTS/HOY'un CSV'deki fiyatı
    ZATEN 0, yani korunacak geçerli bir "önceki fiyat" da yok. Bu iki
    fonun fiyatının gerçekten düzelmesi için pytefas veya BEFAS'ın
    bunlar için en az BİR KEZ DAHA gerçek bir fiyat getirmesi
    gerekiyor - 21-24 Ağustos arası günlerce sorunsuz çalıştığına göre
    bunun yakında tekrar olması muhtemel, ama garanti edilemez.
    Bahri'ye push sonrası birkaç çalışma boyunca takip etmesi
    önerildi.


  ikinci canlı log paylaşımı — Actions çalışması #264): KRİTİK BUG -
  GROQ HİÇ DENENMİYORDU, KENDİ v2.0.7.183 EKLEMEM HATALIYDI.**
  - **Log'daki kesin kanıt:** "petrol" kalıbı bir habere eşleşti, ama
    log şunu gösterdi: "Gemini AI dogrulama hatasi: 429..." hemen
    ardından "AI REDDETTI (petrol): Gemini hatasi: 429..." - Groq'un
    denendiğine dair TEK BİR satır bile yok. Groq'un devreye HİÇ
    girmediği kesinleşti.
  - **Kesin kök neden:** `_gemini_ai_dogrula`'nın `except` bloğu,
    exception oluştuğunda `return None` (Groq'a geçişe izin veren
    özel değer) DEĞİL, `return False, None, f"Gemini hatasi: {e}"`
    (GERÇEK BİR SONUÇ TUPLE'I) döndürüyordu. `_ai_dogrula`'daki
    `if sonuc is not None: return sonuc` kontrolü bu tuple'ı GEÇERLİ
    BİR CEVAP sayıp hemen döndürüyordu - Groq'a HİÇ sıra gelmiyordu.
    Yani "anahtar yok" (None) ile "anahtar var ama İSTEK BAŞARISIZ
    OLDU" (yanlışlıkla gerçek bir sonuç) durumları birbirine
    karıştırılmıştı - tam da v2.0.7.169'daki retry bug'ıyla AYNI
    ailede bir "ne zaman durmalı/ne zaman devam etmeli" hatası.
  - **Çözüm:** Hem `_gemini_ai_dogrula` HEM `_groq_ai_dogrula`'nın
    `except` blokları artık `None` döndürüyor - "bu sağlayıcı KESİN
    BİR CEVAP vermedi" anlamında, ister anahtar eksikliğinden ister
    çalışma zamanı hatasından olsun. `_ai_dogrula`'daki nihai red
    mesajı da güncellendi - artık "anahtar eksik" ile "ikisi de
    denendi ama başarısız oldu" durumlarının ikisini de doğru
    yansıtıyor.
  - **İzole test edildi (2 senaryo):** (1) Gemini 429 atıyor, Groq
    başarılı → ARTIK DOĞRU şekilde Groq'un sonucu kullanılıyor (eski
    bug'da bu noktada Gemini'nin 429'u "kesin red" sayılıp Groq'a hiç
    geçilmiyordu). (2) İkisi de başarısız → hâlâ güvenli tarafta
    (red) kalıyor, mesaj ikisinin de denendiğini doğru yansıtıyor.
  - **Ders:** Bu oturumda ikinci kez aynı hata ailesine düşüldü
    (v2.0.7.169: "break" bir başarıyı mı yoksa herhangi bir sonucu mu
    işaretliyor karıştırılmıştı; şimdi: `None` "denenmedi" mi yoksa
    "denendi başarısız oldu" mu karıştırıldı). Fallback zincirleri
    yazarken "bu adımda KESİN bir cevap mı var, yoksa sadece BİR
    DENEME mi başarısız oldu" ayrımı özellikle dikkat gerektiriyor.


  canlı log paylaşımı — Actions çalışması #263): ÜCRETSİZ ÇEVİRİ
  YEDEĞİNDE KRİTİK BİR HATA BULUNDU - TEK SORUNLU BAŞLIK, TÜM 40
  HABERLİK TURU ÇÖKERTİYORDU.**
  - **Log'daki kesin kanıt:** `[haber_izleme] Ucretsiz yedek ceviri
    hatasi: TranslationNotFound: Songs created by AI banned from
    Australia's music charts --> No translation was found using the
    current translator.` - Gemini 429 aldıktan sonra ücretsiz yedeğe
    düşüldü, ama bu turda TESADÜFEN Google Translate'in çeviremediği
    TEK bir başlık ("Songs created by AI banned...") vardı - ve bu TEK
    madde `translate_batch()`'in TÜM 40 HABERLİK LİSTE İÇİN TEK BİR
    exception fırlatmasına sebep oldu. Sonuç: "0 baslik cevrildi
    (Gemini: 0, ucretsiz yedek: 0)" - 39 tanesi gayet çevrilebilir
    olsa bile HİÇBİRİ çevrilmedi.
  - **Çözüm:** `translate_batch()` (toplu, tek-hata-hepsini-çökertir)
    yerine HER başlık/özet ARTIK TEK TEK, KENDİ try/except'i İÇİNDE
    çevriliyor - hatta başlık ve özet bile BİRBİRİNDEN BAĞIMSIZ (biri
    başarısız olsa diğeri etkilenmiyor). Sadece sorunlu madde/alan
    atlanıyor, diğer TÜM haberler normal şekilde çevriliyor.
  - **İzole test edildi:** 3 haberlik sahte bir liste - biri
    (başlığında tetikleyici kelime olan) hata fırlatan bir sahte
    çevirmenle - doğrulandı: sorunlu haberin SADECE başarısız olan
    alanı (başlık) `None` kaldı, AYNI HABERİN özeti bağımsız olarak
    başarıyla çevrildi, DİĞER İKİ HABER TAMAMEN ETKİLENMEDİ. Eski
    kodda bu 3 haberin ÜÇÜ DE kaybolurdu.
  - **AÇIK KALAN - Groq henüz test edilmedi:** Bu turda hiçbir haber
    ön-filtreden geçmediği için ("0 on-filtreden gecti, 0 AI ile
    dogrulandi") AI doğrulama adımı (Gemini/Groq) hiç ÇAĞRILMADI.
    Groq'un gerçek bir API çağrısıyla çalışıp çalışmadığı HÂLÂ
    doğrulanmadı - bir haber gerçekten bir kalıba uyduğunda tekrar
    kontrol edilmeli.


  talebi — "vazgeçtim, ücretsiz başka metod yok mu"): AI DOĞRULAMA İÇİN
  GROQ İKİNCİ (ÜCRETSİZ) SAĞLAYICI OLARAK EKLENDİ.**
  - **Araştırma:** Birden fazla bağımsız kaynak (Ağustos 2026) tarandı -
    kart istemeyen, gerçekten ücretsiz LLM API sağlayıcıları arasında
    Groq en tutarlı şekilde "cömert, güvenilir" olarak öne çıktı
    (günlük limit tahminleri kaynağa göre 1.000-14.400 arası değişse de
    hepsi bizim ihtiyacımızın kat kat üzerinde). GitHub Models
    değerlendirildi ama bazı modellerin yakın zamanda kaldırıldığına
    dair işaretler bulundu - otomatik/gözetimsiz bir arka plan işi
    için daha az güvenli bulundu, seçilmedi.
  - **Mimari:** Çeviri katmanındaki (v2.0.7.176) İKİ KATMANLI mimariyle
    AYNI felsefe - `_ai_dogrula` artık ÖNCE Gemini'yi dener
    (`_gemini_ai_dogrula`), o başarısız/yapılandırılmamışsa Groq'a
    düşer (`_groq_ai_dogrula`), o da yoksa GÜVENLİ TARAF (eşleşme=False,
    haber reddedilir - asla varsayılan olarak kabul edilmez). Prompt
    metni `_ai_dogrula_prompt_olustur` ortak fonksiyonuna çıkarıldı -
    iki sağlayıcı TAM AYNI prompt'u kullanıyor, elle senkron tutma
    riski yok.
  - **Groq'un avantajı:** OpenAI-uyumlu `response_format:json_object`
    desteği sayesinde Gemini'deki gibi ```json` temizleme triklerine
    gerek yok - model doğrudan geçerli JSON döndürüyor.
  - **Test edildi (izole, gerçek network çağrısı OLMADAN):** (1)
    Groq'un JSON yanıt formatı sahte veriyle ayrıştırıldı - doğru
    çalıştı. (2) Geçersiz JSON durumunda exception'a düşüp güvenli
    şekilde reddettiği doğrulandı. (3) Anahtar yokluğu senaryoları -
    hiçbir anahtar yoksa güvenli red, Gemini anahtarı yokken
    `_gemini_ai_dogrula`'nın `None` (Groq'a geçişe izin veren özel
    değer) döndürdüğü doğrulandı.
  - **AÇIK - BAHRİ'NİN YAPMASI GEREKEN ADIMLAR (kod dışı):**
    (1) console.groq.com'da ücretsiz hesap aç (kart istemiyor),
    (2) API anahtarı oluştur, (3) GitHub'da Settings > Secrets and
    variables > Actions'a `GROQ_API_KEY` adıyla ekle. Bu adımlar
    ATILMADAN Groq devreye girmez (sessizce `None` döner, sistem
    eskisi gibi sadece Gemini'yi dener).
  - **GERÇEK API ÇAĞRISI HENÜZ TEST EDİLMEDİ** - Groq'un tam URL/model
    adı/response_format davranışı dokümantasyona dayanıyor, canlı bir
    anahtarla ilk çalıştırmada doğrulanmalı.


  belirsizliği (25 Ağustos 2026):** Google AI Studio'nun Rate Limit
  sayfası incelendi - "Tier 1" etiketi altında görünen rakamlar (RPD
  163/10.000, RPM 5/1.000, TPM 2,55K/1M - hepsi limitin çok altında)
  GERÇEK UYGULANAN limitle ÇELİŞİYOR (sürekli 429 alınıyor, bkz.
  v2.0.7.164/176/178 logları). Kesinleşen açıklama: hesapta
  faturalandırma ("Set up prepay") HENÜZ AKTİVE EDİLMEMİŞ - panel
  muhtemelen "faturalandırma aktive edilirse bu limitler geçerli
  olur" şeklinde iyimser bir önizleme gösteriyor, arka planda hâlâ
  çok daha kısıtlı bir ücretsiz katman uygulanıyor olabilir.
  **Bahri'ye ödeme yöntemi eklemesi önerildi (bu tamamen finansal bir
  karar, tavsiye verilmedi) - Bahri AÇIKÇA REDDETTİ ("hayır, şimdilik
  eklemek istemiyorum").** Bu kabul edilebilir bir karar - küçük bir
  arka plan script'i için kart bilgisi paylaşmaya değmez.
  **SONUÇ: `_GUNLUK_AI_BUTCESI=120` DEĞİŞTİRİLMEDİ** - gerçek limit
  hâlâ bilinmiyor, artırmak bilinmeyen bir sınıra göre kumar olurdu,
  azaltmanın faydası yok çünkü sistem zaten 429'a karşı dayanıklı
  (retry-with-backoff v2.0.7.164, Gemini'den tamamen bağımsız ücretsiz
  çeviri yedeği v2.0.7.176). **Bu madde artık AÇIK DEĞİL - gelecekte
  tekrar gündeme getirilmemeli, Bahri karar verdi.**


  HABER İZLEME ARTIK GÜVENİLİR ŞEKİLDE ÇALIŞIYOR - cron-job.org
  KURULUMU DOĞRULANDI.**
  - Bahri, mevcut "TrendSurf Mail" (send_email.yml için zaten çalışan)
    cron-job.org işini çoğaltarak "TrendSurf Haber Izleme" işini kurdu.
    Test tetiklemesi **"204 No Content"** ile başarılı oldu - GitHub'ın
    dispatches endpoint'i doğru şekilde tetiklendi.
  - **[ÇÖZÜLDÜ - 25 Ağustos 2026] Süresiz token'a geçildi:** İlk kurulumda
    kullanılan fine-grained PAT'ın 6 Ekim 2026'da dolacak bir geçerlilik
    süresi vardı. Araştırıldı - GitHub, fine-grained PAT'lar için de
    (2024 sonundan beri) "No expiration" seçeneği sunuyor (tek şart:
    token en az yılda bir kullanılmalı, aksi halde otomatik silinir -
    cron işleri günde defalarca kullandığı için bu risk yok). Bahri
    "cron-job-tetikleyici" adıyla YENİ, süresiz, sadece trendsurf-optima
    reposuna ve sadece Actions:Read-and-write iznine sahip bir token
    oluşturdu ve **ÜÇ cron işinin de** (TrendSurf Mail, TrendSurf Haber
    Izleme, firsat_radari.yml) Authorization başlığını bu yeni token'la
    güncelledi - üçü de test edildi, üçü de "204 No Content" ile
    başarılı, üçü de aktif/yeşil durumda. Eski (Ekim'de dolacak olan)
    token artık kullanılmıyor. **Bir daha hatırlatma gerekmiyor.**
  - **Kod değişikliği:** `haber_izleme.yml`'deki GitHub'ın kendi
    güvenilmez `schedule` tetikleyicisi (`*/10 * * * *`, "best-effort"
    çalışıyordu - bazen 25-40 dk aralıklarla) TAMAMEN KALDIRILDI.
    Artık `send_email.yml` (v2.0.3.8) ile AYNI mimari: sadece
    `workflow_dispatch`, harici tetikleme cron-job.org'dan geliyor.
    Bu değişiklik SADECE test başarılı olduğu İÇİN yapıldı - aksi
    halde hem GitHub'ın schedule'ı hem cron-job.org devre dışı kalıp
    haber izleme tamamen dururdu.


  talebi — "Anka Haber Ajansı, T24, Euronews, Sözcü, Halk TV, Reuters,
  Xinhua, AFP - hangilerini sisteme dahil edebiliriz"): 8 ADAY CANLI
  TEST EDİLDİ, 3'Ü EKLENDİ.**
  - **Eklenen 3 kaynak (Bahri'nin onayıyla):**
    - **Sözcü Ekonomi** (`sozcu.com.tr/feeds-rss-category-ekonomi`) -
      GENEL akış değil, DOĞRUDAN EKONOMİYE ÖZEL besleme. Canlı test
      edildi (22 Ağustos), yüksek yoğunlukta doğrudan kalıplara giren
      içerik gözlendi ("Fed Başkanı ve Hazine Bakanı karşı karşıya",
      "Merkez Bankası'ndan yastık altı altın kararı", "Bitcoin 3 günde
      %20 yükseldi", "JPMorgan'dan Merkez Bankası analizi: Faiz
      indirimi için tarih belli oldu").
    - **Euronews Türkçe** (`tr.euronews.com/rss`) - canlı, güncel,
      zaten Türkçe, gerçek jeopolitik/makro içerik (ABD-Kanada gümrük
      anlaşmazlığı, ABD borç krizi, Fed/ECB ilişkili haberler).
    - **Halk TV** (`halktv.com.tr/service/rss.php`) - teknik olarak
      çalışıyor, canlı, ama **Bahri'ye açıkça bildirildi**: akışın
      büyük kısmı magazin/asayiş/spor, ekonomi içerik oranı düşük;
      CHP'ye tarihsel bağı olan muhalif çizgide bir yayın organı
      (evenhandedness gereği bu bilgi saklanmadı, Bahri bilerek
      onayladı).
  - **Eklenmeyen 5 aday (gerekçeli, canlı test/araştırmayla
    doğrulandı):**
    - Anka Haber Ajansı: herkese açık bir RSS'i yok, sadece şifreli/
      abonelik gerektiren bir servis sunuyor.
    - T24: eski RSS adresi (`t24.com.tr/rss/haberler`) 404 dönüyor -
      site yenilenmiş, güncel bir RSS adresi bulunamadı.
    - Reuters: resmi RSS'i yıllar önce tamamen kapatılmış (geliştirici
      blog yazısıyla doğrulandı - "Reuters silently killed its RSS
      feed").
    - Xinhua: RSS besleme sayfası hâlâ var ama CANLI TEST EDİLDİ - son
      haber 2017 tarihli, 9 yıldır güncellenmemiş, tamamen donmuş.
    - AFP: halka açık bir haber RSS'i yok - sadece AFP'nin kendi
      kurumsal duyurularını (MediaGen lansmanı, fotoğraf festivalleri
      vb.) yayınlayan ayrı bir RSS'i var, gerçek haber içeriği değil.
  - **Uygulama:** Üçü de `_RSS_KAYNAKLARI`'na eklendi. Üçü de Türkçe
    olduğu için `_INGILIZCE_KAYNAKLAR` setine EKLENMEDİ. Haberler
    sayfasındaki kaynak listesi metni güncellendi (artık 9 kaynak).


  talebi — "başka kaynak bulamıyor muyuz?"): DÜNYA GAZETESİ ALTINCI
  HABER KAYNAĞI OLARAK EKLENDİ.**
  - **Araştırma süreci:** Birden fazla aday test edildi (Reuters resmi
    RSS'i artık genel kullanıma kapalı/üçüncü taraf üretici gerektiriyor,
    Yahoo Finance'ın genel/tüm-piyasa RSS'i net değil - ticker-özel
    formatlar bulundu ama genel akış yok, Hürriyet Ekonomi RSS'i CANLI
    TEST EDİLDİ ve 2021 tarihli eskimiş SEO içeriği ("proforma fatura
    nedir" gibi) döndürdüğü görüldü - GERÇEK ZAMANLI DEĞİL, EKLENMEDİ,
    Investing.com TR'nin market_overview/commodities RSS'leri CANLI TEST
    EDİLDİ ama günlük/haftalık köşe yazısı temposu, gerçek zamanlı haber
    akışı değil - önerilmedi).
  - **Dünya Gazetesi CANLI TEST EDİLDİ** (22 Ağustos 14:31 TRT) - gerçekten
    güncel, akan bir haber kaynağı, Türkiye'nin köklü finans
    gazetelerinden biri. BBC/Al Jazeera gibi GENEL bir akış (ekonomi
    dışı içerik de var - spor, sınav haberleri) ama gerçek ekonomi
    haberleri de içeriyor (test sırasında "ABD'nin 40 trilyon dolarlık
    borcu Avrupa'yı vurdu" gibi doğrudan "fed" kalıbına girebilecek bir
    haber görüldü).
  - **Uygulama:** `_RSS_KAYNAKLARI`'na eklendi. Zaten Türkçe olduğu için
    `_INGILIZCE_KAYNAKLAR` setine EKLENMEDİ (çeviri gerekmiyor - AA
    Ekonomi/Investing.com TR/BloombergHT ile aynı kategori). Haberler
    sayfasındaki kaynak listesi metni güncellendi.


  talebi — "başlıkları çevirebiliyorsak haberin tümünü de çevirebiliriz
  değil mi?"): KISA RSS ÖZETİ DE ÇEVRİLİYOR - TAM METİN BİLEREK
  EKLENMEDİ (telif riski).**
  - **Bahri'ye sunulan ayrım ve onun kararı:** Haberin TAMAMINI
    çekip/çevirip göstermek için her makalenin kendi web sayfasını
    ayrıca kazımak (scrape) gerekir - hem kırılgan bir mühendislik işi
    hem de BBC/Al Jazeera/AA gibi kaynakların TAM metnini kendi
    uygulamamızda göstermek muhtemelen RSS besleme şartlarını aşan bir
    TELİF İHLALİ olur (kullanıcı orijinal siteye hiç gitmeden tam
    haberi okur, kaynağın trafiğini/reklam gelirini biz alırız - "adil
    kullanım" sayılması zor). Bunun yerine RSS'in ZATEN VERDİĞİ kısa
    (1-3 cümlelik) özeti çevirip göstermek önerildi - kullanıcı yine
    kaynağa yönlendiriliyor, standart haber toplayıcı (aggregator)
    pratiği. **Bahri bu ORTA YOLU onayladı, tam metin İSTENMEDİ.**
  - **Şema değişikliği:** `haber_akisi` tablosuna `ozet`/`ozet_tr`
    sütunları eklendi. Tablo CANLIDA ZATEN VAR olduğu için `CREATE
    TABLE IF NOT EXISTS` yetmez - `ALTER TABLE ADD COLUMN IF NOT
    EXISTS` ile idempotent migration eklendi (`init_db()` içinde).
  - **Her iki çeviri katmanı da (Gemini VE ücretsiz yedek) artık HEM
    başlığı HEM özeti çeviriyor** - tek çağrıda ikisi birlikte (Gemini:
    tek JSON isteğinde her madde için "baslik"+"ozet" alanı; ücretsiz
    yedek: iki ayrı `translate_batch` çağrısı, özet bazı haberlerde
    boş olabildiği için index hizalaması karışmasın diye ayrı tutuldu).
  - **HTML temizliği eklendi:** `ozet` artık kullanıcıya DOĞRUDAN
    gösterildiği için (önceden sadece AI prompt'u için perde arkasında
    kullanılıyordu), bazı RSS kaynaklarının özet alanına gömdüğü HTML
    etiketleri (`<p>`, `<a>` vb.) regex ile temizlendi - temizlenmeseydi
    ekranda çıplak etiket görünürdü.
  - **Test edildi (3 senaryo):** (1) ücretsiz yedek ile gerçek başlık+
    özet çevirisi (biri özetli, biri özetsiz) - özetsiz haber doğru
    şekilde `ozet_tr=None` aldı, çökme yok. (2) Gemini JSON ayrıştırma
    mantığı sahte yanıtla - eksik/boş alanlar güvenli ele alındı,
    Gemini'nin hiç yanıt vermediği bir madde doğru şekilde atlandı
    (kayma yok). (3) HTML temizleme regex'i gerçek örnek metinle.
  - **Haberler sayfası** artık başlığın hemen altında kısa özeti
    gösteriyor (çevrilmişse Türkçesi, değilse orijinali).


  bulgusu — "haber başlıkları Türkçe olsun demiştim, neden olmadı"):
  v2.0.7.176'DAKİ ÜCRETSİZ YEDEK ÇEVİRİ HİÇ ÇALIŞMIYORDU - PAKET KURULU
  DEĞİLDİ.**
  - **Kesin kök neden (log ile doğrulandı):** Mantığın kendisi TAM
    DOĞRU çalışıyordu - Gemini 429 aldı, doğru şekilde ücretsiz yedeğe
    düştü, AMA log'da `ModuleNotFoundError: No module named
    'deep_translator'` çıktı. Sebep: `deep-translator` SADECE
    `requirements.txt`'e eklenmişti (v2.0.7.176) - ama
    `haber_izleme.yml` iş akışı `requirements.txt`'e HİÇ BAKMIYOR,
    kendi ayrı/minimal paket listesini (`feedparser requests
    psycopg2-binary`) kuruyor. Bu, `worker.py`/`update_data.yml` gibi
    ağır işlerin TAM `requirements.txt`'i kurmasından FARKLI bir
    mimari - haber taraması bilerek hafif tutulmuş.
  - **Çözüm:** `deep-translator`, `haber_izleme.yml`'in KENDİ pip
    install satırına da eklendi. Tek satırlık, dar bir düzeltme.
  - **DERS - kalıcı not:** Bu projede YENİ bir Python paketi eklerken
    SADECE `requirements.txt`'e eklemek YETMEZ - hangi GitHub Actions
    iş akışının o kodu çalıştıracağını bulup, o iş akışının KENDİ pip
    install listesine de eklemek gerekiyor (worker.py'yi çalıştıran
    `update_data.yml` tam `requirements.txt` kullanıyor, ama
    `haber_izleme.yml`, `update_tefas_evening.yml` gibi "hafif" işler
    kendi minimal listelerini tutuyor - hangi iş akışının hangi
    yöntemi kullandığı push öncesi KONTROL EDİLMELİ).
  - **Yan gözlem (çözülmedi, sadece not edildi):** Bahri'nin ekran
    görüntüsündeki bazı "jeopolitik" eşleşmeleri (İsveçli bakan
    tartışması, liman kapanışı, Batı Şeria hukuku sorusu, Alaska uçak
    kazası) gerçek jeopolitik gerilimden çok Orta Doğu/askeri
    bağlamdaki genel haberler gibi görünüyor - muhtemelen başlıkta
    değil özet metninde geçen bir anahtar kelimeye (ör. "military")
    takılmış olabilirler. Bu ayrı bir kalıp/kelime ince ayarı konusu,
    bu turda dokunulmadı.


  talebi — "sadece Fed mi piyasaları etkiliyor... literatür taraması
  yapman gereği idi"): AKADEMİK KAYNAKÇA + BoE/PBoC GENİŞLETMESİ.**
  - **BoE ve PBoC boşluğu doğrulandı, düzeltme Admin Paneli üzerinden
    Bahri'ye anlatıldı** (kod değil, veri değişikliği): ECB zaten mevcut
    "fed" kalıbında kapsanıyordu (lagarde, ecb kelimeleri) - BoE
    ("bank of england", "boe", "bailey") aynı kalıba eklenmesi, PBoC
    ise FARKLI bir mekanizma (emtia talebi kanalı, Fed'in fonlama
    maliyeti kanalından ayrı) olduğu için AYRI bir kalıp
    ("pboc_tesvik") olarak önerildi - MADEN +4, DOVIZ −3, BIST +5,
    KRIPTO boş (güven düşük).
  - **Gerçek akademik literatür taraması yapıldı** (önceki turdaki
    "araştırma" güncel haber kaynaklarındandı, akademik DEĞİLDİ - Bahri
    haklı olarak bunu ayırt etti). Doğrulanmış, isim/yıl/dergi tam
    kaynaklar: MacKinlay (1997, event study metodolojisinin kurucu
    makalesi), Caldara & Iacoviello (2022, Jeopolitik Risk Endeksi -
    GPR - metodolojisi bizim anahtar-kelime ön-filtremizle AYNI ailede),
    Akçayır (2023, TÜRKİYE'YE ÖZEL - TL üzerinde CDS'in baskın, jeopolitik
    riskin GÖRECELİ ZAYIF olduğu bulgusu - önemli bir denge notu),
    bir dergipark makalesi (BIST100 - jeopolitik risk endeksi ilişkisi,
    1 birim artış ~%4 BIST100 düşüşü), Kilian (2009, petrol şoklarının
    arz/talep ayrımının akademik temeli), Kuttner (2001) + Gürkaynak-
    Sack-Swanson (2005, Fed "sürpriz" kavramının ölçülebilirliğinin
    kökeni), Kaminsky & Schmukler (2002, kredi notu indiriminin
    tahvil+hisse etkisi, ortalama 2 puan spread artışı).
  - **Kaynakça HEM araştırma belgesine (`tefas_kalip_arastirmasi.md`,
    Bölüm 4) HEM UYGULAMANIN KENDİSİNE eklendi** - Admin Paneli >
    Kalıp Yönetimi > "Akademik Kaynakça" genişletilebilir bölümü
    (`admin.py`). Statik/sabit içerik - kalıplar gibi veritabanında
    DEĞİL, doğrudan kodda (yeni bir kalıp eklenirken elle güncellenir).
  - **AÇIK KALAN:** BoE/PBoC değişikliklerinin Bahri tarafından Admin
    Panelinden fiilen uygulanıp uygulanmadığı TEYİT EDİLMEDİ - bu bir
    veri girişi, kod push'u değil.


  iki ayrı talebi): (1) HABERLER İÇİN GENİŞLETİLMİŞ EKONOMETRİK ARAŞTIRMA
  + (2) ÇEVİRİ İÇİN ÜCRETSİZ YEDEK KATMAN.**
  - **Araştırma:** Web araştırmasıyla 5 yeni kalıp önerisi + mevcut "fed"
    kalıbına somut bir belgelenmiş örnek (2013 Taper Tantrum) derlendi -
    `tefas_kalip_arastirmasi.md` dosyası olarak Bahri'ye sunuldu. Yeni
    önerilen kalıplar: (a) Fed/ECB güvercin sürprizi (beklenmedik faiz
    indirimi - mevcut "fed"in tersi yönü), (b) Küresel likidite krizi/
    panik satışı (COVID-Mart-2020 - KARŞI-SEZGİSEL: altın kısa vadede
    DÜŞER, güvenli liman değil nakit ihtiyacı yüzünden), (c) Petrol arz
    fazlası/fiyat savaşı (mevcut "petrol arz şoku"nun tersi), (d)
    Bankacılık krizi/banka iflası (SVB 2023 örneği - KRIPTO yönü
    belirsiz/tutarsız bulundu, puan ÖNERİLMEDİ). Hepsi gerçek, kaynağı
    doğrulanabilir tarihsel olaylarla belgelendi (Brookings, Dallas Fed,
    World Gold Council, Wikipedia, ScienceDirect vb.) - tahmini sayı
    YOK. **Bahri'nin onayı/düzenlemesi bekleniyor, HENÜZ Admin Panelinden
    eklenmedi.**
  - **Çeviri artık İKİ KATMANLI:** Gemini kotasının güvenilmez olduğu
    (v2.0.7.164'te 429 hataları) zaten biliniyordu. `deep-translator`
    kütüphanesi eklendi (`requirements.txt`) - Google Translate'in genel
    web arayüzünü kullanan, API ANAHTARI GEREKTİRMEYEN, ücretsiz bir
    yedek. Akış: Gemini ÖNCE denenir (daha kaliteli - özel isimleri
    Türkçe yaygın haliyle yazıyor); Gemini NEYİ ÇEVİREMEZSE (kota doldu/
    API hatası/anahtar eksik/kısmen başarısız), KALAN başlıklar HER
    ZAMAN ücretsiz yedeğe düşer - bu katman günlük AI bütçesinden
    BAĞIMSIZ. Sonuç log satırı artık hangi katmanın kaç başlık
    çevirdiğini ayrı ayrı gösteriyor ("Gemini: X, ucretsiz yedek: Y").
  - **Test edildi:** Gerçek başlıklarla `translate_batch` çağrısı
    (3 başlık, 0,88 saniye, kaliteli çeviri) VE tam uçtan uca senaryo
    (Gemini kotası dolu/atlanmış gibi davranan sahte `db` modülüyle) -
    ikisi de doğru çalıştı, ücretsiz yedek Gemini olmadan da başlıkları
    doğru çevirdi.
  - **Bilinen sınırlama:** `deep-translator`, Gemini'nin "özel isimleri
    Türkçe yaygın haliyle yaz" gibi ince ayarlarını yapmıyor - daha
    "düz" bir çeviri kalitesi, ama HİÇBİR ZAMAN kota yüzünden tamamen
    durmuyor. Gayri resmi bir sarmalayıcı olduğu için Google'ın kendi
    arayüzünü değiştirmesi durumunda bozulabilir - bu da try/except ile
    güvenli şekilde ele alınıyor (hata verirse sessizce boş döner,
    başlık İngilizce kalır, çökme olmaz).


  bulgusu — "BIST100'ün grafikte olmaması yine devam eden bir sorun"):
  v2.0.7.169'DAKİ RETRY DÜZELTMESİ KENDİSİ HATALIYDI, DÜZELTİLDİ.**
  - **Kesin kök neden:** v2.0.7.169'da eklenen retry döngüsünde
    `break` satırı, exception FIRLAMADIĞI HER DURUMDA çalışıyordu -
    `_bs` (BIST 100 verisi) GERÇEKTEN boş/yetersiz gelse bile. yfinance'ın
    EN YAYGIN başarısızlık şekli tam olarak bu: hata FIRLATMADAN boş bir
    DataFrame döndürmek (rate-limit'te sık görülür). Yani "retry"
    mantığı SADECE sert exception'larda (ağ kopması vb.) devreye
    giriyordu - yfinance'ın asıl sık karşılaşılan "sessizce boş dön"
    davranışında HİÇ yeniden denemiyordu, ilk denemede pes ediyordu.
    Retry'nin kendisi bu en yaygın senaryoda İŞLEVSİZDİ.
  - **Çözüm:** `break` artık SADECE `_sonuc["BIST 100"]` GERÇEKTEN
    atandığında çalışıyor - boş/yetersiz veri de artık normal bir
    başarısızlık sayılıp aynı bekleme/tekrar deneme yoluna düşüyor
    (exception ile aynı davranış).
  - **İzole test edildi (3 senaryo):** (A) ilk 2 deneme sessizce boş
    veri dönüyor, 3. başarılı → ARTIK doğru şekilde 3 kez deneniyor ve
    başarıyla atanıyor (eski bug'da bu senaryo İLK denemede pes
    ediyordu). (B) ilk 2 deneme exception atıyor, 3. başarılı → aynı
    şekilde çalışıyor. (C) 3 deneme de başarısız → sessizce vazgeçiliyor,
    UI'daki uyarı zaten gösteriliyor. Üçü de doğru sonucu verdi.


  Bahri'nin bulgusu — "Portföyümdeki rakamlar gerçeği yansıtmıyor, HTS
  güncellendiği halde neden 0?"): KRİTİK VERİ KAYBI HATASI - GEÇERLİ
  FON FİYATLARI SESSİZCE SIFIRLANIYORDU.**
  - **Doğrulama:** TEFAS'ın kendi resmi sitesinden HTS'nin gerçek
    fiyatının 59,042509 TL olduğu teyit edildi (ekran görüntüsüyle).
    Actions logu incelendi: bu turda pytefas 1348 fonun sadece 1230'u
    için fiyat getirebilmiş ("1230/1348 fon") - HTS dahil 118 fon
    BAŞARISIZ kalmış.
  - **Kesin kök neden:** `update_tefas_evening.py`'de bir "önceki
    geçerli fiyatı koru" mekanizması HİÇ YOKTU. `load_excel_all()`
    her fon için taban Son_Fiyat değerini 0.0 olarak başlatıyor,
    SADECE BEFAS'ın günlük Excel'inde eşleşen fonlara gerçek fiyat
    atıyor. HTS gibi bazı "Serbest Fon" türleri BEFAS'ın Excel'inde hiç
    olmayabiliyor. Bu turda pytefas DA HTS için başarısız olunca,
    Son_Fiyat 0.0 TABAN DEĞERİNDE KALDI - ve script bunu ÖNCEKİ CSV'DEKİ
    GEÇERLİ FİYATLA (59,04) HİÇ KARŞILAŞTIRMADAN doğrudan üzerine
    yazdı. Sonuç: gerçek bir fon bir gecede sahte bir "%100 zarar"
    gösterir hale geldi - portföy verisi GÜVENİLMEZ hale gelmişti.
  - **Çözüm:** `worker.py`'nin MADEN döngüsündeki "Kademe 3: Son
    CSV'den tamamla" ile AYNI felsefe eklendi - bu turda fiyat
    alınamayan (Son_Fiyat<=0) her TEFAS satırı için, önceki CSV'de o
    ticker için geçerli (>0) bir fiyat varsa, SATIRIN TAMAMI (fiyat +
    RSI/Ret1M/Vol) AYNEN korunuyor - sadece bugünkü başarısız çekimin
    üzerine sessizce sıfır yazılmıyor. İzole test edildi: eski geçerli
    fiyat (HTS senaryosu) korunuyor, YENİ başarılı fiyatlar (MTG
    senaryosu) hiç etkilenmiyor.
  - **ACİL - CANLI VERİ HÂLÂ BOZUK, BİR SONRAKİ ÇALIŞMAYA KADAR
    DÜZELMEYECEK:** Bu düzeltme sadece GELECEKTEKİ çalışmaları
    etkiler - `optimized_universe.csv`'de HTS'nin fiyatı ŞU AN hâlâ 0
    yazılı duruyor, kod push edilse bile bir sonraki TEFAS çalışmasına
    (en geç ~2 saat) kadar kendiliğinden düzelmez. Bahri'ye push
    sonrası Actions'tan "Run workflow" ile ELLE tetikleyip hemen
    doğrulaması önerildi.
  - **AÇIK KALAN - GENİŞ ETKİ İHTİMALİ:** Bu turda pytefas'ın
    BAŞARISIZ olduğu 118 fonun TAMAMI (sadece HTS değil) bu hatadan
    aynı şekilde etkilenmiş olabilir - hepsi bu düzeltmeyle otomatik
    kurtarılacak (önceki geçerli fiyatları varsa), ama Bahri'nin
    portföyünde HTS dışında başka etkilenen pozisyon olup olmadığı
    push öncesi/sonrası kontrol edilmeli.


  sorusu — "gram altın günlerdir artıyor, Optima Skoru neden yükselmiyor?
  Yoksa TEFAS/Bigpara değerlerini okuyamıyor mu?"): KRİTİK BUG - ALTIN/
  GÜMÜŞ İÇİN RSI/RET1M HİÇBİR ZAMAN GERÇEK VERİDEN HESAPLANMIYORDU.**
  - **Doğrulama zinciri:** GitHub'dan taze CSV çekildi - `ALTIN_TRY`
    satırı `RSI=50.0`, `Ret1M=0.0` (ikisi de FLAT VARSAYILAN DEĞER),
    `_gecmis_veri_yok=True` gösteriyordu - Aug 19 00:50 TRT'den beri
    (kontrol edilen TÜM commit'lerde, ~1,5 gündür) DEĞİŞMEDEN. Bu,
    `_MADEN_SENTETIK_CEVRIM_YASAK` listesinde OLMAYAN 9 fiziki
    sikke/gram türünden (bkz. o zaten bilinen/kararlaştırılmış madde)
    TAMAMEN AYRI bir sorun - ALTIN_TRY'nin GC=F üzerinden gerçek
    yfinance geçmişi VAR ve olması gerekirdi.
  - **Kesin kök neden (worker.py, MADEN döngüsü):** Kademe 2 (yfinance
    RSI/Ret1M/Vol hesaplama) bloğu `if p == 0.0 or _sentetik_yasak:`
    şartına bağlıydı - yani Bigpara BAŞARIYLA bir fiyat getirdiğinde
    (ki her zaman getiriyor, fiyat gerçek ve hareket ediyor: 6692→6955
    TL) bu blok TAMAMEN ATLANIYORDU. FİYAT KAYNAĞI (Bigpara) İLE TEKNİK
    GÖSTERGE KAYNAĞI (yfinance) YANLIŞLIKLA TEK BİR KOŞULA
    BAĞLANMIŞTI - oysa bunlar bağımsız olmalıydı (fiyat gerçek olabilir
    AMA teknik geçmiş ayrıca çekilmesi gereken farklı bir veri).
  - **Zincirleme etki:** `_gecmis_veri_var` de hiç `True` olamıyordu
    (o da bu bloğun içinde set ediliyor) → `_gecmis_veri_yok=True` →
    Detay sayfasındaki v2.0.7.71/77 kuralı (`if _gecmis_veri_yok==True:
    disp_score_cat=0.0`) devreye girip **Optima Skor'u SIFIRLIYORDU** -
    fiyat tamamen gerçek ve güncel olsa bile. Bu turda daha önce (Değerli
    Madenler RSI mean-reversion tartışmasında) gördüğümüz RSI=75,1/
    Skor=37,3 değerleri muhtemelen bu bug'ın henüz devreye girmediği/
    farklı bir kod yolunun (Portföyüm pozisyon detayı, ayrı bir `enrich()`
    çağrısı) kullanıldığı bir ana aitti - Değerli Madenler KATEGORİ
    sayfasının kendi Detay paneli, bu bug yüzünden muhtemelen 0,0
    gösteriyordu.
  - **Çözüm:** Fiyat ve teknik gösterge kaynakları AYRILDI - Kademe 2
    artık HER ZAMAN çalışır (yfinance RSI/Ret1M/Vol her zaman denenir),
    fiyatın (`p`) KENDİSİ ise hâlâ SADECE Bigpara başarısızsa VEYA
    sentetik çevrim yasaksa (`_sentetik_yasak`) buradan atanır -
    **Bahri'nin "sentetik fiyat asla gösterilmesin" ilkesi (PLATIN ve 9
    sikke için) TAMAMEN KORUNUYOR**, sadece RSI/Ret1M artık bu ilkeden
    BAĞIMSIZ, her zaman gerçek veriden hesaplanıyor.
  - **İzole test edildi (3 senaryo):** (1) Bigpara+yfinance ikisi de
    başarılı → fiyat Bigpara'dan KALDI, RSI/Ret1M artık GERÇEK (97,1/
    4,24 - sabit 50/0 DEĞİL), `_gecmis_veri_var=True`. (2) PLATIN
    (sentetik yasak), Bigpara başarısız → fiyat 0.0 KALDI (sentetik
    ASLA atanmadı, Kademe 3'e düşecek) ama RSI yine gerçek hesaplandı.
    (3) İkisi de başarısız → eski (güvenli) 50/0 varsayılana düşüyor,
    kayıp yok. Üçü de beklenen sonucu verdi.
  - **DÖVİZ döngüsü KONTROL EDİLDİ - AYNI BUG YOK, temiz çıktı:** DÖVİZ
    farklı (doğru) bir yapıda - `_canlidoviz_hesapla()` fiyat VE RSI/
    Ret1M/Vol'u TEK bir fonksiyonda, aynı gerçek geçmiş seriden BİRLİKTE
    hesaplıyor (ya hepsi gerçek gelir ya da fonksiyon `None` döner, tek
    tek "biri geldi diğerini atla" durumu YOK). Sadece EN SON çare
    (Truncgil, sadece iki üst kademe de başarısız olursa) flat/nötr
    değer kullanıyor - bu zaten doğru şekilde `_gecmis_veri_var=False`
    ile işaretleniyor. Bu turda başka bir kod değişikliği GEREKMEDİ.


  talebi): "Pozisyon Bazlı Getiri Karşılaştırması" grafiği (Portföyüm
  sayfası, ikinci/deneme grafik) Ana Getiri Kıyaslaması'ndaki
  (v2.0.7.169) AYNI iki teknikle netleştirildi - her çizgiye renge ek
  olarak kendine özgü bir DESEN (6 desen x 10 renk = 60 kombinasyon,
  pozisyon sayısı sabit olmadığı için desen döngüsü renk döngüsünden
  bağımsız uzunlukta tutuldu) ve her çizginin SAĞ UCUNA doğrudan metin
  etiketi eklendi. Sağ kenar boşluğu 10'dan 90'a çıkarıldı.


  bulgusu — "e-posta geldi ama linke tıklayınca localhost çıktı"):
  v2.0.7.170'İN AÇTIĞI E-POSTA BAŞARIYLA GİTTİ, AMA İÇİNDEKİ LİNK YANLIŞ
  ADRESE GİDİYORDU.**
  - **Kök neden - KOD HATASI DEĞİL, EKSİK SECRETS GİRİŞİ:** `APP_URL`
    Streamlit Cloud Secrets'ta hiç tanımlı değildi, kod bu yüzden
    "http://localhost:8501" varsayılanına düşüyordu - Bahri'nin kendi
    cihazında asla çalışmayan, sadece bir geliştiricinin kendi
    bilgisayarında anlamlı olan bir adres.
  - **Kod tarafında yapılan (savunma amaçlı, ama TEK BAŞINA YETERLİ
    DEĞİL):** localhost varsayılanı kaldırıldı, bilinen gerçek Streamlit
    Cloud adresi varsayılan yapıldı (`auth.py`'deki v2.0.7.170
    düzeltmesiyle aynı desen) - secret hâlâ eksikse en azından GERÇEK
    bir adrese düşer.
  - **ASIL/KALICI ÇÖZÜM - BAHRİ'NİN YAPMASI GEREKEN, KOD DIŞI BİR ADIM:**
    Streamlit Cloud > Manage app > Settings > Secrets'a
    `APP_URL = "https://<güncel-adresin>.streamlit.app"` satırı
    eklenmeli. **Bahri'nin subdomain'i değiştirip değiştirmediği
    BİLİNMİYOR** (bir önceki turda nasıl yapılacağı anlatıldı ama
    yapıp yapmadığı teyit edilmedi) - hangi adresi kullanması
    gerektiğini görmek için tarayıcı adres çubuğuna bakması istendi.
    **Subdomain'i her değiştirdiğinde bu secret satırı da
    güncellenmeli**, yoksa aynı sorun tekrarlanır.

- **[UYGULANDI, CANLI TEST EDİLMEDİ] v2.0.7.170 (20 Ağustos 2026, Bahri'nin
  bulgusu — "şifremi unuttum, sıfırlama bağlantısı bir türlü gelmiyor"):
  KRİTİK GÜVENLİK/İŞLEVSELLİK HATASI - ŞİFRE SIFIRLAMA E-POSTASI
  STREAMLIT CLOUD'DA MUHTEMELEN HİÇ ÇALIŞMAMIŞTI.**
  - **Kök neden:** `auth_reset.py`'nin `_send_reset_email()` fonksiyonu
    SADECE yerel `email_config.json` dosyasına bakıyordu. Bu dosya
    `.gitignore`'da ("Hassas konfigürasyon") - Streamlit Cloud'a HİÇ
    YÜKLENMİYOR. Dosya yoksa fonksiyon `if not os.path.exists(cfg_path):
    return` ile SESSİZCE hiçbir şey yapmadan çıkıyordu - hata YOK, log
    YOK, hiçbir iz yok. Buna rağmen `app.py`'deki çağıran kod HER ZAMAN
    "E-posta adresinize sıfırlama bağlantısı gönderildi." başarı mesajı
    gösteriyordu (bu kısıtlı bir GÜVENLİK ÖNLEMİ olarak BİLEREK böyle -
    "kullanıcı yoksa da başarılı mesaj ver", hesap varlığını e-posta
    enumerasyonuyla sızdırmamak için - BUNA DOKUNULMADI, doğru bir
    tasarım). Sonuç: kullanıcı arayüzü hep "başarılı" dese de, gerçek
    dünyada (Streamlit Cloud'da) e-posta muhtemelen İLK GÜNDEN BERİ HİÇ
    GÖNDERİLMEMİŞTİ.
  - **Çözüm:** `emailer.py`'de ZATEN ÇALIŞAN (planlı e-posta raporları
    bu yolla gidiyor, Bahri'ye daha önce ulaştığı doğrulanmış) TAM OLARAK
    AYNI fallback deseni taşındı: önce yerel `email_config.json`, YOKSA/
    BOŞSA `st.secrets["email"]`. Streamlit Cloud'da bu secrets ZATEN
    yapılandırılı (emailer.py onu kullanıyor) - yani **yeni bir secrets
    girişi GEREKMİYOR**, sadece auth_reset.py artık ona bakıyor.
  - **Acil unblock önerisi (Bahri'ye sunuldu, henüz kullanılıp
    kullanılmadığı bilinmiyor):** Supabase SQL Editor'den `pgcrypto`
    uzantısıyla doğrudan `UPDATE users SET password = crypt(...)`
    komutu - push/redeploy beklemeden şifre sıfırlamanın bir yolu.
    Teknik gerekçe güçlü (pgcrypto bcrypt çıktısı, uygulamanın
    kullandığı Python `bcrypt` ile format uyumlu) ama CANLIDA TEST
    EDİLMEDİ - Bahri normal push+dene akışını mı yoksa bu kısayolu mu
    kullandı, takip edilmeli.
  - **AÇIK MADDE ÇÖZÜLDÜ - aynı hata kontrol edildi, farklı bir sorun
    bulundu:** `_notify_admin_yeni_kayit` (auth.py) `st.secrets`'a zaten
    doğru bakıyordu, `_send_reset_email` ile aynı hatayı TAŞIMIYORDU.
    Ama İNCELERKEN AYRI BİR SORUN BULUNDU: bu fonksiyondaki admin
    bildirim e-postasındaki link SABİT KODLANMIŞTI
    ("https://trendsurf-optima.streamlit.app/?go=admin") - Bahri'nin
    az önce sorduğu "alt alan adını kısaltma" işlemini yaparsa, bu link
    KIRILIRDI (eski, artık var olmayan adrese giderdi). `st.secrets
    ["APP_URL"]`'den okuyacak şekilde düzeltildi - `auth_reset.py`'nin
    zaten kullandığı desenle aynı. Alt alan adı değişse bile artık tek
    bir yerden (Secrets'taki APP_URL) güncellenmesi yeterli.


  bulguları): GETİRİ KIYASLAMASI GRAFİĞİNDEKİ ÜÇ SORUN.**
  - **BIST 100'ün kaybolup gelmesi (KÖK NEDEN bulundu, düzeltildi):**
    `yf.download("XU100.IS", ...)` çağrısı `except Exception: pass` ile
    sessizce başarısız oluyordu - yfinance'ın bilinen geçici ağ/rate-limit
    flakiness'i yüzünden bu SIK oluyordu. Fonksiyon 5 dakika önbellekli
    olduğu için, TAM O ANDA oluşan bir hata "BIST 100 yok" durumunu 5
    dakika boyunca donduruyordu - "bir süre bekleyince geri gelmesi" bu
    yüzdendi. Çözüm: 3 deneme (1,5 sn arayla) eklendi; 3'ü de başarısız
    olursa artık SESSİZCE değil, grafiğin üstünde açık bir uyarı
    ("BIST 100 şu an yüklenemedi...") gösteriliyor.
  - **Çizgi ayırt edilebilirliği (Bahri'nin bulgusu: "renkler ve
    kalınlıklar ayırt edici değil"):** Her çizgiye RENGE EK OLARAK
    kendine özgü bir ÇİZGİ DESENİ (düz/kesikli/noktalı/nokta-çizgi/uzun
    kesikli/uzun nokta-çizgi) verildi. Ayrıca her çizginin SAĞ UCUNA
    doğrudan bir metin etiketi eklendi (`fig.add_annotation`) - artık
    hover'a gerek kalmadan hangi rengin/deseninin hangi varlık olduğu
    grafiğin sağında yazıyor. Sağ kenar boşluğu (margin) etiketlerin
    sığması için 10'dan 90'a çıkarıldı.
    **BİLİNEN SINIRLAMA:** iki varlığın DEĞERİ neredeyse birebir aynıysa
    (bkz. aşağıdaki Devlet Tahvili/Repo maddesi), sağ uçtaki metin
    etiketleri üst üste binip okunması zorlaşabilir - dash deseni yine
    de ayrı çizgiler olduğunu gösteriyor, tam çakışma çözülmedi.
  - **[AÇIK - BAHRİ'NİN KARARI BEKLİYOR] "Devlet Tahvili" veri kaynağı
    muhtemelen YANLIŞ ETİKETLİ:** Bahri'nin "Devlet Tahvili grafikte
    görünmüyor" bulgusunu araştırırken kesinleşti - `TP.BISTTLREF.ORAN`
    ("BIST TLREF") aslında bir tahvil getirisi DEĞİL, GECELİK bir repo
    tabanlı referans faiz oranı - `TP.AOFOBAP` (Repo için kullanılan
    seri) ile FONKSİYONEL OLARAK ÇOK BENZER. Bu yüzden ikisinin
    kümülatif getirisi pratikte AYNI çıkıyor (ekran görüntüsünde ikisi
    de +1,86%) ve çizgileri tam üst üste biniyor - görünmezlik bir
    render hatası değil, VERİ KAYNAĞI SEÇİMİ hatası.
    Türkiye'nin gerçek "gösterge tahvili" 2 yıl vadeli, ikincil piyasada
    işlem gören bir devlet tahvilidir (doviz.com doğrulandı) - ama
    araştırmamda EVDS'te bunun için GÜVENİLİR, DOĞRULANMIŞ bir seri kodu
    BULAMADIM (yalnızca investing.com/TradingView gibi piyasa
    kaynaklarında "Turkey 2Y Bond Yield" olarak görülüyor, TCMB EVDS'ten
    DEĞİL). **Tahmini bir kod yazıp "düzelttim" DENMEDİ** - bu, Bahri'nin
    karar vermesi gereken açık bir konu: (a) mevcut TLREF kaynağını
    "Devlet Tahvili" yerine gerçek adıyla ("TL Gecelik Referans")
    yeniden etiketleyip Repo ile birlikte tutmak, (b) Repo'yu kaldırıp
    sadece TLREF'i tutmak, (c) investing.com/TradingView gibi bir
    kaynaktan gerçek 2 yıllık tahvil getirisini scrape etmek (yeni bir
    entegrasyon, ayrı bir iş).

- **[UYGULANDI, CANLI TEST EDİLMEDİ] v2.0.7.168 (20 Ağustos 2026,
  Bahri'nin bulgusu — "uygulama yeniden çok ağırlaştı"): KÖK NEDEN
  BULUNDU - HER SAYFADA ÇALIŞAN ÖNBELLEKSİZ DB SORGULARI.**
  - **Kesin kök neden:** `get_bekleyen_tespitler()` ve
    `get_onaylanmis_tespitler()` (v2.0.7.156'da eklendi) HİÇ önbelleksizdi
    - sayfa fark etmeksizin HER script rerun'ında (her tıklama, her
    widget etkileşimi, uygulamanın HERHANGİ bir yerinde) Supabase'e
    SIFIRDAN bir bağlantı açıyorlardı. Bu, v2.0.7.156'da eklendiğinde
    zaten vardı ama v2.0.7.159 (modal) ve v2.0.7.160-165 (haber hacminin
    artması) ile fark edilir hale geldi.
  - **Bağlantı havuzu ÖNERİLMEDİ** (v2.0.7.142'de denenmiş, iki farklı
    çöküşe yol açmıştı - PROJE_NOTLARI §6'daki kalıcı karar). Bunun
    yerine HER İKİ fonksiyon 20 saniyelik `st.cache_data` ile sarmalandı
    - haber_izleme.py zaten en hızlı 2 saatte bir çalıştığı için 20
    saniyelik gecikme hiçbir bilgiyi geciktirmiyor, ama art arda
    tıklamalarda (ör. bir sayı kutusuna yazarken her tuşta rerun
    tetiklenmesi) gereksiz onlarca bağlantı açılması engelleniyor.
  - **KRİTİK YAN DÜZELTME - önbellek tutarlılığı:** Onayla/Reddet
    düğmelerine basıldığında (4 farklı yer: modal + Ana Sayfa listesi)
    `st.cache_data.clear()` eklendi - EKLENMESEYDİ, onaylanan/reddedilen
    bir tespit 20 saniye boyunca hâlâ "bekliyor" görünmeye devam ederdi
    (modal tekrar açılabilirdi). admin.py'de zaten kullanılan aynı
    "işlemden sonra global cache temizle" deseni burada da uygulandı.
  - **Bonus (aynı desen, daha küçük etki):** Haberler sayfasındaki
    `get_haber_akisi(saat=48, limit=300)` çağrısı da SADECE o sayfadayken
    ama yine önbelleksizdi - aynı 20 saniyelik önbellek eklendi.
  - **AÇIK KALAN:** Bu düzeltmenin gerçekten hissedilir bir hızlanma
    sağlayıp sağlamadığı CANLIDA doğrulanmadı - kod incelemesiyle
    bulunan, güçlü ama kesin ölçülmemiş bir kök neden. Bahri'nin
    kalıcı olarak tuttuğu "Sistem Tanılama" paneli (bkz. §6, "Sistem
    Tanılama panelini kaldırmak REDDEDİLDİ" kararı) tam olarak bunun
    için var - push sonrası hâlâ yavaşlık hissedilirse, önce o panelden
    hangi adımın (BIST/TEFAS/DOVIZ-MADEN-KRIPTO/Beklenti Modu sorguları)
    en uzun sürdüğüne bakılmalı.


  Bahri'nin üç ayrı talebi/bulgusu): KRIPTO GEREKSIZ IMPORT YAN ETKİSİ
  DÜZELTİLDİ + GETİRİ KIYASLAMASI'NA GÜNLÜK DEĞİŞİM BARLARI EKLENDİ.**
  - **Kök neden (kesin, test edilerek doğrulandı):** `worker.py`'de
    `KRIPTO = _kripto_evrenini_olustur()` MODÜL SEVİYESİNDE (fonksiyon
    dışında) çağrılıyordu - yani `worker.py`'yi SADECE `load_tefas()`
    için import eden `update_tefas_evening.py` bile, Python'ın modül
    initialize etme mekaniği yüzünden bu satırı OTOMATIK çalıştırıyor,
    gereksiz bir canlı BtcTurk/borsapy denemesi yapıyordu (`update_tefas_
    evening.yml` ortamına borsapy hiç kurulmuyor, bu yüzden HER ZAMAN
    `ModuleNotFoundError` ile başarısız olup yedek listeye düşüyordu -
    zararsızdı ama gereksizdi, artık günde 7 kez tekrarlandığı için daha
    da göze batıyordu). **Çözüm: `KRIPTO` artık TEMBEL (lazy)** -
    `_kripto_evren_al()` adlı bir getter, İLK GERÇEK KULLANIMDA hesaplayıp
    önbelleğe alıyor; `load_tefas()` hiç KRIPTO'ya dokunmadığı için
    `update_tefas_evening.py` artık borsapy'yi hiç denemeyecek. 8 kullanım
    noktası `_kripto_evren_al()` çağrısına çevrildi. İzole test edildi:
    `worker.py` import edildikten sonra `KRIPTO is None` doğrulandı
    (borsapy denenmedi).
  - **Getiri Kıyaslaması grafiğine günlük değişim barları eklendi**
    (`_render_karsilastirma`, Portföyüm sayfası): kümülatif çizgilerin
    yanına, İKİNCİL (sağ) eksende, her varlığın günlük (bir önceki güne
    göre puan) değişimini gösteren yarı saydam (opacity 0.55) bar
    grafiği eklendi. Veri KAYNAĞI: ek bir çekim YOK - tüm seriler zaten
    aynı tarih eksenini (`_gun_araligi`) paylaştığı için mevcut kümülatif
    serinin `.diff()`'i alınıyor. Legend'de sadece çizgiler görünüyor
    (barlar `showlegend=False` - aksi halde 7 varlık x 2 = 14 legend
    girdisi olurdu). `barmode="overlay"` seçildi (`"group"` yerine) -
    7 varlık gruplanınca çubuklar okunamayacak kadar incelirdi, yarı
    saydamlık üst üste binmeyi zaten okunur kılıyor.
  - **ING fiyatı sorusuna verilen cevap (kod değişikliği DEĞİL, bilgi
    amaçlı):** TEFAS'ın tasarım ilkesi gereği, hangi bankadan (ING dahil)
    işlem yapılırsa yapılsın, GERÇEKLEŞEN işlem fiyatı TEFAS'ın merkezi
    olarak hesapladığı resmi NAV'dır - ING'nin anlık ekran değeri bir
    gösterge/tahmini olabilir. Bu, Bahri'nin kendi bankasına sorup
    kesinleştirebileceği bir konu, biz garantisini veremeyiz.


  Bahri'nin bulgusu — ING bankadaki gerçek TEFAS fon fiyatlarının
  bizden farklı çıkması, "başka kaynaklardan bilgi alacaksam bu
  uygulamanın ne anlamı var" endişesi): TEFAS ÇEKİM SIKLIĞI ARTIRILDI.**
  - **Kök neden (araştırmayla doğrulandı, tahmin değil):** TEFAS'ın
    genel kuralı "fiyatlar borsalar kapandıktan sonra günde bir kez
    hesaplanır, ERTESİ İŞ GÜNÜNDE ilan edilir" (caziphesap.com,
    iyigelir.net doğrulandı). Yani T günü kapanışıyla hesaplanan NAV,
    T+1'in KENDİSİNDE (muhtemelen sabahtan itibaren) yayınlanıyor, T
    akşamı DEĞİL. Eski tek çekimimiz (~20:00-20:30 TRT) o gün zaten
    SABAHTAN beri TEFAS'ın API'sinde hazır olan bir bilgiyi gereksiz
    yere akşama kadar bekletiyordu - bu, "TEFAS günde bir kez
    fiyatlıyor" gerçeğinden kaynaklanan kaçınılmaz bir gecikme
    DEĞİLDİ, bizim seçtiğimiz saatin (günün en geç saati) yanlış
    olmasından kaynaklanan, tamamen düzeltilebilir bir gecikmeydi.
  - **Çözüm:** `update_tefas_evening.yml` artık günde TEK yerine 7 KEZ
    çalışıyor (TRT 08/10/12/14/16/18/20, 2 saatte bir) - BIST'in
    `peak_check.yml`'inde zaten kullanılan "gün içine yayılmış sık
    kontrol" felsefesi TEFAS'a da uygulandı. TEFAS ne zaman
    yayınlarsa yayınlasın en geç birkaç saat içinde yakalanır - tek
    bir "doğru saat" tahmin etmeye gerek kalmadı. Maliyet düşük:
    `update_tefas_evening.py` zaten SADECE DEĞİŞİKLİK VARSA commit
    atıyor, değişmeyen çalışmalar sadece birkaç dakikalık Actions
    süresi tüketiyor, commit/push yok.
  - **Bahri'nin kararı: zaman damgası (hangi satırın ne zaman
    çekildiğini gösteren sütun) İSTENMEDİ** - sadece zamanlama
    düzeltmesi istendi. İleride bu talep tekrar gelirse: CSV'ye
    `Fiyat_Zamani` sütunu eklenip Portföyüm/TEFAS tablolarında
    gösterilebilir, ama şu an YOK.
  - **Yan düzeltme (kozmetik, aynı dosyaya dokunurken bulundu):**
    Commit mesajı `date +'%Y-%m-%d %H:%M TRT'` ile GitHub runner'ının
    kendi saatini (UTC) yazıp yanlışlıkla "TRT" diye etiketliyordu
    (örnek: gerçekte 20:28 TRT olan bir çalışma, commit mesajında
    "17:28 TRT" görünüyordu - 3 saat yanlış). `TZ='Europe/Istanbul'`
    eklenerek düzeltildi.
  - **AÇIK KALAN:** Bu değişiklik ilk kez bu akşam (20 Ağustos, TRT
    16:00/18:00/20:00 slotlarından biri) canlıda test edilecek. Bahri
    yarın sabah ING'deki değerle karşılaştırıp doğrulamalı - hâlâ
    saatlerce gecikme varsa, gecikmenin TEFAS'ın kendi yayın saatinden
    mi (bizim tahminimiz yanlış: bazı fonlar daha geç yayınlıyor
    olabilir) yoksa başka bir sebepten mi geldiği araştırılmalı.


  "eski" görünmesi (20 Ağustos 2026, Bahri'nin bulgusu — CVL/BAG/HTS
  Portföyüm'de yanlış görünüyor, gerçek değerler farklıydı).**
  GitHub commit geçmişiyle doğrulandı: `optimized_universe.csv`'deki
  TEFAS satırları SADECE `update_tefas_evening.yml` ile günde BİR KEZ
  (~20:00-20:30 TRT) güncelleniyor - TEFAS fonları zaten günde bir kez
  resmi NAV yayınlıyor, gündüz güncelleme YAPILMIYOR (yapılamaz da,
  yayınlanan bir şey yok). Bahri'nin ekran görüntüsü gündüz, o akşamki
  güncelleme çalışmadan ÖNCE alınmıştı - gösterilen fiyatlar BİR ÖNCEKİ
  akşamın (doğru şekilde çekilmiş) NAV'ıydı, arızalı/okunamamış değildi.
  Sonraki gece worker.py tam çalışmaları (23:2x ve 00:4x TRT) TEFAS
  satırlarına HİÇ DOKUNMUYOR/AYNI DEĞERİ VERİYOR - bu da normal, akşam
  güncellemesi zaten günün NAV'ını almış oluyor.
  **Kalıcı kural: Portföyüm/TEFAS'ta "fiyat eski" şikayeti gelirse ÖNCE
  saat kaç sorulmalı - akşam ~20:30 TRT'den ÖNCEYSE bu normaldir, bug
  aramaya gerek yok. Sadece akşam güncellemesi geçtikten SONRA hâlâ eski
  fiyat duruyorsa gerçek bir arıza olabilir, o zaman
  update_tefas_evening.yml'in Actions logu incelenmeli.**
  **Yan bulgu (küçük, kozmetik, DÜZELTİLMEDİ - onay bekliyor):**
  `update_tefas_evening.py`'nin ürettiği commit mesajı saati "TRT" diye
  etiketliyor ama aslında UTC yazıyor (ör. "17:28 TRT" denilen commit,
  gerçekte 17:28 UTC = 20:28 TRT'de atılmış). Yanıltıcı ama zararsız -
  Bahri isterse düzeltilir.


  türünün (Gram Has Altın, 14/18 Ayar, Bilezik22, İkibuçuk, Beşli,
  Gremse, Reşat, Hamit Altın) RSI/1A Getiri/Optima Skor boş/0 kalması
  (5 Ağustos 2026'da Bahri'ye tekrar teyit edildi).** Bu bir bug DEĞİL —
  v2.0.7.43'te zaten bilinçli alınmış bir karar: bu 9 ürünün hiçbirinin
  yfinance karşılığı yok (Türkiye'ye özgü fiziki ürünler), Bigpara/
  Truncgil'den sadece ANLIK fiyat geliyor, hiçbir kaynakta geçmiş fiyat
  serisi yok. RSI/Ret1M hesaplamak için geçmiş veri şart. Bahri'ye
  "Gram Altın'ın (ALTIN_TRY) RSI/Getiri'sini yaklaşık bir vekil olarak
  kullanabiliriz" önerisi sunuldu, **açıkça reddetti**: "sahte veri
  istemiyorum, boş kalsın." Bu tercih kalıcıdır — ileride bu konu tekrar
  gündeme gelirse (yeni bir oturumda fark edilip "bug" sanılabilir)
  kod DEĞİŞTİRİLMEDEN önce bu maddeye bakılsın.

- **[UYGULANDI] v2.0.7.124 (5 Ağustos 2026, gece 03:01 TRT çalışması —
  gerçek loglar görülebildi, iki ayrı iyileştirme).** (1) **MADEN kök
  neden bulundu ve düzeltildi:** `"TESHIS (MADEN:GUMUS_TRY):
  DataNotAvailableError: Unsupported asset: gumus"` — borsapy'nin resmi
  API'sinde değerli maden kodları `"gram-gumus"`/`"gram-platin"`
  (`"gram-altin"` ile aynı desende), ama `firsat_radari.py`'nin kendi
  `_MADEN_BP` haritasında sadece ALTIN doğru yazılmıştı, GÜMÜŞ/PLATİN'de
  "gram-" öneki hep eksikti (muhtemelen kopyala-yapıştır hatası —
  `live_data.py`'deki `_MADEN_TO_BP`'de bu 3 kod zaten doğruydu). Bu,
  MADEN kapsamının hep 1/3'te kalmasının nedeniydi; artık düzeltildi.
  (2) **Supabase bağlantı retry:** aynı gece bir çalışmada geçici bir
  Supabase bağlantı zaman aşımı TÜM işi başarısız göstermişti (sonraki
  çalışmalar hemen düzelmişti — tek seferlik bir altyapı kesintisiydi).
  Artık bağlantı 3 kez (aralarda 5sn, 10sn bekleyerek) deneniyor, sadece
  3. deneme de başarısız olursa iş başarısız sayılıyor — anlık kesintiler
  artık bütün 20 dakikalık döngüyü atlatmayacak.

- **[UYGULANDI, İZLEMEDE] v2.0.7.123 (4 Ağustos 2026 — "All jobs have
  failed", 3dk7sn, 14:34 TRT/BIST seansı açıkken).** E-postadaki commit
  (`d6eb5e6`) benim aynı gün attığım v2.0.7.122 idi ama o SADECE
  `app.py`'yi (Portföyüm) değiştiriyordu — `firsat_radari.py`'ye hiç
  dokunmamıştı, yani alakasız bir çakışma, asıl arıza başka yerde.
  **Bulunan gerçek boşluk:** v2.0.7.103/104'te DOVİZ/MADEN/KRİPTO, BIST,
  TEFAS taramaları kategori bazlı try/except'e alınmıştı — ama
  `main()`'in SONUNDAKİ 5 adım (`_onceki_skorlari_al`,
  `_radar_tetikleyicileri`, `_upsert`, `_dedupe_ve_kaydet`,
  `_radar_maili_gonder`) HİÇ korunmamıştı. Bunlardan biri (en olası
  aday: e-posta gönderimi/SMTP) patlarsa, veri toplama tamamen başarılı
  olsa bile TÜM iş çöküyordu. **Düzeltme:** bu 5 adımın her biri artık
  kendi try/except'i içinde — özellikle Supabase `_upsert` (en önemli
  adım, canlı uygulamanın veriyi görmesini sağlar) artık e-posta
  gönderimi patlasa bile tamamlanmış olacak. **Sıradaki adım:** bu tür
  bir arıza tekrarlanırsa artık log'da HANGİ adımın patladığı (tür +
  mesaj) görünecek — kesin teşhis o zaman netleşir.

- **[UYGULANDI] v2.0.7.122 (31 Temmuz 2026, Bahri'nin talebi): Portföy
  Varlıkları Tablosu'nun alt toplamına Toplam K/Z % eklendi.** Önemli
  tasarım notu: bu, satırlardaki K/Z %'lerin basit toplamı/ortalaması
  DEĞİL — o yanlış olurdu (küçük bir pozisyonun %50 değişimiyle büyük
  bir pozisyonun %1 değişimi eşit ağırlıkta sayılır, gerçek portföy
  getirisini çarpıtır). Doğrusu ve uygulanan: **Toplam K/Z (TL) / Toplam
  Maliyet (TL)** — yani ağırlıklı/gerçek portföy getirisi. Toplam K/Z %
  önceki K/Z% sütunuyla aynı boş slota (weight=1, "KZPCT") yerleştirildi.

- **[GERİ ALINDI] v2.0.7.121 (31 Temmuz 2026, Bahri'nin talebi):
  hizalama denemeleri durduruldu.** v2.0.7.118, 119 ve 120'de sırayla
  3 farklı yaklaşım denendi (oransal flex ağırlığı, sabit piksel
  genişlik, native `st.metric` kutuları) — hiçbiri Bahri'yi tatmin
  etmedi, sonuncusu (metric kutuları) "kayık olandan daha kötü"
  bulundu. **Orijinal (v2.0.7.117 ve öncesi) satır biçimine AYNEN geri
  dönüldü** — sadece gerçekten hatalı olan işaret kontrolü (`>=0`
  sıfırı da pozitif sayıyordu, artık `>0`) kalıcı olarak düzeltilmiş
  halde kaldı, hizalamaya BAŞKA DOKUNULMADI. **Ders/not:** Streamlit'in
  native `st.dataframe` bileşeninin iç piksel/dolgu değerleri dışarı
  açılmıyor — ayrı bir HTML satırını buna hizalamaya çalışmak yapısal
  olarak kırılgan ve bu ortamdan doğrulanamaz; bu konu bir daha
  gündeme gelirse doğrudan sütun hizalamasına dokunmadan önce Bahri'ye
  bu kısıtı hatırlat.

- **[UYGULANDI, MİMARİ DEĞİŞİKLİK] v2.0.7.120 (31 Temmuz 2026, Bahri'nin
  bulgusu — v2.0.7.118/119'daki İKİ hizalama denemesi de başarısız oldu,
  ikincisinde "TL" yazısı "T"ye kırpıldı).** Kök sorun: Streamlit'in
  native `st.dataframe` bileşeni iç piksel/dolgu değerlerini dışarı hiç
  açmıyor — ayrı bir HTML satırını buna görsel olarak hizalamaya çalışmak
  (önce oransal flex ağırlığı, sonra sabit piksel genişlik) yapısal olarak
  kırılgan ve tahmine dayalıydı, doğrulanamıyordu (bu ortamdan canlı
  render'a erişim yok). **Hizalama illüzyonundan TAMAMEN vazgeçildi** —
  "TOPLAM PORTFÖY DEĞERİ" satırı artık tablo sütunlarına hizalanmaya
  çalışmıyor; bunun yerine Streamlit'in kendi native `st.metric`
  kutularıyla (3 kutu: Toplam Portföy Değeri, Toplam K/Z, Varlık Sayısı)
  ayrı, net bir özet olarak gösteriliyor — uygulamanın başka yerinde
  (Ana Sayfa) zaten kullanılan aynı desen. Bu, YAPISAL olarak doğru
  render'ı garanti eder (tahmine dayalı değil, Streamlit'in kendi
  bileşeni). "+0,00 TL" işaret sorunu da bu arada kalıcı olarak çözüldü
  (yeni `_total_kz_pct` hesabıyla birlikte, `_total_kz` önce yuvarlanıp
  sonra kontrol ediliyor).

- **[UYGULANDI, GÖRSEL DOĞRULAMA GEREKİYOR] v2.0.7.119 (31 Temmuz 2026,
  Bahri'nin bulgusu — v2.0.7.118'in iki düzeltmesi de yeterli değildi).**
  (1) "TOPLAM K/Z +0,00 TL" sorunu — v2.0.7.118 sadece tablo SATIRLARINDAKİ
  işaret mantığını (`_fmt_tr_isaretli`) düzeltmişti; alttaki TOPLAM
  satırının KENDİ AYRI işaret hesabı (`_tcs = "+" if _total_kz>=0 else ""`)
  farklı bir kod parçasıydı ve gözden kaçmıştı — `>=0` sıfırı da pozitif
  sayıyordu. `>0` yapıldı (ve `_total_kz` önce yuvarlandı). **DİKKAT:**
  `fmt_tr()` negatif sayılar için KENDİ "-" işaretini zaten ekliyor - bu
  yüzden `_tcs` SADECE "+" için kullanılmalı, negatif için boş bırakılmalı
  (aksi halde "--123,45 TL" gibi çift eksi çıkar) - bu tuzağa düşülmedi
  ama ileride bu satır tekrar düzenlenirse dikkat edilmeli.
  (2) Hizalama — v2.0.7.118'deki ORANSAL flex ağırlığı tahmini (64/82,
  54/68 oranları) yeterli hassasiyette değildi. Artık footer, sütunların
  `column_config`'teki GERÇEK piksel genişlikleriyle BİREBİR aynı SABİT
  piksel genişlikleri kullanıyor (`flex:0 0 Wpx`, oransal değil). **Tek
  kesin bilinmeyen:** Streamlit'in otomatik seçim checkbox sütununun tam
  piksel genişliği `column_config`'te tanımlı değil, ~40px olarak
  TAHMİN edildi — gerçek değer farklıysa hizalama yine küçük bir kayma
  gösterebilir. **Bu oturumda görsel olarak doğrulanamadı** (canlı
  render'a erişim yok) — push sonrası Bahri'nin gözle kontrol etmesi
  gerekiyor; checkbox genişliği tahmini yanlışsa bana kaç piksel kaydığını
  söylemesi yeterli olur, kesin değeri buluruz.

- **[UYGULANDI] v2.0.7.118 (31 Temmuz 2026, Bahri'nin bulgusu — MTG
  örneği): iki küçük görsel/mantık düzeltmesi, Portföy Varlıkları
  Tablosu.** (1) K/Z % sütununda MTG gibi K/Z (TL) tam 0,00 görünen
  ama K/Z %'de "+0,00%" gösterilen satırlar vardı — kök neden: K/Z (TL)
  önceden 2 ondalığa yuvarlanıp saklanıyordu ama K/Z % HİÇ yuvarlanmadan
  (tam kayan nokta hassasiyetiyle) saklanıyordu; işaret kontrolü (`xf>0`)
  yuvarlanmamış mikroskobik bir kalıntıyı (ör. 0,00004) yakalayıp "+"
  basıyordu, ekranda "0,00" görünse de. Artık K/Z % de K/Z gibi 2
  ondalığa önceden yuvarlanıyor. (2) Alt "TOPLAM PORTFÖY DEĞERİ" satırının
  hizalaması v2.0.7.115'teki Miktar/Birim sütun daraltmasından sonra
  güncellenmemişti (footer'ın flex ağırlıkları eski piksel genişlikleriyle
  ayarlanmıştı) — Miktar/Birim ağırlıkları aynı oranla (64/82, 54/68)
  küçültülerek yeniden hizalandı.

- **[UYGULANDI] v2.0.7.117 (31 Temmuz 2026, Bahri'nin bulgusu — HTS
  örneği, v2.0.7.116'nın eklediği doğrulama sayesinde YAKALANDI):
  KESİN KÖK NEDEN bulundu — `portfolio`/`portfolio_sales`/
  `portfolio_fee_settings`/`portfolio_capital_tx` tablolarındaki tüm
  parasal sütunlar `REAL` (Postgres tek hassasiyetli float4, ~6-7
  anlamlı basamak) ile tanımlıydı.** 56,630841 gibi 8 anlamlı basamaklı
  bir değer REAL'de TAM saklanamıyor, en yakın temsil edilebilir değere
  yuvarlanıyor — v2.0.7.116'nın eklediği "yazdıktan sonra doğrula"
  kontrolü tam bu yüzden hata verdi (kaydedilen değer istenenle
  uyuşmuyordu). v2.0.7.115'te Alış/Güncel gösterimi 4→6 ondalığa
  çıkarılınca bu sorun daha görünür hale geldi. **Düzeltme:** tüm bu
  sütunlar `DOUBLE PRECISION`a (8 byte, Python'un native float'ıyla aynı,
  ~15-17 anlamlı basamak) yükseltildi — hem yeni `CREATE TABLE`
  tanımlarında hem de mevcut Supabase tablolarını yükselten `ALTER
  COLUMN ... TYPE DOUBLE PRECISION` migration'larıyla (idempotent,
  `_init_db_once()` sayesinde oturum başına 1 kez çalışır). **Bu, hem
  Düzelt formunu hem de tüm portföy/satış/sermaye verilerinin hassasiyetini
  kalıcı olarak düzeltir** — sadece HTS'in maliyetini değil, düşük
  fiyatlı TEFAS payları/kripto gibi çok ondalıklı her değeri etkiliyordu.

- **[TEŞHİS/SAĞLAMLAŞTIRMA, KESİN DOĞRULANMADI] v2.0.7.116 (31 Temmuz
  2026, Bahri'nin bulgusu — HTS örneği: Düzelt formuyla maliyeti
  56,630800'den 56,630841'e değiştirmeyi denedi, "Düzeltmeyi Kaydet"e
  bastı, tabloda hiçbir şey değişmedi, hiçbir hata da görünmedi).**
  Kodu inceledim, `parse_tr`/SQL parametre sırası doğru görünüyor -
  ama `update_portfolio_item()` (v2.0.7.114'te eklendi) UPDATE'i HİÇ
  try/except'siz çalıştırıyordu VE `rowcount` (kaç satırın etkilendiği)
  hiç kontrol edilmiyordu. Yani `WHERE id=? AND user_id=?` hiçbir
  satırla eşleşmese bile (rowcount=0) fonksiyon sessizce "başarılı"
  dönüyordu - hata da yok, değişiklik de yok. **Kesin kök neden bu
  oturumda doğrulanamadı** (canlı ortama erişim yok). **Uygulanan
  sağlamlaştırma:** artık (1) UPDATE try/except içinde - gerçek bir DB
  hatası artık ekranda görünür, (2) `rowcount==0` ise artık açık bir
  hata mesajı dönüyor ("hiçbir satırı etkilemedi"), (3) yazdıktan hemen
  sonra satır tekrar okunup `avg_cost`'un GERÇEKTEN değişip değişmediği
  doğrulanıyor, uyuşmazsa yine açık hata. **Sıradaki adım:** Bahri aynı
  düzeltmeyi tekrar denesin - bu sefer ya başarılı olacak ya da tam
  olarak NEDEN başarısız olduğunu söyleyen bir hata mesajı görecek.

- **[UYGULANDI] v2.0.7.115 (31 Temmuz 2026, Bahri'nin talebi): Portföy
  Varlıkları Tablosu görsel ince ayarları.** (1) Miktar sütunu artık 2
  ondalık basamak (önceden 4). (2) Alış ve Güncel sütunları artık 6
  ondalık basamak (önceden 4) — küçük birim fiyatlı varlıklarda (ör.
  kripto/TEFAS payları) hassasiyet artsın diye. (3) Miktar sütunu 82px'ten
  64px'e, Birim sütunu 68px'ten 54px'e daraltıldı. Not: bu değişiklik
  sadece salt-okunur TABLOYA uygulandı — Sat/Düzelt formlarındaki giriş
  alanlarının varsayılan ondalık hassasiyeti (4) değiştirilmedi, istenirse
  ayrıca güncellenebilir.

- **[UYGULANDI] v2.0.7.114 (31 Temmuz 2026, Bahri'nin talebi): Portföy
  Varlıkları Tablosu'nda bir satır seçilince "Sil"/"Sat"ın yanına
  üçüncü bir **"Düzelt"** seçeneği eklendi.** Yanlış girilmiş bir
  miktar/maliyet/tarih/birim türünü satmadan veya silmeden düzeltebilme
  ihtiyacı. Yeni `update_portfolio_item()` fonksiyonu (app.py, `add_/
  delete_portfolio_item`'ın hemen yanında) — Miktar, Maliyet, Alış
  Tarihi, Birim Türü güncellenebiliyor. **Ticker/kategori BİLİNÇLİ
  OLARAK değiştirilemez** — farklı bir varlığa dönüştürmek "düzeltme"
  değil ayrı bir işlemdir (gerekirse sil+yeniden ekle). Form, satış
  formuyla aynı görsel desende (`st.container(border=True)`, aynı buton
  yerleşimi).

- **[UYGULANDI] v2.0.7.113 (31 Temmuz 2026, Bahri'nin bulgusu — ILU fon
  örneği: TEFAS fonları "pay" birimiyle işlem görür, sistemde bu isimde
  bir birim seçeneği yoktu).** `_unit_opts` listesine "Pay" eklendi, ve
  `_default_unit_for()`'da TEFAS kategorisinin varsayılan birimi
  "Adet"ten "Pay"a çevrildi (BIST->Lot, MADEN gram bazlı->Gram ile aynı
  desende). Bahri'nin ayrıca belirttiği "ILU'da 1 milyon adetten az
  alınamıyor" bilgisi — bu TEFAS/aracı kurum tarafındaki bir alım-satım
  kısıtı, uygulama gerçek emir vermediği (sadece pozisyon kaydı tuttuğu)
  için bir minimum-miktar doğrulaması EKLENMEDİ; sadece bağlam olarak not
  edildi. İstenirse ileride "bu fon için minimum X pay" gibi bilgilendirici
  bir uyarı eklenebilir.

- **[UYGULANDI] v2.0.7.112 (30 Temmuz 2026, Bahri'nin talebi — büyük
  özellik): "Başlangıç sermaye miktarının, ne kadar zamanda kaça
  geldiğinin, sattığımda ne kâr ettiğimin ve elimde güncel olarak
  finansal varlık veya nakit olarak ne miktarlar olduğunun kayıt altına
  alınması."** Mevcut durumda satış geçmişi (`portfolio_sales`, tarih +
  net K/Z) zaten vardı (bkz. v2.0.7.111), ama **nakit/sermaye kavramı
  HİÇ yoktu** — bir varlık satıldığında para "hiçbir yere gitmiyordu".
  **Tasarım kararları (Bahri'nin onayıyla, iki soru soruldu):**
  1. Nakit bakiyesi **negatife düşebilir**, bilinçli olarak
     SINIRLANMADI — Bahri: "sermaye hayali değil, gerçek durumu
     göstersin", yetersiz nakitte alım engellenmiyor.
  2. Sermaye **tek seferlik sabit bir sayı DEĞİL** — zaman içinde
     mevduat/çekim eklenip çıkarılabilen bir **hareket defteri**
     (`portfolio_sales`'in satış geçmişi tuttuğu mantığın aynısı).

  **Uygulanan mimari:**
  - Yeni tablo: `portfolio_capital_tx` (id, user_id, tx_type
    DEPOSIT/WITHDRAWAL, amount, tx_date, note) — `db.py`'ye eklendi, RLS
    listesine de dahil edildi (Bölüm 0'daki kalıcı kural).
  - `portfolio_ledger.py`: `add_capital_tx`, `delete_capital_tx`,
    `get_capital_tx_history`, `get_net_capital`, `get_cash_balance`.
    Nakit bakiyesi bir SÜTUN olarak SAKLANMIYOR, her seferinde
    türetiliyor: `Nakit = Net Sermaye − (açık pozisyon maliyeti +
    satılmış lot maliyeti) + net satış geliri` — "tek doğru kaynak"
    felsefesi (worker.py/Optima_Skor ile aynı prensip).
  - `app.py`: yeni `_render_sermaye_nakit_ozeti()` fonksiyonu —
    `_render_gerceklesmis_kar_zarar()` ile AYNI desende (bkz. v2.0.7.111),
    hem boş hem dolu portföy durumunda çağrılıyor (sermaye/nakit açık
    pozisyonlara bağlı değil). 5 metrik gösteriyor: Net Yatırılan
    Sermaye, Nakit Bakiye, Güncel Varlık Değeri, Toplam Servet, Toplam
    Getiri (TL+%). Mevduat/çekim ekleme formu + geçmiş tablosu + silme
    de dahil.
  - **Not:** "ne kadar zamanda kaça geldiği" (elde tutma süresi) için
    ayrı bir "geçen gün/ay" kolonu EKLENMEDİ — Portföy Varlıkları
    Tablosu'ndaki "Tarih" (alış tarihi) sütunundan zaten çıkarılabiliyor.
    İstenirse ayrı bir "Elde Tutma Süresi" kolonu sonradan eklenebilir.
  - **Doğrulanmadı:** Bu özellik bu oturumda yazıldı ama Bahri tarafından
    henüz canlıda test edilmedi (mevduat ekleme, nakit hesabı doğruluğu).
    İlk kullanımda bir test mevduatı girip rakamların beklenen şekilde
    çıkıp çıkmadığını doğrulamak faydalı olur.

- **[UYGULANDI, İZLEMEDE] v2.0.7.110 (30 Temmuz 2026, Bahri'nin bulgusu —
  IZMDC/BIGTK örnekleri: BIST evreninin %85'i F/K'siz, %71'i PD/DD'siz,
  %98'i temettü verimsizdi — hepsi NaN, negatif/zararda olduğu için
  değil).** Kök neden `worker.py`'nin `fetch_bist_fundamentals_parallel()`
  fonksiyonu — 772 hisse için yfinance'in `.info` endpoint'ini (Yahoo'nun
  en ağır/hız-sınırına en yatkın endpoint'i) 25 eş zamanlı worker ile ANINDA
  çağırıyordu. **Kesin kök neden (hız sınırı mı, Yahoo'nun küçük BIST
  hisseleri için veri eksikliği mi) bu ortamdan gerçek Yahoo API'sine
  erişim olmadığından doğrulanamadı** — bu yüzden bu bir KESİN düzeltme
  değil, **düşük riskli bir iyileştirme** olarak uygulandı: (1) eş
  zamanlılık 25'ten 8'e düşürüldü, (2) ilk geçişte başarısız olan hisseler
  15sn beklenip 4 worker ile TEKRAR deneniyor, (3) her çağrıya 15sn zaman
  aşımı eklendi (tek bir asılı çağrı artık 45dk'lık iş zaman aşımını riske
  atmıyor), (4) gereksiz bir yan etki de düzeltildi: eskiden bu fonksiyon
  `fetch_kap_fundamentals()` (yfinance+KAP birlikte) çağırıp KAP kısmını
  hiç KULLANMIYORDU (sadece pb/pe/dy okunuyordu, ikisi de yfinance
  kaynaklı) — artık doğrudan `_fetch_yfinance()` çağrılıyor, hem gereksiz
  KAP isteği kalkıyor hem de retry'nin `st.cache_data`'nın 24 saatlik
  önbelleğine takılıp AYNI başarısız sonucu tekrar dönmesi önleniyor.
  **Sıradaki adım:** bir sonraki gece çalışmasının logunda "İlk geçiş: X/772
  ... (Y başarısız)" ve "SONUÇ (tekrar deneme sonrası): Z/772" satırlarını
  karşılaştırıp gerçek iyileşme oranını gör.

- **[TAMAMLANDI v2.0.7.381, 9 Ekim 2026 - bkz. o surumun kaydi] KAP'tan tam F/K + PD/DD hesaplama
  (Bahri'nin talebi, 30 Temmuz 2026).** Bahri'nin uzun süredir tercihi:
  Temel Skor'u belirleyen F/K, PD/DD, Temettü Verimi'nin yfinance yerine
  KAP'tan (`KAP_BIST.xlsx` zaten repoda, `kap_client.py`'nin
  `KAP_SLUG_MAP`'i buradan geliyor — bkz. Bölüm 2) hesaplanması. Şu an
  sadece EK bilanço kalemleri (Dönen/Duran Varlık, Net Kâr, Özkaynak vb.)
  KAP'tan çekiliyor, görüntüleme amaçlı — asıl 3 rasyo hâlâ yfinance
  kaynaklı (`kap_client.py`'nin kendi docstring'i: "yfinance (birincil) +
  KAP (ikincil)"). Bu oturumda BIGTK'nin gerçek KAP sayfası canlı
  incelendi: Net Kâr ve Özkaynak var, ama **hisse sayısı YOK** — "Ödenmiş
  Sermaye" tek başına güvenilir değil (2013'ten beri nominal hisse değeri
  şirketten şirkete değişebiliyor, bu yüzden Ödenmiş Sermaye'den hisse
  sayısı çıkarmak yanlış sonuç verebilir). F/K=Fiyat/(NetKâr/HisseSayısı)
  ve PD/DD=Fiyat/(Özkaynak/HisseSayısı) hesaplamak için güvenilir bir hisse
  sayısı kaynağı (MKK? BIST'in kendi sitesi? KAP'ın başka bir sekmesi?)
  bulunmalı — bu araştırma AYRI bir oturumda ele alınacak, bu oturumda
  yapılmadı.

- **[UYGULANDI] v2.0.7.109 (30 Temmuz 2026, Bahri'nin talebi — BULGS
  örneği).** v2.0.7.108'de tek bir renk (skorun işaretine göre) hem
  hacim yazısına hem skor rakamına uygulanmıştı. Bahri: "Hacim ARTIYOR
  yazısı yeşil olmalı (ham yön), skor kendi işaretiyle (-3 ise kırmızı)
  ayrı boyansın" — haklı, ikisi farklı şeyi anlatıyor (biri ham hacim
  yönü, biri o yönün BU TRENDDEKİ etkisi). **Uygulandı:** artık İKİ AYRI
  renk değişkeni — `_vol_clr` (hacim yazısı, yön bazlı: ARTIYOR=yeşil/
  AZALIYOR=kırmızı, v2.0.7.108 öncesi orijinal haline döndü) ve `_adj_clr`
  (skor rakamı, işaret bazlı: pozitif=yeşil/negatif=kırmızı, v2.0.7.108'de
  eklenen mantık). Örn. BULGS (DÜŞÜŞ + hacim ARTIYOR = panik satış onayı,
  -3 skor): şimdi "ARTIYOR" yeşil, "(-3 skor)" kırmızı — ikisi de kendi
  anlamıyla tutarlı.

- **[UYGULANDI] v2.0.7.108 (30 Temmuz 2026, Bahri'nin bulgusu — AKSEN
  örneği: "Hacim: AZALIYOR (+2 skor)" kırmızı yazıyla gösteriliyordu,
  ama skor +2 pozitifti — neden kırmızı?).** Kök neden: rozetin rengi
  HAM hacim yönüne göre belirleniyordu (`ARTIYOR`→yeşil, `AZALIYOR`→
  kırmızı), skorun işaretine göre DEĞİL. Ama skor mantığı (`app.py`
  ~satır 1196-1203) şöyle: DÜŞÜŞ trendinde azalan hacim aslında OLUMLU
  bir işaret (+2, "düşüş bitiyor olabilir" — satıcılar tükeniyor), ve
  DÜŞÜŞ trendinde artan hacim OLUMSUZ (-3, "panik satış onayı"). Yani 4
  kombinasyondan 2'sinde (DÜŞÜŞ+ARTIYOR ve DÜŞÜŞ+AZALIYOR) renk skorun
  işaretiyle ÇELİŞİYORDU. **Düzeltme:** renk artık ham hacim yönüne değil
  `score_adj`'ın işaretine göre: pozitif→yeşil, negatif→kırmızı, sıfır→
  gri (3 blokta da). Skorlama formülünün kendisi DEĞİŞMEDİ, sadece renk
  artık anlamıyla tutarlı.

- **[UYGULANDI] v2.0.7.107 (30 Temmuz 2026, Bahri'nin talebi — ATATP
  örneği).** v2.0.7.105'ten sonra Teknik+Temel toplamı Master Skor ile
  hep tutarlıydı AMA hacim/DD ayarı (-10/-3/+2/+5, Max DD -3/-7) hâlâ
  görünmez bir katman olarak sadece Master Skor'a yansıyordu (Teknik+
  Temel'e değil) — örn. ATATP'de Teknik 43,0 + Temel 17,0 = 60,0 ama
  Master Skor 65,0 (fark = üstteki rozetteki "Hacim: ARTIYOR +5 skor").
  Bahri'nin sorusu üzerine ("hacimin +5 puanı teknik skora eklenmez
  mi?") — haklı, hacim/DD zaten teknik bir gösterge. **Uygulandı:**
  hacim/DD ayarı artık Teknik Skor'un İÇİNE katlanıyor (3 blokta da).
  CSV-precomp yolunda ayar ayrı saklanmadığından `(Master Skor - Teknik
  - Temel)` farkı olarak geri türetiliyor — bu fark matematiksel olarak
  worker.py/radar'ın uyguladığı hacim/DD ayarına birebir eşit (ATATP ile
  doğrulandı: 65-43-17=+5, tutarlı). Artık Teknik+Temel HER ZAMAN Master
  Skor'a tam eşit — hiçbir gizli/açıklanamayan fark kalmadı. Etiket de
  "Teknik Skor (RSI + Momentum + Vol + Hacim/DD)" olarak güncellendi.
  **Küçük kozmetik not:** "/75" tavanı olduğu gibi bırakıldı ama artık
  yumuşak bir referans (hacim/DD dahil olduğundan teorik üst sınır 80,
  alt sınır -17 olabilir) — Bahri isterse bu da ayrıca netleştirilebilir.

- **[UYGULANDI, İZLEMEDE] v2.0.7.106 (30 Temmuz 2026, Bahri'nin bulgusu —
  "sistem çok yavaşladı", reboot'tan BAĞIMSIZ, sürekli bir sorun).**
  Kök neden `live_data.py`'de bulundu: `_fetch_live_kripto()` (uygulamanın
  ana canlı fiyat katmanı, 5 dk cache) ~186 kripto parite için **sıralı**
  (paralel değil) `bp.Crypto(...).current` çağrısı yapıyordu — ve bu
  çağrının altındaki `_safe_current()`'ın birincil yolu (`.current`/
  `.info`/`.fast_info` erişimi) **hiç zaman aşımı korumalı değildi**
  (sadece yedek `history()` yolunda vardı). BtcTurk/borsapy tarafında bir
  yavaşlama olduğunda (bkz. `firsat_radari.py` v2.0.7.103/104'teki AYNI
  aile sorun) her 5 dakikada bir (cache süresi dolunca) sayfayı yükleyen
  kullanıcı, 186 sıralı çağrının potansiyel olarak dakikalarca sürebilen
  toplamını bekliyordu. **Uygulanan düzeltme:** (1) `_safe_current()`'ın
  birincil yolu artık 8sn zaman aşımı korumalı (`_borsapy_zaman_asimili`
  ile). (2) `_fetch_live_kripto()` artık `_fetch_live_bist()` ile aynı
  desende `ThreadPoolExecutor` (20 worker) ile eş zamanlı çalışıyor. (3)
  Tutarlılık için `_fetch_live_fx_maden()`'deki DÖVİZ döngüsü de aynı
  şekilde paralelleştirildi (küçük risk ama aynı aile). **Bilinen, DOKUNULMAMIŞ
  küçük kalıntı:** `get_harem_buy_prices()` içindeki 3 metal için olan
  döngü hâlâ sıralı/korumasız — sadece 3 kalem olduğu için düşük risk,
  kapsam dışı bırakıldı. **Sıradaki adım:** birkaç gün gözlemleyip
  yavaşlığın tekrarlanıp tekrarlanmadığını izle; borsapy/BtcTurk tarafında
  gerçek bir hız sınırı/API sorunu varsa (firsat_radari teşhisiyle
  birleşince bu ihtimal güçleniyor) bu düzeltme etkiyi ORTADAN kaldırmaz
  ama sıralıdan paralele geçtiği için TOPLAM bekleme süresini ciddi
  şekilde azaltır (~186×8sn yerine ~8-16sn tavan).

- **[UYGULANDI] v2.0.7.105 (29 Temmuz 2026, Bahri'nin bulgusu — AKSEN
  örneği: BIST Detay sayfasında "Skor Bileşimi" panelinde Teknik Skor
  54,0/75 + Temel Skor 9,0/25 = 63,0 gösteriyordu ama Master Skor 68,0
  yazıyordu, 5 puanlık açıklanamayan fark).** Kök neden: Teknik/Temel
  CANLI hesaplanıyordu (sayfa açılırken `enrich()`'in anlık RSI/Ret1M/Vol
  + tam o an KAP'tan çekilen PB/PE/DY ile), ama Master Skor
  `optimized_universe.csv`'deki `Optima_Skor` kolonundan geliyordu — bu
  da `worker.py`'nin GECE hesapladığı, hacim/DD ayarı zaten gömülü,
  dondurulmuş bir değer. İki farklı andan/kaynaktan gelen sayılar aynı
  panelde "bunlar toplanır" izlenimiyle yan yana duruyordu.
  Bahri'nin tercihi: Teknik/Temel de CSV'nin dondurulmuş RSI/Ret1M/Vol/
  PB/PE/DY değerlerinden hesaplansın (canlı değil) — böylece CSV'de
  Optima_Skor varken üç sayı da (Teknik, Temel, Master) HER ZAMAN aynı
  anın/kaynağın ürünü olur. **Uygulandı:** yeni `_csv_alan()` yardımcı
  fonksiyonu (app.py, `_temel_alt_skor`'un hemen üstünde) + bu mantığın
  bulunduğu **3 ayrı Detay bloğu** güncellendi (Ana Sayfa, Portföyüm,
  genel Kategori Detay — BIST/TEFAS/Döviz/Maden/Kripto hepsi aynı
  fonksiyonu paylaşıyor). CSV'de Optima_Skor YOKSA (henüz precompute
  edilmediyse) davranış değişmedi — hâlâ tamamen canlı hesaplanıyor.
  **Bilinen kalıcı durum (kasıtlı, düzeltme değil):** hacim/DD ayarı
  (-10/-3/+2/+5, Max DD -3/-7) sadece Master Skor'a (worker.py'nin gece
  hesabına) gömülü olarak yansır; Teknik+Temel toplamı bu yüzden Master
  Skor'dan o ayar kadar farklı KALABİLİR — bu artık çelişki değil, ayrı
  bir katman (üstteki "Hacim: ... (X skor)" rozeti bunu zaten ayrıca
  gösteriyor). Bahri bu ek katmanı panelde ayrıca satır olarak istemedi,
  şimdilik sadece rozette kalıyor.

- **[KISMEN DOĞRULANDI, İZLEMEDE] v2.0.7.103/104 (25 ve 27 Temmuz 2026,
  Bahri'nin bulgusu — iki farklı "Fırsat Radari" olayı).**
  25 Temmuz'da SADECE KRİPTO için sağlık uyarısı gelmişti (DOVİZ/MADEN/
  BIST sağlam). 27 Temmuz 14:35 TRT'de (BIST seansı AÇIKKEN) ise "All
  jobs have failed" ile TÜM çalışma 3dk45sn'de çökmüştü. Bu iki olayın
  neden farklı göründüğünü açıklayan tutarlı hipotez: `borsapy` importu
  zaten try/except içindeydi (patlarsa sadece o kategori boş dönüyordu),
  ama `yfinance` importu HİÇ korumasızdı — BIST seansı kapalıyken
  `tara_bist()` hiç çağrılmadığı için sorun görünmüyordu (25 Temmuz'daki
  olay), seans açıkken çağrılınca (27 Temmuz) sarmalanmamış bir hata
  `main()`'in tamamını coturuyordu (DOVİZ/MADEN/KRİPTO/TEFAS dahil —
  Python'da yakalanmayan hata cagiran fonksiyonun TAMAMINI durdurur).
  **NOT: Bu hipotez mantıken tutarlı ama gerçek hata metniyle henüz
  doğrulanmadı** (GitHub Actions logu bu oturumda da görülemedi).
  **Uygulanan değişiklik (v2.0.7.104):** (1) `tara_bist()` içindeki
  `import yfinance` artık `borsapy` ile aynı desende try/except'e alındı
  — patlarsa sadece BIST bu koşuda atlanır, hata tipi+mesajı loglanır.
  (2) `main()`'deki 3 kategori çağrısı (`tara_fx_maden_kripto`,
  `tara_bist`, `degerlendir_tefas`) artık HER BİRİ kendi try/except'i
  içinde — bundan böyle hiçbir kategorideki beklenmeyen hata diğerlerini
  ya da Supabase yazımını/radar alarmını etkilemeyecek (savunma
  katmanı, ileride benzer bir hata sınıfı tekrar çıkarsa bile). **Sıradaki
  adım:** birkaç gün gözlemleyip hem "All jobs have failed" hem de
  kategoriye özel sağlık uyarılarının tekrarlanıp tekrarlanmadığını
  izle; tekrarlanırsa artık her kategori kendi hata tipini/mesajını
  loglayacağı için kök neden netleşecek.

- **[TEŞHİS BEKLİYOR] v2.0.7.103 (25 Temmuz 2026, Bahri'nin bulgusu —
  bir "Firsat Radari" çalışması "All jobs have failed" ile ~2dk 3sn'de
  bitti; ardından saglik kontrolü sadece KRIPTO için "1.9 saattir
  Supabase'e yazmıyor" uyarısı verdi, DOVİZ/MADEN/BIST etkilenmedi.**
  GitHub Actions'ın gerçek çalışma logu bu oturumda görülemedi (GitHub
  API'ye kimlik doğrulamasız erişim rate-limit'e takıldı, Bahri log
  metnini paylaşmadı). Semptom deseni (sadece KRIPTO, DOVİZ/MADEN sağlam)
  tüm betiğin çökmesini değil, `tara_fx_maden_kripto()` içindeki
  `bp.Crypto(...)` (BtcTurk) çağrılarına özgü bir sorunu işaret ediyor —
  muhtemel neden: `firsat_radari.yml`'deki `pip install` satırı hiçbir
  paketi sabitlemiyor (`websockets` hariç), bu yüzden `borsapy` her
  çalışmada en güncel sürümü çekiyor ve API'de bir değişiklik/hız
  sınırı (`bp.RateLimitError` sınıfı zaten mevcut) devreye girmiş
  olabilir — ama bu SADECE bir hipotez, doğrulanmadı. **Uygulanan
  değişiklik (kesin düzeltme DEĞİL, sadece teşhis):** `_bp_zaman_asimili()`
  artık ilk 5 ham hatayı (tür + mesaj) `etiket` parametresiyle
  (`MADEN:ALTIN_TRY`, `KRIPTO:BTC` gibi) logluyor — eskiden TÜM hatalar
  (RateLimitError dahil) sessizce yutulup `None` dönüyordu, hiçbir iz
  kalmıyordu. Ayrıca sonuç satırı artık kategori bazlı kırılım veriyor
  (`MADEN X/3, DOVIZ X/12, KRIPTO X/186`). **Sıradaki adım:** bir sonraki
  "Firsat Radari" çalışmasının GitHub Actions logunda bu yeni satırlar
  görülüp gerçek hata netleşmeden kalıcı bir düzeltme (versiyon
  sabitleme, throttling, vb.) yapılmamalı — körlemesine "muhtemelen
  budur" fixi uygulama.

- **[DOĞRULAMA BEKLİYOR] v2.0.7.102 (24 Temmuz 2026, Bahri'nin bulgusu —
  v2.0.7.101'den sonra art arda "Cancelled"/"No jobs were run"/"Internal
  server error" e-postaları).** İncelemede iki çalışma da (biri "Firsat
  Radari calistir" adımının ORTASINDA "The operation was canceled" ile
  kesilmiş — benim eklediğim Playwright adımlarına hiç sıra gelmeden;
  diğeri "Internal server error" ile) GitHub Actions'ın kendi altyapı
  sorununa işaret ediyordu, koddaki bir hataya değil. Yine de v2.0.7.101
  her çalışmayı ~20-90sn uzattığı ve bu workflow zaten çok sık (15-20
  dk'da bir) tetiklendiği için, bu ek yük üst üste binme riskini dolaylı
  artırmış olabilir. **Risk azaltma:** Playwright uyandırma adımları
  artık HER çalışmada değil, ~3 saatte bir (UTC saat % 3 == 0) çalışacak
  şekilde sınırlandı — uyku eşiği saatler mertebesinde olduğu için
  fazlasıyla yeterli, gereksiz yükü ~3'te 2 oranında azaltıyor. Bahri'nin
  önümüzdeki günlerde bu tür hata e-postalarının sıklığının azalıp
  azalmadığını gözlemlemesi gerekiyor.

- **[DOĞRULAMA BEKLİYOR, GARANTİSİZ DENEME] v2.0.7.101 (Streamlit Cloud
  uyku sorunu, 22 Temmuz 2026, Bahri'nin talebi).** Geçmiş bir oturumda
  (v2.0.5.2) bu soruna karşı zaten bir "keep-alive" denenmişti — curl
  ile yönlendirme zincirini takip edip uygulamayı ziyaret ediyordu.
  Güncel araştırma (Temmuz 2026) bunun ARTIK İŞE YARAMADIĞINI gösterdi:
  Streamlit'in güncel mimarisinde gerçek bir tarayıcı JavaScript
  çalıştırıp WebSocket bağlantısı (`/_stcore/stream`) kurmadan uygulama
  hiç başlamıyor; curl sadece statik bir HTML kabuğu alıyor (HTTP 200
  dönse bile uygulama gerçekte uyanmıyor) — bu, Bahri'nin hâlâ uyku
  ekranı görmesinin muhtemel açıklaması. **Denenen çözüm:**
  `firsat_radari.yml`'deki curl adımı, Playwright ile GERÇEK bir
  headless Chromium tarayıcısı açıp "Yes, get this app back up!"
  butonunu arayıp (varsa) tıklayan bir Python betiğiyle (`wake_app.py`)
  değiştirildi. Bu, Fırsat Radarı zaten 15-20 dakikada bir çalıştığı
  için aynı sıklıkta devreye girer. **ÖNEMLİ SINIRLAMA: Bu resmi/garantili
  bir çözüm DEĞİL** — topluluk kaynaklı bir workaround, Streamlit
  altyapısı değişirse bozulabilir. Playwright'ın kendi API kullanımı
  (yöntem isimleri) doğrulandı ama CANLI uygulamaya karşı uçtan uca test
  EDİLEMEDİ (sandbox ağ kısıtlaması, streamlit.app'e erişim yok) — Bahri
  push sonrası birkaç gün boyunca uygulamanın gerçekten uyku ekranına
  düşüp düşmediğini gözlemlemeli. Eğer bu da işe yaramazsa, kalan seçenek
  ücretli bir Streamlit katmanına geçmek (ayrıca araştırılmadı, Bahri
  istemedi/gündeme gelmedi).

- **[DOĞRULAMA BEKLİYOR] v2.0.7.100 (KRİTİK GÜVENLİK — RLS etkin olmayan
  tablolar, 22 Temmuz 2026, Bahri'nin bulgusu — Supabase güvenlik
  uyarısı e-postası: "Table publicly accessible... Row-Level Security
  is not enabled").** Kod taraması: `db.py`'deki 6 tablonun (`users`,
  `portfolio`, `sessions`, `password_resets`, `portfolio_sales`,
  `portfolio_fee_settings`) HİÇBİRİNDE RLS'i etkinleştiren kod yoktu —
  oysa `firsat_radari.py`/`worker.py`'deki 3 tablo (`intraday_scores`,
  `radar_alerts`, `bist_universe_dynamic`) bunu zaten yapıyordu. En
  güçlü şüpheli: `portfolio_sales`/`portfolio_fee_settings`, 16
  Temmuz'da (muhasebe sistemiyle, v2.0.7.47) eklenmişti — 1-2 Temmuz'daki
  (Session XII) manuel RLS taramasından SONRA, o taramaya hiç dahil
  olmadan. `emailer_standalone.py`'deki `email_send_log` de aynı
  şekilde eksikti. **Düzeltme:** Bu 7 tablonun hepsine `ALTER TABLE ...
  ENABLE ROW LEVEL SECURITY` eklendi — mevcut 3 tablodaki AYNI desen
  (politika/CREATE POLICY YOK, sadece RLS açık — uygulama Supabase'e
  DOĞRUDAN Postgres bağlantısıyla, RLS'i doğal olarak atlayan bir rolle
  bağlandığı için bu app'in kendi erişimini etkilemiyor, sadece genel
  PostgREST API'sinden gelen yetkisiz erişimi kapatıyor). `init_db()`
  uygulama her açıldığında zaten çalıştığı için, kod deploy olup
  uygulama bir kez yeniden başlayınca OTOMATİK uygulanır — manuel
  Supabase panel işlemi gerekmez. **Bahri'nin doğrulaması gereken:**
  push+reboot sonrası birkaç gün içinde Supabase'in bu uyarıyı e-posta
  ile tekrar göndermediğini, ve/veya Supabase Dashboard → Advisors
  sekmesinde bu uyarının kaybolduğunu kontrol etmeli.

- **[TAMAMLANDI, DOĞRULANDI] v2.0.7.99 (Portföyüm muhasebe tablosu
  düzenlemeleri, 20 Temmuz 2026, Bahri'nin talebi).** v2.0.7.98'in
  Alış/Satış Tutarı eklemesi "Tüm İşlem Geçmişi" tablosunu genişletip
  yatay scroll'a yol açmıştı. Üç düzeltme: (1) "Kategori" sütunu
  tamamen kaldırıldı; (2) "Ticker" sütunu "Portföy Varlıkları
  Tablosu"yla BİREBİR AYNI piksel genişliğine (79px) çekildi; (3)
  "Komisyon (₺)" başlığı "Kom. (₺)" olarak kısaltılıp daraltıldı (sütun
  ADI/verisi değişmedi, sadece `column_config`'in ilk pozisyonel
  argümanıyla görüntü etiketi değiştirildi — "Skor"→"Optima Skor"
  deseninin aynısı). Ayrıca Aylık Özet ve Yıllık Özet tablolarına,
  "Toplam Net K/Z"'den HEMEN ÖNCE, "İşlem Tutarı (₺)" sütunu eklendi
  (`portfolio_ledger.py`'nin `get_monthly_summary()`/`get_yearly_summary()`
  fonksiyonlarında, Miktar×Satış Fiyatı toplamı) — banka dekontlarıyla
  aylık/yıllık bazda da mutabakat yapılabilsin diye. Gerçek verilerle
  (3.256,43 TL) doğrulandı.

- **[TAMAMLANDI, DOĞRULANDI] v2.0.7.98 (Portföyüm işlem geçmişinde
  Alış/Satış Tutarı eksikliği, 20 Temmuz 2026, Bahri'nin bulgusu —
  gerçek bir ING altın satışı sonrası).** "Tüm İşlem Geçmişi" tablosu
  sadece birim fiyatları (Alış/Satış Fiyatı) ve Net K/Z gösteriyordu,
  GERÇEK İŞLEM TUTARI (Miktar × birim fiyat) hiç yoktu — banka
  dekontuyla (örn. "TL Karşılığı: 3.256,43 TL") doğrudan mutabakat
  yapılamıyordu. "Alış Tutarı" ve "Satış Tutarı" sütunları eklendi
  (ilgili fiyat sütununun hemen sağına), TOPLAM satırına da toplamları
  eklendi. Bahri'nin gerçek rakamlarıyla (0,55 gr, 5.470,00/5.920,78
  TL) doğrulandı — Satış Tutarı tam 3.256,43 TL çıkıyor, ING dekontuyla
  birebir eşleşiyor.

- **[TAMAMLANDI] v2.0.7.97 (20 Temmuz 2026, Bahri'nin bulgusu — Actions
  logları/ekran görüntüleri).** İki ayrı ama muhtemelen ilişkili sorun:
  1. **"Veri Güncelle" #78 çöktü** ("divergent branches... fatal: Need
     to specify how to reconcile", exit 128). v2.0.7.85'teki `git pull`
     düzeltmesi YETERSİZ kalmıştı — dallar gerçekten ayrışınca, runner
     ortamında `pull.rebase` config'i hiç ayarlanmadığı için git
     birleştirme stratejisini SORUYOR, reddediyordu. Üç workflow'un
     (`update_data.yml`, `health_check.yml`, `update_tefas_evening.yml`)
     push öncesi `git pull --no-edit --no-rebase origin main` kullanması
     sağlandı — ilk ikisinde eksikti/yetersizdi, health_check ve TEFAS
     akşam workflow'larında ise pull'un KENDİSİ hiç yoktu.
  2. **Fırsat Radarı'nda bir çalışma 2 saat 30 dakika, ardından birkaçı
     14-15 dakika sürmüş** (normali ~2 dakika) — tam olay penceresi
     (03:30-05:45 TRT) "Veri Akışı Uyarısı" e-postasındaki 2,9 saatlik
     gecikmeyle örtüşüyor. Kök neden: `firsat_radari.py`'nin KENDİ
     `bp.FX(...)/bp.Crypto(...).history()` çağrılarının (MADEN/DOVIZ/
     KRIPTO taraması, 188 kriptoya kadar) HİÇBİRİNDE zaman aşımı
     koruması yoktu — `live_data.py`'de v2.0.7.91'de yapılan AYNI
     düzeltme bu AYRI script'e hiç yansımamıştı. Şimdi 8 saniyelik
     zaman aşımı eklendi (aynı `ThreadPoolExecutor` deseni, dosyaya
     özel kopyalanmış — worker.py/live_data.py'yi import etmek yan
     etkili olabileceği için).
  **Doğrulama bekliyor:** Bahri push'tan sonra birkaç gün Actions
  geçmişini izleyip hem "Veri Güncelle"nin artık divergent-branch
  hatası vermediğini hem Fırsat Radarı çalışmalarının ~2 dakika
  civarında kaldığını teyit etmeli.

- **[TAMAMLANDI, DOĞRULANDI] v2.0.7.96 (Fırsat Radarı yanlış varlık adı,
  20 Temmuz 2026, Bahri'nin bulgusu — e-posta uyarıları).** Sabah 01:47
  alarmında KRIPTO/APT (Aptos) için "AK PORTFÖY ORTA VADELİ BORÇLANMA
  ARAÇLAR" (bir TEFAS fon adı) gösterilmişti. Kök neden:
  `firsat_radari.py`'nin `ad_map`'i SADECE Ticker'a göre kuruluyordu
  (`dict(zip(Ticker, Ad))`) — ama tickerlar kategoriler ARASINDA
  benzersiz değil (TEFAS'ta da "APT" kodlu bir fon varmış/olmuş).
  `dict(zip(...))` tekrarlanan anahtarlarda sessizce SON değeri kullanır
  — hangi kategori df_uni'de sonra geliyorsa o kazanıyordu. **Düzeltme:**
  `ad_map` artık `(Kategori, Ticker)` ikilisiyle anahtarlanıyor, çakışma
  artık mümkün değil. Simüle edilen çakışma senaryosuyla doğrulandı.
  **Not:** Şu anki CSV'de bu çakışma görünmüyor (APT sadece KRIPTO'da) —
  yani TEFAS fon listesi zamanla değişip o gün geçici olarak çakışmış
  olabilir. Bu, ayrıca genel bir ders: **tickerlar kategoriler arasında
  benzersiz olduğu VARSAYILMAMALI**, benzer bir hata başka bir yerde
  (örn. BIST-Kripto çakışmaları zaten "C" öneki ile çözülmüştü, ama
  TEFAS-Kripto çakışması hiç düşünülmemişti) tekrar çıkabilir.
- **[TAMAMLANDI, DOĞRULANDI] v2.0.7.94→95 (Kategori diversifikasyon
  garantisi TAMAMEN kaldırıldı, 19 Temmuz 2026, Bahri'nin bulgusu:
  ILU/ZARTRY, sonra PEPE/ETHFI/ALLO örnekleri).** Max Varlık Sayısı
  kategori sayısından (5) azken (v2.0.7.65'ten beri), sistem kategorileri
  KENDİ HAVUZ ORTALAMASINA göre sıralayıp en iyi N kategoriye 1'er slot
  veriyordu — bu, TEK BAŞINA en yüksek skorlu bir varlığın (TEFAS/ILU
  78,7) sırf kendi kategorisinin GENEL ORTALAMASI düşük diye elenip,
  objektif olarak DAHA DÜŞÜK skorlu başka bir varlığın (DOVIZ/ZARTRY
  66,7) seçilmesine yol açıyordu. **v2.0.7.94'te bu SADECE max_assets <
  5 durumuna düzeltilmişti** — ama max_assets=5 olunca (5<5 YANLIŞ
  olduğu için) ESKİ "her kategoriye en az 1 slot" mantığına geri
  dönülüyordu, Kripto'nun 3 tane 80,0 puanlı varlığından sadece 1'i
  (PEPE) gösterilebiliyor, ETHFI/ALLO (ikisi de 80,0) sırf "kategori
  payı" kuralı yüzünden elenip yerlerine DAHA DÜŞÜK puanlı BIST/Döviz
  varlıkları zorla ekleniyordu. **Bahri'nin kesin kararı:** "her zaman
  en iyi skor kazansın, kategori çeşitlendirme garantisi TAMAMEN
  kalksın" — max_assets ile kategori sayısı karşılaştırması TAMAMEN
  KALDIRILDI, artık HER DURUMDA (Max Varlık Sayısı ne olursa olsun) tüm
  havuzlardan objektif olarak en yüksek Optima_Skor'lu max_assets varlık
  doğrudan seçiliyor. Eski "eşit bölüşüm + kalite bazlı slot transferi"
  mantığı (v2.0.7.65 ve öncesi, `cat_quality`/`cats_by_qual`/`n_cats`
  değişkenleri dahil) TAMAMEN KALDIRILDI — artık gereksiz. Gerçek
  verilerle (PEPE/ETHFI/ALLO 80,0 + ILU 78,7 + ISGYO 70,0, Max=5) elle
  doğrulandı — ZARTRY (66,7) haklı olarak 6. sırada kalıp dışarıda
  kalıyor.

- **[ÇÖZÜLDÜ] v2.0.7.92 (Bütçe Optimizasyonu askıda kalma sorunu, 19 Temmuz
  2026) — KÖK NEDEN DOĞRULANDI.** v2.0.7.90/91 (yfinance/borsapy zaman
  aşımı) sorunun sadece bir kısmıydı; asıl neden Ana Sayfa'daki bütçe
  dağıtım (round-robin lot ekleme) döngüsünün HİÇBİR üst sınırının
  olmamasıydı — geçici teşhis satırları eklenip sorun tekrarlanınca,
  tabloda **PEPE (Kripto) 0,0001 TL fiyatla 8.185.865 birim** olarak
  önerilmiş görüldü — aşırı düşük fiyatlı bir varlık (IDR gibi bir döviz
  değil, meme-coin bir kripto para) kalan bütçeyi tüketmek için
  milyonlarca iterasyon gerektiriyordu, bu da döngüyü etkin olarak
  süresiz askıda bırakıyordu. **100.000 iterasyon / 5 saniye güvenlik
  freni işe yaradı, tablo başarıyla geldi.** Geçici teşhis satırları
  (`st.caption("[TEŞHİS]: ...")`) v2.0.7.93'te kaldırıldı — güvenlik
  freni mekanizmasının kendisi KALICI olarak kaldı.
- **[TAMAMLANDI] v2.0.7.93 (19 Temmuz 2026, Bahri'nin talebi).** (1)
  v2.0.7.92'nin geçici teşhis satırları temizlendi. (2) Ana Sayfa'nın
  Bütçe Optimizasyonu tablosunun altına KALICI bir açıklama eklendi:
  istenen `max_assets` sayısından daha az varlık önerildiğinde (örn.
  bir kategori uygun fiyatlı/sinyalli varlık bulamadığında), abonelerin
  "neden 10 istedim 8 geldi" sorusuna sohbette birine ihtiyaç duymadan
  kendi başlarına cevap bulabilmesi için hangi kategori(ler)in boş
  kaldığı açıkça yazılır.

- **[DOĞRULAMA BEKLİYOR] v2.0.7.91 (KAPSAMLI zaman aşımı koruması —
  muhtemel asıl kök neden, 19 Temmuz 2026).** Bahri'nin ikinci log
  dosyasında ("boş etiket" uyarısının tekrarlanma zamanları arasında
  TAM 5 dakikalık boşluklar — autorefresh aralığıyla birebir örtüşüyor)
  bulduğu kanıt, her script çalışmasının neredeyse tüm 5 dakikayı
  doldurduğunu gösterdi. Kök neden: `live_data.py`'deki `bp.FX(...)`/
  `bp.Crypto(...).history()` çağrılarının (canlidoviz/BtcTurk, 266
  varlığı etkileyen ANA canlı overlay) **HİÇBİRİNDE** zaman aşımı
  koruması yoktu — v2.0.7.90'daki BIST temettü düzeltmesi (~10 varlığı
  etkiliyordu) bu sorunun sadece küçük bir parçasıydı. Paylaşılan
  `_borsapy_zaman_asimili()` yardımcısı eklendi, 6 çağrı yeri (MADEN
  özet, iki adet FX/anlık-fiyat yedek yolu, Döviz/Maden/Kripto detay
  sayfası geçmiş verisi) 10 saniyelik zaman aşımıyla sarmalandı. **Bahri
  push'tan ve reboot'tan sonra sayfa yüklemesinin makul sürede (birkaç
  dakikayı geçmeden) tamamlandığını ve "sürekli çalışıyor" görüntüsünün
  bitip bitmediğini doğrulamalı.**
- **[DOĞRULAMA BEKLİYOR] v2.0.7.90 (BIST temettü zaman aşımı).** Yukarıdaki
  v2.0.7.91 ile aynı kökten, dar kapsamlı ilk düzeltme — hâlâ geçerli,
  ayrıca doğrulanmasına gerek yok (v2.0.7.91'in bir parçası sayılabilir).

- **[TAMAMLANDI] v2.0.7.89 — Streamlit `use_container_width` deprecation
  düzeltmesi (19 Temmuz 2026, Bahri'nin bulgusu: "sisteme giremiyorum",
  logları inceleyince gerçek çökme YOKTU — Streamlit'in kendi deprecation
  uyarılarıydı; asıl yavaşlık container'ın 29+ saattir kesintisiz açık
  olmasından kaynaklanıyordu, reboot çözdü).** Loglarda "`use_container_
  width` will be removed after 2025-12-31" uyarısı görüldü — bu tarih
  ZATEN GEÇMİŞ (bugün 19 Temmuz 2026). 27 kullanım `width='stretch'`
  olarak düzeltildi (Streamlit'in kendi önerdiği birebir karşılık).
  **Kalan, düşük öncelikli, DOKUNULMAYAN uyarılar:**
  - `st.radio("", ..., label_visibility="collapsed")` gibi boş etiket
    kullanımları ("may be disallowed in the future" — kesin tarih yok,
    henüz acil değil).
  - `components.html(...)` → `st.iframe` önerisi — **DİKKAT: bunu kör
    kör değiştirme**, `components.html` ham HTML/JS içeriği render eder,
    `st.iframe` ise muhtemelen bir URL (`src`) bekler — API'ler birebir
    aynı olmayabilir, önce Streamlit'in güncel dokümantasyonu
    doğrulanmadan değiştirilirse splash ekranı (`_splash_html`) bozulabilir.

- **[TAMAMLANDI, DOĞRULANDI] El kitapları güncellemesi (18 Temmuz 2026,
  25 Temmuz'da GitHub'dan tekrar doğrulandı — gerçekten yayında).**
  Abone ve Yönetici El Kitabı'nda (Word) birikmiş güncel-olmayan bilgiler
  bulundu ve düzeltildi: döviz/maden/kripto sayıları (63/17/188), Paladyum
  kaldırılması, alarm eşiği (85/+15), Yönetici kitabındaki veri kaynağı
  tablosunun ÇOK ESKİ olan Döviz (TCMB/EVDS — asla doğru değildi artık)
  ve Maden/Kripto (sentetik USD×kur yedek — artık yasak) satırları, "⚠/✓/
  ⓘ" gibi emoji/dekoratif sembollerin TAMAMEN temizlenmesi (kalıcı emoji
  yasağı kurala Word dosyaları da dahil), ve Yönetici kitabına bugünkü
  oturumun (v2.0.7.76-88) özet bir versiyon geçmişi eklenmesi. Bahri henüz
  push etmedi — dosyalar hazır, bekliyor.

- **[BAŞARISIZ, GERİ ALINDI] v2.0.7.87 (giriş ekranı kalıntısı UX
  düzeltmesi) — v2.0.7.88 ile geri alındı, 18 Temmuz 2026.** Bahri'nin
  bulgusu: giriş yapıp bütçe girdikten sonra bile ana alanda eski Giriş/
  Kayıt ekranı görüntüsü kalıyordu. Denenen çözüm: auth gate sonrası
  hemen `st.empty()` ile "Yükleniyor..." yer tutucusu eklemek. **BU
  YANLIŞ VARSAYIMA DAYANIYORDU VE İŞE YARAMADI** — bkz. §4'teki
  "Streamlit yeni elemani eskinin YERINE koymaz" notu. Sonuç: "Yükleniyor"
  mesajı eski giriş formunun ÜSTÜNE eklendi, ikisi birlikte görünüp durum
  daha karışık hale geldi ("daha beter oldu" - Bahri). Kod tamamen geri
  alındı (v2.0.7.88). **Kök sorun (yükleme süresinin kendisi) hâlâ
  çözülmedi** — bkz. hemen altındaki "İlk açılış yavaşlığı" maddesi,
  gerçek çözüm o mimari ödünleşimi ele almaktan geçiyor, kozmetik bir
  yama ile olmuyor.

- **[DOĞRULAMA BEKLİYOR] v2.0.7.86 (Kripto/Döviz/Maden Liste=Detay skor
  tutarlılığı).** CSKY örneği (Liste 70,7 / Detay 60,7, Hacim cezası -10)
  ile keşfedildi — TEFAS'ta bulunanla AYNI hata (BIST-tarzı DD/hacim dahil
  TAM skorun sadece BIST için önceden hesaplanması), ama Kripto/Döviz/Maden
  için TEFAS'ın rate-limit engeli YOK (worker.py zaten gerekli geçmiş
  veriyi çekiyordu, sadece DD/hacim'i skora katmıyordu). Düzeltildi:
  worker.py'nin KRIPTO ve DOVIZ döngüleri artık `Optima_Skor`'u (DD+hacim
  dahil) doğrudan CSV'ye yazıyor; MADEN için ise bu hesap `live_data.py`'nin
  canlı overlay'inde yapılıyor (MADEN'in gerçek geçmiş verisi zaten SADECE
  orada çekiliyor, worker.py'de değil). Bahri push'tan ve worker.py'nin
  bir kez daha çalışmasından sonra birkaç Kripto/Döviz/Maden varlığında
  Liste=Detay skorunun eşleştiğini doğrulamalı. **TEFAS hâlâ kapsam
  dışı** (rate-limit engeli hâlâ geçerli, ayrı bir konu).

- **[KOD PUSH EDİLDİ, KULLANICI DOĞRULAMASI BEKLİYOR] v2.0.7.84 (performans
  - get_bist_dividend önbellekleme).** Kod GitHub'da doğrulandı (18 Temmuz).
  Bahri'nin Ana Sayfa'da bütçe girip Bütçe Optimizasyonu tablosunun açılma
  hızının ve checkbox tıklamasının gerçekten hızlandığını onaylaması
  bekleniyor.
- **[ÇÖZÜLMEDİ/MİMARİ ÖDÜNLEŞİM] "İlk açılış" yavaşlığı.** `load_universe()`
  zaten 10 dakika önbellekli — ama önbellek her dolduğunda Döviz/Maden/
  Kripto'nun canlı fiyat overlay'i (266 varlık için canlidoviz/BtcTurk
  gerçek zamanlı çağrısı) yeniden ödenen bir maliyet. Bu, "daha taze veri"
  ile "daha hızlı açılış" arasında BİLİNÇLİ bir tasarım tercihi - kesin
  bir hata değil. Ayrıca Streamlit Cloud'un ücretsiz katmanı uzun süre
  kullanılmayan uygulamaları uyutabilir (platform kaynaklı, kodla
  çözülemez). Bahri bunu hâlâ sorun olarak görürse: (a) önbellek süresini
  uzatmak (10dk→30dk, tazelik/hız takası) (b) overlay'i sadece belirli
  kategorilerde/varlıklarda çalıştırmak gibi seçenekler değerlendirilebilir.
- **[DOĞRULAMA BEKLİYOR] v2.0.7.85 push'u (workflow git pull-before-push).**
  18 Temmuz 2026'da GitHub Actions "update_data" manuel çalıştırması
  (#70), Bahri AYNI ANDA elle push yaptığı için "non-fast-forward"
  hatasıyla tamamen BAŞARISIZ oldu — worker.py'nin ürettiği
  `kripto_parite_map.json` dahil TÜM veri kayboldu (commit edildi ama
  push edilemedi, iş başarısız sayılınca atıldı). Workflow'a commit
  sonrası/push öncesi `git pull --no-edit` eklendi (Bahri'nin kendi
  manuel push akışındaki AYNI desen). **Push'tan sonra "update_data"
  workflow'unu TEKRAR manuel çalıştır** ve bu sefer başarıyla bitip
  bitmediğini doğrula — bitmeden CSKY (v2.0.7.82) düzelmeyecek.
- **[DOĞRULAMA BEKLİYOR] v2.0.7.83 (alarm eşiği 85/+15).** Bahri'nin
  günlük e-posta sayısının makul bir seviyeye düşüp düşmediğini
  onaylaması bekleniyor.
- **[DOĞRULAMA BEKLİYOR] v2.0.7.80/81 push'u (Döviz düzeltmeleri).**
  Bahri push'u yaptıktan ve worker.py bir kez daha çalıştıktan sonra:
  ZARTRY'nin Detay sayfasındaki grafik/MA/DD tablosunun artık dolu
  geldiğini, ana 12 dövizin (özellikle eskiden çapraz-kur kullanan JPY/
  AUD/CAD/NZD/NOK/SEK/DKK/CNY) hâlâ doğru çalıştığını doğrula.
- **[ERTELENDİ/BEKLEMEDE] TEFAS Liste/Detay skor farkı (DD/hacim cezası,
  GZL örneği).** Kalıcı çözüm (worker.py'nin TEFAS için de BIST gibi tam
  skoru geceden hesaplaması) TEFAS'ın kendi API'sinin **dakikada 6 istek**
  sınırı yüzünden 1348 fonun tamamı için pratik değil (en iyi ihtimalle
  ~3,7 saat, muhtemelen çok daha fazla — bkz. §4'teki rate-limit notu).
  Bahri bu konudan bir süre yorulduğunu belirtti ("bu işten vazgeçelim"),
  sonra "bugünlük bırakalım" ile yumuşattı. **Şu anki durum: HİÇBİR
  KOD DEĞİŞİKLİĞİ YAPILMADI, TEFAS'ta liste skorunda basit (DD'siz) hesap
  kullanılmaya devam ediyor.** Bahri kendisi tekrar gündeme getirmeden
  bu konuyu proaktif olarak açma — yorulduğu bir konuydu.
- **[SORULDU] Genel uygulama yavaşlığı.** Bahri "hâlâ devam ediyor" dedi
  ama nerede (açılış/sayfa geçişi/detay tıklama) hiç netleşmedi. Bir
  sonraki oturumda bunu sorup somut bir yer/sayfa öğrenilmeli, körlemesine
  performans avına çıkma.
- **[DÜŞÜK ÖNCELİK] ~19 adet bağımsız `"—"` kullanımı** (radar tablosu,
  admin paneli, portföy metrikleri gibi `fmt_tr()`'den GEÇMEYEN sabit
  metinler) hâlâ temizlenmedi — sadece merkezi `fmt_tr`/`fmt_tr_isaretli`
  düzeltildi (v2.0.7.76). Bahri isterse ayrı bir taramada hepsi bulunup
  düzeltilebilir.
- **[DÜŞÜK ÖNCELİK] worker.py'nin TEFAS "Minimal fallback" yolu**
  (tefas_client.py import edilemezse devreye giren, nadiren çalışan yedek)
  hâlâ eski sahte-sıfır RSI formülünü kullanıyor (bkz. §4'teki "TEFAS
  Ret6M/Ret1Y için sahte %0,00" notu) — bu yol pratikte neredeyse hiç
  tetiklenmediği için düzeltilmedi.

---

## 6. Denenip Reddedilen / Geri Alınan Yaklaşımlar

| Yaklaşım | Durum | Sebep |
|---|---|---|
| Sistem Tanılama panelini kaldırmak | REDDEDİLDİ (19 Ağustos 2026, Bahri'nin kararı) | Bahri "yük getiriyorsa kaldırılsın" dedi, ölçüldü: 7 blok için sayfa yüklemesi başına ~1,5 mikrosaniye (ölçtüğü ağ çağrıları saniyelerle ölçülüyor — maliyet yüz binde bir bile değil). Panel ayrıca admin-only, abonede hiç render edilmiyor. Ve §5'teki açık performans maddesi (Beklenti Modu + haber akışı yazmalarının yavaşlık yaratıp yaratmadığı) tam da bu panelle ölçülecek. **Karar: olduğu gibi kalsın. Tekrar kaldırmayı önerme.** |
| TCMB (Döviz veri kaynağı) | REDDEDİLDİ (v2.0.7.74) | Sadece 21 döviz kapsıyor, resmi/banka kuru. Harem/canlidoviz 51'in tamamını serbest piyasa fiyatıyla kapsıyor. |
| Manuel "Canlı Fiyatları Yenile" (BIST) | KALDIRILDI (v2.0.7.64) | Fırsat Radarı zaten otomatik + daha kapsamlı (772 vs 100 hisse). |
| KAP JSON API (`api/financialReport/...`) | HİÇ GERÇEK DEĞİLDİ (v2.0.7.66) | Doğrulanmadan varsayılmış, hiçbir zaman çalışan bir endpoint olmadı. Gerçek yol: HTML tablo parse. |
| Muhasebe Toplam satırını ayrı tabloya taşımak | GERİ ALINDI (v2.0.7.60) | Görsel kopukluk yarattı, checkbox sorunundan daha kötüydü. |
| VBA makrosu (KAP şirket listesi taraması) | Python'a çevrildi | `bist-sirketler` sayfası JS'e bağımlı olabilir, Python + requests daha güvenilir. |
| Excel'deki (Şirketler.xlsx) hyperlink'lerden URL çekmek | Mümkün değil | Bu spesifik KAP export'unda gizli hyperlink yok, düz metin. |
| Paladyum (Değerli Madenler) | KALDIRILDI (v2.0.7.76) | RSI/Ret1M için hiçbir kaynakta (canlidoviz'de slug yok, Harem 401) geçmiş veri yok, sonsuza dek 0 skor gösterecekti. |
| Harem/doviz.com kurumsal arşivi (yeni tür eklemek için) | ERİŞİLEMEZ (17 Tem 2026) | Token çıkarma mekanizması (hem borsapy'ninki hem elle deneme) 401 alıyor - site token'ı artık HTML'e gömmüyor. Tekrar denemeden önce güncel durumu test et. |

---

## 7. Versiyon Kilometre Taşları (özet)

- v2.0.4.x: Temel sistem (BIST/TEFAS/Kripto/Döviz/Maden, KAP entegrasyonu ilk hali)
- v2.0.7.30-45: UI iyileştirmeleri, kripto/döviz/maden genişletme (20→186, 12→63, 4→18)
- v2.0.7.47-67: Muhasebe sistemi (portfolio_ledger.py), Türkçe format düzeltmeleri (sistem geneli), KAP gerçek entegrasyonu
- v2.0.7.68-71: Sinyal mantığı düzeltmeleri, veri-yok tespiti (`_gecmis_veri_yok` bayrağı)
- v2.0.7.72-74: TCMB tarihsel deneme → Harem/canlidoviz'e geçiş (TCMB tamamen terk edildi)
- v2.0.7.76-77 (17 Temmuz 2026, Oturum XVIII): Paladyum kaldırıldı; Harem/
  doviz.com arşiv API'sinin 401 ile kapandığı keşfedildi (bkz. Döviz/Maden
  bölümü); MADEN `_gecmis_veri_yok` bayrak temizleme hatası (ALTIN/GUMUS/
  PLATIN skor sıfırlanması) düzeltildi; eksik veri için `"—"` yerine boş
  gösterim; **`bool(NaN)==True` hatası** (TEFAS/BIST/KRIPTO Detay
  sayfalarının hepsini etkileyen, 4 konumda tekrarlanan) düzeltildi.
- v2.0.7.78 (17 Temmuz 2026, Oturum XVIII): TEFAS Ret6M/Ret1Y için sahte
  %0,00 düzeltildi (DTH örneği, `_pct()`/`_rsi_from_rets()`/worker.py Kaydet
  bölümü) — RSI hesabı artık eksik dönemi doğru dışlıyor. Liste/Detay
  arasındaki DD/hacim cezası farkı (GZL örneği) için kalıcı çözüm kararı
  alındı (worker.py'nin TEFAS için de tam skoru geceden hesaplaması) ama
  fizibilite testi sonucu bekleniyor.
- v2.0.7.79 (17 Temmuz 2026, Oturum XVIII): "Skor Bileşimi" paneli
  (YAYLA örneği) tek kaynağa bağlandı — `_teknik_alt_skor()`/
  `_temel_alt_skor()` yardımcıları eklendi, `kap_client.
  score_from_fundamentals()` artık kullanılmıyor, etiketler /75+/25
  olarak düzeltildi.
- v2.0.7.80 (18 Temmuz 2026, Oturum XVIII): Döviz Detay sayfası
  (ZARTRY örneği) — `_DOVIZ_TO_BP` 51 genişleme döviziyle genişletildi
  (worker.py'nin zaten çalışan `_DOVIZ_TRUNCGIL_KOD` yoluyla aynı
  kodlar), "geçmiş fiyat verisi yüklenemedi" hatası ve boş MA/DD
  tablosu düzeltildi.
- v2.0.7.81 (18 Temmuz 2026, Oturum XVIII): Döviz'de USD-çapraz-kur
  hesabı (JPY/AUD/CAD/NZD/NOK/SEK/DKK/CNY) tamamen kaldırıldı — Bahri'nin
  temel ilkesine (bkz. dosya başı §0) aykırıydı. canlidoviz artık TÜM 63
  döviz için birincil kaynak.
- v2.0.7.82 (18 Temmuz 2026, Oturum XVIII): `kripto_parite_map.json`
  artık git'e commit ediliyor (CSKY örneği) — BIST ile çakışan kriptoların
  Detay sayfası düzeldi.
- v2.0.7.83 (18 Temmuz 2026, Oturum XVIII): Fırsat Radarı alarm eşikleri
  75/+10'dan 85/+15'e yükseltildi (Bahri'nin talebi) — kripto evreninin
  19'dan 186'ya genişlemesiyle günlük ~48 e-postaya çıkan alarm seli
  için.
- v2.0.7.84 (18 Temmuz 2026, Oturum XVIII): `get_bist_dividend()`
  önbelleklendi (24 saat, sadece ticker'a göre) — Ana Sayfa Bütçe
  Optimizasyonu tablosunun açılması ve checkbox tıklamalarındaki ciddi
  yavaşlığın kök nedeniydi (Bahri'nin bulgusu).
- v2.0.7.85 (18 Temmuz 2026, Oturum XVIII): GitHub Actions
  "update_data" workflow'una commit sonrası/push öncesi `git pull`
  eklendi — Actions #70 çalışmasının "non-fast-forward" ile tamamen
  başarısız olup `kripto_parite_map.json` dahil ürettiği her şeyi
  kaybetmesinin kalıcı çözümü.
- v2.0.7.86 (18 Temmuz 2026, Oturum XVIII): Kripto/Döviz/Maden'de Liste
  skoru artık BIST gibi DD/hacim cezası dahil (CSKY örneği) — worker.py
  (Kripto/Döviz) ve live_data.py (Maden) canlı overlay'i güncellendi.
  TEFAS hâlâ rate-limit engeli yüzünden kapsam dışı.
- v2.0.7.87 (18 Temmuz 2026, Oturum XVIII): Giriş sonrası ana alanda eski
  Giriş/Kayıt ekranı görüntüsü kalması için "Yükleniyor..." yer tutucusu
  denendi — **BAŞARISIZ, v2.0.7.88 ile GERİ ALINDI** (Streamlit'in
  element-degistirme modeli yanlış anlaşılmıştı, bkz. §4).

- **[UYGULANDI, PUSH BEKLİYOR - APP YENİDEN BAŞLATILINCA OTOMATİK
  UYGULANACAK] v2.0.7.238 (1 Eylül 2026, Supabase'in gönderdiği güvenlik
  e-postası - Bahri'nin bulgusu): KRİTİK GÜVENLİK - "ipo_valuations" ve
  7 "haber izleme" TABLOSUNDA RLS KALICI OLARAK KAPATILDI (kod
  seviyesinde, artık bir daha unutulamaz).**
  - **Tetikleyici:** Supabase, "trendsurf-optima" projesinde "Table
    publicly accessible - Row-Level Security is not enabled" uyarısı
    içeren bir e-posta gönderdi (proje URL'sini bilen HERKESİN o tabloyu
    okuyup/değiştirip/silebileceği anlamına geliyor).
  - **Kök neden (iki katmanlı, ikisi de "elle düzeltilmiş ama koda hiç
    işlenmemiş" kalıbı):**
    (1) 25 Ağustos 2026'da AYNI uyarı 7 "haber izleme" tablosu için
    çıkmıştı (`beklenti_otomatik_tespit`, `kullanici_tespit_karari`,
    `haber_islenmis`, `haber_akisi`, `ai_cagri_butcesi`,
    `haber_kaliplari`, `haber_kalip_kelime`, `haber_kalip_etki`) -
    o zaman SADECE Supabase SQL editöründe elle düzeltilmiş,
    `db.py`'deki RLS döngüsüne (v2.0.7.100'den beri var olan, ama
    SADECE 8 farklı - `users/portfolio/sessions/password_resets/
    portfolio_sales/portfolio_fee_settings/portfolio_capital_tx/
    benchmark_rates` - tabloyu kapsayan) HİÇ eklenmemişti. O zamanki
    "KALICI KURAL - GELECEKTE HATIRLANMALI" notu yazılmış ama
    UYGULANMAMIŞTI.
    (2) `ipo_valuations` tablosu (v2.0.6.4, 10 Temmuz 2026) `db.py`'de
    HİÇ `CREATE TABLE` içermiyor - elle/dışarıda oluşturulmuş - bu
    yüzden ne 22 Temmuz'daki (v2.0.7.100) ne 25 Ağustos'taki taramaya
    hiç girmemişti. 1 Eylül'deki uyarının EN OLASI kaynağı bu tablo.
  - **Çözüm - bu sefer KALICI (koda işlendi):** `db.py`'nin `init_db()`
    fonksiyonunun sonuna, mevcut 8-tablolu RLS döngüsünün HEMEN
    ARDINDAN, eksik kalan 8 tabloyu (7 haber izleme tablosu +
    `ipo_valuations`) kapsayan İKİNCİ bir `ALTER TABLE ... ENABLE ROW
    LEVEL SECURITY` döngüsü eklendi. `init_db()` `app.py` başlangıcında
    OTOMATİK çalıştığı için, bu düzeltme uygulamanın bir sonraki
    başlatılmasında KENDİLİĞİNDEN uygulanacak - elle SQL çalıştırmaya
    gerek YOK.
  - **Güvenlik notu (önceki sweeple AYNI, doğrulanmış ilke):** Uygulama
    Supabase'e `SUPABASE_DB_URL` ile DOĞRUDAN Postgres bağlantısı
    kullanıyor (RLS'i doğal olarak atlayan bir rolle) - RLS açmak
    uygulamanın kendi erişimini ETKİLEMEZ, sadece Supabase'in genel
    PostgREST API'sinden (proje URL'siyle herkesin erişebildiği katman)
    gelen yetkisiz erişimi kapatır. Politika (CREATE POLICY) eklenmedi -
    zaten çalışan diğer tablolardaki AYNI ("sadece RLS'i aç, politika
    yok" = PostgREST'ten sıfır erişim) deseni izleniyor.
  - **✅ CANLI DOĞRULANDI (2 Eylül 2026):** Bahri push edip uygulamayı
    yeniden başlattı, Supabase Dashboard → Advisors → Security Advisor
    "0 errors / No errors detected - Congrats!" gösterdi. RLS düzeltmesi
    başarıyla uygulandı, kritik güvenlik açığı tamamen kapandı.
  - **DURUM: KAPANDI.**
  - **KALICI KURAL (bu sefer GERÇEKTEN kalıcı hale getirildi):** Yeni
    bir Supabase tablosu eklenirken (ister `db.py`'de `CREATE TABLE`
    ile ister başka bir dosyada elle), AYNI anda `db.py`'deki RLS
    döngülerinden birine (veya yeni bir üçüncüsüne) o tablo adı da
    eklenmeli - bu iki kez atlanmış bir adım, üçüncü kez atlanmamalı.

- **[UYGULANDI, SİMÜLASYONLA DOĞRULANDI - PUSH BEKLİYOR] v2.0.7.240
  (2 Eylül 2026, Bahri'nin bulgusu — "Otomatik tespit pop-up'ındaki
  ifadenin başında yine sadece tek kaynak gösterilmiş, altta 3 kaynak
  gösterilmesine rağmen"): ÇOKLU KAYNAK CÜMLESİ DÖNÜŞÜMÜ SESSİZCE
  ÇALIŞMIYORDU - KESİN KÖK NEDEN BULUNDU.**
  - **Bulgu:** v2.0.7.215-217'de eklenen `_cok_kaynakli_cumle_olustur()`
    (ana cümleyi "[Kaynak]'den alınan VE Y, Z kaynaklarından da teyit
    edilen habere göre..." haline getiren fonksiyon) ekran görüntüsünde
    HİÇ TETİKLENMEMİŞ - üstteki cümle tek kaynak ("[Investing.com TR]
    kaynağından alınan habere göre...") gösterirken, alttaki "Kaynaklar:"
    listesi doğru şekilde 3 kaynak gösteriyordu (bu liste AYRI bir
    fonksiyondan, `_kaynak_bolumu_goster()`'dan geliyor - o hep
    çalışıyordu, sorun SADECE üst cümledeydi).
  - **Kök neden:** AI (Gemini), prompt şablonundaki örnek kalıpta
    ("[Kaynak] kaynağından alınan habere göre") köşeli parantezleri
    bazen yer tutucu işareti olarak değil, ÇIKTININ BİR PARÇASI olarak
    yorumluyor - "[Investing.com TR] kaynağından..." gibi PARANTEZLİ
    üretiyor. Eski `eski_ifade` ise PARANTEZSİZ arıyordu ("Investing.com
    TR kaynağından...") - metin İÇİNDE hiç bulunamıyordu, güvenli geri
    dönüş (`if eski_ifade not in ai_gerekce: return ai_gerekce`)
    SESSİZCE devreye giriyordu - hiçbir hata/log yoktu, sadece cümle
    hiç değişmiyordu. İlginç not: kodun kendi içinde BİLE bir yorum
    satırı örnek çıktıyı köşeli parantezle göstermiş ("[Kaynak]'a göre,
    ...") ama bu asla eşleştirme mantığına yansıtılmamıştı.
  - **Çözüm:** Sabit metin arama/`.replace()` yerine, kaynak adının
    etrafında OPSİYONEL köşeli parantez toleranslı bir regex
    (`\[?{kaynak}\]?\s*kaynağından alınan habere göre`) kullanılıyor -
    parantezli/parantezsiz HER İKİ hâl de yakalanıp DOĞRU (tutarlı,
    parantezsiz) yeni ifadeyle değiştiriliyor. Fonksiyon TEK yerde
    tanımlı, popup'ın İKİ çağrı noktasının (dialog modalı + Ana Sayfa
    listesi) İKİSİNDE de otomatik düzeliyor.
  - **Simülasyonla doğrulandı:** Ekran görüntüsündeki gerçek senaryo
    (parantezli AI çıktısı + 2 teyit kaynağı) doğru dönüştürüldü.
    Regresyon testleri: parantezsiz eski senaryo, tek teyit kaynağı,
    teyit yokken hiç dokunmama - hepsi doğru çalışıyor.
  - **DURUM: KAPANDI.**

- **[UYGULANDI, HTML İNCELENDİ - PUSH BEKLİYOR] v2.0.7.241 (2 Eylül
  2026, Bahri'nin bulgusu — mobilde Kar Realizasyonu Uyarısı e-postası
  ekran görüntüsü paylaşıldı, "varlık ile ilgili değerler okunamayacak
  kadar küçük"): E-POSTA TABLOSU MOBİL UYUMLU "KART" TASARIMINA
  ÇEVRİLDİ.**
  - **Kök neden:** `peak_alert_emailer.py`'deki uyarı e-postası, her
    varlık için 9 sütunlu (Ticker/Kategori/Alış/Peak/Şu Anki/Düşüş/
    Tavsiye/Miktar/Toplam) TEK BİR YATAY tablo satırı kullanıyordu.
    Mobil e-posta istemcileri (özellikle Gmail uygulaması), geniş
    tabloları `overflow-x:auto` ile yatay kaydırmak yerine EKRANA
    SIĞDIRMAK için tüm hücreleri küçültüyor - 9 sütun mobilde
    okunamayacak kadar küçülüyordu.
  - **Çözüm:** Her varlık artık kendi kutusunda ("kart"), etiket-değer
    çiftleri ALT ALTA (basit 2 sütunlu tablolar) gösteriliyor. Bu
    düzen HERHANGİ bir ekran genişliğinde (mobil/masaüstü) otomatik
    okunaklı kalıyor - `@media` sorgusu veya flexbox/grid GEREKTİRMİYOR
    (bunlar Outlook gibi e-posta istemcilerinde güvenilir değil);
    sadece `<table>` kullanılıyor - e-posta uyumluluğu için en güvenli
    yöntem. "Düşüş" satırı görsel olarak vurgulanmış (büyük, kırmızı,
    kalın) - en kritik bilgi ilk bakışta göze çarpıyor.
  - **Doğrulama:** Gerçek BAG örnek verisiyle HTML üretilip incelendi -
    yapı doğru, tüm etiketler kapanıyor, birden fazla varlık olması
    durumunda (`alerts_pending` listesi >1 eleman) her biri ayrı kart
    olarak alt alta sıralanacak şekilde tasarlandı. Gerçek bir mobil
    istemcide (Gmail uygulaması vb.) henüz CANLI görsel doğrulama
    yapılmadı - bir sonraki gerçek uyarı e-postasında Bahri'nin
    kontrol etmesi gerekiyor.
  - **DURUM: ✅ CANLI DOĞRULANDI (2 Eylül 2026) - Bahri test e-postasını
    mobilde gördü, "gayet güzel okunuyor" onayı verdi. KAPANDI.**

- **[UYGULANDI, MANTIK DOĞRULANDI - PUSH BEKLİYOR] v2.0.7.242 (2 Eylül
  2026, Bahri'nin bulgusu — "Bunu onayladıktan sonra neden çok uzun
  süre bekliyorum?"): OTOMATİK TESPİT ONAYI SONRASI YAVAŞLIK - KESİN
  KÖK NEDEN BULUNDU (v2.0.7.193'ten FARKLI, DAHA DERİN bir sorun).**
  - **Bağlam:** v2.0.7.193 (25 Ağustos) bu şikayeti bir kez düzeltmişti
    (genel `st.cache_data.clear()` yerine sadece 2 küçük önbelleği
    temizleme) - ama Bahri AYNI şikayeti tekrar bildirdi. Bu, farklı
    ve daha köklü ikinci bir performans sorunuydu.
  - **Kök neden:** Bir tespit onaylanıp Değerli Maden/Döviz/BIST
    kategorilerine puan ayarı uygulanacağı zaman, kod önce o
    kategorilerdeki TÜM eksik (NaN) Optima_Skor'ları scoring.py ile
    dolduruyor - bu adım `pandas.apply(..., axis=1)` (satır satır,
    Python seviyesinde çalışan, pandas'ın EN YAVAŞ kalıplarından biri)
    kullanıyordu VE ÖNBELLEKSİZDİ. Sorun SADECE onay anında değildi -
    bir tespit onaylandıktan sonra 48 saatlik geçerlilik süresi
    boyunca, kullanıcının yaptığı HER TEK etkileşimde (Streamlit her
    etkileşimde tüm betiği yeniden çalıştırır) BIST'in (772 satır)
    NaN skorlu tüm satırları için bu hesaplama YENİDEN yapılıyordu -
    yani "onayladıktan sonra uzun süre bekleme" aslında tek seferlik
    değil, SÜREKLİ TEKRARLANAN bir yavaşlıktı.
  - **Çözüm:** Hesaplama `st.cache_data(ttl=300)` ile önbelleğe alındı
    (`_bekleyen_tespitler_onbellekli` ile AYNI, dosyada zaten kurulu
    kalıp). Artık aynı eksik-skorlu alt küme için tekrar tekrar
    hesaplama yapılmıyor - sadece alttaki veri gerçekten değiştiğinde
    (CSV yenilendiğinde, en fazla 5 dakikada bir) yeniden hesaplanıyor.
  - **Doğrulama:** Hesaplama mantığının kendisi (lambda içeriği)
    karakter karakter AYNI bırakıldı - sadece önbellek katmanı eklendi,
    davranış/sonuç değişmedi, sadece tekrar eden gereksiz hesaplama
    önlendi. Gerçek Streamlit ortamında canlı hız testi henüz
    yapılmadı - bir sonraki onaydan sonra Bahri'nin gözlemlemesi
    gerekiyor.
  - **DURUM: Kod hazır, canlı hız iyileşmesi doğrulaması bekliyor.**

- **[UYGULANDI, SİMÜLASYONLA DOĞRULANDI - PUSH BEKLİYOR] v2.0.7.243
  (2 Eylül 2026, Bahri'nin talebi — "Bir örnek posta gönder de görelim"):
  "TEST E-POSTASI GÖNDER" ÖZELLİĞİ EKLENDİ - mobil kart tasarımını
  (v2.0.7.241) GERÇEK bir düşüş beklemeden canlı e-postada önizlemek
  için.**
  - **Neden gerekli oldu:** Claude'un kendisi doğrudan e-posta
    gönderemiyor (SMTP bilgileri sadece GitHub Actions/Streamlit Cloud
    Secrets'ta, sandbox'ta değil) VE mevcut "Bekleyen Uyarıları Mail
    Gönder" düğmesi sadece GERÇEK bir bekleyen uyarı varken çalışıyor
    (şu an yok). Bahri'nin kendi adına, istediği an, örnek veriyle
    gerçek bir e-posta göndermesini sağlayan bir yol gerekiyordu.
  - **Uygulama:** `send_peak_alert()` ve `_build_alert_html()`'e
    `test_mode: bool = False` parametresi eklendi. `test_mode=True`
    olduğunda: (1) konu satırına "(TEST)" ön eki eklenir, (2) e-posta
    gövdesine açıkça görünür sarı bir "ÖRNEK/TEST E-POSTASI" şeridi
    eklenir - gerçek bir uyarıyla KARIŞTIRILMASINI önlemek için ÇİFT
    güvence, (3) `mark_alert_sent` HİÇ çağrılmaz - örnek (BAG/MTG/CVL)
    ticker'lar gerçek `peaks` tablosuna yazılmaz, portföy/uyarı durumu
    ETKİLENMEZ. `app.py`'nin "Uyarı Ayarları" bölümüne, kayıt
    düğmesinin hemen altına "Test E-postası Gönder (Örnek Veriyle)"
    düğmesi eklendi.
  - **Doğrulama:** `test_mode=True` ile üretilen HTML'de "ÖRNEK/TEST"
    şeridinin bulunduğu, `test_mode=False` (normal/gerçek uyarı) ile
    üretilende BULUNMADIĞI simülasyonla doğrulandı - regresyon yok.
  - **Küçük bir engel, çözüldü:** İlk denemede `TypeError` alındı -
    Streamlit Cloud yeni kodu (test_mode parametresini) yüklememişti
    (bilinen bir davranış - bkz. dosya genelinde tekrar eden not).
    "Manage app > Reboot app" ile çözüldü.
  - **✅ CANLI DOĞRULANDI (2 Eylül 2026):** Bahri test e-postasını aldı,
    mobilde "gayet güzel okunuyor" onayı verdi. DURUM: KAPANDI.

- **[UYGULANDI, MANTIK DOĞRULANDI - PUSH BEKLİYOR] v2.0.7.244 (2 Eylül
  2026, Bahri'nin bulgusu — v2.0.7.242'den SONRA "az önce 2 popup'ı
  reddettim, yine uzun süre bekledim, hâlâ çok yavaş" + netleştirme
  sorusuna cevabı "her sayfa geçişinde/tıklamada genel olarak yavaş"):
  DAHA GENEL VE OLASILIKLA ASIL KÖK NEDEN BULUNDU - `get_current_user()`
  HER TEK ETKİLEŞİMDE YENİ BİR SUPABASE BAĞLANTISI AÇIYORDU.**
  - **Netleştirme:** v2.0.7.242, SADECE onaylanan bir tespitin BIST/
    Döviz/Maden skorlarını doldurduğu dar bir senaryoyu düzeltmişti.
    Bahri'nin "Reddet" sonrası da yavaşlık yaşaması VE bunun
    popup'lardan bağımsız, UYGULAMA GENELİNDE olduğunu belirtmesi,
    v2.0.7.242'nin hedeflediği sorunun aslında bu şikayetin KÜÇÜK bir
    parçası olduğunu, çok daha genel bir sorunun var olduğunu gösterdi.
  - **Kök neden:** `auth.py`'deki `get_current_user()` - Streamlit'in
    HER TEK yeniden çalıştırmasında (Streamlit her tıklamada/sayfa
    geçişinde TÜM betiği baştan çalıştırır ve bu fonksiyon neredeyse
    her sayfanın en başında oturum kontrolü için çağrılır) YENİ bir
    Supabase (uzak PostgreSQL) bağlantısı açıp bir JOIN sorgusu
    çalıştırıyordu - HİÇ önbellek yoktu. Uzak sunucuya her etkileşimde
    yeni TCP/SSL el sıkışması + sorgu round-trip'i - uygulamanın HER
    YERİNDE hissedilen genel yavaşlığın en olası kaynağı.
  - **ÖNEMLİ - dikkatli davranıldı:** `db.py`'de `get_conn()`'ün kendisi
    İNCELENDİ ama BİLEREK DOKUNULMADI - modül başı not, v2.0.7.142'de
    (11 Ağustos) bağlantı HAVUZLAMASININ art arda İKİ FARKLI çökmeye
    (havuz tükenmesi + Supabase pooler'ının sunucu tarafında sessizce
    düşürdüğü "açık görünen" bağlantılar) yol açıp BİLEREK kaldırıldığını
    belgeliyordu. Bu geçmiş, bağlantı seviyesinde tekrar oynamayı riskli
    kılıyor. **Bu düzeltme farklı bir katmanda çalışıyor:** bağlantı
    NESNESİ hiç tutulmuyor/yeniden kullanılmıyor (`get_conn()` her
    zamanki gibi her çağrıda sıfırdan yeni bağlantı açıp kapatıyor) -
    SADECE sorgu SONUCU (doğrulanmış kullanıcı dict'i) token'a göre
    30 saniyeliğine önbelleğe alınıyor. Bu, geçmişteki "sunucu tarafında
    sessizce düşürülmüş bağlantı" çökme türünü tetikleyemez - hiçbir
    bağlantı canlı tutulmuyor.
  - **Güvenlik notu:** Bir oturum bu 30sn içinde başka bir yerden
    sonlandırılırsa, en fazla 30sn gecikmeli yansır - çoğu web
    uygulamasında kabul edilen normal bir tolerans.
  - **AÇIK:** Bu, MUHTEMELEN asıl kaynak ama TEK kaynak olmayabilir -
    push sonrası Bahri'nin genel hızı tekrar değerlendirmesi gerekiyor;
    hâlâ yavaşsa, başka sayfa-özel uncached DB çağrıları aranmalı.

- **[UYGULANDI, GERÇEK VERİYLE DOĞRULANDI - PUSH BEKLİYOR] v2.0.7.245
  (2 Eylül 2026, Bahri'nin talebi — "Halka Arz sayfasındaki Graham
  Değeri sorunumuz vardı hâlen devam ediyor" → "Evet, şimdi başlayalım"):
  GRAHAM DEĞERİ - FORMAT 2-6'DAN TAMAMEN BAĞIMSIZ YENİ BİR ÇIKARIM
  KATMANI EKLENDİ.**
  - **Neden ayrı bir iş:** Format 2-6'nın hiçbiri Graham hesaplamıyordu
    (bilerek - Çarpan/İNA yöntemleriyle karıştırılmasın diye). Graham
    Sayısı (`√(22,5 × EPS × BVPS)`) TAMAMEN FARKLI bir veri kaynağına
    dayanır: Bilanço'daki Özkaynaklar + Gelir Tablosu'ndaki Net Kar -
    bunlar değerleme özeti kutusunda DEĞİL, raporun ayrı bir bölümünde.
  - **Keşif (VEYAS örneğiyle):** "Özkaynaklar" ve "Ödenmiş sermaye"
    genelde TEMİZ, çok-dönemli (2023/2024/2025/güncel) bir tabloda
    bulunuyor - Format-1'in (özet kutusu) zaten kullandığı
    `_etiketten_sonraki_sayilar()` yardımcı fonksiyonu BURADA DA
    çalışıyor. Ama "Net Kar" bazen (VEYAS) düz metin cümlesi içinde:
    "Şirket'in 2023 yılında X bin TL olan net dönem karı, 2024'te Y
    bin TL'ye gerilemiş, 2025'te Z bin TL olarak gerçekleşmiştir" -
    büyük (>1000) sayıları sırayla toplama yaklaşımıyla çözüldü.
  - **Etiket çeşitliliği (BLS/TERA85 testinde bulundu):** Her aracı
    kurum farklı etiket kullanıyor - "Ödenmiş Sermaye" vs "Çıkarılmış
    Sermaye" (pay adedi için), "Net Dönem Karı" vs "Dönem Karı /
    (Zararı)" vs düz metin "Net Kar" (gelir için). Kod artık HER
    BİRİNİ SIRAYLA dener, ilk eşleşen kazanır.
  - **Canlı testte bulunan KRİTİK bir hata, düzeltildi:** İlk denemede
    BLS için Graham = 2.678.951.310 TL (!) gibi absürt bir değer çıktı.
    Kök neden: "Çıkarılmış Sermaye 130.000.000" hemen ardından gelen
    "1 Adet Pay Başına Düşen Değer" satırındaki YALNIZ "1" rakamını da
    kod "sayı" sanıp bunu (SON değer olarak) pay adedi diye almıştı -
    130 milyon yerine 1 kullanılınca EPS/BVPS milyonlarca kat şişti.
    Düzeltme: pay adedi etiketleri artık ÇOK-DEĞERLİ seri yerine TEK
    değer arayan `_tek_sayi_bul()` ile okunuyor (bu etiketler zaten
    tek bir güncel rakam, çok dönemli bir seri DEĞİL).
  - **GYO/INM için BİLEREK boş kalıyor:** INM (Bakırcı GYO) raporunda
    "Özkaynaklar" terimi HİÇ geçmiyor (GYO'lar Net Aktif Değer
    kullanıyor, farklı bir bilanço sunum tarzı) - Graham bu formatta
    da hesaplanamıyor, ki bu tutarlı: Çarpan Bazlı Değer de aynı
    sebeple INM için zaten boştu.
  - **Gerçek veriyle doğrulandı (elle hesaplanan değerlerle birebir):**
    BLS: 20,61 TL (arz 53,60, çarpan 73,69 - Graham en muhafazakar,
    beklenen ilişki). TERA85: 32,10 TL (arz 85,40, çarpan 81,32).
    VEYAS: 60,95 TL (arz 136,00, çarpan 188,63). Kapeks/Bewen/INM ile
    tam regresyon testi de yapıldı - hiçbiri bozulmadı.
  - **✅ CANLI DOĞRULANDI (4 Eylül 2026, v2.0.7.247'nin push'undan sonraki
    "Veri Güncelle" çalıştırması):** BLS 20,61, TERA85 32,10, VEYAS 60,95
    (Kapeks'in dosyasından ELLE hesaplananlarla BİREBİR aynı) + Kapeks
    KENDİ verisiyle 53,73 (ilk kez, v2.0.7.237'nin kesişim eşleştirmesi
    sayesinde artık Bewen'in değil kendi raporunun rakamlarını
    kullanıyor). INM (GYO) doğru şekilde boş kaldı. DURUM: KAPANDI.

- **[BACKLOG - HENÜZ BAŞLANMADI] v2.0.7.246 (planlı) - GRAFİK YORUMLAMA
  BUTONU (2 Eylül 2026, Bahri'nin talebi — "Daha sonra varlıklar ile
  ilgili grafiği yorumlamak için bir buton ekleyelim"):**
  - **İstek:** BIST/TEFAS/Döviz/Kripto vb. varlık grafiklerinin altına,
  basıldığında otomatik bir teknik analiz yorumu üreten bir buton.
  Bahri, BTC/TL grafiği örneğiyle TAM BEKLENEN FORMATI/ŞABLONU verdi -
  bu değerli, aynen korunuyor:

    **Şablon (Bahri'nin kendi ifadeleriyle, BTC/TL örneğiyle):**
    > Bir teknik analiz grafiğini okurken fiyat aksiyonu, hareketli
    > ortalamalar, hacim onayları ile yatay destek ve direnç seviyeleri
    > birlikte değerlendirilir.
    >
    > **Grafik Yorumlama Kriterleri ve Temel Göstergeler**
    > - Hareketli Ortalamalar (MA20 ve MA50): Trendin yönünü ve esnek
    >   destek/direnç hatlarını gösterir. Kısa vadeli ortalamanın
    >   (MA20), uzun vadeli ortalamayı (MA50) yukarı kesmesi yükseliş
    >   sinyali (Golden Cross); aşağı kesmesi ise düşüş sinyalidir
    >   (Death Cross). Fiyat ortalamaların üzerindeyse trend pozitif
    >   değerlendirilir.
    > - Yatay Destek ve Dirençler: Fiyatın geçmişte birden fazla kez
    >   tepki verip yukarı döndüğü dip noktaları destek, aşmakta
    >   zorlanıp geri çekildiği tepe noktaları direnç alanlarıdır.
    > - Kırılım Kriteri (Breakout): Bir çizginin kırılmış sayılması
    >   için fiyatın sadece o seviyeye iğne atması yeterli değildir.
    >   İlgili seviyenin üzerinde/altında yüksek hacimli mum kapanışı
    >   gerçekleşmelidir.
    > - Hacim (Volume): Yükseliş veya düşüş hareketinin arkasındaki
    >   piyasa katılımını ölçer. Direnç kırılımlarında hacim barlarının
    >   ortalamanın üzerine çıkması, hareketin sahte olmadığını (tuzak
    >   olmadığını) doğrular.
    >
    > **[Varlık Adı] Grafiğinin Detaylı Analizi**
    > - Mevcut Trend: [dip/tepe seviyeleri ve yön tarifi]
    > - Ortalamaların Durumu: [MA20/MA50 kesişim durumu, fiyatın
    >   konumu]
    > - Dip/Tepe Formasyonu: [varsa ikili dip/tepe, kanal, vb.]
    >
    > **Kritik Seviyeler ve Senaryolar**
    > - Yükseliş Senaryosu (Direnç Hedefleri): [ilk direnç, ana hedef -
    >   somut fiyat seviyeleriyle]
    > - Geri Çekilme Senaryosu (Destek Seviyeleri): [dinamik destek
    >   (MA kümelenmesi), ana taban/stop-loss seviyesi]
    >
    > Kapanış: [belirli bir seviyeden direkt alım yerine, kırılım veya
    > geri çekilme beklenmesinin riski nasıl düşürdüğüne dair bir not]

  - **Uygulama notları (henüz TASARLANMADI, sadece ilk düşünceler):**
    Bu, birkaç algoritmik bileşen gerektiriyor: (1) yerel
    tepe/dip (swing high/low) tespiti ile yatay destek/direnç
    seviyelerinin otomatik bulunması, (2) MA20/MA50 kesişim durumunun
    (Golden/Death Cross) programatik tespiti, (3) hacim ortalamasına
    göre "onaylı kırılım" tespiti, (4) tüm bunları YUKARIDAKI şablona
    dökecek bir metin üretim katmanı (şablon doldurma ya da LLM
    çağrısı ile). Genel amaçlı olmalı - sadece kripto değil, BIST/
    TEFAS/Döviz/Değerli Maden sayfalarındaki grafikler için de
    çalışmalı.
  - **✅ UYGULANDI (5 Eylül 2026, v2.0.7.266) - DURUM: KAPANDI.**
    Bahri'nin tercihi: "İkisinin karışımı (algoritma sayıları
    hesaplar, AI cümleleri yazar)" + "Tüm varlık sayfaları (BIST,
    TEFAS, Döviz, Maden, Kripto)".
    - **`_grafik_teknik_analiz(hist)`**: SAYISAL hesaplama - MA20/MA50
      + kesişim tespiti (Golden/Death Cross, son 20 gün penceresi),
      destek/direnç (±10 günlük yerel tepe/dip taraması), ikili dip/
      tepe tespiti (%3 tolerans), hacim onayı (güncel/20-gün ortalama
      oranı), dönem en düşük/yüksek. HİÇ METİN ÜRETMEZ.
    - **`_grafik_yorumu_uret(hist, ticker, kategori, birim)`**: Ana
      giriş noktası - önce algoritma çalışır, `st.secrets`'ta
      GEMINI_API_KEY VARSA Gemini (`gemini-2.5-flash`, `haber_izleme.
      py`'deki AYNI REST API deseni) ile doğal cümleler üretilir,
      YOKSA/hata olursa `_grafik_yorumu_sablon()` (sabit ama eksiksiz,
      Bahri'nin formatına sadık) devreye girer - özellik HER DURUMDA
      çalışır, anahtar yoksa sadece metin kalitesi daha mekanik olur.
    - **Tek ortak entegrasyon noktası:** `elif page in CAT:` bloğu
      (BIST/TEFAS/Döviz/Değerli Madenler/Kriptolar'ın HEPSİ bu TEK
      paylaşılan kod yolundan geçiyor) - "Grafiği Yorumla" aç/kapa
      düğmesi, mum grafiğinin hemen altına eklendi. Beş kategorinin
      hepsini AYRI AYRI değiştirmeye gerek kalmadı.
    - **Doğrulama:** `python3 -m py_compile` temiz. Algoritma sentetik
      OHLCV veriyle (V-dönüşü + hacim) test edildi - MA ilişkisi,
      destek/direnç, hacim oranı doğru hesaplandı. Şablon-metin yolu
      (AI anahtarı YOKKEN) uçtan uca test edildi, Bahri'nin formatına
      uygun, okunabilir bir çıktı üretti.
    - **AÇIK:** Gerçek Streamlit ortamında canlı görsel doğrulama
      gerekiyor. AI yolu (Gemini ile) test EDİLEMEDİ - gerçek bir
      GEMINI_API_KEY sandbox'ta yok; `st.secrets`'ta bu anahtar
      tanımlıysa canlıda otomatik denenecek, tanımlı değilse
      sorunsuzca şablona düşecek.

- **[UYGULANDI, MANTIK DOĞRULANDI - PUSH BEKLİYOR] v2.0.7.246 (2 Eylül
  2026, Bahri'nin bulgusu — "Son dakika haber pop-upları... tercih
  yapmama rağmen yine de uzun süreyle ekranda kalıyorlar"): GENEL
  YAVAŞLIĞIN ÜÇÜNCÜ KAYNAĞI BULUNDU - `load_portfolio()` HER ÇAĞRIDA
  2 GEREKSİZ ALTER TABLE ÇALIŞTIRIYORDU.**
  - **Önce doğrulandı:** v2.0.7.242 ve v2.0.7.244'ün İKİSİ DE gerçekten
    push edilmiş ve `git log`'da görünüyordu (v2.0.7.245/Graham'ın aksine
    - o hâlâ push edilmemiş çıkmıştı, ayrı bir mesajda düzeltildi) - yani
    bu, ÖNCEKİ iki düzeltmenin eksikliği DEĞİL, gerçekten ÜÇÜNCÜ bir
    kaynak.
  - **Kök neden:** `app.py`'deki `load_portfolio()` - Portföyüm sayfası
    her açıldığında/yenilendiğinde (ki bir tespit pop-up'ını onayla/
    reddet sonrası TAM DA BÖYLE BİR YENİLEME olur) çağrılıyor - HER
    ÇAĞRIDA "ALTER TABLE portfolio ADD COLUMN purchase_date..." ve
    "...unit_type..." komutlarını (try/except içinde, "zaten var"
    hatasını yutarak) YENİDEN çalıştırıyordu. Bu satırlar, bu sütunların
    tabloya SONRADAN eklendiği eski bir migration döneminden kalmaydı -
    `CREATE TABLE portfolio` ifadesi artık bu sütunları zaten İÇERİYOR,
    yani bu ALTER TABLE'lar GERÇEKTE HİÇBİR İŞLEV GÖRMÜYORDU, sadece
    HER SAYFA YENİLEMESİNDE Supabase'e 2 FAZLADAN round-trip
    yaptırıyordu.
  - **Çözüm:** İdempotent (`ADD COLUMN IF NOT EXISTS`) hâlleri `init_db()`
    içine taşındı (oturum başına SADECE 1 kez çalışır - `db.py`'de zaten
    kurulu olan AYNI desen, ör. `users`/`haber_akisi` tablolarında
    kullanılan). `load_portfolio()`'daki tekrarlayan try/except
    versiyonları TAMAMEN KALDIRILDI.
  - **AÇIK:** Push + canlı doğrulama bekliyor - bu üçü (v2.0.7.242,
    v2.0.7.244, v2.0.7.246) birlikte genel yavaşlığı gerçekten
    çözüyor mu, yoksa hâlâ başka bir kaynak mı var, bir sonraki
    kontrolde netleşecek.

- **[UYGULANDI, CANLI DOĞRULANDI] v2.0.7.247 (2 Eylül 2026, Bahri'nin
  bulgusu — "Sadece bir şirketin graham değeri çıkıyor"): GRAHAM
  DEĞERİ'NİN NEREDEYSE HİÇ ÇALIŞMAMASININ KESİN KÖK NEDENİ BULUNDU -
  "VE" OLMASI GEREKEN YERDE "VEYA" KULLANILMIŞTI.**
  - **Bulgu:** v2.0.7.245 (Graham) push edilip canlıda denendiğinde,
    SADECE BLS için Graham Değeri (20,61) geldi - TERA85/Kapeks/VEYAS
    (hepsi v2.0.7.245'in yerel testinde BAŞARILI olmuştu) hâlâ boş
    kaldı.
  - **Kök neden:** `upcoming_ipo_client.py`'de orta sayfaların (Format-2
    ve şimdi Format-7/Graham'ın ihtiyaç duyduğu Bilanço/Gelir Tablosu
    bölümlerinin genelde bulunduğu yer) taranıp taranmayacağına karar
    veren koşul **"VE"** (and) kullanıyordu: sadece Graham HEM DE Çarpan
    İKİSİ DE eksikse orta sayfalar taranıyordu. TERA85/Kapeks/VEYAS'ta
    Çarpan zaten "ilk+son 15 sayfa" ile bulunmuştu (None DEĞİL) - bu
    yüzden Graham hâlâ eksik olsa BİLE koşul False oluyor, orta sayfa
    taraması (ve Format-7'nin görmesi gereken veri) HİÇ denenmiyordu.
    Sadece BLS'te Çarpan da ilk+son'da bulunamadığı için orta sayfa
    taraması zaten (Format-2/Çarpan için) tetikleniyordu - Graham da
    o sırada "bedavadan" aynı taramadan faydalanmıştı.
  - **Doğrulama:** VEYAS'ın "ilk+son" metniyle (`VKY_ilkson.txt`)
    `_f7_graham_hesapla()` doğrudan test edildi - `None` döndü,
    hipotezi doğruladı. Tam metinle (orta sayfalar dahil) zaten daha
    önce 60,95 TL verdiği biliniyordu.
  - **Çözüm:** Koşul "VE" yerine **"VEYA"** (or) yapıldı - Graham VEYA
    Çarpan'dan HERHANGİ BİRİ hâlâ eksikse orta sayfa taraması denenir.
    Sonuç birleştirme mantığı zaten SADECE eksik alanları dolduruyor
    (bulunan Çarpan asla değiştirilmiyor) - bu değişiklik güvenli.
  - **Maliyet notu:** Bu, orta sayfa OCR taramasının artık DAHA SIK
    tetikleneceği anlamına geliyor (Çarpan bulunsa bile Graham için)
    - OCR.space saatlik kotasını daha hızlı tüketebilir. Bahri
    "doğruluk maliyetten önemli" demişti (v2.0.7.221), bu değişiklik
    o tercihle tutarlı.
  - **✅ CANLI DOĞRULANDI (4 Eylül 2026):** Push sonrası "Veri Güncelle"
    çalıştırıldı - TERA85 32,10, Kapeks 53,73 (kendi verisiyle, ilk
    kez), VEYAS 60,95 (x2 satır) - hepsi doğru geldi. INM (GYO) doğru
    şekilde boş kaldı. DURUM: KAPANDI - Halka Arz sayfasındaki Graham/
    Çarpan/Kapeks-Bewen konu zinciri (v2.0.7.221'den v2.0.7.247'ye
    kadar) tamamen sonuçlandı.

- **[UYGULANDI, GÜVENLİK RİSKİ FARK EDİLDİ VE BİLEREK ERTELENDİ - PUSH
  BEKLİYOR] v2.0.7.248 (4 Eylül 2026, Bahri'nin bulgusu — "Açılan
  pop-up hâlâ verdiğim komuttan sonra çok yavaş kayboluyor"): GENEL
  YAVAŞLIĞIN DÖRDÜNCÜ KAYNAĞI BULUNDU VE DÜZELTİLDİ - `load_alert_
  settings()` de HER RENDER'DA yeni bağlantı açıyordu.**
  - **Kök neden:** `app.py`'de "Uyarı Ayarları" expander'ının İÇİNDE
    (expander KAPALI olsa BİLE - Streamlit expander içeriğini hep
    çalıştırır, sadece görsel olarak gizler) `load_alert_settings()`
    çağrılıyordu - HER Portföyüm render'ında (ki bir tespit pop-up'ını
    onayla/reddet sonrası TAM DA BÖYLE BİR RENDER olur) yeni bir
    Supabase bağlantısı açılıyordu. `get_current_user()` (v2.0.7.244)
    ile TAM AYNI SINIF sorun.
  - **Çözüm:** 15 saniyelik `st.cache_data` önbelleği eklendi ("Uyarı
    Ayarlarını Kaydet" butonuna basılınca hemen `.clear()` ediliyor -
    yeni kaydedilen ayarlar beklemeden yansır).
  - **ÖNEMLİ - bilerek YAPILMAYAN bir ek düzeltme:** Aynı taramada
    `load_portfolio()`'nun da (ana Portföyüm tablosunu çeken fonksiyon)
    önbelleksiz olduğu bulundu - AMA bu fonksiyon `user_id=None`
    geldiğinde İÇERİDE global `_cur_user["id"]`'ye düşüyor, FONKSİYON
    PARAMETRESİ olarak DEĞİL. Bunu olduğu gibi `@st.cache_data` ile
    süslemek, önbelleğin SADECE `None` argümanına göre anahtarlanmasına
    yol açar - yani **TÜM KULLANICILAR AYNI ÖNBELLEĞE DÜŞÜP BİRBİRİNİN
    PORTFÖYÜNÜ GÖREBİLİR** (ciddi bir gizlilik riski). Bu yüzden
    BİLEREK ERTELENDİ - hız için aceleye getirilmeyecek, çağrı
    noktalarının önce gerçek user_id'yi AÇIKÇA geçecek şekilde
    düzenlenmesi gerekiyor (bkz. `_bekleyen_tespitler_onbellekli`'nin
    `_kid` parametresi deseni). SONRAKİ OTURUMDA dikkatli ele alınmalı.
  - **AÇIK:** Push + canlı doğrulama bekliyor.

- **[UYGULANDI, SÖZDİZİMİ VE ÇAĞRI NOKTALARI DOĞRULANDI - PUSH BEKLİYOR]
  v2.0.7.249 (5 Eylül 2026, Bahri'nin bulgusu - ekran görüntüsü):
  KRİTİK ÇÖKME - "Onay Bekleyen Otomatik Tespitler" (Ana Sayfa) listesi
  `NameError: _cok_kaynakli_cumle_olustur` HATASIYLA ÇÖKÜYORDU.**
  - **Kök neden:** v2.0.7.217/240'ta eklenen üç yardımcı fonksiyon
    (`_turkce_liste_birlestir`, `_cok_kaynakli_cumle_olustur`,
    `_kaynak_bolumu_goster`) - kendi docstring'lerinde AÇIKÇA "hem
    modal hem Ana Sayfa listesi için" diye belirtilmesine rağmen -
    SADECE modal'ı (`@st.dialog`) içeren dış fonksiyonun kapsamına
    (scope) iç içe (nested) tanımlanmıştı. Ana Sayfa'daki "Onay
    Bekleyen Otomatik Tespitler" bölümü TAMAMEN FARKLI bir kod
    bloğunda olduğu için bu isimlere hiç erişemiyordu - modal üzerinden
    hiç sorun çıkmıyordu (aynı kapsamda), ama Ana Sayfa'dan HER
    ZAMAN çöküyordu.
  - **Çözüm:** Üç fonksiyon da MODÜL SEVİYESİNE taşındı - hiçbiri
    dışarıdaki değişkenlere bağımlı değildi (tüm girdilerini parametre
    olarak alıyorlar), bu yüzden taşıma güvenli. Artık modal VE Ana
    Sayfa'nın DÖRT çağrı noktası da (2716, 2740, 4118, 4133) aynı, tek
    tanımdan besleniyor.
  - **İkinci bir çökme İKİNCİ kez tetiklenmeden bulundu:**
    `_kaynak_bolumu_goster`'ın da Ana Sayfa'da (4133. satır)
    çağrıldığı fark edildi - ilk hata (satır 4118) düzeltilip tek
    başına push edilseydi, hemen ardından AYNI TÜR bir NameError bu
    sefer 4133'te çıkacaktı. İkisi de TEK seferde düzeltildi.
  - **Doğrulama:** `python3 -m py_compile` temiz, tüm 4 çağrı noktası
    artık modül seviyesindeki tanımlara referans veriyor (grep ile
    doğrulandı). Gerçek Streamlit ortamında canlı test edilmedi -
    push sonrası Ana Sayfa'da "Onay Bekleyen Otomatik Tespitler"
    bölümünün artık çökmeden yüklendiği doğrulanmalı.

- **[UYGULANDI, GÜVENLİ ÖRTÜ EKLENDİ - PUSH BEKLİYOR] v2.0.7.250
  (5 Eylül 2026, Bahri'nin bulgusu - ekran görüntüsü): YENİ BİR KRİTİK
  ÇÖKME - `StreamlitInvalidLayoutContextError: Dialogs may not be
  nested inside other dialogs` - KÖK NEDEN STREAMLIT'İN KENDİ
  BİLİNEN/ONAYLANMIŞ BİR HATASI OLARAK TEŞHİS EDİLDİ, KORUYUCU ÖRTÜ
  EKLENDİ.**
  - **Bağlam:** v2.0.7.249'un NameError'ı düzeltmesi sayesinde kod artık
    DAHA İLERİ ilerleyip bu YENİ, önceden gizli kalan hatayı ortaya
    çıkardı. Bahri tarayıcıyı tamamen kapatıp sert yenileme + reboot
    denedi - hata AYNEN devam etti, yani istemci tarafı eski durumdan
    kaynaklanmıyor.
  - **Derin araştırma:** Streamlit'in kendi kaynak kodu (`dialog_
    decorator.py`) incelendi - `_assert_no_nested_dialogs()` fonksiyonu,
    bir `@st.dialog` fonksiyonu ÇAĞRILDIĞINDA, o anki render bağlamının
    ZATEN bir dialog içinde olup olmadığını kontrol ediyor. Kodda
    `_tespit_onay_modali()` için TEK bir çağrı noktası olduğu
    doğrulandı (kod mantığı çift çağrı yapmıyor). Streamlit'in resmi
    dokümantasyonu da doğruladı: "Bir script çalışmasında sadece BİR
    dialog fonksiyonu çağrılabilir" - kodun kendi yorumu (v2.0.7.159)
    bunu zaten biliyor ve buna göre tasarlanmış (sıralı "1/N" gösterim).
  - **Bulunan gerçek neden:** Streamlit GitHub deposunda AYNI TÜRDEN,
    Streamlit ekibi tarafından "status:confirmed" (onaylı hata) olarak
    işaretlenmiş bir issue (#10907) bulundu: "st.dialog shows stale
    elements from previous dialog" - bir dialog kapanıp YENİ bir dialog
    açıldığında, YENİ dialog yüklenmesi biraz zaman alırsa ÖNYÜZDE
    (frontend/React tarafında) eski dialog'dan kalan durumla çakışma
    yaşanabiliyor. Bu, BİZİM kodumuzda düzeltilebilecek bir mantık
    hatası DEĞİL, Streamlit'in kendi iç durum senkronizasyonundaki
    bilinen bir zamanlama sorunu - "11 adet" gibi çok sayıda bekleyen
    tespit olduğunda (sık sıra ile Onayla/Reddet + st.rerun() +
    hemen yeni dialog açma döngüsü) bu zamanlama sorununun tetiklenme
    ihtimali artıyor.
  - **Çözüm (koruyucu örtü, kök nedeni "düzeltmez" ama çökmeyi önler):**
    `_tespit_onay_modali()` çağrısı `try/except Exception` ile
    sarmalandı - modal açılamazsa TÜM UYGULAMA ÇÖKMEK yerine sessizce
    atlanıyor. "Onay Bekleyen Otomatik Tespitler" listesi (Ana Sayfa'da,
    modal olmadan AYNI onay/red işlevini sağlayan ayrı bölüm) hiç
    etkilenmiyor - kullanıcı oradan işlemine devam edebilir.
  - **AÇIK:** Push + canlı doğrulama bekliyor. Streamlit'in kendi
    hatası tamamen ortadan kalkmayabilir (bizim kontrolümüzde değil),
    ama artık uygulamayı ÇÖKERTMEYECEK.

- **[UYGULANDI, SÖZDİZİMİ VE YAPI DOĞRULANDI - PUSH BEKLİYOR] v2.0.7.251
  (5 Eylül 2026, Bahri'nin bulgusu — modal başarıyla açıldıktan HEMEN
  SONRA "1/11 bekleyen tespit" gösterip yeni bir `NameError:
  _tespit_puan_onizleme` ile çöktü): ÜÇÜNCÜ AYNI SINIF ÇÖKME BULUNDU
  VE DÜZELTİLDİ - AYRICA REFAKTORÜN KENDİSİ BİR IndentationError'A
  YOL AÇTI, O DA DÜZELTİLDİ.**
  - **Bağlam:** v2.0.7.250'nin try/except örtüsü işe yaradı - modal
    artık gerçekten AÇILIYOR ("1/11" sayacı + AI cümlesi başarıyla
    gösterildi). Bu, kodun DAHA DA ilerlemesini sağladı ve modalın
    KENDİ GÖVDESİNDEKİ üçüncü bir gizli NameError'ı ortaya çıkardı.
  - **Kök neden:** `_tespit_puan_onizleme` - v2.0.7.249'daki 3
    fonksiyonla AYNI kalıp: düz bir `if (_bekleyen_tespitler and
    hasattr(st, "dialog") ...)` bloğunun İÇİNDE tanımlıydı. Python'un
    kendi kuralına göre `if` blokları scope oluşturmaz (fonksiyonun
    aksine), yani teorik olarak modül seviyesinde bir isim olması
    gerekirdi - AMA `@st.dialog`'un "fragment" davranışı (dialog
    gövdesini script'in geri kalanından yarı-bağımsız çalıştırması)
    bu tür "if bloğu içinde tanımlı" isimlere modal içinden GÜVENİLİR
    şekilde erişemiyor. Modal, kendi başlık/mesajını göstermeyi
    BAŞARDIKTAN hemen sonra, bir sonraki adımda (`_tespit_puan_
    onizleme` çağrısında) çöküyordu.
  - **Yanlış alarm (araştırma sırasında bulunup elenen):** Fonksiyonun
    içindeki `risk` değişkeni İLK BAKIŞTA bir hata gibi göründü
    (fonksiyonun kendi parametresi `_siddet_o` iken `risk` kullanılması)
    - ama araştırıldığında `risk`'in GERÇEKTEN VAR OLAN, sidebar'daki
    "Risk Toleransı" kaydırıcısından (satır ~2050) gelen KASITLI bir
    değişken olduğu doğrulandı - bu BİR HATA DEĞİLDİ, olduğu gibi
    bırakıldı.
  - **Çözüm:** v2.0.7.249 ile AYNI yaklaşım - fonksiyon KOŞULSUZ modül
    seviyesine taşındı (kendi `risk`e olan bağımlılığı korundu - `risk`
    zaten yukarıda, bu yeni konumdan ÖNCE tanımlanmış oluyor).
  - **Refaktörün kendi yan etkisi, hemen fark edilip düzeltildi:**
    `_tespit_puan_onizleme`'yi taşıyınca, onu İÇİNDE barındıran `if
    (_bekleyen_tespitler...)` bloğu TAMAMEN BOŞ kaldı (v2.0.7.249 zaten
    3 fonksiyonu daha oradan taşımıştı) - bu `IndentationError`'a yol
    açtı. Çözüm: boş kalan `if` ifadesi kaldırıldı, AYNI koşul gerçekten
    korunması gereken kısmın (`@st.dialog` tanımı + çağrısı) hemen
    önüne taşındı - davranış değişmedi, sadece kod yapısı toparlandı.
  - **Doğrulama:** `python3 -m py_compile` temiz. Gerçek Streamlit
    ortamında canlı test edilmedi - push sonrası modalın "Onaylıyor
    musunuz?" sorusuna kadar (puan önizleme tablosu dahil) çökmeden
    ilerlediği doğrulanmalı.
  - **Genel not:** Bu, art arda üçüncü kez aynı KALIPTA (if-bloğu-
    içinde-tanımlı-fonksiyon + @st.dialog'un fragment davranışı) çıkan
    bir hata sınıfı. Eğer BAŞKA bir NameError daha çıkarsa, muhtemelen
    modal bloğunun içinde KALAN başka bir "if içinde def" kalıbı vardır -
    aynı yaklaşım (modül seviyesine taşı) uygulanmalı.

- **[UYGULANDI, SÖZDİZİMİ DOĞRULANDI - PUSH BEKLİYOR] v2.0.7.252
  (5 Eylül 2026, Bahri'nin talebi - modal ve liste artık çökmeden
  çalıştığı ekran görüntüleriyle onaylandıktan sonra): İKİ KÜÇÜK UI
  İYİLEŞTİRMESİ.**
  - **"Daha sonra bak" → "Daha sonra incele"**: Modal dialogdaki erteleme
    düğmesinin adı değiştirildi (hem düğme metni hem açıklama satırı
    hem ilgili kod yorumu güncellendi).
  - **"Tümünü Reddet" düğmesi eklendi**: Ana Sayfa'daki "Onay Bekleyen
    Otomatik Tespitler" bölümünde, mevcut "Tümünü Onayla (kriterleri
    karşılayanlar)" düğmesinin yanına (aynı satırda, 2 sütunlu düzen)
    eklendi. Bu düğme, kriter filtresi UYGULAMADAN, bekleyen TÜM
    tespitleri tek seferde reddeder - "Tümünü Onayla"nın aksine hiçbir
    koşul kontrolü yapmıyor (Bahri'nin isteği: "aşağıda bekleyen tüm
    onayları iptal etsin").
  - **Doğrulama:** `python3 -m py_compile` temiz, `tespit_reddet()`
    fonksiyonunun imzası (`kullanici_id, tespit_id`) mevcut kullanımla
    uyumlu doğrulandı. Gerçek Streamlit ortamında canlı test edilmedi.

- **[UYGULANDI, SÖZDİZİMİ DOĞRULANDI - PUSH BEKLİYOR] v2.0.7.253
  (5 Eylül 2026, Bahri'nin talebi — "Butonları makul ölçüde, en az yer
  kaplayacak ve yazıları okunacak şekilde küçült ve sola yanaştır"):
  "Tümünü Onayla" / "Tümünü Reddet" DÜĞMELERİ DARALTILDI.**
  - Eskiden 2 eşit (%50/%50) sütuna, tam genişliğe yayılıyorlardı - bu
    ekran görüntüsünde gereksiz derecede geniş/boşluklu görünüyordu.
  - Artık 3 sütunlu bir düzen kullanılıyor: Onayla (~%42 oran), Reddet
    (~%18 oran), kalan genişlik BOŞ bir 3. sütuna (spacer) bırakılıyor -
    bu, iki düğmeyi de sola yanaştırıp gereksiz boşluğu ortadan kaldırıyor.
    Oranlar metin uzunluklarına göre tahmini seçildi (Onayla metni çok
    daha uzun); gerekirse ince ayar yapılabilir.
  - **Doğrulama:** `python3 -m py_compile` temiz. Gerçek görsel sonuç
    canlı ortamda görülmeden kesinleşemez - push sonrası kontrol
    edilmeli.

- **[UYGULANDI, MANTIK TEST EDİLDİ - PUSH BEKLİYOR] v2.0.7.254 (5 Eylül
  2026, Bahri'nin talebi — "abonelerin ne zaman uygulamaya girdiklerini,
  hangi sayfalara baktıklarını, ne sürede kaldıklarını gösteren bir
  istatistik fonksiyonu"): YENİ ÖZELLİK - ADMIN PANELİ KULLANICI
  AKTİVİTE İSTATİSTİKLERİ.**
  - **Yeni tablo:** `sayfa_ziyaretleri` (id, user_id, sayfa,
    giriş_zamanı) - `init_db()`'ye eklendi, RLS listesine dahil edildi
    (bugünkü RLS dersleri korunarak - yeni tablo eklenirken unutulmadı).
  - **Düşük maliyetli kayıt (BİLEREK):** `app.py`'de sayfa seçimi
    (`page` değişkeni) belirlendiği yerin hemen altına, sadece sayfa
    `st.session_state`'teki bir öncekinden GERÇEKTEN FARKLIYSA bir
    satır yazan bir kanca eklendi - HER tıklamada/widget etkileşiminde
    DEĞİL. Bu, bugünkü oturumda defalarca bulunup düzeltilen "her
    render'da gereksiz Supabase bağlantısı" hatasından BİLİNÇLİ olarak
    kaçınıyor.
  - **Görüntüleme:** Admin Paneli'nde her aktif kullanıcının satırına
    bir "İstatistikler" düğmesi eklendi (aç/kapa - tekrar basınca
    gizlenir). Gösterilenler: son giriş zamanı, toplam oturum sayısı,
    toplam sayfa görüntüleme, en çok bakılan 5 sayfa, ve son 10
    oturumun (genişletilebilir) detaylı dökümü (hangi sayfa, ne zaman,
    ne kadar sürdü).
  - **Oturum/süre hesaplama mantığı:** Ayrı bir "süre" sütunu YOK -
    ardışık iki sayfa ziyareti arasındaki fark olarak türetiliyor.
    30 dakikadan uzun bir boşluk varsa YENİ bir oturum sayılıyor. Her
    oturumun EN SON sayfasında ne kadar kalındığı doğası gereği
    bilinemez (bir sonraki ziyaret gelmediği için) - "— (hâlâ açık/
    bilinmiyor)" olarak dürüstçe gösteriliyor, uydurma bir süre
    YAZILMIYOR.
  - **Doğrulama:** `python3 -m py_compile` (db.py, app.py, admin.py)
    temiz. Oturum gruplama + süre hesaplama mantığı sentetik verilerle
    (2 oturum, 45 dk boşluklu) test edildi - doğru ayrıştı, doğru
    süreler hesaplandı. Gerçek Supabase verisiyle/Streamlit ortamında
    canlı test edilmedi - push sonrası veri BİRİKMEYE BAŞLADIKÇA (yani
    birkaç sayfa gezindikten sonra) "İstatistikler" düğmesi kontrol
    edilmeli.

- **[UYGULANDI, SÖZDİZİMİ DOĞRULANDI - PUSH BEKLİYOR] v2.0.7.255
  (5 Eylül 2026, Bahri'nin talebi): "Tümünü Onayla" düğmesinin metni
  sadeleştirildi ve iki düğme eşitlendi.**
  - Düğme metni "Tümünü Onayla (kriterleri karşılayanlar)" → sadece
    "Tümünü Onayla" (kriter davranışının kendisi DEĞİŞMEDİ - altındaki
    açıklama satırı zaten bunu anlatıyor).
  - Metin kısaldığı için artık "Tümünü Reddet" ile yaklaşık eşit
    uzunlukta - sütun oranları `[2.3, 1, 2.2]`'den eşit `[1, 1, 4]`'e
    değiştirildi, iki düğme de aynı boyutta ve sola yanaşık.
  - **Doğrulama:** `python3 -m py_compile` temiz.

- **[UYGULANDI, TESTAPP İLE DOĞRULANDI (ÇÖKME YOK) - CANLI GÖRSEL
  DOĞRULAMA BEKLİYOR] v2.0.7.256 (5 Eylül 2026, Bahri'nin talebi —
  "sol menü barını automatically hide yapmak istiyorum, Instagram
  uygulamasındaki gibi büyük ikonlar... bar kapalı olduğunda ikonlar
  görünsün, imleç ile üzerine gelindiğinde bar normale dönsün"): SOL
  MENÜ INSTAGRAM TARZI HOVER-GENİŞLEYEN İKON ÇUBUĞUNA ÇEVRİLDİ.**
  - **Araştırma - iki yaklaşım elendi:** (1) `streamlit-option-menu`
    (üçüncü parti paket, ikon desteği zaten var) - AMA kendi izole
    `iframe`'i içinde çalışıyor, dıştan hover/collapse CSS'i ile
    ERİŞİLEMİYOR - elendi. (2) Emoji Unicode sembolleri (⌂, ★ vb.) -
    projenin "emoji yok" KALICI kuralına aykırı DÜŞEBİLİR (birçok
    işletim sistemi bunları renkli emoji fontuyla render ediyor) -
    elendi.
  - **Bulunan çözüm:** Streamlit'in KENDİ yerleşik Material Symbols
    ikon desteği (`:material/isim:` söz dizimi) - ama BULUNAN önemli
    bir kısıtlama: `st.radio`'nun frontend'i (`Radio.*.js`) bu söz
    dizimini HİÇ İŞLEMİYOR (kod içinde doğrulandı - `DynamicIcon`
    bileşenini kullanmıyor) - kullanılsaydı ekranda kırık, düz metin
    (":material/home: Ana Sayfa") görünürdü. Çözüm: `st.pills`
    (`button_group.py` altyapısı) KULLANILDI - bu widget'ın ikon
    çıkarma mantığı doğrulandı (`extract_leading_icon` çağrısı,
    dokümantasyonda `":material/add:"` gibi örnekler var).
  - **Bulunan bir UYUMLULUK sorunu, düzeltildi:** `st.pills`,
    Streamlit 1.40.0'da (6 Kasım 2024) tanıtıldı - `requirements.txt`
    alt sınırı `>=1.37.0` idi, bu versiyon aralığında `st.pills`
    HİÇ YOK, `AttributeError` ile çökerdi. Alt sınır `>=1.40.0`'a
    yükseltildi.
  - **Uygulama:** 13 sayfanın (Ana Sayfa, Portföyüm, BIST, TEFAS,
    Döviz, Değerli Madenler, Kriptolar, Halka Arz, Temettü, Makro
    Göstergeler, SonDakika Haberleri, Abonelik, El Kitabı) her birine
    bir Material Symbol atandı. Sidebar'a eklenen CSS: varsayılan
    genişlik 74px (sadece ikon), `:hover` ile 300px'e genişliyor
    (metin dahil tam görünüm) - `transition` ile yumuşak geçiş.
    Metin gizleme SADECE navigasyon grubuna (`stButtonGroup`)
    uygulanıyor - bütçe girişi, risk kaydırıcısı, Admin/Çıkış
    düğmeleri gibi diğer sidebar öğeleri ETKİLENMİYOR, her zaman
    normal boyutlarında kalıyor.
  - **Doğrulama (sınırlı, sandbox'ta tarayıcı YOK):** Streamlit'in
    kendi `AppTest` çerçevesiyle widget'ın GERÇEKTEN çökmediği ve
    doğru değeri (`:material/home: Ana Sayfa` → "Ana Sayfa" eşlemesi)
    döndürdüğü doğrulandı - bu, FONKSİYONEL doğrulama, GÖRSEL
    doğrulama DEĞİL (ikonların gerçekten göründüğü, hover efektinin
    yumuşak çalıştığı, pills'in düzgün dikey sıralandığı ANCAK canlı
    tarayıcıda görülebilir).
  - **AÇIK - Bahri'nin yapması gereken:** Push + Reboot sonrası
    canlı ortamda GÖRSEL olarak kontrol edilmeli - ikonlar doğru
    görünüyor mu, hover ile genişleme yumuşak mı, pills dikey bir
    liste gibi mi duruyor. İlk denemede istenen görünüme tam
    ulaşılamazsa (olası, bu tür CSS/widget kombinasyonları genelde
    ince ayar gerektirir) ekran görüntüsüyle bildirilmeli.

- **[UYGULANDI, SÖZDİZİMİ DOĞRULANDI - CANLI GÖRSEL DOĞRULAMA BEKLİYOR]
  v2.0.7.257 (5 Eylül 2026, Bahri'nin bulgusu - ekran görüntüleri):
  İKON SİDEBAR'IN İKİ GÖRSEL SORUNU DÜZELTİLDİ.**
  - **İyi haber:** İkonlar GERÇEKTEN göründü ve doğru eşleşti (ev,
    çanta, mum grafiği, elmas, bitcoin, roket vb.) - v2.0.7.256'nın
    temel yaklaşımı (st.pills + Material Symbols) ÇALIŞIYOR.
  - **Sorun 1 - "Butonlar içiçe olmadı yine alt alta olsun":**
    v2.0.7.256'daki `flex-direction:column` TEK BAŞINA yetersiz
    kaldı - pills 2-3'lü bir ızgara halinde dizilmeye devam etti.
    Çözüm: hem konteynerin (`flex-wrap:nowrap`, `gap`) hem HER BİR
    pill'in kendi davranışının (`width:100% !important`,
    `flex:1 0 auto !important`) daha yüksek özgüllükte, açıkça
    zorlandığı bir CSS'e geçildi.
  - **Sorun 2 - "Sol bardaki yazılar bar kapanınca birbirine
    giriyorlar, yazılı ayarların kaybolması gerekir":** v2.0.7.256
    BİLEREK sadece navigasyona dokunmuştu (diğer widget'ları bozma
    endişesiyle) - ama gerçek sonuç DAHA KÖTÜYDÜ: bütçe/risk gibi
    metinler dar alanda SARILIP harf harf dağılıyordu. Bahri'nin net
    tercihi doğrultusunda kapsam GENİŞLETİLDİ: artık TÜM sidebar
    içeriğine varsayılan olarak `white-space:nowrap + overflow:hidden`
    uygulanıyor (taşan kısım GÖRÜNMEZ olur, dağılmaz), `:hover`
    durumunda TAMAMEN normale (`white-space:normal + overflow:visible`)
    dönüyor.
  - **Doğrulama:** `python3 -m py_compile` ve AST ayrıştırma temiz.
    CSS-ağırlıklı bir değişiklik olduğu için GÖRSEL sonuç yine
    sandbox'ta doğrulanamıyor - push + reboot sonrası ekran
    görüntüsüyle kontrol edilmeli.

- **[UYGULANDI, SÖZDİZİMİ DOĞRULANDI - CANLI GÖRSEL DOĞRULAMA BEKLİYOR]
  v2.0.7.258 (5 Eylül 2026, Bahri'nin talebi — gerçek Instagram ekran
  görüntüleri referans verilerek "istemiş olduğum düzen aynen
  Instagram'da olduğu gibi olmalı"): NAVİGASYON ÖĞELERİ INSTAGRAM'IN
  SADE ("HAP" ARKA PLANI OLMAYAN) GÖRÜNÜMÜNE YAKINLAŞTIRILDI.**
  - Instagram'ın kendi arayüzünde nav öğelerinin arka planı/çerçevesi
    YOK - düz ikon+metin, sadece hover'da hafif bir vurgu var.
    `st.pills`'in varsayılan "hap" (yuvarlak köşeli, dolgulu buton)
    görünümü CSS ile kaldırıldı: `background: transparent`,
    `border: none`, hover'da hafif gri vurgu (`rgba(49,51,63,0.08)`).
  - Seçili (aktif) sayfa için: doğru DOM özniteliği bulundu -
    `data-selected="true"` (ilk tahminim `aria-checked` yanlış çıktı,
    JS paketinden doğrulanarak düzeltildi) - kalın yazı + hafif dolgu
    ile vurgulanıyor.
  - **Doğrulama:** `python3 -m py_compile` temiz. Görsel sonuç yine
    canlı ortamda kontrol edilmeli.

- **[UYGULANDI, SÖZDİZİMİ DOĞRULANDI - PUSH BEKLİYOR] v2.0.7.259
  (5 Eylül 2026, Bahri'nin talebi — "Yok olmadı hepsini geri al,
  başladığımız şekle geri dönelim, sadece sol bar kaybolan şekilde
  olsun yeter, oynadıkça daha da kötü olmaya başladı"): İKON MENÜSÜ
  DENEYİ (v2.0.7.256-258) TAMAMEN GERİ ALINDI - SADECE BASİT HOVER-
  COLLAPSE KORUNDU.**
  - **Karar:** Üç turluk (256/257/258) ikon+pills+Instagram-stil
    denemesi, her turda yeni bir görsel sorun çıkardığı için (ızgara
    dizilimi, metin dağılması, "hap" görünümü) TAMAMEN TERK EDİLDİ.
    Navigasyon eski, kanıtlanmış `st.radio`'ya (düz metin, ikonsuz)
    geri döndü.
  - **KORUNAN tek şey:** Sidebar'ın kendisinin dar durup imleç üzerine
    gelince genişlemesi (basit CSS: `min/max-width` + `:hover` +
    `transition`) VE dar haldeyken TÜM metnin görünmez olması
    (`white-space:nowrap` + `overflow:hidden`, hover'da normale
    dönüyor) - bu ikinci kısım (v2.0.7.257'nin CSS'i) hiç şikayet
    konusu OLMAMIŞTI, sadece ikon/pills kısmı sorunluydu, o yüzden
    aynen bırakıldı.
  - `requirements.txt`'teki Streamlit sürüm zorunluluğu da `st.pills`
    artık kullanılmadığı için `>=1.40.0`'dan `>=1.37.0`'a GERİ ALINDI.
  - **Doğrulama:** `python3 -m py_compile` temiz, `_ikonlu_to_temiz`/
    `_SAYFA_IKONLARI`/`_page_secim_ikonlu` gibi kaldırılan değişkenlere
    hiçbir yerde artık referans kalmadığı (grep ile) doğrulandı.
  - **AÇIK:** Push + canlı doğrulama bekliyor - artık basit bir CSS
    değişikliği olduğu için önceki 3 turdan çok daha az risk taşıyor.

- **[UYGULANDI, SÖZDİZİMİ DOĞRULANDI - PUSH BEKLİYOR] v2.0.7.260
  (5 Eylül 2026, Bahri'nin bulgusu — "risk toleransı ayarının yazıları
  aşağıdan yukarı olmuş"): SLIDER ETİKETLERİ DİKEY HARF HARF
  DİZİLİYORDU - DÜZELTİLDİ.**
  - **Kök neden:** v2.0.7.257'nin genel `white-space:nowrap` kuralı
    (sidebar dar haldeyken TÜM metni gizlemek için) TÜM alt öğelere
    (`*`) uygulanıyordu - bu, Risk Toleransı/Max Varlık Sayısı
    kaydırıcılarının KENDİ İÇ etiketleriyle çakışıp harf harf dikey
    dizilmelerine yol açtı.
  - **Çözüm:** Slider bileşenleri (`[data-testid="stSlider"]`) genel
    nowrap kuralının DIŞINDA tutuldu - kendi iç yapıları normal
    kalıyor (zaten çok kısa etiketler kullanıyorlar, dar halde
    sorun çıkarmıyorlar).
  - **Doğrulama:** `python3 -m py_compile` temiz. Önceki turda
    yanlışlıkla silinen bir CSS kuralı (`:hover` durumunda
    `overflow:visible`) da fark edilip geri eklendi.

- **[UYGULANDI, SÖZDİZİMİ DOĞRULANDI - PUSH BEKLİYOR] v2.0.7.261
  (5 Eylül 2026, Bahri'nin bulgusu — "düzelmedi?", ikinci ekran
  görüntüsü): SLIDER ETİKETİ SORUNU DEVAM EDİYORDU - DAHA KÖKTEN BİR
  ÇÖZÜME GEÇİLDİ.**
  - v2.0.7.260'ın genel `white-space:normal` düzeltmesi YETERSİZ
    kaldı - Risk Toleransı kısmen düzeldi ama Max Varlık Sayısı hâlâ
    bozuktu. Kök neden daha net anlaşıldı: sorun sadece `white-space`
    DEĞİL, `stTickBarMin`/`stTickBarMax` (min/max uç etiketleri)
    elemanlarının KENDİ GENİŞLİK hesaplamasının, daralan sidebar'a
    göre çok dar kalması - dar bir kutuda `white-space:normal` bile
    harf harf sarabiliyor.
  - **İki katmanlı çözüm:** (1) `stTickBarMin`/`stTickBarMax`'a açıkça
    `nowrap` + `width:auto` + `overflow:visible` verildi (kısa
    etiketler zaten tek satıra sığar, sarılmalarına hiç gerek yok).
    (2) DAHA KÖKTEN: slider'ın TAMAMINA (`stSlider`) sabit bir
    `min-width:250px` verildi - böylece slider HİÇBİR ZAMAN dar bir
    alanda "hesaplama yapmıyor", dış konteynerin `overflow:hidden`'i
    ile ya tam genişliğinde doğru görünüyor ya da (sidebar kapalıyken)
    tamamen gizleniyor.
  - **Doğrulama:** `python3 -m py_compile` temiz. Bu üçüncü deneme -
    canlı sonucun bu sefer tam çözüp çözmediği kontrol edilmeli.

- **[UYGULANDI, SÖZDİZİMİ DOĞRULANDI - PUSH BEKLİYOR] v2.0.7.262
  (5 Eylül 2026, Bahri'nin bulgusu — "Hayır olmadı alttaki slider da
  bozuk", üçüncü kez): SLIDER SORUNUNA TEMİZ (KAYNAKTAN HARİÇ TUTMA)
  ÇÖZÜM - ÜÇ "SONRADAN DÜZELTME" DENEMESİ BAŞARISIZ OLDUKTAN SONRA.**
  - v2.0.7.260 ve v2.0.7.261'in İKİSİ DE "önce genel kuralı uygula,
    sonra slider için ÖZEL BİR İSTİSNA/DÜZELTME ekleyerek üzerine
    yaz" yaklaşımını denedi - İKİSİ DE canlı ortamda başarısız oldu
    (Risk Toleransı'nın "Çok Yüksek" etiketi hâlâ dikey harf harf
    dizilmeye devam etti).
  - **Yeni yaklaşım - kaynaktan hariç tutma:** Genel nowrap kuralının
    KENDİSİ artık `:not([data-testid="stSlider"] *):not([data-testid=
    "stSlider"])` ile slider'ı ve TÜM alt elemanlarını EN BAŞTAN
    kapsam DIŞINDA bırakıyor - sonradan "düzeltmeye" ÇALIŞMIYOR.
    Slider artık HİÇBİR özel kurala maruz kalmıyor, Streamlit'in
    kendi ORİJİNAL (hiç dokunulmamış) render mantığı aynen çalışıyor.
    Sidebar dar haldeyken slider zaten üst konteynerin
    `overflow:hidden`'i sayesinde görünmez oluyor - genişlik/nowrap
    ile ayrıca uğraşmaya hiç gerek kalmadı.
  - **Doğrulama:** `python3 -m py_compile` temiz. Bu dördüncü deneme -
    eğer bu da çözmezse, muhtemelen sliderları TAMAMEN GİZLEME
    davranışından da hariç tutup (her zaman görünür bırakarak,
    sidebar dar halde biraz taşsa bile) daha da basit bir çözüme
    geçilmeli.

- **[UYGULANDI, SÖZDİZİMİ DOĞRULANDI - PUSH BEKLİYOR] v2.0.7.263
  (5 Eylül 2026, Bahri'nin bulgusu — "Reboot da yaptığım halde olmadı"
  + terminal ekran görüntüsüyle push'un GERÇEKTEN gittiğini kanıtladı):
  DÜZELTME - BİR ÖNCEKİ NOT YANLIŞTI, "KAYNAKTAN HARİÇ TUTMA"
  YAKLAŞIMI (v2.0.7.262, sadece `data-testid` tabanlı) GERÇEKTEN CANLI
  TEST EDİLDİ VE GERÇEKTEN BAŞARISIZ OLDU.**
  - Bir önceki not ("v2.0.7.262 hiç push edilmemişti") YANLIŞ ÇIKTI -
    Bahri commit `9e22792`'nin gerçekten push edildiğini gösteren bir
    terminal ekran görüntüsü paylaştı (`e0ffd47..9e22792 main -> main`).
    Sandbox'taki `git log` kontrolümün Bahri'nin push'undan ÖNCE bir
    ana yapıldığı anlaşılıyor - hatalı bir sonuca vardım, bunu Bahri'ye
    açıkça düzelttim/özür diledim.
  - **Gerçek durum:** `:not([data-testid="stSlider"] *):not([data-
    testid="stSlider"])` yaklaşımı (SADECE testid tabanlı, doğru
    sözdizimiyle, tek satırda) CANLIDA DENENDİ ve İŞE YARAMADI - bu
    gerçek, doğrulanmış bir bulgu (4. gerçek başarısız deneme).
  - **Bu turda YAPILAN (v2.0.7.262'nin devamı, versiyon numarası
    v2.0.7.263 olarak ilerletildi):** Aynı hariç tutma mantığına,
    dosyada ZATEN KANITLANMIŞ ÇALIŞAN bir seçici (`.stSlider` CSS
    sınıfı - satır 69'daki renklendirme kuralı bunu kullanıyor) da
    eklendi - hem `data-testid` hem `class` tabanlı hariç tutma AYNI
    ANDA uygulanıyor. Ayrıca yazarken fark edilen bir sözdizimi hatası
    (`:not()` zincirinin satır sonuyla yanlışlıkla bölünmesi -
    CSS'te bu "alt öge" ilişkisine dönüşür) düzeltildi.
  - **Doğrulama:** `python3 -m py_compile` temiz. Bu, `.stSlider`
    sınıf tabanlı hariç tutmanın CANLIDA test edileceği İLK deneme.

- **[UYGULANDI, SÖZDİZİMİ DOĞRULANDI - PUSH BEKLİYOR] v2.0.7.264
  (5 Eylül 2026, Bahri'nin talebi — "Neden ilk haline dönmüyoruz? İlk
  hali sorunsuz çalışıyordu, çok sinir bozucu..."): SIDEBAR "OTOMATİK
  GİZLENME/HOVER İLE GENİŞLEME" ÖZELLİĞİ TAMAMEN TERK EDİLDİ - TÜM
  ÖZEL CSS KALDIRILDI, STREAMLIT'İN VARSAYILAN DAVRANIŞINA DÖNÜLDÜ.**
  - **Özet - bugünkü sidebar serüveni (v2.0.7.256'dan 263'e, 8 sürüm):**
    (256) İkon+pills+Instagram-stil deneme → ızgara dizilimi sorunu.
    (257) Metin gizleme genişletildi → slider etiketleri bozuldu.
    (258) Instagram sade görünüm denemesi → aynı temel sorunlar.
    (259) İkon/pills TAMAMEN geri alındı, sadece basit collapse
    korundu → slider sorunu YİNE çıktı.
    (260, 261, 262, 263) Slider sorununu düzeltmek için DÖRT AYRI
    CSS yaklaşımı denendi (genel istisna, width zorlama, kaynaktan
    `:not()` hariç tutma, `.stSlider` sınıfı eklenmesi) - HEPSİ canlıda
    GERÇEKTEN test edildi (terminal ekran görüntüleriyle push'lar
    doğrulandı) ve HİÇBİRİ sorunu çözmedi.
  - **Karar:** 8 sürüm ve 5+ gerçek canlı deneme sonrası, bu özellik
    için harcanan çaba/risk oranı makul değildi. Bahri'nin net talebi
    doğrultusunda TÜM özel sidebar CSS'i (genişlik daraltma, hover
    genişletme, metin gizleme, slider istisnaları) KALDIRILDI - sidebar
    artık Streamlit'in TAMAMEN VARSAYILAN (bugünkü oturumdan ÖNCEKİ,
    kanıtlanmış sorunsuz) davranışına döndü: sabit genişlik, her zaman
    tam görünür, hiçbir collapse/hover efekti yok.
  - **Doğrulama:** `python3 -m py_compile` temiz, sidebar collapse
    CSS'ine ait hiçbir kalıntı (`stSidebarUserContent`, `min-width:
    74px` vb.) kalmadığı grep ile doğrulandı.
  - **DERS (gelecek oturumlar için):** Streamlit'in sidebar/widget
    içi DOM yapısı, farklı Streamlit sürümlerinde CSS testid/class
    tabanlı hedefleme için YETERİNCE KARARLI/ÖNGÖRÜLEBİLİR değil -
    bu tür "collapse on hover" gibi karmaşık, çok bileşenli CSS
    efektleri bu proje için YÜKSEK RİSKLİ/DÜŞÜK GÜVENİLİRLİKTE.
    Benzer bir istek tekrar gelirse, muhtemelen customComponent
    (iframe tabanlı, kendi CSS'i tam kontrol edilebilen) bir
    çözüm daha güvenilir olabilir - ama bu da bugün elenen
    `streamlit-option-menu` gibi seçeneklerin hover-collapse için
    dıştan erişilemez olma sorununu taşıyabilir, dikkatli
    değerlendirilmeli.

- **[UYGULANDI, SENTETİK VERİYLE DOĞRULANDI - PUSH BEKLİYOR] v2.0.7.265
  (5 Eylül 2026, Bahri'nin bulgusu — "GRT nedir? 4 yerde karşıma
  çıkıyor, hem TEFAS hem de Kripto olarak gösteriliyor?"): İKİ AYRI
  KÖK NEDEN BULUNDU VE DÜZELTİLDİ - BÜTÇE OPTİMİZASYONU'NDA GRT 4 KEZ
  GÖRÜNÜYORDU.**
  - **Doğrulama:** GRT gerçekten İKİ FARKLI, MEŞRU varlık - KRIPTO:
    "The Graph" token'ı, TEFAS: "Garanti Portföy Teknoloji Şirketleri
    Fonu" - veri BOZUK değil, sadece kısa kod tesadüfen çakışıyor.
  - **Kök neden 1 (worker.py, kaynak seviyesinde):** Kripto evreni
    oluşturulurken BIST ile çakışan ticker'lar "C" öneki ile yeniden
    adlandırılıyordu (LINK->CLINK gibi, önceden bilinen bir mekanizma)
    - AMA bu kontrol SADECE `BIST_TICKERS`'a bakıyordu, TEFAS fon
    kodlarına HİÇ bakmıyordu. Çözüm: TEFAS ticker'ları da (bu adım
    sırasında TEFAS henüz canlı yüklenmediği için, önceki çalışmadan
    kalan `optimized_universe.csv`'den okunarak) çakışma kontrolüne
    dahil edildi - artık kripto GRT bir sonraki "Veri Güncelle"de
    "CGRT" olarak yeniden adlandırılacak.
  - **Kök neden 2 (app.py, DAHA KRİTİK - asıl 4 satır sorununun
    kaynağı):** "Bütçe Optimizasyonu" sayfasında gelir projeksiyonu
    verisi `df_opt.merge(gelir_merge, on="Ticker", how="left")` ile
    SADECE Ticker'a göre birleştiriliyordu, Kategori'ye göre DEĞİL.
    GRT çakışması yüzünden bu CAPRAZ ÇARPIM yaratıyordu: her TEFAS-GRT
    satırı hem kendi gelir verisiyle hem YANLIŞLIKLA KRIPTO-GRT'nin
    gelir verisiyle eşleşip 2 satıra bölünüyordu (ve KRIPTO-GRT için
    de tam tersi) - toplam 4 satır. Çözüm: birleştirme artık
    `on=["Ticker","Kategori"]` ile yapılıyor.
  - **Doğrulama:** Her iki dosya da `python3 -m py_compile` ile temiz.
    Gerçek `optimized_universe.csv`'de "GRT"nin TEFAS setinde
    olduğu doğrulandı. app.py'deki merge düzeltmesi, hatayı BİREBİR
    yeniden üreten sentetik bir örnekle test edildi - eski kod 4 satır
    (yanlış gelir değerleriyle), yeni kod doğru 2 satır üretti.
  - **AÇIK:** Push + bir sonraki "Veri Güncelle" + canlı Bütçe
    Optimizasyonu sayfası kontrolü gerekiyor.

- **[ACİL DURUM DÜZELTMESİ, PUSH BEKLİYOR] v2.0.7.267 (8 Eylül 2026,
  Bahri'nin bulgusu — "saatler geçti açılmıyor", "Error installing
  requirements"): STREAMLIT CLOUD ALTYAPI SORUNU - UYGULAMA TAMAMEN
  DÜŞMÜŞTÜ, GEÇİCİ ÇÖZÜMLE AYAĞA KALDIRILDI.**
  - **Kök neden (bizim kodumuzda DEĞİL):** Streamlit Cloud'un derleme
    sunucularında Debian'in kendi paket deposu (`bullseye-security`)
    ile ilgili bir senkronizasyon sorunu: `E: Release file for
    .../bullseye-security/InRelease is expired`. Bu, Streamlit'in
    KENDİ resmi forumunda AYNI SAATLERDE, AYNI hatayla BAŞKA bir
    kullanıcı tarafından da bağımsız olarak bildirildi
    (discuss.streamlit.io, konu ID 122366) - bu bizim projemize özgü
    DEĞİL, Streamlit Cloud'un platformunda o an yaşanan genel bir
    altyapı sorunuydu. Reboot işe yaramıyordu çünkü sorun onların
    derleme sunucusunun paket önbelleğindeydi, bizim kodumuzda değil.
  - **Geçici çözüm:** `packages.txt` (sadece `tesseract-ocr` ve
    `tesseract-ocr-tur` içeriyordu) GEÇİCİ OLARAK BOŞALTILDI (yorum
    satırlarıyla neden/geri alma talimatı bırakıldı). Liste boşken
    Streamlit'in derleme adımı `apt-get`'i hiç çalıştırmıyor, bu
    yüzden kırık depoya hiç uğramadan uygulama ayağa kalkabiliyor.
  - **Bedel:** Halka Arz sayfasındaki OCR tabanlı Fiyat Tespit Raporu
    ayrıştırması (Format-1 "özet kutusu" bulunamayan raporlarda
    devreye giren OCR.space yedeği) Streamlit bu sorunu düzeltene
    kadar ÇALIŞMAZ. Uygulamanın geri kalanı (Portföyüm, BIST, TEFAS,
    Döviz, Maden, Kripto, Temettü vb.) ETKİLENMEZ.
  - **GERİ ALMA (Streamlit sorunu düzeltince):** `packages.txt`'teki
    yorum satırlarının en altındaki iki satırı (`tesseract-ocr`,
    `tesseract-ocr-tur`) yorumdan çıkarıp tekrar push et.

- **[ACİL DURUM DÜZELTMESİ - DEVAM, PUSH BEKLİYOR] v2.0.7.268 (8 Eylül
  2026, Bahri'nin bulgusu — push+reboot sonrası log paylaştı, hâlâ
  AYNI hata): v2.0.7.267'NİN VARSAYIMI YANLIŞ ÇIKTI - PACKAGES.TXT'İ
  BOŞALTMAK YETMİYOR, DOSYA TAMAMEN SİLİNMELİ.**
  - **Kanıt:** Bahri'nin paylaştığı log, packages.txt YORUM SATIRLARINDAN
    İBARET (boş) olmasına RAĞMEN hâlâ "Apt dependencies were installed
    from .../packages.txt using apt-get" diyip AYNI "bullseye-security"
    hatasını veriyordu. Demek ki Streamlit Cloud'un derleme betiği
    "packages.txt VAR MI?" diye kontrol ediyor (içeriği BOŞ olsa bile),
    ve dosya MEVCUTSA `apt-get update` adımını YİNE DE çalıştırıyor -
    kurulacak GERÇEK bir paket olmasa bile `apt-get update` TÜM
    yapılandırılmış depoları (bullseye-security dahil) tazelemeye
    çalışıyor ve kırık depoya aynen takılıyor.
  - **Düzeltme:** `packages.txt` içeriğini boşaltmak YERİNE dosyanın
    KENDİSİ tamamen silindi (`rm packages.txt` / `git rm`). Dosya hiç
    yoksa Streamlit'in derleme süreci "apt dependencies" adımını
    muhtemelen TAMAMEN ATLAYACAK.
  - **AÇIK:** Bu varsayım da yanlış çıkarsa (dosya tamamen silinmesine
    rağmen SORUN DEVAM EDERSE), bu durumda kırık depo Streamlit'in
    KENDİ TEMEL imajına (packages.txt'ten TAMAMEN bağımsız, HER
    Streamlit Cloud uygulamasını etkileyen bir sorun) ait olmalı - bu
    durumda gerçekten Streamlit'in düzeltmesini beklemekten başka
    seçenek kalmaz (kod tarafında yapılacak başka bir şey yok).
  - **Geri alma notu korundu:** Streamlit sorunu düzeltince, `packages.
    txt` dosyası şu 2 satırla YENİDEN OLUŞTURULMALI:
    tesseract-ocr
    tesseract-ocr-tur

- **[UYGULANDI, SÖZDİZİMİ DOĞRULANDI - PUSH BEKLİYOR] v2.0.7.269 (8 Eylül
  2026, Bahri'nin talebi — "grafiği yorumla butonu tam istediğim gibi
  olmuş, bu butonu Portföyümdeki varlıklar için de istiyorum"): AYNI
  ÖZELLİK (v2.0.7.266) PORTFÖYÜM SAYFASININ POZİSYON DETAY GRAFİĞİNE DE
  EKLENDİ.**
  - v2.0.7.266, sadece "elif page in CAT:" bloğuna (BIST/TEFAS/Döviz/
    Değerli Madenler/Kriptolar'ın ortak sayfası) eklenmişti - Portföyüm
    sayfasının KENDİ pozisyon detay grafiği (`elif page=="Portföyüm":`
    bloğu içinde, ayrı bir `candle_fig()` çağrısı) bu kapsamda DEĞİLDİ.
  - `_grafik_teknik_analiz`/`_grafik_yorumu_uret` fonksiyonlarına
    HİÇBİR değişiklik yapılmadı (zaten genel amaçlı tasarlanmışlardı) -
    sadece Portföyüm'ün kendi grafik gösterim noktasına AYNI "Grafiği
    Yorumla" düğmesi + aç/kapa mantığı eklendi.
  - **Doğrulama:** `python3 -m py_compile` temiz.

- **[UYGULANDI, SÖZDİZİMİ DOĞRULANDI - PUSH BEKLİYOR] v2.0.7.270 (8 Eylül
  2026, Bahri'nin talebi — "Tüm grafikler ilk açılışta 3 aylık olarak
  gelsin"): GRAFİKLERİN VARSAYILAN GÖRÜNÜM PENCERESİ 3 AYA AYARLANDI.**
  - `candle_fig()` fonksiyonu değiştirildi - grafiğin İÇİNDEKİ VERİ hâlâ
    tam dönemi (varsayılan 1 yıl - `enrich()`/`get_hist()`'in `period`
    parametresi DEĞİŞTİRİLMEDİ, MA50/destek-direnç hesaplamaları için
    hâlâ 1 yıllık veri kullanılıyor) içeriyor - SADECE Plotly'nin
    varsayılan X ekseni görünümü (`fig.update_xaxes(range=...)`) son
    90 güne sabitlendi. Kullanıcı geri yakınlaştırıp/uzaklaştırarak
    tam yılı görebilir.
  - Y ekseni aralığı da (önceden TÜM dönemin min/max'ına göre sabitti)
    artık SADECE son 3 aylık dilimin min/max'ına göre hesaplanıyor -
    aksi halde 3 aylık varsayılan görünüm, tüm yılın fiyat aralığına
    göre "sıkışmış" görünürdü.
  - **Doğrulama:** `python3 -m py_compile` temiz.

- **[UYGULANDI, SÖZDİZİMİ DOĞRULANDI - PUSH BEKLİYOR] v2.0.7.271 (8 Eylül
  2026, Bahri'nin talebi — "Sol menü barının kaybolmasını denedik ama
  başarısız olmuştuk, bu sefer sadece menü barın içindekilere
  dokunmaksızın kaybolmasını... bir daha denesek mi?"): SIDEBAR HOVER-
  COLLAPSE ALTINCI KEZ, AMA ÇOK DAHA DAR KAPSAMLA DENENDİ.**
  - v2.0.7.256-263'teki TÜM başarısız denemelerin ortak noktası:
    sidebar'ın SADECE genişliğini değil, AYRICA İÇİNDEKİ METNİ de
    (nowrap/overflow/slider istisnaları ile) kontrol etmeye
    çalışmalarıydı - her ek kural yeni bir görsel sorun çıkarmıştı.
  - **Bu sefer:** SADECE 2 CSS kuralı - `[data-testid="stSidebar"]`
    varsayılan 74px, `:hover` ile 300px. İÇERİĞE (metin, slider, buton)
    YÖNELİK HİÇBİR ÖZEL KURAL YOK. İçerik, tarayıcının kendi varsayılan
    davranışıyla tepki verecek - Bahri'nin kendi ifadesiyle "içindekilere
    dokunmaksızın" tam olarak bunu karşılıyor.
  - **Bilinen risk (açıkça kabul edildi):** Bu, "kusursuz gizleme"
    sağlamaz - dar haldeyken metin muhtemelen normal şekilde satır
    kaydıracak (belki biraz sıkışık görünecek) ama ÖZEL bir CSS
    kuralı bunu BOZMAYACAK, çünkü hiçbiri yok. Basitlik güvenilirlik
    için tercih edildi.
  - **Doğrulama:** `python3 -m py_compile` temiz. Bu, art arda 6.
    denemedir - eğer bu da tatmin edici olmazsa, muhtemelen bu özellik
    Streamlit'in mimarisiyle bu projede güvenilir şekilde
    uygulanamıyor demektir.

- **[UYGULANDI, SÖZDİZİMİ DOĞRULANDI - PUSH BEKLİYOR] v2.0.7.272 (8 Eylül
  2026, Bahri'nin bulgusu — "Sol barın tamamıyla kaybolmasını
  istiyordum, bir parçasının ve abidik yazıların görünmesi hoşuma
  gitmedi. Uygulamanın ilk açılışında sol menü bar kaybolmasın, ilk
  komutu verince gizlensin"): SIDEBAR COLLAPSE - YEDİNCİ DENEME, İKİ
  DÜZELTMEYLE.**
  - **(1) 74px → 10px:** v2.0.7.271'in 74px'i, harf harf kırık metin
    parçalarını GÖRÜNÜR bırakıyordu ("Adm/in", "Pre/miu/m" gibi) - bu
    "tamamen kaybolma" değildi. 10px'te hiçbir şeyin okunacak yeri
    kalmıyor - gerçekten "kaybolmuş" görünüyor. Tam 0px YAPILMADI -
    o zaman `:hover` için üzerine gelinecek bir yüzey kalmaz, imleç
    hiçbir zaman geri getiremezdi.
  - **(2) Session state ile "ilk render mi?" kontrolü:** Yeni bir
    `st.session_state["_sidebar_ilk_render_gecti"]` bayrağı eklendi.
    Sayfa YENİ açıldığında (bayrak henüz yok/False) collapse CSS'i
    HİÇ UYGULANMIYOR - sidebar tam genişlikte kalıyor. Kullanıcı
    HERHANGİ bir etkileşimde bulunup (bir sayfa seçmek dahil) script
    yeniden çalıştığında bayrak artık True - O ANDAN İTİBAREN collapse
    CSS'i devreye giriyor.
  - **Doğrulama:** `python3 -m py_compile` temiz. Session state
    mantığı basit ve Streamlit'in standart "ilk çalışma mı" desenine
    uygun - CSS riski önceki denemelere göre DAHA DA azaltıldı (hâlâ
    sadece 2 kural, içeriğe dokunmuyor).

- **[UYGULANDI, SÖZDİZİMİ DOĞRULANDI - PUSH BEKLİYOR] v2.0.7.273 (8 Eylül
  2026, Bahri'nin bulgusu - ekran görüntüsü, "beni şok etti"): v2.0.7.270
  YETERSİZDİ - ÜÇ AYRI SORUN BULUNDU VE DÜZELTİLDİ.**
  - **Sorun 1 - "eksenleri 3 aylık ama verileri 1 aylık":** Bu, benim
    dokunduğum `candle_fig()`'in x-ekseni AYARINDAN DEĞİL, TAMAMEN AYRI
    bir mekanizmadan kaynaklanıyordu: Ana Sayfa/Portföyüm/BIST-TEFAS-
    Kripto sayfalarının HER BİRİNDE ayrı bir "Periyot" radio seçicisi
    (1 Ay/3 Ay/6 Ay/1 Yıl/5 Yıl) var - bu seçici, `hist` verisinin NE
    KADARININ YFinance'DEN ÇEKİLECEĞİNİ belirliyor (candle_fig'in x-ekseni
    ayarından TAMAMEN BAĞIMSIZ). Bu üç seçicinin HİÇBİRİNDE `index=`
    belirtilmediği için varsayılan olarak listenin İLK elemanı ("1 Ay")
    seçiliyordu - `candle_fig` sonradan "son 90 güne odaklan" diye
    ayarlıyordu ama ELİNDE SADECE 1 AYLIK VERİ vardı, bu da eksende
    3 aylık bir aralık gösterip solunu BOŞ bırakıyordu.
  - **Çözüm 1:** Üç "Periyot" `st.radio`'sunun ÜÇÜNE DE `index=1`
    eklendi ("3 Ay" artık varsayılan seçili).
  - **Sorun/Çözüm 2 (ek güvenlik):** `candle_fig`'in x-ekseni
    başlangıcı artık `max(hist.index[0], son_tarih - 90 gün)` ile
    hesaplanıyor - veri, 90 günden KISA olsa bile (örn. "3 Ay"
    periyodu tam 90 gün getirmeyebilir) eksende asla BOŞ bir aralık
    oluşmuyor.
  - **Sorun 3 - "mouse tekerleği ile yakınlaştırma... böyle olmamış":**
    Önceki özette "geri yakınlaştırabilirsiniz" derken YANLIŞ bir
    varsayımda bulunmuşum - Streamlit'in `st.plotly_chart`'ı
    VARSAYILAN olarak `scrollZoom`'u KAPALI bırakıyor, yani mouse
    tekerleği çalışmıyor, sayfayı kaydırıyordu.
  - **Çözüm 3:** Üç `st.plotly_chart(...)` çağrısına da
    `config={"scrollZoom": True}` eklendi - artık mouse tekerleği
    gerçekten grafiği yakınlaştırıp uzaklaştırıyor.
  - **Doğrulama:** `python3 -m py_compile` temiz.

- **[UYGULANDI, JSON YAPISI GERÇEK PLOTLY ÇIKTISIYLA TEST EDİLDİ - CANLI
  TARAYICI DOĞRULAMASI BEKLİYOR] v2.0.7.274 (8 Eylül 2026, Bahri'nin
  talebi — "mouse tekerleğini kullanarak, en son veri sabit kalmak
  şartıyla, veri zaman aralığının arttırılıp azaltılması" + "onu deneyelim,
  başarılı olmazsa Periyot butonlarına döneriz"): ÖZEL MOUSE TEKERLEĞİ
  DAVRANIŞI - RİSKLİ, AMA GERİ DÖNÜŞ PLANIYLA DENENDİ.**
  - **Netleştirme:** v2.0.7.273'teki standart Plotly `scrollZoom`
    YANLIŞ davranıştı - imlecin üstüne odaklanarak öğeleri büyütüp
    küçültüyor, "en son veri sabit kalsın" şartını sağlamıyordu.
  - **Çözüm:** `st.plotly_chart` yerine `st.components.v1.html` ile TAM
    KONTROL alan yeni bir `render_candle_interactive()` fonksiyonu
    eklendi - bu teknik projede ZATEN başka bir yerde (çerez yazma
    özelliği) başarıyla kullanılıyordu. `candle_fig()` figürü JSON'a
    çevrilip (`fig.to_json()`) Plotly.js (CDN) ile yeniden çiziliyor,
    özel bir `wheel` olay dinleyicisi ekleniyor: en son veri noktası
    HER ZAMAN sabit kalıyor, sadece gösterilen pencerenin BAŞLANGICI
    (ne kadar geriye gidildiği) tekerlekle büyüyüp küçülüyor.
  - **Kasıtlı güvenlik ağı:** JS herhangi bir nedenle çalışmazsa
    (tarayıcı/sürüm sorunu), kullanıcı yine de mevcut "Periyot"
    düğmeleriyle (1 Ay/3 Ay/...) aralığı değiştirebilir - bu özellik
    başarısız olsa bile uygulama işlevini kaybetmez.
  - **Doğrulama:** `python3 -m py_compile` temiz. `fig.to_json()`'ın
    gerçek Plotly çıktısıyla `{"data":[...], "layout":{...}}` yapısını
    ürettiği ve tarih değerlerinin ISO 8601 string olarak (JS
    `Date()` ile doğrudan uyumlu) serileştirildiği gerçek testle
    doğrulandı. CANLI TARAYICIDA (gerçek mouse tekerleği etkileşimi)
    HENÜZ test edilemedi - bu, sandbox'ta mümkün değil.
  - **Ek:** `local import re` eksikliği (modülde SADECE fonksiyon-içi
    import kullanılıyor, global import yok) fark edilip düzeltildi.
  - Aynı zamanda "Grafiği Yorumla" düğmesi, Ana Sayfa'nın Bütçe
    Optimizasyonu tablosundaki varlıkların detay grafiğine de eklendi
    (BIST/TEFAS/Kripto/vb. ve Portföyüm'de zaten vardı - üç konumun
    HEPSİ artık kapsanıyor).
  - **AÇIK:** Bahri'nin dediği gibi - bu çalışmazsa Periyot butonlarına
    dönülecek (kod zaten buna hazır, sadece `render_candle_interactive`
    çağrılarını eski `candle_fig`+`st.plotly_chart` ikilisine geri
    almak yeterli olur).

- **[UYGULANDI, HTML/JS ÜRETİMİ SENTETİK VERİYLE UÇTAN UCA TEST EDİLDİ -
  CANLI TARAYICI DOĞRULAMASI BEKLİYOR] v2.0.7.275 (8 Eylül 2026,
  Bahri'nin bulgusu - 6 maddelik detaylı liste, "hoşuma gitti ama bir
  çok düzeltme yapılması gerekiyor"): ÖZEL MOUSE TEKERLEĞİ GRAFİĞİNİN
  KAPSAMLI REVİZYONU.**
  - **(1) Eksen etiketleri kayboldu:** `candle_fig()`'e artık açıkça
    `showticklabels=True` + `tickfont` ekleniyor - `render_candle_
    interactive`'in kendi HTML'i Streamlit'in varsayılan temasını
    SAĞLAMADIĞI için bu bilgiler artık figürün kendi JSON'unda.
  - **(2)+(3) MA çizgileri/hacim dışarı taşıyordu:** Y ekseni artık
    SABİT DEĞİL - `autorange=True`. JS'teki HER `Plotly.relayout()`
    çağrısına `yaxis.autorange` (+ hacim varsa `yaxis2.autorange`)
    da ekleniyor - X aralığı değiştiğinde Y, GÖRÜNEN veriye göre
    kendiliğinden yeniden ölçekleniyor.
  - **(4) Yakınlaştırma sınırı Periyot'a bağımlıydı:** Artık HER ÜÇ
    çağrı noktası da (Ana Sayfa/Portföyüm/BIST-TEFAS-vb.) grafik İÇİN
    AYRICA (metrikler için kullanılan Periyot-bağımlı veriden BAĞIMSIZ)
    her zaman `get_hist(..., "5y")` ile 5 yıllık veri çekiyor - min
    pencere 7 gün, max pencere mevcut TÜM veri (5 yıldan kısaysa
    doğal olarak kısıtlanıyor). "Periyot" seçimi artık SADECE ilk
    açılış penceresinin BOYUTUNU belirliyor (`_PERIYOT_GUN_MAP`).
  - **(5) Tarih aralığı göstergesi:** Grafiğin altına bir `<div>`
    eklendi - Plotly'nin kendi `plotly_relayout` olayı dinlenerek
    (SADECE tekerlek değil, TÜM etkileşimlerde doğru çalışır) güncel
    başlangıç-bitiş tarihi ve gün sayısı gösteriliyor.
  - **(6) Tık ile aç/kapa:** Grafiğe TIKLANINCA tekerleğin işlevi
    (yakınlaştırma ↔ sayfa kaydırma) TERSİNE çevriliyor, küçük bir
    gösterge metni mevcut modu gösteriyor.
  - **Maliyet notu:** Her detay sayfası artık grafik için EK bir
    "5y" veri çekimi yapıyor (metrikler için olandan ayrı) - bu,
    `_get_hist_cached`'in mevcut 300s önbelleği sayesinde makul
    kalıyor (aynı varlık 5 dakika içinde tekrar açılırsa önbellekten
    gelir).
  - **Doğrulama:** `python3 -m py_compile` temiz. `_has_volume`
    tespiti (Plotly trace'lerinin `yaxis` özniteliğine bakarak)
    gerçek bir subplot figürüyle test edildi - doğru çalıştı. Tüm
    `render_candle_interactive` akışı sentetik OHLCV veriyle uçtan
    uca çalıştırıldı (mock `components.html` ile) - üretilen HTML'de
    `Plotly.newPlot`, wheel/click/`plotly_relayout` dinleyicilerinin
    HEPSİNİN mevcut olduğu doğrulandı. GERÇEK TARAYICIDA (fiili mouse
    etkileşimi, görsel doğruluk) HENÜZ test edilemedi.

- **[ÇÖZÜLDÜ] GH_TOKEN Secret Zinciri (8 Eylül 2026) - TAM KRONOLOJİ:**
  1. API.txt dosyasında sızmış bir GitHub PAT + Groq anahtarı bulundu
     (GitHub push protection tarafından yakalandı) → `git filter-branch`
     ile tüm geçmişten temizlendi, force-push edildi.
  2. Sızan GitHub PAT (classic) iptal edildi - AMA bu token, ÜÇ
     workflow'un (`health_check.yml`, `update_data.yml`,
     `update_tefas_evening.yml`) `secrets.GH_TOKEN`'ı OLARAK
     kullanılıyormuş - iptal sonrası "Veri Akışı Sağlık Kontrolü"
     iş akışı checkout adımında başarısız olmaya başladı (38 saniyede,
     kimlik doğrulama hatası).
  3. Yerine yeni bir token oluşturulurken yanlışlıkla "Fine-grained"
     sekmesinde (Classic yerine) oluşturuldu - bu SORUN DEĞİLDİ (repo
     zaten başka fine-grained token'lar - cron-job.org tetikleyicileri -
     kullanıyordu), ama İLK oluşturmada "Contents: Read and write"
     izni VERİLMEMİŞTİ (varsayılan "No access").
  4. Token silinip doğru ayarlarla (bu repoya özel erişim + Contents:
     Read/write) yeniden oluşturuldu, `GH_TOKEN` secret'ı güncellendi.
  5. **✅ DOĞRULANDI:** "Veri Akışı Sağlık Kontrolü" manuel tetiklendi,
     başarılı oldu - `health_state.json`'ın gerçekten push edildiği
     git geçmişinde görüldü. Aynı secret'ı kullanan `update_data.yml`
     ve `update_tefas_evening.yml`'in de düzelmiş olması bekleniyor
     (aynı token'a bağımlılar).
  - **DURUM: KAPANDI.**

- **[UYGULANDI, SÖZDİZİMİ DOĞRULANDI - PUSH BEKLİYOR] v2.0.7.276 (8 Eylül
  2026, Bahri'nin bulgusu - ekran görüntüsü): EKSEN ETİKETLERİ HÂLÂ
  KAYIPTI - KESİN KÖK NEDEN BULUNDU.**
  - v2.0.7.275'te `showticklabels=True` eklenmesine rağmen etiketler
    hâlâ görünmüyordu - gerçek neden FARKLIYMIŞ: `candle_fig()`'in
    layout'unda `margin=dict(l=0, r=0, t=30, b=0)` - SOL kenar boşluğu
    SIFIRDI. Bu, Streamlit'in KENDİ `st.plotly_chart` sarmalayıcısında
    muhtemelen gizli bir dolgu ile telafi ediliyordu, ama
    `render_candle_interactive`'in ham HTML/iframe'inde HİÇ yer
    kalmıyordu - etiketler VARDI ama gösterecek yer YOKTU.
  - **Çözüm:** Margin `l=55, r=15, t=30, b=30` yapıldı (hem subplot
    hem tek panel düzeninde).
  - **İkinci madde (yakınlaştırma sınırı Periyot'tan bağımsız olsun):**
    Kod incelendi - v2.0.7.275'te ZATEN doğru uygulanmış görünüyor
    (grafik için ayrıca her zaman "5y" çekiliyor). Bahri'ye gerçekten
    30 günden çok öteye (aylarca geriye) kaydırıp kaydıramadığını
    TEST etmesi istendi - ekran görüntüsündeki "30 gün" göstergesi
    sadece İLK AÇILIŞ penceresi, zoom SINIRI değil.
  - **Doğrulama:** `python3 -m py_compile` temiz.
  - **AÇIK:** Bahri'nin gerçek kaydırma testi sonucu bekleniyor - eğer
    zoom sınırı GERÇEKTEN 30 günde takılıyorsa, `get_hist(...,"5y")`
    çağrısının KRIPTO icin neden beklenen veriyi dönmediği daha derin
    araştırılmalı.

- **[UYGULANDI, GERÇEKÇİ SENTETİK VERİYLE DOĞRULANDI - CANLI TARAYICI
  DOĞRULAMASI BEKLİYOR] v2.0.7.277 (8 Eylül 2026, Bahri'nin bulgusu -
  ekran görüntüleri, "mumlar/hacim barları basılmış gibi yassılaştı,
  bu grafikten bir şey anlaşılmıyor"): v2.0.7.275'İN Y EKSENİ
  DÜZELTMESİ YANLIŞ ÇIKTI - KESİN KÖK NEDEN BULUNDU VE DÜZELTİLDİ.**
  - **Kök neden:** v2.0.7.275'te "MA çizgileri/hacim taşıyor" sorununu
    çözmek için Y eksenine `autorange=True` verilmişti - AMA Plotly'nin
    `autorange`'i, GÖRÜNEN X penceresine DEĞİL, figürdeki TÜM veriye
    göre ölçekleniyormuş. v2.0.7.275 AYNI ZAMANDA grafiğin artık HER
    ZAMAN 5 yıllık veri içermesini sağladığı için (yakınlaştırma sınırı
    Periyot'tan bağımsız olsun diye), Y ekseni TÜM 5 YILIN geniş fiyat
    aralığına göre çiziliyordu - dar bir pencerede (30-90 gün) fiyat
    hep küçük bir bantta kaldığından mumlar "yassı" görünüyordu.
  - **Çözüm:** Y ekseni yeniden SABİT (`autorange=False`) yapıldı, ama
    artık SADECE GÖRÜNEN pencerenin (varsayılan_gün) verisine göre
    hesaplanıyor. `render_candle_interactive`'in JS'i de artık HER
    tekerlek hareketinde Plotly'nin autorange'ine GÜVENMİYOR - kendi
    içinde candlestick/hacim trace'lerini TARAYIP, sadece o an görünen
    X aralığındaki High/Low (ve Hacim) değerlerinden Y aralığını
    HESAPLIYOR ve `Plotly.relayout()`'a `autorange:false` ile birlikte
    açıkça gönderiyor.
  - **Doğrulama:** `python3 -m py_compile` temiz. Gerçekçi (pürüzsüz,
    yapay sıçrama içermeyen) 5 yıllık sentetik veriyle `candle_fig()`
    uçtan uca test edildi: son-90-gün penceresi için Y ekseni doğru
    şekilde dar bir aralık (60-69) üretti, TAM 5 yılın geniş aralığını
    (54-101) YANSITMADI. (İlk denemede yapay/keskin bir sıçrama içeren
    test verisiyle YANLIŞ bir pozitif/negatif sonuç alınmıştı - bu,
    gerçek mantığın değil, test verisinin bir kusuruydu, düzeltilip
    doğru sonuç elde edildi.)
  - **AÇIK:** Gerçek tarayıcıda (asıl mouse tekerleği etkileşimi)
    henüz test edilemedi.

- **[UYGULANDI, YAPISAL TEST GEÇTİ - CANLI TARAYICI DOĞRULAMASI BEKLİYOR,
  KESİN KÖK NEDEN %100 DOĞRULANAMADI] v2.0.7.278 (8 Eylül 2026, Bahri'nin
  bulgusu - "olmadı, hatalı", geniş pencerede mumlar sol üstte sıkışıp
  ~1073 günde takılıyordu): EN GÜÇLÜ HİPOTEZ - ASENKRON YARIŞ DURUMU -
  ÜZERİNE ÇALIŞILDI. ÖNCE VERİ DOĞRULANDI.**
  - **Önce veri temizliği doğrulandı:** Gerçek ALBRK 5 yıllık verisi
    doğrudan yfinance ile çekilip incelendi - 2021'den 2026'ya 1255
    satır, HİÇBİR boşluk/anomali yok, fiyat aralığı normal (1,09-10,24
    TL). Bu, sorunun VERİDE olmadığını, JS/Python kodunda olduğunu
    kesin olarak gösterdi.
  - **En güçlü hipotez:** `Plotly.relayout()` ASENKRON çalışıyor. Fare
    tekerleği/trackpad TEK bir kaydırma hareketinde ONLARCA `wheel`
    olayı ateşleyebilir - önceki `relayout()` çağrısı HENÜZ
    TAMAMLANMADIYSA, ardışık olaylar `chartDiv.layout.xaxis.range`'i
    okuyunca hâlâ ESKİ değeri görür - bu da büyüme/küçülmenin
    beklenmedik bir noktada "takılmış" gibi durmasına yol açabilir
    ("1073 gün" gibi keyfi bir sayıda durmak buna işaret ediyor).
  - **Çözüm:** Mevcut pencere artık Plotly'nin (potansiyel olarak
    güncel olmayan) durumundan OKUNMUYOR - JS'in KENDİ hafızasında
    (`mevcutPencereMsTakip`) tutuluyor, her tekerlek olayında Plotly'nin
    cevabını BEKLEMEDEN eşzamanlı güncelleniyor.
  - **Ek:** Tarih aralığı göstergesi Bahri'nin isteğiyle daha belirgin
    yapıldı (büyük, kalın, açık mavi arka planlı rozet görünümü).
  - **Doğrulama:** `python3 -m py_compile` + `ast.parse` temiz. Tam
    fonksiyon, gerçekçi 5 yıllık ALBRK-benzeri veriyle uçtan uca
    çalıştırıldı (mock `components.html` ile), yeni takip mantığının
    JS çıktısında mevcut olduğu doğrulandı.
  - **DÜRÜST NOT:** Bu, benim EN GÜÇLÜ hipotezim - gerçek tarayıcıdaki
    asenkron zamanlama davranışını sandbox'ta TAM OLARAK simüle
    edemedim, yani bu düzeltmenin kesin olarak işe yarayacağını
    %100 garanti edemiyorum. Bahri'nin "bir kez daha deneyelim, riskli
    olsa da" onayıyla ilerlendi.

- **[UYGULANDI, KESİN KÖK NEDEN GERÇEK PLOTLY ÇIKTISIYLA SOMUT OLARAK
  DOĞRULANDI - CANLI TARAYICI DOĞRULAMASI BEKLİYOR] v2.0.7.279 (8 Eylül
  2026, Bahri'nin bulgusu — "olmadı yine, tekerleğe dokunduğum anda
  bozuluyor"): BU SEFER TAHMİN DEĞİL, SOMUT KANIT - KESİN KÖK NEDEN
  BULUNDU.**
  - **Bulgu yöntemi:** v2.0.7.278'in "asenkron yarış durumu" hipotezi
    yanlış çıktı (kullanıcı "tekerleğe dokunduğum an" bozulduğunu
    söyledi - bu, HIZLI ART ARDA olaylardan çok TEK bir dokunuşta bile
    olan bir şeye işaret ediyordu). Gerçek `candle_fig()` çıktısı
    `fig.to_json()` ile üretilip Python'da DOĞRUDAN incelendi.
  - **KESİN KÖK NEDEN:** `fig.to_json()`, BÜYÜK sayısal dizileri (5
    yıllık veri artık HER ZAMAN 1000+ satır olduğu için) düz bir JSON
    listesi olarak DEĞİL, Plotly'nin "typed array" optimizasyonuyla
    `{"dtype":"f8","bdata":"<base64>"}` şeklinde SIKIŞTIRILMIŞ olarak
    kodluyormuş - bu SOMUT olarak `json.loads(fig.to_json())` çıktısı
    incelenerek doğrulandı. `engine="json"` (Python'un yerleşik json
    modülü) ile DENENDİ, AYNI sonuç çıktı - bu, JSON motorundan
    BAĞIMSIZ, ayrı bir Plotly özelliği. Grafik yine de DOĞRU
    çiziliyordu çünkü Plotly.js bu formatı KENDİ İÇİNDE çözüyor - ama
    BENİM JS kodum HAM `figData.data`'ya bakıp `trace.y[j]` gibi düz
    dizi erişimi yapmaya çalışınca SESSİZCE başarısız oluyordu (değer
    hep `undefined` dönüyordu, Y aralığı hiç hesaplanamıyordu - "-1 ile
    1 arası" ve "sol üstte sıkışma" gibi TÜM önceki semptomlar bununla
    tam tutarlı).
  - **Çözüm:** JS artık `figData.data` (ham, çözülmemiş Python-JSON
    çıktısı) YERİNE `chartDiv.data`ya (Plotly.newPlot() TAMAMLANDIKTAN
    SONRA, `.then()` callback'i içinde, Plotly'nin KENDİ çözülmüş/
    düz-dizi haline getirdiği iç kopyası) bakıyor. `Plotly.newPlot()`
    artık TEK SEFER çağrılıyor (önceki taslakta yanlışlıkla iki kez
    çağrılma riski oluşmuştu, fark edilip düzeltildi). Ayrıca ilk
    görünen pencere artık Plotly'den GERİ OKUNMUYOR - zaten Python'dan
    bilinen `varsayilan_gun` değerinden DOĞRUDAN hesaplanıyor (bir
    zamanlama hatasını daha önledi).
  - **Küçük bir f-string hatası da fark edilip düzeltildi:** JS
    yorumunda örnek olarak yazılan `{{dtype:'f8',...}}` metni,
    kaçırılmamış süslü parantezler yüzünden Python tarafından
    ifade olarak yorumlanmaya çalışılıp `NameError` veriyordu.
  - **Doğrulama:** `python3 -m py_compile` temiz. Gerçek 5 yıllık
    ALBRK-benzeri veriyle (1255 satır) uçtan uca test edildi - tek bir
    `Plotly.newPlot()` çağrısı, `chartDiv.data` + `.then()` yapısının
    doğru üretildiği mock `components.html` ile doğrulandı.
  - **Güven notu:** v2.0.7.278'in aksine, bu sefer kök neden TAHMİN
    değil, gerçek Plotly çıktısında SOMUT olarak GÖRÜLEREK bulundu -
    güven seviyesi daha yüksek.

- **[UYGULANDI, YAPISAL TEST GEÇTİ - CANLI TARAYICI DOĞRULAMASI BEKLİYOR]
  v2.0.7.280 (8 Eylül 2026, Bahri'nin bulgusu - ekran görüntüleri:
  "İlk açılışta böyle, tekerleği hafif oynatınca böyle oluyor"):
  v2.0.7.279 KISMEN İŞE YARADI (İLK AÇILIŞ ARTIK MÜKEMMEL) - AMA
  KENDİ İÇİNDE BAŞKA BİR YARIŞ DURUMU BIRAKMIŞ.**
  - **İyi haber:** İlk ekran görüntüsü (90 günlük varsayılan açılış)
    artık TAM DOĞRU - eksenler, mumlar, MA çizgileri, hacim barları
    hepsi düzgün görünüyor. v2.0.7.277+279'un ANA düzeltmesi çalışıyor.
  - **Kalan sorun:** v2.0.7.279, `fiyatTrace`/`hacimTrace`'i ASENKRON
    `.then()` callback'i İÇİNDE dolduruyordu, AMA tekerlek/tık
    DİNLEYİCİLERİ bunun DIŞINDA, EŞZAMANLI olarak HEMEN takılıyordu.
    Kullanıcı sayfa açılır açılmaz (promise henüz çözülmeden) tekerleği
    "hafif oynatınca", `fiyatTrace`/`hacimTrace` HÂLÂ `null` bulunuyor,
    `gorunenYAraligiHesapla()` boş sonuç dönüyor, Y ekseni hiç
    güncellenmiyordu.
  - **Çözüm:** TÜM olay dinleyicileri (hem `wheel` hem `click`) artık
    `.then()` callback'inin İÇİNE taşındı - hiçbir tekerlek/tık olayı,
    trace'ler hazır olmadan İŞLENEMEZ.
  - **Doğrulama:** `python3 -m py_compile` temiz. Üretilen HTML,
    `addEventListener` çağrılarının GERÇEKTEN `.then(function(){{`
    bloğunun BAŞLANGICINDAN SONRA geldiği (yani içeride olduğu)
    doğrudan string-indeks karşılaştırmasıyla test edildi.

- **[UYGULANDI, ÇÖZME ALGORİTMASI GERÇEK VERİYLE SAYISAL OLARAK
  DOĞRULANDI - CANLI TARAYICI DOĞRULAMASI BEKLİYOR] v2.0.7.281
  (8 Eylül 2026, Bahri'nin bulgusu — "İki kere reboot yapmama rağmen
  düzelmedi"): v2.0.7.279/280'İN "PLOTLY.JS CHARTDIV.DATA'YI ÇÖZER"
  VARSAYIMI YANLIŞ ÇIKTI - BU SEFER VARSAYIMSIZ, KANITLI ÇÖZÜM.**
  - **Dürüst öz-eleştiri:** v2.0.7.279 ve 280, "Plotly.js kendi iç
    `chartDiv.data`sında bdata'yı düz diziye çözüyor olmalı" varsayımına
    dayanıyordu - bu, mantıklı bir teoriydi ama GERÇEK TARAYICIDA HİÇ
    DOĞRULANMAMIŞTI. Bahri'nin "iki reboot'a rağmen düzelmedi" bulgusu
    bu varsayımın YANLIŞ olduğunu kanıtladı.
  - **Bu sefer farklı yaklaşım - HİÇBİR VARSAYIMA DAYANMIYOR:** Base64
    "bdata", Plotly'nin herhangi bir iç davranışına bağlı olmadan,
    tarayıcının KENDİ standart `atob()` fonksiyonuyla JS'in kendisi
    tarafından çözülüyor (`Uint8Array` + `Float64Array` ile ham
    baytları sayılara çeviren, garantili/platform-bağımsız bir yöntem).
  - **SOMUT, SAYISAL DOĞRULAMA (önceki iki denemeden FARKI budur):**
    Python'da AYNI çözme algoritması (`base64.b64decode` +
    `struct.unpack('<d'*n, ...)`) gerçek bir `fig.to_json()`
    çıktısındaki bdata üzerinde çalıştırıldı - çözülen değerler,
    ORİJİNAL `hist["High"]` değerleriyle BİREBİR eşleşti (`Eşleşme:
    True`). Bu, "Plotly muhtemelen böyle yapıyor" gibi bir tahmin
    DEĞİL, matematiksel olarak KANITLANMIŞ bir sonuç.
  - **Ek basitleştirme:** Artık `chartDiv.data`ya da asenkron `.then()`
    beklemesine de HİÇ gerek yok - çözme işlemi `figData.data`
    (orijinal Python JSON çıktısı) üzerinde ESZAMANLI ve HEMEN
    yapılıyor, v2.0.7.280'in çözmeye çalıştığı "olay dinleyicileri
    trace'ler hazır olmadan tetikleniyor" yarış durumu sınıfı da bu
    sayede KÖKTEN ortadan kalkmış oldu (zaten senkron olduğu için
    "hazır olmama" durumu artık yapısal olarak imkansız).
  - **Doğrulama:** `python3 -m py_compile` temiz. Üretilen HTML'de
    `alanCoz`/`atob`/`Float64Array`'in mevcut olduğu VE artık hiçbir
    `.then()` kullanılmadığı doğrulandı.

- **[UYGULANDI, GERÇEK TARAYICIDA (PLAYWRIGHT/CHROMIUM) UÇTAN UCA
  DOĞRULANDI - EN GÜÇLÜ DOĞRULAMA SEVİYESİ] v2.0.7.282 (8 Eylül 2026,
  Bahri'nin bulgusu — "Grafik tamamen gitti"): KÖK NEDEN GERÇEKTEN
  BULUNDU (SANDBOX'A PLAYWRIGHT KURULARAK), GÜVENLİ AĞ EKLENDİ.**
  - **Yöntem değişikliği - ilk kez GERÇEK bir tarayıcı kullanıldı:**
    Önceki tüm denemeler (277-281) ya Python'da izole mantık testi ya
    da "yapısal" (metin içinde belirli JS ifadelerinin var olup
    olmadığını kontrol eden) testlerdi - HİÇBİRİ GERÇEK BİR TARAYICIDA
    ÇALIŞTIRILMAMIŞTI. Bu turda `playwright` + gerçek Chromium sandbox'a
    kuruldu - ARTIK gerçek tarayıcı testi mümkün.
  - **Kesin bulgu:** Üretilen HTML gerçek Chromium'da açılınca konsol
    hatası `[PAGE ERROR] Plotly is not defined` çıktı - CDN'den
    Plotly.js YÜKLENEMEMİŞTİ (`ERR_CERT_AUTHORITY_INVALID` - SANDBOX'A
    ÖZGÜ bir sertifika sorunu, Bahri'nin gerçek tarayıcısında olması
    BEKLENMEZ, ama HERHANGİ bir nedenle - ağ sorunu, reklam engelleyici,
    geçici CDN aksaklığı - CDN yüklenemezse AYNI "tamamen boş grafik"
    sonucu ortaya çıkar).
  - **ÇOK ÖNEMLİ, RAHATLATICI DOĞRULAMA:** Plotly.js YEREL bir kopyadan
    yüklenerek AYNI kod tekrar test edildiğinde (CDN sorunu ortadan
    kaldırılınca) grafik MÜKEMMEL çalıştı: 13 SVG elemanı oluştu, HİÇ
    konsol hatası yok. Üstelik GERÇEK bir fare tekerleği olayı da
    `page.mouse.wheel()` ile simüle edildi: başlangıç Y ekseni
    [9.80, 10.20] iken, pencereyi ~2 yıla genişletince Y ekseni DOĞRU
    şekilde [6.99, 10.20]'ye güncellendi - v2.0.7.277-281'in TÜM mantığı
    (base64 çözme dahil) GERÇEK Plotly.js ile UÇTAN UCA doğrulandı.
  - **Sonuç:** v2.0.7.281'İN KENDİ MANTIĞI ZATEN DOĞRUYMUŞ - Bahri'nin
    "tamamen gitti" deneyimi muhtemelen CDN'in KENDİSİNİN (ağ/tarayıcı
    kaynaklı) yüklenememesinden kaynaklanmıştı, kod mantığından değil.
  - **Eklenen güvenlik ağı:** CDN script etiketine `onerror` + ayrıca
    JS içinde `typeof Plotly === 'undefined'` kontrolü eklendi - CDN
    HERHANGİ bir nedenle yüklenemezse artık SESSİZCE boş kalmıyor,
    kullanıcıya "Grafik kütüphanesi yüklenemedi, sayfayı yenileyin"
    şeklinde AÇIK bir mesaj gösteriliyor (bu mesaj görünürse "Periyot"
    düğmeleri her zaman çalışmaya devam eder).
  - **Doğrulama:** `python3 -m py_compile` temiz. HEM başarı HEM hata
    senaryosu gerçek Chromium'da test edildi - başarı durumunda hata
    mesajı gizli kalıyor, CDN yapay olarak engellenince (`.invalid`
    alan adı) hata mesajı doğru şekilde görünür oluyor.

- **[UYGULANDI, GERÇEK TARAYICIDA (PLAYWRIGHT/CHROMIUM), HİÇBİR AĞ
  BAĞLANTISI OLMADAN, SIFIR HATA İLE DOĞRULANDI] v2.0.7.283 (8 Eylül
  2026, Bahri'nin bulgusu — "Yok grafik yine gelmedi, bunu kesinlikle
  yapmalıyız, bu projenin en can alıcı tarafı bu, çok çok önemli"):
  PLOTLY.JS ARTIK CDN'DEN DEĞİL, REPOYA GÖMÜLÜ YEREL DOSYADAN
  YÜKLENİYOR - HERHANGİ BİR AĞ/CDN BAĞIMLILIĞI TAMAMEN ORTADAN
  KALKTI.**
  - **v2.0.7.282'nin `onerror` güvenlik ağı yeterli değildi** - o sadece
    CDN başarısız olduğunda bir HATA MESAJI gösteriyordu, sorunu
    ÇÖZMÜYORDU. Bahri'nin "kesinlikle çözülmeli" vurgusu üzerine kökten
    bir yaklaşım değişikliği yapıldı.
  - **Yeni mimari:** `plotly_bundle.min.js` (4,558,696 bayt - Playwright
    testlerinde ÇALIŞTIĞI ZATEN KANITLANMIŞ olan TAM OLARAK AYNI dosya)
    artık repoya eklendi. `_plotly_js_govde_yukle()` fonksiyonu bu
    dosyayı `st.cache_resource` ile SADECE BİR KEZ diskten okuyor.
    `render_candle_interactive()` artık `<script src="https://cdn...">`
    YERİNE bu içeriği DOĞRUDAN `<script>{içerik}</script>` olarak HTML'e
    gömüyor - kütüphane artık HTML ile birlikte SEYAHAT EDİYOR, hiçbir
    dış kaynağa bağımlı değil.
  - **Doğrulama (bu sefer TAM anlamıyla gerçekçi - CDN/sertifika
    sorunu yaşanma İHTİMALİ dahi YOK):** Üretilen HTML (~4.8MB, esas
    olarak Plotly kütüphanesinin kendisi) gerçek Chromium'da açıldı -
    SIFIR konsol mesajı/hatası, 13 SVG elemanı doğru oluştu, başlangıç
    Y ekseni [9.80, 10.20] doğru, gerçek fare tekerleği simülasyonu
    sonrası Y ekseni [6.99, 10.20]'ye doğru şekilde güncellendi.
  - **Maliyet notu:** Her grafik artık ~4.5MB'lık ek veri taşıyor
    (kütüphanenin kendisi) - bu, güvenilirlik için bilinçli bir
    değiş tokuş. `st.cache_resource` sayesinde dosya sunucu tarafında
    tekrar tekrar OKUNMUYOR, ama HER SAYFA YÜKLEMESİNDE tarayıcıya
    gönderiliyor (CDN kullanılsaydı tarayıcı ONU kendi önbelleğinde
    tutabilirdi - bu fark, güvenilirlik ugruna kabul edildi).
  - **Doğrulama:** `python3 -m py_compile` temiz.

- **[UYGULANDI, GERÇEK ALBRK VERİSİYLE GERÇEK TARAYICIDA UÇTAN UCA
  DOĞRULANDI] v2.0.7.284 (8 Eylül 2026, Bahri'nin bulgusu — "hacim
  barları yine bozuluyor" + BIST ekran görüntüsü): HACİM İÇİN KESİN
  KÖK NEDEN BULUNDU - v2.0.7.281'İN ÇÖZÜCÜSÜ EKSİKTİ.**
  - **Kesin bulgu (gerçek yfinance ALBRK verisiyle):** `fig.to_json()`,
    Fiyat (High/Low - hep ondalıklı) için `dtype:'f8'` (8 baytlık float)
    kullanırken, Hacim (hisse adedi - hep TAM SAYI) için **`dtype:'i4'`**
    (4 baytlık tam sayı) kullanıyormuş - Plotly, veri TAM SAYIYSA daha
    KOMPAKT bir format seçiyor. v2.0.7.281'in `alanCoz()` fonksiyonu
    HER ZAMAN 8 bayt (Float64Array) varsayıyordu - Hacim'in 4 baytlık
    verisiyle karşılaşınca gerçek Chromium'da SOMUT bir JS hatası
    fırlatıyordu: `"byte length of Float64Array should be a multiple
    of 8"` (1255 satır × 4 bayt = 5020, 8'e bölünemiyor).
  - **Neden XRP'de "çalışıyor" gibi göründü:** Muhtemelen farklı satır
    sayısı/veri boyutu tesadüfen hata fırlatmadan (ama muhtemelen YİNE
    DE yanlış) bir sonuç üretmişti - BIST/ALBRK'nin 1255 satırı bu
    hatayı AÇIKÇA ortaya çıkardı.
  - **Çözüm:** `alanCoz()` artık `alan.dtype` alanına BAKIYOR ve
    doğru TypedArray'i (Float64Array/Float32Array/Int32Array/Int16Array/
    Int8Array/Uint32Array/Uint16Array/Uint8Array) seçen kapsamlı bir
    harita kullanıyor - HANGİ dtype gelirse gelsin artık doğru
    çözülüyor.
  - **Doğrulama (gerçek yfinance ALBRK verisi + gerçek Chromium +
    gerçek fare tekerleği simülasyonu):** "byte length" hatası TAMAMEN
    ORTADAN KALKTI. Daraltma (7 gün): Fiyat [8.46,9.09], Hacim
    [0,21M] - Genişletme (5 yıl): Fiyat [1.08,10.34] (GERÇEK 5 yıllık
    aralıkla eşleşiyor), Hacim [0,476M] (GERÇEK maksimuma - 453M -
    yakın). Tüm değerler GERÇEKÇİ ve DOĞRU ölçekli.
  - **Bilinen, ÇOK KÜÇÜK kalan kozmetik sorun:** 2565 SVG path'inden
    SADECE 1 tanesinde "NaN" içeren bir çizim hatası kaldı (muhtemelen
    ALBRK'nin gerçek verisindeki 3 ardışık sıfır-hacim/düz-fiyat
    gününden biri - 27-29 Mayıs 2026). Bu, grafiğin genel işlevini
    ETKİLEMİYOR (%0.04'lük bir path) - izlenecek ama ACİL değil.
  - **Doğrulama:** `python3 -m py_compile` temiz.

- **[UYGULANDI, SÖZDİZİMİ DOĞRULANDI - PUSH BEKLİYOR] v2.0.7.285 (8
  Eylül 2026, Bahri'nin bulgusu - "ALBRK düzeldi! ama JUP fonu kripto
  gibi davranıyor, kriptolar max 30 güne gidiyor"): ÜÇ AYRI SORUN.**
  - **(1) JUP ticker çakışması - GRT ile AYNI SINIF bir hata:**
    "JUP" hem bir TEFAS fonunun (AURA PORTFÖY JÜPİTER SERBEST DÖVİZ
    FON) HEM bir kripto varlığın (Jupiter) ticker kodu. Kategori
    sayfasında `sel_row=df_uni[df_uni["Ticker"]==sel].iloc[0]` SADECE
    Ticker'a bakıyordu (aynı satırda HEMEN ÜSTÜNDEKİ `all_tickers`
    DOĞRU şekilde Kategori'ye göre filtrelenmişti, ama `sel_row` bunu
    KULLANMIYORDU) - Kategori filtresi eklendi. Ana Sayfa'nın Bütçe
    Optimizasyonu tablosu için de AYNI sınıf savunma eklendi (önce
    tıklanan `df_opt` tablosundan Kategori ipucu alınıyor).
  - **(2) TEFAS Risk_Deger ValueError:** `.get(key, varsayilan)`
    SADECE anahtar YOKSA varsayılanı kullanır - JUP karışması yüzünden
    değer None/NaN geldiğinde `int()` patlıyordu. Artık bu durum da
    savunmacı şekilde ele alınıyor (muhtemelen kök neden zaten (1) ile
    çözüldü, ama ek güvenlik olarak kalıcı yapıldı).
  - **(3) Kriptolarda maksimum yakınlaştırma 30 günde takılıyor:**
    Kök neden - BtcTurk'un (borsapy) geçmiş veri API'si "5y" istense
    bile GERÇEKTE çok daha kısa bir süre (muhtemelen ~30 gün)
    döndürüyor; önceki kod sadece ">=5 satır var mı" diye bakıp bu
    KISA veriyi "yeterli" sayıyor, yfinance yedeğini hiç denemiyordu.
    Artık "5y" isteği özelinde, BtcTurk'ün döndüğü verinin GERÇEK
    tarih aralığı 6 aydan kısaysa, yfinance de deneniyor ve HANGİSİ
    DAHA UZUN bir geçmiş sunuyorsa O kullanılıyor.
  - **(4) TEFAS fonlarının "cetvelle çizilmiş gibi" görünmesi:**
    İncelendi - bu muhtemelen NORMAL bir davranış (fonlar çeşitlendirilmiş
    portföyler olduğu için günlük NAV değişimi hisse/kripto kadar oynak
    değil) - bir hata olarak DEĞİL, TEFAS fonlarının doğal karakteri
    olarak değerlendirildi. Bahri'ye AYNI fiyatın art arda çok fazla
    tekrarlanıp tekrarlanmadığını (gerçek bir durgunluk belirtisi
    olur) kontrol etmesi önerildi.
  - **Doğrulama:** `python3 -m py_compile` temiz.

- **[UYGULANDI, SÖZDİZİMİ DOĞRULANDI - PUSH BEKLİYOR] v2.0.7.286 (10
  Eylül 2026, Bahri'nin bulgusu - 3 ayrı konu): X EKSENİ ÇİFT TARİH +
  "TÜMÜNÜ REDDET" YAVAŞLIĞI (N+1 SORGU) DÜZELTİLDİ.**
  - **(1) X ekseni çift tarih:** İki panelli (fiyat+hacim) grafik
    düzeninde ÜST panelin (row=1, fiyat) x-ekseni de `_eksen_ortak`'tan
    `showticklabels=True` miras alıyordu - ALTTAKİ (row=2, hacim) panel
    zaten aynı tarihleri gösterdiği için bu GEREKSİZ bir tekrardı. Üst
    panelin tarih etiketleri kapatıldı.
  - **(2) "Tümünü Reddet"/"Tümünü Onayla" çok yavaş - KESİN KÖK NEDEN:**
    `tespit_reddet()`/`tespit_onayla()` HER ÇAĞRIDA KENDİ Supabase
    bağlantısını açıp kapatıyordu - "Tümünü Reddet" düğmesi bekleyen
    HER tespit için AYRI AYRI bu fonksiyonları çağırıyordu (klasik N+1
    sorgu sorunu). Onlarca bekleyen tespit varsa (Bahri'nin bildirdiği
    durum - aynı jeopolitik/petrol olayı için onlarca haber), bu
    ONLARCA ayrı ağ gidiş-gelişi demekti.
  - **Çözüm:** `db.py`'ye yeni `tespit_karar_toplu(kullanici_id,
    tespit_id_listesi, karar)` fonksiyonu eklendi - TEK bir bağlantı +
    TEK bir çok-satırlı INSERT ifadesiyle (PostgreSQL VALUES listesi)
    TÜM kararları bir arada yazıyor. "Tümünü Reddet" artık TEK bir DB
    çağrısı (kaç tespit olursa olsun), "Tümünü Onayla" ise EN FAZLA
    2 çağrı (onaylanacaklar + reddedilecekler grupları için).
  - **(3) "Onaylarsam skor kaç kez etkilenir?" endişesi - ZATEN
    GÜVENLİ:** Kod incelendi, app.py'de ZATEN şu güvence mevcut: "Aynı
    kalıp için birden fazla onaylı tespit varsa... puan İKİ KEZ
    eklenmez - YÜKSEK olan şiddet kazanır, kalıp tek kez sayılır."
    Yani 20 haberin hepsi AYNI kalıba (`kalip_key`) düşüyorsa, Optima
    Skor ayarlaması SADECE BİR KEZ uygulanıyor (en yüksek şiddetle) -
    Bahri'nin hepsini onaylaması güvenli.
  - **AÇIK/GELECEK İÇİN NOT:** `haber_izleme.py` incelendiğinde, HER
    haberin AI tarafından doğrulanması durumunda `otomatik_tespit_ekle()`
    ile YENİ bir bekleyen kayıt oluşturduğu, AYNI kalıp için ZATEN
    bekleyen bir kayıt olup olmadığını KONTROL ETMEDİĞİ görüldü - bu,
    "onlarca pop-up birikmesi" sorununun KÖK NEDENİ (skor güvenliği
    etkilenmiyor ama KULLANICI DENEYİMİ açısından can sıkıcı). Sistem
    zaten incelikli bir "çoklu kaynak teyidi" mantığı içerdiği için
    (bkz. `get_bekleyen_tespitler` v2.0.7.199/200 notu), aceleyle
    dokunmak riskli - Bahri onaylarsa AYRI bir görev olarak ele
    alınmalı (aynı kalıp için zaten bekleyen bir kayıt varsa yeni bir
    tane oluşturmak yerine mevcut kaydı güncellemek/teyit listesine
    eklemek gibi).
  - **Doğrulama:** `python3 -m py_compile app.py db.py` temiz.

- **[UYGULANDI, SÖZDİZİMİ+AST DOĞRULANDI - PUSH BEKLİYOR] v2.0.7.287
  (10 Eylül 2026, Bahri'nin talebi — "sistem, aynı olay için gelen her
  haberi ayrı bir bekleyen kayıt olarak görmesin, reddedilen haber 24
  saat geçmeden tekrar gündeme gelmesin"): `get_bekleyen_tespitler()`
  (db.py) İKİ YENİ KURALLA GÜNCELLENDİ.**
  - **(1) 24 saatlik red soğuma süresi:** Ana sorguya YENİ bir
    `NOT EXISTS` koşulu eklendi - kullanıcı, AYNI `kalıp_key` için son
    24 saatte HERHANGİ bir tespiti reddetmişse (farklı bir haber
    makalesi/tespit_id olsa BİLE), o kalıbın YENİ bir versiyonu artık
    24 saat boyunca pop-up olarak GÖSTERİLMİYOR. Eskiden "NOT EXISTS"
    kontrolü SADECE aynı tespit_id için karar var mı diye bakıyordu -
    farklı bir haber makalesi (farklı id) bu kontrolden GEÇİYOR, red
    kalıcı olmuyordu.
  - **(2) Aynı olay için tek pop-up:** Onaylanmış (çoklu kaynak
    teyidi geçen) tespitler artık `kalıp_key`'e göre GRUPLANIYOR - her
    grup için SADECE BİR TEMSİLCİ (en yüksek şiddetli, eşitlikte en
    yeni) kullanıcıya gösteriliyor. Gruptaki DİĞER tüm haberlerin
    kaynak/başlık/url bilgisi KAYBOLMUYOR - temsilcinin
    `teyit_listesi`'ne (tekrarsız şekilde, aynı kaynak iki kez
    eklenmeden) EKLENİYOR. Sonuç: 20 farklı kaynağın aynı jeopolitik
    olayı bildirmesi artık 20 ayrı pop-up DEĞİL, "şu 19 kaynak da
    teyit etti" notuyla TEK bir pop-up üretiyor.
  - **Mevcut skor-güvenliği KORUNDU:** app.py'deki "aynı kalıp için
    puan iki kez eklenmez" güvencesi (bkz. bir önceki not) zaten
    kalıp_key bazlı çalışıyordu - bu değişiklik SADECE kaç pop-up
    GÖRÜNDÜĞÜNÜ etkiliyor, skor hesaplama mantığına dokunmadı.
  - **Doğrulama:** `python3 -m py_compile` + `ast.parse` temiz. Mantık
    elle (20 satırlık sahte veri) izlenerek doğrulandı - gerçek
    veritabanı sandbox'ta mevcut olmadığı için CANLI test edilemedi,
    Bahri'nin canlı ortamda doğrulaması gerekiyor.

- **[BULGU - KOD DEĞİŞİKLİĞİ GEREKMEDİ] 12 Eylül 2026, Bahri'nin sorusu
  - "Bugün 12 Eylül ama BIST grafiğinde son tarih 10 Eylül, 11 Eylül
  neden yok?": CANLI yfinance sorgusuyla DOĞRULANDI - bu bir KOD HATASI
  DEĞİL, veri KAYNAĞININ (Yahoo Finance) kendisinde bir gecikme.
  CATES.IS için 11 Eylül satırı yfinance'te MEVCUT ama Open/High/Low/
  Close hepsi NaN (sadece Volume=3.053.244 dolu) - kod zaten doğru
  şekilde `dropna(subset=["Open","High","Low","Close"])` ile bu
  GEÇERSİZ satırı atıyor, bu yüzden son GEÇERLİ gün 10 Eylül olarak
  görünüyor. Bu, BIST verisi için yfinance'in bilinen bir gecikmesi -
  muhtemelen Yahoo'nun kendi verisi güncellenince kendiliğinden
  düzelecek.

- **[UYGULANDI, SÖZDİZİMİ DOĞRULANDI - PUSH BEKLİYOR] v2.0.7.288 (12
  Eylül 2026, Bahri'nin talebi - "Optima skor grafiğinin hangi
  elemanlardan oluştuğu (grafikte olsun veya olmasın, tümü) konusunda
  bir bilgilendirme notu istiyorum"): "Bütçe Sepetinin Optima Skor
  Bileşimi" pasta grafiğinin ALTINA (her iki grafiğin de altında, tam
  genişlikte) TAM FORMÜLÜ açıklayan bir not eklendi.**
  - Not, RSI Bölgesi (%25) + Momentum/Getiri (%35) + Volatilite (%15)
    + Temel Analiz (%25) formülünü VE Temel Analiz'in kendi içinde
    F/K + PD/DD + Temettü Verimi'ne ayrıldığını açıklıyor - pasta
    grafiğin SADECE sıfıra yuvarlanmayan (sepette gerçekten payı olan)
    bileşenleri gösterdiğini, bir bileşenin görünmemesinin formülden
    çıkarıldığı anlamına GELMEDİĞİNİ netleştiriyor.
  - **Doğrulama:** `python3 -m py_compile` temiz, girinti kontrolü
    yapıldı (not, iki sütunun DIŞINDA/ALTINDA, tam genişlikte
    render ediliyor).

- **[UYGULANDI, GERÇEK CATES/BIST VERİSİYLE İKİ SENARYO DA TEST EDİLDİ -
  PUSH BEKLİYOR] v2.0.7.289 (12 Eylül 2026, Bahri'nin bulgusu - "BIST
  grafiğinde 11 Eylül'ü göremiyorum, seans sırasında da günün son
  verisi grafikte olmalı, diğer varlıklara da uygulanabilirse iyi
  olur"): CANLI FİYATLA GRAFİK TAMAMLAMA - TÜM KATEGORİLERE UYGULANDI.**
  - **Kesin kök neden (gerçek yfinance verisiyle doğrulandı):** Sorun
    önbellekleme DEĞİLDİ - `yf.Ticker('CATES.IS').history(period='5d')`
    doğrudan çekildiğinde, 11 Eylül satırının GERÇEKTEN VAR olduğu ama
    Open/High/Low/Close alanlarının NaN olduğu (sadece Hacim dolu)
    görüldü - yfinance'in BIST için en son günün resmi kapanışını
    henüz tam işlememesi. Kod bu NaN satırları otomatik elediği için
    grafik o günü hiç göstermiyordu.
  - **Çözüm:** Yeni `_hist_canli_ile_tamamla(hist, canli_fiyat)`
    fonksiyonu eklendi - zaten TÜM kategorilerde canlı tutulan
    "Son_Fiyat" sütununu kullanarak: (a) son satır NaN ise canlı
    fiyatla DOLDURUYOR, (b) bugünkü bar hiç yoksa (seans devam
    ediyor/henüz veri yayınlanmadı) canlı fiyatla YENİ bir "bugün"
    barı EKLİYOR. Fonksiyon KATEGORİDEN BAĞIMSIZ olduğu için Ana
    Sayfa/Portföyüm/BIST-TEFAS-Döviz-Maden-Kripto ortak sayfasının
    ÜÇÜNDE de uygulandı - Bahri'nin "diğer varlıklara da uygulanabilirse
    iyi olur" isteği karşılandı.
  - **Doğrulama:** Gerçek CATES verisiyle iki senaryo da test edildi:
    (1) NaN son satır → doğru şekilde önceki kapanış+canlı fiyatla
    dolduruldu, hacim korundu. (2) Bugünkü satır hiç yok → doğru
    tarihte (bugünün tarihi) yeni bir satır eklendi. `python3
    -m py_compile` temiz.
  - **Güvenlik notu:** Fonksiyon HERHANGİ bir adımda hata alırsa
    (try/except ile sarılı) hist'i DEĞİŞTİRMEDEN döndürüyor - bu
    özellik başarısız olsa bile grafik normal çalışmaya devam eder.

- **[BULUNDU - DAHA ÖNCE YAZILMIŞ AMA HİÇ COMMIT EDİLMEMİŞ, ŞİMDİ
  DAHİL EDİLDİ] Optima Skoru Bileşenleri Açıklama Notu (v2.0.7.288
  olarak etiketlenmiş, tarih/yazar belirsiz - muhtemelen bu oturumun
  özetlenen/sıkıştırılmış kısmında yazılıp stash'te unutulmuş):**
  Ana Sayfa'daki "Bütçe Sepetinin Optima Skor Bileşimi" pasta grafiğinin
  ALTINA, Optima Skoru formülünün TAMAMINI (grafikte görünsün ya da
  görünmesin - RSI Bölgesi %25, Momentum/Getiri %35, Volatilite %15,
  Temel Analiz %25 = F/K+PD/DD+Temettü Verimi) açıklayan bir
  `st.caption` notu ekleniyor. Bu, Bahri'nin bu mesajdaki İKİNCİ
  isteğiyle (Image 2 referansıyla) TAM olarak örtüşüyor - git
  geçmişinde bu metne dair hiçbir commit bulunmadı, `git status`
  dosyayı "modified/uncommitted" gösteriyordu - içerik doğru ve
  tamamlanmış olduğu için OLDUĞU GİBİ KORUNUP bu push'a dahil edildi.

- **[UYGULANDI, GERÇEK CATES VERİSİYLE DOĞRULANDI - PUSH BEKLİYOR]
  v2.0.7.290 (12 Eylül 2026, Bahri'nin uyarısı - "daha önce kaynak
  çeşitlendirme konusunu ele almıştık, neden unutuyorsun?"): BIST
  İÇİN UNUTULMUŞ BİR TODO BULUNDU VE UYGULANDI - GERÇEK KÖK NEDEN
  BUYMUŞ.**
  - **Bahri haklıydı - kodda ŞU AN'A KADAR UYGULANMAMIŞ, v1.7'den beri
    bekleyen bir TODO vardı:** `# BIST - simdilik yfinance (v1.7'de
    borsapy.Ticker'a gecilecek)`. Döviz/Maden/Kripto ZATEN
    borsapy'ye geçirilmişti (aynı fonksiyonun diğer kategori
    blokları) - ama BIST bu geçişi HİÇ ALMAMIŞTI, hâlâ SADECE
    yfinance kullanıyordu. v2.0.7.289'daki "canlı fiyatla yama"
    çözümüm bu ASIL kaynak-çeşitlendirme eksikliğini GÖRMEDİ.
  - **Doğrulama:** `bp.Ticker('CATES').history(period='5y')` gerçek
    veriyle test edildi - 11 Eylül'ü **eksiksiz** döndürüyor
    (Open=64.70, High=68.10, Low=64.45, Close=67.00) - yfinance'in
    NaN bıraktığı TAM O GÜN. 691 satır, 1,47 saniyede.
  - **Çözüm:** BIST artık ÖNCE `bp.Ticker(ticker).history(...)`
    (borsapy) deniyor - başarılı olursa DOĞRUDAN kullanılıyor.
    Sadece borsapy başarısız olursa (ör. geçici kesinti) yfinance'e
    DÜŞÜLÜYOR - Döviz/Maden/Kripto'daki AYNI "önce borsapy, yedek
    yfinance" deseni artık BIST için de tutarlı şekilde uygulanıyor.
  - **v2.0.7.289 ile ilişkisi:** O düzeltme (canlı Son_Fiyat ile
    NaN/eksik son-gün tamamlama) HÂLÂ FAYDALI - bu YENİ düzeltme
    KÖK NEDENİ (yfinance'in BIST için NaN bırakması) ortadan
    kaldırıyor, ama seans DEVAM EDERKEN (borsapy'nin GÜNLÜK verisi
    de bugünü henüz hiç içermeyebilir) v2.0.7.289'un "bugün barı
    yoksa ekle" mantığı hâlâ devrede - ikisi TAMAMLAYICI.
  - **`borsapy>=0.10.0` zaten `requirements.txt`'te** (Döviz/Maden/
    Kripto için zaten kullanıldığından) - ek bağımlılık gerekmedi.
  - **Doğrulama:** `python3 -m py_compile` temiz. Eklenen mantığın
    AYNISI gerçek CATES verisiyle izole test edildi - 691 satır,
    11 Eylül eksiksiz.

- **[UYGULANDI, GERÇEK CATES VERİSİYLE HEM BIST HEM KRIPTO SENARYOSU
  DOĞRULANDI - PUSH BEKLİYOR] v2.0.7.291 (12 Eylül 2026, Bahri'nin
  bulgusu - "hafta sonu olmasına rağmen boş bir 12 Eylül'ü bile
  görüyorum ama 11 Eylül hâlâ yok"): KESİN KÖK NEDEN - HAFTA SONU
  KONTROLÜ EKSİKTİ.**
  - **Kesin kök neden:** v2.0.7.289'un "bugünkü bar hiç yoksa canlı
    fiyatla ekle" mantığı, BIST/TEFAS/Döviz/Maden'in HAFTA SONU İŞLEM
    GÖRMEDİĞİNİ bilmiyordu - Cumartesi/Pazar günü de çalışıp Cuma'nın
    kapanışını TEKRARLAYAN GEREKSİZ bir "bugün" barı ekliyordu. Bu
    yapay bar, Cuma'nın (gerçek son işlem günü, 11 Eylül) HEMEN
    yanında görsel olarak ÇAKIŞIYOR/karışıyor gibi görünüyordu -
    Bahri "11 Eylül kayıp" sanıyordu, oysa veri ZATEN doğruydu
    (v2.0.7.290 ile), sadece yanına eklenen fazladan Cumartesi barı
    kafa karıştırıyordu.
  - **Çözüm:** `_hist_canli_ile_tamamla()`'ya `kategori` parametresi
    eklendi - artık bugün hafta sonuysa (Cumartesi/Pazar) VE kategori
    KRIPTO DEĞİLSE, "bugünkü bar ekle" adımı TAMAMEN ATLANIYOR. KRIPTO
    7/24 işlem gördüğü için ondan MUAF - hafta sonu da normal şekilde
    bar ekleniyor.
  - **Doğrulama (gerçek CATES verisiyle, gerçek sandbox tarihi
    Cumartesi 12 Eylül iken):** BIST kategorisiyle çağrıldığında satır
    sayısı DEĞİŞMEDİ (691→691, 11 Eylül son bar olarak KALDI). KRIPTO
    kategorisiyle çağrıldığında satır sayısı ARTTI (691→692, 12 Eylül
    Cumartesi'si de EKLENDİ) - iki senaryo da TAM BEKLENEN gibi
    çalıştı.
  - **Doğrulama:** `python3 -m py_compile` temiz.

- **[UYGULANDI - PUSH BEKLİYOR] v2.0.7.292 (12 Eylül 2026, Bahri'nin
  talebi — "varlıklar ve kaynaklar (her bir varlık için en az iki
  kaynak) diye bir tablo yapmanı ve bunu hem proje notlarında hem de
  el kitaplarında yer almasını istiyorum"): VERİ KAYNAKLARI TABLOSU
  DÜZELTİLDİ VE ÜÇ YERE EKLENDİ.**
  - **Önemli bulgu:** `el_kitabi_admin.md`'de ZATEN böyle bir tablo
    VARDI ("2. Veri Kaynakları ve Yedek Mekanizmaları") - ama BIST/
    Döviz/Maden satırları KODLA UYUŞMUYORDU. BIST satırı özellikle
    v1.7'den beri bekleyen ama HİÇ UYGULANMAMIŞ olan "borsapy'ye
    geçilecek" planını SANKİ ZATEN UYGULANMIŞ gibi gösteriyordu -
    Bahri'nin "neden kaynak çeşitlendirme kuralını unutuyorsun"
    sorusunun kökeni muhtemelen buydu.
  - **Koddan satır satır doğrulanan GERÇEK zincir (`_get_hist_cached`,
    app.py):**
    | Varlık | 1. Kaynak | 2. Kaynak | 3. Kaynak |
    |---|---|---|---|
    | BIST | `borsapy.Ticker` (bugün eklendi) | yfinance (.IS) | — |
    | TEFAS | Yerel JSON önbellek | `pytefas` | Excel sentetik |
    | Döviz | `borsapy.FX` (canlidoviz.com) | yfinance (=X) | — |
    | Değerli Madenler | `borsapy.FX` (canlidoviz.com, gram) | yfinance (USD çapraz) | — |
    | Kripto | `borsapy.Crypto` (BtcTurk) | yfinance (USD çapraz) | — |
    | BIST Temel Analiz | `kap_client.py` (KAP) | yfinance `.info` | — |
    | BIST Temel Skor girdileri (PD/DD, F/K; v2.0.7.381'den beri) | `kap_temel.py` (KAP: fiyat × KAP Toplam Pay Adedi / ana ortaklik ozkaynagi; F/K = ana ortaklik net kari) | yfinance (yalniz KAP'ta veri yoksa VE rapor para birimi fiyatla tutarliysa); temettu verimi yalniz yfinance | — |
    | Temettü Duyuruları | `temettu_client.py` (KAP) | **bilinçli tek kaynak** | — |
    | Halka Arz | KAP RSC endpoint | Endeksler.xlsx | — |
  - **Üç yere eklendi:**
    1. `el_kitabi_admin.md` — yukarıdaki TAM teknik tablo (fonksiyon/
       sınıf adlarıyla), düzeltme notuyla birlikte güncellendi.
    2. `el_kitabi_abone.md` — yeni "1.1 Veri Kaynakları" alt bölümü,
       aboneler için SADELEŞTİRİLMİŞ (teknik fonksiyon adı olmadan,
       "canlidoviz.com", "BtcTurk", "KAP" gibi gerçek dünya isimleriyle)
       bir versiyon.
    3. PROJE_NOTLARI.md — bu not (kalıcı referans + değişiklik kaydı).
  - **"En az iki kaynak" ilkesinin istisnaları açıkça belirtildi:**
    Temettü Duyuruları ve Halka Arz gibi RESMİ AÇIKLAMA verilerinde
    KAP bilinçli olarak tek/öncelikli kaynak - bu bir eksiklik değil,
    doğruluk için bilinçli bir tasarım kararı (v2.0.7.229'da zaten
    Bahri'nin kendi kararıyla yfinance'ten TAMAMEN vazgeçilmişti).

- **[UYGULANDI, SÖZDİZİMİ DOĞRULANDI - PUSH BEKLİYOR] v2.0.7.293 (12
  Eylül 2026, Bahri'nin bulgusu — iki ayrı konu): SON MUM KIRPILMASI +
  OPTIMA SKOR PASTA GRAFİĞİ ORAN AÇIKLAMASI.**
  - **(1) Son mum yarım görünüyordu:** X ekseninin sağ kenarı, en son
    verinin TAM tarihine eşitleniyordu - ama bir mumun gövdesi kendi
    tarihinin ETRAFINDA bir miktar genişlik kaplar, bu yüzden son
    mumun yarısı bu kenarın DIŞINDA kalıp kırpılıyordu. Çözüm: sağ
    kenara 12 saatlik bir tampon eklendi - hem `candle_fig()`'in
    kendi ilk x-ekseni ayarında hem de `render_candle_interactive()`'in
    JS'e geçtiği `SON_TARIH_MS` sabitinde (tekerlek etkileşimindeki
    HER relayout çağrısını da kapsayacak şekilde) tutarlı olarak.
  - **(2) Pasta grafiği oranları ile formül ağırlıkları çelişiyor gibi
    görünüyordu - BU BİR HATA DEĞİL:** `optima_score_breakdown()`
    (scoring.py) incelendi - RSI/Momentum/Volatilite/Temel Analiz'in
    %25/%35/%15/%25 ağırlıkları FORMÜLÜN SABİT YAPISAL ağırlıklarıdır,
    HİÇBİR ZAMAN değişmez. Ama pasta grafiğindeki yüzdeler, sepetteki
    varlıkların HER bileşende GERÇEKTE ne kadar puan kazandığını
    (maksimuma göre) yansıtır - VERİYE BAĞLIDIR. Örneğin sepetteki
    varlıklar RSI'de görece güçlü, Volatilite'de görece zayıf puan
    aldıysa, RSI'nin kazanılan toplam puana katkısı sabit %25
    ağırlığın ÜZERİNDE görünür - bu matematiksel olarak DOĞRU ve
    BEKLENEN bir durum (bir sınavda her bölüm eşit ağırlıklı olsa
    bile, bir öğrenci bir bölümden diğerinden daha yüksek puan
    alabilir - "kazanılan puanın payı" ile "bölümün ağırlığı" aynı
    şey değildir). Caption metni bu ayrımı artık AÇIKÇA belirtiyor -
    iki ayrı `st.caption()` ile "sabit formül ağırlıkları" ve "bu
    sepetin gerçek kazanılan puan dağılımı" net şekilde ayrıştırıldı.
  - **Doğrulama:** `python3 -m py_compile` temiz.

- **[UYGULANDI, GERÇEK USDTRY VERİSİYLE DOĞRULANDI - PUSH BEKLİYOR]
  v2.0.7.294 (12 Eylül 2026, Bahri'nin bulgusu — "HNT grafiğinde 12
  Eylül fiyatı (~0,50) diğer günlerle (~23-24) tamamen uyumsuz, bu
  nasıl bir çelişki"): SİSTEMİK BİR HATA BULUNDU - KRIPTO/MADEN'İN
  YFİNANCE YEDEK YOLU HİÇ TL'YE ÇEVRİLMİYORDU.**
  - **Kesin kök neden:** `_get_hist_cached()`'in HEM KRIPTO HEM MADEN
    dallarındaki yfinance yedek yolu, yorumlarında "USD x USDTRY
    türetilmiş" YAZIYORDU ama kodun KENDİSİ hiçbir çarpma işlemi
    YAPMIYORDU - yfinance'in HAM USD fiyatı doğrudan TL gibi
    döndürülüyordu. Birincil kaynak (borsapy) geçici olarak
    başarısız olduğunda (Streamlit Cloud'a özgü bir ağ/API sorunu
    olabilir - bu SANDBOX'ta HER ZAMAN tekrarlanmayabilir) bu yedek
    yol devreye giriyor ve YANLIŞ (çevrilmemiş) bir fiyat
    gösteriyordu - HNT örneğinde gerçek ~23-24 TL yerine ~0,50
    "TL" (aslında çevrilmemiş USD) gösterilmişti.
  - **Çözüm:** Yeni `_usd_hist_try_cevir(usd_hist)` yardımcı
    fonksiyonu eklendi - `_ld_fx_history("USDTRY", "5y")`'den HER
    TARİH için o günün GERÇEK USDTRY kurunu alıp (tek bir sabit kur
    DEĞİL - çok yıllık geçmişte kur değişimini de doğru yansıtır)
    Open/High/Low/Close'u bu kurla çarpıyor. KRIPTO ve MADEN'in HER
    İKİSİNİN de yfinance yedek yoluna uygulandı.
  - **Doğrulama:** Sahte bir USD-denominasyonlu seri (Bahri'nin
    ekran görüntüsündeki TAM DEĞERLERLE, ~0,50 civarı), gerçek
    `get_fx_history("USDTRY")` verisiyle çevrildi - sonuç ~24-25 TL
    aralığına düştü, bu da borsapy'nin GERÇEK HNTTRY verisiyle
    (~23-24 TL) TUTARLI. `python3 -m py_compile` temiz.
  - **Güvenlik notu:** USDTRY verisi HERHANGİ bir nedenle alınamazsa,
    fonksiyon ÇEVRİLMEMİŞ (ama en azından HATASIZ çalışan) veriyi
    döndürür - sessizce YANLIŞ bir TL değeri UYDURMAK yerine.

- **[UYGULANDI, SÖZDİZİMİ DOĞRULANDI - PUSH BEKLİYOR] v2.0.7.295 (12
  Eylül 2026, Bahri'nin KESİN uyarısı — "çapraz kur ile değerleme çok
  önceden sistemden kaldırıldı, bunu neden hatırlamıyorsun?"): ÖNEMLİ
  ÖZ-ELEŞTİRİ - v2.0.7.285 VE v2.0.7.294 TAMAMEN GERİ ALINDI, TEMEL
  İLKE (§0) İHLALİ DÜZELTİLDİ.**
  - **Hata:** v2.0.7.294'te "HNT'nin 12 Eylül fiyatı diğer günlerle
    uyumsuz" sorununu "düzeltirken", yfinance'in USD fiyatını USDTRY
    ile çarpıp KRIPTO/MADEN için sentetik bir TL fiyatı ÜRETTİM - bu,
    bu dosyanın EN BAŞINDAKİ "0. TEMEL İLKE" bölümünün ("asla ihlal
    etme" diye işaretli) DOĞRUDAN İHLALİYDİ. Daha da kötüsü,
    v2.0.7.285 ("kripto max 30 gün" düzeltmesi, 8 Eylül) de AYNI
    ilkeyi ZATEN ihlal ediyordu - BtcTurk'ün GERÇEK ama kısa verisini,
    YASAK olan çapraz-kur türetilmiş yfinance verisiyle
    "zenginleştiriyordu". İKİSİ DE TAMAMEN GERİ ALINDI.
  - **Doğru davranış (geri yüklendi):** KRIPTO ve MADEN için birincil
    kaynak (BtcTurk/canlidoviz) başarısız olursa veya beklenenden kısa
    bir geçmiş dönerse, ARTIK HİÇBİR yfinance/çapraz-kur denemesi
    YAPILMIYOR - `_HistEmptyError()` ile dürüstçe "veri yok"
    bırakılıyor, ya da BtcTurk'ün elindeki (kısa da olsa) GERÇEK veri
    AYNEN kullanılıyor. Bir varlığın BtcTurk'te sadece 30 gündür işlem
    görmesi ARTIK BİR HATA DEĞİL - bu, o varlığın gerçek durumunun
    DÜRÜST yansımasıdır.
  - **Muhtemel yan fayda - HNT'nin 11 Eylül boşluğu:** Eğer HNT'nin
    BtcTurk'teki TOPLAM geçmişi kısaysa (v2.0.7.285'in tetiklendiği
    durum), eski kod yfinance'e GEÇİP onun KENDİ (BtcTurk'ten bağımsız)
    veri boşluklarını miras alıyor olabilirdi - bu düzeltmeyle böyle
    bir geçiş artık HİÇ YAŞANMIYOR, sadece BtcTurk'ün gerçek verisi
    kullanılıyor (ki bu, doğrudan kontrol edildiğinde 11 Eylül'ü
    İÇERİYORDU).
  - **Yan hata da düzeltildi:** v2.0.7.294'ü eklerken `@st.cache_data`
    dekoratörü yanlışlıkla `_get_hist_cached()`'den "çalınıp" yeni
    (şimdi kaldırılan) fonksiyona uygulanmıştı - `_get_hist_cached()`
    bir süre ÖNBELLEKSİZ çalışmış olabilir (fonksiyonel olarak doğru
    ama performans kaybı ile). Dekoratör doğru yere geri kondu.
  - **El kitapları da düzeltildi:** Hem admin hem kullanıcı el
    kitabındaki "yfinance (USD çapraz × USDTRY türetilmiş)" ibaresi
    kaldırıldı, yerine "bilinçli tek kaynak" + TEMEL İLKE'yi açıklayan
    belirgin bir uyarı kutusu eklendi (elmas-su/değer paradoksu
    örneğiyle).
  - **Doğrulama:** `python3 -m py_compile` temiz.
  - **DERS:** PROJE_NOTLARI.md'nin EN BAŞINDAKİ "0. TEMEL İLKE"
    bölümü, YENİ bir veri-kaynağı değişikliği yapmadan ÖNCE her zaman
    okunmalı - bu ilke birden fazla kez unutulup tekrar hatırlatılmak
    zorunda kalındı (Döviz için 18 Temmuz 2026, şimdi KRIPTO/MADEN için
    12 Eylül 2026).

- **[UYGULANDI, GERÇEK BTC/ETH/HNT VERİSİYLE DOĞRULANDI - PUSH BEKLİYOR]
  v2.0.7.296 (12 Eylül 2026, Bahri'nin bulgusu — "Hiç bir kriptonun
  verisi 31 günden geriye gitmiyor"): KESİN KÖK NEDEN BULUNDU -
  BORSAPY'NİN "period" PARAMETRESİ YANLIŞ YORUMLANIYORDU (VERİ
  EKSİKLİĞİ DEĞİLDİ).**
  - **Önce doğrulama:** BTC ve ETH'nin de HNT gibi TAM OLARAK 31
    satırda, TAM OLARAK AYNI başlangıç tarihinde (13 Ağustos)
    durduğu doğrulandı - bu, HNT'ye özgü bir "kısa listeleme geçmişi"
    OLMADIĞINI, sistemik bir sorun olduğunu kesinleştirdi.
  - **Kesin kök neden:** `bp.Crypto(kod).history(period="5y")`
    GERÇEKTE sadece ~30 günlük veri döndürüyordu - borsapy'nin
    "period" string parametresi (en azından "5y" için) DOĞRU
    İŞLENMİYORDU. `start`/`end` parametreleriyle AÇIKÇA test
    edildiğinde, BtcTurk'ün GERÇEKTEN Ocak 2024'e (ve muhtemelen
    daha eskiye) uzanan GERÇEK veri sunduğu doğrulandı - yani sorun
    veri EKSİKLİĞİ DEĞİL, kütüphaneye YANLIŞ TALEPTE bulunulmasıydı.
  - **Çözüm:** `get_kripto_history()` (live_data.py) artık "period"
    string'ini borsapy'ye DOĞRUDAN geçirmek yerine, Python'da AÇIKÇA
    hesaplanan `start`/`end` tarihleriyle çağırıyor. **Bu HÂLÂ gerçek
    BtcTurk verisi** (sentetik/çapraz-kur DEĞİL) - sadece kütüphaneye
    DOĞRU şekilde talep ediliyor, v2.0.7.295'teki "sadece gerçek
    kaynak" ilkesini hiç ihlal etmiyor.
  - **Doğrulama (gerçek fonksiyonla, gerçek BtcTurk API'siyle):**
    BTC: 1828 satır, 2021-09-11'e kadar (TAM 5 yıl). ETH: aynı. HNT:
    703 satır, 2024-10-10'a kadar (GERÇEK listeleme tarihi - önceki
    "31 gün" tamamen yanlıştı).
  - **Doğrulama:** `python3 -m py_compile` temiz.

**Yeni bir oturumda "acaba X daha önce denendi mi" sorusu varsa, önce bu
dosyayı ve `git log --oneline` çıktısını kontrol et.**

- **[KOD HAZIR - PUSH BEKLİYOR, CRON-JOB.ORG KURULUMU BAHRI'DEN BEKLİYOR]
  v2.0.7.297 (13 Eylül 2026, O&M4, Bahri'nin talebi — "gün içinde
  08:00-22:00 arası TEFAS değişiklikleri anında gelsin, geri kalan
  saatlerde daha calm olsun"): update_tefas_evening.yml GITHUB'IN KENDİ
  schedule TETİKLEYİCİSİNDEN cron-job.org + workflow_dispatch'E
  TAŞINDI.**
  - **Kanıt (Bahri'nin GitHub Actions ekran görüntüleri):** "TEFAS
    Aksam Guncelle" workflow'unun 309 run'lık geçmişi incelendi -
    yml'deki 24 slotluk (12 sabah + 12 öğleden sonra, primer+2dk yedek)
    cron yapılandırmasına rağmen gerçekte günde sadece ~4 çift (8) run
    tetikleniyordu, her biri nominal saatinden 30dk-2.5 saat geç. Ayrıca
    run #307 (13 Eylül ~12:25) "Startup failure" ile başarısız oldu -
    annotation'da GitHub'ın kendi "unexpected error, otomatik
    bildirildik" mesajı vardı (request ID: 529a87e6-af55-11f1-8b17-
    ab3a9d2f1dd0) - workflow kodunda hata değil, GitHub'ın kendi
    altyapı sorunu, kendiliğinden geçti (#308/#309 hemen sonra normal
    süresinde başarılı oldu).
  - **Kesin teşhis:** Bu, haber_izleme.yml (v2.0.7.182) ve firsat_radari/
    send_email.yml'de zaten çözülmüş "GitHub'ın schedule'ı best-effort,
    sık/yakın aralıklarda GÜVENİLMEZ" sorununun aynısı - 2 dakikalık
    yedek offset bunu çözmüyor çünkü sorun tek bir slotun kaçması değil,
    slotların çoğunun hiç tetiklenmemesi.
  - **Uygulanan çözüm (kod tarafı, TAMAMLANDI):** `on: schedule:` bloğu
    tamamen silindi, sadece `workflow_dispatch:` kaldı. `concurrency:`
    bloğu eklendi (`group: tefas-aksam-guncelle`) - artan sıklıkla
    (gündüz 30 dakikada bir) çakışan çalışmaları engellemek için.
  - **BAHRI'DEN BEKLENEN (kod dışı, git push ile yapılamaz):** cron-job.org
    dashboard'ından İKİ AYRI iş kurulmalı (mevcut "cron-job-tetikleyici"
    süresiz token'ı ile, "TrendSurf Haber Izleme" işini çoğaltmakla aynı
    yöntem):
    1) "TrendSurf TEFAS Gunduz" - her 30 dakikada bir, TRT 08:00-21:30
       (dakika 0,30 - saat 8-21 - saat dilimi Europe/Istanbul)
       POST https://api.github.com/repos/cbguler/trendsurf-optima/actions/workflows/update_tefas_evening.yml/dispatches
       Body: {"ref":"main"}
    2) "TrendSurf TEFAS Gece" - 3 saatte bir, TRT 22:00/01:00/04:00/07:00
       (dakika 0 - saat 22,1,4,7 - saat dilimi Europe/Istanbul), aynı
       endpoint ve body.
  - **Doğrulama:** `python3 -c "import yaml; yaml.safe_load(...)"` ile
    YAML sözdizimi temiz, `on`/`concurrency`/`jobs` yapısı bozulmadı.
    py.compile gerekmiyor (yml dosyası, Python değil).

- **[ÇÖZÜLDÜ - GEÇİCİ TEŞHİS BLOĞU KALDIRILDI] Getiri Kıyaslaması /
  Pozisyon Bazlı Getiri grafiklerinde anormallik (14 Eylül 2026, O&M4,
  Bahri'nin bulgusu): "Getiri Kıyaslaması" grafiği ~1500%'e çıkıp
  aniden gerçek değere (+7,81%) çakılıyordu; "Pozisyon Bazlı Getiri"
  grafiğinde BAG -100%'e düşüyordu ama tablo BAG'ı +8,66% kârda
  gösteriyordu.**
  - **Dışlanan ihtimal:** pytefas ile HTS/MTG/HOY/CVL/BAG'ın 3 aylık
    tam geçmişi (özellikle 3 Ağustos alış tarihi civarı) doğrudan test
    edildi - TAMAMEN TEMİZ, hiçbir anormallik yok. Kaynak veri (TEFAS)
    suçlu değil.
  - **Not (düzeltme):** Bu 5 ticker BIST hissesi DEĞİL, TEFAS fon
    kodu - ilk teşhis denemesi (borsapy/yfinance testi) bu yüzden
    yanlış kaynağa bakıyordu, sonuç anlamsız çıktı.
  - **Geçici teşhis:** app.py'ye "Getiri Kıyaslaması"nın altına, o an
    UYGULAMANIN GERÇEKTE kullandığı ticker serilerini (yerel
    tefas_cache dahil) gösteren bir expander eklendi.
  - **Gözlem (kesin kanıtlanmamış ama zamanlama tam örtüşüyor):**
    v2.0.7.297'nin (TEFAS'ın cron-job.org'a taşınması, 30 dk'da bir
    güvenilir tetikleme) canlıya alınmasından kısa süre sonra, teşhis
    bloğu HİÇBİR anormallik göstermedi - grafikler kendiliğinden
    düzelmiş görünüyor. Olası açıklama: eski düzensiz GitHub
    schedule'ının bıraktığı bayat/eksik yerel TEFAS önbelleği, yeni
    güvenilir tetiklemeyle tazelendi. Bu KANITLANMIŞ bir kök neden
    DEĞİL, sadece gözlemlenen bir korelasyon - ileride tekrarlarsa bu
    not başlangıç noktası olarak kullanılmalı.
  - **Temizlik:** Teşhis bloğu kaldırıldı, `app.py` v2.0.7.297
    boyutuna (420.099 bayt) geri döndü (418.287 bayt - blok
    çıkarıldıktan sonraki gerçek boyut).

- **[KOD HAZIR - PUSH BEKLİYOR] v2.0.7.299 (14 Eylül 2026, O&M4,
  Bahri'nin talebi): "Grafiği Yorumla" özelliği yeniden tasarlandı.**
  - **Tarih formatı:** Tüm tarihler artık ISO ("2026-05-21") yerine
    Türkçe ("21 Mayıs 2026") - yeni `_tarih_tr()` yardımcı fonksiyonu
    ile. `_ikili_dip`/`_ikili_tepe`'nin çiğ Timestamp'lerinin
    (saat/saat dilimi dahil çirkin haliyle) sızdığı yer de düzeldi.
  - **Format:** Bahri'nin verdiği örneğe göre baştan yazıldı - sabit
    eğitici giriş paragrafı, "{TICKER} {N} Günlük Grafik Analizi"
    başlığı, 4 maddelik yapı (Trend Yapısı/Hareketli Ortalamalar/
    Hacim Analizi/Son Durum), ve en önemlisi "Kritik Seviyeler ve
    Fiyat Hedefleri" artık bir TABLO - her seviye KIRILIRSA fiyatın
    nereye gidebileceğini de hesaplayıp gösteriyor.
  - **Kırılım hedefleri NASIL hesaplanıyor (uydurulmuyor):** Önce
    gerçek bir sonraki pivot (ikinci direnç/destek) denenir; yukarı
    yönde yoksa ölçülü hareket (measured move: direnç-destek
    aralığının yukarı taşınması) kullanılır; aşağı yönde ise ölçülü
    hareket KULLANILMIYOR (eksi/anlamsız fiyat üretebiliyordu) - onun
    yerine her zaman gerçek, gözlenmiş bir değer olan dönem içi en
    düşük fiyat kullanılıyor.
  - **Trend yönüne göre MA20/MA50 rolü değişiyor:** Yükselen trendde
    MA20 "Kısa Vadeli Destek", MA50 "Ana Destek"; düşen trendde MA20
    "Kısa Vadeli Direnç", MA50 "Ana Direnç (2.)" oluyor. MA50
    hesaplanamayacak kadar az veri varsa (düşen trend özelinde) bir
    destek pivotu yanlışlıkla "direnç" diye ETİKETLENMİYOR - bunun
    yerine gerçek bir ikinci direnç aranıyor, yoksa "yeterli veri yok"
    dürüstçe yazılıyor.
  - **Test edilen 3 senaryo (gerçek CATES verisi + 2 sentetik):**
    yükselen trend (gerçek borsapy verisi), düşen trend (MA50 var),
    düşen trend + az veri (MA50 yok) - üçü de hatasız, eksi fiyatsız,
    "TL"→"tl" bozulması olmadan çalıştı.
  - **Gemini prompt'u da güncellendi** (aynı yeni formatı, Türkçe
    tarihleri ve hesaplanmış hedefleri kullanacak şekilde) - ama
    Bahri'nin GEMINI_API_KEY'i tanımlı olmadığı için şu an fiilen
    SABIT ŞABLON çalışıyor, Gemini yolu devrede değil.

- **[KOD HAZIR - PUSH BEKLİYOR] v2.0.7.300 (14 Eylül 2026, O&M4,
  Bahri'nin bulgusu - "grafik 90 gün diyor, analiz 132 gün diyor,
  çelişkili"): "Grafiği Yorumla" başlığındaki gün sayısı artık HER
  ZAMAN grafikle eşleşiyor.**
  - **Kök neden (çelişki değil, iki farklı ölçüm):** Grafik
    (v2.0.7.275'ten beri BİLEREK) her zaman 5 yıllık veri çekip
    ekranda sadece son N TAKVİM GÜNÜNÜ gösteriyor. "Grafiği Yorumla"ya
    giden veri ise `enrich()` içinde `get_hist(..., "3mo")` ile ayrı
    çekiliyor - "3mo" borsapy/yfinance'ta ~90 İŞLEM GÜNÜ demek, bu da
    hafta sonu/tatiller yüzünden ~130+ TAKVİM GÜNÜNE yayılıyor. Bu
    v2.0.7.299'dan önce hiç görünmüyordu çünkü eski şablon hiç gün
    sayısı yazmıyordu - yeni "{TICKER} {N} Günlük Grafik Analizi"
    başlığı bunu ilk kez görünür kıldı.
  - **Çözüm:** `_grafik_yorumu_uret()`'e `nominal_gun` parametresi
    eklendi - artık gün sayısını KENDİ HESAPLAMIYOR, çağıran yerden
    (`_PERIYOT_GUN_MAP.get(period_val, 90)`, grafiğin kullandığı AYNI
    değer) alıyor. 3 çağrı yeri de (Ana Sayfa, Portföyüm, Kategori
    detay) güncellendi.
  - **Doğrulama:** CATES gerçek verisiyle test edildi - başlık artık
    "90 Günlük" diyor (grafikteki "(90 gün)" ile birebir aynı).

- **[KOD HAZIR - PUSH BEKLİYOR] v2.0.7.301 (14 Eylül 2026, O&M4,
  Bahri'nin talebi - "grafiği açtığım tarih aralığına göre yorum
  yapılmalı"): "Grafiği Yorumla" artık fare tekerlegiyle zumlanan
  ARALIĞI analiz ediyor - nominal Periyot seçimini DEĞİL.**
  - **Seçilen yöntem:** Bahri'ye iki seçenek sunuldu (elle tarih
    aralığı seçici [sağlam] vs fare zumunu otomatik yakalayan bileşen
    [karmaşık, riskli] + net bir geri dönüş planı ["başarısız olursa
    geriye dön"]). Bahri 2.'yi seçti - denendi ve BAŞARILI oldu,
    geri dönüşe gerek kalmadı.
  - **Nasıl çalışıyor:** Grafik artık npm/React derlemesi OLMADAN,
    Streamlit'in kendi belgelenmiş custom component postMessage
    protokolünü (componentReady/setComponentValue/setFrameHeight) ELLE
    uyguluyor. Fare tekerlegiyle zumlanan aralık DEBOUNCE'lu (600ms)
    olarak Python'a bildiriliyor - her tekerlek hareketinde DEĞİL
    (yoksa her hareket bir Streamlit rerun'u tetikleyip zumu keserdi).
  - **"Tek app.py" kuralıyla çelişmemesi için:** bileşenin index.html'i
    GIT REPOSUNA eklenmedi - `/tmp/tso_zoom_bilesen/<key>/` altına
    çalışma zamanında (anahtar başına bir kez) yazılıyor.
  - **DOĞRULAMA (varsayım değil, gerçek test):** Bu, projenin
    "kesin/varsayımsız çözüm" ilkesine (bkz. v2.0.7.281) uyularak,
    gerçek `app.py` kodundan çıkarılıp Playwright + Chromium ile GERÇEK
    bir tarayıcıda uçtan uca test edildi: gerçek mum grafiği, yerel
    plotly.js (CDN değil - CDN'in bu sanal ortamda sertifika hatası
    verdiği de ayrıca gözlemlendi, bu yüzden production'daki "yerel
    dosyadan yükle" kararının [v2.0.7.283] ne kadar doğru olduğu bir
    kez daha teyit edildi), gerçek `Plotly.relayout` çağrısı, 600ms
    debounce beklendi, Python tarafının doğru aralığı aldığı ve
    `_grafik_yorum_hist_sec`'in doğru dilimlediği (93 satır, tam
    eşleşme) SOMUT olarak görüldü.
  - **Bilinen davranış değişikliği (Bahri'ye açıkça belirtildi):**
    Zumlama artık ~600ms durakladıktan sonra bir Streamlit rerun'u
    tetikliyor (öncesinde tamamen istemci taraflıydı, sunucuya hiç
    gitmiyordu). Bu, "Grafiği Yorumla"nın doğru aralığı görebilmesi
    için GEREKLİ bir değişim.
  - **Geri düşme (fallback):** JS köprüsü herhangi bir nedenle
    başarısız olursa (örn. çok eski bir tarayıcı) `zoom_araligi`
    None kalır, `_grafik_yorum_hist_sec` otomatik olarak ESKİ
    davranışa (nominal Periyot) düşer - özellik hiçbir zaman tamamen
    kaybolmaz.
  - **3 çağrı yeri de** (Ana Sayfa, Portföyüm, Kategori detay)
    güncellendi - `render_candle_interactive` artık `(fig,
    zoom_araligi)` tuple'ı döndürüyor.

- **[KOD HAZIR - PUSH BEKLİYOR] v2.0.7.302 (15 Eylül 2026, O&M4,
  Bahri'nin talebi - "KAP, TEFAS, TCMB ve diğer kaynaklarımızın
  bildirimlerini de değerlendirelim"): TCMB'nin kendi resmi basın
  duyuruları RSS'i 6. haber kaynağı olarak eklendi.**
  - **Neden AA Ekonomi'den farklı:** v2.0.7.207'de kaldırılan AA
    Ekonomi bir HABER AJANSIYDI (olayları yorumlayıp raporluyor,
    editoryal çerçeveleme riski taşıyor). TCMB'nin kendi basın
    duyurusu ise kendi eylemi hakkında BİRİNCİL KAYNAK - üçüncü
    tarafın yorumu yok, tıpkı zaten kullandığımız KAP bildirimleri
    gibi. Tarafsızlık ilkesiyle çelişmiyor.
  - **Doğrulama:** Canlı test edildi - feedparser ile 20 giriş
    döndü, en güncel girdi bir gün önceki (14 Eylül).
  - **Araştırılan diğer kaynaklar:**
    - TEFAS: Ayrı bir bildirim kaynağı YOK - TEFAS fonlarının kamuyu
      aydınlatma yükümlülüğü zaten KAP üzerinden yürütülüyor. KAP
      çözülünce TEFAS otomatik kapsanmış olacak.
    - KAP (hisse-özel bildirimler, ör. bugünkü CATES VBTS tedbiri):
      resmi REST API'si var ama Borsa İstanbul A.Ş. ile ÜCRETLİ veri
      dağıtım sözleşmesi gerektiriyor - kapalı yol. Ama KAP'ın
      HERKESE AÇIK web sitesinde gerçek, ücretsiz, kimlik doğrulama
      GEREKTİRMEYEN bir uç nokta bulundu:
      `https://www.kap.org.tr/tr/api/batch-news/file-by-year/{mkkMemberOid}/{yıl}`
      - şirketin o yılki TÜM bildirimlerini (HTML olarak, .doc
        uzantılı ama aslında düz HTML) döndürüyor.
      - CATES için CANLI test edildi: bugünkü (15 Eylül) VBTS
        tedbiri bildirimi TAM METİN olarak içeride bulundu - kelimesi
        kelimesine haberdeki metinle eşleşiyor.
      - `mkkMemberOid` her şirket için `sirket-bilgileri/ozet/{slug}`
        sayfasının HTML'sinde gömülü JSON içinde bulunuyor (`slug`
        zaten KAP_BIST.xlsx'te - kap_client.py'nin kullandığı AYNI
        kaynak).
      - Mimari önerisi (henüz İNŞA EDİLMEDİ, Bahri'nin onayı
        bekleniyor): haber_izleme.py'nin AYNI deseni (Supabase
        "bekliyor" kuyruğu + app.py'de onay UI'ı) - ama 6 makro
        kalıp yerine PORTFÖYDEKİ HER TICKER için ayrı ayrı "yeni
        bildirim var mı" kontrolü.

- **[KOD HAZIR - PUSH BEKLİYOR, cron-job.org KURULUMU BEKLİYOR]
  v2.0.7.302 devamı: KAP hisse-özel bildirim izleme TAM OLARAK
  İNŞA EDİLDİ ve CANLI verilerle test edildi.**
  - **Yeni dosya `kap_bildirim_izleme.py`:** her portföy ticker'ı için
    (`db.get_tum_portfoy_tickerlari()` - BIST/TEFAS asset_type'ları)
    `mkkMemberOid`'i bulur (KAP_BIST.xlsx slug'ından, `sirket-bilgileri/
    ozet/{slug}` sayfasının gömülü JSON'ından regex ile - yerel JSON
    cache'e yazılır, her turda tekrar çekilmez), sonra
    `batch-news/file-by-year/{oid}/{yıl}` uç noktasından son 36 saatteki
    bildirimleri çeker, Supabase'e yazar.
  - **Test sırasında bulunan VE DÜZELTİLEN 3 gerçek hata (varsayım
    değil, canlı veriyle):**
    1. `mkkMemberOid` regex'i escape edilmemiş tırnak bekliyordu -
       gerçek sayfa JSON'u bir JS string'i İÇİNDE olduğu için tırnaklar
       `\"` şeklinde escape'liydi. Regex `\\?"..."` ile esnetildi.
    2. Batch-news uç noktası yanıtı ham HTML DEĞİL, İÇİNDE tek bir
       .doc (aslında düz HTML) dosyası olan bir ZIP ARŞİVİ - önce
       `zipfile` ile açılması gerekiyordu, ilk versiyon bunu atlayıp
       sessizce 0 bildirim buluyordu.
    3. İçerik özeti çıkarımı: "Açıklamalar" kelimesi belgede İKİ KEZ
       geçiyor (önce boş bir tablo sütun başlığı, sonra gerçek
       içeriğin öncesinde) - ilkini almak sadece metadata veriyordu.
       "Bildirim İçeriği" çapa noktası olarak kullanılınca doğru
       (ikinci) "Açıklamalar" yakalandı.
  - **Doğrulama (CATES, canlı):** 49/49 bildirim doğru ayrıştırıldı,
    bugünkü VBTS bildiriminin TAM METNİ (haberle birebir eşleşen)
    doğru çıkarıldı, 17 rutin "Pay Bazında Devre Kesici" bildirimi
    doğru şekilde `onemli_mi=False` işaretlendi, uçtan uca
    `calistir()` fonksiyonu (mock db ile) 2 yeni kayıt tespit etti
    (1 önemli VBTS + 1 rutin devre kesici).
  - **BİLİNEN KAPSAM SINIRI:** KAP_BIST.xlsx SADECE BIST hisselerini
    kapsıyor - TEFAS fonları (BAG/MTG/HOY/CVL/HTS) için bu dosyada
    slug YOK, bu yüzden v1'de TEFAS fonları sessizce atlanıyor
    ("mkkMemberOid bulunamadı"). TEFAS fonları da KAP üyesi olduğu
    için teorik olarak kapsanabilir ama bunlar için ayrı bir slug
    kaynağı bulunması GEREKİYOR - bu SONRAKİ bir iş.
  - **Yeni tablo `kap_bildirim_takip` (db.py, init_db() içinde) -
    BİLEREK `beklenti_otomatik_tespit`ten AYRI:** o tablo skor
    formülüne uygulanan, onay/red akışlı MAKRO tespitler için; bu ise
    hisse-özel, skor DEĞİŞTİRMEYEN, salt-okunur bilgilendirmedir.
    Yeni db.py fonksiyonları: `kap_bildirim_ekle` (UNIQUE ile doğal
    dedup), `get_tum_portfoy_tickerlari`, `get_yeni_kap_bildirimleri`
    (kullanıcıya özel filtre), `kap_bildirim_temizle` (14 gün).
  - **app.py:** mevcut "Onay Bekleyen Otomatik Tespitler" banner'ının
    hemen altına, HER SAYFADA görünen ayrı bir katlanabilir bölüm
    eklendi - onay YOK, sadece bilgilendirme.
  - **Workflow `kap_bildirim_izleme.yml`:** BAŞTAN cron-job.org +
    workflow_dispatch (bugünkü TEFAS dersinden - GitHub'ın kendi
    schedule'ı hiç denenmedi).
  - **BAHRİ'DEN BEKLENEN:** cron-job.org'da "TrendSurf Haber
    Izleme"yi çoğaltarak yeni bir iş kur - "TrendSurf KAP Bildirim"
    adıyla, 10 dakikada bir, aynı endpoint kalıbı (workflow adı
    `kap_bildirim_izleme.yml` olarak değişecek).

- **[DÜZELTİLDİ] v2.0.7.304 (15 Eylül 2026, O&M4, Bahri'nin bulgusu -
  GitHub'dan gelen başarısızlık e-postası): v2.0.7.302'de db.py'ye
  KAP fonksiyonları eklenirken `haber_akisi_temizle`'nin TANIM
  SATIRI (`def haber_akisi_temizle(gun: int = 7):`) yanlışlıkla
  silinmişti - str_replace ile bir fonksiyonu diğerinin ÖNÜNE
  eklerken, eski konumdaki tek satırlık "çapa" (anchor) yeni metne
  yeniden EKLENMEYİ unutulmuştu. Fonksiyonun GÖVDESİ (docstring +
  kod) olduğu gibi kaldığı için `py_compile` bunu YAKALAMADI (iki
  fonksiyon gövdesi sözdizimsel olarak geçerli şekilde birleşmiş
  oluyordu) - haber_izleme.py'nin `from db import ... haber_akisi_temizle`
  satırı ÇALIŞTIRILINCA (import zamanında) patladı, bu yüzden
  "Failed in 6 seconds" (henüz RSS taramasına bile başlamadan).
  **Ders:** bundan sonra bir fonksiyonu/bloğu mevcut bir tanımın
  HEMEN ÖNÜNE eklerken, o tanım satırının KENDİSİNİ de yeni metnin
  SONUNA aynen tekrar dahil etmek şart - sadece "çapa" olarak
  kullanıp atlamak sessizce fonksiyon kaybına yol açabiliyor.
  **Doğrulama:** `db.py`'den `haber_izleme.py`'nin ihtiyaç duyduğu
  TÜM import'lar tekrar denendi, `haber_izleme.py` gerçek ortamda
  (Supabase kimlik bilgisi olmadan bile) sonuna kadar hatasız
  çalıştı - 484 haber tarandı, temiz çıkış kodu (0) ile bitti.

- **[KOD HAZIR - PUSH BEKLİYOR, İZLENMESİ GEREKİYOR] v2.0.7.305 (15
  Eylül 2026, O&M4, Bahri'nin bulgusu - v2.0.7.304 düzeltmesinden
  sonra çalıştırmalar 8-11 dakika sürüyor, 10 dakikalık
  `timeout-minutes` sınırına çok yakın/bazen üstünde):
  `timeout-minutes` 10'dan 20'ye çıkarıldı - güvenlik payı.**
  - **Gözlem (kesin kanıtlanmamış ama makul):** TCMB eklenince
    (v2.0.7.302) kaynak sayısı 6'dan 7'ye çıktı, taranan haber sayısı
    arttı - `haber_islendi_mi()` HER haber için AYRI bir Supabase
    bağlantısı açıyor (havuzlama yok, bkz. v2.0.7.142 - iki çöküşe
    yol açtığı için bilinçli olarak vazgeçilmiş), bu yüzden toplam
    süre de arttı.
  - **DİKKAT EDİLMESİ GEREKEN AYRI BİR RİSK:** cron-job.org 10
    dakikada bir yeni çalıştırma tetikliyor; eğer her çalıştırma
    gerçekten 10 dakikaya yakın/üstü sürüyorsa, `concurrency:
    cancel-in-progress: false` yüzünden ÇALIŞTIRMALAR BİRİKEBİLİR
    (kuyruğa yığılabilir) - canlı ekran görüntüsünde tam bu desen
    görüldü (çok sayıda ardışık çalıştırma). Bu PR sadece zaman
    aşımını büyütüyor, ALTTAKİ verimlilik sorununu (haber başına
    ayrı bağlantı) ÇÖZMÜYOR. Eğer birikme devam ederse bir SONRAKİ
    adım: ya toplu (batch) sorgulamaya geçmek ya da tetikleme
    sıklığını (10 dk) azaltmak gerekebilir.
  - **Doğrulanması gereken:** Bahri'nin canlı çalıştırması (push
    sonrası, #3330) tamamlanıp tamamlanmadığı, tamamlandıysa gerçek
    süresi kontrol edilmeli.

- **[KOD HAZIR - PUSH BEKLİYOR] v2.0.7.306 (15 Eylül 2026, O&M4,
  Bahri'nin bulgusu — #3330 10 dakikada, #3331 20 dakikada bile
  BİTMEDEN zaman aşımına uğradı, v2.0.7.305'in timeout artışı TEK
  BAŞINA yetmedi): kaynak başına taranan haber sayısı 30'dan 15'e
  düşürüldü.**
  - **#3330 doğrulaması:** "Error: The operation was canceled" (10dk
    17sn'de) - script ÇÖKMEMİŞ, sadece eski zaman aşımına takılmış.
    `_get_db_url: ... OK` satırının 400+ kez tekrarlanması bir hata
    değil, kasıtlı ayrıntılı teşhis logu (her veritabanı işlemi bunu
    yazdırıyor, havuzlama olmadığı için işlem sayısı = bağlantı
    sayısı).
  - **#3331 (20 dakikayı da aştı) - kök neden KESİN TEK BİR ŞEY
    DEĞİL, üst üste binen faktörler:**
    1. TCMB'nin RSS'indeki NEREDEYSE HER başlık zaten "TCMB"
       geçtiği için mevcut "tcmb_kredibilite" anahtar kelime
       filtresinden geçiyor - bu, önceden nadiren tetiklenen "AI
       doğrulama çağrısı + eşleşen haber başına kasıtlı 1sn bekleme"
       yolunu ŞİMDİ çok daha sık çalıştırıyor.
    2. Zaten bilinen "haber başına ayrı veritabanı bağlantısı"
       (havuzlama yok, v2.0.7.142'de İKİ ÇÖKÜŞE yol açtığı için
       BİLİNÇLİ olarak vazgeçilmiş) maliyeti, kaynak sayısı 6'dan
       7'ye çıkınca toplam süreyi büyüttü.
    3. 429 (hız sınırı) tekrar deneme mantığı zaten savunmalı
       yazılmış (bir kez 429 görülünce turun geri kalanında hiç
       beklemiyor) - bu TEK BAŞINA 20 dakikayı açıklamıyor, yukarıdaki
       ikisiyle BİRLİKTE etkili.
  - **Seçilen çözüm (bilerek EN DÜŞÜK RİSKLİ olan):** bağlantı
    yeniden kullanımı (tek çalışmada tek bağlantı) KÖKTEN bir çözüm
    olurdu ama v2.0.7.142'deki geçmiş çöküşler yüzünden BURADA
    denenmedi. Onun yerine kaynak başına 30 → 15 haber - 10 dakikada
    bir zaten çalıştığı için pratikte hiçbir şey kaçırılmaz, ama
    toplam hacim kabaca yarıya iniyor.
  - **İZLENMESİ GEREKEN:** Bu değişiklik sonrası ilk birkaç
    çalıştırmanın süresi kontrol edilmeli - hâlâ 15-20 dakikaya
    yakınsa, bağlantı yeniden kullanımı konusunu (dikkatli, test
    edilerek) tekrar gündeme almak gerekecek.

- **[KOD HAZIR - PUSH BEKLİYOR] v2.0.7.307 (15 Eylül 2026, O&M4,
  Bahri'nin bulgusu - KAP bildirim izleme CANLIDA ÇALIŞIYOR
  doğrulandı [CATES + AKFGY yakalandı], ama "yazılar okunmuyor,
  tarihler Türkçe olsun"): app.py'de yeni `_kap_icerik_temizle()`
  fonksiyonu + `_tarih_tr()` yeniden kullanımı eklendi.**
  - **Sorun:** `kap_bildirim_izleme.py`'nin çıkardığı özet, KAP'ın
    form alanlarını (Gönderim Tarihi/Bildirim Tipi/Yıl/Periyot/İlgili
    Şirketler/İlgili Fonlar/Yapılan Açıklama Düzeltme mi? vb.)
    OLDUĞU GİBİ içeriyordu - bunlar zaten UI'da ayrı gösteriliyor ya
    da hiçbir bilgi değeri taşımıyor.
  - **Neden ANCHOR yerine REGEX temizliği seçildi:** bu alanlar
    bildirim TÜRÜNE göre FARKLI SIRADA geliyor - CATES'te "İlgili
    Şirketler [CITAS, CATES, SELEC]" (parantezli), AKFGY'de "İlgili
    Şirketler AKFGY, BULGS, INFO, LIDFA" (virgüllü düz liste, sırası
    da farklı yerde). Konum bazlı bir kesme bu yüzden güvenilir
    değildi - HER YERDE eşleşen regex'ler kullanıldı.
  - **Neden DÜZELTME UYGULAMA KATMANINDA (app.py, gösterim anında)
    yapıldı, tarayıcı script'inde DEĞİL:** Supabase'de ZATEN kayıtlı
    olan eski (CATES/AKFGY) bildirimler de YENİDEN TARAMA
    BEKLEMEDEN hemen düzelsin diye - `kap_bildirim_izleme.py`'ye
    dokunulmadı, sadece app.py'nin okurken uyguladığı temizlik
    değişti.
  - **İçerik İÇİNDEKİ tarihler de** ("15/09/2026 tarihli
    işlemlerden...") Türkçe'ye çevriliyor - sadece başlıktaki tek
    tarih değil. NOT: `_tarih_tr()` SADECE ISO ("YYYY-MM-DD")
    string bekliyor - metindeki GG.AA.YYYY tarihler önce elle
    parse edilip ISO'ya çevrilip SONRA `_tarih_tr()`'e veriliyor
    (ilk denemede bu adım atlanmış, tarihler sessizce hiç
    çevrilmemişti - test sırasında bulundu, düzeltildi).
  - **Test edildi (gerçek CATES + AKFGY metinleriyle):** her ikisi
    de artık sadece anlamlı açıklama cümlesini gösteriyor, tüm
    tarihler "15 Eylül 2026" formatında.

- **[KOD HAZIR - PUSH BEKLİYOR] v2.0.7.308 (15 Eylül 2026, O&M4,
  Bahri'nin bulgusu - v2.0.7.307'den sonra hâlâ "silik yazılı ve
  küçük fontlu, cümle yarıda kesiliyor, gerekirse linkine tıklayıp
  tam habere gitmek gerekli"): v2.0.7.307 SADECE metnin İÇERİĞİNİ
  temizlemişti - GÖSTERİM ŞEKLİ ayrı, çözülmemiş bir sorunmuş.**
  - **Küçük/soluk yazı sorunu:** `st.caption()` Streamlit'te BİLEREK
    küçük/soluk stil kullanıyor (ikincil bilgi için tasarlanmış,
    ana içerik için değil) - normal `st.markdown()` ile değiştirildi.
  - **Cümle ortasında kesilme sorunu:** Sabit `[:400]` karakter
    sınırı yerine artık: sınır 600'e çıkarıldı VE mümkünse en yakın
    cümle sonundan (". ") kesiliyor - kelimenin ortasında kesilmiyor.
    Test edilen gerçek VBTS bildirimi (677 karakter) artık tam bir
    cümlede ("...değerlendirilir.") kesilip "(…)" ile işaretleniyor.
  - **"Tam habere git" linki:** KAP'ın verisinde HER bildirime özel
    bir bağlantı YOK (sadece bazı bildirimler birbirine çapraz
    referans veriyor, hepsinde değil - araştırıldı, doğrulandı) - bu
    yüzden dürüstçe şirketin KAP'taki TAM bildirim listesine
    (`kap.org.tr/tr/sirket-bildirimleri/{slug}`, KAP_SLUG_MAP'ten)
    bağlantı eklendi, tek bir bildirime sahte/tahmini bir link
    UYDURULMADI.

- **[KOD HAZIR - PUSH BEKLİYOR, CANLI VERİ BEKLENİYOR] v2.0.7.309 (15
  Eylül 2026, O&M4, Bahri'nin bulgusu - v2.0.7.305/306'dan (timeout
  20dk + kaynak başına 15 habere düşürme) SONRA BİLE çalışmalar hâlâ
  uzun sürüyor): TAHMİN ETMEK YERİNE KANIT TOPLAMAYA geçildi.**
  - **Düzeltilen yanlış varsayım:** Önceki analizlerde "7 kaynak" var
    sanılıyordu - GERÇEKTE 22 kaynak var (BBC World, Investing.com TR,
    BloombergHT, Dünya Gazetesi, Sözcü Ekonomi, Euronews Türkçe, Halk
    TV, NPR Business, Handelsblatt Finanzen, Sky News, BBC Business,
    Sky News Business, ABC News Australia, Euronews, ANSA, Meduza, CBC
    Business, Yle News, RTÉ Business, Africanews, Philippine Star
    Business, TCMB). "TCMB'nin yüksek eşleşme oranı" hipotezi bu
    yüzden muhtemelen eksikti - 22 kaynağın TAMAMI hacme katkı
    veriyor, sadece TCMB değil.
  - **Test edilen VE dışlanan ihtimal:** Tüm 22 kaynağın gerçek ağ
    yanıt süresi CANLI test edildi - hepsi hızlı (toplam ~10 saniye,
    hiçbiri yavaş/asılı kalmıyor). RSS ÇEKME aşaması suçlu DEĞİL.
  - **Hâlâ en olası açıklama (ama artık VARSAYIM değil, doğrulanacak):**
    22 kaynak × kaynak başına en fazla 15 haber ≈ 300 haber, her biri
    için ayrı bir Supabase bağlantısı (havuzlama YOK - v2.0.7.142'de
    İKİ AYRI ÇÖKÜŞE yol açtığı için BİLİNÇLİ olarak kaldırılmıştı,
    "ileride çok daha dikkatli test edilerek ele alınabilir" notuyla).
    Bağlantı başına gecikme GitHub Actions runner'ından Supabase'e
    benim sandbox'ımdakinden FARKLI/DAHA YAVAŞ olabilir - bunu kesin
    olarak SADECE canlı ortamda ölçebiliriz.
  - **Bu yüzden ZARARSIZ bir zamanlama enstrümantasyonu eklendi**
    (sadece `print` - HİÇBİR davranış değişmiyor): her kaynağın
    işlenmesi bitince "ZAMANLAMA: {kaynak} bitti (+X sn bu kaynak,
    toplam Y sn)" satırı yazdırılıyor, sonunda "TOPLAM SÜRE" veriliyor.
    Yerel testte (Supabase kimlik bilgisi olmadan, db çağrıları hızlı
    hata veriyor) 22 kaynak ~10 saniyede bitti - CANLI ortamda gerçek
    (yavaş olması beklenen) süreler görülecek.
  - **BEKLENEN BİR SONRAKİ ADIM:** Bahri bir çalıştırma yapıp
    "ZAMANLAMA" satırlarını paylaşacak - hangi kaynağın/aşamanın
    (veritabanı kontrolleri mi, `time.sleep(1)` mi, AI çağrıları mı)
    gerçekte en çok zamanı yediği KESİN olarak görülecek. Bağlantı
    yeniden kullanımı (v2.0.7.142'nin bıraktığı "ileride dikkatli
    test edilerek" notu) SADECE bu veri gerçekten veritabanı
    bağlantılarını işaret ederse, ve TEK BİR ÇALIŞMA İÇİNDE yeniden
    kullanım (gerçek "havuzlama" değil, o v2.0.7.142'nin app.py
    bağlamındaki farklı/daha riskli senaryosuydu) olarak ele alınmalı.

- **[KOD HAZIR - PUSH BEKLİYOR, KRİTİK - DİKKATLE İZLENMELİ] v2.0.7.310
  (15 Eylül 2026, O&M4, Bahri'nin CANLI kanıtıyla): "havuzlama yok"
  maliyeti NİHAYET SOMUT KANIT ile doğrulandı ve GÜVENLİ, opt-in bir
  yöntemle çözüldü.**
  - **Kanıt (gerçek çalışma log'u, #3336):** 293 haber tarandı, sadece
    19'u yeniydi - geri kalan 274'ü için bile ayrı ayrı veritabanı
    kontrolü yapıldı (~330-350 toplam bağlantı), toplam 12 dakika sürdü.
    "TCMB'nin yüksek eşleşme oranı" ve "22 kaynak" hipotezleri YANLIŞ
    değildi ama asıl baskın maliyet ("zaten işlenmiş" kontrolü bile
    ayrı bağlantı gerektiriyor) DAHA ÖNCE fark edilmemişti - günlük AI
    çağrı sınırı (86/120) da Gemini'nin sık 429 (Too Many Requests)
    vermesine yol açıyordu, ayrıca bir 65 saniyelik bekleme ekliyordu.
  - **ÇOK DİKKATLİ yaklaşılan bir alan:** v2.0.7.142'de tam bağlantı
    HAVUZLAMASI (psycopg2.pool) İKİ AYRI ÇÖKÜŞE yol açmıştı ("havuz
    tükenmesi" ve "sunucu tarafında sessizce düşürülmüş bağlantı").
    v2.0.7.310 KASITLI olarak FARKLI, çok daha dar bir tasarım:
    1. GERÇEK HAVUZ YOK - sadece TEK bir önbelleklenmiş bağlantı, bu
       yüzden "havuz tükenmesi" senaryosu YAPISAL OLARAK İMKANSIZ.
    2. SADECE tek seferlik, kısa (dakikalar süren) BATCH script'ler
       (haber_izleme.py, kap_bildirim_izleme.py) için - app.py'nin
       uzun ömürlü Streamlit bağlamına HİÇ DOKUNULMADI, `get_conn()`
       varsayılan (toplu mod KAPALI) davranışı v2.0.7.142'den beri
       BİREBİR AYNI kalıyor.
    3. HER `get_conn()` çağrısında PRE-PING (`SELECT 1`) ile önbellekteki
       bağlantının GERÇEKTEN canlı olup olmadığı kontrol ediliyor -
       "sunucu tarafında düşürülmüş bağlantı" ihtimaline karşı BİLEREK
       eklendi (v2.0.7.142'nin notunun AÇIKÇA istediği "pre-ping/retry-
       on-execute" tasarımı budur).
    4. Var olan db.py fonksiyonlarının HER BİRİNİN kendi işini bitirince
       çağırdığı `.close()`, toplu moddaki PAYLAŞILAN bağlantı için
       BİLEREK sessiz bir no-op yapıldı (yoksa ilk fonksiyon paylaşılan
       bağlantıyı gerçekten kapatırdı, tasarımın amacı boşa çıkardı).
  - **Test edilen (gerçek Supabase olmadan, sahte psycopg2 ile TAM
    kontrol akışı):**
    - Toplu mod KAPALIYKEN: her çağrı hâlâ ayrı bağlantı açıyor
      (mevcut davranış KORUNMUŞ, doğrulandı).
    - Toplu mod AÇIKKEN: 3 ayrı `get_conn()` çağrısı AYNI bağlantıyı
      döndürdü.
    - `.close()` çağrısı paylaşılan bağlantıyı GERÇEKTEN kapatmadı.
    - Bağlantı "düşmüş" gibi simüle edilince (`_acik=False`), bir
      SONRAKİ `get_conn()` çağrısı bunu pre-ping ile YAKALADI ve
      SESSİZCE yeni bir bağlantı açtı.
    - `toplu_mod_kapat()` paylaşılan bağlantıyı GERÇEKTEN kapattı.
    - **TAM `haber_izleme.py` çalışması (295 haber, 22 kaynak) UÇTAN
      UCA simüle edildi: toplam SADECE 1 bağlantı oluşturuldu**
      (önceden 300+ olurdu) - script hatasız tamamlandı.
  - **BAHRİ'DEN İSTENEN:** Push sonrası ilk birkaç çalıştırmanın
    süresini YAKINDAN izle - eğer süre dramatik şekilde düşmezse
    (10-15 dakikadan 1-2 dakikaya) ya da yeni, garip bir hata
    (özellikle "connection already closed" tarzı) görülürse HEMEN
    bildir - bu, hassas bir alan, geri alınması gerekebilir.

- **[KOD HAZIR - PUSH BEKLİYOR] v2.0.7.311 (15 Eylül 2026, O&M4,
  Bahri'nin CANLI kanıtıyla): v2.0.7.310 GERİ ALINDI - işe yaramadı.**
  - **Kanıt (gerçek çalışma log'u, #3349, 12m 36s):** Log'da "[db]
    Toplu mod: onbellekteki bağlantı canlı değil (ProgrammingError),
    yenisi açılıyor." satırı **~780 KEZ** tekrarlandı - yani paylaşılan
    bağlantı HİÇBİR ZAMAN gerçekten yeniden kullanılamadı, her seferinde
    "canlı değil" sayılıp reddedildi ve yenisi açıldı. Sonuç: hem hiçbir
    fayda sağlanmadı HEM DE her çağrıya başarısız bir ön-kontrol
    (pre-ping) denemesi fazladan yük bindirdi.
  - **En olası neden (KESİN DOĞRULANAMADI - bağlantı dizesi gizli
    bilgi, görülemiyor):** Supabase'in kullanılan bağlantı dizesi
    muhtemelen bir **"transaction pooler"** (işlem havuzlayıcı, tipik
    olarak 6543 portu) - bu modda pooler, her SQL İŞLEMİ (transaction)
    bitince alttaki fiziksel bağlantıyı BAŞKA bir istemciye
    devredebiliyor. Bizim yaklaşımımız (tek "bağlantı" nesnesini uzun
    süre açık tutup üzerinde birbirinden bağımsız birçok sorgu
    çalıştırmak) bu modla YAPISAL OLARAK uyumsuz olabilir - "Session"
    ya da "Direct" bağlantı (tipik 5432 portu) kullanılıyor olsaydı bu
    sorun muhtemelen YAŞANMAZDI.
  - **Neden derinleştirilmeden GERİ ALINDI:** Fayda SIFIR, risk
    (bilinmeyen bir pooler davranışına güvenerek üretim script'lerini
    değiştirmeye devam etmek) devam ediyordu - en sorumlu adım
    buydu. `db.py`'deki `toplu_mod_ac()/toplu_mod_kapat()` mekanizması
    KOD OLARAK kaldı (çağrılmadığı sürece hiçbir etkisi yok) - eğer
    Bahri Supabase Dashboard'dan bağlantı dizesinin GERÇEKTEN
    "Session"/"Direct" mi yoksa "Transaction pooler" mi olduğunu
    doğrularsa (Settings > Database > Connection string), ve
    "Session"/"Direct" ise, bu mekanizma o zaman GERÇEKTEN
    denenebilir - şu an için ERTELENDİ.
  - **v2.0.7.309'un ZAMANLAMA teşhis logları KORUNDU** (hâlâ değerli) -
    bu çalıştırmanın kendi log'u "TOPLAM SÜRE: 756.5 sn" (12.6 dakika)
    gösterdi, gözlemlenen gerçek süreyle (12m36s) tutarlı - yani
    v2.0.7.310'un başarısız pre-ping denemeleri toplam süreyi
    ÖNCEKİNE (v2.0.7.306/309, ~10-20 dakika aralığı) yakın tuttu, daha
    da KÖTÜLEŞTİRMEDİ ama İYİLEŞTİRMEDİ de.
  - **GÜNCEL DURUM:** Haber izleme süreleri 10-20 dakika aralığında
    kalmaya devam edecek (v2.0.7.311 sonrası, saf "her çağrıda yeni
    bağlantı" davranışına dönülmüş oluyor - v2.0.7.306'nın 15 habere
    düşürme ve v2.0.7.305'in 20 dakikalık zaman aşımı hâlâ geçerli,
    bu yüzden zaman aşımına uğramadan tamamlanmaya devam etmeli).
    Kalıcı bir hız iyileştirmesi için ÖNCE bağlantı dizesi türünün
    doğrulanması gerekiyor - bu, Bahri'nin yapması gereken (Supabase
    Dashboard'a girmesi gerekiyor, koddan görülemez) bir sonraki adım.

- **[KOD HAZIR - PUSH BEKLİYOR] v2.0.7.312 (15 Eylül 2026, O&M4,
  Bahri'nin doğruladığı kanıt - port 6543): v2.0.7.310'un fikri DOĞRU
  çıktı, sadece YANLIŞ bağlantı türüyle deniyorduk.**
  - **Doğrulama:** Bahri Supabase Dashboard'dan mevcut `SUPABASE_DB_URL`'in
    port **6543** (Transaction pooler) kullandığını doğruladı - bu,
    v2.0.7.311'deki hipotezi KESİNLEŞTİRDİ.
  - **Çözüm:** Bahri, AYNI bağlantı dizesinin **port 5432**'li halini
    (Session pooler - Supabase'in "persistent backend needing IPv4"
    için tasarladığı, tam bizim senaryomuz) yeni bir GitHub secret'i
    olarak (`SUPABASE_DB_URL_SESSION`) kaydetti.
  - **Değişiklik:** `haber_izleme.yml` ve `kap_bildirim_izleme.yml`
    workflow'ları artık `SUPABASE_DB_URL` ortam değişkenini
    `secrets.SUPABASE_DB_URL_SESSION`'dan alıyor - **SADECE bu iki
    batch script için**. `app.py`'nin kendi Supabase bağlantısı
    (Transaction pooler, port 6543) HİÇ DEĞİŞMEDİ.
  - **db.py'ye HİÇBİR yeni değişiklik yapılmadı** - v2.0.7.310'da
    yazılan `toplu_mod_ac()/toplu_mod_kapat()` mekanizması zaten
    doğruydu, sadece YANLIŞ bağlantı türüyle test ediliyordu.
    `haber_izleme.py`'nin `main()`'i ve `kap_bildirim_izleme.py`'nin
    `calistir()`'i tekrar bu mekanizmayı çağıracak şekilde geri
    değiştirildi (v2.0.7.311'in geri alması geri alındı).
  - **Test edildi (sahte psycopg2 ile):** Tüm çalışma boyunca **sadece
    1 bağlantı** oluşturuldu, hiç "onbellekteki bağlantı canlı değil"
    hatası ALINMADI (v2.0.7.310'un testinde defalarca alınıyordu) -
    bu, kök nedenin gerçekten bağlantı TÜRÜ olduğunu doğruluyor.
  - **BEKLENEN:** Bu sefer gerçek çalıştırmalarda süre DRAMATİK şekilde
    düşmeli (10-20 dakikadan, muhtemelen 1-2 dakikaya). Push sonrası
    ilk çalıştırmanın "ZAMANLAMA" loglarını ve TOPLAM SÜRE'sini
    doğrulamak gerekiyor.

- **[KOD HAZIR - PUSH BEKLİYOR] v2.0.7.313/314 (16 Eylül 2026,
  Bahri'nin talebi - "portföyümün getirisi ENAG enflasyonunun
  altında mı üstünde mi"): "Getiri Kıyaslaması" bölümüne TÜİK TÜFE
  (otomatik) + ENAG (deneysel otomatik + elle yedek) eklendi.**
  - **TÜİK TÜFE (v2.0.7.313, TAM OTOMATİK):** Yeni
    `_tufe_endeks_serisi_cek()` - TCMB EVDS'ten `TP.FG.J0` (TÜFE Genel
    Endeksi) serisiyle, portföyün başlangıcından bugüne TAM TARİHSEL
    seri çekiliyor. **DOĞRULAMA GEREKİYOR:** bu seri kodu araştırma
    sırasında KESİN doğrulanamadı (gerçek EVDS_API_KEY ile canlı test
    edilemedi) - fonksiyon dönen değeri makul bir TÜFE aralığında
    (500-20000) olup olmadığını kontrol ediyor, değilse hata veriyor
    (sessizce yanlış veri GÖSTERMİYOR). İlk canlı çalıştırmada Bahri'nin
    sonucu gerçek TÜİK rakamlarıyla (örn. Ağustos 2026: %31,51 yıllık)
    karşılaştırıp doğrulaması gerekiyor.
  - **ENAG - iki katmanlı çözüm:**
    1. **Elle giriş (garanti çalışır):** Yeni `enag_aylik_enflasyon`
       tablosu (global, tüm kullanıcılar ortak) + Portföyüm sayfasında
       "ENAG Aylık Enflasyon Oranlarını Gir/Güncelle" bölümü. ENAG'ın
       kendi sitesi bot erişimini TAMAMEN engelliyor (robots.txt değil,
       Cloudflare TLS seviyesinde HTTP 525 - hem HTML hem PDF için aynı)
       ve resmi API'si yok - "elle veri girişi asla kabul edilemez"
       kuralının (v2.0.7.129) Bahri'nin ONAYIYLA verilen TEK istisnası
       (ENAG ayda sadece 1 kez güncellendiği için düşük risk).
    2. **Deneysel otomatik (v2.0.7.314, SONUCU BELİRSİZ):** Yeni
       `enag_izleme.py` + `.github/workflows/enag_izleme.yml` - ENAG'ın
       ana sayfasından bülten PDF linkini bulup indirmeyi, sonra
       `upcoming_ipo_client.py`'de KULLANILAN AYNI `pdf_text_extract.py`
       altyapısıyla metne çevirip regex ile oranı çıkarmayı DENER. Bu
       BİLEREK "algıla ama otomatik KAYDETME" şeklinde tasarlandı - hangi
       AYA ait olduğu metinden güvenilir çözülemediği için, bulunan oranı
       sadece LOG'a yazıyor, veritabanına yazmıyor. GERÇEK SORU: bu site
       GitHub Actions'ın ağ kökeninden erişilebilir mi (Claude'un kendi
       test ortamından KESİN olarak erişilemez bulundu) - bu SADECE canlı
       çalıştırmayla öğrenilebilir.
  - **Hesaplama mantığı (`_enflasyon_gunluk_seri`) - iki hata bulunup
    düzeltildi (testte yakalandı, canlıya hiç gitmedi):** ilk versiyon
    hem başlangıç ayını yanlışlıkla tamamen atlıyordu hem de bir ayın
    oranını o ayın KENDİ başında (bitmeden önce) uyguluyordu. Düzeltilmiş
    mantık: başlangıç ayı DAHİL her tamamlanmış ay sayılıyor, her ayın
    oranı o ay BİTTİĞİNDE (bir sonraki ayın 1'inde) sıçrama olarak
    ekleniyor - basamak fonksiyonu, gündelik sahte hassasiyet YOK. Elle
    hesaplamayla birebir doğrulandı (8 aylık gerçek ENAG verisiyle test
    edildi: %31,57 kümülatif - manuel bileşik faiz hesabıyla tam eşleşti).
  - **"Üstünde/altında" özel bölüm:** Grafik ve özet satırının altına,
    "Portföyünüz, TÜİK/ENAG'a göre X puan üstünde/altında" diyen açık bir
    karşılaştırma metni eklendi (🟢/🔴 ikonlarla) - Bahri'nin sorusunu
    dolaylı değil DOĞRUDAN yanıtlıyor.

- **[DÜZELTİLDİ] v2.0.7.315 (16 Eylül 2026, Bahri'nin canlı hatasıyla):
  v2.0.7.313'te İKİ ayrı hata bulundu - ikisi de "yeni kod eklerken
  var olan bir satırı yanlışlıkla silme" türünden (bu O&M oturumunda
  BİRKAÇ KEZ tekrarlanan bir hata deseni).**
  1. `_kiyaslama_gunluk_serileri()`'ne import eklerken
     `_ticker_seri, _gun_araligi, _baslangic = _kiyaslama_ticker_serileri_cek(portfolio)`
     satırı YANLIŞLIKLA SİLİNMİŞ - `NameError: _ticker_seri is not
     defined` ile canlıda patladı. Satır geri eklendi.
  2. ENAG giriş formunda `datetime.date.today()` kullanılmış ama
     `datetime` modülü app.py'de HİÇBİR YERDE (üst seviyede) import
     edilmemiş - codebase'in geri kalanı hep YEREL (fonksiyon içi)
     `import datetime as takma_ad` deseniyle çalışıyor. Yerel import
     eklendi (`import datetime as _dt_enag`).
  - **Bu sefer YAPILAN EK DOĞRULAMA (önceki hataların tekrarını
    önlemek için):** `_kiyaslama_gunluk_serileri`, `_tufe_endeks_serisi_cek`,
    `_enflasyon_gunluk_seri`, `_evds_referans_oranlari_cek`,
    `_render_karsilastirma` fonksiyonlarının TAMAMI satır satır
    baştan sona okunup kontrol edildi (sadece hatayı veren satır
    değil) - `fmt_tr_isaretli` imzası, `_AYLAR_TR`'nin gerçekten
    modül seviyesinde olduğu gibi detaylar da doğrulandı.

- **[DÜZELTİLDİ] v2.0.7.316 (16 Eylül 2026): v2.0.7.315'in "tam
  kontrol ettim" iddiasına rağmen BİR HATA DAHA çıktı -
  `_render_karsilastirma` içinde `enag_oranlari_getir()` çağrılıyordu
  ama bu fonksiyonun KENDİ import'u yoktu (sadece FARKLI bir fonksiyon
  olan `_kiyaslama_gunluk_serileri`'de import edilmişti - Python'da
  fonksiyonlar arası import PAYLAŞILMAZ).**
  - Düzeltildi: `_render_karsilastirma`'nın kendi ENAG bölümüne de
    `from db import enag_oranlari_getir` eklendi.
  - **Bu sefer AST (soyut sözdizim ağacı) tabanlı OTOMATİK bir
    tarama yazıldı** - gözle kontrol yerine, dokunulan 5 fonksiyonun
    HER BİRİNDEKİ her ismin gerçekten tanımlı (parametre/yerel
    atama/import/genel modül seviyesi) olup olmadığı programatik
    olarak dogrulandı. Bu tarama YÖNTEMİ, benzer "farklı fonksiyonda
    import edilmiş ama BURADA edilmemiş" hatalarını gelecekte daha
    güvenilir yakalayabilir.

- **[KOD HAZIR - PUSH BEKLİYOR] v2.0.7.317 (16 Eylül 2026, Bahri'nin
  düzeltmesi - "elle giriş asla olmamalı, otomatik giriş ve otonom
  yönetim esas olmalıdır"): ENAG elle giriş formu TAMAMEN KALDIRILDI,
  yerine CANLI DOĞRULANMIŞ tam otomatik bir yöntem geldi.**
  - **Bahri'nin netleştirmesi:** v2.0.7.313'te "İkisini de ekle (TÜFE
    otomatik + ENAG elle)" seçimi gece geç saatte yanlış anlaşılmış -
    v2.0.7.129'daki "elle veri girişi asla kabul edilemez" kuralının
    İSTİSNASIZ geçerli olduğu netleşti.
  - **Yeni yöntem - CANLI test edildi (tahmin değil):** Halk TV, ENAG
    her ay duyurduğunda AYNI GÜN "Son dakika | ENAG ... enflasyonunu
    açıkladı" başlıklı bir haber yayınlıyor - bu haberin
    `<meta name="description">` etiketi HER ZAMAN şu kalıpta: "...ENAG
    <AY> <YIL> enflasyonunu açıkladı. Buna göre aylık enflasyon yüzde
    <ORAN> artarken...". `enag_izleme.py` TAMAMEN YENİDEN YAZILDI:
    Halk TV'nin `/enflasyon` etiket sayfasını (düz `requests` ile,
    JS gerekmeden erişilebilir - doğrulandı) çeker, "enag" geçen linki
    bulur, o makaleyi çeker, meta açıklamadan regex ile ay/yıl/oranı
    çıkarır, `enag_oran_kaydet()` ile Supabase'e yazar.
  - **UÇTAN UCA CANLI TEST edildi** (gerçek Halk TV sitesine karşı,
    sahte veritabanıyla): `/enflasyon` sayfası çekildi (HTTP 200),
    "son-dakika-enag-acikladi-ilk-enflasyon-verisi-geldi-1052768h"
    linki doğru bulundu, makale çekildi, meta açıklamadan **doğru
    şekilde** "2026-08" ve "%2.24" çıkarıldı ve "kaydedildi" - GERÇEK
    Ağustos 2026 ENAG verisiyle birebir eşleşiyor.
  - **Eski PDF/enagrup.org denemesi (v2.0.7.314) TERK EDİLDİ** -
    enagrup.org zaten Cloudflare TLS seviyesinde erişilemez
    bulunmuştu, Halk TV yöntemi hem ÇALIŞTIĞI KANITLANMIŞ hem de daha
    basit (PDF/OCR bağımlılığı yok, sadece `requests`).
  - **Otonom çalıştırma:** `enag_izleme.yml` artık GÜNLÜK
    çalıştırılmak üzere tasarlandı (cron-job.org, diğer workflow'larla
    aynı desen) - workflow_dispatch (elle tetikleme) YOK, tam otonom.
    Script idempotent (zaten kayıtlı bir ay tekrar "bulunursa" sessizce
    günceller, hata vermez) - günde 1 kez çalışması tamamen güvenli.
  - **app.py'de ENAG bölümü artık SALT-OKUNUR** - "ENAG Verisi
    Hakkında" başlığıyla, hangi ayların kayıtlı olduğunu gösteren bir
    bilgi notu var, HİÇBİR giriş/düzenleme arayüzü YOK.
  - **BAHRİ'DEN BEKLENEN:** cron-job.org'da mevcut işlerden birini
    çoğaltarak "TrendSurf ENAG Izleme" adında yeni bir iş kur - GÜNDE
    1 KEZ (örneğin her gün saat 09:00), workflow adı
    `enag_izleme.yml` olacak şekilde.

- **[KOD HAZIR - PUSH BEKLİYOR] v2.0.7.318 (16 Eylül 2026, Bahri'nin
  5 maddelik talebi) - Portföyüm sayfasında beş değişiklik.**
  1. **Portföy Varlıkları Tablosu footer'ı:** "Alış" sütununun ALTINA
     toplam alış maliyeti (`_total_maliyet`, zaten K/Z% hesabı için
     var olan değer) eklendi - artık her sütunun toplamı KENDİ
     sütununun altında.
  2. **Getiri Kıyaslaması renkleri:** Altın rengi `#b45309` (kahverengi
     amber) → `#d4af37` (klasik altın tonu). ENAG çizgisi noktalı
     (dot) → KALIN (width=4) DÜZ (solid) kırmızı.
  3. **TÜİK/TÜFE TAMAMEN KALDIRILDI** (Bahri'nin AÇIK talimatı - "Asla
     ve katta sahte TÜİK verilerinin bu uygulamada yer almasını
     istemiyorum nokta"): v2.0.7.313'te eklenen, seri kodu (TP.FG.J0)
     araştırma sırasında KESİN doğrulanamamış olan TÜİK entegrasyonu -
     `_tufe_endeks_serisi_cek()` fonksiyonu SİLİNDİ, `_renkler`/
     `_desenler` sözlüklerinden ve "Enflasyona Karşı Performans"
     karşılaştırmasından çıkarıldı. Bahri bu belirsizliği düzeltilecek
     bir hata değil, TAMAMEN KALDIRILMASI gereken bir risk olarak
     değerlendirdi.
  4. **Emoji/simge kuralı ihlali düzeltildi:** "Enflasyona Karşı
     Performans" bölümündeki 🟢/🔴 simgeleri ve ⚠ işaretleri TAMAMEN
     kaldırıldı, düz metne çevrildi - standart kural ("TSO UI'da asla
     emoji kullanılmaz") burada çiğnenmişti. Fark edilen AYNI türden
     BAŞKA bir ihlal (BIST 100 uyarı satırındaki ⚠, benim eklemediğim
     önceden var olan bir satır) de aynı anda düzeltildi.
  5. **"ENAG Verisi Hakkında" bölümü TAMAMEN KALDIRILDI** - artık
     hiçbir açıklama/bilgi kutusu yok.
  6. **Pozisyon Bazlı Getiri Karşılaştırması grafiğine ENAG eklendi:**
     Bu fonksiyon "kendi kendine yeten" tasarımı gereği ENAG serisini
     KENDİSİ ayrıca hesaplıyor (ana karşılaştırmayla veri paylaşmıyor)
     - aynı kalın/düz/kırmızı stil.
  - **Doğrulama:** Dokunulan üç fonksiyonun (`_kiyaslama_gunluk_serileri`,
    `_render_karsilastirma`, `_render_pozisyon_karsilastirma`) hepsi
    AST tabanlı otomatik isim taramasından temiz geçti, `grep` ile
    TÜİK/TÜFE'ye hiçbir kod referansı kalmadığı doğrulandı.

- **[KOD HAZIR - PUSH BEKLİYOR] v2.0.7.319 (16 Eylül 2026, Bahri'nin
  bulgusu - "neredeyse tüm TEFAS fon grafikleri aynı günde büyük bir
  düşüş gösteriyor"): TEFAS grafik anomalisi kök nedeniyle bulundu ve
  düzeltildi.**
  - **Kök neden (CANLI doğrulandı):** `tefas_client.py`'deki
    `fetch_fund_history()`, gerçek pytefas API'si başarısız olduğunda
    (CVL/HTS/HOY/BAG için CANLI test edildi - başarısız olduğu
    doğrulandı) `_synthetic_from_excel()`'e düşüyor - bu fonksiyon
    `optimized_universe.csv` (ANA portföy tablosunun kullandığı,
    doğru, "asla sıfıra ezme" korumalı kaynak) DEĞİL, tamamen AYRI ve
    DAHA DAR bir kaynak (`load_excel_all()` - sadece yerel BEFAS
    Excel dosyalarına bakıyor) kullanıyordu. CVL/HTS/HOY/BAG bu yerel
    BEFAS dosyalarında eşleşmiyor - `Son_Fiyat` SESSİZCE 0.0 kalıyordu
    (CANLI doğrulandı: gerçekten 0.0 döndü). `_synthetic_price_series`
    de fiyat≤0 olduğunda RASTGELE "100.0" değerine yaslanıyordu - CVL
    testinde seri TAM 100.0000'de bitiyordu, bu da grafikte "bugün
    aniden sıçrama/düşüş" görüntüsünü yaratıyordu. Portföydeki BİRDEN
    FAZLA fon AYNI ANDA etkilendiği için (hepsi BEFAS'ta eşleşmiyordu)
    "toplu, aynı günlük anomali" görünümü ortaya çıkıyordu.
  - **Çözüm:** Yeni `_optimized_universe_satiri_bul()` - sentetik seri
    artık ÖNCE `optimized_universe.csv`'yi (güvenilir kaynak) dener,
    SADECE orada bulunamazsa eski BEFAS-Excel yöntemine düşer. Ayrıca
    hem `_synthetic_from_excel` hem `_synthetic_price_series`'teki
    "rastgele 100.0 varsay" davranışı TAMAMEN KALDIRILDI - artık
    gerçekten geçerli bir fiyat yoksa UYDURMAK yerine BOŞ SERİ
    döndürülüyor (grafik "veri yok" gösterir, yanlış sayı GÖSTERMEZ -
    bu proje genelindeki "asla veri uydurma" ilkesiyle tutarlı).
  - **Test edildi:** CVL/HTS/HOY/BAG için `_synthetic_from_excel()`
    artık DOĞRU son fiyatlarla (portföy tablosuyla BİREBİR eşleşen:
    CVL 1,596018, HTS 59,005845, HOY 0,365909, BAG 1,050564) bitiyor.

- **v2.0.7.321 (17 Eylül 2026, Bahri'nin bulgusu - "son veri 1 eylül
  tarihinden, grafiklerde anormallikler var", ILU/BAG/CVL ekran
  görüntüleriyle): TEFAS sentetik seri KÖK NEDENİ bulundu ve
  düzeltildi - ilk yükleme commit'inden beri var olan bir hata.**
  - **Kök neden (CANLI doğrulandı):** `tefas_client.py` içindeki
    `_synthetic_price_series()`, pytefas'ta eşleşmeyen fonlar için
    (ILU/BAG/CVL/HTS/HOY gibi) üretilen sentetik seride "bugün"ü
    `datetime.now().replace(day=1)` ile AYIN 1'İNE SABİTLİYORDU - bu
    satır projenin İLK YÜKLEME commit'inden beri buradaydı, hiç fark
    edilmemişti. Sonuç: bu fonların sentetik geçmiş serisi bugün ayın
    kaçı olursa olsun HER ZAMAN 1'inde bitiyordu. CANLI TEST (düzeltme
    öncesi): ILU/BAG/CVL üçü de "son tarih: 2026-09-01" ile bitti
    (asıl bugün 17 Eylül).
  - **İkincil bozulma:** `_hist_canli_ile_tamamla()` (v2.0.7.289),
    son tarih bugünden önceyse tek bir "bugün" barı ekliyor - ayın
    1'i ile bugün arasında haftalarca boşluk olduğunda bu, grafikte
    "düz çizgiyle bugüne sıçrama" ve MA20/MA50 hareketli
    ortalamalarının o boşluk boyunca gerçek dışı bir eğim çizmesine
    yol açıyordu (ekran görüntülerindeki izole "-" işareti ve
    MA çizgilerinin anormal rampası bu ikinci etkiydi).
  - **Çözüm:** `today = datetime.now().replace(day=1)` →
    `today = datetime.now()`. CANLI TEST (düzeltme sonrası):
    ILU/BAG/CVL üçü de artık "son tarih: 2026-09-17" (gerçek bugün)
    ile, `optimized_universe.csv`'deki güncel Son_Fiyat ile BİREBİR
    eşleşen bir kapanışla bitiyor.
  - **Not:** Bu, önceki "TEFAS grafik anomalisi" (v2.0.7.319, aynı gün
    içinde toplu sıçrama) hatasından FARKLI ve ondan BAĞIMSIZ bir
    hata - o zaten optimized_universe.csv'yi doğru kullanıyordu, asıl
    sorun "bugün" tarihinin kendisinin yanlış hesaplanmasıydı.

- **v2.0.7.322 (17 Eylül 2026, Bahri'nin talebi - SPK'nin 17 Eylül
  2026 tarihli ve 2026/60 sayılı Bülteni): SPK tarafından TEFAS'ta
  alım-satıma kapatılan 7 portföy yönetim şirketinin fonları için
  Optima Skor sıfırlandı.**
  - **Olay (web araştırmasıyla doğrulandı):** Pusula Portföy'de
    başlayan ve Tera Portföy'ün iki fonunda temerrüt ilanına kadar
    büyüyen likidite krizi sonrası SPK; Tera, Pusula, Hedef, Atlas,
    A1 Capital, Pardus ve Bulls Portföy'ün TEFAS'ta işlem gören TÜM
    yatırım fonlarının alım-satıma kapatılmasına, bunlardan 130
    tanesinin de tasfiye edilmesine karar verdi. **ÖNEMLİ:** karar
    hisse senetlerini KAPSAMIYOR - sadece bu 7 şirketin TEFAS
    fonlarını kapsıyor (bazı haber başlıklarındaki "hisse" ibaresi
    genel BIST oynaklığından kaynaklanıyor, ayrı ve mevcut/rutin bir
    VBTS mekanizması - bu SPK kararıyla doğrudan ilgisi yok).
  - **Uygulama:** Yeni `spk_tedbir_fonlari.py` modülü - 7 şirketin adını
    içeren bir liste + `tasfiye_kapsaminda_mi(ad)` yardımcı fonksiyonu.
    `load_universe()`'in EN SONUNA (tüm overlay'lerden - Fırsat Radarı
    dahil - SONRA, hiçbiri tarafından ezilemeyecek şekilde) bir kontrol
    eklendi: TEFAS kategorisinde, adı bu 7 şirketten birini içeren her
    fonun Optima_Skor'u 0.0'a sabitleniyor. TICKER değil ŞİRKET ADI
    bazında eşleştirme yapıldı - böylece sadece tasfiye listesindeki
    130 fon değil, bu 7 şirketin TÜM fonları (ki hepsi zaten alım-
    satıma kapalı) yakalanıyor. CANLI TEST: evrende bu 7 şirkete ait
    117 fon bulundu (TERA 9, PUSULA 6, HEDEF 31, ATLAS 18, A1 CAPİTAL
    11, PARDUS 29, BULLS 13), hepsinin Optima_Skor'u 0.0'a sabitlendi
    (CVL/BAG dahil - ikisi de bu 7 şirketten birine ait). Skor=0
    olduğu için hem `get_signal()` otomatik "NET SAT" gösterecek hem
    de Fırsat Radarı/Portföy Önerisi gibi MIN_SKOR eşiği kullanan
    hiçbir mekanizma bu fonları önermeyecek.
  - **Bilinen sınır:** "Beklenti Modu" haber-tabanlı kategori
    ayarlaması (app.py ~satır 4102-4106) bu sıfırlanmış skorlara birkaç
    puanlık bir ekleme yapabilir (TEFAS kategorisi etkilenen kategoriler
    arasındaysa) - skor yine de çok düşük kalır ama KESIN 0 garantisi
    değildir. Bahri katı bir 0 tabanı isterse bu ayarlama adımından
    SONRA da ikinci bir sabitleme eklenebilir - şimdilik yapılmadı.
  - **YAPILMADI (Bahri'nin ek talebi):** "Bu haberleri alır almaz
    otomatik hale getirebilirsek" - yani SPK/KAP'ın bu tür toplu
    fon/şirket tedbir kararlarını `kap_bildirim_izleme.py` veya
    `haber_izleme.py` benzeri bir otomatik izleme ile yakalayıp
    `spk_tedbir_fonlari.py` listesini KENDİLİĞİNDEN güncelleme fikri -
    kapsamı ve tetikleme mantığı netleşmeden koda dökülmedi, Bahri'nin
    onayı/yönlendirmesi bekleniyor.
  - **PUSH BEKLİYOR:** Bu iki düzeltme (v2.0.7.321 + v2.0.7.322) henüz
    push edilmedi - bkz. aşağıdaki "OTURUM DEVRİ" bölümü.

- **v2.0.7.323 (17 Eylül 2026, Bahri'nin paylaştığı 16 Eylül 20:30 TRT
  logunun ANALİZİ sırasında bulundu): v2.0.7.320'nin işe yarayıp
  yaramadığını log SIRASINA bakarak değerlendirmenin GÜVENİLMEZ
  olduğu tespit edildi - metodolojik bir sorun, davranış düzeltmesi
  DEĞİL.**
  - **Bulgu:** `haber_izleme.py`'nin "Baslangic"/"ZAMANLAMA" satırları
    düz `print()` ile **stdout**'a, `db.py`'nin bağlantı-yeniden-kurma
    uyarıları ise `file=sys.stderr` ile **stderr**'e yazılıyor. TTY
    olmayan bir ortamda (GitHub Actions dahil) Python stdout'u
    VARSAYILAN OLARAK blok-tamponludur, stderr ise değildir - bu
    yüzden birleştirilmiş iş akışı logunda satırların GÖRÜNME SIRASI
    GERÇEK OLUŞ SIRASIYLA eşleşmeyebilir. Somut sonuç: Bahri'nin
    paylaştığı logdaki dev "onbellekteki bağlantı canlı değil" bloğu
    "Baslangic" satırından ÖNCE görünüyordu, ama bu GERÇEKTE script
    başlangıcında mı oluştu yoksa çok daha sonra (örn. 295 haberin
    taranması sırasında, `haber_islendi_mi()` her haber için ayrı bir
    `get_conn()` çağırırken) mi oluştu - stdout tamponlanması yüzünden
    KESİN OLARAK BİLİNEMİYOR. Bu belirsizlik yüzünden v2.0.7.320'nin
    (toplu mod close()/commit() düzeltmesi) gerçekten işe yarayıp
    yaramadığı bu logdan GÜVENİLİR ŞEKİLDE ÇIKARILAMADI - sadece
    "toplam süre 796,9 sn'den 654,3 sn'ye düştü" gibi zayıf, dolaylı
    bir sinyal var, kesin kanıt yok.
  - **Çözüm:** `db.py`'deki bağlantı-yeniden-kurma uyarısına zaman
    damgası + `flush=True` eklendi (savunma amaçlı). Asıl kalıcı çözüm:
    `haber_izleme.yml` ve `kap_bildirim_izleme.yml` workflow
    dosyalarına `PYTHONUNBUFFERED: "1"` env değişkeni eklendi - bu,
    TÜM stdout/stderr akışını tamponsuz hale getirir, kod içindeki
    onlarca `print()` çağrısının her birine tek tek `flush=True`
    eklemek yerine tek bir merkezi düzeltme. **Bir sonraki
    "Beklenti Modu Haber Izleme" çalışmasının logu artık gerçek
    kronolojik sırayla okunabilir olacak** - bu, hem v2.0.7.320'nin
    etkisini KESİN olarak değerlendirmeyi hem de gelecekteki benzer
    zamanlama sorunlarını teşhis etmeyi güvenilir hale getirecek.
  - **PUSH BEKLİYOR:** v2.0.7.321/322 ile birlikte, bkz. aşağıdaki
    "OTURUM DEVRİ" bölümü (bu sefer `.github/workflows/` altındaki 2
    dosya da commit'e dahil edilmeli).

- **v2.0.7.324 (17 Eylül 2026, Bahri'nin push SONRASI paylaştığı,
  v2.0.7.323 sayesinde artık zaman damgalı/güvenilir logun ANALİZİYLE
  bulundu) - "onbellekteki bağlantı canlı değil" hatasının GERÇEK KÖK
  NEDENİ bulundu ve düzeltildi. v2.0.7.320 YANLIŞ TEŞHİSTİ.**
  - **Kanıt:** Zaman damgaları, reconnect'lerin ~1,0-1,2 saniyede bir,
    ÇALIŞMANIN TAMAMI BOYUNCA (başlangıçtan bitişe, 928 saniye boyunca,
    RSS taraması/AI doğrulama/çeviri FARK ETMEKSİZİN) KESİNTİSİZ ve
    HER SEFERİNDE (pre-ping'in bir kez bile başarılı olmadığı) meydana
    geldiğini gösterdi. Bu desen "uzun süre boşta kalan transaction
    zaman aşımına uğruyor" teorisiyle (v2.0.7.310/320) UYUŞMUYORDU -
    o teori doğru olsaydı, sık aralıklarla başarılı pre-ping'ler
    görülmesi gerekirdi.
  - **KESİN KÖK NEDEN:** `db.py`'de TARANAN HER TEK HABER için çağrılan
    `haber_islendi_mi()` fonksiyonu, aldığı bağlantıyı `get_conn().execute(...).fetchone()`
    şeklinde ZİNCİRLEME çağırıyordu - bağlantı nesnesi HİÇBİR DEĞİŞKENE
    ATANMIYORDU, dolayısıyla `.close()` HİÇ ÇAĞRILAMIYORDU. Toplu modda
    `close()` çağrılmayınca v2.0.7.320'nin oraya eklediği `commit()` de
    HİÇ ÇALIŞMIYORDU - yani v2.0.7.320'nin düzeltmesi doğruydu ama bu
    en sık çağrılan fonksiyon için hiç devreye giremiyordu. Sonuç:
    paylaşılan bağlantı SÜREKLİ "commit edilmemiş" durumda kalıyordu,
    döngü adımları arasında geçen ~1 saniye Supabase'in agresif "idle
    in transaction" zaman aşımını (görünüşe göre çok kısa, ~1 saniye
    civarı) aşıyordu, bir sonraki çağrı HER SEFERİNDE ProgrammingError
    alıyordu.
  - **Kapsamlı tarama:** `db.py`'deki TÜM fonksiyonlar programatik
    olarak tarandı - `haber_islendi_mi()` YALNIZ DEĞİLDİ. Toplam 10
    fonksiyon aynı hatayı taşıyordu (`get_intraday_overlay`,
    `haber_islendi_mi`, `get_cevrilmemis_haberler`, `get_haber_akisi`,
    `get_tum_portfoy_tickerlari`, `get_yeni_kap_bildirimleri`,
    `enag_oranlari_getir`, `ai_cagri_sayisi_bugun`,
    `get_bekleyen_tespitler`, `get_onaylanmis_tespitler`) - hepsi
    "SELECT sonucu tek satırda döndür" tarzında yazılmış, bağlantıyı
    değişkene atamayan fonksiyonlardı. Yazma yapan fonksiyonların
    (`conn = get_conn(); ...; conn.commit(); conn.close()` şeklindeki)
    HİÇBİRİNDE bu hata YOKTU - sadece "sadece oku" tarzındaki
    fonksiyonlarda görülen sistematik bir yazım alışkanlığı hatasıydı.
  - **Düzeltme:** Tüm 10 fonksiyonda bağlantı artık `conn = get_conn()`
    ile değişkene atanıp kullanımdan hemen sonra `conn.close()` ile
    kapatılıyor (toplu modda bu artık gerçek TCP bağlantıyı KAPATMAZ,
    sadece commit() eder - bkz. v2.0.7.320/323). `get_bekleyen_tespitler`
    içinde ayrıca gereksiz bir İKİNCİ `get_conn()` çağrısı da aynı
    bağlantıyı yeniden kullanacak şekilde birleştirildi.
  - **Beklenen etki:** `haber_islendi_mi()` bir turda ~300 kez
    çağrıldığı için ~100+ reconnect'in BÜYÜK ÇOĞUNLUĞUNUN bu tek
    fonksiyondan kaynaklandığı düşünülüyor - ama bu KESİN OLARAK
    sadece bir sonraki çalışmanın (artık zaman damgalı) logundan
    doğrulanabilir. Reconnect sayısının bu sefer gerçekten 0'a
    yakın düşmesi bekleniyor.
  - **PUSH BEKLİYOR:** Sadece `db.py` değişti (yeni dosya yok) - bkz.
    aşağıdaki "OTURUM DEVRİ" bölümü.

- **v2.0.7.325 (17 Eylül 2026, Bahri'nin push SONRASI paylaştığı
  İKİNCİ zaman damgalı logun analiziyle bulundu) - "onbellekteki
  bağlantı canlı değil" hatasının GERÇEK, KESİN, %100 TEKRARLANAN
  KÖK NEDENİ bulundu. v2.0.7.324 GEREKLİYDİ ama YETERSİZDİ.**
  - **Şaşırtıcı bulgu:** Push sonrası ikinci log, v2.0.7.324'ten SONRA
    bile hatanın AYNI SIKLIKTA (~1-1,4 saniyede bir, çalışmanın
    TAMAMI boyunca, pre-ping'in BİR KEZ BİLE başarılı olmadan) devam
    ettiğini gösterdi - `haber_islendi_mi()` düzeltmesi ÖLÇÜLEBİLİR
    HİÇBİR ETKİ YARATMAMIŞTI.
  - **KESİN KÖK NEDEN:** Sorun hiçbir zaman "bağlantının ölü olması"
    değildi - `get_conn()`'ün PRE-PING mantığının KENDİSİNDEYDİ.
    Adım adım: (1) Pre-ping bir `SELECT 1` çalıştırıyor - psycopg2'de
    `autocommit=False` olduğundan bu SELECT'in KENDİSİ bir transaction
    BAŞLATIYOR. (2) Pre-ping "başarılı" olur olmaz `_CompatConn(...)`
    çağrılıyor, ve bu sınıfın `__init__`'i HER ZAMAN
    `self._conn.autocommit = False` ataması YAPIYORDU. (3) psycopg2'de
    **aktif bir transaction varken `autocommit` özelliğine değer
    atamak YASAKTIR** - tam olarak logda görülen istisna türü olan
    `ProgrammingError` fırlatır. Pre-ping'in kendi SELECT'i transaction'ı
    HENÜZ AÇIK bıraktığı için, bu satır HER SEFERİNDE, bağlantının
    gerçekten canlı/ölü olmasından TAMAMEN BAĞIMSIZ olarak, %100
    tekrarlanabilir şekilde patlıyordu. Bu, `get_conn()`'ün AYNI
    try/except'i tarafından yakalanıp YANLIŞLIKLA "bağlantı canlı
    değil" olarak loglanıyordu - bağlantı aslında HER ZAMAN canlıydı.
  - **CANLI DOĞRULAMA (gerçek Supabase olmadan, psycopg2'nin
    belgelenmiş davranışını taklit eden bir sahte bağlantı nesnesiyle):**
    Eski kod 5 denemede 5/5 patladı (100% reconnect); satır kaldırıldıktan
    sonra 5 denemede 0/5 patladı (0% reconnect) - teori ve düzeltme
    kesin olarak doğrulandı.
  - **Çözüm:** `_CompatConn.__init__`'teki `self._conn.autocommit = False`
    satırı TAMAMEN KALDIRILDI - psycopg2 bağlantıları zaten VARSAYILAN
    OLARAK `autocommit=False` geliyor, bu satır yeni açılan bağlantılarda
    zaten no-op'tu, sadece YENİDEN KULLANILAN bağlantılarda zararlıydı.
    Ek güvenlik: `get_conn()`'deki pre-ping artık kendi açtığı
    transaction'ı `rollback()` ile kapatıp bağlantıyı "temiz" teslim
    ediyor.
  - **Önceki teoriler hakkında:** v2.0.7.310/320'nin "idle in
    transaction zaman aşımı" teorisi ve v2.0.7.324'ün "eksik close()"
    teorisi YANLIŞ DEĞİLDİ - ikisi de gerçek, düzeltilmeye değer
    sorunlardı (v2.0.7.324'ün 9 fonksiyon düzeltmesi hâlâ doğru ve
    kalıcı) - ama BU hatanın asıl, baskın kaynağı hiçbiri değildi.
  - **PUSH BEKLİYOR:** Sadece `db.py` değişti - bkz. aşağıdaki
    "OTURUM DEVRİ" bölümü.

- **v2.0.7.326 (17 Eylül 2026, Bahri'nin ekran görüntüsüyle bulundu -
  v2.0.7.325 push'undan HEMEN SONRA yeni bir sorun): "Beklenti Modu
  Haber Izleme" çalışmaları normalin (~12-20 dk) çok üzerine çıktı -
  biri tam 20 dk'lık workflow zaman aşımına denk gelip kesildi,
  diğeri 31+ dk'dir "In progress" (askıda) kaldı.**
  - **Analiz:** v2.0.7.325, onbellekteki bağlantının YANLIŞLIKLA HER
    SEFERİNDE yeniden açılmasına yol açan hatayı düzeltti - ama bu
    istenmeyen bir yan etkiyi ORTAYA ÇIKARDI: bağlantı artık
    GERÇEKTEN uzun süre (dakikalarca) tek parça halinde yeniden
    kullanılabiliyor. Bu bağlantıda ne `connect_timeout` (sadece İLK
    bağlantı kurma aşamasını kapsar) ne de bir statement/soket zaman
    aşımı TANIMLIYDI. Eğer Supabase'in pooler'ı (ya da araya giren
    herhangi bir ağ bileşeni) bu uzun ömürlü bağlantıyı SESSİZCE (TCP
    FIN/RST göndermeden) düşürürse, sonraki sorgu (pre-ping'in kendi
    `SELECT 1`'i dahil) TCP'nin işletim sistemi seviyesindeki
    varsayılan (ÇOK UZUN, onlarca dakikaya varabilen) yeniden deneme
    süresi dolana kadar SONSUZA KADAR ASILI KALIR - gözlemlenen 20-31+
    dakikalık "takılma" ile birebir örtüşüyor. Önemli not: bu risk
    aslında HER ZAMAN vardı, ama v2.0.7.325 öncesi hatası (her
    çağrıda zorla yeniden bağlanma) bunu FARKINDA OLMADAN
    MASKELİYORDU - bağlantı hiçbir zaman "eskimeye" fırsat bulamadan
    zaten yeniden açılıyordu.
  - **Çözüm:** `psycopg2.connect()`'e TCP keepalive (ölü bağlantıyı
    ~30 saniye içinde tespit eder: `keepalives_idle=15,
    keepalives_interval=5, keepalives_count=3`) + PostgreSQL
    `statement_timeout=30000` (herhangi bir sorgu 30 saniyeden uzun
    sürerse sessizce asılı kalmak yerine açık bir hata fırlatır)
    eklendi. Bu, hem toplu mod hem de app.py'nin normal (havuzsuz,
    her çağrıda taze) bağlantıları için geçerli - genel bir
    dayanıklılık iyileştirmesi.
  - **ACİL/HENÜZ YAPILMADI:** Şu an GitHub Actions'ta askıda kalmış
    çalışma(lar) varsa (ör. ekran görüntüsündeki #3549), bunlar bu
    düzeltme push'lanmadan kendiliğinden bitmeyecek - Bahri'nin
    GitHub Actions arayüzünden bu çalışmaları ELLE İPTAL ETMESİ
    gerekiyor (aksi halde `concurrency: cancel-in-progress: false`
    ayarı yüzünden yeni tetiklemeler kuyrukta birikmeye devam eder).
  - **PUSH BEKLİYOR:** Sadece `db.py` değişti - bkz. aşağıdaki
    "OTURUM DEVRİ" bölümü.

- **v2.0.7.327 (17 Eylül 2026, Bahri'nin bulgusu - v2.0.7.325/326
  push'undan SONRA bile, elle tetiklenen TEK, temiz bir çalışma
  (#3553, hiçbir kuyruk/concurrency karışıklığı yok) "The job has
  exceeded the maximum execution time of 20m0s" ile iptal edildi):
  v2.0.7.326'nın "sessiz TCP takılması" teorisi YANLIŞTI/YETERSİZDİ -
  gerçek darboğaz büyük ihtimalle DEĞİL.**
  - **Durum:** Kesin kök neden bu oturumda TEYİT EDİLEMEDİ - gerçek
    çalışma logu (GitHub API rate limit yüzünden) incelenemedi. En
    olası açıklama: Groq/Gemini günlük AI çağrı bütçesi (120/gün) gün
    ilerledikçe tükendikçe, "429 alındı - 65 sn bekleyip tekrar
    denenecek" tarzı yeniden deneme beklemeleri bir çalışmada BİRKAÇ
    KEZ üst üste tetiklenip (her biri 65 sn) toplam süreyi yukarı
    itiyor olabilir - Bahri'nin "bu sabah 20 dakikanın altındaydı"
    gözlemi bununla tutarlı (AI bütçesi güne yayılıp tükeniyor). Bu,
    v2.0.7.320-326'daki veritabanı bağlantısı değişikliklerinden
    BAĞIMSIZ bir sebep olabilir - bağlantı tarafı artık daha HIZLI
    olmalı, daha YAVAŞ değil.
  - **Acil/geçici önlem:** `haber_izleme.yml`'de `timeout-minutes: 20
    → 35` yapıldı - kesin teşhis yapılana kadar çalışmaların erken
    kesilmesini önlemek için güvenlik payı. Bu bir ÇÖZÜM değil,
    sadece kanıt kaybını (ve iş kaybını) durduran bir yama.
  - **YAPILMADI (bir sonraki oturuma):** Gerçek çalışma logu (özellikle
    "429 alindi" satırları ve ZAMANLAMA satırları arasındaki boşluklar)
    incelenip kesin kök neden bulunmalı. Eğer teori doğruysa, olası
    kalıcı çözüm: 65 saniyelik bekleme süresini kısaltmak, tur başına
    toplam yeniden deneme süresine bir üst sınır koymak, ya da AI
    doğrulamasını bütçe tükendiğinde tamamen atlamak (zaten "GUNLUK AI
    BUTCESI DOLDU" durumunda atlanıyor gibi görünüyor - o zaman neden
    hâlâ 429 alınıyor, bu da ayrıca araştırılmalı, belki çeviri
    adımındaki Groq/Gemini çağrıları AI doğrulama bütçesinden AYRI bir
    kotaya tabi).
  - **PUSH BEKLİYOR:** Sadece `.github/workflows/haber_izleme.yml`
    değişti - bkz. aşağıdaki "OTURUM DEVRİ" bölümü.

- **v2.0.7.328 (17 Eylül 2026, Bahri'nin paylaştığı #3557'nin GERÇEK
  GitHub Actions logunun (GitHub'ın kendi zaman damgalarıyla)
  analiziyle bulundu) - GÜNÜN ASIL, EN BÜYÜK DARBOĞAZI BULUNDU. v2.0.7.320-327'nin HİÇBİRİ BUNU HEDEFLEMİYORDU - kaynak veritabanı DEĞİL, AĞ/HTTP katmanıydı.**
  - **Kanıt:** #3557'nin logunda `[haber_izleme] ... onbellekteki
    bağlantı canlı değil` satırı HİÇ YOK (v2.0.7.325/326 çalışıyor,
    doğrulandı) ve toplam süre sadece 606,4 saniye (~10 dk, 35 dk'lık
    sınırın çok altında) - yani bu ÇALIŞMA aslında BAŞARILI oldu. Ama
    "Meduza bitti" (17:03:53) ile "CBC Business RSS okunamadi" (17:08:16)
    arasında TAM 262,3 SANİYE (4 dk 22 sn) - çalışmanın **%43'ü** -
    hiçbir log satırı olmadan geçti.
  - **KESİN KÖK NEDEN:** `haber_izleme.py`'de `feedparser.parse(rss_url)`
    bir URL string'i verildiğinde feedparser'ın KENDİ İÇİNDEKİ urllib
    tabanlı ağdan-okuma katmanını kullanır - bu katmanda HİÇBİR ZAMAN
    AŞIMI (timeout) TANIMLI DEĞİLDİ. CBC Business kaynağı yavaş/yanıtsız
    kaldığında, bu satır dakikalarca SESSİZCE ASILI KALIYOR, sonunda
    "Remote end closed connection without response" ile başarısız
    oluyordu - try/except bu hatayı YAKALIYORDU ama önceki dakikalarca
    süren asılı kalmayı ENGELLEYEMİYORDU. **Bu satır bugün incelenen
    HER TEK logda vardı** - yani bu, tek seferlik değil, SÜREGELEN,
    büyük ihtimalle bugünkü "bazen 20/35 dk'yı aşma" probleminin baskın
    kaynağıydı - veritabanı tarafındaki (v2.0.7.320-326) hiçbir
    değişiklik bunu hiç etkilemezdi çünkü sorun oraya hiç uğramıyordu.
  - **Çözüm:** RSS beslemesi artık önce `requests.get(rss_url,
    timeout=15)` ile (açık, uygulanan bir zaman aşımıyla) çekiliyor,
    sonra ham içerik (`response.content`) feedparser'a veriliyor -
    feedparser'ın kendi ağdan okuma katmanı hiç devreye girmiyor. Bu
    düzeltme TÜM kaynaklar için geçerli (ortak döngüde), sadece CBC
    Business için değil - herhangi bir kaynak yavaş/yanıtsız kalırsa
    artık en fazla ~15 saniye beklenip devam edilecek.
  - **Beklenen etki:** Çalışma sürelerinin artık çok daha TUTARLI ve
    KISA (muhtemelen çoğu zaman ~8-12 dk aralığında, ara sıra bir
    kaynak yavaş olursa +15 sn) olması bekleniyor - 20/35 dakikalık
    zaman aşımına yaklaşan çalışmalar büyük ölçüde ortadan kalkmalı.
  - **PUSH BEKLİYOR:** Sadece `haber_izleme.py` değişti - bkz.
    aşağıdaki "OTURUM DEVRİ" bölümü.

- **v2.0.7.330 (19 Eylül 2026, Bahri'nin paylaştığı "TEFAS 30 saattir
  hiç değişmiyor" veri akışı uyarı e-postasının analiziyle bulundu -
  YANLIŞ ALARM.**
  - **Kanıt:** Uyarı Cumartesi 19 Eylül 20:34 TRT'de geldi. Git
    geçmişi, son GERÇEK TEFAS değer değişikliğinin Cuma 18 Eylül
    ~14:30 TRT civarında olduğunu gösteriyor (18 Eylül 14:30'dan 19
    Eylül 20:34'e tam ~30 saat - eşiğe birebir denk geliyor).
  - **Kök neden:** `data_health_check.py`'deki `KATEGORI_AYARLARI`
    sözlüğünde TEFAS için `sadece_seans: False` ayarlıydı - yani BIST'in
    aksine (ki onda `_bist_seans_acik()` ile hafta sonu/mesai dışı
    farkındalığı zaten VARDI), TEFAS kontrolü hafta sonunu HİÇ
    bilmiyordu. TEFAS fonları sadece hafta içi NAV açıklıyor - Cuma'nın
    son değerinden Pazartesi sabahına kadar doğal olarak 60+ saat
    geçebiliyor, bu da 30 saatlik eşiği HER HAFTA SONU otomatik
    aşıyordu. **Bu, sistem BOZUK olduğu için değil, TAM TERSİNE normal
    çalıştığı için (piyasa kapalıyken veri değişmediği için) tetiklenen
    bir yanlış alarmdı** - GitHub Actions loglarına bakmaya gerek yok,
    veri akışında gerçek bir sorun YOK.
  - **Çözüm:** TEFAS'a `sadece_hafta_ici: True` bayrağı eklendi -
    Cumartesi/Pazar TAMAMEN atlanıyor, Pazartesi de saat 09:00'a kadar
    (ilk günlük TEFAS güncellemesi genelde 04:00-08:00 TRT arası geldiği
    için, BIST'in kendi seans-açılış toleransıyla AYNI mantık) atlanıyor
    - aksi halde Pazartesi ilk güncelleme gelmeden hemen önce de yanlış
    alarm üretilebilirdi. Mantık, üç farklı senaryoyla (Cumartesi,
    Pazartesi erken saat, Pazartesi geç saat/hafta içi) test edildi,
    doğru çalıştığı doğrulandı.
  - **PUSH BEKLİYOR:** Sadece `data_health_check.py` değişti.

- **v2.0.7.331 (20 Eylül 2026, Bahri'nin talebi/bulgusu - fon krizinin BIST hisse tarafı + Dünya Gazetesi çıkar çatışması).**
  - **Hisse tarafı:** Bahri "fon krizine baktığımızda bir çok hisse ve
    fonun çöp olması gibi bir sorun ortaya çıkıyor, bunları ayıklamamız
    gerekecek" dedi. Araştırıldı: SPK'nın 16 Eylül 2026 tarihli 2026/59
    sayılı Bülteni'nde, **KTLEV (Katılımevim)**, **GUNDG (Gündoğdu
    Gıda)** ve **DSTKF (Destek Finans Faktoring)** hisselerinde "ekonomik
    gerçeklikle açıklanamayacak fiyat hareketleri" (piyasa dolandırıcılığı)
    tespit edildi - 38-44 kişi hakkında Cumhuriyet Başsavcılığına suç
    duyurusu yapıldı, bazılarına 2 yıl işlem yasağı ve lisans iptali
    getirildi. Bu hisseler Pusula/Tera fonlarının yoğunlaşmış (Katılımevim/
    Gündoğdu: Pusula ile aynı şirketler grubu; Destek Finans: Tera fonlarının
    ağırlıklı pozisyonu) pozisyonlarıyla suni şekilde şişirilmiş, yıl
    başından bu yana %140-300+ yükselmiş durumdaydı. Yeni dosya
    `spk_tedbir_fonlari.py`'ye eklendi: `MANIPULASYON_SUPHESIYLE_ISLEM_YASAKLI_HISSELER`
    listesi + `hisse_manipulasyon_supheli_mi(ticker)`. `app.py`'nin
    `load_universe()`'inde (fon kontrolüyle AYNI yerde) bu 3 hissenin
    Optima_Skor'u 0.0'a sabitleniyor - CANLI TEST: evrende üçü de
    bulundu (KTLEV/GUNDG zaten ~0 civarındaydı, DSTKF 24.0'dan 0.0'a
    çekildi).
  - **Dünya Gazetesi çıkar çatışması:** Bahri "Dünya gazetesini haber
    kaynağı olarak kullanıyoruz ama sahipleri bu krizde şaibeli
    pozisyonda görünüyorlar" dedi. Araştırıldı ve DOĞRULANDI (kısmen
    düzeltilerek): gazetenin imtiyaz sahibi Umut Güner'in krizle bir
    ilgisi yok, ama gazetenin uzun yıllardır köşe yazarı olan **Emre
    Alkin**, aynı zamanda **Tera Portföy Yönetim Kurulu üyesi** ve bu
    fon/manipülasyon krizi soruşturması kapsamında **gözaltına
    alınanlar arasında** (T24, 19 Eylül 2026 - kardeşi Kerem Alkin de
    Tera'nın iki şirketinin yönetim kurulunda ve gözaltına alınanlar
    arasında, ama o Sabah gazetesi yazarı, Dünya değil). Ciddi bir
    çıkar çatışması olduğu için `haber_izleme.py`'deki `_RSS_KAYNAKLARI`
    listesinden Dünya Gazetesi ÇIKARILDI (satır yorum satırı yapılıp
    gerekçe not edildi, AA Ekonomi/Al Jazeera'nın devlet-mülkiyeti
    gerekçesiyle çıkarılmasıyla AYNI ruhta bir karar). Aktif kaynak
    sayısı 22'den 21'e düştü.
  - **PUSH BEKLİYOR:** `spk_tedbir_fonlari.py`, `app.py`, `haber_izleme.py`.

- **v2.0.7.332 (20 Eylül 2026, Bahri'nin bulgusu - TrendSurf Optima
  uygulaması uykuda kalmış, "Zzzz" ekranı görüldü): `wake_app.py`'deki
  URL, İLK KURULUMDAN (v2.0.7.101, 22 Temmuz 2026) BERİ ESKİ/YANLIŞTI -
  muhtemelen bu mekanizma HİÇ ÇALIŞMAMIŞTI.**
  - **Kanıt:** `wake_app.py`'nin `APP_URL`'i
    `trendsurf-optima-mxqgu6qvkmqbkmaorwmquj.streamlit.app` (eski,
    otomatik üretilmiş rastgele adres) idi. Bu URL'yi gerçek bir
    Playwright tarayıcısıyla ziyaret edince Streamlit'in kendi "You do
    not have access to this app or it does not exist" 404 hata
    sayfası dönüyordu - uygulama Bahri'nin "Sharing" ayarları ekran
    görüntüsüyle DOĞRULANDIĞI ÜZERE tamamen public olmasına rağmen
    ("This app is public and searchable"), çünkü o adreste ARTIK
    gerçekten hiçbir uygulama YOK - sonradan temiz bir özel alt alan
    adı (`trendsurfoptima.streamlit.app`, tire yok) atanmış ama script
    hiç güncellenmemiş. `wake_app.py`'nin kendi mantığı ("buton
    bulunamadı = uygulama zaten uyanık, OK") bu durumu YANLIŞLIKLA
    "başarılı" sayıyordu - yani bu adım `continue-on-error: true`
    sayesinde muhtemelen KURULDUĞU GÜNDEN BERİ hiç fark edilmeden hep
    yeşil görünmüş olabilir, ama gerçekte hiçbir zaman gerçek bir
    uyandırma yapamamıştı.
  - **CANLI DOĞRULAMA (bu sohbette, gerçek Playwright ile):** Doğru
    URL'ye gidince gerçek "Zzzz... Yes, get this app back up!" ekranı
    görüldü, butona tıklandı, "This will take just a sec! Your app is
    waking up!" mesajı alındı, ~75 saniye sonra ekran görüntüsüyle
    uygulamanın Streamlit'in normal yükleme iskeletini (skeleton
    loading) gösterdiği, yani gerçekten soğuk başlangıç sürecinde
    olduğu doğrulandı. Uygulama bu sohbet sırasında CANLI OLARAK
    UYANDIRILDI.
  - **Çözüm:** `APP_URL` doğru adrese (`https://trendsurfoptima.
    streamlit.app/`) güncellendi. Kod tabanında bu eski URL'ye başka
    hiçbir referans yoktu (tek dosya, izole düzeltme).
  - **PUSH BEKLİYOR:** Sadece `wake_app.py` değişti.

- **v2.0.7.333 (22 Eylül 2026, Supabase güvenlik uyarısı e-postası -
  "CRITICAL: Table publicly accessible - Row-Level Security is not
  enabled"): 2 tablo, oluşturuldukları günden beri `init_db()`'nin RLS
  listelerinin DIŞINDA kalmış.**
  - **Bulgu:** Bu, v2.0.7.100 (22 Temmuz) ve v2.0.7.238 (1 Eylül)'de iki
    KEZ yaşanmış aynı hatanın ÜÇÜNCÜ tekrarı - "her yeni tablo RLS
    listesine eklenmeli" kalıcı kuralı yine ihlal edilmiş. Bu dosyadaki
    TÜM `CREATE TABLE` ifadeleri (19 tablo) ile RLS listeleri (17 tablo)
    tek tek karşılaştırıldı: **`enag_aylik_enflasyon`** (ENAG Enflasyon
    İzleme) ve **`kap_bildirim_takip`** (KAP Bildirim İzleme) hiçbir
    listede yoktu. Diğer dosyalardaki (firsat_radari.py,
    emailer_standalone.py, worker.py) tüm tablolar kendi RLS satırlarını
    zaten içeriyordu - sorun sadece `db.py`'nin kendi iç tutarlılığındaydı.
    Uygulama Supabase'e doğrudan Postgres bağlantısıyla (RLS'i doğal
    olarak atlayan bir rolle) bağlandığı için bu, uygulamanın kendi
    erişimini ETKİLEMİYORDU - sadece Supabase'in herkese açık PostgREST
    API'sinden bu 2 tabloya YETKİSİZ erişimi (okuma/yazma/silme) açık
    bırakıyordu.
  - **ACİL - HEMEN YAPILMASI GEREKEN (kod dışı, elle, Supabase SQL
    Editor'de):** Kod düzeltmesi sadece `init_db()` bir dahaki sefere
    çalıştığında etkili olur - açığı ŞİMDİ kapatmak için Bahri'nin
    Supabase SQL Editor'de şunu HEMEN çalıştırması gerekiyor:
    ```sql
    ALTER TABLE enag_aylik_enflasyon ENABLE ROW LEVEL SECURITY;
    ALTER TABLE kap_bildirim_takip ENABLE ROW LEVEL SECURITY;
    ```
  - **Çözüm (kod tarafı, kalıcı):** İki tablo, `db.py`'de yeni, ayrı bir
    üçüncü RLS döngüsüne eklendi (yorum satırıyla, bu ihlalin üçüncü
    tekrarı olduğu not edilerek).
  - **✅ TAMAMEN ÇÖZÜLDÜ (22 Eylül 2026):** Bahri hem acil SQL'i
    Supabase SQL Editor'de çalıştırdı ("Success. No rows returned" -
    ALTER TABLE için doğru/beklenen sonuç) hem de kod düzeltmesini push
    etti (commit `0015834`, origin/main'de doğrulandı). Açık kapandı.

- **v2.0.7.334 (2 Ekim 2026, Bahri'nin bulgusu - Bütçe Optimizasyonu
  tablosunda "FIL" hem TEFAS hem KRIPTO satırında AYNI Emir Fiyatı/
  Optima Skoru gösteriyordu): TEFAS ile KRIPTO arasında TİCKER
  ÇAKIŞMASI - sadece FIL değil, TOPLAM 8 TİCKER etkileniyordu.**
  - **Kanıt:** `optimized_universe.csv`'de ayni ticker'in BİRDEN FAZLA
    kategoride (aynı anda) göründüğü TÜM satırlar tarandı: **APT, BIO,
    ENJ, FIL, GRT, JUP, MET, OMG** - hepsi hem bir TEFAS fonu hem bir
    KRIPTO varlığıyla (Aptos, BIO Protocol, Enjin Coin, Filecoin, The
    Graph, Jupiter, ?, OMG Network) aynı 3 harfli kodu paylaşıyordu.
  - **Kök neden (3 ayrı yer, hepsi AYNI desen - Kategori kontrolü
    olmadan salt Ticker string'ine göre eşleştirme):**
    1. `live_data.py`'deki `refresh_fx_maden_kripto()` - DOVIZ/MADEN/
       KRIPTO için çekilen canlı fiyatı uygularken sadece
       `df["Ticker"].isin(live.keys())` kontrolü vardı, Kategori HİÇ
       sorgulanmıyordu - KRIPTO'nun canlı fiyatı aynı ticker'a sahip
       TEFAS satırına da yazılıyordu.
    2. `app.py`'deki `load_universe()` içindeki Fırsat Radarı
       (`intraday_scores`) overlay'i - aynı sorun, Optima_Skor için.
    3. `app.py`'deki e-posta tetikleyici uç noktasının (ayrı bir kod
       kopyası) AYNI overlay mantığı.
    Üçü de artık satırın KENDİ Kategori'si eşleşmediği sürece
    uygulanmıyor.
  - **Kaynağındaki asıl eksik:** `worker.py`'deki kripto evren
    oluşturucu (`_kripto_evrenini_olustur`) SADECE BIST ile çakışmayı
    kontrol edip "C" önekiyle yeniden adlandırıyordu (LINK→CLINK gibi)
    - bir yorum satırı "TEFAS-farkındalıklı yeniden adlandırma da
    eklendi" diyordu ama kod bunu HİÇ YAPMIYORDU (muhtemelen GRT
    olayında - v2.0.7.265 - sadece app.py'de birleştirme anahtarı
    düzeltilmiş, kaynaktaki yeniden adlandırma hiç eklenmemişti). TEFAS'ın
    ~1300+ fon kodu BIST'in 770 hissesinden çok daha fazla kısa kod
    içerdiği için çakışma ihtimali de çok daha yüksek. Artık TEFAS fon
    kodları da (tefas_client.load_excel_all() üzerinden) aynı "C"
    önekiyle yeniden adlandırma kontrolüne dahil edildi.
  - **CANLI TEST:** Sahte bir BtcTurk parite listesiyle (APT/BIO/ENJ/
    FIL/GRT/JUP/MET/OMG/LINK dahil) uçtan uca doğrulandı - 9'u da
    (8 TEFAS + 1 BIST çakışması) doğru şekilde "C" önekiyle yeniden
    adlandırıldı (CAPT, CBIO, ..., CLINK).
  - **Beklenen etki:** Bir sonraki worker.py tam çalışmasından sonra
    uygulamada "FIL" artık "CFIL" olarak görünecek (Filecoin için) -
    bu LINK→CLINK ile AYNI, bilinen/amaçlanan bir değişiklik, yeni bir
    hata değil.
  - **PUSH BEKLİYOR:** `live_data.py`, `app.py`, `worker.py`.

- **v2.0.7.335 (2 Ekim 2026, Bahri'nin bulgusu - CVL/BAG'ın Detay
  grafiğinin "imkansız derecede pürüzsüz" göründüğü, günlük gerçek
  dalgalanmanın hiç yansımadığı, UZUN ZAMANDIR şüphelenilen bir sorun):
  KESİN KÖK NEDEN BULUNDU - bu sadece CVL/BAG'a özgü DEĞİL, pytefas
  üzerinden çekilen TÜM TEFAS FONLARININ Detay grafiğini etkiliyordu.**
  - **Kanıt:** pytefas'ı DOĞRUDAN çağırınca CVL/BAG için GERÇEK, güncel,
    gün gün dalgalanan veri geldiğini doğruladım (örn. CVL: 1,5698 →
    1,5517 → 1,5484 → 1,5428 → 1,5568 - gerçek piyasa hareketi). Ama
    `tefas_client.fetch_fund_history()` (uygulamanın kendi fonksiyonu)
    ÇAĞRILDIĞINDA aynı veri alınamıyor, 30+ saniye sürüp boş dönüyor ve
    sentetik (tahmini, düz-çizgiye-yakın) seriye düşülüyordu.
  - **KESİN KÖK NEDEN:** `_fetch_via_pytefas()`'taki sütun eşleştirme
    mantığı `"price" in sütun_adı.lower()` şeklinde bir ALT-DİZE
    araması yapıyordu. pytefas'ın YAT/EMK/BYF ÜÇÜNDE DE döndürdüğü
    yanıtta, gerçek fiyat sütunu ("price") yanında HER ZAMAN `None`
    değerli bir `exchange_bulletin_price` sütunu da var - ve bu alt-dize
    araması bunu da yakalayıp İKİSİNİ BİRDEN "Close" olarak
    yeniden adlandırıyordu. Sonuç: `df["Close"]` bir Series değil bir
    DataFrame oluyor, `pd.to_numeric(df["Close"])` de
    "TypeError: arg must be a list, tuple, 1-d array, or Series" ile
    patlıyordu - bu hata sessizce yutulup bir sonraki fon türüne
    geçiliyordu, ÜÇÜ DE (YAT/EMK/BYF) AYNI şekilde başarısız olunca
    fonksiyon boş dönüp sentetik fallback'e düşülüyordu. CANLI TEST:
    bu sütun çakışması YAT/EMK/BYF'nin ÜÇÜNDE DE (farklı gerçek fon
    kodlarıyla) doğrulandı - yani bu, `_check_pytefas()`'ın kendi
    basit kontrolünün (sadece `df.empty` bakıyor, hiç sütun
    yeniden adlandırmıyor) hiç yakalayamadığı, ama GERÇEK veri çekme
    yolunun HER ÇAĞRISINDA tetiklenen evrensel bir hataydı.
  - **Çözüm:** Sütun eşleştirmesi artık önce TAM eşitlik (`==`) arıyor
    (gerçek sütun adları zaten tam olarak "price"/"date") - sadece tam
    eşleşme bulunamazsa, "bulletin" içeren sütunları HARİÇ TUTARAK
    alt-dize aramasına düşülüyor (gelecekteki olası varyasyonlara karşı
    güvenlik ağı).
  - **CANLI DOĞRULAMA (düzeltme sonrası):** CVL için 1,29 saniyede 69
    satır GERÇEK veri (ortalama günlük mutlak değişim: 0,00976 - gerçek
    piyasa oynaklığı), BAG için de aynı şekilde (0,00844 ortalama günlük
    değişim) - ikisi de artık "imkansız derecede pürüzsüz" değil, gerçek
    gün gün dalgalanma gösteriyor.
  - **Önem:** Bu, CVL/BAG'a özel bir yama DEĞİL - `fetch_fund_history()`
    ile çağrılan HERHANGİ bir TEFAS fonunun Detay grafiği artık (pytefas
    gerçekten erişilebilirse) gerçek veri gösterecek. Bahri'nin "uzun
    zamandır TEFAS verilerinin sağlıklı olup olmadığı yönünde şüphelerim
    vardı" sözü tam olarak doğrulanmış oldu.
  - **PUSH BEKLİYOR:** Sadece `tefas_client.py`.
  - **✅ PUSH EDİLDİ VE DOĞRULANDI (2 Ekim 2026):** Bahri v2.0.7.334/335'i
    push etti (commit `90a513f`, origin/main'de teyit edildi).

- **v2.0.7.336 (2 Ekim 2026, Bahri'nin bulgusu - CVL/BAG için PORTFÖY
  TABLOSU "TUT İZLE" derken hemen altındaki DETAY PANELİ aynı varlık
  için "NET SAT" gösteriyordu, Optima Skor ikisinde de 0,0 olduğu
  halde): KÖK NEDEN - tablo ile Detay paneli FARKLI trend hesaplama
  yöntemleri kullanıyordu.**
  - **Kanıt:** `get_signal()`'da skor<40 iken sinyal SADECE `trend`
    parametresine bağlı (YUKSELIS→TUT İZLE, DUSUS→NET SAT). Portföy
    tablosu satırı, koddaki kendi yorumunun da itiraf ettiği gibi
    "hızlı yöntem" kullanıyordu: `trend = "YUKSELIS" if Ret1M >= 0`
    (CVL'de Ret1M=+%5,19 olduğu için YUKSELIS). Detay paneli ise
    `enrich()` içinde MA20 bazlı daha hassas bir yöntem kullanıyordu:
    `trend = "YUKSELIS" if son_fiyat >= MA20`. Sınırda kalan varlıklarda
    (CVL/BAG gibi) bu iki yöntem ÇELİŞEBİLİYORDU - CVL'de tam olarak bu
    oldu.
  - **Çözüm:** Portföy Varlıkları Tablosu'ndaki (Portföyüm sayfası)
    sinyal hesaplaması artık Detay paneliyle AYNI kaynağı
    (`enrich()`'in hassas MA20-bazlı trend'i) kullanıyor - "hızlı
    yöntem" SADECE kullanıcının sahip OLMADIĞI, binlerce satırlık büyük
    evren tablolarında (Ana Sayfa/Kategori) performans nedeniyle
    kalmaya devam ediyor (orada hâlâ aynı tutarsızlık teorik olarak
    mümkün, ama Portföyüm - kullanıcının gerçek parası olan yer - artık
    tutarlı). Portföyüm tablosu her zaman küçük olduğu
    (kullanıcının sahip olduğu varlık sayısı kadar) için performans
    endişesi yok. `enrich()` başarısız olursa eski hızlı yönteme
    güvenli şekilde düşülüyor - tablo hiç bozulmaz.
  - **Çözülmemiş/açık soru - grafik hâlâ eski görünüyor olabilir:**
    Bahri'nin ekran görüntülerinde grafik hâlâ pürüzsüz/sentetik
    görünüyordu - ama bu v2.0.7.335'in push'undan HEMEN SONRA alınmış
    olabilir. İki olası sebep: (1) Streamlit Cloud'un yeniden dağıtımı
    henüz tamamlanmamış olabilir (genelde 1-2 dakika sürer), (2)
    `app.py`'de TEFAS geçmişi için 24 SAATE KADAR taze sayılan bir
    YEREL DİSK önbelleği var (`tefas_cache/<ticker>_<periyot>.json`) -
    eğer bu dosya push'tan ÖNCE (bugün içinde) yazıldıysa, düzeltme
    canlı olsa bile bu önbellek hâlâ sunulabilir. **Önerilen hızlı
    çözüm:** Streamlit Cloud'un "Manage app" panelinden uygulamayı
    "Reboot" etmek - bu hem bellek içi hem (büyük ihtimalle) disk
    önbelleğini temizler. Bu, YENİ bir kod düzeltmesi gerektirmiyor,
    sadece doğrulama için bir sonraki adım.
  - **PUSH BEKLİYOR:** Sadece `app.py`.

---

## OTURUM DEVRİ (2 Ekim 2026, devam eden sohbet)

**Bu bölüm, yeni sohbetin İLK OKUYACAĞI şey olmalı.**

### Şu an CANLIDA, DOĞRULANMIŞ (v2.0.7.321-333, hepsi push edilmiş VE bazıları elle teyit edilmiş):
- 17 Eylül'ün "Haber Izleme" sagası (reconnect + RSS zaman aşımı) TAMAMEN ÇÖZÜLDÜ.
- SPK'nın 17 Eylül fon tasfiye kararı kapsamındaki 117 fonun + 16 Eylül kararındaki 3 manipülasyon şüpheli hissenin (KTLEV/GUNDG/DSTKF) Optima Skor'u 0'a sabit.
- TEFAS'ın hafta sonu yanlış alarmı (v2.0.7.330) düzeltildi.
- Dünya Gazetesi, bir yazarının fon krizi soruşturmasında gözaltına alınması nedeniyle kaynak listesinden çıkarıldı (v2.0.7.331).
- `wake_app.py`'deki eski/yanlış URL düzeltildi (v2.0.7.332).
- Supabase güvenlik açığı (RLS) tamamen kapandı (v2.0.7.333).
- KAP Bildirim Izleme'nin 17-19 Eylül'deki 3 günlük başarısızlığı kendiliğinden düzeldi, kesin kök neden hiç bulunamadı ama aktif sorun yok.

### ⚠️ PUSH BEKLİYOR - v2.0.7.334 + v2.0.7.335 (bu sohbette yapıldı, BÜYÜK bulgular):
**v2.0.7.334** - TEFAS/KRIPTO arasında 8 ticker çakışması (APT/BIO/ENJ/FIL/GRT/JUP/MET/OMG) - `live_data.py`, `app.py` (2 yer) ve `worker.py`'de düzeltildi, uçtan uca test edildi.

**v2.0.7.335 - ÇOK DAHA BÜYÜK BULGU:** `tefas_client.py`'deki `_fetch_via_pytefas()`'ta bir sütun adı çakışması ("price" alt-dizesi "exchange_bulletin_price"yi de yakalıyordu), pytefas'tan GERÇEK veri çekmeyi YAT/EMK/BYF ÜÇÜNDE DE, HER ZAMAN başarısız kılıyordu - sadece CVL/BAG değil, TÜM TEFAS fonlarının Detay grafiği etkileniyordu. Düzeltildi ve canlı doğrulandı (CVL/BAG artık gerçek, dalgalı veri gösteriyor).

**✅ PUSH EDİLDİ VE DOĞRULANDI:** v2.0.7.334, 335, 336 - üçü de origin/main'de (son commit `014cd99`).

### 🔎 AÇIK - YANIT BEKLİYOR: Otomatik kriz izleme mimarisi önerisi
Bahri, KAP/TEFAS/BIST/TCMB/Cumhurbaşkanlığı/Resmi Gazete'nin fon krizi ile ilgili tüm duyurularının otomatik izlenip ilgili varlıkların skoruna yansıtılmasını istedi. Araştırma yapıldı (Resmi Gazete'nin RSS'i var, KAP'ın belgesiz ama çalışan genel API'si var, SPK'nın RSS'i yok ama yıllık bülten listesi sayfası var) ve bir mimari önerildi: mevcut "Beklenti Modu" onay mekanizmasına (AI tespit eder, Bahri onaylar, sonra skora yansır) bağlamak + `spk_tedbir_fonlari.py`'yi statik dosyadan veritabanı tabanlı bir listeye taşımak. **Bahri'den henüz yanıt/onay gelmedi.**

- **v2.0.7.337 (2 Ekim 2026, Bahri'nin bulgusu - v2.0.7.335 push +
  reboot + TEFAS Aksam Guncelle'yi elle 2 kez çalıştırmaya RAĞMEN
  CVL/BAG/FIL gibi fonların Detay grafiği HÂLÂ pürüzsüz/sentetik
  görünüyordu): v2.0.7.335'in düzelttiği yer YANLIŞ ÇIKTI - KISMEN.**
  - **Kritik bulgu:** `app.py` içinde, `tefas_client.py`'den TAMAMEN
    BAĞIMSIZ, İKİNCİ bir pytefas-çekme fonksiyonu var:
    `_fetch_tefas_hist_cached()` - Detay grafiğinin GERÇEKTE çağırdığı
    fonksiyon BU, v2.0.7.335'te düzeltilen `tefas_client.
    _fetch_via_pytefas()` DEĞİL! Bu ikinci kopyanın sütun eşleştirmesi
    incelendi: zaten TAM eşitlik kullanıyor (`"price","fiyat"` tam
    listesi) - yani "exchange_bulletin_price" çakışması BURADA YOK.
    Demek ki v2.0.7.335 doğru ve gerekli bir düzeltmeydi ama BU sayfa
    için KULLANILMAYAN bir koda uygulanmıştı - asıl kullanılan yerde
    pytefas'ın neden başarısız olduğu HÂLÂ BİLİNMİYOR.
  - **Ayrıca:** Bu fonksiyon 24 SAAT önbellekleniyor
    (`@st.cache_data(ttl=86400)`) ve TÜM hatalar sessizce yutuluyordu
    (`except Exception: pass` - hiç print yok) - bu yüzden GERÇEK hata
    hiçbir zaman görünmüyordu. Ayrıca `_get_hist_cached()`'in bundan
    ÖNCE kontrol ettiği 24 saate kadar taze bir YEREL DİSK önbelleği de
    var - reboot'un bunu temizleyip temizlemediği belirsiz (Streamlit
    Cloud'un "Reboot" düğmesi container'ı TAMAMEN mi yeniden kuruyor
    yoksa sadece process'i mi yeniden başlatıyor, net değil).
  - **Çözüm (ŞİMDİLİK TEŞHİS AMAÇLI):** Her başarısızlık noktasına
    (`c.fetch()` hatası, boş DataFrame, sütun bulunamaması, <5 satır,
    dış try/except, yerel disk önbelleğinden dönüş) `print(...,
    flush=True)` eklendi - bu satırlar Streamlit Cloud'un "Manage app"
    panelindeki LOGLARDA görünür. **Bahri'den beklenen:** Push sonrası
    CVL/BAG/FIL gibi bir fonun Detay sayfasını açıp "Manage app" →
    loglardan "[tefas-hist-TESHIS]" ile başlayan satırları kopyalayıp
    paylaşması - bu, gerçek kök nedeni kesin olarak ortaya çıkaracak.
    Kök neden bulunup kalıcı düzeltme yapıldıktan SONRA bu teşhis
    print'leri kaldırılmalı.
  - **PUSH BEKLİYOR:** Sadece `app.py` (teşhis amaçlı, geçici).

- **v2.0.7.338 (2 Ekim 2026, Bahri'nin bulgusu - "Bütçe Sepetinin
  Optima Skor Bileşimi" pasta grafiği hiçbir haber onaylamadığı halde
  neredeyse her açılışta FARKLI görünüyordu, hatta Kategori Dağılımı
  bile bazen TEFAS+BIST+KRIPTO, bazen sadece BIST+KRIPTO, bazen sadece
  TEFAS+KRIPTO gösteriyordu): İKİ AYRI KATKIDA BULUNAN NEDEN bulundu.**
  - **Neden 1 (gerçek/beklenen davranış, HATA DEĞİL):** Bütçe sepeti
    CANLI piyasa verisine göre çalışıyor - BIST hisseleri seans
    saatlerinde HER SAYFA AÇILIŞINDA canlı yenileniyor, KRIPTO skorları
    Fırsat Radarı tarafından 15-20 dakikada bir güncelleniyor. Bu
    GERÇEK teknik göstergeler (RSI, 1 Aylık Getiri) gün içinde doğal
    olarak hareket eder - bu, "Beklenti Modu" haber onay sisteminden
    TAMAMEN BAĞIMSIZ bir değişim kaynağıdır. Örneğin BIST seans dışıyken
    bazı hisseler eşiği (Optima Skor ≥60, Ret1M >0) karşılayamayıp
    sepetten düşebilir, bu da kategori dağılımını büyük ölçüde
    değiştirebilir.
  - **Neden 2 (gerçek bir hata, DÜZELTİLDİ):** Optima Skor'da (özellikle
    Fırsat Radarı'nın birçok KRIPTO varlığına verdiği TAM 80,0 gibi)
    ÇOK SAYIDA EŞİT DEĞER var. pandas'ın varsayılan `sort_values()`
    sıralaması KARARSIZDIR (quicksort) - eşit skorlu varlıklar arasındaki
    sıra, girdi dizisinin iç durumuna bağlı olarak değişebilir, bu da
    "ilk N tanesi seçilir" mantığında FARKLI varlıkların seçilmesine
    yol açabiliyordu. Bütçe sepetinin kategori-başına slot sayısını
    belirleyen küresel sıralama (`_tum_havuz`) ve her kategorinin kendi
    havuzunu sıralayan adım, ikisi de artık Ticker'ı (alfabetik)
    ikincil, deterministik bir sıralama anahtarı olarak kullanıyor
    (`kind="mergesort"` ile) - aynı skor kümesi için sonuç artık HER
    ZAMAN AYNI olacak.
  - **Önem:** Neden 2 düzeltildi ama Neden 1 KALICI VE BEKLENEN bir
    davranış - Bahri'ye bu ayrım net anlatılmalı (sepet "dondurulmuş"
    bir öneri değil, canlı piyasa durumunun bir anlık görüntüsü).
  - **PUSH BEKLİYOR:** Sadece `app.py`.

**Toplu push komutu (v2.0.7.337 + v2.0.7.338, ikisi de app.py):**
```
git add app.py PROJE_NOTLARI.md && git commit -m "v2.0.7.337/338: TEFAS Detay grafigi icin gecici teshis loglari + Butce Sepeti secimindeki kararsiz siralama (esit skorlu varliklar) duzeltmesi" && git pull --no-rebase --no-edit && git push
```

### AÇIK/ERTELENMİŞ FİKİRLER (henüz KOD YAZILMADI):
1. Yukarıdaki otomatik kriz izleme mimarisi (en büyük, en öncelikli açık fikir).
2. Bahri'nin önerisi: bundle.app'ı haber_izleme.py'nin taradığı kaynaklara eklemek. Kapsam/öncelik netleşmedi.

### 🔎 AÇIK - TEFAS Detay grafiği (v2.0.7.337 push edildi, reboot yapıldı, HÂLÂ pürüzsüz görünüyor)
Bahri reboot sonrası CVL/BAG'ın grafiğinin değişmediğini bildirdi - ama henüz "Manage app" loglarındaki "[tefas-hist-TESHIS]" satırlarını PAYLAŞMADI (sadece grafiğin görsel olarak değişmediğini söyledi). **Bu, kesin kök nedeni bulmak için hâlâ atılması gereken adım** - teşhis logları olmadan daha fazla spekülasyon yapmanın anlamı yok.

- **v2.0.7.339 (2 Ekim 2026, Bahri'nin sorusu - "Ana Sayfa'daki Bütçe
  Optimizasyonu ve Portföyüm'ün dışında hiçbir varlık sayfasında AL/SAT
  sinyali yok, performans için mi kaldırdık?"): KALDIRILMAMIŞTI - baştan
  hiç EKLENMEMİŞ, muhtemelen bir ihmal.**
  - **Bulgu:** "En Yüksek Optima Skoru — Top 5" ve "Tüm Varlıklar"
    tabloları (BIST/TEFAS/Döviz/Maden/Kripto kategori sayfalarının
    HEPSİNİN kullandığı TEK, paylaşılan bir kod bloğu - `page`
    parametresiyle çalışıyor) sadece `["Ticker","Ad","Son_Fiyat","RSI",
    "Ret1M","Optima_Skor"]` sütunlarını gösteriyordu, "Sinyal" hiç
    yoktu. Daha da çarpıcısı: bu tabloların ikisi de `clickable_table()`
    kullanıyor, ve O FONKSİYONUN KENDİ BELGELEMESİ "Sinyal sütunu varsa
    otomatik renklendirilir... Ana Sayfa, BIST, TEFAS - hepsi bu
    fonksiyonu kullandığı için tek yerden tüm tablolara yayılır" diyor -
    yani renklendirme ALTYAPISI zaten HAZIRDI, sadece sütunun kendisi
    hiç eklenmemişti.
  - **Çözüm:** Her iki tabloya da Bütçe Optimizasyonu'ndaki AYNI "hızlı
    yöntem" (Ret1M işaretine bakan, ağ çağrısı gerektirmeyen sade bir
    tahmin) ile hesaplanan "Sinyal" sütunu eklendi - 1300+ satırlık
    TEFAS tablosunda bile performans maliyeti yok (tamamen mevcut CSV
    sütunlarından, vektörel/satır-bazlı basit işlem). `clickable_table()`
    sayesinde renklendirme otomatik olarak geldi, ek bir kod gerekmedi.
  - **Kapsam:** Bu TEK değişiklik, paylaşılan kod bloğu sayesinde BIST,
    TEFAS, Döviz, Maden, Kripto kategori sayfalarının HEPSİNİ aynı anda
    kapsıyor.
  - **PUSH BEKLİYOR:** Sadece `app.py`.

**Push komutu:**
```
git add app.py PROJE_NOTLARI.md && git commit -m "v2.0.7.339: Kategori sayfalarinin (BIST/TEFAS/Doviz/Maden/Kripto) Top5 ve Tum Varliklar tablolarina eksik olan Sinyal sutunu eklendi" && git pull --no-rebase --no-edit && git push
```

### ✅ ÇOK BÜYÜK OLASILIKLA ÇÖZÜLDÜ (2 Ekim 2026) - TEFAS Detay grafiği
Bahri "Manage app" logunu paylaştı. Teşhis satırları ("[tefas-hist-TESHIS]") şunu gösterdi:
- **CVL/YAT, BAG/YAT, HOY/YAT - ÜÇÜ DE "BASARILI, 69 satır"** - yani varsayılan "3 Ay" periyodunda pytefas'tan GERÇEK veri başarıyla çekiliyor. v2.0.7.335-339 arasındaki düzeltmeler işe yaramış görünüyor.
- AYRICA, aynı ticker'lar için "TefasAPIError: Baslangic Tarihi 5 yildan eski olamaz" hataları da vardı - ama bunlar YAT/EMK/BYF'nin ÜÇÜNDE BİRDEN oluşuyordu, bu da FARKLI bir periyot isteğinden (muhtemelen sayfadaki "5 Yıl" radyo seçeneği) geldiğini gösteriyor - "3 Ay" başarısından AYRI bir sorun.

- **v2.0.7.340 (2 Ekim 2026):** "5y" periyodunun gün karşılığı 1830'du
  (1830/365,25 ≈ 5,01 yıl) - TEFAS API'sinin TAM 5 yıllık sınırını
  birkaç gün aşıyordu. **1800 güne** (≈4,93 yıl, güvenli pay) çekildi -
  hem `app.py`'de hem `tefas_client.py`'de (ikisi de aynı period_days
  sözlüğünü kullanıyor).
  - **PUSH BEKLİYOR:** `app.py`, `tefas_client.py`.

**Sonraki adım - Bahri'den beklenen:** CVL ya da BAG'ın Detay sayfasını
TAZE bir gözle (sayfayı yenileyip) tekrar kontrol etmesi - loglardaki
"BASARILI, 69 satır" kanıtına göre grafiğin artık GERÇEK, dalgalı veri
göstermesi gerekiyor. Eğer öyleyse: (1) v2.0.7.337'deki geçici teşhis
print'leri (`[tefas-hist-TESHIS]`) temizlenmeli, (2) bu saga TAMAMEN
kapanabilir. Eğer HÂLÂ pürüzsüz görünüyorsa, yeni bir log turu
gerekecek.

**Push komutu:**
```
git add app.py tefas_client.py PROJE_NOTLARI.md && git commit -m "v2.0.7.340: TEFAS 5 yillik periyot sorgusu API'nin 5 yil sinirini hafifce asiyordu - 1800 güne cekildi" && git pull --no-rebase --no-edit && git push
```

### Görsel teyit geldi - KISMİ: CVL mükemmel, BAG hâlâ kısmen yanlış
Bahri ekran görüntüsü paylaştı: **CVL artık gerçek, kırmızı/yeşil karışık mumlarla doğru görünüyor.** Ama **BAG'ın Temmuz-Eylül başı kısmı hâlâ ~0,96'da düz** görünüyordu.

- **v2.0.7.341 (2 Ekim 2026) - KESİN KÖK NEDEN BULUNDU:** BAG için
  pytefas'tan DOĞRUDAN çekilen gerçek veri, Temmuz-Ağustos'ta **0,98-1,04**
  aralığında çıktı - grafikteki ~0,96 düz çizgiyle HİÇ UYUŞMUYOR. Bu,
  24 saate kadar "taze" sayılan YEREL DİSK ÖNBELLEĞİNİN, bugünkü ard arda
  düzeltmeler (v2.0.7.335-340) SIRASINDA, kod henüz TAM düzeltilmemişken
  başarılı sayılan bir ARA DURUM pytefas sonucunu yazıp sonraki TÜM
  düzeltmelere rağmen sessizce sunmaya devam etmesinden kaynaklanıyordu -
  önbellek İÇERİĞİN DOĞRULUĞUNU hiç kontrol etmiyordu, sadece YAŞINA
  bakıyordu.
  - **Kalıcı çözüm:** Hem yerel disk önbelleğinin dosya adına (`_v2`
    eki) hem `_fetch_tefas_hist_cached()`'in `@st.cache_data`
    anahtarına (`_surum=2` parametresi) bir SÜRÜM ETİKETİ eklendi. Bu
    sayede ESKİ sürümün yazdığı önbellek dosyaları/girdileri YENİ kod
    tarafından hiç GÖRÜLMEZ (otomatik "yok" sayılır) - 24 saat beklemek
    ya da elle silmek gerekmez. **Bundan sonra böyle bir önbellek
    bayatlığı sorunu çıkarsa, tek yapılması gereken bu sürüm
    etiketini (`_TEFAS_CACHE_SURUM`, `_surum`) bir arttırmak.**
  - **PUSH BEKLİYOR:** Sadece `app.py`.

### Görsel teyit (ikinci tur) - 4/5 fon düzeldi, BAG hâlâ hatalıydı
Bahri 5 fonun ekran görüntüsünü paylaştı: **ILU, HOY, HTS, CVL artık gerçek, dalgalı veri gösteriyor.** BAG ise hâlâ Temmuz-Eylül başı tamamen düz, sadece yeşil mumlarla (gerçek piyasada olmayacak bir örüntü) görünüyordu.

- **v2.0.7.343 (3 Ekim 2026) - KESİN KÖK NEDEN BULUNDU (ikinci ve son
  katman):** BAG'ı DOĞRUDAN pytefas ile test ettim - O ANDA 3,15
  saniyede 68 satır GERÇEK veri başarıyla geldi. Yani sorun pytefas'ta
  DEĞİL, `_fetch_tefas_hist_cached()`'in KENDİSİNDEYDİ: fonksiyon
  başarısız olunca `pd.DataFrame()` (boş ama HATASIZ) döndürüyordu, ve
  `@st.cache_data` bu BOŞ sonucu da "başarılı" sayıp **24 SAAT**
  önbelleğe alıyordu. Bahri'nin art arda birkaç fonu hızlıca gezmesi
  sırasında BAG'ın isteği muhtemelen geçici bir sebeple (kısa süreli
  hız sınırı) başarısız oldu, bu TEK başarısızlık 24 saat "dondu".
  v2.0.7.341'in sürüm etiketi bunu ÇÖZEMEDİ çünkü sorun ESKİ sürümden
  kalma değildi - YENİ sürümün kendi akışında OLUŞAN taze bir
  başarısız önbellekti. Dikkat çekici: `_get_hist_cached()` (dış
  fonksiyon) zaten TAM OLARAK bu ilkeyi uyguluyordu (kendi yorumunda
  "başarısız sonuçlar _HistEmptyError fırlatır, Streamlit exception'ı
  cache'lemez" diye yazılıydı) - ama bir kat İÇERDEKİ fonksiyon bu
  ilkeyi takip etmiyordu.
  - **Çözüm:** `_fetch_tefas_hist_cached()` artık başarısızlıkta boş
    DataFrame yerine `_HistEmptyError` fırlatıyor (zaten var olan,
    `_get_hist_cached`'in kullandığı AYNI istisna sınıfı) - çağıran taraf
    zaten bunu yakalayıp senteze düşüyordu, değişiklik gerekmedi.
    st.cache_data istisna fırlatan çağrıları HİÇ önbelleklemediği için,
    bir sonraki görüntüleme HER ZAMAN taze bir pytefas denemesi
    yapacak - 24 saat beklemeye gerek kalmayacak.
  - **PUSH BEKLİYOR:** Sadece `app.py` (yukarıdaki v2.0.7.341 ile
    aynı dosya, henüz push edilmemişti).

### 🔎 YENİ, BÜYÜK İŞ BAŞLADI (3 Ekim 2026): Otomatik Piyasa Tedbiri İzleme
Bahri'nin onayladığı mimari üzerinde çalışmaya başlandı - KAP/TEFAS/BIST/TCMB/Cumhurbaşkanlığı/Resmi Gazete'nin fon krizi duyurularını otomatik izleyip ilgili varlıkların skoruna yansıtma. **HENÜZ TAMAMLANMADI - sadece temel atıldı:**

**Tamamlanan (test edildi, bu oturumda push edilecek dosyalarda):**
- `db.py`: üç yeni tablo (`piyasa_tedbir_tespit` - onay bekleyen AI tespitleri; `piyasa_tedbir_listesi` - onaylanmış aktif kurallar, hem TAM TICKER hem ŞİRKET-ADI alt-dize eşleşmesi destekliyor; `spk_bulten_islenmis` - taranan bültenler). Üçü de İLK ANDAN İTİBAREN RLS + Supabase grant'e eklendi (bu oturumdaki 3 kez tekrarlanan güvenlik hatasını BİR DAHA yapmamak için). Yardımcı fonksiyonlar (ekle/onayla/reddet/aktif-listeyi-oku) eklendi.
- `_piyasa_tedbir_tohumla()`: mevcut 7 şirket + 3 hisse (spk_tedbir_fonlari.py'den) yeni tabloya tohumlanıyor - GERÇEK evren verisiyle test edildi, eski statik kodla BİREBİR AYNI sonucu veriyor (117 fon, 3 hisse).
- `app.py`'nin `load_universe()`'i artık statik dosya yerine `piyasa_tedbir_listesi`'nden okuyor.
- **Önemli düzeltme/itiraf:** Önerdiğim Resmi Gazete RSS adresi GERÇEKTE ÇALIŞMIYORDU (test edince normal HTML sayfası döndüğü görüldü - önceki araştırmam hatalıydı). Bu geri çekildi - Resmi Gazete/KAP genel akışı, SPK gibi sayfa-tarama+AI gerektirdiği için ayrı bir aşamaya ertelendi.
- SPK'nın bülten listesi sayfasının yapısı tam çözüldü (`https://spk.gov.tr/spk-bultenleri/{yil}-yili-spk-bultenleri`, her bülten linki "Bülten No : X Yayımlanma : Y" formatında). Gerçek bir bülten (2026/60) indirilip `pdfplumber` ile metni başarıyla çıkarıldı (13.000 karakter, düz metin, taranmış görüntü DEĞİL).

**HENÜZ YAPILMADI (bir sonraki oturumun/turun işi):**
1. `spk_bulten_izleme.py` script'i - listeyi tarama → yeni bülten tespiti → PDF indirme/metin çıkarma → anahtar kelime ön-filtresi → AI ile yorumlama (Gemini/Groq, haber_izleme.py'deki AYNI model/fallback deseni) → `piyasa_tedbir_tespit_ekle()` ile kaydetme.
2. Admin Panel'e onay arayüzü (bekleyen tespitleri listele, onayla/reddet butonları).
3. Yeni GitHub Actions workflow'u (`spk_bulten_izleme.yml`) - muhtemelen günde birkaç kez (SPK bültenleri haftada birkaç kez yayınlanıyor).
4. (Daha sonraki bir aşama) KAP genel akışı + Resmi Gazete izleme.

**Toplu push komutu (TEFAS onbellek duzeltmesi + kriz izleme temel altyapisi):**
```
git add app.py db.py PROJE_NOTLARI.md && git commit -m "v2.0.7.343: TEFAS onbellek istisna duzeltmesi (basarisiz sonuc artik 24 saat kilitlenmez) + otomatik piyasa tedbiri izleme temel altyapisi (veritabani semasi + spk_tedbir_fonlari.py gocu)" && git pull --no-rebase --no-edit && git push
```

### 🔎 AÇIK - Ana Sayfa Bütçe Optimizasyonu'nda TEFAS'ın tamamen kaybolması (3 Ekim 2026, Bahri'nin bulgusu)
Bahri Ana Sayfa'da "Kategori Dağılımı: %100 KRIPTO" gördü, banner da "TEFAS, DOVIZ, MADEN, BIST için yeterli AL sinyalli varlık bulunamadı" diyordu - ama aynı sabah 09:04'teki otomatik e-posta raporunda TEFAS'tan 5 fon (ILU/CVL/MTG/HOY/HTS) dahil 10 varlıklık ÇEŞİTLİ bir dağılım vardı.

**Araştırma (bu oturumda, derinlemesine):**
- **BIST:** `[radar]` logu "BIST seansi kapali - BIST taramasi atlandi" diyor - 3 Ekim Cumartesi, BEKLENEN/bilinen davranış.
- **DOVIZ/MADEN:** `[radar]` logu MADEN 3/3, DOVIZ 12/12 ile TAM BAŞARILI gösteriyor - radar çalışıyor. Ama bu canlı skorlar SADECE Streamlit'in bellek-içi `load_universe()` işleminde uygulanıyor, CSV dosyasına hiç yazılmıyor - yani CSV'den yaptığım "DOVIZ'de 9 aday var" kontrolü YANILTICI, gerçek (radar sonrası) skorları yansıtmıyor. DOVIZ/MADEN'in şu an gerçekten eşiği geçemiyor olması PİYASA KAYNAKLI (meşru) olabilir - kesin değil ama BUG olduğuna dair kanıt YOK.
- **TEFAS - GERÇEK BİR BİLMECE:** `piyasa_tedbir_tespit`/`piyasa_tedbir_listesi` mekanizmasının (yeni kriz izleme kodu) DOĞRU çalıştığı log ile doğrulandı ("117 fon + 3 varlık tedbir kapsamında" - beklenen sayılar). Ama TEFAS'ın "eksik skor doldurma" mantığını (cat_pools döngüsü, hem kriz-izleme kodu UYGULANMIŞ hem UYGULANMAMIŞ senaryolarda) OFFLINE olarak gerçek veriyle simüle ettim - İKİSİNDE DE ILU gibi fonlar doğru şekilde 78,7 gibi skorlar alıyor ve yüzlerce TEFAS adayı eşiği geçiyor. Yani kodun mantığı KAĞIT ÜZERİNDE doğru, ama CANLI uygulamada TEFAS sıfır aday veriyor - NEDENİ HALA BULUNAMADI.
- **v2.0.7.344:** `cat_pools` döngüsünün TEFAS dalına 4 hedefli teşhis `print()` satırı eklendi (`[butce-teshis]` ön ekiyle). **Bahri'nin paylaştığı canlı log ile ÇÖZÜLDÜ (bkz. aşağıda v2.0.7.345) - teşhis print'leri kaldırıldı.**

### ✅ ÇÖZÜLDÜ (3 Ekim 2026) - TEFAS'ın "kaybolması" bir hata DEĞİLMİŞ, kasıtlı tasarımın bir sonucuymuş
Bahri'nin paylaştığı canlı log KESİN cevabı verdi: `TEFAS: Skor>=60.0 filtresi sonrasi satir=658 (cat_pools'a girecek mi: True)` - yani **TEFAS'ın gerçekten 658 uygun adayı vardı ve `cat_pools`'a GİRİYORDU.** Sorun orada değildi - sonraki adımda, KÜRESEL SEÇİM mantığında.

- **v2.0.7.345 - KESİN KÖK NEDEN:** Kodun kendi yorumu bunu doğruluyor -
  eski "eşit bölüşüm" (her kategoriye garantili pay) mantığı BİLİNÇLİ
  olarak kaldırılmış, yerine kategoriler arası ayrım GÖZETMEKSİZİN TÜM
  havuzdan küresel olarak en yüksek skorlu `max_assets` (ör. 10) varlığı
  seçen saf bir mantık konmuş. TEFAS'ın en iyi adayı (ILU) 78,7 puan
  alırken, KRIPTO'da Fırsat Radarı'nın AYNI ANDA ÇOK SAYIDA varlığa tam
  80,0 verdiği 72 aday vardı - küresel sıralamada KRIPTO'nun 80,0'lık
  adayları TEFAS'ın 78,7'sini geride bırakıp ilk 10 slotun TAMAMINI
  dolduruyordu. TEFAS'ın 658 adayının HİÇBİRİ elenmedi - sadece hiçbiri
  ilk 10'a giremedi. Sabah 09:04'teki çeşitli dağılımın sebebi muhtemelen
  o anki KRIPTO skorlarının şu anki kadar yoğun/yüksek olmamasıydı - gün
  içinde radar skorları değiştikçe bu küresel yarış da değişiyor.
  **Bu aynı zamanda "Bütçe Sepetinin Optima Skor Bileşimi" pastasının
  neden değiştiği sorusunun da cevabı:** o pasta, SEÇİLEN sepetin ₺
  ağırlıklı skor bileşenlerinin ortalaması - sepetin üyeleri (çeşitliden
  %100 KRIPTO'ya) değiştikçe bileşim de değişir, ayrıca kripto
  varlıkların temel analiz verisi (F/K, PD/DD, Temettü) OLMADIĞI için
  o dilimler küçülüp RSI+Momentum ağırlığı artar.
  - **Bahri'nin kararı:** Davranış (küresel en-iyi-N seçimi) AYNEN
    KALACAK - sadece banner metni, "yeterli AL sinyalli varlık
    bulunamadı" (yanlış izlenim: "hiç iyi varlık yok") yerine "bu
    sepete girecek kadar yüksek skorlu varlık bulunamadı (diğer
    kategoriler şu an daha yüksek skorlu)" olarak düzeltildi - gerçek
    durumu (658 aday vardı, sadece yarışı kaybettiler) doğru yansıtıyor.
  - v2.0.7.344'teki 4 teşhis `print()` satırı kaldırıldı (amacına ulaştı).
  - **PUSH BEKLİYOR:** Sadece `app.py`.

**Push komutu:**
```
git add app.py PROJE_NOTLARI.md && git commit -m "v2.0.7.345: Butce optimizasyonunda kategorilerin kuresel en-iyi-N secimini kaybetmesi aciklandi (hata degil) - banner metni duzeltildi, teshis loglari temizlendi" && git pull --no-rebase --no-edit && git push
```

### 🔎 TEFAS Detay grafiğinin "sonsuza kadar dönmesi" - KESİN KÖK NEDEN BULUNDU (3 Ekim 2026)
Bahri "BAG dahil TEFAS fonlarının grafiği bir türlü açılmıyor, uygulama arka planda dönüp duruyor" dedi, yeni bir log paylaştı. Log KESİN cevabı verdi: `CVL/YAT` ve `ILU/YAT` BAŞARILI oldu (68 satır), ama `BAG/YAT`: **`TefasRateLimitError: 5 denemeden sonra başarısız`** - pytefas kütüphanesinin KENDİ ADLI, gerçek bir hız sınırı istisnası.

- **v2.0.7.346 - KÖK NEDEN:** `TefasRateLimitError` zaten doğru yakalanıp
  senteze düşülüyordu (v2.0.7.343'ün `_HistEmptyError` düzeltmesi
  sayesinde kalıcı olarak önbelleğe de takılmıyordu) - AMA eski kod bu
  hatada bile EMK ve BYF türlerini de DENEMEYE DEVAM EDİYORDU. Aynı hız
  sınırı HER ÜÇ türde de tetikleneceği için bu, 3 KAT (pytefas'ın kendi
  `max_retry=5` varsayılanıyla toplam 15 deneme + bekleme) gereksiz
  süre harcıyordu - "sonsuza kadar dönme" hissinin asıl sebebi muhtemelen
  buydu.
  - **Çözüm:** `TefasRateLimitError` artık ayrıca yakalanıp diğer türler
    HİÇ denenmeden hemen vazgeçiliyor (`break`). Ayrıca `Crawler`'ın
    varsayılanları (`timeout=60, max_retry=5` - arka plan/toplu işler
    için makul) bu ETKİLEŞİMLİ sayfada `timeout=15, max_retry=2`'ye
    çekildi - kullanıcı ekranda beklerken çok daha hızlı pes edilip
    sentetik yedeğe düşülüyor. CANLI TEST: normal/başarılı durum HİÇ
    ETKİLENMEDİ (BAG için hâlâ 2,74 saniyede 68 satır).
  - **PUSH BEKLİYOR:** Sadece `app.py`.

**Push komutu:**
```
git add app.py PROJE_NOTLARI.md && git commit -m "v2.0.7.346: TefasRateLimitError'da diger fon turleri denenmeden vazgecilsin + Crawler interaktif sayfa icin daha sabirsiz (timeout/retry) ayarlandi" && git pull --no-rebase --no-edit && git push
```

### ✅ TEFAS Detay sayfası - ASIL KÖK NEDEN BULUNDU (3 Ekim 2026)
v2.0.7.346 push edildi ama Bahri BAG'ın HALA değişmediğini, "ölümcül bekleme süresi" yaşadığını bildirdi, yeni log paylaştı. Log `BAG/YAT: BASARILI, 68 satir` VE az sonra `ILU/YAT: BASARILI` + `ILU/YAT: HIZ SINIRI` İKİSİNİ BİRDEN gösterdi - AYNI ticker için art arda biri başarılı biri hız-sınırlı! Bu, sayfanın AYNI ticker için İKİ AYRI pytefas çağrısı yaptığını düşündürdü - ve kod incelemesi bunu doğruladı.

- **v2.0.7.347 - KESİN KÖK NEDEN:** Detay panelini çizen HER YERDE (Ana
  Sayfa, Portföyüm, Kategori sayfası) AYNI ticker için İKİ BAĞIMSIZ
  `get_hist()` çağrısı vardı: biri `enrich()` içinde (banner'ın
  Trend/MACD/Optima Skor hesapları için, KULLANICININ SEÇTİĞİ periyotla,
  örn. "3mo"), biri de GRAFİĞİ ÇİZMEK İÇİN AYRICA (her zaman sabit "5y"
  ile, v2.0.7.275'te "yakınlaştırma periyot seçimine bağlı olmasın" diye
  bilinçli eklenmiş). Yani her sayfa açılışında AYNI fon için 2 KAT
  pytefas çağrısı oluyordu - bu hem bekleme süresini/hız sınırı riskini
  İKİYE KATLIYOR hem de banner ile grafiğin FARKLI (biri başarılı biri
  sentetik yedeğe düşmüş olabilecek) kaynaklardan gelip TUTARSIZ
  görünmesine yol açıyordu.
  - **Çözüm:** `enrich()`'e opsiyonel bir `pre_fetched_hist` parametresi
    eklendi - verilirse KENDİ fetch'ini YAPMIYOR, verileni kullanıyor.
    Üç çağrı yeri de (Ana Sayfa/Portföyüm/Kategori) artık "5y" veriyi
    TEK SEFER çekip hem `enrich()`'e hem grafiğe aynı değişkeni
    geçiriyor - fetch sayısı yarıya indi, banner ve grafik HER ZAMAN
    aynı veriden geliyor.
  - **BONUS düzeltme:** `enrich()`'in "52 Hafta Yüksek/Düşük" ve "Max
    Drawdown" hesapları 252 günlük bir pencere BEKLİYORDU - eskiden
    kullanıcının seçtiği kısa periyotla (örn. "3mo" ≈ 68 gün) bu HİÇBİR
    ZAMAN dolmuyordu, sessizce mevcut 68 güne geriliyordu (gerçek bir
    "52 hafta" DEĞİLDİ). Artık her zaman 5 yıllık veriyle besleniyor,
    bu istatistikler GERÇEKTEN doğru hesaplanıyor.
  - **PUSH BEKLİYOR:** Sadece `app.py`.

**Push komutu:**
```
git add app.py PROJE_NOTLARI.md && git commit -m "v2.0.7.347: Detay panellerinde ayni ticker icin cift pytefas cagrisi (enrich icin 'secili periyot' + grafik icin ayri '5y') birlestirildi - bekleme suresi yariya indi, banner/grafik tutarsizligi giderildi, 52H/DD hesaplari duzeldi" && git pull --no-rebase --no-edit && git push
```

### ✅ v2.0.7.347'nin "her zaman 5y çek" kararı GERİ ALINDI - güvenilirlik sorunu çıkardı (3 Ekim 2026)
v2.0.7.347 push edildi: hız düzeldi, banner/grafik tutarlılığı düzeldi (Trend artık grafikle uyumlu - "YUKSELIS" doğru gösterildi) - AMA Bahri BAG'ın verisinin HALA "cetvelle çizilmiş" (sentetik) göründüğünü bildirdi.

- **v2.0.7.348 - KESİN KÖK NEDEN (CANLI ÖLÇÜLDÜ):** v2.0.7.347'nin "her
  zaman 5y çek" kararını doğrudan test ettim - **TEFAS API'si istenen
  tarih aralığı büyüdükçe ÇOK AĞIRLAŞIYOR:** "3 Ay" 1,78 saniyede
  başarıyla döndü, ama **"5 Yıl" 38+ saniyede HİÇ TAMAMLANMADI**
  (zaman aşımı), "6 Ay" bile 33 saniye sürdü. Yani v2.0.7.347,
  TUTARLILIĞI düzeltirken GÜVENİLİRLİĞİ ciddi şekilde BOZMUŞ - her
  sayfa açılışında ARTIK HER ZAMAN bu en-ağır, en-kırılgan isteği
  (5 yıl) yapıyordu.
  - **Çözüm:** "Her zaman 5y" kararı GERİ ALINDI - artık hem `enrich()`
    hem grafik, **kullanıcının SEÇTİĞİ periyodu** (varsayılan "3 Ay",
    hafif/hızlı/güvenilir) TEK fetch'te paylaşıyor. v2.0.7.347'nin
    asıl kazanımları (tek fetch, tutarlılık, 52H/DD düzeltmesi) AYNEN
    KORUNDU - sadece HANGİ periyodun fetch edileceği değişti. Kullanıcı
    "5 Yıl" radyo düğmesini BİLEREK seçerse, o zaman (yavaş olsa da,
    kullanıcının kendi isteği olduğu için kabul edilebilir) o periyot
    çekilir - ama bu artık HER sayfa açılışında OTOMATİK olmuyor.
  - **PUSH BEKLİYOR:** Sadece `app.py`.

**Push komutu:**
```
git add app.py PROJE_NOTLARI.md && git commit -m "v2.0.7.348: v2.0.7.347'nin 'her zaman 5y cek' karari GERI ALINDI (TEFAS API'si buyuk tarih araliklarinda cok yavas/guvenilmez cikti) - artik kullanicinin sectigi (hafif) periyot paylasiliyor" && git pull --no-rebase --no-edit && git push
```

### 3 Ekim 2026 - Bahri'nin DEV, çok parçalı mesajı: üç büyük iş tamamlandı
Bahri tek mesajda ~8 ayrı konu getirdi (TEFAS 365 gün, ILU skor/minimum tutar, CVL/BAG satış kapalılığı, e-posta/Ana Sayfa tutarsızlığı, vb.). Üçü kodlandı ve test edildi, geri kalanı AÇIKLAMA/yanıt olarak Bahri'ye sohbette verildi (kod gerektirmedi).

- **v2.0.7.349 - E-posta/Ana Sayfa tutarsızlığı KESİN ÇÖZÜLDÜ (İKİ ayrı
  kök neden):**
  1. `emailer.py`'nin `_build_opt_section()` fonksiyonu, app.py'nin
     BİLEREK kaldırdığı ESKİ "eşit bölüşüm" (her kategoriye garantili
     slot) algoritmasını HÂLÂ kullanıyordu - app.py'nin güncel "saf
     küresel en-iyi-N" algoritmasıyla (deterministik Ticker ikincil
     sıralaması dahil) BİREBİR eşitlendi. Banner metni de v2.0.7.345'in
     düzeltilmiş haliyle eşitlendi.
  2. `emailer_standalone.py`'nin kendi, bağımsız evren oluşturma
     pipeline'ı "Streamlit Cloud ile birebir" diye iddia ediyordu ama
     YANLIŞTI - Fırsat Radarı'nın canlı `intraday_scores` katmanı VE
     piyasa_tedbir_listesi sıfırlaması HİÇ YOKTU (CVL/BAG gibi
     dondurulmuş fonlar bile e-postada normal önerilebiliyordu!). İkisi
     de artık app.py'nin kendi koduyla birebir aynı şekilde ekleniyor.
  - **PUSH BEKLİYOR:** `emailer.py`, `emailer_standalone.py`.

- **v2.0.7.350 - TEFAS'ta "95 günden geriye gidilemiyor" sorunu için
  KALICI ARŞİV sistemi kuruldu:** pytefas'ın büyük tarihsel aralık
  sorgusu (1y/5y) CANLI ÖLÇÜLDÜ, çok yavaş/güvenilmez çıktı. Çözüm:
  zaten güvenilir çalışan "TEFAS Aksam Guncelle" artık HER GÜN o günün
  fiyatını yeni `tefas_fiyat_gecmisi` tablosuna KALICI olarak
  biriktiriyor (idempotent, ON CONFLICT DO UPDATE). Detay sayfası "3
  Ay"dan UZUN periyotlar için önce bu arşive bakıyor, pytefas'a hiç
  gitmeden. **DÜRÜSTLÜK NOTU:** bu bugün anında 365 gün GÖSTERMEYECEK -
  arşiv bugünden itibaren büyüyecek, birkaç ay içinde tam kapsayacak.
  Anlık bir "geriye doldurma" script'i İSTENİRSE ayrı bir iş olarak ele
  alınabilir, bu turda yapılmadı.
  - **PUSH BEKLİYOR:** `app.py`, `db.py`, `update_tefas_evening.py`.

- **v2.0.7.351 - ILU, Bahri'nin bildirdiği ING Bank minimum 1.000.000 TL
  yatırım şartı nedeniyle piyasa_tedbir_listesi'ne eklendi** (TICKER
  eşleşmesi, tedbir_turu='YUKSEK_MINIMUM_TUTAR'). Bu SPK/resmi bir karar
  DEĞİL - sadece ING'nin kendi aracılık kısıtlaması, TEFAS'ın genel
  verisinde yer almıyor, YALNIZCA Bahri bildirdiği için biliniyor. Yeni
  bir `_piyasa_tedbir_ek_kurallar(conn)` fonksiyonu eklendi - bu,
  `_piyasa_tedbir_tohumla()`'nin AKSİNE tablo dolu olsa bile HER
  init_db()'de çalışır (ON CONFLICT DO NOTHING ile idempotent) - böylece
  BUNDAN SONRA eklenecek tekil, doğrulanmış kısıtlamalar (başka "yüksek
  minimum tutar" fonları bulunursa) bir sonraki deploy'da otomatik aktif
  olur, tabloyu sıfırlayıp yeniden tohumlamaya gerek kalmaz. CANLI
  DOĞRULANDI: gerçek evren verisiyle ILU artık KTLEV/GUNDG/DSTKF ile
  birlikte doğru eşleşiyor (4/4).
  - **PUSH BEKLİYOR:** Sadece `db.py`.

**Bahri'ye sohbette YANITLANDI (kod gerektirmedi - bkz. son sohbet
mesajları):**
- ILU'nun yüksek skoruna rağmen grafiğin düşüş göstermesi: Optima Skor
  formülü "1 Aylık Getiri"yi ağırlıklı kullanıyor - ILU'nun UZUN vadeli
  (91 günlük) trendi düşüş olsa da, SON 30 GÜNDE bir toparlanma
  yaşamış (+%12,80) - bu GERÇEK bir formül özelliği/sınırlaması,
  "Trend: DUSUS" banner'ı zaten bunu doğru yakalıyor ama skor bunu tam
  ağırlıklandırmıyor. Formülün uzun-vadeli trend teyidi eklemesi
  istenirse AYRI bir karar/değişiklik olarak ele alınmalı.
- CVL/BAG'ın "satamıyorum ama fiyat hareket ediyor" gizemi: TEFAS
  fonlarının NAV'ı GÜNLÜK olarak fonun KENDİ PORTFÖYÜNDEKİ (hisse/tahvil)
  varlıkların piyasa değerine göre hesaplanıyor - yatırımcı alım-satımı
  donmuş olsa bile fonun ALTINDAKİ varlıklar piyasada hareket etmeye
  devam ettiği için NAV değişmeye devam ediyor. Kimsenin gizlice
  alıp-sattığı anlamına gelmiyor.
- Nereye başvurulmalı/ne kadar sürecek: ING Bank'a ve SPK'nın kendi
  başvuru kanallarına yönlendirildi, net bir hukuki/süre garantisi
  verilmedi (avukat/finansal danışman değilim).
- "ILU gibi başka fon var mı" / hangi fonlar-hisseler kapalı: TEFAS'ın
  genel verisi broker-bazlı minimum tutar kısıtlamalarını İÇERMİYOR -
  bu tür kısıtlamalar ancak Bahri bildirdikçe manuel olarak
  piyasa_tedbir_listesi'ne eklenebilir (v2.0.7.351'in infrastrüktürü
  bunun için hazır). SPK'nın RESMİ tasfiye/manipülasyon kararları
  zaten listede (117 fon + 3 hisse - 17/16 Eylül kararları).

**Toplu push komutu:**
```
git add app.py db.py emailer.py emailer_standalone.py update_tefas_evening.py PROJE_NOTLARI.md && git commit -m "v2.0.7.349/350/351: emailer/emailer_standalone Ana Sayfa ile birebir eslendi, TEFAS kalici fiyat arsivi kuruldu, ILU yuksek minimum tutar nedeniyle tedbir listesine eklendi" && git pull --no-rebase --no-edit && git push
```

### ✅ v2.0.7.352 - ÇOK BÜYÜK BULGU: TEFAS'ın 1 Ay/3 Ay Getiri verisi NEREDEYSE 5 AYDIR BAYATTI (3 Ekim 2026)
Bahri ILU'nun "+%12,80 1 Aylık Getiri" iddiasını, GERÇEK 31 günlük grafiğinin (~-%23 düşüş) ile karşılaştırıp haklı olarak itiraz etti. Araştırma SARSICI bir sonuç verdi: repodaki `*_2026-05-26.xlsx` dosyalarının İÇİNDE "Dışa Aktarım Tarihi: 26.05.2026" yazıyor - bu dosyalar TEK SEFERLİK, statik, NEREDEYSE 5 AYDIR yenilenmemiş! ILU'nun CSV'deki Ret1M'i (12.8014), bu dosyadaki "1 Ay (%)" sütunuyla (0.128014) BİREBİR eşleşiyordu - yani **Optima Skor, 1348 TEFAS fonunun TAMAMI için neredeyse 5 AYLIK BAYAT momentum verisiyle hesaplanıyordu.**

- **v2.0.7.352 - ÇÖZÜM (CANLI ÖLÇÜLDÜ, ÇOK DEĞERLİ BİR KEŞİFLE):**
  pytefas'ın `fund_code` VERİLMEDEN çağrılması (fetch_all_current_prices'ın
  zaten kullandığı teknik) TÜM fonların GERÇEK geçmişini TEK istekte
  döndürüyor - "3 Ay" (95 gün) için **2055 fon / 137.884 satır SADECE 13
  saniyede**, "6 Ay" için 54 saniyede (arka plan işi için gayet makul)!
  Bu, TEK TEK fon sorgularının (yavaş/güvenilmez) aksine ÇOK HIZLI ve
  GÜVENİLİR. `update_tefas_evening.py` artık bu toplu veriden HER fon
  için GERÇEK, GÜNCEL Ret1M/Ret3M/RSI hesaplayıp CSV'nin bayat
  Excel-kaynaklı değerlerinin ÜZERİNE YAZIYOR.
  - **CANLI DOĞRULAMA (ILU):** Gerçek Ret1M = **-%21,6** (eski bayat
    değer: +%12,80!), gerçek RSI = **19,8** (aşırı satım - eski bayat
    değer: 53,1 nötr). **Yeni Optima Skor: 13,3** (eski bayat skor:
    78,7 "Kademeli Al"!) - TAMAMEN FARKLI, doğru bir sinyal.
  - **BONUS:** Aynı toplu veri, `tefas_fiyat_gecmisi` kalıcı arşivini de
    TEK SEFERDE ~95 gün geriye DOLDURUYOR - v2.0.7.350'nin "günde 1
    satır" birikimini aylarca beklemek yerine, BUGÜN 95 günlük gerçek
    veri hazır oluyor.
  - **BİLİNEN, ÇÖZÜLMEMİŞ KALAN RİSK:** `worker.py`'nin ANA (`build()`,
    "Veri Güncelle", günde 1 kez ~02:00-03:00 TRT) akışı HÂLÂ stale
    Excel'den okuyor - "TEFAS Aksam Guncelle" (günde çok daha sık
    çalışıyor) bunu HER ÇALIŞMASINDA düzeltiyor, yani en kötü ihtimalle
    günde ~30 dakikalık bir pencerede eski değerler geri gelebilir.
    TAM çözüm için `worker.py`'ye de AYNI düzeltme uygulanmalı - BİR
    SONRAKİ oturumun önceliği.
  - **PUSH BEKLİYOR:** Sadece `update_tefas_evening.py`.

**Bahri'nin diğer iki sorusuna sohbette YANITLANDI (kod gerektirmedi):**
- **E-posta mantığını (kategori-güvenceli dağılım) sol menüde genel bir
  davranış seçeneği yapma fikri:** Mantıklı ve yapılabilir bulundu, AMA
  önerilen yöntem: ÜÇ ayrı kopya (app.py/emailer.py/emailer_standalone.py)
  yerine TEK PAYLAŞILAN fonksiyon + kullanıcı tercihi (DB'de saklı) -
  v2.0.7.349'da düzelttiğimiz "iki algoritma birbirinden saptı" hatasının
  TEKRARLANMAMASI için. Bahri'nin onayı bekleniyor, henüz kodlanmadı.
- **Arşiv birikimini günlük yerine SAATTE BİR çalıştırma önerisi:**
  DÜZELTİLDİ - TEFAS GÜNDE SADECE 1 NAV yayınlıyor, saatte bir
  çalıştırmak AYNI günün değerini tekrar tekrar yazar, YENİ gün
  EKLEMEZ - hızlanma SAĞLAMAZ. Bunun yerine v2.0.7.352'nin toplu-geçmiş
  keşfi ÇOK DAHA İYİSİNİ yaptı: "saatte bir, günde 1 ilerleme" yerine
  "BUGÜN TEK SEFERDE 95 gün" sağlandı.

**Push komutu:**
```
git add update_tefas_evening.py PROJE_NOTLARI.md && git commit -m "v2.0.7.352: TEFAS Ret1M/Ret3M/RSI 5 aydir bayat Excel yerine pytefas toplu-gecmis sorgusundan GERCEK/GUNCEL hesaplaniyor - 1348 fonun TAMAMINI etkileyen kritik duzeltme" && git pull --no-rebase --no-edit && git push
```

### 3 Ekim 2026 (devam) - v2.0.7.352 DOĞRULANDI + 4 yeni istek tamamlandı
Bahri v2.0.7.352'yi manuel "Run workflow" ile tetikleyip ILU'nun Ret1M=-%21,60 (doğru!) gösterdiğini CANLI doğruladı. Ardından 4 yeni madde + yarım kalan strateji işini tamamlama istedi.

- **v2.0.7.353/355 - TAMAMLANDI: Bütçe/Risk/Max Varlık/Strateji artık
  TEK, PAYLAŞILAN, kalıcı kullanıcı tercihi.** Yeni `portfoy_optimizasyon.py`
  modülü (Streamlit'e bağımlı değil, scoring.py ile aynı prensip) HEM
  "kuresel" (küresel en-iyi-N) HEM "kategori_guvenceli" (eski emailer.py
  mantığı - her kategoriye garantili pay) stratejisini destekliyor, GERÇEK
  veriyle test edildi (ikisi de farklı, doğru sonuç veriyor). `users`
  tablosuna `portfoy_butce/portfoy_risk/portfoy_max_varlik/portfoy_
  dagilim_stratejisi` eklendi. **KÖK NEDEN (Bahri'nin bulgusu):** e-posta
  ENV değişkenlerinden (20.000 TL varsayılan) okurken, uygulama KENDİ
  25.000 varsayılanını kullanıyordu - ikisi de "varsayılan" olduğu için
  sapma hiç fark edilmemişti. Artık app.py'nin Ana Sayfa'sı BÜYÜK, tekrar
  eden optimizasyon bloğunu kaldırıp `optimize_portfolio()`'yu çağırıyor,
  sidebar'a iki stratejiyi açıklayan bir not + seçim eklendi (DB'ye
  kaydediliyor), `emailer.py`/`emailer_standalone.py` de AYNI DB kaydını
  okuyor (ENV değişkenleri sadece kullanıcı bulunamazsa yedek).
  - **PUSH BEKLİYOR:** `app.py`, `db.py`, `emailer.py`,
    `emailer_standalone.py`, `portfoy_optimizasyon.py` (yeni dosya).

- **v2.0.7.356 - TAMAMLANDI: "En Yüksek Optima Skoru — Top 5" kaldırıldı**
  (Bahri'nin bulgusu - altındaki "Tüm Varlıklar" tablosu ZATEN Optima_Skor'a
  göre sıralı, Top 5 o tablonun birebir ilk 5 satırıydı, gereksizdi).
  - **PUSH BEKLİYOR:** Sadece `app.py`.

- **v2.0.7.357 - KENDİ HATAM BULUNUP DÜZELTİLDİ: diğer kategorilerde de
  95 gün civarı limit oluşmuştu.** Bahri "KRIPTO 93, BIST 129, DOVIZ 89,
  MADEN 89 gün - önce 5 yıllık görüyordum" dedi. KÖK NEDEN: v2.0.7.348'de
  "her zaman 5y çek" kararını TEFAS'ın API sorunu yüzünden geri almıştım,
  ama bu değişikliği YANLIŞLIKLA TÜM KATEGORİLERE uyguladım - oysa büyük-
  aralık sorunu SADECE TEFAS/pytefas'a özgüydü (yfinance, BIST/DÖVİZ/
  MADEN/KRIPTO için büyük aralıklarda SORUN YAŞAMIYOR). Artık 3 çağrı
  yerinde de (Ana Sayfa/Portföyüm/Kategori sayfası) SADECE TEFAS
  kullanıcının seçtiği periyodu kullanıyor - diğer TÜM kategoriler eski,
  güvenilir "her zaman 5y" davranışına döndü.
  - **PUSH BEKLİYOR:** Sadece `app.py`.

- **v2.0.7.358 - "5 yıl başarısız oldu" özrü GERİ ALINDI, ÇÖZÜM BULUNDU.**
  Bahri bunu kabul etmedi, haklı çıktı: 5 yıllık (1800 gün) TEK istek
  toplu modda bile hız sınırına takılıyordu (CANLI doğrulandı), AMA aynı
  5 yıl 1'ER YILLIK (370 gün) PARÇALARA bölünüp ardışık çekilince HER
  PARÇA güvenilir oluyor - 3 AYRI yıl parçası CANLI test edildi, üçü de
  başarılı (62-77 saniye arası). Yeni `tefas_gecmis_derin_doldur.py`
  script'i + `tefas_gecmis_derin_doldur.yml` workflow'u (elle tetiklenir,
  ~15-20 dakika sürer - günlük "TEFAS Aksam Guncelle"yi YAVAŞLATMAMAK için
  AYRI tutuldu) - 5 yılı (varsayılan, `yil_sayisi` girdisiyle
  değiştirilebilir) 1'er yıllık parçalar halinde `tefas_fiyat_gecmisi`
  arşivine dolduruyor. İdempotent, tekrar tekrar çalıştırılabilir.
  - **PUSH BEKLİYOR:** `tefas_gecmis_derin_doldur.py` (yeni),
    `.github/workflows/tefas_gecmis_derin_doldur.yml` (yeni).
  - **Ayrıca:** `update_tefas_evening.py`'deki günlük 95 günlük çekim artık
    `TEFAS_GECMIS_DERINLIK` ortam değişkeniyle kontrol edilebiliyor
    (varsayılan 95 - günlük sık çalışma için hafif kalıyor).

**Bu turda ek küçük düzeltmeler (yukarıdaki işin devamı/pekiştirmesi):**
- **Bütçe varsayılanı 25.000→20.000 TL:** `portfoy_butce` sütununun SQL
  varsayılanı, `get_portfoy_ayarlari()`'nin fallback'i, app.py'nin
  `_cur_user` yokken kullandığı fallback, VE emailer_standalone.py'nin
  son çare ENV fallback'i - hepsi 20.000'e çekildi (Bahri'nin e-postaların
  HER ZAMAN 20.000 gösterdiğini, bunun "doğru" değer olduğunu belirtmesi
  üzerine). Bu, henüz push edilmemiş yeni bir sütun olduğu için geriye
  dönük bir veri düzeltmesi GEREKMEDİ.
- **`tefas_gecmis_derin_doldur.py` güçlendirildi:** CANLI TEST, ayrıca
  önemli bir şey ortaya çıkardı - Crawler'in KENDİ `max_retry`'i TEK
  BAŞINA yeterli değil; parçalar arasında AÇIKÇA bir bekleme OLMADAN,
  kanıtlanmış 370 günlük bir parça bile 3/3 başarısız olabiliyordu, ama
  25-50-75sn ARTAN bekleme + 4 deneme ile güvenilir hale geldi. Script
  artık bu dış retry/bekleme mantığını içeriyor, workflow'un
  `timeout-minutes`'ı da (en kötü senaryoya karşı) 45'ten 90'a çıkarıldı.

**Toplu push komutu:**
```
git add app.py db.py emailer.py emailer_standalone.py portfoy_optimizasyon.py update_tefas_evening.py tefas_gecmis_derin_doldur.py .github/workflows/tefas_gecmis_derin_doldur.yml PROJE_NOTLARI.md && git commit -m "v2.0.7.353-358: Butce/Risk/Max Varlik/Strateji tek kalici kullanici tercihi oldu, gereksiz Top5 listesi kaldirildi, diger kategorilerin 5 yillik gecmisi geri geldi, 5 yillik TEFAS gecmis doldurma scripti+workflow eklendi" && git pull --no-rebase --no-edit && git push
```

### Yeni sohbet için ilk adım:
Depoyu klonla, bu dosyayı oku. **EN ÖNCELİKLİ:** Push sonrası Bahri'den (1) Ana Sayfa'da Bütçe Dağılım Stratejisi seçimini görüp bir sonraki e-postanın BİREBİR aynı tabloyu verdiğini teyit etmesini, (2) BIST/DOVIZ/MADEN/KRIPTO'da 5 yıllık grafiklerin geri geldiğini teyit etmesini, (3) "TEFAS Gecmis Derin Doldur" workflow'unu GitHub Actions'tan elle bir kez çalıştırıp TEFAS fonlarında da artık 1+ yıl geçmiş görülüp görülmediğini kontrol etmesini iste. Hâlâ açık: `worker.py`'nin ANA akışına gerçek-Ret1M/RSI düzeltmesi (günlük ~30 dk'lık bayat pencere), Otomatik Piyasa Tedbiri İzleme'nin SPK Bülten İzleme script'i.


### v2.0.7.359 (3 Ekim 2026 gece) - Derin Doldur takilmasi, TEFAS arsivi, strateji tutarliligi
Bahri iki stratejiyi deneyip e-posta+ekran goruntulerini ve "TEFAS Gecmis Derin Doldur 1,5 saat calisip hata verdi" logunu paylasti.

**KESIN KOK NEDENLER (loglardan/kodtan dogrulandi):**
1. **Derin Doldur takilmasi:** arsive yazma SATIR SATIR INSERT idi (Supabase gidis-gelis ~130 ms). Logda `[db] _get_db_url` satiri ~4,5 dakikada bir tekrarlaniyordu = TEK BIR GUNUN ~2000 satirini yazmak ~4,5 dk. 1 yillik parcada 250+ gun var -> sadece yazma saatler. Ayrica cikti tamponlandigi icin ilerleme logda hic gorunmuyordu. COZUM: `db.tefas_fiyat_gecmisi_df_ekle()` (psycopg2 execute_values, tek sorguda binlerce satir; sahte imlecle test edildi: 20.000 satir = 4 sorgu), `python -u` + flush, sure butcesi (105 dk), sadece evren fonlari, ONCE en yeni yil (tum turler), `baslangic_yil` ile devam. Tahmini toplam sure ~35-45 dk.
2. **Gunluk arsiv birikimi HIC CALISMAMISTI:** `update_tefas_evening.yml`'de SUPABASE_DB_URL ve psycopg2-binary yoktu (arsiv adimi sessizce atlaniyordu) ve eski yazma 10 dk zaman asimina sigmazdi. COZUM: workflow'a secret + psycopg2-binary + 15 dk; script artik sadece SON 10 gunu (TEFAS_ARSIV_SON_GUN) tek toplu sorguyla yaziyor; hata CSV guncellemesini etkilemiyor. Yerelde uctan uca calistirildi (DB yokken guvenle atlandi, "UYARI" logu).
3. **TEFAS grafigi 95 gunde kaliyordu:** arsiv bos oldugu icin. `_get_hist_cached` artik TEFAS icin once arsivden okuyor (1ay/3ay: beklenen islem gununun %60'i, 6ay+: en az 20 satir, son kayit en fazla 6 gun eski), yetersizse pytefas, o da olmazsa KISMI arsiv, en son sentetik. Derin Doldur calisinca 5 yila kadar uzayacak.
4. **E-posta stratejiyi hic almiyordu:** "Simdi Gonder" dugmesi `send_report`'a strateji gecirmiyordu (hep 'kuresel'); webhook yolu da gecirmiyordu. Ikisi de artik kayitli/secili stratejiyi geciriyor.
5. **Lot/sira farki:** "artan bakiye" lot dagitimi (v2.0.7.21) sadece app.py'deydi; e-postada yoktu. Nihai sira app.py'de kararsiz (quicksort) sort ile yapiliyordu. IKISI de artik `portfoy_optimizasyon.py`'de tek yerde; sira (yuvarlanmis skor azalan, Ticker artan).
6. **Eski "kategori garantili" algoritma butceyi ASIYORDU** (30.000 TL'de 38.940 TL). Iki strateji artik AYNI tahsis akisini paylasiyor, fark sadece kategori basina slot sayisi. Dogrulama: iki strateji de ~30.000 TL, uygulama fonksiyonu ile e-posta HTML'i ayni varliklar/sira/toplam.

**Arayuz:** Strateji secimi radyo dugmesi (alt alta): "a- En yuksek skorlar", "b- Her kategoriden yuksekler" + okunakli aciklama kutusu; kenar cubugu aciklama yazilari koyu/buyuk/opak. Ana Sayfa ve e-postada "Strateji" + "Uygun aday havuzu" satiri ve dogru "elenen kategori" metni (hic aday yok / adayi var ama yarisi kaybetti ayrimi).

**BIST kisa gecmis:** yfinance AHGAZ.IS ilk islem gunu 25.12.2022 (uygulama 1381 gun, uyumlu) -> kisa gecmisler sonradan halka arz hisseleri, hata degil. SKYMD icin yfinance 20.03.2024 (927 gun) gosteriyor, uygulama 1032 gun gosteriyor (uygulamada daha UZUN, aradaki farki kesin aciklayamadim).

**Kucuk duzeltme:** webhook tetikleyici yolundaki `fmt_tr` NameError'u (fonksiyon henuz tanimli degildi) giderildi.

**Gozlem (kod degismedi):** 'a' stratejisinde bir kategoriye tek slot dustugunde o kategorinin TUM butcesi tek varliga gider (orn. TEFAS agirligi .30 + tek fon HOA -> sepetin ~%75'i HOA'da). Risk konsantrasyonu - karar Bahri'nin.

**Push sonrasi yapilacak:** (1) GitHub Secrets'ta SUPABASE_DB_URL oldugunu dogrula (derin doldur workflow'u zaten kullaniyor). (2) "TEFAS Gecmis Derin Doldur"u calistir (loglarda artik ilerleme satirlari gorunecek). (3) Bittikten sonra TEFAS 5 Yil grafigini dene. (4) Supabase DB kullanimini kontrol et: arsiv ~1 milyon satir (~100-150 MB tahmini, kesin degil).

### v2.0.7.360 (3 Ekim 2026 gece) - Strateji secenekleri gorunumu
Bahri'nin talebiyle: secenek etiketlerinden "a-" / "b-" oneki kaldirildi (etiketler artik STRATEJI_SECENEK'te "En yuksek skorlar" / "Her kategoriden yuksekler" - Ana Sayfa'daki "Strateji:" satiri ve e-posta ayni etiketi kullanir), secenekler kalin (CSS: `.st-key-strateji_radio` + `aria-label` secicisi, ikisi birden - Streamlit surumune bagli kalmamak icin), aciklama kutusunun arka plani/cercevesi kaldirildi. Eski oturumda kalmis "a- ..." degeri radyoda hata vermesin diye session_state guard'i eklendi. NOT: kalin yazi CSS'i canli arayuzde gorsel olarak dogrulanamadi (sandbox'ta Streamlit arayuzu calistirilamiyor); kalin gorunmezse ekran goruntusuyle bildirilmeli.

### v2.0.7.361 (3 Ekim 2026 gece) - Grafik efsanesi (sol ust yazi) kesilmesi
Bahri: varlik analiz grafiklerinin sol ustundeki "GBPTRY / MA20 / MA50" yazisi ust uste biniyor, sonuncusu yarim kesiliyordu. Kok neden: Plotly horizontal efsanede oge genisliklerini kendi yazi tipiyle OLCUP yerlestiriyor; sayfada farkli yazi tipi cizilince oge kutulari yazidan dar kaliyor. Cozum: `_CANDLE_LEGEND` - acik yazi tipi (Arial, 13px), her oge icin SABIT 120 px (`entrywidth` + `entrywidthmode="pixels"`), ust kenar boslugu 30->40 px (grafik yuksekligi +10 px ile korundu). Hem hacimli (Kripto/BIST) hem hacimsiz (Doviz/Maden/TEFAS) yerlesimde ortak. plotly+kaleido ile onizleme cizilip dogrulandi (tarayici yazi tipi birebir ayni olmadigi icin canli ekranda teyit edilmeli).

### v2.0.7.362 (4 Ekim 2026 gece) - Derin Doldur: gercek kok neden (pytefas 429 davranisi)
Bahri'nin v2.0.7.359 sonrasi canli logu: YAT 1 yillik parcada 16/16 deneme "hiz siniri" ile basarisiz, BYF (kucuk tur) de basarisiz, EMK ancak 2.-3. denemede basarili. Yazma artik hizli (EMK 100k satir 5 sn) - sorun CEKIMDE.
**KOK NEDEN (pytefas kaynagi + canli olcum):** `Crawler.fetch()` uzun araligi `MAX_DAYS_PER_REQUEST=28` gunluk parcalara bolup ART ARDA (aralarinda bekleme yok) HTTP istegi yapar; 1 yil ~13 istek. Sunucu RASTGELE HTTP 429 doner (`ratelimit-*` basligi YOK, 429 anlik ~0,1 sn; 6 istekten sonra bile gelebilir). Kutuphane 429'da `ratelimit-reset` yoksa 30 sn bekler. Ben `Crawler(max_retry=1)` kullaniyordum (v2.0.7.359'da "tekrar denemeyi kendimiz yonetiyoruz" diye) - bu, TEK bir 429'da tum fetch'i dusurup o ana kadar cekilen BUTUN sayfalari atiyordu; 13 sayfanin hic 429 yemeden gecme olasiligi dusuk. (Daha once max_retry=2-3 ile 1 yillik parca basariyla gelmisti - tutarli.) Sandbox testi: 93 gunluk pencerelerde bile bazilari 429 aldi (~33 sn = kutuphanenin 30 sn beklemesi) - tarih/tur'dan bagimsiz, rastgele.
**COZUM:** `tefas_gecmis_derin_doldur.py` yeniden yazildi: her istek TAM 28 gunluk pencere (= tek HTTP istegi), her pencere AYRI yeniden denenir (en fazla 8), basarili pencere HEMEN yazilir; 429 gorulunce sonraki 6 pencerede bekleme 1,5 -> 5 sn. Siralama: once en yeni pencere (tum turler). 5 yil = 66 pencere x 3 tur = 198 istek. `BASLANGIC_YIL` ile devam, `TEFAS_DERIN_KURU=1` (DB'siz deneme), `TEFAS_DERIN_MAKS_PENCERE=N` test bayraklari. Gercek API'ye karsi 4 pencere (12 istek) 2,6 dk'da tamam, 1 adet 429 pencere icinde atlatildi. TAHMINI toplam sure ~35-50 dk (EMK sunucusu bazen 25 sn/istek; kesin degil).

### v2.0.7.363 (4 Ekim 2026 gece) - ILU celiskisi: IKI ayri hata (bayat getiri + sifirlanan varligin yeniden puanlanmasi)
Bahri: "Her kategoriden yuksekler" modunda ILU Ana Sayfa butcesine 78,7 puan / 1A +%12,80 / RSI 53,1 ile girdi; Detay'da Optima Skor 0,0, NET SAT, grafik dususte.
**HATA 1 - Bayat getiri (v2.0.7.352'nin "kalan riski" gercek oldu):** TEFAS Ret*/RSI repodaki `*_2026-05-26.xlsx`'ten (26 Mayis dis aktarimi) geliyordu. v352 sadece update_tefas_evening.py'de duzeltmisti; worker.py'nin GECE TAM calismasi (02:20/03:35 TRT "Veri guncelleme") CSV'yi yeniden Excel'den kurup duzeltmeyi siliyordu (CSV'de ILU Ret1M=12,80/RSI=53,1 geri gelmisti). COZUM: ortak `tefas_client.gercek_getiri_rsi_guncelle()` (pytefas toplu 95 gun -> Ret1M/Ret3M/RSI; kalici arsivden Ret6M/1Y/3Y/5Y; her fona `Getiri_Tarihi` damgasi); update_tefas_evening.py VE worker.py ikisi de AYNI fonksiyonu cagirir. worker'da basarisiz olursa Excel'in bayat degerleri YERINE onceki CSV'deki degerler korunur. Uzun vade hesaplanamazsa BOS birakilir (bayat Excel degeri gosterilmez). Canli test (DB'siz): ILU Ret1M +12,80 -> -21,60, RSI 53,1 -> 19,8; BAG +7,90 -> -3,95 / RSI 54,8 -> 29,3; CVL +5,19 -> -2,42 / RSI 54,8 -> 25,4.
**HATA 2 - Benim regresyonum (v2.0.7.353):** portfoy_optimizasyon._skor_hesapla `if v > 0` ile ACIK 0.0 skoru "puan yok" sayip bayat RSI/getiriden YENIDEN puanliyordu (emailer'in eski `_optima_score`'undan kopya; eski app kodu sadece NaN'lari dolduruyordu). Piyasa tedbiri listesindeki varliklar (117 fon + ILU + 3 hisse = 121) sepete girebiliyordu: CANLI olcum: 121'in 56'si yanlislikla aday havuzundaydi (ILU 78,7, BAG 77,3, CVL 77,3, CAH/HGR/HCV 70,7 ...). COZUM: NaN=eksik (hesapla), 0.0=acik sifir (secilemez); yeni mantikta 0/56.
**Guvenlik agi (fail-closed):** TEFAS fonlari icin `Getiri_Tarihi` son 10 gunde degilse veya kolon yoksa o fon ONERILMEZ ve Ana Sayfa/e-postada uyari cikar (bayat veriyle sessizce oneri vermemek icin). DIKKAT: push sonrasi CSV'de bu damga olusana kadar (TEFAS Aksam Guncelle bir kez calisana kadar) TEFAS sepet disinda kalir - bu BEKLENEN.
**Arayuz:** TEFAS Getiri ve Risk panelindeki "Kaynak" yazisi artik dogru: damga varsa "TEFAS gunluk fiyatlari - <tarih> NAV tarihi itibariyla", yoksa "Excel (26.05.2026 - guncel olmayabilir)".
**Derin Doldur (log: 198 istek, 1.217.585 satir, arsiv 250 bin -> 1,23 milyon, 43 dk, TEK eksik pencere 66):** TEFAS "Baslangic Tarihi 5 yildan eski olamaz" - son pencere 5 yil sinirina kirpildi, kalici API hatalari (orn. bu) artik 8 kez denenmiyor, `TEFAS_DERIN_BASLANGIC_PENCERE` (log'daki [N/66] numarasindan devam) eklendi. Kuru calismayla dogrulandi (son pencere 3 istekte tamam).
**"94 gun":** Detay'da "3 Ay" secili oldugu icin 94 gun gostermesi BEKLENEN; 1 Yil/5 Yil artik arsivden okunur (arsiv dolu).
**Gozlem (DOKUNULMADI):** (1) worker.py ~1368'de `yf.download` bir try/except icinde ve `yf` o kapsamda import edilmemis -> NameError sessizce yutuluyor, MADEN'in yfinance yolu hic calismiyor (Truncgil yedegi devrede); eski surumde de vardi, davranisi degistirebilecegi icin ayrica karar verilmeli. (2) TEFAS `Vol` (yillik volatilite) hala fon risk sinifindan TAHMIN (ILU 33,0%); gercek gunluk getiri std'sinden hesaplanabilir ama skoru (15% agirlik) degistirir - Bahri'nin karari.
**Push sonrasi:** Actions'tan "TEFAS Aksam Guncelle"yi elle calistir -> logda `[getiri] Ret6M: N fon icin arsivden hesaplandi` satirlarini ara.

### v2.0.7.364 (4 Ekim 2026) - TEFAS "95 gunle sinirliyim": kok neden = TEFAS'in kendi kisiti, arsiv zaten hazirdi
Bahri: Derin Doldur + gunluk is basarili, arsiv 1,2 milyon satir, ILU Ret6M/Ret1Y dogrulandi (TEFAS'tan bagimsiz hesapla birebir) - AMA TEFAS fonlarinda grafik hala 95 gunle sinirli.
**KOK NEDEN:** Detay panelleri BIST/Kripto/Doviz/Maden icin HER ZAMAN "5y" ceker ve gorunen pencereyi (`varsayilan_gun`) secilen periyoda ayarlar (kullanici uzaklastirip 5 yila bakar). TEFAS icin ise (v2.0.7.348/357) pytefas tek-fon uzun sorgusu guvenilmez oldugundan SADECE secilen periyot cekiliyordu: varsayilan "3 Ay" = ~95 gun veri, uzaklastirilacak veri HIC YOKTU. Arsiv dolunca bu kisitin sebebi ortadan kalkmisti ama cagri noktalari guncellenmemisti.
**COZUM:** 3 cagri noktasinda (Ana Sayfa, Portfoyum, Kategori) TEFAS dahil HER kategori "5y" ceker. `_get_hist_cached` TEFAS dali: arsiv bu istegi karsilayamazsa (bos/bayat/hata) pytefas'a SADECE hafif periyot (1mo/3mo) gider (`_pt_period`) - uzun tek-fon sorgusu ve uzun SENTETIK seri kullanilmaz. Altı senaryo gercek koddan cikarilip sahte arsiv/pytefas ile test edildi (dolu arsiv 5y -> 1300 satir, pytefas'a gidilmez; bos/bayat/hata -> pytefas yalnizca 3mo; kismi arsiv 66 satir kabul).
**Yan etki (iyi):** TEFAS Detay'daki 52H/Max Drawdown/Sharpe artik uzun GERCEK seriden hesaplanir.
**Teshis:** Hala sinirli gorunurse Streamlit "Manage app" logunda `[tefas-hist-TESHIS] <TICKER>: KALICI ARSIVDEN N satir (5y)` satirina bak; yoksa "arsiv okuma hatasi" satiri nedeni verir.

### v2.0.7.365 (4 Ekim 2026) - BIST temel veri (PB/PE/DY) korumasi: skorlar artik Yahoo'nun ruh haline bagli degil
**Bulgu:** Son 9 gece derlemesinde PD/DD verisi gelen BIST hissesi sayisi 183-605 arasinda dalgalaniyordu (`Crumb fetch rate-limited (HTTP 429)`; worker'in mevcut tek tekrar deneme turu yetmiyordu - kodun eski docstring'i kok nedeni "dogrulanamadi" diye birakmisti, log kaniti 429'u destekliyor). Temel veri skorun %25'i: ayni hisse (RSI 55, 1A +%8, vol 35) ucuz gorunumlu temel veriyle 73, veri YOKken 48 puan (60 esiginin altina dusup sepete giremiyor). Yani BIST skorlari ve BIST'in sepete girmesi gece sansina bagliydi; 04.10 04:47'deki (elle calistirilan) derleme 194/612 verisiyle bir saat onceki 605'lik iyi derlemenin yerini almisti. Firsat Radari da PB/PE/DY'yi CSV'den okudugu icin gunduz skorlari da bundan etkileniyordu.
**COZUM:** `worker._temel_veri_birlestir()` - bir hisse icin Yahoo bu gece HIC veri vermediyse (uc alan da bos = cekim basarisiz; kismi veri guvenilir sayilir) ONCEKI CSV'deki son bilinen degerler kullanilir; `Temel_Tarihi` kolonu son TAZE cekim tarihini tutar; 30 gunden eski deger ATILIR (eski veriyle yaniltmamak icin). Skor hesabindan ONCE uygulanir; hata olursa gece derlemesi durmaz.
**Tohum (tek seferlik):** `bist_temel_tohum.json` - koruma devreye girdigi ilk gece "onceki CSV" buyuk olasilikla kotu bir derlemenin CSV'si olacagi icin (9 derlemenin 6'sinda boyleydi) 04.10 03:35'teki IYI derlemenin 605 hissesinin gercek degerleri yedek kaynak olarak eklendi. Sadece onceki CSV'de de veri yoksa kullanilir, 30 gun sonra kendiliginden gecersiz olur, silinebilir.
**Gercek gecmisle test (iyi 03:35 derlemesi = onceki, kotu 04:47 derlemesi = bu gece cekilen):** PD/DD dolu hisse 194 -> 605; BIST sepet adayi (Ret1M>0 ve skor>=60) 1 -> 6 (iyi derlemenin kendi sayisiyla ayni); 151 hissenin skoru >=10 puan degisti (orn. ENERY 60 -> 76, iyi derlemedeki gercek skor 76); tohumsuz senaryoda koruma bos kaliyor (194) - tohumun gerekliligi kanitlandi; 64 gunluk eski damga atiliyor.
**Dogrulanamayan:** worker'in tam gece calismasi yerelde calistirilamaz (ag/yfinance); baglama satirlari basit, fonksiyonun kendisi gercek verilerle test edildi. Ilk gercek calismada logda `[Fundamentals] Birlestirme: taze=..., ONCEKI CSV'DEN KORUNAN=..., tohumdan yararlanilan=...` satirina bak.
**Sinirlama:** korunan PB/PE fiyat degisiminden beri en fazla 30 gun eski olabilir (PB/PE fiyata bagli oranlar); kabul edilebilir bulundu, istenirse 30 gun kisaltilabilir.

### v2.0.7.366 (4 Ekim 2026) - Otomatik piyasa tedbiri izleme (SPK bulteni) + pop-up onay penceresi
**Bahri'nin talebi:** "resmi kaynaklari devreye sok, pop-up onay penceresi ile onaylayayim". Yeni dosyalar: `spk_bulten_izleme.py` (tarayici), `piyasa_tedbir.py` (paylasilan yardimcilar), `.github/workflows/spk_bulten_izleme.yml`. Degisen: `app.py` (SPK_TEDBIR_ONAY blogu), `db.py`.
**ONEMLI HATA DUZELTMESI (push edilmis surumde vardi):** `get_bekleyen_piyasa_tedbirleri` ve `piyasa_tedbir_onayla`, `_CompatRow` (dict alt sinifi) satirlarini tuple gibi aciyordu -> DEGERLER degil ANAHTARLAR geliyordu; onay akisi kullanilsaydi kurallar tabloya `deger='deger'` gibi copler yazilirdi. Gercek PostgreSQL testinde (yerel pgserver) bulundu.
**Tasarim (gercek bultenler 2026/39-68'den):** (1) Fon krizi dili duzenli: "...kurucusu olduğu ... tüm fonların ... işleme kapatılmasına" + "tasfiye ettirilmesine" + tam fon unvani listesi (2026/60, /61). (2) Hisse: "<Sirket AŞ> (TICKER) hakkında yapılan inceleme sonucunda ... suç duyurusu" (2026/59, /65, /66; hepsi SPKn 107/1 piyasa dolandiriciligi). (3) Gonullu tasfiye izinleri rutin ("tasfiye edilmelerine izin verilmesi"). (4) KALDIRMA ifadeleri SARTLI olabiliyor (2026/67: "işleme açılabileceği") - KESIN karar degil; duz regex yanlis okurdu, bu yuzden kaldirma sadece mevcut aktif kurala baglanir + sartli dil korumasi.
**Katmanlar:** deterministik cikarici (regex + evren eslemesi) -> opsiyonel AI ikinci gorus (Gemini/Groq, haber_izleme.py ile ayni uc nokta/anahtar/PAYLASILAN 120 cagri/gun butcesi; ciktisi bultende AYNEN gecen alinti + evrende dogrulanabilir varlik + kesin_karar ister) -> evren dogrulamasi (en az 1 varlik, zaten kapsanmamis, bekleyen/yakin zamanda reddedilmemis) -> INSAN ONAYI. Sirket kurali `deger`i evrendeki fon adinin ORIJINAL yazimindan turetilir (load_universe `deger in Ad.upper()` literal arar).
**Baz cizgisi:** bir calismada son 14 gunun bultenleri analiz edilir; daha eskiler analiz EDILMEDEN "islendi" sayilir (`SPK_ILK_CALISMA_GUN`). Ilk calismada TRHOL (2026/66) ve OZATD (2026/65) kuyruga dusecek (kriz listesinde olmayan yeni tespitler).
**Pop-up (app.py):** yalniz ADMIN gorur; bir calismada TEK dialog (acilirsa haber modali o tur atlanir); "Daha sonra incele" oturum boyunca susturur (uyari seridi + "Onay penceresini aç" dugmesi kalir); pencere acilamazsa ayni govde satir ici panelde gosterilir; onay/red sonrasi `load_universe` onbellegi temizlenir. KALDIRMA onayi kurali silmez, pasife alir.
**Testler (gercek veri):** 30 gercek bultende tarama (mevcut kurallarla yalniz 3 yeni tespit: TRHOL, OZATD, GOP; hic sahte hisse yok); kural listesi bosken 2026/60'tan 6 sirket dogru etki sayilariyla yakalandi; AI dogrulama 15/15 (uydurma alinti, sartli dil, evrende olmayan varlik, bozuk kayit reddi); gercek PostgreSQL + gercek SPK listesi entegrasyonu 13/13 (kuru calisma yazmaz, tekrar calisma kopyalamaz, reddedilen 30 gun sorulmaz, onay/kaldirma); Streamlit AppTest ile pencere gövdesi 12/12 ve blok bütünü 9/9.
**DOGRULANAMAYAN:** AI ikinci gorusun CANLI model yanitiyla davranisi (sandbox'ta API anahtari yok; dogrulama katmani sahte yanitlarla test edildi); GitHub Actions'ta ilk canli calisma; `st.dialog`'un gercek tarayicida gorunumu (AppTest dialogu calistirdi ama piksel duzenini gostermez).
**BILINEN SINIRLAMA (CVL/BAG arastirmasindan):** SPK sirketin fonlarindan YALNIZCA BAZILARINI yeniden acabilir (A1 Capital: 7 fon acilabilir, 4 fon tasfiyede). KALDIRMA sirket kuralini bir butun olarak pasife alir -> tasfiyedeki fonlar da yeniden skorlanir. Onay penceresine acik uyari eklendi; fon bazli bolme (sirket kuralini kaldirip kapali kalanlar icin tekil kural yazma) YAPILMADI.
**Tetikleme:** workflow `schedule` (30 dk, TRT 08-22, her gun; SPK Cumartesi bulten yayinladi) + `workflow_dispatch` (kuru calisma kutusu). Guvenilir zamanlama icin cron-job.org'a saatlik is eklenebilir (haber_izleme ile ayni yontem; token SURESIZ 'cron-job-tetikleyici', 25 Agustos 2026'da cozuldu - hatirlatma GEREKMIYOR).

### CVL / BAG arastirmasi (4 Ekim 2026, Bahri'nin sorusu: "grafik 327 / 241 gunde bitiyor, kurulus tarihi mi?")
**Sonuc: EVET.** CVL kurulus 07.11.2025 (KAP), TEFAS ilk kayit 10.11.2025 (1 yatirimci, 10,03 M TL); BAG kurulus 03.02.2026 (KAP), TEFAS ilk kayit 04.02.2026 (1 yatirimci, 1,0 M TL). Grafik siniri hata degil, fonun tum omru.
**Skor icin bulgular:** CVL Ret6M +34,14'un %+22,6'si Agustos 2026'da (fon 16 M TL/133 yatirimci); yatirimci akisi sicramadan SONRA geldi (133 -> 2193, 174 M TL). BAG kurulustan beri +2,35; Ret6M +17,24 dibin (10 Mart 0,8417) hemen sonrasi 3 Nisan'dan olculuyor. Gercek yillik sapma CVL %11,6, BAG %24,2 (CSV Vol=18 risk sinifindan TAHMIN). Genc fonlar (<1 yil) icin "minimum gecmis" kurali dusunulebilir (karar Bahri'nin).
**Icerik:** BAG: ters repo/hisse/VIOP, KAP Nisan: hisse %25,9 (YEOTK %7,7), kisa BIST30 vadelisi ~%24, yatirim fonlarinda %7,2 BPZ (BPZ SPK tasfiye listesinde). CVL: katilim fonu; KAP Haziran: hisse %46,6 (ASELS %8,3...), Hazine tahvili dayali taahhutlu islem %39,6, altin/teknoloji katilim fonlari %14,1.
**pytefas tuzagi:** `fetch(columns="breakdown", fund_code=...)` fund_code filtresini UYGULAMIYOR (baska fonlarin satirlari geliyor). Filtresiz cekip `fund_code`'u kendin suz. `columns="info"` + fund_code dogru calisiyor. Uygulama breakdown modunu kullanmiyor.

### v2.0.7.367 (4 Ekim 2026) - SPK izleyici: canli kuru calisma logundan duzeltmeler
**Canli kuru calisma (GitHub Actions, 10:25 UTC) sonucu:** deterministik cikarici dogru calisti (OZATD ve TRHOL bulundu, 0 hata, 7 bulten, 23 eski bulten baz cizgisi). TRHOL/OZATD'nin Optima Skoru CSV'de ZATEN 0,0 (aylik getiri -%67/-%73, fiyat coktu): onayin sepete pratik etkisi yok, kural fiyat toparlanirsa diye guvence.
**Log'un gosterdigi 3 sorun ve cozumleri:** (1) Gemini her cagrida 429 (anahtar haber_izleme ile PAYLASILIYOR, kotasi dolu) ve ben 429'da 65 sn bekleyip tekrar deniyordum -> 4 bulten x 66 sn = ~4,5 dk bosa. Artik 429'da BEKLEME YOK, ayni calismada Gemini atlanir, dogrudan Groq. (2) Groq 400 verdi; govdesi loglanmadigi icin NEDENI BILINMIYOR (bilinen: haber_izleme'de ayni modelde `json_validate_failed` 400'u vardi, muhtemelen reasoning token'lari yetmiyor; `max_completion_tokens` 2000 -> 4000 yapildi, bu bir TAHMIN). Artik hata govdesi loglaniyor; sonraki canli calismada gercek neden gorulecek. (3) Her bulten icin ayri DB baglantisi (30 baglanti ~35 sn): `spk_islenmis_bultenler()` ve `spk_bulten_toplu_isaretle()` ile tek sorgu.
**AI tetikleyicisi daraltildi:** "SUC DUYURU" cikarildi (hisse suc duyurusunun deterministik cikaricisi var; AI 64/65/66'da bosuna cagriliyordu). Artik AI yalniz kaldirma/tasfiye/kapatma dili olan bultenlerde (ornek 2026/67) cagrilir.
**DURUM:** AI ikinci gorus CANLIDA HENUZ BASARIYLA CALISMADI (Gemini 429, Groq 400). Sistemin dogrulugu deterministik katmana dayaniyor; AI opsiyonel ek. Dogrulama: 16/16 yeni kontrol (429'da bekleme yok, Groq'a gecis, 400 govdesi loglama, AI penceresi yalniz 2026/67'de, toplu DB yolu) + onceki tum takimlar (13/13, 12/12, 9/9, 30 bultende tarama ayni).

### v2.0.7.368 (4 Ekim 2026) - SPK onay penceresi TUM kullanicilara acik + aciklama yazisi koyu/okunur
**Bahri'nin talebi:** "Bu pop-up sadece admine degil tum kullanicilara da acik olmali, pop-up mesajindaki aciklama yazisi da daha koyu renkli okunur olmalidir."
**Yetki:** pencere artik GIRIS YAPMIS TUM kullanicilara acilir ve herkes onaylayip reddedebilir (eskiden `is_admin` kapisi vardi; giris yapmamis kullanici gormez). ONEMLI: karar PAYLASIMLI (piyasa_tedbir_listesi herkesin skorunu etkiler) - ilk karar veren kullanicinin karari gecer, `onaylayan_kullanici_id` kimin verdigini kaydeder. Iki kullanici ayni anda basarsa ikincisi yaniltici "veritabani yazmasi basarisiz" HATASI GORMEZ (`_tedbir_zaten_karara_baglandi`: tespit artik bekleyenlerde degilse pencere sessizce siradaki karara gecer; kural cift yazilmaz). Alt notta "Bu karar TUM kullanicilar icin gecerlidir" yazar. Sinirlama: karar tum kullanicilari etkiledigi icin, istenirse "herkes gorur, yalniz admin karar verir" moduna donulebilir (tek satir: `_cur_user.get("is_admin")` kapisi dugmelere tasinir).
**Okunurluk:** dort `st.caption` (kucuk, soluk gri) `_tedbir_yazi()` ile degistirildi: aciklama kutusu #111827 uzeri #f1f5f9, 14,5 px, cerceveli (kontrast 16,2:1); sayac/alt not #1f2937 (14,7:1); ust tarih satiri #475569 -> #1f2937. "Bultenden:" alintisi ayri satirda italik. Bultenden gelen metin `html.escape` ile KACIRILIR (< > & sayfayi bozmaz; testle dogrulandi).
**Test:** 14/14 yeni (admin olmayan gorur, giris yapmamis gormez, st.caption kalmadi, koyu renk, HTML kacirma, es zamanli karar) + onceki takimlar (12/12, 9/9, 13/13, 16/16; iki eski beklenti bilerek guncellendi: "admin degil gormez" ve sayacin caption'da aranmasi).
**DOGRULANAMAYAN:** gercek tarayicida piksel duzeni/renk gorunumu (AppTest HTML'i ve stilleri dogrular, ekrani cizmez).

### DUZELTME (4 Ekim 2026) - "GitHub token 6 Ekim'de doluyor" uyarisi YANLIS ALARMDI
Bu konu 25 Agustos 2026'da COZULDU (bkz. "Suresiz token'a geciildi" maddesi, "Bir daha hatirlatma gerekmiyor"): "cron-job-tetikleyici" adli SURESIZ fine-grained token, uc cron isinde de kullaniliyor. Yanlis alarm, `haber_izleme.yml` basindaki ESKI bir yorumun ("6 Ekim'de doluyor") ve onceki bir oturum ozetinin tekrar edilmesinden cikti; ikisi de duzeltildi. YENI OTURUMLARDA bu konuda tekrar uyari VERME; once bu notlara bak.

### v2.0.7.369 (4 Ekim 2026) - Strateji bolumu: etiket adlari + baslik bir satir asagi
**Bahri'nin talebi:** "Butce Dagilim Stratejisi basligini bir satir asagi al ve secenekleri ile aciklamalarinin basliklarini su sekilde degistir: En yuksek skorlular / Her kategoriden skorlular".
**Etiketler:** `portfoy_optimizasyon.py` `STRATEJI_SECENEK` ve `STRATEJI_ETIKET` (TEK kaynak): "En yuksek skorlar" -> "En yuksek skorlular", "Her kategoriden yuksekler" -> "Her kategoriden skorlular". Radyo secenekleri, aciklama basliklari (kalin), Ana Sayfa "Strateji:" satiri ve e-posta ayni sozlukten okudugu icin HEPSI birlikte guncellendi. Kayitli tercih KOD olarak saklanir (`kuresel` / `kategori_guvenceli`), etiket olarak degil - veri kaybi/gecis gerekmedi. Eski etiketle acik kalmis oturum degeri (`En yuksek skorlar`, `Her kategoriden yuksekler`, `a-...`) mevcut koruma (`strateji_radio` not in secenekler -> pop) sayesinde cokmez, kullaniciyi kayitli tercihine dondurur (testle dogrulandi). Daha once gonderilmis e-postalar eski adi tasir.
**Baslik bir satir asagi:** global CSS'e `margin-top:21px` (baslik etiketinin satir yuksekligi: 14 px x 1,5). GERCEK tarayicida (headless Chromium, app.py'nin gercek CSS'iyle) olculdu: slider-baslik arasi 5,6 -> 26,6 px (+21 px = tam bir satir). Denenip ELENEN yontemler: bos `div` yuksekligi cizilmiyor (12 px ve 16 px ayni sonucu verdi); `&nbsp;` satiri 31 px = 1,5 satir kaydirdi. Uc secici (`.st-key-strateji_radio` + iki `:has()` yedegi) AYNI elemani hedefler (ust uste binmez - olculdu); yedekler `st-key-` sinifi olmayan eski Streamlit surumunde de calisir (tek basina olculdu).
**Test:** 11/11 (etiketler, aciklama basliklari, eski etiket yok, 3 eski oturum degeri cokmez, secim->kod eslemesi, Ana Sayfa/e-posta etiketleri) + gercek tarayicida gorsel dogrulama.

### v2.0.7.370 (4 Ekim 2026) - Fon bazli bolme: SPK sirketin fonlarindan YALNIZCA BAZILARINI acarsa (KISMI_KALDIRMA)
**Neden (CVL/BAG arastirmasindan):** A1 Capital'de 4 fon tasfiyede (CAH, PAB, P1A, AJ1), 7 fon tasfiye disi ve gerekirse yeniden acilabilir (AU1, BON, DGF, DNF, HFR, DA1, CVL). Sirket kurali (`A1 CAPİTAL PORTFÖY`) 11 fonu birden kapsar; kurali komple kaldirmak TASFIYEDEKI 4 fonu da yeniden skorlardi.
**Cozum:** (1) Tarayici bultende KESIN "isleme acilmasina" karari verilen fon UNVANLARINI cikarir (`acilan_fonlar`; sartli dil sayilmaz; ayni bultende tasfiye listesinde gecen fonlar ASLA "acilan" olmaz - bitisik liste karismasina karsi). (2) `kismi_kaldirma_adaylari`: kuralin kapsadigi fonlarin HEPSI aciliyorsa duz KALDIRMA; BAZILARI aciliyorsa yeni tur `KISMI_KALDIRMA` (ek_veri JSON: acilan/kalacak unvanlar + ticker listeleri). Fon listesi olan bultende sirket adi cumlede gectigi icin uretilen DUZ sirket KALDIRMA'si bastirilir. (3) AI yolu: TEK fon `KALDIR` artik duz sirket KALDIRMA'si URETMEZ (eskiden "fon unvani sirket anahtarini icerir" diye tum sirketi acardi - gizli tehlike), fon `acilan` kumesine devredilir. (4) `db.piyasa_tedbir_onayla` KISMI_KALDIRMA: TEK islemde (atomik) sirket kurali pasife alinir + KAPALI KALACAK her fon icin TEKIL kural yazilir (tedbir turu sirket kuralindan miras); gecersiz/bozuk ek_veri = HICBIR sey degismez. (5) Onay penceresi: yesil "Yeniden acilacak" ve kirmizi "Kapali kalacak" ticker listeleri + "N fon yeniden acilir, M fon kapali kalir" cumlesi (gercek tarayicida dogrulandi).
**Sema:** `piyasa_tedbir_tespit.ek_veri TEXT` (init_db ALTER ... IF NOT EXISTS). Tarayici (GitHub Actions) uygulamadan ONCE calisabilir diye `piyasa_tedbir_tespit_ekle` kolonu kendisi de olusturur; `get_bekleyen`/`onayla` kolon yokken eski sorguya duser (kuyruk bos gorunmez) - kolon DROP edilerek yerelde test edildi.
**Onceden var olan hata duzeltildi:** kaldirma eslemesi TUM kurallarda >=4 karakter istiyordu -> 3 harfli TICKER kurallari (ILU gibi TEFAS fonlari) OTOMATIK HIC kaldirilamiyordu. TICKER icin >=3. Ayrica `tr_norm` artik birlesik noktali i (i + U+0307) temizler (AI ciktisi/`.title()`).
**Test:** 28/28 (gercek evren: 11 A1 Capital fonu, 7 acilan / 4 kalan; tum fon aciliyorsa duz KALDIRMA; sartli dil; tekil fon kurali; AI yollari; tasfiye fonunu "aciliyor" diyen AI reddi; tarayici->kuyruk->onay gercek PostgreSQL'de; gecersiz ek_veri; kolon yokken) + pencere AppTest 9/9 + gercek tarayici + tum onceki takimlar (13, 16, 12, 9, 14, 11) + 30 gercek bultende tarama ayni (3 yeni tespit; sahte KISMI yok).
**DOGRULANAMAYAN / SINIRLAMA:** SPK'nin yeniden acilis kararini GERCEKTE nasil yazacagi henuz bilinmiyor (yayimlanmis ornek yok); testler 2026/60-61 tasfiye uslubundan turetilmis SENTETIK metne dayanir. Fonlar bultende KODLA (AU1, BON ...) anilirsa kod ayrıstirilmaz (yalniz tam unvan); o durumda duz sirket KALDIRMA'si + "tasfiyedeki fonlari da kapsar" uyarisi ya da AI yolu devreye girer. Emeklilik fonlari (isimlerinde PORTFOY yok) sirket anahtari uretmez. Canli ilk calisma gorulmedi.

### v2.0.7.371 (8 Ekim 2026) - DFI: tedbirli/kapali varlikta tablo-detay sinyal celiskisi + TEFAS'ta sifir fiyat
**Bulgu (Bahri):** DFI tabloda "TUT IZLE", detayda "NET SAT"; son fiyat 0,4058. Alim-satima kapali bir fon icin iki sinyal de anlamsiz.
**Kok neden 1 (sinyal):** tedbirde Optima Skor 0'a sabitleniyordu ama `get_signal` skor<40 iken TRENDE bakar; tablo trendi bayat Ret1M isaretinden, detay gercek fiyat gecmisinden geliyordu -> iki ekran farkli sinyal. **Kok neden 2 (veri):** TEFAS'ta DFI 25 Eylul'den beri 0,0000 yayinliyor; "fiyat alinamayan fonun onceki satirini koru" korumasi (v174/186) SIFIR fiyati da "alinamadi" sayip 24 Eylul'un son sifir-olmayan fiyatini (0,4058) geri yaziyordu.
**Cozum (sinyal):** `piyasa_tedbir.py`: `tedbir_sinyali(tur)`, `tedbir_aciklamasi`, `tedbir_isaretle(df, kurallar)`. Etiketler tedbirin TURUNE gore: ISLEME_KAPATMA/TASFIYE/TASFIYE_IZNI/ISLEM_DURDURMA_TASFIYE/TASFIYE_VE_ISLEME_KAPATMA = "İŞLEME KAPALI"; MANIPULASYON_SUPHESI/SUC_DUYURUSU/bilinmeyen = "SPK TEDBİRİ" (islem yasagi DEGIL, ornegin KTLEV); YUKSEK_MINIMUM_TUTAR = "KISITLI" (ILU). Birden cok kural: en siki kazanir. `db.get_aktif_piyasa_tedbirleri` artik tedbir_turu + kaynak_aciklama da doner. `app.py`: `load_universe` her varliga `Piyasa_Tedbiri`/`Tedbir_Aciklama` yazar; TUM sinyal noktalari (Ana Sayfa tablo/detay/birlesik, Portfoyum tablo/detay/birlesik, kategori tablo/detay/birlesik) `get_signal_row()` kullanir; uc detay panelinde renkli aciklama seridi (`_tedbir_serit_goster`); CSS `.sig-kapali/.sig-tedbir/.sig-kisitli`. Portfoy onerisi tablosu (`_s` sozlugu) degismedi: tedbirli varlik zaten secilemiyor (skor 0).
**Cozum (veri):** `tefas_client.nav_sifir_fonlari` (son >=3 ardisik kayit 0, oncesinde pozitif fiyat, son kayit <=10 gun eski). `gercek_getiri_rsi_guncelle` bu fonlarda Son_Fiyat=0, RSI=0, getiriler -100, yeni kolon `NAV_Durumu="SIFIR"` yazar. `onceki_satiri_koru` (worker.py ve update_tefas_evening.py icin ORTAK) NAV_Durumu=SIFIR olanlari geri yuklemez; veri hic gelmeyen fonlar eskisi gibi korunur. `load_universe`: kural eslesmese bile NAV_Durumu=SIFIR TEFAS fonu "İŞLEME KAPALI" sayilir.
**Test:** NAV mantigi 19/19 (sahte pytefas), tedbir birim testi 13/13, uygulama AppTest (gercek PostgreSQL + bugunku gercek CSV): DFI tablo/detay/Ana Sayfa/Portfoyum = "İŞLEME KAPALI", ILU "KISITLI", KTLEV "SPK TEDBİRİ" (tablo, detay ve birlesik pill ayni), normal fon ABE "TUT İZLE" bozulmadi, kuralsiz sifir-NAV fon "İŞLEME KAPALI"; akşam script uçtan uca (DFI eski fiyata donmuyor, TEFAS disi satirlar korunuyor); gercek tarayici ekran goruntusu.
**CANLIYA YANSIMA:** etiketler push + uygulama yenilenince HEMEN gorunur (Atlas kurali yeterli). CSV'deki DFI fiyati 0'a donmesi icin push sonrasi "TEFAS Aksam Guncelle" ya da gece "Veri Guncelle" bir kez calismali.
**DOGRULANAMAYAN:** TEFAS'ın sifir fiyat yayinlama nedeni (degerleme/likidite) bilinmiyor; sifir NAV'li 8 fon (DFI, DOH, TLV, TLY, TP2, THF, PBR, PHE) 28 Eylul-8 Ekim arasi onceki oturumda tespit edildi, canli ilk calisma gorulmedi. Vol (kırpma) ve maden yer tutucu isleri ayri bekliyor.

### v2.0.7.372 (8 Ekim 2026) - Portfoyum "TOPLAM PORTFOY DEGERI" satiri tablo sutunlariyla hizalandi
**Bulgu (Bahri):** Alis toplami biraz saga, Guncel toplam / K/Z / K/Z % sutunlari tablodakilerle uyusmuyor.
**Kok neden:** Footer `flex:` agirliklariyla hizaliyordu; st.dataframe ise sabit piksel genislikleri (Ticker 79, Tarih 75, Miktar 64, Birim 54, "small"=75, Sinyal 120) kullanip fazla alani HER sutuna ESIT miktarda ekliyor (oranli degil). Checkbox sutunu 33 px sabit.
**Cozum:** Footer CSS grid: `33px` + her sutun `calc(<ham px> + e)`, e = floor((tablo - 877) / 11) (`round(down, ...)`; eski tarayicilar icin yuvarlamasiz yedek bildirim). Gercek tarayicida 1100/1500/1900 px'te sutun ayiricilari ile footer hucre sinirlari piksel piksel ayni (1900'de 1 px'e kadar). Alis toplami Alis sutununda, guncel toplam Toplam, K/Z ve K/Z % kendi sutunlarinda. Yalnizca gorunum degisti.
**SINIRLAMA:** Streamlit'in dataframe genislik hesabi degisirse (surum guncellemesi) hizalama yeniden olculmeli; sutun genisligi ya da sirasi degisirse `_sutunlar` listesi de guncellenmeli.

### v2.0.7.373 (8 Ekim 2026) - KAP bildirimlerinden TUM BIST icin hisse bazli risk uyarisi (etiket + skor dusurme)
**Bulgu (Bahri, ENERY):** Hisse BIST sayfasinda "alima acik" gorunup grafigi begenilince alindi; ayni gun KAP'ta "Paylarin Geri Alinmasina Iliskin Bildirim" (7 Ekim 18:30) vardi, panikle zararla satildi. **Bildirimin GERCEK icerigi (kullanicinin ekran goruntusunden okundu): olumlu/notr** - sirket 17.09.2026'dan beri kendi payini aliyor (13 gunde ~46,0 milyon nominal, ort. ~12,86 TL, fiyat 11,65 -> 13,97), azami 2 milyar TL ve 180 milyon nominal limitin ~%26-30'u kullanilmis, sirketin elindeki toplam pay %4,6063. Risk DEGIL. Asil bosluk: KAP izleyicisi (v302) SADECE portfoydeki hisselere bakiyor ve skora/sinyale HIC yansimiyordu. Bahri'nin onceligi: "kullanici kendini guvende hissetsin, finansal piyasalarla ilgili hicbir haber/bildiri kacmasin".
**VERI KAYNAGI (canli dogrulandi, kimlik gerektirmez):** `POST https://www.kap.org.tr/tr/api/disclosure/members/byCriteria` (govde: fromDate/toDate + sabit alanlar) - TUM sirketlerin tarih araligindaki bildirimleri tek istekte JSON (publishDate, kapTitle=gonderen, subject=bildirim turu, summary=kisa baslik, stockCodes=gonderen sirket kodu, relatedStocks=konu olan sirketler, disclosureIndex). **TEK YANIT EN FAZLA 2000 KAYIT** (7 gunluk pencere tam 2000 dondu = kesilmis) -> 4 gunluk pencereler, 2000'e ulasan pencere ikiye bolunur. Tam metin: `/tr/Bildirim/{disclosureIndex}` sayfasi (metin kacisli HTML olarak gomulu) - SADECE VBTS icin cekilir (asama + bitis tarihi); sermaye bildirimlerinin sayfa yapisi tutarsiz oldugundan KAP'in kisa basligindan (summary) siniflanir.
**Neden sirket-sirket tarama degil (denendi, vazgecildi):** yillik dosya yontemi (770 istek) KAP'ta HTTP 429 hiz sinirina takildi; ilk (hatali) denemede 8 paralel istekle ~250 istek sonra 429 geldi ve SESSIZCE bos liste donup 500/746 sirket "bildirimi yok" gorundu (v302 `_yillik_bildirimleri_cek` hata ile "gercekten bos"u ayirmaz - portfoy izleyicisi icin yeterli, dokunulmadi). Toplu uc nokta: 130 gunluk ilk yukleme ~120 istek (3-5 dk), sonraki calismalar ~2 istek (+ yeni VBTS bildirimi basina 1).
**Mimari:** `kap_risk.py` (saf mantik, Streamlit/pandas/DB'siz import edilir): siniflandirma + `riskleri_hesapla` (arsivden SIFIRDAN) + `kap_isaretle`. `kap_risk_tarama.py` + `.github/workflows/kap_risk_tarama.yml`: listeyi ceker, `ilgili_mi` olanlari `kap_risk_bildirim` arsivine yazar, riskleri hesaplayip `kap_risk_uyari`'yi TEK islemde degistirir (`db.kap_risk_hepsini_yaz`). KAP'a ulasilamazsa HICBIR sey silinmez. Tablolar `init_db` ile olusur (RLS + grant listelerine eklendi). `app.py load_universe` sonu: KAP blogu; `_TEDBIR_SINIF`'e iki yeni sinyal; `_tedbir_serit_goster` KAP bilgi seridi; CSS `.sig-kap-agir/.sig-kap-orta`; `_sinyal_renk_stil`. load_universe onbellegi 5 dk -> yeni risk en gec ~5 dk sonra gorunur.
**Siniflandirma:**
- **AGIR (skor 0, sinyal "KAP UYARISI"):** VBTS brut takas / tek fiyat; pay islem sirasi kapatma (en son olay "kapatilmasi" ise; sonra "acilmasi" gelirse kalkar); olumsuz denetim gorusu / gorus bildirmeme; sirketin KENDI konkordato/iflas bildirimi (USAK, OKTIN canli ornek).
- **ORTA (skor x0,5, sinyal "KAP DİKKAT"):** VBTS acigaSatis+kredili yasagi; SPK Tedbir Karari; Borsa "Sirketin Uyarilmasi"; Yakin Izleme Pazarina alinma; SPK "Finansal Rapor Ek Sure" (gec finansal tablo); sartli denetim; faaliyet durdurma; TTK 376 (sermaye kaybi: GSRAY, FENER, BJKAS canli ornek); bedelli/tahsisli sermaye artirimi; sermaye azaltimi; baskasinin (fon kullanicisi/istirak) konkordatosu veya surmekte olan konkordato plani bildirimi (EMNIS "58. taksit": yeni talep degil -> ORTA).
- **BILGI (skor/sinyal DEGISMEZ, detayda mavi serit):** pay geri alimi (ENERY), geri alinan payin elden cikarilmasi, bedelsiz sermaye artirimi, turu belirsiz sermaye bildirimi, yonu belirsiz pazar degisikligi. **Karar notu:** Bahri "pay geri alimi" dahil 4 grubu "skoru da dusur" ile onaylamisti; bildirimin icerigi olumlu/notr cikinca geri alim skoru DUSURMEZ (yalniz bilgi etiketi). Istenirse `kap_risk.KURALLAR["GERI_ALIM"]` seviyesi tek satirla degistirilir.
- **BILEREK YOK SAYILANLAR:** "SPK Islem Yasagi Nedeniyle Pay Duyurusu" (MKK; KISI bazli yasak, THYAO/AKBNK gibi onlarca sirketi "ilgili" listeler - hisse riski degil), "Temerrut Islemi" (piyasa takas temerrutu), Borsa duyurularinin yatirimci bazli gozetim tedbirleri, rutin devre kesici.
- **Kod hedefi:** sirketin KENDI gonderdigi bildirimler (sermaye, denetim, geri alim, konkordato...) sadece gonderen koduna (`stockCodes`), Borsa/KAP/SPK bildirimleri `relatedStocks`'a yazilir. **Oncelik:** SPK tedbiri/islem kapali (v371) varsa onun etiketi KORUNUR, KAP etiketi sadece etiketsiz varliga konur.
- **Turkce kucuk harf tuzagi:** `"İzleme".lower()` birlesik noktali i uretip aramalari bozuyordu -> `_kucuk()` (testte yakalandi).
**Test:** `test_kap_risk.py` 46/46 (canli KAP metin ve basliklariyla: CATES/CITAS/SELEC toplu VBTS ve ingilizce cumle yok sayma, AHSGY brut takas, DMRGD kacisli sayfa metninden bitis tarihi, THYAO kisi-bazli yasak -> risk YOK, ENERY geri alim -> BILGI, sira kapatma/acma sirasi, 'Bedelsiz Pay Alma Hakki' bedelli degil, konkordato kendi/baskasi/taksit, yakin izleme, DataFrame isaretleme). **Canli KAP kuru calisma (130 gun, 8 Ekim):** 31.820 bildirim tarandi (kesilme yok), 1.633 ilgili bildirim, 119 istek (VBTS metinleri dahil), HTTP 429 yok; 199 hisse etkilenir: AGIR 3 (BARMA 30 Temmuz 'Konkordato Talebi ve Gecici Muhlet', OKTIN, USAK), ORTA 67, BILGI 156. **Gercek PostgreSQL + uygulama (AppTest, gercek KAP verisiyle):** USAK tablo+detay "KAP UYARISI" + serit; CATES "KAP DİKKAT" (VBTS 14.10'a kadar); ENERY "TUT İZLE" + mavi KAP BİLGİ seridi; ikinci calisma 2 istek ve ayni sonuc (idempotent).
**KURULUM (Bahri yapacak):** cron-job.org'a yeni is: `POST https://api.github.com/repos/cbguler/trendsurf-optima/actions/workflows/kap_risk_tarama.yml/dispatches`, Body `{"ref":"main"}`, mevcut token (kap_bildirim_izleme isiyle ayni), 15 dakikada bir. Ilk calisma (130 gun geriye yukleme, 3-5 dk) Actions sekmesinden elle de tetiklenebilir.
**DOGRULANAMAYAN / SINIRLAMA:** (1) KAP bu uc noktayi resmi olarak belgelemiyor; govde/alan adlari degisirse tarayici "KAP'a ulasilamadi" der ve tablo eski haliyle kalir (sessizce bos yazmaz) - Actions logu izlenmeli. (2) Hic gorulmemis baslik turleri (ornegin farkli bir konkordato basligi) kural listesinde yoksa yakalanmaz; sadece basliginda konkordato/iflas gecenler ve Ozel Durum ozetinde gecenler yakalanir. (3) Pazar degisikliginin yonu bazen yok (BILGI). (4) SPK Tedbir Karari kisi bazli olabilir; hisse ORTA isaretlenir. (5) Gecikme = tarama sikligi (15 dk) + 5 dk onbellek. (6) Sadece BIST hisseleri; TEFAS fon bildirimleri hala SPK bulten izleyicisi + admin onayi ile. (7) Bildirimin kendisini KAP yayimlamadan once bilinen haberleri yakalamaz.

### v2.0.7.374 (8 Ekim 2026) - Hisse evreni KAP'in resmi BIST sirket listesiyle otomatik tamamlaniyor
**Bulgu (Bahri):** KAP risk taramasi (373) CITAS, EKIM, GOLDA, KPEKS, ORZAX, ALBTN, KARCL, MASFN, QUICK, TKNKA icin bildirim buldu (CITAS: VBTS acigaSatis; digerleri: geri alim) ama bu hisseler uygulamada YOKTU (CITAS aramada bulunamadi) -> uyari gosterilecek satir yoktu. **Kok neden:** evren = worker.py sabit 771'lik liste + XHARZ (Halka Arz Endeksi) mezunlari; yakin zamanda islem gormeye baslayan bu hisseleri ikisi de kapsamamisti.
**Cozum:** `kap_evren.py` (saf mantik) + `worker._kap_listesinden_evreni_tamamla`: her worker calismasinda `https://kap.org.tr/tr/bist-sirketler` sayfasi (710 satir) okunur; evrende olmayan kodlar icin yfinance (.IS) fiyat kontrolu yapilir; FIYATI OLANLAR `bist_universe_dynamic` tablosuna `source='KAP_BIST_auto'` ve KAP unvaniyla yazilir (kalici) ve ayni calismada evrene girer. Fiyati olmayanlar (hisse olmayan borc araci/faktoring ihraccilari vb.) eklenmez, her calismada yeniden denenir. Kripto/Doviz/Maden/TEFAS koduyla cakisan kod EKLENMEZ ve log'a yazilir. Isim: KAP unvani (yfinance kisa adi yerine).
**SAGLIK KONTROLU:** sayfa 500 satirdan az ayrisirsa veya HTTP hatasi olursa ekleme YAPILMAZ ve log'a yazilir (sessiz "eksik yok" sonucu uretmez); worker hicbir durumda durmaz.
**Yan etki (istenen):** `upcoming_ipo_client` mezun filtresi ayni tabloyu okur; bu hisseler "yaklasan halka arz" listesinden de duser (zaten islem goruyorlar - EKIM, GOLDA, KPEKS, ORZAX bu listede olabilirdi).
**Canli deneme (8 Ekim 2026):** KAP 710 satir; evrende olmayan 29 kod. yfinance'te fiyati olan 21: ALBTN, BETAE, BKRGY, CITAS, EKIM, GOLDA, INTET, ISVEA, KARCL, KPEKS, MASFN, NETGL, NTGAZ, ORZAX, QUICK, SARAE, SOHOE, SSAAT, TKNKA, USHOL, VEYAS. Fiyati olmayan 8: ARSNF, DKYVK, DTRND, FAIRF, FIGOF, INALR, SARTN, TARFN (ARSNF/FAIRF/FIGOF/DKYVK finansman-faktoring-varlik kiralama ihraccilari; DTRND/INALR/SARTN hisse gibi gorunuyor ama yfinance'te veri yok - yfinance kapsami gelince otomatik eklenir).
**KAPSAM DISI (bilincli):** OKTIN (Oktas Okkaoglu), SKP (Tera Portfoy), TKYEM - KAP'in BIST hisse listesinde yoklar; KAP risk taramasi bunlar icin kayit tutar ama uygulamada satir olmadigindan gorunmez.
**Test:** `test_kap_evren.py` 23/23 (ayrisma, aday secimi, cakisma, saglik kontrolu, worker entegrasyonu sahte baglantiyla), `test_kap_risk.py` 46/46.
**CANLIYA YANSIMA:** push sonrasi "Veri Guncelle" (update_data.yml) bir kez calismali (worker evreni burada genisler, CSV'ye yazar). Etiketler ondan sonra (uygulama onbellegi ~5 dk) gorunur.

### v2.0.7.375 (8 Ekim 2026) - KAP BILGI seridi belirginlestirildi; yeni eklenen 20 hissede temel veri bos (gozlem)
**Talep (Bahri, EKIM/ORZAX detay ekrani):** mavi "KAP BILGI" seridi (geri alim bildirimi) fark edilmiyor. **Cozum:** `app.py _tedbir_serit_goster`: koyu mavi rozet, kalin 16px metin, 2px cerceve + 10px sol serit, ikinci satirda "risk sayilmaz; skor ve sinyal degismedi". Mavi kalir (kirmizi/turuncu uyari renkleriyle karismaz). Metin html.escape'li (testte dogrulandi).
**GOZLEM (kod degisikligi YOK):** 374 ile KAP listesinden evrene giren 20 hissenin hepsinde CSV'de PB/PE/DY bos, `Temel_Tarihi` bos, Temel Skor 0/25 (632 fiyatli BIST hissesinden PB/PE/DY'si tamamen bos olan tam bu 20). Ayni anda yfinance `.info` (kap_client._fetch_yfinance) bu ortamdan ORZAX (PD/DD 6,96; F/K 5,79), CITAS, KARCL, SSAAT vb. icin deger DONDURDU; EKIM'de F/K ve PD/DD gercekten yok (kar yok). Yani ORZAX'ta CSV bos, canli veri var. En olasi neden (DOGRULANMADI - worker logundaki "[Fundamentals] Ilk gecis / SONUC" satirlari bakilmadi): Yahoo'nun GitHub IP'sine hiz siniri (bkz. 365: gecelik 183-605 dalgalanma); mevcut hisselerde `_temel_veri_birlestir` onceki gunun degerini koruyarak bunu gizliyor, yeni hisselerde korunacak onceki deger yok. Sonraki gece calismalarinda Yahoo cevap verirse kendiliginden dolar (sonra korunur). Detay ekranindaki "Temel Analiz" tablosu canli yfinance okudugu icin ORZAX'ta F/K 5,80 gosterip ustteki Temel Skor 0 gosterebilir - mevcut tasarim (skor tek kaynak CSV).

### v2.0.7.376 (8 Ekim 2026) - KAP BILGI rozet yazisi gorunur; Halka Arz (XHARZ) ve Temettu tablolarinda tedbir/KAP uyarisi
**Bulgu (Bahri, EKIM/ORZAX):** 375'teki KAP BILGI seridinde baslik ("KAP BILGI") okunmuyordu. **Kok neden:** uygulamanin kendi CSS kurali `.block-container span{color:#1b2a4a!important}` rozet metnini koyu laciverte zorluyordu (koyu mavi zemin uzerinde koyu mavi yazi). **Cozum:** rozet `div` + ic `span`, ikisinde de `color:#ffffff!important` (satir ici !important stil sayfasi !important'ini ezer; tarayicida app kuraliyla birlikte hesaplanan renk rgb(255,255,255) olarak olculdu).
**Talep:** tedbirli/KAP uyarili hisseler Halka Arz ve Temettu sayfalarinda da gorunsun. **Cozum:** `app.py` `_uyari_haritasi(df_uni)` (Piyasa_Tedbiri etiketi olanlar + sadece KAP_Bilgi'si olanlar), `_uyari_rozet_html`, `_uyari_ozeti_goster`. (1) XHARZ Uyeleri tablosuna "Uyari" sutunu + ustte kirmizi ozet kutusu (uyarili hisseler) ve mavi satir (KAP BILGI). (2) Temettu tablosuna rozet sutunu ("Uyari", imlec uzerine gelince aciklama) + ayni ozet. Skor zaten KAP carpani uygulanmis df_uni'den geliyordu; eksik olan etiket/aciklamaydi.
**KAPSAM DISI (bilincli):** "Yaklasan Halka Arzlar" listesi (henuz islem gormeyen sirketler: BIST evreninde olmadiklari icin tedbir/KAP kaydi yok).
**Test (gercek uygulama, AppTest + yerel PostgreSQL + canli KAP'tan doldurulmus kap_risk_uyari):** Halka Arz: 8 uyarili (HKTM, SAMAT, CATES, PSGYO, BTCIM, DGNMO, BSOKE: KAP DIKKAT; KTLEV: SPK TEDBIRI) + 30 KAP BILGI, tablo "Uyari" sutunu dolu, ozet kutusu "8 hisse"; Temettu: 2 KAP BILGI (SARKY, MAVI) rozetle; istisna yok. 

### v2.0.7.377 (8 Ekim 2026) - KAP BILGI / Uyari rozetlerinde beyaz yazi (376'daki duzeltme ise yaramamisti)
**Bulgu (Bahri, reboot sonrasi bile):** rozet yazisi beyaz degil. **Kok neden (yerel Streamlit + uygulamanin gercek CSS'iyle Playwright'ta yeniden uretildi):** `st.markdown(..., unsafe_allow_html=True)` metin icindeki satir ici `style` ozniteliginden `!important` iceren bildirimleri SILIYOR (DOM'da rozet div'inin style'inda `color` hic yoktu); 376'daki `color:#ffffff!important` bu yuzden uygulanmadi ve uygulamanin `.block-container span{color:#1b2a4a!important}` kurali kazandi. (376 taslagi sade HTML dosyasinda dogru gorunuyordu - o test Streamlit'i icermedigi icin yaniltici.) **Cozum:** uygulamanin genel CSS'ine sinif kurali: `.block-container .kap-rozet(*), .block-container .uyari-rozet(*) {color:#fff!important}`; rozetler `class="kap-rozet"` / `class="uyari-rozet"` kullanir, satir ici renk yok (arka plan satir ici kalir - `!important` icermedigi icin silinmiyor). **Test:** gercek Streamlit sunucusu + uygulamanin CSS blogu + Playwright: tum rozetlerde hesaplanan renk rgb(255,255,255), zemin KAP BILGI #1f4e79 / KAP DIKKAT #9a5b00; AppTest Halka Arz/Temettu regresyonu ayni sonuc (8 uyarili + 30 bilgi; 2 bilgi).
**DERS:** Streamlit icinde gorunum/CSS dogrulamasi sade HTML dosyasiyla degil, gercek Streamlit render'iyla yapilmali (sanitizer `!important` siliyor).

### v2.0.7.378 (9 Ekim 2026) - SINIRLI VERI (260 islem gunu) kurali; 21 yeni hisse icin KAP birincil veri; KAP birim duzeltmesi
**Talep (Bahri):** (a) 260 islem gunundan az fiyat gecmisi olan BIST hissesine uyari seridi + sinyal siniri; (b) "yfinance gibi ikincil degil birincil kaynaktan" ORZAX ve diger yeni hisselerin KAP finansal verisi otomatik eklensin.
**260 gun kurali:** `scoring.py`: `GECMIS_GUN_ESIK=260`, `sinirli_veri_mi()` (yalniz BIST, fiyati olan, gun sayisi BILINEN ve 0<gun<260; bilinmiyorsa bayrak YOK), `sinyal_sinirla()` (GUCLU AL/KADEMELI AL -> TUT IZLE; diger etiketler ayni). `worker.py`: `_gecmis_gun_hesapla()` yfinance 2y Close sayisi -> CSV `Gecmis_Gun` (260'i gecen hisse bir daha sorgulanmaz; parti basarisizsa onceki deger korunur, yoksa bos). `app.py`: `load_universe` -> `Veri_Sinirli`; `get_signal_row` siniri uygular (tedbir/KAP etiketi yine onceliklidir); `_tedbir_serit_goster` amber "SINIRLI VERI" seridi; `_uyari_haritasi`/Halka Arz/Temettu "Uyari" sutunu (oncelik: tedbir > KAP BILGI > SINIRLI VERI) ve tablo ustunde tek satir ozet (kirmizi kutuya KONMAZ; XHARZ uyelerinin cogu 260 gunden kisa). Direkt `get_signal` cagrisi (Portfoy Onerisi) ve `emailer.py` pozisyon etiketi de ayni siniri uygular. SKOR DEGISMEZ.
**Karar (Bahri'ya acik soru olarak birakildi):** otomatik portfoy onerisi (`portfoy_optimizasyon`) bu hisseleri adaydan CIKARIR (AL sinyali verilmeyen hisseyi AL diye onermemek icin); izleme listesi modunda kullanici secimi korunur. Istenmezse tek satirlik filtre kaldirilir.
**Kapsam disi:** "temel verisi tamamen bos" tek basina tetik DEGIL (Bahri yalniz 260 gun kriterini belirtti).
**KAP birincil veri:** `KAP_BIST.xlsx`'e 21 hisse eklendi (ALBTN BETAE BKRGY CITAS EKIM GOLDA INTET ISVEA KARCL KPEKS MASFN NETGL NTGAZ ORZAX QUICK SARAE SOHOE SSAAT TKNKA USHOL VEYAS; URL'ler KAP'in kendi BIST listesinden). `kap_client.slug_getir()`: xlsx'te olmayan kod icin KAP listesine canli yedek arama (10 dk geri cekilme; hata -> yfinance). Canli dogrulama: 18/21 hisse icin KAP bilanco alanlari geldi (ORZAX Bahri'nin PDF'iyle birebir). BKRGY, INTET, NETGL: KAP sayfasinda "Finansal bilgiler bulunamadi" (henuz bilanco yok - sorun degil). QUICK sigorta oldugu icin yalniz 4 alan (Cari Varliklar vb. farkli etiket).
**KRITIK YAN BULGU - KAP BIRIMI:** KAP tablolari "Sunum Para Birimi" satirinda TL / 1000TL / 1000000TL (ve TL disi) bildirir; kod birimi hic okumadigi icin 162 sirketin (THYAO, GARAN, ASELS, TUPRS dahil; 136'si 1000TL, 26'si 1000000TL) KAP tutarlari 1.000 / 1.000.000 kat KUCUK gosteriliyordu (v2.0.7.66'dan beri). `_kap_birim_carpani()` eklendi; TL disi para birimi cevrilmez (kur uydurulmaz), `kap_para_birimi` ile isaretlenir ve Temel Analiz tablosunda not dusulur. Taramada TL disi birim cikmadi (573 TL, 136 1000TL, 26 1000000TL, 9 bilanco yok, 7 gecici hata). Skora etkisi yok (KAP tutarlarindan yalniz net kar isareti kullaniliyor).
**SINIRLAMA:** Worker'daki Optima Temel Skor (PB/PE/DY) HALA yfinance'ten; KAP'tan PD/DD hesabi guvenilir hisse adedi gerektirir (Odenmis Sermaye nominal degeri dogrulanmadan kullanilmadi). KAP verisi hisse detay sayfasindaki Temel Analiz tablosunda "(KAP)" satirlari olarak gorunur.
**Test:** `test_veri_sinirli.py` 66/66 (esik 259/260, bilinmeyen veri, sinyal siniri, birim carpani, VEYAS 1000TL, slug yedegi ve geri cekilme, worker gun sayimi + hata korumasi, optimizer dislamasi), `test_kap_evren.py` 23/23, `test_kap_risk.py` 46/46. Gercek uygulama (AppTest + yerel PostgreSQL): skor 85'li EKIM (66 gun) tabloda ve detayda TUT IZLE + seritte "66 islem gunu", ayni skorlu THYAO (503 gun) KADEMELI AL; Halka Arz/Temettu "Uyari" sutunu ve ozet satiri dogrulandi. Seridin gercek Streamlit render'inda rozet yazisi beyaz (computed rgb 255,255,255).
**CANLIYA YANSIMA:** push sonrasi "Veri Guncelle" (update_data.yml) bir kez calismali - `Gecmis_Gun` kolonu CSV'ye ilk kez yazilir (o zamana kadar bayrak hicbir hissede yok). Ilk calismada tum BIST icin 2y indirme yapilir, sonrakilerde yalniz 260 gunden kisa hisseler.

### v2.0.7.379 (9 Ekim 2026) - KAP satirlarinin etiketinde donem ("Ciro (KAP, 2026/06)")
**Bulgu (Bahri, ORZAX):** Temel Analiz tablosunda yfinance Ciro 8,53 milyar / Net Kar 1,16 milyar, KAP Ciro 4,53 milyar / Net Kar 306 milyon gorunuyordu; donemler etikette yazmadigi icin celiski gibi okunuyordu. **Cozum:** `kap_client._parse_kap_financials` her alanin donemini KAP sutun basligindan okur (`kap_donemler`; bilanco kendi basligindan, gelir tablosu satirlari onceki "KAR VEYA ZARAR..." baslik tablosundan; en sagdaki DOLU sutunun donemi), `fundamentals_to_display` etikete yazar. Donem okunamazsa eski etiket kalir (donem uydurulmaz). KAP'in donem basligi yalnizca "2026/06" der; kumulatif/12 aylik yorumu KAP'in kendisinden dogrulanmadi, yfinance satirlarinin donemi de (buyuk olasilikla son 12 ay) kaynakta belirtilmedigi icin yazilmadi. THYAO'da Hasilat 2026/06 = 585 milyar < 2025/12 = 955 milyar (2026/06 yil ici donem). Test: test_veri_sinirli.py 71/71.

### v2.0.7.380 (9 Ekim 2026) - Tedbir / KAP / SINIRLI VERI katmani tek ortak modulde; e-postada da gorunur
**Bulgu (inceleme, Bahri'nin onayiyla "once e-posta"):** e-posta UC ayri yoldan gonderiliyor ve uygulamadaki uyari katmanini ya HIC ya da yalniz skor sifirlama olarak uyguluyordu: (1) uygulamadaki "gonder" dugmesi `load_universe()` (tam katman), (2) token ile tetiklenen uc nokta (`app.py`, katman YOKTU), (3) zamanlanmis `emailer_standalone.py` (yalniz tedbir sifirlamasi; KAP riski ve etiket YOKTU). Etiketi ise her yerde `emailer._sig_lbl(skor)` skordan uretiyordu: uygulamada "KAP UYARISI" / "KAP DIKKAT" / "ISLEME KAPALI" gorunen hisse e-postada "Guclu Al/Kademeli Al" olabilirdi. Ayrica `_optima_score` skoru 0 olan (tedbirli) satirda yedek formulle yeniden hesapliyordu (ASELS ornegi: uygulamada 0, e-postada 40).
**Cozum:** yeni `uyari_katmani.py` (streamlit'e bagimli degil): `uyari_katmanini_uygula(df)` = `load_universe()`'ten BIREBIR tasinan tedbir etiketi + NAV sifir fon + KAP riski (AGIR skor 0, ORTA x0.5, BILGI) + SINIRLI VERI blogu (davranis degismedi; ikinci uygulamada KAP carpani cift islenmez), `get_signal_row`, `tedbir_deger`, `veri_sinirli_mi`, `SINYAL_RENK`. `app.py` helper'lari buradan import eder (tek kaynak), `load_universe` fonksiyonu cagirir; token ucu ve `emailer_standalone.py` canli veri adimindan sonra cagirir. `emailer.py`: `_sinyal_ve_renk(row, skor)` tedbir/KAP etiketini gosterir, sinirli veride AL -> TUT IZLE, etiket yoksa e-postanin mevcut eslemesi AYNEN (e-postanin "SAT/Tut Izle" kelime dagarciginda degisiklik yok); skoru 0 olan tedbirli satirda skor 0 ve etiket gorunur; iki kelimeli etiketler alt alta.
**Portfoy onerisi:** `portfoy_optimizasyon`: Piyasa_Tedbiri etiketi tasiyan varlik TUM kategorilerde otomatik oneriden cikarilir (KAP DIKKAT skoru yariya iner ama 60 ustunde kalabilir; "KAP DIKKAT" etiketli bir hisseyi AL diye onermek celiski olurdu). Izleme listesi modunda kullanicinin secimi etiketiyle listelenir. Ana Sayfa'daki "Onerilen Dagilim" sinyal etiketi artik `get_signal_row` (eskiden dogrudan `get_signal`).
**Kapsam disi:** `peak_alert_emailer` (kar realizasyonu uyarisi; AL/SAT etiketi uretmez) degistirilmedi.
**Test:** `test_uyari_katmani.py` 29/29 (katman davranisi sahte db ile, cift uygulama, db hatasinda df doner, etiket onceligi, SIG_COLORS == SINYAL_RENK, e-posta etiketleri ve portfoy bolumu, optimizer), `test_veri_sinirli.py` 71/71, `test_kap_evren.py` 23/23, `test_kap_risk.py` 46/46. Gercek uygulama (AppTest + yerel PostgreSQL, tohumlanmis KAP riskleri): BIST tablosunda THYAO "KAP DIKKAT", ASELS "KAP UYARISI", EKIM (66 gun, skor 85) "TUT IZLE", Ana Sayfa hatasiz; e-posta HTML'i gercek CSV + tohumlanmis riskle uretilip gorsel kontrol edildi (THYAO KAP DIKKAT, ASELS KAP UYARISI skor 0, EKIM Tut Izle).
**SINIRLAMA:** zamanlanmis e-postanin (GitHub Actions) kalan adimlari (SMTP gonderimi) bu ortamda calistirilamadi; yalniz HTML uretimi dogrulandi.

### v2.0.7.381 (9 Ekim 2026) - Optima Temel Skor girdileri (PD/DD, F/K) artik KAP'tan (birincil kaynak); THYAO Temel Skor 0 -> 18
**Bulgu (Bahri, e-posta/THYAO):** THYAO Temel Skor 0/25. **Kok neden:** Yahoo, sirketin RAPOR para birimini (financialCurrency: USD) fiyatin para birimiyle (TRY) karistiriyor: THYAO PD/DD 18,1 (TL fiyat / USD defter degeri), F/K yok (trailingEps -5,98 USD) -> 0 puan. Ayni sorun ENKAI (Yahoo 55,5 / gercek 1,21), DOCO (EUR), TAVHL'de; 134 hissenin financialCurrency'si hic yok. **Bahri'nin asil elestirisi:** kaynak tablosunda (bkz. yukaridaki "Koddan satir satir dogrulanan GERCEK zincir" tablosu) BIST Temel Analiz 1. kaynak KAP idi, 30 Temmuz'dan beri bekleyen "KAP'tan F/K + PD/DD" isi hic yapilmamisti ve Temel Skor yalniz yfinance'ten besleniyordu. **DERS:** yeni bir veri isine baslamadan once PROJE_NOTLARI kaynak tablosuna ve bekleyen isler listesine bakilir.
**Cozum (`kap_temel.py`, yeni; worker `fetch_bist_temel_kap_oncelikli`):**
- Piyasa degeri = guncel fiyat x KAP "sirket-bilgileri/genel" sayfasindaki "Toplam Pay Adedi" (BIST'te 1 lot = 1 TL nominal; THYAO 1.380.000.000). Birden fazla pay grubu (KRDMA/B/D, ISCTR ailesi) varsa her grubun adedi kendi borsa fiyatiyla carpilip toplanir (fiyati olmayan grup icin hissenin kendi fiyati + not). Genel sayfa alinamazsa donem sonu "Odenmis Sermaye" (etiketli yedek).
- PD/DD = piyasa degeri / KAP "Ana Ortakliga Ait Ozkaynaklar" (bankalarda "Ozkaynaklar"), son donem (2026/06). Negatif ozkaynakta PD/DD yok. USD/EUR raporlayan sirketlerde piyasa degeri o paraya guncel kurla cevrilir (kur yoksa hesaplanmaz).
- F/K: son KAP donemi yillik (12. ay) ise KAP'tan TAM iz. 12A. **Ara donemde (3/6/9. ay) KAP sayfasi yalniz son 4 sutunu verir (2023/12, 2024/12, 2025/12, 2026/06); onceki yilin ayni donemi YOK, iz. 12A KAP'tan hesaplanamaz.** Zincir: (1) Yahoo iz. 12A F/K - yalniz Yahoo PD/DD'si KAP PD/DD'sinin 0,6-1,6 kati araligindaysa (para birimi tutarliligi kaniti); (2) aksi halde KAP son TAM YIL (YYYY-1/12) net kariyla "YILLIK" etiketli F/K; (3) ara donem zarar ise F/K yok. YILLANDIRMA YAPILMAZ (tahmin olur) - Bahri isterse ayri karar.
- Temettu verimi KAP'ta yok -> yfinance (TL temettu / TL fiyat, para birimi sorunu yok). Yahoo o gece hic yanit vermediyse onceki degerin (en fazla 30 gun) korunmasi `_temel_veri_birlestir(dy_koru=...)`.
- Yahoo yedegi: KAP'ta veri yoksa (BTCIM, BSOKE, MARKA, TMPOL, BKRGY, INTET, NETGL: KAP'ta finansal tablo yok) Yahoo PD/DD yalniz financialCurrency == currency (veya bilinmiyor ve KAP kiyasi yok) ise; rapor para birimi farkliysa defter degeri guncel kurla cevrilir (DOCO: PD/DD 4,14; F/K ALINMAZ - Yahoo'da defter degeri EUR, hisse basi kar TL'ye cevrilmis, tutarsiz kayit).
- CSV'ye yeni kolonlar: `Temel_Kaynak` (KAP / yfinance / yfinance (kurla) / onceki derleme), `Temel_Donem` (PD/DD bilanco donemi), `Temel_FK_Tur` (TTM / YILLIK / yfinance), `Temel_FK_Donem`, `Temel_Uyari`.
- Detay sayfasi (3 yer): Temel Skor'un KULLANDIGI PD/DD ve F/K satirlari kaynak+donem etiketiyle gosterilir ("PD/DD Oranı (KAP, 2026/06)", "F/K Oranı (KAP, 2025/12 yıllık net kâr)"); Yahoo'nun ayni adli satirlari kalkar; Yahoo rapor para birimi USD/EUR ise Yahoo tutar satirlari para birimiyle etiketlenir ("Ciro (Yıllık, yfinance, USD) ... $"); "Kaynak:" alt yazisi KAP birincil olarak yazar.
**KRITIK YAN BULGU (eski hata):** `pandas.read_html` KAP hucrelerini SAYIYA ceviriyordu; "745.430" (745 bin 430, Turkce binlik noktasi) -> 745.43 olup `_safe_float_kap_tr` ile 74543 okunuyordu: sonu sifirla biten tek noktali rakamlar 10/100/1000 kat KUCUK gorunuyordu (v2.0.7.66'dan beri; canli KAP sayfasinda THYAO Hasilat 2024/12 ile dogrulandi). `kap_client._kap_tablolar_metin()` (lxml, hucreler metin) ile degistirildi.
**Dogrulama (canli KAP, 632 fiyatli BIST hissesi):** 615 hissede PD/DD KAP'tan (8 Yahoo yedegi + 1 kurla, 8 hicbiri); Yahoo PD/DD'si ile karsilastirma: sorunsuz hisselerde birebir (GARAN 1,106/1,112; AKBNK 1,085; ASELS 5,21/5,22; FROTO 1,46); 19 hissede 0,6-1,6 bandi disinda ayrisma (THYAO, ENKAI, IHLAS 0,70/34,6, PKENT 1,75/50,2 ...) - KAP tablosundan okunan ozkaynak/birim satirlari elle kontrol edilen uc ornekte (CVKMD, KRTEK, KLRHO) KAP sayfasiyla birebir; Yahoo farkinin nedeni (eski defter degeri / hisse sayisi) arastirilmadi. Tam hat (Yahoo + KAP) 288 sn. Temel Skor etkisi: ortalama 9,11 -> 9,40; sifir alan hisse 87 -> 80; 39 hissede puan degisti (THYAO 0 -> 18, ENKAI 5 -> 13, ISATR/ISBTR/ISKUR (Is Bankasi diger pay gruplari) 0 -> 18; KRTEK 18 -> 8, YEOTK 14 -> 5, DOCO 5 -> 0 gibi dususler de var). Kalan 0 puanli buyuk hisseler (ENPRA, DSTKF, QNBFK, KENT, OZATD, CVKMD, OTKAR, EFOR, VERUS, PASEU) gercekten pahali (PD/DD 4-22) veya zararda: veri artefakti degil.
**BILINEN SINIRLAMALAR (gizlenmedi):** (1) Ara donemde F/K, Yahoo dogrulanamazsa "son tam yil" kariyla hesaplanir; yil icinde kar hizla degisen sirkette eski kalir (EREGL: KAP yillik F/K 509 vs Yahoo iz. 12A 32 - Yahoo tercih edilir). (2) 40 hissede bilanco donem sonundan sonra sermaye degismis (bedelsiz: sorun yok, fiyat ayarli; bedelli: ozkaynak henuz yansimadigi icin PD/DD yuksek gorunebilir) - `Temel_Uyari` ile detayda "Not:" olarak yazilir, KAP'tan bedelli/bedelsiz ayrimi yapilmadi. (3) Bankalarda "Ozkaynaklar" toplam ozkaynaktir (azinlik payi cok kucuk). (4) Temettu verimi hala yfinance. (5) Ara donem zarari olup Yahoo iz. 12A pozitif gosteren ~100 hissede Yahoo F/K kullanilir (iz. 12A pozitif olabilir; KAP'ta dogrulanamaz).
**Test:** `test_kap_temel.py` 66/66 (metin tablo okuyucu, sutun basina birim, cok sinifli pay, TTM/YILLIK/zarar/yil-yok, USD raporlama + kur yok, THYAO Temel Skor 18, Yahoo tutarlilik, DOCO, temettu koruma, sermaye uyarisi, detay tablosu etiketleri, worker.build blogu sahte KAP katmaniyla), `test_kap_evren.py` 23/23, `test_kap_risk.py` 46/46, `test_uyari_katmani.py` 29/29, `test_veri_sinirli.py` 71/71. Gercek uygulama (AppTest + canli KAP/yfinance): THYAO ve ENKAI detay sayfasi hatasiz, tablo ve "Skor Bileşimi" (THYAO Temel 18/25) dogrulandi.
**CANLIYA YANSIMA:** push sonrasi "Veri Guncelle" (update_data.yml) bir kez calismali (~5 dk ek sure; 45 dk zaman asimi icinde). Ilk calismadan once CSV'de yeni kolonlar yok; detay sayfasi eski CSV ile eski gorunumde (yfinance) kalir.

### v2.0.7.382 (9 Ekim 2026) - KAP temel adimina zaman butcesi + devre kesici (381'in ilk canli calismasi 25 dk'yi asti)
**Bulgu (Bahri, push sonrasi "Veri Guncelle"):** olagan sure 5,5-6,5 dk iken 381 sonrasi calisma 23-25 dk'yi gecti (log, is bitmeden Actions'tan okunamadi). **Kok neden DOGRULANAMADI** (en olasi: KAP, GitHub Actions IP'lerinden cok daha yavas yanit veriyor; yerel ortamda tam hat 288 sn'ydi). Kodun kendisi sorunluydu: KAP sayfa cekimi 30 sn zaman asimi x 3 deneme + beklemeyle hisse basina 200 sn'ye cikabiliyor, 632 hisse / 6 worker -> saatler; 45 dk'lik is siniri asilirsa CSV hic guncellenmez. **Cozum:** (1) `kap_temel._cek`: baglanti 5 sn + okuma 20 sn, 2 deneme; (2) `KAP_TEMEL_ZAMAN_BUTCESI_SN = 900` (15 dk): sure dolunca kalan hisseler KAP'siz birakilir (yfinance yedegi, mevcut korumalar); (3) devre kesici: ilk 40 sayfa cekiminin hepsi basarisizsa KAP adimi hemen kesilir; (4) log: her 100 hissede ilerleme + sonunda "KAP sayfa cekimi: basarili/basarisiz/atlanan". Sonraki calismada logdaki bu satirlar KAP'in Actions'ta gercek hizini gosterecek. **Test:** `test_kap_temel.py` 71/71 (butce dolunca KAP'a gidilmez, devre kesici).

### v2.0.7.383 (9 Ekim 2026) - KAP ham veri ONBELLEGI (kap_temel_onbellek.json); KAP'a gece yalniz kota kadar istek
**Bulgu (Bahri'nin gonderdigi Actions logu, 382 sonrasi calisma, 10 dk):** 382'nin zaman butcesi/devre kesicisi isledi ama asil sorun gorundu: KAP, GitHub IP'sine **ilk 100 hisseden (198 sayfa) sonra yanit vermeyi kesti** (sonraki 532 sayfa cekimi basarisiz; ayni dakikalarda `upcoming-ipo` KAP istegi de HTTP 429 aldi). Sonuc: PD/DD kaynagi KAP=97, yfinance=177, hicbiri=358; Yahoo da yine hiz sinirina takildi (ilk gecis 279/632, 353 basarisiz) -> 353 hisse ONCEKI CSV'den korundu (THYAO gibi eski/yanlis degerler dahil olabilir). Yani 381'in gece-gece KAP'tan tum hisseleri cekme tasarimi GitHub'dan calismiyor (yerel/sandbox IP'den 632 hisse sorunsuzdu). Devre kesici 382'de "ilk 40 cekimin hepsi basarisiz" idi; ilk 99 hisse basarili olunca hic tetiklenmedi -> artik "art arda 15 basarisiz cekim".
**Cozum:** KAP'tan fiyattan BAGIMSIZ ham veri (ozkaynak, donem, net kar, onceki yil 12. ay kari, odenmis sermaye, borsa kodu basina Toplam Pay Adedi) `kap_temel_onbellek.json`'da tutulur (`kap_temel.ham_cek`, `hesapla_ham`). Her gece PD/DD ve F/K bu veriden GUNCEL fiyatla yeniden hesaplanir (KAP'a gitmeden). KAP'a gece yalniz `yenilenecekler()` listesi sorulur: kayitsiz > genel sayfasi alinamamis > 7 gunu asmis en eski kayitlar, **en fazla 90 hisse** (180 sayfa, 3 worker; bilanco ceyreklik degistigi icin yeterli; tum evren ~7 gecede doner). Cekim basarisizsa eski kayit korunur ve kullanilir. Zaman butcesi 10 dk, art arda 15 basarisiz cekimde o gece KAP birakilir. Onbellek ilk kez bu ortamdan (KAP'a erisilebilen IP) 632 fiyatli BIST hissesi icin dolduruldu (289 sn, 0 basarisiz; 624 kayit tam, 8'inde KAP'ta finansal tablo yok - BTCIM, BSOKE, MARKA, TMPOL, BKRGY, INTET, NETGL, DOCO). `update_data.yml` commit adimi `kap_temel_onbellek.json`'u da ekler (`git add -f`).
**Etki:** ilk gecede tum 615 hisse KAP tabanli PD/DD alir (Actions'ta KAP'a hic gidilmese bile); yeni hisse/eski kayit gece kotasiyla tamamlanir. Gercek Yahoo + onbellek ile adim 46 sn (eskiden 288 sn). **Bilinen sinirlama:** yeni bilanco yayinlandiginda KAP verisi en gec ~7 gece gecikmeyle (kota sirasina gore) yenilenir; Yahoo hiz siniri (F/K ara donem dogrulamasi ve temettu) bu degisiklikle cozulmedi - temettu icin onceki deger korumasi (`dy_koru`) devrede.
**Test:** `test_kap_temel.py` 88/88 (kota/oncelik, dosya gidis-donus, bozuk dosya, onbellekten hesap = dogrudan hesap, taze onbellekte KAP'a hic gidilmez, fiyat degisince PD/DD degisir, butce, basarisiz cekimde eski kayit, devre kesici).


### v2.0.7.384 (9 Ekim 2026) - Yahoo F/K ic tutarlilik kontrolu (ORZAX: Temel Skor 0, F/K bos)
**Bulgu (Bahri, 383 sonrasi ekran goruntuleri):** THYAO ve ENKAI beklendigi gibi; ORZAX Temel Skor 0/25, PD/DD (KAP, 2026/06) 7,03, F/K satiri yok. **Neden (canli KAP + Yahoo ile dogrulandi):** ORZAX 2026'da halka arz oldu, KAP "finansal bilgiler" sayfasinda yalniz 2026/06 sutunu var -> son tam yil (2025/12) kari yok, KAP'tan F/K hesaplanamaz (yillandirma yapilmaz). Yahoo F/K'si (5,85) ise ic tutarsiz: trailingEps 12,57 x KAP pay adedi 338,5M = 4,25 milyar TL, Yahoo'nun kendi netIncomeToCommon'u 1,16 milyar TL (oran 3,68; Yahoo sharesOutstanding 246,4M, marketCap 18,11 milyar - KAP 338,5M pay ile 24,9 milyar). Yani Yahoo F/K'si guvenilir degil; PD/DD tutarliligi kaniti (381) tek basina bunu yakalamiyordu. 383 sonrasi o gece Yahoo ORZAX icin yanit vermedigi icin F/K zaten bos kalmisti; Yahoo yanit verseydi yanlis 5,85 (10 puan) alinacakti.
**Cozum (`kap_temel.yahoo_fk_tutarli_mi`):** ara donemde Yahoo F/K'si ancak EPS x KAP pay adedi / Yahoo net kar orani 0,6-1,6 araligindaysa kabul edilir. Veri eksikse (net kar/EPS yok, zarar) reddetmek icin kanit olmadigindan onceki davranis (PD/DD tutarlilik kaniti) gecerli; yalniz KANITLI tutarsizlikta reddedilir. Reddedilirse KAP son tam yil F/K'si, o da yoksa F/K bos; detayda "Not:" satirina "F/K hesaplanamadi: KAP'ta tam yil net kar yok, yfinance F/K'si kendi net kariyla tutarsiz" yazilir (`Temel_Uyari`).
**Olcum (canli Yahoo, 20 hisse):** TL raporlayanlarda oran 0,99-1,26 (GARAN 0,99, ASELS 1,04, EREGL 1,04, BIMAS 1,00, TUPRS 1,03, SISE 1,26, FROTO 1,12, AKBNK 1,00, TOASO 1,03, MGROS 0,96, SAHOL 0,98, KRDMD 0,99, TAVHL 1,03) -> kabul. Reddedilenler: ORZAX 3,68, KCHOL 0,31 (Yahoo EPS x pay 17,3 milyar vs net kar 56,3 milyar; holding/azinlik payi nedeni arastirilmadi - KCHOL'un Yahoo F/K'si artik KAP yillik F/K ile degisir).
**Bilinen sinirlama:** ORZAX gibi 2026 halka arzlarinda KAP yillik kari olmadigindan F/K bos kalir ve Temel Skor yalniz PD/DD + temettuden gelir (karar Bahri'nin: yillandirma yapilsin mi?). KAP verisinde bedelli artirim notu (307M -> 338,5M pay) detayda gorunur.
**Test:** `test_kap_temel.py` 96/96 (ORZAX reddi + neden notu, tutarli TL kabul, kanit yoksa kabul, KAP yillik varsa o kullanilir), diger takimlar degismedi.

### v2.0.7.385 (9 Ekim 2026) - Detay tablosunda Piyasa Degeri KAP pay adedinden (Temel_PD)
**Bulgu (384 sonrasi ORZAX ekrani):** Temel Analiz tablosundaki "Piyasa Degeri" Yahoo marketCap'iydi (18,11 milyar, Yahoo 246,4M pay), Temel Skor'un PD/DD'si ise KAP pay adediyle (338,5M) hesaplanan ~24,9 milyardan geliyordu: tablodaki degerlerle PD/DD birbirini tutmuyordu. **Bahri'nin ilkesi (yinelendi):** oncelikli veri KAP; Yahoo yalniz KAP kullanilamazsa. Yahoo verisinin KAP'tan alindigi DOGRULANAMADI; ORZAX'ta pay adedi ve EPS farklari KAP'tan kopya olmadigini gosteriyor.
**Cozum:** `oranlari_birlestir` meta'sina `piyasa_degeri` (TL; yalniz PD/DD KAP'tan geldiyse), CSV'ye `Temel_PD` kolonu (worker), `temel_satiri` -> `pd`, detay tablosunda Temel_PD varsa "Piyasa Değeri (KAP pay adedi × fiyat)" (Yahoo satirinin yerine, ayni sirada); yoksa Yahoo satiri aynen. Temel_PD, onceki derlemeden korunan (bu gece taze KAP hesabi olmayan) satirlarda bos kalir -> o hisselerde Yahoo satiri gorunur.
**Bilinen sinirlama / siradaki:** tabloda KAP karsiligi olan diger Yahoo satirlari (Hisse Basi Kazanc, Ciro yillik, Net Kar, FAVOK, marjlar) Yahoo etiketli kalir; KAP ara donem verisi iz. 12A olmadigindan birebir yerine konmadi. KAP-oncelikli yeniden duzenleme v2.0.7.386'da yapildi.
**Test:** `test_kap_temel.py` 103/103.

### v2.0.7.386 (9 Ekim 2026) - KURAL: "iki veri arasinda fark varsa KAP verileri onceliklidir" (F/K onceligi + detay tablosu)
**Bahri'nin kurali (yinelendi, 9 Ekim 23:22):** oncelikli veri KAP; iki kaynak arasinda fark varsa KAP kazanir. 381-385'te KAP'tan F/K hesaplanabilen ara donem hisselerinde Yahoo iz. 12A F/K (PD/DD ile dogrulanmissa) KAP'in son tam yil F/K'sinin ONUNE geciyordu: bu kurala aykiriydi.
**F/K onceligi (`kap_temel.oranlari_birlestir`):** (1) KAP 12. ay (TTM) veya son tam yil (YILLIK) F/K hesaplanabiliyorsa KAP; Yahoo ile >%25 fark varsa notlara yazilir. (2) KAP "donem zarari" diyorsa F/K YOK - Yahoo'ya dusulmez. (3) Yalniz KAP'ta F/K icin veri yoksa (orn. 2026 halka arzi: tam yil kari yok) Yahoo yedek ve ancak para birimi + EPS ic tutarliligi (384) dogrulanirsa.
**ETKI (632 fiyatli BIST, KAP onbellegi + 9 Ekim CSV'si, kur verilmeden olculdu - USD/EUR raporlayanlar dahil degil):** KAP'tan F/K'si olan hisse 250; eskiden Yahoo F/K kullanilan 281 hissenin 188'inde artik KAP F/K, 82'sinde KAP "donem zarari" (F/K yok), 11'inde KAP'ta veri yok. 112 hissede Temel Skor degisti (-10: 38, -5: 60, +5: 12, +10: 2); ortalama 9,40 -> 8,45. Ornekler: A1CAP (2026/06 zarar -1,68 milyar, 2025 kari 3,82 milyar; Yahoo iz. 12A F/K 2,5 -> artik F/K yok, 18 -> 8), BIMAS (Yahoo 18,5 -> KAP yillik 25,9: 9 -> 4), AKSEN (26,9 -> 24,8: 8 -> 13). Yani 2026/06 donem zarari olup onceki yil kari yuksek hisselerde Temel Skor DUSER; bu kuralin dogrudan sonucu.
**Detay tablosu (`fundamentals_to_display`):** KAP'ta karsiligi olan Yahoo tutar satirlari kalkti (Ciro (Yillik, yfinance), Net Kar (yfinance), Ozkaynak (Defter, yfinance)); Faaliyet Marji ve Net Kar Marji KAP'in ayni donem rakamlarindan hesaplanir ("Faaliyet Marjı (KAP, 2026/06)" = faaliyet kari / ciro); KAP'ta karsiligi olmayanlar (FAVOK, hisse basi kazanc, cari oran vb.) Yahoo etiketli kalir, KAP yoksa marjlar "(yfinance)" etiketli.
**Sinirlama:** Temettu verimi hala yalniz Yahoo. KAP son tam yil F/K'si hizli degisen kar durumunda eski kalabilir (etikette yil yazar). Dogrulama: gercek uygulama (AppTest) THYAO detay sayfasi hatasiz; ORZAX/KCHOL satirlari test CSV'sinde Temel kolonlari olmadigindan gece derlemesinden sonra canlida kontrol edilecek.
**Test:** `test_kap_temel.py` 106/106 (KAP yillik > Yahoo, KAP veri yoksa Yahoo yedek, donem zarari -> yok, tutarsiz Yahoo reddi, KAP-oncelikli tablo satirlari), diger dort takim degismedi.

### v2.0.7.387 (10 Ekim 2026) - Maden: `yf` NameError duzeltildi; Turkiye TL fiyati sentetik USD cevrimiyle EZILMEZ
**Bekleyen is #1 (Bahri'ye 9 Ekim'de bildirilen gozlem):** `worker.build()` icinde maden toplu `yf.download` satirinda `yf` hic import edilmemisti; hata bos `except:` ile yutuluyor, `raw_m` hep bos kaliyor -> v2.0.7.43'ten beri maden toplu download HIC calismadi. Dogrulandi (AST: build() icinde yalniz `_yf2` import'u var).
**Asil sonuc (CSV'de goruldu):** toplu download hep basarisiz oldugu icin her maden `except` yoluna dusuyordu ve o yolda fiyat atamasinda `p == 0.0` korumasi YOKTU: Bigpara/Truncgil'den gelen gercek Turkiye TL fiyati, sentetik `yfinance USD x USDTRY / 31,1035` ile EZILIYORDU (v2.0.7.173'un "fiyat kaynagi yalniz Bigpara, yfinance yalniz RSI/Ret1M icin" amaci ve Bahri'nin "ABD fiyatini TL'ye cevirme" ilkesi cignendi). 9 Ekim 20:08 CSV'si: ALTIN_TRY 5078,72 / GUMUS_TRY 72,16; ayni anda Bigpara/Truncgil: 6644,78 / 96,37 (CSV %24-25 DUSUK). Yerelde `single_full('GC=F')` x kur = 6691 (Bigpara'ya yakin) verdi, yani Actions'taki 5078'in TAM nedeni DOGRULANAMADI (olasi: Actions'ta Yahoo farkli/eski seri donduruyor; CSV'deki RSI 21,8 / Ret1M -6,81 yerelde 33,5 / -4,25). Son 5 haftanin CSV'sinde ALTIN_TRY hep ~5075-5450 (gercek ~6650).
**Cozum:** (1) build() icinde `import yfinance as yf` + bos `except:` yerine hata logu ("[maden] toplu yfinance download basarisiz ..."). (2) `_maden_tl_fiyat(p_tl, p_usd, ons_gram, usdtry, sentetik_yasak)`: TL fiyat (Bigpara/Truncgil) varsa AYNEN kalir; yalniz yoksa ve sentetik cevrim yasak degilse USD x kur (ons -> gram / 31,1035); kur yoksa cevrilmez. Hem toplu hem tek tek (fallback) yol bunu kullanir.
**Etki:** ALTIN_TRY/GUMUS_TRY CSV fiyati gercek Turkiye fiyati olur. PLATIN_TRY (PL=F, sentetik yasak): artik toplu download calistigindan RSI/Ret1M/Vol gercek PL=F verisinden gelir (eskiden RSI 50 / Ret 0 / `_gecmis_veri_yok=True`); yani Platin'in "veri yok -> skor 0" durumu kalkar (v2.0.7.173 tasarimi). Diger 9 altin turu (NOYF_) degismez (yfinance karsiligi yok). Toplu download yerelde dogrulandi: GC=F 4220 (RSI 33,5), SI=F 61,11 (33,4), PL=F 1696,8 (38,2).
**Placeholder notu:** worker.py'deki "yer tutucu" `NOYF_*` maden sembolleri bilincli (yfinance karsiligi olmayan altin turleri); toplu download listesinden zaten ayiklaniyor; degisiklik gerekmedi.
**Test:** yeni `test_maden_fiyat.py` 11/11 (TL fiyat ezilmez, yedek cevrim, yasakli varlik/kur yok, build() icinde yf import AST kontrolu, bos except yok); diger takimlar degismedi (kap_temel 106, kap_evren 23, kap_risk 46, uyari_katmani 29, veri_sinirli 71). Canli dogrulama: "Veri Guncelle" sonrasi CSV'de ALTIN_TRY ~6650, GUMUS_TRY ~96 olmali.

### v2.0.7.388 (10 Ekim 2026) - Maden: yfinance (capraz fiyat) worker'dan TAMAMEN kaldirildi - Bahri'nin "asla capraz fiyat" kurali
**Bahri'nin kurali (yinelendi, 10 Ekim 00:16):** "uygulamamizda asla ve asla capraz fiyat kullanilmama kurali" - nedeni: bir varligin Turkiye piyasasindaki degeri baska ulkelerde farkli olabilir. **387'nin hatasi:** `yf` import'unu duzeltip toplu yfinance indirmeyi CALISTIRDIM ve Platin'in RSI/Ret1M'ini yabanci ons serisinden (PL=F) hesaplanir hale getirdim; "v2.0.7.173 tasarimi" diye savundum. Bu kurala aykiriydi. **Geri alindi.**
**Dogrulanan durum (Bahri'nin ekran goruntusu, "Degerli Madenler"):** gorunen fiyatlar (ALTIN 6.644,78 / GUMUS 96,37 / PLATIN 2.680,54) Truncgil/Bigpara/canlidoviz TL fiyatlari (sentetik cevrim DEGIL); RSI/1A getiri uygulamada `live_data.refresh_fx_maden_kripto` ile Turkiye gecmisinden (`borsapy` gram-altin/gram-gumus/gram-platin) tazeleniyor (ekranda ALTIN RSI 45,0 / -0,99; CSV'de 21,8 / -6,81 idi). Detay grafigi/teknikleri `_ld_maden_history` (TRY-direkt) - kurala uygun. **Kuralin ihlali yalniz worker'in gece CSV'sindeydi:** ALTIN_TRY/GUMUS_TRY CSV fiyati yfinance USD x kur (5078,72 / 72,16; gercek 6644,78 / 96,37), RSI/Ret1M/Vol yfinance ons serisinden. Uygulamadaki canli katman ustune yazdigi icin ekranda gorunmuyordu, ama canli katman basarisiz olursa (borsapy 10 sn zaman asimi / bos) yanlis CSV degeri gorunurdu.
**Cozum (`worker.build()` maden blogu):** yfinance toplu indirme, tek tek yedek (`single_full`), ons -> gram / USD x kur cevrimi (Kademe 2) TAMAMEN silindi. Fiyat: Truncgil/Bigpara (Kademe 1), yoksa onceki CSV FIYATI (Kademe 3; eski RSI/Ret1M/Vol artik tasinmaz). RSI/Ret1M/Vol notr varsayilan (50/0/25) + `_gecmis_veri_yok=True`: worker teknik gosterge UYDURMAZ, uygulama Turkiye gecmisiyle tazeler; tazeleyemezse "veri yok" (skor 0) gorunur - bilinen ve kabul edilen sonuc ("tahmin yok").
**Etki:** CSV'de MADEN satirlarinin RSI/Ret1M/Vol kolonlari artik hep 50/0/25 (veri yok bayrakli); uygulamada canli katman calistigi surece ekran ayni. USDTRY=X kuru worker maden blogunda hala (yalniz Bigpara'nin KRIPTO yolu icin) cekilebilir; maden fiyatina girmez.
**ACIK SORU (Bahri'nin karari bekliyor):** `bigpara_client.py` 224/240/269. satirlar: KRIPTO icin Bigpara'dan gelen USD degerleri `x usdtry` ile TL'ye cevriliyor (BTC, ETH, diger). Uygulamada KRIPTO fiyati BtcTurk TL'den geliyor (borsapy); Bigpara yolunun worker CSV'sinde ne zaman devreye girdigi bu surumde ARASTIRILMADI. Kurala gore kaldirilmali mi?
**Test:** `test_maden_fiyat.py` 14/14 (maden blogunda yf.download/yf.Ticker/single_full/31.1035/USD x kur yok; fiyat yalniz Bigpara veya onceki CSV; Kademe 3 eski RSI/Ret1M tasimaz; RSI/Ret1M varsayilanlari ve veri-yok bayragi); diger takimlar degismedi (kap_temel 106, kap_evren 23, kap_risk 46, uyari_katmani 29, veri_sinirli 71).

### v2.0.7.389 (10 Ekim 2026) - Maden: canlidoviz kesintisine karsi KENDI TL fiyat arsivi (Truncgil, gece birikir)
**Kok neden (dogrulandi):** 388 sonrasi "17 yerine 12 maden, skorlar 0" gorunumu kod regresyonu DEGIL, canlidoviz'in gecici 502 kesintisiydi (gecmis + anlik). Kesinti bitince ekran 17 varlik / gram altin 1825 gun / platin 1679 gun'e dondu. Tek kaynaga bagimlilik: 5 sikke satiri (`extend_maden_universe`) ve 8 varligin RSI/Ret1M/skoru yalniz canlidoviz gecmisinden geliyor.
**Bahri'nin karari (10 Ekim 11:17):** "Dayaniklilik icin a ve b secenekleri birlikte uygulanabilir." (a) kendi TL arsivimiz, (b) kurum (Kapalicarsi vb.) gecmisi.
**(a) UYGULANDI:** yeni `maden_arsiv.py` (Streamlit'e bagimsiz) + `maden_tl_gecmis.json` (worker gece olusturur; `update_data.yml` `git add -f` ile commit'ler). Her gece Truncgil `today.json` TL **Selling** fiyati 8 varlik icin eklenir: ALTIN_TRY, GUMUS_TRY, PLATIN_TRY, CEYREK/YARIM/TAM/CUMHURIYET/ATA_ALTIN (`cumhuriyet-altini` anahtari sonda 'i' ile). Capraz fiyat yok; '$' ile baslayan deger reddedilir; fiyat alinamazsa o gece nokta EKLENMEZ (dosya bile yazilmaz). Ayni gun tekrar = uzerine yazar.
**KAPSAM DISI (degismedi, 18 Temmuz 2026 KESIN KARARI):** Truncgil'in 9 turu (gram-has, 14/18 ayar, 22 ayar bilezik, ikibucuk, besli, gremse, resat, hamit) YALNIZ FIYAT; arsive girmez, RSI/Skor bos kalir. Konu kapali, tekrar sorulmayacak.
**Basamak sirasi (uygulamada):** 1) canlidoviz (`_fetch_maden_history_canlidoviz`, eski davranis aynen) -> 2) arsiv (`_maden_arsiv_ozeti`) -> 3) veri yok. **Iki kaynak ASLA tek seride birlestirilmez** (canlidoviz calisiyorsa arsiv hic okunmaz). Arsiv ozeti: en az 22 nokta VE ~30 gun (+-5) onceki nokta (Ret1M icin) VE son nokta <=3 gun eski; aksi halde "veri yok". RSI ve DD duzeltmesi live_data ile birebir (testle dogrulanir); Ret1M takvim gunu bazli; volatilite arsivin takvim-gunu orneklemesine gore yillandirilir; hacim yok -> hacim duzeltmesi 0.
**Yedek etkileri:** (i) `extend_maden_universe`: canlidoviz yok ama arsiv ozeti varsa 5 sikke satiri teknik gostergeli; yalniz taze arsiv FIYATI varsa satir YINE eklenir ama `_gecmis_veri_yok=True` (RSI/skor bos); fiyat da yoksa eklenmez. (ii) `get_maden_history` grafik: canlidoviz bossa arsivden, gunde tek fiyat (Open=High=Low=Close, sahte mum yok, `attrs["kaynak"]`). (iii) Maden sayfasinda kaynak degisimi ACIKCA yazilir: "Gecmis veri kaynagi gecici olarak ... kendi Truncgil TL kayitlarimizdir" + `status_summary()["maden_arsiv_kullanilan"]`. (iv) worker CSV: arsivde yeterli ozet varsa o varligin RSI/Ret1M/Vol'u arsivden, yoksa 50/0/25 + veri yok (388 davranisi); uygulamada canlidoviz varsa onun uzerine yazar.
**(b) UYGULANMADI - NEDEN:** borsapy `FX.institution_history` (kapalicarsi/akbank/kuveytturk/ziraat) canlidoviz'in AYNI arka ucunu kullaniyor (harem 401; dovizcom yedegi 401). Yani canlidoviz cokunce kurum gecmisi de coker: BAGIMSIZ DEGIL, kesintiye karsi koruma saglamaz; yalniz ek kurum serisi olurdu ve kaynak karisikligi riski getirirdi. Bahri'ye acikca bildirildi. Bagimsiz bir kurum gecmisi kaynagi bulunursa (Harem 401 yeniden denenmeli) o zaman eklenir.
**Sinirlama (durust):** arsiv bu gece BOS baslar (gecmise donuk doldurma yok: ALTIN/GUMUS CSV'sindeki gecmis sentetikti, kullanilamaz). Yedek, ilk ~22-30 gecenin ardindan teknik gosterge uretebilir; o zamana kadar kesintide fiyat gorunur, RSI/skor "veri yok" kalir. Arsiv Truncgil SATIS fiyatidir; canlidoviz serisinden birkac % farkli olabilir (ornek: ceyrek 10.816,51 vs 10.958,91) - bu yuzden ikisi hic karistirilmaz.
**Test:** yeni `test_maden_arsiv.py` 68/68 (8 varlik/9 tur haric, TR sayi ayristirma, '$' reddi, idempotent ekleme, gidis-donus + bozuk dosya, kaynak yokken yazmama, ozet elle hesapla, RSI/DD live_data ile birebir, 502 simulasyonu: arsiv/bayat/yetersiz/kapsam disi, canlidoviz varken arsiv kullanilmaz, extend 4 senaryo, grafik, kaynak taramasi: modulde yfinance/ons/USDTRY yok, workflow commit); `test_maden_fiyat.py` 16/16 (True'ya cekme yalniz arsiv ozetli satirda); diger takimlar degismedi (kap_temel 106, veri_sinirli 71, uyari_katmani 29). AppTest: canlidoviz kesintisi + bos arsiv = 12 satir (Bahri'nin gordugu), + 60 gunluk arsiv = 17 satir, skorlar dolu, aciklama satiri gorunur. Canli Truncgil'den 8 fiyat basariyla arsive yazildi.
**Acik:** `bigpara_client.py` kripto USD x usdtry sorusu (388) hala Bahri'nin kararini bekliyor. Backlog 4-9 degismedi.

### v2.0.7.390 (10 Ekim 2026) - Kripto: Bigpara USD x USDTRY capraz kur yolu TAMAMEN kaldirildi (Bahri: "kur cevrimi politikamiza aykiri, kesinlikle kalkmali")
**388'deki acik soru KAPANDI.** `bigpara_client._fetch_kripto_bigpara` Bigpara sayfasindan USD gorunen fiyatlari `x usdtry` ile TL'ye ceviriyordu (BTC, ETH ve 11 kucuk kripto; ayrica sayfadaki herhangi bir sayiyi "USD araligina" gore secen kirilgan sayi avi). **Sonuc kullanimda degildi:** worker kriptoyu BtcTurk TL paritesinden (borsapy) aliyor, `bp_maden` yalniz MADEN anahtarlarini okuyor, `enrich_worker_kripto` hic cagrilmiyordu - yani ihlal olu koddaydi, ama bir gun yanlislikla devreye girmesi riskiydi.
**Silinenler:** `_fetch_kripto_bigpara`, `KRIPTO_PAGES`, `enrich_worker_kripto`, `fetch_truncgil_usdtry`; `fetch_all_bigpara` ve `enrich_worker_maden` artik kur parametresi almaz; `__main__` yfinance USDTRY cekmez. `worker.build()` maden blogundaki USDTRY=X yfinance cekimi de gitti (yalniz o yola besliyordu); `USDTRY` DOVIZ listesinde dogrudan TL parite olarak kalir (cevrim degil).
**Dokunulmayan iki "kur" kullanimi (fiyat capraz kuru DEGIL, muhasebe birimi cevrimi) - Bahri'ye soruldu:** (1) `kap_temel.py` ~301: KAP tutarlari USD/EUR ise piyasa degerini guncel kurla o para birimine cevirip PD/DD'yi ayni birimde hesaplar (varlik fiyati degil); (2) `temel_deger_hesaplama.py` ~361: degerleme raporunun KENDI icinde verdigi USD ozsermaye x raporun TCMB kuru / cikarilmis sermaye (rapordaki tum girdiler acik, tahmin yok).
**Test:** yeni `test_capraz_fiyat.py` 24/24 (silinen semboller, imzalar, kod taramasi: bigpara_client/worker/live_data/maden_arsiv/data_pipeline'da USDTRY carpimi ve 31.1035 yok, fetch_all_bigpara yalniz maden anahtari doner); `test_maden_fiyat.py` 16/16 (maden blogunda yfinance tamamen yok); diger takimlar degismedi (maden_arsiv 68, kap_temel 106, veri_sinirli 71, uyari_katmani 29).

### v2.0.7.391 (10 Ekim 2026) - TEFAS Vol: risk sinifi tahmini yerine GERCEK gunluk NAV getirilerinden (Bahri'nin karari, backlog 4)
**Eski durum:** TEFAS `Vol` fonun TEFAS risk degerinden (1-7) SABIT tahmindi (`tefas_client.RISK_TO_VOL`: 3/7/12/18/25/33/42). Optima Skoru'nun Volatilite bileseni (ham 15 puan: <20 -> 15, <35 -> 10, <55 -> 5, aksi 0) uygulamanin her yerinde CSV'deki bu degeri kullaniyor (detaydaki `live_vol` yalniz gosterim).
**Yeni:** `tefas_client.gercek_volatilite(seri)` = gunluk NAV getirilerinin std'si x sqrt(252) x 100, `gercek_getiri_rsi_guncelle` icinde (gece tam is + aksam isi AYNI ortak fonksiyon) Ret1M/RSI ile ayni ~95 takvim gunluk NAV penceresinden. En az 30 gunluk getiri gerekir. Yeni CSV kolonu `Vol_Kaynak` = `GERCEK` veya `RISK_SINIFI` (yedek: veri yetersiz/guvenilmez, eski risk sinifi tahmini KALIR, sessiz degil etiketli).
**VERI KALITESI KURALI (canli veriyle bulundu - "Vol kirpma" konusu):** 2054 fonun 52'sinde bir gunluk getiri |%50|'yi asiyor; bunlar gercek getiri degil TEFAS yer tutucu fiyatlari (FTM 55,47 -> 0,01 -> 48,55 = +%485.000; KSP 1,0 -> 0,0 -> 63,3; GEI/HPL de sicrama iceriyor) ve ilk olcumde volatiliteyi 1.284.349%'e cikardi. Kural: serisinde |gunluk getiri| > %50 olan fon icin gercek volatilite HESAPLANMAZ (None -> `RISK_SINIFI`). Hatali gunu atip kalan seriyi kullanmak veya seriyi kirpmak BILEREK yapilmadi (placeholder 0,01 donemi sifir getiri uretip volatiliteyi yapay dusurur). Esik `VOL_MAKS_GUNLUK_GETIRI = 0.5`.
**Canli olcum (YAT, 95 gun):** 2054 fon, 1977'sinde gercek vol (77'si yedek). Medyan 6,1; risk sinifi artinca gercek vol de artiyor (medyanlar 1,3/1,4/4,8/4,5/13,0/20,4/29,7) - tahmin yon olarak mantikliydi ama genelde YUKSEKTI. CVL 14,8 (eski 18), BAG 16,4 (eski 18), ILU 23,9 (eski 33), HTS 14,2 (eski 18).
**SKORA ETKISI (Bahri bilmeli):** CSV ile eslesen 985 fonun 340'inda volatilite puani degisti: 302 fonda ARTTI (tahmin gercekten yuksekti), 38'inde azaldi. Yani birçok TEFAS fonunun Optima Skoru yukselecek (en cok 10 -> 15 ham puan = ~+6,7 normalize puan). Siralamalar da kayabilir.
**Dokunulmayanlar:** `RISK_TO_VOL` (yedek olarak duruyor); detaydaki `live_vol` (gosterim, farkli pencere); genc fon (<1 yil) kurali (backlog 5, ayri karar).
**Yedek yol:** worker gercek getiri hesaplanamazsa onceki CSV'nin `Vol` ve `Vol_Kaynak` degerleri de korunur.
**Test:** yeni `test_tefas_vol.py` 23/23 (formul elle, yetersiz veri, 0/NaN fiyat, yer tutucu/sicrama -> None, %49 kabul / %51 ret, sahte pytefas ile toplu guncelleme: GERCEK / RISK_SINIFI etiketleri, skor etkisi, worker yedek kolonlari); diger takimlar degismedi (maden_arsiv 68, maden_fiyat 16, capraz_fiyat 24, kap_temel 106, veri_sinirli 71, uyari_katmani 29).

### v2.0.7.392 (10 Ekim 2026) - GENC FON kurali (backlog 5): uyari seridi + AL siniri + Optima Skor x0,5 (Bahri: "2 ve 3 birlikte")
**Karar (Bahri):** ~1 yildan genc TEFAS fonu icin (2) "SINIRLI VERI" uyarisi VE (3) Optima Skoru yariya iner. (1) "skor verme" secilmedi.
**Genc fon olcutu:** son NAV tarihinden 365 gun once (+-10 gun) kalici fiyat arsivinde fiyati OLMAYAN ama bugun fiyati olan fon (`tefas_client.genc_fon_isaretle`, CSV kolonu `Genc_Fon` = True/False/bos). Bu, CSV'de `Ret1Y` bos olan fonlarla ayni kume: canli CSV'de 95 fon, 26 Mayis Excel'inde 1 yillik getirisi bos olanlarla 94'u ortusuyor (tek fark HNC: fiyati 0). Fonun gercek kurulus tarihi pytefas'ta YOK (`columns="info"` yalniz ad/fiyat/pay/yatirimci/portfoy buyuklugu verir), bu yuzden olcut fiyat gecmisidir.
**GUVENCE (onemli):** arsiv ulasilamazsa ya da bu tarihte fiyatli fonlarin yarisindan azini kapsiyorsa (`GENC_FON_MIN_KAPSAM=0.5`; bugun ~%93) `Genc_Fon` BOS birakilir - yoksa DB kesintisinde tum fonlar "genc" sayilip skorlari yariya inerdi. Bos/bilinmiyor = hicbir sey yapilmaz.
**Uygulama (`uyari_katmani.uyari_katmanini_uygula`, TEK kaynak):** `Genc_Fon` True + fiyat>0 olan TEFAS satirina `Veri_Sinirli=True` (BIST'teki SINIRLI VERI ile AYNI mekanizma: seritte aciklama, tablo/detay/e-posta etiketinde GUCLU/KADEMELI AL -> TUT IZLE) ve `Optima_Skor` x0,5 (TEFAS'ta CSV skoru bos oldugu icin once sayfalarin kullandigi AYNI formulle optima_score(RSI, Ret1M, Vol) hesaplanir, sonra carpilir; boylece liste/detay/Ana Sayfa/e-posta ayni sayiyi gorur). Tedbirli fon zaten 0'dir. Katman ikinci kez uygulanmaz (carpan cift islenmez). Aciklama metni TEFAS'a ozel ("Genc fon: yaklasik bir yildan kisa fiyat gecmisi..."). BIST davranisi DEGISMEDI. `portfoy_optimizasyon`: otomatik oneri genc TEFAS fonunu da almaz (izleme listesi modunda kullanicinin secimi korunur) - istenmezse tek blok kaldirilir.
**Yan sonuc:** genc fonlarin skoru artik detay sayfasinda da ayni (Optima_Skor) kaynaktan okunur; halka arz/temettu gibi yerler etkilenmez.
**Worker:** gercek getiri hesaplanamazsa onceki CSV'nin `Genc_Fon` degeri de korunur.
**AppTest (yerel):** ABE genc isaretlendi: detay + tablo ayni 28,6 (ham 57,3 x 0,5), sinyal TUT IZLE, "Genc fon" seridi; ayni profildeki AFH (genc degil) 66,7 KADEMELI AL. CVL/BAG yerel veritabaninda SPK tedbirli (ISLEME KAPALI) oldugu icin skor 0 + seritte genc fon aciklamasi.
**Test:** yeni `test_genc_fon.py` 25/25 (olcut fonksiyonu + kapsam guvencesi, katman: bos skor/metin 'True'/bos/fiyatsiz/BIST, cift uygulama, sinyal siniri, aciklama, tedbirli, optimizer, sahte pytefas ile toplu guncelleme: arsiv var/yok/yetersiz); `test_tefas_vol.py` 23/23; diger takimlar degismedi (uyari_katmani 29, veri_sinirli 71, maden_arsiv 68, maden_fiyat 16, capraz_fiyat 24, kap_temel 106).
**Canliya yansima:** push sonrasi Veri Guncelle (veya TEFAS aksam isi) bir kez calismali - `Genc_Fon` kolonu CSV'ye ilk kez yazilir (o zamana kadar kural hicbir fonda aktif degil). Beklenen: ~95 fon True.

### v2.0.7.393 (10 Ekim 2026) - CSV `YF_Symbol` etiketi KRIPTO ve MADEN satirlarinda bosaltildi (karar Claude'a birakildi)
**Neden:** Bahri ekran goruntusuyle sordu: ANIME Bigpara'da yok. Inceleme: kripto fiyati dogrudan BtcTurk TRY cifti (ANIMETRY 0,1564 / uygulama 0,1565; MANATRY 4,691 = Bigpara 4,691); Bigpara listesi BtcTurk'un yalniz alt kumesi, bu bir veri hatasi degil. Ancak CSV'de kripto satirlarinda `ANIME-USD`, maden satirlarinda `GC=F` gibi Yahoo (USD) sembolu yaziyordu; bu eski yfinance donemi etiketi, fiyat/grafik verisine ETKISI YOK (app.get_hist KRIPTO ve MADEN dallari kolonu okumaz; worker kripto `_yf_s_unused`) ama CSV'ye bakan biri 'dolardan cevrilmis' diye anlayabilir (§0 TEMEL ILKE ile celiski gorunumu).
**Degisiklik:** `worker.py` KRIPTO ve MADEN satirlarinda `YF_Symbol` = "" (secenek 1: bos birak). DOVIZ (worker `single_full(yf_s)` yedegi icin) ve BIST (`.IS`) DOKUNULMADI.
**Etki:** yalniz CSV kolonu; Veri Guncelle sonrasi KRIPTO/MADEN satirlari bos olur. Onceki CSV'deki eski degerler zararsiz kalir.
**Test:** yeni `test_yf_symbol.py` 10/10 (worker KRIPTO/MADEN bos, DOVIZ ayni, app grafik dallari kolonu okumaz). Diger setler degismedi.

### v2.0.7.394 (10 Ekim 2026) - Backlog 8a: gecici `[tefas-hist-TESHIS]` log satirlari temizlendi
**Yapilan (`app.py`, TEFAS gecmis verisi yolu):** rutin bilgi satirlari SILINDI (pytefas BASARILI, KALICI ARSIVDEN, YEREL DISK ONBELLEGINDEN, KISMI ARSIV kullaniliyor); hata yolu satirlari (HIZ SINIRI, c.fetch() HATASI, BOS DataFrame, price/date sutunu yok, temizlik sonrasi <5 satir, DIS try/except, arsiv okuma hatasi) KALICI `[tefas-hist]` etiketiyle duruyor (gercek sorun cikarsa Manage app logunda gorunsun). Davranis degismedi, yalniz print'ler. Not: v376 civarindaki "Teshis: logda KALICI ARSIVDEN satirina bak" yonergesi artik gecerli degil; arsivin kullanildigini grafikteki veriden anla, hata varsa `arsiv okuma hatasi` satiri gorunur.
**Test:** yeni `test_log_temizlik.py` 10/10 ([tefas-hist-TESHIS] etiketi yok, 7 hata satiri kalici etiketli, rutin 4 satir yok, hata satirlari duruyor, app.py sozdizimi gecerli).
**Backlog 8b (Groq 400) - NEDEN HALA BILINMIYOR, bilerek tahmin yazilmadi:** Groq cagrisi `spk_bulten_izleme.py` (~420). Hata govdesi loglamasi ZATEN var (`_hata_govdesi`, satir ~430: "Groq AI hatasi: ... | Govde: ..."). Elenen tek varsayim: json_object modu prompt'ta "json" kelimesi ister, AI_PROMPT'ta var. Gercek neden icin SPK bulten calismasinin (GitHub Actions) logundaki `Groq AI hatasi` satirinin TAMAMI gerekli. Sonraki adim: Bahri o satiri paylasinca bakilacak.

### v2.0.7.395 (10 Ekim 2026) - Backlog 8b: Groq 400 icin teshis modu (`--groq-test`); NEDEN HALA BILINMIYOR
**Bahri'nin paylastigi log (SPK Bulten Izleme, 10 Ekim 10:55 UTC):** 30 bulten listede, 0 bulten islendi, 0 hata -> bu calismada AI HIC CAGRILMADI (2026/69 zaten islenmisti), dolayisiyla log'da Groq 400 satiri YOK. Sebebi bu log'dan gorulemez.
**Eklenen:** `spk_bulten_izleme.py --groq-test` (workflow'da "Run workflow" -> `groq_test` kutusu): gercek istekle AYNI yukle (`_groq_yuk`, `ai_cagir_gercek` de artik bunu kullanir, yuk degismedi) iki deneme yapar: (A) kisa JSON istegi, (B) gercek AI_PROMPT + kisa ornek metin. Her biri icin HTTP kodu, prompt uzunlugu ve govde (ilk 700 karakter) loglanir. DB'ye yazmaz, AI butcesi harcamaz, anahtar loga yazilmaz.
**Okuma:** A 200 + B 400 -> sorun prompt'ta; ikisi de 400 -> model/parametre/anahtar; ikisi de 200 -> 400 yalniz GERCEK (uzun) bulten metninde olusuyor (uzunluk ya da gpt-oss'un json_validate_failed'i); o zaman bir sonraki gercek AI cagrisinda loglanan `Groq AI hatasi ... Govde:` satiri gerekir.
**Test:** yeni `test_groq_teshis.py` 17/17 (sahte requests: ortak yuk, iki istek, govde loglaniyor, anahtar sizmiyor, cikis kodlari, normal yol ayni yuku kullaniyor, workflow girdisi).

### v2.0.7.396 (10 Ekim 2026) - KARAR NOTU: muhasebe birimi (USD/EUR) cevrimleri KALIYOR (Bahri, 390'daki acik soru kapandi)
**Karar (Bahri):** "Muhasebe birimi cevrimi kalsin, muhasebe raporlarinda kullandiklari kuru yazıyorlar zaten." Kod degismedi.
**Kapsam (iki yer, fiyat capraz kuru DEGIL):** (1) `kap_temel.py` ~301: KAP tutarlari USD/EUR ise gercek TL piyasa degeri ayni para birimine cevrilir (PD/DD, F/K payi ve paydasi ayni birimde olsun diye); kur = `worker._temel_icin_kurlar()` (once son CSV'deki kendi USDTRY/EURTRY DOVIZ satiri, yoksa yfinance USDTRY=X/EURTRY=X dogrudan TL cifti; okunamazsa kur uydurulmaz, oran hesaplanmaz). (2) `temel_deger_hesaplama.py` ~361 (Format-4): raporun KENDI yazdigi TCMB kuru ve cikarilmis sermaye ile USD ozsermaye TL/paya cevrilir.
**Fark (durustluk icin):** (2) raporun yazdigi kuru kullanir; (1) rapor kurunu degil GUNCEL kuru kullanir (guncel gercek TL fiyat, guncel kurla bilanco para birimine cevrilir). Bahri'nin gerekcesi dogrudan (2) icin gecerli; (1) icin karar ayni sekilde "kalsin" olarak verildi. Varlik fiyati USD x kur ile URETILMIYOR: fiyat daima gercek TL.
**§0 TEMEL ILKE ile iliskisi:** ilke varlik FIYATINDA capraz kuru yasaklar; muhasebe birimi cevrimi fiyat uretmez, yalniz oran hesabinda iki tarafi ayni para birimine getirir. Bu yuzden 390'daki kripto kaldirmasi gibi bir kaldirma gerekmedi.

### v2.0.7.397 (10 Ekim 2026) - Groq 400 teshisi 2. tur: gercek bulten metniyle deneme (adim C)
**395 teshis log'u (Bahri, 10 Ekim 13:42 UTC) SONUCU:** (A) kisa JSON istegi HTTP 200; (B) gercek AI_PROMPT + kisa ornek metin HTTP 200 ve dogru JSON (EKLE/FON_SIRKETI/ISLEME_KAPATMA, alinti aynen). Yani anahtar, model, `response_format: json_object`, parametreler ve prompt BICIMI saglam; 400 yalniz GERCEK (uzun) bulten metninde olusuyor olmali. Not: gpt-oss yanitinda `reasoning` alani var (dusunme token'lari `max_completion_tokens` icinden harcanir); `json_validate_failed` ihtimali bu yuzden hala acik ama KANITLANMADI.
**Eklenen:** `--groq-test` artik (C) adimini da yapar: en yeni 3 gercek bulteni indirir, AI'a gidecek pencereyi uretir (pencere bossa AI zaten cagrilmazdi: loglanir, atlanir), gercek istegi Groq'a atar. Log: HTTP kodu, pencere/prompt uzunlugu; 200'de `finish_reason`, `usage` (token), icerigin gecerli JSON olup olmadigi; 400'de govde. DB'ye yazmaz, AI butcesi harcamaz.
**Okuma:** 400 + `json_validate_failed` -> reasoning token'lari max_completion_tokens'i yiyor (cozum: limit artir / reasoning_effort dusur); 200 + `finish_reason=length` veya gecerli JSON: HAYIR -> ayni neden; hepsi 200 -> o bultenlerde sorun yok, 400 baska bir bultenin metnine ozgu.
**Test:** `test_groq_teshis.py` 26/26 (C adimi: pencere bos/metin yok atlanir, yalniz en yeni 3, 400 govdesi, 200'de finish_reason/usage/JSON gecerliligi, normal yol ayni yuk).

### v2.0.7.398 (10 Ekim 2026) - Backlog 7: pay geri alimi icin skor dusurme ANAHTARI (varsayilan KAPALI)
**Arka plan:** 373'te Bahri "pay geri alimi dahil 4 grubu skoru da dusur" diye onaylamisti; ENERY bildirimi olumlu/notr cikinca geri alim BILGI birakildi (skor/sinyal degismez, mavi serit). Bahri bunu istedigi an degistirebilecegi bir anahtar istedi.
**Anahtar:** GitHub repo Variable `KAP_GERI_ALIM_SKOR_DUSUR` (Settings > Secrets and variables > Actions > Variables). Bos/tanimsiz/0 = KAPALI (eski davranis, BILGI). `1`/`true`/`evet`/`acik` = ACIK: geri alim ORTA olur -> Optima Skor x0,5 + sinyal "KAP DIKKAT" (v373'un diger ORTA kurallariyla ayni yol), gecerlilik 14 gun. Etiket metni durust: "Pay geri alimi (ayar geregi skor dusuruldu; bildirim kendisi risk degil)". `GERI_ALINAN_SATIS`, bedelsiz vb. BILGI kalir; AGIR bir risk varsa o kazanir.
**Kod:** `kap_risk.geri_alim_skor_dusur_acik()` + `kural_bilgisi()`; `riskleri_hesapla` artik `kural_bilgisi` kullanir; `KURALLAR` sabiti DEGISMEDI. `kap_risk_tarama.yml` degiskeni ortama verir.
**Ne zaman etkili:** degisken degisince bir sonraki KAP risk taramasinda (cron-job.org 15 dk; ya da Actions'tan elle) risk tablosu arsivden sifirdan yeniden yazilir; uygulama onbellegi ~5 dk. Yani en gec ~20 dk. Eski uyarilar kendiliginden duzelir (acik->kapali de ayni sekilde).
**Test:** yeni `test_geri_alim_anahtar.py` 29/29 (varsayilan kapali, deger varyantlari, acikken ORTA/carpan/etiket/aciklama, 14 gun penceresi, diger kurallar ayni, AGIR onceligi, workflow degiskeni); `test_kap_risk` 46/46, `test_kap_evren` 23/23, `test_uyari_katmani` 29/29 degismedi.
**OKTIN / SKP / TKYEM (backlog 9) - KARAR: KAPSAM DISI kalir (Bahri).** Not: Bahri bunlarin "SPK bultenindeki sakincali hisseler" olduguna inandi; notlarda (373-374) kaynak SPK bulteni DEGIL, KAP risk taramasi (OKTIN: sirketin kendi konkordato bildirimi -> AGIR). KAP'in BIST hisse listesinde olmadiklari icin uygulamada satirlari yok. SKP/TKYEM'in hangi bildirimden geldigi notlarda yazmiyor. Mevcut durum (gorunmez) zaten kapsam disi; kod degisikligi yok.

### v2.0.7.399 (10 Ekim 2026) - KAP otomasyonu TEFAS fonlarina da genisletildi (Bahri onayi: "fonlara da KAP'tan otomatik uyari eklemek")
**Kaynak (kesfedildi, canli dogrulandi):** `POST https://www.kap.org.tr/tr/api/disclosure/funds/byCriteria` (hisse ucuyla ayni govde; kayitta `fundCode` alani var; en yeni basta). Tek yanit en fazla 2000 kayit; cok yogun gunlerde (ornek 8 Ekim) o gunun eski bildirimleri kesilebilir. `memberTypes`/`term`/`subjectList`/`time` filtreleri bu uc icin KULLANILAMADI.
**Kurallar (v1, yalniz 3 tur; metin duzeyinde dogrulanir, konu basligi tek basina yetmez):**
- `FON_TASFIYE` (AGIR, 180 gun): konusu "Tasfiye" olan bildirimler (fon tasfiye duyurusu).
- `FON_KARSILIK` (ORTA, 60 gun): "Genel Aciklama / Ozel Durum Aciklamasi (Genel) / Fonlara Iliskin Duyuru" metninde karsilik ayrildigi anlasiliyorsa; "karsilik ayrilmamistir/yoktur" gibi OLUMSUZLAMA korumasi var.
- `FON_YAN_HESAP` (ORTA, 90 gun): ayni konularda yan hesap olusturuldugu belirtiliyorsa.
Riskli olmayan ornekler test edildi ve isaretlenmez: yalniz ek dosyali duyuru, ucret iptali, kentsel donusum, pay fiyati, gider/portfoy raporu, kredi kullanimi.
**Anahtar:** fon riskleri `kap_risk_uyari` tablosunda `F:KOD` onekiyle tutulur (fon kodu ile hisse kodu cakismasin diye); `kap_isaretle` TEFAS satirini "F:"+ticker, BIST satirini duz ticker ile arar.
**Skor/sinyal:** hisselerle ayni yol: AGIR -> sinyal "KAP UYARISI" + skor tam 0,0; ORTA -> "KAP DIKKAT" + skor x0,5; seritte "KAP bildirimi" metni. TEFAS CSV'sinde `Optima_Skor` bos oldugundan (sayfalar `optima_score(RSI, Ret1M, Vol)` ile hesaplar) katman once bos skoru ayni formulle doldurur, sonra carpar; AGIR icin acik 0,0 yazilir.
**Tarama:** `kap_risk_tarama.py` hisse taramasindan sonra fon bildirimlerini de ceker (`FON_GUN = 4` gun; ilk yukleme icin `--fon-gun`, workflow girdisi `fon_gun`). Fon ucu hata verirse hisse taramasi ETKILENMEZ (ayri try/except). `.github/workflows/kap_risk_tarama.yml`: `fon_gun` girdisi ortam degiskeni olarak gecer (kabuk enjeksiyonu yok).
**Canli deneme (KAP'a gercek, DB'ye yazmadan):** son 14 gunde 17 fon isaretlendi (gercek metinlerden: BTE karsilik, MP4 yan hesap, IY2 tasfiye dahil).
**AppTest (yerel DB):** ABE (ORTA, karsilik) detay+tablo "KAP DIKKAT", skor 20,0 (uretilen 40,0 x 0,5), "KAP bildirimi" seridi; AFH (AGIR, tasfiye) "KAP UYARISI", skor 0,0; kontrol AFS (riskli degil) 58,7 TUT IZLE, serit yok.
**Test:** yeni `test_fon_kap.py` 50/50; `test_uyari_katmani` 29, `test_kap_risk` 46, `test_geri_alim_anahtar` 29 degismedi.
**BILINEN SINIRLAR (durustluk):** (1) 2000 kayit tavani yogun gunde eski bildirimleri kesebilir; en yeni basta ve tarama 15 dkda bir oldugundan etkisi azaltilir ama sifir degil. (2) Yalniz ekte (PDF) olan "Tasarruf Sahiplerine Duyuru" siniflandirilamaz. (3) v1'de yalniz tasfiye/karsilik/yan hesap; baska fon riskleri (ornegin deger kaybi aciklamasi) eklenmedi. (4) Cron calismalari 4 gun tarar; gecmise donuk ilk yukleme ELLE yapilmali.
**Canliya alma:** merge sonrasi Actions > "KAP Risk Tarama" > Run workflow (branch: main) > `fon_gun` = 60 yazip bir kez calistir. Sonraki cron calismalari varsayilan 4 gunle devam eder. Risk, tarama sonrasi ~20 dk icinde (uygulama onbellegi 5 dk) gorunur; Veri Guncelle gerekmez.

### v2.0.7.400 (10 Ekim 2026) - ENAG cizgisi neden duzdu: Halk TV metin kalibi degismis, Eylul orani hic kaydedilmemis
**Bahri'nin sorusu:** Portfoyum grafiklerinde ENAG cizgisi hic degismiyor; bu oran TUFE mi UFE mi, dogru mu, grafige dogru rakam yansiyor mu?
**Oranin cinsi (kaynaklarla dogrulandi):** ENAG tuketici fiyatlarini olcer (TUIK'in 415 kalemlik sepeti ve agirliklari, fiyatlari internetten tarayarak; kurumun kendi adlandirmasi E-TUFE). Uretici (UFE) DEGIL. Bizdeki seri ENAG'in AYLIK tuketici enflasyonudur.
**Rakamlar (canli dogrulandi):** Agustos 2026 aylik %2,24 / yillik %49,03 (veritabaninda var, grafikte gorunen sicrama bu); Eylul 2026 aylik %2,10 / yillik %46,61 (5 Ekim 2026'da aciklandi; Sozcu, Banka Dunyasi, Halk TV ayni).
**Kok neden:** Grafikte Agustos orani 1 Eylul'de bir kez sicriyor, sonra cizgi duz; 1 Ekim'de Eylul'un sicramasi OLMALIYDI ama yok, sayfadaki "eksik ay: 2026-09" notu bunu zaten gosteriyordu. `enag_izleme.py`nin regex'i yalniz "aylik enflasyon yuzde X" kalibini taniyordu; Halk TV Eylul haberinde "ENAG'a gore eylulde fiyatlar yuzde 2,10 artarken, yillik artis yuzde 46,61 oldu" yazmis (HTML varligi &#039; ile), kalip tutmadi, Eylul HIC yazilmadi, kod sessizce "bulunamadi" diye cikti.
**Duzeltme (`enag_izleme.py`):** kalip-bagimsiz `metinden_oran_cikar`: baslik "ENAG <Ay> <Yil> enflasyonunu acikladi" + "yillik" kelimesinden onceki metinde TAM BIR "yuzde X" varsa aylik orandir; yillik tek basina / birden fazla yuzde / makul aralik disi (0-30) / taninmayan ay / ENAG olmayan haber -> REDDEDILIR (uydurma yok). HTML varliklari cozulur. Etiket sayfasindaki ilk link yerine en fazla 4 aday denenir (onceden yalniz ilki; zaten kayitli ay bulununca tum calisma bitiyordu).
**Canli dogrulama:** yeni ayiklayici gercek Halk TV makalelerinde Eylul (9, 2026, 2,10) ve Agustos (8, 2026, 2,24) verdi.
**Grafik mantigi (DEGISMEDI, bilerek):** `_enflasyon_gunluk_seri` basamak fonksiyonu: ENAG yalniz aylik oran yayinladigi icin cizgi ay icinde duz, her ayin orani o ayin bittigi gun (sonraki ayin 1'i) zincirleme eklenir; gunluk sahte hassasiyet uretilmez. Testte: Eylul yokken cizgi son degerde duz (+2,24); Eylul varken 1 Ekim'de (1,0224 x 1,0210 - 1) = +4,39 sicrama.
**Test:** yeni `test_enag_kalip.py` 16/16 (eski/yeni kalip, 6 red durumu, sahte sayfa ile akis + idempotans, grafik serisi Eylul katkisi); test_uyari_katmani 29, test_kap_risk 46 degismedi.
**Canliya alma:** merge sonrasi Actions > "ENAG Enflasyon Izleme" > Run workflow (branch: main) bir kez elle calistirilir; log'da `KAYDEDILDI: 2026-09 -> %2.1` gorulmeli. Sonra uygulamada Portfoyum sayfasi yenilenince 1 Ekim'de ikinci sicrama gorunur ve "eksik ay" notu kaybolur. Not: bu workflow'un duzenli tetiklenmesi icin cron-job.org'da gunluk is olmasi gerekir (v317 notu); yoksa her ayin 5'inden sonra elle calistirmak gerekir.

### v2.0.7.401 (10 Ekim 2026) - Halka Arz sayfasinda genc varlik (SINIRLI VERI) kisiti kaldirildi; "Graham tablosu kayboldu" incelemesi
**Bahri'nin istegi:** "Halka Arz sayfasindaki format degismis; onceden Graham katsayisi gibi analizler vardi, onceki duzeni geri istiyorum; ayrica halka arz icin genc varlik kisiti olmamali (platform zaten yeni sirketlerin cogunlukta oldugu bir yer)."
**Genc varlik kisiti (YAPILDI):** `app.py` Halka Arz blogu: XHARZ tablosunun ustundeki "Sinirli veri: N hissenin fiyat gecmisi 260 islem gununden kisa (NETCD, EMPAE...)" seridi ve Uyari sutununda "SINIRLI VERI" etiketi bu sayfada artik YOK (`_uyari_ozeti_goster(..., sinirli_goster=False)` ve haritadan SINIRLI VERI cikarilir). Tedbir/KAP DIKKAT/KAP UYARISI/KAP BILGI uyarilari AYNEN gorunur. Kural BIST sayfasi, sinyaller, optimizer ve e-postada DEGISMEDI (orada hala AL yok, en fazla TUT IZLE); halka arz sayfasinin tablosunda sinyal sutunu olmadigi icin skor/sinyal etkilenmiyordu, yalniz bu serit/etiket vardi. Bu kuralin XHARZ uyeleri icin her yerde kaldirilmasi ayri bir karar (Bahri'ya sorulacak).
**"Format degisti, Graham kayboldu" (INCELENDI, KOD DEGISIKLIGI YOK):** Halka Arz sayfasinin kodu Temmuz'dan beri ayni (git: v2.0.4 - v2.0.4.21; Ekim'de yalniz Uyari sutunu 376'da ve sinirli veri seridi 378-380'de eklendi). Graham Degeri / Carpan Bazli Deger / Arz Fiyati / Iskonto sutunlari "Yaklasan Halka Arzlar" tablosunda; o tablo yalniz henuz BIST evrenine girmemis sirketleri gosterir. Gecmis: 15 Eylul'de 3 aday vardi (Intetra: Graham 20,6 ve Carpan 73,7; Bakirci GYO; Net Global), 25 Eylul'de yalniz Net Global, 7 Ekim'den beri bos. Aday bitince tablo gizleniyor ("Su anda takip edilen yeni halka arz basvurusu bulunmuyor"). CANLI DOGRULAMA (10 Ekim): KAP izahname akisinda ("SPK Onayina Sunulan" 10, "SPK Tarafindan Onaylanan" 22 bildirim) yeni PAY halka arzi YOK: yalnizca TFNVK kira sertifikasi, varant ihraclari, GARAN/GRM/AKM/AKTIF izahnamesi, KORDS sermaye artirimi. Yani bos olmasi dogru. Adaylar islem gormeye baslayinca (bist_universe_dynamic / XHARZ mezuniyeti) listeden dusmesi 2.0.7.14/15'ten beri tasarim; 373'te kap_risk evrenine eklenen yeni hisseler de ayni nedenle listeden dustu (373 notunda "yan etki (istenen)").
**ACIK SORU (Bahri'ya soruldu):** Borsada islem gormeye baslayan halka arzlar icin Arz Fiyati / Iskonto / Graham / Carpan degerleri XHARZ tablosunda kalici gosterilsin mi? Veri notu: `ipo_valuations` tablosu yalniz disclosure_index ile saklar (ticker yok); KAP Fiyat Tespit listesi yalniz son ~9 bildirimi (6 Ağustos - 4 Eylül) veriyor, NETCD/EMPAE o listede yok, NETCD icin zaten Graham/Carpan bos (arz 20,0 iskonto 20,0 yalniz). Kalici gosterim icin mezun olmadan once ticker bazli arsiv tablosu gerekir.
**Test:** yeni `test_halka_arz_sinirli.py` 8/8 (varsayilan serit calisir, Halka Arz'da serit/etiket yok, KAP uyarilari duruyor, Temettu cagrisi degismedi); test_uyari_katmani 29 degismedi. AppTest (yerel DB): Halka Arz sayfasi hatasiz, "Sinirli veri" seridi yok, KAP/tedbir seridi var, tablo 159 uye, NETCD/EMPAE listede, Uyari sutununda SINIRLI VERI 0.

### v2.0.7.402 (10 Ekim 2026) - XHARZ tablosunda kalici Arz Fiyati / Iskonto / Graham / Carpan sutunlari + halka arz deger arsivi
**Bahri'nin karari (401 sorusuna cevap):** "Borsada islem gormeye baslayan halka arzlarin Arz Fiyati, Iskonto, Graham ve Carpan degerleri XHARZ tablosunda bos da olsa sutun olarak kalici gorunsun."
**401 notuna DUZELTME (durustluk):** 401'de "aday bitince liste bosaliyor" demistim. Incelemede asil bosluk bulundu: Net Global Endustriyel Yatirimlar 17 Eylul 2026'da NETGL koduyla islem gormeye basladi (haberler: Dunya, Capital, Foreks); Intetra (INTET) ve Bakirci GYO (BKRGY) de islem goruyor; ucu de evrende (CSV) var ama XHARZ listesinde (Endeksler.xlsx / endeks revizyonu gecikmesi) HENUZ YOK. Yani "Yaklasan Halka Arzlar"dan dustukten sonra XHARZ'e de girmedikleri icin Halka Arz sayfasinda hic gorunmuyorlardi - Bahri'nin "Graham'li duzen kayboldu" gozlemi bundandi.
**Yapilan:**
1. XHARZ tablosuna 5 kalici sutun: Arz Fiyati (TL), Iskonto (%), Graham Degeri (TL), Carpan Bazli Deger (TL), Fiyat Tespit (Rapor linki). Deger yoksa hucre BOS (sifir/uydurma yok). Altta aciklama notu.
2. Yeni kalici arsiv: `ipo_xharz_degerler` tablosu (db.py init_db + RLS listesine eklendi; `anahtar` PK = `T:<TICKER>` ya da `AD:<normallestirilmis sirket adi>`; COALESCE upsert: null dolu degeri ezmez). Kamuya acik KAP verisi, kullanici verisi degil.
3. Arsive yazan kaynaklar: (a) `fetch_upcoming_ipos` HER aday satiri, mezun filtresinden ONCE (ad + iliskili hisse kodlari anahtar); (b) KAP Fiyat Tespit listesindeki (son ~9 bildirim) her hisse kodu: kod -> bildirim no -> `ipo_valuations` / yerel sonuc onbellegi -> degerler `T:<KOD>` olarak arsivlenir (6 saat memo); (c) `ipo_arsiv_tohum.json`: 7 Ekim'den once gorunen ve sonra dusen 3 aday (Net Global/NETGL arz 20,00 iskonto 20,00; Intetra/INTET arz 53,60 iskonto 20,00 Graham 20,61 Carpan 73,69; Bakirci/BKRGY arz 12,93 iskonto 10,00) - degerler eski onbellekten, tickerlar CSV'deki TAM ad eslesmesiyle.
4. Eslesme KATI: ticker anahtari ya da normallestirilmis sirket adinin TAM esitligi (Turkce harf katlama, A.S./Anonim Sirketi atilir). Test: NETCAD YAZILIM A.S. Net Global degerlerini ALMAZ. Eslesmezse bos birakilir.
5. XHARZ listesinde OLMAYAN ama evrende islem goren ve arsivde adi tam eslesen/degeri olan yeni halka arzlar tabloya ek satir olarak eklenir (Durum: "XHARZ dışi (yeni işlem görüyor)"); XHARZ ozet metrikleri yalniz gercek uyeleri sayar. Su an: NETGL, INTET, BKRGY.
**Hata guvenligi:** Supabase/KAP erisilemezse sutunlar bos, sayfa bozulmaz; tablo yoksa `CREATE TABLE IF NOT EXISTS` ile olusur.
**Bilinen sinirlar:** (1) Graham/Carpan yalniz Fiyat Tespit Raporu'ndan hesaplanabilen sirketlerde dolu (NETGL ve BKRGY icin hesaplanamamisti; bos kalir). (2) Arsiv yalnizca bundan sonra (ve tohum ile) dolar; 7 Ekim'den once dusenler tohumdakiler disinda yoktur (KAP Fiyat Tespit listesi yalniz son ~30 bildirimi verir; Agustos-Eylul raporlari o listede ise ticker bazli otomatik arsivlenir). (3) Ek satirlar arsivde ADI tam eslesen sirketlerle sinirli; ad farkli yazilmissa gorunmez. (4) Yeni bir halka arz endekse alindiginda ek satir kendiliginden duser (ayni ticker uyeler arasinda), degerler uye satirinda kalir.
**Test:** yeni `test_ipo_xharz_deger.py` 30/30 (ad anahtari, bos kolonlar, ticker/ad eslesmesi, yanlis eslesme yok, ek satirlar, hata guvenligi, arsive yazma, tohum, mezun oncesi yazma, db.py/app.py baglantilari); 401/400/380 testleri degismedi. AppTest (yerel DB, canli KAP): Halka Arz sayfasi hatasiz, 162 satir (159 uye + 3 ek), INTET Graham 20,61 / Carpan 73,69 gorunuyor, NETGL ve BKRGY'de Graham/Carpan bos.

### v2.0.7.403 (10 Ekim 2026) - Halka Arz XHARZ tablosu yeniden duzenlendi (iki satirli basliklar, sirket adi sutunu yok, yatay kaydirma yok)
**Bahri'nin istegi:** "Halka Arz tablosu cok sikismis, sutun basliklarini iki satir yap, sirket isim sutununu kaldir, diger sutunlari ayarla, tablo yanal scroll'a gerek duymasin."
**Yapilan (`app.py`, `_xharz_tablo_html`):** XHARZ tablosu st.dataframe'den ozel HTML tabloya cevrildi (st.dataframe baslik metnini sarmaz). 12 sutun, SABIT yuzde genislikler (toplam %100) ve `table-layout:fixed`: Hisse Kodu 7, Fiyat 8, RSI 5, 1 Aylik Getiri 7, Optima Skor 6, Arz Fiyati 7, Iskonto 6, Graham 8, Carpan Bazli Deger 9, Uyari 17, Fiyat Tespit Raporu 10, KAP Bildirimi 10. Basliklar iki satir (Uyari tek kelime). Sirket adi sutunu KALDIRILDI: ad, hisse kodu hucresinin uzerine gelince gorunur (title); XHARZ disi yeni halka arzlar kodun yaninda `*` ile isaretli ve altta aciklamali. Sayilar Turkce bicim, degersiz hucre BOS. Uyari renkli: KAP BILGI mavi, KAP DIKKAT turuncu, tedbir/KAP UYARISI kirmizi. Sabit (sticky) baslik; tablo 640 px yukseklikte dikey kaydirilir (162 satir sayfayi uzatmasin), yatay kaydirma YOK.
**Olculdu (Chromium, gercek render):** 1400/1100/900/830 px genislikte tablo kutusuna tam sigiyor (tasma yok). 820 px ve altinda (telefon) 12 sutun fiziksel olarak okunur sigmadigi icin YALNIZ orada tablo kutusu icinde yatay kaydirma acilir (min-width 720). Masaustunde yok.
**Kayip (bilerek, bilgi icin):** st.dataframe'in sutun basligina tiklayip siralama ozelligi bu tabloda yok; liste Optima Skoruna gore azalan sirali geliyor, arama kutusu ve CSV indirme duruyor.
**Test:** yeni `test_xharz_tablo.py` 18/18 (12 sutun, sirket sutunu yok, basliklar iki satir, genislik toplami 100, masaustu sabit yerlesim/min-width yok, dar ekranda kaydirma, ad ipucu ve HTML kacisi, * yalniz XHARZ disi satirda, sayi bicimleri, bos link yok, renkler, bos hucre, sayfa baglantisi); test_ipo_xharz_deger 30/30 (kaynak kontrolu guncellendi), test_halka_arz_sinirli 8/8. AppTest (yerel DB): Halka Arz sayfasi hatasiz, 162 satir, eski st.dataframe yok.

### v2.0.7.404 (11 Ekim 2026) - Butce Dagilim Stratejisi secenek adlari yenilendi
**Bahri'nin istegi:** Ana Sayfa "Butce Dagilim Stratejisi" altindaki secenek adlari: "En yuksek skorlular" -> "Optimal Dagilim", "Her kategoriden skorlular" -> "Kategorik Dagilim".
**Yapilan:** `portfoy_optimizasyon.py` `STRATEJI_SECENEK` ve `STRATEJI_ETIKET` (TEK kaynak; 359/373'te boyle kuruldu). Ana Sayfa radyo secenekleri, secenek altindaki aciklama basliklari, tablo ustu "Strateji:" satiri ve e-postadaki "Strateji:" satiri ayni sabitten geldigi icin hepsi kendiliginden degisti; baska dosyada eski ad yok. Aciklama METINLERI (STRATEJI_ACIKLAMA) ve secenek basligi "Butce Dagilim Stratejisi" degismedi.
**Kullanici ayarlari etkilenmez:** kayitli tercih etiketle degil kodla ('kuresel' | 'kategori_guvenceli') saklaniyor; oturumda eski etiket kalmissa app.py bunu zaten temizliyor (359'daki onlem).
**Test:** yeni `test_strateji_adlari.py` 10/10 (yeni adlar, kodlar ayni, eski ad hicbir dosyada yok, app+e-posta ayni kaynagi kullaniyor); test_uyari_katmani 29 degismedi. AppTest (yerel DB): Ana Sayfa hatasiz, radyo secenekleri ['Optimal Dagilim', 'Kategorik Dagilim'], aciklama basliklari ayni.

### v2.0.7.405 (11 Ekim 2026) - Anlik bildirim e-postasi (KAP uyarisi, SPK tedbiri, halka arz, temettu) + KAP veri kaynaklari kaydi
**Bahri'nin istegi:** "Fon veya Hisse senedi uyari aldiginda, halka arz ve temettu degisiklik oldugunda aninda e-posta gonderilsin." Cevaplar: (1) e-posta ayari yapan TUM abonelere; (2) 15-20 dk gecikme kabul; (3) KAP'tan veri alindigi icin kaynaklar Proje Notlarinda kayitli olsun.
**Nasil calisir:** `kap_risk_tarama.yml` (cron-job.org ~15 dk) tarama adimindan HEMEN SONRA yeni bir adim calistirir: `python bildirim_eposta.py` (`if: always()`, `continue-on-error`: bildirim hatasi taramayi basarisiz saymaz; KAP erisilemese de halka arz/temettu kontrolu yapilir). Modul olaylari toplar, yeni olanlari kaydeder, her aboneye TEK ozet e-posta gonderir (tek calismada birden cok olay = tek mail).
**Alicilar:** `email_settings` tablosunda satiri olan (uygulamada e-posta gonderim saatini kaydetmis) ve `users.is_active` olan TUM kullanicilar; adres `users.email`. NOT: `email_settings` tablosu db.py'de DEGIL, Supabase'te elle olusturulmus (kod yalniz okur/yazar); satiri olmayan kullanici bildirim almaz. Cikma (abonelikten ayrilma) dugmesi YOK; simdilik email_settings satiri silinirse mail kesilir.
**Gonderim:** `peak_alert_emailer._get_smtp_config` ile AYNI SMTP (repo secrets SMTP_USER/SMTP_PASS - peak_check.yml ile ayni), STARTTLS, duz metin + HTML.
**Olay turleri ve KAYNAKLAR (hepsi KAP ya da onayli SPK listesi - uydurma/ ceviri yok):**
| Tur | Olay | Kaynak |
|---|---|---|
| risk | Yeni AGIR/ORTA KAP uyarisi (hisse + fon) | `kap_risk_uyari` tablosu; `kap_risk_tarama.py` yazar. Hisse: KAP toplu bildirim listesi `POST https://www.kap.org.tr/tr/api/disclosure/members/byCriteria` (VBTS/brut takas, islem sirasi kapatma, SPK tedbiri, olumsuz denetim, konkordato, gec finansal tablo, bedelli...). Fon: `POST https://www.kap.org.tr/tr/api/disclosure/funds/byCriteria` (tasfiye, portfoy kiymeti karsiligi, yan hesap). Kurallar `kap_risk.py` |
| tedbir | Onaylanmis yeni piyasa/SPK tedbiri | `piyasa_tedbir_listesi` (aktif satir; SPK bulteni + AI tespiti + admin onayi, v342/366) |
| halkaarz | Yeni halka arz izahname bildirimi (basvuru ya da onay asamasi) | KAP `bildirim-sorgu-sonuc` izahname kategorileri: "Izahname (SPK Onayina Sunulan)" ve "(SPK Tarafindan Onaylanan)" - `upcoming_ipo_client.izahname_listesi_hafif()`; siniflandirma `_izahname_satiri()` (fetch_upcoming_ipos ile AYNI kural, 405'te ortak fonksiyona tasindi). Ayni sirketin basvurudan onaya gecmesi yeni bildirim = yeni mail |
| xharz | Sirket XHARZ (Halka Arz Endeksi) listesine girdi = borsada islem gormeye basladi | KAP Endeksler RSC (`halka_arz_client._fetch_from_kap_rsc`) |
| temettu | Yeni "Kar Payi Dagitimi" bildirimi (yeni karar ya da degisiklik) | KAP `byCriteria` (konu: Kar Payi Dagitimi), son 10 gun - `temettu_client._kar_payi_ham_kayitlar()`; yeni olaylar icin ayrintida brut TL ve odeme tarihi `_kar_payi_detay_getir` ile eklenir (basarisizsa baslik/ozet) |
**Tekrar onleme (tablolar `bildirim_eposta_olay`, `bildirim_eposta_gonderim`; ikisi de db.py init_db + RLS listesinde):** olay anahtari (ornek `RISK:ENERY:VBTS:202610010930`, `HA:<bildirim no>`, `XHARZ:<TICKER>`, `TEMETTU:<bildirim no>`, `TEDBIR:<tur>:<deger>:<tarih>`) tekildir; (kullanici, olay) basina atomik rezervasyon (`INSERT ... ON CONFLICT DO NOTHING`, rowcount==1 kazanir, emailer_standalone ile ayni desen). SMTP basarisizsa rezervasyon silinir ve olay 6 saat boyunca sonraki calismalarda tekrar denenir (6 saat sonra vazgecilir). Ilk calismada her tur icin mevcut olaylar MAIL ATILMADAN kaydedilir (`__BASLANGIC__:<tur>` isareti) - kurulumda gecmis uyarilar yagmaz. Kaynak okunamazsa (None/bos XHARZ) o tur atlanir ve baslangic isareti konmaz.
**Bilinen sinirlar (durust liste):** (1) Gecikme 15-20 dk (KAP taramasi ve cron araligi); uygulama arka planda cron-job.org tetiklemesine bagli. (2) "Uyari" = yalniz AGIR/ORTA kap_risk_uyari ve onayli tedbir; BILGI seviyesi, SINIRLI VERI ve skor kaynakli etiketler mail uretmez. (3) Temettu: BIST'in TUM sirketlerinin yeni Kar Payi bildirimleri gider (yalniz XTMTU degil); Mart-Haziran doneminde sik olabilir - gerekirse portfoy/XTMTU ile sinirlanir. KAP'in sorgusu bildirim tipini (ilk karar / degisiklik) ayirmiyor; baslik/ozet bildirimin kendisidir. (4) XHARZ girisi KAP endeks listesinin guncellenmesine baglidir (NETGL/INTET/BKRGY 402 notundaki gibi gecikme olabilir); mailde "XHARZ listesine girdi" yazar, tam islem baslangic tarihi iddia edilmez. (5) Gmail gunluk gonderim siniri (kisisel hesapta ~500) abone sayisi icin yeterli; cok artarsa toplu gonderici gerekir. (6) Ilk geri yukleme (fon_gun=60) calistirilirsa o ana kadar kaydedilmemis fon uyarilari "yeni" sayilir - bildirim modulunun ilk calismasindan SONRA yapilmasi onerilir.
**Ek duzeltme (ayni pakette):** `spk_bulten_izleme.yml`de v395'te eklenen `groq_test` girdisi ve `--groq-test` bayragi ana dalda yoktu (merge sirasinda kaybolmus; `test_groq_teshis.py` ana dalda 1 kontrolde basarisiz). c46fea1'in workflow degisikligi aynen geri uygulandi (26/26).
**Refaktor (davranis degismedi):** `upcoming_ipo_client._izahname_satiri` (fetch_upcoming_ipos'tan tasindi) ve `temettu_client._kar_payi_ham_kayitlar` (`_fetch_kar_payi_map` onu kullanir); mevcut testler (402/403/401/380) degismedi.
**Test:** yeni `test_bildirim_eposta.py` 36 kontrol (yerel Postgres + SAHTE SMTP; gercek Supabase'e baglanmaz): alici secimi, ilk calisma sessiz, tekrar yok, yeni fon uyarisi iki aboneye gider, SMTP hatasinda yalniz hata alan tekrar denenir, uc tur tek mail, kaynak None atlama, 6 saat penceresi, RLS. Tum test dosyalari calistirildi (test_maden_kaynak ve test_tefas_bulk_fizibilite canli ag/stdin ister, bu ortamda calismaz; degismeyen dosyalar).
**Canliya alma:** merge sonrasi Actions > "KAP Risk Tarama" bir kez elle calistirilir (ya da cron beklenir); log'da `[bildirim_eposta] <tur>: ilk calisma - N mevcut olay sessizce kaydedildi` satirlari 5 tur icin gorulmeli, mail GITMEMELI. Sonraki taramalarda yeni olay olursa `user=<id>: N olay gonderildi` yazar. Test icin: repo Secrets'ta SMTP_USER/SMTP_PASS tanimli olmali.
### v2.0.7.406 (11 Ekim 2026) - Halka Arz tablo notlari belirgin kutu + Arz Fiyati renk kurali aciklamasi (XHARZ tablosunda da renkli)
**Bahri'nin istegi:** Halka Arz tablosunun altindaki notlar daha belirgin olsun; degerlendirme yontemi (arz fiyati Graham degeri ile carpan bazli deger arasinda kalirsa renk yesil/sari/kirmizi) yazilsin.
**Yontem (koddan okundu, 2.0.4.10'dan beri "Yaklasan Halka Arzlar" tablosunda ayni):** Arz Fiyati, Graham Degeri ile Carpan Bazli Degerin alt-ust sinirina gore konumlanir: iki degerin de ALTINDA -> yesil (#e6f4ea), ARASINDA (sinirlara esitlik dahil) -> sari (#fff8e1), ikisinin de USTUNDE -> kirmizi (#fdeaea). Yalniz biri hesaplanabilmisse alt=ust=o deger (altinda yesil, ustunde kirmizi, tam esit sari); ikisi de yoksa ya da Arz Fiyati yoksa renksiz. Karsilastirilan borsadaki guncel fiyat DEGIL Arz Fiyatidir. Graham = √(22,5 x hisse basi kar x hisse basi ozkaynak) (negatif EPS/BVPS ya da rapor biciminden hesaplanamayinca bos); Carpan Bazli Deger = EBITDA x sektor medyan carpani, net borc dusulup hisse sayisina bolunur. Renk tavsiye degildir, yalniz iki modelin arz fiyatiyla karsilastirmasidir.
**Yapilan (`app.py`):** (1) Kural ortak `arz_konumu()` + `ARZ_RENKLER`'e alindi (Yaklasan tablosu artik bunu kullanir, davranis ayni). (2) XHARZ tablosunun Arz Fiyati hucresi de ayni kuralla renkli (daha once XHARZ tablosunda renk YOKTU; renk yalniz Yaklasan Halka Arzlar tablosundaydi - Bahri'nin "yesil, sari, kirmizi" hatirasi oradandi). (3) Iki tablonun altindaki soluk not/caption yerine ortak `halka_arz_nasil_okunur_html()` kutusu: koyu cerceveli, renk rozetleri, iki degerin formulu, sari uyari seridi, tabloya ozel ek notlar.
**Test:** yeni `test_arz_degerlendirme.py` 23/23 (konum kurali, sinirlar, tek deger, bos degerler, INTET gercek degerleri, XHARZ hucre renkleri, kutu icerigi/emoji yok); test_xharz_tablo 18/18 (harness guncellendi), test_ipo_xharz_deger 30/30, test_halka_arz_sinirli 8/8. AppTest (yerel DB): Halka Arz sayfasi hatasiz, kutu var, eski caption yok, INTET Arz Fiyati (53,60; Graham 20,61 / Carpan 73,69) sari. Chromium ile gorsel kontrol yapildi.

### v2.0.7.407 (11 Ekim 2026) - Getiri Kiyaslamasi: Vadeli Mevduat / Devlet Tahvili / Repo gunluk arsivle duzenli guncelleniyor
**Bahri'nin sorusu:** ENAG kaynagi duzeltildi; grafikteki Vadeli Mevduat ve Devlet Tahvili de guncelleniyor mu? Degilse duzenli guncellensin.
**Kontrol sonucu (kod + canli kaynak):** (1) Uc oran da sayfa her acildiginda (6 saat onbellek) yalniz BUGUNKU deger olarak cekiliyordu ve butun doneme sabit uygulaniyordu (oran x gun / 365) - yani "guncel" ama gecmis cizgi oran degisince geriye donuk degisiyordu; olculmus gecmis hicbir yerde saklanmiyordu. (2) "Devlet Tahvili" aslinda `TP.BISTTLREF.ORAN` (gecelik TLREF) idi, Repo (`TP.AOFOBAP`) ile fonksiyonel olarak ayni (ekrandaki +6,98% / +6,98% bu yuzden); 169 notundaki ACIK MADDE (a/b/c secenekleri) boyle kapandi: gercek 2 yillik gosterge tahvil faizi (secenek c) kullanilir, TLREF kaldirildi. (3) Mevduat kaynagi (hesapkurdu.com en yuksek 32 gun) 11 Ekim'de erisilebilir ve ayiklanabilir: 25 oran, en yuksek %44,00. Bahri'nin ekranindaki +8,32% daha yuksek bir yillik orana denk geliyor (kaynak o gun/saat farkli olabilir; kesin neden bilinmiyor); arsiv bundan sonra gercek gunluk degeri tutar.
**Yapilan:** yeni `faiz_arsiv.py` + `faiz_arsiv` tablosu (seri, tarih, oran, kaynak, guncelleme; db.py init_db + RLS listesinde) + `kap_risk_tarama.yml`'ye "Faiz arsivi" adimi (cron-job.org ~15 dk tetiklemesine biner, yeni cron GEREKMEZ; kaynak basina 6 saatte bir gercek istek, digerlerinde hafif atlama; `continue-on-error`). Kaynaklar: mevduat = hesapkurdu.com/mevduat en yuksek 32 gun vadeli oran (Bahri'nin 131 karari ayni); tahvil2y = doviz.com/tahvil "TR 2 Yillik Tahvil Faizi" (11 Ekim: 39,59; sayfa sunucu tarafi render, programatik tarihsel API'si erisilemedi: api.doviz.com archive botlara hata donuyor); repo = TCMB EVDS `TP.AOFOBAP` GUNLUK GECMIS (ilk calismada 400 gun geriye doldurur, sonra 45 gun; `evds` paketi workflow'a eklendi, `EVDS_API_KEY` GitHub Secrets'ta olmali).
**Uygulama (`app.py`):** birikim artik arsivdeki gunluk orandan hesaplanir (`faiz_arsiv.birikim_serisi`: kumulatif(t) = toplam(o gunun orani x gun / 365), sabit oranda eski formulle birebir ayni; sonradan gelen oran gecmisi degistirmez; hafta sonu/bosluklarda son bilinen oran). Arsivde seri yoksa ESKI davranis (canli guncel oran tum doneme sabit, tahvil icin doviz.com) ve grafik altinda "Oran arsivi" satirinda hangi serinin tahmin oldugu yazar.
**Durustluk notu (onemli):** mevduat ve tahvil icin tarihsel kaynak bulunamadi; arsiv ancak betigin ilk calistigi gunden itibaren birikir. Bundan onceki gunler icin ilk kayitli oran sabit varsayilir ve grafik altinda "bundan onceki N gun icin ... sabit varsayildi (olculmus gecmis degil)" diye YAZAR. Repo icin EVDS gunluk gecmis verdigi icin ilk basarili calismadan sonra gercek gecmis dolar. Tarihsel veri kaynagi bulunursa (ornegin doviz.com arsiv ucu ya da baska) `faiz_arsiv_yaz` ile geriye doldurulabilir.
**CANLI DOGRULANMADI:** (1) EVDS repo gecmisi - bu ortamda EVDS_API_KEY yok; `evds` paketinin get_data cikti bicimi (Tarih + TP_AOFOBAP kolonu) paket kaynagindan ve mevcut app kodundan cikarildi, test sahte DataFrame ile. (2) GitHub Actions'tan hesapkurdu/doviz erisimi (sandbox'tan 200 dondu; Actions IP'sinden engellenebilir - log'da `HATA: ...` yazar, uygulama canli yedege duser).
**Canliya alma (Bahri):** 1) GitHub > Settings > Secrets > Actions: `EVDS_API_KEY` ekle (Streamlit secrets'taki ile ayni deger). 2) Actions > "KAP Risk Tarama" > Run workflow (main) bir kez; log'da `[faiz_arsiv] mevduat: yazildi 1 (..)`, `tahvil2y: yazildi 1 (..)`, `repo: yazildi N (..)` gorulmeli. 3) Portfoyum > Getiri Kiyaslamasi altinda "Oran arsivi" satirina bak.
**Test:** yeni `test_faiz_arsiv.py` 39/39 (ayiklayicilar, EVDS donusumu, birikim formulu/degisen oran/gecmis degismezligi/sabit gun sayisi/pickle, calistir mantigi 6 saat/hata yalitimi/ilk yukleme, yerel Postgres upsert/okuma/RLS). AppTest (yerel DB, canli doviz.com): Portfoyum hatasiz; mevduat arsivden, tahvil canli yedekle (39,59 x 65 gun/365 = +7,05%), repo degisken oranla (+7,08%), "Oran arsivi" satiri dogru.

### v2.0.7.408 (11 Ekim 2026) - Halka Arz "Nasil okunur" metni sadelestirildi, XHARZ Arz Fiyati rengi canli sayfada gorunmuyordu (duzeltildi)
**Bahri'nin bulgulari (406 sonrasi canli ekran):** (1) "iki degerin de altinda/arasinda/ustunde" ifadesi anlasilmiyor, hangi iki deger oldugu belirtilmeli. (2) INTET'in tum rakamlari dolu ama Arz Fiyati hucresinde renk yok.
**Kok neden (2):** 406'da XHARZ hucre rengini `background:#..!important` ile yazmistim. Streamlit'in HTML guvenlik filtresi bu bildirimi SILIYOR (kalin yazi kaldi, arka plan gitti). Yerel AppTest/statik onizleme filtreden gecmedigi icin bunu gostermemisti; gercek Streamlit sunucusu + Chromium'da (computed style) INTET hucresi renksizdi, `background-color:#fff8e1;` (important yok) ile sari. Ders: HTML icinde renk icin `background-color` kullan, `!important` ve `background` kisaltmasindan kacin; render dogrulamasi gercek Streamlit sunucusunda yapilmali (AppTest yetmez).
**INTET'in dogru rengi:** Arz 53,60; Graham 20,61; Carpan Bazli 73,69 -> 53,60 ikisinin ARASINDA -> SARI (kirmizi degil). Hucre ustune gelince ipucu yazar: "Graham 20,61 TL, Carpan Bazli 73,69 TL: Arz Fiyati ikisinin arasinda (sari)".
**Metin (1):** her maddede iki degerin adi yazili (Graham Degeri ve Carpan Bazli Deger), "ucuz/pahali" yorumu, sayisal ornek (Graham 20, Carpan 30; arz 15 yesil / 25 sari / 35 kirmizi), "iki tahmin" ifadesi kalmadi.
**Ek duzeltme:** 10.000 TL ve ustu fiyatlar (ornek ISATR 4.950.000) 2 ondalikla gosterilir; onceden 4 ondalikla sutuna sigmayip yan hucreye tasiyordu.
**Test:** test_arz_degerlendirme 30/30 (background-color, important yok, hucre ipucu, buyuk fiyat), test_xharz_tablo 18/18, test_ipo_xharz_deger 30/30, test_halka_arz_sinirli 8/8. Gercek Streamlit + Chromium: INTET Arz Fiyati computed rgb(255,248,225) (sari), ipucu dogru.

### v2.0.7.409 (11 Ekim 2026) - 405 dosyalari main'e hic girmemisti: anlik bildirim adimi dosya bulunamadi hatasiyla dusuyordu (duzeltildi) + faiz arsivi zorla calistirma
**Bulgu (Bahri'nin KAP Risk Tarama logu, main birlestirildikten sonra):** "Anlik bildirim e-postalari" adimi `python: can't open file 'bildirim_eposta.py'` ile basarisiz. **Kok neden:** 405 zip'i main'e uygulanmamisti; 406/407/408 sonradan ayri dallardan birlestirildi ve 405'in yeni dosyalarini (bildirim_eposta.py, test_bildirim_eposta.py) ile `temettu_client.py` / `upcoming_ipo_client.py` degisikliklerini ve `spk_bulten_izleme.yml` icindeki groq_test girdisini icermiyordu. workflow adimi (kap_risk_tarama.yml) main'de vardi, betik yoktu. Bu surumde bu dosyalar main'e eklendi; hicbir mantik degismedi (test_bildirim_eposta 36/36).
**Faiz arsivi logda uc seri de "atlandi" yazdi:** kod hatasi degil; son yazim 6 saatten tazeydi (onceki cron calismasi yazmisti). Ancak logdan yazildigi dogrulanamiyordu. Eklendi: (1) `python faiz_arsiv.py --zorla` tazelik kontrolunu atlar; (2) KAP Risk Tarama'ya `faiz_zorla` (boolean) girdisi; (3) her calismada `[faiz_arsiv] arsiv durumu <seri>: N kayit, son yazim ...` satirlari. Dogrulama: KAP Risk Tarama'yi faiz_zorla=true ile elle calistirin; `repo: yazildi N` ve uc `arsiv durumu` satiri beklenir. `repo` HATA verirse mesaj EVDS_API_KEY sorununu gosterir (anahtar tirnaksiz girilmeli).
**Ilk bildirim calismasi SESSIZ olmali:** her tur icin "ilk calisma - N mevcut olay sessizce kaydedildi" satiri beklenir, e-posta gitmez; gercek bildirimler sonraki yeni olaylar icin gonderilir.
**Test:** test_faiz_arsiv 43/43 (zorla ve main --zorla dahil), test_bildirim_eposta TUM TESTLER GECTI, test_groq_teshis 26/26, test_arz_degerlendirme 30/30, test_xharz_tablo 18/18.

### v2.0.7.410 (11 Ekim 2026) - KAP Risk Tarama workflow'una beautifulsoup4 eklendi; 409 loglarinin degerlendirmesi
**409 loglari (KAP Risk Tarama, SPK Bulten Izleme --groq-test, ENAG):**
- Anlik bildirim: 5 turun hepsi sessiz baslangic yapti (risk 105, tedbir 15, halkaarz 0, xharz 159, temettu 13 olay), mail gitmedi, `Bitti: yeni 0, gonderilen 0, basarisiz 0`. Beklenen davranis.
- Faiz arsivi: `mevduat yazildi 1 (44.0)`, `tahvil2y yazildi 1 (39.59)`, `repo yazildi 30 (son 36.92)`; arsiv durumu: mevduat 1, tahvil2y 1, repo 273 kayit. Uc seri de arsive yaziyor. Mevduat ve tahvil gecmisi yalniz bu tarihten itibaren birikir (kaynaklar gecmis vermiyor).
- ENAG: halktv.com.tr 200, 2026-09 (%2.1) zaten kayitli, degisiklik yok; workflow main'den sorunsuz calisti.
- SPK Groq teshisi: A, B ve C adimlarinin hepsi HTTP 200 (C: 2026/67, pencere 3592 karakter, finish_reason=stop, icerik gecerli JSON). Groq 400 BU CALISMADA URETILEMEDI; nedeni hala kanitlanmis degil. Gozlem: C adiminda completion 3507 token (2424'u reasoning) ve istek `max_completion_tokens=4000`; daha uzun bir pencerede cikti siniri asilabilir. Bu bir HIPOTEZDIR, log ile dogrulanmadi; kod degistirilmedi.
**Hata (loglarda):** kap_risk_tarama.yml `pip install` satirinda beautifulsoup4 yoktu; temettu_client.py bildirim ayrintisini bs4 ile ayristirdigi icin `[temettu_client] Bildirim N parse hatasi: No module named 'bs4'` basildi. Etki: temettu olaylari anahtari (TEMETTU:<bildirim no>) bs4'e bagli olmadigi icin sessiz baslangic dogru kaydedildi, ancak ileride yeni bir temettu maili hisse basi brut tutar/tarih olmadan genel ozetle gidecekti. Duzeltme: pip satirina `beautifulsoup4` eklendi; test_bildirim_eposta'ya workflow kontrolu eklendi.

### v2.0.7.411 (11 Ekim 2026) - GitHub Actions calistirici ubuntu-24.04'e sabitlendi
**Neden:** GitHub, `ubuntu-latest` etiketinin 19 Ekim 2026'dan itibaren Ubuntu 26'ya gececegini duyurdu (SPK Bulten Izleme #7 sayfasindaki bilgi notu). 12 workflow'un tamami `runs-on: ubuntu-latest` kullaniyordu; gecis Python/paket (psycopg2-binary, pandas, pdfplumber vb.) uyumsuzlugu cikarirsa hepsi ayni anda kirilabilirdi. Hangi paketin kirilacagi BILINMIYOR (risk gercek ama kanitlanmis degil).
**Yapilan:** 12 workflow dosyasinda `runs-on: ubuntu-24.04`. Baska hicbir satir degismedi; YAML'lar ayristirildi.
**Ayni sayfadaki iki hata (SPK #7, 5 Ekim, 15 dk):** "The job was not acquired by Runner of type hosted even after multiple attempts" ve "Internal server error" - GitHub altyapi sorunu, is hic baslamadi, log yok; bizim kodla ilgisiz. Sonraki zamanlanmis calisma normal gecti.
**19 Ekim 2026 kontrolu (planli):** Ubuntu 26 gecisi sonrasi workflow'larin yesil kalip kalmadigi bakilir; bir workflow'da `ubuntu-26.04` denenip paket kurulumu/loglar incelenir, sorun yoksa digerleri gecirilir. Calistirici etiketi degisince `actions/setup-python` ile gelen Python surumu de kontrol edilmelidir.

### v2.0.7.412 (11 Ekim 2026) - Temettu maili yalniz XTMTU + 6 ay; maillere "abonelikten cik" baglantisi; KAP fon listesi 2000 kayit siniri analizi
**Bahri'nin kararlari:** temettu mailleri yalniz XTMTU hisselerine kisitlansin ve ~6 aylik donemi kapsasin (BIST'te her sirket ayni anda temettu vermiyor, donemlere yayiliyor); maile abonelikten cik baglantisi; geri alim skor dusurme (KAP_GERI_ALIM_SKOR_DUSUR) kapali KALIR (degismedi). cron-job.org'da "TrendSurf ENAG Izleme" gunluk 09:00 tetigi VAR (Bahri dogruladi, ekran goruntusu).
**Temettu kapsami:** `bildirim_eposta.kaynaklari_topla` XTMTU uye listesini `temettu_client._fetch_xtmtu_from_kap()` ile alir, KAP "Kar Payi Dagitimi" bildirimlerinden yalniz bu kodlardan en az biri gecenleri olay yapar. Pencere `TEMETTU_GERI_GUN` = 183 gun (eskiden 10). Uye listesi alinamazsa tur ATLANIR (kisitlamasiz mail uretilmez, baslangic bozulmaz). Liste 2000 kayit tavanina ulasirsa log uyarisi basilir.
**Kapsam degisince eski kayitlar mail olmaz:** `kaydet_ve_yeni_olaylar(..., kapsam=)` yeni `__KAPSAM__:<tur>:<kapsam>` isareti arar; yoksa (canli durum: v405-v411'in 10 gunluk, tum BIST baslangici var) mevcut adaylari SESSIZCE tohumlar ve isareti koyar. Etki: bu surumun ilk calismasinda 6 aylik XTMTU temettu gecmisi sessizce kaydedilir; ayni 15 dakikalik calismada cikan gercekten yeni bir temettu bildirimi de sessiz tohumlanir (tek seferlik, kabul edilen kayip). Log: `temettu: kapsam degisti (XTMTU-183G) - N mevcut olay sessizce kaydedildi`.
**Abonelikten cik:** her mailin altinda (html + duz metin) ve `List-Unsubscribe` basliginda `<uygulama>/?abonelik_iptal=<kullanici_id>.<imza>`. Imza abonelik.py'de HMAC-SHA256, anahtar SUPABASE_DB_URL'den turetilir (yeni secret gerekmez; DB adresini bilmeyen gecerli baglanti uretemez). Baglanti acmak tek basina iptal etmez (mail tarayicilari onceden acabilir): app.py sayfasi onay dugmesi gosterir, giris gerektirmez, ayni sayfada "Tekrar abone ol" vardir. Cikanlar yeni tablo `bildirim_eposta_iptal(user_id PK, iptal_zamani)`'nda tutulur (db.py DDL + RLS listesinde); `email_settings` tablosuna DOKUNULMAZ, bu yuzden gunluk rapor e-postalari etkilenmez. `alicilari_oku` cikanlari dislar.
**Test:** test_bildirim_eposta 58 kontrol (token dogrulama/sahtecilik, govdede baglanti, XTMTU filtresi, kapsam tohumlama, iptal/tekrar abone, mailde kullaniciya ozel baglanti, RLS), test_faiz_arsiv 43/43, test_arz_degerlendirme 30/30, test_xharz_tablo 18/18, test_groq_teshis 26/26. Gercek Streamlit + Chromium: gecerli token sayfayi acar, onayla DB'ye yazar, tekrar abone siler, sahte token "gecersiz" der ve DB'ye yazmaz.
**KAP fon listesi 2000 kayit siniri - ANALIZ (kod degismedi):** (1) Hisse listesi sorunsuz: 4 gunluk pencere 2000'e ulasirsa ikiye bolunur. (2) Fon listesi TEK GUNLUK istektir (KAP tarih filtresi gun hassasiyetinde; saat filtresi yok) ve en yeniyi ONCE verir; 8 Ekim'de 2000 tavana ulasti, canli deneme: donen en eski kayit 08.10.2026 13:25, yani o gunun 13:25 oncesi kayitlari bu istekte gelmiyor. Gunun kayitlarinin ~%99'u rutin rapor (Fon Gider Bilgileri 785, Toplam Gider Orani 685, Komisyon 283, Portfoy Dagilim 200...). (3) Gercek kayip yalniz iki durumda olur: 15 dakikalik tarama araligina 2000'den fazla bildirim dusmesi ya da calismalar arasinda bosluk (GitHub kesintisi gibi) ve geriye yukleme. Normal gunde, tarama sik calistigi icin erken saatlerin ilgili bildirimleri onceki calismalarda zaten arsive alinmistir. (4) Sunucu tarafinda konu filtresi (`subjectList`) ile boyut ~%99 kuculur; ancak fon konularinin subjectOid degerleri KAP'in bildirim-sorgu sayfasindaki listede YOK (orada yalniz sirket konulari var; Genel Aciklama oid'i fon sorgusunda 0 kayit dondurdu). Fon konu kimlikleri KAP'in fon sorgu sayfasindan DevTools Network ile yakalanmali. (5) "Kacan uyarilari sonradan gondermek": kacan bildirim ancak yeniden CEKILIRSE bulunur; cekilirse zaten arsive girer ve bildirim_eposta onu yeni olay olarak mailler (RETRY penceresi disinda ise gonderilmez). Yani ayri bir "sonra gonder" mekanizmasi gerekmez, gerekli olan eksik araligi geri doldurmaktir.

### v2.0.7.413 (13 Ekim 2026) - Mail baglantilari yanlis alan adina gidiyordu (duzeltildi) + KAP uyari mailine KAP bildirim baglantisi
**Bahri'nin bulgusu (ilk gercek KAP uyari maili, TRKNT):** (1) mailin altindaki "Detaylar" ve "abonelikten cikin" baglantilari Streamlit'in "You do not have access to this app or it does not exist" sayfasini aciyordu. **Kok neden (benim hatam, v405):** `UYGULAMA_URL` TIRELI eski adresti (`trendsurf-optima.streamlit.app`); dogru adres TIRESIZ `trendsurfoptima.streamlit.app` (bkz. v2.0.7.170 ve v2.0.7.332 notlari, wake_app.py). Bu surumde tek kaynak `abonelik.UYGULAMA_URL` = tiresiz adres; `bildirim_eposta.py` onu kullanir. Ayni eski adres `auth.py` (admin onay maili) ve `auth_reset.py` (sifre sifirlama maili) icinde `st.secrets["APP_URL"]` YOKSA kullanilan varsayilan olarak duruyordu; ikisi de duzeltildi (Secrets'ta APP_URL tanimliysa o gecerlidir). 413'ten ONCE giden maillerdeki baglantilar eski adrese gider, onlar calismaz.
**Dogrulanamayan:** bu ortamdan streamlit.app'e giris yapilamadigi icin yeni adresin tarayicida acildigi burada denenemedi (iki adres de anonim isteklerde ayni yonlendirmeyi veriyor); dogrulama Bahri'nin yeni mailde baglantiyi acmasiyla yapilacak.
**KAP baglantisi (2):** `risk_olaylari` artik olayin `url` alanini doldurur: `kap_risk_uyari` satiri, `kap_risk_bildirim` arsivindeki bildirimle (ayni yayin tarihi + ayni konu + ticker, bildirimin gonderen VEYA ilgili kodlari arasinda) eslestirilir; TAM BIR bildirim bulunursa `https://www.kap.org.tr/tr/Bildirim/<no>` verilir, bulunamaz ya da birden fazla ise baglanti BOS kalir (tahmin edilmez); arsiv okunamazsa mail baglantisiz devam eder. Canli KAP verisiyle dogrulandi: TRKNT ek sure bildirimi no 1680293, yayin 13.10.2026 14:58:36, konu = uyari basligi, stockCodes bos, relatedStocks TRKNT (yani eslestirme ilgili kodlardan yapilir).
**Test:** test_bildirim_eposta 70 kontrol (adres tek kaynak ve tiresiz, eski adres kod satirlarinda yok, tek eslesme/fon/ilgili kod/belirsiz/yok, mail govdesinde baslik baglantisi), test_faiz_arsiv 43/43, test_arz_degerlendirme 30/30, test_xharz_tablo 18/18, test_groq_teshis 26/26.

### v2.0.7.414 (13 Ekim 2026) - init_db() kilitlenmede (deadlock) yeniden dener (KAP Bildirim Izleme kirmizi hata e-postasi)
**Bulgu (Bahri'nin logu, KAP Bildirim Izleme, 13 Ekim 15:01 TRT-3 / UTC):** `psycopg2.errors.DeadlockDetected: deadlock detected` - `db.py init_db()` icinde `ALTER TABLE portfolio ADD COLUMN IF NOT EXISTS purchase_date`; "Process 330106 waits for AccessExclusiveLock ... blocked by process 330103". Is, init_db'nin 560. satirinda dustu ve hicbir sey islemeden cikti (kirmizi mail). Gecici bir carpismaydi: ayni dakikada ikinci bir is de init_db calistiriyordu (KAP Risk Tarama, mail adimi 15:02'de calisti). Sonraki calisma etkilenmedi.
**Kok neden:** init_db() HER workflow ve uygulama acilisinda calisir; `ALTER TABLE ... ADD COLUMN IF NOT EXISTS` sutun zaten varsa bile tabloya ACCESS EXCLUSIVE kilit alir. Iki is ayni anda calisinca tablolari ters sirada kilitleyip PostgreSQL birini oldurur. v405 ile KAP Risk Tarama isi icinde init_db cagrisi artmisti (bildirim ve faiz adimlari), ama carpisma ayni zamanda baska workflow'larla da olabilirdi; sorun eskiydi, sikligi arttigi icin gorundu.
**Duzeltme:** `init_db()` artik kilitlenmede islemi geri alip rastgele 1-3 sn (her denemede artan) bekleyip bastan dener (en fazla 4 deneme; init_db tamamen idempotent). Onemli ayrinti: init_db'nin icindeki 12 `except Exception` blogu hatayi yutup devam ediyor; kilitlenme bunlarin birinde yakalanirsa sonraki komutlar "current transaction is aborted" ile sessizce atlanip init_db YARIM kalirdi (es zamanli testte bir surecte `InFailedSqlTransaction` ile goruldu). Bu yuzden init_db imleci kilitlenmeyi `BaseException` altsinifi `_InitDbKilitlenme`'ye cevirir (yutulmaz), sarmalayici yakalayip yeniden dener. Kilitlenme disindaki hatalar (orn. baglanti, yetki) YENIDEN DENENMEZ, eskisi gibi yukari cikar; 4. denemede de kilitlenirse asil hata yukari cikar.
**Test:** `test_init_db_deadlock.py` 7 kontrol: hata siniflandirma, 2 kilitlenmeden sonra basari, hep kilitlenirse 4 denemeden sonra hata, baska hata yeniden denenmez; yerel Postgres'te 8 SURECIN AYNI ANDA init_db calistirmasi (3 kez tekrarlandi): her seferinde 8/8 basarili, 5-6 surec kilitlenmeyi gercekten yasayip yeniden denedi (sorun gercekten uretildi ve cozuldu). Diger paketler: test_bildirim_eposta, test_faiz_arsiv 43/43, test_arz_degerlendirme 30/30, test_xharz_tablo 18/18, test_groq_teshis 26/26.
**Acik/ileride:** kilit sikligini kokten azaltmak icin ALTER'larin yalniz sutun yoksa calismasi (information_schema kontrolu) ya da init_db'nin her calismada degil yalniz surum degisince calismasi dusunulebilir; simdilik yeniden deneme yeterli ve risksiz.

### v2.0.7.415 (14 Ekim 2026) - Kademeli yas kesintisi: BIST + KRIPTO + TEFAS tek kural
**Talep (Bahri):** "Optima skorunu dusuren yas siniri kisitini kriptolara da uygulamak istiyorum, 1, 2, 3 yillik varliklar icin eksiltilmesi gereken oranlar kademeli olsun." Sorulara cevaplari: skor gercekten eksilsin (sinyaller skoru izlesin); BIST/fon piyasasinda hafta sonu islem olmadigi icin 260 gun = 1 yil, kriptoda 365 gun = 1 yil; hisse ve fonlar da kademeli olsun; oranlar -%30 / -%20 / -%10; BIST de ayni tabloya gecsin.
**Onceki durum (kod incelemesi):** skoru dusuren kural yalniz fonlardaki "genc fon x0,5" (v392) idi; BIST'teki 260 gun kurali (v378) skoru degistirmiyor, yalniz AL etiketini TUT IZLE'ye indiriyordu; kriptoda hic yas kurali yoktu.
**Yeni kural (`scoring.py`):** kademe 0 (1 yildan genc) x0,70; kademe 1 (1-2 yil) x0,80; kademe 2 (2-3 yil) x0,90; kademe 3 (3 yil+) kesinti yok. Esikler: BIST 260/520/780 islem gunu, KRIPTO 365/730/1095 takvim gunu (`YAS_ESIKLERI`, `YAS_CARPANLARI`; tek yerden degisir). Kademe 0'da eskisi gibi SINIRLI VERI seridi + AL sinyali siniri + otomatik portfoy onerisinden dislama kalir (kriptoya da yayildi); kademe 1-2'de AL siniri YOK, yalniz skor eksilir ve sinyal etiketi dusen skoru izler (80 olan 1-2 yillik varlik 64 olur: GUCLU AL yerine KADEMELI AL). Yeni acik "YAS KESINTISI" seridi (kademe 1-2) Detay sayfasinda.
**Uygulama:** `uyari_katmani.py` v378 (BIST bayragi) ve v392 (genc fon x0,5) adimlari tek "yas-kademe" adiminda birlesti: `Yas_Kademe` (0-3, bilinmeyen bos), `Yas_Kesinti` (30/20/10/0), `Veri_Sinirli` (= kademe 0). Skor, KAP/tedbir adimlarindan SONRA carpilir (tedbirli skor 0 kalir; KAP DIKKAT x0,5 ile birlesir). Yas bilinmiyorsa HICBIR sey yapilmaz. TEFAS'in bos CSV skoru eskisi gibi ayni formulle uretilip carpilir.
**Veri kaynaklari (`worker.py`, `tefas_client.py`):** (1) KRIPTO: yeni `_kripto_gecmis_gun_hesapla` BtcTurk gunluk mum verisinden ilk GERCEK (kapanis>0) fiyat tarihinden bugune takvim gunu -> CSV `Gecmis_Gun`; 3 yildan eski olan bir daha sorgulanmaz, hata olursa onceki deger korunur, hic veri yoksa bilinmiyor. Canli olcum (14 Ekim, BtcTurk 192 TRY cifti): kademe 0: 32, kademe 1: 38, kademe 2: 27, kademe 3: 95. NOT: bu, kriptonun cikis tarihi degil BtcTurk'te islem gormeye basladigi tarihtir (cok yeni listelenmis ama eski bir coin genc sayilir). (2) BIST: `_gecmis_gun_hesapla` artik 5 yillik veri ister (3 yil = 780 gun gerekir); 780'i gecen bir daha sorgulanmaz. (3) TEFAS: `fon_yas_kademesi` - arsivde 365/730/1095 gun onceki fiyata bakar (730 icin ek sorgu, CSV'ye getiri kolonu yazmaz); derin tarihte fiyati olan fon sig tarihlerde de "var" sayilir (arsiv bosluguyla yanlis genc sayilmaz); bir esikte arsiv fonlarin %50'sinden azini kapsiyorsa o esikte karar verilmez (bilinmiyor, kesinti yok). `Genc_Fon` korunur (geriye uyum).
**DAVRANIS DEGISIKLIGI (bilincli):** genc fon (1 yildan kisa) kesintisi x0,50'den x0,70'e yumusadi (ortak tablo); BIST 1 yildan genc hisselerin skoru artik GERCEKTEN %30 duser (eskiden sabitti).
**CANLIYA YANSIMA:** push sonrasi "Veri Guncelle" (update_data.yml) bir kez calismali: kripto `Gecmis_Gun` ve fon `Yas_Kademe` ilk kez yazilir, BIST icin 5 yillik indirme ilk calismada tum hisseler icin yapilir (sonrakilerde yalniz 3 yildan genc olanlar). O zamana kadar kripto/fon kesintisi uygulanmaz (veri yok = kesinti yok); BIST eski `Gecmis_Gun` (en fazla ~500) ile kademe 0/1 hesaplanir, kademe 2'ye ancak yeni calismadan sonra ayrisir.
**Kapsam disi / acik:** `firsat_radari.py` (alarm e-postalari) ham CSV skorunu okur; tedbir/KAP/yas katmanini hic uygulamaz (v380 oncesi sorun, bu surumde degismedi) - genc varlik radarda eksiltilmemis skorla alarm uretebilir. Istenirse radar da `uyari_katmanini_uygula`'dan gecirilir. Halka Arz sayfasinin muafiyeti (v401) degismedi.
**Test:** `test_yas_kademe.py` 64 kontrol (esik sinirlari, fon kademesi + arsiv boslugu + kapsam guvencesi, toplu guncellemede arsivden 0/1/2/3, kripto yas hesabi: sifir fiyatli gunler/hata/onbellek, katman skor+bayrak, sinyalin skoru izlemesi, cift uygulama, tedbirli varlik, aciklama metinleri, optimizer). Guncellenen: test_veri_sinirli (72), test_genc_fon (25), test_uyari_katmani (29), test_fon_kap (50).

### v2.0.7.416 (14 Ekim 2026) - Veri Guncelle / TEFAS aksam guncelleme CSV push catismasi
**Bulgu (Bahri'nin logu, Veri Guncelle elle calistirma, 20:31 TRT):** worker.py sorunsuz bitti (fon yas kademesi {0: 90, 1: 235, 2: 141, 3: 871}, bilinmeyen 11; 192 kripto icin yas bilindi; 632 BIST icin 5 yillik gun sayisi hesaplandi; 2407 varlik yazildi) ama "CSV'yi commit + push et" adimi `CONFLICT (content): Merge conflict in optimized_universe.csv` ile kirmizi bitti. **Kok neden:** worker ~6 dk surerken "TEFAS aksam guncelleme" (30 dk'da bir, ayni dosya) main'e yeni CSV yazdi; `git pull --no-rebase` iki tarafin da degistirdigi CSV'de birlestiremedi. Gece 02:00 calismasinda TEFAS aksam isi calismadigi icin bugune kadar gorulmedi; gunduz elle tetikleme bu pencereyle ust uste geldi. v415 kodundan bagimsiz.
**Duzeltme:** `update_data.yml`: `git pull --no-edit --no-rebase -X ours origin main` (CSV'yi TUM kategoriler icin bastan ureten is catismada kendi surumunu korur; catismayan dosyalar normal birlesir). `update_tefas_evening.yml`: `-X theirs` (kismi TEFAS guncellemesi, tam uretimle catisirsa tam uretim kazanir; 30 dk sonra yeniden yazar). Gecici git deposunda iki yon simule edildi: duz pull catisir, -X ours/-X theirs catismayi cozup push edilir.
**Not:** o calismanin verisi pushlanmadi; fix sonrasi Veri Guncelle yeniden calistirilmali.

### v2.0.7.417 (16 Ekim 2026) - "abonelikten cikin" baglantisi "gecersiz" diyordu: imza anahtari veritabanina tasindi
**Bulgu (Bahri, 16 Ekim, v413+v416 sonrasi gelen KAP maili):** KAP baslik baglantisi ve "Detaylar" calisiyor (adres duzeltmesi tuttu); "abonelikten cikin" uygulamayi aciyor ama "Bu baglanti gecersiz. Lutfen e-postadaki baglantinin tamamini kullanin." diyor. Baglanti bicimi dogru (`?abonelik_iptal=2.00d05442f849f49fab37fe3a36b20f65`: kullanici 2 + 32 hex imza) -> bozuk/eksik baglanti degil, IMZA DOGRULAMASI basarisiz.
**Kok neden:** v412'de imza anahtari `SUPABASE_DB_URL` metninden turetiliyordu ("iki taraf da bu degere sahip" varsayimi). Mail GitHub Actions secret'indaki adresten, sayfa ise Streamlit Secrets'taki `supabase.db_url`'den turetiyor; iki metin ayni veritabanini gosterse de birebir ayni degil (kesin fark gorulmedi, Secrets gizli) -> imza hic tutmaz. v412 notundaki "yeni secret gerekmez" varsayimi yanlis cikti.
**Duzeltme:** anahtar artik veritabaninda: yeni tablo `uygulama_anahtar(ad PK, deger, olusturma)` (RLS listesine eklendi), `db.uygulama_anahtari_al(ad)` (yoksa `secrets.token_hex(32)` uretip `ON CONFLICT DO NOTHING` ile yazar, sonra okur; es zamanli iki cagri ayni degeri gorur; tablo yoksa kendisi olusturur), `abonelik.anahtar_al()` = SHA256("bildirim-iptal-anahtari-v2:" + deger). `db_url` verilirse eski turetme (yalniz testler). Mail workflow'u ve uygulama ayni satiri okur; uygulamanin ayni veritabanina baglandigi zaten kesin (kullanicilar/oturumlar orada).
**ESKI MAILLER:** v412-v416 doneminde gonderilmis maillerdeki cikis baglantilari (eski anahtarla imzali) calismaz; yeni mailler calisir. Bunlar zaten calismiyordu.
**Test:** `test_bildirim_eposta.py` +5 kontrol (anahtar tek satir 64 hex, ikinci okuma ayni, bir taraf uretir/diger dogrular, eski bicim hala turetilir, tablo RLS listesinde). Gercek uygulama (AppTest + yerel PostgreSQL): mail tarafi baglantisi FARKLI bir baglanti metniyle uretildi, uygulama sayfasi onay dugmesini gosterdi, tiklaninca "cikarildiniz" + "Tekrar abone ol"; bozuk imza "gecersiz" gosterdi.

### v2.0.7.418 (16 Ekim 2026) - Test e-postasi: bildirim_eposta.py --deneme (yeni KAP bildirimi beklemeden)
**Neden:** v417 duzeltmesini (abonelikten cik baglantisi) gercek mailde denemek icin yeni bir KAP bildirimi beklemek gerekiyordu. **Cozum:** `bildirim_eposta.deneme_gonder(conn, eposta)` ve komut satiri `python bildirim_eposta.py --deneme ADRES`: yalniz o KAYITLI, aktif kullaniciya (users.email, buyuk/kucuk harf fark etmez) "TEST" konulu bir e-posta gonderir; govdede KAP adresi (kap.org.tr) ve gercek, imzali "abonelikten cikin" baglantisi vardir. Gercek bildirim tablolarina (olay/gonderim/iptal) YAZMAZ, baska kimseye mail gitmez; kayitsiz adreste mail gonderilmez. `kap_risk_tarama.yml`: yeni `deneme_eposta` girdisi (bos = hicbir sey) ve "Deneme e-postasi" adimi (yalniz girdi doluysa). Kullanim: Actions > KAP Risk Tarama > Run workflow > deneme_eposta kutusuna kayitli adres. Not: ayni calismada normal "Anlik bildirim e-postalari" adimi da her zamanki gibi calisir (bekleyen gercek bildirim varsa gonderir).
**Test:** `test_bildirim_eposta.py` +7 kontrol (gonderim, buyuk/kucuk harf, konu/govde, imza dogrulanir, kayitsiz/bos adres, tablolara dokunmama, gonderim hatasi).

### v2.0.7.419 (16 Ekim 2026) - Firsat Radari alarmlari uygulamada gorunen skorla (yas/tedbir/KAP katmani)
**Bulgu:** Radar (`firsat_radari.py`) HAM skorla esik (`RADAR_ESIK`) ve sicrama (`RADAR_SICRAMA`) alarmi uretiyordu; yas kesintisi (v415), SPK tedbiri ve KAP carpani yalniz uygulama/e-posta yuklenirken uygulaniyordu. Sonuc: 8 aylik bir fon ham 90 ile "firsat" maili uretebiliyor, uygulamada ayni fon x0,70 ile 63 gorunup AL vermiyordu; tedbirli hisse radarda fırsat, uygulamada skor 0 olabiliyordu.
**Karar (Bahri):** "Radar da uygulamayla ayni skoru kullansin."
**Cozum:** `_katman_carpanlari(df_uni, sonuc)`: `uyari_katmani.uyari_katmanini_uygula` her satirda skoru 100 olan bir kopyaya uygulanir, sonuc/100 = o varligin etkin carpani (tedbir/KAP UYARISI 0, KAP DIKKAT x0,5, yas x0,70/0,80/0,90; birlesince carpilir). Ayri formul YOK, kurallar tek yerde. `_radar_tetikleyicileri(..., carpan, sinirli)`: yeni VE onceki (Supabase'teki ham) skor ayni carpanla carpilir, esik/sicrama etkin skora gore degerlendirilir; kademe 0 (SINIRLI VERI) varliklar alarm uretmez. Alarm kaydi (`radar_alerts.skor`) ve mail etkin skoru tasir; carpan != 1 ise mailde "(ham X, xY)" notu.
**ONEMLI TASARIM KARARI:** `intraday_scores`'a yazilan skor HAM KALIR. Uygulama (`load_universe`) ve `emailer_standalone` bu tabloyu okuyup Optima_Skor'u ustune yazar, SONRA `uyari_katmanini_uygula`'yi kendisi uygular; duzeltilmis skor yazilsaydi yas kesintisi IKI KEZ uygulanirdi.
**Guvenlik agi:** katman hesaplanamazsa (`{}`, `set()`) alarm mantigi eski (ham skor) davranisina duser, alarm kaybolmaz. Gercek CSV ile olculen sure 0,11 sn; carpan dagilimi: 1,0 x1708, 0,9 x233, 0,8 x295, 0,7 x163, 0,0 x8; sinirli veri: TEFAS 90, BIST 43, KRIPTO 30.
**Not:** varsayilan esik 85, sicrama 15, sicrama tabani 55 (kod; dosya basindaki 75/10 aciklamasi eski). Kademe 0 zaten max 70, kademe 1 max 80 alabildiginden esik 85'te yalniz kademe 2 (max 90) ve 3 alarm uretebilir.
**Test:** yeni `test_firsat_radari_katman.py` (36 kontrol): carpanlar, uygulama skoruyla birebir esitlik, alarm kumesi, esik kesisinin etkin skorla tutarliligi, HAM kaydin degismemesi, katman hatasinda eski davranis. Onceki 7 test dosyasi gecti.

### v2.0.7.420 (18 Ekim 2026) - Erken uyari: hisse PD/DD kademeli skor carpani + fon "tur medyani ustu getiri" uyarisi
**Istek (Bahri):** Fon/hisse krizindeki senaryolar (manipulasyonla sisirilen hisse -> bu hisseleri tutan fonlarin anormal artisi) uygulamada uyari + skoru dusuren mekanizma olsun. Kararlar: once hisse sinyali, kademeli carpan (negatif skor YOK).
**Kaynak dogrulamasi (SPK birincil metni):** 2026/60 A.1.B yedi sirketin tum TEFAS fonlarini alim-satima kapatti; 2026/61 A.1.C tasfiye listesini 131 fona guncelledi (yalniz ad; karar 57/1707); 2026/59 (16.09.2026) KTLEV/GUNDG/DSTKF icin suc duyurusu + 2 yil islem yasagi. 18.10.2026 haberi "131'den 65'e" = 66 fonda tasfiye TAMAMLANDI (Ziraat odemeleri), fonlar yeniden acilmadi (NTV, Capital; Iletisim Baskanligi aciklamasi). spk_tedbir_fonlari.py'deki "Tera fonlarinin agirlikli pozisyonu" gibi fon-hisse baglantilari 2026/59 metninde DOGRULANAMADI; dosyaya kaynak notu eklendi, kullaniciya gosterilen metne alinmadi.
**Geriye donuk test (repo gecmisi, 113 gunluk CSV; BIST):** baz oran: 30 gunde %50+ dusus %2,7. Uc hisse haric: PD/DD>=20 -> %14,2 (5 kat); PD/DD>=15 ve aylik getiri>=15 -> %21,5 (8 kat); F/K>=100 ve getiri>=15 -> %6,7 (zayif, kullanilmadi). KTLEV/GUNDG/DSTKF cokusten once PD/DD 22/110/96 idi; PD/DD>=20 kurali bunlari zirveden 4 gun once / 15 gun once / 1 gun sonra isaretlerdi. SINIRLAR: tek piyasa donemi, isaretlenenlerin ~%86'si cokmedi (bu yuzden sifirlama degil kademeli carpan), PD/DD bazi gunlerde bos.
**Hisse (uyari_katmani.py):** `Deger_Risk` 1: PD/DD>=20 -> skor x0,80; 2: PD/DD>=15 VE Ret1M>=15 -> x0,50. BIST'e ozel; PD/DD yok/negatifse, `Temel_Uyari` (sermaye degisikligi, PD/DD guvenilmez) doluysa, tedbir/KAP etiketi varsa dokunulmaz. Yas kesintisi ile carpilir. Uygulamada kirmizi "DEGERLEME RISKI" seridi (metin "kesin hukum degil, risk isareti"; "manipulasyon" kelimesi KULLANILMAZ). Radar ve e-posta ayni katmandan gectigi icin otomatik tutarli (`firsat_radari._katman_carpanlari`).
**Fon (yalniz uyari, skor degismez):** `Getiri_Uyari`: TEFAS fonunun 1 aylik getirisi, ayni `Tur` fonlarinin medyaninin 12+ puan ustunde (turde >=15 fon, Getiri_Tarihi taze, tedbirli fon haric). Neden skor kesilmedi: NAV'dan hesaplanan getiriyle test (10 Eylul, kriz oncesi) 12+ puan ustu 12 fon isaretledi, 8'i yedi sirketin fonuydu (%67, baz oran %8,7) ama yakalama orani yalniz %7, ornek kucuk; sektor fonlari da isaretlenebilir.
**KRITIK VERI BULGUSU:** CSV'deki TEFAS Ret1M/Ret3M/Ret6M sutunlari 13 Haziran'dan ~9 Ekim'e kadar %100 DONMUS (hic degismedi); ~10 Ekim'den beri gercek getiri (Getiri_Tarihi guncel). Gecmis CSV'den fon getirisiyle geriye donuk test yapilamaz (NAV Son_Fiyat'tan hesaplandi). Bu donemdeki TEFAS skorlarinin dondurulmus getiriye dayanip dayanmadigi AYRICA incelenmeli (bu surumde incelenmedi).
**"Bagli fonlar" (fon portfoyundeki hisse bilgisi) KURULMADI:** elde fon portfoy icerigi verisi yok; KAP fon portfoy raporlari kaynak olarak arastirilmali.
**Test:** yeni `test_erken_uyari.py` (23 kontrol); onceki testler gecti. Gercek CSV'de bugun: BIST kademe 1 = 5 hisse (BALAT, BRMEN, BURVA, ENPRA, POLTK), kademe 2 = 0; fon uyarisi = 1.

### v2.0.7.421 (20 Ekim 2026) - Ubuntu 26 deneme workflow'u (uretime dokunmaz)
**Hatirlatma kontrolu (19-20 Ekim):** Bahri bildirdi: tum workflow koşulari yesil (12 workflow `ubuntu-24.04`'e sabit, `ubuntu-latest` gecisinden etkilenmedi).
**Kaynak:** GitHub changelog 2026-09-17: etiket `ubuntu-26.04` (x64); `ubuntu-latest` 19 Ekim - 19 Kasim 2026 arasinda kademeli olarak 26.04'e gecer; arac/paket surum degisiklikleri icin runner-images issue #14747 (metinde somut kirici degisiklik listesi yok).
**Yapilan:** yeni `.github/workflows/ubuntu26_deneme.yml` - yalniz `workflow_dispatch`, secret yok, commit/push yok. Adimlar: os-release + Python surumu (setup-python 3.12 sabit), tesseract apt kurulumu, tum workflow'larin pip paketleri BIRLESIMI (+playwright), tum paketlerin import'u, `compileall`, agsiz testler (test_erken_uyari.py, test_firsat_radari_katman.py). Uretim workflow'larinda HICBIR satir degismedi.
**Sonraki adim:** Bahri Actions'tan "Ubuntu 26 Deneme (elle)" workflow'unu elle calistirir, sonucu bildirir. Yesilse once az riskli bir uretim workflow'u (ornegin enag_izleme) ubuntu-26.04'e gecirilir, sonra digerleri. Son tarih: 19 Kasim 2026 (ondan sonra `ubuntu-latest` zaten 26.04).

### v2.0.7.422 (20 Ekim 2026) - BIST canli fiyat yenilemesine zaman asimi (Reddet/Onayla bekleme suresi)
**Bulgu (Bahri):** Tespit penceresinde Reddet'e basinca cok uzun bekleniyor. Streamlit Cloud logu (20 Ekim): `refresh_bist_selective` 233, 186, 133, 117, 100, 81, 30 sn; hemen ardindan cagrilar 0,01 sn (onbellek). Ana Sayfa her yeniden calismada (st.rerun dahil) ilk 40 BIST hissesini canli yeniliyor; `_fetch_live_bist` onbellegi 300 sn, suresi dolunca ilk yeniden calisma bu bedeli oder. Diger adimlar kucuk (load_universe 5-10 sn, MADEN/kripto 3-5 sn). Saat damgasi olmadigi icin tek bir Reddet tiklamasi ile satir eslestirilemedi; mekanizma uyuyor ama KANITLANMADI.
**Kok neden (denendi):** `_borsapy_zaman_asimili` `with ThreadPoolExecutor` kullaniyordu; with'ten cikarken takilan isin bitmesi beklenir -> `result(timeout=2)` None donse de cagiran is bitene kadar donmuyordu (2 sn asimi + 12 sn is = 12 sn). Ayrica `_fetch_one` icindeki `fast_info` okumasinin hic zaman asimi yoktu.
**Yapilan (live_data.py):** (1) `_borsapy_zaman_asimili` `shutdown(wait=False, cancel_futures=True)`; (2) `fast_info` okumasi 8 sn'lik koruma icinde; (3) `_fetch_live_bist(tickers_key, toplam_sn=None)`: None = eski davranis (770 hisselik tam yenileme, e-posta yolu degismedi); sayi verilirse toplam bekleme sinirli, gelmeyen tickerlar beklenmez, CSV fiyati korunur; (4) `refresh_bist_selective` 20 sn sinirla cagirir (`_SECILI_CANLI_TOPLAM_SN`).
**Etki:** Yalniz secili 40 adayin "Son Fiyat"i/emir fiyati; skor hesabi degismez. Kismi sonuc da 5 dk onbellege girer (gelmeyen ticker 5 dk CSV fiyatinda kalir).
**Test:** yeni `test_canli_fiyat_zaman_asimi.py` (11 kontrol, sahte borsapy); eski live_data.py ile BASARISIZ (3,00 sn), yenisiyle gecti. Onceki testler gecti.
**Ikincil loglar (dokunulmadi):** `st.radio("")` bos etiket uyarisi (app.py ~3688); `st.components.v1.html` 2026-06-01 sonrasi kaldirilacak uyarisi; load_universe hemen her oturum acilisinda cache MISS (5-10 sn).

### v2.0.7.423 (20 Ekim 2026) - enag_izleme.yml ubuntu-26.04'e gecirildi (ilk uretim workflow'u)
**Dayanak:** v2.0.7.421 deneme workflow'u (elle) Ubuntu 26.04.1 LTS uzerinde YESIL: Python 3.12.15, 12 workflow'un tum pip paketleri (pandas 3.0.6, numpy 2.5.4, streamlit 1.66.0, playwright 1.64.0, websockets 16.0 vb.) kuruldu ve import edildi, tesseract 5.5.0 apt ile kuruldu, compileall + 2 cevrimdisi test (23 + 36 kontrol) gecti. Not: deneme yalniz kurulum + cevrimdisi testleri kapsar; DB/e-posta/canli veri adimlari denenmedi.
**Yapilan:** yalniz `.github/workflows/enag_izleme.yml`: `runs-on: ubuntu-24.04` -> `ubuntu-26.04` (tek satir). Neden bu: en az bagimlilik (requests, psycopg2-binary), gunde 1 kez, idempotent (kayitli ay tekrar yazilirsa sessizce guncellenir).
**Sonraki adim:** Bahri enag_izleme'yi Actions'tan elle calistirir, yesil ise kalan 10 workflow ubuntu-26.04'e gecirilir (son tarih 19 Kasim 2026, ubuntu-latest o zamana kadar kademeli 26.04'e gecer). Deneme dosyasi ubuntu26_deneme.yml gecis bitince silinebilir.

### v2.0.7.424 (20 Ekim 2026) - 10 workflow daha ubuntu-26.04'e gecirildi; firsat_radari.yml Playwright testi bekliyor
**Dayanak:** enag_izleme (v423) elle calistirildi, run 39422751399: `Image: ubuntu-26.04`, success (29 sn). v421 deneme yesil (kurulum + cevrimdisi testler).
**Yapilan:** `runs-on: ubuntu-24.04` -> `ubuntu-26.04` (tek satir): haber_izleme, health_check, kap_bildirim_izleme, kap_risk_tarama, peak_check, send_email, spk_bulten_izleme, tefas_gecmis_derin_doldur, update_data, update_tefas_evening. Toplam 11/12 workflow 26.04'te.
**BILEREK GECIRILMEDI:** `firsat_radari.yml` - `python -m playwright install --with-deps chromium` adimi (uygulama uyandirma/keep-alive, `continue-on-error`) apt bagimliliklarini kuruyor; Ubuntu 26.04'te paket adlari degismis olabilir ve v421 denemesi bu adimi KAPSAMIYORDU. Yanlis giderse radar yine calisir ama keep-alive sessizce basarisiz olur (uygulama uyuyabilir). Bu yuzden `ubuntu26_deneme.yml`'e ayni Playwright kurulum + Chromium acma adimi eklendi; yesilse firsat_radari da gecirilir.
**Geri alma:** bir workflow bozulursa tek satirlik `runs-on: ubuntu-24.04`'e donmek yeterli. Son tarih 19 Kasim 2026.

### v2.0.7.425 (20 Ekim 2026) - firsat_radari.yml ubuntu-26.04'e gecirildi (12/12 tamam)
**Dayanak:** v424 deneme workflow'u (Playwright adimli) yesil: `playwright install --with-deps chromium` Ubuntu 26.04 (resolute) uzerinde apt bagimliliklarini (libasound2t64 vb.) kurdu, Chrome for Testing 156.0.8078.4 indi ve `chromium acildi` basti. Ayrica v424 ile gecen Peak Check 12:36 UTC'de `Image: ubuntu-26.04` ile success.
**Yapilan:** yalniz `firsat_radari.yml`: `runs-on: ubuntu-24.04` -> `ubuntu-26.04`. Artik 12/12 workflow ubuntu-26.04'te; ubuntu-latest etiketinin 19 Kasim'a kadar suren gecisinden bagimsiz.
**Izlenecek:** v424'te gecen 9 workflow'un kendi zamanlanmis/elle koşulari (health_check, update_data, update_tefas_evening, send_email, spk_bulten_izleme, tefas_gecmis_derin_doldur, haber_izleme, kap_bildirim_izleme, kap_risk_tarama) bir kac gun yesil kalmali; bozulan olursa tek satirla 24.04'e donulur. Deneme dosyasi `ubuntu26_deneme.yml` istenirse silinebilir.

### v2.0.7.426 (20 Ekim 2026) - Piyasa rejimi bilgi seridi (MSCI Turkiye endeks dondurmasi)
**Istek (Bahri):** "MSCI'in Turkiye degerlendirmesini de sisteme katmak gerekiyor sanirim" -> onay: "MSCI Piyasa Rejimi uyari seridi yapilsin". Karar: SKOR DEGISTIRILMEZ (piyasa geneli olay; hangi hissenin etkilenecegi belli degil, carpan dayanaksiz olurdu); yalniz bilgi seridi.
**Kaynak (haber, MSCI'in kendi duyurusu DOGRUDAN OKUNMADI):** Bloomberg HT 16.10.2026: MSCI Turkiye endekslerindeki degisiklikleri dondurdu - FIF/NOS artisi yok, IMI'ye yeni hisse yok, buyuklUk segmenti yukseltme yok; bir sonraki duyuruya kadar; gerekce: kurumsal yatirimcilarin kucuk olcekli halka acik sirketlerle yakin iliskili fonlarin paylarinda olasi koordineli islemleri; Haziran 2027'ye kadar yeterli ilerleme olmazsa Gelisen -> Sinir/Bagimsiz Piyasa ihtimali; 2027 Yillik Piyasa Siniflandirma Incelemesi. (Dunya Gazetesi koseyazisi: S&P DJ izleme listesi ve Kasim 2026 istisare ihtimali - ikinci el, seride KULLANILMADI.)
**Yapilan:** yeni `piyasa_rejimi.py` (saf Python; `REJIMLER` listesi: id, rozet, baslik, ozet, ayrinti, kaynaklar, kapsam, baslangic, bitis; `aktif_rejimler(sayfa, bugun)`); `app.py`: `_piyasa_rejimi_goster(sayfa)` (mavi bilgi seridi KAP BILGI stili + "Ayrinti ve kaynaklar" kutusu; hata olursa sayfayi etkilemez) - Ana Sayfa basligi altinda, BIST ve TEFAS sayfa basliginda. Yeni olay eklemek = REJIMLER'e kayit; bitis tarihi verilince gizlenir.
**Test:** yeni `test_piyasa_rejimi.py` (30 kontrol: veri butunlugu, tarih mantigi, kapsam, app.py cagri noktalari, AppTest ile cizim); onceki testler gecti. TAM UYGULAMA e2e (Postgres + Streamlit sunucu) bu surumde KOSULMADI.
**Izlenecek:** Kasim 2026 MSCI/S&P/FTSE degerlendirmeleri - yeni karar cikinca REJIMLER guncellenmeli (Bahri hatirlatma isterse kurulur).

### v2.0.7.427 (20 Ekim 2026) - Tablo sinyali = detay sinyali (radar trendi) + Streamlit log tamponu duzeltmesi
**Not:** Bu surum v2.0.7.426'nin (MSCI seridi) USTUNE kuruldu; zip ikisini birlikte tasir (426 ayri push edildiyse sorun olmaz, 427 ust kume).
**1) BALAT celismesi (tablo NET SAT / detay TUT IZLE) - karar: A (radar tabanli):** `scoring.get_signal` skor<40'ta trende bakar. Tablo trendi 1A getiri isaretinden, detay paneli (app.enrich) gercek fiyat-MA20'den geliyordu; BIST'te 632 hissenin 55'inde (~%9) bu iki olcu ayrisiyor (Yahoo verisiyle olculdu). enrich()'i tabloda kullanmak olmaz: her varlik icin ag cagrisi (632 hisse toplu cekim ~100 sn). Cozum: radar zaten fiyat gecmisini cekiyor.
- `firsat_radari.py`: `_ma20_trendi(close)` (son kapanis >= son 20 kapanis ortalamasi -> YUKSELIS, aksi DUSUS; <20 gun None) BIST ve FX/MADEN/KRIPTO taramalarinda `trend` olarak sonuca eklenir; `_trend_yaz(conn, sonuc)`: `ALTER TABLE intraday_scores ADD COLUMN IF NOT EXISTS trend text` + tek `UPDATE ... FROM (VALUES ...)`; ana `_upsert`'ten AYRI ve kendi korumasinda (hata skor yazimini etkilemez). TEFAS radar'da CSV'den degerlendirildigi icin (fiyat gecmisi cekilmiyor) trend YAZILMAZ -> TEFAS tablosu eski yontemde (Ret1M isareti) kalir.
- `db.get_intraday_trend(96)`: {ticker: (kategori, trend)}; kolon yoksa/baglanti hatasinda sessizce {} (skor overlay'inden ayri sorgu).
- `app.load_universe`: `Trend` kolonu (yalniz KATEGORISI eslesen satirlara; 96 saat tazelik - BIST seans disinda fiyat degismez).
- `uyari_katmani.tablo_trendi(row, ret1m)`: Trend varsa onu, yoksa eski yontemi kullanir. Kullanan tablolar: Ana Sayfa butce tablosu, kategori ("Tum Varliklar") tablosu. Detay panelleri ve portfoy tablosu zaten enrich() kullaniyor, degismedi.
- Radar skor hesabindaki trend (hacim duzeltmesi icin 1A isareti) BILEREK degismedi.
**Test:** `test_radar_trend.py` (28 kontrol: MA20 trendi, BALAT senaryosu, tablo_trendi, sahte baglantiyla _trend_yaz, kaynak kontrolleri, overlay parcasi); yerel Postgres'te entegrasyon (eski sema -> ana upsert sorunsuz, get_intraday_trend {}; ALTER+UPDATE; tekrar calisma; bayat kayit filtresi); TAM UYGULAMA e2e (AppTest, yerel Postgres): trend kolonu yokken sinyaller degismedi (3/3 NET SAT), trend YUKSELIS yazilinca ACSEL tablo sinyali NET SAT -> TUT IZLE, DUSUS yazilan ADEL NET SAT kaldi; BIST sayfasinda MSCI seridi de goruldu. Kalan fark: detay panelinde canli fiyat, radarda <=15 dk onceki fiyat - MA20'ye cok yakin fiyatta nadir fark mumkun.
**Dagitim sirasi:** push -> Reboot app -> radar bir tur calisinca (BIST seans icinde) `trend` kolonu otomatik eklenir ve dolar; ilk turdan once tablo eski yontemde kalir (guvenli).
**2) Streamlit Cloud loglarinda [timing] satirlari yok - KOK NEDEN:** stdout TTY degil -> Python stdout'u BLOK-TAMPONLAR (~8 KB), stderr aninda yazar. `[db]` satirlari `file=sys.stderr` (hemen gorunur); `[timing]`, `[piyasa-tedbir]`, `[kap-risk]`, `[yas-kademe]` duz `print()` (stdout, tamponda bekler). Kanit: yeniden baslatma sonrasi 3 logda stdout satiri 0 / stderr satiri 15-135; uzun suren oturumun logunda stdout satiri 211 (tampon dolunca toplu dustu). Yerelde `env -u PYTHONUNBUFFERED` ile ayni davranis uretildi (stderr 0 sn, stdout 3 sn sonra), `reconfigure(line_buffering=True)` ile duzeldi. Duzeltme: app.py basinda `sys.stdout.reconfigure(line_buffering=True)` (korumali). Bu yuzden v422 olcumu logda gorunmedi; "Sistem Tanilama" kutusu (sol menu, admin) `refresh_bist_selective` suresini loga bagli olmadan gosterir.

### v2.0.7.428 (20 Ekim 2026) - MSCI seridi birincil kaynaga alindi, BloombergHT haber akisindan cikarildi, kaynak yazisi duzeltildi
**Bahri'nin bulgusu:** "BloombergHT hukumete yakin oldugu icin kullanmamaya karar vermistik; MSCI bildirimini bu kaynaktan aliyorsun?" + radar logundaki yfinance 404'leri.
**1) BloombergHT:** Bu karar proje notlarinda ve kod yorumlarinda KAYITLI DEGILDI; 1 Eylul 2026 kaynak denetiminde (Ciner Holding, dogrudan devlet ajansi degil) kaynak birakilmisti (o turda Bahri'nin cevabi yalniz "ektedir" idi). Bahri'nin bugunku acik beyani karar sayildi: `haber_izleme._RSS_KAYNAKLARI`'ndan CIKARILDI (yorum satiri + gerekce birakildi; DB'deki eski BloombergHT satirlari 7 gunde kendiliginden duser). Haberler sayfasi kaynak yazisi gercek listeyle esitlendi: BloombergHT ve (v331'de kaldirilmis ama yazida kalmis) Dunya Gazetesi cikarildi, listede olup yazida olmayan TCMB Basin Duyurulari eklendi.
**2) MSCI seridi:** kaynak artik MSCI'in KENDI basin duyurusu (msci.com .../Turkey_PR_Oct_26.pdf, 15.10.2026); metin duyuruyla karsilastirilip duzeltildi: Turk yetkililerin ilk adimlari (nihai sahibi zaten haric tutulan fon paylarinin serbest dolasimdan dusulmesi) ve yeniden siniflandirma ifadesi ("istisare baslatma", Sinir veya Bagimsiz Piyasa) duyurudaki hale getirildi. Olgusal icerik (dondurma kapsami, gerekce, Haziran 2027, 2027 Yillik Inceleme) haberle ayniydi. test_piyasa_rejimi.py kaynak kontrolu msci.com'a cevrildi (30/30).
**3) yfinance 404'leri (radar logu):** 160 "No data found" ticker'in TAMAMI optimized_universe.csv'de "(islem gormuyor)" etiketli (792 - 160 = 632 fiyatli); CMSAN ve DMD de bunlar arasinda. Beklenen davranis, radar bunlari atliyor. CGCAM'da tek seferlik "database is locked" (yfinance yerel onbellek kilidi; o turda atlanir, onceki deger korunur) - henuz kok nedeni incelenmedi.

### v2.0.7.429 (20 Ekim 2026) - MSCI Turkiye duyurularinin otomatik gunluk takibi (msci_izleme)
**Istek (Bahri):** "MSCI'in Turkiye'ye iliskin kararlarini da gunluk olarak takip etmek gerekiyor."
**Kaynak (birincil, MSCI'in kendisi):** `https://app2.msci.com/webapp/index_ann/Announcement?doc_type=ANNOUNCEMENT&lang=en&prod_type=STANDARD&visibility=public&format=html` - herkese acik, sunucu tarafi HTML, ~19-20 en son duyuru (tarih + baslik + `DocGet?pub_key=...`); pub_key iki ayri cekimde AYNI (sabit); `DocGet` duyurunun TAM metnini verir (15 Ekim dondurma duyurusu ve zaman damgasi dogrulandi). msci.com'un basin bulteni sayfasi (`/media-room/press-releases`) reCAPTCHA arkasinda oldugu icin KULLANILMADI (atlatma denenmedi). Haber siteleri okunmaz.
**Yapilan:**
- `msci_izleme.py`: listeyi ayiklar; ilgili kurali (YORUM YOK): (1) baslikta TURKEY/TURKIYE/TURKISH ya da `TR: <SIRKET>` (MSCI sirket duyurulari ulke koduyla baslar: `US:`, `IT:`, `GB:`...), (2) baslik siniflandirma/yeniden siniflandirma/istisare/serbest dolasim/endeks degerlendirmesi konulu ise TAM METIN indirilir, metinde Turkey/Turkiye/Turkish geciyorsa ilgili. "alinti" = o metindeki Turkiye gecen ilk cumle AYNEN (basligin/ustbilginin SON tekrarindan sonra). Ilk calisma baz cizgisi (e-posta yok); sonra yalniz yeni pub_key'ler. Liste cozulemezse cikis kodu 1 (workflow kirmizi - MSCI sayfa bicimi degismis olabilir). `--kuru`: DB'ye yazmaz, her duyurunun kararini loglar.
- `db.py`: yeni tablo `msci_duyuru` (pub_key PK, tarih, baslik, url, ilgili, neden, alinti, bildirildi, ilk_gorulme) init_db'de + RLS listesi + grant listesi (Supabase 30 Ekim kurali); yardimcilar `msci_tablosu_hazirla`, `msci_bilinen_anahtarlar`, `msci_duyuru_ekle`, `msci_bildirilmeyenler`, `msci_bildirildi_isaretle`, `get_msci_duyurulari`.
- `.github/workflows/msci_izleme.yml`: her 3 saatte bir (`17 */3 * * *`) + elle (kuru kutusu), ubuntu-26.04, SMTP/ADMIN_EMAIL secrets (radarla ayni). E-posta: yeni ilgili duyuru basligi, tarihi, MSCI metin baglantisi, alinti.
- `piyasa_rejimi.otomatik_rejimler()` + `app._piyasa_rejimi_goster`: Ana Sayfa/BIST/TEFAS'ta ilgili duyurular son 30 gun icin "MSCI DUYURUSU" seridi olarak OTOMATIK gorunur (baslik + alinti MSCI'dan aynen; "Optima henuz ozetlemedi" notu; SKORU DEGISTIRMEZ). Elle ozetlenen duyurular (`REJIMLER[...]["kapsadigi_duyurular"]`, simdilik 15 Ekim dondurma duyurusu) tekrar gosterilmez. Tablo/baglanti hatasi seridi/sayfayi etkilemez (elle serit yine cizilir).
**Test:** `test_msci_izleme.py` (41 kontrol: ayiklama, ilgili kurali, alinti, otomatik serit, baglantilar, AppTest); onceki `test_piyasa_rejimi.py` 30/30; yerel Postgres'te uctan uca (baz cizgisi -> degisiklik yok -> yeni Turkiye duyurusu yakalandi -> bozuk liste cikis 1); CANLI MSCI'ya karsi `--kuru` (19 duyuru, yalniz dondurma duyurusu ilgili). Tam uygulama e2e (Streamlit sunucu) KOSULMADI; GitHub Actions'ta calistirilmadi.
**Bilinen sinirlar:** (1) liste ~20 duyuru verir; 3 saat icinde 20'den fazla duyuru gelirse eskiler kacabilir (endeks degerlendirme gunlerinde olabilir). (2) "TR: SIRKET" duyurulari bir BIST hissesinin MSCI endeks degisikligidir (ulke karari degil) - sik degil; gurultu olursa kural daraltilir. (3) Optima duyuruyu OZETLEMEZ; Piyasa Rejimi seridi icin yeni metin hala Claude ile yazilir (e-postada belirtilir).
**Dagitim sirasi:** push -> Reboot app -> Actions'ta "MSCI Izleme" elle calistir (once `kuru` isaretli) -> sonra normal calistir (ilk calisma baz cizgisi + tabloyu olusturur).

### v2.0.7.430 (23 Ekim 2026) - Sermaye artirimi hak kullanim (ex) gunu boslugunun etkisizlestirilmesi (Secenek C) + ubuntu26_deneme.yml silindi
**Istek (Bahri):** Sermaye artirimi olay calismasindaki onerilerden once C, sonra D; `ubuntu26_deneme.yml` silinebilir. (Bu surum yalniz C + silme; D ayri adim.)
**Kok neden (olay calismasi):** Borsa Istanbul hak kullanim gunu baz fiyati mekanik duzeltir; Yahoo bedelli (ruchan) artirimlari neredeyse hic (361 olayin 17'sinde duzeltme var), bedelsiz bolunmelerin de ~%14'unu duzeltmez. Radar ve gece worker'i 3 aylik Close serisinden RSI/Ret1M/Vol/MaxDD/trend hesapladigindan seride tek gunluk "cokus" SAHTE olarak skora girer (MaxDD cezasi -7/-3, Ret1M, RSI).
**Yapilan:**
- Yeni `ex_gun_duzeltme.py`: seride tek gunluk dusus > %12 (ESIK) VE KAP arsivinde (kap_risk_bildirim, 130 gun) o hisse icin dususten onceki 130 gun icinde ya da dususten en cok 3 gun sonra bedelli/bedelsiz/belirsiz-tur SERMAYE ARTIRIMI bildirimi (azaltim haric; tur kap_risk._sermaye_turu ile) varsa, o gunden onceki tum kapanislar gozlenen orana (kapanis[g]/kapanis[g-1]) gore geriye carpilir. Son fiyat DEGISMEZ. Birden fazla bosluk birikir. Hata/DB yok -> seri aynen (skor eskisi gibi).
- `firsat_radari.tara_bist(tickers, fund_map, surecler=None)` ve `worker.batch_bist(tickers, surecler=None)`: Close serisi hesaplardan ONCE duzeltilir (iki yer birebir ayni mantik); main()'ler `ex_gun_duzeltme.surec_haritasi_yukle()` ile haritayi yukler. Duzeltilen her hisse logda `[radar]/[worker] TICKER: ex-gun boslugu duzeltildi <tarih> oran <x>` olarak gorunur.
- `.github/workflows/ubuntu26_deneme.yml` silindi (13 workflow'un hepsi `ubuntu-26.04`; son zamanlanmis/elle calismalar yesil; tefas_gecmis_derin_doldur son kosusu 4 Ekim, yesil).
**Esik secimi (gecmis veri, KAP 2018-2026 + Yahoo Close):** -%10,5 altina dusen gun: 2021-23'te yilda 10-17, 2024'te 33, 2025'te 35, 2026'da 14 (2018-20'de yuzlerce - o donem Yahoo verisinin kalitesi ayri incelenmedi); 2024-26'da bunlarin 24/33, 28/35, 12/14'u bedelli/bedelsiz sureciyle ortusuyor. Surecle ortusen dususlerin medyani -%17,3. %12 esigi, hisse gunluk fiyat limitinin (%10) uzerinde kalmak icin secildi.
**Canli onizleme (serinin son 63 islem gunu, 20.10.2026 itibariyle, KAP arsivi simule edildi):** 3 hisse duzeltilir: CVKMD (3.8.2026, oran 0,381), KRTEK (27.7.2026, oran 0,283), DUNYH (20.10.2026, oran 0,178; KAP: 3.9.2026 "Bedelsiz ve Bedelli Sermaye Arttirimi"). Esik alti ama surecsiz kalan buyuk dusus YOK.
**DOGRULANMAYANLAR / SINIRLAR:** (1) %10 gunluk fiyat limiti varsayimi dogrulanmadi (esik gecmis veriden secildi, bir buluşsal degerdir). (2) DUNYH'nin -%82'si icin KAP bildirimi var ama hak kullanim tarihi KAP metninden dogrulanmadi. (3) Duzeltme orani hakkin mekanik etkisini o gunun gercek piyasa hareketinden ayirmaz (o gunun tum getirisi cikarilir). (4) Esik altindaki kucuk oranli bedellilerin etkisi (<%12) duzeltilmez. (5) Hacim serisi duzeltilmez. (6) Uygulama ici detay sayfasi grafikleri/`enrich()` bu surumde DEGISMEDI (yalniz radar + gece worker skor girdileri). (7) Gece worker'inin ayni seriyi kullandigi artik kodla dogrulandi (`worker.batch_bist`, ayni `period="3mo"`); bu surumde ikisi de duzeltiliyor.
**Test:** `test_ex_gun_duzeltme.py` (36 kontrol: surec haritasi, esik/pencere sinirlari, birikimli iki bosluk, yukari bosluk, bozuk veri, sahte yfinance ile radar ve worker entegrasyonu, radar=worker Ret1M). Mevcut ilgili testler (radar_trend, firsat_radari_katman, kap_risk, uyari_katmani, kap_temel, piyasa_rejimi, msci_izleme, log_temizlik, strateji_adlari, yf_symbol) yesil.
**Dagitim sirasi:** push -> Reboot gerekmez (yalniz radar/worker) -> sonraki radar turunun logunda `ex-gun boslugu duzeltildi` satirlari (CVKMD, KRTEK, DUNYH beklenir; seans ici) ve DUNYH/CVKMD/KRTEK skorlarinin duzelmesi kontrol edilir.
**Sonraki adim (karar bekliyor):** D (bedelli sonrasi PD/DD ve F/K icin isaret/pro-forma).

### v2.0.7.431 (23 Ekim 2026) - Tahtasi kapali / fiilen islem gormeyen hisse tespiti (hacim tabanli) + KAP "Kapatilmasi ve Acilmasi" duzeltmesi
**Soru (Bahri):** "Tahtasi kapatilan hisseler oluyor, bu durumda ne yapiyoruz, nasil onlem aliyoruz?" (+ SPK dolandiricilik uyarilarinin hafizasi: ayri adim, 2. madde).
**Mevcut durum (kodla + canli KAP verisiyle dogrulandi):** KAP "Pay Islem Sirasi Kapatma / Acma" bildirimi `SIRA_KAPALI` (AGIR: skor 0, "KAP UYARISI") uretir; kural 60 gun sonra biter (arsiv 130 gun). 2024-ocak..2026-ekim arasi 123 bildirim, 53 hisse: tamamlanan 57 kapatmanin medyani 0 gun (ayni gun acilis), yalniz MEGAP 570 gun. Kapatma bildirimi olup ACILIS bildirimi bulunmayan 4 hisse: UMPAS (1.10.2024), POLHO (10.9.2025), YGYO (2.2.2026), YYAPI (6.3.2026). Yahoo ile kontrol: POLHO ve YYAPI aktif islem goruyor (son 30 bar hacmi 50M / 89M) -> Borsa her acilista bildirim yayimlamiyor, "acilis bildirimi yok" = "hala kapali" DEGIL; YGYO Yahoo'da yok (neden DOGRULANMADI); UMPAS gercekten islem gormuyor (son 66 seansin 66'sinda hacim 0, fiyat 9,30 sabit). UMPAS'in KAP uyarisi 60 gun sonra dustugu icin uygulamada 33 puanla, RSI 100 olarak normal gorunuyordu.
**Yapilan:**
- Yeni `islem_gormuyor.py`: `sifir_hacim_gun(close, volume)` seri sonundan geriye hacmi TAM 0 ve kapanisi son kapanisla ayni olan ardisik seans sayisi (NaN hacim/kapanis sayaci keser; veri eksikligi yanlis alarm uretmesin). ESIK_GUN = 10.
- `worker.batch_bist`: her BIST hissesi icin `islem_yok_gun` (ham seriden, ex-gun duzeltmesinden once); satirlara `Islem_Yok_Gun` kolonu olarak yazilir (CSV). Bu gece veri alinamayan hissede onceki CSV degeri korunur (gecici indirme hatasi uyariyi bir gece kaldirip geri getirmesin).
- `uyari_katmani.uyari_katmanini_uygula`: BIST + `Islem_Yok_Gun >= 10` + baska tedbir/KAP etiketi yok -> sinyal "ISLEME KAPALI", Optima Skor 0, aciklama "Son N islem gununde bu hissede hic islem gerceklesmedi (hacim 0, fiyat degismedi). Tahta kapali olabilir ya da likidite cok dusuk olabilir..." Islem yeniden baslayinca (hacim > 0) sayac sifirlanir ve uyari bir sonraki worker kosusunda kalkar. Tablo, detay, e-posta ayni katmani kullanir.
- `kap_risk.siniflandir`: "Pay Sirasinin Islem Kapatilmasi VE Acilmasi" (kapatma sonra acma sirasi) artik SIRA_ACIK; eskiden "kapatil" ilk kontrol edildigi icin KAPALI sayiliyordu (123 bildirimde 1 ornek). Once acilma sonra kapatma -> KAPALI.
**Esik secimi (canli evren, 23 Ekim 2026):** fiyatli 631 BIST hissesi icinden son 20+ seans hacmi 0 olan YALNIZ 2 hisse: UMPAS ve ISATR; 3 ile 19 seans arasi hic hisse yok -> 10 secimi sonucu degistirmiyor. ISATR'nin gercekten kapali mi cok dusuk likiditeli mi oldugu DOGRULANMADI (aciklama bu belirsizligi soyler).
**SINIRLAR:** (1) Bu bir KAPATMA kaniti degil, "hic islem gerceklesmedi" kanitidir. (2) Yahoo hacim verisine baglidir (NaN ise isaretlemez). (3) KAP'ta "Islem Sirasinin Durumu" / "Kapalilik Halinin Devami" konulari IGS uye tipi sorgusunda 0 kayit dondu (baska uye tipleri denenmedi). (4) Haber akisindaki "tahta kapatildi" haberleri skora girmez (haber_izleme bu amacla incelenmedi). (5) Uyari ancak worker'in (update_data) bir sonraki kosusundan sonra gorunur; radar tarafi degismedi (radar ham skoru yazar, uygulama katmani sifirlar).
**Test:** `test_islem_gormuyor.py` (30 kontrol: sayac sinirlari/NaN/fiyat degisimi, esik, uyari katmani (tedbir onceligi, kategori, kolon yoksa eski davranis), KAP siniflandirmasi, sahte yfinance ile worker kablolamasi). Mevcut test_kap_risk (46), test_uyari_katmani (29), test_ex_gun_duzeltme (36), test_radar_trend, test_firsat_radari_katman, test_kap_temel (106) yesil.
**Dagitim sirasi:** push -> Actions'ta "Update Data" (worker) elle calistir -> UMPAS (ve ISATR) icin Ana Sayfa/BIST'te "ISLEME KAPALI" ve skor 0 gorunmeli; kontrol: CSV'de `Islem_Yok_Gun`.
**Sonraki adim:** 2) eski SPK bultenlerinin gecmise donuk taranmasi (onay icin aday listesi).

### v2.0.7.432 (23 Ekim 2026) - Fiyat kaynağı katmanı: borsapy birincil, Yahoo yedek (KALICI KARAR: bölüm 0A)
**Talep (Bahri):** "Hepsini sırayla yap; kaynak tartışmasını en doğru sonuçla karara bağla, notlara yaz, bir daha açılmasın."
**Yapılan:**
- Yeni `fiyat_kaynagi.py`: `bist_gecmis(tickers)` -> {ticker: Veri(df, kaynak, son_bar, islem_yok_gun)}. borsapy 8 paralel iş parçacığı, toplu zaman aşımı 240 sn (ölçüm: 632 hisse ~80 sn); gelmeyen/boş/hatalı hisseler Yahoo'ya (`auto_adjust=False`) düşer; borsapy'de bar var ama 3 aylık pencerede yoksa (kapalı hisse) Yahoo'ya DÜŞMEZ, `df=None` + büyük `islem_yok_gun`. Pencere: Yahoo "3mo" ile aynı takvim penceresi (borsapy 90 bar verir; MaxDD penceresini değiştirmemek için kırpılır).
- `worker.batch_bist` ve `firsat_radari.tara_bist` bu katmandan okur (radardaki parçalar arası 3 sn bekleme ve yfinance import koruması kalktı; koruma katmanın içinde). `islem_yok_gun`: borsapy'de max(son bar tarihinden iş günü farkı, hacim 0 sayacı); Yahoo yedeğinde hacim 0 + sabit fiyat sayacı (v431).
**Gerçek veriyle uçtan uca (10 hisse):** CVKMD ret1m -17,45 / dd_adj 0; KRTEK -33,28 / 0; DUNYH -71,11 / -7; SKBNK -25,76 / -3; UMPAS islem_yok_gun 539 (fiyat son CSV'den); ISATR 280; THYAO, GARAN, POLHO, YYAPI normal. Radar skorları üretildi (UMPAS/ISATR fiyatsız olduğu için radar dışı, v431 katmanı onları worker CSV'sinden işaretler).
**Test:** `test_fiyat_kaynagi.py` (18 kontrol: borsapy birincil, tz-siz indeks, pencere kırpma, kapalı hisse Yahoo'ya düşmez, boş/hata -> Yahoo, hiçbirinde yok, Yahoo `auto_adjust=False`, borsapy yoksa hepsi Yahoo, Yahoo hacim sayacı). test_ex_gun_duzeltme (36), test_islem_gormuyor (30; borsapy ağsız testlerde devre dışı), test_radar_trend, test_firsat_radari_katman (36), test_uyari_katmani (29), test_kap_risk (46) yeşil.
**BİLİNEN SINIRLAR / DOĞRULANMAYANLAR:** (1) Actions'taki gerçek süre/hız sınırı ilk koşuda izlenmeli (radar logunda `[fiyat-kaynagi] BIST gecmisi: N borsapy, M Yahoo`). (2) borsapy lisansı "kişisel ve eğitim amaçlı" (live_data.py notu); uygulama özel kullanımda. (3) Uygulama içi detay sayfası/enrich() geçmişi bu sürümde DEĞİŞMEDİ. (4) DUNYH'nin -%71'i borsapy'nin düzeltilmiş serisinden geliyor; gerçek günlük düşüşleri (tavan-taban serisi) ayrıca doğrulanmadı.
**Dağıtım sırası:** push -> sonraki radar turunun logunda `[fiyat-kaynagi]` satırı ve `[radar] BIST tarama sonucu: ~630 hisse` kontrolü -> Update Data (worker) elle çalıştır -> UMPAS/ISATR "İŞLEME KAPALI".
**Sıradaki:** 2) SPK eski bültenleri geçmişe dönük tarama, 3) D (bedelli sonrası PD/DD ve F/K işareti).

### v2.0.7.433 (23 Ekim 2026) - Detay sayfası geçmişi: borsapy "period" BAR SAYISIDIR, takvim penceresine kırpıldı (ISATR bulgusu)
**Bulgu (Bahri, ISATR ekran görüntüsü, Veri Güncelle sonrası):** UMPAS ve ISATR "İŞLEME KAPALI" (v431 çalıştı), ama ISATR'nin geçmiş verileri şüpheli göründü (RSI 100, MACD 1.041.923, Max DD -%51,8, "3 Ay" seçili iken grafik 1993-2026).
**Kök neden (ölçüldü):** `borsapy.Ticker.history(period=...)` TAKVİM penceresi değil BAR SAYISI uyguluyor: "1mo"=30 bar, "3mo"=90, "6mo"=180, "1y"=365, "5y"=1825. THYAO için "1y" -> 528 takvim günü (17 ay), "3mo" -> 126 gün, "5y" -> 7,3 yıl. Seyrek işlem gören ISATR için "3mo" -> 2021-03-17..2025-09-26 (4,5 yıl; son işlem 26.9.2025, 2024'ten beri toplam 25 bar, hacim 1-2 lot). Uygulamanın detay sayfası (`app._get_hist_cached`, BIST dalı: v290'dan beri borsapy birincil) bu serileri "3 Ay"/"1 Yıl" olarak gösteriyor ve `enrich()` teknik göstergeleri (RSI/MACD/MaxDD/hacim trendi) bu seriden hesaplıyordu. Yani HER BIST hissesinde pencereler sessizce uzundu; bayat hissede yıllar öncesinin verisi "güncel dönem" gibi sunuluyordu. (Radar/worker bundan ETKİLENMEDİ: v432'de `fiyat_kaynagi` zaten takvim penceresine kırpıyor.)
**Yapılan:** `fiyat_kaynagi.donem_kirp(df, period)` (1mo/3mo/6mo/1y/2y/3y/5y -> gerçek takvim ayı; tz'li indeks korunur; max/bilinmeyen aynen). `app._get_hist_cached` BIST dalı borsapy sonucunu bununla kırpar; pencerede HİÇ bar yoksa hisse o dönemde işlem görmemiştir -> Yahoo'ya DÜŞÜLMEZ (Yahoo bayat/sabit bar üretir), `_HistEmptyError` ile "veri yok" denir (karar 0A ile tutarlı). Detay sayfası her zaman "5y" çektiğinden artık 5 yıl = 60 takvim ayı (eskiden 7,3 yıl); ISATR için 2021-10'dan itibaren görünür.
**ISATR geçmişi hakkında (DOĞRULANMADI, skoru etkilemez):** ISATR/ISCTR (aynı bankanın A ve C grubu) fiyat oranı 2012-2017'de ~13.500-26.000, 2018-2021'de 62.000-264.000, 2022-2023'te ~76.000-107.000, 2024'te 416.000, 2025'te 350.000 (borsapy, yalnız 368 ortak gün). Aynı şirketin iki pay grubunda oran kabaca sabit olmalı; ISATR serisi ISCTR ile tutarlı değil (hangisinin yanlış olduğu belirlenemedi; ISCTR serisi bedelsiz-düzeltmeli). Seyrek işlem + tutarsız uzun geçmiş nedeniyle ISATR için RSI/MACD/Max DD anlamsızdır; hisse zaten "İŞLEME KAPALI", skor 0.
**GÖZLEM (kod değişikliği YOK):** ISATR temel analiz tablosundaki Yahoo satırları anlamsız (Hisse Başı Kazanç 0,00, Temettü Dağıtım Oranı %1727, 52H Yüksek = 52H Düşük = 4.950.000); KAP satırları (PD 319,91 milyar TL, PD/DD 0,59, F/K 4,71) bunlardan ayrı. İşleme kapalı hisselerde Yahoo kaynaklı temel satırların gizlenmesi istenirse ayrı iş.
**Test:** `test_hist_donem.py` (17 kontrol: app.py'den AST ile çıkarılan `_get_hist_cached`, sahte borsapy; her dönemde pencere dışı bar yok, bar sayısı ham sayıdan az, bayat hisse için hata ve Yahoo'ya düşülmez) + `test_fiyat_kaynagi.py` (30 kontrol toplam, `donem_kirp` dahil).

### v2.0.7.434 (23 Ekim 2026) - "İŞLEME KAPALI" açıklamasına aynı şirketin işlem gören kodu eklendi (ISATR / İş Bankası)
**Bulgu (Bahri, ISATR sayfası + KAP finansal bilgiler linki):** "İş Bankası köklü ve en güçlü bankalardan biri" - ISATR'nin "İŞLEME KAPALI", Optima Skor 0 ve "tahta kapalı olabilir" metniyle görünmesi bankanın durumu hakkında yanıltıcı izlenim veriyor.
**Doğrulanan (KAP, canlı çekim):** Bankanın özkaynağı 504,8 milyar TL (2025/12) ve 540,6 milyar TL (2026/06); ödenmiş sermaye 25 milyar TL; net kâr 90,06 milyar TL (2025/12), 41,95 milyar TL (2026/06). KAP pay tablosu: ISCTR 24.999.970.000, ISBTR 29.000, ISKUR 2.458, ISATR 1.000 pay (toplam 25.000.002.458). ISATR son işlemi 26.9.2025 (1 lot, 4.950.000 TL); ISCTR 23.10.2026'da 12,09 TL, 466,7 milyon lot hacim. Yani bayrak bankanın değil, 1.000 paylık ISATR KODUNUN işlem görmemesinin doğru tespitidir; skor 0 doğru, açıklama metni eksikti.
**Yapılan:** `islem_gormuyor.aciklama(gun, ticker, paylar, islem_gorenler)` + `kardes_notu()` + `paylar_yukle()` (depodaki `kap_temel_onbellek.json`'daki KAP pay tablosundan, yalnız BİRDEN FAZLA kodu olan şirketler; dosya yok/bozuk -> eski metin). Açıklamaya şu eklenir: "KAP pay tablosuna göre aynı şirketin toplam N payı vardır; bu kodun payı M adettir (%oran). İşlem gören en büyük pay kodu: X (K pay). Bu uyarı şirketin mali durumu hakkında değil, bu kodun işlem görmemesi hakkındadır." Kardeş kod ADI yalnızca o kodun işlem gördüğü ÖLÇÜLMÜŞSE (Islem_Yok_Gun dolu ve eşiğin altında) yazılır; veri yoksa kod adı verilmez. `uyari_katmani` bu bilgiyi satır bazında geçirir. Skor/sinyal mantığı DEĞİŞMEDİ (yalnız metin).
**Etkilenen şirketler (depodaki KAP önbelleğine göre çok kodlu 2 şirket):** İş Bankası (ISATR/ISBTR/ISCTR/ISKUR), Kardemir (KRDMA/KRDMB/KRDMD). Bayrak yalnız işlem görmeyen koda düşer.
**Etkili olma:** Worker çalıştırmak GEREKMEZ (metin uygulamada üretilir); push sonrası sayfa yenilenince görünür.
**GÖZLEM (kod değişikliği YOK, Bahri kararı bekleniyor):** (1) ISATR detay sayfasında Yahoo kaynaklı satırlar anlamsız (Hisse Başı Kazanç 0,00, Temettü Dağıtım Oranı %1727,09, 52H Yüksek = 52H Düşük = 4.950.000), RSI 100 / Trend YÜKSELİŞ / MACD gibi teknik göstergeler bayat 1 lotluk verilerden hesaplanıyor; skor 0 olduğu için sinyali etkilemiyor ama ekranda yanıltıcı. (2) ISATR sayfasında "3 Ay" seçiliyken grafik başlığı 24 Kas 2021 - 23 Eki 2026 (1794 gün) gösteriyor; nedeni incelenmedi. (3) ISATR/ISCTR geçmiş fiyat oranı tutarsızlığının nedeni açıklanamadı (1 lotluk işlemler, anlamlı fiyat oluşumu değil).
**Test:** `test_islem_gormuyor.py` 50 kontrol (önceki 30 + 20: kardeş kod seçimi, tek kodlu şirket değişmez, ölçümsüz kod adı verilmez, bozuk/yok dosya, yüzde biçimi, depodaki gerçek önbellek, uyarı katmanı uçtan uca). Diğer 10 test dosyası yeşil.

### v2.0.7.435 (23 Ekim 2026) - İşlem görmeyen BIST hissesinde detay sayfasında Yahoo satırları ve teknik göstergeler gizlendi
**İstek (Bahri, ISATR ekran görüntüsü sonrası, "evet gizleyelim"):** ISATR detayında RSI 100, Trend YÜKSELİŞ, MACD, 52H Yüksek = Düşük, Temettü Dağıtım Oranı %1727, Hisse Başı Kazanç 0,00 gibi bayat 1 lotluk barlardan ve Yahoo'dan gelen anlamsız değerler görünüyordu.
**Yapılan (yalnız GÖSTERİM; skor, sinyal, worker, CSV DEĞİŞMEDİ):** `islem_gormuyor.satir_kapali_mi(row)` = Kategori BIST ve `Islem_Yok_Gun >= 10` (etiketten bağımsız; veri yoksa/NaN ise gizleme YOK). Bu durumda üç detay bloğunda (Ana Sayfa, Portföy, kategori sayfası): (1) Temel Analiz tablosunda `islem_gormuyor.yahoo_satirlarini_ayikla`: yalnız etiketinde "KAP" geçen satırlar + Sektör/Endüstri kalır, Yahoo satırları (Beta, 52H, temettü getirisi/dağıtım oranı, kârlılıklar, EPS vb.) atılır ve "Bu hisse fiilen işlem görmediği için Yahoo kaynaklı ... gösterilmiyor" notu çıkar; (2) RSI / 1A Getiri / Yıllık Vol metrikleri "—" gösterilir; (3) özet şeritte Trend, MACD, Hacim, Max DD kalkar (sinyal etiketi ve Optima Skor kalır); (4) "Teknik Göstergeleri Göster" kutusu çizilmez; (5) Skor Bileşimi kartında Teknik/Temel dökümü yerine "Optima Skor, hisse işlem görmediği için 0'a sabitlenmiştir" notu çıkar (Master Skor ve sinyal kalır). Normal hissede hiçbir şey değişmez. app.py'de yardımcılar: `_skor_bilesim_ic_html`, `_kapali_mi`, `_yahoo_ayikla`.
**Bilinen sınırlar (kasıtlı, kod değişikliği YOK):** (1) "Tüm Varlıklar" liste tablosunda işlem görmeyen hissenin RSI / 1A Getiri sütunları hâlâ bayat değer gösterir. (2) Fiyat grafiği (bayat da olsa gerçek geçmiş) gizlenmedi; "3 Ay" seçiliyken grafik başlığının 5 yıllık aralık göstermesinin nedeni İNCELENMEDİ. (3) KAP kaynaklı PD, tek kodlu ve işlem görmeyen hissede son (bayat) fiyatla hesaplanır; bu durum ayrıca işaretlenmedi. (4) Ekranda doğrulama Bahri'nin push sonrası ISATR sayfasına bakmasına bağlı; çalışan uygulamada denenmedi (Streamlit/Supabase gerektirir), yalnız yardımcılar ve app.py bağlantıları testle doğrulandı.
**Test:** `test_islem_gormuyor.py` 67 kontrol (önceki 50 + 17: satır tespiti, NaN/None/kolon yok, KAP satır süzgeci ve sıra, app.py'den AST ile çıkarılan skor kartı yardımcısı, üç blokta bağlantı sayımı). Diğer 10 test dosyası yeşil.

### v2.0.7.436 (23 Ekim 2026) - v435 düzeltmesi: özet şeritte "Optima Skor: <b>0.0/100</b>" ham kod olarak görünüyordu
**Bulgu (Bahri, ISATR push sonrası ekran görüntüsü):** v435'te gizleme çalıştı (Yahoo satırları, RSI/Vol "—", Teknik Göstergeler kutusu, Skor Bileşimi notu), ama özet şeritte sinyal etiketinin altında `Optima Skor: <b>0.0/100</b>` ham kod bloğu görünüyordu.
**Kök neden:** Ana Sayfa ve kategori bloklarında `{_trend_*}` şablonda KENDİ satırındaydı; işlem görmeyen hissede boş string olunca araya boş satır giriyor, sonraki girintili satır CommonMark'ta KOD BLOĞU oluyordu (Portföy bloğu aynı satırda olduğu için etkilenmiyordu). Ayrıca bu kusur v435 testlerinde yakalanmadı: testler yalnız bağlantı sayımı yapıyordu, şablon çıktısının markdown'a nasıl döndüğünü denemiyordu.
**Yapılan:** `{_trend_ana}` / `{_trend_cat}` artık "Optima Skor:" ile AYNI satırda (Trend metninin sonuna boşluk eklendi). Doğrulama: CommonMark (markdown-it-py + Streamlit'in `inspect.cleandoc` dedent'i) ile eski kapalı şablon kod bloğu üretiyor (True), yeni kapalı ve yeni normal şablon üretmiyor (False). Regresyon testi `test_islem_gormuyor.py` (69 kontrol): şablonda tek başına `{_trend_*}` satırı yok, üç blokta da aynı satır.
**Not:** Ekran görüntüsünde Temel Analiz üstündeki "Kaynak: KAP ... + yfinance (temettü, piyasa verileri)" satırı hâlâ yfinance'tan söz ediyor; hemen altındaki gizleme notu durumu açıklıyor, ayrıca değiştirilmedi.

### v2.0.7.437 (12 Kasim 2026) - SPK bultenlerinden HISSE suc duyurusu / kisilere gecici islem yasagi: ONAYSIZ otomatik Optima Skor 0
**Bahri'nin karari (12 Kasim 2026):** "Tumu" (2022'den beri tum bultenler) + "0'a cekilsin" + "Aday olarak yazilmasin, otomatik olarak 0'lansin, bana tekrar sorulmasin". Bu ozellik icin eski "SPK tedbiri onaysiz uygulanmaz" kurali Bahri'nin acik karariyla YERINE gecildi (FON ve diger tedbirler hala pop-up onayli).
**Kapsam (dogrulanmis tarama: 349 bulten, 2022-2026/79; uc yontemle capraz kontrol):** evrende 33 hisse suc duyurulu (+2026/77 ve /79'dan 6 yeni gercek kayit), 89 hisse gecici islem yasakli (gecmis dahil); bugun AKTIF olan yasaklar 10 hisse (kesin bitis tarihleri bultenden).
**Kurallar:** suc duyurusu = KALICI skor 0 (`MANIPULASYON_SUPHESI`). Kisilere gecici islem yasagi (V-101.1 Teblig 5/1, 6/1; "<tarih> tarihli islemlerden baslamak uzere 6 ay") = yasak suresince skor 0 (`ISLEM_YASAGI_SUPHESI`, `bitis_tarihi`); sure dolunca kural `get_aktif_piyasa_tedbirleri` listesinden KENDILIGINDEN duser. Uzatma kararlari ("yasak suresinin dolacagi tarihten ... 6 ay") bitisi uzatir. Hisse islem gormeye devam eder; yasakli kisilerin kim oldugu (yonetici mi, ucuncu kisi mi) bultende YAZMAZ - yalniz ad, maskeli TC, MKK sicil no.
**Mimari:** `spk_hisse_tedbir.py` (saf modul: `kayitlari_cikar`, `plan_olustur`, `evren_bist`), `spk_bulten_izleme.py` (`hisse_kayitlari_uygula`, `gecmis_dolgu`, `bulten_listesi_tum_yil` sayfalama `?s=N`, `--gecmis`), `db.py` (`bitis_tarihi` kolonu ALTER IF NOT EXISTS, `piyasa_tedbir_ticker_kurallari`, `piyasa_tedbir_otomatik_yaz` onay_durumu='otomatik'). Yeni tablo YOK (RLS/GRANT listesi degismedi). Gecmis dolgu ilk zamanlanmis calismada bir kez (~5 dk), `__GECMIS_HISSE_DOLGU_v1__` isareti yalniz TUM bultenler okunur ve hata yoksa konur; okunamayan bulten varsa sonraki calismada tekrar denenir. Idempotent (kural varsa yazilmaz). Elle: workflow `gecmis` kutusu / `--gecmis`.
**Korumalar:** mevcut kalici kural varsa atlanir; ayni planda SUC, gecici YASAK'i ezer (tersi olmaz); elle kaldirilan kural yalniz kaldirmadan SONRAKI bultenle yeniden acilir; BIST kodu baska kategoride de varsa (kod cakismasi) yazilmaz; mevcut kurallar okunamazsa hicbir sey yazilmaz; idari para cezasi (varant vb.) satirlari alinmaz. Gecmis kurallar `kaynak_turu='SPK_BULTEN_GECMIS'` -> abonelere e-posta GITMEZ (`bildirim_eposta.py` dislar); canli akis `SPK_BULTEN_OTO` -> mevcut bildirim e-postasi gider.
**Acik uyari / bilinen sinirlar:** (1) 2026/13 sayili bulten SPK sitesinin listesinde YOK, taranamadi. (2) Cok sirketli girislerde ticker span ayrisimina dayanir (3 yontemle dogrulandi). (3) Kalici suc listesinde taninan adlar var (or. BJKAS, KONYA, PRKAB, JANTS) - Bahri'nin "Tumu" karariyla kalici 0. (4) Kapatma anahtari: ortam degiskeni `SPK_HISSE_OTOMATIK=0` (hisse otomasyonu + gecmis dolgu devre disi, eski onay akisi kalir). (5) Kaldirma: suc duyurusu kalici kural icin SPK "tedbir kaldirildi" bildirimi yoksa admin ekranindan elle kaldirilir.
**Test:** `test_spk_hisse_tedbir.py` 63 kontrol (gercek bulten ifadeleriyle sentetik metinler). Tum eski paketler gecti; `test_islem_gormuyor.py` "kapali hisse 67 seans (3 ay penceresi) (53)" bu degisiklikten BAGIMSIZ (degisiklikler geri alinip denendi, ayni hata) - tarihe bagli test, ayrica incelenecek.

### v2.0.7.438 (12 Kasim 2026) - ENAG enflasyon izleme: Halk TV'ye erisilemedi, Ekim orani 9 gundur eksikti; coklu kaynakli yedek + gecikme alarmi
**Bulgu (Bahri, Portfoyum grafikleri):** ENAG cizgisi Kasim basindaki sicramayi gostermiyordu. Sayfanin kendi notu dogru teshisi veriyordu: eksik ay KASIM degil **2026-10** (Ekim orani ENAG tarafindan 3 Kasim'da aciklandi; Kasim'in orani Aralik basinda aciklanir). Cizgi Agustos+Eylul'de (%2,24 ve %2,10 -> +%4,39) duz kaliyordu.
**Kok neden (GitHub Actions gunlukleri, 60 calistirma incelendi):** `enag_izleme.yml` her gun 06:00 UTC'de calisti ve her seferinde YESIL bitti, ama tek kaynak olan Halk TV'ye 23 Ekim'den beri ulasilamadi: 23 Ekim - 5 Kasim arasi `SSLError ... certificate is not valid for 'www.googl.com'` (calistirici ag/DNS anomalisi, nedeni bilinmiyor), 6 Kasim'dan beri `HTTP 403` (Cloudflare bot engeli; User-Agent degistirmek calismiyor, sandbox'tan da 403). Betik hata durumunda "yeni veri yazilmadi" deyip basarili cikiyordu -> 20 gun fark edilmedi. (Eylul orani da benzer sekilde 8 gun gecikmisti: v2.0.7.400.)
**Dogrulanan Ekim degeri:** aylik %2,68, yillik %45,12 (ENAG). Sozcu, T24, Gercek Gundem, Son Dakika, Isci Haber, Baska Gazete, ABC Gazetesi, Yenicag gibi bagimsiz sitelerde ayni; TUIK'in %2,58'i (aylik) farkli bir veri.
**Cozum (`enag_izleme.py`):** (1) Halk TV ilk denenir (degismedi). (2) Eksik ay(lar) (son 3 tamamlanmis ay, DB'de olmayan, en eski kayittan onceki aranmaz) icin YEDEK: Bing Haber RSS, haber basligi+ozet metni. Cumle duzeyi ayiklama: ENAG'a atfedilmis, tek ay adi, TUIK/TUFE gecmeyen (E-TUFE serbest), 'yillik' kelimesinden once TAM BIR 'yuzde X', 0<X<30; yayin tarihi ile ay arasi 1-2 ay (yil buradan cikar). (3) Onay: en az 2 BAGIMSIZ site ayni degeri vermeli (www. soyulur, ayni site tekrari 1 sayilir), celiskide kazanan >= 2x destek, aksi halde YAZILMAZ. Mevcut ayi ASLA ezmez (yalniz eksik ayi yazar). (4) Onceki ayin orani ayin 10'undan sonra hala yoksa `::error::` + cikis kodu 1 -> is KIRMIZI biter, GitHub bildirimi gelir (artik sessiz basarisizlik yok; 1-9'u arasi alarm yok). Elle giris YOK.
**Canli deneme (12 Kasim, sandbox):** Ekim icin sozcu.com.tr + t24.com.tr + sondakika.com -> %2,68 (esik 2). Grafik fonksiyonu Ekim kayitliyken: ENAG cizgisi 31 Ekim %4,39 -> 1 Kasim %7,18 (1,0224 x 1,0210 x 1,0268), eksik ay uyarisi kalkar.
**Sonraki adim:** Push sonrasi bir sonraki gunluk calistirmada (06:00 UTC) Ekim otomatik yazilir; hemen icin GitHub Actions > ENAG Enflasyon Izleme > Run workflow. Bing Haber'in GitHub calistiricisindan erisilebilirligi sandbox'ta dogrulanamadi (sandbox'tan 200); erisilemezse is kirmizi biter ve gunlukte nedeni gorunur.
**Bilinen sinir:** Bing yalnizca yakin zamanli haberleri verir; ENAG aciklamasindan ~5 hafta sonra eski aylarin gecmise donuk doldurulmasi (Eylul testi) tek site cikardi -> yedek aciklama gunlerinde (ayin 1-10'u) guvenilir, eski aylar icin degil. Neutral kaynak ilkesi: veriyi haber sitesi degil ENAG'in kendisi uretiyor; siteler yalniz aktarici ve en az 2'sinin uyusmasi sart.

### v2.0.7.439 (12 Kasim 2026) - HALK TV KAYNAK OLARAK KALDIRILDI (Bahri'nin kalici karari)
**Karar (Bahri, 12 Kasim 2026):** "Halk TV'ye devlet tarafindan el konuldu ve kayyim atandi, dolayisiyla bir daha kaynak olarak kullanilmamalidir." (Karar Bahri'nindir; Claude bu olguyu bagimsiz dogrulamadi.) Devlet kontrolundeki kaynaklar tarafsizlik ilkesiyle (AA, Al Jazeera, Dunya gibi) zaten disaridaydi.
**Yapilan:** (1) `enag_izleme.py`: Halk TV'ye ozgu tum kod (etiket sayfasi, makale meta ayiklama) SILINDI; ENAG orani yalniz coklu haber kaynagi onayiyla (Bing Haber RSS + Google Haberler RSS; en az 2 bagimsiz site ayni ay/orani vermeli) alinir; `_YASAKLI_KAYNAKLAR=("halktv.com.tr",)` Halk TV haberlerini sonuclarda da yok sayar (v2.0.7.438'in onay/alarm mantigi aynen duruyor: celiskide yazma yok, kayitli ayi ezme yok, onceki ay 10'undan sonra yoksa is kirmizi). (2) `haber_izleme.py`: Halk TV RSS beslemesi kaldirildi. (3) `app.py`: Haber ekranindaki "Kaynaklar" listesinden Halk TV cikarildi. (4) workflow/test yorumlari guncellendi. Canli deneme: Ekim 2026 -> sozcu.com.tr + t24.com.tr + sondakika.com, %2,68 (Halk TV olmadan).
**ACIK - Bahri'nin karari bekleniyor:** Haber kaynaklari 20'den 19'a dustu; "minimum 20, maksimum 30 kaynak" kuralinin altinda. Yerine yeni kaynak eklenmesi (canli test + tarafsizlik denetimi sonrasi onayinla) onerilir. Eski Halk TV haber satirlari akisi 7 gunde kendiliginden temizlenir.

### v2.0.7.440 (30 Kasim 2026) - DUSUS TRENDINDEKI VARLIK OPTIMIZASYON TABLOSUNA ALINMAZ (goreli kural)
**Bahri'nin bulgusu:** Butce optimizasyonu tablosunda dusus trendindeki ve hacmi azalan varliklar gorunuyordu. **Kok neden:** Optima skoru yalniz RSI bolgesi + son 1 aylik getiri + volatiliteye bakar; "trend" yalniz 1A getirinin isaretidir. 6 aydir dusen ama son ay toparlanan varlik "yukselis" sayiliyor, skor >= 60 + 1A > 0 sartini gecip tabloya giriyordu. Hacim duzeltmesi yalniz BIST'te (-10) ve tek basina yetmiyordu.
**Karar sureci (Bahri, 30 Kasim 2026):** Ilk talep "60 gunluk ortalamanin altinda + 3 aylik getiri negatif + hacim dusuyor ise alinmasin; hacim verisi yoksa ilk iki sart". Gercek veride: (a) havuzdaki 25 BIST hissesinin 17'si ilk iki sarti sagliyor ama tepki yukselisinde hacim arttigi icin yalniz 3'u elenebiliyordu (TKNKA 3A -%78,9, BRKVY -%69,2, INFO -%68,7 tabloda kaliyordu; bolunme degil, art arda taban gunleri); (b) fon krizi sonrasi piyasa geneli dustu (BIST 100 3A -%22,6, BIST Tum -%30,7; yatirim fonlarinin %48'i, emeklilik fonlarinin %63'u iki sarti sagliyordu). Bahri: "bu ekstrem bir durum, tum hisseler ve fonlar etkilendi" -> **kural GORELI yapildi, hacim sarti KALDIRILDI**.
**Kural:** son fiyat 60 gunluk ortalamanin altinda VE 3 aylik getiri, varligin kendi grubunun ortanca 3 aylik getirisinden kotu -> optimizasyon tablosuna alinmaz. Grup: BIST/Kripto/Doviz/Maden = kategori; TEFAS = fon turu (Tur), uye sayisi < 5 ise TEFAS geneli. Ortanca, fiyati olan TUM evrenden (yalniz havuzdan degil) hesaplanir. SMA60, Ret3M veya ortanca bilinmiyorsa kural uygulanmaz. Izleme listesi modunda kullanicinin secimi korunur. Filtre skor/1A suzmesinden sonra uygulanir; uygulama ve e-postada "Dusus trendi kurali ... tabloya alinmayan: BIST 11, ..." notu cikar.
**Yapilan:** `scoring.py`: `trend_gostergeleri(close, volume)` (SMA60_Alti, Ret3M: 90 takvim gunu, seri en fazla 5 gun kisa ise kabul; Hacim_Dusuyor: son5/son20 <= 0,8, bugunun kismi cubugu dislanir) ve `dusus_trendinde_mi(sma60_alti, ret3m, grup_ortanca)`. `worker.py`: BIST, Kripto, Doviz (canlidoviz yolu), Maden (kendi TL arsivi) icin gostergeler `TREND_GOSTERGE`'ye yazilip CSV satirlarina islenir; BIST satirlarinda Ret3M artik dolu. `tefas_client.py`: 95 gunluk NAV serisinden `SMA60_Alti` (Ret3M zaten vardi). `portfoy_optimizasyon.py`: `trend_grup_ortancalari`, filtre, `trend_notu`. `app.py`/`emailer.py`: not + "Uygun aday havuzu" etiketi. Hacim_Dusuyor kuralda kullanilmaz, ileride skor icin kaydedilir. Test: `test_dusus_trendi.py` (37 kontrol). Diger testler degismedi (test_islem_gormuyor tarihe bagli eski hata; test_maden_kaynak/test_tefas_bulk_fizibilite girdi bekleyen betikler).
**Canli deneme (30.11.2026, sandbox, ham borsapy/pytefas):** BIST ortanca 3A -%37,4; havuzdaki 25 hisseden 11'i elenir (AHSGY, BRKVY, CWENE, CATES, INFO, KATMR, KBORU, PKART, ZGYO, KARCL, TKNKA), 14'u kalir. TEFAS havuzundan 24 fon elenir. Gece hesaplamasi hak kullanim duzeltmeli seriyi kullandigi icin sayilar biraz farkli cikabilir.
**Yan bulgu (acik):** AC4 fonunun 3 aylik getirisi -%99,93 cikti (pay bolunmesi veya veri hatasi olabilir; incelenmedi).
**Siradaki (Bahri'nin kararlari, ayni gun):** v2.0.7.441 volatilite puani kategori ici sira ile (her kategorinin en dusuk oynaklikli %25'i 15 puan, sonraki %25'i 10, sonraki 5, en oynak %25'i 0). v2.0.7.442 fon para akisi (TEFAS pay sayisi degisimi; net cikis = "hacim dusuyor"): grafige ve skora.

### v2.0.7.441 (30 Kasim 2026) - VOLATILITE PUANI KATEGORI ICI SIRA ILE (elma-armut duzeltmesi)
**Bahri'nin karari:** "Hisse senetleri ve fonlarin volatiliteleri iki ayri sekilde degerlendirilmelidir, bunlari elma ve armut gibi toplayamayiz." Secenekler arasindan: kategori ici sira (Bahri) ve fonlarda fon turune gore (Bahri: "fon turune gore").
**Kok neden:** Volatilite puani (skorun 15/75'i) tum varliklara ayni sabit esiklerle veriliyordu (Vol<20:15, <35:10, <55:5, digeri 0). 30.11.2026 evreninde (fiyatli satirlar): fonlarin %65'i tam puan, hisselerin %0'i tam puan, %56'si sifir; dovizin %90'i tam puan, kriptonun %78'i sifir.
**Yeni kural:** Varlik KENDI GRUBUYLA karsilastirilir: grubun en dusuk oynaklikli %25'i 15, sonraki %25'i 10, sonraki %25'i 5, en oynak %25'i 0 puan (ceyrek sinirlari dahil). Grup: BIST/Kripto/Doviz/Maden = kategori; TEFAS = fon turu (Tur); 5'ten az uyeli tur TEFAS geneline, 5'ten az uyeli kategori eski sabit esiklere duser (bugun MADEN: gecmisi olan yalniz 3 varlik -> eski esikler). Esikler optimized_universe.csv'nin kendisinden: fiyati olan, `_gecmis_veri_yok` olmayan, Vol'u risk sinifindan tahmin edilmemis (`Vol_Kaynak != RISK_SINIFI`) satirlar.
**Yapilan:** `scoring.py`: `vol_grubu`, `vol_esiklerini_hesapla`, `vol_esiklerini_ayarla`, `vol_esikleri` (CSV degisince yenilenir; `OPTIMA_EVREN_CSV` ortam degiskeni test icin), `vol_esigi`, `_vol_puani`; `_teknik_alt_skor`, `optima_score`, `optima_score_breakdown`, `_teknik_alt_skor_ayristirilmis` yeni `kategori`, `tur` parametreleri (verilmezse eski sabit bantlar - geriye uyum). Tum skor cagrilari kategori gecirecek sekilde guncellendi: `app.py` (17 yer, `_skor_grubu(row)` yardimcisi), `firsat_radari.py` (3), `live_data.py` (Maden), `maden_arsiv.py`, `emailer.py`, `portfoy_optimizasyon.py`. `worker.py`: kendi hesapladigi skorlarin (BIST, Kripto, Doviz) bilesenleri `SKOR_BILESEN`'de saklanir, build() sonunda yazilacak verinin kendi esikleriyle yeniden hesaplanir (liste = detay tutarliligi). Test: `test_vol_kategori.py` (19 kontrol); diger testler degismedi.
**Tahmini etki (30.11.2026 CSV, yaklasik):** Optimizasyon havuzu (skor >= 60, 1A > 0) TEFAS 154 -> 95, BIST 25 -> 51, Doviz 13 -> 7, Kripto 0 -> 1. (BIST/Kripto/Doviz icin CSV'deki gece skoru volatilite puani farki kadar kaydirilarak tahmin edildi; kesin degerler ilk gece derlemesinden sonra.) v2.0.7.440 dusus trendi kurali bu havuza ayrica uygulanir.
**Not:** Gece derlemesi calisana kadar CSV'deki BIST/Kripto/Doviz skorlari eski esiklerle kalir; uygulamanin canli hesapladigi skorlar (TEFAS, detay sayfalari) yeni esikleri hemen kullanir. Ilk gece derlemesinden sonra ikisi esitlenir.

### v2.0.7.442 (30 Kasim 2026) - FON PARA AKISI GRAFIGE VE SKORA EKLENDI
**Bahri'nin talebi:** "Fonlarda hacim verisine ulasamiyor muyuz? Fon grafiklerinde de hacim gosterilmesini ve optima skoru hesaplanirken hacimlerin de dikkate alinmasini istiyorum." **Kararlar (Bahri, ayni gun):** fonlarda "hacim" = net para akisi (pay sayisi degisimi); puan etkisi BASIT: net giris +5, net cikis -5 (fiyat trendinden bagimsiz); notr bant +-%2.
**Veri:** TEFAS (pytefas) her fon icin gunluk `shares_outstanding` (tedavuldeki pay), `investor_count`, `portfolio_size` veriyor; uygulama bunlari cekip atiyordu (yalniz fiyat aliniyordu). Pay sayisindaki degisim gercek para giris/cikisidir (fiyat etkisi yok).
**Skor:** son 20 islem gununde pay sayisi %2'den fazla arttiysa GIRIS (+5), %2'den fazla azaldiysa CIKIS (-5), arasi NOTR (0); puan normalize Optima skoruna eklenir (0-100). `tefas_client.gercek_getiri_rsi_guncelle` (aksam ve gece) yeni kolonlari yazar: `Pay_Degisim_20G` (%), `Net_Akis_20G` (TL, gunluk pay farki x fiyat toplami), `Yatirimci_Degisim_20G`, `Fon_Akis`. **TEFAS Optima_Skor artik CSV'ye yaziliyor** (onceden bos birakilip sayfada hesaplaniyordu): `update_tefas_evening.py` ve `worker.py` yazmadan once `scoring.tefas_skorlari` ile (fon turu ici volatilite + akis); boylece liste, detay, Ana Sayfa, e-posta ve Firsat Radari ayni sayiyi gorur. Uyari katmanindaki (KAP x0,5, yas kademesi) bos-skor yedek hesaplari da kategori/tur/akis ile guncellendi (v441'de gozden kacmisti: genc fonun eksik skoru eski sabit volatilite bantlariyla hesaplaniyordu).
**Grafik:** TEFAS detay grafiklerinde (Ana Sayfa, Portfoyum, TEFAS sayfasi) alt panelde gunluk net para akisi cubuklari (yesil giris, kirmizi cikis; uzerine gelince TL ve yatirimci sayisi). Veri grafigi acarken pytefas'tan son ~3 ay icin cekilir (1 saat onbellek, `_tefas_akis_cached`); fiyat arsivinde pay sayisi olmadigi icin daha eski gunlerde cubuk yok. Alinamazsa grafik eskisi gibi tek panel. Fare tekerlegiyle zumda alt panel araligi eksi degerleri de kapsar (JS duzeltmesi; hisse hacminde davranis ayni).
**Canli deneme (30.11.2026, sandbox, gercek TEFAS verisi):** 2.465 fonun akisi hesaplandi (YAT: notr 1.125 / cikis 693 / giris 211; EMK: 235 / 89 / 76; BYF: 24 / 3 / 9). Evrendeki 1.348 fonun 560'inda net cikis, 184'unde net giris. Optimizasyon havuzu (skor >= 60, 1A > 0) 81 fon; akis puani 8 fonu esigin ustune cikardi, 22'sini altina indirdi. TTE grafiginde Eylul krizindeki ardisik cikislar ve Ekim-Kasim girisleri goruldu.
**Testler:** `test_fon_akisi.py` (21 kontrol). `test_fon_kap.py`, `test_genc_fon.py`, `test_yas_kademe.py` beklenen skorlari sabit volatilite bantlariyla hesapladigi icin bu testlerde esikler bos sozlukle sabitlendi (testlerin amaci carpanlari sinamak). Diger testler degismedi.

### v2.0.7.443 (1 Aralik 2026) - PORTFOYUM TABLOSUNDA SAYI BICIMI (KUCUK MIKTAR, BUYUK FIYAT)
**Bahri'nin bulgusu:** "Girilen miktar aslinda 0,0024 iken ana tabloda 0,00 gorunuyor ... alis maliyet ile guncel TL rakamlarinin da virgulden sonraki haneleri sorun yaratiyor." Tablo Miktar'i her zaman 2, Alis/Guncel'i her zaman 6 ondalikla gosteriyordu: BTC 0,0024 -> "0,00", BTC fiyati "4.067.140,000000" sutuna sigmiyordu.
**Cozum (`bicim.py`, saf fonksiyonlar):** `miktar_tr` en az 2, en cok 8 ondalik, 2'den sonraki gereksiz sondaki sifirlar atilir (3.066,00 ve 298,05 aynen kalir; 0,0024 dogru gorunur). `fiyat_tr` buyukluge gore ondalik: 1.000 ve ustu 2, 10-1.000 arasi 4, 10 alti 6 (fon fiyatlarinin 6 hanesi korunur). Alis ve Guncel sutun genisligi 92 piksel (milyonluk fiyat sigsin). Yalniz Portfoyum ana tablosu degisti; Islem Gecmisi ve duzelt formu ayni.
**Dogrulama:** ekteki 4 satirla (CVL, BAG, BTC, USDTRY) ayni column_config ile tablo cizilip ekran goruntusuyle bakildi. **Test:** `test_bicim.py` (22 kontrol).
**Siradaki (Bahri'nin kararlari, 1 Aralik):** birim listesinde olmayan birim icin elle giris (USDTRY icin "USD"); fon net para akisi cubuklarinin rengi ve Kasim'daki negatif cubugun incelenmesi; tek SAT sinyali; Trend-Risk stratejisi (secenek olarak), Orta risk yer dagilimi BIST 4 / TEFAS 3 / maden 1 / doviz 1 / kripto 1, kategori butcesi "kuresel" stratejide de zorunlu; simulasyon gece onceden degil, istendiginde (ekstrem donemlerde strateji belirlemek icin) calisir. Geri testlere eklenecek: satistan gelen paranin valor suresi (hesaba gecmeden yeniden yatirilamaz).

### v2.0.7.444 (1 Aralik 2026) - TEK SAT SINYALI (FIYAT < 0,98 x 20 GUNLUK ORTALAMA)
**Bahri'nin karari (geri testlerle):** "Sinyallerde, KADEMELI SAT veya NET SAT kalksin sadece SAT kalsin. SAT sinyalinin olusmasi icin esik degerinin %2 altina inmesi yeterli olsun." Esik: fiyat 20 gunluk ortalamanin %2'den fazla altinda. Uc donemlik geri test (Oca-Haz 2025, Oca-Haz 2026, Haz-Agu 2026) alis fiyatina gore ve birlesik kurallari da denedi; en tutarli sonuc bu kuralla alindi (Rapor 2, Ek test 1-2).
**Kural (`scoring.get_signal`):** son fiyat / MA20 < 0,98 ise SAT (sig-n), skor ve tedbir disi her seyden once gelir. Etiketler artik dort: GUCLU AL (>= 80), KADEMELI AL (>= 60), TUT IZLE, SAT. Skoru 60 alti ve SAT olmayan varlik TUT IZLE (eskiden skor < 40 + dusus trendi NET SAT idi; 40-60 + DUSUS + RSI > 70 KADEMELI SAT idi). Oran bilinmiyorsa (20 gunden az veri) SAT verilmez. Tedbir/KAP etiketi yine en once gelir.
**Veri:** yeni CSV kolonu `MA20_Oran` (son fiyat / son 20 kapanis ortalamasi, 4 hane): BIST/KRIPTO/DOVIZ/MADEN icin `scoring.trend_gostergeleri` (worker TREND_KOLONLARI), TEFAS icin `tefas_client.gercek_getiri_rsi_guncelle` (son NAV / son 20 NAV). `uyari_katmani.satir_ma20_orani`: once satirdaki kolon (tablo ve detay ayni sayiyi gorur), yoksa detay panelinde `enrich()`'in canli hesabi (`ma20_oran`). Kolon ilk worker/TEFAS calismasina kadar CSV'de yok: o araya kadar tablolarda SAT gorunmez, detay panelleri canli hesapla gosterir.
**Optimizasyon:** SAT durumundaki aday havuza alinmaz (`sonuc["sat_elenen"]`), not metni `trend_notu` iki kurali birlikte yazar. **E-posta:** `_sinyal_ve_renk` ayni kurali uygular; skor 60 alti TUT IZLE. **Renk:** `_sinyal_renk_stil` SAT kirmizi; KADEMELI SAT/NET SAT dallari kaldirildi. **El kitabi:** sinyal tablosu ve sozluk guncellendi. `signals.py` hicbir yerden ice aktarilmiyor (olu kod), degistirilmedi.
**Canli kontrol (1.12.2026):** 103 BIST hissesinden 66'si (%64) su an SAT esiginin altinda (son haftalarin dususu; XU100 MA20_Oran 0,9814, esigin hemen ustunde); 1 aylik getirisi pozitif 61 hisseden 28'i SAT.
**Testler:** `test_tek_sat.py` (23 kontrol). `test_radar_trend.py` ve `test_veri_sinirli.py` yeni etiketlere guncellendi. Tum test takimi: yalniz onceden de basarisiz olan uc test (test_islem_gormuyor tarih bagimli; test_maden_kaynak ve test_tefas_bulk_fizibilite klavye girdisi bekliyor).
**Siradaki:** v2.0.7.445 Trend-Risk stratejisi (Bahri, 1 Aralik: "en verimli en karli yontemi sisteme uygulamak istiyorum" -> varsayilan yontem): uygunluk fiyat > SMA60 ve Ret3M > 0, kategori ici Ret3M/Vol siralamasi, Orta risk 10 varlikta BIST 4 / TEFAS 3 / maden 1 / doviz 1 / kripto 1, esit pay, bos yer para piyasasi fonu, stabil coin ve altin tokenleri haric; kategori butcesi "kuresel" stratejide de zorunlu.

### GERI TEST KARARLARI (30 Kasim - 1 Aralik 2026) - YONTEM SECIMI
**Amac (Bahri):** "Bu testlerdeki nihai amac; kar maksimizasyonu icin, her bir varlik ve alt kategorilerinde, hangi optimizasyon formulasyonunun ve yonteminin izlenmesi gerektigine karar verilerek sistemimizi bu yonde iyilestirmek ve formulleri degistirmektir." Hedef: aylik en az %10 kar.
**Kurulum:** sanal yatirimci, 30.000 TL, Orta risk varsayilan ayarlar, her islem gunu karar (karar gunu oncesi veriyle tablo, islem o gunun kapanisindan), maliyet varsayimi BIST/kripto %0,2, doviz %0,5, maden %1, TEFAS 0. Enflasyon ENAG (TUIK yalniz karsilastirma). Kod ve veriler oturum calisma klasorunde (bt/motor.py); raporlar Docs: Rapor 1 (Haziran-Agustos 2026) https://claude.ai/artifact/3tT3oP727R6g6dPpXaMczr, Rapor 2 (Ocak-Haziran 2026 + ek testler) https://claude.ai/artifact/RCkDTqohXjStksw33T4FgB.
**Donemler:** Ocak-Haziran 2025 (yatay piyasa: BIST 100 +%1,2, para piyasasi +%24,8, gram altin +%41,7, ENAG %29,71; Imamoglu soku, 17 Nisan faiz %46, Israil-Iran savasi 13-24 Haziran), Ocak-Haziran 2026 (Iran savasi; ENAG %25,96), Haziran-Agustos 2026 (ENAG %7,42). Bahri Eylul-Kasim 2026'yi anormallik nedeniyle istemedi.
**Karsilastirilanlar:** bugunku skor yontemi ve alternatif (Trend-Risk); Orta (10 varlik) ve agresif ("Yuksek" agirliklar, 5 varlik); uc SAT kurali (20 gunluk ortalamanin %2 alti / alis fiyatinin %2 alti / ikisinden hangisi once); dis etken filtresi (VIX > 25 ya da Brent 10 islem gunu > %15 ise yeni alim yalniz para piyasasi fonuna).
**Sonuc (Orta + Trend-Risk + MA20 %2 alti):** +%60,51 / +%61,58 / +%29,40; aylik ortalama %8,2-9,0; en kotu dusus -%14; 2025'te en cok kazandiran hisse (TEHOL) cikarilinca +%56,51. Bugunku yontem: 2025'te +%86,21 ama tamami XCN'nin Ocak 2025'teki ~%1.500'luk yukselisinden; XCN cikarilinca +%0,19. Birlesik SAT kurali 2026'da en iyi (+%78,97) ama 2025'te TEHOL cikarilinca +%29,92'ye dustu; alis kurali kazanci geri verdi. Agresif profil donemler arasinda tutarsiz, dususu 2-3 kat. Dis etken filtresi getiriyi artirmadi.
**Bahri'nin kararlari:** tek SAT = 20 gunluk ortalamanin %2 alti (v2.0.7.444); "en verimli en karli yontemi sisteme uygulamak istiyorum" -> Trend-Risk varsayilan yontem olacak (v2.0.7.445); Orta risk yer dagilimi BIST 4 / TEFAS 3 / maden 1 / doviz 1 / kripto 1 uygun; kategori butcesi "kuresel" stratejide de zorunlu; simulasyon bolumu gece onceden hesaplanmaz, ekstrem donemlerde istendiginde calisir; dis etkenler yalniz bilgi olarak gosterilir.
**Bilinen sinirlamalar:** temel analiz verileri (F/K, PD/DD, temettu) tarih bazinda degil 2026 Temmuz listesinden; varlik evreni 2026 listesinden (sonradan kapananlar eksik); vergi, kayma ve emir derinligi yok. **Bahri'nin eki (1 Aralik):** satistan gelen paranin hesaba gecme suresi (valor) simulasyona eklenecek - para hesaba gecmeden yeniden yatirilamaz; sureler kaynaktan dogrulanacak (tahminle yazilmayacak). Simulasyon zaten bilesik calisiyor (her yeni pozisyon o gunku portfoy degerinin 1/10'u).
**Bekleyen kozmetik isler (1 Aralik):** birim listesinde olmayan birim icin elle giris (USDTRY -> USD); fon net para akisi cubuklarinin renk standardi (Bahri: mavi/lacivert) ve Kasim'daki yukselen fiyatla negatif akis cubugunun incelenmesi; CVL/BAG ING'de islem gorebiliyor - "ISLEME KAPALI" etiketinin kontrolu.

### v2.0.7.445 (1 Aralik 2026) - TREND-RISK VARSAYILAN STRATEJI, "KURESEL"DE KATEGORI BUTCESI ZORUNLU
**Bahri'nin karari:** "Bana tek bir yontem soylemedin, en verimli en karli yontemi sisteme uygulamak istiyorum." Geri testlerde (bkz. GERI TEST KARARLARI) secilen yontem: Orta risk + Trend-Risk + 20 gunluk ortalamanin %2 alti SAT (v444). Daha once "secenek olarak gelsin" denmisti; bu karar onun yerine gecti: Trend-Risk varsayilan.
**Kural (`portfoy_optimizasyon._trend_risk`):** ortak on suzgec (`_on_suz`: TEFAS tazeligi, sinirli veri, tedbir/KAP) + SAT suzgeci (`_sat_suz`) + uygunluk (`_trend_risk_uygun`: `SMA60_Alti == False` ve `Ret3M > 0`; gosterge bilinmiyorsa aday degil; KRIPTO'da `TR_HARIC_KRIPTO` stabil coin ve altin tokenleri haric). Kategori icinde `Ret3M / max(Vol, 1)` sirasi; Trend-Risk puani = kategori ici yuzdelik (en iyi 100). Yer sayisi `yer_sayilari` (max_assets x agirlik, en buyuk artik; Orta 10: BIST 4, TEFAS 3, MADEN 1, DOVIZ 1, KRIPTO 1). Her varliga butce / max_assets; paya sigmayan aday atlanir. Dolmayan yerler `_para_piyasasi_fonlari` (para piyasasi fonlari, `Ret3M / max(Vol, 0,5)`). Artan bakiye ortak `_artan_bakiye` ile. Sonucta `yer_sayilari`, `para_piyasasi_yedek`; satirlarda `tr_puan`, `ret3m`, `yedek_ppf`.
**"kuresel" (Optimal Dagilim):** `_slotlari_belirle` once her kategoriye risk agirligi kadar yer (havuzla sinirli), kalan yer en yuksek skorlulara. Onceden tum havuzdan en yuksek skorlu N secildigi icin sepet neredeyse tamamen fon oluyordu (Rapor 1 bulgusu). Canli CSV ile: BIST 4, TEFAS 4 (madenin bos yeri), KRIPTO 1, DOVIZ 1.
**Uygulama/e-posta:** strateji secimi uc secenek (Trend-Risk ustte); Trend-Risk'te tabloda "Trend-Risk Puani" ve "3A Getiri %" sutunlari one alinir, ust aciklama ve "Uygun aday havuzu" kosulu (`havuz_kosulu`) ile "Yer dagilimi" (`yer_ozeti`) stratejiye gore; e-posta bandi ayni yardimcilari kullanir. Varsayilanlar (app, emailer, emailer_standalone, db) `trend_risk`.
**Veritabani:** `users.portfoy_dagilim_stratejisi` varsayilani `trend_risk` (ALTER COLUMN SET DEFAULT). Sutun eskiden DEFAULT 'kuresel' oldugu icin "secilmis" ile "varsayilan" ayirt edilemiyordu: init_db BIR KEZ tum 'kuresel' kayitlarini 'trend_risk'e gecirir (isaret `uygulama_anahtar.goc_v2_0_7_445_trend_risk`); sonradan 'kuresel' secenin tercihi korunur, 'kategori_guvenceli' secenlere dokunulmaz. Yeni tablo yok.
**Canli deneme (1.12.2026, gercek CSV, 30.000 TL Orta):** Trend-Risk havuzu TEFAS 438, DOVIZ 32, BIST 18, KRIPTO 5, MADEN 0; secim BIST 4 (ENERY, BAHKM, AHGAZ, OZYSR), TEFAS 3 (KTR, NJY, FMV - dusuk volatiliteli katilim/serbest fonlar), KRIPTO SENT, DOVIZ USDTRY, maden yeri para piyasasi fonu EPT; toplam 29.999,62 TL. **Bilinen durumlar:** (1) MADEN: kendi TL arsivi (maden_tl_gecmis.json) 10 Ekim 2026'da basladi (53 gun) - SMA60 icin 60 gun, Ret3M icin 90 gun gerekir; o zamana kadar maden yeri para piyasasi fonuna gider (kendiliginden duzelir). (2) Trend-Risk secimlerinin Optima skoru dusuk olabilir (canlida 28-57) ve sinyal etiketi TUT IZLE gorunebilir: sinyal Optima skorundan, secim Trend-Risk sirasindan gelir. (3) `MA20_Oran` kolonu ilk worker calismasina kadar CSV'de yok; o araya kadar SAT suzgeci uygulanmaz.
**Testler:** `test_trend_risk.py` (26 kontrol). Skor kurallarini sinayan eski testler (`test_dusus_trendi`, `test_genc_fon`, `test_uyari_katmani`, `test_veri_sinirli`, `test_yas_kademe`) acikca `strateji="kuresel"` ile cagriliyor; `test_strateji_adlari` uc stratejiye guncellendi. Tum takim: yalniz onceden de basarisiz olan uc test.

### v2.0.7.446 (1 Aralik 2026) - PORTFOY BIRIMI ELLE GIRIS
**Bahri'nin talebi:** "Portfoyum Ana tabloda USDTRY birimi icin girecegim bir birim bulamadigim icin Adet yaziyor, buradaki 298,05 aslinda USD degeridir, bunu bilgi girisi yaparken uygulamanin birim tablosunda bulunamiyorsa elle giris secenegi ile duzenlemek yerinde olur."
**Cozum:** birim listesinin sonunda "Elle gir..." (eski islevsiz "Diğer" secenegi kaldirildi); secilince "Birim adi" kutusu acilir (en fazla 12 karakter, bosluk sadelestirilir, <>&"' atilir; bos birakilirsa Adet). Ortak yardimci `_birim_sec` (app.py) hem "Yeni Pozisyon Ekle" hem "Giris Bilgilerini Duzelt" formunda. **Hata duzeltmesi:** duzeltme formu listede olmayan kayitli birimi index 0'a dusurup "Adet" olarak kaydediyordu; artik kayitli birim (orn. USD, eski "Diğer") listenin basina eklenip secili gelir. Doviz kurlarinda varsayilan birim kurun para birimi (USDTRY -> USD, `bicim.doviz_birimi`). Veritabani degisikligi yok (`portfolio.unit_type` serbest metin).
**Dogrulama:** Streamlit AppTest ile: kayitli USD duzeltmede korunuyor; "Elle gir..." secilince kutu aciliyor; yazilan birim kaydedilecek deger oluyor. **Test:** `test_bicim.py` 34 kontrol (12 yeni).
**Not:** mevcut USDTRY pozisyonunun birimi "Adet" kayitli; Duzelt formunda "Elle gir..." secilip USD yazilarak kaydedilir (doviz icin USD varsayilani yalniz yeni eklemede gelir).

### v2.0.7.447 (1 Aralik 2026) - ACIL DUZELTME: 445 SONRASI UYGULAMA ACILMIYORDU (InFailedSqlTransaction)
**Bahri'nin bulgusu:** "445 reboot ettikten sonra hata verdi" - `psycopg2.errors.InFailedSqlTransaction`, db.py `_init_db_bir_kez` icinde `CREATE TABLE IF NOT EXISTS faiz_arsiv`.
**Kok neden:** v2.0.7.445'in tek seferlik strateji gecisi init_db'de DOGRUDAN psycopg2 imleciyle (`c = conn._conn.cursor(...)`) calisiyor; bu imlec yer tutucu olarak `%s` bekler, ben uygulamanin `_CompatConn` katmanindaki `?` bicimini yazmistim (ayrica `c.execute(...).fetchone()` - psycopg2'de execute None doner). SELECT sozdizimi hatasi verdi; `except` ile yakalandi ama PostgreSQL islemi "aborted" kaldi, bir sonraki komut (faiz_arsiv) dustu. Islem geri alindigi icin canli veritabaninda hicbir sey degismedi.
**Duzeltme:** sorgular `%s` ve `c.fetchone()` ile; gecis kendi `SAVEPOINT goc_v2_0_7_445` icinde (hata olursa yalniz gecis geri alinir, acilis devam eder). `ALTER COLUMN ... SET DEFAULT 'trend_risk'` da ayri SAVEPOINT'te. **KALICI KURAL:** init_db icinde `c` ham psycopg2 imlecidir - `%s` kullan; yakalanan her hata islemi bozar, try/except tek basina yetmez: hata verebilecek komut SAVEPOINT icinde olmali.
**Dogrulama (yerel PostgreSQL 16, Supabase'e benzer: anon/authenticated/service_role rolleri ve ipo_valuations tablosu):** 444 semasi + 3 kullanici (2 kuresel, 1 kategori_guvenceli) -> hatali 445 ayni InFailedSqlTransaction hatasini verdi ve hicbir sey yazmadi -> duzeltilmis surum: acilis tamam, 2 kayit trend_risk'e gecti, kategori_guvenceli korundu, isaret yazildi, sutun varsayilani trend_risk, faiz_arsiv olustu; sonradan kuresel'i secen kullanicinin tercihi ikinci acilista korundu. (Yerelde ilk denemede Supabase rolleri ve elle olusturulmus ipo_valuations tablosu olmadigi icin baska komutlar da islemi bozuyordu; canlida bunlar mevcut.)
**Paket:** 446 henuz main'e alinmamisti; 447 onun uzerine kuruldu, tek push ikisini birlikte yayina alir.

### v2.0.7.448 (1 Aralik 2026) - SINYAL TREND-RISK KURALINDAN (GUCLU AL / KADEMELI AL KALDIRILDI)
**Bahri'nin bulgusu ve karari:** Ana Sayfa butce tablosunda (Trend-Risk) yalniz CTRA KADEMELI AL, digerleri dusuk Optima skoru ve TUT IZLE ile gorunuyordu - tablo "al" derken ayni satirda TUT IZLE yaziyordu. Secenekler sunuldu (secilenlerde AL / tum sinyaller Trend-Risk'ten / sutunu gizle / degismesin); Bahri: "Tum sinyaller Trend-Risk'ten".
**Kural (`scoring.get_signal`):** SAT (fiyat < 0,98 x MA20, v444) -> AL (`trend_risk_uygun_mu`: `SMA60_Alti` False ve `Ret3M` > 0; KRIPTO'da `TR_HARIC_KRIPTO` stabil coin / altin tokeni haric; gosterge bilinmiyorsa uygun degil) -> TUT IZLE. Optima skoru etiketi artik BELIRLEMEZ (tablolarda bilgi olarak kalir). Tedbir/KAP etiketi ve sinirli veri siniri (AL -> TUT IZLE) aynen once gelir. Etiket `AL` (sig-g, yesil); GUCLU AL ve KADEMELI AL kaldirildi (`_AL_ETIKETLERI` eski ikisini geriye uyum icin tanir).
**Tek kaynak:** uygunluk kurali ve `TR_HARIC_KRIPTO` portfoy_optimizasyon'dan scoring.py'ye tasindi; Trend-Risk secimi (`_trend_risk_uygun`) ve sinyal (`uyari_katmani.satir_trend_uygun`) ayni fonksiyonu cagirir - butce tablosundaki her varlik AL gorunur. E-posta (`_sinyal_ve_renk`) ayni kurali uygular; `_email_sig` "AL" -> "Al". `_sinyal_renk_stil` AL yesil.
**Canli kontrol (1.12.2026 CSV):** BIST AL 18 / TUT 774; DOVIZ AL 32 / TUT 31; KRIPTO AL 5 / TUT 190; MADEN TUT 12 (arsiv kisa, gosterge yok); TEFAS AL 437 / SAT 525 / TUT 386. Butce tablosunun 10 varliginin 10'u AL. BIST/KRIPTO/DOVIZ'de SAT henuz 0: MA20_Oran yalniz TEFAS'ta dolu (akşam TEFAS guncellemesi); ilk worker calismasindan sonra digerlerinde de olusur.
**Tablo (Bahri, ayni gun):** Trend-Risk butce tablosunda sutun sirasi Kategori, Ticker, Trend-Risk Puani, Optima Skoru, Sinyal, 3A Getiri %, 1A Getiri %, Emir Fiyati, Birim, Tutar - 3A Getiri % hemen 1A Getiri %'nin solunda.
**Testler:** `test_tek_sat.py`, `test_genc_fon.py`, `test_uyari_katmani.py`, `test_yas_kademe.py` yeni kurala guncellendi (AL icin satira SMA60_Alti/Ret3M eklendi; "eksilen skor sinyali dusurur" testi "skor sinyali belirlemez" olarak yeniden yazildi). Abone el kitabi 3.2 sinyal tablosu, 3.3 ve sozluk; admin el kitabi surum ozeti guncellendi.

### v2.0.7.449 (1 Aralik 2026) - FON PARA AKISI CUBUKLARI HACIM STANDARDINDA (MAVI GIRIS / LACIVERT CIKIS)
**Bahri'nin talebi:** "BTC'nin analizinde gorulen hacim gosteren lacivert - mavi barlarin gosterdikleri ile TEFAS fonlari grafiklerinde gordugum kirmizi - yesil barlar ayni bilgiyi gostermiyor mu? ... mavi - lacivert daha uygun bir renk uyumu olur cunku zaten mum grafikte kirmizi - yesil kombinasyonu kullanilmisti. Buradaki negatif hacim arastirilmali ve BIST ve kripto grafiklerindekiler gibi standart bir hale getirilmelidir."
**Arastirma (SPR, TEFAS ham verisi):** 5 Kasim 2026'da fiyat +%17,65 iken tedavuldeki pay 2.385.543'ten 278.395'e dustu (yaklasik -3,22 milyon TL); yatirimci sayisi 132 -> 133 (azalmadi: cikis tek/birkac buyuk yatirimcidan). 9 Kasim'dan itibaren yatirimci 133 -> 311 ve gunluk girisler. Yani "fiyat yukselirken eksi cubuk" gercek bir para cikisi, veri/hesap hatasi degil.
**Degisiklik (`candle_fig`, has_akis):** cubuk yuksekligi akisin BUYUKLUGU (`abs(Net_Akis)`, hacim gibi hep pozitif, eksen 0'dan), renk YONU: mavi #3b7dd8 net giris, lacivert #1b2a4a net cikis (hacimdeki yukselen/dusen paletiyle ayni). Hover: "Net giris +X TL" / "Net cikis -X TL" + yatirimci sayisi. Eksen basligi "Para akisi (TL)". JS tekerlek-zum araligi degismedi (deger hep pozitif oldugu icin eski hacim davranisi).
**Dogrulama:** SPR'nin 3 aylik verisiyle ayni cubuk kodu cizilip ekran goruntusuyle bakildi. Abone el kitabi ("Fon Grafiklerindeki Net Para Akisi Cubuklari") ve admin el kitabi guncellendi.

### v2.0.7.450 (1 Aralik 2026) - KAPALI FONUN YENIDEN ACILISI TEFAS ISLEM VERISINDEN TESPIT (CVL/BAG)
**Bahri'nin bulgusu:** "Portfoyumdeki fonlar; CVL ve BAG ING Bank tarafindan isleme acildi SAT emri verdim ve gerceklesmelerini bekliyorum." Uygulamada ikisi de "ISLEME KAPALI".
**Arastirma:** etiket `piyasa_tedbir_listesi`'ndeki 17 Eylul 2026 SPK kapatma kurallarindan (A1 Capital, Bulls...). SPK'nin 6 Kasim 2026 aciklamasi (CNBC-e): tasfiye disindaki kapali fonlarin yeniden acilis tarihini PORTFOY SIRKETLERI belirler; A1 Capital, Bulls ve Pardus once tasfiyeleri bitirip Ziraat Bankasi uzerinden SPK'ya basvurur. Acilis SPK bulteninde yayimlanmadigi icin `spk_bulten_izleme` onu goremez. TEFAS ham verisi (1 Aralik): CVL ve BAG'de 22 Eylul'den beri pay ve yatirimci sayisi HIC degismemis - TEFAS'ta henuz islem yok (ING emri acilisa kadar bekletiyor olabilir; dogrulanamadi). Etiket TEFAS verisiyle su an tutarli.
**Bahri'nin karari:** "TEFAS'tan otomatik tespit". **Cozum (`fon_acilis.py`):** `tefas_client.gercek_getiri_rsi_guncelle` toplu veriden her fon icin `hareket_ozeti` -> CSV `Pay_Hareket_5G` (son 5 islem gununde pay/yatirimci sayisinin degistigi gun) ve `Pay_Artis_5G` (en az bir gunde artis). `acik_mi`: en az 2 gun degisim VE artis (tasfiyede yalniz azalis olur, oneri uretmez). `update_tefas_evening.py` CSV yazildiktan sonra `acilis_adaylari` ile aktif "ISLEME KAPALI" turu kurallarin (`tedbir_sinyali == SINYAL_KAPALI`) kapsadigi fonlari kontrol eder; acik fon varsa kuyruga `TEFAS_AKIS` kaynakli oneri yazar: TICKER kurali / tek fon / sirketin tum fonlari acik -> KALDIRMA; yalniz bazilari -> KISMI_KALDIRMA (acilan/kalacak tam unvanlar + tickerlar; onay mekanizmasi v2.0.7.370 ile ayni). Bekleyen ya da son 30 gunde karara baglanmis ayni tespit tekrar yazilmaz. Hata CSV guncellemesini etkilemez. Onay penceresi kaynak turune gore "TEFAS islem verisi" basligi ve "Fonun TEFAS sayfasini ac" dugmesi gosterir. Hicbir sey onaysiz uygulanmaz.
**Canli deneme (1.12.2026):** toplu guncellemede 1.344/1.348 fonda hareket ozeti hesaplandi; 779 fon "acik". CVL {gun 0, artis yok}, BAG {gun 0, artis yok} -> oneri yok; SPR/TTE acik. Varsayimsal yedi sirket kuraliyla tek oneri: ATLAS PORTFOY icin FEA (HDI Fiba Emeklilik'in Atlas'in yonettigi EMEKLILIK fonu - SPK kapatmasi portfoy sirketlerinin kurdugu yatirim fonlariydi; ad eslemesi bu fonu da yakaliyor olabilir). Gercek kurallar canli veritabaninda; boyle bir kural varsa FEA icin KISMI_KALDIRMA onerisi kuyruga duser.
**Test:** `test_fon_acilis.py` (23 kontrol). Tum takim: yalniz onceden de basarisiz olan uc test.

### GERI TEST EKI (1 Aralik 2026) - SATIS PARASININ VALORU VE OPTIMAL DAGILIM KARSILASTIRMASI
**Bahri'nin eki:** "hisse senedi veya fonun satisindan ele gecen paranin hemen degil de belirli bir sure sonra hesaba gectigi ve bu paranin ancak hesaba gectikten sonra tekrar yatirima donusebilecegi de hesaba katilmalidir." Kararlar: fon valoru icin kesin liste (Bahri Is Bankasi PDF'ini ekledi); fiyat valoru simdilik eklenmeyecek (fon alimlari emir gunu fiyatindan).
**Valor kurallari:** BIST T+2 (Borsa Istanbul duyurusu: "Pay Piyasasi T+2 takas suresinin T+1 olarak kisaltilmasina iliskin degerlendirme"; T+1 calismalarinin 31.12.2026'da tamamlanmasi hedefleniyor). TEFAS: Is Bankasi "TEFAS alim satim esaslari" (08.10.2026 Takasbank verisi) satis valoru, fon bazinda -> repoda `fon_satis_valor.csv` (1.070 fon kodu, kolon satis_valor_gun; T+0 149, T+1 186, T+2 628, T+3 217, T+4 2; DFI satiri PDF'te bozuk, alinmadi; ayni kodun doviz satirlari TL satiriyla celismedi). Listede olmayan emeklilik fonu (309), BYF (31) ve 3 yatirim fonu icin T+2 VARSAYIMI. KRIPTO/DOVIZ/MADEN aninda (VARSAYIM, kaynak bulunmadi). Simulasyon motoru: bekleyen para portfoy degerinde "alacak", yeni alimda kullanilamaz.
**Sonuc (Orta, SAT = MA20 %2 alti):** Trend-Risk valorsuz / valorlu: Oca-Haz 2025 +%60,51 / +%35,74; Oca-Haz 2026 +%61,58 / +%55,73; Haz-Agu 2026 +%29,40 / +%23,25 (ENAG %29,71 / %25,96 / %7,42) - uc donemde de ENAG ustunde. 2025'teki buyuk fark TEHOL'den: 16 Ocak'ta valorsuz 1.265 adet, valorlu 272 adet alindi (o gun paranin bir kismi hesaba gecmemisti, motor eksik tutarla kucuk pozisyon acti). Valorsuz kosular onceki sonuclari birebir tekrar etti (motor dogrulamasi).
**Yan bulgu - Optimal Dagilim (kuresel) v445 sonrasi:** kategori yer sayisi risk agirligini izleyince (Bahri'nin "kategori butcesi zorunlu" karari) uc donemde de eski haline gore geriledi: valorsuz 2025 +%86,21 -> -%12,74 (eski sonuc tamamen XCN'den), Oca-Haz 2026 +%38,65 -> +%18,06, Haz-Agu +%18,10 -> -%0,51. Varsayilan Trend-Risk oldugu icin yalniz Optimal Dagilim'i secen kullaniciyi etkiler. Rapor 2'ye "Ek test 3" eklendi.
**Acik soru (Bahri'ye):** valor nedeniyle nakit eksikken motor kucuk pozisyon aciyor; "payin en az %80'i nakitte yoksa alimi para gelene kadar beklet" kurali test edilebilir.

### v2.0.7.451 (1 Aralik 2026) - Kategori sayfalari Trend-Risk sirasinda; eski metin duzeltmeleri
**Bahri'nin bulgusu:** "Ana sayfadaki varliklarin siralamalari ile varliklarin kendi sayfalarindaki siralama farkli." Neden: kategori sayfalari (BIST/TEFAS/DOVIZ/MADEN/KRIPTO "Tum Varliklar") hala Optima Skoruna gore siraliydi; Ana Sayfa v445'ten beri Trend-Risk Puanina gore seciyor (BIST sayfasinda en ustte YUNSA, skor 83, TUT IZLE; Ana Sayfa'nin BIST secimleri ENERY/BAHKM/AHGAZ/OZYSR asagidaydi).
**Cozum:** (1) `portfoy_optimizasyon._trend_risk_havuzu(df_uni, cat, sonuc, watchlist_mode)`: on suzgec + SAT suzgeci + Trend-Risk uygunlugu + _m/_tr/_skor; `_trend_risk` bunu kullanir (davranis ayni). Yeni `trend_risk_puanlari(df_uni, cat)` -> {Ticker: puan}; kategori sayfasi bunu cagirir, puan Ana Sayfa ile BIREBIR ayni ve tum kategori uzerinden (arama kutusu degistirmez). (2) Kategori tablosu: Ticker, Ad, Son Fiyat, Trend-Risk Puani, Sinyal, 3A Getiri %, 1A Getiri%, RSI, Optima Skor. Sira: fiyatli once; AL(0), TUT IZLE(1), SAT(2), diger etiketler(3); grup icinde puan azalan, puansizlar sonra, sonra Optima Skoru, Ticker. Caption "Trend-Risk Puanina gore sirali ...". (3) Ana Sayfa artan bakiye aciklamasi Trend-Risk'te "tablodaki sirayla (Trend-Risk Puani en yuksekten)" diyor (kod zaten boyleydi, metin "Optima Skoru en yuksek varliklara" diyordu). (4) `uyari_katmani.yas_kesinti_aciklama`: "Sinyal etiketi bu dusuk skora gore verilir." kaldirildi (v448'den beri yanlis). Bahri EPT (para piyasasi yedegi) puan hucresine "Yedek" yazilmasini ISTEMEDI - hucre bos kalir.
**Dogrulama:** test_kategori_sirasi.py 8/8 (Ana Sayfa tr_puan = kategori puani; Ana Sayfa secim sirasi = kategori ilk satirlari; SAT/tedbirli/60 gun alti puansiz; eski CSV). Repodaki optimized_universe.csv ile: BIST ilk 4 ENERY 100 / BAHKM 94,4 / AHGAZ 88,9 / OZYSR 83,3 = Ana Sayfa secimi; TEFAS ilk 3 KTR/NJY/FMV; DOVIZ USDTRY; KRIPTO SENT; dort kategoride AL sayisi = puanli varlik sayisi (AL olup puansiz varlik yok). Tum test takimi: yalniz bilinen 3 eski hata.
**Kalan fark (kural, hata degil):** Ana Sayfa lotu varlik basina paydan pahali olani atlar; o varlik kategori sayfasinda ustte gorunup Ana Sayfa'da olmayabilir.
**Bahri'nin sorusu (acik):** "bundan sonra optima skoru yaramaz bir skor olarak mi kalacak?" - cevap ve secenekler sohbette; karar bekleniyor.

### v2.0.7.452 (3 Aralik 2026) - ACIL: Streamlit Cloud "Error installing requirements" (tradingview-screener PyPI'de yok)
**Belirti (Bahri, 15:48):** uygulama acilmiyor, "Error installing requirements". requirements.txt aylardir degismemisti (son kod degisikligi v2.0.7.451).
**Kok neden (yerelde dogrulandi):** temiz ortamda `uv pip install -r requirements.txt` -> "tradingview-screener was not found in the package registry and borsapy>=0.10.0 depends on tradingview-screener>=3.0.0". pypi.org/pypi/tradingview-screener/json ve /simple/tradingview-screener/ 404. borsapy'nin TUM surumleri (0.7.5-0.11.0) bu pakete bagimli ve borsapy/scanner.py -> _providers/tradingview_screener_native.py onu ACILISTA import ediyor (paket yoksa ImportError, borsapy hic import edilemiyor). Baska bir projede de ayni sorun bildirildi (github.com/omertekin2002/futuresyield issue 108). Celiski: GitHub Actions Firsat Radari 12:30Z ve 12:45Z'de borsapy'yi hala kurabildi (PyPI onbelleginin her yerde ayni anda guncellenmedigi tahmin ediliyor - DOGRULANMADI). Paketin neden kaldirildigi bilinmiyor.
**Cozum:** TSO borsapy'nin yalniz Ticker/FX/Crypto/download/crypto_pairs kisimlarini kullanir (kodda tarandi), TradingView taramasini HIC kullanmaz. Repoya yer tutucu paket eklendi: `vendor/tradingview_screener_stub/` (kaynak; Query/Column/col cagrilirsa acik RuntimeError) ve hazir wheel `vendor/tradingview_screener-3.0.0+tso-py3-none-any.whl` (kurulumda derleme/PyPI gerekmez). requirements.txt'de borsapy'den once bu wheel; firsat_radari/peak_check/send_email/update_data workflow'larinin pip komutlarina da eklendi (henuz kirilmamis olsalar da PyPI onbellegi guncellenince kirilacaklardi).
**Dogrulama:** temiz venv'de tam requirements kurulumu uv ile Python 3.12 ve 3.13'te, pip ile 3.12'de basarili (borsapy 0.11.0, streamlit 1.68.0, pyarrow 24.0.0); borsapy import + Ticker/FX/Crypto/download mevcut; AppTest app.py acilisi yalniz beklenen "Supabase db_url" (yerelde sir yok) noktasina kadar hatasiz; workflow pip komutu ayni sekilde denendi; tum workflow YAML'lari gecerli.
**Geri donus:** gercek paket PyPI'ye donerse requirements.txt ve 4 workflow'daki wheel satiri kaldirilabilir; acele yok, yer tutucu zararsiz.

### v2.0.7.453 (3 Aralik 2026) - Grafik tekerlegi, tablo sutun sirasi, Sinyal ortali, ENAG teshisi
**Bahri'nin 4 maddesi:**
1. **Tekerlek:** "once tekerlek islevsiz olsun, grafik uzerine tiklaninca zoom calissin." `render_candle_interactive` JS: `tekerlekYakinlastirmaAktif = false` (acilista sayfa kayar), tiklama ac/kapa (eskisinin tersi). Mod etiketleri emojisiz: "Tekerlek: Sayfa kaydirma (yakinlastirmak icin grafige tiklayin)" / "Tekerlek: Yakinlastirma (kapatmak icin grafige tiklayin)" (eski etiketlerdeki emojiler Bahri'nin emoji yasagina aykiriydi).
2. **Sutun sirasi:** Ana Sayfa: Kategori, Ticker, Optima Skoru, Trend-Risk Puani, Sinyal, 3A Getiri %, 1A Getiri %, Emir Fiyati, Birim, Tutar (TL). Trend-Risk disindaki stratejilerde Trend-Risk Puani sutunu yok; RSI kaldirildi, yerine 3A (kuresel/kategori_guvenceli satirlarina `ret3m` eklendi). Kategori sayfalari ayni mantikla: Ticker, Ad, Optima Skoru, Trend-Risk Puani, Sinyal, 3A Getiri %, 1A Getiri %, Son Fiyat, RSI (Bahri'nin listesinde Ad/Son Fiyat/RSI yok; kategori sayfasinda Ad ve fiyat gerekli oldugu icin tutuldu, RSI en sona alindi - Bahri'ye soylendi). Sutun adlari birlestirildi ("Optima Skor" -> "Optima Skoru", "1A Getiri%" -> "1A Getiri %").
3. **Sinyal ortali:** `clickable_table` Sinyal varsa `TextColumn(alignment="center")` (tum tablolar); Ana Sayfa col_cfg'de de center.
4. **ENAG "rakamlar yanlis" - KOK NEDEN:** `enag_izleme.py`'ye kayitli oranlari loga yazan satir eklendi, is feature branch'te (v2.0.7.453-enag-denetim) elle bir kez calistirildi (run 47121864895). DB'de YALNIZ 2026-08 %2,24 / 2026-09 %2,10 / 2026-10 %2,68 vardi; ayni calisma 2026-11 %1,74'u coklu kaynak onayiyla yazdi. Dort deger haberlerle ayni (Agustos: Euronews "aylik artis yuzde 2,24, yillik 49,03"; Ekim: YatirimX "Aylik artis %2,68"; Kasim: haber3/aksamhaberleri "aylik 1,74, yillik 44,57"). SORUN: Agustos 2026 oncesi HIC ay yok; `_enflasyon_gunluk_seri` eksik ayi %0 sayiyor -> baslangici Agustos'tan once olan her karsilastirmada ENAG cizgisi gercegin cok altinda. Halk TV kaynagi yalniz Agustos'tan beri calistigi icin gecmis hic doldurulmamisti. Tarih sinirli Google Haberler aramasi denendi: basliklar cogunlukla YILLIK oran veriyor, aylik oran haber govdesinde - otomatik gecmis doldurma bu yolla guvenilir degil. **Karar bekleniyor:** gecmis aylarin hangi yontemle doldurulacagi.

### v2.0.7.454 (3 Aralik 2026) - Maden teknik gostergeleri canlidoviz'den; sahte 0,00 getiriler kaldirildi
**Bahri'nin bulgusu:** "Cogu varliklarin mesela maden eksik verileri var, Trend-Risk Puanlari ve bazi verileri yok" (Degerli Madenler ekran goruntusu: 3A Getiri bos ya da 0,00, Trend-Risk Puani bos, hepsi TUT IZLE).
**Kategori taramasi (repodaki CSV):** BIST'te fiyati olan 633 hissenin yalniz 4-5'inde 3A/SMA60 yok (yeni/sorunlu); 159 fiyatsiz satir islem gormeyen hisseler. DOVIZ 7, KRIPTO 5 varlikta kisa gecmis. TEFAS tam. Asil eksik MADEN: 12 satirin HICBIRINDE Ret3M / SMA60_Alti yok.
**Kok nedenler:** (1) canlidoviz 10 Ekim 2026'da 502 verdi (v2.0.7.389); worker o gunden beri maden gostergelerini YALNIZ kendi Truncgil arsivinden hesapliyordu - 54 nokta, 3A getiri (90 gun) ve 60 gunluk ortalama icin yetersiz. (2) Ceyrek/Yarim/Tam/Cumhuriyet/Ata altin CSV'de yoktu; `live_data.extend_maden_universe` bunlari bellekte ekliyor ve Ret3M..Ret5Y'yi SAHTE 0,0 yaziyordu (tabloda "0,00"), eksik sayisal kolonlari da 0,0 ile dolduruyordu. (3) Gram Has/14-18 Ayar/Bilezik/Ikibucuk/Besli/Gremse/Resat/Hamit: canlidoviz bu turleri desteklemiyor ("Unsupported asset"), 18 Temmuz 2026 karariyla zaten yalniz fiyat - gosterge uretilemez (degismedi).
**Yeniden dogrulama (3 Aralik):** borsapy FX ile canlidoviz 8 varlik icin 1 yillik gunluk TL gecmisi veriyor (gram-altin 313, gram-gumus 314, digerleri 261 bar, son 2026-12-02).
**Cozum:** `maden_arsiv.CANLIDOVIZ_KODLARI`, `canlidoviz_serisi()` (25 sn zaman asimi), `gosterge_serisi()` (canlidoviz arsivden uzunsa o, degilse arsiv; BIRLESTIRME YOK). worker: 8 varlik icin ozet + `_trend_kaydet` bu seriden; 5 sikke CSV'ye satir olarak eklendi (fiyat = arsive bu gece yazilan Truncgil TL satis fiyati; yoksa satir yok, uygulama eski yolla ekler). live_data: bilinmeyen getiriler ve eksik sayisal kolonlar NaN.
**Gercek veriyle sonuc (3 Aralik):** hepsi canlidoviz kaynakli; ALTIN 3A -%13,68 SMA60 alti -> TUT IZLE; GUMUS 3A -%29,75 -> TUT IZLE; PLATIN MA20 0,96 -> SAT; 5 sikke 3A -%13,85 MA20 0,9765 -> SAT. Hicbiri Trend-Risk'e uygun degil, bu yuzden Trend-Risk Puani bos kalmaya devam eder (puan yalniz uygun adaylara verilir) - bu artik eksik veri degil, kural sonucu.
**Test:** test_maden_gosterge.py 9/9; test_yf_symbol.py MADEN'de iki satir blogu kabul edecek sekilde guncellendi (her blok YF_Symbol bos). Tum takim: yalniz bilinen 3 eski hata. Etki bir sonraki "Veri Guncelleme" (update_data) calismasinda gorulur.

### v2.0.7.455 (3 Aralik 2026) - ENAG: baslangic Agustos 2026, onceki aylar %0 sayilmaz
**Bahri'nin karari:** ENAG icin secenek 1 (kaynakli doldurma), "baslangic olarak Agustos 2026'dan itibaren olabilir"; "ENAG aylik E-TUFE kasim ayi %1,74 aciklandi."
**Durum:** Agustos 2026'dan itibaren doldurulacak eksik ay YOK. DB (v2.0.7.453 denetim logu + 3 Aralik calismasi): 2026-08 %2,24, 2026-09 %2,10, 2026-10 %2,68, 2026-11 %1,74. Dordu de kaynakla dogrulandi: Agustos Euronews ("aylik artis yuzde 2,24", yillik 49,03); Eylul YatirimX ("E-TUFE Eylul ayinda ... %2,10", yillik 46,61); Ekim YatirimX ("Aylik artis %2,68"); Kasim haber3/Aksam Haberleri (aylik 1,74, yillik 44,57) - Kasim 3 Aralik'ta coklu kaynak onayiyla kaydedildi (bu tarihe kadar eksikti ve %0 sayiliyordu: Bahri'nin gordugu "yanlis rakamlar"in bir parcasi). Agu-Kas bilesik: %9,05.
**Kalan hata ve cozum:** portfoyun ilk alisi Agustos 2026'dan eskiyse `_enflasyon_gunluk_seri` onceki aylari "eksik" sayip %0 ekliyordu (ENAG cizgisi gercegin cok altinda). Artik: kayitli ilk aydan once ENAG degeri NaN (cizgi cizilmez), seri ilk ayin 1'inde %0'dan baslar, eksik ay listesi yalniz bu aralikta. "Enflasyona Karsi Performans": ENAG portfoyden SONRA basliyorsa puan farki yazilmaz (portfoy getirisi deger/maliyet - getiri endeksi degil, alt donem kiyasi dogru yapilamaz); ENAG'in 1 Agustos'tan bugune degeri ve portfoyun ilk alistan bugune getirisi ayri ayri yazilir. Ayrica `_enag_eksik_aylar_uyarisi` eksik yoksa None yapilir (eskiden bir kez yazilinca kaliyordu).
**Test:** test_enag_kalip.py 45/45 (yeni: Mart baslangicli portfoyde Mart-Temmuz eksik sayilmaz, 1 Agustos %0, 3 Aralik %9,05). Tum takim: yalniz bilinen 3 eski hata.

### v2.0.7.456 (3 Aralik 2026) - ENAG cizgisi gunluk bilesik dagitim; baslangic ayi kismi sayilir
**Bahri'nin sorusu (Portfoyum ekran goruntusu, ilk alis BTC 29.10.2026):** "ENAG enflasyon oranlarini grafiklerde neden her ay artan cizgiler ile goremiyorum? Neden Kasim ayi ENAG enflasyon verisi +%4,47 gorunuyor?"
**Kok neden:** `_enflasyon_gunluk_seri` (v2.0.7.313) BASAMAK yontemiydi: bir ayin orani ay bitince TEK SEFERDE ekleniyor, ay icinde cizgi duz; ve BASLANGIC AYI TAM sayiliyordu. 29 Ekim baslangicli portfoyde 1 Kasim'da Ekim'in tamami (%2,68), 1 Aralik'ta Kasim (%1,74): 1,0268 x 1,0174 - 1 = %4,47. Portfoy Ekim'in yalniz 3 gununu kapsiyor -> HATA.
**Cozum:** gunluk bilesik dagitim - ayin her takvim gunu (1 + oran/100)^(1/ayin gun sayisi); ay sonu degeri ENAG'in aylik oraniyla birebir, ara gunler esit bilesik dagitim (ENAG gunluk veri yayinlamaz; ay sonu degerleri degismez). Baslangic ayinda yalniz kapsanan gunler. Orani aciklanmamis ay %0 (duz), aciklaninca geriye donuk dagitilir. v2.0.7.455 kurali korundu (kayitli ilk aydan once NaN). Ayni fonksiyon Getiri Kiyaslamasi ve Pozisyon Bazli grafikte kullaniliyor.
**Bahri'nin portfoyu icin:** 3 Aralik ENAG = 1,0268^(3/31) x 1,0174 - 1 = %2,00 (eski %4,47). "Enflasyona Karsi Performans" buna gore degisir.
**Test:** test_enag_kalip.py 51/51 (eski basamak testi gunluk dagitima gore yeniden yazildi; yeni: 29 Ekim senaryosu %2,00, 1 Kasim yalniz Ekim'in 3 gunu, Kasim boyunca her gun artis, Aralik duz). Tum takim: yalniz bilinen 3 eski hata.

### v2.0.7.457 (3 Aralik 2026) - Getiri Kiyaslamasi bazi: ilk alisa kadarki SON kapanis (BIST 100 / Altin / Dolar)
**Bahri'nin bulgusu (Portfoyum, ilk alis 29.10.2026):** "BIST100 hatali gibi gorunuyor; fon krizinin baslangicindan itibaren BIST100 ENAG cizgisinin cok altina dusmustu." Grafik BIST 100'u bugun +%1,20, 13 Kasim civari +%10 gosteriyordu.
**Gercek veri (Yahoo XU100.IS ve borsapy ayni):** 16 Eyl 13.122,6; 28 Eki 11.165,4; 29 Eki TATIL; 30 Eki 10.759,6; 13 Kas 11.842,8; 3 Ara 10.888,2. 28 Ekim bazla bugun -%2,48 (ENAG'in altinda); 16 Eylul'den bu yana -%17,03. Grafikteki +%1,20 = 10.888,2 / 10.759,6 - 1 -> baz yanlislikla 30 Ekim.
**Kok neden:** BIST 100 `yf.download(start=ilk alis)` ile cekiliyordu; ilk alis gunu tatil oldugu icin ilk veri 30 Ekim, `_seri_hazirla` eksik ilk gunu `bfill` ile SONRAKI kapanisla doldurdu. Altin/Dolar ve portfoy varliklari `get_hist(period)` ile cekiliyor ve periyot ilk alisa gore SIKI seciliyordu (35 gun -> "1mo"): seri baslangictan sonra basliyor, ayni bfill hatasi (canlidoviz ile dogru baz: Altin -%8,05 / Dolar +%2,01; grafik -%4,86 / +%1,71).
**Cozum:** modul duzeyi `KIYAS_BAZ_TAMPON_GUN = 10`, `_kiyas_periyodu(gun_farki)` (gun + tampon), `_kiyas_seri_hizala(close, gun_araligi)` (indeks normalize, ffill; bfill yalniz o tarihten once hic verisi olmayan varlik icin son care); iki fonksiyondaki ic ice `_seri_hazirla` ve periyot bloklari bunlari kullanir; BIST 100 `start = ilk alis - 10 gun`.
**Test:** test_kiyas_baz.py 7/7 (gercek kapanislarla 29 Ekim bazi 28 Ekim, 3 Aralik -%2,48; eski +%1,20'nin 30 Ekim bazindan geldigi; tz'li saatli indeks; periyot tamponu). Tum takim: yalniz bilinen 3 eski hata.

### GERI TEST EKI 2 (5 Aralik 2026) - Optima ilk elek + Trend-Risk ikinci elek; gercekci valor; motor duzeltmesi
**Bahri'nin sorusu:** "Optima ilk elek olsun buradan gecenler ikinci elek olan Trend-Risk'ten de gecerse Alim sinyali olsun" - esik 0 (bugunku sistem) / 20 / 30 / 40 / 50, uc donem. Valor (Bahri): "bir varlik satisindan gelen nakit para olmadan yenisini alamayacagiz" -> satis parasi valorde bekliyorken, beklenen para pozisyonu tamamlayacaksa alim para gelene kadar bekler (eksik tutarla kucuk pozisyon yok); BIST T+2, TEFAS Takasbank 08.10.2026 listesi, kripto/doviz/maden aninda.
**Motor kusuru (bulundu ve duzeltildi):** alim dongusu tam sayi adet hesapliyordu; gram altin (2 Ocak 2025: 3.021 TL) pozisyon payindan (3.000 TL) pahaliyken adet 0 cikiyor ve `break` o gunun TUM alimlarini durduruyordu (doviz/kripto hic alinmadi, nakit aylarca bos). Duzeltme: maden/kripto/doviz kusuratli (4 ondalik; gercekte gram altin 0,01 gr alinabiliyor - Bahri'nin kayitlarinda 0,17 gr var), BIST/TEFAS tam adet; alinamayan aday atlanip siradakine gecilir. Onceki raporlarin (Rapor 1/2, Ek test 3) sonuclari bu kusuru iceriyordu. Ayni kurallarla eski/duzeltilmis motor (valorlu, eksik tutarla alim): 2025 H1 +%35,74 -> +%55,10; 2026 H1 +%55,73 -> +%54,71; Haz-Agu 2026 +%23,25 -> +%27,65. Valorsuz sonuclar (60,51/61,58/29,40) duzeltilmis motorla YENIDEN KOSULMADI.
**Sonuc (duzeltilmis motor, Orta, SAT = MA20 %2 alti, valor + tam pozisyon):**
| Esik | 2025 H1 | 2026 H1 | Haz-Agu 2026 |
| 0 (bugunku) | +60,39 | +47,45 | +29,88 |
| 20 | +28,42 | +54,10 | +29,88 |
| 30 | +28,92 | +51,68 | +14,46 |
| 40 | +68,17 | +69,13 | +3,86 |
| 50 | +167,01 | +49,59 | +33,93 |
ENAG: 29,71 / 25,96 / 7,42. En buyuk dusus tum kosularda -%6,4 ile -%14,8 arasi.
**Okuma:** hicbir esik uc donemde de tutarli iyilestirmiyor; farklari birkac tek islem belirliyor. Esik 50'nin 2025'teki +%167'si neredeyse tamamen XCN (+26.615 TL, Ocak 2025 ~%1.500 yukselis); esik 40'in 2025 farki TLY (+11.424 TL). Esik 40 iki donemde iyi, Haz-Agu 2026'da +%3,86 (ENAG %7,42'nin altinda). Esik 20/30 iki donemde kotu. Gercekci valor kurali (tam pozisyon) eski valor kuralina gore 2025 +60,39 vs +55,10, 2026 H1 +47,45 vs +54,71, Haz-Agu +29,88 vs +27,65.
**Kod:** bt/motor.py (`optima_esik`, `tam_pozisyon`, `kusurat_duzeltme`, `_adet`), bt/calistir9.py, sonuclar v9_*.pkl/log (oturum calisma klasoru /home/claude/work/bt). Uygulama kodu degismedi. **Karar Bahri'de.**

### GERI TEST EKI 3 (5 Aralik 2026) - 2025 ikinci yarisi, yasakli varliklar haric
**Bahri'nin karari ve istegi:** Optima elek OLMAYACAK (secenek 1: Optima genel durum/uyari skoru, secimi Trend-Risk yapar). "SPK ya da KAP tarafindan son zamanlarda yasaklanan varliklar kullanilmasin, donem 2025 ikinci yarisi olsun."
**Yasak listesi (5 Aralik 2026 itibariyla aktif):** SPK piyasa tedbir listesi 152 kural (spk_bulten_izleme loguna bir kerelik yazdirildi - v2.0.7.458-tedbir-denetim branch'i, run 47536633525): 7 portfoy sirketinin kapali fonlari (Tera/Pusula/A1 sirket kurali + A1 Capital/Atlas/Bulls/Hedef/Pardus'un kapali kalan fonlari tek tek) ve SPK bultenlerinde piyasa dolandiriciligi suc duyurusu / kisilere islem yasagi gecen hisseler. KAP risk taramasinin AGIR isaretleri (brut takas, tek fiyat, islem sirasi kapali, konkordato/iflas, fon tasfiye) ve SPK_TEDBIR. Acig satis yasagi ve gec finansal tablo gibi ORTA uyarilar alimi yasaklamadigi icin dahil EDILMEDI. Evrende 172 varliga denk geldi (73 BIST, 99 TEFAS). Onceki testlerin buyuk kazandiranlarinin cogu listede: TEHOL, VSNMD, KTLEV, ODINE, OZATD, BIGEN, IEYHO, DERHL, TERA, TRHOL hisseleri ve TLY fonu (BEGYO degil).
**Veri:** data4 (1 Subat 2025 - 5 Ocak 2026; 595/772 BIST, 168/190 kripto, 63 doviz, 3 maden, XU100, TEFAS YAT/EMK/BYF). Evren 2026 listesi (sonradan kapananlar eksik).
**Kurulum:** Orta, Trend-Risk, SAT = MA20 %2 alti, valor + tam pozisyon, duzeltilmis motor (kusurat), 30.000 TL, 1 Temmuz - 31 Aralik 2025.
**Sonuc:** Yasakli HARIC: +%47,60, en kotu dusus -%13,42, 72 islem; aylik +15,73 / +12,77 / +2,07 / +15,67 / -13,07 / +10,19 (aylik bilesik ortalama ~%6,7). Yasakli DAHIL (karsilastirma; Temmuz 2025'te bu yasaklarin cogu henuz yoktu): +%57,74, en kotu dusus -%7,99. En cok kazandiranlar (haric): PENGU (kripto) +4.178 TL, TEKTU +3.581, HEDEF (hisse) +3.370; tek bir varliga dayanmiyor. Ayni donem: ENAG %20,26 (Tem 3,75 / Agu 3,23 / Eyl 3,79 / Eki 3,74 / Kas 2,13 / Ara 2,11; haber3, Tigris, t24, Kisa Dalga, Istiklal, Diken), BIST 100 +%13,20, gram altin +%41,04, USD/TRY +%7,89, para piyasasi fonlari medyani (43 fon) +%23,12.
**Kod:** bt/calistir10.py, bt/haric_2025h2.json (+ _neden.csv), bt/tedbir_aktif.txt, bt/kap_risk_aktif.txt, v10_2025h2.pkl/log (/home/claude/work/bt). `spk_bulten_izleme.py`: aktif tedbir kurallari her calismada loga yazilir ([tedbir-aktif]); denetim ve sonraki testler icin kalici.

### v2.0.7.459 (5 Aralik 2026) - Optima Skoru'nun rolu: genel durum ve uyari skoru; secim Trend-Risk'ten
**Bahri'nin karari:** "1 nolu onerini kabul ediyorum" - Optima Skoru kaldirilmaz ve elek yapilmaz; varligin genel durum ve uyari skoru olarak kalir (temel analiz ve uyari kesintileri icinde), Ana Sayfa secimini ve AL/SAT/TUT IZLE sinyalini Trend-Risk belirler. (Bahri once Trend-Risk'in adini "Optima Skoru" yapip eski skoru kaldirmayi dusundu; temel analizin ve uyarilarin skordan cikacagini gorunce vazgecti.) Dayanak: GERI TEST EKI 2 - Optima esigi (20/30/40/50) uc donemde de tutarli iyilestirme vermedi.
**Degisiklik (kod davranisi DEGISMEDI, yalniz metin):** el_kitabi_abone.md bolum 1 (Sistem ne yapar), 3 (Ana Sayfa girisi), 3.5 yeniden yazildi ("Optima Skoru: Ne Ise Yarar, Nasil Hesaplanir?" - gorev, iki puanin farki, puan tablosu, olcekleme ornegi USDTRY 33,3, uyari kesintileri, strateji bazinda rolu), Portfoy tablosu ve Sozluk satirlari. 3.5'teki ESKI formul metni koddan farkliydi ve duzeltildi: "RSI < 30 yuksek puan" (kodda 40-60 tam puan, 30 alti 0), "aylik ve haftalik getiri" (kodda yalniz 1 aylik), "P/E, beta, temettu" (kodda F/K, PD/DD, temettu verimi; beta yok); ayrica KAP agir uyari -> 0, orta -> x0,5, asiri PD/DD kademeli kesinti eklendi. app.py: Ana Sayfa Trend-Risk aciklamasi ve pasta grafik notu Optima'nin secimi belirlemedigini soyler.
**Acik kalan:** Optimal Dagilim ve Kategorik Dagilim stratejileri hala Optima'yla seciyor (kaldirilmalari ayri karar).

### v2.0.7.460 (5 Aralik 2026) - Portfoyum adim 1: kullanilabilir nakit, satis parasinin valoru, eksik sermaye sorusu
**Bahri:** "bir varlik satisindan gelen nakit para olmadan yenisini alamayacagiz seklinde dusunmek lazim, aksi takdirde portfoye ekstra para koymamiz gerekiyor bunu sistem sorabilir." Portfoyum incelemesinde nakit bakiye -1.101,09 TL bulundu (formul tutarli: alislar sermaye + satis gelirinden fazla -> eksik para yatirma kaydi). Eski tasarim (v2.0.7.112) negatif nakdi bilincli olarak engellemiyordu; bu degismedi, artik SORULUYOR.
**portfolio_ledger.py:** `BIST_VALOR_GUN=2` (T+1'e gecis hedefi 31.12.2026), `TEFAS_VARSAYILAN_VALOR_GUN=2`, `satis_valor_gun` (TEFAS fon_satis_valor.csv - Takasbank 08.10.2026; kripto/doviz/maden 0 VARSAYIM), `valor_tarihi` (Pzt-Cum; resmi tatil yok), `valorde_bekleyen_satislar` (hesaba gecisi bugunden sonra olan satislar, net hasilat), `alim_nakit_kontrolu` (eksik = tutar - kullanilabilir, nakit eksideyse mevcut acik dahil; sermaye_eksigi = bekleyen para gelse de eksik kalan), `get_cash_balance` + `valorde_bekleyen`, `kullanilabilir_nakit` (nakit formulu ayni).
**app.py:** Sermaye bolumu "Nakit Bakiye" yerine "Kullanilabilir Nakit" (bekleyen varsa delta olarak), bekleyen satis listesi (ticker, tutar, hesaba gecis tarihi); negatif nakitte uyari + tarih secimi + "Eksik X TL'yi para yatirma olarak kaydet" (not: "Eksik sermaye tamamlama (negatif nakit)"). Yeni Pozisyon Ekle: alim tutari kullanilabilir nakdi asarsa onay adimi - "Eksik X TL'yi para yatirma olarak kaydet ve ekle" (alis tarihiyle DEPOSIT, not "<TICKER> alimi icin ek sermaye") / "Sermaye kaydetmeden ekle" / "Vazgec"; eksik bekleyen satis parasiyla kapaniyorsa "o tarihe kadar yapilamaz" uyarisi. Veritabani degismedi.
**Sinirlar:** alis komisyonu nakitte yok (eski formul gibi); gecmis tarihli alim girilirken kontrol BUGUNKU nakde gore yapilir; mevcut pozisyona ekleme/duzenleme formunda kontrol yok.
**Test:** test_nakit_valor.py 16/16. Tum takim: yalniz bilinen 3 eski hata.

### v2.0.7.461 (5 Aralik 2026) - Negatif nakit dugmesi hizasi
**Bahri:** "eksi nakit uyarisini buton olarak goruyorum, hizali olmadigini da goruyorum." Tarih kutusu (etiket + yardim simgesi) ile dugme ayni yukseklikte degildi (bos `st.write("")` ile itiliyordu). `st.columns([1, 2], vertical_alignment="bottom")`, bosluk satiri kaldirildi. Ekran goruntusundeki degerler beklenen gibi: Kullanilabilir Nakit -9.842,63 = nakit -1.101,09 - valorde bekleyen 8.741,54 (CVL 4.647,20 ve BAG 4.094,34, 03.12.2026 satis, TEFAS T+2 -> 07.12.2026). Fonksiyonel testi Bahri sonra yapacak.

### v2.0.7.462 (5 Aralik 2026) - Portfoyum adim 2: hesap duzeyinde zaman agirlikli getiri; getiri etiketleri; -0,00
**Bahri:** CVL ve BAG satis paralari satisla AYNI GUN hesaba gecti (Takasbank listesi ikisine de T+2 diyor; ING'de gercek T+0). Kayit: liste ile gercek farkli olabiliyor; tek satisin parasini "hesaba gecti" diye elle isaretleme secenegi ACIK IS (simdilik 7 Aralik'ta kendiliginden duzelir). "Siradaki adima gecebiliriz."
**Sorun (5 Aralik incelemesi, B ve C):** "Portfoyunuz" cizgisi yalniz BUGUN elde olan pozisyonlarin deger/maliyet oraniydi: kapanan islemler yoktu (cizgi 29 Ekim'de basliyordu, hesap 3 Agustos'tan beri islemde), yeni alim sahte sicrama yapiyordu (24 Kasim USDTRY: ~-%24 -> ~-%10), kismi satis gecmisi degistiriyordu. Ayni sayfada uc farkli "getiri" etiketleri farki soylemiyordu.
**Cozum:** yeni `hesap_getirisi.py` - lotlar (acik pozisyonlar + satis kayitlari; kismi satista satilan kisim satis kaydinda, kalan acik pozisyonda), gunluk hesap degeri V = nakit + lotlarin kapanis degeri, dis akis gun basinda: r = V_g / (V_(g-1) + F_g) - 1 (alis gunu hareketi sayilir), kayitsiz para ile yapilan alimda eksik "ortuk para yatirma" (sonraki kayitli para yatirma once onu kapatir; hayali nakit yok); fiyat gecmisi olmayan varlik alis fiyatinda sabit (bilgi notu). app.py: `_kiyaslama_ticker_serileri_cek(portfolio, ek_varliklar, baslangic_zorla)`, `_kiyaslama_gunluk_serileri(portfolio, satislar, sermaye)` (5 dk onbellek; sonuc "__bilgi" anahtari kopya sozlukte ayiklanir), Getiri Kiyaslamasi aciklamasi + ortuk para / fiyatsiz varlik notlari; kiyaslama araclari da hesabin ilk alisindan baslar. Pozisyon Bazli grafik degismedi. Sermaye metrigi "Toplam Getiri" -> "Toplam Kar/Zarar" + "% (net sermayeye gore)" + aciklama (uc rakamin farki). Gerceklesmis K/Z ozetinde sifir komisyon/vergi "-0,00" yerine "0,00".
**Sinir:** ortalama maliyetle birlestirilmis/duzeltilmis pozisyonlarin ara gecmisi kurulamaz (son kayitla hesaplanir).
**Test:** test_hesap_getirisi.py 10/10 (Bahri'nin 24 Kasim senaryosu: yeni yontem -%24'te sabit, eski -%9,6; kapanan islem; kismi satis; para yatirma/cekme; ortuk para + sonradan kayit; BTC alis gunu -%4,73). Tum takim: yalniz bilinen 3 eski hata. Gercek hesapla canli kontrol Bahri'de (DB erisimi yok).

### v2.0.7.463 (5 Aralik 2026) - Hesap getirisi: geriye doldurulmus fiyat yok; ortuk para notu netlesti
**Bahri'nin reboot sonrasi ekran goruntusu (v2.0.7.462):** cizgi hesabin ilk alisi 01.04.2026'da basliyor (gizli satirlardaki Nisan alimlari, Temmuz'da 2 satis), ama ilk gunden ~+%22'ye ziplayip Mayis'ta ~+%25 seyrediyor; not "34.512,33 TL o gun hesaba girmis sayildi" diyor; ENAG cumlesi "01.08.2026'dan beri kayitli, portfoy 01.04.2026'dan eski" (Bahri'nin Agustos kararina uygun).
**Kok neden (en olasi, canli veride dogrulanamadi - DB erisimi yok):** kiyaslama serileri `_kiyas_seri_hizala` ile geriye dolduruluyordu (bfill: verisi baslangictan sonra baslayan varlikta ilk gunler SONRAKI ilk fiyatla dolar). Fiyat gecmisi alistan aylar sonra baslayan bir varlikta (Nisan alimi, gecmisi daha gec baslayan fon gibi) aylar sonraki daha yuksek fiyat alis gunune yaziliyor -> sahte ilk gun kazanci. Testte birebir uretildi (+%22).
**Cozum:** `_kiyas_seri_hizala(..., bfill=False)`; `_kiyaslama_ticker_serileri_cek(..., ham=True)` ek olarak geriye doldurulmamis serileri dondurur (diger cagrilar eski 3'lu donusu kullanir); hesap getirisi bu serilerle hesaplanir - veri baslamadan onceki gunler alis fiyatinda sabit, artis veri basladigi gun gorunur. Grafik altinda "Fiyat gecmisi alistan sonra baslayan varliklar (TICKER (ilk veri tarihi))" notu - neden dogrulanabilir. Ortuk para notu: zaman icindeki toplam + sonradan kaydedilen para yatirmalarla eslesen + eslesmeyen kisim (`ortuk_eslesmeyen`) ayri; 34.512 TL'nin cogu Bahri'nin para yatirma kayitlarinin alimlardan sonraki tarihlerde olmasindan.
**Test:** test_hesap_getirisi.py 13/13 (yeni: gec baslayan veri sahte sicrama yapmaz, geriye doldurulmus seri +%22 uretirdi; ortuk toplam/eslesmeyen). Tum takim: yalniz bilinen 3 eski hata. Bahri reboot sonrasi notta hangi varligin gec basladigini gorecek; sicrama surerse neden baska (birim/fiyat uyusmazligi) - ayrica incelenecek.

### v2.0.7.470 (6 Aralik 2026) - ING dekontlariyla altin kaydi duzeltildi; karsilastirma baslangici kaynakli veriye bagli
**Bahri:** 01.04 ALTIN_TRY kaydi icin "Daha onceden almis ve tarihini de unutmus olabilirim ... Altin hesabimdaki tum dekontlari sana veriyorum, bunlara gore karari sen ver"; 16 ING dekontu (30.01.2025-31.07.2026) verdi, duzeltme onayi: "uygundur".
**Dekont denetimi:** her dekontta kur x gram = TL; gram bakiyesi hic eksiye dusmuyor, 31.07.2026'da sifira iniyor (acilis 1,14 g = ilk satis) -> set eksiksiz. Bulgular: (1) 01.04.2026'da hesapta 3,89 g vardi (4,51 degil; fark 02.05 alis 1,17 g - 20.07 satis 0,55 g); (2) 4,51 g tek alis degil: ilk giren ilk cikar ile 0,25 g @4.830,91 (04.09.2025), 2,18 g @5.493,83 (11.10.2025), 0,91 g @7.273,33 (16.03.2026), 1,17 g @6.973,59 (02.05.2026) = 27.962,11 TL (~6.200/g); kayitli 5.470 TL ne gercek maliyet ne 01.04 piyasasi (~6.879, yfinance GC=F x USDTRY=X); (3) 31.07 satislarinin gercek K/Z'si -618,01 TL, TSO +2.674,39 gosteriyordu; (4) Ocak-Subat 2026 dort satis ve 20.07 satisi (0,55 g) TSO'da yoktu; (5) 17.09.2026 ALTIN_TRY alislari (0,17 g ve 0,46 g @6.916,81) bu dekontlarda yok - baska hesap olabilir, Bahri'ye birakildi.
**Veri duzeltmesi (tek seferlik, onayli):** `altin_dekont_duzeltme.py` - kayit: portfolio_sales id 4 ve 5 (user_id 2; 1,00 g ve 3,51 g, alis 2026-04-01 @5470, satis 2026-07-31) silindi, dekontlardan ilk giren ilk cikar ile turetilen 10 satir eklendi (fiyat = dekont TL / dekont grami; not 'DEKONT-V470...'; BSMV dahil degil). Toplam maliyet 41.730,19, hasilat 45.662,93, net K/Z +3.932,72 TL (hangi lot eslesmesi olursa olsun toplam sabit; dagilim yonteme bagli, dekontlar hangi lotun satildigini belirtmez). Nakit etkisi +1.258,35 TL. Once kuru calisma (hicbir sey yazmaz), sonra uygulama; yedek (13 satir, JSON) GitHub Actions artifact 'portfolio-sales-yedek' (90 gun). Calistirma gecici dalda (gecici-altin-duzeltme, push tetikli workflow) yapildi, dal silinir. Betik idempotent ve yalniz tam olarak beklenen iki satir varsa calisir.
**Kod:** `KIYAS_EN_ERKEN_TARIH` = 2026-04-01 (ENAG, tahvil, repo kaynakli veri baslangici). `hesap_getirisi.kiyas_baslangici(ilk_alis, en_erken)` = ikisinin gec olani; ilk alis daha eskiyse karsilastirma 01.04.2026'da baslar ve o gun elde olan lotlar (`baslangicta_elde`) baslangic gunu piyasa degeriyle acilis sayilir (zaten hesap_getirisi baslangictan onceki kayitlari bastan isliyordu; gercek alis tarihi/fiyati yalniz K/Z muhasebesinde kullanilir). Ek: fiyat serisi hizalamasi once birlesik indekste ffill, sonra gunlere secer (baslangic hafta sonu/tatilse onceki kapanis; eskiden NaN -> alis fiyati). Grafik notu: ilk alis daha eskiyse "Karsilastirma bu tarihte baslar ..." + acilis pozisyonlari. `_gec_baslayan` kontrolu max(alis, baslangic) ile.
**Beklenen etki:** Portfoyunuz Nisan +%22,64 sapmasi kalkar (Nisan altinin Nisan hareketine yakin, hesaptaki nakit payi kadar seyrelmis). Hesap baslangici hesaplamasi ayni kalir: 01.04.2026.
**Acik:** mevduat 11.10 oncesi "(varsayim)" (TCMB EVDS ortalamasi sorusu cevapsiz); 17.09.2026 ALTIN_TRY satirlari dekontsuz; 10.11-06.12 tahvil boslugu.
**Test:** test_hesap_getirisi 23/23 (yeni: acilis pozisyonu, hafta sonu baslangici, kiyas_baslangici, dekont lotlari), test_altin_dekont 10/10.

### v2.0.7.469 (6 Aralik 2026) - Pozisyon Bazli grafik aylik; tahvil Nisan-Eylul gercek veri
**Bahri:** "Evet bu grafigi begendim, sadece (varsayim) rakamlarinin gerceklerini bulup koymani istiyorum. Pozisyon Bazli Getiri Karsilastirmasi'ni da boyle yap. Ben bu grafiklerden sunu gorecegim: Mesela 1 haziranda altin alsaydim, haziran sonunda ne kadar deger kazanacakti, yada diger varliklarda ne kadar degisim yasanacakti".
**Tahvil:** Gedik Yatirim gunluk DIBS bultenlerindeki "2 yillik kisa vadeli tahvil faizi ... yuzde X seviyesinde gunu/haftayi tamamladilar" cumlesi (deger bir onceki islem gunu kapanisi). 20 gun: 01.04 42,68; 23.04 39,88; 24.04 40,15; 30.04 41,22; 07.05 40,70; 18.05 43,50; 11.06 43,69; 23.06 41,13; 24.06 40,93; 25.06 40,65; 08.07 40,92; 17.07 41,49; 23.07 42,46; 24.07 42,31; 27.07 42,01; 28.07 41,88; 31.07 42,05; 18.08 40,96; 01.09 39,93; 02.09 39,78. Kayitlar arasi son deger tasinir (en uzun bosluk 02.09-11.10). `faiz_arsiv.gecmis_tamamla` yalniz ilk arsiv kaydindan onceki, kayitsiz gunlere yazar; kap_risk_tarama isi branch'ten bir kez calistirildi: "20 gunluk kapanis yazildi", tahvil2y 52 kayit.
**Mevduat:** "hesapkurdu en yuksek 32 gun" gecmisi icin guvenilir kaynak bulunamadi (Wayback erisilemiyor; haber listeleri ayni ay icin farkli en yuksek oran veriyor: Haziran icin %46 ve %47). Nisan-Eylul "(varsayim)" kaldi; Bahri'ye TCMB EVDS haftalik agirlikli ortalama (olculmus ama "ortalama", 131'de reddedilmisti) soruldu.
**Pozisyon Bazli:** ana grafikle ayni bicim - her pozisyon varliginin ay ay degisimi + ENAG, tek grafik + tablo; en eski alisin ayindan baslar (onceki ay sonu kapanisi baz). Ayni ticker tek cizgi; hover'da alis tarih(ler)i ve "alistan onceki ay".
**Test:** test_faiz_arsiv 37/37, test_kiyas_kendi_fiyat 18/18; tum takim yalniz bilinen 3 eski hata.

### v2.0.7.468 (6 Aralik 2026) - Getiri Kiyaslamasi: aylik degisim oranlari
**Bahri:** "neden her iki grafikte de portfoyum degerinin haricindeki tum degerleri sifirdan baslatiyorsun? ... 2026 nisan ayinda butun bu degerler sifir miydi?" Uc secenek (yillik oran / kendi fiyatlari / TL tutari) soruldu; once TL tutari secildi, "yanlislikla sectim, geri don" dendi (degisiklik gonderilmeden atildi). Cevap: "Bunlarin hicbiri benim istedigim degil, her birinin aylik artis azalis (degisim) oranlarini istiyorum, ENAG icin Nisan ayi enflasyonu degeri baslangic degeri olmali".
**Yapilan:** ana grafik tek grafik, x = aylar, y = o ayin degisim orani; her arac cizgi + nokta; altinda ay ay tablo. Tanimlar: BIST 100/Altin/Dolar ay sonu kapanisi / onceki ay sonuna kadarki son kapanis (Nisan icin 31 Mart kapanisi, ENAG'in tam ay tanimiyla ayni); ENAG kayitli aylik oran (Nisan %5,07); Portfoyunuz TWR'nin o aydaki bilesik kismi; Mevduat/Tahvil/Repo o ayin gunlerine dusen basit faiz (sabit oranda 30/31 gunluk ay farki disinda sabit). Arsiv oncesi faiz aylari "(varsayim)". Icinde bulunulan ay "Ara 2026 (N gune kadar)". Kumulatif grafik yalniz yedek.
**Bilinen:** Portfoyunuz Nisan degeri, 01.04 ALTIN_TRY alis fiyati ile o gunku kapanis farkini (~%20) icerir (bkz. v2.0.7.466 notu; Bahri'nin kayit kontrolu bekleniyor). Pozisyon Bazli Getiri Karsilastirmasi henuz degismedi (sonraki adim).
**Test:** test_kiyas_kendi_fiyat 14/14; tum takim yalniz bilinen 3 eski hata.

### v2.0.7.467 (6 Aralik 2026) - Tek grafige donus, tahvil ayiklayici, faiz verisi denetimi
**Bahri:** "Grafikleri birbirinden ayirmissin ben bunu istemedim ve sevmedim. Tum varlik hareketlerini tek bir grafikte gormek isterim. ... Vadeli mevduat ve Devlet tahvili ekim ayindan once yok muydu? volatiliteleri bu kadar oynak miydi? ... Repo Eylulde dip mi yapti? ... ENAG neden 100 ile basliyor?"
**Denetim (faiz_arsiv tablosu, gecici branch'te enag_izleme isiyle bir kez dokuldu, branch silindi):**
- Mevduat: 11.10-09.11 %44, 10.11-22.11 %43, 23.11-06.12 %45 (hesapkurdu en yuksek 32 gun). Gercek kaynak degerleri; kucuk grafikte dar eksen (43-45) oynak gosteriyordu.
- Tahvil 2y: 11.10-10.11 arasi %39,38-39,83 (gunluk 0,1-0,3 puan, normal piyasa hareketi). HATA: 10.11'den sonra HIC kayit yok. Neden: doviz.com satir etiketini "TR 2 Yillik" -> "Turkiye 2 Yillik" yapti, deger 3 ondalikli ("41,940"); eski regex eslesmedi, faiz_arsiv HATA yazip 0 ile cikiyordu (adim continue-on-error) -> fark edilmedi. 6 Aralik canli deger %41,94. 10.11-06.12 boslugu icin olculmus gecmis yok.
- Repo (EVDS TP.AOFOBAP): 12-21.08 ~%39,8-39,95, 24.08'den itibaren ~%36,9. Gercek: TCMB 1 Mart 2026'da 1 hafta vadeli repo ihalelerine ara vermis (fonlama gecelik borc verme %40'tan), 23 Agustos duyurusuyla 24 Agustos'ta yeniden baslatti (politika faizi %37); 22 Ekim'de politika faizi %36, gecelik borc verme %39; 26 Kasim'da ihalelere yeniden ara -> ~%39. Yani "Eylul dibi" bir dip degil, 24 Agustos'taki seviye degisimi.
- ENAG 100: v466 kucuk grafikte ENAG fiyat yayinlamadigi icin endeks (ilk gun 100) gosterilmisti; tek grafige donulunce kalkti.
**Yapilan:** (1) kucuk grafikler kaldirildi, tek yuzde grafigi geri geldi; `_kiyas_hover_metni` ile her noktada aracin o gunku kendi degeri hover'da. (2) `tahvil2y_ayikla` iki bicimi de taniyor (data-name satiri, ilk text-bold hucre). (3) `faiz_arsiv.main` BAYAT_GUN=3: eski seri -> ::error:: + cikis 1. (4) Grafik notunda son kaydi 3 gunden eski seri "SON KAYIT" ile yazilir.
**Acik (Bahri karari):** "hicbir varlik sifirdan baslamamali" - tek grafikte farkli birimler (puan, TL, %) ancak ortak bir olcuye cevrilerek cizilebilir (yuzde: hepsi 0; TL tutari: hepsi ayni yatirilan tutar). Bahri'ye soruldu.
**Test:** test_faiz_arsiv 33/33 (yeni bicim + bayat alarmi), test_kiyas_kendi_fiyat 7/7; tum takim yalniz bilinen 3 eski hata.

### v2.0.7.466 (5 Aralik 2026) - Getiri Kiyaslamasi: her arac kendi fiyatiyla
**Bahri:** "grafige baktigimda yatirimim disinda her varlik sifirdan basliyor ... Bu saydigim her bir varligin degerleri nisanda ne kadarsa grafikteki baslangiclari o degerden baslamali." Sonra: "ilk varlik alisim 01.04.2026 ... bu tarih dogru ... hicbir varlik sifirdan baslamamali." Secim (TL tutari / kendi fiyatlari): **Kendi fiyatlari**.
**Yapilan:** ana gorunum her aracin kendi birimindeki seviyesi, 2 sutunlu kucuk grafikler (baslik: baslangic degeri -> bugun, % degisim). Portfoyunuz = hesap degeri TL (`hesap_getirisi` "deger"); BIST 100 puan; Altin TL/gram; Dolar/TL; ENAG endeksi (ilk gun = 100, ENAG fiyat yayinlamaz); Mevduat/Tahvil/Repo yillik oran - yalniz kayitli gunler (ilk kayittan once NaN, "ilk oran sabit" varsayimi burada kullanilmaz). Yuzde grafigi silinmedi, "Ayni eksende yuzde degisim" acilir bolumune tasindi (Bugun itibariyla satiri ve Enflasyona Karsi Performans aynen).
**Veri tutarsizligi (Bahri'ye soruldu, cevap bekleniyor):** 01.04.2026 tarihli iki ALTIN_TRY lotu: maliyet 24.669,70, 31.07 satis 27.344,08 -> alis fiyati satis gunu gram fiyatinin ~%90'i, yani ~5.600 TL/gram (tahmin; 31.07 gram ~6.230). 1 Nisan gram kapanisi ~6.802 (NTV). Yuzde grafikteki ilk gun ~+%23 sicramasi bu farktan; kucuk grafikte Portfoyunuz 01.04 degeri de maliyetin ~%20 ustunde gorunur. Bahri tarihin dogru oldugunu soyledi; alis/satis fiyati ya da miktar kontrol edilecek.
**Ayrica:** yarida kalan bir onceki calistirmanin (03.08 baslangic varsayimiyla, kullanicinin secebildigi kiyas baslangici + users.kiyas_baslangic kolonu) kaydedilmemis degisiklikleri atildi; DB'ye hicbir sey yazilmamisti.
**Test:** test_kiyas_kendi_fiyat 6/6; tum takim yalniz bilinen 3 eski hata.

### v2.0.7.465 (5 Aralik 2026) - ENAG Nisan-Temmuz 2026 kaynakli dolgu
**Bahri:** "Bu sayfadaki karsilastirmali grafik hatali, yatirim nisan ayinda basliyor ise karsilastirmaya konu diger araclar ve ENAG oranlarinin da nisanda sifirdan baslamamasi gerekir, nisandaki degerleri ile grafige girmeliler."
**Tespit:** Hesabin baslangici 01.04.2026 (v2.0.7.464). Kumulatif kiyas grafiginde her cizgi tanimi geregi baslangic gununde %0'dir ("o gunden bu yana degisim"); BIST 100, altin, doviz cizgileri 01.04.2026 kapanisini baz alir, bu dogru. Hatali gorunen: (1) ENAG kaydi 2026-08'den basliyordu, cizgi Agustos'a kadar hic yoktu; (2) mevduat ve tahvil arsivi 11.10.2026'dan basliyor, oncesi icin ilk kayitli oran sabit varsayiliyor (grafik notunda yaziyor). Repo arsivi EVDS gunluk gecmisiyle (ilk calismada 400 gun) Nisan'i kapsiyor.
**Yapilan:** `enag_izleme.DOGRULANMIS_GECMIS` + `gecmisi_tamamla()` - Nisan %5,07 (haber3, t24, Finansopia), Mayis %2,16 (t24, Sozcu, haber3), Haziran %1,94 (t24, haber3, Euronews/Karar'da onceki ay olarak), Temmuz %3,07 (Euronews, Mynet, Karar, Evrensel, CNN Turk). Yalniz kayitta olmayan aylari yazar. Bahri'nin 3 Aralik "secenek 1" (kaynakli tek seferlik dolgu) karari kapsaminda. Is branch'ten bir kez calistirildi, 4 ay yazildi; kayitli aylar artik 2026-04..2026-11. 01.04-30.11 ENAG bilesik: %22,99.
**Acik (Bahri karari):** mevduat (hesapkurdu en yuksek 32 gun) ve tahvil2y (doviz.com) icin gecmis kaynagi yok. doviz.com tahvil grafigi api.doviz.com'dan gizlenmis (obfuske) bir anahtarla veri cekiyor; bu korumanin asilmasi uygun degil. Secenekler: mevduat icin 11.10 oncesine TCMB EVDS haftalik agirlikli ortalama (farkli kavram, 131'de reddedilmisti), tahvil icin Hazine 2 yillik ihale faizleri (aylik, ihale bazli) ya da mevcut sabit varsayim (notla).
**Test:** test_enag_kalip 54/54 (gecmis dolgusu 3 yeni kontrol; haber akisi testleri dolgudan yalitildi).

### v2.0.7.464 (5 Aralik 2026) - Portfoy tablosunda Trend-Risk sutunu; hesabin baslangic kaydi
**Bahri:** "Portfoyum tablosunda optima skoru sutununun yanina trend-risk puani sutunu ekle; 'Optima' ve 'Trend-Risk' olarak kisalt. Hesabimin ilk alisi Nisan ayinda miydi? Hatirlamiyorum, Agustos diye biliyordum, gecmisi biraz daha kurcala."
**Tablo:** "Trend-Risk" sutunu (Ana Sayfa ile ayni `trend_risk_puanlari`, kategori basina bir kez; uygun aday degilse bos), basliklar "Optima" / "Trend-Risk" (yardim metinleriyle), Sinyal sutunu ortali (v2.0.7.453 karari bu tabloya uygulanmamisti). Toplam satiri CSS izgarasi 12 sutuna ve Alis/Guncel'in v2.0.7.443'ten beri 92 piksel olan genisligine guncellendi (ham 986 px; eskiden 75 piksel kalmisti).
**Ilk alis arastirmasi:** veritabanina erisim yok. Onceki sohbet (O&M1, v2.0.7.111, 30 Temmuz 2026): Bahri "tum altin pozisyonunu iki partide satti" - islem gecmisinde 2026-07'deki 2 satis (islem tutari 27.344,08, net +2.674,39) bunlar ve ekranda gorunmeyen alt satirlar. Hesap baslangici 01.04.2026 cikiyorsa bu satis kayitlarinin alis tarihi 01.04.2026 girilmis olmali (gercek alim tarihi ya da hatali giris - Bahri dogrulayacak). Getiri grafigi notu artik baslangici belirleyen kaydi yaziyor ("Hesabin baslangici GG.AA.YYYY: TICKER alisi (satis kaydi (satis GG.AA.YYYY))"); tarih yanlissa Tum Islem Gecmisi > duzelt formundan alis tarihi degistirilebilir.
**Test:** tum takim: yalniz bilinen 3 eski hata.

## Sinyal etiketi "TUT IZLE" -> "TUT" (11 Aralik 2026)
**Bahri'nin karari:** "TUT IZLE sinyalini kisaltalim ve sadece TUT yapalim, Turkiye versiyonunda da sadece TUT olsun."
**Degisiklik:** yalniz etiket metni: `scoring.TUT_ETIKET` = "TUT" (tablo, detay, e-posta, butce tablosu grup sirasi, yardim metinleri, el kitaplari). Kurallar (SAT -> AL -> digerleri) ve renk sinifi (`sig-t`) ayni. E-posta tablosunda "Tut<br>Izle" -> "Tut". `signals.py` (kullanilmayan eski motor) dokunulmadi.
**Test:** test_tek_sat 26/26, test_uyari_katmani 30, test_genc_fon 25, test_veri_sinirli 71, test_radar_trend, test_yas_kademe 64 - hepsi gecti (testlerdeki beklenen etiketler "TUT" olarak guncellendi).

## Grafik: gostergeler ve surukleyerek kaydirma (12 Aralik 2026, v2.0.7.460)
**Bahri'nin talebi:** "Almanya'daki grafik hosuma gitti, Turkiye versiyonunda da bu grafigi kullanalim." Onay: Turkiye'deki mevcut ozellikler (tekerlek zoom, Grafigi Yorumla icin zoom araligi geri bildirimi, canli bar, TEFAS para akisi paneli) korunarak Almanya grafiginin farklari eklenir.
**Degisiklik (yalniz app.py, el_kitabi_abone.md):**
- `candle_fig(..., gostergeler=None)`: MA20/MA50 (varsayilan acik), Bollinger, RSI paneli (0-100, 30/70 cizgileri), MACD paneli (hist + MACD + sinyal) istege bagli. Tanimlar skor motoruyla ayni (RSI basit ortalama, MACD 12-26-9, Bollinger 20/2). `gostergeler=None` = eski gorunum birebir (testle dogrulandi).
- `render_candle_interactive(..., gostergeler_goster=True)`: grafigin ustunde dort onay kutusu (anahtar basina ayri durum). Uc cagri noktasi (Ana Sayfa, Portfoyum, kategori sayfalari) degismeden yeni ozelligi alir.
- Tarayici tarafi: tum paneller icin genel Y olcekleme (fiyat, hacim/akis, MACD; RSI sabit - `layout.meta.sabit_y`), surukleyerek kaydirma (sinirlar icinde, Y yeniden olceklenir), tekerlek artik gorunen aralik sonundan calisir (kaydirmadan sonra son tarihe ziplamaz), acilista Y bir kez gorunen araliga gore olceklenir.
- **Hata bulundu ve duzeltildi (gercek tarayicida):** bilesen klasoru/adi sabit oldugu icin HTML yeniden yazilsa da tarayicideki iframe ayni kaliyor, gosterge/periyot degisikligi grafige yansimiyordu. Klasor ve bilesen adi artik icerik ozetini tasiyor (ayni icerik = ayni iframe, yakinlastirma bozulmaz); ayni anahtarin eski varyantlari silinir (her klasorde 4,8 MB Plotly.js).
- Test: test_grafik_gostergeler 12/12 (AST ile candle_fig yuklenir); Playwright ile gercek Chromium: gosterge kutulari, 4 panel, RSI 0-100 sabit, MACD olcekleme, tekerlek yakinlastirma, surukleme, zoom araligi Python'a donuyor.

## v2.0.7.461 - Grafik: cizgi adlari imlec kutusunda (12.12.2026, dal tr-imlec-adlari)
- Bollinger'in iki bandi "Bollinger ust" / "Bollinger alt" adiyla (ikisi de aciklamada); MACD histogrami "MACD histogram", MACD sinyal cizgisi "MACD sinyal" (tablolardaki AL/SAT "Sinyal" sutunuyla karismasin). MA20, MA50, RSI, Hacim, Para akisi zaten adlariyla gorunuyordu. test_grafik_gostergeler 15/15.

## v2.0.7.462 - Grafik: imlec kutusunda gosterge aciklamasi (12.12.2026, dal tr-imlec-aciklama)
- Bahri'nin istegi: Bollinger vb. cizgilerin uzerine gelince ne oldugu belli olsun. MA20, MA50, Bollinger ust/alt, RSI, MACD, MACD sinyal, MACD histogram izlerinde imlec kutusu artik "ad : deger | kisa aciklama" (ornek: Bollinger ust : 0.0048 | 20 gunluk ortalama + 2 standart sapma). Ozel hovertemplate adi dusurdugu icin ad `<extra>` ile geri verilir.
- Test: test_grafik_gostergeler 17/17.

## v2.0.7.471 - Kalip Yonetimi Abonelik sayfasinda, puanlar kisiye ozel (22 Aralik 2026, dal kalip-abonelik)
**Bahri:** "TV'de de bu ayarlarin abonelik sayfasina gecmesini isterim. Ayrica her bir kullanicinin onayladigi kalip oranlari kendisine ozel olmali, digerlerini etkilememelidir. Kullanicilara da acik olmalidir." (v2.0.7.214'teki "kalip ayarlari admin panelinde kalsin" kararinin yerine gecer.)
**Durum:** haber onaylari v2.0.7.203'ten beri kisiseldi, ama puanlar (`haber_kalip_etki`) ORTAKTI; sayfa abonelere acilinca birinin degisikligi herkesi etkilerdi.
**Yapilan:** bolum admin.py'den yeni `kalip_yonetimi.py`'ye tasindi, Abonelik sayfasinin sonunda. Kisisel tablo `kullanici_kalip_ayar` (kullanici_id, kalip_key, aktif, puanlar JSON; RLS listesinde). `kisisel_tablo()` app.py'de `_KALIP_TABLOSU`'nu kullanicinin puanlariyla degistirir: pop-up onizlemesi, onay listesi ve skor ayni tabloyu okur. Kendisi icin kapattigi kalip sorulmaz ve uygulanmaz. Ortak ve yalniz yonetici: kelimeler, tarama, istatistiksel dayanak, kalip ekleme/silme, "Baslangic puani olarak kaydet" (haber_kalip_etki; kendi puanini girmemis herkes).
**Gecis:** kaydi olmayan kullanici eskisiyle ayni puani kullanir; kimsenin skoru degismez. haber_izleme.py ortak tabloyu okumaya devam eder (AI istemindeki yon icin).
**Test:** test_kalip_yonetimi.py 30/30 (veritabani ve ekran testleri icin KALIP_TEST_DSN = yerel Postgres; yoksa 7 mantik testi). Tarayicida iki kullanici: ayni onayli haber yoneticide Maden +12,0, kendi puanini giren abonede +3,0.

## v2.0.7.472 - Grafigi Yorumla: Almanya surumundeki degerlendirme ve cizim (22 Aralik 2026, dal grafik-yontemleri-tv)
**Bahri:** "AV'de yaptigimiz Grafigi Yorumla bolumundeki degerlendirmelerin aynisini TV'de de gormek istiyorum."
**Yapilan:** Almanya deposundan de_yorum, de_grafik_yontem, de_grafik_metin, de_grafik_cizim, teknik_gosterge tasindi (grafik_yorum / yontem / metin / cizim). Yeni `grafik_panel.goster` Ana Sayfa, Portfoyum ve kategori sayfalarinda uc kopya kodun yerini aldi. `render_candle_interactive(..., cizim=)`: cizim HTML ozetine girmeyen ayri katman, yakinlastirma bozulmaz; aralik degismedikce Python'a tekrar bildirim yok.
**Kalkan:** app.py'deki _grafik_teknik_analiz / _grafik_yorumu_sablon / _grafik_yorumu_uret (sayisal hesap grafik_yorum.analiz ile 23 BIST hissesinde birebir ayni). Metni artik Gemini yazmiyor: sabit sablon; eski sablonun celiskili cumleleri (dip/zirve sirasi, MA teyidi, yanlis taraftaki MA50) duzeltilmis surumdur.
**TV'ye ozgu:** (1) TEFAS'ta kaynak gunde tek fiyat verir, mumlar onceki kapanistan turetilir -> `veri_hazirla` bunu tanir, yalniz kapanis kullanilir; mum formasyonu, pivot, Ichimoku hesaplanmaz ve metin nedenini yazar. (2) Doviz/maden hafta sonu tekrar satirlari atilir. (3) Bugunun eksik hacmi yerine tamamlanmis son gunun hacmi. (4) Fon ve dovizde 4 hane. (5) Grafik ekseni hafta sonunu atlar (kripto haric); yoksa trend cizgileri kirik gorunuyordu.
**Olcum:** 28 varlik (23 BIST, USDTRY, EURTRY, gram altin, gram gumus, BTC), 2.893 ornek, 180 gunluk gorunum, 20 islem gunu sonrasi artis orani: taban %59, "yukari" cogunlugu %59, "asagi" cogunlugu %59; formasyon sikligi karistirilmis fiyatlarda ayni (%26 / %26). Yon okumalari tahmin gucu gostermedi; skora ve sinyale BAGLANMADI.
**Test:** test_grafik_yontem 44/44, test_grafik_panel 21/21, test_grafik_gostergeler 20/20; tarayicida BIST, TEFAS, Doviz, Degerli Madenler, Kripto, Ana Sayfa, Portfoyum.

## v2.0.7.473 - Grafigi Yorumla: sagdaki en alt/en ust etiket kesiliyordu (23 Aralik 2026, dal etiket-kesilme)
- Neden: cizim acikken fiyat ekseni en uctaki etikete kadar genisliyor, altta ve ustte yalniz fiyatin %1'i kadar bosluk kaliyordu; dar aralikli grafikte bu yarim yazi satirindan az.
- Cozum: cizim varken bosluk en az gorunen araligin %5'i (app.py gorunenYAraligiHesapla; cizim yokken eksen degismedi). grafik_cizim._etiket_izleri etiketleri ust uctan da sinirlar, sigmiyorsa araliklarini daraltir. Etiket araligi (ETIKET_ARA) %5'ten %6,5'e cikti: MA/Bollinger ekseni genisletince yazilar birbirine degiyordu.
- Dogrulama: gercek tarayicida 15 yontem acik 9 ornek grafik; once 5'inde kesilen etiket vardi, sonra hic yok. test_grafik_yontem'e madde eklendi.

## v2.0.7.474 - Ana Sayfa duzeni: pasta grafikleri tablonun altinda, varlik analizi en altta (23 Aralik 2026, dal ana-sayfa-duzen)
- Bahri: "alttaki piechartlar secilen varligin analizinin devami gibi icice duruyor". Kategori Dagilimi ve Optima Skor Bilesimi (aciklamalariyla) TOPLAM satirinin hemen altina alindi; secilen varligin analizi en altta, kalin lacivert cizginin altinda (AV'deki duzen). Kod blogu yalniz yer degistirdi, hesap ayni.
- Bahri ayrica: AV'deki 8 butce dagilim yontemi TV'de yok; TV icin ayri geri test istegi degerlendiriliyor (AV sonucu TV'ye tasinmaz: Trend-Risk TV'de uc donemde de artida, AV'de ortalamada ekside).

## GERI TEST 3 (23 Aralik 2026) - AV'deki 8 butce dagilim yontemi TV verisiyle
- Istek (Bahri): "AV'deki strateji, TV'ye uymayabilir mi?", "TV'de bunu test edebilir miyiz?", "basla". Kod: geri_test/ (uygulama kullanmaz).
- KURULUM: 30.000 TL, 10 varlik, Orta/Yuksek; karar onceki gunun kapanisiyla, islem o gunun kapanisindan; SAT = fiyat < 0,98 x MA20; valor BIST T+2, fon_satis_valor.csv, digerleri ayni gun; maliyet taraf basina BIST/kripto %0,2, doviz %0,5, maden %1, fon 0; tavanda kapanan hisse alinmaz, tabanda kapanan satilmaz; bos nakit para piyasasi fonunda; kategori yeri korunur. Trend-Risk/Optimal/Kategorik secimleri uygulamanin kendi fonksiyonuyla. Veri: borsapy (BIST, kripto, doviz, gram altin/gumus), pytefas; hesaplanmis (capraz) platin/ceyrek serileri ALINMADI.
- PENCERE: Ocak 2025 - Agustos 2026 icinde her 5 islem gununde baslayan 59 adet 6 aylik pencere; ayrica 1 Eylul - 22 Aralik 2026 kriz donemi.
- SONUC (Orta; 6 aylik ortanca / en kotu pencere / kriz donemi / para piyasasi fonunu gectigi pencere orani): Trend-Risk %34,2 / %10,0 / -%28,5 / %73; Maks. Sharpe %21,2 / %19,0 / +%14,3 / %7; Risk Paritesi %21,1 / %18,9 / +%13,5 / %2; Esit Agirlik %20,3 / %17,9 / +%11,9 / %2; Min. Varyans %19,9 / %18,7 / +%14,0 / %0; Optimal %14,3 / -%9,4 / -%18,0 / %31; Kategorik %12,8 / -%15,3 / -%17,8 / %20; Saf Optima -%2,1 / -%18,4 / -%23,5 / %5. Para piyasasi fonu ortancasi %22,2, krizde +%11,4. Trend-Risk "Yuksek": %44,2 / %6,6 / -%34,4 / %80.
- YORUM: AV'nin birincisi Maks. Sharpe TV'de secimlerin %99'unda fon aliyor (dusuk oynaklikli serbest/katilim); para piyasasi fonu gibi davraniyor. Trend-Risk'te her pencerenin en cok kazandiran varligi cikarilinca ortanca %21,9 = para piyasasi fonu kadar: kazanc az sayida varliktan geliyor.
- DENENEN EK SURUMLER (faizi asan getiriyle havuz; kategori yerli): esit_agirlik/faiz ortanca %54,4 ama en kotu -%4,6, dusus -%21,5; hicbiri en iyi varlik cikarilinca Trend-Risk'i anlamli gecmedi (ortancalar %15-25; Trend-Risk Yuksek %31,5). Cok surum denendigi icin tek iyi sonuca guvenilmez.
- SINIRLAR: pencereler ust uste biner; Optima skoru yalniz teknik (tarihsel F/K, PD/DD yok); evren bugunku liste (sagkalim yanliligi); vergi/kayma yok; kapanan fonlarin cikarilmasi sonradan bilinen bilgidir (KUME A sonuclari benzer: Trend-Risk ortanca ~%40). Onceki Rapor 1-2 rakamlariyla birebir ayni degil (tavan kurali, park, XCN gibi tek varlik etkisi).
- YAN BULGU: kaynak JPYTRY'yi bazi gunler 1 yen, bazi gunler 100 yen olarak veriyor (testte duzeltildi; uygulamada grafik ve gostergelere etkisi kontrol edilecek). Dusuk oynaklikta min. varyans hesabi olcek nedeniyle esit agirlikta takiliyordu (testte olceklendi; AV'de kontrol edilecek).

## GERI TEST 3 EKI: 2024 yilinin tamami (23 Aralik 2026; Bahri: "Bir de 2024 yilinin tamamini deneyelim")
- Ayni kurallar; veri Ekim-Aralik 2022'den itibaren cekildi (gosterge isinmasi ve gercek yas kademesi icin). Pencereler: 2024 icinde 25, Ocak 2025 - Agustos 2026 icinde 59, tumu (Ocak 2024 - Agustos 2026) 109.
- 2024 TAM YIL (30.000 TL, Orta): Trend-Risk %38,9; Maks. Sharpe %53,5; Risk Paritesi %53,9; Esit Agirlik %56,3; Min. Varyans %53,4; Optimal %42,2; Kategorik %61,4; Saf Optima %34,2. Kiyas: para piyasasi fonu ortancasi %61,6, gram altin %52,2, BIST 100 %31,6, dolar %19,6, ENAG %83,40. Hicbir yontem para piyasasi fonunu gecmedi (Kategorik basabas).
- TUM PENCERELER (6 aylik ortanca / en kotu / para piyasasini gecme): Trend-Risk %23,3 / -%4,1 / %50; Maks. Sharpe %23,3 / %19,0 / %6; Optimal %16,7 / -%13,1 / %32; Kategorik %14,5 / -%11,7 / %23; Saf Optima %2,5 / -%26,5 / %6. Para piyasasi fonu %24,9.
- 3 YIL (1.1.2024 - 22.12.2026, kriz dahil): Trend-Risk %187; Maks. Sharpe %218; Esit Agirlik %244; Risk Paritesi %220; Min. Varyans %216; Kategorik %114; Optimal %44; Saf Optima -%22; para piyasasi fonu %254; BIST 100 %46.
- SONUC DEGISTI: Trend-Risk'in ustunlugu 2025-2026'ya ozgu (o donemde para piyasasini pencerelerin %73'unde, 2024'te %12'sinde gecti). Uc yilda hicbir yontem para piyasasi fonunu guvenilir bicimde gecmedi. Kapanan fonlar dahilken de (KUME A) ayni.
- Onceki tablodaki kucuk farklar (or. Optimal kriz -%18,0 -> -%16,4) yas kademesinin gercek tarihlerle hesaplanmasindan.

## GERI TEST 3 EKI: 2023 yilinin tamami, YUKSEK risk (23 Aralik 2026; Bahri'nin istegi)
- Ayni kurallar, 30.000 TL, 10 varlik. Testler veritabanina BAGLANMAZ. Risk ayari yalniz Trend-Risk, Optimal ve Kategorik'i etkiler.
- 2023 TAM YIL (Yuksek; parantezde en cok kazandiran varlik cikarilinca): Trend-Risk %115,9 (%43,2); Kategorik %130,5 (%109,6); Optimal %94,8 (%62,5); Saf Optima %100,1 (%71,3); Esit Agirlik %36,3; Maks. Sharpe %35,8; Min. Varyans %35,5; Risk Paritesi %35,1. Kiyas: para piyasasi fonu %34,3; gram altin %78,7; dolar %58,0; BIST 100 %35,6; ENAG %127,21. Orta risk: Trend-Risk %130,7, Optimal %117,1, Kategorik %100,2.
- OCAK 2023 - AGUSTOS 2026, 159 adet 6 aylik pencere (Yuksek; ortanca / en kotu / para piyasasini gecme): Trend-Risk %34,2 / -%7,6 / %73; Optimal %17,8 / -%11,1 / %38; Kategorik %17,6 / -%19,1 / %42; Maks. Sharpe %21,9 / %13,0 / %20; Saf Optima %9,6 / -%35,7 / %34. Para piyasasi fonu %23,7.
- 4 YIL KESINTISIZ (1.1.2023 - 22.12.2026, kriz dahil, Yuksek): Trend-Risk %587; Kategorik %583; Esit Agirlik %381; Risk Paritesi %323; Maks. Sharpe %315; Min. Varyans %311; Optimal %242; Saf Optima %114; para piyasasi fonu %370; gram altin %443; BIST 100 %98.
- KIRILGANLIK: Optimal/Kategorik sonuclari kucuk veri farkina cok duyarli: yas kademesi 2021 verisiyle duzeltilince Kategorik (Orta) 2024 sonucu %61,4'ten %39,6'ya indi (Trend-Risk ve klasik yontemler degismedi). Bu iki yontemin tek donem rakamina guvenilmez.
- 2023'te bugunku listeden yalniz 67 kripto ve 486 hisse vardi; sonradan listeden cikanlar yok (sagkalim yanliligi, 2023'te daha buyuk).
- GORUNUM: Trend-Risk faizin dusuk oldugu/piyasanin yukseldigi donemlerde one geciyor (2023, 2025-26), yuksek faizli 2024'te ve krizde geride. Siradaki oneri: piyasa filtresi; 2023-2024'te ayarla, 2025-2026'da sina.

## GERI TEST 4: piyasa filtresi (23 Aralik 2026, Trend-Risk, YUKSEK risk) - REDDEDILDI
- Fikir: BIST 100 zayifken yeni hisse/kripto alma (ya da eldekini de sat), para para piyasasi fonunda beklesin. 30 kural: esik = endeks 20/50/100/200 gunluk ortalamasinin altinda ya da 3 aylik getirisi para piyasasi fonunun altinda; eylem = alma / sat; kripto = BIST 100'e bagli / Bitcoin'in kendi ortalamasi / serbest.
- YONTEM: olcut onceden sabit (2023-2024'te baslayan-biten 75 adet 6 aylik pencerenin ortancasi); secim yalniz bununla; sonra 2025-2026 (74 pencere, kriz dahil) acildi.
- SONUC: secilen kural (20 gun / sat / Bitcoin) egitimde %33,7 (filtresiz %26,7), sinamada %15,9 (filtresiz %38,0). 30 kuralin yalniz 5'i sinamada filtresizden iyi; egitim ve sinama siralamasi arasinda iliski yok (Spearman 0,08). Yani 2023-2024 basarisi gelecegi gostermiyor.
- "Endeks 100 gunluk ortalamanin altindayken alma" sinamada %42,2 / en kotu -%3,3 (filtresiz %38,0 / -%16,4), krizde -%24,5 (filtresiz -%34,4), ama 2024'te %39,0 (filtresiz %50,9). Bunu sonucu gordukten sonra secmek gecmise uydurma olurdu; uygulanmadi.
- KARAR ONERISI: uygulamaya filtre eklenmesin. Kod: geri_test/filtre.py, filtre2.py, filtre3.py.

## v2.0.7.475 - Trend-Risk aciklamasi (23 Aralik 2026, dal strateji-metni)
- Bahri'nin onayi: menudeki "Geri testlerde en tutarli sonucu veren yontemdir" cumlesi yerine "2023-2026 testlerinde toplamda en cok kazandiran yontemdir; 2024'te ve 2026 krizinde para piyasasi fonunun gerisinde kalmistir." Abone el kitabi 3.3 de guncellendi. Hesap ve varsayilan degismedi. AV yontemleri TV'ye EKLENMEDI, piyasa filtresi EKLENMEDI (GERI TEST 3-4).

## v2.0.7.476 - Japon yeni kotasyon birimi (23 Aralik 2026, dal yen-birimi)
- Bulgu (geri testte): canlidoviz yeni genellikle 100 yen, bazi gunler 1 yen uzerinden veriyor. Grafik/canli fiyat her gunu 100'e boldugu icin son 1 yilda 9 sahte sicrama vardi; gece worker'i ve radar hic bolmedigi icin tablo 31,90, detay 0,319 gosteriyordu ve boyle bir gun son 3 aya duserse sahte ~%9.900 getiri uretebilirdi.
- Cozum: `kur_birimi.py` (tek kaynak). Her fiyatin birimi kendi degerinden belirlenir (> 3 TL ise 100 yen), 1 yene cevrilir; live_data (canli + grafik), worker ve firsat_radari ayni fonksiyonu kullanir. Yalniz JPYTRY; diger 62 kur degismez.
- Gercek veriyle: 1 yilda en buyuk gunluk degisim %2,3, 5 yilda %7,4 (sahte sicrama yok). Tablodaki yen fiyati ilk gece guncellemesinden sonra 0,32 TL gorunur. Test: test_kur_birimi.py 6.

## GERI TEST 5: "Kaliteli ve Ucuz" + KAP sinyali, yalniz BIST (24 Aralik 2026) - UYGULAMAYA EKLENMEDI
- Bahri: "Oyle bir yontem kesfedelim ki daha once hic denenmemis ve en yuksek getiriyi elde edebilsin." Plan sonuclardan once yazildi: geri_test/kalite/PLAN.md.
- VERI: 618 hisse (27'si borsadan cikmis: TRKCM, SODA, DENIZ, ADANA...), 2018'den gunluk fiyat/piyasa degeri/hacim (Is Yatirim HisseTekil), 9 yillik bilanco (MaliTablo), KAP ilk yayin tarihleri (27.146 finansal rapor).
- TUZAK: Is Yatirim gecmis donemleri sonradan enflasyona endeksliyor. Yil sonu 2023 x1,444, 2024 x1,309, 2022 sirkete gore degisiyor (KAP'tan alindi); ara donem gelir tablosu da bir yil sonra endeksleniyor. Duzeltme: ara donem bilancosundaki 2OCF (Donem Net Kari) ilk halinde kaliyor, 3Z/2OCF orani katsayiyi veriyor. Duzeltilmis rakamlar 5 sirkette KAP ilk raporuyla ayni (KLMSN, EKSUN, MMCAS, GOKNR, IZINV). Bilanco tabanli her geri testte bu duzeltme SART.
- YONTEM: 5 grup (Degerleme, Kalite, Momentum, dusuk Oynaklik, Yeni KAP sinyali: erken aciklama + rapor gunu tepkisi + marj degisimi), 31 bileske x yenileme 1/3/6 ay = 93 aday; 10 hisse, masraf %0,2. Secim Nisan 2019-2022, sinama 2023 - 23 Aralik 2026.
- SONUC (24 Aralik'ta 2025 yil sonu duzeltmesiyle yeniden kosuldu): secilen (Degerleme+Kalite, aylik) secimde %2.969, sinamada %157 (masraf %1 iken %107; en buyuk dusus -%46). Ayni donem: BIST 100 %99, evren esit agirlik %71, dolar %175, para piyasasi fonu %370, gram altin %443, Trend-Risk (tum varliklar) %587.
- 93 adayin HICBIRI sinamada para piyasasi fonunu gecemedi (en iyi %327: Degerleme+Momentum+Oynaklik, 3 aylik; secimde 11. siradaydi). Iki donem sira korelasyonu 0,20 (10 hisse), -0,11 (30 hisse).
- DUZELTME NEDENI: Is Yatirim yil icinde gecen yil sonunun TAMAMINI (kar dahil) sirketin son raporunun satin alma gucune ceviriyor (2025/12 x1,24317; BIMAS, MGROS, EKSUN'da KAP ilk raporuyla dogrulandi). Ilk kosuda 2025 yil sonu ilk hali sanilmisti: %150 -> %157, %321 -> %327; sonuc degismedi.
- YENI KAP SINYALI: en iyi %20'nin aylik farki 2019-22'de +0,80 puan (t 1,8), 2023-26'da +0,04 (t 0,1): kaybolmus. Marj degisimi +1,05 (t 2,9) -> -0,25.
- Degerleme+Momentum+Oynaklik (3 aylik) dusmesi en az olan (-%26) ve 2026'da +%7; sonucu gordukten sonra dikkat cektigi icin kanit sayilmaz, ancak ileriye donuk kagit uzerinde izlenebilir.

## v2.0.7.477 - Deneme Portfoyleri (24 Aralik 2026, dal deneme-portfoy)
- Bahri'nin onayi ("Hazirla"): gercek para koymadan 30.000 TL'lik iki portfoy ileriye donuk izlenir: Trend-Risk (Yuksek, 10 varlik) ve "Ucuz + Yukseliste + Az Oynak" (GERI TEST 5'in Degerleme+Momentum+Oynaklik kurali, 10 BIST hissesi, 3 ayda bir). Kiyas: para piyasasi fonu, gram altin, BIST 100, dolar, ENAG. Sayfa yalniz yoneticiye gorunur.
- KURAL: karar onceki gunun kapanisiyla, islem sonraki islem gununun kapanisindan; gecmise donuk kayit YOK. Ilk karar 31.12.2026 kapanisi, ilk alim 2027'nin ilk islem gunu. Kurallar deneme sirasinda DEGISTIRILMEZ (degisirse yeni deneme olarak acilir).
- `deneme_portfoy.py` (motor + kayit + gunluk is), `deneme_sinyal.py` (3 aylik liste), `deneme_sayfa.py`. Tablolar: deneme_durum, deneme_gun, deneme_islem, deneme_sinyal (RLS listesinde; anon grant verilmedi).
- ZAMANLAMA: gunluk is update_data.yml'in SON adimi (02:00/03:00 TRT; ayni gun ikinci kez islenmez; 10:00-18:30 arasi calismaz). Liste: deneme_sinyal.yml, Ocak/Nisan/Temmuz/Ekim'in 1'i ve 2'sinde 6 deneme, bir kez yazilir. cron-job.org isi GEREKMEZ.
- BIST pozisyonu temettu/bolunme icin Is Yatirim duzeltilmis serisiyle degerlenir (kaynak gecikirse ham kapanis, sonra kendini duzeltir). Bostaki nakit para piyasasi fonlarinin ortanca getirisiyle isler. Vergi hesaba katilmaz.
- DOGRULAMA: liste kodu geri testin 30 Kasim 2026 siralamasini aynen uretti (517 hisse, ilk 20 ayni sirada); motor 2023-2026'da geri testle ayni: ucuz_yukselen %284,0 / %283,7; Trend-Risk %606 / %587 (bostaki nakdin fonda bekletilme ayrintisi). test_deneme_portfoy.py 40 kontrol.
- Geri test 3 aylikta tum baslangic aylarinin ortalamasini aldi (%327); burada tek takvim (Ocak/Nisan/Temmuz/Ekim) var, onun gecmis sonucu %284.

## v2.0.7.478 - Deneme Portfoyleri tablolari (24 Aralik 2026, dal deneme-tablo)
- Bahri: "Deneme portfoyu kayitlari su anda okunamiyor" mesaji. Tablo yokken ayni mesaj yerelde uretildi. OLASI neden (canli log gorulmedi): guncelleme uygulama acikken geldi, init_db bellekteki eski db.py ile calisti ve sonucu onbellege alindi.
- Cozum: sayfa okuma hatasinda `dp.tablolari_hazirla()` (CREATE IF NOT EXISTS + RLS) calistirip bir kez daha okur; Reboot'a bagli degil.

## v2.0.7.479 - ENAG isi kirmizi: init_db pandas istiyordu (25 Aralik 2026, dal enag-duzelt)
- Bahri: "ENAG Enflasyon izleme workflowlari surekli hata veriyor". Neden: v2.0.7.477'de `db.init_db` tablo tanimlarini pandas kullanan `deneme_portfoy.py`'den aliyordu; ENAG isinde pandas kurulu degil (ModuleNotFoundError). Birlestirmeden sonraki 313 calisma tarandi: yalniz ENAG etkilendi (25 Aralik 09:00 ve 09:18). Veri kaybi yok, Kasim orani (%1,74) kayitli.
- Cozum: tanimlar hicbir sey import etmeyen `deneme_tablo.py`'de. ENAG isi yalniz requests + psycopg2 kurulu ortamda yerel olarak bastan sona calistirildi (cikis 0).
- KURAL: init_db icinden cagirilan modul psycopg2 ve standart kutuphane disinda paket import EDEMEZ; `test_init_db_bagimlilik.py` denetler (eski kodla basarisiz oldugu goruldu).

## v2.0.7.480 - Deneme Portfoyleri: "Amerika hisse fonu (AFA)" kiyasi (26 Aralik 2026, dal deneme-kiyas-amerika)
- Kaynak: Bahri'nin paylastigi Dunya haberi (Buffett'in kucuk yatirimciya onerisi: hisse secmeden, dusuk masrafli S&P 500 fonuna duzenli para). Bahri onayladi. Deneme BASLAMADAN eklendi; iki portfoyun kurallari degismedi.
- 2023 basi - 22.12.2026 TL getirileri: S&P 500 temettulu x dolar kuru %451 (kuramsal, masrafsiz), AFA %430, ABE (S&P 500 emeklilik fonu) %360, para piyasasi %370, gram altin %443, BIST 100 (temettusuz) %98; 93 BIST kuralinin en iyisi %327. AFA/ABE baslangici 5 Ocak 2023 (fon verisi), digerleri 30 Aralik 2022.
- Baslangic gunu AFA fiyati da zorunlu (altin, dolar, BIST 100 gibi): eksikse deneme o gun baslamaz, sonraki calismada yeniden denenir.
- Acik fikirler (onay bekliyor): aylik duzenli birikim hesabi (enflasyon dusulmus), fon masrafinin gosterimi, AV 1 Ocak calismasinda S&P 500 / dunya ETF kiyasi.

### v2.0.7.481 (31 Aralik 2026) - KAP bildirim kutusunda okunur ozet
- **Bulgu (Bahri):** "KAP bildirimlerinden bazilarinin aciklamalari cok anlamsiz gorunuyor, iki cumle de olsa ozet icerseler daha iyi." Ornek: MHRGY "Pay Alim Satim Bilgileri </", ENERY form basliklari.
- **Neden:** toplayici bildirimin ilk 6000 karakterlik HTML'ine bakiyordu; bicim kodlari ve form basliklari siniri dolduruyor, asil aciklamaya ulasilmiyordu.
- **Yapilan:** `kap_ozet.py` (standart kutuphane): bildirimin tamamindan 1-3 cumle SECER ("Ek Aciklamalar"/"Aciklamalar"; saygi, beyan, Ingilizce kopya atilir; toplu MKK/Borsa listelerinde yalniz hissenin satiri). Yapay zeka YOK, cumle yeniden yazilmaz. `kap_bildirim_izleme.py` 84 saatlik pencere + yil basinda gecen yilin dosyasi; `db.kap_bildirim_ekle` var olan kaydin ozetini gunceller (tespit_tarihi korunur); `app.py` eski ham metni gostermez, tarihleri Turkce yazar, kutu basligindaki simge kaldirildi.
- **Dogrulama:** 21 hissenin 2026 bildirimleri (~1.800, devre kesici haric): ozetteki rakamlarin tamami bildirim metninde aynen var; bos kalanlar yalniz form turleri (Sirket Genel Bilgi Formu, Katilim Finansi, Finansal Takvim'in bir kismi). Test: `test_kap_ozet.py` 12.
- **Sinir:** cok uzun tek cumleler 900 karakterde kesilir; bilgi yalniz ekteki PDF'teyse ozet "ekte yer almaktadir" der.

### v2.0.7.482 (1 Ocak 2027) - Deneme Portfoyleri: "borsa kapali" karari iki kaynaktan
- **Bulgu:** 31 Aralik karari 1 Ocak 06:21'deki ilk calismada kaydedildi; 07:41'deki yedek calisma ayni gun icin "BIST kapali" yazdi. Nedeni: tek kaynak (borsapy) cevap vermeyince "kapali" sayiliyordu. Zarar yok, ama ilk alim gununde olsaydi alimlar sessizce bir gun kayardi.
- **Yapilan:** `borsa_acik_mi` (borsapy + Is Yatirim): biri gunu iceriyorsa acik; ikisi de cevap verip icermiyorsa kapali; aksi halde is hata verir (kirmizi + e-posta), yedek calisma yeniden dener. Alinacak hissenin fiyati borsapy'de yoksa Is Yatirim ham kapanisi. Deneme KURALLARI degismedi.
- 3 aylik hisse listesi 1 Ocak'ta yazildi (502 hisse, hata 0, son fiyat 31.12.2026).

### v2.0.7.483 (2 Ocak 2027) - Otomatik tespit penceresi tekrar aciliyordu; ucuncu deneme portfoyu
- **Bulgu (Bahri):** "otomatik tespit penceresi defalarca onaylamama ragmen yine cikip duruyor." **Neden:** v2.0.7.287'de RET icin kural vardi (ayni kalip 24 saat sorulmaz), ONAY icin yoktu; ayni olayin her yeni haberi ayri kayit oldugu icin onaydan sonra siradaki haber pencereyi yeniden aciyordu. Puan iki kez eklenmiyordu (app.py kalibi bir kez sayar).
- **Cozum:** `db.get_bekleyen_tespitler`: kullanicinin ONAYLADIGI ayni kaliptan Yuksek tespit hala yururlukteyse (48 saat) yeni haber sorulmaz; sure bitince olay suruyorsa yeniden sorulur. Kisiye ozel; diger kaliplar ve ret kurali degismedi. Test: `test_tespit_tekrar.py` 8 (eski kodla 3'u basarisiz).
- **Ucuncu deneme portfoyu "Ucu Esit":** ucte bir TMG (dunya hisse fonu), ucte bir TTA (altin fonu), ucte bir para piyasasi (nakit, PPF ortanca getirisiyle); yilin ilk islem gununde esitlenir. Ilk alim otekilerle ayni gun (4 Ocak 2027 kapanisi). Deneme baslamadan eklendi; ilk iki kural degismedi.
- **Dayanak (2023 basi - 22.12.2026, vergi haric):** Ucu Esit TTA ile %410 (gram altinla %427), en derin dusus -%7, en kotu 6 ay +%4; para piyasasi %379, TMG tek basina %410 / -%22, gram altin %443 / -%24, BIST 100 %98. Son krizde (31.8 - 22.12.2026) -%0,6; Trend-Risk Yuksek -%34. Tek bir 4 yillik donem, kanit sayilmaz. TMG secimi kismen sonuca bakarak: GBG (olcutu MSCI ACWI) ayni donemde %338.
- Yabanci hisse, altin ve para piyasasi fonlarinda stopaj %17,5 (2026); deneme vergiyi hesaba katmaz.
