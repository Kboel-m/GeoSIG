from pathlib import Path
import json,csv
from artifact_tool import Workbook,SpreadsheetFile
from string import ascii_uppercase as A
R=Path(__file__).resolve().parent;O=R/'evaluasi';Q=json.loads((R/'data/quality.json').read_text());S=Q['stage2'];w=Workbook.create()
def tab(n,h,rows,width=None):
 s=w.worksheets.add(n);s.get_range(f'A1:{A[len(h)-1]}{len(rows)+1}').values=[h]+rows;s.get_range(f'A1:{A[len(h)-1]}1').format={'fill':'#183B35','font':{'bold':True,'color':'#FFFFFF'},'wrap_text':True,'row_height':30};s.freeze_panes.freeze_rows(1)
 for i in range(len(h)):s.get_range(f'{A[i]}:{A[i]}').format.column_width=(width or [19]*len(h))[i]
 return s
def f(s,c,v):s.get_range(c).formulas=[[v]]
def fill(s,c,n,fn):s.get_range(f'{c}2:{c}{n}').formulas=[[fn(i)] for i in range(2,n+1)]
def fmt(s,c,v='0.000000'):s.get_range(c).set_number_format(v)
intro=tab('Panduan',['Bagian','Keterangan'],[['Identitas','Jelita Crisna Zalukhu (241712022); Kabul Manik (241712023)'],['Sumber data','GeoJSON dan qgis/Data/Sinabung.gpkg dalam paket GeoSIG'],['Ekspor_50','Perbandingan data web dengan induk, bukan ground truth'],['Kelas_100','Perbandingan label internal, bukan akurasi independen'],['Referensi_Posisi','Isi sel kuning dengan X/Y EPSG:32647, sumber, tanggal, metode, ketelitian'],['Referensi_Kelas','Isi sel kuning dengan label dan bukti independen'],['Metrik_Referensi','Metrik hanya muncul ketika referensi lengkap. Independensi harus diperiksa manusia.'],['Metode','Materi 13–14 dosen; https://epsg.io/32647'],['Klasifikasi','https://doi.org/10.1016/j.rse.2014.02.015'],['Moran I','https://pysal.org/esda/stable/user-guide/global_morans_i.html'],['Batas','Bukan sertifikasi ketelitian atau instruksi evakuasi']],[30,95]);intro.get_range('B2:B12').format.wrap_text=True;intro.get_range('A2:B12').format.row_height=35
p=tab('Ekspor_50',['Sampel','Layer','ID sumber','Nama','FID GPKG','X web','Y web','X GPKG','Y GPKG','dx','dy','dx²','dy²','Radial'],[[r['sampel'],r['layer'],str(r['id_sumber']),r['nama'],str(r['fid_gpkg']),r['x_web'],r['y_web'],r['x_gpkg'],r['y_gpkg']]+[None]*5 for r in S['export']],[12,26,20,40,14,20,20,20,20,17,17,17,17,17]);
for c,fn in [('J',lambda i:f'=F{i}-H{i}'),('K',lambda i:f'=G{i}-I{i}'),('L',lambda i:f'=J{i}^2'),('M',lambda i:f'=K{i}^2'),('N',lambda i:f'=SQRT(L{i}+M{i})')]:fill(p,c,51,fn)
fmt(p,'F2:N51');m=tab('Metrik_Ekspor',['Metrik','Nilai','Keterangan'],[[k,None,v] for k,v in [('N','pasangan'),('RMSE X','m'),('RMSE Y','m'),('RMSE 2D','m'),('CE90 model','m; indikatif'),('P90 empiris','m; nearest rank'),('Maksimum','m'),('Bias X','m'),('Bias Y','m'),('SD X','m; populasi'),('SD Y','m; populasi'),('Target ekspor','m; target teknis'),('Lulus target','pasangan'),('Moran I','hasil skrip Python'),('p permutasi','999 permutasi; dua sisi')]], [30,24,45]);
for i,v in enumerate(['=COUNT(Ekspor_50!N2:N51)','=SQRT(AVERAGE(Ekspor_50!L2:L51))','=SQRT(AVERAGE(Ekspor_50!M2:M51))','=SQRT(B3^2+B4^2)','=1.5175*B5','=SMALL(Ekspor_50!N2:N51,ROUNDUP(0.9*B2,0))','=MAX(Ekspor_50!N2:N51)','=AVERAGE(Ekspor_50!J2:J51)','=AVERAGE(Ekspor_50!K2:K51)','=SQRT(MAX(0,B3^2-B9^2))','=SQRT(MAX(0,B4^2-B10^2))'],2):f(m,'B'+str(i),v)
m.get_range('B13').values=[[.2]];f(m,'B14','=COUNTIF(Ekspor_50!N2:N51,"<="&B13)');m.get_range('B15:B16').values=[[S['export_metrics']['moran_i']],[S['export_metrics']['moran_p']]];fmt(m,'B3:B16');fmt(m,'B14','0')
c=tab('Kelas_100',['Sampel','Kode','Nama','Kelas web','Kelas GPKG','Irisan m²','Jarak m','Cocok'],[[r['sampel'],str(r['kode']),r['nama'],r['kelas_lama'],r['kelas_gpkg'],r['irisan_gpkg_m2'],r['jarak_gpkg_m'],None] for r in S['classification_gpkg']],[12,20,28,17,17,22,20,13]);fill(c,'H',101,lambda i:f'=IF(D{i}=E{i},1,0)')
cls=Q['classes']
def matrix(name,src,ref,web,gate=None):
 s=tab(name,['Pembanding / Web',*cls,'Total','PA','UA'],[[k,None,None,None,None,None,None] for k in cls]+[[k,None,None,None,None,None,None] for k in ['Total','OA','Pe','Kappa']],[27,17,17,17,17,17,17]);
 for i in range(2,5):
  for j in range(1,4):
   exp=f'COUNTIFS({src}!${ref}$2:${ref}$101,$A{i},{src}!${web}$2:${web}$101,{A[j]}$1)';f(s,f'{A[j]}{i}',f'=IF({gate},{exp},"")' if gate else '='+exp)
  f(s,f'E{i}',f'=IF(COUNT(B{i}:D{i})=3,SUM(B{i}:D{i}),"")');f(s,f'F{i}',f'=IF(AND(ISNUMBER(E{i}),E{i}>0),{A[i-1]}{i}/E{i},"")');f(s,f'G{i}',f'=IF(AND(ISNUMBER({A[i-1]}5),{A[i-1]}5>0),{A[i-1]}{i}/{A[i-1]}5,"")')
 for j in range(1,5):f(s,f'{A[j]}5',f'=IF(COUNT({A[j]}2:{A[j]}4)=3,SUM({A[j]}2:{A[j]}4),"")')
 f(s,'B6','=IF(AND(ISNUMBER(E5),E5>0),(B2+C3+D4)/E5,"")');f(s,'B7','=IF(AND(ISNUMBER(E5),E5>0),(E2*B5+E3*C5+E4*D5)/E5^2,"")');f(s,'B8','=IF(AND(ISNUMBER(B7),B7<1),(B6-B7)/(1-B7),"")');fmt(s,'F2:G4','0.00%');fmt(s,'B6','0.00%');fmt(s,'B7:B8');return s
