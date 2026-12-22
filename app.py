import base64, json
from html import escape as e
from pathlib import Path
import streamlit as st

ROOT = Path(__file__).parent
baca = lambda n: json.loads((ROOT / "data" / n).read_text(encoding="utf-8"))
PRODUK, INFO = baca("produk.json"), baca("info.json")
GARIS = {"tabungan":"account_balance_wallet","tabbisnis":"account_balance_wallet","giro":"task","deposito":"savings","ksm":"person","kpr":"home","takeover":"home_work","multiguna":"real_estate_agent","kkb":"directions_car","kmk":"work","ki":"bar_chart","kum":"storefront","kur":"handshake","debit":"credit_card","cc":"credit_card","emoney":"contactless","reksadana":"trending_up","obligasi":"receipt_long","asuransi":"shield","livin":"smartphone","kopra":"business_center","merchant":"point_of_sale","edc":"point_of_sale"}
IKON = {"Simpanan":"👛","Kredit Retail":"🏠","UMKM & SME":"🏪","Kartu":"💳","Investasi & Asuransi":"📈","Digital & Merchant":"📱"}

st.set_page_config(page_title="PINTAR Mandiri", page_icon="💡", layout="wide")
st.markdown("""<style>
@import url('https://fonts.googleapis.com/css2?family=Open+Sans:wght@400;600;800&display=swap');
.stApp h1,.stApp h2,.stApp h3,.stApp p,.stApp button,.stApp label {font-family:'Open Sans',sans-serif}
.block-container {max-width:1150px; padding-top:3.5rem}
.atas {display:flex; flex-wrap:wrap; justify-content:space-between; background:#fff; padding:16px 24px; border-radius:12px; box-shadow:0 2px 8px #0001}
.atas b {color:#003D84; font-size:1.5rem}
.hero {padding:64px 36px; border-radius:12px; background:linear-gradient(100deg,#fff 45%,#cfe0f7); background-size:cover; background-position:center right}
.hero h1 {color:#003D84; font-size:clamp(2rem,5vw,3rem); padding:0}
.hero h3 {color:#003D84; font-size:1.25rem; max-width:28ch}
.hero p {max-width:50ch}
.st-key-rekom {background:#F5A623; border-radius:16px; padding:22px}
[class*="st-key-kartu"] {background:#fff; border-radius:14px; box-shadow:0 2px 8px #00000010}
.kaki {text-align:center; color:#6b7890; font-size:.85rem; border-top:1px solid #dde3ee; margin-top:32px; padding:18px}
.stApp {scroll-behavior:smooth}
.bantu {position:fixed; right:16px; bottom:70px; z-index:99; background:#003D84; color:#fff!important; padding:12px 20px; border-radius:14px; text-decoration:none!important; box-shadow:0 4px 14px #0004}
.judul {color:#003D84; font-size:2rem; font-weight:800; line-height:1.25}
.st-key-badan {background:linear-gradient(135deg,#eef4ff,#fff); border-radius:18px; padding:28px; box-shadow:0 2px 8px #00000010}
.st-key-kk {background:linear-gradient(110deg,#003D84,#0d6fd1); border-radius:16px; padding:28px}
.st-key-kk p, .st-key-kk h3 {color:#fff}
.st-key-banner {background:#003D84; border-radius:14px; padding:20px}
.st-key-banner p {color:#fff}
</style>""", unsafe_allow_html=True)
tulis = lambda h: st.markdown(h, unsafe_allow_html=True)

def pindah(**t):
    st.query_params.clear()
    st.query_params.update(t)

def gambar(n):
    f = ROOT / "assets" / n
    return base64.b64encode(f.read_bytes()).decode() if f.exists() else None

def tombol_wa(pic, label, key, pesan=""):
    from urllib.parse import quote
    if pic["wa"].isdigit():
        st.link_button(label, f"https://wa.me/{pic['wa']}?text={quote(pesan)}", key=key)
    else:
        st.button(label, key=key, disabled=True, help="Isi nomor WhatsApp di data/info.json")

