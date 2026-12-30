import base64, json
from html import escape as e
from pathlib import Path
from urllib.parse import quote, urlsplit
import streamlit as st
import minat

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


def tombol_wa(pic, label, key, pesan="", lebar="content", produk="beranda"):
    if pic["wa"].isdigit():
        catat = {"on_click": minat.catat, "args": ("wa", produk)} if minat.aktif() else {}
        st.link_button(label, f"https://wa.me/{pic['wa']}?text={quote(pesan)}", key=key, width=lebar, **catat)
    else:
        st.button(label, key=key, width=lebar, disabled=True, help="Isi nomor WhatsApp di data/info.json")


def url_gmail(surel, subjek=""):
    """Membuka jendela tulis email di Gmail dengan alamat tujuan terisi."""
    return f"https://mail.google.com/mail/?view=cm&fs=1&to={quote(surel)}&su={quote(subjek)}"


def pic_produk(p):
    """PIC khusus produk bila diisi lewat Kelola produk; bila tidak, PIC 1 dan 2."""
    return p.get("pic") or INFO["pic"]


def baris_email(surel, subjek=""):
    """Alamat email satu baris; ukuran huruf mengikuti panjang alamat, diklik membuka Gmail."""
    ukuran = f"min(.74rem, {100 / (len(surel) * .56 + 2):.2f}cqw)"
    return (f'<a href="{e(url_gmail(surel, subjek))}" target="_blank" title="{e(surel)}" '
            f'style="font-size:{ukuran}">&#9993; {e(surel)}</a>')


def kartu_pic(pic, key, pesan=""):
    with st.container(border=True, key=f"kontak_{key}"):
        surel = pic.get("email", "")
        subjek = "Pertanyaan produk Bank Mandiri"
        email = f'<div class="info">{baris_email(surel, subjek)}</div>' if surel else ""
        tulis(f'<div class="orang"><i class="wa"></i>{e(pic["nama"])}</div><div class="jab">{e(pic["jabatan"])}</div>{email}')
        a, b = st.columns(2)
        with a:
            tombol_wa(pic, "WhatsApp", f"pic_{key}", pesan, lebar="stretch")
        if surel:
            b.link_button("Gmail", url_gmail(surel, subjek), key=f"gmail_{key}", width="stretch")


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
    if st.button("Bandingkan produk", key="ke_banding", icon=":material/compare_arrows:"):
        pindah("banding")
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
    for i, pic in enumerate(INFO["pic"]):
        if i % 2 == 0:
            dua = st.columns(2)
        with dua[i % 2]:
            kartu_pic(pic, f"home{i}")


def ke_grup(grup):
    st.session_state.r_grup = st.session_state.grup_akhir = grup
    st.session_state.r_cari = ""
    pindah("home")


def poin(judul, isi):
    if isi:
        baris = "".join(f"<li>{e(x)}</li>" for x in isi).replace("$", "&#36;")
        tulis(f'<div class="judul">{judul}</div><ul class="daftar">{baris}</ul>')


def kontak_samping(p):
    for i, pic in enumerate(pic_produk(p)):
        surel, wa = pic.get("email", ""), pic.get("wa", "")
        inisial = e(pic["nama"].strip()[:1].upper())
        subjek = f"Pertanyaan tentang {p['nama']}"
        info = f'<div>&#9742; {e(wa)}</div>' if wa.isdigit() else ""
        if surel:
            info += baris_email(surel, subjek)
        tulis(f'<div class="sales"><div class="avatar">{inisial}</div><div><b>{e(pic["nama"])}</b>'
              f'<span>{e(pic["jabatan"])}</span></div></div><div class="info">{info}</div>')
        with st.container(key=f"aksi{i}", horizontal=True, gap="small"):
            tombol_wa(pic, "WhatsApp", f"pic_samping{i}", f"Halo, saya ingin tanya tentang {p['nama']}.", lebar="stretch", produk=p["id"])
            if surel:
                st.link_button("Gmail", url_gmail(surel, subjek), key=f"gmail_samping{i}", width="stretch")


