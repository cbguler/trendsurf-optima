# 1. TrendSurf Optima Nedir?

TrendSurf Optima, Türkiye'deki beş temel varlık sınıfını — BIST
hisseleri, TEFAS yatırım fonları, döviz kurları, kıymetli madenler ve
kriptoparalar — tek bir ekranda birlikte değerlendiren, kişisel bir
finansal takip ve sinyal terminalidir.

Sistem üç temel işi yapar: (1) piyasadaki binlerce varlığı sürekli
güncellenen, yaklaşık 15 dakika gecikmeli canlı verilerle tarar; her
varlığın genel durumunu ve uyarılarını bir bileşik puanla (Optima Skoru)
özetler, alım önerilerini ise yükseliş trendindeki ve aldığı risk başına
en çok kazandıran varlıklardan (Trend-Risk) seçer, (2) sizin gerçek portföyünüzü
takip eder, kâr/zarar hesaplar ve size özel raporlar gönderir, (3)
elinizdeki bir varlık kâr realizasyonu fırsatı sunduğunda otomatik
olarak sizi uyarır.

<table>
<colgroup>
<col style="width: 100%" />
</colgroup>
<tbody>
<tr class="odd">
<td style="background-color:#fff4e5;border-left:5px solid #e08a00;padding:14px 16px;border-radius:4px;"><p><strong>⚠ Yatırım Tavsiyesi Değildir</strong></p>
<p>TrendSurf Optima'daki hiçbir skor, sinyal, öneri veya hesaplama
yatırım tavsiyesi niteliği taşımaz. Sistem, geçmiş ve güncel piyasa
verilerini matematiksel olarak özetler. Tüm alım/satım kararları tamamen
size aittir.</p></td>
</tr>
</tbody>
</table>

### Bu Kılavuzu Nasıl Kullanmalısınız?

Kılavuz, uygulamadaki sayfa sırasını takip eder. Her bölümde önce "ne
işe yarar" sonra "nasıl okunur/hesaplanır" anlatılır. Kılavuzun
sonundaki Terimler Sözlüğü ve Sıkça Sorulan Sorular bölümlerine, herhangi
bir noktada aklınıza takılan bir terim veya sorun için doğrudan
atlayabilirsiniz.

## 1.1 Veri Kaynakları — Nereden Geliyor?

Fiyat verilerinin doğruluğu ve güncelliği, uygulamanın en kritik
kısmıdır. Her varlık sınıfı için EN AZ İKİ BAĞIMSIZ KAYNAK
kullanılır — birinci kaynak herhangi bir nedenle geçici olarak veri
sağlayamazsa, sistem otomatik olarak ikinci kaynağa geçer. Bu sayede
tek bir kaynağın anlık sorunu, gördüğünüz grafiği veya fiyatı
etkilemez.

