# 1. Sistem Mimarisi

## 1.1 Dosya Yapısı

Konum: C:/Users/bahri/Desktop/TrendSurf_Optima/

| **Dosya**                                                                              | **Açıklama**                                                                  |
|----------------------------------------------------------------------------------------|-------------------------------------------------------------------------------|
| app.py                                                                                 | Ana Streamlit uygulaması — tek dosya, tüm sayfalar                            |
| worker.py                                                                              | Gece boyu GitHub Actions üzerinde çalışan veri çekme/evren oluşturma motoru   |
| db.py                                                                                  | Supabase PostgreSQL bağlantısı                                                |
| auth.py / auth_reset.py                                                                | Kimlik doğrulama ve şifre sıfırlama                                           |
| admin.py                                                                               | Admin panel fonksiyonları, abone onaylama                                     |
| emailer.py / emailer_standalone.py                                                     | Günlük e-posta rapor sistemi (manuel + GitHub Actions)                        |
| alert_settings.py / peak_tracker.py / peak_alert_emailer.py / peak_check_standalone.py | Kâr realizasyonu uyarı sistemi (v2.0)                                         |
| live_data.py                                                                           | Canlı veri katmanı — borsapy tabanlı Döviz/Maden/Kripto geçmiş+canlı fiyat    |
| bigpara_client.py                                                                      | Altın/gümüş TL fiyat yardımcı/tanılama kaynağı                                |
| halka_arz_client.py / kap_client.py                                                    | KAP XHARZ endeks ve temel analiz verileri                                     |
| upcoming_ipo_client.py                                                                 | Yaklaşan Halka Arzlar modülü — KAP RSC'den PDF indirme, önbellekleme          |
| fiyat_tespit_parser.py                                                                 | Fiyat Tespit Raporu PDF ayrıştırıcı — Tip A/B/C/D + Türkçe OCR normalizasyonu |
| temettu_client.py                                                                      | KAP XTMTU temettü verileri (v2.0.7.229: yfinance'ten TAMAMEN KAP'a taşındı)   |
| kap_liste_guncelle.py                                                                  | KAP_BIST.xlsx'i KAP'ın "bist-şirketler" sayfasından tarayıp güncelleyen admin betiği (elle onay gerektirir) |
| dividend_engine.py                                                                     | Tüm varlık sınıfları için beklenen pasif gelir hesaplama motoru (BIST temettü, Kripto staking, TEFAS getiri) |
| haber_izleme.py                                                                        | Beklenti Modu'nun otomatik haber tespit katmanı — GitHub Actions'ta 10 dk'da bir RSS tarar, AI ile doğrular |
| portfolio_ledger.py                                                                    | Portföyüm muhasebe katmanı — satış işlemleri, komisyon/vergi düşülmüş net gerçekleşmiş kâr/zarar |
| wake_app.py                                                                            | Streamlit Cloud'un ücretsiz katmanının uygulamayı uyutmasını önleyen ping betiği |
| tefas_client.py                                                                        | TEFAS fon verileri                                                            |
| tcmb_client.py                                                                         | TCMB döviz kuru yardımcı/tanılama kaynağı                                     |
| signals.py / scoring.py                                                                | Sinyal/Optima Skoru hesaplama motoru (scoring.py: tek doğru kaynak, 5 kopyanın birleştirilmiş hali) |
| firsat_radari.py                                                                       | Fırsat Radarı — 15 dk'lık tarama + alarm e-postaları (GitHub Actions)         |
| data_health_check.py                                                                   | Veri akışı sağlık kontrolü — kategori tazeliği izleme + admin uyarı maili     |
| update_tefas_evening.py                                                                | TEFAS akşam NAV güncellemesi (TRT 20:00/20:30 cron)                           |
| pdf_text_extract.py                                                                    | PDF → metin (pdfplumber + gerektiğinde Türkçe OCR)                            |
| temel_deger_hesaplama.py                                                               | Graham + Çarpan Bazlı Değer — özet kutusu ve Format-2 (LTM) metodolojisi      |
| data_pipeline.py                                                                       | Veri pipeline orkestratör                                                     |
| plotly_bundle.min.js                                                                   | İnteraktif grafiklerin (bkz. Bölüm 1.4) CDN'e bağımlı olmadan çalışması için repoya gömülü Plotly.js kütüphanesi (~4,5 MB) |

<table>
<colgroup>
<col style="width: 100%" />
</colgroup>
<tbody>
<tr class="odd">
<td style="background-color:#f3f4f6;border-left:5px solid #6b7280;padding:14px 16px;border-radius:4px;"><p><strong>ⓘ Tek seferlik tanılama betikleri</strong></p>
<p><code>test_maden_kaynak.py</code> ve <code>test_tefas_bulk_fizibilite.py</code>,
Oturum XVIII'de belirli bir soruyu yanıtlamak için yazılmış, ONGOING
mimarinin PARÇASI OLMAYAN tek seferlik tanılama betikleridir — düzenli
olarak çalıştırılmazlar, silinmeleri güvenlidir.</p></td>
</tr>
</tbody>
</table>

## 1.2 Veri Dosyaları

- optimized_universe.csv — Worker çıktısı, tüm varlıklar (~2.157 satır)
  Son eklenen kolonlar: `SMA60_Alti`, `Ret3M`, `Hacim_Dusuyor` (v440),
  fon akışı kolonları (v442), `MA20_Oran` (v444, tek SAT sinyali).

- upcoming_ipo_cache/upcoming_ipo.json — Yaklaşan halka arz listesi
  önbelleği (12 saat TTL)

- upcoming_ipo_cache/fiyat_tespit_sonuclari.json — Halka Arz PDF analiz
  önbelleği (süresiz; kalıcı kopyası Supabase ipo_valuations'ta)

- health_state.json — sağlık kontrolünün kategori imza/zaman durumu
  (her koşuda Actions tarafından commit edilir)

- KAP_BIST.xlsx — BIST hisse sembol/slug eşleme

- Endeksler.xlsx — Endeks üye listeleri (fallback)

## 1.3 Varlık Sayıları (Güncel)

| **Kategori** | **Adet**      |
|--------------|---------------|
| BIST         | 772 hisse     |
| TEFAS        | ~1.347 fon    |
| Kripto       | 186 (BtcTurk TRY paritesi olan tüm varlıklar, dinamik) |
| Maden        | 18 (4 ana + 9 Truncgil sikke/ayar türü + 5 canlı overlay sikke altın) |
| Döviz        | 63 TRY çapraz (12 ana + 51 Truncgil genişlemesi) |

<table>
<colgroup>
<col style="width: 100%" />
</colgroup>
<tbody>
<tr class="odd">
<td style="background-color:#fff4e5;border-left:5px solid #e08a00;padding:14px 16px;border-radius:4px;"><p><strong>⚠ Kaldırılan Varlıklar (v1.9.10)</strong></p>
<p>ONS_ALTIN_TRY ve BNB, USD/TL karışıklığı ve tutarsız çevirim
nedeniyle sistemden çıkarıldı. Bu varlıklar artık
görüntülenmez.</p></td>
</tr>
</tbody>
</table>

## 1.4 İnteraktif Grafik Sistemi (v2.0.7.270–291, Eylül 2026)

Tüm mum grafikleri (Ana Sayfa/Portföyüm/BIST/TEFAS/Döviz/Değerli
Madenler/Kriptolar detay sayfaları), Streamlit'in yerleşik
`st.plotly_chart`'ı YERİNE `st.components.v1.html` ile özel bir HTML/JS
sarmalayıcısı kullanır (`render_candle_interactive()`, app.py):

- **Mouse tekerleği ile zaman aralığı ayarlama:** Tekerlek, standart
  Plotly yakınlaştırması YAPMAZ — en son veri noktasını SABİT tutarak
  sadece gösterilen pencerenin BAŞLANGICINI büyütüp küçültür. Aralık:
  1 hafta – 5 yıl (ya da varlığın mevcut olan tüm geçmişi, hangisi
  kısaysa).
- **Grafiğe tıklama:** Tekerleğin işlevini (yakınlaştırma ↔ sayfa
  kaydırma) tersine çevirir — küçük bir gösterge metni mevcut modu
  gösterir.
- **Y ekseni:** HER tekerlek hareketinde, o an GÖRÜNEN X aralığındaki
  gerçek High/Low/Hacim değerlerinden YENİDEN hesaplanır (Plotly'nin
  kendi `autorange`'ine hiç güvenilmez — bu, büyük veri dizilerinde
  Plotly'nin `{dtype,bdata}` sıkıştırılmış "typed array" formatını
  kullanması nedeniyle özel bir base64 çözücü gerektirir, bkz. app.py
  içindeki `alanCoz()` JS fonksiyonu).
- **Plotly.js kütüphanesi CDN'DEN DEĞİL,** repoya gömülü yerel
  `plotly_bundle.min.js`'ten yükleniyor — ağ/CDN kesintisi grafiği
  ETKİLEYEMEZ.
- **Canlı fiyat tamamlama:** `_hist_canli_ile_tamamla()`, yfinance'in
  bazen NaN bıraktığı en son gün verisini "Son_Fiyat" (zaten canlı
  tutulan) ile doldurur/tamamlar; hafta sonu için (Kripto hariç)
  gereksiz bar eklenmez.
- **Grafiği Yorumla düğmesi:** Algoritma (MA20/MA50 kesişimi, destek/
  direnç, ikili dip/tepe, hacim onayı) + sabit şablon metin (v2.0.7.472'den
  beri Gemini kullanılmaz: aynı grafik her zaman aynı metni verir).
  Kod: `grafik_panel.py` (panel), `grafik_yorum.py` (özet),
  `grafik_yontem.py` (yöntemler), `grafik_metin.py` (tablo metni),
  `grafik_cizim.py` (grafiğe çizim). Son dördü Almanya deposundaki `de_*`
  dosyalarının kopyasıdır; birinde yapılan düzeltme diğerine de taşınmalı.

# 2. Veri Kaynakları ve Yedek Mekanizmaları

**Not (12 Eylül 2026 güncellemesi - v2.0.7.295):** Bu tablo, koddaki
gerçek kaynak zincirleriyle satır satır karşılaştırılıp düzeltildi.
BIST satırı, v1.7'den beri kodda bekleyen ama hiç uygulanmamış bir
TODO'yu erken yazılmış gibi gösteriyordu - düzeltildi. **AYRICA:**
Değerli Madenler ve Kripto satırlarının "yfinance (USD çapraz ×
USDTRY türetilmiş)" yedeği YANLIŞLIKLA yazılmıştı ve kısa süreliğine
KODA DA eklenmişti (v2.0.7.294) - bu, Bahri'nin BÖLÜM 0'daki temel
ilkesini (aşağıdaki bilgi kutusuna bakınız) doğrudan ihlal ediyordu ve
v2.0.7.295'te TAMAMEN GERİ ALINDI. Aşağıdaki tablo artık gerçek
`_get_hist_cached()` (app.py) zincirini birebir yansıtıyor.

