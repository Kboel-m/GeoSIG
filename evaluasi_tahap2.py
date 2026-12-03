"""Uji reproduktif. Jalankan audit.py lebih dahulu. Tidak ada ground truth sintetis."""
from pathlib import Path
import json,csv,math,hashlib,random
from collections import Counter
import numpy as np
import fiona
from shapely.geometry import shape,mapping
from shapely.ops import transform,unary_union
from pyproj import Transformer
R=Path(__file__).resolve().parent; O=R/'evaluasi'; D=R/'data'; G=R.parent/'qgis/Data/Sinabung.gpkg'
Q=json.loads((D/'quality.json').read_text())
T=Transformer.from_crs(4326,32647,always_xy=True).transform; U=Transformer.from_crs(32647,4326,always_xy=True).transform

def save(name,rows):
 with (O/name).open('w',newline='',encoding='utf-8-sig') as f:
  w=csv.DictWriter(f,fieldnames=list(rows[0]));w.writeheader();w.writerows(rows)
def gj(n):return json.loads((D/(n+'.geojson')).read_text())['features']
def gp(n):
 with fiona.open(G,layer=n) as f:return [{'id':x.id,'properties':dict(x['properties']),'geometry':shape(x['geometry'])} for x in f]
def fc(name,features): (O/name).write_text(json.dumps({'type':'FeatureCollection','features':features},ensure_ascii=False))
def key(p,n):return str(p['npsn'] if n=='sekolah' else p['id_sumber'])
lookup={n:{key(x['properties'],n):x for x in gp(n)} for n in ['sekolah','fasilitas_kesehatan','balai_kantor_lapangan','jembatan']}
rows=[]; features=[]; vectors=[]
for p in Q['points']:
 n=p['strata']; ref=lookup[n][str(p['id_sumber'])]; g=ref['geometry']; x,y=T(p['lon'],p['lat']); a,b=T(g.x,g.y); dx=x-a;dy=y-b;rad=math.hypot(dx,dy)
 r=dict(sampel=p['sampel'],layer=n,id_sumber=p['id_sumber'],nama=p['nama'],fid_gpkg=ref['id'],lon_web=p['lon'],lat_web=p['lat'],lon_gpkg=g.x,lat_gpkg=g.y,x_web=x,y_web=y,x_gpkg=a,y_gpkg=b,dx_m=dx,dy_m=dy,radial_m=rad,sumber='qgis/Data/Sinabung.gpkg',status='Uji fidelitas ekspor; bukan ground truth'); rows.append(r)
 features.append({'type':'Feature','geometry':{'type':'Point','coordinates':[p['lon'],p['lat']]},'properties':r})
 # vectors exaggerated only for visualization; actual magnitude in popup
 end=U(a+dx*10000,b+dy*10000);vectors.append({'type':'Feature','geometry':{'type':'LineString','coordinates':[[g.x,g.y],list(end)]},'properties':{'sampel':p['sampel'],'radial_m':rad,'faktor_visual':10000}})
save('uji_ekspor_50.csv',rows);fc('uji_ekspor_50.geojson',features);fc('vektor_ekspor.geojson',vectors)
xy=np.array([[r['dx_m'],r['dy_m']] for r in rows]); rr=np.linalg.norm(xy,axis=1); n=len(rows); mean=xy.mean(0); rmse=np.sqrt((xy**2).mean(0)); r2=float(np.linalg.norm(rmse)); sd=xy.std(0); p90=float(np.sort(rr)[math.ceil(.9*n)-1]);
# symmetric binary neighbors 10 km; permutation test two-sided around expectation
coords=np.array([[r['x_web'],r['y_web']] for r in rows]); dist=np.linalg.norm(coords[:,None,:]-coords[None,:,:],axis=2); w=((dist<=10000)&(~np.eye(n,dtype=bool))).astype(float); S=w.sum();z=rr-rr.mean(); den=z@z; I=None;pval=None
if S and den>1e-24:
 calc=lambda z:float(n/S*(z@w@z)/(z@z));I=calc(z); expected=-1/(n-1); rng=np.random.default_rng(20261203); perm=[calc(rng.permutation(z)) for _ in range(999)];pval=(1+sum(abs(x-expected)>=abs(I-expected) for x in perm))/1000
