# Perbandingan citra, 3 Desember 2026

Dataset tambahan GeoSIG. Seluruh posisi GeoJSON menggunakan urutan bujur, lintang WGS 84. Perhitungan posisi memakai UTM 47N. Citra tidak dibundel. Pembacaan visual dibantu AI, belum ditinjau penilai kedua. Tidak ada observasi GNSS. Jangan gunakan sebagai instruksi evakuasi.

## Sampel simpang

pilih.py mencari simpul OSM dengan minimal tiga tetangga pada enam kategori jalan dan jarak minimal 70 piksel dari tepi tile zoom 18. Grid 0,055° dimulai pada 98,25 BT dan 3,03 LU. Urutan acak per sel memakai seed 47. Kandidat diambil bergiliran antarsel, kemudian dipilih secara visual 50 simpang yang dapat dikenali dari 100 kandidat. Seleksi ini dapat menguntungkan simpang yang jelas dan dekat posisi peta. Tidak ada jaminan independensi sumber digitasi OSM terhadap citra.

piksel.txt menyimpan indeks kandidat mulai nol, pergeseran kolom ke kanan dan baris ke bawah terhadap piksel simpul. Pembacaan memperkirakan pusat pertemuan sumbu jalan pada potongan 150 piksel dengan kisi 10 piksel. Ketidakpastian pembacaan beberapa piksel, terutama pada simpang lebar. Pada zoom 18 satu piksel layar sekitar 0,60 m. susun.py mengubah pusat piksel terpilih ke posisi geografis lalu UTM. residual.csv memakai acuan dikurangi peta. Angka desimal panjang menjaga reproduksibilitas, bukan ketelitian pengukuran.

## Sampel tutupan lahan

cover.tif adalah potongan ESA WorldCover 2021 v200, 10 m nominal, tile N03E096, batas 98,26–98,52 BT dan 3,04–3,30 LU. Sumber https://esa-worldcover.s3.eu-central-1.amazonaws.com/v200/2021/map/ESA_WorldCover_10m_2021_v200_N03E096_Map.tif . Potong dengan gdal_translate -projwin 98.26 3.30 98.52 3.04 -co COMPRESS=DEFLATE input.tif cover.tif. © ESA WorldCover project 2021 / Contains modified Copernicus Sentinel data (2021) processed by ESA WorldCover consortium. CC BY 4.0 https://creativecommons.org/licenses/by/4.0/ . Perubahan berupa pemotongan, penggabungan kelas, simbol dan sampling.

lahan.py menggabungkan kode 50 menjadi Terbangun, 60/70/80/100 menjadi Lainnya, sisanya pada potongan ini menjadi Vegetasi termasuk pertanian. Blok 3 × 3 piksel tidak bertumpang tindih. Syarat minimal 5 dari 9 piksel satu kelas dan pusat lebih dari 32 piksel dari tepi tile citra. Sampel acak tanpa pengembalian dengan seed 47. N dan n adalah jumlah blok layak dan terpilih per strata. Poligon sekitar 28 × 28 m. Label acuan dibaca dari kelas dominan di kotak tengah, mempertimbangkan pola petak pertanian, atap dan jalan, lahan terbuka serta air. Petak budidaya yang tampak bera tetap digolongkan pertanian bila pola petaknya jelas. label.txt mengikuti L000–L099, 0 vegetasi, 1 terbangun, 2 lainnya. Kolom tinjau menandai lokasi campuran atau meragukan. Semua sampel dipertahankan. Metrik mentah berlaku pada sampel, tanpa estimasi luas. Bobot N/n hanya sesuai kerangka blok yang layak, bukan seluruh Kabupaten Karo.

## Sumber pembanding dan reproduksi

Esri World Imagery, Vantor. Kolom citra menyimpan tautan tile saat pemeriksaan, yang dapat berubah bila mosaik diperbarui. jejak.json menyimpan atribut hasil pencocokan lokal pusat sampel terhadap footprint katalog regional layer 10. SRC_DATE dalam YYYYMMDD, SRC_RES dan SRC_ACC atribut sumber dalam meter. Ini atribut katalog, bukan jaminan ketelitian tiap titik. Jika footprint berpotongan dengan tepi blok, tanggal pusat belum tentu mewakili semua piksel. Periksa ulang sebelum penggunaan resmi.

Jalankan dari folder banding dengan Python 3, numpy, scipy, pyproj, shapely, matplotlib, Pillow dan rasterio. Jalankan python susun.py lalu python hitung.py untuk mereproduksi metrik dari catatan tersimpan tanpa internet. Untuk mengulang pemilihan sampel, baca pilih.py dan lahan.py. Fungsi pembaca citra memerlukan curl, internet dan izin mengakses layanan tile. Direktori kerja gambar sementara dapat diatur melalui TMPDIR. Tidak diperlukan untuk menghitung ulang. Setelah mengganti observasi, perbarui juga tabel, grafik, halaman statis dan laporan. Jangan mencampur ID seri ini dengan ID fasilitas/desa.