def link_produk(pid):
    """Alamat halaman produk. APP_URL di Secrets dipakai bila diisi."""
    try:
        dasar = str(st.secrets["APP_URL"]).strip().rstrip("/")
    except Exception:
        u = urlsplit(st.context.url or "")
        dasar = f"{u.scheme}://{u.netloc}" if u.netloc else ""
    return f"{dasar}/produk?id={quote(pid)}" if dasar else ""


def pesan_bagikan(p):
    """Ringkasan produk siap kirim lewat WhatsApp (*teks* tampil tebal)."""
    baris = [f"*{p['nama']}*", p["deskripsi"]]
    for judul, isi in (("Keunggulan", p.get("fitur", [])[:4]), ("Syarat & dokumen", p.get("syarat", [])[:8])):
        if isi:
            baris += ["", f"*{judul}:*", *[f"- {x}" for x in isi]]
    if tautan := link_produk(p["id"]):
        baris += ["", "Info lengkap:", tautan]
    pic = pic_produk(p)[0]
    kontak = f"Hubungi: {pic['nama']}" + (f" (https://wa.me/{pic['wa']})" if pic.get("wa", "").isdigit() else "")
    baris += ["", kontak, "_Syarat, bunga, dan biaya dapat berubah. Konfirmasi ke petugas._"]
    return "\n".join(baris)


def produk():
    detail = next((p for p in PRODUK if p["id"] == st.query_params.get("id")), None)
    asal = st.session_state.get("asal", "home")
    if not detail:
        st.warning("Produk tidak ditemukan.")
        if st.button("Kembali ke beranda", key="kembali"):
            pindah("home")
        return

    minat.catat_lihat(detail["id"])
    with st.container(key="remah", horizontal=True, vertical_alignment="center", gap="small"):
        if st.button("Beranda", key="remah_home", type="tertiary"):
            pindah("home")
        tulis('<span class="pisah">›</span>')
        if st.button(detail["grup"], key="remah_grup", type="tertiary"):
            ke_grup(detail["grup"])
        tulis(f'<span class="pisah">›</span> <b>{e(detail["nama"])}</b>')

    menu, isi, samping = st.columns([2.2, 5.7, 2.5], gap="medium")

    with menu.container(key="detail_menu"):
        tulis(f'<div class="judulmenu">{e(detail["grup"])}</div>')
        for p in (x for x in PRODUK if x["grup"] == detail["grup"]):
            awalan = "menuaktif" if p["id"] == detail["id"] else "menu"
            if st.button(p["nama"], key=f"{awalan}_{p['id']}", icon=f":material/{ikon(p)}:", type="tertiary", width="stretch"):
                lihat(p["id"], asal)

    with isi.container(key="detail_isi"):
        tulis(f'<div class="kepala"><div class="ikon besar">{ikon(detail)}</div><div>'
              f'<span class="lencana">{e(detail["grup"])}</span><h1>{e(detail["nama"])}</h1>'
              f'<p>{e(detail["deskripsi"])}</p></div></div>')
        tulis("".join(f'<div class="sorot">{e(x)}</div>' for x in detail.get("fitur", [])).replace("$", "&#36;"))
        ringkas, syarat, cara = st.tabs(["Ringkasan", "Syarat & biaya", "Cara pengajuan"])
        with ringkas:
            tulis(f'<p class="ringkas">{e(detail["deskripsi"])}</p>')
            poin("Cocok untuk kebutuhan", detail.get("tujuan"))
            poin("Untuk nasabah", detail.get("untuk"))
        with syarat:
            poin("Syarat dan dokumen", detail.get("syarat"))
            poin("Biaya dan bunga", detail.get("biaya"))
            if not (detail.get("syarat") or detail.get("biaya")):
                st.caption("Belum ada rincian. Tanyakan ke PIC Sales.")
        with cara:
            poin("Langkah pengajuan", detail.get("cara"))
            if not detail.get("cara"):
                st.caption("Belum ada rincian. Tanyakan ke PIC Sales.")
        tulis(f'<div class="catatan">{e(detail["ketentuan"])}</div>')
        if st.button("Bandingkan dengan produk lain", key="banding_detail", icon=":material/compare_arrows:"):
            st.session_state.r_banding = [detail["id"]]
            pindah("banding")
        if detail.get("sumber"):
            st.link_button("Sumber informasi", detail["sumber"], icon=":material/open_in_new:", type="tertiary")

    # Tombol WhatsApp yang selalu terlihat di bawah layar HP.
    utama = pic_produk(detail)[0]
    if utama.get("wa", "").isdigit():
        tombol_wa(utama, "Tanya via WhatsApp", "pic_melayang", f"Halo, saya ingin tanya tentang {detail['nama']}.", lebar="stretch", produk=detail["id"])

    with samping:
        with st.container(key="detail_sales"):
            tulis('<div class="judulsales">Hubungi PIC Sales</div>')
            kontak_samping(detail)
        if st.button("Kembali ke rekomendasi" if asal == "rekomendasi" else "Kembali ke beranda", key="kembali",
                     icon=":material/arrow_back:", width="stretch"):
            pindah(asal)
        pesan = pesan_bagikan(detail)
        st.link_button("Bagikan ke WhatsApp", f"https://wa.me/?text={quote(pesan)}", key="wa_bagikan", width="stretch")
        with st.expander("Lihat atau salin pesan"):
            st.code(pesan, language=None, wrap_lines=True)


