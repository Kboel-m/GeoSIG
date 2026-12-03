"""Metrik sampel tanpa bobot luas. Baris referensi, kolom peta."""
from pathlib import Path
import csv,json,os,numpy as np
from scipy.spatial.distance import cdist
from pyproj import Transformer
import matplotlib
matplotlib.use('Agg')
import matplotlib.pyplot as plt
os.chdir(Path(__file__).resolve().parent)
P=list(csv.DictReader(open('points.csv',encoding='utf-8-sig')))
F=json.load(open('samples.geojson',encoding='utf8'))['features']
xy=np.array([[float(p[k]) for k in ('x','y','xref','yref')] for p in P])
assert np.isfinite(xy).all() and len(set(p['id'] for p in P))==len(P)
d=xy[:,2:]-xy[:,:2];r=np.linalg.norm(d,axis=1);rm=np.sqrt(np.mean(d*d,0));R=np.linalg.norm(rm)
tr=Transformer.from_crs(32647,4326,always_xy=True)
for p,(x,y,a,b),(dx,dy),e in zip(P,xy,d,r):
 p.update(dx=dx,dy=dy,error=e,ll=tr.transform(x,y),refll=tr.transform(a,b))
with open('residual.csv','w',newline='',encoding='utf8') as f:
 w=csv.DictWriter(f,fieldnames=list(P[0])[:-2],extrasaction='ignore');w.writeheader();w.writerows(P)
D=cdist(xy[:,:2],xy[:,:2]);np.fill_diagonal(D,np.inf);nb=np.argsort(D)[:,:4]
def moran(v):
 z=v-v.mean();den=z@z
 if not den:return [None,None]
 def I(q):return float((q*q[nb].mean(1)).sum()/den)
 i=I(z);rng=np.random.default_rng(47);ex=-1/(len(z)-1)
 return [i,(1+sum(abs(I(rng.permutation(z))-ex)>=abs(i-ex) for _ in range(999)))/1000]
A=[f['properties'] for f in F];classes=sorted(set(str(p[k]) for p in A for k in ['ref','pred']))
M=np.zeros((len(classes),)*2,int)
for p in A:M[classes.index(str(p['ref'])),classes.index(str(p['pred']))]+=1
n=M.sum();oa=M.trace()/n;pe=M.sum(0)@M.sum(1)/n**2
def ratios(axis):return [float(a/b) if b else None for a,b in zip(M.diagonal(),M.sum(axis))]
out=dict(n=len(P),m=len(A),rm=rm.tolist(),R=R,ce=1.5175*R,p90=float(np.sort(r)[int(np.ceil(.9*len(r)))-1]),mean=d.mean(0).tolist(),sd=d.std(0,ddof=1).tolist(),bias=float(d.mean(0)@d.mean(0)/R**2),moran=[moran(v) for v in [*d.T,r]],classes=classes,M=M.tolist(),oa=oa,pe=pe,k=(oa-pe)/(1-pe),pa=ratios(1),ua=ratios(0))
json.dump(out,open('metrik.json','w'),indent=2);print(out)
json.dump(dict(type='FeatureCollection',features=[dict(type='Feature',geometry=dict(type='Point',coordinates=p['ll']),properties=p) for p in P]),open('posisi.geojson','w'))
with open('klasifikasi.csv','w',newline='',encoding='utf8') as f:
 w=csv.DictWriter(f,fieldnames=list(A[0]));w.writeheader();w.writerows(A)
from shapely.geometry import shape
fig,ax=plt.subplots(1,2,figsize=(10,4.5),layout='constrained')
for a in ax:
 a.spines[['top','right']].set_visible(False);a.grid(alpha=.18)
ax[0].axhline(0,color='gray',lw=.7);ax[0].axvline(0,color='gray',lw=.7)
ax[0].scatter(*d.T,c='#147564',alpha=.78);ax[0].scatter(*d.mean(0),marker='X',s=110,color='#c04e22',label='Rata-rata');ax[0].legend();ax[0].set(xlabel='dx (m)',ylabel='dy (m)',title='Selisih acuan terhadap peta')
ax[1].bar(range(1,len(r)+1),r,color='#277765');ax[1].axhline(out['p90'],color='#a43a24',label='Persentil 90 empiris');ax[1].legend();ax[1].set(xlabel='Urutan sampel',ylabel='Jarak (m)',title='Besar selisih tiap titik')
fig.savefig('residual.png',dpi=180);plt.close()
fig,ax=plt.subplots(1,2,figsize=(10,5),layout='constrained')
for a in ax:
 for f in json.load(open('../data/desa_fokus.geojson'))['features']:
  g=shape(f['geometry'])
  for h in [p for p in getattr(g,'geoms',[g]) if hasattr(p,'exterior')]:a.plot(*h.exterior.xy,color='#a3b4aa',lw=.6,zorder=0)
 a.scatter(98.392,3.170,marker='^',color='#222',label='Puncak');a.set_aspect('equal');a.ticklabel_format(useOffset=False);a.set(xlabel='Bujur timur (°)',ylabel='Lintang utara (°)');a.tick_params(labelsize=8);a.grid(alpha=.15)
s=ax[0].scatter(*np.array([p['ll'] for p in P]).T,c=r,cmap='viridis',s=28);fig.colorbar(s,ax=ax[0],shrink=.65,label='Selisih (m)')
for match,c,l,m in [(True,'#227a64','Sama','o'),(False,'#bc4223','Berbeda','X')]:
 pts=[shape(f['geometry']).centroid.coords[0] for f in F if (f['properties']['pred']==f['properties']['ref'])==match]
 if pts:ax[1].scatter(*np.array(pts).T,c=c,s=32,label=l,marker=m)
for a,t in zip(ax,['Posisi titik uji','Pusat poligon uji']):a.set_title(t);a.legend(fontsize=8,loc='best')
fig.savefig('sebaran.png',dpi=180);plt.close()