matrix('Matriks_Internal','Kelas_100','E','D')
a=tab('Audit_Layer',['Layer','Fitur','Atribut wajib','Terisi','Total sel','Kelengkapan','Invalid','Kosong','ID ganda','Geometri identik'],[[r['layer'],r['fitur'],r['atribut_wajib'],r['sel_terisi'],r['sel_total'],None,r['geometri_invalid'],r['geometri_kosong'],r['duplikat_id'],r['duplikat_geometri']] for r in Q['audit']]+[['TOTAL']+[None]*9],[29,14,18,15,15,18,14,14,15,20]);fill(a,'F',19,lambda i:f'=D{i}/E{i}');
for col in 'BDEGHIJ':f(a,col+'20',f'=SUM({col}2:{col}19)')
f(a,'F20','=D20/E20');fmt(a,'F2:F20','0.00000%');tab('Topologi',['Indikator','Nilai'],[[k,v] for k,v in Q['topology'].items()],[40,22]);t=tab('Temuan',['Layer','ID','Jenis','Detail','Tindakan'],[[r[k] for k in ['layer','id','jenis','detail','tindakan']] for r in S['issues']],[27,24,23,70,45]);t.get_range('D2:E13').format.wrap_text=True;t.get_range('A2:E13').format.row_height=36
rp=tab('Referensi_Posisi',['Sampel','Layer','ID','X web','Y web','X ref','Y ref','Sumber','Tanggal','Metode','Ketelitian (m)','Lengkap','dx','dy','dx²','dy²','Radial'],[[r['sampel'],r['layer'],str(r['id_sumber']),r['x_web'],r['y_web']]+[None]*12 for r in S['export']],[12,26,20,20,20,20,20,45,18,25,18,13,16,16,16,16,16]);rp.get_range('F2:K51').format.fill='#FFF2C9';
for c,fn in [('L',lambda i:f'=IF(AND(ISNUMBER(F{i}),ISNUMBER(G{i}),H{i}<>"",I{i}<>"",J{i}<>"",ISNUMBER(K{i}),K{i}>0),1,0)'),('M',lambda i:f'=IF(L{i}=1,D{i}-F{i},"")'),('N',lambda i:f'=IF(L{i}=1,E{i}-G{i},"")'),('O',lambda i:f'=IF(L{i}=1,M{i}^2,"")'),('P',lambda i:f'=IF(L{i}=1,N{i}^2,"")'),('Q',lambda i:f'=IF(L{i}=1,SQRT(O{i}+P{i}),"")')]:fill(rp,c,51,fn)
fmt(rp,'D2:G51');fmt(rp,'M2:Q51');rc=tab('Referensi_Kelas',['Sampel','Kode','Nama','Kelas web','Label ref','Sumber','Tanggal','Metode','Lengkap'],[[r['sampel'],str(r['kode']),r['nama'],r['kelas_lama']]+[None]*5 for r in S['classification_gpkg']],[12,20,28,17,19,50,18,45,13]);rc.get_range('E2:H101').format.fill='#FFF2C9';fill(rc,'I',101,lambda i:f'=IF(AND(OR(E{i}="Beririsan",E{i}="Dekat",E{i}="Luar"),F{i}<>"",G{i}<>"",H{i}<>""),1,0)');rc.get_range('E2:E101').data_validation={'rule':{'type':'list','values':cls}}
mr=tab('Metrik_Referensi',['Metrik','Nilai','Keterangan'],[[k,None,v] for k,v in [('Posisi lengkap','harus 50'),('Kelas lengkap','harus 100'),('RMSE X','m'),('RMSE Y','m'),('RMSE 2D','m'),('CE90 model','m; periksa asumsi'),('P90 empiris','m'),('Bias X','m'),('Bias Y','m'),('Status','kelengkapan tidak membuktikan independensi')]], [30,29,65]);f(mr,'B2','=SUM(Referensi_Posisi!L2:L51)');f(mr,'B3','=SUM(Referensi_Kelas!I2:I101)');
for row,v in enumerate(['SQRT(AVERAGE(Referensi_Posisi!O2:O51))','SQRT(AVERAGE(Referensi_Posisi!P2:P51))','SQRT(B4^2+B5^2)','1.5175*B6','SMALL(Referensi_Posisi!Q2:Q51,45)','AVERAGE(Referensi_Posisi!M2:M51)','AVERAGE(Referensi_Posisi!N2:N51)'],4):f(mr,'B'+str(row),f'=IF(B2=50,{v},"")')
f(mr,'B11','=IF(AND(B2=50,B3=100),"Periksa independensi","Belum lengkap")');fmt(mr,'B4:B10');matrix('Matriks_Referensi','Referensi_Kelas','E','D','Metrik_Referensi!$B$3=100')
lab=tab('Lab_Dosen',['Titik','dx','dy','dx²','dy²','Radial'],[[i+1,*r,None,None,None] for i,r in enumerate(S['example'])],[17]*6)
for c,fn in [('D',lambda i:f'=B{i}^2'),('E',lambda i:f'=C{i}^2'),('F',lambda i:f'=SQRT(D{i}+E{i})')]:fill(lab,c,9,fn)
lab.get_range('A11:A15').values=[['RMSE X'],['RMSE Y'],['RMSE 2D'],['CE90 model'],['P90 empiris']];lab.get_range('B11:B15').formulas=[['=SQRT(AVERAGE(D2:D9))'],['=SQRT(AVERAGE(E2:E9))'],['=SQRT(B11^2+B12^2)'],['=1.5175*B13'],['=MAX(F2:F9)']];fmt(lab,'B2:F15')
with (R/'data/Daftar_sumber.csv').open(encoding='utf-8-sig') as ff: rs=list(csv.reader(ff));ss=tab('Sumber',rs[0],rs[1:],[30,33,65,33,20,33,65]);ss.get_range(f'A2:G{len(rs)}').format.wrap_text=True;ss.get_range(f'A2:G{len(rs)}').format.row_height=55
print(w.inspect({'kind':'region','sheet_id':'Metrik_Ekspor','range':'A1:C16','max_chars':2200}).ndjson)
SpreadsheetFile.export_xlsx(w).save(str(O/'Evaluasi_Tahap_2.xlsx'))
