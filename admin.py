import hmac, json, os, re, shutil, time
from pathlib import Path
import streamlit as st

DATA = Path(__file__).parent / "data" / "produk.json"
KATEGORI = ["Simpanan", "Kredit", "Kartu", "Investasi & Asuransi", "Digital & Merchant", "Wealth Management", "Layanan Bisnis", "Transaksi & Layanan"]
GRUP = ["Simpanan", "Kredit Retail", "UMKM & SME", "Kartu", "Investasi & Asuransi", "Digital & Merchant", "Wealth Management", "Layanan Bisnis", "Transaksi & Layanan"]
DANA = {"Semua jumlah": (0, 1), "Sampai Rp500 juta": (0, 0), "Di atas Rp500 juta": (1, 1)}
WAJIB = {"id", "nama", "kategori", "grup", "deskripsi", "untuk", "tujuan", "fitur", "ketentuan"}


@st.cache_resource
def _percobaan():
    return {"salah": 0, "kunci": 0.0}


def _pin():
    try:
        return str(st.secrets["ADMIN_PIN"])
    except Exception:
        return os.environ.get("ADMIN_PIN", "")


def _simpan(produk):
    if DATA.exists():
        shutil.copy(DATA, DATA.with_name("produk.backup.json"))
    sementara = DATA.with_suffix(".tmp")
    sementara.write_text(json.dumps(produk, ensure_ascii=False, indent=1), encoding="utf-8")
    sementara.replace(DATA)


def _masuk():
    pin, coba = _pin(), _percobaan()
    if not pin:
        st.error("PIN belum diatur. Isi ADMIN_PIN di .streamlit/secrets.toml.")
        return
    with st.form("login"):
        isian = st.text_input("PIN admin", type="password")
        ok = st.form_submit_button("Masuk", type="primary")
    if ok:
        if time.time() < coba["kunci"]:
            st.error("Terlalu banyak percobaan. Coba lagi beberapa menit lagi.")
        elif hmac.compare_digest(isian.encode(), pin.encode()):
            coba["salah"] = 0
            st.session_state.admin = True
            st.rerun()
        else:
            coba["salah"] += 1
            if coba["salah"] >= 5:
                coba.update(salah=0, kunci=time.time() + 300)
            st.error("PIN salah.")


