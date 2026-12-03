from pathlib import Path
import json, math
from docx import Document
from docx.shared import Inches,Pt,RGBColor,Mm
from docx.enum.text import WD_ALIGN_PARAGRAPH
from docx.enum.table import WD_TABLE_ALIGNMENT,WD_CELL_VERTICAL_ALIGNMENT
from docx.oxml import OxmlElement
from docx.oxml.ns import qn
from docx.enum.style import WD_STYLE_TYPE
import matplotlib
matplotlib.use('Agg')
import matplotlib.pyplot as plt
R=Path(__file__).resolve().parent; O=R/'evaluasi';Q=json.loads((R/'data/quality.json').read_text()); S=Q['stage2']; M=S['export_metrics']; C=S['cm_gpkg']
fmt=lambda x,n=6: f'{x:,.{n}f}'.replace(',','@').replace('.',',').replace('@','.')
# Two compact evidence plots, axes and symbols intentionally distinct from live map.
plt.rcParams.update({'font.size':9,'font.family':'DejaVu Sans'})
fig,ax=plt.subplots(figsize=(6.7,3.2)); ax.scatter([r['dx_m']*100 for r in S['export']],[r['dy_m']*100 for r in S['export']],s=24,c='#246C57',alpha=.8,label='50 pasangan');ax.scatter([M['bias_x']*100],[M['bias_y']*100],s=85,c='#B46D38',marker='X',label='Rata-rata');ax.axhline(0,color='#8a9c93',lw=.8);ax.axvline(0,color='#8a9c93',lw=.8);ax.set(xlabel='dx (cm)',ylabel='dy (cm)',xlim=(-7,7),ylim=(-7,7));ax.set_aspect('equal');ax.grid(alpha=.2);ax.legend(loc='upper right',bbox_to_anchor=(1.64,1));fig.tight_layout();fig.savefig(O/'scatter_ekspor.png',dpi=180,bbox_inches='tight');plt.close(fig)
# map source snapshot outlines and actual sample points
from shapely.geometry import shape
fig,ax=plt.subplots(figsize=(6.6,3.5)); fs=json.loads((R/'data/desa_kelurahan.geojson').read_text())['features'];
def draw(g):
 if g.geom_type=='Polygon':
  x,y=g.exterior.xy;ax.plot(x,y,color='#c1d0c5',lw=.38)
 elif hasattr(g,'geoms'):
  for a in g.geoms:draw(a)
for a in fs:draw(shape(a['geometry']))
sc=ax.scatter([r['lon_web'] for r in S['export']],[r['lat_web'] for r in S['export']],c=[r['radial_m']*100 for r in S['export']],s=18,cmap='viridis',vmin=0,vmax=7,edgecolors='#172e28',linewidths=.3);fig.colorbar(sc,ax=ax,label='Radial ekspor (cm)',shrink=.8);ax.set(xlabel='Bujur (°BT)',ylabel='Lintang (°LU)',aspect='equal');ax.set_title('Sebaran 50 sampel di Kabupaten Karo');fig.tight_layout();fig.savefig(O/'peta_residual_ekspor.png',dpi=190,bbox_inches='tight');plt.close(fig)
d=Document(); sec=d.sections[0];sec.page_width=Mm(210);sec.page_height=Mm(297);sec.top_margin=Mm(19);sec.bottom_margin=Mm(18);sec.left_margin=Mm(21);sec.right_margin=Mm(21)
normal=d.styles['Normal'];normal.font.name='Calibri';normal.font.size=Pt(11);normal.paragraph_format.space_after=Pt(6);normal.paragraph_format.line_spacing=1.10
for name,size in [('Title',28),('Heading 1',22),('Heading 2',14),('Heading 3',12)]:
 st=d.styles[name];st.font.name='Calibri';st.font.size=Pt(size);st.font.color.rgb=RGBColor.from_string('183B35');st.font.bold=True;st.paragraph_format.space_before=Pt(8);st.paragraph_format.space_after=Pt(6)
