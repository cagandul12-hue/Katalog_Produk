"""Rekomendasi personal berbasis profil. Aturan di bawah diambil dari syarat produk;
urutan prioritasnya adalah panduan awal, bukan kebijakan resmi bank."""
import json, os, re, urllib.error, urllib.request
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


# Bunga (% per tahun, anuitas) dan tenor maksimal (tahun) dari ringkasan di data produk.
TENOR_MAKS = {"ksm": 15, "kpr": 30, "takeover": 30, "multiguna": 10, "kkb": 5, "kmk": 5, "ki": 10, "kum": 5, "kur": 5, "flpp": 40}
BATAS_WAJAR = 35  # % penghasilan; patokan umum, bukan ketentuan bank


def angsuran(pinjaman, tahun, bunga, flat=False):
    """Cicilan per bulan. bunga: % per tahun (anuitas) atau % per bulan bila flat."""
    n = int(tahun * 12)
    if flat:
        return pinjaman / n + pinjaman * bunga / 100
    r = bunga / 100 / 12
    return pinjaman / n if r == 0 else pinjaman * r / (1 - (1 + r) ** -n)


def rp(angka):
    return "Rp" + f"{round(angka):,}".replace(",", ".")


def perkiraan(pid, x):
    """Kembalikan (kalimat cicilan, catatan, terlalu_berat) atau None bila bukan pinjaman berangsuran."""
    if pid == "tagihan" or not x.get("dana"):
        return None
    pinjaman = x["dana"] * 1_000_000
    maks = TENOR_MAKS.get(pid, 10)
    if pid == "multiguna" and x.get("kerja") == "Wiraswasta":
        maks = 7
    tahun = min(x.get("tenor", 5), maks)
    if pid == "kur":
        rendah, tinggi, dasar = angsuran(pinjaman, tahun, 6), angsuran(pinjaman, tahun, 9), "bunga 6%–9% per tahun"
    elif pid == "kum":
        rendah = tinggi = angsuran(pinjaman, tahun, 0.9, flat=True)
        dasar = "bunga 0,90% flat per bulan"
    elif pid in ("flpp", "ksm"):
        bunga = 5 if pid == "flpp" else 8.25
        rendah = tinggi = angsuran(pinjaman, tahun, bunga)
        dasar = "bunga 5% tetap" if pid == "flpp" else "bunga mulai 8,25% efektif (bisa lebih tinggi)"
    elif x.get("bunga"):
        rendah = tinggi = angsuran(pinjaman, tahun, x["bunga"])
        dasar = f"asumsi bunga {x['bunga']:g}% per tahun"
    else:
        return "", "Bunga resmi belum ada di data. Isi \"Asumsi bunga\" untuk menghitung cicilan.", False
    nilai_cicilan = rp(rendah) if round(rendah) == round(tinggi) else f"{rp(rendah)} – {rp(tinggi)}"
    teks = f"≈ {nilai_cicilan} per bulan, {tahun} tahun"
    catatan = dasar + (f"; tenor dibatasi {maks} tahun" if x.get("tenor", 5) > maks else "")
    berat = False
    if x["siapa"] == "Pribadi" and x.get("gaji"):
        porsi = (tinggi + x.get("cicilan_lain", 0) * 1_000_000) / (x["gaji"] * 1_000_000) * 100
        berat = round(porsi) > BATAS_WAJAR
        catatan += f"; total cicilan {porsi:.0f}% dari penghasilan"
    return teks, catatan, berat


# ---------- Isi form otomatis dengan AI (Groq, paket gratis) ----------
KERJA = ["Pegawai tetap", "Pegawai kontrak", "Wiraswasta", "Profesional", "Pensiunan", "Pelajar/Mahasiswa"]


def _rahasia(nama, bawaan=""):
    try:
        return str(st.secrets[nama]).strip()
    except Exception:
        return os.environ.get(nama, bawaan).strip()


def samarkan(teks):
    """Buang nomor HP, NIK/nomor rekening, dan email sebelum teks dikirim ke AI."""
    teks = re.sub(r"\S+@\S+", "[email]", teks)
    teks = re.sub(r"(?<!\d)(?:\+?62|0)8(?:[\s-]?\d){7,12}", "[nomor]", teks)
    return re.sub(r"\d{13,}", "[nomor]", teks)


def daftar_tujuan(produk, siapa):
    return sorted({t for p in produk if siapa in p["untuk"] for t in p["tujuan"]})