def kartu(p, awalan, pesan_wa=False):
    with st.container(border=True, key=f"kartu_{awalan}_{p['id']}"):
        st.markdown(f":blue[:material/{GARIS[p['id']]}:] **{p['nama']}**")
        st.caption(p["deskripsi"])
        if pesan_wa:
            for f in p["fitur"][:3]:
                st.markdown(f":orange[:material/check:] {f}")
        st.button("Lihat detail produk", key=f"{awalan}_{p['id']}", on_click=pindah, kwargs={"produk": p["id"]})
        if pesan_wa:
            tombol_wa(INFO["pic"][0], "Hubungi PIC", f"wa_{p['id']}", f"Halo, saya ingin tanya tentang {p['nama']}.")

logo = gambar("logo.png")
merek = f'<img src="data:image/png;base64,{logo}" height="36">' if logo else "<b>PINTAR Mandiri</b>"
tulis(f'<div class="atas" id="atas">{merek}</div>')
q = st.query_params
detail = next((p for p in PRODUK if p["id"] == q.get("produk")), None)

if detail:
    st.button("← Beranda", on_click=pindah)
    st.title(detail["nama"])
    st.caption(detail["grup"])
    st.write(detail["deskripsi"])
    for f in detail["fitur"]:
        st.markdown(f"- {f}")
    st.info(detail["ketentuan"])
    tombol_wa(INFO["pic"][0], "Hubungi PIC", "wa_detail", f"Halo, saya ingin tanya tentang {detail['nama']}.")

elif q.get("hal") == "rekomendasi":
    st.button("Beranda", on_click=pindah, icon=":material/chevron_left:")
    st.title("Rekomendasi Produk")
    st.write("Isi kebutuhanmu untuk menemukan produk yang sesuai.")
    kiri, kanan = st.columns([1, 2], gap="large")
    with kiri.container(border=True, key="kartu_form"):
        st.subheader("1. Kebutuhanmu")
        siapa = st.radio("Kategori kebutuhan", ["Pribadi", "Usaha"], horizontal=True)
        opsi = sorted({t for p in PRODUK if siapa in p["untuk"] for t in p["tujuan"]})
        tujuan = st.selectbox("Tujuan kebutuhan", opsi)
        butuh_dana = any(p["kategori"] == "Kredit" and tujuan in p["tujuan"] for p in PRODUK)
        dana = st.radio("Perkiraan dana", ["Sampai Rp500 juta", "Di atas Rp500 juta"]) if butuh_dana else None
        gaji = st.checkbox("Pendapatan per bulan di atas Rp5 juta") if butuh_dana else False
        aset = st.checkbox("Punya sertifikat properti (sendiri/pasangan)") if butuh_dana else False
    hasil = [p for p in PRODUK if siapa in p["untuk"] and tujuan in p["tujuan"]]
    # Aturan urutan contoh. Sesuaikan dengan ketentuan bank.
    def skor(p):
        s = 0
        if p["id"] == "multiguna": s += 2 if aset else -2
        if p["id"] == "ksm": s += 1 if gaji else -1
        if p["id"] in ("kum", "kur"): s += 1 if dana == "Sampai Rp500 juta" else -3
        return s
    with kanan:
        st.subheader("2. Produk untukmu")
        for i, p in enumerate(sorted(hasil, key=skor, reverse=True)):
            if i == 0:
                st.markdown("⭐ **Paling sesuai**")
            kartu(p, "rek", pesan_wa=True)
        with st.container(key="banner"):
            st.write("**Butuh bantuan menentukan produk yang tepat?** Hubungi PIC Sales kami untuk konsultasi.")
            tombol_wa(INFO["pic"][0], "Hubungi PIC Sales", "wa_banner")
        st.caption("Rekomendasi ini panduan awal, bukan persetujuan produk.")

