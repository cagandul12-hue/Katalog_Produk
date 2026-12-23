import base64, json
from html import escape as e
from pathlib import Path
from urllib.parse import quote
import streamlit as st

ROOT = Path(__file__).parent
baca = lambda n: json.loads((ROOT / "data" / n).read_text(encoding="utf-8"))
PRODUK, INFO = baca("produk.json"), baca("info.json")
GARIS = {"qris":"qr_code_2","tabungan":"account_balance_wallet","tabbisnis":"account_balance_wallet","giro":"task","deposito":"savings","ksm":"person","kpr":"home","takeover":"home_work","multiguna":"real_estate_agent","kkb":"directions_car","kmk":"work","ki":"bar_chart","kum":"storefront","kur":"handshake","debit":"credit_card","cc":"credit_card","emoney":"contactless","reksadana":"trending_up","obligasi":"receipt_long","asuransi":"shield","livin":"smartphone","kopra":"business_center","merchant":"point_of_sale","edc":"point_of_sale"}
URUT = ["Simpanan", "Kredit Retail", "UMKM & SME", "Kartu", "Investasi & Asuransi", "Wealth Management", "Digital & Merchant", "Layanan Bisnis", "Transaksi & Layanan"]
ikon = lambda p: p.get("ikon") or GARIS.get(p["id"], "account_balance")
tulis = lambda h: st.markdown(h, unsafe_allow_html=True)

st.set_page_config(page_title="PINTAR Mandiri", page_icon=str(ROOT / "assets" / "favicon.png"), layout="wide")

# Isian dengan awalan r_ (kategori, pencarian, form rekomendasi) tetap tersimpan saat pindah halaman.
for k in list(st.session_state):
    if k.startswith("r_"):
        st.session_state[k] = st.session_state[k]


def gambar(n):
    f = ROOT / "assets" / n
    return base64.b64encode(f.read_bytes()).decode() if f.exists() else ""


def pindah(hal, **param):
    st.switch_page(HALAMAN[hal], query_params=param or None)


def lihat(pid, asal="home"):
    st.session_state.asal = asal
    pindah("produk", id=pid)


def tombol_wa(pic, label, key, pesan="", lebar="content"):
    if pic["wa"].isdigit():
        st.link_button(label, f"https://wa.me/{pic['wa']}?text={quote(pesan)}", key=key, width=lebar)
    else:
        st.button(label, key=key, width=lebar, disabled=True, help="Isi nomor WhatsApp di data/info.json")


def pic_produk(p):
    """PIC khusus produk bila diisi lewat Kelola produk; bila tidak, PIC 1 dan 2."""
    return p.get("pic") or INFO["pic"]


def kartu_pic(pic, key, pesan=""):
    with st.container(border=True, key=f"kontak_{key}"):
        surel = pic.get("email", "")
        tulis(f'<div class="orang"><i class="wa"></i>{e(pic["nama"])}</div><div class="jab">{e(pic["jabatan"])}</div>'
              f'<div class="jab">{e(surel)}</div>')
        a, b = st.columns(2)
        with a:
            tombol_wa(pic, "WhatsApp", f"pic_{key}", pesan, lebar="stretch")
        if surel:
            b.link_button("Email", f"mailto:{surel}", key=f"email_{key}", icon=":material/mail:", width="stretch")


def grid(daftar, awalan):
    for i in range(0, len(daftar), 3):
        for kolom, p in zip(st.columns(3), daftar[i:i + 3]):
            with kolom.container(border=True, key=f"kartu_{awalan}_{p['id']}"):
                tulis(f'<div class="ikon">{ikon(p)}</div><div class="nama">{e(p["nama"])}</div><div class="des">{e(p["deskripsi"])}</div>')
                if st.button("Lihat detail →", key=f"{awalan}_{p['id']}", type="tertiary"):
                    lihat(p["id"])


def beranda():
    with st.container(key="hero"):
        tulis('<h1>Solusi Keuangan Tepat untuk Setiap Kebutuhan</h1>'
              '<p>PINTAR Mandiri, Pusat Informasi Produk &amp; Layanan Terpadu: simpanan, kredit, kartu, investasi, asuransi, digital &amp; merchant.</p>')
        if st.button("Temukan produk yang cocok →", key="cta"):
            pindah("rekomendasi")
    st.header("Produk & layanan")
    cari = st.text_input("Cari produk", placeholder="Cari produk, mis. QRIS, KPR, deposito", label_visibility="collapsed", key="r_cari")
    if cari.strip():
        kata = cari.lower().strip()
        hasil = [p for p in PRODUK if kata in " ".join([p["nama"], p["deskripsi"], p["grup"], *p["tujuan"]]).lower()]
        st.caption(f"{len(hasil)} produk ditemukan")
        grid(hasil, "cari")
    else:
        ada = {p["grup"] for p in PRODUK}
        grup = [g for g in URUT if g in ada] + sorted(ada - set(URUT))
        if st.session_state.get("r_grup") not in grup:
            st.session_state.r_grup = st.session_state.get("grup_akhir", grup[0])
        pilih = st.pills("Kategori", grup, key="r_grup", label_visibility="collapsed") or st.session_state.get("grup_akhir", grup[0])
        st.session_state.grup_akhir = pilih
        grid([p for p in PRODUK if p["grup"] == pilih], "home")
    st.subheader("Butuh bantuan?")
    tiga = st.columns(3)
    with tiga[0].container(border=True, key="kontak_kk"):
        tulis('<div class="orang">Kartu Kredit Mandiri</div><div class="jab">Jelajahi pilihan kartu</div>')
        st.link_button("Kunjungi situs", "https://mandirikartukredit.com", width="stretch")
    for i, (k, pic) in enumerate(zip(tiga[1:], INFO["pic"])):
        with k:
            kartu_pic(pic, f"home{i}")


