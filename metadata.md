# Pembaruan evaluasi GeoSIG

Bagian awal di bawah menjelaskan audit asli. Uji citra tambahan memiliki unit dan tanggal berbeda. Baca [metode](banding/metode.md), [metrik](banding/metrik.json) dan [laporan tinjauan](dokumen/Tinjauan.pdf). Referensi independen sampel asli tetap belum lengkap.

# Metadata kualitas Atlas Sinabung 2.0
- Lingkup: 18 GeoJSON dari proyek asli, Kabupaten Karo; tanggal studi 31 Agustus 2026; data penduduk 2024 dan KRB pembanding 2015. Rincian per sumber: `data/Daftar_sumber.csv`.
- CRS: EPSG:4326 untuk GeoJSON; audit jarak dan luas EPSG:32647. GeoJSON memakai lon, lat. Peta Leaflet Web Mercator untuk tampilan.
- Metode: Shapely validitas geometri asli; make_valid untuk operasi audit; kelengkapan pada atribut wajib terpilih; duplikasi ID bila skema mendukung; duplikasi WKB ternormalisasi; overlap antar desa >1 m²; gap proxy batas kabupaten minus union desa; kandidat sliver overlap <100 m². Tidak mengklaim gap resmi atau deteksi seluruh sliver.
- Sampling: seed 20261203, 25 sekolah + 10 kesehatan + 10 balai/kantor/lapangan + 5 jembatan; 22 beririsan +12 dekat +66 luar. Referensi klasifikasi dan koordinat independen belum tersedia.
- Akurasi absolut/presisi: belum teruji. Matriks kelas audit internal bukan ground truth. Residual diukur terhadap GPKG induk, bukan koordinat lapangan. CE90 model indikatif; P90 empiris dilaporkan terpisah. Toleransi akademik bukan sertifikasi BIG.
- Ketepatan waktu: sumber dicatat, belum diverifikasi ulang. Status bahaya adalah historis. Bukan instruksi resmi evakuasi.
- Tindak lanjut: survei independen; audit tanggal; koreksi atribut; uji ulang sampel baru; publikasi setelah tinjauan.

- Pembandingan 50 fitur titik sesuai ID ke GeoPackage induk; 100 poligon dihitung ulang dari zona GPKG asli. Hash SHA-256 input tersedia. Moran I pada radial ekspor dengan bobot biner simetris 10 km, 999 permutasi dua sisi.
- Sumber rumus dan desain: Materi 13–14 dosen; EPSG:32647; Olofsson et al. 2014 (doi:10.1016/j.rse.2014.02.015); PySAL Global Moran I. Ambang teknis ekspor 0,20 m adalah pilihan proyek, bukan standar.