metrics={'n':n,'rmse_x':float(rmse[0]),'rmse_y':float(rmse[1]),'rmse_2d':r2,'ce90_model':1.5175*r2,'p90':p90,'max':float(rr.max()),'bias_x':float(mean[0]),'bias_y':float(mean[1]),'sd_x':float(sd[0]),'sd_y':float(sd[1]),'moran_i':I,'moran_p':pval,'links_directed':int(S),'isolates':int((w.sum(1)==0).sum()),'tolerance_export_m':0.2,'pass_export':int(sum(rr<=.2))}
# GPKG native projected zone and original polygons; check same-source classification through distinct path
zone=unary_union([x['geometry'] for x in gp('zona_pembatasan')]); polys={str(x['properties']['kode']):x for x in gp('desa_kelurahan')}; cls=Q['classes']; crows=[]; cf=[]
for p in Q['classification']:
 g=transform(T,polys[str(p['kode'])]['geometry']); area=g.intersection(zone).area;d=g.distance(zone); c='Beririsan' if area>.01 else 'Dekat' if d<=1000 else 'Luar';r={**p,'kelas_gpkg':c,'irisan_gpkg_m2':area,'jarak_gpkg_m':d,'fid_gpkg':polys[str(p['kode'])]['id'],'cocok':int(c==p['kelas_lama']),'sumber_pembanding':'Sinabung.gpkg; sumber sama'};crows.append(r);cf.append({'type':'Feature','geometry':mapping(transform(U,g.representative_point())),'properties':{'sampel':r['sampel'],'nama':r['nama'],'kelas':r['kelas_lama'],'cocok':r['cocok']}})
save('uji_klasifikasi_100.csv',crows);fc('sampel_klasifikasi_100.geojson',cf)
m=np.array([[sum(r['kelas_gpkg']==a and r['kelas_lama']==b for r in crows) for b in cls] for a in cls]);N=m.sum();oa=np.trace(m)/N;pe=m.sum(0)@m.sum(1)/N**2; cm={'matrix':m.tolist(),'oa':float(oa),'pe':float(pe),'kappa':float((oa-pe)/(1-pe)),'pa':(m.diagonal()/m.sum(1)).tolist(),'ua':(m.diagonal()/m.sum(0)).tolist()}
# actual issue register (exact duplicates of geometry are not automatically duplicate objects)
issues=[];checks=[]
for a in Q['audit']:
 name=a['layer']; fs=gj(name); groups={}; invalid_coord=0
 for i,f in enumerate(fs):
  p=f['properties'];g=shape(f['geometry']); ident=str(p.get('npsn') or p.get('id_rute') or p.get('id_sumber') or p.get('kode') or p.get('osm_id') or i+1); b=g.bounds
  if not all(map(math.isfinite,b)) or b[0]<96 or b[2]>102 or b[1]<0 or b[3]>84:invalid_coord+=1
  k=g.normalize().wkb
  if k in groups:issues.append({'layer':name,'id':ident,'jenis':'Geometri identik','detail':'Sama dengan '+groups[k]+'; periksa apakah objek berbeda berbagi lokasi/geometri','tindakan':'Verifikasi; jangan hapus otomatis'})
  else:groups[k]=ident
  for e in Q['empty']:
   if e['layer']==name and (p.get(e['atribut']) is None or str(p.get(e['atribut'])).strip()==''):issues.append({'layer':name,'id':ident,'jenis':'Atribut kosong','detail':e['atribut'],'tindakan':'Lengkapi dari sumber resmi bila tersedia'})
 checks.append({'layer':name,'fitur':len(fs),'koordinat_di_luar_domain_utm47n':invalid_coord,'geometri_invalid':a['geometri_invalid'],'geometri_kosong':a['geometri_kosong']})
save('temuan_rinci.csv',issues);save('validitas_domain.csv',checks)
# provenance: original package snapshot, hashes of primary inputs
sources=[]
for p in sorted(D.glob('*.geojson'))+[G]:sources.append({'berkas':str(p.relative_to(R.parent)),'sha256':hashlib.sha256(p.read_bytes()).hexdigest(),'status':'Snapshot lampiran proyek asli'})
save('hash_sumber.csv',sources)
# traceable sample from lecturer, not observed data
ex=[(.5,-.2),(-.3,.6),(.8,-.1),(.1,.4),(-.6,.3),(.2,-.5),(-.4,.2),(.7,-.1)]
Q['stage2']={'export':rows,'export_metrics':metrics,'export_geojson':{'type':'FeatureCollection','features':features},'vector_geojson':{'type':'FeatureCollection','features':vectors},'classification_gpkg':crows,'classification_geojson':{'type':'FeatureCollection','features':cf},'cm_gpkg':cm,'issues':issues,'domain':checks,'example':ex}
(D/'quality.json').write_text(json.dumps(Q,ensure_ascii=False));(R/'quality-data.js').write_text('window.QUALITY='+json.dumps(Q,ensure_ascii=False)+';')
print(metrics,cm,issues)
