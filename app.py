import base64, html, json
from pathlib import Path
import streamlit as st

ROOT = Path(__file__).parent
NAMA_CABANG = "KCP Graha Mitra"       # ganti sesuai cabangmu
FOOTER = "© 2026 Nama Tim Kamu"       # ganti dengan namamu/tim

st.set_page_config(page_title="Katalog Produk", page_icon="🏦", layout="centered")
data = json.loads((ROOT / "data/produk.json").read_text(encoding="utf-8"))
e = html.escape

st.markdown("""<style>
@import url('https://fonts.googleapis.com/css2?family=Plus+Jakarta+Sans:wght@400;600;800&display=swap');
.stApp, .stApp h1, .stApp h2, .stApp h3, .stApp p, .stApp button, .stApp input {font-family:'Plus Jakarta Sans',sans-serif}
.block-container {padding-top:3.5rem; max-width:860px}
.atas {display:flex; justify-content:space-between; gap:12px; border-bottom:3px solid #FFB700; padding-bottom:10px; margin-bottom:16px; font-weight:800; color:#0A3D7C}
.atas span {font-weight:400}
.hero {background:#0A3D7C; border-radius:4px 48px 4px 4px; padding:44px 28px; background-size:cover; background-position:center}
.hero h1 {color:#fff; font-size:clamp(1.8rem,5vw,2.7rem); line-height:1.15; max-width:15ch; padding:0}
.hero p {color:#fff; max-width:46ch; margin:12px 0 0}
.info {border-left:4px solid #FFB700; padding:2px 14px; margin:10px 0}
.kaki {border-top:1px solid #d7e2f0; margin-top:40px; padding-top:14px; font-size:.82rem; color:#52637d; text-align:center}
</style>""", unsafe_allow_html=True)

def tulis(isi):
    st.markdown(isi, unsafe_allow_html=True)

def pindah(**tujuan):
    st.query_params.clear()
    st.query_params.update(tujuan)

def gambar(nama):
    f = ROOT / "assets" / nama
    return base64.b64encode(f.read_bytes()).decode() if f.exists() else None

def daftar(produk):
    for p in produk:
        with st.container(border=True):
            st.subheader(p["nama"])
            st.write(p["ringkasan"])
            st.button("Lihat detail", key=p["id"], on_click=pindah, kwargs={"produk": p["id"]})

logo = gambar("logo.png")
kiri = f'<img src="data:image/png;base64,{logo}" height="34">' if logo else "Katalog Produk"
tulis(f'<div class="atas"><div>{kiri}</div><span>{e(NAMA_CABANG)}</span></div>')

q = st.query_params
produk = next((p for p in data["produk"] if p["id"] == q.get("produk")), None)
kategori = next((k for k in data["kategori"] if k["nama"] == q.get("kategori")), None)

if produk:
    st.button("Kembali", on_click=pindah, kwargs={"kategori": produk["kategori"]})
    st.title(produk["nama"])
    st.write(produk["ringkasan"])
    st.caption(f"Cocok untuk: {produk['untuk']}")
    for kolom, (judul, kunci) in zip(st.columns(3), [("Limit","limit"),("Tenor","tenor"),("Bunga","bunga")]):
        kolom.markdown(f"**{judul}**  \n{produk[kunci]}")
    for tab, kunci in zip(st.tabs(["Fitur", "Syarat", "Dokumen"]), ["fitur", "syarat", "dokumen"]):
        tab.markdown("\n".join(f"- {x}" for x in produk[kunci]))
    st.info("Informasi ini hanya panduan awal. Pastikan ketentuan terbaru ke petugas bank.")
elif kategori:
    st.button("Kembali", on_click=pindah)
    st.title(f"Produk {kategori['nama']}")
    st.write(kategori["deskripsi"])
    daftar([p for p in data["produk"] if p["kategori"] == kategori["nama"]])
else:
    banner = gambar("banner.jpg")
    latar = f"background-image:linear-gradient(90deg,rgba(10,61,124,.95),rgba(10,61,124,.45)),url(data:image/jpeg;base64,{banner})" if banner else ""
    tulis(f'<div class="hero" style="{latar}"><h1>Solusi pembiayaan tepat untuk setiap kebutuhan</h1>'
          '<p>Temukan produk kredit Retail, UMKM, dan SME yang sesuai dengan kebutuhan nasabah.</p></div>')
    a, b = st.columns(2)
    a.markdown('<div class="info"><b>Cepat &amp; mudah</b><br>Informasi ringkas dan mudah dipahami</div>', unsafe_allow_html=True)
    b.markdown('<div class="info"><b>Tepat &amp; relevan</b><br>Produk sesuai kebutuhan nasabah</div>', unsafe_allow_html=True)
    cari = st.text_input("Cari produk", placeholder="Contoh: KUR, rumah, modal kerja").strip().lower()
    if cari:
        hasil = [p for p in data["produk"] if cari in f"{p['nama']} {p['ringkasan']} {p['kategori']}".lower()]
        if hasil:
            daftar(hasil)
        else:
            st.warning("Produk tidak ditemukan. Coba kata lain.")
    else:
        st.header("Kategori produk")
        for kolom, k in zip(st.columns(len(data["kategori"])), data["kategori"]):
            with kolom.container(border=True):
                st.subheader(f"{k['ikon']} {k['nama']}")
                st.write(k["deskripsi"])
                st.button(f"Buka {k['nama']}", on_click=pindah, kwargs={"kategori": k["nama"]}, use_container_width=True)

tulis(f'<div class="kaki">{e(FOOTER)}<br>Bukan situs resmi Bank Mandiri.</div>')