def rekom():
    import rekomendasi
    rekomendasi.halaman(PRODUK, pic_produk, pindah, lihat, tombol_wa)


def banding():
    import bandingkan
    bandingkan.halaman(PRODUK, pindah, lihat)


def kelola():
    import admin
    admin.halaman(PRODUK, GARIS, pindah)


HALAMAN = {
    "home": st.Page(beranda, title="PINTAR Mandiri", default=True),
    "produk": st.Page(produk, title="Detail produk", url_path="produk"),
    "rekomendasi": st.Page(rekom, title="Rekomendasi", url_path="rekomendasi"),
    "banding": st.Page(banding, title="Bandingkan produk", url_path="bandingkan"),
    "admin": st.Page(kelola, title="Kelola produk", url_path="kelola"),
}
kini = st.navigation(list(HALAMAN.values()), position="hidden")

banner = gambar("banner.jpg")
st.markdown("<style>" + (ROOT / "assets" / "gaya.css").read_text()
            + f'.st-key-hero::before {{background-image:url(data:image/jpeg;base64,{banner})}}</style>', unsafe_allow_html=True)
logo = gambar("logo.png")
merek = f'<img src="data:image/png;base64,{logo}" alt="Bank Mandiri">' if logo else "<b>PINTAR Mandiri</b>"
gelap = st.session_state.setdefault("gelap", False)
if gelap:
    tulis("<style>" + (ROOT / "assets" / "gelap.css").read_text() + "</style>")
with st.container(key="kepala_atas", horizontal=True, vertical_alignment="center"):
    tulis(f'<div class="merek">{merek}</div>')
    st.button(" ", key="tema", icon=":material/light_mode:" if gelap else ":material/dark_mode:",
              help="Mode terang" if gelap else "Mode gelap",
              on_click=lambda: st.session_state.update(gelap=not st.session_state.gelap))
    tulis(f'<span class="cabang">{e(INFO.get("cabang", "Mandiri KCP Klaten"))}</span>')

# Logo Gmail: pakai assets/gmail.png bila ada, kalau tidak pakai ikon resmi dari server Google.
berkas_gmail = gambar("gmail.png")
logo_gmail = f"data:image/png;base64,{berkas_gmail}" if berkas_gmail else "https://ssl.gstatic.com/ui/v1/icons/mail/rfr/gmail.ico"
tulis(f'<style>[class*="st-key-gmail_"] a::before {{background-image:url("{logo_gmail}")}}</style>')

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