def _tanya_ai(cerita, produk):
    perintah = (
        "Ubah cerita nasabah menjadi isian form bank. Jawab HANYA objek JSON. Kunci yang boleh dipakai: "
        'siapa ("Pribadi" atau "Usaha"), tujuan (daftar), umur, '
        f"kerja (salah satu: {', '.join(KERJA)}), gaji (rupiah per bulan), dana (rupiah yang ingin dipinjam), "
        "tenor (tahun), lama (lama usaha, tahun), omzet (rupiah per bulan), menikah (boolean), aset (boolean, punya properti). "
        'Kebutuhan apa pun untuk memulai, menjalankan, atau mengembangkan usaha berarti siapa="Usaha". '
        "siapa dan tujuan WAJIB diisi. Tulis tujuan persis seperti di daftar yang sesuai dengan siapa. "
        "Selain itu jangan menebak: hapus kunci yang tidak disebut. Angka rupiah ditulis penuh, misalnya 500 juta = 500000000. "
        f"Daftar tujuan Pribadi: {json.dumps(daftar_tujuan(produk, 'Pribadi'), ensure_ascii=False)}. "
        f"Daftar tujuan Usaha: {json.dumps(daftar_tujuan(produk, 'Usaha'), ensure_ascii=False)}.")
    isi = {"model": _rahasia("AI_MODEL", "openai/gpt-oss-20b"), "temperature": 0, "response_format": {"type": "json_object"},
           "messages": [{"role": "system", "content": perintah}, {"role": "user", "content": cerita}]}
    permintaan = urllib.request.Request("https://api.groq.com/openai/v1/chat/completions", data=json.dumps(isi).encode(), headers={
        "Authorization": f"Bearer {_rahasia('GROQ_API_KEY')}", "Content-Type": "application/json", "User-Agent": "pintar-mandiri"})
    with urllib.request.urlopen(permintaan, timeout=30) as jawaban:
        return json.loads(json.load(jawaban)["choices"][0]["message"]["content"])


def bersihkan(d, produk):
    """Hanya terima nilai yang masuk akal. Hasilnya siap dimasukkan ke isian form."""
    def angka(v, bawah, atas):
        return v if isinstance(v, (int, float)) and not isinstance(v, bool) and bawah <= v <= atas else None

    mentah = d.get("tujuan")
    mentah = [mentah] if isinstance(mentah, str) else mentah if isinstance(mentah, list) else []
    minta = {t.strip().casefold() for t in mentah if isinstance(t, str)}
    cocok = {s: [t for t in daftar_tujuan(produk, s) if t.casefold() in minta] for s in ("Pribadi", "Usaha")}
    siapa = d.get("siapa") if d.get("siapa") in cocok else "Pribadi"
    # Bila kebutuhannya hanya ada di jenis nasabah yang lain, ikuti kebutuhannya.
    lain = "Usaha" if siapa == "Pribadi" else "Pribadi"
    if len(cocok[lain]) > len(cocok[siapa]):
        siapa = lain
    hasil = {"r_siapa": siapa, "r_tujuan": cocok[siapa]}
    if (v := angka(d.get("umur"), 17, 80)) is not None:
        hasil["r_umur"] = int(v)
    if d.get("kerja") in KERJA:
        hasil["r_kerja"] = d["kerja"]
    for asal, kunci in (("gaji", "r_gaji"), ("dana", "r_dana"), ("omzet", "r_omzet")):
        if (v := angka(d.get(asal), 1, 10**12)) is not None:
            hasil[kunci] = f"{int(v):,}".replace(",", ".")
    if (v := angka(d.get("tenor"), 1, 40)) is not None:
        hasil["r_tenor"] = int(v)
    if (v := angka(d.get("lama"), 0, 100)) is not None:
        hasil["r_lama"] = float(v)
    for asal, kunci in (("menikah", "r_menikah"), ("aset", "r_aset")):
        if isinstance(d.get(asal), bool):
            hasil[kunci] = d[asal]
    return hasil