header=sec.header.paragraphs[0];header.text='GEOSIG  /  SISTEM INFORMASI GEOGRAFIS                                      PROYEK TAHAP 2';header.runs[0].font.size=Pt(9);header.runs[0].font.color.rgb=RGBColor.from_string('527568')
footer=sec.footer.paragraphs[0];footer.alignment=WD_ALIGN_PARAGRAPH.RIGHT;footer.add_run('Jelita Crisna Zalukhu (241712022) • Kabul Manik (241712023) | ');footer.runs[0].font.size=Pt(9);fld=OxmlElement('w:fldSimple');fld.set(qn('w:instr'),'PAGE');footer._p.append(fld)
def p(t,style=None):return d.add_paragraph(t,style)
def h(t,l=2):d.add_heading(t,l)
def table(hdr,rows,widths=None):
 t=d.add_table(rows=1,cols=len(hdr));t.alignment=WD_TABLE_ALIGNMENT.CENTER;t.autofit=False
 if widths:
  for col,w in zip(t.columns,widths):col.width=Mm(w)
 for i,v in enumerate(hdr):t.rows[0].cells[i].text=str(v)
 for row in rows:
  for i,v in enumerate(row):pass
  cells=t.add_row().cells
  for i,v in enumerate(row):cells[i].text=str(v)
 for i,row in enumerate(t.rows):
  for j,c in enumerate(row.cells):
   if widths:c.width=Mm(widths[j])
   c.vertical_alignment=WD_CELL_VERTICAL_ALIGNMENT.CENTER;tcPr=c._tc.get_or_add_tcPr();sh=OxmlElement('w:shd');sh.set(qn('w:fill'),'183B35' if i==0 else ('EDF3E9' if i%2 else 'F7F9F6'));tcPr.append(sh)
   for pp in c.paragraphs:
    pp.paragraph_format.space_after=Pt(4);pp.paragraph_format.space_before=Pt(4)
    for r in pp.runs:r.font.size=Pt(10);r.font.bold=i==0;r.font.color.rgb=RGBColor.from_string('FFFFFF' if i==0 else '233B36')
 return t
