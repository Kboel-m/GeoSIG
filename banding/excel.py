import xlsxwriter as x,csv,json,os
from pathlib import Path
os.chdir(Path(__file__).resolve().parent)
w=x.Workbook('Perhitungan.xlsx');head=w.add_format(dict(bold=True,bg_color='#184E43',font_color='white',valign='vcenter'));num=w.add_format(dict(num_format='0.0000',font_color='#12654A'));pc=w.add_format(dict(num_format='0.00%',font_color='#12654A'));wrap=w.add_format(dict(text_wrap=True,valign='vcenter'))
def sheet(name,cols,widths):
 s=w.add_worksheet(name);s.freeze_panes(1,1);s.hide_gridlines(2);s.write_row(0,0,cols,head);s.set_row(0,32);s.set_landscape();s.fit_to_pages(1,0);s.repeat_rows(0)
 for i,v in enumerate(widths):s.set_column(i,i,v)
 return s
a=sheet('Ringkasan',['Indikator','Hasil','Interpretasi'],[25,18,77]);p=sheet('Simpang',['ID','X peta','Y peta','X citra','Y citra','dx','dy','dx²','dy²','Jarak (m)','Tanggal citra','Strata'],[12]+[17]*11);c=sheet('Poligon',['ID','Peta','Citra','Cocok','Tinjau','Tanggal citra','N strata','n sampel','Bobot'],[14,20,20,12,13,18,16,16,16]);m=sheet('Matriks',['Citra / peta','Lainnya','Terbangun','Vegetasi','Total','PA','UA'],[24]+[16]*6)
z=json.load(open('metrik.json'));P=list(csv.DictReader(open('residual.csv')));C=list(csv.DictReader(open('klasifikasi.csv')))
for j,r in enumerate(P,2):
 p.write(j-1,0,r['id']);p.write_row(j-1,1,[float(r[k]) for k in ['x','y','xref','yref']],num);dx,dy=map(float,[r['dx'],r['dy']])
 for k,(f,v) in enumerate(zip([f'D{j}-B{j}',f'E{j}-C{j}',f'F{j}^2',f'G{j}^2',f'SQRT(H{j}+I{j})'],[dx,dy,dx*dx,dy*dy,float(r['error'])]),5):p.write_formula(j-1,k,'='+f,num,v)
 p.write_row(j-1,10,[r['SRC_DATE'],r['stratum']])
for j,r in enumerate(C,2):
 c.write_row(j-1,0,[r['id'],r['pred'],r['ref']]);c.write_formula(j-1,3,f'=--(B{j}=C{j})',None,int(r['pred']==r['ref']));c.write_row(j-1,4,[r['tinjau'],r['SRC_DATE'],int(r['N']),int(r['n'])]);c.write_formula(j-1,8,f'=G{j}/H{j}',num,float(r['bobot']))
p.autofilter('A1:L51');c.autofilter('A1:I101');c.data_validation('B2:C101',dict(validate='list',source=z['classes']));c.conditional_format('D2:D101',dict(type='cell',criteria='==',value=0,format=w.add_format(dict(bg_color='#FADCC5'))))
for i,k in enumerate(z['classes'],2):
 m.write('A'+str(i),k)
 for j,col in enumerate('BCD'):m.write_formula(col+str(i),f'=COUNTIFS(Poligon!$C$2:$C$101,$A{i},Poligon!$B$2:$B$101,{col}$1)',None,z['M'][i-2][j])
 col='BCD'[i-2];m.write_formula('E'+str(i),f'=SUM(B{i}:D{i})',None,sum(z['M'][i-2]));m.write_formula(col+'5',f'=SUM({col}2:{col}4)',None,sum(r[i-2] for r in z['M']))
 for out,den,key in [('F','E'+str(i),'pa'),('G',col+'5','ua')]:m.write_formula(out+str(i),f'=IFERROR({col}{i}/{den},"")',pc,z[key][i-2])
m.write('A5','Total');m.write_formula('E5','=SUM(E2:E4)',None,100)
for i,(k,f,v,t) in enumerate([
 ('RMSE X (m)','SQRT(AVERAGE(Simpang!H2:H51))',z['rm'][0],'Koordinat UTM 47N. Selisih dihitung dari citra dikurangi peta.'),
 ('RMSE Y (m)','SQRT(AVERAGE(Simpang!I2:I51))',z['rm'][1],'Pusat simpang dibaca secara visual.'),
 ('RMSE 2D (m)','SQRT(B2^2+B3^2)',z['R'],'Perbandingan relatif terhadap citra Vantor pada Esri World Imagery.'),
 ('CE90 model (m)','1.5175*B4',z['ce'],'Indikatif. Asumsi normal sirkular belum dibuktikan.'),
 ('P90 empiris (m)','SMALL(Simpang!J2:J51,45)',z['p90'],'Nilai urutan ke-45 dari 50.'),
 ('OA','(Matriks!B2+Matriks!C3+Matriks!D4)/Matriks!E5',z['oa'],'Kesepakatan sampel tidak berbobot. Tahun citra berbeda dari WorldCover 2021.'),
 ('Pe','(Matriks!E2*Matriks!B5+Matriks!E3*Matriks!C5+Matriks!E4*Matriks!D5)/Matriks!E5^2',z['pe'],'Kesepakatan harapan berdasarkan jumlah marginal.'),
 ('Kappa','IFERROR((B7-B8)/(1-B8),"")',z['k'],'Bandingkan dengan contoh ambang 0,80 dari materi dosen.')],2):
 a.write('A'+str(i),k);a.write_formula('B'+str(i),'='+f,pc if i==7 else num,v);a.write('C'+str(i),t,wrap);a.set_row(i-1,36)
a.merge_range('A11:C12','Uji tambahan GeoSIG · Jelita Crisna Zalukhu (241712022); Kabul Manik (241712023). Sampel ini berbeda dari fasilitas dan desa dalam Evaluasi_Tahap_2.xlsx. Lihat metode.md, residual.csv dan klasifikasi.csv untuk sumber per objek. Tidak ada pengukuran GNSS.',wrap)
chart=w.add_chart({'type':'column'});chart.add_series({'name':'Jarak (m)','values':'=Simpang!$J$2:$J$51','categories':'=Simpang!$A$2:$A$51','fill':{'color':'#247866'}});chart.set_title({'name':'Selisih posisi pada 50 simpang'});chart.set_legend({'none':True});a.insert_chart('A14',chart)
w.close()