| **Varlık Sınıfı**        | **1. Kaynak (öncelikli)**                                    | **2. Kaynak (yedek)**                                     | **3. Kaynak**                          |
|--------------------------|---------------------------------------------------------------|-------------------------------------------------------------|------------------------------------------|
| BIST (fiyat/mum grafiği) | `borsapy.Ticker(...)` (v2.0.7.290, 12 Eylül 2026'da eklendi — önceden SADECE yfinance kullanılıyordu) | yfinance (`.IS` suffix)                                       | —                                        |
| TEFAS                    | Yerel JSON önbellek (worker.py gece üretir)                   | `pytefas` kütüphanesi (canlı, yavaş ama doğru)              | Excel'den sentetik türetim (son çare)   |
| Döviz                    | `borsapy.FX(...)` (canlidoviz.com üzerinden TRY-direkt)        | yfinance (`=X` suffix, DOĞRUDAN TRY paritesi sorgusu - çapraz kur DEĞİL) | —                        |
| Değerli Madenler         | `borsapy.FX(...)` (canlidoviz.com, gram bazlı TRY-direkt)      | **Yok — bilinçli tek kaynak** (v2.0.7.295: çapraz kur yasağı, bkz. Bölüm 0) | —                        |
| Kripto                   | `borsapy.Crypto(...)` (BtcTurk, TRY doğrudan)                  | **Yok — bilinçli tek kaynak** (v2.0.7.295: çapraz kur yasağı, bkz. Bölüm 0) | —                        |
| Temel Analiz (BIST — F/K, PD/DD) | `kap_temel.py` → kap.org.tr (v2.0.7.381: PD/DD = fiyat × KAP Toplam Pay Adedi / ana ortaklık özkaynağı; F/K = ana ortaklık net kârı) | yfinance `.info` — yalnızca KAP'ta veri yoksa ve rapor para birimi fiyatla tutarlıysa | —                                        |
| Temettü Verimi (BIST, Temel Skor girdisi) | yfinance `.info` (KAP'ta hazır oran yok)  | önceki gecenin değeri (en fazla 30 gün) | —                                        |
| Temettü Duyuruları (BIST)| `temettu_client.py` → KAP "Kar Payı Dağıtımı" bildirimleri     | **Yok — bilinçli tek kaynak** (v2.0.7.229: yfinance'ten TAMAMEN vazgeçildi, doğruluk için — bkz. PROJE_NOTLARI) | —      |
| Halka Arz / Fiyat Tespit | KAP RSC endpoint (Next.js, resmi/otoriter)                     | Endeksler.xlsx (statik yedek liste)                          | —                                        |
| Fiyat Tespit Raporu (PDF okuma) | pdfplumber (metin katmanlı PDF)                          | Tesseract OCR — tur (taranmış/görüntü sayfalar için)          | —                                        |

<table>
<colgroup>
<col style="width: 100%" />
</colgroup>
<tbody>
<tr class="odd">
<td style="background-color:#fef2f2;border-left:5px solid #dc2626;padding:14px 16px;border-radius:4px;"><p><strong>⚠ TEMEL İLKE - ASLA İHLAL ETME: Çapraz Kur ile Sentetik Fiyat Türetme YASAK</strong></p>
<p>Bir varlığın <strong>Türkiye'de kendi gerçek piyasası</strong> varsa
(arz-talep koşulları uluslararası piyasadan FARKLI gelişebilir - Ons
Altın'ın USD fiyatı ile Türkiye'deki gram altın fiyatının farklı
saiklerle oluşabilmesi, iktisattaki "değer paradoksu" (elmas-su
çelişkisi) örneğine benzer), o gerçek Türkiye fiyatı HER ZAMAN
tercih edilir. <strong>USD (veya başka bir yabancı para) fiyatını
alıp bir kurla çarparak/bölerek türetilmiş (sentetik) bir fiyat ASLA
kullanılmaz</strong> - gerçek kaynak (canlidoviz/BtcTurk) başarısız
olursa, veri "yok" olarak dürüstçe bırakılır, yfinance'in USD verisi
KESİNLİKLE yedek olarak kullanılmaz. Bu ilke Değerli Madenler ve
Kripto için (v2.0.7.295) app.py'nin `_get_hist_cached()` fonksiyonunda
UYGULANMIŞTIR; worker.py'de ayrıca `_MADEN_SENTETIK_CEVRIM_YASAK`
seti olarak da kod haline getirilmiştir. Detaylı tarihçe için
PROJE_NOTLARI.md'nin "0. TEMEL İLKE" bölümüne bakınız.</p></td>
</tr>
</tbody>
</table>

<table>
<colgroup>
<col style="width: 100%" />
</colgroup>
<tbody>
<tr class="odd">
<td style="background-color:#eaf2fb;border-left:5px solid #1b6ef3;padding:14px 16px;border-radius:4px;"><p><strong>ⓘ "En az iki kaynak" ilkesi ve istisnaları</strong></p>
<p>Fiyat/mum grafiği verisi İÇİN mümkün olan durumlarda en az iki
bağımsız kaynak zincirlenir (BIST/Döviz/TEFAS) — birincisi başarısız
olursa otomatik olarak ikincisine düşülür. Değerli Madenler, Kripto,
Temettü Duyuruları ve Halka Arz/Fiyat Tespit gibi durumlarda ise
YUKARIDAKİ çapraz-kur yasağı VEYA resmi-kaynak-önceliği nedeniyle
BİLİNÇLİ OLARAK tek/öncelikli kaynak kullanılır — bu bir eksiklik
DEĞİL, doğruluk için bilinçli bir tasarım kararıdır.</p></td>
</tr>
</tbody>
</table>

<table>
<colgroup>
<col style="width: 100%" />
</colgroup>
<tbody>
<tr class="odd">
<td style="background-color:#eaf2fb;border-left:5px solid #1b6ef3;padding:14px 16px;border-radius:4px;"><p><strong>ⓘ Worker.py Çalışma Konumu</strong></p>
<p>worker.py, GitHub Actions üzerinde gece (TRT 02:00/03:00) çalışır.
Fiyat Tespit Raporu işleme de aynı worker sürecinde, gece boyu
gerçekleşir; app.py sadece önceden hesaplanmış önbelleği okur (canlı PDF
işleme yapmaz).</p></td>
</tr>
</tbody>
</table>

## 2.1 Fiyat Tespit Raporu Ayrıştırma Mimarisi

fiyat_tespit_parser.py, KAP'ta yayınlanan Fiyat Tespit Raporu PDF'lerini
beş farklı desene ayrıştırabilir (Tip A: Gedik/Halk Yatırım kademeli
akış tablosu — iskonto-ÖNCESİ değer tuzağına karşı korumalı, Tip B:
İnfo Yatırım ağırlıklı özet, Tip C: İntegral/SOHO doğrudan "Halka Arz
Fiyatı" ifadesi, Tip D: anlatım cümlesinden çıkarım, Tip E: "İskonto(su)
Sonrası Pay Değeri" etiketi — TERA örneği). Raporun metne çevrilmesi önce pdfplumber ile denenir; metin
çıkmazsa (taranmış/görüntü sayfa) Tesseract OCR (Türkçe dil paketi)
devreye girer.

temel_deger_hesaplama mantığı, raporun "özet kutusu"ndan (Gelir Özeti +
Bilanço + Çarpanlar) bağımsız olarak Graham Sayısı ve Çarpan Bazlı Değer
hesaplar — aracı kurumun kendi değerlemesinden tamamen ayrı, ikinci bir
bakış açısı sunar.

Özet kutusu olmayan raporlar için Format-2 (v2.0.6): tam finansal
tablolardan LTM (son 12 ay) metodolojisi uygulanır — son 12 ay = son tam
yıl − geçen yıl ara dönem + son ara dönem; kalemler tablo tarih
başlığıyla hizalanmak zorundadır. Çarpan Bazlı Değer, FD/FAVÖK
tablolarının medyan Özkaynak Değeri / Pay Adedi olarak hesaplanır.
Belgenin ortasındaki sayfalar yalnızca metin katmanlıysa taranır (orta
sayfalarda OCR yapılmaz — maliyet kontrolü). Doğrulanmış üretim örneği
(TERA): Arz 70,00 / İskonto %20 / Graham 26,39 / Çarpan 91,27.

<table>
<colgroup>
<col style="width: 100%" />
</colgroup>
<tbody>
<tr class="odd">
<td style="background-color:#fff4e5;border-left:5px solid #e08a00;padding:14px 16px;border-radius:4px;"><p><strong>⚠ Bilinçli Boş Bırakma İlkesi</strong></p>
<p>OCR kalitesi düşük olan raporlarda (örn. GOLDA, TSK, TERA),
Graham/Çarpan alanları bilinçli olarak boş bırakılır — yanlış bir rakam
üretmektense hiç göstermemek tercih edilir. Bu davranışı
değiştirmeyin.</p></td>
</tr>
</tbody>
</table>

# 3. Fırsat Radarı ve Veri Sağlığı

## 3.1 Fırsat Radarı Mimarisi (firsat_radari.py)

Akış: cron-job.org (~15 dk) → GitHub Actions firsat_radari.yml
(workflow_dispatch, PAT ile) → firsat_radari.py taraması → Supabase
intraday_scores tablosuna UPSERT. GitHub'ın kendi cron'u yalnızca yedek
tetikleyicidir (*/20, best-effort). Skor formülü worker.py ile birebir
aynıdır (hacim/DD düzeltmesi + CSV'den PB/PE/DY temel bileşeni) — bu
sayede uygulamadaki skor ile alarm skoru hiçbir zaman ayrışmaz.

Hacim trendi bileşeni (son 5 gün / son 20 gün ortalaması) YALNIZCA
TAMAMLANMIŞ günlerle hesaplanır — bugünün kısmi hacim çubuğu dışlanır
(v2.0.7.1). Aksi halde sabah saatlerinde düşük görünen günlük hacim,
bileşeni −10'a çekip gün boyu biriktikçe +5'e döndürüyor ve hisse
başına 15 puana kadar yapay "sıçrama" alarmı üretiyordu (10 Temmuz
sabahı 8 varlık, tamamı bu desende). Fiyat/RSI/momentum canlı kalır;
aynı koruma worker.py'de de vardır (formül paritesi).

| **Kapsam**          | **Pencere**                                    |
|---------------------|-------------------------------------------------|
| BIST (772)          | Seans içi, hafta içi TRT 10:00-18:30            |
| Döviz/Maden/Kripto  | 7/24                                            |
| TEFAS               | Günde 1 kez, TRT 20:40-21:40 penceresi          |

TEFAS taramasını pencere dışında test etmek için workflow elle
`tefas_zorla=1` girdisiyle çalıştırılır (`RADAR_TEFAS_ZORLA=1`).
TEFAS penceresindeki koşu, diğer koşulardan belirgin uzun sürer
(~4 dk'ya karşı ~1 dk) — Actions listesinde bu süre farkı, TEFAS
taramasının çalıştığının hızlı bir göstergesidir.

## 3.2 Alarm Sistemi

Alarm e-postaları ADMIN_EMAIL'e gider. İki tetik: eşik (skor 75'i
aşağıdan kesince) ve sıçrama (önceki ölçüme göre +10 puan). Üç filtre:

- **Veri kalite kapısı** — 22 günden kısa geçmişle gelen hisse o koşuda
  yazılmaz (yfinance hız sınırı salınımının ürettiği sahte sıçramaları
  keser).

- **Tazelik koruması** — BIST'te önceki ölçüm 6 saatten eskiyse sıçrama
  alarmı üretilmez (seans açılışında dünkü skora kıyas engellenir).

- **Anlamlılık tabanı** — sıçrama yalnızca yeni skor ≥ 55 ise alarm
  üretir (5→18 gibi alçak bölge sıçramaları elenir).

Günlük tekrar koruması: radar_alerts tablosu, ON CONFLICT ile aynı gün
aynı varlık + aynı alarm türünü bir kez geçirir. Hedef alarm hacmi:
günde 0-2.

| **Secret (Actions)** | **Varsayılan** | **Anlamı**                        |
|----------------------|----------------|------------------------------------|
| RADAR_ESIK           | 75             | Eşik alarmı sınırı                 |
| RADAR_SICRAMA        | 10             | Sıçrama alarmı puan farkı          |
| RADAR_SICRAMA_TABAN  | 55             | Sıçramanın alarm sayılacağı taban  |

## 3.3 Keep-Alive

Streamlit Cloud, ziyaret edilmeyen uygulamayı uyutur. Uyandırma, radar
workflow'una gömülü `curl -L` adımıyla yapılır (yönlendirme zincirini
cookie'lerle takip ettiği için auth katmanını geçer; cron-job.org'un
düz GET'i bunu başaramıyordu). Ayrı bir cron-job keep-alive işi YOKTUR —
eski "TrendSurf Keep-Alive" işi silindi.

## 3.4 Veri Akışı Sağlık Kontrolü (data_health_check.py)

health_check.yml her 30 dakikada bir (GitHub schedule) çalışır; bir
kategori beklenenden uzun süre güncellenmiyorsa ADMIN_EMAIL'e uyarı
gönderir. v2.0.6.x itibarıyla kaynak ayrımı:

- BIST / DOVIZ / KRIPTO / MADEN tazeliği Supabase intraday_scores
  tablosundaki updated_at'ten izlenir (eşik 1 saat; BIST yalnızca seans
  içi kontrol edilir, 11:00 öncesi açılış toleransı vardır).

- TEFAS, CSV imzasından izlenir (eşik 30 saat — günde 1 NAV).

Supabase bağlantısı 10 sn / sorgu 15 sn zaman sınırlıdır: Supabase
arızasında iş askıda kalıp GitHub'dan "cancelled" maili üretmek yerine
hızla kendi "ulaşılamadı" uyarısını üretir. Koşu sonunda
health_state.json repoya commit edilir.

## 3.5 Halka Arz Kalıcı Katmanı (ipo_valuations) — v2.0.6.4

Zorla Yenile/worker'ın çıkardığı Arz Fiyatı/İskonto/Graham/Çarpan
değerleri Supabase ipo_valuations tablosuna UPSERT edilir ve okumada
yerel null alanların üzerine bindirilir. Kurallar: null asla dolu
değeri ezmez (SQL COALESCE + alan bazlı merge); Supabase erişilemezse
davranış eskisiyle aynıdır (fail-soft). Bu katman, Streamlit Cloud
yeniden başlatmalarında değerlerin kaybolması sorununu kapattı (gece
worker'ının Actions ortamında PDF çıkarımı başarısız olduğundan repo
cache'i null kalıyordu). Şema: ipo_valuations.sql.

## 3.6 Beklenti Modu / Haber İzleme (haber_izleme.py) — v2.0.7.154+

GitHub Actions üzerinde 10 dakikada bir çalışır:

1.  5 RSS haber kaynağını (Türkiye + küresel) okur, her haberi
    `haber_akisi` tablosuna yazar (eşleşsin/eşleşmesin — sistemin
    "sakin" olduğu bilgisi de değerlidir).

2.  Önceden tanımlı kalıplara (jeopolitik, petrol, Fed, kredi notu,
    TCMB kredibilite, kripto olay, PBoC teşvik vb.) ön-filtre ile
    eşleşen haberleri bulur.

3.  Eşleşen her haberi AI ile (önce Gemini, o başarısız olursa Groq
    `llama-3.1-8b-instant`) doğrular — günlük bir AI çağrı bütçesi
    vardır, dolarsa doğrulama o gün için durur.

4.  AI onayladığı her haberi `otomatik_tespit_ekle()` ile
    `beklenti_otomatik_tespit` tablosuna "bekliyor" durumunda ekler
    (varsayılan 48 saat geçerlilik).

`get_bekleyen_tespitler()` (db.py), kullanıcıya pop-up olarak
GÖSTERİLECEK adayları şu üç şartla filtreler: şiddet=Yüksek + son 24
saatte farklı bir kaynaktan teyit + kalıbın istatistiksel dayanağı
olması (Abonelik > Kalıp Yönetimi'nden, yalnız yönetici ayarlar).

**v2.0.7.471 (22 Aralık 2026) — Kalıp Yönetimi Abonelik sayfasında,
puanlar kişiye özel:** Bölüm Admin Paneli'nden Abonelik sayfasına
taşındı (`kalip_yonetimi.py`) ve tüm abonelere açıldı.

- **Kişisel** (`kullanici_kalip_ayar` tablosu): kategori puanları ve
  "Bu kalıp benim için açık" ayarı. Kaydı olmayan abone
  `haber_kalip_etki` tablosundaki başlangıç puanlarını kullanır.

- **Ortak, yalnız yönetici:** anahtar kelimeler, haber taramasını
  durdurma, istatistiksel dayanak işareti, kalıp ekleme/silme ve
  "Başlangıç puanı olarak kaydet".

**v2.0.7.287 (10 Eylül 2026) — iki yeni davranış:**

- **24 saatlik red soğuma süresi:** Kullanıcı bir `kalip_key`'i
  reddettiyse, o kalıbın YENİ bir haber makalesiyle gelen versiyonu
  (farklı `tespit_id` olsa bile) 24 saat boyunca tekrar
  gösterilmez — SQL sorgusuna `kalip_key` bazlı ikinci bir
  `NOT EXISTS` koşulu eklendi.

- **Aynı olay için tek pop-up:** Onaylanan (çoklu kaynak teyidi geçen)
  tespitler artık `kalip_key`'e göre gruplanıp SADECE en yüksek
  şiddetli/en yeni olanı temsilci olarak gösteriliyor — diğer
  kaynakların bilgisi kaybolmuyor, temsilcinin teyit listesine
  ekleniyor.

**v2.0.7.286 — toplu yazma optimizasyonu:** "Tümünü Onayla"/"Tümünü
Reddet" düğmeleri eskiden her tespit için AYRI bir Supabase bağlantısı
açıyordu (N+1 sorunu, onlarca bekleyen tespitte gözle görülür yavaşlık
yaratıyordu). `tespit_karar_toplu()` (db.py) artık TEK bir çok-satırlı
INSERT ifadesiyle tüm kararları bir arada yazıyor.

<table>
<colgroup>
<col style="width: 100%" />
</colgroup>
<tbody>
<tr class="odd">
<td style="background-color:#eaf2fb;border-left:5px solid #1b6ef3;padding:14px 16px;border-radius:4px;"><p><strong>ⓘ Kişiye Özel Skor Etkisi</strong></p>
<p>Bir tespitin onaylanması SADECE o kullanıcının Optima Skorunu
etkiler (kullanici_tespit_karari tablosu, kullanici_id bazlı) - aynı
haberi başka bir abone görüp FARKLI bir karar verebilir. Aynı kalıba
ait birden fazla onaylı tespit varsa puan İKİ KEZ eklenmez (bkz. app.py
"_beklenti_ayarlar" mantığı - en yüksek şiddet kazanır, kalıp tek kez
sayılır).</p></td>
</tr>
</tbody>
</table>

# 4. GitHub ve Deployment

## 4.1 GitHub Repo

github.com/cbguler/trendsurf-optima — kamuya açık (public) repo. Git
geçmişi, sızan GCP servis hesabı bilgilerini temizlemek için
filter-branch ile yeniden yazılmıştır.

## 4.2 Streamlit Cloud

Uygulama URL'si, share.streamlit.io panelinden özelleştirilebilir alt
alan adı ile yayınlanır (örn. https://trendsurfoptima.streamlit.app).
Panel özelliği: Settings → General → App URL.

## 4.3 Streamlit Cloud Secrets

- ADMIN_EMAIL, ADMIN_PASS, ADMIN_NAME — admin otomatik seed

- SUPABASE_DB_URL — pooler connection string (port 6543)

- \[email\] altında: smtp_user, smtp_pass, smtp_host, smtp_port

- TCMB_KEY — TCMB EVDS API anahtarı

GitHub Actions Secrets (repo → Settings → Secrets and variables):

- SUPABASE_DB_URL, SMTP_USER / SMTP_PASS / SMTP_HOST / SMTP_PORT,
  ADMIN_EMAIL — worker/radar/sağlık kontrolü/e-posta işleri için

- GH_TOKEN (PAT) — cron-job.org'un workflow_dispatch tetiklemesi ve
  Actions içi commit/push için. Temmuz 2026'da yenilendi (eskisi sohbet
  kaydına sızdığı için iptal edildi) — sızıntı şüphesinde derhal iptal
  edip yenisini hem GitHub hem cron-job.org tarafında güncelleyin.

- RADAR_ESIK / RADAR_SICRAMA / RADAR_SICRAMA_TABAN — bkz. 3.2

## 4.4 Zamanlanmış Görevler (Scheduler)

GitHub Actions'ın kendi cron zamanlayıcısı, sık aralıklarla (15 dk altı)
tetiklemelerde güvenilir çalışmadığından, harici bir zamanlayıcı
(cron-job.org) benimsenmiştir. Bu servis, ilgili GitHub Actions
workflow'unu dışarıdan tetikler (workflow_dispatch), böylece GitHub'ın
kendi cron throttling'i aşılır.

| **Workflow**                | **Görev**                           | **Sıklık**                                     |
|-----------------------------|-------------------------------------|------------------------------------------------|
| send_email.yml              | Günlük portföy raporu               | Kullanıcı ayarına göre, saatte 4 kontrol slotu |
| peak_check.yml              | Kâr realizasyonu kontrolü           | Her 15 dakika (cron-job.org tetikli)           |
| update_data.yml / worker.py | Evren verisi + Halka Arz PDF işleme | Gece TRT 02:00/03:00 (yedekli çift cron)       |
| firsat_radari.yml           | Fırsat Radarı taraması + keep-alive | ~15 dk cron-job.org; yedek GitHub cron 20 dk   |
| update_tefas_evening.yml    | TEFAS akşam NAV güncellemesi        | TRT 20:00 (yedek 20:30) GitHub cron            |
| health_check.yml            | Veri akışı sağlık kontrolü          | Her 30 dakika (GitHub cron)                    |
| deneme_sinyal.yml           | Deneme portföyünün 3 aylık listesi  | Ocak/Nisan/Temmuz/Ekim'in 1'i ve 2'si (GitHub cron) |

**Deneme Portföyleri (v2.0.7.477):** Gerçek para olmadan üç kural (Trend-Risk Yüksek, "Ucuz + Yükselişte + Az Oynak" ve "Üçü Eşit": TMG, TTA, para piyasası) ayrı ayrı 30.000 TL'yle ileriye dönük izlenir. "Üçü Eşit" yılda bir kez, ilk işlem gününde eşitlenir. Sayfa yalnız yöneticiye görünür. Günlük hesap, gece çalışan update_data.yml'in son adımıdır; kurallar deneme sürerken değiştirilmez.

## 4.5 Güvenlik Notları

- Supabase Row Level Security (RLS) aktif — her kullanıcı yalnızca kendi
  verisine erişir.

- Sızan GCP servis hesabı bilgileri git geçmişinden filter-branch +
  force-push ile temizlendi.

- .gitignore: venv, cache, secrets, \*.json, live_data.zip, debug/gecici
  dosyalar (golda\_\*.py, \*\_YEDEK.json vb.)

## 4.6 Git Çakışma Çözümü

- Push reddedilirse: git fetch origin → git pull origin main (merge)
  veya gerekiyorsa git reset --hard origin/main

- Her zaman değişikliğe başlamadan önce git pull origin main ile en
  güncel hali çekin.

- Tek dosya politikası: app.py — asla app_v15/v16 gibi kopya dosyalar
  oluşturulmaz.

# 5. Kullanıcı Yönetimi

## 5.1 Kullanıcı Plan Tipleri

| **Tip** | **Açıklama**                         |
|---------|--------------------------------------|
| free    | Sınırlı erişim — temel listeleme     |
| pro     | Tüm sayfalar, e-posta raporu         |
| premium | Pro + kâr realizasyonu uyarı sistemi |
| admin   | Sistem yöneticisi, tüm yetkiler      |

## 5.2 Yeni Abone Onaylama

1.  Admin Paneli → Bekleyen Kullanıcılar bölümüne gidin.

2.  Yeni kaydın e-posta/ad bilgisini kontrol edin.

3.  "Onayla" butonuna basın — is_active = TRUE olur, kullanıcı giriş
    yapabilir.

## 5.3 Supabase Tabloları (Özet)

| **Tablo**       | **İçerik**                                                            |
|-----------------|-----------------------------------------------------------------------|
| users           | Kullanıcı kayıtları (email, password_hash, plan, is_active, is_admin) |
| sessions        | Beni Hatırla session token'ları (90 gün)                              |
| portfolio       | Pozisyonlar (her satır bir varlık)                                    |
| password_resets | Şifre sıfırlama tokenları (24 saat geçerli)                           |
| email_settings  | Günlük rapor saatleri                                                 |
| alert_settings  | Kâr realizasyonu uyarı tercihleri                                     |
| peak_tracker    | Peak (tepe fiyat) takibi — composite key (user_id, ticker)            |
| intraday_scores | Fırsat Radarı gün içi skorları (kategori bazlı updated_at ile)        |
| radar_alerts    | Radar alarm günlük dedupe kaydı (ON CONFLICT)                         |
| ipo_valuations  | Halka Arz değerleme kalıcı katmanı (v2.0.6.4, null dolu değeri ezmez) |
| deneme_*        | Deneme portföyleri: durum, günlük değer, işlemler, 3 aylık liste      |

<table>
<colgroup>
<col style="width: 100%" />
</colgroup>
<tbody>
<tr class="odd">
<td style="background-color:#eaf2fb;border-left:5px solid #1b6ef3;padding:14px 16px;border-radius:4px;"><p><strong>ⓘ Migrasyon Notu</strong></p>
<p>v1.9.6 öncesi SQLite kullanılıyordu; tüm veri artık Supabase
PostgreSQL'e (Frankfurt eu-central-1, port 6543 pooler)
taşınmıştır.</p></td>
</tr>
</tbody>
</table>

# 6. E-posta Sistemi

## 6.1 Günlük Rapor Sistemi

- emailer.py — Streamlit'ten manuel "Şimdi Gönder"

- emailer_standalone.py — GitHub Actions cron'undan otomatik, saatte 4
  kontrol slotu

- email_send_log tablosu — atomik INSERT ON CONFLICT ile mükerrer
  gönderim koruması

## 6.2 Kâr Realizasyonu Uyarı Maili

- peak_alert_emailer.py — HTML mail formatı + SMTP gönderim

- Her kullanıcının uyarısı yalnızca kendi e-posta adresine gider

- mark_alert_sent — mail gönderildikten sonra peak_tracker'da flag set
  edilir

## 6.3 Gmail App Password Yenileme

1.  myaccount.google.com/apppasswords adresine gidin.

2.  Yeni App Password oluşturun.

3.  Streamlit Cloud Secrets → smtp_pass güncelleyin.

4.  GitHub Actions Secrets → SMTP_PASS güncelleyin (her iki yer de).

# 7. Sık Karşılaşılan Sorunlar

| **Sorun**                           | **Sebep**                                                                  | **Çözüm**                                                               |
|-------------------------------------|----------------------------------------------------------------------------|-------------------------------------------------------------------------|
| BIST hisseleri eksik geliyor        | GitHub Actions yfinance rate limit                                         | worker.py'nin gece işleyişini kontrol edin, gerekirse manuel tetikleyin |
| Altın fiyatı yanlış                 | yfinance ons/gram karışıklığı                                              | Bigpara birincil kaynak — otomatik düzelmeli                            |
| Türkçe karakter bozuk               | KAP API encoding                                                           | fix_encoding (latin-1 → UTF-8) çözümü                                   |
| E-posta gitmiyor                    | SMTP Secrets eksik/yanlış                                                  | Streamlit + GitHub Actions Secrets kontrol                              |
| Login beni unutuyor                 | v2.0.7.7 öncesi: `st.context.cookies` bu Streamlit Cloud kurulumunda HİÇBİR ZAMAN çerezi görmüyordu (kanıtlandı — giriş sonrası bile boş dönüyordu); ayrıca JS/URL-yönlendirme denemeleri sandboxed iframe navigasyon kısıtına takıldı (DevTools: "frame is sandboxed, disallowed from navigating its ancestors") | v2.0.7.8'de KESİN çözüldü — JS/çerez tamamen terk edildi, token doğrudan Python'dan `st.query_params` ile taşınıyor (sandbox'ı bypass eder). Bilinen ödün: token bir süre URL'de görünür kalır |
| Database connection error           | Supabase pooler 6543 yanlış                                                | SUPABASE_DB_URL kontrol                                                 |
| Halka Arz Graham/Çarpan boş         | OCR kalitesi düşük rapor                                                   | Beklenen/güvenli davranış — manuel düzeltme yapılmaz                    |
| Peak check çalışmıyor               | cron-job.org tetiklemesi kesilmiş olabilir                                 | cron-job.org panelinden job durumunu kontrol edin                       |
| Ana Sayfa tablosu mobilde dağılıyor | st.columns() ~640px altında dikey istifleniyor (Streamlit platform kısıtı) | st.dataframe (clickable_table) formatı kullanılır, mobilde dağılmaz     |
| Radar alarmı hiç gelmiyor           | cron-job.org tetiklemesi kesik / Actions hatalı / eşikler yüksek           | cron-job.org paneli → Actions koşuları → radar_alerts tablosu sırasıyla |
| Halka Arz değerleri yeniden başlatınca kayboluyordu | Yerel cache Streamlit Cloud yeniden başlatmasında sıfırlanıyordu | v2.0.6.4'te çözüldü — ipo_valuations kalıcı katmanı (bkz. 3.5)          |
| BNB/CLINK/ICP fiyatı gelmiyor       | BtcTurk 400 hatası (kalıcı görünüyor)                                      | Açık madde — kaynak/kod eşlemesi incelenecek; fiyatsız varlık skoru 0   |
| Uygulama "Oh no" + Segmentation fault | Sürümü sabitlenmemiş bir bağımlılığın bozuk yeni sürümü (örn. 10 Tem 2026: pyarrow 25.0.0, st.dataframe'de segfault) | Stabil ve çöken deploy loglarının paket listelerini karşılaştır; değişen paketi requirements.txt'te eski sürüme sabitle. Kod revert'i işe yaramıyorsa suçlu bağımlılıktır |
| `components.v1.html` içinden JS ile sayfa yönlendirme/URL değiştirme çalışmıyor | Streamlit'in bu iframe'e uyguladığı sabit sandbox, üst çerçeveyi (parent) navigasyon iznini içermiyor (allow-top-navigation yok) — DevTools'ta "frame is sandboxed, disallowed from navigating its ancestors" hatası | Navigasyon gerektiren HİÇBİR JS çözümü kullanılamaz (cerez okuma/yazma JS ile hâlâ mümkün, sadece navigasyon engelli); kalıcılık/URL güncelleme gereken durumlarda doğrudan Python'dan `st.query_params` kullan (bkz. v2.0.7.8, Beni Hatırla) |

## 7.1 Manuel CSV Güncelleme

Eğer worker.py'nin yerel çıktısını manuel push etmek gerekirse:

- cd C:/Users/bahri/Desktop/TrendSurf_Optima

- python worker.py

- git add -f optimized_universe.csv

- git commit -m "veri guncelleme" && git push origin main

# 8. Versiyon Geçmişi (Özet)

### Kasım–Aralık 2026 (v2.0.7.440 – v2.0.7.464) — Geri Testler, Tek SAT Sinyali, Trend Kuralları

Tam kayıt ve gerekçeler PROJE_NOTLARI.md'de; aşağıdaki maddeler özettir.

- **v2.0.7.440 — Düşüş trendi kuralı:** fiyatı 60 günlük ortalamanın
  altında ve 3 aylık getirisi kendi grubunun (kategori; TEFAS'ta fon
  türü, en az 5 üye) ortancasından kötü olan varlık optimizasyon
  tablosuna alınmaz. Göstergeler CSV'de: `SMA60_Alti`, `Ret3M`,
  `Hacim_Dusuyor` (yalnız kayıt).
- **v2.0.7.441 — Kategori içi volatilite:** volatilite puanı sabit
  bantlar yerine grubun çeyreklerine göre (15/10/5/0). Eşikler
  CSV'den `scoring.vol_esikleri` ile okunur; worker son geçişte skorları
  bu eşiklerle yeniden yazar.
- **v2.0.7.442 — Fon para akışı:** TEFAS pay sayısının 20 günlük
  değişimi; giriş +5, çıkış -5, ±%2 nötr. CSV kolonları
  `Pay_Degisim_20G`, `Net_Akis_20G`, `Yatirimci_Degisim_20G`,
  `Fon_Akis`; TEFAS `Optima_Skor` artık CSV'ye yazılıyor. Fon
  grafiklerinde net para akışı paneli (pytefas, son ~3 ay).
- **v2.0.7.443 — Portföyüm sayı biçimi:** `bicim.py` (miktar 2-8
  ondalık; fiyat büyüklüğe göre 2/4/6 ondalık), Alış/Güncel sütunları
  92 piksel.
- **v2.0.7.444 — Tek SAT sinyali:** fiyat < 0,98 × 20 günlük ortalama
  ise SAT (skordan önce, tedbir etiketinden sonra); KADEMELİ SAT ve
  NET SAT kaldırıldı. CSV kolonu `MA20_Oran` (worker
  `TREND_KOLONLARI`, TEFAS'ta `tefas_client`). SAT olan varlık
  optimizasyon havuzuna alınmaz (`sat_elenen`).
- **Geri testler (Rapor 1 ve 2, Docs):** üç dönem (Ocak–Haziran 2025,
  Ocak–Haziran 2026, Haziran–Ağustos 2026), 30.000 TL, her işlem günü
  karar. Seçilen yöntem: Orta risk + Trend-Risk (fiyat 60 günlük
  ortalamanın üstünde ve 3 aylık getiri pozitif; kategori içinde 3
  aylık getiri / volatilite sıralaması) + 20 günlük ortalamanın %2 altı
  SAT. Sonuç: +%60,51 / +%61,58 / +%29,40 (ENAG %29,71 / %25,96 /
  %7,42), en kötü düşüş -%14. Bugünkü skor yöntemi aynı dönemlerde
  +%0,19 (tek seferlik XCN kazancı hariç) / +%38,65 / +%18,10. Dış
  etken (VIX/Brent) alım filtresi getiriyi artırmadı; yalnız bilgi
  olarak gösterilecek.
- **v2.0.7.445 — Trend-Risk varsayılan strateji:** `portfoy_optimizasyon`
  `strateji="trend_risk"` (`VARSAYILAN_STRATEJI`). Uygunluk
  `SMA60_Alti == False` ve `Ret3M > 0`, SAT değil, `TR_HARIC_KRIPTO`
  (stabil coin / altın tokeni) hariç; kategori içi `Ret3M / Vol` sırası;
  `yer_sayilari` (en büyük artık); eşit pay; dolmayan yer en iyi para
  piyasası fonu. "kuresel" stratejisinde de yer sayısı risk ağırlığını
  izler. Veritabanı: `users.portfoy_dagilim_stratejisi` varsayılanı
  `trend_risk`; init_db bir kez tüm `kuresel` kayıtlarını `trend_risk`e
  geçirir (işaret: `uygulama_anahtar.goc_v2_0_7_445_trend_risk`),
  `kategori_guvenceli` seçenlere dokunmaz. Madenlerin kendi TL arşivi
  10 Ekim 2026'da başladığı için 60 gün / 90 gün dolana kadar maden yeri
  para piyasası fonuna gider.
- **v2.0.7.446 — Portföy birimi elle giriş:** `bicim.py`
  (`BIRIMLER`, `ELLE_GIR`, `birim_temizle`, `birim_secenekleri`,
  `doviz_birimi`); app.py `_birim_sec` hem ekleme hem düzeltme formunda.
  Kayıtlı birim listede yoksa korunur (eskiden düzeltme formu "Adet"e
  çeviriyordu); döviz varsayılanı kurun para birimi. Veritabanı
  değişikliği yok (`portfolio.unit_type` serbest metin).
- **v2.0.7.447 — Acil düzeltme:** 445'teki tek seferlik strateji geçişi
  init_db'de ham psycopg2 imlecine `?` yer tutucusuyla yazılmıştı; hata
  işlemi bozdu, uygulama açılmadı (InFailedSqlTransaction). `%s` +
  SAVEPOINT ile düzeltildi. Kural: init_db'de `c` ham psycopg2 imlecidir;
  hata verebilecek komut SAVEPOINT içinde olmalı.
- **v2.0.7.448 — Sinyal Trend-Risk'ten:** `scoring.get_signal(score, rsi,
  trend, ma20_oran, trend_uygun)` → SAT (`sat_mi`) / AL
  (`trend_risk_uygun_mu`: `SMA60_Alti` False, `Ret3M` > 0, kriptoda
  `TR_HARIC_KRIPTO` hariç) / TUT. Satırdan:
  `uyari_katmani.satir_trend_uygun`. Optima skoru etiketi belirlemez;
  GÜÇLÜ AL / KADEMELİ AL kaldırıldı (`_AL_ETIKETLERI` geriye uyum için
  ikisini de tanır). Uygunluk kuralı tek yerde (scoring); bütçe
  optimizasyonu da onu çağırır.
- **v2.0.7.449 — Fon para akışı paneli:** `candle_fig` `has_akis`
  dalında çubuk yüksekliği `abs(Net_Akis)`, renk mavi (#3b7dd8) giriş /
  lacivert (#1b2a4a) çıkış (hacim paletiyle aynı); işaretli tutar
  hover'da. Eksen 0'dan başlar, başlık "Para akışı (TL)".
- **v2.0.7.450 — Kapalı fon açılış tespiti:** SPK'ya göre (6 Kasım 2026)
  kapatılan fonların açılışına portföy şirketi karar verir ve bu SPK
  bülteninde yayımlanmaz. `fon_acilis.py`: akşam TEFAS güncellemesi her
  fon için son 5 işlem gününün hareketini CSV'ye yazar
  (`Pay_Hareket_5G`, `Pay_Artis_5G`); "İŞLEME KAPALI" kuralı olan bir fonda
  en az 2 gün değişim ve en az bir artış (yeni para) varsa onay kuyruğuna
  `TEFAS_AKIS` kaynaklı KALDIRMA / KISMI_KALDIRMA önerisi yazılır
  (`update_tefas_evening.py`). Onay penceresi kaynak türüne göre "TEFAS
  işlem verisi" başlığı ve "Fonun TEFAS sayfasını aç" düğmesi gösterir.
  Tasfiyedeki fon yalnız azaldığı için öneri üretmez. Hiçbir şey onaysız
  uygulanmaz.
- **v2.0.7.464 — Portföy tablosu Trend-Risk:** sütunlar "Optima" ve "Trend-Risk"
  (`trend_risk_puanlari`, kategori başına önbellek), Sinyal ortalı; toplam satırı
  ızgarası 12 sütun ve Alış/Güncel 92 px (986 px ham). Getiri grafiği notu hesabın
  başlangıcını belirleyen kaydı yazar.
- **v2.0.7.462 — Hesap düzeyinde zaman ağırlıklı getiri:** yeni
  `hesap_getirisi.py` (`lotlar`, `baslangic_tarihi`, `zaman_agirlikli_getiri`;
  Streamlit/DB yok). `_kiyaslama_gunluk_serileri(portfolio, satislar, sermaye)`
  'Portföyünüz' serisini bununla üretir; `_kiyaslama_ticker_serileri_cek`
  `ek_varliklar` (satılmış varlıklar) ve `baslangic_zorla` (hesabın ilk alışı)
  alır; pozisyon bazlı grafik eski çağrıyla değişmedi. Sermaye metriği
  'Toplam Kâr/Zarar (net sermayeye göre)'; komisyon/vergi sıfırken '-0,00' yok.
- **v2.0.7.460 — Kullanılabilir nakit ve valör:** `portfolio_ledger`:
  `satis_valor_gun` (BIST 2, TEFAS `fon_satis_valor.csv`, diğerleri 0),
  `valor_tarihi` (Pzt-Cum), `valorde_bekleyen_satislar`, `alim_nakit_kontrolu`;
  `get_cash_balance` yeni anahtarlar `valorde_bekleyen`, `kullanilabilir_nakit`
  (nakit formülü değişmedi). Sermaye bölümü: Kullanılabilir Nakit metriği,
  bekleyen satış listesi, negatif nakitte tek tıkla para yatırma kaydı.
  Yeni Pozisyon: nakit yetmezse onay adımı (`pf_bekleyen_alim`). DB değişmedi.
- **v2.0.7.459 — Optima Skoru'nun rolü (Bahri'nin kararı, 5 Aralık 2026):**
  Optima Skoru "genel durum ve uyarı" skoru; Trend-Risk'te seçimi ve
  sinyali belirlemez (geri test: Optima'yı ilk elek yapmak tutarlı
  iyileştirme vermedi). Kod davranışı değişmedi; abone el kitabı 1, 3
  ve 3.5 ile Ana Sayfa açıklamaları buna göre yeniden yazıldı. 3.5'teki
  formül koddan doğrulandı (eski metin RSI<30'a yüksek puan, haftalık
  getiri ve beta diyordu - üçü de yanlıştı).
- **v2.0.7.457 — Kıyaslama bazı düzeltildi:** `KIYAS_BAZ_TAMPON_GUN` (10),
  `_kiyas_periyodu` (gün farkı + tampon), `_kiyas_seri_hizala` (ffill,
  bfill yalnız son çare). BIST 100 `start = ilk alış − 10 gün`. Eskiden
  ilk alış tatildeyse ya da periyot kısa kalınca baz SONRAKİ kapanışa
  kayıyordu (29 Ekim: BIST 100 +%1,20 göründü, gerçek −%2,48).
- **v2.0.7.470 — Karşılaştırma başlangıcı + altın dekont düzeltmesi:**
  `app.KIYAS_EN_ERKEN_TARIH` (2026-04-01, kaynaklı kıyas verisinin başı;
  yeni kaynaklı veri eklenirse önce geri çekilir). `hesap_getirisi.kiyas_baslangici`
  = max(ilk alış, en erken tarih); `baslangicta_elde` açılış pozisyonlarını
  listeler (grafik notu). Fiyat hizalaması birleşik indekste ffill (hafta
  sonu başlangıcında önceki kapanış). `altin_dekont_duzeltme.py`: ING
  dekontlarından ilk giren ilk çıkar ile 10 satış satırı, tek seferlik,
  idempotent, varsayılan kuru çalışma, yedek JSON (Actions artifact
  `portfolio-sales-yedek`); portfolio_sales id 4 ve 5 silindi, notu
  `DEKONT-V470` ile başlayan 10 satır eklendi. Geri almak için yedekten
  bu satırlar silinip eski ikisi yeniden eklenir.
- **v2.0.7.469 — Pozisyon aylık + tahvil geçmişi:** `_render_pozisyon_karsilastirma`
  ana grafikle aynı `_aylik_degisim_tablosu(..., sira=[ticker..., "ENAG Enflasyon"])`
  ve `_kiyas_aylik_ciz(..., aciklama=...)` kullanır; fiyatlar
  `_kiyaslama_ticker_serileri_cek(portfolio, baslangic_zorla=<ilk alış ayından
  önceki ay sonu>, ham=True)`. `faiz_arsiv.TAHVIL2Y_GECMIS` (20 günlük kapanış,
  Gedik DİBS bültenleri) `gecmis_tamamla()` ile yalnız arşivin ilk tahvil
  kaydından önceki, kayıtsız günlere yazılır; 6 Aralık'ta kap_risk_tarama
  işi branch'ten bir kez çalıştırılarak yazıldı (20 kayıt). Mevduat geçmişi yok.
- **v2.0.7.468 — Aylık değişim grafiği:** `_aylik_degisim_tablosu` (builder
  sonunda `"__aylik"`): kapanış tabanlı araçlar ham kapanıştan
  (`_ham_kapanis`, başlangıç ayından önceki ay sonu dahil) ay sonu / önceki ay
  sonuna kadarki son kapanış; ENAG kayıtlı aylık oran; Portföyünüz TWR
  serisinden bileşik oran; faizler basit birikim farkı (yıllık × gün/365).
  Faiz arşivi ilk kaydından önceki aylar `varsayim` ile işaretli.
  `_kiyas_aylik_ciz` çizgi + tablo çizer; kümülatif grafik yalnız aylık tablo
  hesaplanamazsa yedek. Test: test_kiyas_kendi_fiyat.py.
- **v2.0.7.467 — Tek grafiğe dönüş + tahvil ayıklayıcı:** v466'nın küçük
  grafikleri kaldırıldı (Bahri istemedi); `"__seviye"` yalnız hover için
  kullanılır (`_kiyas_hover_metni`). `faiz_arsiv.tahvil2y_ayikla` doviz.com'un
  yeni satırını (`<tr data-name="Türkiye 2 Yıllık Tahvil Faizi">`, değer
  3 ondalıklı) tanır; eski etiket "TR 2 Yıllık" ~10.11.2026'da değişmiş,
  tahvil o tarihten beri yazılmamıştı. `faiz_arsiv.py` artık son yazımı
  `BAYAT_GUN` (3) günden eski seri için `::error::` basar ve 1 ile çıkar
  (adım continue-on-error, iş durmaz). Grafik notu son kaydı eski seriyi
  "SON KAYIT" diye yazar. 10.11-06.12 arası tahvil boşluğunun ölçülmüş
  geçmişi yok, son oran sabit taşınır.
- **v2.0.7.466 — Kıyaslama "kendi fiyatları":** `_kiyaslama_gunluk_serileri`
  yüzde serilerine ek olarak `"__seviye"` döndürür ({ad: seri, birim,
  ondalık, not}): Portföyünüz = `hesap_getirisi` "deger" (nakit + lot ×
  kapanış), BIST 100 puan, Altın/Dolar kapanış, ENAG endeksi (ilk gün
  100), faizler `_faiz_seviye_serisi` (yıllık oran, ilk kayıttan önce
  NaN). `_kiyas_kendi_fiyatlari_ciz` 2 sütunlu küçük grafikler çizer;
  yüzde grafiği "Aynı eksende yüzde değişim" açılır bölümüne taşındı.
  Test: test_kiyas_kendi_fiyat.py.
- **v2.0.7.465 — ENAG Nisan-Temmuz 2026 dolgusu:** `enag_izleme.DOGRULANMIS_GECMIS`
  (2026-04 5,07 / 05 2,16 / 06 1,94 / 07 3,07, her biri birden çok haber
  kaynağıyla doğrulandı) `gecmisi_tamamla()` ile yalnız kayıtta OLMAYAN
  aylara yazılır, kayıtlı ayın üzerine yazmaz. 5 Aralık'ta işin bir kez
  çalıştırılmasıyla veritabanına yazıldı (log: 4 ay "GECMIS KAYDEDILDI").
  Hesabın başlangıcı 01.04.2026 olduğu için ENAG çizgisi artık hesapla aynı
  günden başlar. Mevduat ve tahvilin 11.10.2026 öncesi için ölçülmüş geçmişi
  yok (ilk kayıtlı oran sabit varsayılır, grafik notunda yazar); repo EVDS
  günlük geçmişiyle gerçektir.
- **v2.0.7.456 — ENAG günlük bileşik dağıtım:** `_enflasyon_gunluk_seri`
  basamak yerine her takvim gününe (1+oran)^(1/ay gün sayısı) çarpanı
  uygular; başlangıç ayı kısmi sayılır (eski yöntem başlangıç ayını tam
  sayıyordu: 29 Ekim başlangıçta %4,47, doğrusu %2,00). Ay sonu değerleri
  ENAG ile aynı; açıklanmamış ay %0 (düz).
- **v2.0.7.455 — ENAG başlangıcı Ağustos 2026:** `_enflasyon_gunluk_seri`
  kayıtlı ilk aydan önceki ayları %0 "eksik ay" saymaz; seri ilk ayın
  1'inde %0'dan başlar, öncesi NaN. Portföy daha eski başlıyorsa kıyas
  metni puan farkı vermez. Eksik ay uyarısı artık eksik yoksa temizlenir.
  Kayıtlı oranlar (kaynaklarla doğrulandı): 2026-08 2,24 / 09 2,10 /
  10 2,68 / 11 1,74.
- **v2.0.7.454 — Maden göstergeleri canlidoviz'den:** worker 8 maden
  (`maden_arsiv.CANLIDOVIZ_KODLARI`) için `gosterge_serisi`: canlidoviz 1
  yıllık TL geçmişi arşivden uzunsa o, değilse arşiv (birleştirme yok);
  RSI/1A/Vol + SMA60_Alti/Ret3M/MA20_Oran bu seriden. 5 sikke artık CSV'de
  (fiyat: arşivin bu geceki Truncgil TL fiyatı). `live_data.extend_maden_universe`
  bilinmeyen getirileri 0,0 yerine NaN yazar. Log: "[maden] gosterge kaynagi".
- **v2.0.7.453 — Grafik tekerleği, sütun sırası, ENAG denetimi:** mum
  grafikte tekerlek açılışta KAPALI (`tekerlekYakinlastirmaAktif = false`),
  tıklayınca yakınlaştırma açılır; mod etiketlerindeki emojiler kaldırıldı.
  Ana tablo: Kategori, Ticker, Optima Skoru, Trend-Risk Puanı, Sinyal, 3A,
  1A, Emir Fiyatı, Birim, Tutar (diğer stratejilerde Trend-Risk Puanı yok,
  RSI yerine 3A; `portfoy_optimizasyon` kuresel satırlarına `ret3m`).
  Kategori tabloları aynı sırada; `clickable_table` Sinyal'i ortalar.
  `enag_izleme.py` her çalıştırmada kayıtlı oranları loga yazar.
- **v2.0.7.452 — Acil kurulum düzeltmesi:** PyPI `tradingview-screener`'ı
  sunmayı bıraktı (3 Aralık 2026); borsapy açılışta onu import ettiği için
  Streamlit Cloud kurulumu çöktü. Uygulama TradingView taramasını
  kullanmadığından repodaki yer tutucu wheel
  (`vendor/tradingview_screener-3.0.0+tso-py3-none-any.whl`, kaynağı
  `vendor/tradingview_screener_stub/`) requirements.txt'de ve borsapy
  kuran 4 iş akışında borsapy'den önce kurulur. Gerçek paket dönerse bu
  satırlar kaldırılabilir.
- **v2.0.7.451 — Kategori sayfaları Trend-Risk sırasında:**
  `portfoy_optimizasyon._trend_risk_havuzu` (ön süzgeç + SAT süzgeci +
  uygunluk + puan) Ana Sayfa ile kategori sayfalarının ortak fonksiyonu;
  kategori sayfası `trend_risk_puanlari(df_uni, kategori)` ile
  {Ticker: puan} alır. Sıra: fiyatlı önce; AL, TUT, SAT, diğer
  etiketler; grup içinde puan azalan, puansız olanlar Optima Skoru'na
  göre. Tabloya "Trend-Risk Puanı" ve "3A Getiri %" eklendi. Ana Sayfa'da
  artan bakiye açıklaması Trend-Risk'te gerçek kuralı söylüyor (tablo
  sırası). "YAŞ KESİNTİSİ" metnindeki "Sinyal etiketi bu düşük skora göre
  verilir" cümlesi kaldırıldı (v448'den beri yanlıştı).

### Ağustos–Eylül 2026 (v2.0.7.100 – v2.0.7.292) — Beklenti Modu, Kaynak Çeşitlendirme, İnteraktif Grafikler

**Not:** Bu iki aylık dönemde ONLARCA ayrı oturumda çok sayıda küçük/
orta ölçekli değişiklik yapıldı - burada sadece ANA TEMALAR
özetlenmiştir. Belirli bir değişikliğin tam tarihini/gerekçesini
arıyorsanız PROJE_NOTLARI.md'deki (proje kök dizini) kronolojik, tam
kayıttan arayın - bu dosya YALNIZCA özet niteliğindedir.

- **Beklenti Modu / Otomatik Haber Tespiti (v2.0.7.150–290):**
  haber_izleme.py ile RSS+AI tabanlı otomatik olay tespiti kuruldu -
  çoklu kaynak teyidi, kişiye özel onay/red, 24 saatlik red soğuma
  süresi ve aynı olay için tek pop-up gruplaması ile olgunlaştırıldı
  (bkz. Bölüm 3.6).

- **Optima Skoru Birleştirme:** Beş ayrı formül kopyası (app.py,
  worker.py, firsat_radari.py, live_data.py, temettu_client.py)
  `scoring.py`'de TEK doğru kaynağa indirgendi - TUPRAS gibi
  tutarsızlık örnekleri kalıcı olarak çözüldü.

- **Temettü Verisi KAP'a Taşındı (v2.0.7.229):** temettu_client.py
  yfinance'i tamamen bıraktı, KAP'ın resmi "Kar Payı Dağıtımı"
  bildirimlerinden yapılandırılmış veri okuyor.

- **BIST Kaynak Çeşitlendirme (v2.0.7.290):** v1.7'den beri bekleyen
  ama hiç uygulanmamış "borsapy.Ticker'a geçiş" TODO'su tamamlandı -
  BIST artık Döviz/Maden/Kripto ile TUTARLI şekilde önce borsapy,
  yedek olarak yfinance kullanıyor (bkz. Bölüm 2).

- **İnteraktif Grafik Sistemi (v2.0.7.270–291):** Mum grafikleri artık
  mouse tekerleğiyle 1 hafta–5 yıl arası serbestçe kontrol edilebiliyor,
  Plotly.js CDN'den değil repoya gömülü yerel dosyadan yükleniyor,
  canlı fiyatla eksik/NaN son-gün verisi otomatik tamamlanıyor
  (bkz. Bölüm 1.4).

- **Sidebar/Grafik/UI cilası:** Sidebar hover-collapse (ilk render'da
  açık, sonra daralan), "Grafiği Yorumla" düğmesi, tarih aralığı
  göstergesi gibi çok sayıda küçük UX iyileştirmesi.

- **Veri Sağlığı ve Güvenlik:** GitHub push protection ile API.txt
  sızıntısı temizlendi (git filter-branch), GH_TOKEN fine-grained
  token'a geçirildi, "Tümünü Reddet" gibi toplu işlemler N+1 sorgu
  sorunundan kurtarıldı.

### 11 Temmuz 2026 (v2.0.7.4 – v2.0.7.29) — Beni Hatırla Kesin Çözümü, Portföy/Halka Arz/Temettü İyileştirmeleri

- v2.0.7.29: Ana Sayfa başlığına logo eklendi

- v2.0.7.25–28: Portföyüm tablosuna **K/Z (TL)** sütunu eklendi (Toplam
  ile K/Z % arasına); alt "TOPLAM PORTFÖY DEĞERİ" satırı tablo
  sütunlarıyla hizalanacak şekilde yeniden tasarlandı (etiket ayrı üst
  satırda, rakamlar kendi sütunlarının altında, eşit font boyutu);
  "Optima Skor" sütun genişliği otomatik hesaplamaya bırakıldı (manuel
  sabitleme yatay scroll'a yol açıyordu)

- v2.0.7.21–24: Ana Sayfa'da bütçe kullanım verimliliği — lot
  yuvarlamasından kalan bütçe artığı, en yüksek Optima Skorlu seçili
  varlıklara round-robin dağıtılıyor (Max Varlık Sayısı bozulmuyor).
  "Hedef Tutar" sütunu kaldırıldı (kafa karıştırıyordu), tek sütun:
  "Tutar (₺)". Toplam satırında sıralama değişti: Bütçe Kullanımı önce,
  Toplam Tutar sonra (en sağdaki "Tutar" sütununun devamı gibi)

- v2.0.7.23: **Kritik bug düzeltmesi** — `calc_optimization_income`
  fonksiyonu var olmayan `"Lot / Adet"` sütununa bakıyordu (gerçek adı
  `"Birim"`), bu yüzden BIST temettü geliri hesaplamada HER ZAMAN 0
  çıkıyordu; "Tahmini Yıllık Pasif Gelir" pratikte sadece TEFAS'ın
  spekülatif projeksiyonundan geliyordu. Ayrıca metodoloji tutarlı hale
  getirildi: DÖVİZ ve MADEN de artık TEFAS ile aynı yöntemle (1A getiri
  bileşik yıllıklandırma) hesaplanıyor; sadece BIST/KRIPTO gerçek veri

- v2.0.7.14–15: Halka Arz modülü — işlem görmeye başlamış (BIST'e
  XHARZ ile mezun olmuş) şirketler "Yaklaşan Halka Arzlar" listesinden
  otomatik düşürülüyor. İlk versiyon (v2.0.7.14) genel
  optimized_universe.csv'yi kaynak aldığı için hem stub kayıtlar (fiyatı
  0, "(islem gormuyor)") hem de ticker kod çakışmaları (örn. "TERA" hem
  yeni bir IPO'nun KAP referans kodu hem de alakasız, zaten işlem gören
  bir şirketin gerçek ticker'ı) yüzünden yanlış pozitif riski
  taşıyordu; v2.0.7.15'te kaynak SADECE `bist_universe_dynamic`
  (XHARZ-onaylı mezuniyet) tablosuna değiştirildi

- v2.0.7.16–17: Temettü tablosu sıralama hatası düzeltildi —
  yfinance'in `exDividendDate` alanı geçmişteki en son bilinen tarihi
  döner (yaklaşan değil); önceki saf kronolojik artan sıralama, yıl
  önce geçmiş tarihleri listenin tepesine çıkarıyordu. Artık: gelecek
  tarihler en yakından en uzağa, geçmiş tarihler en yeniden en eskiye,
  tarihsiz kayıtlar en sonda. Yeni "Durum" sütunu (Yaklaşıyor/Geçti
  rozetleri) eklendi

- v2.0.7.10–13: "Yeni Pozisyon Ekle" varlık kutusu artık boş açılıyor
  (placeholder + arama); Portföyüm tablosunda çoklu satır seçimi + toplu
  silme eklendi; Uyarı Ayarları panelinde "Kaydet" ve "Tüm Peak'leri
  Sıfırla" blokları görünür sınırlı kutulara alındı (Şimdi Kontrol Et
  ile karışıyordu)

- v2.0.7.9: Yeni-abonelik bildirim maili mobil uyumlu hale getirildi —
  tek sütun, büyük tıklanabilir "Admin Panelini Aç" butonu
  (`?go=admin` URL parametresi, sadece is_admin=True için otomatik
  panele yönlendirir — fizyoterapi gibi saha durumlarında telefondan
  hızlı onay için)

- v2.0.7.4–8: **Beni Hatırla kesin çözümü.** v2.0.7.2'nin
  `st.context.cookies` yaklaşımı hiç çalışmadı — ekran-içi geçici
  tanılama paneliyle kanıtlandı (giriş sonrası bile "cerez anahtarlari:
  []" dönüyordu). Sonraki deneme (JS ile çerez okuyup URL'e ekleyip
  yönlendirme) de sandboxed iframe'in üst çerçeveyi navigasyon
  kısıtına takıldı (DevTools: "Unsafe attempt to initiate navigation...
  frame is sandboxed"). KESİN ÇÖZÜM: JS/çerez tamamen terk edildi,
  token login anında doğrudan Python'dan `st.query_params["_ta"]`'ya
  yazılıyor (sandbox'ı bypass eder, Streamlit'in kendi ana çerçevesinden
  çalışır); F5'te bu URL ile fresh istek gelir, token okunup
  session_state'e yazılır. **Öğrenilen ders:** `components.v1.html`
  iframe'i navigasyon/üst-çerçeve erişimi gerektiren hiçbir JS'i
  çalıştıramaz (sandbox kısıtı Streamlit'in kendi sabit özelliği,
  değiştirilemez) — bu tür kalıcılık ihtiyaçlarında doğrudan
  `st.query_params` tercih edilmeli

### v2.0.5.x – v2.0.7.x (Temmuz 2026) — Fırsat Radarı ve Kalıcılık Dönemi

- v2.0.7.3: pyarrow==24.0.0 ve websockets==16.0 sabitlendi — 10
  Temmuz'da yayınlanan pyarrow 25.0.0, st.dataframe serileştirmesinde
  Segmentation fault üreterek uygulamayı her etkileşimde çökertti
  (giriş ekranı tablosuz olduğu için açılıyordu). Teşhis, stabil ve
  çöken deploy loglarının paket karşılaştırmasıyla kondu; kod
  değişikliklerinin suçu yoktu

- v2.0.7.2: Beni Hatırla kalıcı oturum — 90 günlük token tso_auth
  çerezine yazılır, açılışta st.context.cookies ile sunucu tarafında
  geri okunur (iframe sandbox'a takılan localStorage denemelerinin
  yerine). Sayfa yenileme ve push sonrası redeploy artık oturumu
  düşürmez; çıkışta çerez temizlenir

- v2.0.7.1: Skorun hacim trendi bileşeninde bugünün kısmi çubuğu
  dışlandı — sabah/gün içi yapay sıçrama alarmları giderildi (bkz. 3.1)

- Fırsat Radarı (firsat_radari.py): BIST 772 seans içi 15 dk'da bir,
  döviz/maden/kripto 7/24, TEFAS akşam penceresi — Supabase
  intraday_scores'a UPSERT; skor formülü worker.py ile birebir

- Alarm sistemi: eşik 75 + sıçrama +10 (taban 55); veri kalite kapısı
  (22 gün), tazelik koruması (6 saat), günlük dedupe (radar_alerts)

- Uygulama: skor TEK kaynak (tablo=Top5=AnaSayfa=Portföy=Detay); BIST
  772 tek liste, sayfalama kaldırıldı; fiyatsız varlık skoru 0; get_hist
  5 dk cache (başarısız sonuç cache'lenmez); "Canlı veri" kutusu ve
  "Döviz/Kripto Tanılama" kaldırıldı, "Sistem Tanılama" duruyor

- Keep-alive radar workflow'una gömüldü (curl -L); cron-job
  "TrendSurf Keep-Alive" işi silindi

- data_health_check.py v2.0.6.3: BIST/DOVIZ/KRIPTO/MADEN tazeliği
  Supabase'ten (1 saat eşik), TEFAS CSV'den (30 saat); bağlantı/sorgu
  zaman sınırlı

- worker.py: kripto_end NameError düzeltildi (gece çöküşü bitti);
  PB/PE/DY CSV'ye yazılıyor; yfinance>=0.2.60

- Halka Arz: Tip E fiyat deseni, Tip A iskonto-öncesi tuzak koruması,
  Graham Format-2 (LTM), şirket adı "Anonim Şirketi" düzeltmesi;
  v2.0.6.4 ipo_valuations kalıcı katmanı — değerler yeniden
  başlatmalarda artık kaybolmuyor

- Güvenlik: PAT yenilendi (eskisi sohbete sızdığı için iptal)

### v2.0.4.x (Temmuz 2026) — Halka Arz, Tablo ve Mobil Uyum Dönemi

- Yaklaşan Halka Arzlar modülü: KAP RSC reverse-engineering, PDF
  indirme, Tip A/B/C/D ayrıştırma, Türkçe OCR normalizasyonu

- Fiyat Tespit Raporu'ndan bağımsız Graham Değeri + Çarpan Bazlı Değer
  hesaplama

- Halka Arz ve Temettü sayfaları HTML tabloya çevrildi — renk kodlama,
  Ex-Date vurgusu, mobil yatay kaydırma

- Ana Sayfa tablosu birden fazla revizyon sonrası native st.dataframe
  formatına oturdu — mobil uyumlu, satır tıklamalı

- Ana Sayfa optimizasyon mantığına feasibility/su doldurma algoritması
  eklendi — karşılanamayan varlıklar artık listelenmiyor

- 3D pasta grafik (Kategori Dağılımı) — özel SVG render, bitişik/dolu
  dilim tasarımı

- Mobil uyumluluk düzeltmeleri: sidebar sabit oku, tablo min-width,
  pasta grafik etiket mesafesi

- Güvenlik: Supabase RLS, git geçmişi temizliği (GCP servis hesabı
  sızıntısı), repo public'e açıldı

- cron-job.org harici zamanlayıcıya geçiş — GitHub Actions'ın kendi cron
  throttling'ini aşmak için

### v2.0.1 – v2.0.3.x (Haziran 2026)

- Kâr realizasyonu uyarı sistemi (peak tracking) tam otomasyonu, GitHub
  Actions entegrasyonu

- emailer_standalone.py mükerrer gönderim koruması (email_send_log)

- Teknik göstergeler modülü: MA20/MA50/52H/Max Drawdown/MACD

- Bulanıklaşma fix: autorefresh 60sn → 300sn, dosya temizliği

### v1.9.x ve Öncesi

- SQLite → Supabase PostgreSQL migrasyonu

- TEFAS / KAP entegrasyonu, BIST live data (borsapy)

- v1.0 — İlk yayın: SQLite, manuel portföy girişi, Optima Skor formülü,
  5 varlık sınıfı
