"""Rekomendasi personal berbasis profil. Aturan di bawah diambil dari syarat produk;
urutan prioritasnya adalah panduan awal, bukan kebijakan resmi bank."""
import re
from html import escape as e
import streamlit as st


def nilai(pid, x):
    """Kembalikan (skor, alasan, hal_yang_perlu_dicek, tidak_memenuhi)."""
    s, ya, cek, tidak = 0, [], [], []

    def syarat(ok, pesan):
        if not ok:
            tidak.append(pesan)

    def plus(n, pesan):
        nonlocal s
        s += n
        ya.append(pesan)

    pribadi = x["siapa"] == "Pribadi"
    umur, gaji, dana = x.get("umur", 30), x.get("gaji", 0), x.get("dana", 0)
    kerja = x.get("kerja", "")
    lama, omzet = x.get("lama", 0), x.get("omzet", 0)

    if pid == "ksm":
        syarat(umur >= 21, "usia minimal 21 tahun")
        syarat(gaji >= 3, "penghasilan minimal Rp3 juta")
        syarat(kerja == "Pegawai tetap", "diperuntukkan bagi pegawai berpenghasilan tetap")
        syarat(dana <= 1000, "limit maksimal Rp1 miliar")
        plus(2, "tanpa agunan")
        if x.get("payroll"): plus(2, "gajimu lewat Mandiri")
    elif pid == "multiguna":
        syarat(x.get("aset"), "perlu sertifikat properti sebagai agunan")
        syarat(umur >= 21, "usia minimal 21 tahun")
        syarat(gaji >= (5 if x.get("payroll") else 6), "penghasilan minimal Rp5 juta (payroll) atau Rp6 juta")
        syarat(kerja not in ("Pelajar/Mahasiswa", "Pensiunan"), "untuk pegawai, profesional, atau wiraswasta")
        if x.get("aset"): plus(3, "kamu punya properti untuk agunan")
        if dana > 500: plus(2, "cocok untuk dana besar")
    elif pid == "kpr":
        syarat(umur >= 21, "usia minimal 21 tahun")
        syarat(gaji >= 4, "penghasilan minimal sekitar Rp4–5 juta")
        syarat(kerja not in ("Pelajar/Mahasiswa", "Pensiunan"), "perlu penghasilan aktif")
        plus(2, "rumah baru atau second, tenor panjang")
    elif pid == "flpp":
        batas = {"Jawa (luar Jabodetabek), Sumatera, NTT, NTB": (8.5, 10), "Kalimantan, Sulawesi, Kepri, Babel, Maluku, Bali": (9, 11),
                 "Papua": (10.5, 12), "Jabodetabek": (12, 14)}[x.get("zona", "Jawa (luar Jabodetabek), Sumatera, NTT, NTB")]
        syarat(gaji <= batas[x.get("menikah", False)], "penghasilan di atas batas KPR subsidi")
        syarat(21 <= umur < 55, "usia 21 tahun, lunas maksimal 55 tahun")
        syarat(not x.get("aset"), "ditujukan untuk pembelian rumah pertama")
        plus(4, "penghasilanmu masuk batas subsidi: bunga 5% tetap")
        cek.append("program berlaku s.d. 31 Des 2026")
    elif pid == "takeover":
        plus(3, "memindahkan KPR yang sudah berjalan")
    elif pid == "kkb":
        syarat(umur >= 21, "usia minimal 21 tahun")
        syarat(gaji >= 3, "penghasilan minimal Rp3 juta (motor) / Rp5 juta (mobil)")
        plus(2, "kendaraan baru atau bekas")
        cek.append("harus sudah jadi nasabah minimal 3 bulan")
    elif pid == "kur":
        syarat(lama >= 0.5, "usaha minimal berjalan 6 bulan")
        syarat(dana <= 500, "limit maksimal Rp500 juta")
        syarat(not x.get("kredit_lain"), "belum pernah menerima kredit komersial di atas Rp20 juta")
        plus(5, "bunga bersubsidi 6–9% per tahun")
    elif pid == "kum":
        syarat(dana <= 500, "limit maksimal Rp500 juta")
        plus(3, "cicilan tetap untuk usaha mikro")
        if not x.get("agunan"): cek.append("perlu agunan aset tetap atau objek yang dibiayai")
    elif pid in ("kmk", "ki"):
        syarat(dana > 500, "limit dimulai di atas Rp500 juta")
        plus(4, "limit sampai Rp25 miliar")
        if not x.get("agunan"): cek.append("siapkan dokumen agunan")
    elif pid == "api":
        syarat(x.get("badan"), "khusus badan usaha")
        syarat(lama >= 1, "izin usaha minimal 1 tahun")
        syarat(x.get("erp"), "perlu ERP atau platform digital")
        plus(4, "terhubung langsung ke sistemmu")
    elif pid == "qris":
        plus(4, "biaya 0% untuk transaksi kecil")
    elif pid == "merchant":
        if omzet <= 100: plus(3, "kasir gratis, pas untuk usaha kecil")
        cek.append("ponsel Android 10 ke atas")
    elif pid == "edc":
        if omzet > 100: plus(5, "omzetmu besar, pembeli bisa bayar pakai kartu")
        else: plus(1, "menerima kartu debit dan kredit")
    elif pid == "kopra":
        if x.get("badan"): plus(3, "kelola kas badan usaha")
    elif pid == "giro":
        if x.get("badan") or omzet > 100: plus(3, "cocok untuk transaksi usaha bernilai besar")
    elif pid == "tabbisnis":
        if not x.get("badan") and omzet <= 100: plus(3, "praktis untuk usaha perorangan")
        cek.append("saldo akhir bulan minimal Rp10 juta")
    elif pid == "prioritas":
        syarat(x.get("kelolaan", 0) >= 1000, "dana kelolaan minimal Rp1 miliar")
        plus(6, "danamu memenuhi syarat Prioritas")
    elif pid in ("private", "epe"):
        syarat(x.get("kelolaan", 0) >= 1000, "untuk nasabah dengan dana kelolaan besar")
        cek.append("konfirmasi syarat ke petugas")
    elif pid == "cc":
        syarat(umur >= 21, "usia minimal 21 tahun")
        syarat(gaji >= 10, "Livin' Everyday perlu penghasilan Rp10 juta")
        plus(2, "bebas iuran tahunan (Livin' Everyday)")
    elif pid == "tagihan":
        syarat(dana > 500, "limit dimulai di atas Rp500 juta")
        plus(2, "membiayai invoice ke prinsipal")
        cek.append("perlu rekomendasi prinsipal")
    elif pid in ("va", "autodebit", "smartacc"):
        syarat(x.get("badan"), "untuk perusahaan")
        plus(2, "membantu kelola penerimaan perusahaan")
    elif pid == "corporate":
        syarat(x.get("badan"), "untuk perusahaan")
        plus(3, "kontrol pengeluaran karyawan")
        cek.append("perlu kerja sama (PKS) dengan Mandiri")
    elif pid == "simakmur":
        if gaji < 3: plus(2, "tanpa saldo minimum dan admin")
    elif pid == "tabrencana":
        syarat(18 <= umur < 70, "usia 18–70 tahun")
        plus(4, "setoran otomatis dengan asuransi gratis")
    elif pid == "tabnow":
        if umur <= 30: plus(3, "buka dari ponsel, biaya admin rendah")
    elif pid == "tabunganku":
        if gaji < 3: plus(4, "tanpa admin bulanan")
    elif pid == "tabungan":
        if gaji >= 3: plus(2, "tabungan harian lengkap")
    elif pid == "deposito":
        syarat(x.get("kelolaan", 0) >= 10, "setoran minimal Rp10 juta")
        if x.get("risiko") == "Aman": plus(4, "sesuai profil amanmu")
    elif pid == "obligasi":
        if x.get("risiko") in ("Aman", "Seimbang"): plus(3, "SBN mulai Rp1 juta")
    elif pid == "reksadana":
        if x.get("risiko") in ("Seimbang", "Berani"): plus(4, "sesuai profil risikomu, mulai Rp10 ribu")
    elif pid == "asuransi":
        if x.get("menikah"): plus(2, "melindungi keluarga")
    if not pribadi and pid in ("kur", "kum", "kmk", "ki") and lama < 0.5:
        cek.append("usaha masih sangat baru")
    return s, ya, cek, tidak


