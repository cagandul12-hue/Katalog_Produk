# PINTAR Mandiri

## Jalankan di laptop
1. Buka folder ini, ketik `cmd` di kolom alamat, Enter.
2. `pip install -r requirements.txt`
3. `python -m streamlit run app.py`

## Ubah isi
- Nama PIC, nama cabang, nomor WhatsApp (format 628..., angka saja), footer: `data/info.json`
- Produk, fitur, ketentuan: `data/produk.json` (diringkas dari bankmandiri.co.id per 22 Des 2026; cek berkala)
- Logo dan foto banner: `assets/logo.png` dan `assets/banner.jpg`

## Online
Upload semua isi folder ke GitHub, lalu di share.streamlit.io pilih Create app, main file `app.py`.

## Kelola produk (pakai PIN)
- Klik "Kelola produk" di bagian bawah halaman, atau buka alamat aplikasi + `?hal=admin`.
- PIN ada di `.streamlit/secrets.toml`; ganti sesuai keinginan.
- Di Streamlit Cloud: jangan upload secrets.toml ke GitHub. Isi `ADMIN_PIN = "..."` di menu Settings > Secrets.
- Di Streamlit Cloud, perubahan dari menu admin bisa HILANG saat aplikasi dimulai ulang. Setelah mengedit, unduh `produk.json` dari menu admin lalu upload ke GitHub menggantikan `data/produk.json`.

## Rekomendasi
Aturan kelayakan dan urutan ada di `rekomendasi.py`. Produk baru dari menu admin muncul berdasarkan tujuan yang dipilih, tanpa aturan khusus.
