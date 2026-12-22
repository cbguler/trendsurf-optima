"""
TrendSurf Optima — Admin Paneli (admin.py)
"""
import streamlit as st
from db import get_conn
from auth import get_current_user

def render_admin_panel():
    user = get_current_user()
    if not user or not user["is_admin"]:
        st.error("Bu sayfaya erisim yetkiniz yok.")
        return

    st.title("Admin Paneli")

    conn = get_conn()
    users = conn.execute(
        "SELECT id, email, full_name, plan, is_active, is_admin, created_at "
        "FROM users ORDER BY created_at DESC"
    ).fetchall()
    conn.close()

    # ── Onay bekleyenler ─────────────────────────────────────────────────────
    pending = [u for u in users if not u["is_active"]]
    if pending:
        st.subheader(f"Onay Bekleyenler ({len(pending)})")
        for u in pending:
            c1, c2, c3, c4 = st.columns([3, 2, 1, 1])
            c1.write(f"**{u['full_name']}**  `{u['email']}`")
            new_plan = c2.selectbox("Plan", ["free", "pro", "premium"],
                                    key=f"plan_p_{u['id']}")
            if c3.button("Onayla", key=f"approve_{u['id']}"):
                _approve_user(u["id"], new_plan)
                st.rerun()
            if c4.button("Reddet", key=f"reject_{u['id']}"):
                _delete_user(u["id"])
                st.rerun()
        st.divider()

    # ── Tum kullanicilar ─────────────────────────────────────────────────────
    active = [u for u in users if u["is_active"]]
    st.subheader(f"Aktif Kullanicilar ({len(active)})")
    for u in active:
        c1, c2, c3, c4, c5 = st.columns([3, 2, 1, 1, 1.3])
        prefix = "[Admin] " if u["is_admin"] else ""
        c1.markdown(f"**{prefix}{u['full_name']}**  `{u['email']}`")
        new_plan = c2.selectbox(
            "Plan", ["free", "pro", "premium"],
            index=["free", "pro", "premium"].index(u["plan"]),
            key=f"plan_a_{u['id']}"
        )
        if c3.button("Kaydet", key=f"save_{u['id']}"):
            _update_plan(u["id"], new_plan)
            st.success("Guncellendi.")
        if not u["is_admin"] and c4.button("Sil", key=f"del_{u['id']}"):
            _delete_user(u["id"])
            st.rerun()
        # v2.0.7.254 (5 Eylul 2026, Bahri'nin talebi): abonenin uygulamayi
        # NE ZAMAN kullandigini, HANGI sayfalara baktigini, NE SURE
        # kaldigini gosteren bir istatistik butonu - her kullanicinin
        # kendi satirinda, ac/kapa (toggle) seklinde.
        _istat_key = f"_istat_ac_{u['id']}"
        if c5.button("İstatistikler", key=f"istat_btn_{u['id']}"):
            st.session_state[_istat_key] = not st.session_state.get(_istat_key, False)
        if st.session_state.get(_istat_key):
            _render_kullanici_istatistikleri(u["id"], f"{prefix}{u['full_name']}")
    st.divider()
    _render_haber_akisi_bakim()
    st.divider()
    # v2.0.7.471: Kalıp Yönetimi Abonelik sayfasına taşındı (kalip_yonetimi.py) - puanlar artık kişiye özel.
    st.caption("Kalıp Yönetimi (Beklenti Modu) artık Abonelik sayfasında.")

# ── Haber Akışı Bakımı (v2.0.7.163, Bahri'nin bulgusu, 19 Ağustos 2026 —
# "Maradona haberi yine filtreye takılan haberler arasına giriyor,
# haberler hâlâ İngilizce"): eski satırlar YAZILDIKLARI ANDA dondurulmuş
# eslesen_kalip/baslik_tr taşır - filtre/çeviri mantığı sonradan düzelse
# bile bu satırlar KENDİLİĞİNDEN yeniden değerlendirilmez. ─────────────
# ── v2.0.7.254: Kullanici Aktivite/Sayfa Ziyaret Istatistikleri ─────────────
# (Bahri'nin talebi, 5 Eylul 2026 — "abonelerin ne zaman uygulamaya
# girdiklerini, hangi sayfalara baktiklarini, ne surede kaldiklarini
# gosteren bir istatistik fonksiyonu"). Ham veri (sadece giris zamani +
# sayfa adi) app.py tarafindan her SAYFA DEGISIKLIGINDE (bkz. o dosyadaki
# not) sayfa_ziyaretleri tablosuna yaziliyor - "sure" ayri bir sutun
# DEGIL, iki ARDISIK ziyaret arasindaki fark olarak BURADA turetiliyor.
_OTURUM_BOSLUGU_DK = 30  # bu kadar dakika hicbir sayfa gorulmezse YENI oturum sayilir