def produk():
    detail = next((p for p in PRODUK if p["id"] == st.query_params.get("id")), None)
    asal = st.session_state.get("asal", "home")
    if st.button("← Kembali ke rekomendasi" if asal == "rekomendasi" else "← Kembali", key="kembali"):
        pindah(asal)
    if not detail:
        st.warning("Produk tidak ditemukan.")
        return
    with st.container(border=True, key="kartu_grup_detail"):
        sorot = "".join(f'<span class="sorot">✓ {e(x)}</span>' for x in detail.get("fitur", [])[:3])
        tulis(f'<div class="kepala"><div class="ikon besar">{ikon(detail)}</div><div>'
              f'<h1>{e(detail["nama"])} <span class="lencana">{e(detail["grup"])}</span></h1>'
              f'<p>{e(detail["deskripsi"])}</p><div>{sorot}</div></div></div>')
    bagi = [("Fitur utama", "fitur"), ("Syarat & dokumen", "syarat"), ("Biaya & bunga", "biaya"), ("Cara pengajuan", "cara")]
    bagi = [(j, k, detail.get(k)) for j, k in bagi if detail.get(k)]
    for i in range(0, len(bagi), 2):
        for kolom, (judul, kunci, isi) in zip(st.columns(2), bagi[i:i + 2]):
            with kolom.container(border=True, key=f"kartu_grup_{kunci}"):
                st.subheader(judul)
                st.markdown("\n".join(f"- {x}" for x in isi).replace("$", "\\$"))
    st.info(detail["ketentuan"])
    if detail.get("sumber"):
        st.link_button("Sumber informasi", detail["sumber"], icon=":material/open_in_new:")
    st.subheader("Hubungi PIC Sales")
    daftar = pic_produk(detail)
    for i, (kolom, pic) in enumerate(zip(st.columns(2), daftar)):
        with kolom:
            kartu_pic(pic, f"detail{i}", f"Halo, saya ingin tanya tentang {detail['nama']}.")


def rekom():
    import rekomendasi
    rekomendasi.halaman(PRODUK, pic_produk, pindah, lihat, tombol_wa)


def kelola():
    import admin
    admin.halaman(PRODUK, GARIS, pindah)


HALAMAN = {
    "home": st.Page(beranda, title="PINTAR Mandiri", default=True),
    "produk": st.Page(produk, title="Detail produk", url_path="produk"),
    "rekomendasi": st.Page(rekom, title="Rekomendasi", url_path="rekomendasi"),
    "admin": st.Page(kelola, title="Kelola produk", url_path="kelola"),
}
kini = st.navigation(list(HALAMAN.values()), position="hidden")

banner = gambar("banner.jpg")
st.markdown("<style>" + (ROOT / "assets" / "gaya.css").read_text()
            + f'.st-key-hero::before {{background-image:url(data:image/jpeg;base64,{banner})}}</style>', unsafe_allow_html=True)
logo = gambar("logo.png")
merek = f'<img src="data:image/png;base64,{logo}" alt="Bank Mandiri">' if logo else "<b>PINTAR Mandiri</b>"
tulis(f'<div class="atas">{merek}</div>')

kini.run()

tulis(f'<div class="kaki">{e(INFO["footer"])}<br>Bukan situs resmi Bank Mandiri.</div>')
if st.button("Kelola produk", key="ke_admin", type="tertiary"):
    pindah("admin")

# Posisi gulir: detail produk mulai dari atas; beranda & rekomendasi kembali ke posisi terakhir.
jejak = f"{kini.url_path}|{st.query_params.get('id', '')}"
if st.session_state.get("jejak") != jejak:
    st.session_state.jejak = jejak
    st.session_state.nomor = st.session_state.get("nomor", 0) + 1
    st.html("<script>/* %d */\n%s</script>" % (st.session_state.nomor, (ROOT / "assets" / "gulir.js").read_text()),
            unsafe_allow_javascript=True)