def halaman(produk, ikon_bawaan, pindah):
    if st.button("← Beranda"):
        pindah("home")
    st.title("Kelola Produk")
    if not st.session_state.get("admin"):
        _masuk()
        return
    if pesan := st.session_state.pop("pesan", None):
        st.success(pesan)
    st.button("Keluar", on_click=lambda: st.session_state.pop("admin", None))

    BARU = "➕ Tambah produk baru"
    peta = {p["id"]: p for p in produk}
    pilih = st.selectbox("Pilih produk", [BARU, *peta], format_func=lambda i: peta[i]["nama"] if i in peta else i)
    p = peta.get(pilih, {})
    k = lambda nama: f"{nama}_{pilih}"
    daftar = lambda teks: [b.strip().lstrip("-• ").strip() for b in teks.splitlines() if b.strip()]
    opsi = lambda dasar, kunci: list(dict.fromkeys(dasar + [x[kunci] for x in produk]))

    with st.form(k("form")):
        nama = st.text_input("Nama produk", p.get("nama", ""), key=k("nama"))
        c1, c2 = st.columns(2)
        kategori_opsi, grup_opsi = opsi(KATEGORI, "kategori"), opsi(GRUP, "grup")
        kategori = c1.selectbox("Kategori", kategori_opsi, index=kategori_opsi.index(p.get("kategori", "Kredit")), key=k("kat"))
        grup = c2.selectbox("Bagian di beranda", grup_opsi, index=grup_opsi.index(p.get("grup", "Kredit Retail")), key=k("grup"))
        deskripsi = st.text_area("Deskripsi singkat", p.get("deskripsi", ""), key=k("des"))
        st.caption("Untuk isian di bawah, tulis satu poin per baris.")
        isi = {}
        for kunci, label in [("fitur", "Fitur utama"), ("syarat", "Syarat & dokumen"), ("biaya", "Biaya & bunga"), ("cara", "Cara pengajuan")]:
            isi[kunci] = st.text_area(label, "\n".join(p.get(kunci, [])), height=160, key=k(kunci))
        untuk = st.multiselect("Untuk", ["Pribadi", "Usaha"], p.get("untuk", ["Pribadi"]), key=k("untuk"))
        semua_tujuan = sorted({t for x in produk for t in x["tujuan"]})
        tujuan = st.multiselect("Tujuan (untuk halaman rekomendasi)", semua_tujuan, p.get("tujuan", []), key=k("tuj"))
        tujuan_baru = st.text_input("Tujuan baru (opsional)", key=k("tujbaru"))
        rentang = (p.get("min_dana", 0), p.get("max_dana", 1))
        dana = st.selectbox("Rentang dana (khusus kredit)", list(DANA), index=list(DANA.values()).index(rentang), key=k("dana"))
        ikon_opsi = sorted(set(ikon_bawaan.values()) | {x["ikon"] for x in produk if x.get("ikon")} | {"account_balance"})
        ikon_kini = p.get("ikon") or ikon_bawaan.get(p.get("id"), "account_balance")
        ikon = st.selectbox("Ikon", ikon_opsi, index=ikon_opsi.index(ikon_kini), format_func=lambda i: i.replace("_", " "), key=k("ikon"))
        sumber = st.text_input("Link sumber (opsional)", p.get("sumber", ""), key=k("sumber"))
        ketentuan = st.text_area("Catatan / ketentuan", p.get("ketentuan", "Syarat dapat berubah; konfirmasi ke petugas."), key=k("ket"))
        st.markdown("**PIC Sales khusus produk ini**")
        st.caption("Kosongkan semua untuk memakai PIC 1 dan PIC 2 bawaan. Jika diisi, hanya PIC ini yang tampil di produk ini.")
        lama = p.get("pic", [])
        pic_isi = []
        for n, kolom in enumerate(st.columns(2)):
            isian = lama[n] if n < len(lama) else {}
            with kolom:
                pic_isi.append({kunci: st.text_input(f"{label} PIC {n + 1}", isian.get(kunci, ""), key=k(f"pic{n}{kunci}")).strip()
                                for kunci, label in [("nama", "Nama"), ("jabatan", "Jabatan"), ("wa", "No. WhatsApp"), ("email", "Email")]})
        simpan = st.form_submit_button("Simpan", type="primary")

    if simpan:
        pics, salah_pic = [], ""
        for x in pic_isi:
            if not any(x.values()):
                continue
            x["wa"] = re.sub(r"\D", "", x["wa"])
            if x["wa"].startswith("0"):
                x["wa"] = "62" + x["wa"][1:]
            if not x["nama"] or not (x["wa"] or x["email"]):
                salah_pic = "PIC khusus perlu nama, dan nomor WhatsApp atau email."
            elif x["wa"] and not 9 <= len(x["wa"]) <= 15:
                salah_pic = "Nomor WhatsApp PIC tidak valid."
            elif x["email"] and not re.fullmatch(r"[^@\s]+@[^@\s]+\.[^@\s]+", x["email"]):
                salah_pic = "Format email PIC tidak valid."
            pics.append(x)
        if tujuan_baru.strip():
            tujuan = [*tujuan, tujuan_baru.strip()]
        if salah_pic:
            st.error(salah_pic)
        elif not (nama.strip() and deskripsi.strip() and untuk):
            st.error("Nama, deskripsi, dan 'Untuk' wajib diisi.")
        elif sumber.strip() and not sumber.strip().startswith(("https://", "http://")):
            st.error("Link sumber harus diawali https://")
        else:
            id_ = p.get("id")
            if not id_:
                dasar = re.sub(r"[^a-z0-9]+", "-", nama.lower()).strip("-") or "produk"
                id_, n = dasar, 2
                while id_ in peta:
                    id_, n = f"{dasar}-{n}", n + 1
            baru = {**p, "id": id_, "nama": nama.strip(), "kategori": kategori, "grup": grup, "deskripsi": deskripsi.strip(),
                    "untuk": untuk, "tujuan": tujuan, **{x: daftar(y) for x, y in isi.items()},
                    "min_dana": DANA[dana][0], "max_dana": DANA[dana][1], "ikon": ikon,
                    "sumber": sumber.strip(), "ketentuan": ketentuan.strip(), "pic": pics}
            _simpan([baru if x["id"] == id_ else x for x in produk] if p else [*produk, baru])
            st.session_state.pesan = f"'{baru['nama']}' tersimpan."
            st.rerun()

    if p:
        with st.expander("Hapus produk ini"):
            yakin = st.checkbox(f"Ya, hapus {p['nama']}", key=k("yakin"))
            if st.button("Hapus", disabled=not yakin, key=k("hapus")):
                _simpan([x for x in produk if x["id"] != pilih])
                st.session_state.pesan = f"'{p['nama']}' dihapus."
                st.rerun()

    st.subheader("Cadangan data")
    st.download_button("Unduh produk.json", DATA.read_bytes(), "produk.json", "application/json")
    berkas = st.file_uploader("Pulihkan dari produk.json", type="json")
    if berkas and st.button("Ganti semua data dengan berkas ini"):
        try:
            data = json.loads(berkas.getvalue().decode("utf-8"))
            assert data and all(WAJIB <= set(x) for x in data)
        except Exception:
            st.error("Berkas tidak valid.")
        else:
            _simpan(data)
            st.session_state.pesan = "Data dipulihkan."
            st.rerun()
