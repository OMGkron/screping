<div align="center">

# ☕ Google Maps Cafe Scraper

### Mengambil data cafe dari Google Maps dan menyimpannya ke Excel.

![Python](https://img.shields.io/badge/Python-3.10%2B-blue)
![Playwright](https://img.shields.io/badge/Automation-Playwright-green)
![Pandas](https://img.shields.io/badge/Data-Pandas-purple)
![Status](https://img.shields.io/badge/Status-Active-success)

</div>

---

## 📌 Tentang Proyek

**Google Maps Cafe Scraper** adalah program Python untuk mengambil informasi cafe dari hasil pencarian Google Maps.

Data yang dikumpulkan:

- Nama cafe
- Rating
- Alamat
- Nomor telepon
- Nomor urut data

Hasil akhir disimpan ke file Excel bernama:

```text
Result_Daftar_Cafe_Semarang.xlsx
```

## ✨ Fitur Utama

- Membuka Google Maps secara otomatis
- Melakukan scroll pada daftar hasil pencarian
- Menyaring link cafe agar tidak duplikat
- Mengambil maksimal 50 data cafe
- Mengubah rating menjadi angka
- Menyimpan data ke Excel
- Mengatur lebar kolom Excel secara otomatis

## 📁 Struktur Folder

```text
google-maps-cafe-scraper/
├── masukmaps.py
├── requirements.txt
├── .gitignore
├── LICENSE
└── README.md
```

## 🧰 Persyaratan

Pastikan komputer sudah memiliki:

- Python 3.10 atau versi lebih baru
- Pip
- Koneksi internet
- Browser Chromium dari Playwright

## 🚀 Instalasi

### 1. Buka folder proyek

```bash
cd google-maps-cafe-scraper
```

### 2. Buat virtual environment

Windows:

```bash
python -m venv venv
venv\Scripts\activate
```

Linux atau macOS:

```bash
python3 -m venv venv
source venv/bin/activate
```

### 3. Instal library

```bash
pip install -r requirements.txt
```

### 4. Instal browser Playwright

```bash
playwright install chromium
```

## ▶️ Menjalankan Program

```bash
python masukmaps.py
```

Browser akan terbuka dan program mulai mengambil data cafe.

Setelah proses selesai, file Excel akan muncul di folder proyek.

## ⚙️ Mengubah Lokasi Pencarian

Buka file `masukmaps.py`, lalu ubah nilai variabel `url`:

```python
url = "MASUKKAN_URL_GOOGLE_MAPS_DI_SINI"
```

Contoh pencarian yang bisa digunakan:

```text
restoran di surabaya
hotel di malang
bengkel di semarang
toko komputer di jakarta
```

Buka pencarian tersebut di Google Maps, lalu salin URL hasil pencarian ke dalam script.

## 🔢 Mengubah Jumlah Data

Program saat ini mengambil maksimal 50 tempat:

```python
target_ambil = min(len(link_unik), 50)
```

Ganti angka `50` sesuai kebutuhan.

Contoh:

```python
target_ambil = min(len(link_unik), 100)
```

## 📊 Contoh Hasil

| No | Nama Cafe | Rating | Alamat | Telepon |
|---:|---|---:|---|---|
| 1 | Contoh Cafe | 4.7 | Semarang, Jawa Tengah | 0812xxxx |
| 2 | Cafe Nusantara | 4.5 | Semarang, Jawa Tengah | Tidak tersedia |

## ⚠️ Catatan

- Struktur halaman Google Maps dapat berubah. Selector pada script mungkin perlu diperbarui.
- Kecepatan internet memengaruhi proses pengambilan data.
- Gunakan jeda yang wajar agar permintaan tidak terlalu cepat.
- Pastikan penggunaan data mematuhi aturan layanan dan ketentuan yang berlaku.
- Jangan menyimpan kata sandi, token, cookie, atau data rahasia di repositori publik.

## 🤝 Kontribusi

Kontribusi sangat terbuka.

1. Fork repositori
2. Buat branch baru
3. Lakukan perubahan
4. Commit perubahan
5. Kirim pull request

## 📄 Lisensi

Proyek ini menggunakan lisensi MIT. Silakan gunakan dan kembangkan secara bertanggung jawab.

---

<div align="center">

Dibuat dengan Python, Playwright, Pandas, dan secangkir kopi ☕

</div>