else:
    banner = gambar("banner.jpg")
    latar = f"background-image:linear-gradient(90deg,#fff 40%,#fff0),url(data:image/jpeg;base64,{banner})" if banner else ""
    tulis(f'<div class="hero" style="{latar}"><h1>PINTAR Mandiri</h1><h3>Pusat Informasi Produk &amp; Layanan Terpadu Mandiri</h3>'
          '<p>Temukan produk simpanan, kredit, kartu, investasi, asuransi, digital &amp; merchant yang sesuai dengan kebutuhanmu.</p>'
          '<p>⚡ <b>Cepat &amp; mudah</b> &nbsp; ✅ <b>Tepat &amp; relevan</b></p></div>')
    tulis('<a class="bantu" href="#pic" target="_self">🎧 <b>Butuh Bantuan?</b><br>Hubungi PIC Sales kami</a>')
    st.header("Kategori Produk")
    cari = lambda *ids: [p for i in ids for p in PRODUK if p["id"] == i]
    with st.container(key="badan"):
        teks, *dua = st.columns([1.2, 1, 1], gap="medium")
        teks.markdown('<p><b>● REKENING BADAN</b></p><div class="judul">Kelola Keuangan Bisnis Lebih Mudah &amp; Aman</div><p>Solusi rekening untuk mendukung aktivitas bisnis perusahaan Anda.</p>', unsafe_allow_html=True)
        for kolom, p in zip(dua, cari("tabbisnis", "giro")):
            with kolom:
                kartu(p, "badan")
    def bagian(judul, ikon, sub, daftar):
        with st.container(border=True, key=f"kartu_grup_{daftar[0]['id']}"):
            st.subheader(f":orange[:material/{ikon}:] {judul}")
            st.caption(sub)
            kolom = st.columns(2)
            for i, p in enumerate(daftar):
                with kolom[i % 2]:
                    kartu(p, "home")
    bagian("Kredit Retail", "shopping_basket", "Solusi pembiayaan untuk kebutuhan pribadi Anda", cari("ksm","kpr","takeover","multiguna","kkb"))
    bagian("UMKM & SME", "storefront", "Solusi pembiayaan untuk usaha Anda", cari("kmk","ki","kum","kur","edc","merchant"))
    bagian("Simpanan", "savings", "Simpan dan kelola dana", cari("tabungan","deposito"))
    bagian("Kartu", "credit_card", "Transaksi lebih praktis", cari("debit","emoney"))
    bagian("Investasi & Asuransi", "trending_up", "Kembangkan dan lindungi aset", cari("reksadana","obligasi","asuransi"))
    bagian("Digital", "smartphone", "Layanan perbankan digital", cari("livin","kopra"))
    tulis('<div id="pic"></div>')
    biru, kontak = st.columns([2, 1])
    with biru.container(key="kk"):
        st.write("EKSPLORASI")
        st.subheader("Kartu Kredit Mandiri")
        st.write("mandirikartukredit.com")
        st.link_button("Kunjungi Sekarang", "https://mandirikartukredit.com")
    with kontak.container(border=True, key="kartu_pic"):
        st.markdown("**HUBUNGI PIC SALES**")
        for i, pic in enumerate(INFO["pic"]):
            st.markdown(f"**{pic['nama']}**  \n{pic['jabatan']}")
            tombol_wa(pic, ":material/chat: WhatsApp", f"pic_{i}")
    oranye, bantuan = st.columns(2)
    with oranye.container(key="rekom"):
        st.markdown("**BINGUNG PILIH PRODUK?**")
        st.subheader("Rekomendasi Produk")
        st.write("Isi kebutuhan, kami carikan produk terbaik")
        st.button("Coba Sekarang", on_click=pindah, kwargs={"hal": "rekomendasi"})
    with bantuan.container(border=True, key="kartu_bantuan"):
        st.markdown("**BUTUH BANTUAN?**")
        st.subheader("Tidak menemukan produk yang sesuai?")
        st.write(f"Hubungi {INFO['pic'][0]['nama']}")
        tombol_wa(INFO["pic"][0], "Hubungi PIC Sales", "wa_bantuan")

tulis(f'<div class="kaki">{e(INFO["footer"])}<br>Bukan situs resmi Bank Mandiri.</div>')