def page():d.add_page_break()
h('Laporan evaluasi kualitas data spasial',0);p('Atlas Sinabung | GeoSIG — Proyek Tahap 2');p('Jelita Crisna Zalukhu · NIM 241712022\nKabul Manik · NIM 241712023\nD3 Teknik Informatika, Universitas Sumatera Utara')
h('1. Ringkasan dan tujuan',1);p('Evaluasi ini menguji data spasial yang digunakan pada Proyek Tahap 1, dengan tujuan mengukur kelengkapan, validitas, konsistensi, keunikan serta selisih koordinat setelah ekspor ke website. Studi menerapkan checklist Materi 13–14 dari Dr. Syahriol Sitorus, M.IT.')
table(['Indikator utama','Hasil','Makna'],[['Fitur diperiksa','9.870 / 18 layer','Fitur lintas layer; bukan objek unik dunia nyata'],['Kelengkapan','99,99533%','21.397 dari 21.398 sel wajib'],['RMSE 2D ekspor','0,040567 m','50 pasangan web dan GPKG'],['Kesesuaian kelas','100% (100/100)','Uji internal terhadap data induk'],['Geometri invalid','0','Geometri yang ada dalam snapshot'],['Referensi independen','0 terverifikasi','Akurasi absolut belum terukur']],[49,40,79]);h('Batas interpretasi');p('GeoPackage induk dan GeoJSON berasal dari satu jalur pengolahan. Perbandingan ini mengukur fidelitas ekspor serta reproduksibilitas klasifikasi, bukan ketepatan terhadap koordinat atau batas resmi di lapangan. Tidak dibuat data kontrol fiktif. Perhitungan latihan dosen dipisahkan dalam lab.')
h('Sumber data');p('Snapshot asli Atlas Sinabung: BIG (batas administratif, sekolah, fasilitas), OpenStreetMap (jalan, sungai dan sebagian fasilitas), BPS (penduduk 2024), Badan Geologi (acuan kasus 31 Agustus 2026 dan KRB historis). Daftar URL, edisi dan tanggal pengumpulan yang dicatat proyek tersedia dalam Website/data/Daftar_sumber.csv; hash input ada di evaluasi/hash_sumber.csv. Sumber historis tidak dianggap sebagai status gunung terkini.')
page();h('2. Desain pengujian',1);p('Unit posisi adalah fitur titik; unit klasifikasi adalah fitur poligon desa. GeoJSON memakai EPSG:4326 (lon, lat), kemudian kedua data ditransformasi ke EPSG:32647 (WGS 84 / UTM 47N, meter). Zona asli GPKG sudah dalam UTM. Prosedur dapat diulang dengan audit.py dan evaluasi_tahap2.py; seed sampling 20261203.')
table(['Strata titik','Populasi','Sampel'],[['Sekolah',284,25],['Fasilitas kesehatan',39,10],['Balai/kantor/lapangan',145,10],['Jembatan',178,5],['Total',646,50]],[90,39,39]);p('Strata poligon: beririsan 22/22; dekat 12/12; luar 66/235. Total 100 dari 269 fitur. Kelas beririsan dan dekat dicacah penuh. Karena alokasi tidak proporsional, matriks sampel bukan estimasi ketelitian populasi atau luas wilayah.')
h('Kriteria dan toleransi');table(['Metrik','Ambang akademik / teknis'],[['Fidelitas ekspor','Semua radial ≤ 0,20 m; target teknis proyek untuk ekspor presisi 6 desimal.'],['Akurasi posisi absolut','CE90 ≤ 2,5 m (contoh dosen 0,5 mm × 5.000); belum diuji.'],['Klasifikasi independen','OA ≥85%; PA dan UA ≥80% tiap kelas; κ ≥0,80 (target proyek); belum diuji.'],['Kelengkapan','≥98% nilai atribut wajib tiap layer.'],['Validitas dan topologi','0 geometri invalid/kosong; overlap >1 m² = 0; gap proxy ≤1 m².'],['Presisi dan kebaruan','SD pengukuran ulang ≤1 m (target proyek); tanggal observasi dan relevansi ditinjau.'],['Keunikan','ID unik sesuai skema; geometri identik ditelusuri.']],[48,120]);p('Ambang merupakan kriteria pembelajaran/proyek, bukan standar resmi untuk seluruh data. Sebagian data RBI berskala 1:50.000; angka 2,5 m dari contoh soal tidak boleh dianggap jaminan ketelitian dataset tersebut.')
page();h('3. Hasil uji posisi',1);p('Setiap pasangan dicocokkan menggunakan NPSN atau ID sumber dan FID GPKG. dx = X web − X induk, dy = Y web − Y induk. RMSE_x = √(Σdx²/n), RMSE_y = √(Σdy²/n), RMSE_2D = √(RMSE_x² + RMSE_y²). CE90 model = 1,5175 × RMSE_2D. P90 empiris diambil dari radial urutan ke-45 (ceil(0,9 × 50)).')
r=S['export'][0];p(f'Contoh P001 (NPSN {r["id_sumber"]}, {r["nama"]}, FID {r["fid_gpkg"]}): X web {fmt(r["x_web"])}; X GPKG {fmt(r["x_gpkg"])}; Y web {fmt(r["y_web"])}; Y GPKG {fmt(r["y_gpkg"])} m. dx = {fmt(r["dx_m"])} m; dy = {fmt(r["dy_m"])} m; radial = {fmt(r["radial_m"])} m. Koordinat lengkap tersedia dalam CSV dan workbook.')
table(['Metrik','Nilai (m)','Metrik','Nilai (m)'],[['RMSE X',fmt(M['rmse_x']),'RMSE Y',fmt(M['rmse_y'])],['RMSE 2D',fmt(M['rmse_2d']),'CE90 model',fmt(M['ce90_model'])],['P90 empiris',fmt(M['p90']),'Maksimum',fmt(M['max'])],['Bias X',fmt(M['bias_x']),'Bias Y',fmt(M['bias_y'])],['SD X',fmt(M['sd_x']),'SD Y',fmt(M['sd_y'])]],[42,42,42,42]);p('Seluruh 50 radial berada di bawah target ekspor 0,20 m. CE90 model bersifat indikatif karena error pembulatan tidak diasumsikan normal isotropik; P90 empiris dan maksimum lebih relevan untuk menilai fidelitas. Angka bukan hasil pengukuran GPS.')
d.add_picture(str(O/'scatter_ekspor.png'),width=Mm(139));p('Gambar 1. Plot selisih ekspor dalam sentimeter. Titik X jingga menunjukkan rata-rata residual.');
h('Interpretasi bias');p('SD X/Y sekitar 2,70/3,01 cm, sedangkan rata-rata sekitar −0,26/−0,29 cm. Variasi mendominasi bias pada proses ekspor; koreksi translasi tidak disarankan tanpa bukti tambahan.')
page();h('4. Hasil konsistensi klasifikasi',1);p('Poligon desa asli GPKG diproyeksikan ke UTM dan dioverlay dengan zona asli GPKG. Kelas beririsan jika luas irisan >0,01 m², dekat jika tidak beririsan dan jarak ≤1.000 m, selainnya luar. Hasil dibandingkan dengan kelas website berdasarkan kode desa. Contoh K001 Bekerah: luas irisan 4.032.296,366 m²; kelas beririsan pada kedua representasi.')
table(['GPKG ↓ / Web →','Beririsan','Dekat','Luar','Total'],[['Beririsan',22,0,0,22],['Dekat',0,12,0,12],['Luar',0,0,66,66],['Total',22,12,66,100]],[58,28,27,27,28]);p('OA = (22 + 12 + 66)/100 = 1 (100%). Pe = (22² + 12² + 66²)/100² = 0,4984. κ = (1 − 0,4984)/(1 − 0,4984) = 1. PA = diagonal / total baris dan UA = diagonal / total kolom; seluruh kelas menghasilkan 100%. Angka ini menunjukkan kesepakatan internal, bukan akurasi klasifikasi terhadap ground truth. Label adalah hasil overlay zona, bukan tutupan lahan.')
h('5. Audit kualitas atribut dan topologi',1);p('Kelengkapan = 21.397 / 21.398 × 100% = 99,99533%. Nilai dihitung pada atribut wajib yang ditentukan menurut fungsi masing-masing layer. Semua 18 layer memenuhi target ≥98%. Jumlah geometri invalid/kosong dan fitur di luar domain UTM 47N = 0.')
table(['Temuan','Tindakan'],[['1 atribut nama kosong','Balai/kantor/lapangan ID way/259918925; cari nama terverifikasi atau catat tidak tersedia.'],['1 kejadian sekolah geometri identik','NPSN 10202095 dan 10201954; verifikasi lokasi bersama sebelum koreksi.'],['10 kejadian garis identik','Penghubung simpul antar-rute; relasi rute perlu diperiksa sebelum penghapusan.'],['0 overlap pasangan >1 m²; gap proxy 0 m²','Uji geometri snapshot; bukan kepastian batas resmi. Kandidat sliver overlap kecil: 0.']],[63,105]);p('Perincian setiap layer ada di audit_layer.csv, atribut_kosong.csv, validitas_domain.csv dan temuan_rinci.csv. ID ganda tidak ditemukan pada skema ID tunggal yang diuji; beberapa layer memakai kunci majemuk atau tidak diuji oleh pemeriksaan awal.')
page();h('6. Visualisasi dan pola error',1);d.add_picture(str(O/'peta_residual_ekspor.png'),width=Mm(155));p('Gambar 2. Peta sampel dan radial aktual terhadap GPKG. Peta interaktif tersedia di kualitas.html; vektor opsional diperbesar 10.000 kali untuk keterbacaan.')
p(f'Moran I global radial = {fmt(M["moran_i"],5)}; p = {fmt(M["moran_p"],3)}. Bobot spasial biner simetris dengan ambang 10 km, {M["links_directed"]} tautan terarah dan {M["isolates"]} titik terisolasi. Uji dua sisi menggunakan 999 permutasi terhadap ekspektasi I = −1/(n−1); seed 20261203. Pada α = 0,05 tidak ada bukti korelasi spasial global. Hasil bergantung pada definisi tetangga, dan tidak menunjukkan pola kesalahan lokasi di lapangan.')
h('7. Audit tujuh dimensi');table(['Dimensi (bobot dosen)','Status hasil'],[['Akurasi (25%)','Fidelitas dan kesepakatan internal terukur; absolut belum diuji.'],['Kelengkapan (20%)','99,99533%; satu nilai kosong.'],['Konsistensi (15%)','100/100 kelas cocok; overlap dan gap proxy nol.'],['Validitas (15%)','0 geometri invalid/kosong; domain koordinat terpenuhi.'],['Presisi (10%)','Belum ada pengukuran berulang independen.'],['Ketepatan waktu (10%)','Edisi/akses tercatat; sebagian tanggal observasi tidak ada.'],['Keunikan (5%)','11 kejadian geometri identik; cek identitas objek.']],[65,103]);p('Skor berbobot aktual tidak diterbitkan karena dimensi akurasi, presisi dan kebaruan belum lengkap. Simulator terpisah tersedia di website.')
page();h('8. Keterbatasan, tindak lanjut dan publikasi',1);table(['Checklist dosen','Bukti/status'],[['1. Kriteria dan toleransi','Bagian 2; tersedia.'],['2. Sampling 50 + 100','CSV, workbook, peta; tersedia.'],['3. Ground truth','Belum tersedia secara independen.'],['4. RMSE & CE90','Terukur untuk ekspor; akurasi absolut tertunda.'],['5. OA/PA/UA/Kappa','Terukur untuk konsistensi; validasi independen tertunda.'],['6. Completeness/topologi','Audit aktual tersedia.'],['7. Bias dan korelasi','Plot dan Moran I untuk residual ekspor; bukan error lapangan.'],['8. Visualisasi','Peta, grafik, tabel dan dashboard tersedia.'],['9. Keterbatasan','Bagian 8; tersedia.'],['10. Laporan & live demo','Laporan, metadata, README tersedia; GitHub Pages belum terbit.']],[68,100]);p('Tindak lanjut: ambil 50 titik referensi GPS geodetik atau citra kontrol terverifikasi dengan ketelitian lebih tinggi dan tanggal yang sesuai; verifikasi objek fisik yang sama. Untuk 100 poligon, gunakan batas dan zona otoritatif independen yang berlaku pada tanggal studi. Isi lembar Referensi_Posisi dan Referensi_Kelas. Verifikasi independensi, hitung ulang metrik, laporkan ketidakpastian, lalu validasi ulang pada sampel baru setelah perbaikan. Untuk estimasi populasi, gunakan bobot sesuai desain sampling berstrata.')
p('SDG 4 didukung melalui audit informasi fasilitas pendidikan. SDG 12 dibahas sebagai prinsip kualitas data bagi rantai pasok, tetapi dataset rantai pasok tidak tersedia. Proyek tetap terkait SDG 9 dan 11. Status gunung, jalan, dan titik kumpul harus dikonfirmasi kepada instansi berwenang. Publikasi memerlukan repository milik penyusun serta pemeriksaan izin data dan identitas.')
h('Referensi metode dan data');
for x in ['Sitorus, S. Materi 13–14 Booster Interaktif — Evaluasi Kualitas Data & Analisis. Lampiran HTML perkuliahan.','EPSG:32647, WGS 84 / UTM zone 47N. https://epsg.io/32647','Olofsson, P., et al. (2014). Good practices for estimating area and assessing accuracy of land change. Remote Sensing of Environment, 148, 42–57. https://doi.org/10.1016/j.rse.2014.02.015','PySAL. Global Spatial Autocorrelation with Moran’s I. https://pysal.org/esda/stable/user-guide/global_morans_i.html','Daftar sumber dataset: Website/data/Daftar_sumber.csv (snapshot dan tanggal akses dari proyek asli).']:p(x)
d.save(O/'Laporan_Tahap_2.docx')
