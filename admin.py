import base64, hashlib, hmac, json, os, re, shutil, time
import urllib.error, urllib.request
from pathlib import Path
import streamlit as st
import minat

DATA = Path(__file__).parent / "data" / "produk.json"
KATEGORI = ["Simpanan", "Kredit", "Kartu", "Investasi & Asuransi", "Digital & Merchant", "Wealth Management", "Layanan Bisnis", "Transaksi & Layanan"]
GRUP = ["Simpanan", "Kredit Retail", "UMKM & SME", "Kartu", "Investasi & Asuransi", "Digital & Merchant", "Wealth Management", "Layanan Bisnis", "Transaksi & Layanan"]
DANA = {"Semua jumlah": (0, 1), "Sampai Rp500 juta": (0, 0), "Di atas Rp500 juta": (1, 1)}
WAJIB = {"id", "nama", "kategori", "grup", "deskripsi", "untuk", "tujuan", "fitur", "ketentuan"}


@st.cache_resource
def _percobaan():
    return {"salah": 0, "kunci": 0.0}


def _rahasia(nama, bawaan=""):
    """Baca dari Secrets Streamlit, atau dari variabel lingkungan."""
    try:
        return str(st.secrets[nama]).strip()
    except Exception:
        return os.environ.get(nama, bawaan).strip()


def _pin():
    return _rahasia("ADMIN_PIN")


def _github_aktif():
    return bool(_rahasia("GITHUB_TOKEN") and _rahasia("GITHUB_REPO"))


def _github(metode, url, isi=None):
    permintaan = urllib.request.Request(url, method=metode, data=json.dumps(isi).encode() if isi else None, headers={
        "Authorization": f"Bearer {_rahasia('GITHUB_TOKEN')}", "Accept": "application/vnd.github+json", "User-Agent": "pintar-mandiri"})
    with urllib.request.urlopen(permintaan, timeout=20) as jawaban:
        return json.load(jawaban)


def _kirim_github(baru):
    """Simpan produk.json ke GitHub. Mengembalikan pesan kesalahan, atau "" bila berhasil."""
    repo, jalur = _rahasia("GITHUB_REPO"), _rahasia("GITHUB_PATH", "data/produk.json")
    cabang = _rahasia("GITHUB_BRANCH")
    url = f"https://api.github.com/repos/{repo}/contents/{jalur}"
    try:
        lama = _github("GET", url + (f"?ref={cabang}" if cabang else ""))
        # Jangan menimpa perubahan yang dibuat langsung di GitHub dan belum sampai ke aplikasi.
        isi_lokal = DATA.read_bytes()
        if lama["sha"] != hashlib.sha1(b"blob %d\0" % len(isi_lokal) + isi_lokal).hexdigest():
            return "Data di GitHub berbeda dengan data di aplikasi. Klik Reboot app di Streamlit, lalu ulangi."
        kiriman = {"message": "Ubah data produk lewat web", "sha": lama["sha"], "content": base64.b64encode(baru).decode()}
        if cabang:
            kiriman["branch"] = cabang
        _github("PUT", url, kiriman)
    except urllib.error.HTTPError as galat:
        arti = {401: "Token salah atau sudah kedaluwarsa.", 403: "Token belum diberi izin Contents: Read and write.",
                404: "Repository atau file tidak ditemukan. Periksa GITHUB_REPO, GITHUB_PATH, dan akses token.",
                409: "File baru saja berubah. Coba simpan lagi."}
        return arti.get(galat.code, f"GitHub menolak (kode {galat.code}).")
    except Exception:
        return "Tidak bisa terhubung ke GitHub. Coba lagi."
    return ""


def _simpan(produk):
    """Simpan data. Bila sinkron aktif, GitHub harus berhasil dulu."""
    baru = json.dumps(produk, ensure_ascii=False, indent=1).encode("utf-8")
    if _github_aktif() and (galat := _kirim_github(baru)):
        st.error(f"Belum tersimpan. {galat}")
        return False
    if DATA.exists():
        shutil.copy(DATA, DATA.with_name("produk.backup.json"))
    sementara = DATA.with_suffix(".tmp")
    sementara.write_bytes(baru)
    sementara.replace(DATA)
    return True


