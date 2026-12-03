# GeoSIG · Atlas Sinabung

Jelita Crisna Zalukhu (241712022); Kabul Manik (241712023) · D3 Teknik Informatika USU. Pengembangan GeoSIG sebagai tugas kelompok dengan memanfaatkan proyek Atlas Sinabung sebelumnya. Fokus SDG 11 dan dukungan SDG 9.

**Pertanyaan spasial.** Desa mana yang beririsan atau berdekatan dengan pembatasan aktivitas Sinabung pada studi 31 Agustus 2026, bagaimana simulasi jalurnya, dan sejauh mana data yang dipakai dapat dipercaya?

**Status publikasi.** Demo tersedia secara lokal. GitHub Pages belum diterbitkan.

## Menjalankan

Ekstrak seluruh folder. Buka index.html dengan Chrome atau Edge. Untuk HTTP lokal gunakan MULAI.bat di Windows, atau jalankan `python -m http.server 8000 --bind 127.0.0.1` dari folder ini dan buka http://127.0.0.1:8000/ . Matikan server dengan Ctrl+C. Jika port terpakai, pilih port lain dan sesuaikan URL. Website statis memakai HTML, CSS, JavaScript, Leaflet lokal dan GeoJSON. Tampilan vektor dasar bekerja tanpa internet. OSM, Esri dan tautan sumber memerlukan koneksi. Lokasi perangkat perlu izin dan HTTPS atau localhost.

## Urutan demo

1. Buka Proyek Tahap 1 dan Peta Atlas. Cari Sukandebi. Periksa atribut desa dan jalur simulasi. Uji kontrol layer, legenda, OSM, Esri, popup, pengukuran dan tampilan ponsel. Wilayah studi historis mencakup 22 desa beririsan dan 12 sekitar, 20 jalur simulasi serta 10 calon titik kumpul. Jangan gunakan sebagai arahan evakuasi aktual.
2. Buka Proyek Tahap 2. Bedakan audit ekspor 50 fasilitas dari pengukuran lapangan. RMSE 2D 0,040567 m berlaku pada selisih terhadap data induk. OA 100% berarti 100 label desa cocok dengan penghitungan ulang internal.
3. Buka Uji citra. Pilih P000 lalu L001. Peta menampilkan 50 simpang dan 100 poligon tutupan lahan tambahan. Pembacaan visual berbantuan AI perlu tinjauan manusia. Perbedaan tahun dan ketelitian referensi membatasi kesimpulan. Lihat banding/metode.md. Tidak ada survei GNSS. Jangan mengklaim seluruh jalur aman atau akurasi lapangan 100%.
4. Buka Jawaban Esai untuk 18 soal dan dua studi kasus. Buka Dokumentasi untuk Word, PDF, Excel dan matriks persyaratan. Laporan tinjauan melengkapi laporan audit awal. Kuis pilihan ganda dikecualikan.

## Reproduksi

Gunakan paket lengkap untuk audit karena qgis/Data/Sinabung.gpkg berada satu tingkat di atas folder Website. Pertahankan nama dan struktur folder. Buat salinan sebelum menjalankan skrip yang menulis hasil.

- Instal Python 3 dan dependensi lewat `python -m pip install -r requirements.txt`. Untuk memakai website saja, dependensi analisis tidak diperlukan.
- Jalankan `python audit.py`, lalu `python evaluasi_tahap2.py`. Skrip memeriksa 18 layer data awal dan mengulang pengujian internal. Jika mengubah GeoJSON, jalankan sinkron_offline.py. Perbarui pula laporan, tabel, grafik dan snapshot web yang terpengaruh.
- Workbook awal sudah tersedia. Pembangkit buat_workbook.py memakai paket tambahan artifact_tool di lingkungan asal. Gunakan workbook yang disertakan bila paket tersebut tidak tersedia. buat_laporan.py menghasilkan laporan internal awal.
- Dari banding jalankan `python susun.py`, `python hitung.py`, lalu `python excel.py`. Data hasil dapat direproduksi dari label dan piksel tersimpan. Tidak perlu mengunduh ulang citra. Untuk memperbarui katalog publik, katalog.py mengambil cakupan regional dan cocokkan.py mencocokkannya secara lokal. Simpan versi lama agar riwayat tetap dapat ditelusuri. Perubahan observasi juga harus diterapkan pada peta.js, halaman hasil dan laporan statis.
- pengujian/hasil_browser.csv mencatat pengujian terbaru. Untuk mengulang, instal Playwright Python dan Chromium, lalu jalankan `python pengujian/uji_browser.py`. Atur CHROME_BIN bila memakai executable sendiri. Uji sebelumnya di uji-tahap1.html dan uji-tahap2.html tetap menjadi riwayat awal.

## Kredit dan batasan

Lihat data/Daftar_sumber.csv, metadata.md, banding/metode.md dan vendor/LICENSE. Data OSM © OpenStreetMap contributors, ODbL. WorldCover 2021 v200 © ESA WorldCover project 2021, CC BY 4.0. Contains modified Copernicus Sentinel data (2021) processed by ESA WorldCover consortium. Citra visual Esri World Imagery / Vantor tidak dibundel. Gunakan arahan terbaru BPBD dan PVMBG dalam kondisi darurat.


**Catatan identitas:** Tangkapan layar pengujian terdahulu dan artefak QGIS sumber dipertahankan sebagai bukti historis. Identitas pada halaman aktif dan dokumen tugas mengikuti kedua anggota di atas.
