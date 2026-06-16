# Aplikasi Manajemen Data Mahasiswa

Aplikasi sederhana berbasis HTML/CSS vanila di frontend dan Python (Flask) di backend.

## Fitur Utama

- Input, edit, hapus, dan tampilkan data mahasiswa.
- Penyimpanan data ke file JSON dan pembacaan ulang dari file.
- Konsep OOP: `class`, `object`, enkapsulasi, pewarisan, dan polimorfisme.
- Pencarian data: Linear Search, Binary Search, Sequential Search.
- Pengurutan data: Insertion Sort, Merge Sort, Bubble Sort, Shell Sort.
- Validasi input menggunakan Regular Expression (Regex).
- Penanganan error menggunakan `try`/`except`.
- Estimasi time complexity diimplementasikan dengan komentar di kode.

## Struktur Proyek

- `app.py` - Backend Flask dan logika manajemen data.
- `templates/index.html` - Tampilan antarmuka pengguna.
- `static/style.css` - Styling antarmuka.
- `data/students.json` - Penyimpanan data mahasiswa.
- `requirements.txt` - Dependency Python.

## Cara Menjalankan

1. Buat virtual environment Python:
   ```bash
   python -m venv venv
   venv\Scripts\activate
   ```
2. Install dependensi:
   ```bash
   pip install -r requirements.txt
   ```
3. Jalankan aplikasi:
   ```bash
   python app.py
   ```
4. Buka `http://127.0.0.1:5000` di browser.

## Rekomendasi Hosting

Untuk menaruh aplikasi ini di hosting, gunakan platform Python-friendly seperti:

- **Render** - mudah deploy Flask langsung dari GitHub.
- **Railway** - cocok untuk aplikasi kecil dengan deploy otomatis.
- **PythonAnywhere** - bagus untuk aplikasi Flask sederhana.
- **Deta Space** - cepat dan gratis untuk aplikasi kecil.

> Jika ingin menggunakan domain atau SSL, Render dan Railway sudah menyediakan konfigurasi otomatis.

## Catatan

- Format NIM: dua huruf kapital diikuti empat angka, misalnya `AB1234`.
- Pastikan file `data/students.json` dapat ditulis oleh aplikasi.
- Ubah `app.secret_key` di `app.py` jika deploy ke publik.