def _berhasil(pesan):
    ke = " dan dikirim ke GitHub" if _github_aktif() else " (hanya di aplikasi, belum ke GitHub)"
    st.session_state.pesan = pesan + ke + "."
    for kunci in [x for x in st.session_state if "_pic" in x or x.startswith(("jumlah_pic", "massal_"))]:
        del st.session_state[kunci]
    st.rerun()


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


def _rapikan_pic(pic_isi):
    """Buang isian kosong, rapikan nomor, dan periksa. Mengembalikan (daftar_pic, pesan_salah)."""
    pics, salah = [], ""
    for x in pic_isi:
        x = dict(x)
        if not any(x.values()):
            continue
        x["wa"] = re.sub(r"\D", "", x["wa"])
        if x["wa"].startswith("0"):
            x["wa"] = "62" + x["wa"][1:]
        if not x["nama"] or not (x["wa"] or x["email"]):
            salah = "PIC perlu nama, dan nomor WhatsApp atau email."
        elif x["wa"] and not 9 <= len(x["wa"]) <= 15:
            salah = f"Nomor WhatsApp {x['nama']} tidak valid."
        elif x["email"] and not re.fullmatch(r"[^@\s]+@[^@\s]+\.[^@\s]+", x["email"]):
            salah = f"Format email {x['nama']} tidak valid."
        pics.append(x)
    return pics, salah


def _isian_pic(lama, awalan):
    """Kolom isian PIC, jumlahnya bisa ditambah."""
    kunci_jumlah = f"jumlah_pic_{awalan}"
    jumlah = st.session_state.setdefault(kunci_jumlah, max(2, len(lama)))
    pic_isi = []
    for n in range(jumlah):
        isian = lama[n] if n < len(lama) else {}
        if n % 2 == 0:
            kolom = st.columns(2)
        with kolom[n % 2]:
            pic_isi.append({k: st.text_input(f"{label} PIC {n + 1}", isian.get(k, ""), key=f"{awalan}_{n}{k}").strip()
                            for k, label in [("nama", "Nama"), ("jabatan", "Jabatan"), ("wa", "No. WhatsApp"), ("email", "Email")]})
    st.button("Tambah PIC", icon=":material/person_add:", key=f"{awalan}_tambah",
              on_click=lambda: st.session_state.update({kunci_jumlah: st.session_state[kunci_jumlah] + 1}))
    return pic_isi


