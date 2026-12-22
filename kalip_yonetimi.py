# -*- coding: utf-8 -*-
"""
TrendSurf Optima - Kalıp Yönetimi (Beklenti Modu), Abonelik sayfası bölümü (kalip_yonetimi.py)
v2.0.7.471 (22 Aralık 2026, Bahri'nin talebi: "TV'de de bu ayarların abonelik sayfasına geçmesini isterim ... her bir
kullanıcının onayladığı kalıp oranları kendisine özel olmalı, diğerlerini etkilememelidir. Kullanıcılara da açık olmalıdır").
Eskiden admin.py'deydi ve puanlar ORTAKTI. Artık:
  - Kişisel (herkes, tablo kullanici_kalip_ayar): kalıbı kendisi için açma/kapama, kategori puanları.
  - Ortak (yalnız yönetici; haber taraması herkes için tek): anahtar kelimeler, taramayı durdurma, istatistiksel dayanak,
    kalıp ekleme/silme ve kendi puanını girmemiş kullanıcıların başlangıç puanı (haber_kalip_etki).
Kişisel kaydı olmayan kullanıcı başlangıç puanlarını kullanır: geçişte kimsenin skoru değişmez.
"""
import pandas as pd
import streamlit as st

KATEGORILER = ["MADEN", "DOVIZ", "BIST", "KRIPTO"]
KATEGORI_ADI = {"MADEN": "Değerli Maden", "DOVIZ": "Döviz", "BIST": "BIST", "KRIPTO": "Kripto"}
PUAN_SINIR = 20.0

KAYNAKCA = """
**Temel Metodoloji**
- MacKinlay, A.C. (1997). "Event Studies in Economics and Finance." *Journal of Economic Literature*, 35(1), 13-39.

**Jeopolitik Risk**
- Caldara, D., & Iacoviello, M. (2022). "Measuring Geopolitical Risk." *American Economic Review*, 112(4), 1194-1225.
- Akçayır, Ö. (2023). "Ulusal Riskler, Jeopolitik Riskler ve Küresel Belirsizliklerin Türk Lirasının Değeri Üzerindeki Etkileri." *Alanya Akademik Bakış*, 7(2), 649-669.
- "Türkiye'nin Jeopolitik Riskinin Borsa İstanbul Endeks Getirileri Üzerine Etkisinin İncelenmesi" (dergipark.org.tr) - jeopolitik risk endeksindeki 1 birimlik artış BIST100 getirilerini ~%4 azaltıyor.

**Petrol Şokları**
- Kilian, L. (2009). "Not All Oil Price Shocks Are Alike: Disentangling Demand and Supply Shocks in the Crude Oil Market." *American Economic Review*, 99(3), 1053-1069.

**Merkez Bankası Sürprizleri**
- Kuttner, K.N. (2001). "Monetary Policy Surprises and Interest Rates: Evidence from the Fed Funds Futures Market." *Journal of Monetary Economics*, 47(3), 523-544.
- Gürkaynak, R.S., Sack, B., & Swanson, E.T. (2005). "Do Actions Speak Louder Than Words?" *International Journal of Central Banking*, 1(1), 55-93.

**Kredi Notu Değişiklikleri**
- Kaminsky, G., & Schmukler, S.L. (2002). "Emerging Market Instability: Do Sovereign Ratings Affect Country Risk and Stock Returns?" *World Bank Economic Review*, 16(2), 171-195.
"""


# ── Kişisel ayarın skora yansıması (app.py kullanır) ─────────────────────────
@st.cache_data(ttl=300, show_spinner=False)
def kisisel_ayarlar(kullanici_id) -> dict:
    """{kalip_key: {"aktif": bool, "puan": {kategori: puan} | None}}. 5 dakika önbellek (her etkileşimde yeni Supabase
    bağlantısı açılmasın); kaydedince temizlenir. Kullanıcı başına ayrı önbellek."""
    if not kullanici_id:
        return {}
    from db import get_kullanici_kalip_ayarlari
    return get_kullanici_kalip_ayarlari(kullanici_id)


