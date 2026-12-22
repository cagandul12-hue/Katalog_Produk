# Katalog Produk (Streamlit)

## Coba di laptop
1. Pasang Python dari python.org (centang "Add Python to PATH").
2. Ekstrak zip, buka folder `katalog-produk`, ketik `cmd` di address bar lalu Enter.
3. Ketik: `pip install -r requirements.txt`
4. Ketik: `python -m streamlit run app.py`

## Online-kan
1. Buat repository di GitHub, upload semua isi folder ini (termasuk folder `.streamlit` dan `data`).
2. Buka share.streamlit.io, klik Create app, pilih repository, isi main file `app.py`, klik Deploy.

## Mengubah isi
- Produk: edit `data/produk.json`. **Isinya masih contoh, cek dulu ke ketentuan resmi.**
- Nama cabang dan footer: dua baris di bagian atas `app.py`.
- Logo dan banner (opsional): simpan sebagai `assets/logo.png` dan `assets/banner.jpg`.
  Pakai logo resmi hanya jika diizinkan kantormu.
