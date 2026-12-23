import base64, json
from html import escape as e
from pathlib import Path
import streamlit as st

ROOT = Path(__file__).parent
baca = lambda n: json.loads((ROOT / "data" / n).read_text(encoding="utf-8"))
PRODUK, INFO = baca("produk.json"), baca("info.json")
GARIS = {"qris":"qr_code_2","tabungan":"account_balance_wallet","tabbisnis":"account_balance_wallet","giro":"task","deposito":"savings","ksm":"person","kpr":"home","takeover":"home_work","multiguna":"real_estate_agent","kkb":"directions_car","kmk":"work","ki":"bar_chart","kum":"storefront","kur":"handshake","debit":"credit_card","cc":"credit_card","emoney":"contactless","reksadana":"trending_up","obligasi":"receipt_long","asuransi":"shield","livin":"smartphone","kopra":"business_center","merchant":"point_of_sale","edc":"point_of_sale"}
IKON = {"Simpanan":"👛","Kredit Retail":"🏠","UMKM & SME":"🏪","Kartu":"💳","Investasi & Asuransi":"📈","Digital & Merchant":"📱"}

ikon = lambda p: p.get("ikon") or GARIS.get(p["id"], "account_balance")

st.set_page_config(page_title="PINTAR Mandiri", page_icon=str(ROOT / "assets" / "favicon.png"), layout="wide")
st.markdown("<style>" + (ROOT / "assets" / "gaya.css").read_text() + "</style>", unsafe_allow_html=True)
tulis = lambda h: st.markdown(h, unsafe_allow_html=True)

def pindah(**t):
    st.query_params.clear()
    st.query_params.update(t)

def gambar(n):
    f = ROOT / "assets" / n
    return base64.b64encode(f.read_bytes()).decode() if f.exists() else None

def tombol_wa(pic, label, key, pesan="", lebar="content"):
    from urllib.parse import quote
    if pic["wa"].isdigit():
        st.link_button(label, f"https://wa.me/{pic['wa']}?text={quote(pesan)}", key=key, width=lebar)
    else:
        st.button(label, key=key, width=lebar, disabled=True, help="Isi nomor WhatsApp di data/info.json")

def kartu(p, awalan):
    with st.container(border=True, key=f"kartu_{awalan}_{p['id']}"):
        tulis(f'<div class="ikon">{ikon(p)}</div><div class="nama">{e(p["nama"])}</div><div class="des">{e(p["deskripsi"])}</div>')
        st.button("Lihat detail →", key=f"{awalan}_{p['id']}", type="tertiary", on_click=pindah, kwargs={"produk": p["id"]})

def grid(daftar, awalan):
    for i in range(0, len(daftar), 3):
        for k, p in zip(st.columns(3), daftar[i:i+3]):
            with k:
                kartu(p, awalan)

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
    import rekomendasi
    rekomendasi.halaman(PRODUK, INFO, pindah, ikon, tombol_wa)

else:
    banner = gambar("banner.jpg")
    foto = f'<div class="foto" style="background-image:url(data:image/jpeg;base64,{banner})"></div>' if banner else ""
    tulis(f'<div class="hero">{foto}<div class="isi"><h1>Solusi Keuangan Tepat untuk Setiap Kebutuhan</h1>'
          '<p>PINTAR Mandiri, Pusat Informasi Produk &amp; Layanan Terpadu: simpanan, kredit, kartu, investasi, asuransi, digital &amp; merchant.</p>'
          ''
          '<a class="cta" href="?hal=rekomendasi" target="_self">Temukan produk yang cocok →<i class="titik"></i></a></div></div>')
    st.header("Produk & layanan")
    cari = st.text_input("Cari produk", placeholder="Cari produk, mis. QRIS, KPR, deposito", label_visibility="collapsed")
    if cari.strip():
        kata = cari.lower().strip()
        hasil = [p for p in PRODUK if kata in " ".join([p["nama"], p["deskripsi"], p["grup"], *p["tujuan"]]).lower()]
        st.caption(f"{len(hasil)} produk ditemukan")
        grid(hasil, "cari")
    else:
        URUT = ["Simpanan", "Kredit Retail", "UMKM & SME", "Kartu", "Investasi & Asuransi", "Wealth Management", "Digital & Merchant", "Layanan Bisnis", "Transaksi & Layanan"]
        ada = {p["grup"] for p in PRODUK}
        grup = [g for g in URUT if g in ada] + sorted(ada - set(URUT))
        for n, (tab, g) in enumerate(zip(st.tabs(grup), grup)):
            with tab:
                grid([p for p in PRODUK if p["grup"] == g], f"g{n}")
    st.subheader("Butuh bantuan?")
    tiga = st.columns(3)
    with tiga[0].container(border=True, key="kontak_kk"):
        tulis('<div class="orang">Kartu Kredit Mandiri</div><div class="jab">Jelajahi pilihan kartu</div>')
        st.link_button("Kunjungi situs", "https://mandirikartukredit.com", width="stretch")
    for i, (k, pic) in enumerate(zip(tiga[1:], INFO["pic"])):
        with k.container(border=True, key=f"kontak_{i}"):
            tulis(f'<div class="orang"><i class="wa"></i>{e(pic["nama"])}</div><div class="jab">{e(pic["jabatan"])}</div>')
            tombol_wa(pic, "Chat WhatsApp", f"pic_{i}", lebar="stretch")

tulis(f'<div class="kaki">{e(INFO["footer"])}<br>Bukan situs resmi Bank Mandiri.<br><a href="?hal=admin" target="_self">Kelola produk</a></div>')

# Setiap pindah halaman, mulai dari paling atas.
halaman_kini = f"{q.get('hal', '')}|{q.get('produk', '')}"
if st.session_state.get("halaman") != halaman_kini:
    st.session_state.halaman = halaman_kini
    st.session_state.nomor = st.session_state.get("nomor", 0) + 1
    st.html(f"""<script>/* {st.session_state.nomor} */
    {{ const atas = () => document.querySelector('[data-testid="stMain"]')?.scrollTo({{top: 0, behavior: "instant"}});
    [0, 100, 300, 600, 1000].forEach(t => setTimeout(atas, t)); }}
    </script>""", unsafe_allow_javascript=True)
