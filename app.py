import base64, json
from html import escape as e
from pathlib import Path
import streamlit as st

ROOT = Path(__file__).parent
baca = lambda n: json.loads((ROOT / "data" / n).read_text(encoding="utf-8"))
PRODUK, INFO = baca("produk.json"), baca("info.json")
GARIS = {"tabungan":"account_balance_wallet","tabbisnis":"account_balance_wallet","giro":"task","deposito":"savings","ksm":"person","kpr":"home","takeover":"home_work","multiguna":"real_estate_agent","kkb":"directions_car","kmk":"work","ki":"bar_chart","kum":"storefront","kur":"handshake","debit":"credit_card","cc":"credit_card","emoney":"contactless","reksadana":"trending_up","obligasi":"receipt_long","asuransi":"shield","livin":"smartphone","kopra":"business_center","merchant":"point_of_sale","edc":"point_of_sale"}
IKON = {"Simpanan":"👛","Kredit Retail":"🏠","UMKM & SME":"🏪","Kartu":"💳","Investasi & Asuransi":"📈","Digital & Merchant":"📱"}

ikon = lambda p: p.get("ikon") or GARIS.get(p["id"], "account_balance")

st.set_page_config(page_title="PINTAR Mandiri", page_icon="💡", layout="wide")
st.markdown("""<style>
@import url('https://fonts.googleapis.com/css2?family=Plus+Jakarta+Sans:wght@400;500;600;700;800&display=swap');
.stApp h1,.stApp h2,.stApp h3,.stApp h4,.stApp p,.stApp li,.stApp button,.stApp label,.stApp a {font-family:'Plus Jakarta Sans',sans-serif}
.stApp {scroll-behavior:smooth}
.block-container {max-width:1180px; padding-top:3.5rem}
.atas {display:flex; flex-wrap:wrap; gap:8px; justify-content:space-between; align-items:center; background:#fff; padding:14px 26px; border-radius:16px; box-shadow:0 4px 18px #003d8412; border-bottom:3px solid #FDB813}
.atas img {height:40px}
.atas span {color:#003D84; font-weight:700}
.hero {position:relative; overflow:hidden; min-height:390px; display:flex; flex-direction:column; justify-content:center; padding:36px 40px; border-radius:22px; background:#fff; box-shadow:0 10px 30px #003d841a}
.hero .foto {position:absolute; inset:0 0 0 44%; background-size:cover; background-position:center; -webkit-mask-image:linear-gradient(90deg,transparent,#000 18%); mask-image:linear-gradient(90deg,transparent,#000 18%)}
.hero .isi {position:relative; max-width:500px}
.hero h1 {color:#003D84; font-size:clamp(1.9rem,4vw,2.75rem); line-height:1.15; padding:0 0 14px; font-weight:800}
.hero p {color:#4a5875}
.pil {display:inline-block; background:#fff; border:1px solid #e3e9f4; box-shadow:0 2px 8px #003d8410; border-radius:999px; padding:7px 16px; margin:4px 8px 4px 0; font-weight:600; font-size:.86rem; color:#003D84}
.cta {display:inline-block; margin-top:16px; background:#FDB813; color:#002b5c!important; font-weight:800; padding:12px 24px; border-radius:12px; text-decoration:none!important}
.st-key-rekom {background:linear-gradient(120deg,#FDB813,#f39a12); border-radius:20px; padding:26px; height:100%}
[class*="st-key-kartu"] {background:#fff; border-radius:18px; box-shadow:0 3px 14px #003d840f}
[class*="st-key-kartu_"]:not([class*="kartu_grup"]):not([class*="kartu_form"]) {transition:.2s; height:100%}
[class*="st-key-kartu_"]:not([class*="kartu_grup"]):not([class*="kartu_form"]):hover {transform:translateY(-4px); box-shadow:0 12px 26px #003d8426; border-color:#FDB813}
.ikon {width:46px; height:46px; border-radius:14px; display:flex; align-items:center; justify-content:center; background:linear-gradient(135deg,#003D84,#1273d6); color:#FDB813; font-family:'Material Symbols Rounded'; font-size:26px}
.nama {color:#0f1b33; font-weight:800; font-size:1.05rem; margin-top:10px}
.stButton button, .stLinkButton a {border-radius:11px; font-weight:700}
[data-testid="stHorizontalBlock"] {align-items:stretch}
.bantu {position:fixed; right:18px; bottom:70px; z-index:99; background:#003D84; color:#fff!important; padding:12px 20px; border-radius:16px; text-decoration:none!important; box-shadow:0 8px 22px #003d8455; border-left:5px solid #FDB813}
.judul {color:#003D84; font-size:2rem; font-weight:800; line-height:1.25}
.st-key-badan {background:linear-gradient(135deg,#e6f0ff,#fff); border-radius:22px; padding:30px; border:1px solid #d9e6fa}
.st-key-kk {background:linear-gradient(120deg,#002b5c,#0d6fd1); border-radius:20px; padding:30px; height:100%}
.st-key-kk p, .st-key-kk h3 {color:#fff}
.st-key-banner {background:#003D84; border-radius:16px; padding:22px}
.st-key-banner p {color:#fff}
.st-key-kk a, .st-key-kk a p {background:#FDB813; color:#002b5c!important; border:0}
.st-key-banner a, .st-key-banner button {background:#FDB813; border:0}
.st-key-banner a p, .st-key-banner button p {color:#002b5c}
.atas {margin-bottom:10px}
.menu a {display:inline-block; margin:0 8px 8px 0; padding:8px 18px; border-radius:999px; background:#fff; border:1px solid #d9e2f1; color:#003D84!important; font-weight:700; text-decoration:none!important}
.menu a:hover {background:#003D84; color:#fff!important}
.kaki {text-align:center; color:#6b7890; font-size:.85rem; border-top:1px solid #dde3ee; margin-top:32px; padding:18px}
@media (max-width:760px) {.hero {padding:200px 22px 26px} .hero .foto {inset:0 0 auto 0; height:220px; -webkit-mask-image:linear-gradient(#000 60%,transparent); mask-image:linear-gradient(#000 60%,transparent)} .bantu {font-size:.8rem}}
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
        tulis(f'<div class="ikon">{ikon(p)}</div><div class="nama">{e(p["nama"])}</div>')
        st.caption(p["deskripsi"])
        if pesan_wa:
            for f in p["fitur"][:3]:
                st.markdown(f":orange[:material/check:] {f}")
        st.button("Lihat detail produk", key=f"{awalan}_{p['id']}", on_click=pindah, kwargs={"produk": p["id"]})
        if pesan_wa:
            tombol_wa(INFO["pic"][0], "Hubungi PIC", f"wa_{p['id']}", f"Halo, saya ingin tanya tentang {p['nama']}.")

logo = gambar("logo.png")
merek = f'<img src="data:image/png;base64,{logo}" alt="Bank Mandiri">' if logo else "<b>PINTAR Mandiri</b>"
tulis(f'<div class="atas" id="atas">{merek}</div>')
q = st.query_params
detail = next((p for p in PRODUK if p["id"] == q.get("produk")), None)

if q.get("hal") == "admin":
    import admin
    admin.halaman(PRODUK, GARIS, pindah)

elif detail:
    st.button("← Beranda", on_click=pindah)
    with st.container(border=True, key="kartu_grup_detail"):
        tulis(f'<div class="ikon">{ikon(detail)}</div>')
        st.title(detail["nama"])
        st.caption(detail["grup"])
        st.write(detail["deskripsi"])
        bagi = [("Fitur utama", "fitur"), ("Syarat & dokumen", "syarat"), ("Biaya & bunga", "biaya"), ("Cara pengajuan", "cara")]
        bagi = [(j, detail.get(k)) for j, k in bagi if detail.get(k)]
        for i in range(0, len(bagi), 2):
            for k, (judul, isi) in zip(st.columns(2, gap="large"), bagi[i:i+2]):
                k.subheader(judul)
                k.markdown("\n".join(f"- {x}" for x in isi).replace("$", "\\$"))
        st.info(detail["ketentuan"])
        if detail.get("sumber"):
            st.link_button("Sumber resmi Bank Mandiri", detail["sumber"], icon=":material/open_in_new:")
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
    besar = None if dana is None else int(dana.startswith("Di atas"))
    hasil = [p for p in PRODUK if siapa in p["untuk"] and tujuan in p["tujuan"]
             and (besar is None or p.get("min_dana", 0) <= besar <= p.get("max_dana", 1))]
    # Aturan urutan contoh. Sesuaikan dengan ketentuan bank.
    def skor(p):
        s = 0
        if p["id"] == "multiguna": s += 2 if aset else -2
        if p["id"] == "ksm": s += 1 if gaji else -1
        if p["id"] in ("kum", "kur"): s += 1
        return s
    with kanan:
        st.subheader("2. Produk untukmu")
        if not hasil:
            st.info("Belum ada produk yang cocok. Silakan hubungi PIC Sales.")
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
    foto = f'<div class="foto" style="background-image:url(data:image/jpeg;base64,{banner})"></div>' if banner else ""
    tulis(f'<div class="hero">{foto}<div class="isi"><h1>Solusi Keuangan Tepat untuk Setiap Kebutuhan</h1>'
          '<p>PINTAR Mandiri, Pusat Informasi Produk &amp; Layanan Terpadu: simpanan, kredit, kartu, investasi, asuransi, digital &amp; merchant.</p>'
          '<span class="pil">⚡ Cepat &amp; mudah</span><span class="pil">✅ Tepat &amp; relevan</span><br>'
          '<a class="cta" href="?hal=rekomendasi" target="_self">Cari produk yang cocok →</a></div></div>')
    tulis('<a class="bantu" href="#pic" target="_self">🎧 <b>Butuh Bantuan?</b><br>Hubungi PIC Sales kami</a>')
    st.header("Kategori Produk")
    URUT = ["Kredit Retail", "UMKM & SME", "Simpanan", "Kartu", "Investasi & Asuransi", "Digital & Merchant"]
    grup = URUT + sorted({p["grup"] for p in PRODUK} - set(URUT))
    badan = [p for i in ("tabbisnis", "giro") for p in PRODUK if p["id"] == i]
    isi_grup = {g: [p for p in PRODUK if p["grup"] == g and p not in badan] for g in grup}
    menu = "".join(f'<a href="#g{n}" target="_self">{e(g)}</a>' for n, g in enumerate(grup) if isi_grup[g])
    tulis(f'<div class="menu"><a href="#rekening" target="_self">Rekening Bisnis</a>{menu}</div><div id="rekening"></div>')
    with st.container(key="badan"):
        teks, *dua = st.columns([1.2, 1, 1], gap="medium")
        teks.markdown('<p><b>● REKENING BADAN</b></p><div class="judul">Kelola Keuangan Bisnis Lebih Mudah &amp; Aman</div><p>Solusi rekening untuk mendukung aktivitas bisnis perusahaan Anda.</p>', unsafe_allow_html=True)
        for kolom, p in zip(dua, badan):
            with kolom:
                kartu(p, "badan")
    def bagian(judul, ikon, sub, daftar, jangkar):
        tulis(f'<div id="{jangkar}"></div>')
        with st.container(border=True, key=f"kartu_grup_{daftar[0]['id']}"):
            st.subheader(f":orange[:material/{ikon}:] {judul}")
            st.caption(sub)
            for i in range(0, len(daftar), 3):
                for k, p in zip(st.columns(3), daftar[i:i+3]):
                    with k:
                        kartu(p, "home")
    KET = {"Kredit Retail": ("shopping_basket", "Solusi pembiayaan untuk kebutuhan pribadi Anda"),
           "UMKM & SME": ("storefront", "Solusi pembiayaan untuk usaha Anda"),
           "Simpanan": ("savings", "Simpan dan kelola dana"),
           "Kartu": ("credit_card", "Transaksi lebih praktis"),
           "Investasi & Asuransi": ("trending_up", "Kembangkan dan lindungi aset"),
           "Digital & Merchant": ("smartphone", "Layanan digital dan merchant")}
    for n, g in enumerate(grup):
        if isi_grup[g]:
            bagian(g, *KET.get(g, ("category", "Produk lainnya")), isi_grup[g], f"g{n}")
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

tulis(f'<div class="kaki">{e(INFO["footer"])}<br>Bukan situs resmi Bank Mandiri.<br><a href="?hal=admin" target="_self">🔒 Kelola produk</a></div>')
