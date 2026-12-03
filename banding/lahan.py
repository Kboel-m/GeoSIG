from pilih import *
import rasterio,numpy as np
with rasterio.open('cover.tif') as ds:a=ds.read(1);t=ds.transform
g=np.where(a==50,1,np.where(np.isin(a,[60,70,80,100]),2,0))
Image.fromarray(np.array([[80,131,90],[189,86,58],[217,179,118]],dtype='uint8')[g]).save('cover.png')
blocks=g.reshape(1040,3,1040,3).transpose(0,2,1,3)
random.seed(47);data=[]
for k,n in enumerate([34,33,33]):
 yy,xx=np.where((blocks==k).sum((2,3))>=5);x=t.c+(xx*3+1.5)*t.a;y=t.f+(yy*3+1.5)*t.e
 u=(x+180)/360*N;v=(1-np.arcsinh(np.tan(np.radians(y)))/np.pi)*N/2
 ix=np.where((u%256>32)&(u%256<224)&(v%256>32)&(v%256<224))[0].tolist()
 for i in random.sample(ix,n):data.append([float(x[i]),float(y[i]),k,len(ix),n])
random.shuffle(data);data=[['L%03d'%i,*r] for i,r in enumerate(data)];json.dump(data,open('blok.json','w'));sheet(data,True)