| **Varlık Türü**          | **Ana Kaynak**                          | **Yedek Kaynak**                    |
|---------------------------|------------------------------------------|----------------------------------------|
| BIST Hisseleri             | Gerçek zamanlı borsa verisi (borsapy)     | Yahoo Finance                          |
| TEFAS Fonları               | Günlük TEFAS verisi (önbelleklenmiş)      | Canlı TEFAS sorgusu                    |
| Döviz                      | canlidoviz.com (TL-doğrudan)              | Yahoo Finance (TL-doğrudan sorgu)      |
| Kıymetli Madenler          | canlidoviz.com (gram bazlı, TL-doğrudan)  | *(bilinçli olarak tek kaynak — aşağıya bakınız)* |
| Kriptoparalar               | BtcTurk (TL-doğrudan)                     | *(bilinçli olarak tek kaynak — aşağıya bakınız)* |
| BIST Temel Analiz (F/K, PD/DD) | KAP (Kamuyu Aydınlatma Platformu) | Yahoo Finance |
| BIST Temettü Verimi (Temel Skor'da) | Yahoo Finance | — |
| Temettü Duyuruları          | KAP — şirketlerin resmi duyuruları        | *(bilinçli olarak tek kaynak — resmi duyuru olduğu için)* |
| Halka Arz Bilgileri         | KAP — resmi halka arz belgeleri           | Statik yedek liste                     |

<table>
<colgroup>
<col style="width: 100%" />
</colgroup>
<tbody>
<tr class="odd">
<td style="background-color:#fef2f2;border-left:5px solid #dc2626;padding:14px 16px;border-radius:4px;"><p><strong>⚠ Kıymetli Madenler ve Kriptoda "dolar üzerinden çevrilmiş" fiyat KULLANILMAZ</strong></p>
<p>Bir varlığın Türkiye'de kendi gerçek piyasası varsa, o piyasanın
fiyatı dolardan çevrilmiş bir tahminden HER ZAMAN daha doğrudur —
çünkü arz-talep koşulları farklı gelişebilir (örneğin ons altının
dünya piyasasındaki fiyatı ile Türkiye'deki gram altın fiyatı, farklı
nedenlerle birbirinden ayrışabilir). Bu yüzden Kıymetli Madenler ve
Kriptoparalar için gerçek Türkiye fiyatı (canlidoviz.com/BtcTurk)
geçici olarak ulaşılamaz olursa, sistem dolar fiyatını bir kurla
çarparak SENTETİK bir TL fiyatı ÜRETMEZ — bunun yerine dürüstçe "veri
yok" gösterir. Bu, YANLIŞ bir fiyat göstermekten çok daha güvenlidir.</p></td>
</tr>
</tbody>
</table>

<table>
<colgroup>
<col style="width: 100%" />
</colgroup>
<tbody>
<tr class="odd">
<td style="background-color:#eaf2fb;border-left:5px solid #1b6ef3;padding:14px 16px;border-radius:4px;"><p><strong>ⓘ Neden bazı veriler tek kaynaklı?</strong></p>
<p>Temettü duyuruları ve halka arz belgeleri gibi RESMİ açıklamalarda
KAP (şirketlerin kendi resmi beyan platformu) tek/öncelikli kaynak
olarak kullanılır — bu tür verilerde ikinci bir "tahmini" kaynak
eklemek doğruluğu artırmaz, tam tersine yanlış bilgi riski
yaratabilir. Fiyat verilerinde ise (BIST/Döviz/Maden/Kripto/TEFAS) her
zaman en az iki bağımsız kaynak zincirlenir.</p></td>
</tr>
</tbody>
</table>

# 2. Başlangıç — Kayıt ve Giriş

### Hesap Oluşturma

1.  Giriş ekranında "Kayıt Ol" sekmesine tıklayın.

2.  Ad Soyad, e-posta ve şifrenizi girin (en az 8 karakter).

3.  Hesabınız, sistem yöneticisinin onayından sonra aktif olur — onay
    bekleme süresi genellikle birkaç saat içindedir.

### Giriş Yapma

- E-posta ve şifrenizle giriş yapın.

- "Beni Hatırla" kutusunu işaretlerseniz, oturumunuz 90 gün boyunca
  hatırlanır — her seferinde şifre girmeniz gerekmez.

- Tarayıcı şifre yöneticisi (Chrome, Edge, Firefox) bilgilerinizi
  kaydetmenize izin verebilir.

### Şifremi Unuttum

- Giriş ekranında "Şifremi Unuttum" sekmesine tıklayın.

- E-posta adresinizi girin; sıfırlama bağlantısı e-postanıza gönderilir.

- Bağlantı 24 saat geçerlidir.

<table>
<colgroup>
<col style="width: 100%" />
</colgroup>
<tbody>
<tr class="odd">
<td style="background-color:#eaf2fb;border-left:5px solid #1b6ef3;padding:14px 16px;border-radius:4px;"><p><strong>ⓘ Neden Onay Bekliyorum?</strong></p>
<p>TrendSurf Optima davetle büyüyen, küçük ölçekli bir platformdur. Her
yeni hesap, sistem yöneticisi tarafından manuel onaylanır. Bu, hem
güvenlik hem de sistem kaynaklarının kontrollü kullanımı
içindir.</p></td>
</tr>
</tbody>
</table>

# 3. Ana Sayfa — Bütçe Optimizasyonu

Ana Sayfa, girdiğiniz bütçeyi ve risk tercihinizi temel alarak, o an
yükseliş trendinde olan ve aldığı risk başına en çok kazandıran
varlıkları (Trend-Risk) seçip bütçenizi aralarında dağıtan bir öneri
motorudur. Her varlığın yanında genel durumunu ve uyarılarını özetleyen
Optima Skoru da gösterilir; seçimi Optima Skoru değil Trend-Risk sırası
belirler (geri testlerde Trend-Risk'le seçim, Optima Skoru'yla seçimden
daha iyi sonuç verdi; Optima Skoru'nu ek alım şartı yapmak da sonucu
tutarlı biçimde iyileştirmedi - 5 Aralık 2026). Beş varlık sınıfını (BIST, TEFAS, Döviz, Maden, Kripto)
aynı anda değerlendirir.

## 3.1 Sol Panelden Ayarlar

| **Ayar**             | **Açıklama**                                                                                                         |
|----------------------|----------------------------------------------------------------------------------------------------------------------|
| Bütçe (TL)        | Yatırım düşündüğünüz toplam tutar. Örnek: 100.000.                                                                   |
| Risk Toleransı       | Düşük → Yüksek. Düşük risk daha çok TEFAS/döviz, yüksek risk daha çok hisse/kripto ağırlığı verir.                   |
| Max Varlık Sayısı    | Portföyde en fazla kaç farklı varlık önerilsin (kategori başına). Az sayı yoğunlaşma, çok sayı çeşitlendirme sağlar. |
| Bütçe Dağılım Stratejisi | **Trend-Risk** (varsayılan), Optimal Dağılım veya Kategorik Dağılım. Seçiminiz kaydedilir; Ana Sayfa ve e-postalar aynı stratejiyle üretilir (bkz. 3.3). |

## 3.2 Öneri Tablosu Sütunları

Sütun sırası (v2.0.7.453): Kategori, Ticker, Optima Skoru, Trend-Risk Puanı,
Sinyal, 3A Getiri %, 1A Getiri %, Emir Fiyatı, Birim, Tutar. Kategori
sayfalarındaki tablolar da aynı sırayı izler: Ticker, Ad, Optima Skoru,
Trend-Risk Puanı, Sinyal, 3A Getiri %, 1A Getiri %, Son Fiyat, RSI.

| **Sütun**    | **Açıklama**                                                                            |
|------------------|-----------------------------------------------------------------------------------------|
| Kategori         | BIST, TEFAS, Döviz, Maden, Kripto                                                       |
| Ticker           | Varlığın işlem sembolü                                                                  |
| Optima Skoru     | 0-100 arası bileşik puan (bilgi amaçlı; Trend-Risk'te seçimi belirlemez)                |
| Trend-Risk Puanı | Kategori içinde risk başına 3 aylık getiri sırası (en iyi 100); yalnız Trend-Risk'te     |
| Sinyal           | AL / TUT / SAT (Trend-Risk kuralı, bkz. aşağıdaki tablo); sütunda ortalı           |
| 3A Getiri %      | Son 3 aylık fiyat getirisi                                                              |
| 1A Getiri %      | Son 1 aylık fiyat getirisi                                                              |
| Emir Fiyatı      | Güncel piyasa fiyatı — limit emir girerken referans alın                                |
| Birim            | Bütçenize göre önerilen alım adedi/lot                                                  |
| Tutar (₺)        | Birim × Emir Fiyatı — gerçekte harcanacak/harcanan tutar                                |

### Sinyal Hangi Koşullarda Belirlenir?

v2.0.7.448'den itibaren sinyal Optima Skoru'ndan değil, bütçe
optimizasyonunun da kullandığı **Trend-Risk** kuralından üretilir. Böylece
öneri tablosunda seçilen bir varlık ile o varlığın sinyali her zaman
birbiriyle uyumludur. Üç sinyal vardır; tablo uygulamadaki renklerle
gösterilmiştir:

<table>
<thead>
<tr>
<th style="padding:8px;border-bottom:2px solid #1b2a4a;">Sıra</th>
<th style="padding:8px;border-bottom:2px solid #1b2a4a;">Koşul</th>
<th style="padding:8px;border-bottom:2px solid #1b2a4a;">Sinyal</th>
</tr>
</thead>
<tbody>
<tr>
<td style="padding:8px;">1</td>
<td style="padding:8px;">Fiyat, 20 günlük ortalamanın %2'den fazla altında</td>
<td style="padding:8px;"><strong style="color:#e74c3c;">SAT</strong></td>
</tr>
<tr>
<td style="padding:8px;">2</td>
<td style="padding:8px;">Fiyat 60 günlük ortalamanın üstünde <b>ve</b> son 3 aylık getiri pozitif (kriptoda dolara/altına bağlı tokenler hariç)</td>
<td style="padding:8px;"><strong style="color:#1b8a4a;">AL</strong></td>
</tr>
<tr>
<td style="padding:8px;">3</td>
<td style="padding:8px;">Diğer bütün durumlar (göstergeler hesaplanamıyorsa da)</td>
<td style="padding:8px;"><strong style="color:#b8860b;">TUT</strong></td>
</tr>
</tbody>
</table>

Tedbirli, KAP uyarılı ve işlem görmeyen varlıklarda sinyal yerine o
etiket görünür. SPK kararıyla kapatılan bir fon yeniden işleme açıldığında
(açılışa portföy şirketi karar verir), sistem bunu TEFAS'taki pay ve
yatırımcı sayısı hareketinden fark eder ve yöneticinin onayından sonra
"İŞLEME KAPALI" etiketi kalkar (v2.0.7.450). Geçmiş verisi kısa (1 yıldan genç) varlıklarda AL yerine
TUT gösterilir. Optima Skoru tablolarda bilgi olarak gösterilmeye
devam eder; sinyali belirlemez. Eski GÜÇLÜ AL, KADEMELİ AL, KADEMELİ SAT
ve NET SAT etiketleri kaldırılmıştır.

<table>
<colgroup>
<col style="width: 100%" />
</colgroup>
<tbody>
<tr class="odd">
<td style="background-color:#eaf2fb;border-left:5px solid #1b6ef3;padding:14px 16px;border-radius:4px;"><p><strong>ⓘ Tablodaki varlığın solundaki kutucuğu işaretleyin.</strong></p>
<p>Tabloda bir varlığın solundaki kutucuğu seçtiğinizde, sayfanın altında o varlığın fiyat grafiği, teknik
göstergeleri ve detaylı analizi açılır.</p></td>
</tr>
</tbody>
</table>

## 3.3 Bütçe Nasıl Dağıtılıyor?

### Trend-Risk (varsayılan strateji, v2.0.7.445)

Trend-Risk, 2023-2026 testlerinde toplamda en çok kazandıran yöntemdir ve
uygulamanın varsayılan stratejisidir. 2024'te ve 2026 krizinde ise para
piyasası fonunun gerisinde kalmıştır: piyasa yükselirken öne geçer, sert
düşüşte değer kaybeder. Geçmiş sonuç gelecekteki getiriyi garanti etmez.

1. **Uygun adaylar:** fiyatı 60 günlük ortalamanın üstünde **ve** son 3
   aylık getirisi pozitif olan, SAT sinyalinde olmayan varlıklar. Kripto
   diliminde dolara ya da altına bağlı tokenler (USDT, USDC, PAXG, XAUT
   gibi) aday olamaz. Tedbirli, KAP uyarılı, işlem görmeyen ve sınırlı
   geçmiş verili varlıklar her stratejide olduğu gibi dışarıda kalır.
2. **Sıralama:** her aday kendi kategorisinde **3 aylık getiri /
   volatilite** oranına, yani aldığı risk başına ne kadar getiri
   sağladığına göre sıralanır. Tablodaki **Trend-Risk Puanı** bu sıranın
   kategori içindeki yüzdeliğidir (kategorinin en iyisi 100).
3. **Yer dağılımı:** her kategoriye risk profilinizdeki payı kadar yer
   ayrılır. Orta risk ve 10 varlıkta: BIST 4, TEFAS 3, maden 1, döviz 1,
   kripto 1.
4. **Eşit bütçe:** her varlığa bütçenin eşit bir payı ayrılır (10
   varlıkta onda biri). Payına sığmayan pahalı bir varlığın yerine
   sıradaki aday alınır.
5. **Boş kalan yer:** bir kategoride uygun aday yoksa o yer, risk başına
   getirisi en iyi para piyasası fonuna ayrılır (tabloda Trend-Risk
   Puanı boş görünür, listenin sonunda yer alır).

Optima Skoru bu stratejide bilgi olarak gösterilir; seçimi Trend-Risk sırası
belirler. Bu yüzden Optima Skoru düşük bir varlık listede yer alabilir.
Sinyal de aynı kuraldan geldiği için (bkz. 3.2) listedeki varlıkların
sinyali AL'dir; para piyasası fonu yedeği de genellikle AL görünür.

Not: madenlerin TL fiyat arşivi 10 Ekim 2026'da başladığı için 60 günlük
ortalama ve 3 aylık getiri, arşiv yeterli uzunluğa ulaşana kadar
hesaplanamaz; o zamana kadar maden yeri para piyasası fonuna gider.

### Optimal Dağılım ve Kategorik Dağılım (Su Doldurma Mantığı)

Bu iki stratejide seçim Optima Skoru'na göre yapılır (skor 60 ve üstü,
pozitif 1 aylık getiri). **Optimal Dağılım**'da v2.0.7.445'ten itibaren
her kategoriye risk profilinizdeki payı kadar yer ayrılır; bir
kategoride yeterli aday yoksa kalan yer diğer kategorilerin en yüksek
skorlularına geçer. **Kategorik Dağılım**'da uygun adayı olan her
kategoriye eşit sayıda yer ayrılır.

Sistem önce risk toleransınıza göre bütçenizi kategoriler arasında
(BIST/TEFAS/Döviz/Maden/Kripto) paylaştırır, sonra her kategori içinde o
kategorinin bütçesini en güçlü sinyalli varlıklar arasında eşit olarak
bölüştürür.

Bazı varlıkların birim fiyatı (özellikle gram altın gibi pahalı
varlıklar), payına düşen bütçeden daha yüksek olabilir. Böyle bir
durumda o varlık listeden çıkarılır ve payı, aynı kategorideki diğer
varlıklara yeniden dağıtılır — bu işlem, kategorideki tüm varlıklar ya
karşılanana ya da kategori tamamen boşalana kadar tekrarlanır.

Birim sayısı tam sayıya yuvarlandığı için her varlıkta küçük bir bakiye
artığı kalabilir. Sistem bu artığı israf etmez: tüm kategoriler
belirlendikten sonra, kalan bütçe en yüksek Optima Skorlu seçili
varlıklara sırayla birer birim daha eklenerek dağıtılır — böylece
bütçenizin mümkün olduğunca tamamı fiilen kullanılır. Tablonun altındaki
**Bütçe Kullanımı** yüzdesi, bütçenizin ne kadarının gerçekten
harcandığını gösterir (genellikle %100'e çok yakındır).

<table>
<colgroup>
<col style="width: 100%" />
</colgroup>
<tbody>
<tr class="odd">
<td style="background-color:#eafaf1;border-left:5px solid #1fa35a;padding:14px 16px;border-radius:4px;"><p><strong>✓ Neden Önemli?</strong></p>
<p>Bu sayede önerilen listede asla "0 birim, 0 TL" gibi anlamsız bir
satır görmezsiniz — listede yer alan her varlık, gerçekten en az 1 birim
alınabilir demektir. Eğer bir kategoride hiçbir varlık bütçenizi
karşılamıyorsa, sistem bunu açıkça bir bilgi notuyla belirtir.</p></td>
</tr>
</tbody>
</table>

### Hangi Varlıklar Öneri Tablosuna Alınmaz?

Skoru 60 ve üzeri, 1 aylık getirisi pozitif olsa bile şu varlıklar öneri
tablosuna alınmaz (tablonun üstündeki gri notta kaç varlığın hangi
nedenle dışarıda kaldığı yazar):

- **SAT sinyalindeki varlık:** fiyatı 20 günlük ortalamanın %2'den fazla
  altında olan varlık (v2.0.7.444).
- **Düşüş trendindeki varlık:** fiyatı 60 günlük ortalamanın altında
  **ve** 3 aylık getirisi kendi grubunun ortanca getirisinden kötü olan
  varlık. Grup, varlığın kategorisidir; fonlarda fon türüdür (örneğin
  hisse senedi fonları kendi aralarında karşılaştırılır). Böylece bütün
  piyasanın düştüğü dönemlerde her şey elenmez; yalnızca kendi grubuna
  göre geride kalanlar elenir (v2.0.7.440).
- Tedbirli, KAP uyarılı, işlem görmeyen ve sınırlı geçmiş verili
  varlıklar (önceki sürümlerden).

## 3.4 Tahmini Yıllık Pasif Gelir

Tablonun üstünde, önerilen portföyün ürettiği tahmini pasif geliri
gösteren üç metrik yer alır: **Tahmini Yıllık Pasif Gelir**, **Aylık
Gelir** ve **Bütçeye Oranı**. Bu rakam, kategoriye göre iki farklı
mantıkla hesaplanır — ikisini birbirinden ayırt etmek önemlidir:

- **BIST (temettü) ve Kripto (staking APY):** Gerçek, açıklanmış
  verilere dayanır — güvenilir bir tahmindir.

- **TEFAS, Döviz ve Değerli Maden:** Bu üç kategori için sabit oranlı
  gerçek bir gelir kaynağı yoktur. Sistem, tutarlılık için hepsinde aynı
  yöntemi kullanır: son 1 aylık getiri, "bu hız 12 ay sürerse ne olur"
  varsayımıyla bileşik olarak yıllıklandırılır.

<table>
<colgroup>
<col style="width: 100%" />
</colgroup>
<tbody>
<tr class="odd">
<td style="background-color:#fff4e5;border-left:5px solid #e08a00;padding:14px 16px;border-radius:4px;"><p><strong>⚠ TEFAS/Döviz/Maden Kısmı Spekülatiftir</strong></p>
<p>Kısa vadeli bir getirinin 12 aya yayılması, gerçek bir gelir
garantisi değildir — sadece "bu ay bu hızda gitti" varsayımının basit
bir projeksiyonudur. Yüksek bir "Bütçeye Oranı" (örn. %100'ün üzerinde)
gördüğünüzde, bunun büyük ölçüde bu spekülatif kısımdan geldiğini
unutmayın. Yatırım tavsiyesi değildir.</p></td>
</tr>
</tbody>
</table>

## 3.5 Optima Skoru: Ne İşe Yarar, Nasıl Hesaplanır?

**Görevi (5 Aralık 2026):** Optima Skoru bir varlığın **genel durumunu ve
uyarılarını** tek sayıda özetler: aşırı ısınmış mı, son ayı nasıl geçti,
ne kadar oynak, (hissede) ucuz mu, hakkında tedbir ya da KAP uyarısı var
mı, geçmişi yeterince uzun mu. **Alım seçimini ve AL / SAT / TUT
sinyalini belirlemez**; onları Trend-Risk kuralı belirler (bkz. 3.2 ve
3.3). İki puan farklı sorulara cevap verir: Optima "varlık şu an ne
durumda?", Trend-Risk "alınabilecekler arasında hangisi önde?". Bu
yüzden istikrarlı yükselen bir varlık (örneğin dolar ya da para
piyasası fonu) Optima'da düşük, Trend-Risk'te yüksek çıkabilir: Optima,
RSI 70'i geçen güçlü yükselişleri "aşırı ısınmış" sayıp puan vermez.

**Hesap (puan olarak, en fazla 100):**

| Parça | En fazla | Puanlama |
|---|---|---|
| RSI bölgesi | 25 | RSI 40-60: 25 · 35-40 ya da 60-65: 18 · 30-35 ya da 65-70: 10 · 30'un altı ya da 70'in üstü: 0 |
| Momentum (son 1 aylık getiri) | 35 | %30 ve üstü: 35 · %20: 30 · %10: 24 · %5: 18 · %0: 10 · -%5: 4 · daha düşük: 0 |
| Oynaklık | 15 | Kendi grubu içinde (fonlarda kendi fon türü içinde) en sakin %25: 15 · sonraki %25: 10 · sonraki %25: 5 · en oynak %25: 0 (v2.0.7.441) |
| Temel analiz (yalnız BIST, veri varsa) | 25 | F/K 12'nin altı: 10, 25'in altı: 5 · PD/DD 1,5'in altı: 8, 3'ün altı: 4 · temettü verimi %8'in üstü: 7, %4'ün üstü: 3 |

- Temel verisi olmayan varlıklarda (fonlar, döviz, madenler, kripto ve
  temel verisi eksik hisseler) ilk üç parçanın toplamı (en fazla 75)
  100'e ölçeklenir. Örnek: RSI 98,6 (0 puan), 1 aylık getiri +%1,64
  (10 puan), en sakin çeyrek (15 puan) → 25 × 100/75 = 33,3.
- TEFAS fonlarında son 20 işlem gününde pay sayısı %2'den fazla arttıysa
  (net para girişi) +5, %2'den fazla azaldıysa (net çıkış) -5 puan
  (v2.0.7.442).
- **Uyarılar skoru düşürür:** tedbirli ya da işleme kapalı varlıkta skor
  0'a sabitlenir; KAP'ın ağır uyarısında (brüt takas, işlem sırası
  kapatma, konkordato vb.) skor 0, orta uyarısında ("KAP DİKKAT") yarıya
  iner; hissede aşırı yüksek PD/DD kademeli kesinti getirir; onaylanmış
  olumsuz haberler skoru düşürür; geçmişi kısa varlıklarda yaşa göre
  kesinti uygulanır (1 yıl altı %30, 1-2 yıl %20, 2-3 yıl %10; "YAŞ
  KESİNTİSİ"). Bu kesintiler
  yalnız Optima Skoru'nu düşürür; alımı engelleyen tedbir ve uyarılar
  ayrıca sinyal etiketiyle (İŞLEME KAPALI, KAP DİKKAT, SINIRLI VERİ)
  gösterilir.

**Hangi stratejide ne yapar?** Varsayılan **Trend-Risk**'te bilgi ve
uyarı olarak gösterilir. İsteğe bağlı **Optimal Dağılım** ve **Kategorik
Dağılım** stratejilerinde seçim hâlâ Optima Skoru'na göre yapılır (bkz.
3.3). Fırsat Radarı'nın eşik alarmı (bkz. Bölüm 6) da Optima Skoru'nu
izler.

Skor uygulama genelinde tek kaynaktan gelir: Ana Sayfa, kategori
sayfaları, Portföyüm ve detay sayfası aynı varlık için her zaman aynı
Optima Skoru'nu gösterir.

## 3.6 Kategori Dağılımı (Pasta Grafiği)

Tablonun altındaki 3 boyutlu pasta grafiği, önerilen portföyünüzün
kategoriler arasındaki dağılımını görsel olarak özetler. Her dilimin
büyüklüğü, o kategoriye ayrılan bütçe payını gösterir.

## 3.7 Detaylı Analiz Bölümü

Tabloda bir satır seçtiğinizde, sayfanın altında o varlığa özel bir
detaylı analiz bölümü açılır: mum grafiği (candlestick chart), işlem
hacmi göstergesi, teknik göstergeler (MA20/MA50, 52 Haftalık
Yüksek/Düşük, MACD) ve Optima Skoru'nun bileşenlerine ayrıldığı bir skor
dökümü yer alır.

### Mum Grafiği (Candlestick) Nasıl Okunur?

Her "mum", belirli bir zaman dilimindeki (genellikle bir gün) fiyat
hareketini özetler. Mumun gövdesi (kalın kısmı), o gün açılış ve kapanış
fiyatları arasındaki farkı gösterir; gövdeden yukarı ve aşağı uzanan
ince çizgiler (fitil/iğne) ise gün içinde görülen en yüksek ve en düşük
fiyatı gösterir.

- Yeşil (veya dolu) mum: kapanış fiyatı açılıştan yüksek — o gün
  alıcılar baskın olmuş.

- Kırmızı (veya boş) mum: kapanış fiyatı açılıştan düşük — o gün
  satıcılar baskın olmuş.

- Uzun fitiller: gün içinde fiyatın gövde dışına çıkıp geri döndüğünü,
  yani kararsızlık/mücadele olduğunu gösterir.

- Art arda aynı yönde büyük gövdeli mumlar: güçlü, kararlı bir trend
  olduğuna işaret eder.

### İşlem Hacmi Nasıl Okunur?

Mum grafiğinin altındaki çubuklar, o günkü işlem hacmini (alınıp satılan
toplam miktarı) gösterir. Çubuklar da mum gövdeleri gibi renklendirilir,
ancak ayrı bir mavi/lacivert paleti kullanılır (mumların yeşil/kırmızı
renkleriyle karışmasın diye): **mavi** — o gün kapanış açılıştan
yüksek/eşit (yükselen gün); **lacivert** — o gün kapanış açılıştan
düşük (düşen gün). Hacim, bir fiyat hareketinin "ne kadar ciddiye
alınması gerektiğini" anlamak için kullanılır:

- Yüksek hacimle birlikte gelen bir fiyat artışı/düşüşü: hareketin
  arkasında güçlü bir katılım var demektir — daha güvenilir bir sinyal
  sayılır.

- Düşük hacimle gelen bir fiyat hareketi: az sayıda işlemle oluşmuş
  olabilir — kalıcılığı daha şüphelidir, ani geri dönüşlere daha
  açıktır.

- Fiyat yükselirken hacmin azalması: yükselişin gücünü kaybediyor
  olabileceğine dair erken bir uyarı sayılabilir.

### Fon Grafiklerindeki Net Para Akışı Çubukları

TEFAS fonlarında borsadaki gibi bir işlem hacmi yoktur. Bunun yerine fon
grafiklerinin alt panelinde **günlük para akışı** gösterilir: fonun pay
sayısındaki günlük değişim × fon fiyatı. Görünüm hisse ve kriptolardaki
hacim çubuklarıyla aynıdır (v2.0.7.449): çubuğun yüksekliği o gün fona
giren ya da fondan çıkan paranın büyüklüğüdür; **mavi** çubuk net para
girişi, **lacivert** çubuk net para çıkışıdır. Çubuğun üzerine gelince
"Net giriş +... TL" ya da "Net çıkış -... TL" ve yatırımcı sayısı görünür.
Bu veri son yaklaşık 3 ay için TEFAS'tan alınır.

Fiyat yükselirken para çıkışı görülebilir: örneğin bir fonun fiyatı bir
günde sert yükselirken büyük bir yatırımcı fondan çıkabilir. Yatırımcı
sayısı değişmeden büyük bir çıkış oluyorsa, çıkış tek ya da birkaç büyük
yatırımcıdan gelmiştir.

### Skor Bileşimi

Bu bölümde, o varlığın Optima Skoru'nun hangi alt bileşenlerden (RSI
zonu, momentum, volatilite, temel analiz) ne kadar puan aldığı ayrı ayrı
gösterilir — böylece skorun "neden" bu seviyede olduğunu
anlayabilirsiniz.

# 4. Portföyüm — Pozisyon Takibi ve Muhasebe

Bu sayfada gerçek alımlarınızı kayıt edip takip edersiniz. Sistem güncel
fiyatları otomatik günceller, kâr/zarar hesaplar ve isterseniz kâr
maksimizasyonu için ayarlayacağınız kriterlere göre size e-posta raporu
gönderir. Ayrıca bir varlığı sattığınızda, komisyon ve vergi düşülmüş
**gerçekleşmiş kâr/zararınızı** kalıcı olarak kaydedip raporlayan tam bir
muhasebe katmanı da içerir (bkz. Bölüm 4.4).

## 4.1 Yeni Pozisyon Ekleme

1.  "Yeni Pozisyon Ekle" bölümünü açın.

2.  Kategori seçin (BIST, TEFAS, Döviz, Maden, Kripto).

3.  Kutu boş açılır — yazarak arayın veya listeden varlık seçin (örn:
    GARAN, USD/TRY, ATOM). Bir şey seçene kadar formun geri kalanı
    görünmez.

4.  Birim Türü otomatik seçilir: BIST hisseleri → Lot, gram altın/gümüş
    → Gram, fonlar → Pay, döviz kurları → kendi para birimi (USD/TRY →
    USD, EUR/TRY → EUR), diğerleri (kripto vb.) → Adet. İstediğiniz birim
    listede yoksa **"Elle gir..."** seçeneğini seçip birim adını yazın
    (en fazla 12 karakter). Elle girdiğiniz birim, pozisyonu sonradan
    düzeltirken de korunur (v2.0.7.446).

5.  Adet/Miktar, Alış Fiyatı (TL) ve Alış Tarihi girin.

6.  İsterseniz Not ekleyin (hangi bankadan, kampanya bilgisi vb.).

7.  "Pozisyon Ekle" butonuna tıklayın.

<table>
<colgroup>
<col style="width: 100%" />
</colgroup>
<tbody>
<tr class="odd">
<td style="background-color:#eaf2fb;border-left:5px solid #1b6ef3;padding:14px 16px;border-radius:4px;"><p><strong>ⓘ Türk Sayı Formatı</strong></p>
<p>Sistem boyunca Türk biçimi kullanılır: nokta = binlik ayracı, virgül
= ondalık. Örnek: 1.234,5670 (bin iki yüz otuz dört virgül beş altı yedi
sıfır).</p></td>
</tr>
</tbody>
</table>

## 4.2 Portföy Tablosu Sütunları

| **Sütun**    | **Açıklama**                          |
|--------------|---------------------------------------|
| Ticker       | Varlık sembolü                        |
| Kategori     | BIST / TEFAS / Döviz / Maden / Kripto |
| Adet         | Sahip olduğunuz miktar. En az 2, en çok 8 ondalık gösterilir; 0,0024 BTC gibi küçük miktarlar tam görünür (v2.0.7.443) |
| Birim        | Lot / Gram / Pay / Adet / USD gibi kendi girdiğiniz birim |
| Alış Fiyatı  | Birim başına alış maliyetiniz. Ondalık sayısı fiyatın büyüklüğüne göre değişir: 1.000 ve üstü 2, 10-1.000 arası 4, 10'un altı 6 ondalık |
| Güncel Fiyat | Canlı veriden anlık fiyat (Alış Fiyatı ile aynı ondalık kuralı) |
| Toplam Değer | Adet × Güncel Fiyat                   |
| K/Z (TL)     | Toplam Değer − (Adet × Alış)          |
| K/Z %        | (Güncel − Alış) / Alış × 100          |
| Optima       | Optima Skoru: varlığın genel durum ve uyarı puanı (0-100); sinyali belirlemez |
| Trend-Risk   | Trend-Risk Puanı (Ana Sayfa ile aynı hesap); boşsa varlık şu an Trend-Risk'e uygun değil (v2.0.7.464) |
| Alış Tarihi  | Pozisyonu açtığınız gün               |

Bir pozisyona tıkladığınızda açılan detay grafiği, BIST detay
sayfasındaki ile AYNI şekilde mouse tekerleğiyle kontrol edilir
(bkz. Bölüm 7.1 "Grafiği Mouse Tekerleğiyle Kontrol Etme").

## 4.3 Pozisyon Düzenleme / Satış / Silme

- Tabloda bir varlığın solundaki kutucuğu işaretlediğinizde iki buton
  belirir: **Sil** ve **Sat**.

- **Sil**, pozisyonu hiçbir kayıt bırakmadan kaldırır (örn. yanlışlıkla
  eklenmiş bir pozisyonu düzeltmek için).

- **Sat**, aşağıda anlatılan gerçek satış/muhasebe akışını başlatır.

- Çoklu seçim ile birden fazla pozisyonu aynı anda silebilirsiniz (Sat
  işlemi tek seferde tek pozisyon için yapılır).

<table>
<colgroup>
<col style="width: 100%" />
</colgroup>
<tbody>
<tr class="odd">
<td style="background-color:#fff4e5;border-left:5px solid #e08a00;padding:14px 16px;border-radius:4px;"><p><strong>⚠ Dikkat</strong></p>
<p>"Sil" ile kaldırılan pozisyonlar geri alınamaz ve hiçbir muhasebe
kaydı bırakmaz. Gerçek bir satışı kaydetmek istiyorsanız "Sat"
kullanın.</p></td>
</tr>
</tbody>
</table>

## 4.4 Satış ve Gerçekleşmiş Kâr/Zarar (Muhasebe)

**Sat** butonuna tıkladığınızda açılan formda:

1.  **Satış Miktarı** — elinizdeki miktarın tamamını veya bir kısmını
    girebilirsiniz (kısmi satış desteklenir — geri kalan miktar açık
    pozisyon olarak devam eder).

2.  **Satış Fiyatı** ve **Satış Tarihi**.

3.  **Komisyon (₺)** ve **Vergi (₺)** — aracı kurumunuzun satış
    dekontunda gösterdiği gerçek TL tutarını buraya doğrudan yazarsınız
    (yüzde değil). Kategori ortalamasına göre bir başlangıç önerisiyle
    dolu gelir, siz dekonttaki gerçek tutarla değiştirebilirsiniz (bkz.
    aşağıda Komisyon/Vergi Ayarları — bu ayarlar sadece bu başlangıç
    önerisini belirler).

4.  Onaylamadan önce **Brüt K/Z, Komisyon, Vergi ve Net K/Z** anlık
    olarak önizlenir.

5.  "Satışı Onayla ve Kaydet" ile işlem **kalıcı olarak** kaydedilir.

### Komisyon / Vergi Ayarları

Portföyüm sayfasının altındaki "Gerçekleşmiş Kâr/Zarar" bölümünde,
kategori bazlı (BIST/TEFAS/Kripto/Döviz/Değerli Maden) komisyon ve
vergi oranlarını düzenleyebilirsiniz.

<table>
<colgroup>
<col style="width: 100%" />
</colgroup>
<tbody>
<tr class="odd">
<td style="background-color:#eaf2fb;border-left:5px solid #1b6ef3;padding:14px 16px;border-radius:4px;"><p><strong>ⓘ Oranlar Hakkında</strong></p>
<p>Varsayılan komisyon/vergi oranları genel/yaklaşık başlangıç
değerleridir, kesin bir mali müşavirlik veya vergi danışmanlığı yerine
geçmez. Kendi aracı kurumunuzun/borsanızın komisyon oranına ve güncel
mevzuata göre düzenlemeniz önerilir.</p></td>
</tr>
</tbody>
</table>

### Gerçekleşmiş Kâr/Zarar Raporu

- **Tarih Aralığına Göre Özet**: Başlangıç/bitiş tarihi seçerek o
  dönemdeki işlem sayısı, brüt K/Z, toplam komisyon, toplam vergi ve
  net K/Z'yi görürsünüz.

- **Aylık Özet** ve **Yıllık Özet**: Tüm gerçekleşmiş işlemlerin
  otomatik aylık/yıllık toplamları — işlem sayısı, ödenmiş toplam
  komisyon (₺), ödenmiş toplam vergi (₺) ve toplam net K/Z.

- **Tüm İşlem Geçmişi**: Her satışın tam kaydı (varlık, miktar, alış/satış
  fiyat ve tarihi, net K/Z).

### Kayıt Düzeltme ve Silme

Tüm İşlem Geçmişi tablosunda bir kayıt seçtiğinizde:

- **Düzelt**: Miktar, fiyat, tarih veya komisyon/vergi (₺) tutarını
  değiştirebilirsiniz — sistem net K/Z'yi otomatik yeniden hesaplar.
  Miktarı **azaltırsanız** fark açık pozisyona otomatik geri eklenir.
  Miktarı **artırırsanız**, elinizdeki açık pozisyon bu artışı
  karşılamaya yetmiyorsa düzeltme **reddedilir** (olmayan bir miktarı
  satılmış gibi göstermemek için).

- **Kaydı Sil**: Satış kaydını kalıcı olarak siler. "Pozisyonu geri aç"
  kutucuğunu işaretlerseniz, satılan miktar açık pozisyona geri
  eklenir (satışı tamamen geri almış olursunuz); işaretlemezseniz sadece
  muhasebe kaydı silinir.



## 4.5 Getiri Kıyaslaması ve ENAG Enflasyonu

**Aylık değişim grafiği (v2.0.7.468):** Getiri Kıyaslaması tek bir
grafikte, her aracın **her ayki değişim oranını** gösterir. Yatay eksende
aylar (Nisan 2026'dan bugüne), dikey eksende o ayın yüzde değişimi vardır;
her araç bir çizgidir. Grafiğin altında aynı rakamlar ay ay tablo olarak
yer alır. İlk nokta ilk ayın kendi değişimidir; örneğin ENAG için Nisan
2026 noktası %5,07'dir.

- BIST 100, Altın, Dolar/TL: ay sonu kapanışının bir önceki ay sonu
  kapanışına göre değişimi. Noktanın üzerine gelince iki kapanış tarihi
  ve değeri görünür (örneğin "31.03.2026: ... -> 30.04.2026: ... puan").
- ENAG: açıklanan aylık E-TÜFE oranı. Henüz açıklanmamış ay boş kalır.
- Portföyünüz: hesabın o aydaki zaman ağırlıklı getirisi (para yatırma ve
  çekme getiri sayılmaz). İlk ay ilk alış gününden itibaren hesaplanır.
- Vadeli Mevduat, Devlet Tahvili, Repo: o ayın günlerine düşen faiz
  getirisi (yıllık oran × gün/365). Faiz arşivinin ilk kaydından önceki
  aylar tabloda "(varsayım)" diye işaretlenir; o aylarda oran ölçülmedi,
  ilk kayıtlı oran kullanıldı.
- İçinde bulunulan ay, bugüne kadarki değişimdir ("Ara 2026 (6 güne
  kadar)" gibi).

**Devlet Tahvili geçmişi (v2.0.7.469):** 11.10.2026 öncesi için 2 yıllık
gösterge tahvil faizinin gerçek günlük kapanışları (Gedik Yatırım günlük
DİBS bültenlerinden, Nisan–Eylül 2026 arası 20 gün) arşive eklendi; bu
aylar artık "(varsayım)" değildir. İki kayıt arasındaki günlerde son
kayıtlı oran kullanılır. Vadeli Mevduat için bu dönemin ölçülmüş verisi
henüz yoktur, o aylar "(varsayım)" olarak kalır.

**Karşılaştırmanın başlangıcı (v2.0.7.470):** Karşılaştırma, hesabınızın ilk
alışından ya da ENAG, devlet tahvili ve repo verisinin kaynaklı olarak
başladığı tarihten (01.04.2026) hangisi geçse oradan başlar. İlk alışınız
daha eskiyse (örneğin altın 2025 Eylül'den beri birikmişse) grafik
01.04.2026'da başlar; o gün elinizde olan pozisyonlar o günün piyasa
değeriyle başlangıç alınır. Gerçek alış tarihi ve fiyatınız yalnızca
gerçekleşmiş kâr/zarar hesabında kullanılır. Grafiğin altındaki not bunu
yazar.

**Pozisyon Bazlı Getiri Karşılaştırması (v2.0.7.469):** Aynı biçimde,
portföyünüzdeki her varlığın ay ay değişim oranını ve ENAG aylık
enflasyonunu tek grafikte ve altında tabloda gösterir. Grafik en eski
alışınızın ayından başlar. Örneğin bir varlığın Haziran noktası, o
varlığı 1 Haziran'da alsaydınız Haziran sonunda yüzde kaç değişeceğini
gösterir. Noktanın üzerine gelince iki kapanış ve alış tarihi görünür;
alıştan önceki aylar da varlığın o ayki değişimidir.

Grafiğin altındaki "Başlangıçtan bugüne toplam değişim" satırı ve
Enflasyona Karşı Performans bölümü ise tüm dönemin toplamını verir.

**"Portföyünüz" çizgisi (v2.0.7.462):** hesabınızın **zaman ağırlıklı
getirisidir**. Grafik, hesabın ilk alışından (kapanan işlemler dahil)
bugüne uzanır. Her gün hesabın değeri (nakit + o gün elde tutulan
varlıkların kapanış değeri) bir önceki güne göre karşılaştırılır; para
yatırma ve çekme getiri sayılmaz. Bu yüzden:

- Grafiğin altında hesabın başlangıcını belirleyen kayıt (varlık, açık
  pozisyon mu satış kaydı mı) yazılır; tarih yanlışsa Tüm İşlem
  Geçmişi'nden o kaydın alış tarihini düzeltebilirsiniz.
- Satılmış varlıkların kârı/zararı çizgide kalır (örneğin bir fondan
  elde edilen kâr, satıldıktan sonra kaybolmaz).
- Yeni bir alım ya da para yatırma çizgiyi sıçratmaz. Eski yöntem
  yalnız elde olan pozisyonların değer/maliyet oranını gösteriyordu:
  zarardaki bir pozisyonun yanına yeni bir varlık eklenince, fiyatlar
  değişmeden çizgi yukarı sıçrıyordu.
- Kısmi satış geçmişi değiştirmez: satılan kısım satış gününe kadar
  çizgide kalır.
- Kayıtlı para yatırması olmadan yapılan bir alım için eksik tutar o gün
  hesaba girmiş sayılır (getiriyi etkilemez); sonradan kaydettiğiniz
  para yatırma önce bu tutarı kapatır, aynı para iki kez sayılmaz.
- Ortalama maliyetle birleştirilmiş ya da sonradan düzeltilmiş
  pozisyonların ara geçmişi kayıtlarda olmadığından, bu pozisyonlar son
  kayıttaki miktar, maliyet ve tarihle hesaplanır.

Sayfadaki üç getiri rakamı farklı şeyleri ölçer: portföy tablosunun
altındaki **K/Z %** yalnız açık pozisyonların maliyetine göredir; Sermaye
ve Nakit Durumu'ndaki **Toplam Kâr/Zarar** (açık + gerçekleşmiş) net
yatırılan sermayeye göredir; bu grafikteki **Portföyünüz** ise zaman
ağırlıklı getiridir ve kıyaslama araçlarıyla aynı dönemi kapsar.

Kıyaslama araçlarının (BIST 100, Altın, Dolar/TL ve portföydeki
varlıklar) başlangıç değeri, hesabınızın ilk alış gününe kadarki SON
kapanıştır (v2.0.7.457). İlk alış tatile ya da hafta sonuna denk geldiyse
bir önceki iş gününün kapanışı alınır: örneğin 29 Ekim 2026 (tatil)
başlangıcında BIST 100'ün bazı 28 Ekim kapanışıdır (11.165), 30 Ekim
değil.

Portföyüm sayfasındaki getiri kıyaslaması grafiğinde kalın kırmızı çizgi
**ENAG Enflasyon**'dur (Enflasyon Araştırma Grubu'nun aylık E-TÜFE
oranlarının bileşik toplamı). Oranlar her ay otomatik alınır: aynı oranı
en az iki bağımsız haber kaynağı vermeden kaydedilmez, tahmin yazılmaz.

- ENAG verisi **1 Nisan 2026**'dan itibaren kayıtlıdır (v2.0.7.465):
  Nisan %5,07, Mayıs %2,16, Haziran %1,94, Temmuz %3,07, Ağustos %2,24,
  Eylül %2,10, Ekim %2,68, Kasım %1,74. Nisan-Temmuz oranları birden çok
  haber kaynağıyla doğrulanıp bir kez kaydedildi. Daha önceki aylar sıfır
  sayılmaz, çizgi o döneme hiç çizilmez.
- Portföyünüzün ilk alışı 1 Nisan 2026'dan eskiyse "Enflasyona Karşı
  Performans" satırı "X puan üstünde/altında" demez; iki getiri aynı
  dönemi kapsamadığı için ENAG'ın 1 Nisan'dan bugüne değerini ve
  portföyün ilk alıştan bugüne getirisini ayrı ayrı yazar.
- **Çizgi her gün yükselir (v2.0.7.456):** ENAG yalnız aylık oran açıklar.
  Her ayın oranı o ayın günlerine eşit bileşik olarak dağıtılır; ay
  sonunda çizgi o ayın tam oranına ulaşır (ay sonu değerleri ENAG ile
  birebir aynıdır). Portföyün ilk alışının yapıldığı ayda yalnız o
  günden sonraki günler sayılır: örneğin 29 Ekim'de başlayan portföyde
  Ekim'in yalnız son 3 günü (%2,68'in 3/31'i, bileşik) ve Kasım'ın
  tamamı (%1,74) → 3 Aralık itibarıyla yaklaşık %2,00.
- Oranı henüz açıklanmamış ay (ENAG her ayın ilk günlerinde açıklar)
  çizgiye eklenmez, çizgi o ay boyunca düz kalır; açıklanınca geriye
  dönük olarak o ayın günlerine dağıtılır. Tamamlanmış ama kaydedilmemiş
  bir ay varsa grafiğin altında "eksik ay" uyarısı görünür.

## 4.6 Sermaye ve Nakit Durumu

Portföyüm sayfasının altındaki bu bölüm hesabınızdaki parayı izler.

- **Net Yatırılan Sermaye:** "Sermaye Hareketi Ekle" ile kaydettiğiniz
  para yatırmaların toplamından para çekmeler çıkarılarak bulunur.
- **Nakit:** net sermaye − bütün alışların maliyeti + satışlardan gelen
  net para (komisyon ve vergi düşülmüş).
- **Kullanılabilir Nakit ve valör (v2.0.7.460):** Satış parası hesaba
  hemen geçmez. BIST'te satıştan 2 iş günü sonra (T+2), fonlarda fona
  göre 0-4 iş günü sonra (Takasbank'ın 8 Ekim 2026 listesi; listede
  olmayan fon için 2 iş günü varsayılır), kripto, döviz ve madende hemen
  (varsayım). Hesaba geçmemiş para "Valörde bekleyen" olarak ayrı
  gösterilir ve hangi satışın parasının hangi gün geçeceği listelenir.
  Bu para yeni alımda kullanılamaz. Resmi tatiller hesaba katılmaz,
  geçiş tarihi bir gün kayabilir.
- **Nakit eksiye düşerse:** gerçekte para olmadan alım yapılamayacağı
  için büyük olasılıkla bir para yatırma kaydı eksiktir. Bölüm bunu
  uyarır ve eksik tutarı seçtiğiniz tarihle tek tıkla "para yatırma"
  olarak kaydetmeyi önerir.

**Alım sırasında nakit kontrolü (v2.0.7.460):** Yeni pozisyon eklerken
alım tutarı (miktar × alış fiyatı) kullanılabilir nakdi aşıyorsa sistem
sorar:

1. **Eksik tutarı para yatırma olarak kaydet ve ekle:** eksik kadar
   sermaye girişi alış tarihiyle kaydedilir, sonra pozisyon eklenir.
   Satış parası valörde bekliyorsa önerilen tutar, o para geldikten
   sonra bile eksik kalan kısımdır.
2. **Sermaye kaydetmeden ekle:** pozisyon eklenir; nakit eksiye
   düşebilir.
3. **Vazgeç.**

Eksik, valörde bekleyen satış parası gelince kapanıyorsa bu da yazılır:
gerçekte o alım para hesaba geçmeden yapılamaz, alış tarihini buna göre
girin.

# 5. E-Posta ve Uyarı Ayarları

## 5.1 Günlük Optimizasyon ve Portföy Raporu

Sistem her gün ayarlayacağınız saatlerde, 2 kere otomatik olarak
Optimizasyon ve Portföy raporu gönderir. Optimizasyon raporunda bir
bütçe değeri girilmediyse, kendiliğinden 20.000 TL yatırım bütçesinin
optimize edilerek dağıtıldığı tablo gönderilir. Optimizasyon tablosunun
altında, önceden kayıt ettiğiniz Portföy raporunuz yer alır.
Sidebar'daki "E-Posta Ayarları" panelinden gönderim saatlerini
ayarlarsınız.

- Birinci Gönderim Saati: Sabah raporu için (örn: 08:30).

- İkinci Gönderim Saati: Akşam raporu için (örn: 17:00). Boş
  bırakırsanız sadece sabah raporu gelir.

- "Kaydet" butonuna basınca değişiklikler kayıt edilir.

### Rapor İçeriği

Mail içinde portföyünüzdeki her varlık için: Ticker, kategori, adet,
alış/güncel fiyat, toplam değer, K/Z (TL ve %), Optima Skor ve mevcut
sinyal, ayrıca genel bir özet blok (toplam değer, toplam K/Z, en iyi/en
kötü performans) yer alır.

## 5.2 Kâr Realizasyonu Uyarı Sistemi

Portföyünüzdeki her varlığın gördüğü en yüksek fiyatı ("peak") sürekli
izler; bu tepe noktasından belirlediğiniz orandan fazla düşüş
gerçekleştiğinde otomatik e-posta gönderir. Sistem, siz uygulamada
olmasanız bile 7/24 arka planda çalışır.

| **Ayar**              | **Ne İşe Yarar**                                                                |
|-----------------------|---------------------------------------------------------------------------------|
| Uyarı Sistemi Aktif   | İşaretli değilse hiçbir uyarı gelmez — geçici olarak durdurmak için kullanılır. |
| Düşüş Eşiği           | Peak fiyattan kaç % düşüşte uyarı gelsin (önerilen: %3).                        |
| Sadece Kârdayken Uyar | AÇIK ise, yalnızca güncel fiyat alış fiyatınızdan yüksekse uyarı gelir.         |
| Kontrol Sıklığı       | 15 / 30 / 60 dakika — sistemin sizin için ne sıklıkla kontrol yapacağı.         |
| Uyarı Tekrar Mantığı  | Peak Kırıldıkça (önerilen) / Bir Kez Gönder / Saatte Bir Tekrarla.              |
| Tavsiye Emir Fiyatı   | Peak × (1−eşik) / Şu anki fiyat / Sadece bilgi (fiyat önerisi yok).             |

<table>
<colgroup>
<col style="width: 100%" />
</colgroup>
<tbody>
<tr class="odd">
<td style="background-color:#eafaf1;border-left:5px solid #1fa35a;padding:14px 16px;border-radius:4px;"><p><strong>✓ Önerilen Başlangıç Ayarları</strong></p>
<p>Uyarı sistemi: Aktif · Düşüş eşiği: %3 · Sadece kârdayken uyar: Açık
· Kontrol sıklığı: 30 dk · Uyarı modu: Peak kırıldıkça. Bu ayarlarla
sistem ortalama 1-2 günde bir uyarı verir.</p></td>
</tr>
</tbody>
</table>

### Manuel Test ve Peak Sıfırlama

- "Şimdi Kontrol Et (Test)" — mail göndermeden sistemin ne göreceğini
  gösterir.

- "Bekleyen Uyarıları Mail Gönder" — test sonrası gerçekten mail
  göndermek için.

- "Tüm Peak'leri Sıfırla" — portföyünüzde büyük değişiklik yaptığınızda
  kullanışlıdır; geri alınamaz.

### Hafta Sonu Davranışı

Cumartesi/Pazar günleri BIST, TEFAS, Döviz ve Maden piyasaları kapalı
olduğundan, sistem hafta sonu sadece kripto varlıklar için kontrol
yapar.

# 6. Fırsat Radarı ve Alarm E-postaları

Fırsat Radarı, siz uygulamada olmasanız bile arka planda çalışan bir
tarama sistemidir: BIST'teki 772 hissenin tamamını seans saatlerinde 15
dakikada bir; döviz, değerli maden ve kripto varlıkları 7/24; TEFAS
fonlarını ise her akşam NAV açıklandıktan sonra otomatik olarak
değerlendirir. Amaç, takip etmediğiniz bir varlıkta koşullar
ilginçleştiğinde bunu gözden kaçırmamanızdır.

## 6.1 Alarm E-postası Ne Anlama Gelir?

İki durumda e-posta alırsınız:

- **Eşik alarmı** — bir varlığın Optima Skoru 75 eşiğini aşağıdan
  yukarı kestiğinde.

- **Sıçrama alarmı** — bir önceki ölçüme göre skor en az 10 puan artıp
  55'in üzerine çıktığında.

Aynı varlık için aynı gün aynı tür alarm yalnızca bir kez gönderilir.

## 6.2 Alarm Bir "Al" Sinyali DEĞİLDİR

<table>
<colgroup>
<col style="width: 100%" />
</colgroup>
<tbody>
<tr class="odd">
<td style="background-color:#fff4e5;border-left:5px solid #e08a00;padding:14px 16px;border-radius:4px;"><p><strong>⚠ Önce Bunu Okuyun</strong></p>
<p>Alarm e-postası, "bu varlık yükselecek, yatırım yapın" anlamına
GELMEZ. Söylediği şudur: "Bu varlığın geçmiş verilerden hesaplanan
matematiksel özeti, formülün ilginç saydığı bölgeye girdi — gelin
kendiniz inceleyin."</p></td>
</tr>
</tbody>
</table>

- **Skor geriye bakar:** bileşenleri (RSI, 1 aylık getiri, volatilite,
  temel oranlar, hacim eğilimi) olmuş şeyleri ölçer. Yüksek momentum,
  yükselişin süreceğini değil, yaşanmış olduğunu gösterir; sinyal
  geldiğinde hareketin önemli kısmı geride kalmış olabilir.

- **Skor bantlarla çalışır:** küçük bir fiyat hareketi birden fazla
  bandı aynı anda atlatıp sıçrama üretebilir; bant geçişleri geri de
  dönebilir.

- **Skorun görmediği şeyler vardır:** şirket haberleri, KAP
  açıklamaları, sektörel/makro gelişmeler, likidite ve sizin risk
  kapasiteniz.

## 6.3 Doğru Kullanım

Alarm geldiğinde:

1.  Uygulamada varlığın detayına girin — grafik, hacim, teknik
    göstergeler ve Temel Analiz bölümünü inceleyin.

2.  KAP/haber kaynaklarından hareketin nedenini araştırın.

3.  Kendi kriterleriniz ve risk yönetiminizle (pozisyon büyüklüğü,
    zarar-kes) kararınızı KENDİNİZ verin.

<table>
<colgroup>
<col style="width: 100%" />
</colgroup>
<tbody>
<tr class="odd">
<td style="background-color:#eaf2fb;border-left:5px solid #1b6ef3;padding:14px 16px;border-radius:4px;"><p><strong>ⓘ Radar Bir Ön Eleme Hunisidir</strong></p>
<p>Nihai karar her zaman yatırımcıya aittir. Bu sistem yatırım tavsiyesi
vermez.</p></td>
</tr>
</tbody>
</table>

# 7. BIST — Türk Hisse Senetleri

Borsa İstanbul'daki 772 hissenin tamamını tek bir tabloda listeler —
sayfalama yoktur.

### Kategori Tablolarının Sıralaması (BIST, TEFAS, Döviz, Madenler, Kriptolar)

v2.0.7.451'den beri bütün kategori sayfaları Ana Sayfa ile aynı kuralla,
**Trend-Risk Puanı**na göre sıralanır:

1. Önce AL sinyalindeki varlıklar, Trend-Risk Puanı en yüksekten
   başlayarak. Bu yüzden listenin ilk satırları, Ana Sayfa'nın o
   kategoriden seçtikleriyle aynı sıradadır.
2. Sonra TUT, sonra SAT, sonra tedbir/KAP etiketli varlıklar. Bunların
   Trend-Risk Puanı yoktur; kendi içlerinde Optima Skoru'na göre
   sıralanırlar.
3. En altta fiyatı olmayan varlıklar.

Tabloda "Trend-Risk Puanı" ve "3A Getiri %" sütunları da gösterilir. Puan
Ana Sayfa'nınkiyle aynı hesaptan gelir, iki yerde her zaman aynıdır. Arama
kutusu puanı değiştirmez; puan her zaman kategorinin tamamına göredir.

Tek fark şu olabilir: Ana Sayfa, bir lotu varlık başına düşen paydan pahalı
olan varlığı atlayıp sıradakini alır. Böyle bir varlık kategori sayfasında
üst sırada görünüp Ana Sayfa önerisinde bulunmayabilir.

## 7.1 Hisse Detayı

- Her hissenin linki Detaylı Analiz sayfasına açılır.

- Teknik Göstergeler; Optima Skor, RSI, 1A Getiri, P/E, beta gibi
  detaylar tek bakışta görünür.

- Mum grafik, Temel Analiz Raporu ve Skor Bileşimi'ni burada
  görebilirsiniz.

### Grafiği Mouse Tekerleğiyle Kontrol Etme

Mum grafiğinin üzerinde mouse tekerleğini kullanarak gösterilen zaman
aralığını 1 hafta ile 5 yıl arasında (varlığın mevcut geçmişi neyse, o
kadar) serbestçe ayarlayabilirsiniz — en son fiyat noktası HER ZAMAN
sabit kalır, tekerlek sadece ne kadar geriye gideceğinizi büyütüp
küçültür. Grafiğin altında, o an gösterilen tarih aralığı ve gün
sayısı canlı olarak görüntülenir.

Sayfa ilk açıldığında tekerlek grafiği DEĞİL, sayfayı kaydırır (v2.0.7.453);
böylece sayfada aşağı inerken grafik yanlışlıkla yakınlaşmaz. Yakınlaştırmak
için grafiğe bir kez TIKLAYIN; tekrar tıklayınca tekerlek yeniden sayfayı
kaydırır. Grafiğin sağ altındaki küçük etiket ("Tekerlek: Sayfa kaydırma" /
"Tekerlek: Yakınlaştırma") o an hangi modda olduğunuzu gösterir.

**Sürükleyerek kaydırma ve göstergeler (v2.0.7.460):** Grafiği fareyle
sürükleyerek geçmişe doğru kaydırabilirsiniz; fiyat, hacim ve gösterge
eksenleri o an görünen aralığa göre otomatik yeniden ölçeklenir. Grafiğin
üstündeki dört kutu ile **MA20 / MA50**, **Bollinger bantları**, **RSI paneli**
ve **MACD paneli** açılıp kapatılabilir (varsayılan: yalnız MA20 / MA50).
RSI paneli 0-100 arasında sabittir ve 30 / 70 çizgileri gösterilir; RSI, MACD
ve Bollinger, skor motorundaki tanımlarla aynıdır. Bir kutuyu değiştirdiğinizde
grafik seçilen döneme göre yeniden açılır.

Grafiğin altındaki **"Grafiği Yorumla"** düğmesi, o an görünen
dönem için otomatik bir teknik yorum üretir (hareketli ortalama
kesişimleri, destek/direnç seviyeleri, hacim onayı gibi sinyalleri
özetler) — bu bir yatırım tavsiyesi değildir, sadece grafikte
zaten görünen bilgiyi yazıya döker.

**Grafik yöntemleri ve çizim (v2.0.7.472):** Yorumun altındaki tabloda
Fibonacci, harmonik formasyonlar, Gann açıları, Andrews dirgeni, Elliott
dalgaları, pivot noktaları, destek/direnç, trend çizgisi, grafik ve mum
formasyonları, 200 günlük ortalama, Bollinger, Ichimoku, hacim profili ve
RSI/MACD sonuçları yer alır. "Kesişim" bölümü, en az üç yöntemin aynı
fiyatta buluştuğu bölgeleri gösterir. **Grafiğe çizilecek yöntemler**
kutularıyla seçtiğiniz yöntemler grafiğin üzerine çizilir; düğmeye tekrar
basınca grafik sade haline döner. "Yön" sütunu yöntemin klasik okumasıdır,
tahmin değildir ve Optima Skorunu etkilemez. TEFAS fonlarında günde tek
fiyat yayımlandığı için mum formasyonu, pivot ve Ichimoku hesaplanmaz.

<table>
<colgroup>
<col style="width: 100%" />
</colgroup>
<tbody>
<tr class="odd">
<td style="background-color:#eaf2fb;border-left:5px solid #1b6ef3;padding:14px 16px;border-radius:4px;"><p><strong>ⓘ Mobilde Tekerlek Yerine Periyot Düğmeleri</strong></p>
<p>Dokunmatik ekranlarda "mouse tekerleği" olmadığı için, grafiğin
üstündeki "Periyot" düğmeleri (1 Ay/3 Ay/6 Ay/1 Yıl/5 Yıl) her zaman
kullanılabilir kalır — masaüstünde tekerlekle, mobilde bu düğmelerle
aynı sonuca ulaşabilirsiniz. Bu davranış BIST/TEFAS/Döviz/Değerli
Madenler/Kriptolar'ın TÜMÜNDE aynıdır.</p></td>
</tr>
</tbody>
</table>

<table>
<colgroup>
<col style="width: 100%" />
</colgroup>
<tbody>
<tr class="odd">
<td style="background-color:#eaf2fb;border-left:5px solid #1b6ef3;padding:14px 16px;border-radius:4px;"><p><strong>ⓘ Veri Kaynağı</strong></p>
<p>BIST fiyatları öncelikli olarak canlı kaynaktan çekilir; erişilemezse
otomatik olarak yedek kaynağa geçilir. Gün içi fiyat değişimleri birkaç
dakika gecikmeyle sisteme yansır. (Bölüm 1.1'deki "Veri Kaynakları"
tablosuna bakınız.)</p></td>
</tr>
</tbody>
</table>

# 8. TEFAS — Yatırım Fonları

Binlerce yatırım fonunu Türkiye Elektronik Fon Alım Satım Platformu
(TEFAS) verileriyle listeler.

## 8.1 Fon Türü Filtresi

- Hisse Senedi Yoğun Fonlar

- Karma ve Değişken Fonlar

- Tahvil Fonları

- Altın ve Kıymetli Maden Fonları

- Para Piyasası ve Kısa Vadeli Fonlar

- Serbest Fonlar

## 8.2 Getiri Karşılaştırması

Her fon için 1 Aylık, 3 Aylık, 6 Aylık ve 1 Yıllık getiriler yan yana
görüntülenir — performans karşılaştırması tek bakışta yapılabilir.

## 8.3 TEFAS Detayı

Her fonun detay sayfasında Teknik Analiz raporları, Teknik Göstergeler,
Mum Grafiği, Getiri ve risk analizleri ile fon karnesi, portföy dağılımı
ve son işlem fiyatı görülebilir. Mum grafiği, BIST detay sayfasındaki
ile AYNI şekilde mouse tekerleğiyle kontrol edilir (bkz. Bölüm 7.1
"Grafiği Mouse Tekerleğiyle Kontrol Etme").

# 9. Döviz, Madenler ve Kriptolar

## 9.1 Döviz

- **63 TRY bazlı kur** izlenir: USD, EUR, GBP, CHF, JPY, AUD, CAD, NZD,
  NOK, SEK, DKK, CNY gibi ana kurların yanı sıra RUB, SAR, AED, INR,
  BRL, PLN ve daha birçok döviz.

- Ana 12 kur için zengin teknik gösterge (RSI, 1A getiri, volatilite)
  hesaplanır. Genişletilen ~51 dövizde gerçek TL fiyatı garantidir,
  ancak bazılarında teknik geçmiş veri sınırlı olabilir — bu durumda
  Optima Skoru nötr bir değerde kalır, bu bir hata değildir.

## 9.2 Madenler

- **18 maden/altın türü**: Gram Altın, Gram Gümüş, Platin, Paladyum,
  Çeyrek/Yarım/Tam Altın, Cumhuriyet Altını, Ata Altını, Gram Has Altın,
  14/18 Ayar Altın, 22 Ayar Bilezik, İkibuçuk Altın, Beşli Altın, Gremse
  Altın, Reşat Altını, Hamit Altın.

- Tüm fiyatlar doğrudan TL bazlıdır — hiçbir zaman USD üzerinden
  sentetik çevrim yapılmaz.

- **Teknik göstergeler (v2.0.7.454):** Gram Altın, Gram Gümüş, Gram Platin
  ve Çeyrek/Yarım/Tam/Cumhuriyet/Ata Altın için RSI, 1 ve 3 aylık getiri,
  60 ve 20 günlük ortalama (Trend-Risk ve SAT kuralı) Türkiye piyasasının
  1 yıllık gerçek TL geçmişinden (canlidoviz) hesaplanır. Bu kaynak
  erişilemezse uygulamanın kendi günlük TL fiyat kaydına (Ekim 2026'dan
  beri) geçilir; iki kaynak tek seride birleştirilmez. Kendi kayıt 3 aydan
  kısa olduğu sürece 3 aylık getiri ve 60 günlük ortalama boş kalır.
- Gram Has, 14/18 Ayar, 22 Ayar Bilezik, İkibuçuk, Beşli, Gremse, Reşat ve
  Hamit altınlarının hiçbir kaynakta fiyat geçmişi yoktur: yalnız güncel
  fiyat gösterilir, RSI / getiri / sinyal üretilmez (boş hücre "veri yok"
  demektir, sıfır değildir).
- Trend-Risk Puanı yalnız Trend-Risk'e uygun (AL) varlıklara verilir;
  bir maden düşüş trendindeyse puanı boştur, bu eksik veri değildir.

- Değerli Madenler sayfasının en üstünde, sadece bilgi amaçlı, **Ons
  Altın (USD)** fiyatı da gösterilir. Bu değer dolar bazlıdır ve
  hesaplamalara/portföy önerilerine dahil edilmez — sadece küresel
  piyasayı takip etmek isteyenler için bir referanstır.

## 9.3 Kriptolar

- **186 kripto para** — BtcTurk borsasında TRY paritesi bulunan
  hemen hemen tüm varlıklar otomatik olarak izlenir (liste, borsa yeni
  parite ekledikçe/kaldırdıkça kendini günceller).

- Fiyat, RSI, getiri ve volatilite doğrudan BtcTurk'ün TL verisinden
  hesaplanır — hiçbir USD çevrimi yapılmaz.

- Bazı kripto isimleri BIST'teki bir hisse koduyla çakıştığı için
  başına "C" harfi eklenerek görüntülenir (örn. Chainlink → CLINK,
  gerçek borsa kodu yine LINK'tir). Bu, sadece uygulama içi bir
  görünüm farkıdır, işlem yaptığınız varlığı değiştirmez.

- Kripto piyasası 7/24 aktif — kâr realizasyonu uyarı sistemi hafta sonu
  sadece bu kategoride çalışır.

- Kriptoların da BIST'de olduğu gibi işlem hacimleri grafikte
  gösterilmektedir. Mum grafiği aynı BIST/TEFAS'taki gibi mouse
  tekerleğiyle kontrol edilir (bkz. Bölüm 7.1) — tek fark, Kripto 7/24
  işlem gördüğü için grafik hafta sonu da güncel kalır, diğer
  kategorilerde hafta sonu için ayrı bir bar eklenmez.

# 10. Halka Arz — Yaklaşan ve Devam Eden IPO'lar

Bu sayfa, Borsa İstanbul'da halka arz süreci devam eden veya yakında
başlayacak şirketleri, KAP (Kamuyu Aydınlatma Platformu) üzerinden
otomatik olarak takip eder. Şirketin resmi Fiyat Tespit Raporu
yayınlandığında, sistem bu raporu otomatik indirip analiz eder.

## 10.1 Tablo Sütunları

| **Sütun**               | **Açıklama**                                                                                  |
|-------------------------|-----------------------------------------------------------------------------------------------|
| Tarih                   | KAP bildirim tarihi                                                                           |
| Kod                     | Şirketin işlem göreceği/görecek sembol                                                        |
| Şirket                  | Şirket unvanı                                                                                 |
| Durum                   | Sürecin aşaması (örn. "Onaylandı, Talep Toplanıyor", "Yakında")                               |
| Arz Fiyatı (TL)         | Fiyat Tespit Raporu'nda belirlenen halka arz fiyatı                                           |
| İskonto (%)             | Arz fiyatının, bağımsız değerleme yöntemlerine göre hesaplanan "gerçek değer"e göre iskontosu |
| Graham Değeri (TL)      | Benjamin Graham'ın klasik formülüyle hesaplanan bağımsız değer tahmini                        |
| Çarpan Bazlı Değer (TL) | Sektör çarpanlarına göre hesaplanan bağımsız değer tahmini                                    |
| Rapor                   | Fiyat Tespit Raporu'nun KAP'taki orijinaline link                                             |

## 10.2 Arz Fiyatı Renklendirmesi Nasıl Okunur?

"Arz Fiyatı" hücresi, Graham Değeri ve Çarpan Bazlı Değer ile
karşılaştırılarak otomatik renklendirilir:

- Yeşil — Arz fiyatı, bağımsız değerleme yöntemlerinin altında;
  potansiyel olarak cazip bir iskontoya işaret eder.

- Sarı — Arz fiyatı, bağımsız değerlemeye yakın; belirgin bir iskonto
  veya prim yok.

- Kırmızı — Arz fiyatı, bağımsız değerlemenin üzerinde; prim ödeniyor
  olabilir.

<table>
<colgroup>
<col style="width: 100%" />
</colgroup>
<tbody>
<tr class="odd">
<td style="background-color:#fff4e5;border-left:5px solid #e08a00;padding:14px 16px;border-radius:4px;"><p><strong>⚠ Bu Bir Yatırım Tavsiyesi Değildir</strong></p>
<p>Graham Değeri ve Çarpan Bazlı Değer, sadece raporda açıklanan
finansal verilerden matematiksel olarak türetilen tahminlerdir. Sayfada
hiçbir şirkete özel getiri beklentisi belirtilmez — yalnızca geçmiş
halka arzların ilk gün ortalama istatistikleri gösterilir.</p></td>
</tr>
</tbody>
</table>

## 10.3 Bazı Şirketlerde Graham/Çarpan Değeri Neden Boş?

Fiyat Tespit Raporları KAP'ta genellikle taranmış (OCR gerektiren) PDF
formatında yayınlanır. Bazı raporların görüntü kalitesi düşük olduğunda,
sistem yanlış bir rakam üretip sizi yanıltmaktansa, o alanı bilinçli
olarak boş bırakır. Bu, bir hata değil, güvenlik önlemidir.

## 10.4 "Zorla Yenile" Butonu

Sistem, Fiyat Tespit Raporlarını her gece otomatik olarak arka planda
işler. Yeni bir rapor yayınlandığında veya bir önceki işlemede hata
oluştuğunda, bu butonla manuel olarak yeniden işleme tetiklenebilir.
Buton, daha önce başarıyla işlenmiş kayıtları atlayıp sadece
eksik/hatalı olanları tekrar dener.

Başarıyla çıkarılan değerler kalıcı bir katmanda (veritabanı) saklanır:
uygulama yeniden başlasa bile daha önce hesaplanmış Arz Fiyatı, İskonto,
Graham ve Çarpan değerleri kaybolmaz, ilk açılışta otomatik geri gelir.

## 10.5 Şirket Borsada İşlem Görmeye Başlayınca Ne Olur?

Bir şirket halka arz sürecini tamamlayıp fiilen Borsa İstanbul'da işlem
görmeye başladığında (BIST Halka Arz Endeksi'ne — XHARZ'a — resmen
girdiğinde), sistem bunu otomatik olarak algılar: şirket hem **BIST
sayfasında** canlı fiyat/skor almaya başlar, hem de bu **Yaklaşan Halka
Arzlar** listesinden kendiliğinden düşürülür. Manuel bir işlem
gerekmez; aynı şirketi iki ayrı sayfada görmezsiniz.

# 11. Temettü Takip

BIST Temettü Endeksi (XTMTU) üyesi — düzenli nakit temettü dağıtan —
şirketleri, temettü getirisi ve fiyat momentumunu bir arada göstererek
karşılaştırmanızı sağlar.

## 11.1 Tablo Sütunları

| **Sütun**               | **Açıklama**                                          |
|-------------------------|-------------------------------------------------------|
| Ticker / Şirket         | Varlık sembolü ve unvanı                              |
| Fiyat (₺)               | Son kapanış fiyatı                                    |
| Temettü/Hisse (₺)       | Hisse başına ödenen/duyurulan brüt temettü tutarı     |
| Temettü Verimi %        | Temettü/Hisse ÷ Fiyat × 100                           |
| Ex-Date                 | Haklardan düşme tarihi (bkz. 11.2)                    |
| Durum                   | YAKLAŞIYOR (ex-date bugün/ileride) veya GEÇTİ (ex-date geçmişte) |
| Sıklık                  | Temettü ödeme sıklığı (Yıllık, Yarı Yıllık vb.)       |
| 1A Getiri %             | Son 1 aylık fiyat getirisi                            |
| Optima Skor             | TrendSurf Optima bileşik puanı                        |
| Tahmini Toplam Getiri % | 1 Aylık Momentum + Temettü Verimi (kaba bir gösterge) |
| KAP                     | Şirketin KAP sayfasına link                           |

## 11.2 Ex-Date Nedir, Neden Önemli?

Ex-Date (haklardan düşme tarihi), temettüyü almak için hisseye en geç ne
zamana kadar sahip olmanız gerektiğini belirtir. Temettüyü almak için
hisseye bu tarihten önceki gün kapanışında sahip olunması gerekir;
ex-date'te veya sonrasında yapılan alım, o dönemin temettüsünü kaçırır.

Veri kaynağının doğası gereği (yfinance), bir şirket bu yıl için henüz
yeni bir temettü açıklamadıysa Ex-Date alanı **geçen yıla ait son
bilinen tarihi** gösterebilir — bu bir hata değil, veri kaynağının
sınırıdır. Tablo, yaklaşan (gelecekteki) tarihleri en yakından en uzağa,
ardından geçmiş tarihleri en yeniden en eskiye sıralar; **Durum**
sütunundaki yeşil "Yaklaşıyor" / gri "Geçti" etiketi hangisinin
güncel olduğunu bir bakışta gösterir.

<table>
<colgroup>
<col style="width: 100%" />
</colgroup>
<tbody>
<tr class="odd">
<td style="background-color:#eafaf1;border-left:5px solid #1fa35a;padding:14px 16px;border-radius:4px;"><p><strong>✓ Turuncu Vurgu</strong></p>
<p>Ex-Date'e 14 gün veya daha az kalan satırlar tabloda turuncu renkle
vurgulanır — bu, "harekete geçmeniz gereken" bir zaman penceresine
işaret eder.</p></td>
</tr>
</tbody>
</table>

## 11.3 Bu Tabloyu Nasıl Kullanabilirsiniz? — Üç Yöntem

- **1. Temettü geliri hesabı:** Bütçe × Temettü Verimi % = o
  hisseye yatırılırsa yıllık beklenen brüt nakit temettü tutarı (stopaj
  bu hesaba dahil değildir, ayrıca düşülmelidir).

- **2. Ex-date takvimi:** Yaklaşan (turuncu vurgulu) ve yüksek verimli
  satırları filtreleyerek, o ayki temettü hakkını kaçırmadan almak
  istediğiniz hisselerin bir listesini çıkarabilirsiniz.

- **3. Kalite filtresi:** Sadece en yüksek Temettü Verimi %'ne bakmak
  yanıltıcı olabilir — bazen düşen fiyat verimi yapay olarak şişirir.
  Optima Skor ve 1A Getiri sütunlarıyla birlikte değerlendirin.

# 12. Makro Göstergeler

MKK Veri Analiz Platformu (vap.org.tr) bağlantıları ve özet veriler.

- Genel Bakış

- Yaş Grupları Analizi

- Yerli / Yabancı Yatırımcı Dağılımı

- BIST Endeks Bazlı Portföy

- Finansal Oranlar

- REKS Risk İştahı Endeksi

- MKK Aylık Bülteni

Her karta tıklayınca ilgili VAP sayfası yeni sekmede açılır.

# 13. SonDakika Haberleri — Beklenti Modu

Bu sayfa, dünya ve Türkiye piyasalarını etkileyebilecek büyük
gelişmeleri (jeopolitik krizler, merkez bankası kararları, petrol arz
şokları gibi) otomatik olarak izler ve önemli bulduklarını size
onayınıza sunar — onayladıklarınız Optima Skoru hesaplamanıza dahil
edilir.

## 13.1 Nasıl Çalışır?

Arka planda çalışan bir sistem, çok sayıda haber kaynağını sürekli
tarar ve önceden tanımlı kalıplara (örn. "jeopolitik risk",
"petrol arz sorunu", "Fed faiz sürprizi") uyan haberleri yapay zekâ
ile doğrular. Bir haber şu ÜÇ ŞARTI birden karşılamadıkça size
pop-up olarak GÖSTERİLMEZ:

1.  **Önem derecesi Yüksek olmalı** — Düşük/Orta önemdeki tespitler
    hiçbir zaman pop-up olarak gösterilmez.

2.  **Birden fazla kaynaktan teyit edilmiş olmalı** — aynı olay,
    farklı bir haber kaynağı tarafından son 24 saat içinde de
    bildirilmiş olmalı. Tek kaynaktan gelen bir haber bu şartı
    karşılamaz.

3.  **İstatistiksel dayanağı olan bir kalıba uymalı** — sistem, hangi
    olay türlerinin geçmişte piyasalar üzerinde ölçülebilir etkisi
    olduğunu bilir; henüz araştırılmamış kalıplar pop-up
    üretmez.

## 13.2 Aynı Olay İçin Tek Pop-up

Aynı olayı bildiren onlarca farklı haber kaynağı olabilir (örn. bir
jeopolitik krizle ilgili 20 ayrı haber sitesi). Sistem bunların
HEPSİNİ AYRI AYRI göstermez — aynı olaya ait tüm haberler TEK bir
pop-up'ta birleştirilir, diğer kaynaklar "şu kaynaklar da teyit etti"
listesinde görünür. Bir olayı reddettiğinizde, o olay 24 saat boyunca
tekrar önünüze çıkmaz (yeni bir haber makalesiyle gelse bile).

## 13.3 Onayla / Reddet Ne Yapar?

- **Onayla:** Bu tespit, SİZİN Optima Skor hesaplamanıza dahil edilir
  (diğer kullanıcıları etkilemez — her abone kendi kararını verir).
  Etki, tespitin geçerlilik süresi (varsayılan 48 saat) boyunca
  sürer, sonra otomatik olarak düşer.

- **Reddet:** Bu tespit sizin skorunuzu HİÇ etkilemez.

- **Tümünü Onayla:** Sadece yukarıdaki üç şartı (Yüksek önem + çoklu
  kaynak teyidi + istatistiksel dayanak) karşılayan tespitleri tek
  tıkla onaylar — şartları karşılamayanlar otomatik reddedilir.

- **Tümünü Reddet:** Bekleyen TÜM tespitleri (şart aramaksızın) tek
  tıkla reddeder.

## 13.4 Kalıp Yönetimi — Kendi Etki Puanlarınız

Abonelik sayfasının sonundaki **Kalıp Yönetimi (Beklenti Modu)**
bölümünde her haber türünün (kalıbın) Değerli Maden, Döviz, BIST ve
Kripto skorlarınızı kaç puan artıracağını ya da azaltacağını siz
belirlersiniz. Bu ayarlar SİZE ÖZELDİR, diğer aboneleri etkilemez.

- **Puanlarımı Kaydet:** Girdiğiniz puanlar, onayladığınız haberlerde
  kullanılır. 0 etkisiz demektir.

- **Başlangıç puanlarına dön:** Kendi puanlarınızı siler, uygulamanın
  başlangıç puanlarını kullanır.

- **Bu kalıp benim için açık:** Kapatırsanız o türden haberler size
  sorulmaz ve skorunuzu etkilemez.

<table>
<colgroup>
<col style="width: 100%" />
</colgroup>
<tbody>
<tr class="odd">
<td style="background-color:#eaf2fb;border-left:5px solid #1b6ef3;padding:14px 16px;border-radius:4px;"><p><strong>ⓘ Aynı Olay İçin Puan İki Kez Eklenmez</strong></p>
<p>Aynı olaya ait birden fazla tespiti onaylasanız bile (örn. iki farklı
haberin aynı kalıba düşmesi), Optima Skor ayarlaması SADECE BİR KEZ
uygulanır — en yüksek şiddetli olan geçerli sayılır. Toplu onayı
güvenle kullanabilirsiniz.</p></td>
</tr>
</tbody>
</table>

# 14. Abonelik — Profil ve Hesap Ayarları

Bu sayfa, hesabınızla ilgili kişisel ayarları tek bir yerde toplar.

## 14.1 Profil ve İletişim Bilgileri

Ad Soyad ve telefon numaranızı buradan güncelleyebilirsiniz.
E-posta adresiniz giriş kimliğiniz olduğu için bu sayfadan
değiştirilemez — değiştirmeniz gerekiyorsa yöneticiyle iletişime
geçmeniz gerekir.

## 14.2 Şifre Değiştirme

Mevcut şifrenizi girip en az 6 karakterlik yeni bir şifre
belirleyebilirsiniz.

## 14.3 Otomatik Haber Tespiti — Aktif Onaylarınız

Bölüm 13'te (SonDakika Haberleri) onayladığınız, hâlâ geçerlilik
süresi dolmamış tüm haber etkilerinin bir özetini burada görürsünüz.
**"Varsayılan Skor"** düğmesi, aktif onaylarınızın TÜMÜNÜ tek tıkla
geri çeker — Optima Skorunuz anında haber etkisi olmayan (varsayılan)
haline döner. Bu SADECE sizin hesabınızı etkiler, geçmiş kayıtlar
silinmez ve diğer abonelerin kendi onayları değişmez.

# 15. Terimler Sözlüğü — Değerler Ne Anlama Gelir?

Bu bölüm, uygulama genelinde karşınıza çıkan sayısal göstergelerin ne
ölçtüğünü ve nasıl okunması gerektiğini açıklar.

| **Terim**                                                  | **Anlamı**                                                                                                                                                                                                                                                         |
|------------------------------------------------------------|--------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------|
| Optima Skoru                                               | 0-100 arası genel durum ve uyarı puanı: RSI bölgesi, 1 aylık getiri, oynaklık ve (BIST'te) temel analiz; tedbir, KAP uyarısı ve kısa geçmiş skoru düşürür (bkz. 3.5). Sinyali ve Ana Sayfa seçimini belirlemez; seçim Trend-Risk'tendir.                     |
| RSI (Göreceli Güç Endeksi)                                 | 0-100 arası bir momentum göstergesi. 30'un altı "aşırı satım" (fiyat aşırı düşmüş olabilir), 70'in üzeri "aşırı alım" (fiyat aşırı yükselmiş olabilir) bölgesi sayılır. Tek başına alım/satım sinyali değildir, diğer göstergelerle birlikte değerlendirilmelidir. |
| MACD                                                       | İki farklı hareketli ortalamanın (genelde 12 ve 26 günlük) farkına dayanan bir trend/momentum göstergesi. MACD çizgisinin sinyal çizgisini yukarı kesmesi genelde yükseliş, aşağı kesmesi düşüş sinyali olarak yorumlanır.                                         |
| MA20 / MA50                                                | Son 20 veya 50 günün ortalama kapanış fiyatı (hareketli ortalama). Fiyat bu ortalamaların üzerindeyse kısa/orta vadeli trend yukarı, altındaysa aşağı yönlü kabul edilir.                                                                                          |
| 52 Haftalık Yüksek/Düşük                                   | Son bir yıl içinde görülen en yüksek ve en düşük fiyat. Güncel fiyatın bu aralıktaki konumu, varlığın "ucuz mu pahalı mı" olduğuna dair kaba bir fikir verir.                                                                                                      |
| 1A Getiri %                                                | Son 1 aylık fiyat değişim yüzdesi. Kısa vadeli momentumu gösterir.                                                                                                                                                                                                 |
| P/E (Fiyat/Kazanç Oranı)                                   | Hisse fiyatının, şirketin hisse başına kârına bölünmesiyle bulunur. Düşük P/E genellikle "ucuz", yüksek P/E "pahalı veya büyüme beklentisi yüksek" olarak yorumlanır — sektörler arası doğrudan kıyaslama yanıltıcı olabilir.                                      |
| Beta                                                       | Bir hissenin piyasa (endeks) hareketlerine göre oynaklığı. Beta \> 1 endeksten daha oynak, Beta \< 1 endeksten daha az oynak demektir.                                                                                                                             |
| Graham Değeri                                              | Benjamin Graham'ın klasik "içsel değer" formülüyle (hisse başına kâr ve büyüme oranı temelli) hesaplanan bağımsız bir değer tahmini. Halka Arz sayfasında Arz Fiyatı ile karşılaştırılır.                                                                          |
| Çarpan Bazlı Değer                                         | Sektördeki benzer şirketlerin ortalama çarpanlarına (F/K, PD/DD vb.) göre hesaplanan bağımsız bir değer tahmini.                                                                                                                                                   |
| İskonto %                                                  | Arz fiyatının, bağımsız değerleme tahminlerine göre ne kadar ucuz veya pahalı olduğunu gösteren yüzde fark.                                                                                                                                                        |
| Temettü Verimi %                                           | Hisse başına temettü tutarının, güncel fiyata bölünmesiyle bulunur. Sadece fiyat artışından değil, düzenli nakit dağıtımından elde edilen getiriyi ölçer.                                                                                                          |
| Ex-Date                                                    | Temettü hakkının düştüğü tarih. Bu tarihten önceki günün kapanışında hisseye sahip olunması, o dönemin temettüsünü almak için gereklidir.                                                                                                                          |
| K/Z (TL) ve K/Z %                                          | Portföyünüzdeki bir pozisyonun mutlak (TL) ve yüzdesel kâr/zararı. Güncel değer ile alış maliyeti arasındaki farktır.                                                                                                                                              |
| Peak (Tepe Fiyat)                                          | Kâr realizasyonu uyarı sisteminin izlediği, bir varlığın şimdiye kadar gördüğü en yüksek fiyat. Bu tepeden belirlediğiniz oranda düşüş olduğunda uyarı tetiklenir.                                                                                                 |
| Sinyal (Al / Tut-İzle / Sat) | Trend-Risk kuralından gelir: Sat, fiyat 20 günlük ortalamanın %2'den fazla altına indiğinde (önce bu koşula bakılır); Al, fiyat 60 günlük ortalamanın üstünde ve 3 aylık getiri pozitifken; diğer durumlarda Tut-İzle. Ayrıntı için bkz. Bölüm 3.2.                                                                                                                                          |

# 16. Sıkça Sorulan Sorular

### Veriler ne sıklıkla güncellenir?

BIST fiyat ve skorları seans saatlerinde (hafta içi 10:00-18:30)
yaklaşık 15 dakikada bir; döviz, maden ve kripto 7/24 yaklaşık 15
dakikada bir; TEFAS fonları her akşam NAV açıklandıktan sonra günde bir
kez güncellenir. Temel analiz verileri (P/E, temettü vb.) gece
yenilenir. Halka Arz gibi daha az sık değişen veriler birkaç saatlik
önbellekten gelir.

### Portföy verilerim kayboldu, neden?

Portföyünüz güvenli bir veritabanında saklanır, kaybolmaz. Çıkış yapıp
tekrar giriş yapmayı deneyin; sorun devam ederse sistem yöneticisiyle
iletişime geçin.

### Kâr realizasyonu uyarısı ne kadar gecikmeyle gelir?

Sisteminizin kontrol sıklığı ayarına bağlı olarak, tetiklenmeden mail
gelene kadar birkaç dakika ile bir saat arası gecikme olabilir.

### Aynı varlık için defalarca mail alabilir miyim?

Uyarı tekrar modunuza bağlıdır: "Peak Kırıldıkça" modunda aynı tepe için
bir kez, yeni bir tepe oluşursa tekrar gelir.

### Fırsat Radarı'ndan alarm geldi — hemen almalı mıyım?

Hayır. Alarm bir "al" sinyali değil, bir inceleme davetidir; skor
geçmişe bakar ve şirket haberlerini görmez. Ayrıntı için Bölüm 6'ya
bakın.

### Hafta sonu BIST hissem düşse mail gelir mi?

Hayır. Hafta sonu piyasalar kapalı olduğu için sadece kripto varlıklar
için kontrol yapılır.

### Düşüş eşiğini çok düşük yaparsam ne olur?

Mail kutunuz sık uyarılarla dolabilir. %2'nin altındaki değerler
önerilmez.

### Uygulama yavaş açılıyor?

Uzun süre kullanılmayınca sistem uyku moduna geçebilir; ilk açılış 1-2
dakika sürebilir, sonrası hızlanır.

### Ana Sayfa'daki tablo mobilde neden farklı görünüyor?

Tablo, telefon ekranlarında otomatik olarak tek sütunlu bir görünüme
geçer; tüm bilgiler yine de erişilebilir durumdadır.

### Halka Arz sayfasında bazı satırlarda Graham/Çarpan değeri neden yok?

İlgili şirketin Fiyat Tespit Raporu düşük kaliteli/taranmış bir belge
olduğunda, sistem yanlış rakam üretmemek için bu alanı bilinçli olarak
boş bırakır.

### Veri kaynağı güvenilir mi?

Her varlık sınıfı için birden fazla yedek kaynak kullanılır; birincil
kaynaktan veri alınamazsa sistem otomatik olarak yedek kaynağa geçer.