# Cadangan bila AI tidak mengenali kebutuhan: (pola kata, siapa, tujuan).
KATA_KUNCI = [
    (r"usaha|warung|toko|dagang|bisnis|modal|umkm", "Usaha", "Modal kerja"),
    (r"renovasi", "Pribadi", "Renovasi rumah"),
    (r"(beli|kpr|cicil)\w*\s+(rumah|apartemen|ruko)|\bkpr\b", "Pribadi", "Beli rumah"),
    (r"motor|mobil|kendaraan", "Pribadi", "Beli kendaraan"),
    (r"sekolah|kuliah|pendidikan|biaya|pinjam|butuh (uang|dana)", "Pribadi", "Pendidikan & kebutuhan lain"),
    (r"nabung|menabung|tabungan", "Pribadi", "Menabung & transaksi"),
    (r"invest|deposito|reksa", "Pribadi", "Investasi"),
    (r"asuransi|perlindungan", "Pribadi", "Perlindungan"),
]


def dari_kata_kunci(cerita):
    """Tebakan sederhana dari kata dalam cerita, termasuk nominal seperti "500 juta"."""
    teks, hasil = cerita.casefold(), {}
    for pola, siapa, tujuan in KATA_KUNCI:
        if re.search(pola, teks):
            hasil = {"siapa": siapa, "tujuan": [tujuan]}
            break
    # Nominal: kata sebelum angka menentukan apakah itu gaji, omzet, atau dana yang dibutuhkan.
    for m in re.finditer(r"(\d+(?:[.,]\d+)?)\s*(juta|jt|miliar|milyar)", teks):
        sebelum = teks[max(0, m.start() - 25):m.start()]
        label = re.findall(r"gaji|penghasilan|pendapatan|omzet|omset|butuh|pinjam|modal|dana|kredit|beli|renovasi|motor|mobil|rumah", sebelum)
        kunci = {"gaji": "gaji", "penghasilan": "gaji", "pendapatan": "gaji", "omzet": "omzet", "omset": "omzet"}.get(label[-1] if label else "", "dana")
        hasil.setdefault(kunci, float(m[1].replace(",", ".")) * (1e6 if m[2] in ("juta", "jt") else 1e9))
    if m := re.search(r"(?:cicil|tenor|jangka)\D{0,20}?(\d+)\s*(?:tahun|thn)", teks):
        hasil["tenor"] = int(m[1])
    if m := re.search(r"(?:usaha|warung|toko|berjalan|sudah)\D{0,25}?(\d+)\s*(?:tahun|thn)", teks):
        if "cicil" not in m[0] and "tenor" not in m[0]:
            hasil["lama"] = int(m[1])
    if re.search(r"(mau|ingin|akan)\s+(buat|buka|mulai|merintis)\w*\s+(usaha|warung|toko|bisnis)|untuk buat usaha", teks):
        hasil.setdefault("lama", 0)
    return hasil


# Isian yang dikembalikan ke awal setiap kali tombol AI ditekan, agar sisa cerita lama tidak terbawa.
AWAL_ISIAN = {"r_umur": 30, "r_kerja": "Pegawai tetap", "r_gaji": "8.000.000", "r_dana": "100.000.000",
              "r_omzet": "50.000.000", "r_tenor": 5, "r_lama": 2.0, "r_menikah": False, "r_aset": False}
NAMA_ISIAN = {"r_umur": "usia {}", "r_kerja": "{}", "r_gaji": "gaji Rp{}", "r_dana": "dana Rp{}",
              "r_omzet": "omzet Rp{}", "r_tenor": "tenor {} tahun", "r_lama": "lama usaha {:g} tahun"}


