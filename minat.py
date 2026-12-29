"""Catatan minat nasabah: produk yang dilihat dan tombol WhatsApp yang diklik.

Disimpan di Supabase. Tidak ada nama, nomor HP, atau data pribadi yang dicatat.
"""
import json, os, threading, urllib.request
from collections import Counter
from datetime import datetime, timedelta, timezone
from urllib.parse import quote
import streamlit as st

TABEL = "pintar_minat"


def _rahasia(nama):
    try:
        return str(st.secrets[nama]).strip()
    except Exception:
        return os.environ.get(nama, "").strip()


def aktif():
    return bool(_rahasia("SUPABASE_URL") and _rahasia("SUPABASE_SECRET_KEY"))


def _minta(url, kunci, isi=None):
    kepala = {"apikey": kunci, "Content-Type": "application/json", "User-Agent": "pintar-mandiri-server", "Prefer": "return=minimal"}
    if kunci.startswith("eyJ"):  # kunci lama (service_role) juga perlu Authorization
        kepala["Authorization"] = f"Bearer {kunci}"
    permintaan = urllib.request.Request(url, data=json.dumps(isi).encode() if isi else None, headers=kepala)
    with urllib.request.urlopen(permintaan, timeout=15) as jawaban:
        teks = jawaban.read()
        return json.loads(teks) if teks else None


def _alamat():
    return f"{_rahasia('SUPABASE_URL').rstrip('/').removesuffix('/rest/v1')}/rest/v1/{TABEL}"


def catat(jenis, produk):
    """Catat di latar belakang agar halaman tidak melambat. Kegagalan diabaikan."""
    if not aktif() or st.session_state.get("admin"):  # klik admin tidak dihitung
        return
    url, kunci = _alamat(), _rahasia("SUPABASE_SECRET_KEY")

    def kirim():
        try:
            _minta(url, kunci, {"jenis": jenis, "produk": produk})
        except Exception as galat:
            print("Catatan minat gagal:", getattr(galat, "code", type(galat).__name__))

    threading.Thread(target=kirim, daemon=True).start()


def catat_lihat(produk):
    """Satu produk dihitung sekali per pengunjung dalam satu kunjungan."""
    dilihat = st.session_state.setdefault("dilihat", set())
    if produk not in dilihat:
        dilihat.add(produk)
        catat("lihat", produk)


def _ambil(hari):
    sejak = quote((datetime.now(timezone.utc) - timedelta(days=hari)).isoformat())
    semua = []
    for awal in range(0, 50_000, 1000):
        bagian = _minta(f"{_alamat()}?select=waktu,jenis,produk&waktu=gte.{sejak}&order=id.desc&limit=1000&offset={awal}",
                        _rahasia("SUPABASE_SECRET_KEY"))
        semua += bagian
        if len(bagian) < 1000:
            break
    return semua


def susun(baris, nama):
    """Ringkas per produk, diurutkan dari klik WhatsApp lalu jumlah dilihat."""
    lihat = Counter(b["produk"] for b in baris if b["jenis"] == "lihat")
    wa = Counter(b["produk"] for b in baris if b["jenis"] == "wa")
    urut = sorted(lihat.keys() | wa.keys(), key=lambda i: (-wa[i], -lihat[i]))
    return [{"Produk": nama.get(i, "Kontak di beranda" if i == "beranda" else i), "Dilihat": lihat[i], "Klik WhatsApp": wa[i]} for i in urut]


def laporan(produk):
    if not aktif():
        st.info("Catatan minat belum aktif. Isi SUPABASE_URL dan SUPABASE_SECRET_KEY di Secrets (lihat README).")
        return
    hari = st.selectbox("Periode", [7, 30, 90], index=1, format_func=lambda h: f"{h} hari terakhir", key="minat_hari")
    try:
        baris = _ambil(hari)
    except Exception as galat:
        kode = getattr(galat, "code", None)
        arti = {401: "Kunci Supabase salah.", 403: "Kunci tidak punya izin. Jalankan lagi SQL di README.", 404: "Tabel belum dibuat. Jalankan SQL di README."}
        st.error(arti.get(kode, "Tidak bisa membaca data Supabase. Proyek gratis yang lama tidak dipakai bisa terjeda."))
        return
    tabel = susun(baris, {p["id"]: p["nama"] for p in produk})
    a, b = st.columns(2)
    a.metric("Produk dilihat", sum(x["Dilihat"] for x in tabel))
    b.metric("Klik WhatsApp", sum(x["Klik WhatsApp"] for x in tabel))
    if not tabel:
        st.caption("Belum ada catatan pada periode ini.")
        return
    st.dataframe(tabel, hide_index=True, width="stretch")
    csv = "Produk,Dilihat,Klik WhatsApp\n" + "".join(
        '"{}",{},{}\n'.format(x["Produk"].replace('"', '""').lstrip("=+-@"), x["Dilihat"], x["Klik WhatsApp"]) for x in tabel)
    st.download_button("Unduh laporan (CSV)", csv.encode("utf-8-sig"), f"minat-{hari}-hari.csv", "text/csv")