def kisisel_tablo(ortak: dict, ayarlar: dict) -> dict:
    """Ortak etki tablosu {kalip: {kategori: puan}} + kişisel ayarlar -> kullanıcının tablosu. Kendisi için kapattığı kalıp
    tabloya girmez; kendi puanı varsa ortak puanın yerine geçer (0 = etkisiz). `ortak` değiştirilmez."""
    sonuc = {}
    for kk, etkiler in ortak.items():
        a = ayarlar.get(kk) or {}
        if not a.get("aktif", True):
            continue
        puan = a.get("puan")
        sonuc[kk] = dict(etkiler) if puan is None else {k: float(v) for k, v in puan.items() if k in KATEGORI_ADI and float(v) != 0}
    return sonuc


def kapali_kaliplar(ayarlar: dict) -> set:
    return {kk for kk, a in ayarlar.items() if not a.get("aktif", True)}


# ── Arayüz ───────────────────────────────────────────────────────────────────
def _puan_metni(v):
    return f"{v:+.1f}".replace(".", ",") if v else "-"


def _ortak_degisti():
    st.cache_data.clear()          # ortak tanım değişti: app.py'nin kalıp önbelleği de yenilensin
    st.rerun()


def _kisisel_kaydet(uid, kk, aktif, puan):
    from db import kullanici_kalip_ayar_kaydet
    tamam = kullanici_kalip_ayar_kaydet(uid, kk, aktif, puan)
    kisisel_ayarlar.clear()
    st.session_state["_kalip_mesaj"] = (tamam, "Kaydedildi." if tamam else "Kaydedilemedi - veritabanı hatası. Tekrar deneyin.")
    st.rerun()


def render(user):
    from db import get_kaliplar
    uid, yonetici = user["id"], bool(user.get("is_admin"))
    st.subheader("Kalıp Yönetimi (Beklenti Modu)")
    st.caption(
        "Haber türlerinin (kalıpların) Optima Skorunuzu nasıl etkileyeceğini burada belirlersiniz. Puanlar ve açık/kapalı "
        "ayarı SİZE ÖZELDİR, diğer aboneleri etkilemez. Bir puan, yalnızca siz o haberi onayladığınızda uygulanır.")
    mesaj = st.session_state.pop("_kalip_mesaj", None)
    if mesaj:
        (st.success if mesaj[0] else st.error)(mesaj[1])

    kaliplar = get_kaliplar(sadece_aktif=not yonetici)
    if not kaliplar:
        st.info("Henüz hiç kalıp yok.")
    ayarlar = kisisel_ayarlar(uid)

    if kaliplar:
        st.markdown("**Kalıp ve Kategori Etki Tablosu**")
        satirlar = []
        for k in kaliplar:
            a = ayarlar.get(k["kalip_key"]) or {}
            puan = k["etkiler"] if a.get("puan") is None else a["puan"]
            ek = (" (tarama kapalı)" if not k["aktif"] else "") + (" (sizin için kapalı)" if not a.get("aktif", True) else "")
            satirlar.append({"Kalıp": k["ad"] + ek, **{KATEGORI_ADI[kat]: _puan_metni(puan.get(kat)) for kat in KATEGORILER},
                             "Puan": "Sizin" if a.get("puan") is not None else "Başlangıç"})
        st.dataframe(pd.DataFrame(satirlar), width="stretch", hide_index=True)
        st.caption(
            "Artı puan o kategorinin Optima Skorunu artırır, eksi puan azaltır, '-' etkisiz demektir. Gösterilen değer HAM "
            "puandır; uygulanırken Şiddet (Düşük/Orta/Yüksek) ve Risk Toleransı çarpanlarıyla ölçeklenir.")

    with st.expander("Akademik Kaynakça"):
        st.caption("Beklenti Modu'ndaki kalıpların dayandığı olay-tepki (event study) yaklaşımının akademik kökenleri. "
                   "Puanların kendisi bizim seçimimizdir, bu çalışmalardan ölçülmüş değer değildir.")
        st.markdown(KAYNAKCA)

    for k in kaliplar:
        with st.expander(k["ad"] + ("" if k["aktif"] else "  (tarama kapalı)")):
            _detay(k, ayarlar.get(k["kalip_key"]) or {}, uid, yonetici)

    if yonetici:
        with st.expander("Yeni Kalıp Ekle (yalnız yönetici)"):
            _yeni_kalip()


