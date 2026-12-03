from pilih import *
import csv,shapely as sh
from pyproj import Transformer
from shapely.geometry import box,mapping
T=Transformer.from_crs(4326,32647,always_xy=True)
meta=json.load(open('jejak.json'))
def info(i,x,y):
 a=meta.get(i,[]);return dict(citra=tile(*pix(x,y)),**{k:'|'.join(sorted(set(str(r[k]) for r in a))) or 'Tidak tersedia' for k in ['OBJECTID','SRC_DATE','SRC_RES','SRC_ACC','NICE_DESC']})
rows=[]
for line in open('piksel.txt'):
 j,dc,dr=map(int,line.split());i,x,y,s,osm=json.load(open('kandidat.json'))[j];a,b=pix(x,y);rx,ry=ll(int(a)+dc+.5,int(b)+dr+.5);u,v=T.transform(x,y);p,q=T.transform(rx,ry)
 rows.append(dict(id=i,x=u,y=v,xref=p,yref=q,stratum=s,osm=osm,lon=x,lat=y,lon_ref=rx,lat_ref=ry,kolom=dc,baris=dr,**info(i,x,y)))
with open('points.csv','w',newline='') as f:
 w=csv.DictWriter(f,fieldnames=rows[0]);w.writeheader();w.writerows(rows)
C=['Vegetasi','Terbangun','Lainnya'];d=1/8000;F=[];labels=''.join(open('label.txt').read().split());assert len(labels)==100
for (i,x,y,k,N,n),l in zip(json.load(open('blok.json')),labels):
 flags=[0,2,3,6,11,13,17,19,20,21,23,25,29,31,33,35,36,37,42,45,50,52,59,60,61,64,65,68,71,73,75,76,77,86,87,89,91,92,96,97]
 p=dict(id=i,pred=C[k],ref=C[int(l)],tinjau='Ya' if int(i[1:]) in flags else 'Rutin',N=N,n=n,bobot=N/n,**info(i,x,y))
 F.append(dict(type='Feature',properties=p,geometry=mapping(box(x-d,y-d,x+d,y+d))))
json.dump(dict(type='FeatureCollection',features=F),open('samples.geojson','w'))
