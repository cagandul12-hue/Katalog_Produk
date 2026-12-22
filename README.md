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