def _detay(k, ayar, uid, yonetici):
    kk = k["kalip_key"]
    aktif, kendi = ayar.get("aktif", True), ayar.get("puan")
    yeni = st.toggle("Bu kalıp benim için açık", value=aktif, key=f"kalip_acik_{kk}",
                     help="Kapalıysa bu türden haberler size sorulmaz ve skorunuzu etkilemez. Diğer aboneler etkilenmez.")
    if yeni != aktif:
        _kisisel_kaydet(uid, kk, yeni, kendi)
    st.caption(k["aciklama"] or "(açıklama yok)")

    st.markdown("**Kategori Etki Puanları (size özel)**")
    st.caption(f"Artı = Optima Skoru artar, eksi = azalır, 0 = etkisiz (en çok {PUAN_SINIR:.0f}).")
    gecerli = k["etkiler"] if kendi is None else kendi
    # anahtar, kayıtlı değeri taşır: kaydedince / başlangıca dönünce kutular yeni değerle açılır
    iz = "_".join(f"{float(gecerli.get(kat, 0)):g}" for kat in KATEGORILER)
    with st.form(f"kalip_puan_{kk}_{iz}"):
        kutular = st.columns(4)
        girilen = {}
        for i, kat in enumerate(KATEGORILER):
            girilen[kat] = kutular[i].number_input(KATEGORI_ADI[kat], value=max(-PUAN_SINIR, min(PUAN_SINIR, float(gecerli.get(kat, 0.0)))),
                                                   min_value=-PUAN_SINIR, max_value=PUAN_SINIR, step=0.5, key=f"kalip_etki_{kk}_{kat}_{iz}")
        kaydet = st.form_submit_button("Puanlarımı Kaydet")
        herkese = st.form_submit_button("Başlangıç puanı olarak kaydet (kendi puanını girmemiş herkes için)") if yonetici else False
    if kaydet:
        _kisisel_kaydet(uid, kk, aktif, girilen)
    if herkese:
        from db import kalip_etki_kaydet
        for kat, puan in girilen.items():
            kalip_etki_kaydet(kk, kat, puan)
        _ortak_degisti()
    if kendi is not None:
        st.caption("Başlangıç puanları: " + ", ".join(f"{KATEGORI_ADI[kat]} {_puan_metni(k['etkiler'].get(kat))}" for kat in KATEGORILER))
        if st.button("Başlangıç puanlarına dön", key=f"kalip_sifirla_{kk}"):
            _kisisel_kaydet(uid, kk, aktif, None)

    st.markdown("**Anahtar kelimeler**")
    if not yonetici:
        for dil, ad in (("tr", "Türkçe"), ("en", "İngilizce")):
            if k["kelimeler"].get(dil):
                st.caption(f"{ad}: " + ", ".join(k["kelimeler"][dil]))
        st.caption("Haber taraması herkes için ortak olduğundan kelimeleri yalnızca yönetici değiştirebilir.")
        return
    _ortak_ayarlar(k)


