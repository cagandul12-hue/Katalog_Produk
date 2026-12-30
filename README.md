# PINTAR Mandiri

**Pusat Informasi Produk & Layanan Terpadu** (Mandiri KCP Klaten), aplikasi web sederhana berbasis Streamlit untuk mencari, membandingkan kebutuhan, dan menanyakan produk Bank Mandiri ke petugas.

> Bukan situs resmi Bank Mandiri. Isi produk adalah ringkasan; syarat, bunga, dan biaya dapat berubah, jadi konfirmasikan ke petugas.

## Fitur

- **Beranda:** daftar produk per kategori dan kolom pencarian.
- **Detail produk:** menu produk sekategori, poin keunggulan, tab Ringkasan / Syarat & biaya / Cara pengajuan, sumber informasi, dan kontak PIC Sales (WhatsApp dan Gmail).
- **Rekomendasi:** isi profil dan kebutuhan, lalu dapatkan produk yang bisa dipertimbangkan beserta alasannya.
- **Mode gelap:** tombol bulan di header.
- **Nyaman di HP:** tombol WhatsApp menempel di bawah layar pada detail produk.
- **Kelola produk:** tambah, ubah, hapus, cadangkan, dan pulihkan data produk (dilindungi PIN).

## Susunan folder

| File / folder | Isi |
|---|---|
| `app.py` | Halaman beranda, detail produk, dan navigasi |
| `rekomendasi.py` | Form rekomendasi serta aturan kelayakan dan urutannya |
| `admin.py` | Halaman Kelola produk |
| `bandingkan.py` | Halaman bandingkan produk |
| `minat.py` | Catatan minat nasabah |
| `data/produk.json` | Data semua produk |
| `data/info.json` | Kontak PIC Sales, footer, nama cabang |
| `assets/` | Logo, banner, favicon, tampilan (`gaya.css`, `gelap.css`), posisi gulir (`gulir.js`) |
| `.streamlit/config.toml` | Warna tema |
| `.streamlit/secrets.toml` | PIN admin (**hanya di laptop, jangan di-upload**) |
| `requirements.txt` | Pustaka yang dibutuhkan |

## Menjalankan di laptop

