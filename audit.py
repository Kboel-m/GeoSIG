"""Audit reproduktif dari GeoJSON asli; tidak mengklaim ground truth."""
from pathlib import Path
from collections import Counter
import csv,json,random,math
from shapely.geometry import shape, mapping
from shapely.ops import transform, unary_union
from shapely import make_valid, STRtree
from pyproj import Transformer
root=Path(__file__).resolve().parent; data=root/'data'; out=root/'evaluasi';out.mkdir(exist_ok=True)
project=Transformer.from_crs(4326,32647,always_xy=True).transform
rng=random.Random(20261203)
def load(n):return json.loads((data/(n+'.geojson')).read_text())['features']
def geom(f):return transform(project,make_valid(shape(f['geometry'])))
def save(n,rows):
 with (out/n).open('w',encoding='utf-8-sig',newline='') as f:
  w=csv.DictWriter(f,fieldnames=list(rows[0]));w.writeheader();w.writerows(rows)
required={'sekolah':['npsn','nama','jenjang','kecamatan','desa'],'fasilitas_kesehatan':['id_sumber','nama','jenis'],'balai_kantor_lapangan':['id_sumber','nama','jenis'],'jembatan':['id_sumber','jenis'],'desa_kelurahan':['kode','nama','kecamatan','penduduk_2024'],'desa_fokus':['kode','desa','posisi'],'jalan':['osm_id','highway'],'sungai':['osm_id','waterway'],'jalur_usulan':['id_rute','kode_desa','id_tujuan','panjang_m'],'calon_titik_kumpul':['id_tujuan','nama','jenis'],'asal_simulasi':['id_rute','kode_desa'],'zona_pembatasan':['tipe','radius_m'],'kabupaten':['kode','nama'],'kecamatan':['kode','nama'],'krb_pembanding':['kelas','tahun'],'lokasi_permukiman':['osm_id','kelas'],'penghubung_simpul':['id_rute','ujung'],'titik_gunung':['nama','sumber_xy']}
audit=[]; empty=[]
for n,keys in required.items():
 fs=load(n); ids=[]; invalid=0; null=0; dup_geom=0; seen=set(); filled=0
 for k in keys:
  missing=sum(f['properties'].get(k) is None or str(f['properties'].get(k)).strip()=='' for f in fs);filled+=len(fs)-missing;empty.append({'layer':n,'atribut':k,'kosong':missing,'total':len(fs)})
 for f in fs:
  p=f['properties']; key=p.get(keys[0]); ids.append(str(key) if key is not None else None)
  g=shape(f['geometry']); invalid+=not g.is_valid;null+=g.is_empty; w=g.normalize().wkb;dup_geom+=w in seen;seen.add(w)
 # Composite IDs where required; source IDs across sublayers may repeat, explicitly flagged.
 if n in ['penghubung_simpul','zona_pembatasan','krb_pembanding']: ids=[]
 dup=sum(v-1 for k,v in Counter(x for x in ids if x is not None).items() if v>1)
 audit.append({'layer':n,'fitur':len(fs),'atribut_wajib':len(keys),'sel_terisi':filled,'sel_total':len(fs)*len(keys),'kelengkapan_pct':round(100*filled/(len(fs)*len(keys)),3),'geometri_invalid':invalid,'geometri_kosong':null,'duplikat_id':dup if ids else None,'duplikat_geometri':dup_geom})
save('audit_layer.csv',audit);save('atribut_kosong.csv',empty)
# Sample points: reproducible random within feature type. Reference left blank.
points=[]; pf=[]
for n,k in [('sekolah',25),('fasilitas_kesehatan',10),('balai_kantor_lapangan',10),('jembatan',5)]:
 fs=load(n)
 for f in rng.sample(fs,k):
  p=f['properties']; lon,lat=f['geometry']['coordinates'][:2]; x,y=project(lon,lat); id=f'P{len(points)+1:03d}'
  points.append({'sampel':id,'strata':n,'id_sumber':p.get('npsn') or p.get('id_sumber'),'nama':p.get('nama'),'lon':lon,'lat':lat,'x_utm47n':round(x,4),'y_utm47n':round(y,4),'x_ref':None,'y_ref':None,'sumber_ref':None,'tanggal_ref':None,'dx':None,'dy':None,'status':'Belum diverifikasi'})
  pf.append({'type':'Feature','geometry':f['geometry'],'properties':{'sampel':id,'strata':n,'nama':p.get('nama'),'status':'Belum diverifikasi'}})
