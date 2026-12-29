"""Halaman membandingkan 2-3 produk berdampingan."""
import re
from html import escape as e
import streamlit as st
import rekomendasi

# (judul baris, bagian data yang dibaca, pola kata)
BARIS = [("Limit", ("fitur",), r"limit|plafon"),
         ("Bunga", ("fitur", "biaya"), r"bunga|flat"),
         ("Jangka waktu", ("fitur", "syarat"), r"jangka|tenor|(sampai|hingga|s\.d\.)\s*\d+\s*tahun"),
         ("Agunan", ("fitur", "syarat", "biaya"), r"agunan|jaminan")]


def cari_poin(p, bagian, pola):
    return list(dict.fromkeys(x for b in bagian for x in p.get(b, []) if re.search(pola, x, re.I) and not x.startswith("Ilustrasi")))


def _sel(isi):
    if isinstance(isi, str):
        return e(isi)
    return "<ul>" + "".join(f"<li>{e(x)}</li>" for x in isi) + "</ul>" if isi else '<span class="kosong">Tidak tercantum</span>'


def _tabel(pilihan, tambahan):
    baris = [("Bagian", [p["grup"] for p in pilihan]), ("Untuk", [", ".join(p["untuk"]) for p in pilihan]), *tambahan]
    baris += [(judul, [cari_poin(p, bagian, pola) for p in pilihan]) for judul, bagian, pola in BARIS]
    baris += [(judul, [p.get(k, []) for p in pilihan]) for judul, k in
              (("Fitur utama", "fitur"), ("Syarat & dokumen", "syarat"), ("Biaya", "biaya"), ("Cara pengajuan", "cara"))]
    kepala = "".join(f"<th>{e(p['nama'])}</th>" for p in pilihan)
    isi = "".join(f"<tr><th>{judul}</th>" + "".join(f"<td>{_sel(x)}</td>" for x in sel) + "</tr>" for judul, sel in baris)
    return f'<div class="banding"><table><thead><tr><th></th>{kepala}</tr></thead><tbody>{isi}</tbody></table></div>'.replace("$", "&#36;")


def halaman(produk, pindah, lihat):
    if st.button("← Beranda"):
        pindah("home")
    st.title("Bandingkan produk")
    peta = {p["id"]: p for p in produk}
    st.session_state.r_banding = [i for i in st.session_state.get("r_banding", []) if i in peta]
    pilih = st.multiselect("Pilih 2 atau 3 produk", list(peta), format_func=lambda i: peta[i]["nama"], max_selections=3, key="r_banding",
                           placeholder="mis. KUR dan KUM")
    if len(pilih) < 2:
        st.info("Pilih minimal dua produk.")
        return
    pilihan = [peta[i] for i in pilih]
    tambahan = []
    if any(p["kategori"] == "Kredit" for p in pilihan):
        with st.container(border=True, key="hitung_banding"):
            a, b, c = st.columns(3)
            dana = a.number_input("Dana pinjaman (juta Rp)", 1, 100_000, 100, step=10, key="r_banding_dana")
            tenor = b.number_input("Jangka waktu (tahun)", 1, 40, 3, key="r_banding_tenor")
            bunga = c.number_input("Asumsi bunga (% per tahun)", 0.0, 40.0, step=0.25, key="r_banding_bunga",
                                   help="Dipakai untuk produk yang bunganya belum tercatat. 0 = belum diisi.")
        sel = []
        for p in pilihan:
            hitung = rekomendasi.perkiraan(p["id"], {"siapa": "Usaha", "dana": dana, "tenor": tenor, "bunga": bunga}) if p["kategori"] == "Kredit" else None
            if not hitung:
                sel.append("Tidak berlaku")
            elif not hitung[0]:
                sel.append("Isi asumsi bunga")
            else:
                sel.append(f"{hitung[0]} ({hitung[1]})")
        tambahan.append(("Perkiraan cicilan", sel))
    st.markdown(_tabel(pilihan, tambahan), unsafe_allow_html=True)
    st.caption("Diambil dari data produk di aplikasi ini. Cicilan belum termasuk biaya dan bukan persetujuan kredit; konfirmasi ke petugas.")
    for kolom, p in zip(st.columns(len(pilihan)), pilihan):
        if kolom.button(f"Detail {p['nama']}", key=f"banding_{p['id']}", width="stretch"):
            lihat(p["id"])