def _format(key):
    angka = re.sub(r"\D", "", st.session_state[key])[:13]
    st.session_state[key] = f"{int(angka):,}".replace(",", ".") if angka else ""


def rupiah(label, key, awal):
    """Isian nominal dengan titik ribuan. Hasilnya dalam juta, dipakai aturan kelayakan."""
    st.session_state.setdefault(key, f"{awal:,}".replace(",", "."))
    st.session_state[key] = st.session_state[key]  # tetap tersimpan saat kolom disembunyikan
    st.text_input(label, key=key, on_change=_format, args=(key,), placeholder="contoh 8.000.000")
    return int(re.sub(r"\D", "", st.session_state[key]) or 0) / 1_000_000


def _form(produk):
    for kunci, awal in {"r_umur": 30, "r_lama": 2.0, "r_siapa": "Pribadi"}.items():
        st.session_state.setdefault(kunci, awal)
    x = {"siapa": st.radio("Saya mencari untuk", ["Pribadi", "Usaha"], horizontal=True, key="r_siapa")}
    opsi = sorted({t for p in produk if x["siapa"] in p["untuk"] for t in p["tujuan"]})
    st.session_state.r_tujuan = [t for t in st.session_state.get("r_tujuan", []) if t in opsi]
    x["tujuan"] = st.multiselect("Kebutuhan (boleh lebih dari satu)", opsi, placeholder="Pilih kebutuhan", key="r_tujuan")
    perlu = {p["id"] for p in produk if x["siapa"] in p["untuk"] and set(p["tujuan"]) & set(x["tujuan"])}
    kredit = any(p["kategori"] == "Kredit" and p["id"] in perlu for p in produk)
    x["nama"] = st.text_input("Nama nasabah (opsional)", key="r_nama")
    if x["siapa"] == "Pribadi":
        x["umur"] = st.number_input("Usia", 17, 80, key="r_umur")
        x["kerja"] = st.selectbox("Pekerjaan", ["Pegawai tetap", "Pegawai kontrak", "Wiraswasta", "Profesional", "Pensiunan", "Pelajar/Mahasiswa"], key="r_kerja")
        x["gaji"] = rupiah("Penghasilan per bulan (Rp)", "r_gaji", 8_000_000)
        x["menikah"] = st.checkbox("Sudah menikah", key="r_menikah")
        x["payroll"] = st.checkbox("Gaji dibayar lewat Mandiri", key="r_payroll")
        if perlu & {"deposito", "prioritas", "private", "epe", "reksadana", "obligasi"}:
            x["kelolaan"] = rupiah("Total tabungan & investasi (Rp)", "r_kelolaan", 20_000_000)
        if perlu & {"deposito", "reksadana", "obligasi"}:
            x["risiko"] = st.radio("Profil risiko", ["Aman", "Seimbang", "Berani"], horizontal=True, key="r_risiko")
        if kredit:
            x["aset"] = st.checkbox("Sudah punya properti bersertifikat", key="r_aset")
        if "flpp" in perlu:
            x["zona"] = st.selectbox("Wilayah", ["Jawa (luar Jabodetabek), Sumatera, NTT, NTB", "Kalimantan, Sulawesi, Kepri, Babel, Maluku, Bali", "Papua", "Jabodetabek"], key="r_zona")
    else:
        x["badan"] = st.radio("Bentuk usaha", ["Perorangan", "Badan usaha"], horizontal=True, key="r_badan") == "Badan usaha"
        x["lama"] = st.number_input("Lama usaha (tahun)", 0.0, 100.0, step=0.5, key="r_lama")
        x["omzet"] = rupiah("Omzet per bulan (Rp)", "r_omzet", 50_000_000)
        if "api" in perlu:
            x["erp"] = st.checkbox("Sudah memakai ERP / sistem digital", key="r_erp")
        if kredit:
            x["agunan"] = st.checkbox("Punya agunan", key="r_agunan")
            x["kredit_lain"] = st.checkbox("Pernah menerima kredit komersial di atas Rp20 juta", key="r_kredit_lain")
    if kredit:
        x["dana"] = rupiah("Dana yang dibutuhkan (Rp)", "r_dana", 100_000_000)
    return x