save('sampling_posisi.csv',points)
# Classification consistency: recalculate from same geometries, not independently verified.
fs=load('desa_kelurahan'); gs=[geom(f) for f in fs]; zone=unary_union([geom(f) for f in load('zona_pembatasan')]); old={f['properties']['kode']:f['properties']['posisi'] for f in load('desa_fokus')}; rows=[]
for f,g in zip(fs,gs):
 p=f['properties']; area=g.intersection(zone).area; dist=g.distance(zone); new='Beririsan' if area>0.01 else 'Dekat' if dist<=1000 else 'Luar'; rows.append({'kode':p['kode'],'nama':p['nama'],'kecamatan':p['kecamatan'],'kelas_lama':old.get(p['kode'],'Luar'),'kelas_hitung_ulang':new,'irisan_m2':round(area,3),'jarak_m':round(dist,3),'kelas_ref_independen':None,'sumber_ref':None,'status':'Audit internal, bukan ground truth'})
classes=['Beririsan','Dekat','Luar']; sample=[]
for c,n in zip(classes,[22,12,66]):
 pool=[r for r in rows if r['kelas_lama']==c];sample+=[dict(r) for r in rng.sample(pool,min(n,len(pool)))]
if len(sample)<100:sample+=rng.sample([r for r in rows if r not in sample],100-len(sample))
for i,r in enumerate(sample):r['sampel']=f'K{i+1:03d}'
save('sampling_klasifikasi.csv',sample);save('klasifikasi_internal_semua.csv',rows)
cm=[[sum(r['kelas_hitung_ulang']==a and r['kelas_lama']==b for r in sample) for b in classes] for a in classes]
# Polygon topology: exact overlaps in UTM, ignore <1 m² rounding; gap proxy between union and kabupaten.
tr=STRtree(gs);over=[]
for i,g in enumerate(gs):
 for j in tr.query(g,predicate='intersects'):
  if j<=i:continue
  ar=g.intersection(gs[j]).area
  if ar>1:over.append({'kode_a':fs[i]['properties']['kode'],'kode_b':fs[j]['properties']['kode'],'overlap_m2':round(ar,3),'sliver_kandidat':ar<100})
if over:save('overlap_desa.csv',over)
else:(out/'overlap_desa.csv').write_text('kode_a,kode_b,overlap_m2,sliver_kandidat\n')
union=unary_union(gs); kab=geom(load('kabupaten')[0]);gap=kab.difference(union); outside=union.difference(kab)
report={'audit':audit,'empty':empty,'points':points,'classification':sample,'classes':classes,'cm':cm,'class_counts':dict(Counter(r['kelas_hitung_ulang'] for r in rows)),'topology':{'overlap_pairs':len(over),'overlap_m2_sum':round(sum(r['overlap_m2'] for r in over),2),'sliver_candidates':sum(r['sliver_kandidat'] for r in over),'gap_m2_proxy':round(gap.area,2),'outside_m2_proxy':round(outside.area,2),'gap_parts_gt1':sum(x.area>1 for x in getattr(gap,'geoms',[gap]))},'sample_geojson':{'type':'FeatureCollection','features':pf}}
(root/'data'/'quality.json').write_text(json.dumps(report,ensure_ascii=False));(root/'quality-data.js').write_text('window.QUALITY='+json.dumps(report,ensure_ascii=False)+';');
for name,features in [('sampling_posisi',pf)]: (out/(name+'.geojson')).write_text(json.dumps({'type':'FeatureCollection','features':features},ensure_ascii=False))
print('features',sum(r['fitur'] for r in audit),'CM',cm,'topology',report['topology'],'counts',report['class_counts'])