def _ortak_ayarlar(k):
    """Yalnız yönetici: tüm aboneleri etkileyen ayarlar (kelimeler, tarama, istatistiksel dayanak, silme)."""
    from db import (kalip_aktif_durum_degistir, kalip_istatistiksel_dayanak_ayarla, kalip_kelime_ekle, kalip_kelime_sil, kalip_sil)
    kk = k["kalip_key"]
    st.caption(
        "ORTAK AYAR: buradan sonrası tüm aboneleri etkiler ve en geç 10 dakika içinde (bir sonraki haber taraması) devreye girer. "
        "Kelime sınırına saygılı eşleşme kullanılır: Türkçe kelimeler ekleriyle (savaş, savaşı, savaşta), İngilizce kelimeler "
        "yalnız çoğuluyla eşleşir.")
    for dil, ad in (("tr", "Türkçe"), ("en", "İngilizce")):
        st.caption(ad)
        kelimeler = k["kelimeler"].get(dil, [])
        if kelimeler:
            kol = st.columns(4)
            for i, kel in enumerate(kelimeler):
                if kol[i % 4].button(f"Sil: {kel}", key=f"kalip_kel_sil_{kk}_{dil}_{i}", width="stretch"):
                    kalip_kelime_sil(kk, dil, kel)
                    _ortak_degisti()
        with st.form(f"kalip_kel_form_{kk}_{dil}", clear_on_submit=True):
            c1, c2 = st.columns([3, 1])
            kelime = c1.text_input("Yeni kelime", key=f"kalip_yeni_kel_{kk}_{dil}", label_visibility="collapsed", placeholder=f"{ad} kelime ekle...")
            if c2.form_submit_button("Ekle", width="stretch") and kelime.strip():
                kalip_kelime_ekle(kk, dil, kelime.strip())
                _ortak_degisti()

    tarama = st.toggle("Haber taraması açık (herkes için)", value=k["aktif"], key=f"kalip_tarama_{kk}")
    if tarama != k["aktif"]:
        kalip_aktif_durum_degistir(kk, tarama)
        _ortak_degisti()
    # v2.0.7.194: yalnız gerçek akademik/tarihsel dayanağı olan kalıplar "Tümünü Onayla" ile toplu onaylanabilir.
    dayanak = st.toggle("İstatistiksel/akademik dayanağı var (toplu onaya uygun)", value=k.get("istatistiksel_dayanak", False), key=f"kalip_dayanak_{kk}",
                        help="Yalnız bu işaretli kalıpların tespitleri 'Tümünü Onayla (kriterleri karşılayanlar)' ile toplu onaylanabilir. "
                             "Yalnız gerçek bir akademik makale ya da tarihsel örnekle desteklenen kalıpları işaretleyin.")
    if dayanak != k.get("istatistiksel_dayanak", False):
        kalip_istatistiksel_dayanak_ayarla(kk, dayanak)
        _ortak_degisti()

    if st.button("Bu Kalıbı Kalıcı Olarak Sil", key=f"kalip_sil_btn_{kk}"):
        st.session_state[f"kalip_sil_onay_{kk}"] = True
    if st.session_state.get(f"kalip_sil_onay_{kk}"):
        st.warning(f"'{k['ad']}' kalıbı, tüm kelimeleri ve bütün abonelerin bu kalıptaki puanları KALICI OLARAK silinecek. "
                   f"Bu geri alınamaz. Emin misiniz?")
        c1, c2 = st.columns(2)
        if c1.button("Evet, Sil", key=f"kalip_sil_evet_{kk}"):
            kalip_sil(kk)
            st.session_state.pop(f"kalip_sil_onay_{kk}", None)
            _ortak_degisti()
        if c2.button("Vazgeç", key=f"kalip_sil_vazgec_{kk}"):
            st.session_state.pop(f"kalip_sil_onay_{kk}", None)
            st.rerun()


def _yeni_kalip():
    st.caption("Anahtar, kod içinde kullanılan kimliktir: küçük harf, boşluksuz (örn. 'doviz_krizi'). Oluşturduktan sonra listedeki "
               "bölümünden kelime ve başlangıç puanı ekleyin; kelimesiz ya da etkisiz bir kalıp hiçbir şeyi tetiklemez.")
    anahtar = st.text_input("Anahtar", key="yeni_kalip_key")
    ad = st.text_input("Görünen ad", key="yeni_kalip_ad")
    aciklama = st.text_area("Açıklama / istatistiksel dayanak (opsiyonel)", key="yeni_kalip_aciklama")
    if st.button("Kalıbı Oluştur", key="yeni_kalip_olustur"):
        if not anahtar.strip() or not ad.strip():
            st.error("Anahtar ve ad zorunlu.")
            return
        from db import kalip_ekle
        if kalip_ekle(anahtar.strip().lower().replace(" ", "_"), ad.strip(), aciklama.strip()):
            st.session_state["_kalip_mesaj"] = (True, f"'{ad.strip()}' oluşturuldu.")
            _ortak_degisti()
        else:
            st.error("Oluşturulamadı - bu anahtar zaten kullanılıyor olabilir.")