def halaman(produk, pic_produk, pindah, lihat, tombol_wa):
    if st.button("← Beranda"):
        pindah("home")
    st.title("Rekomendasi untukmu")
    st.write("Ceritakan profil dan kebutuhanmu. Hasilnya disertai alasan dan hal yang perlu dicek.")
    kiri, kanan = st.columns([2, 3], gap="large")
    with kiri.container(border=True, key="kartu_form"):
        x = _form(produk)
    with kanan:
        if not x["tujuan"]:
            st.info("Pilih minimal satu kebutuhan untuk melihat rekomendasi.")
            return
        cocok, gagal = [], []
        for p in produk:
            sama = [t for t in p["tujuan"] if t in x["tujuan"]]
            if x["siapa"] not in p["untuk"] or not sama:
                continue
            s, ya, cek, tidak = nilai(p["id"], x)
            # Rentang dana yang diatur lewat menu admin
            if p["kategori"] == "Kredit" and "dana" in x:
                besar = int(x["dana"] > 500)
                if not p.get("min_dana", 0) <= besar <= p.get("max_dana", 1) and not tidak:
                    tidak.append("di luar rentang dana produk")
            (gagal if tidak else cocok).append((s + 2 * len(sama), p, ya, cek, tidak, sama))
        cocok.sort(key=lambda h: h[0], reverse=True)
        sapa = f"{x['nama'].strip()}, ada" if x["nama"].strip() else "Ada"
        st.subheader(f"{sapa} {len(cocok)} produk yang bisa dipertimbangkan")
        if not cocok:
            st.info("Belum ada produk yang memenuhi profil ini. Hubungi PIC Sales untuk opsi lain.")
        for i, (s, p, ya, cek, _, sama) in enumerate(cocok[:6]):
            with st.container(border=True, key=f"kartu_hasil_{p['id']}"):
                label = "Paling sesuai" if i == 0 else "Alternatif"
                chips = "".join(f'<span class="alasan">✓ {e(a)}</span>' for a in [f"untuk {', '.join(sama).lower()}", *ya])
                chips += "".join(f'<span class="alasan cek">! {e(c)}</span>' for c in cek)
                tulis = f'<div class="tingkat">{label}</div><div class="nama">{e(p["nama"])}</div><div class="des">{e(p["deskripsi"])}</div><div>{chips}</div>'
                st.markdown(tulis, unsafe_allow_html=True)
                a, b = st.columns(2)
                if a.button("Lihat detail →", key=f"rek_{p['id']}"):
                    lihat(p["id"], "rekomendasi")
                with b:
                    tombol_wa(pic_produk(p)[0], "Tanya PIC", f"wa_{p['id']}", f"Halo, saya ingin tanya tentang {p['nama']}.")
        if gagal:
            with st.expander(f"Belum memenuhi syarat ({len(gagal)})"):
                for _, p, _, _, tidak, _ in gagal:
                    st.markdown(f"**{p['nama']}**: {'; '.join(tidak)}".replace("$", "\\$"))
        st.caption("Panduan awal, bukan persetujuan produk. Keputusan mengikuti analisis dan ketentuan bank.")