def _render_kullanici_istatistikleri(user_id: int, ad: str):
    from db import kullanici_ziyaret_gecmisi
    from datetime import datetime, timedelta

    ziyaretler = kullanici_ziyaret_gecmisi(user_id, limit=500)
    if not ziyaretler:
        st.info(f"{ad} için henüz kayıtlı bir sayfa ziyareti yok.")
        return

    # Ham veri EN YENIDEN EN ESKIYE geliyor - oturum/sure hesaplamasi icin
    # KRONOLOJIK (eskiden yeniye) siraya cevir.
    def _zaman_ayristir(v):
        if isinstance(v, datetime):
            return v
        try:
            return datetime.fromisoformat(str(v))
        except Exception:
            return None

    kayitlar = []
    for z in reversed(ziyaretler):
        t = _zaman_ayristir(z.get("giris_zamani"))
        if t is not None:
            kayitlar.append({"sayfa": z.get("sayfa", "?"), "zaman": t})
    if not kayitlar:
        st.info("Ziyaret kayıtları okunamadı (zaman damgası biçimi tanınmadı).")
        return

    # Oturumlara ayir: ardisik iki ziyaret arasi > 30 dk ise YENI oturum.
    oturumlar = [[kayitlar[0]]]
    for onceki, simdi in zip(kayitlar, kayitlar[1:]):
        if simdi["zaman"] - onceki["zaman"] > timedelta(minutes=_OTURUM_BOSLUGU_DK):
            oturumlar.append([])
        oturumlar[-1].append(simdi)

    en_son = kayitlar[-1]["zaman"]
    sayfa_sayaci: dict = {}
    for k in kayitlar:
        sayfa_sayaci[k["sayfa"]] = sayfa_sayaci.get(k["sayfa"], 0) + 1
    en_cok_bakilan = sorted(sayfa_sayaci.items(), key=lambda x: -x[1])[:5]

    with st.container(border=True):
        st.markdown(f"**{ad} — Kullanım İstatistikleri**")
        _c1, _c2, _c3 = st.columns(3)
        _c1.metric("Son Giriş", en_son.strftime("%d.%m.%Y %H:%M"))
        _c2.metric("Toplam Oturum", len(oturumlar))
        _c3.metric("Toplam Sayfa Görüntüleme", len(kayitlar))

        st.caption("**En çok bakılan sayfalar:** " + ", ".join(
            f"{s} ({n})" for s, n in en_cok_bakilan))

        st.caption(
            "**Son oturumlar** (en yeniden eskiye - bir sayfada geçirilen "
            "süre, o sayfadan SONRAKİ sayfaya geçiş anına göre tahmin "
            "edilir; bir oturumun EN SON sayfasında ne kadar kalındığı "
            "bilinemez, \"— (hâlâ açık/bilinmiyor)\" olarak gösterilir).")
        for oturum in reversed(oturumlar[-10:]):
            _baslangic = oturum[0]["zaman"]
            _bitis = oturum[-1]["zaman"]
            _sure_dk = (_bitis - _baslangic).total_seconds() / 60
            with st.expander(
                f"{_baslangic.strftime('%d.%m.%Y %H:%M')} — "
                f"{len(oturum)} sayfa, ~{_sure_dk:.0f} dk"
            ):
                for i, ziyaret in enumerate(oturum):
                    if i + 1 < len(oturum):
                        _fark_dk = (oturum[i + 1]["zaman"] - ziyaret["zaman"]).total_seconds() / 60
                        _sure_metni = f"{_fark_dk:.1f} dk"
                    else:
                        _sure_metni = "— (hâlâ açık/bilinmiyor)"
                    st.write(
                        f"`{ziyaret['zaman'].strftime('%H:%M:%S')}` "
                        f"**{ziyaret['sayfa']}** — {_sure_metni}")


