# CuacaKita — Website Pendeteksi Cuaca GPS & Foto

Proyek ini menggabungkan dua notebook:
1. **GPS + Open-Meteo**: mengambil cuaca terkini berdasarkan koordinat GPS atau nama kota.
2. **Klasifikasi foto cuaca**: menggunakan model `prithivMLmods/Weather-Image-Classification`.
3. **Tanya jawab AI**: menjawab pertanyaan tentang kondisi cuaca berdasarkan data yang sedang tampil.
4. **Bahasa Indonesia**: nama kondisi cuaca dari kode WMO dan label foto diterjemahkan ke Bahasa Indonesia.

## 1. Persiapan

Disarankan Python 3.10 atau 3.11. Buka terminal di folder proyek, lalu jalankan:

```bash
python -m venv venv
```

Windows:
```bash
venv\\Scripts\\activate
```

Linux/macOS:
```bash
source venv/bin/activate
```

Pasang library:
```bash
pip install -r requirements.txt
```

> Catatan: PyTorch dan model klasifikasi foto berukuran besar. Instalasi pertama dan pemuatan model pertama kali bisa membutuhkan waktu serta koneksi internet. Jika hanya ingin menguji GPS/cuaca dan tanya jawab kontekstual, fitur foto dapat dilewati.

## 2. Menjalankan website

```bash
python app.py
```

Buka browser ke:
`http://127.0.0.1:5000`

Untuk GPS, gunakan localhost atau HTTPS dan izinkan akses lokasi pada browser.

## 3. Mengaktifkan AI percakapan (Gemini)

Tanpa API key, fitur tanya jawab tetap memberikan jawaban kontekstual sederhana dari data cuaca yang sedang dimuat. Untuk jawaban generatif, buat API key Gemini lalu atur variabel lingkungan.

Windows PowerShell:
```powershell
$env:GEMINI_API_KEY="MASUKKAN_API_KEY"
python app.py
```

Windows CMD:
```cmd
set GEMINI_API_KEY=MASUKKAN_API_KEY
python app.py
```

Linux/macOS:
```bash
export GEMINI_API_KEY="MASUKKAN_API_KEY"
python app.py
```

Jangan masukkan API key ke dalam kode frontend atau membagikannya di repositori publik.

## 4. Fitur website

- Deteksi lokasi otomatis melalui GPS browser.
- Pencarian cuaca melalui nama kota.
- Informasi suhu, suhu terasa, kelembapan, curah hujan, kecepatan angin, dan waktu lokal.
- Prakiraan cuaca tiga hari.
- Unggah foto untuk klasifikasi cuaca.
- Tanya jawab asisten cuaca.
- Kamus istilah cuaca Bahasa Indonesia.

## 5. Catatan penggunaan dan batasan

- Data cuaca berasal dari layanan Open-Meteo dan membutuhkan internet.
- Prediksi foto adalah hasil klasifikasi visual, bukan pengukuran meteorologi. Hasilnya bisa keliru, terutama jika foto bukan kondisi langit atau pencahayaannya buruk.
- Label model diterjemahkan menggunakan padanan sederhana. Label yang tidak dikenal akan ditampilkan dalam bentuk judul aslinya.
- Tanya jawab AI bukan pengganti peringatan resmi BMKG. Untuk keselamatan, ikuti informasi BMKG dan otoritas setempat.
- Untuk deployment publik, matikan `debug=True`, tambahkan validasi/keamanan unggahan, pembatasan permintaan, dan konfigurasi server produksi.