1. Pasang [Python](https://www.python.org/downloads/) (saat memasang di Windows, centang "Add Python to PATH").
2. Buka folder proyek, ketik `cmd` di kolom alamat, lalu Enter.
3. Pasang pustaka: `pip install -r requirements.txt`
4. Jalankan: `python -m streamlit run app.py`
5. Aplikasi terbuka di browser, biasanya `http://localhost:8501`.

## Membuat online (Streamlit Community Cloud)

1. Upload isi folder ke repository GitHub. **Jangan** ikutkan `.streamlit/secrets.toml`. Upload lewat situs GitHub tidak membaca `.gitignore`, jadi periksa sendiri.
2. Buka [share.streamlit.io](https://share.streamlit.io), masuk dengan akun GitHub.
3. Pilih **Create app**, pilih repository, isi main file `app.py`, lalu **Deploy**.
4. Buka **Settings > Secrets**, isi `ADMIN_PIN = "pin-anda"`.

Setelah file di GitHub diganti, aplikasi memperbarui diri. Jika belum berubah, pilih **Reboot app**.

## Mengubah isi

### Kontak, footer, dan cabang (`data/info.json`)

```json
{
 "cabang": "Mandiri KCP Klaten",
 "footer": "© 2026 Nama Anda",
 "pic": [
  {"nama": "Nama PIC", "jabatan": "Jabatan", "wa": "6281234567890", "email": "nama@contoh.co.id"}
 ]
}
```

- `wa` ditulis angka saja, diawali `62`. Jika tidak valid, tombol WhatsApp nonaktif.
- `cabang` boleh tidak diisi; tampilannya tetap "Mandiri KCP Klaten".

### Produk

Paling mudah lewat menu **Kelola produk**. PIC khusus per produk juga diatur di sana; jika dikosongkan, dipakai PIC dari `info.json`.

### Gambar

Ganti `assets/logo.png` atau `assets/banner.jpg` dengan nama file yang sama. Logo Gmail diambil dari server Google; untuk memakai gambar sendiri, simpan sebagai `assets/gmail.png`.

## Kelola produk

1. Klik **Kelola produk** di bagian bawah halaman, atau buka alamat aplikasi ditambah `/kelola`.
2. Masukkan PIN. Setelah 5 kali salah, login dikunci 5 menit.
3. Tambah atau ubah produk, lalu **Simpan**.
4. Untuk mengganti PIC beberapa produk sekaligus, pilih **Ganti PIC banyak produk**. Hanya data PIC yang berubah.

## Menyimpan perubahan web ke GitHub

Penyimpanan di Streamlit Cloud bersifat sementara. Agar perubahan dari Kelola produk tetap tersimpan, aplikasi perlu izin menulis ke repository ini.

1. Di GitHub: foto profil > **Settings** > **Developer settings** > **Personal access tokens** > **Fine-grained tokens** > **Generate new token**.
2. Pilih **Only select repositories** (repository aplikasi ini saja), lalu beri izin **Contents: Read and write**. Salin token yang muncul.
3. Di Streamlit: **Settings > Secrets**, isi:

```toml
ADMIN_PIN = "pin-anda"
GITHUB_TOKEN = "token-anda"
GITHUB_REPO = "username/nama-repository"
```

Tambahkan `GITHUB_PATH` bila `produk.json` tidak berada di `data/produk.json`, dan `GITHUB_BRANCH` bila bukan cabang utama.

Token sama seperti kata sandi: jangan ditulis di file yang di-upload. Jika kedaluwarsa, buat lagi dan ganti di Secrets.

## Rekomendasi

Aturan kelayakan dan urutan ada di `rekomendasi.py`. Hasilnya panduan awal, bukan persetujuan produk. Produk baru dari menu admin muncul berdasarkan tujuan yang dipilih, tanpa aturan khusus.

## Perkiraan cicilan

Di halaman Rekomendasi, produk kredit menampilkan perkiraan cicilan per bulan. Angka bunga untuk KUR, KUM, KSM, dan FLPP tertulis di `rekomendasi.py` (perbarui bila berubah). Untuk kredit lain, pengguna mengisi asumsi bunga. Penanda "di atas 35% penghasilan" adalah patokan umum, bukan ketentuan bank.

## Isi form otomatis dengan AI (opsional)

1. Daftar di [console.groq.com](https://console.groq.com) (paket gratis), buat API key.
2. Di Streamlit **Settings > Secrets** tambahkan `GROQ_API_KEY = "kunci-anda"`.
3. Opsional: `AI_MODEL` (bawaan `openai/gpt-oss-20b`).

Tanpa kunci, kotak AI tidak ditampilkan. AI hanya mengisi form; produk tetap ditentukan aturan di `rekomendasi.py`. Jangan memasukkan data pribadi nasabah. Kuota gratis terbatas dan bisa berubah.

## Bandingkan produk

Tombol **Bandingkan produk** di beranda dan detail produk (alamat `/bandingkan`). Tampil berdampingan: limit, bunga, jangka waktu, agunan, syarat, biaya, dan perkiraan cicilan untuk 2–3 produk.

## Catatan minat nasabah (Supabase)

Mencatat produk yang dilihat dan klik tombol WhatsApp. Tidak ada data pribadi yang disimpan. Laporan ada di **Kelola produk > Laporan minat**.

1. Buka proyek di [supabase.com](https://supabase.com), pilih **SQL Editor**, tempel lalu **Run**:

```sql
create table if not exists public.pintar_minat (
  id bigint generated always as identity primary key,
  waktu timestamptz not null default now(),
  jenis text not null check (jenis in ('lihat','wa')),
  produk text not null
);
alter table public.pintar_minat enable row level security;
grant select, insert on public.pintar_minat to service_role;
```

2. Di **Settings > API Keys**, salin **Secret key** (`sb_secret_...`). Salin juga **Project URL**.
3. Di Streamlit **Settings > Secrets** tambahkan:

```toml
SUPABASE_URL = "https://xxxx.supabase.co"
SUPABASE_SECRET_KEY = "sb_secret_xxxx"
```

Secret key memberi akses penuh ke proyek Supabase: simpan hanya di Secrets. Proyek gratis yang tidak dipakai sekitar 7 hari bisa dijeda; pulihkan lewat dashboard. Angka dihitung per kunjungan, jadi anggap sebagai gambaran, bukan jumlah orang.

## Bagikan ke WhatsApp

Di detail produk, tombol **Bagikan ke WhatsApp** menyiapkan pesan berisi ringkasan, syarat, link produk, dan kontak PIC; pengirim tinggal memilih penerima. Bila link di pesan salah, isi `APP_URL = "https://nama-app.streamlit.app"` di Secrets.

## Tombol email

Tombol **Gmail** membuka jendela tulis email di Gmail dengan alamat tujuan dan subjek terisi. Pengunjung perlu masuk ke akun Google.

## Sumber data

Produk diringkas dari bankmandiri.co.id per 22 Desember 2026. Periksa berkala dan perbarui bila ada perubahan.