def _render_haber_akisi_bakim():
    from db import haber_akisi_ve_islenmis_sifirla, tum_onaylanan_etkileri_sifirla

    st.subheader("Haber Akışı Bakımı")
    st.caption(
        "Bir haberin kalıp eşleşmesi ve çevirisi, akışa YAZILDIĞI ANDA "
        "hesaplanıp SABİTLENİR. Anahtar kelime filtresi veya kalıp listesi "
        "SONRADAN değişirse, ESKİ haberler kendiliğinden yeniden "
        "değerlendirilmez — çünkü o haberin bağlantısı zaten 'görüldü' "
        "işaretlidir ve tarama döngüsü bir daha ona uğramaz."
    )
    _gun = st.number_input(
        "Kaç günlük geçmişi sıfırlamak istiyorsunuz?",
        min_value=1, max_value=7, value=2, step=1, key="haber_sifirla_gun")
    st.caption(
        "SINIRLAMA: her kaynaktan yalnızca en güncel ~30 haber RSS'te "
        "tutulur. Bu pencerenin dışına çıkmış (kaynağın artık "
        "listelemediği) haberler GERİ GELMEZ, sadece o satırlar 7 gün "
        "sonra doğal olarak silinir. Bu yüzden büyük sayı seçmenin "
        "faydası sınırlıdır - 1-2 gün genelde yeterlidir."
    )
    # v2.0.7.201 (Bahri'nin talebi, 26 Ağustos 2026 — "buton adı çok
    # uzun, sadece Geçmişi Sil olsun, yanına bir düğme daha istiyorum"):
    # İki düğme yan yana - biri haber akışını sıfırlıyor (eskisi, artık
    # kısa isimli), diğeri (YENİ) onaylanmış tespit etkilerini
    # varsayılana döndürüyor.
    _hb1, _hb2 = st.columns(2)
    with _hb1:
        if st.button("Geçmişi Sil", key="haber_sifirla_btn"):
            _sonuc = haber_akisi_ve_islenmis_sifirla(int(_gun))
            _a = _sonuc.get("akis_silinen")
            _i = _sonuc.get("islenmis_silinen")
            st.success(
                f"Sıfırlandı - akıştan {_a if _a is not None else '?'} satır, "
                f"işlenmiş listesinden {_i if _i is not None else '?'} satır "
                f"silindi. Bir sonraki haber_izleme.py turunda (en geç 10 "
                f"dakika, ya da Actions sekmesinden 'Run workflow' ile hemen) "
                f"RSS'te hâlâ mevcut olan haberler GÜNCEL kalıp/çeviri "
                f"mantığıyla yeniden işlenecek."
            )
    with _hb2:
        # v2.0.7.202 (Bahri'nin bulgusu, 26 Ağustos 2026 — "iki düğme
        # aynı renk/formatta olmalı"): `help=` parametresi Streamlit'in
        # düğmeyi farklı sarmalamasına yol açıp uygulamanın genel buton
        # CSS'ini (app.py'deki `.stButton>button{...}`) eşleştirmesini
        # engelliyordu - açıklama artık help yerine altındaki caption'da.
        if st.button("Varsayılan Skor", key="tespit_etki_sifirla_btn"):
            _admin_user = get_current_user()
            _etkilenen = tum_onaylanan_etkileri_sifirla(
                _admin_user["id"] if _admin_user else None)
            if _etkilenen < 0:
                st.error("Sıfırlanamadı - veritabanı hatası (sunucu loglarına bakılmalı).")
            elif _etkilenen == 0:
                st.info("Zaten aktif bir tespit etkisi yoktu - değişiklik yapılmadı.")
            else:
                st.cache_data.clear()
                st.success(
                    f"{_etkilenen} aktif tespit etkisi kapatıldı - Optima "
                    f"Skor artık varsayılan (haber etkisi olmayan) haline "
                    f"döndü. Geçmiş kayıtlar silinmedi, sadece etkileri durdu.")
    st.caption(
        "Varsayılan Skor: şu an aktif (onaylanmış, süresi dolmamış) tüm "
        "haber tespiti etkilerini HEMEN kapatır - geçmiş kayıtlar silinmez, "
        "sadece etkileri durdurulur."
    )

# ── DB yardimcilari ──────────────────────────────────────────────────────────
def _approve_user(user_id: int, plan: str):
    conn = get_conn()
    conn.execute("UPDATE users SET is_active=1, plan=? WHERE id=?", (plan, user_id))
    conn.commit(); conn.close()

def _update_plan(user_id: int, plan: str):
    conn = get_conn()
    conn.execute("UPDATE users SET plan=? WHERE id=?", (plan, user_id))
    conn.commit(); conn.close()

def _delete_user(user_id: int):
    conn = get_conn()
    conn.execute("DELETE FROM users WHERE id=?", (user_id,))
    conn.commit(); conn.close()