def _isi_otomatis(produk):
    st.session_state.pop("ai_pesan", None)
    cerita = st.session_state.get("ai_cerita", "").strip()
    if not cerita:
        st.session_state.ai_pesan = "Tulis dulu kebutuhanmu."
        return
    jawaban, masalah = {}, ""
    if st.session_state.get("ai_jumlah", 0) >= 30:
        masalah = "Batas pemakaian AI di sesi ini tercapai."
    else:
        st.session_state.ai_jumlah = st.session_state.get("ai_jumlah", 0) + 1
        try:
            jawaban = _tanya_ai(samarkan(cerita), produk)
        except urllib.error.HTTPError as galat:
            masalah = "Kuota gratis AI sedang habis." if galat.code == 429 else f"AI menolak permintaan (kode {galat.code})."
        except Exception:
            masalah = "AI sedang tidak bisa dihubungi."
    jawaban = jawaban if isinstance(jawaban, dict) else {}
    tebakan = dari_kata_kunci(cerita)
    # Jawaban AI didahulukan; hal yang terlewat diisi dari kata dalam cerita.
    gabung = {**tebakan, **{k: v for k, v in jawaban.items() if v not in (None, "", [])}}
    hasil = bersihkan(gabung, produk)
    if not hasil["r_tujuan"]:
        hasil = bersihkan({**gabung, **{k: tebakan[k] for k in ("siapa", "tujuan") if k in tebakan}}, produk)
    if not hasil["r_tujuan"]:
        st.session_state.r_tujuan = []  # hasil cerita sebelumnya tidak ditampilkan lagi
        st.session_state.ai_pesan = f"{masalah} Kebutuhan dari teks ini belum dikenali. Perjelas ceritanya atau pilih sendiri.".strip()
        return
    st.session_state.update({**AWAL_ISIAN, **hasil})
    rincian = [NAMA_ISIAN[k].format(v) for k, v in hasil.items() if k in NAMA_ISIAN]
    ringkas = ", ".join([hasil["r_siapa"], *hasil["r_tujuan"], *rincian])
    periksa = " Periksa juga Lama usaha; isi 0 bila usaha belum berjalan." if hasil["r_siapa"] == "Usaha" and "r_lama" not in hasil else ""
    st.session_state.ai_pesan = f"{masalah} Form diisi dari teks terbaru: {ringkas}. Isian lain kembali ke awal.{periksa}".strip()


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
    for kunci, awal in {"r_umur": 30, "r_lama": 2.0, "r_siapa": "Pribadi", "r_tenor": 5, "r_bunga": 0.0}.items():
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
        x["kerja"] = st.selectbox("Pekerjaan", KERJA, key="r_kerja")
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
        x["tenor"] = st.number_input("Jangka waktu (tahun)", 1, 40, key="r_tenor")
        if x["siapa"] == "Pribadi":
            x["cicilan_lain"] = rupiah("Cicilan lain per bulan (Rp)", "r_cicilan", 0)
        if perlu & {"kpr", "takeover", "multiguna", "kkb", "kmk", "ki"}:
            x["bunga"] = st.number_input("Asumsi bunga (% per tahun)", 0.0, 40.0, step=0.25, key="r_bunga",
                                         help="Tanyakan bunga yang berlaku ke petugas. 0 = belum diisi.")
    return x


def halaman(produk, pic_produk, pindah, lihat, tombol_wa):
    if st.button("← Beranda"):
        pindah("home")
    st.title("Rekomendasi untukmu")
    st.write("Ceritakan profil dan kebutuhanmu. Hasilnya disertai alasan dan hal yang perlu dicek.")
    kiri, kanan = st.columns([2, 3], gap="large")
    with kiri.container(border=True, key="kartu_form"):
        if _rahasia("GROQ_API_KEY"):
            st.text_area("Ceritakan kebutuhanmu (dibantu AI)", key="ai_cerita", max_chars=500,
                         placeholder="Contoh: saya wiraswasta, warung sudah 2 tahun, butuh modal 50 juta, dicicil 3 tahun")
            st.button("Isi form otomatis", icon=":material/auto_awesome:", on_click=_isi_otomatis, args=(produk,))
            st.caption("Jangan tulis nama, nomor HP, NIK, atau rekening. Teks diproses layanan AI pihak ketiga (Groq).")
            if pesan := st.session_state.get("ai_pesan"):
                st.info(pesan)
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
                if p["kategori"] == "Kredit" and (hitung := perkiraan(p["id"], x)):
                    teks, catatan_cicilan, berat = hitung
                    if teks:
                        st.markdown(f"**Perkiraan cicilan: {teks}**".replace("$", "\\$"))
                    st.caption(catatan_cicilan)
                    if berat:
                        st.warning(f"Cicilan di atas {BATAS_WAJAR}% penghasilan. Pertimbangkan tenor lebih panjang atau dana lebih kecil.")
                a, b = st.columns(2)
                if a.button("Lihat detail →", key=f"rek_{p['id']}"):
                    lihat(p["id"], "rekomendasi")
                with b:
                    tombol_wa(pic_produk(p)[0], "Tanya PIC", f"wa_{p['id']}", f"Halo, saya ingin tanya tentang {p['nama']}.", produk=p["id"])
        if gagal:
            with st.expander(f"Belum memenuhi syarat ({len(gagal)})"):
                for _, p, _, _, tidak, _ in gagal:
                    st.markdown(f"**{p['nama']}**: {'; '.join(tidak)}".replace("$", "\\$"))
        st.caption("Panduan awal, bukan persetujuan produk. Cicilan belum termasuk biaya provisi, administrasi, dan asuransi. "
                   "Keputusan mengikuti analisis dan ketentuan bank.")