def _pic_massal(produk):
    """Ganti PIC beberapa produk sekaligus. Data lain tidak disentuh."""
    peta = {p["id"]: p for p in produk}
    nama = lambda i: peta[i]["nama"]
    with st.container(border=True, key="form_produk"):
        st.markdown("**1. Pilih produk**")
        bagian = st.multiselect("Semua produk di bagian", list(dict.fromkeys(p["grup"] for p in produk)),
                                placeholder="mis. UMKM & SME", key="massal_bagian")
        satuan = st.multiselect("Produk tertentu", list(peta), format_func=nama, placeholder="mis. KUR, KUM", key="massal_satuan")
        pilih = [i for i, p in peta.items() if p["grup"] in bagian or i in satuan]
        if pilih:
            st.caption(f"{len(pilih)} produk dipilih. PIC yang tampil sekarang:")
            baris = [f"- {nama(i)}: {', '.join(x['nama'] for x in peta[i].get('pic', [])) or 'PIC bawaan'}" for i in pilih]
            st.text("\n".join(baris))

        st.markdown("**2. PIC yang baru**")
        cara = st.radio("Pilihan", ["Isi PIC baru", "Kembalikan ke PIC bawaan"], key="massal_cara", label_visibility="collapsed")
        pics, salah = [], ""
        if cara == "Isi PIC baru":
            punya = [i for i, p in peta.items() if p.get("pic")]
            sumber = st.selectbox("Salin isian dari produk (opsional)", ["", *punya],
                                  format_func=lambda i: nama(i) if i else "Isi sendiri", key="massal_sumber")
            isi = _isian_pic(peta[sumber]["pic"] if sumber else [], f"massal_{sumber}")
            pics, salah = _rapikan_pic(isi)
            st.caption("PIC lama pada produk terpilih akan diganti seluruhnya.")

        yakin = st.checkbox(f"Ya, ganti PIC pada {len(pilih)} produk", key="massal_yakin")
        if st.button("Simpan PIC", type="primary", disabled=not (pilih and yakin), width="stretch", key="massal_simpan"):
            if salah:
                st.error(salah)
            elif cara == "Isi PIC baru" and not pics:
                st.error("Isi minimal satu PIC.")
            elif _simpan([{**p, "pic": [dict(x) for x in pics]} if p["id"] in pilih else p for p in produk]):
                _berhasil(f"PIC pada {len(pilih)} produk diganti")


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
    if _github_aktif():
        st.caption("✅ Sinkron GitHub aktif.")
    else:
        st.warning("Sinkron GitHub belum aktif: perubahan bisa hilang saat aplikasi dimulai ulang. Lihat README.")

    MASSAL = "Ganti PIC banyak produk"
    LAPORAN = "Laporan minat"
    menu = st.segmented_control("Menu", ["Edit satu produk", MASSAL, LAPORAN], default="Edit satu produk",
                                key="menu_admin", label_visibility="collapsed")
    if menu == LAPORAN:
        minat.laporan(produk)
        return
    if menu == MASSAL:
        _pic_massal(produk)
        return

    BARU = "➕ Tambah produk baru"
    peta = {p["id"]: p for p in produk}
    pilih = st.selectbox("Pilih produk", [BARU, *peta], format_func=lambda i: peta[i]["nama"] if i in peta else i)
    p = peta.get(pilih, {})
    k = lambda nama: f"{nama}_{pilih}"
    daftar = lambda teks: [b.strip().lstrip("-• ").strip() for b in teks.splitlines() if b.strip()]
    opsi = lambda dasar, kunci: list(dict.fromkeys(dasar + [x[kunci] for x in produk]))

    with st.container(border=True, key="form_produk"):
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
        st.caption("Kosongkan semua untuk memakai PIC bawaan. Jika diisi, hanya PIC ini yang tampil di produk ini. "
                   "Untuk menghapus satu PIC, kosongkan semua isiannya lalu Simpan.")
        lama = p.get("pic", [])
        jumlah = st.session_state.setdefault(k("jumlah_pic"), max(2, len(lama)))
        pic_isi = []
        for n in range(jumlah):
            isian = lama[n] if n < len(lama) else {}
            if n % 2 == 0:
                kolom = st.columns(2)
            with kolom[n % 2]:
                pic_isi.append({kunci: st.text_input(f"{label} PIC {n + 1}", isian.get(kunci, ""), key=k(f"pic{n}{kunci}")).strip()
                                for kunci, label in [("nama", "Nama"), ("jabatan", "Jabatan"), ("wa", "No. WhatsApp"), ("email", "Email")]})
        st.button("Tambah PIC", icon=":material/person_add:", key=k("tambah_pic"),
                  on_click=lambda kunci=k("jumlah_pic"): st.session_state.update({kunci: st.session_state[kunci] + 1}))
        simpan = st.button("Simpan", type="primary", key=k("simpan"), width="stretch")

    if simpan:
        pics, salah_pic = _rapikan_pic(pic_isi)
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
            if _simpan([baru if x["id"] == id_ else x for x in produk] if p else [*produk, baru]):
                _berhasil(f"'{baru['nama']}' tersimpan")

    if p:
        with st.expander("Hapus produk ini"):
            yakin = st.checkbox(f"Ya, hapus {p['nama']}", key=k("yakin"))
            if st.button("Hapus", disabled=not yakin, key=k("hapus")):
                if _simpan([x for x in produk if x["id"] != pilih]):
                    _berhasil(f"'{p['nama']}' dihapus")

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
            if _simpan(data):
                _berhasil("Data dipulihkan")
